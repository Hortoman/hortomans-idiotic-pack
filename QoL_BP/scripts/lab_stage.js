// The stage of the zoo's test hall: plays the scenes of lab_scenes.js one after another, asks Good, Odd or Skip after each, and keeps the marks. The menus are in zoo_lab.js.
// A scene costs the player nothing. What it may change is written down first, in the player (KEPT) and in the world (WORLD), and given back when it ends, when he leaves half way, after a death, or the next time he comes if the game closed.
// Idle it has no loop and nothing in the world: the one loop here lives while a scene plays.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { FLOOR, LAB } from "./zoo_land.js";
import { TESTS } from "./zoo_isles.js";
import { SCENES } from "./lab_scenes.js";
import { PACK_VERSION } from "./pack_diag.js";
import { showForm } from "./forms.js";
import { qrPayload } from "./diag_qr.js";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";

// WILD: on animals that must not take themselves for an exhibit: the Evil Fucking Skeletons leave everybody alone while a tag of theirs begins with qolzoo_.
export const TAG = "qolzoo_lab", WILD = "qol_lab_wild", KEPT = "qol:lab_kept", WORLD = "qol:lab_world", MARKS = "qol:lab_marks";
const LEAD = 50, QUESTION = 5, LATE = 3, SEEN = 20;                       // ticks to read the line before it begins; seconds for the answer; a scene that takes so many times its length is stopped; ticks a loss of health stays to be seen
const PEN = { x0: LAB.pen.x0, x1: LAB.pen.x1, z0: LAB.front + 1, z1: LAB.z1 - 2, y0: FLOOR + 1, y1: FLOOR + 8 }, LAMPS = [101, 107, 113, 119];      // all a scene may fill; over it hang the lamps, and in it stand four lines of light that nobody sees
const PARTS = { hunger: "minecraft:player.hunger", saturation: "minecraft:player.saturation", exhaustion: "minecraft:player.exhaustion", health: "minecraft:health" }, WORN = ["Head", "Chest", "Legs", "Feet"];

const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const read = (who, key) => { try { const v = JSON.parse(who.getDynamicProperty(key)); return v && typeof v === "object" ? v : null; } catch { return null; } };
const write = (who, key, v) => who.setDynamicProperty(key, v && JSON.stringify(v));
const health = (p) => { try { return p.getComponent(PARTS.health).currentValue; } catch { return 0; } };
const gone = (p) => { try { return p.isValid === false; } catch { return true; } };
const inside = (p, dim) => { const a = p.location; return p.dimension.id === dim.id && a.x >= LAB.x0 && a.x <= LAB.x1 + 1 && a.z >= LAB.front - 1 && a.z <= LAB.z1 + 1 && a.y >= FLOOR - 1 && a.y <= FLOOR + LAB.high + 1; };
const slot = (p, s) => p.getComponent("minecraft:equippable")?.getEquipmentSlot(s), wear = (it) => it?.getComponent("minecraft:durability");

