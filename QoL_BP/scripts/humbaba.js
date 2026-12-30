// HUMBABA, the boss on top of Babel (T11). His orders and answers: .synaptic/playgrounds/T11-humbaba/fight.md. How a fight is made: .synaptic/knowledge/building/boss-fights.md
//   the offering   four cold fires, one each of Dark Pact, kippah, Mecca block, Communion. Lightning lights each. The fourth opens the eye
//   the fight      four bodies, one after the other. This script moves him, chooses, and measures every blow limb by limb against humbaba_data.js (written from the drawn moves: never by hand)
//   the changes    a bolt for each: he is given flesh; the skin bursts; twice he falls apart; and at the end it breaks what is left of him into two things to pick up
// NOT TESTED IN GAME.
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { babelSites } from "./babel.js";
import { ARENA_Y } from "./babel_rooms.js";
import { BODIES } from "./humbaba_data.js";
import { bigTargets } from "./chainsword.js";
import { weights, draw, note, near as nearest, mix, turn, angle } from "./boss_brain.js";

export const HARM = 2.0;                 // his blows times this, before armour. He said: numbers later
export const JOINTS = 21, HAND = 4, POST_HIGH = 13, OUT = 1.65, HOME_R = 17, SEEN = 60;
const FAMILY = "qol_humbaba", KEY = "qol:humbaba";
const LIMB = { R: [[6, 7, 0.4], [7, 8, 0.5]], L: [[10, 11, 0.4], [11, 12, 0.5]], blade: [[19, 20, 0.42]], footL: [[16, 17, 0.4], [17, 18, 0.5]] };
// what of him can be struck: [from joint, to joint, radius, part]. The third body has no left arm and no right leg
const FLESH = [[0, 1, 0.55, "head"], [2, 0, 0.45, "head"], [3, 4, 0.75, "trunk"], [2, 3, 0.7, "trunk"], [5, 6, 0.42, "armR"], [6, 7, 0.38, "armR"], [7, 8, 0.45, "armR"], [9, 10, 0.42, "armL"], [10, 11, 0.38, "armL"], [11, 12, 0.45, "armL"],
  [4, 13, 0.5, "legR"], [13, 14, 0.38, "legR"], [14, 15, 0.38, "legR"], [4, 16, 0.5, "legL"], [16, 17, 0.38, "legL"], [17, 18, 0.38, "legL"]];
const GONE = { 3: new Set(["armL", "legR"]) };
export const PART_NAME = { armR: "right arm", armL: "left arm", legR: "right leg", legL: "left leg", head: "head" };

// ---- what he can do. at: the distances it is good for, in blocks from his hips, as measured by the test (not guessed). The grabs decide their end themselves
const beast = (quick) => ({
  swat: { at: [3.2, 5.6], w: 26, cd: 40, cost: 1, any: true }, hooks: { at: [3.2, 7], w: 20, cd: 120, cost: 2 }, long_swipe: { at: [3.2, 6], w: 16, cd: 110, cost: 2 }, overhead: { at: [2.8, 6.8], w: 11, cd: 130, cost: 2, heavy: true },
  overhead_late: { at: [3.2, 7], w: quick ? 10 : 5, cd: 200, cost: 2, heavy: true }, lunge: { at: [6.8, 11.4], w: 22, cd: 110, cost: 2, heavy: true, far: true, soft: 5 }, lunge_late: { at: [6.8, 11.4], w: quick ? 13 : 7, cd: 200, cost: 2, heavy: true, far: true, soft: 5 },
  grab: { at: [2.4, 6], w: 26, cd: 220, cost: 2, heavy: true }, frenzy: { at: [2, 6.3], w: quick ? 16 : 4, cd: 320, cost: 4 }, skitter: { at: [0, 3.2], w: 14, cd: 220, cost: 1, any: true },
  backhand: { at: [2, 6], w: 20, cd: 90, cost: 1, behind: true }, kick: { at: [0, 2.6], w: 22, cd: 90, cost: 1, behind: true },
});
export const MOVES = {
  1: beast(false), 2: beast(true),
  3: { glide: { at: [0, 4.6], w: 24, cd: 110, cost: 0, any: true, go: 0.3, for: 17 }, jab: { at: [5, 9], w: 24, cd: 40, cost: 1, any: true }, flail: { at: [4.8, 9], w: 22, cd: 130, cost: 3 }, yank: { at: [7.6, 14], w: 18, cd: 130, cost: 2, heavy: true, far: true, soft: 5 }, drop: { at: [0, 4.6], w: 16, cd: 200, cost: 2, heavy: true, any: true }, chain: { stretch: 1, at: [6.4, 13], w: 30, cd: 190, cost: 2, heavy: true, far: true, soft: 3 }, reel: { at: [0, 8.4], w: 30, cd: 90, cost: 1, behind: true } },
  4: { slash: { at: [4, 6.4], w: 24, cd: 36, cost: 1, any: true }, combo: { at: [3.8, 8.4], w: 22, cd: 130, cost: 3 }, blade_sweep: { at: [3.8, 8], w: 14, cd: 120, cost: 2 }, cleave: { at: [3.6, 8.2], w: 10, cd: 140, cost: 2, heavy: true }, cleave_late: { at: [3.6, 8.2], w: 9, cd: 190, cost: 2, heavy: true },
    pounce: { at: [8, 16.5], w: 20, cd: 130, cost: 2, heavy: true, far: true, soft: 4 }, pounce_late: { at: [8, 16.5], w: 11, cd: 200, cost: 2, heavy: true, far: true, soft: 4 }, whirl: { at: [0, 9.4], w: 9, cd: 380, cost: 3, any: true }, chain: { stretch: 0.5, at: [7.4, 14.5], w: 26, cd: 180, cost: 2, heavy: true, far: true, soft: 3 }, turn_cut: { at: [2, 8.4], w: 30, cd: 80, cost: 1, behind: true } },
};
// his temper: how long he thinks [from, to] ticks, how far he likes to be, how fast he walks and turns, breath before he must rest, and how likely a string goes on
export const TEMPER = {
  1: { think: [22, 54], ring: 7.5, turn: 4.5, breath: 7, rest: [54, 76], on: 0.55, lead: 0.55, stand: 0.45 }, 2: { think: [8, 30], ring: 8.5, turn: 7, breath: 9, rest: [44, 62], on: 0.72, lead: 0.75, stand: 0.15 },
  3: { think: [16, 44], ring: 9, turn: 5.5, breath: 7, rest: [50, 72], on: 0.6, lead: 0.7, stand: 0.4 }, 4: { think: [6, 26], ring: 6.5, turn: 8, breath: 10, rest: [40, 58], on: 0.8, lead: 0.95, stand: 0.35 },
};
for (const n of "1234") TEMPER[n].pace = (BODIES[n].acts.walk.pace ?? 2) / 20;          // exactly as fast as his feet: then they do not slide
const LOCK = { chain: 11, chain_held: 0 };
export const SONG = { 1: "music.qol.raining_blood", 2: "music.qol.blood_and_thunder", 3: "music.qol.repulsive", 4: "music.qol.through_silver" };
export const OFFERINGS = { pact: ["qol:dark_pact"], kippah: ["qol:kippa", "qol:qol_kippa"], mecca: ["qol:mecca_block"], communion: ["qol:communion"] };
const OFFER_NAME = { pact: "the Dark Pact", kippah: "the kippah", mecca: "the Mecca block", communion: "the Communion" };

