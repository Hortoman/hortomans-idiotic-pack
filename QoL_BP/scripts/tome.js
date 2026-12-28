// T27: the tome. A page per animal: blank until seen. One that cannot be tamed is complete once seen; a tameable one shows name and
// picture until investigated: crouch near it with the tome in hand. Progress is a boss bar. His rules of 2026-12-28; the timings are mine.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { ANIMALS } from "./tome_data.js";
import { warnOnce } from "./util.js";

export const TOME = "qol:tome", BAR = "qol:study_bar", STEP = 2;
export const SEE = 24, FAR = 20, HALT = 60, DRAIN = 20;   // blocks, blocks, ticks, seconds to empty
const BY_ID = new Map(ANIMALS.map((a) => [a.id, a]));
const alias = (id) => (id === "qol:mantis_male" ? "qol:mantis" : id);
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
export const complete = (p, a) => book(p).seen.has(a.id) && (!a.tame || book(p).done.has(a.id));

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
    if (!b.target || b.done.has(b.target)) { if (s) { dropBar(s); study.delete(p.id); } continue; }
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

export async function openPage(p, a) {
  const b = book(p), f = new ActionFormData();
  if (!b.seen.has(a.id)) f.title("???").body(" ").button("Back");
  else if (complete(p, a)) {
    f.title(a.name).body([`§6Health:§r ${a.health}`, `§6Found:§r ${a.where}`, ...(a.food ? [`§6Food (breeding):§r ${a.food}`] : []), "", ...a.lines].join("\n")).button("Back", a.icon);
  } else {
    f.title(a.name).body(b.target === a.id ? "Crouch near it with the tome in hand. Closer is faster." : " ").button("Investigate", a.icon).button("Back");
  }
  const r = await f.show(p);
  if (r.canceled) return;
  if (b.seen.has(a.id) && !complete(p, a) && r.selection === 0) {
    b.target = a.id; save(p);
    p.sendMessage(`§6Tome: §fcrouch near the ${a.name} with the tome in hand. Closer is faster.`);
    return;
  }
  return openTome(p);
}

export async function openTome(p) {
  const b = book(p), f = new ActionFormData().title("Tome").body(`Seen ${b.seen.size} of ${ANIMALS.length}`);
  // known pages first, blank ones after, so an unseen page gives nothing away
  const pages = [...ANIMALS.filter((a) => b.seen.has(a.id)), ...ANIMALS.filter((a) => !b.seen.has(a.id))];
  for (const a of pages) {
    if (b.seen.has(a.id)) f.button(a.name + (complete(p, a) ? "" : "\n§8not investigated"), a.icon);
    else f.button(" ");
  }
  const r = await f.show(p);
  if (!r.canceled && pages[r.selection]) return openPage(p, pages[r.selection]);
}

export function tomeForget(id) { const s = study.get(id); if (s) dropBar(s); study.delete(id); books.delete(id); }

export function initTome() {
  world.afterEvents.itemUse.subscribe((ev) => { if (ev.itemStack?.typeId === TOME) openTome(ev.source).catch((e) => warnOnce("tome.open", e)); });
  world.afterEvents.entityHurt.subscribe((ev) => onHurt(ev.hurtEntity, ev.damageSource?.damagingEntity));
  // a bar left behind by a closed world
  world.afterEvents.entityLoad?.subscribe((ev) => { try { if (ev.entity.typeId === BAR && ![...study.values()].some((s) => s.bar?.id === ev.entity.id)) ev.entity.remove(); } catch { /* */ } });
  system.runInterval(() => { try { studyStep(); } catch (e) { warnOnce("tome.study", e); } }, STEP);
  system.runInterval(seeStep, 10);
}