// ---- what is borrowed, and given back
function keep(p) {
  const k = { mode: p.getGameMode(), worn: {} };
  for (const [n, id] of Object.entries(PARTS)) k[n] = p.getComponent(id)?.currentValue;
  for (const s of WORN) { const it = slot(p, s)?.getItem(), d = wear(it); if (d) k.worn[s] = [it.typeId, d.damage]; }
  write(p, KEPT, k);                                           // if this throws the scene does not begin
}
function giveBack(p) {
  const k = read(p, KEPT); if (!k) return;
  const part = (f) => { try { f(); } catch (e) { warnOnce("lab-back", e); } };
  part(() => p.setGameMode(k.mode));
  for (const [n, id] of Object.entries(PARTS)) if (k[n] !== undefined) part(() => p.getComponent(id).setCurrentValue(k[n]));
  for (const [s, [id, damage]] of Object.entries(k.worn ?? {})) part(() => { const at = slot(p, s), it = at.getItem(), d = wear(it); if (it?.typeId === id && d.damage > damage) { d.damage = damage; at.setItem(it); } });
  part(() => write(p, KEPT, undefined));
}
/** What of the world is not as it was: { level, blocks }, each only while it is so. */
const borrow = (more) => { const w = { ...read(world, WORLD), ...more }; write(world, WORLD, w.level || w.blocks ? w : undefined); };
function levelBack() {
  const w = read(world, WORLD); if (!w?.level) return;
  try { world.setDifficulty(w.level); borrow({ level: undefined }); } catch (e) { warnOnce("lab-level", e); }
}
let blocks = true;                                             // something may lie in the pen: until looked at, after a game that closed
/** Takes away whatever a scene laid. Also called by zoo_lab.js when somebody is in the hall, for what a closed game or a hall asleep left behind. */
export function sweepPen(dim) {
  if (run || !blocks) return;
  const w = read(world, WORLD);
  if (w?.blocks) {
    const fill = (x0, x1, y0, y1, t) => dim.runCommand(`fill ${x0} ${y0} ${PEN.z0} ${x1} ${y1} ${PEN.z1} ${t}`);
    if (!dim.getBlock({ x: PEN.x0, y: PEN.y0, z: PEN.z0 }) || !dim.getBlock({ x: PEN.x1, y: PEN.y0, z: PEN.z1 })) return;      // the hall sleeps: when somebody is back
    fill(PEN.x0, PEN.x1, PEN.y0, PEN.y1, "air"); for (const x of LAMPS) for (const y of [FLOOR + 4, FLOOR + 7]) fill(x, x, y, y, "light_block_15");
    borrow({ blocks: undefined });
  }
  blocks = false;
}