export const fights = new Map();         // where -> fight
const rnd = (a, b) => a + Math.random() * (b - a), alive = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const cmd = (dim, c) => { try { return dim.runCommand(c); } catch (e) { warnOnce("humbaba-cmd", e); } };
const set = (e, k, v) => { try { e.setProperty(k, v); } catch (x) { warnOnce("humbaba-prop", x); } };
const say = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const sound = (f, id, at, pitch = 1, volume = 2) => { try { f.dim.playSound(id, at, { pitch, volume }); } catch {} };
const dust = (f, id, at) => { try { f.dim.spawnParticle(id, at); } catch {} };
const shake = (f, at, how, secs = 0.3, r = 26) => cmd(f.dim, `camerashake add @a[x=${at.x.toFixed(1)},y=${at.y.toFixed(1)},z=${at.z.toFixed(1)},r=${r}] ${how} ${secs} positional`);
const xyz = (v) => ({ x: v[0], y: v[1], z: v[2] });

// ---- the memory of the world: what lies on the fires of each tower, and whether he is dead there
const whole = () => { try { return JSON.parse(world.getDynamicProperty(KEY) ?? "{}"); } catch { return {}; } };
export const towerState = (id) => whole()[id] ?? { o: [] };
const keep = (id, v) => { try { world.setDynamicProperty(KEY, JSON.stringify({ ...whole(), [id]: v })); } catch (e) { warnOnce("humbaba-save", e); } };
const idOf = (s) => `${s.x},${s.z}`;

// ---- his body
const act = (f) => BODIES[f.ph].acts[f.act];
export function setAct(f, name) {
  const a = BODIES[f.ph].acts[name]; if (!a) { warnOnce("humbaba-act", name); return; }
  f.act = name; f.t = 0; f.hits = new Set(); f.said = new Set(); set(f.e, "qol:act", a.i);
}
/** Where the joints are now, in the world: 21 points, from the clip that plays and its tick. */
export function pose(f, t = f.t, loc = f.loc, yaw = f.yaw) {
  const a = act(f), j = a?.j; if (!j) return undefined;
  const rows = j.length / (JOINTS * 3); let k = (a.loop ? t % a.n : Math.min(t, a.n - 1)) / 2; k = Math.min(k, rows - 1); const i = Math.floor(k), w = k - i, r = Math.min(rows - 1, i + 1), c = Math.cos(yaw * Math.PI / 180), s = Math.sin(yaw * Math.PI / 180), out = [];
  const v = (row, q) => (j.charCodeAt(row * JOINTS * 3 + q) - 0x100) / 25 - 20;
  for (let q = 0; q < JOINTS * 3; q += 3) out.push(place(v(i, q) * (1 - w) + v(r, q) * w, v(i, q + 1) * (1 - w) + v(r, q + 1) * w, v(i, q + 2) * (1 - w) + v(r, q + 2) * w, loc, c, s));
  return out;
}
/** From the drawing (x to one side, front is -z) into the world. */
const place = (x, y, z, l, c, s) => [l.x - x * c + z * s, l.y + y, l.z - x * s - z * c];
export const at = (f, x, y, z) => xyz(place(x, y, z, f.loc, Math.cos(f.yaw * Math.PI / 180), Math.sin(f.yaw * Math.PI / 180)));
const solid = (dim, p) => { try { const b = dim.getBlock({ x: Math.floor(p.x), y: Math.floor(p.y), z: Math.floor(p.z) }); return !!b && !b.isAir && !b.isLiquid; } catch { return true; } };
/** One tick of going: vx, vz in blocks. The game moves him, so it looks smooth; if it does not obey, he is carried instead. */
function drive(f, vx, vz) {
  const e = f.e, b = f.base, out = Math.hypot(f.loc.x + vx - b.x, f.loc.z + vz - b.z);
  if (out > f.reach && out > Math.hypot(f.loc.x - b.x, f.loc.z - b.z)) { vx = vz = 0; }
  if (f.id) { const x = f.loc.x - b.x, z = f.loc.z - b.z, d = Math.hypot(x, z) || 1, n = Math.hypot(x + vx, z + vz); if (n < 1.6 && n < d) { const k = (vx * x + vz * z) / (d * d), tx = vx - x * k, tz = vz - z * k, t = Math.hypot(tx, tz), go = Math.hypot(vx, vz); if (t > 0.01) { vx = tx / t * go; vz = tz / t * go; } else { vx = -z / d * go; vz = x / d * go; } } }          // round his own post, not into it
  const v = Math.hypot(vx, vz);
  try {
    if (f.carried) {
      if (v > 0.001) { const to = { x: f.loc.x + vx, y: f.loc.y, z: f.loc.z + vz }, side = { x: to.x + Math.sign(vx) * 0.8, y: to.y + 1.2, z: to.z + Math.sign(vz) * 0.8 }; if (!solid(f.dim, side)) e.teleport(to, { rotation: { x: 0, y: f.yaw } }); else e.setRotation({ x: 0, y: f.yaw }); } else if (f.yaw !== f.shown) e.setRotation({ x: 0, y: f.yaw });
    } else {
      e.setRotation({ x: 0, y: f.yaw });
      if (v > 0.001 || f.moving) { const g = e.getVelocity(); e.clearVelocity(); e.applyImpulse({ x: vx, y: Math.min(0, g.y), z: vz }); }
    }
  } catch (x) { warnOnce("humbaba-drive", x); f.carried = true; }
  f.shown = f.yaw; f.moving = v > 0.001; f.want = (f.want ?? 0) + Math.hypot(vx, vz);
  if (f.want > 2) { const gone = Math.hypot(f.loc.x - (f.from?.x ?? f.loc.x), f.loc.z - (f.from?.z ?? f.loc.z)); if (f.from && gone < 0.3 && !f.carried && !solid(f.dim, { x: f.loc.x + Math.sign(vx) * 1.1, y: f.loc.y + 1.2, z: f.loc.z }) && !solid(f.dim, { x: f.loc.x, y: f.loc.y + 1.2, z: f.loc.z + Math.sign(vz) * 1.1 })) { if (++f.stuck >= 2) f.carried = true; } else f.stuck = 0; f.want = 0; f.from = { ...f.loc }; }
}
/** He aims at where you will be, not at where you are. Who keeps running in one circle is met; who turns back in time is not. */
const ahead = (f, p, ticks) => { const v = f.pace?.id === p.id ? f.pace : { x: 0, z: 0 }, k = ticks * TEMPER[f.ph].lead; return { x: p.location.x + v.x * k, z: p.location.z + v.z * k }; };
export function watch(f, p) { const l = p.location, w = f.pace; if (w?.id !== p.id) { f.pace = { id: p.id, x: 0, z: 0, l: { ...l } }; return; } const dx = l.x - w.l.x, dz = l.z - w.l.z, j = Math.hypot(dx, dz) > 1 ? 0 : 1; w.x += (dx * j - w.x) * 0.25; w.z += (dz * j - w.z) * 0.25; w.l = { ...l }; }
const facing = (f, p) => Math.atan2(-(p.x - f.loc.x), p.z - f.loc.z) * 180 / Math.PI;

