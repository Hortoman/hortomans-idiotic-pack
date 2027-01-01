// T27: the tome & Creaturepedia. A page per animal: blank until seen. One that cannot be tamed is complete once seen;
// a tameable one shows name and picture until investigated (crouch near it with the tome in hand; progress is a boss bar).
// Inside the zoo it is the museum's copy: everything is in it, whoever opens it, and nothing they look at there goes into their own book.
// Completed & previewed pages open in the landscape Creaturepedia specimen dossier (§q§f) with hero portrait + 4-slot dock.
import { world, system, ItemStack } from "@minecraft/server";
import { isZoo } from "./zoo_isles.js";
import { ActionFormData } from "@minecraft/server-ui";
import { ANIMALS } from "./tome_data.js";
import { askForm } from "./forms.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";

export const TOME = "qol:tome", BAR = "qol:study_bar", STEP = 2;
export const SEE = 24, FAR = 20, HALT = 60, DRAIN = 20;   // blocks, blocks, ticks, seconds to empty
export const KINGS_IDS = ["qol:therizinosaurus", "qol:baryonyx"];
const BY_ID = new Map(ANIMALS.map((a) => [a.id, a]));
export function alias(id) {
  const s = String(id ?? "");
  if (s === "qol:mantis_male") return "qol:mantis";
  if (s.startsWith("qol:look_therizinosaurus_")) return "qol:therizinosaurus";
  if (s.startsWith("qol:look_baryonyx_")) return "qol:baryonyx";
  return s;
}
const study = new Map();   // player id -> { p, id, progress 0..1, halt until tick, bar }
const books = new Map();   // player id -> { seen:Set, done:Set, target }

function book(p) {
  let b = books.get(p.id);
  if (!b) {
    let s = {};
    try { s = JSON.parse(p.getDynamicProperty("qol:tome") ?? "{}"); } catch { /* */ }
    b = { seen: new Set(s.seen ?? []), done: new Set(s.done ?? []), target: s.target ?? null };
    books.set(p.id, b);
  }
  return b;
}
function save(p) {
  const b = book(p);
  try { p.setDynamicProperty("qol:tome", JSON.stringify({ seen: [...b.seen], done: [...b.done], target: b.target })); } catch (e) { warnOnce("tome.save", e); }
}
export const known = (p) => book(p);
const ALL = new Set(ANIMALS.map((a) => a.id)), MUSEUM = { seen: ALL, done: ALL, target: null };
export const inMuseum = (p) => { try { return isZoo(p.dimension.id); } catch { return false; } };
/** What the book shows where this player stands: their own, or in the zoo the museum's. Only to read. */
const view = (p) => (inMuseum(p) ? MUSEUM : book(p));
export const complete = (p, a) => { const b = view(p); return b.seen.has(a.id) && (!a.tame || b.done.has(a.id)); };
/** The page of an animal by its id, a still or a look of it as well. */
export const pageOf = (id) => BY_ID.get(alias(id));
let rooms = null;                                                               // { of(p, a): its room, if this player may go there from here, go(p, room) }; zoo_pedestal.js
export const useRooms = (r) => { rooms = r; };

/** Seconds a whole investigation takes from this far: 10 at 3 blocks, 20 at 10, 60 at 20, smooth between. */
export function seconds(d) {
  const rate = d <= 3 ? 1 / 10 : d <= 10 ? 1 / 10 + ((d - 3) / 7) * (1 / 20 - 1 / 10) : 1 / 20 + ((d - 10) / 10) * (1 / 60 - 1 / 20);
  return 1 / rate;
}
const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };
const near = (p, type, range) => { try { return p.dimension.getEntities({ location: p.location, maxDistance: range, type }); } catch { return []; } };
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
const holding = (p) => { try { return p.getComponent("minecraft:inventory").container.getItem(p.selectedSlotIndex)?.typeId === TOME; } catch { return false; } };

// seen = within SEE blocks and in front of you
export function seeStep() {
  for (const p of world.getAllPlayers()) {
    if (inMuseum(p)) continue;
    try {
      const b = book(p), v = p.getViewDirection(), o = p.location;
      let found = false;
      for (const e of p.dimension.getEntities({ location: o, maxDistance: SEE })) {
        const id = alias(e.typeId);
        if (!BY_ID.has(id) || b.seen.has(id)) continue;
        const t = e.location, x = t.x - o.x, y = t.y - o.y - 1, z = t.z - o.z, len = Math.hypot(x, y, z);
        if (len > 3 && (x * v.x + y * v.y + z * v.z) / len < 0.8) continue;
        b.seen.add(id); found = true;
        p.sendMessage(`§6Tome: §fnew page, ${BY_ID.get(id).name}.`);
      }
      if (found) save(p);
    } catch (e) { warnOnce("tome.see", e); }
  }
}