// ---- one scene after another
let run = null, loop = null;                                   // run: { player, dim, device, left, all, scene, play, until, text, ask, c }
export const playing = () => run;
const unhook = () => { if (loop !== null) { system.clearRun(loop); loop = null; } };
/** Empties the stage and gives everything back. The marks stay. */
export function stopScenes(why = "") {
  if (!run) return;
  const r = run; run = null; unhook(); close(r);
  if (why) say(r.player, `§eThe scene was stopped: §7${why} Your marks are kept: go on at the post whenever you like.`);
}
function close(r) {
  for (const e of r.c?.animals ?? []) try { e.remove(); } catch {}
  for (const type of r.scene?.litter ?? []) try { for (const e of r.dim.getEntities({ type, location: { x: (PEN.x0 + PEN.x1) / 2, y: PEN.y0, z: (PEN.z0 + PEN.z1) / 2 }, maxDistance: 24 })) e.remove(); } catch (e) { warnOnce("lab-litter", e); }
  levelBack(); const was = run; run = null; try { sweepPen(r.dim); } catch (e) { warnOnce("lab-sweep", e); } run = was;
  if (gone(r.player) || health(r.player) <= 0) return;         // he left, or died: given back when he is here again
  giveBack(r.player);
  try { if (inside(r.player, r.dim)) r.player.teleport(LAB.stand, { dimension: r.dim, rotation: { x: 0, y: 0 } }); } catch (e) { warnOnce("lab-out", e); }
}
/** ids: the scenes to play. done(player): what to show after the last one. */
export function playScenes(player, dim, device, ids, done) {
  if (run) { say(player, run.player.id === player.id ? "§7A scene is playing already." : "§7Somebody else is playing the scenes."); return false; }
  run = { player, dim, device, left: ids.map((id) => SCENES.find((s) => s.id === id)).filter(Boolean), all: ids.length, done };
  next(); return true;
}
/** What a scene may use. Whatever it changes is undone by close(). */
function tools(r) {
  const { player, dim } = r, p = player;
  const c = { player, dim, animals: [], lost: 0, last: health(p), now: () => system.currentTick,
    say: (t) => { r.text = t; show(r); },
    me: (x, z, yaw, y = FLOOR + 1) => { p.teleport({ x: x + 0.5, y, z: z + 0.5 }, { dimension: dim, rotation: { x: 0, y: yaw } }); },
    animal: (id, x, z, yaw, name) => { const m = dim.spawnEntity(id, { x: x + 0.5, y: FLOOR + 1, z: z + 0.5 }); c.animals.push(m); m.addTag(TAG); m.setRotation({ x: 0, y: yaw }); if (name) m.nameTag = name; return m; },
    wild: (id, spawnEvent, x, z, yaw) => { const m = dim.spawnEntity(id, { x: x + 0.5, y: FLOOR + 1, z: z + 0.5 }, { spawnEvent }); c.animals.push(m); m.addTag(WILD); m.setRotation({ x: 0, y: yaw }); return m; },
    place: (m, x, z, yaw) => m.teleport({ x: x + 0.5, y: FLOOR + 1, z: z + 0.5 }, { dimension: dim, rotation: { x: 0, y: yaw } }),
    block: (x0, y0, z0, x1, y1, z1, id) => { blocks = true; if (!read(world, WORLD)?.blocks) borrow({ blocks: 1 }); dim.runCommand(`fill ${x0} ${y0} ${z0} ${x1} ${y1} ${z1} ${id.replace("minecraft:", "")}`); },
    level: () => world.getDifficulty(),
    difficulty: (l) => { try { if (world.getDifficulty() === l) return true; if (!read(world, WORLD)?.level) borrow({ level: world.getDifficulty() }); world.setDifficulty(l); return world.getDifficulty() === l; } catch { if (read(world, WORLD)?.level === world.getDifficulty()) borrow({ level: undefined }); return false; } },
    full: () => { const h = p.getComponent(PARTS.health); h.setCurrentValue(h.effectiveMax); c.last = h.currentValue; c.healAt = 0; },
    mend: (next) => { r.heals = true; if (health(p) <= next) c.full(); else c.healAt = system.currentTick + SEEN; show(r); },
    armour: () => WORN.some((s) => slot(p, s)?.getItem()) };
  return c;
}
const show = (r) => bar(r.player, `§b${r.all - r.left.length}/${r.all} §f${r.scene.name}§r${r.text ? ` §7· §f${r.text}` : ""}${r.heals ? " §7· the hall heals you" : ""}\n§7${r.scene.look}`);
function next(again) {
  const r = run, s = again ?? r.left.shift();
  if (!s) { run = null; try { r.player.playSound("random.levelup"); } catch {} r.done(r.player); return; }
  Object.assign(r, { scene: s, text: "", heals: false, ask: false, from: system.currentTick, until: system.currentTick + LEAD });
  try { if (health(r.player) <= 0) throw new Error("no health to lose"); sweepPen(r.dim); keep(r.player); r.c = tools(r); r.player.setGameMode("Adventure"); r.c.me(110.5, 104.5, 0); r.play = s.play(r.c); } catch (e) { warnOnce(`lab-scene-${s.id}`, e); stopScenes("it could not begin."); return; }
  show(r);
  loop = system.runInterval(timed("lab_scene", () => { try { step(); } catch (e) { warnOnce(`lab-scene-${s.id}`, e); stopScenes("an error, see the warnings in the diagnostics."); } }), 1);
}
function step() {
  const r = run, now = system.currentTick; if (!r) return;
  if (gone(r.player)) return stopScenes();
  const h = health(r.player);
  if (h <= 0) return stopScenes("you died, and not of this.");
  if (!inside(r.player, r.dim)) return stopScenes("you left the hall.");
  if (now - r.from > r.scene.secs * 20 * LATE + LEAD) return stopScenes("it took far too long.");
  r.c.lost += Math.max(0, r.c.last - h); r.c.last = h;
  if (r.c.healAt && now >= r.c.healAt) r.c.full();
  if (now % 20 === 0) show(r);
  if (now < r.until) return;
  const { value, done } = r.play.next(); r.until = now + (done ? 0 : value ?? 1);
  if (done) { unhook(); close(r); r.ask = true; r.found = value; question(r); }
}