// ---- lightning, always on the tick of what it does
export function bolt(f, p) {
  try { f.dim.spawnEntity("minecraft:lightning_bolt", p); } catch (e) { warnOnce("humbaba-bolt", e); }
  shake(f, p, 0.6, 0.5, 40);
  const x = Math.floor(p.x), y = Math.floor(p.y), z = Math.floor(p.z);
  for (const t of [1, 3, 8, 20]) later(f, t, () => cmd(f.dim, `fill ${x - 3} ${y - 2} ${z - 3} ${x + 3} ${y + 3} ${z + 3} air replace fire`));          // it must not burn the grove
}
function white(f, out = 0.6) { for (const p of around(f, 40)) { try { p.camera.fade({ fadeColor: { red: 1, green: 1, blue: 1 }, fadeTime: { fadeInTime: 0, holdTime: 0.08, fadeOutTime: out } }); } catch {} } }
const later = (f, ticks, fn) => f.q.push({ at: f.clock + ticks, fn });
export const around = (f, r) => { try { return world.getAllPlayers().filter((p) => p.dimension.id === f.dim.id && Math.hypot(p.location.x - f.base.x, p.location.z - f.base.z) < r && Math.abs(p.location.y - f.base.y) < 26); } catch { return []; } };
const health = (p) => { try { return p.getComponent("minecraft:health")?.currentValue ?? 0; } catch { return 0; } };
export const fair = (p) => { try { const m = String(p.getGameMode?.() ?? "survival").toLowerCase(); return m !== "creative" && m !== "spectator" && health(p) > 0; } catch { return true; } };

// ---- giving him a body, changing it
function body(f, ph, name, loc = f.loc) {
  const old = f.e; f.ph = ph; f.loc = { ...loc };
  f.e = f.dim.spawnEntity(BODIES[ph].id, loc); try { f.e.teleport(loc, { rotation: { x: 0, y: f.yaw } }); } catch {}
  if (old && alive(old)) { try { old.remove(); } catch {} }
  f.carried = f.carried ?? false; f.coat = undefined; f.stuck = 0; f.want = 0; f.from = undefined; setAct(f, name); return f.e;
}
const extra = (f, kind, name, loc, ticks) => { try { const e = f.dim.spawnEntity(BODIES[kind].id, loc); e.teleport(loc, { rotation: { x: 0, y: f.yaw } }); set(e, "qol:act", BODIES[kind].acts[name].i); f.more.push({ e, until: f.clock + ticks }); return e; } catch (x) { warnOnce("humbaba-extra", x); } };
export function start(dim, base, opts = {}) {
  const f = { dim, base, id: opts.id, yaw: opts.yaw ?? 0, loc: { ...base }, clock: 0, q: [], more: [], mem: {}, stage: "hung", reach: opts.reach ?? HOME_R, parts: {}, alone: 0, song: undefined, hurtBy: new Map(), back: 0, away: 0, shots: 0 };
  fights.set(opts.id ?? `here${dim.id}`, f); return f;
}
function drop(f) { for (const m of f.more) if (alive(m.e)) try { m.e.remove(); } catch {} if (alive(f.e)) try { f.e.remove(); } catch {} freeHeld(f); for (const [k, v] of fights) if (v === f) fights.delete(k); }