function dropBar(s) { try { if (valid(s.bar)) s.bar.remove(); } catch { /* */ } s.bar = null; }
function showBar(s, a) {
  const at = { x: s.p.location.x, y: s.p.location.y + 3, z: s.p.location.z };
  try {
    if (valid(s.bar) && s.bar.dimension.id !== s.p.dimension.id) dropBar(s);
    if (!valid(s.bar)) s.bar = s.p.dimension.spawnEntity(BAR, at);
    else s.bar.teleport(at);
    s.bar.nameTag = `Investigating: ${a.name}`;
    s.bar.getComponent("minecraft:health").setCurrentValue(Math.max(1, Math.round(s.progress * 100)));
  } catch (e) { warnOnce("tome.bar", e); }
}

export function studyStep() {
  const now = system.currentTick;
  for (const p of world.getAllPlayers()) {
    const b = book(p);
    let s = study.get(p.id);
    if (inMuseum(p) || !b.target || b.done.has(b.target)) { if (s) { dropBar(s); study.delete(p.id); } continue; }
    if (!s || s.id !== b.target) { if (s) dropBar(s); s = { p, id: b.target, progress: 0, halt: 0, bar: null }; study.set(p.id, s); }
    s.p = p;
    const a = BY_ID.get(s.id);
    if (!a) continue;
    let best = Infinity;
    if (holding(p) && p.isSneaking) {
      const types = s.id === "qol:mantis" ? [s.id, "qol:mantis_male"] : [s.id];
      for (const t of types) for (const e of near(p, t, FAR)) best = Math.min(best, dist(p.location, e.location));
    }
    const dt = STEP / 20;
    if (now < s.halt) { /* hurt: it stands still */ }
    else if (best <= FAR) s.progress += dt / seconds(best);
    else s.progress = Math.max(0, s.progress - dt / DRAIN);
    if (s.progress >= 1 - 1e-9) {
      b.done.add(s.id); b.seen.add(s.id); b.target = null; save(p);
      dropBar(s); study.delete(p.id);
      try { p.sendMessage(`§6Tome: §f${a.name} investigated. Its page is complete.`); p.playSound("random.levelup"); } catch { /* */ }
    } else if (s.progress > 0 || best <= FAR) showBar(s, a);
    else dropBar(s);
  }
}

export function onHurt(victim, by) {
  if (victim?.typeId !== "minecraft:player" || !by) return;
  const s = study.get(victim.id);
  if (s && alias(by.typeId) === s.id) s.halt = system.currentTick + HALT;
}

export function formatFichaBody(a, { lookIdx = 0, seen = true, studied = true, preview = false, museum = false } = {}) {
  const looks = Array.isArray(a.looks) ? a.looks : [];
  const activeLook = looks.length ? looks[((lookIdx % looks.length) + looks.length) % looks.length] : null;
  const lines = [];
  if (a.rank || a.epithet) lines.push(`§6§l${a.rank ?? "CREATURE"}§r${a.epithet ? `  §7·  §f${a.epithet}` : ""}`);
  if (a.latin) lines.push(`§7§o${a.latin}§r`);
  const status = museum ? "§b◈ The Museum's Copy§r §7· your own book is as you left it" : studied ? "§a● Studied§r" : seen ? "§a● Seen§r" : preview ? "§b◈ Showcase Preview§r" : "§7○ Unseen§r";
  lines.push(status);
  lines.push("");
  const stats = [`§6HP:§r §f${a.health}§r`];
  if (a.damage) stats.push(`§6ATK:§r §f${a.damage}§r`);
  if (a.tame) stats.push("§aTameable§r");
  lines.push(stats.join("  §7·§r  "));
  if (a.size) lines.push(`§6Size:§r §f${a.size}§r`);
  lines.push(`§6Habitat:§r §f${a.where}§r`);
  if (a.diet) lines.push(`§6Diet:§r §f${a.diet}§r`);
  else if (a.food) lines.push(`§6Food:§r §f${a.food}§r`);
  if (activeLook) {
    lines.push("");
    lines.push(`§6Specimen ${((lookIdx % looks.length) + looks.length) % looks.length + 1}/${looks.length}:§r §f§l${activeLook.label}§r §7(${activeLook.tag})`);
    if (activeLook.note) lines.push(`§7${activeLook.note}§r`);
  }
  const traits = Array.isArray(a.traits) && a.traits.length ? a.traits : a.lines ?? [];
  if (traits.length) {
    lines.push("");
    lines.push("§f§lField Notes§r");
    for (const ln of traits) lines.push(`§7• §f${ln}§r`);
  }
  if (a.science) {
    lines.push("");
    lines.push(`§6Paleo Note:§r §7${a.science}§r`);
  }
  return lines.join("\n");
}