// ---- the marks
export const WORDS = { good: "§aGood", odd: "§cOdd", skip: "§7Skipped" };
export const marksOf = (player) => read(player, MARKS) ?? {};
/** A mark of an older version is shown, but the scene counts as to be seen again. */
export const fresh = (m) => m?.v === PACK_VERSION;
export const toSee = (player) => { const all = marksOf(player); return SCENES.filter((s) => !fresh(all[s.id])); };
export const secondsOf = (scenes) => scenes.reduce((t, s) => t + s.secs + QUESTION, 0);
function question(r) {
  const { player: p, scene: s, found } = r, seen = found.ok === null ? "§7" : found.ok ? "§aAs planned: §f" : "§cNot as planned: §f";
  const mark = (m) => () => { const all = marksOf(p); all[s.id] = { m, v: PACK_VERSION, ok: found.ok, text: found.text, qr: found.qr }; write(p, MARKS, all); next(); };
  const rows = [["§f§lGood§r\n§7As it should be", "toggle_on", mark("good")], ["§f§lOdd§r\n§7Something is not right", "toggle_off", mark("odd")], ["§f§lSkip§r\n§7Could not tell", "soon", mark("skip")], ["§f§lSee It Again§r\n§7Nothing is marked yet", "reset", () => next(s)]];
  const f = new ActionFormData().title(s.name).body(`§f${s.look}\n\n${seen}${found.text}\n\n§7${r.left.length ? `${r.left.length} more after this.` : "This is the last one."} The × stops here and keeps your marks.`);
  for (const [t, icon] of rows) f.button(t, `textures/ui/menu/${icon}`);
  const mine = () => run === r && r.ask;
  showForm(p, f, (a) => { if (!mine()) return; if (a.canceled) { run = null; say(p, "§7Stopped. Your marks are kept: go on at the post whenever you like."); return; } rows[a.selection][2](); }, (e) => { warnOnce("lab-question", e); if (mine()) run = null; });
}
/** The question once more, if another screen came before it. */
export const askAgain = (player) => { if (!run?.ask || run.player.id !== player.id) return false; question(run); return true; };
/** Every mark in one QR: what he says (g, o, s), what the script found (+, -, or nothing where it cannot tell), and the bare figures. */
export function marksQr(player, device, pack) {
  const all = marksOf(player), d = device ?? {};
  return qrPayload("QOLM", [["v", pack], ["d", [d.os ?? "", d.mem ?? "", d.view ?? "", d.gfx ?? ""].join(","), 24], ...SCENES.filter((s) => all[s.id]).map((s) => { const m = all[s.id]; return [s.id, `${m.m[0]}${m.ok === null ? "" : m.ok ? "+" : "-"}${m.qr ?? ""}${m.v === pack ? "" : `@${m.v}`}`, 30]; })]);
}

/** Called when a player is here again: after a game that closed in the middle of a scene, or after a death. */
function back(player) {
  if (run?.player.id === player.id && !run.ask) return;
  if (!read(player, KEPT)) return;
  giveBack(player); say(player, "§7The test hall gave back what its last scene had borrowed.");
  if (inside(player, { id: TESTS.dim })) player.teleport(LAB.stand, { dimension: player.dimension, rotation: { x: 0, y: 0 } });
}
export function stageForget(id) { if (run?.player.id === id) stopScenes(); }
export function initStage() {
  world.afterEvents.playerSpawn.subscribe((e) => { try { back(e.player); } catch (err) { warnOnce("lab-spawn-back", err); } });
  system.run(() => { try { if (!run) levelBack(); } catch (e) { warnOnce("lab-level", e); } });
}