// ---- the post and the bones on it
const postFront = (f) => ({ x: f.base.x + -Math.sin(f.yaw * Math.PI / 180) * OUT, y: f.base.y, z: f.base.z + Math.cos(f.yaw * Math.PI / 180) * OUT });
/** Only blocks the game has: his post is raised with the wood it is made of, and gets a foot of stone stairs. */
export function raisePost(dim, b) {
  const x = Math.floor(b.x), y = Math.floor(b.y), z = Math.floor(b.z); let wood = "minecraft:dark_oak_log"; try { const t = dim.getBlock({ x, y: y + 2, z })?.typeId; if (/_log|_wood|_stem|hyphae/.test(t ?? "")) wood = t; } catch {}
  for (let i = 0; i < POST_HIGH; i++) try { const q = dim.getBlock({ x, y: y + i, z }); if (q && q.typeId !== wood) q.setType(wood); } catch (e) { warnOnce("humbaba-post", e); }
  for (const [dx, dz, w] of [[1, 0, 1], [-1, 0, 0], [0, 1, 3], [0, -1, 2]]) cmd(dim, `setblock ${x + dx} ${y} ${z + dz} polished_blackstone_brick_stairs ["weirdo_direction"=${w}]`);
  for (const [dx, dz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) cmd(dim, `setblock ${x + dx} ${y} ${z + dz} polished_blackstone_brick_slab`);
}
export function hang(f) {
  f.stage = "hung"; f.song = undefined; f.mem = {}; f.parts = {}; f.held = undefined; f.target = undefined; f.q = []; body(f, "0", "idle", postFront(f));
}
/** The four are given: an eye opens; he looks; and then the sky gives him his flesh back. */
export function wake(f) {
  if (f.stage !== "hung") return false;
  const p = around(f, 40)[0]; f.stage = "eye"; f.song = null; f.t = 0; setAct(f, "wake"); sound(f, "mob.warden.heartbeat", f.base, 0.6); for (const t of [22, 44, 62, 76, 86]) later(f, t, () => { sound(f, "mob.warden.heartbeat", f.base, 0.7 + t / 200); shake(f, f.base, 0.08, 0.2); });
  later(f, 92, () => {                                                             // THE FIRST BOLT: flesh
    const top = { x: f.base.x, y: f.base.y + POST_HIGH, z: f.base.z }; bolt(f, top); white(f, 0.9); f.song = SONG[1]; body(f, "1", "break_free", postFront(f)); f.stage = "change"; f.road = 1; sound(f, "mob.ravager.roar", f.base, 0.6, 4);
  });
  if (p) say(p, "§e§oIt sees you."); return true;
}
function ready(f) { f.stage = "fight"; f.mode = "think"; f.wait = 24; f.mem = { breath: TEMPER[f.ph].breath, broken: new Set() }; f.parts = {}; f.back = f.away = f.shots = 0; setAct(f, "idle"); }

/** His health is spent. Each body ends in its own way, and each end has its bolt. */
export function change(f) {
  freeHeld(f); f.stage = "change"; f.mode = undefined; f.q = []; const here = () => ({ ...f.loc }), up = () => ({ x: f.loc.x, y: f.loc.y + 4, z: f.loc.z });
  if (f.ph === "1") {                                                              // THE SECOND BOLT: in the very picture in which the skin goes
    setAct(f, "burst"); const s = 64;
    later(f, s, () => { bolt(f, up()); white(f, 0.7); f.song = SONG[2]; extra(f, "skin", "idle", here(), 48); body(f, "2", "opened"); sound(f, "mob.slime.squish", f.loc, 0.5, 4); sound(f, "random.explode", f.loc, 0.7, 3); gore(f, f.loc, 3, 6); push(f, 7, 1.1); later(f, BODIES[2].acts.opened.n, () => { setAct(f, "roar"); later(f, BODIES[2].acts.roar.n, () => ready(f)); }); });
  } else if (f.ph === "2" || f.ph === "3") {                                       // THE THIRD AND THE FOURTH: he falls apart
    const next = f.ph === "2" ? "3" : "4", n = BODIES[f.ph].acts.fall_apart.n;
    bolt(f, up()); white(f, 0.5); f.song = null; setAct(f, "fall_apart"); sound(f, "mob.skeleton.death", f.loc, 0.5, 4); for (const t of [14, 20, 26, 33, 41]) later(f, t, () => sound(f, "land.bone_block", f.loc, 0.6 + Math.random() * 0.4, 2));
    later(f, n + 16, () => {
      f.song = SONG[next]; const old = f.e; set(old, "qol:act", BODIES[f.ph].acts.sink.i); f.e = undefined; f.more.push({ e: old, until: f.clock + 27 }); f.ph = next; sound(f, "mob.warden.dig", f.loc, 0.5, 3);
      later(f, next === "3" ? 6 : 24, () => { body(f, next, next === "3" ? "gather" : "rise"); const a = act(f); later(f, a.n, () => { if (next === "3") { setAct(f, "roar"); later(f, BODIES[3].acts.roar.n, () => ready(f)); } else ready(f); }); });
    });
  } else {                                                                         // whole, and undone
    f.stage = "dying"; f.song = null; const d = BODIES.dying.acts.idle.n, e = BODIES.erased.acts.idle; body(f, "dying", "idle"); sound(f, "mob.warden.death", f.loc, 0.6, 4); shake(f, f.loc, 0.3, 0.6);
    later(f, d, () => body(f, "erased", "idle"));
    later(f, d + e.n, () => { body(f, "remains", "idle"); });
    later(f, d + e.n + 50, () => {                                                 // THE LAST BOLT: two things to pick up
      const spots = [["hilt", "qol:broken_hilt"], ["eye", "qol:humbaba_eye"]].map(([k, item]) => { const v = BODIES.remains[k]; return [at(f, v[0], v[1] + 0.2, v[2]), item]; }), mid = { x: (spots[0][0].x + spots[1][0].x) / 2, y: f.loc.y, z: (spots[0][0].z + spots[1][0].z) / 2 };
      bolt(f, mid); white(f, 0.8);
      for (const [p, item] of spots) { dust(f, "qol:gore", p); try { const it = f.dim.spawnItem(new ItemStack(item, 1), p); it.clearVelocity?.(); it.applyImpulse?.({ x: 0, y: 0.25, z: 0 }); } catch (x) { warnOnce("humbaba-drop", x); } }
      if (f.id) keep(f.id, { ...towerState(f.id), dead: 1 });
      for (const p of around(f, 60)) { try { p.onScreenDisplay.setTitle("§4Humbaba is no more", { fadeInDuration: 10, stayDuration: 70, fadeOutDuration: 30 }); } catch {} }
      f.song = undefined; f.stage = "over"; later(f, 60, () => drop(f));
    });
  }
}
const gore = (f, p, h, n) => { for (let i = 0; i < n; i++) dust(f, "qol:gore", { x: p.x + rnd(-1.2, 1.2), y: p.y + h + rnd(-1.5, 1.5), z: p.z + rnd(-1.2, 1.2) }); };
function push(f, r, k) { for (const p of around(f, 40)) { const dx = p.location.x - f.loc.x, dz = p.location.z - f.loc.z, d = Math.hypot(dx, dz) || 1; if (d < r) try { p.applyKnockback({ x: dx / d * k, z: dz / d * k }, 0.35); } catch {} } }

// ---- thinking
export function see(f, p) {
  const l = p.location, dx = l.x - f.loc.x, dz = l.z - f.loc.z, d = Math.hypot(dx, dz), a = angle(f.yaw, facing(f, l));
  return { d, a, behind: Math.abs(a) > 115 && f.back > 22, up: l.y - f.loc.y, away: f.away > 60 || f.shots >= 3 };
}
function pickTarget(f) {
  const all = around(f, 44).filter(fair); if (!all.length) return undefined;
  if (f.target && f.clock < f.until) { const p = all.find((q) => q.id === f.target); if (p) return p; }
  const score = (p) => (f.hurtBy.get(p.id) ?? 0) * 0.4 - Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z) + rnd(0, 5), best = all.sort((a, b) => score(b) - score(a))[0];
  f.target = best.id; f.until = f.clock + rnd(160, 320); f.hurtBy.clear(); return best;
}
export function begin(f, name) {
  const m = MOVES[f.ph][name]; note(f.mem, name, m, f.clock);
  if (m.go) { f.mode = "glide"; f.move = name; f.t = 0; f.side = Math.random() < 0.5 ? 1 : -1; setAct(f, "walk"); sound(f, "mob.slime.squish", f.loc, 0.4, 3); return; }          // the shadow under him runs, and he is taken along
  f.mode = "act"; f.move = name; f.landed = false; f.k = 1; f.locked = false; f.chainOf = 0; setAct(f, name);
  sound(f, m.heavy ? "mob.ravager.roar" : "mob.hoglin.angry", f.loc, f.ph === "4" ? 0.55 : 0.8 + Math.random() * 0.2, 2);
}
function think(f, p) {
  const T = TEMPER[f.ph], s = see(f, p), m = f.mem;
  if (m.breath <= 0) { m.breath = T.breath; f.wait = Math.round(rnd(...T.rest)); f.tired = true; f.drift = 0; }
  if (--f.wait > 0) return stroll(f, p, s, T);
  f.tired = false;
  const w = weights(MOVES[f.ph], s, m, f.clock); if (s.up > 3.4) for (const k of Object.keys(w)) if (!MOVES[f.ph][k].far) delete w[k];         // flying, or on a pillar: the chain, the leap, or nothing
  const best = Math.max(0, ...Object.values(w));                                  // only things he has just done, or that would hardly reach: then he walks instead of repeating himself
  if (best < 1.6 && (f.dull = (f.dull ?? 0) + 1) < 5) { f.wait = 9; return stroll(f, p, s, T, s.d > T.ring); } f.dull = 0;
  const name = draw(w);
  if (!name) { f.wait = 6; f.go = 30; return stroll(f, p, s, T, true); }
  if (!MOVES[f.ph][name].behind && Math.abs(s.a) > 28) { f.wait = 1; f.yaw = turn(f.yaw, facing(f, p.location), T.turn); return drive(f, 0, 0); }          // first he turns to you
  begin(f, name);
}
/** Away from you and round to one side, eyes on you, and then at once the next thing: distance is what the long arm needs. */
function glide(f, p) {
  const m = MOVES[f.ph][f.move], a = Math.atan2(f.loc.z - p.location.z, f.loc.x - p.location.x), out = Math.hypot(f.loc.x - f.base.x, f.loc.z - f.base.z), home = Math.atan2(f.base.z - f.loc.z, f.base.x - f.loc.x);
  const way = out > f.reach - 5 ? home : a + f.side * 0.6, v = m.go * Math.min(1, (f.t + 1) / 4, (m.for - f.t) / 5); f.yaw = turn(f.yaw, facing(f, p.location), TEMPER[f.ph].turn); drive(f, Math.cos(way) * v, Math.sin(way) * v); if (f.t % 4 === 0) dust(f, "qol:violet", { x: f.loc.x, y: f.loc.y + 0.3, z: f.loc.z });
  if (++f.t < m.for) return; const s = see(f, p), far = Object.fromEntries(Object.entries(MOVES[f.ph]).filter(([, q]) => q.at[0] >= 4).map(([k, q]) => [k, { ...q, soft: 5 }])), n = Math.abs(s.a) < 50 && draw(weights(far, { ...s, behind: false }, f.mem, f.clock));
  if (n) begin(f, n); else { f.mode = "think"; f.wait = 3; f.drift = undefined; setAct(f, "idle"); }
}
/** Between two moves: he circles, sways, looks. This is when he can be hurt. */
function stroll(f, p, s, T, close) {
  if (f.drift === undefined || --f.driftFor <= 0) { f.drift = f.tired || Math.random() < T.stand ? 0 : Math.random() < 0.5 ? 1 : -1; f.driftFor = Math.round(rnd(16, 44)); }
  const want = facing(f, p.location); let vx = 0, vz = 0;
  if (!f.tired) {
    const dx = (p.location.x - f.loc.x) / (s.d || 1), dz = (p.location.z - f.loc.z) / (s.d || 1), near = Math.max(-0.7, Math.min(1, (s.d - (close ? 5 : T.ring)) / 2.5)), side = close ? 0 : f.drift * 0.8, go = Math.abs(near) > 0.35 || side;
    if (go) { const x = dx * near - dz * side, z = dz * near + dx * side, n = Math.hypot(x, z) || 1; const v = T.pace * (s.d > 13 ? 1.5 : 1); vx = x / n * v; vz = z / n * v; }
  }
  const moves = Math.hypot(vx, vz) > 0.01, way = moves ? Math.atan2(-vx, vz) * 180 / Math.PI : want, head = moves && !close ? want + Math.max(-55, Math.min(55, angle(want, way))) * (Math.abs(angle(want, way)) > 110 ? 0 : 0.8) : want;
  f.yaw = turn(f.yaw, head, T.turn * (f.tired ? 0.3 : 0.8)); drive(f, vx, vz); const a = moves ? "walk" : "idle"; if (f.act !== a) setAct(f, a);
}