function giveTomeBook(p) {
  try {
    const c = p.getComponent?.("minecraft:inventory")?.container;
    if (!c) return false;
    c.addItem(new ItemStack(TOME, 1));
    p.sendMessage?.("§aYou got the Tome (Field Guide).");
    return true;
  } catch (e) {
    warnOnce("tome.give", e);
    return false;
  }
}

const GO = "Go to Its Room";
/** One animal. opts.rows: [[label, run], [label, run]], what the pedestal of its room offers, in place of Prev and Next. */
export async function openPage(p, a, opts = {}) {
  const b = view(p), room = opts.rows ? undefined : rooms?.of(p, a), go = () => rooms.go(p, room);
  const preview = !!opts.preview;
  const isSeen = b.seen.has(a.id);
  const isDone = complete(p, a);
  const list = Array.isArray(opts.list) && opts.list.length ? opts.list : ANIMALS;
  const looks = Array.isArray(a.looks) ? a.looks : [];
  const lookIdx = looks.length ? (((opts.lookIdx ?? 0) % looks.length) + looks.length) % looks.length : 0;
  const goBack = () => (typeof opts.onBack === "function" ? opts.onBack() : openTome(p));

  if (!preview && !isSeen) {
    const f = new ActionFormData().title("???").body(" ");
    if (room) f.button(room.button ?? GO);
    f.button("Back");
    const r = await askForm(p, f);
    if (r.canceled) return;
    if (room && r.selection === 0) return go();
    return goBack();
  }
  if (!preview && !isDone) {
    const f = new ActionFormData()
      .title(a.name)
      .body(b.target === a.id ? "Crouch near it with the tome in hand. Closer is faster." : " ")
      .button("Investigate", a.icon);
    if (room) f.button(room.button ?? GO);
    f.button("Back");
    const r = await askForm(p, f);
    if (r.canceled) return;
    if (r.selection === 0) {
      b.target = a.id; save(p);
      p.sendMessage(`§6Tome: §fcrouch near the ${a.name} with the tome in hand. Closer is faster.`);
      return;
    }
    if (room && r.selection === 1) return go();
    return goBack();
  }

  const activeLook = looks.length ? looks[lookIdx] : null;
  const activeIcon = activeLook?.icon ?? a.icon;
  const heroLabel = activeLook
    ? `§h§f§l${activeLook.label}§r\n§7${activeLook.tag} · tap for next`
    : `§h§f§l${a.name}§r\n§7${a.where}`;
  const f = new ActionFormData()
    .title(`§q§f§r${a.name}`)
    .body(formatFichaBody(a, { lookIdx, seen: isSeen, studied: isDone, preview, museum: inMuseum(p) }))
    .button(heroLabel, activeIcon)
    .button(opts.rows ? `§d${opts.rows[0][0]}` : "§dPrev")
    .button(opts.rows ? `§d${opts.rows[1][0]}` : "§dNext")
    .button(room ? `§d${room.button ?? GO}` : looks.length > 1 ? `§dLook ${lookIdx + 1}/${looks.length}` : "§dIndex")
    .button("§dBack");
  const r = await askForm(p, f);
  if (r.canceled) return;
  if (r.selection === 0) {
    if (looks.length > 1) return openPage(p, a, { ...opts, lookIdx: (lookIdx + 1) % looks.length });
    return openPage(p, a, opts);
  }
  if (opts.rows && (r.selection === 1 || r.selection === 2)) return opts.rows[r.selection - 1][1]();
  if (r.selection === 1 || r.selection === 2) {
    const step = r.selection === 2 ? 1 : -1;
    const pool = preview ? list : list.filter((x) => complete(p, x));
    if (pool.length <= 1) return openPage(p, a, opts);
    const cur = Math.max(0, pool.findIndex((x) => x.id === a.id));
    const next = pool[(cur + step + pool.length) % pool.length];
    return openPage(p, next, { ...opts, list: pool, lookIdx: 0 });
  }
  if (r.selection === 3) {
    if (room) return go();
    if (looks.length > 1) return openPage(p, a, { ...opts, lookIdx: (lookIdx + 1) % looks.length });
    return opts.rows ? openTome(p) : goBack();
  }
  return goBack();
}