// ---- a move, tick by tick
const strikesOf = (f) => (f.ph === "4" && f.act === "whirl" ? [[44, 92, "blade", 9]] : f.act === "drop" || f.act === "grab" ? [] : act(f).hit ?? []);
export function playMove(f, p) {
  const a = act(f), T = TEMPER[f.ph], S = strikesOf(f), t = f.t, m = MOVES[f.ph][f.move], first = S.find(([, b]) => t <= b), lock = LOCK[f.act] ?? 5;
  let dx = 0, dz = 0;
  if (p && !f.held) {                                                              // he turns with you until shortly before he strikes; then what is thrown is thrown
    const until = f.act === "chain" ? a.n - lock : first ? first[0] - lock : -1;
    if (m?.behind) {                                                               // his arm comes round over his right: the body goes with it, and he makes himself room
      if (f.act !== "kick" && t > 8 && t <= first?.[1]) { f.yaw -= 2.4; const x = f.loc.x - p.location.x, z = f.loc.z - p.location.z, d = Math.hypot(x, z) || 1; if (d < (f.ph < "3" ? 4.8 : 6.2) && t < first[0]) { dx = x / d * 0.13; dz = z / d * 0.13; } }
    } else if (t < until) f.yaw = turn(f.yaw, facing(f, ahead(f, p, Math.min(14, (first ? (first[0] + first[1]) / 2 : a.n + 1) - t))), T.turn * (S.indexOf(first) > 0 ? 0.55 : 1));
    if (a.road && t <= Math.max(0, until) && a.road[a.n - 1] > 1) { const d = Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z); f.k = Math.max(0.25, Math.min(1.45, (d - (f.ph === "4" ? 6 : f.ph === "3" ? 7.4 : 5.2)) / a.road[a.n - 1])); }          // a leap ends where you were, not always equally far
  }
  if (a.road && t > 0) { const go = (a.road[Math.min(t, a.n - 1)] - a.road[Math.min(t - 1, a.n - 1)]) * f.k, r = f.yaw * Math.PI / 180; dx = -Math.sin(r) * go; dz = Math.cos(r) * go; }
  drive(f, dx, dz);
  S.forEach((s, i) => { if (t >= s[0] && t <= s[1]) bite(f, s, i); else if (t === s[1] + 1) landed(f, s); });
  for (const e of a.ev ?? []) if (e[0] === t && !f.said.has(e)) { f.said.add(e); happens(f, e[1], e[2]); }
  if (f.held) holdOn(f, a);
  if (f.act === "grab" && t >= 43) seize(f);
  if (a.links?.includes(t) && f.stage === "fight" && linked(f, p, m)) return;
  if (++f.t >= a.n) endMove(f, p, m);
}
/** At a link the string goes on, or not. Who has stepped away is not followed by blows into the air; who stays may meet another move than the one he expects. */
function linked(f, p, m) {
  if (!p) return false; const s = see(f, p), T = TEMPER[f.ph];
  if (s.d < 9.2 && Math.random() < T.on) {
    if ((f.ph === "2" || f.ph === "4") && f.chainOf < 2 && Math.random() < 0.3) { const w = weights(MOVES[f.ph], s, f.mem, f.clock); delete w[f.move]; for (const k of Object.keys(w)) if (MOVES[f.ph][k].heavy && f.ph === "2") delete w[k]; const n = draw(w); if (n) { const c = f.chainOf + 1; begin(f, n); f.chainOf = c; return true; } }
    return false;
  }
  if (act(f).n - f.t < 24) return false;
  rest(f, 8); return true;
}
function rest(f, more = 0) { const T = TEMPER[f.ph]; f.mode = "think"; f.held = undefined; f.wait = Math.round(rnd(...T.think)) + more; f.drift = undefined; setAct(f, "idle"); }
function endMove(f, p, m) {
  if (f.act === "grab") { const v = f.caught; f.caught = undefined; if (v) { f.held = v; v.from = undefined; f.landed = true; setAct(f, weak(v.p) ? "grab_head" : "grab_bites"); } else setAct(f, "grab_empty"); return; }
  if (f.act === "chain") {                                                         // the hand opens: who still stands on the line is caught
    const far = BODIES[f.ph].acts.chain_held.held[8], reach = -far[2]; let v;
    for (const q of around(f, 40).filter(fair)) { const s = see(f, q), r = s.a * Math.PI / 180, on = Math.cos(r) * s.d, off = Math.abs(Math.sin(r) * s.d); if (off < 1.25 && on > reach - 5 && on < reach + 3 && s.up < 16 && (!v || on < v.on)) v = { q, on }; }
    f.landed = !!v; if (v) { f.coming = { p: v.q }; setAct(f, weak(v.q) ? "chain_head" : "chain_held"); } else setAct(f, "chain_floor"); return;
  }
  if (f.act === "skitter" && Math.random() < 0.6) { const n = f.ph === "2" ? "lunge" : "lunge_late"; begin(f, n); return; }          // it leaves in order to come back
  if (m?.far && !f.landed && p && f.mem.breath > 0) { const d = see(f, p); if (d.away && d.d > 9) { freeHeld(f); rest(f); f.wait = 5; return; } }          // fell short of a shooter: up and after him, no pause for thought
  freeHeld(f); rest(f, (m?.heavy && !f.landed ? 16 : 0) + (f.landed ? 0 : 5));
}
const weak = (p) => health(p) <= 8;          // four hearts or less when he has you: then it is the head
const hitBox = (p) => { const l = p.location, h = p.isSneaking ? 1.3 : 1.65; return [[l.x, l.y + 0.2, l.z], [l.x, l.y + h, l.z]]; };
export function harm(f, p, n, dir, up = 0.25, force = 0.5) {
  try { if (p.applyDamage(n * HARM * (f.weakArm ? 0.75 : 1), { cause: "entityAttack", damagingEntity: f.e }) === false) return false; } catch (e) { warnOnce("humbaba-harm", e); return false; }
  if (dir) { const d = Math.hypot(dir.x, dir.z) || 1; try { p.applyKnockback({ x: dir.x / d * force, z: dir.z / d * force }, up); } catch {} }
  const l = p.location; dust(f, "qol:gore", { x: l.x, y: l.y + 1.2, z: l.z }); sound(f, "mob.ravager.bite", l, 0.8); return true;
}
/** The limb itself, swept from the last tick to this one, against each player's body. What does not touch does not hurt. */
export function bite(f, [, , limb, power], i) {
  const now = pose(f), was = pose(f, Math.max(0, f.t - 1), f.before ?? f.loc, f.yawBefore ?? f.yaw); if (!now) return;
  for (const p of around(f, 40)) {
    if (!fair(p) || f.hits.has(`${i}:${p.id}`) || p.id === f.held?.p.id) continue;
    const [a, b] = hitBox(p); let best;
    for (const [j, k, r] of LIMB[limb]) for (let s = 0; s <= 3; s++) { const q = nearest(mix(was[j], now[j], s / 3), mix(was[k], now[k], s / 3), a, b); if (q.d < r + 0.34 && (!best || q.d < best.d)) best = { d: q.d, k }; }
    if (!best) continue;
    const e = LIMB[limb][LIMB[limb].length - 1][1], dir = { x: now[e][0] - was[e][0], z: now[e][2] - was[e][2] };
    if (harm(f, p, power, Math.hypot(dir.x, dir.z) > 0.2 ? dir : { x: p.location.x - f.loc.x, z: p.location.z - f.loc.z }, 0.2 + power * 0.018, 0.3 + power * 0.05)) { f.landed = true; f.hits.add(`${i}:${p.id}`); if (f.act === "whirl") later(f, 14, () => f.hits.delete(`${i}:${p.id}`)); }
  }
}
/** Where a heavy limb comes down the floor answers: a shock to those who stand beside it. */
function landed(f, [, , limb, power]) {
  const now = pose(f), e = LIMB[limb][LIMB[limb].length - 1][1], q = now?.[e]; if (!q || power < 9 || q[1] > f.loc.y + 1.6) return; slam(f, xyz(q), 2.6, power * 0.35);
}
function slam(f, q, r, power) {
  q.y = f.loc.y + 0.1; sound(f, "mace.heavy_smash_ground", q, 0.7, 3); shake(f, q, 0.35, 0.35); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283; dust(f, "qol:dust_ring", { x: q.x + Math.cos(a) * r * 0.5, y: q.y + 0.2, z: q.z + Math.sin(a) * r * 0.5 }); }
  for (const p of around(f, 40)) { const l = p.location, d = Math.hypot(l.x - q.x, l.z - q.z); if (d < r && l.y - q.y < 0.7 && fair(p) && ![...f.hits].some((h) => h.endsWith(p.id))) { if (harm(f, p, power * (1 - d / r * 0.5), { x: l.x - q.x, z: l.z - q.z }, 0.4, 0.45)) f.landed = true; } }
}
function happens(f, what, power) {
  const l = f.loc;
  if (what === "crash") return slam(f, { ...l }, 4.6, 12);
  if (what === "roar") { sound(f, "mob.warden.roar", l, f.ph === "4" ? 0.6 : 0.85, 5); shake(f, l, 0.4, 1.1, 34); push(f, 5, 0.9); return; }
  if (what === "jerk") return sound(f, "hit.chain", l, 0.5);
  if (what === "sword_flies") return sound(f, "item.trident.throw", l, 0.6, 3);
  if (what === "in_the_ground" || what === "in_the_victim") { const q = pose(f)?.[20]; if (q) { sound(f, "item.trident.hit_ground", xyz(q), 0.6, 3); dust(f, "qol:dust_ring", xyz(q)); } return; }
  if (what === "sword_in_hand" || what === "torn_out") return sound(f, "item.trident.return", l, 0.6, 2);
  if (what === "slam") { const v = f.held; if (v) { slam(f, { ...v.p.location }, 2, 3); harm(f, v.p, 9, undefined); } return; }
  if (what === "bite") { const v = f.held; if (v) harm(f, v.p, (power ?? 3) * 1.1, undefined); return; }
  if (what === "head_off") { const v = f.held; if (v) { gore(f, v.p.location, 1.6, 8); sound(f, "mob.ravager.bite", v.p.location, 0.5, 4); const q = v.p; freeHeld(f); try { q.applyDamage(1000, { cause: "entityAttack", damagingEntity: f.e }); } catch {} } return; }
  if (what === "thrown" || what === "let_go" || what === "body_dropped") { const v = f.held; if (v) { freeHeld(f); const r = f.yaw * Math.PI / 180, k = what === "thrown" ? 1.5 : 0.5; try { v.p.applyKnockback({ x: -Math.sin(r + 0.6) * k, z: Math.cos(r + 0.6) * k }, what === "thrown" ? 0.6 : 0.2); } catch {} } return; }
  if (what === "heave" || what === "foot" || what === "hand_down" || what === "sword_down") { sound(f, "mob.ravager.step", l, 0.5, 3); shake(f, l, 0.18, 0.25); return; }
  if (what === "lands" || what === "off_the_post") { slam(f, { ...l }, 3, 0); return; }
  if (what === "crack") return sound(f, "mob.zombie.woodbreak", l, 0.7, 1.5);
}
// ---- caught
function seize(f) {
  if (f.caught) return; const s = BODIES[f.ph].acts.grab_bites.held[0], q = at(f, ...s), z = at(f, s[0] * 0.4, s[1], s[2] * 0.45), A = [q.x, 0, q.z], B = [z.x, 0, z.z];
  for (const p of around(f, 40)) if (fair(p) && nearest(A, B, [p.location.x, 0, p.location.z], [p.location.x, 0, p.location.z]).d < 1.35 && Math.abs(p.location.y - q.y) < 1.8) { f.caught = { p }; harm(f, p, 2, undefined); return; }
}
function holdOn(f, a) {
  const v = f.held, h = a.held; if (!h) return;
  if (!alive(v.p) || health(v.p) <= 0 || v.p.dimension.id !== f.dim.id) { f.held = undefined; return; }
  const q = at(f, ...h[Math.min(f.t, h.length - 1)]), l = v.p.location; v.from ??= { ...l, t: f.t }; const w = Math.min(1, (f.t - v.from.t + 1) / 6), to = { x: v.from.x + (q.x - v.from.x) * w, y: v.from.y + (q.y - v.from.y) * w, z: v.from.z + (q.z - v.from.z) * w };
  try { if (solid(f.dim, { x: to.x, y: to.y + 0.4, z: to.z })) to.y = Math.max(to.y, f.loc.y); v.p.teleport(to, { keepVelocity: false }); v.p.clearVelocity?.(); } catch (e) { warnOnce("humbaba-hold", e); }
}
function freeHeld(f) { const v = f.held; f.held = undefined; f.caught = undefined; f.coming = undefined; if (v && alive(v.p)) try { v.p.addEffect("slow_falling", 30, { showParticles: false }); } catch {} }

// ---- being struck. The game knows one upright box; the script knows every limb
export function limbUnder(f, from, dir, reach) {
  const J = pose(f), end = [from[0] + dir[0] * reach, from[1] + dir[1] * reach, from[2] + dir[2] * reach]; let best; if (!J) return undefined;
  for (const [a, b, r, part] of FLESH) { if (GONE[f.ph]?.has(part)) continue; const q = nearest(from, end, J[a], J[b]); if (q.d < r && (!best || q.s < best.s)) best = { part, s: q.s, p: mix(from, end, q.s) }; }
  return best;
}
const EDGE = { wooden_sword: 5, golden_sword: 5, stone_sword: 6, copper_sword: 6, iron_sword: 7, diamond_sword: 8, netherite_sword: 9, wooden_axe: 4, golden_axe: 4, stone_axe: 5, copper_axe: 5, iron_axe: 6, diamond_axe: 7, netherite_axe: 8, trident: 9, mace: 6 };
export function sharp(item) {
  if (!item) return 1; const id = item.typeId.replace("minecraft:", ""), n = { "qol:gilgamesh_chainsword": 10, "qol:chainsword_eyed": 10, "qol:chainsword_glimmer": 10, "qol:chainsword_awake": 15 }[item.typeId] ?? EDGE[id] ?? 1; let s = 0; try { s = item.getComponent("minecraft:enchantable")?.getEnchantment("sharpness")?.level ?? 0; } catch {}
  return n + s * 1.25;
}
/** So much of a limb's share of his health, and it gives way: he staggers, and what that limb does is weaker until the next body. */
export function wound(f, part, n, p) {
  if (f.stage !== "fight" || !part || part === "trunk") return; const v = (f.parts[part] ?? 0) + n; f.parts[part] = v;
  if (v < BODIES[f.ph].health * (part === "head" ? 0.27 : 0.23) || f.mem.broken.has(part) || f.held || f.clock < (f.mem.steady ?? 0)) return;
  f.mem.broken.add(part); f.mem.steady = f.clock + 360; f.weakArm = f.mem.broken.has("armR"); f.mode = "act"; f.move = undefined; f.landed = true; setAct(f, "stagger"); f.mem.breath = 0; sound(f, "mob.zombie.woodbreak", f.loc, 0.5, 4); gore(f, p ?? { x: f.loc.x, y: f.loc.y + 2, z: f.loc.z }, 0, 7); shake(f, f.loc, 0.25, 0.4);
}
const eye = (p) => { const h = p.getHeadLocation(); return [h.x, h.y, h.z]; }, look = (p) => { const v = p.getViewDirection(); return [v.x, v.y, v.z]; };
export function onStruck(e) {
  const f = [...fights.values()].find((q) => alive(q.e) && q.e.id === e.hitEntity?.id), p = e.damagingEntity; if (!f || p?.typeId !== "minecraft:player") return;
  (f.struck ??= new Map()).set(p.id, system.currentTick); const item = held(p), q = limbUnder(f, eye(p), look(p), 6), n = sharp(item); f.hurtBy.set(p.id, (f.hurtBy.get(p.id) ?? 0) + n);
  if (q) { dust(f, "qol:gore", xyz(q.p)); wound(f, q.part, n, xyz(q.p)); }
}
const held = (p) => { try { return p.getComponent("minecraft:equippable")?.getEquipment("Mainhand"); } catch { return undefined; } };
/** A swing the game thinks went through the air: did it meet an arm, a leg, the head? */
export function onSwing(e) {
  const p = e.player; if (e.swingSource && !["Attack", "Mine", "None"].includes(e.swingSource)) return; const t = system.currentTick;
  for (const f of fights.values()) {
    if (f.stage !== "fight" || !alive(f.e) || p.dimension.id !== f.dim.id) continue; const from = eye(p), dir = look(p), q = limbUnder(f, from, dir, HAND); if (!q) continue;
    system.runTimeout(() => { try {
      if (!alive(f.e) || Math.abs((f.struck?.get(p.id) ?? -99) - t) <= 2 || t - ((f.swung ??= new Map()).get(p.id) ?? -99) < 9) return; f.swung.set(p.id, t);
      const n = sharp(held(p)); if (f.e.applyDamage(n, { cause: "entityAttack", damagingEntity: p }) === false) return; f.hurtBy.set(p.id, (f.hurtBy.get(p.id) ?? 0) + n); dust(f, "qol:gore", xyz(q.p)); sound(f, "hit.bone_block", xyz(q.p), 0.8); wound(f, q.part, n, xyz(q.p));
    } catch (x) { warnOnce("humbaba-swing", x); } }, 1);
  }
}