export function openCreaturepedia(p, opts = {}) {
  return _openCreaturepedia(p, opts);
}

async function _openCreaturepedia(p, opts = {}) {
  const b = view(p);
  const kings = KINGS_IDS.map((id) => BY_ID.get(id)).filter(Boolean);
  const theri = BY_ID.get("qol:therizinosaurus");
  const bary = BY_ID.get("qol:baryonyx");
  const kingSub = (a) => a
    ? `${a.epithet ?? a.name} · ${a.looks?.length ?? 1} looks · ${b.seen.has(a.id) ? "Seen" : "Preview"}`
    : "Showcase";
  const f = new ActionFormData()
    .title("§q§2§rCreaturepedia")
    .body(`§f§lField Guide:§r §7${b.seen.size}/${ANIMALS.length} seen · Tap a King to inspect all looks & paleo notes.`)
    .button(`§w§8§r§f§lTherizinosaurus§r\n§7${kingSub(theri)}`, "textures/ui/tome/look_therizinosaurus_canon")
    .button(`§w§9§r§f§lBaryonyx§r\n§7${kingSub(bary)}`, "textures/ui/tome/look_baryonyx_concept")
    .button(`§w§8§r§f§lField Guide (Tome)§r\n§7Seen ${b.seen.size} / ${ANIMALS.length} · Survival progress`, "textures/items/qol_tome")
    .button("§w§9§r§f§lGive Tome Book§r\n§7Free copy · Crouch near mobs to study", "textures/ui/menu/items")
    .button("§dTheri")
    .button("§dBary")
    .button("§dTome")
    .button("§dBack");
  const r = await askForm(p, f);
  if (r.canceled) return;
  const backHere = () => openCreaturepedia(p, opts);
  if ((r.selection === 0 || r.selection === 4) && theri) return openPage(p, theri, { preview: true, list: kings, onBack: backHere });
  if ((r.selection === 1 || r.selection === 5) && bary) return openPage(p, bary, { preview: true, list: kings, onBack: backHere });
  if (r.selection === 2 || r.selection === 6) return openTome(p, { onBack: backHere });
  if (r.selection === 3) { giveTomeBook(p); return backHere(); }
  if (typeof opts.onBack === "function") return opts.onBack();
}

export async function openTome(p, opts = {}) {
  const b = view(p), f = new ActionFormData().title("Tome").body(`Seen ${b.seen.size} of ${ANIMALS.length}`);
  // known pages first, blank ones after, so an unseen page gives nothing away
  const pages = [...ANIMALS.filter((a) => b.seen.has(a.id)), ...ANIMALS.filter((a) => !b.seen.has(a.id))];
  for (const a of pages) {
    if (b.seen.has(a.id)) f.button(a.name + (complete(p, a) ? "" : "\n§8not investigated"), a.icon);
    else f.button(" ");
  }
  const hasBack = typeof opts.onBack === "function";
  if (hasBack) f.button("Back", "textures/ui/menu/back");
  const r = await askForm(p, f, "tome");
  if (r.canceled) return;
  if (hasBack && r.selection === pages.length) return opts.onBack();
  if (pages[r.selection]) return openPage(p, pages[r.selection], { list: pages, onBack: () => openTome(p, opts) });
}

export function tomeForget(id) { const s = study.get(id); if (s) dropBar(s); study.delete(id); books.delete(id); }

export function initTome() {
  world.afterEvents.itemUse.subscribe((ev) => { if (ev.itemStack?.typeId === TOME) openTome(ev.source).catch((e) => warnOnce("tome.open", e)); });
  world.afterEvents.entityHurt.subscribe((ev) => onHurt(ev.hurtEntity, ev.damageSource?.damagingEntity));
  // a bar left behind by a closed world
  world.afterEvents.entityLoad?.subscribe((ev) => { try { if (ev.entity.typeId === BAR && ![...study.values()].some((s) => s.bar?.id === ev.entity.id)) ev.entity.remove(); } catch { /* */ } });
  system.runInterval(timed("tome", () => { try { studyStep(); } catch (e) { warnOnce("tome.study", e); } }), STEP);
  system.runInterval(timed("tome", seeStep), 10);
}