/** The thrown chainsword sticks in the limb it meets, and stays in that limb. */
export function limbAt(dim, l) {
  for (const f of fights.values()) { if (f.stage !== "fight" || f.dim.id !== dim.id || !alive(f.e) || Math.hypot(l.x - f.loc.x, l.z - f.loc.z) > 11) continue; const J = pose(f), q = [l.x, l.y, l.z];
    for (const [a, b, r, part] of FLESH) { if (GONE[f.ph]?.has(part)) continue; const n = nearest(q, q, J[a], J[b]); if (n.d < r + 0.3) return { e: f.e, where: () => { const K = pose(f); return K ? xyz(mix(K[a], K[b], n.t)) : undefined; }, struck: (h, p, at) => { f.hurtBy.set(p.id, (f.hurtBy.get(p.id) ?? 0) + h); dust(f, "qol:gore", at); wound(f, part, h, at); } }; } }
}
// ---- one tick of one fight
export function step(f) {
  f.clock++;
  for (let i = f.q.length - 1; i >= 0; i--) if (f.q[i] && f.q[i].at <= f.clock) { const { fn } = f.q.splice(i, 1)[0]; try { fn(); } catch (e) { warnOnce("humbaba-later", e); } }
  f.more = f.more.filter((m) => { if (f.clock < m.until && alive(m.e)) return true; try { if (alive(m.e)) m.e.remove(); } catch {} return false; });
  if (f.stage === "over") return;
  if (!f.e && f.stage === "change") return;
  if (!alive(f.e)) { if (f.clock > 2) drop(f); return; }
  f.before = f.loc; f.yawBefore = f.yaw; f.loc = { ...f.e.location };
  const a = act(f); if (a.coat) { let c = a.coat[0][1]; for (const [t, n] of a.coat) if (f.t >= t) c = n; if (c !== f.coat) { f.coat = c; set(f.e, "qol:coat", c); } }
  if (f.stage === "hung" || f.stage === "eye" || f.stage === "dying") { f.t++; if (f.stage === "eye") return; if (f.stage === "dying") return; return; }
  if (f.stage === "change") {
    if (f.act === "break_free") { playMove(f, undefined); if (f.act !== "break_free") ready(f); return; }
    drive(f, 0, 0); for (const e of a.ev ?? []) if (e[0] === f.t) happens(f, e[1], e[2]); f.t++; return;
  }
  // ---- the fight itself
  const p = pickTarget(f);
  if (!p) { if (++f.alone > 100) lost(f); } else f.alone = 0;
  let spent = false; try { spent = f.e.getProperty("qol:beaten") === true; } catch {}
  if (spent) return change(f);
  if (p) { watch(f, p); const s = see(f, p); f.back = Math.abs(s.a) > 115 && s.d < 6 ? f.back + 1 : Math.max(0, f.back - 2); f.away = s.d > 12.5 ? f.away + 1 : 0; if (f.clock % 60 === 0) f.shots = Math.max(0, f.shots - 1); }
  if (f.coming && f.t >= 8) { const v = f.coming; f.coming = undefined; if (alive(v.p) && fair(v.p)) { f.held = { p: v.p }; harm(f, v.p, 3, undefined); } }
  if (f.mode === "glide" && p) glide(f, p); else if (f.mode === "act") playMove(f, p); else if (p) { think(f, p); if (f.mode === "think") f.t++; } else { drive(f, 0, 0); if (f.act !== "idle") setAct(f, "idle"); f.t++; }
  if (f.act === "stagger" && f.mode === "act" && f.t >= act(f).n) rest(f, 26);
}
/** Nobody left to kill: back on the post. What was offered stays offered. */
export function lost(f) {
  freeHeld(f); if (!f.id) return drop(f); for (const p of around(f, 90)) say(p, "§8§oHe hangs again, and waits."); f.loc = { ...f.base }; hang(f);
}

// ---- the summit
const spots = (s) => [[5, 0], [-5, 0], [0, 5], [0, -5]].map(([a, b]) => ({ x: s.x + a, y: ARENA_Y + 1, z: s.z + b }));
export function summitTick() {
  for (const s of babelSites()) {
    if (s.st !== "done") continue; const id = idOf(s), st = towerState(id); if (st.dead) continue;
    const dim = world.getDimension("overworld"), base = { x: s.x + 0.5, y: ARENA_Y + 1, z: s.z + 0.5 }, close = world.getAllPlayers().filter((p) => p.dimension.id === dim.id && Math.hypot(p.location.x - s.x, p.location.z - s.z) < SEEN && p.location.y > ARENA_Y - 24);
    const f = fights.get(id); if (!close.length) { if (f && f.stage === "hung") drop(f); continue; }
    if (f) continue;
    try { if (!dim.getBlock({ x: s.x, y: ARENA_Y, z: s.z })) continue; } catch { continue; }
    for (const e of dim.getEntities({ families: [FAMILY], location: base, maxDistance: 60 })) try { e.remove(); } catch {}          // left over from a world that was closed in the middle
    let top; try { top = dim.getBlock({ x: s.x, y: ARENA_Y + POST_HIGH, z: s.z }); } catch {}
    if (top?.isAir) { raisePost(dim, { x: s.x, y: ARENA_Y + 1, z: s.z }); for (const o of st.o) cmd(dim, `setblock ${o.x} ${ARENA_Y + 1} ${o.z} campfire ["extinguished"=false]`); }          // new, or a tower that was rebuilt: what was given still burns
    const l = close[0].location, yaw = Math.round(Math.atan2(-(l.x - s.x), l.z - s.z) * 2 / Math.PI) * 90; hang(start(dim, base, { id, yaw }));
  }
}
const kindOf = (id) => Object.keys(OFFERINGS).find((k) => OFFERINGS[k].some((q) => id === q || id === `${q}_b` || id === `${q}_c`));
/** Something is laid on a fire of the summit. Returns what happened. */
export function offer(player, site, spot, typeId) {
  const id = idOf(site), st = towerState(id), f = fights.get(id), k = kindOf(typeId ?? "");
  if (st.dead) return "dead"; if (st.o.length >= 4) return f?.stage === "hung" ? (wake(f), "wake") : "no";
  if (!k) { say(player, "§7§oThe fire is cold. It wants something holy, or something that is not."); return "no"; }
  if (st.o.some((q) => q.k === k)) { say(player, `§7§o${OFFER_NAME[k][0].toUpperCase()}${OFFER_NAME[k].slice(1)} has been given already.`); return "again"; }
  if (st.o.some((q) => q.x === spot.x && q.z === spot.z)) { say(player, "§7§oThis fire burns already."); return "burns"; }
  try { if (String(player.getGameMode?.()).toLowerCase() !== "creative") { const c = player.getComponent("minecraft:inventory").container, i = player.selectedSlotIndex, it = c.getItem(i); if (it.amount > 1) { it.amount--; c.setItem(i, it); } else c.setItem(i, undefined); } } catch (e) { warnOnce("humbaba-take", e); }
  const o = [...st.o, { k, x: spot.x, z: spot.z }]; keep(id, { ...st, o }); const g = f ?? { dim: player.dimension, q: [], clock: 0 };
  bolt(g, { x: spot.x + 0.5, y: spot.y, z: spot.z + 0.5 }); cmd(player.dimension, `setblock ${spot.x} ${spot.y} ${spot.z} campfire ["extinguished"=false]`);
  if (o.length === 4 && f) later(f, 50, () => wake(f)); else say(player, `§6§o${o.length} of 4.`); return "given";
}
export function onUse(e) {
  const b = e.block; if (!b || Math.abs(b.y - ARENA_Y - 5) > 12) return; const s = babelSites().find((q) => Math.abs(q.x - b.x) <= 6 && Math.abs(q.z - b.z) <= 6); if (!s || e.isFirstEvent === false) return;
  const id = idOf(s), st = towerState(id), fire = spots(s).find((q) => q.x === b.x && q.z === b.z && q.y === b.y), post = b.x === s.x && b.z === s.z;
  if (fire && !st.dead) { e.cancel = true; const it = e.itemStack?.typeId, player = e.player; system.run(() => { try { offer(player, s, fire, it); } catch (x) { warnOnce("humbaba-offer", x); } }); }
  else if (post && st.o.length === 4 && fights.get(id)?.stage === "hung") { e.cancel = true; system.run(() => wake(fights.get(id))); }
}
/** Cheats: any part of the fight, right here, without a tower. */
export function fightHere(player, ph = "1") {
  const l = player.location, v = player.getViewDirection(), n = Math.hypot(v.x, v.z) || 1, base = { x: Math.floor(l.x + v.x / n * 12) + 0.5, y: Math.floor(l.y), z: Math.floor(l.z + v.z / n * 12) + 0.5 }, key = `here${player.dimension.id}`; const old = fights.get(key); if (old) drop(old);
  const f = start(player.dimension, base, { reach: 40 }); f.yaw = facing(f, l); f.song = SONG[ph]; body(f, String(ph), "roar"); f.stage = "change"; later(f, BODIES[ph].acts.roar.n, () => ready(f)); return f;
}
export function stopHere(player) { let n = 0; for (const f of [...fights.values()]) if (f.dim.id === player.dimension.id && !f.id) { drop(f); n++; } for (const e of player.dimension.getEntities({ families: [FAMILY], location: player.location, maxDistance: 90 })) if (![...fights.values()].some((f) => f.e?.id === e.id)) try { e.remove(); } catch {} return n; }
export function toSummit(player) {
  const s = babelSites().filter((q) => q.st === "done").sort((a, b) => Math.hypot(a.x - player.location.x, a.z - player.location.z) - Math.hypot(b.x - player.location.x, b.z - player.location.z))[0]; if (!s) return false;
  player.teleport({ x: s.x + 0.5, y: ARENA_Y + 1.1, z: s.z + 12.5 }, { dimension: world.getDimension("overworld"), facingLocation: { x: s.x, y: ARENA_Y + 6, z: s.z } }); return true;
}
/** For radio.js: the song of the fight, null for silence, undefined when he has nothing to say here. */
export function bossSong(p) { for (const f of fights.values()) if (f.song !== undefined && p.dimension.id === f.dim.id && Math.hypot(p.location.x - f.base.x, p.location.z - f.base.z) < 64 && Math.abs(p.location.y - f.base.y) < 40) return f.song; return undefined; }
export function humbabaReset() { fights.clear(); }
export function initHumbaba() {
  bigTargets.push(limbAt);
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => { try { onUse(e); } catch (x) { warnOnce("humbaba-use", x); } });
  world.afterEvents.entityHitEntity.subscribe((e) => { try { onStruck(e); } catch (x) { warnOnce("humbaba-struck", x); } });
  try { world.afterEvents.playerSwingStart.subscribe((e) => { try { onSwing(e); } catch (x) { warnOnce("humbaba-swing0", x); } }); } catch (x) { warnOnce("humbaba-noswing", x); }
  world.afterEvents.projectileHitEntity.subscribe((e) => { try { const t = e.getEntityHit()?.entity, f = [...fights.values()].find((q) => alive(q.e) && q.e.id === t?.id); if (f && e.source) { const l = e.source.location; if (Math.hypot(l.x - f.loc.x, l.z - f.loc.z) > 9) f.shots = Math.min(6, f.shots + 1); f.hurtBy.set(e.source.id, (f.hurtBy.get(e.source.id) ?? 0) + 6); } } catch (x) { warnOnce("humbaba-shot", x); } });
  system.runInterval(timed("humbaba", () => { for (const f of [...fights.values()]) try { step(f); } catch (e) { warnOnce("humbaba-step", e); } }), 1);
  system.runInterval(timed("humbaba", () => { try { summitTick(); } catch (e) { warnOnce("humbaba-summit", e); } }), 20);
}
