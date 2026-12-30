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
import { isDancing } from "./boogie.js";
import { near as nearest } from "./boss_brain.js";
import { bossKit, rnd, xyz, cmd, set, say, sound, dust, shake, later, health, fair, around, at, facing, white, push, bolt, CLEAR } from "./boss_kit.js";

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
  overhead_late: { at: [3.2, 7], w: quick ? 10 : 5, cd: 200, cost: 2, heavy: true }, lunge: { stretch: 0.6, lock: quick ? 8 : 6, at: [6.8, 11.4], w: 22, cd: 110, cost: 2, heavy: true, far: true, soft: 1.5 }, lunge_late: { stretch: 0.6, lock: quick ? 8 : 6, at: [6.8, 11.4], w: quick ? 13 : 7, cd: 200, cost: 2, heavy: true, far: true, soft: 1.5 },
  grab: { strikes: [], danger: [43, 50], at: [2.4, 6], w: 26, cd: 220, cost: 2, heavy: true }, frenzy: { at: [2, 6.3], w: quick ? 16 : 4, cd: 320, cost: 4 }, skitter: { then: { p: 0.6, move: quick ? "lunge" : "lunge_late" }, at: [0, 3.2], w: 14, cd: 220, cost: 1, any: true },
  // he showed me this one himself: into the hand, and slung in a swoop before him. Two seconds slow, a little poison; and while you wade, the hand comes (mess)
  fling: { strikes: [], danger: quick ? [37, 48] : [47, 58], until: quick ? 28 : 37, at: [3, 9.6], w: quick ? 24 : 22, cd: 260, cost: 2, heavy: true }, grab_now: { strikes: [], danger: [31, 38], until: 18, fit: { d: 5, by: 0.09 }, at: [2.4, 6], w: 0, cd: 0, cost: 1, heavy: true },
  // the strings: two openings, two links, three ends for each side. How long one gets is drawn when it begins, and asked again at every joint
  open_a: { to: "a", at: [3.4, 6.4], w: quick ? 44 : 36, cd: 60, cost: 1 }, open_b: { to: "b", at: [3.4, 6.4], w: quick ? 44 : 36, cd: 60, cost: 1 },
  off_a: { to: "a", at: [0, 4.2], w: quick ? 24 : 18, cd: 110, cost: 1, any: true }, off_b: { to: "b", at: [0, 4.2], w: quick ? 24 : 18, cd: 110, cost: 1, any: true },
  a_b: { from: "a", to: "b", link: true, at: [2.4, 6.8], w: 20, cd: 0, cost: 0.6 }, b_a: { from: "b", to: "a", link: true, at: [2.4, 6.8], w: 20, cd: 0, cost: 0.6 },
  ...Object.fromEntries(["a", "b"].flatMap((q) => [[`slam_${q}`, { from: q, ender: true, at: [2.4, 6.8], w: 20, cd: 60, cost: 1, heavy: true }], [`slam_${q}_late`, { from: q, ender: true, at: [2.4, 6.8], w: quick ? 15 : 8, cd: 90, cost: 1, heavy: true }], [`reach_${q}`, { from: q, ender: true, aim: 5, at: [5.6, 10], w: quick ? 24 : 46, cd: 60, cost: 1, heavy: true }], [`back_${q}`, { from: q, stop: true, at: [0, 0], w: 0, cd: 0, cost: 0, strikes: [] }]])),
  backhand: { round: { turn: 2.4, room: 4.8 }, at: [2, 6], w: 20, cd: 90, cost: 1, behind: true }, kick: { at: [0, 2.6], w: 22, cd: 90, cost: 1, behind: true },
});
export const MOVES = {
  1: beast(false), 2: beast(true),
  3: { open_a: { to: "a", at: [6.2, 9.6], w: 40, cd: 60, cost: 1 }, open_b: { to: "b", at: [4.4, 8.4], w: 40, cd: 60, cost: 1 }, off_a: { to: "a", at: [0, 4.6], w: 26, cd: 100, cost: 1, any: true }, off_b: { to: "b", at: [0, 4.6], w: 26, cd: 100, cost: 1, any: true }, a_b: { from: "a", to: "b", link: true, at: [4.2, 9.2], w: 20, cd: 0, cost: 0.6 }, b_a: { from: "b", to: "a", link: true, at: [5.2, 10.4], w: 20, cd: 0, cost: 0.6 }, ...Object.fromEntries(["a", "b"].flatMap((q) => [[`slam_${q}`, { from: q, ender: true, at: [6.4, 11.6], w: 18, cd: 60, cost: 1, heavy: true }], [`slam_${q}_late`, { from: q, ender: true, at: [6.4, 11.6], w: 16, cd: 90, cost: 1, heavy: true }], [`reach_${q}`, { from: q, ender: true, aim: 6, at: [8.4, 15], w: 24, cd: 60, cost: 1, heavy: true }], [`back_${q}`, { from: q, stop: true, at: [0, 0], w: 0, cd: 0, cost: 0, strikes: [] }]])),
    glide: { at: [0, 4.6], w: 24, cd: 110, cost: 0, any: true, go: 0.3, for: 17 }, jab: { at: [5, 9], w: 24, cd: 40, cost: 1, any: true }, flail: { at: [4.8, 9], w: 22, cd: 130, cost: 3 }, yank: { at: [7.6, 14], w: 18, cd: 130, cost: 2, heavy: true, far: true, soft: 5 }, drop: { strikes: [], danger: [52, 54], at: [0, 4.6], w: 16, cd: 200, cost: 2, heavy: true, any: true, all: true }, chain: { hands: true, danger: [56, 60], lock: 5, fit: { d: 9.9, by: 0.09 }, stretch: 0.5, at: [7, 12.6], w: 30, cd: 190, cost: 2, heavy: true, far: true, soft: 3 }, reel: { round: { turn: 2.4, room: 6.2 }, at: [0, 8.4], w: 30, cd: 90, cost: 1, behind: true } },
  4: { open_a: { to: "a", at: [3.8, 8], w: 44, cd: 50, cost: 1 }, open_b: { to: "b", at: [3.8, 7.4], w: 44, cd: 50, cost: 1 }, off_a: { to: "a", at: [0, 4.6], w: 26, cd: 100, cost: 1, any: true }, off_b: { to: "b", at: [0, 4.6], w: 26, cd: 100, cost: 1, any: true }, a_b: { from: "a", to: "b", link: true, at: [2.6, 8], w: 20, cd: 0, cost: 0.6 }, b_a: { from: "b", to: "a", link: true, at: [2.6, 8.4], w: 20, cd: 0, cost: 0.6 },
    ...Object.fromEntries(["a", "b"].flatMap((q) => [[`slam_${q}`, { from: q, ender: true, at: [3, 8], w: 18, cd: 60, cost: 1, heavy: true }], [`slam_${q}_late`, { from: q, ender: true, at: [3, 8], w: 16, cd: 90, cost: 1, heavy: true }], [`reach_${q}`, { from: q, ender: true, aim: 6, at: [7, 11.5], w: 24, cd: 60, cost: 1, heavy: true }], [`back_${q}`, { from: q, stop: true, at: [0, 0], w: 0, cd: 0, cost: 0, strikes: [] }]])),
    slash: { at: [4, 6.4], w: 24, cd: 36, cost: 1, any: true }, combo: { at: [3.8, 8.4], w: 22, cd: 130, cost: 3 }, blade_sweep: { at: [4.2, 8.2], w: 30, cd: 120, cost: 2 }, cleave: { at: [3.6, 8.2], w: 10, cd: 140, cost: 2, heavy: true }, cleave_late: { at: [3.6, 8.2], w: 9, cd: 190, cost: 2, heavy: true },
    pounce: { stretch: 0.5, at: [8, 15.5], w: 20, cd: 130, cost: 2, heavy: true, far: true, soft: 1.5 }, pounce_late: { stretch: 0.5, at: [8, 15.5], w: 11, cd: 200, cost: 2, heavy: true, far: true, soft: 1.5 }, whirl: { strikes: [[44, 92, "blade", 9]], again: 14, at: [0, 9.4], w: 14, cd: 380, cost: 3, any: true, all: true }, chain: { hands: true, danger: [56, 60], lock: 5, fit: { d: 11, by: 0.05 }, stretch: 0.5, at: [8.6, 13], w: 26, cd: 180, cost: 2, heavy: true, far: true, soft: 3 }, turn_cut: { round: { turn: 2.4, room: 6.2 }, at: [2, 8.4], w: 30, cd: 80, cost: 1, behind: true } },
};
// his temper: how long he thinks [from, to] ticks, how far he likes to be, how fast he walks and turns, breath before he must rest, and how likely a string goes on
export const TEMPER = {
  1: { heft: 0.012, prowl: 0.2, strings: [[1, 30], [2, 40], [3, 22], [4, 8]], lets: 0.3, think: [22, 54], ring: 7.5, aim: 5.2, turn: 4.5, breath: 7, rest: [54, 76], on: 0.55, lead: 0.55, stand: 0.45 }, 2: { heft: 0.03, prowl: 0.4, strings: [[2, 28], [3, 32], [4, 24], [5, 16]], lets: 0.12, think: [8, 30], ring: 8.5, aim: 5.2, mix: { p: 0.3, light: true }, turn: 7, breath: 9, rest: [44, 62], on: 0.72, lead: 0.75, stand: 0.15 },
  3: { heft: 0.014, prowl: 0.35, strings: [[1, 18], [2, 36], [3, 28], [4, 18]], lets: 0.2, think: [16, 44], ring: 9, aim: 7.4, turn: 5.5, breath: 7, rest: [50, 72], on: 0.6, lead: 0.7, stand: 0.4 }, 4: { heft: 0.02, prowl: 0.45, strings: [[2, 24], [3, 34], [4, 26], [5, 16]], lets: 0.18, think: [6, 26], ring: 6.5, aim: 6, mix: { p: 0.3 }, turn: 8, breath: 10, rest: [40, 58], on: 0.8, lead: 0.95, stand: 0.35 },
};
for (const n of "1234") TEMPER[n].pace = (BODIES[n].acts.walk.pace ?? 2) / 20;          // exactly as fast as his feet: then they do not slide
export const SONG = { 1: "music.qol.raining_blood", 2: "music.qol.blood_and_thunder", 3: "music.qol.repulsive", 4: "music.qol.through_silver" };
export const OFFERINGS = { pact: ["qol:dark_pact"], kippah: ["qol:kippa", "qol:qol_kippa"], mecca: ["qol:mecca_block"], communion: ["qol:communion"] };
const OFFER_NAME = { pact: "the Dark Pact", kippah: "the kippah", mecca: "the Mecca block", communion: "the Communion" };

const K = bossKit({
  family: FAMILY, bodies: BODIES, joints: JOINTS, limb: LIMB, flesh: FLESH, gone: GONE, moves: MOVES, temper: TEMPER, harm: HARM, reach: HOME_R, hand: HAND, fury: 0.4, rage: 0.45, feet: { 1: [8, 12, 15, 18], 2: [8, 12, 15, 18], 4: [12, 15, 18] },
  on: { busy: (f) => isDancing(f.e), cue, event: happens, during: (f) => { if (f.act === "grab" && f.t >= 43 || f.act === "grab_now" && f.t >= 31) seize(f); else if (f.act === "chain") flying(f); }, ended, change: (f) => change(f), lost: (f) => lost(f), stage: (f) => { if (f.act !== "break_free" || f.stage !== "change") return false; K.playMove(f, undefined); if (f.act !== "break_free") K.ready(f); return true; },
    glide: (f) => { if (f.clock % 4 === 0) dust(f, "qol:violet", { x: f.loc.x, y: f.loc.y + 0.3, z: f.loc.z }); },
    bit: (f, p) => { const l = p.location; dust(f, "qol:gore", { x: l.x, y: l.y + 1.2, z: l.z }); sound(f, "mob.ravager.bite", l, 0.8); },
    slam: (f, q, r) => { sound(f, "mace.heavy_smash_ground", q, 0.7, 3); shake(f, q, 0.35, 0.35); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283; dust(f, "qol:dust_ring", { x: q.x + Math.cos(a) * r * 0.5, y: q.y + 0.2, z: q.z + Math.sin(a) * r * 0.5 }); } },
    hurt: (f, part, q) => { dust(f, "qol:gore", q); sound(f, "hit.bone_block", q, 0.7 + Math.random() * 0.2, 1.2); if (f.ph !== "3") sound(f, "mob.slime.squish", q, 0.7, 0.8); if (f.clock > (f.cry ?? 0)) { f.cry = f.clock + 30 + Math.random() * 40; sound(f, f.ph === "3" ? "mob.skeleton.hurt" : "mob.ravager.hurt", f.loc, 0.55, 2); } },
    swing: (f, [, , limb, power], q, first) => { if (first) sound(f, limb === "blade" ? "item.trident.throw" : "mob.phantom.swoop", q, power > 7 ? 0.5 : 0.8, 1.6); if (limb === "blade") dust(f, "qol:violet", q); },
    step: (f, q, j) => { const hand = j < 13; sound(f, "mob.ravager.step", q, hand ? 0.9 : 0.6, hand ? 0.8 : 1.6); if (!hand) { dust(f, "qol:dust_ring", q); shake(f, q, 0.06, 0.12, 9); } },
    tired: (f) => sound(f, "mob.horse.breathe", f.loc, 0.4, 3), rage: (f) => { for (const p of around(f, 40)) say(p, "§4§o" + RAGE[f.ph]); },
    broken: (f, part, q) => { sound(f, "mob.zombie.woodbreak", f.loc, 0.5, 4); gore(f, q ?? { x: f.loc.x, y: f.loc.y + 2, z: f.loc.z }, 0, 7); shake(f, f.loc, 0.25, 0.4); } },
});
export const { fights, act, setAct, pose, body, extra, drop, ready, watch, see, begin, playMove, rest, harm, bite, slam, freeHeld, limbUnder, wound, onStruck, onSwing, limbAt, step } = K;
export const kit = K, bossSong = K.songFor, start = (dim, base, opts = {}) => K.start(dim, base, { stage: "hung", post: opts.id ? 1.6 : undefined, ...opts });
const RAGE = { 1: "He has stopped being careful.", 2: "It hurts him. Good for nobody.", 3: "The threads pull harder.", 4: "He is not playing any more." };
/** What he says before a blow. The grab and the chain each have a voice of their own; a late blow sounds like the early one, that is its trick. */
function cue(f, m) {
  if (m.go) return sound(f, "mob.slime.squish", f.loc, 0.4, 3);          // the shadow under him runs, and he is taken along
  if (m.from || m.to) return m.stop ? undefined : sound(f, m.ender ? "mob.ravager.roar" : "mob.hoglin.attack", f.loc, (f.ph === "4" ? 0.5 : 0.75) + Math.random() * 0.15, m.ender ? 2.2 : 1.6);          // one breath for each blow of a string
  if (f.act === "fling") return sound(f, "mob.ravager.ambient", f.loc, 0.45, 3); if (f.act === "grab" || f.act === "grab_now") sound(f, "mob.warden.sonic_charge", f.loc, 1.3, 2.5); if (f.act === "chain") sound(f, "fall.chain", f.loc, 0.5, 4);
  sound(f, m.heavy ? "mob.ravager.roar" : "mob.hoglin.angry", f.loc, f.ph === "4" ? 0.55 : 0.8 + Math.random() * 0.2, 2);
}
/** The ends that are decided by luck and feet: the hand closes on somebody or on nothing, and so does the chain. */
function ended(f) {
  if (f.act === "grab" || f.act === "grab_now") { const v = f.caught; f.caught = undefined; if (v) { f.held = v; v.from = undefined; f.landed = true; setAct(f, weak(v.p) ? "grab_head" : "grab_bites"); } else setAct(f, "grab_empty"); return true; }
  if (f.act !== "chain") return false;
  const v = f.caught; f.caught = undefined; f.landed = !!v; if (v) { f.held = { p: v.p }; harm(f, v.p, 3, undefined); setAct(f, weak(v.p) ? "chain_head" : "chain_held"); } else setAct(f, "chain_floor"); return true;
}
/** The sword on its way down: the blade itself must touch you. Until then you can still step aside. */
function flying(f) {
  const go = BODIES[f.ph].acts.chain.ev?.find((e) => e[1] === "sword_flies")?.[0] ?? 52; if (f.t <= go || f.caught) return;
  const p = around(f, 40).find((q) => fair(q) && K.meets(f, q, "blade")); if (p) f.caught = { p };
}
const weak = (p) => health(p) <= 8;          // four hearts or less when he has you: then it is the head

// ---- the memory of the world: what lies on the fires of each tower, and whether he is dead there
const whole = () => { try { return JSON.parse(world.getDynamicProperty(KEY) ?? "{}"); } catch { return {}; } };
export const towerState = (id) => whole()[id] ?? { o: [] };
const keep = (id, v) => { try { world.setDynamicProperty(KEY, JSON.stringify({ ...whole(), [id]: v })); } catch (e) { warnOnce("humbaba-save", e); } };
const idOf = (s) => `${s.x},${s.z}`;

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
/** His health is spent. Each body ends in its own way, and each end has its bolt. */
export function change(f) {
  freeHeld(f); f.stage = "change"; f.mode = undefined; f.q = []; const here = () => ({ ...f.loc }), up = () => ({ x: f.loc.x, y: f.loc.y + 4, z: f.loc.z });
  if (f.ph === "1") {                                                              // THE SECOND BOLT: in the very picture in which the skin goes
    setAct(f, "burst"); const s = 64;
    later(f, s, () => { bolt(f, up()); white(f, 0.7); f.song = SONG[2]; extra(f, "skin", "idle", here(), 48); body(f, "2", "opened"); sound(f, "mob.slime.squish", f.loc, 0.5, 4); sound(f, "random.explode", f.loc, 0.7, 3); gore(f, f.loc, 3, 6); push(f, 7, 1.1); later(f, BODIES[2].acts.opened.n, () => { setAct(f, "roar"); later(f, BODIES[2].acts.roar.n, () => ready(f)); }); });
  } else if (f.ph === "2" || f.ph === "3") {                                       // THE THIRD AND THE FOURTH: he falls apart
    const next = f.ph === "2" ? "3" : "4", n = BODIES[f.ph].acts.fall_apart.n;
    bolt(f, up()); white(f, 0.5); f.song = null; setAct(f, "fall_apart"); sound(f, "mob.skeleton.death", f.loc, 0.5, 4); for (const t of [14, 20, 26, 33, 41]) later(f, t, () => sound(f, "land.bone_block", f.loc, 0.6 + Math.random() * 0.4, 2));
    later(f, n - 14, () => {
      f.song = SONG[next]; const old = f.e; set(old, "qol:act", BODIES[f.ph].acts.sink.i); f.e = undefined; f.more.push({ e: old, until: f.clock + BODIES[f.ph].acts.sink.n }); for (const t of [3, 9, 12, 17, 21, 26]) later(f, t, () => sound(f, "land.bone_block", f.loc, 0.35 + Math.random() * 0.2, 2)); f.ph = next; sound(f, "mob.warden.dig", f.loc, 0.5, 3);
      later(f, next === "3" ? 12 : 26, () => { body(f, next, next === "3" ? "gather" : "rise"); const a = act(f); later(f, a.n, () => { if (next === "3") { setAct(f, "roar"); later(f, BODIES[3].acts.roar.n, () => ready(f)); } else ready(f); }); });
    });
  } else {                                                                         // whole, and undone
    f.stage = "dying"; f.song = null; const d = BODIES.dying.acts.idle.n, e = BODIES.erased.acts.idle; body(f, "dying", "idle"); sound(f, "mob.warden.death", f.loc, 0.6, 4); shake(f, f.loc, 0.3, 0.6);
    later(f, d, () => body(f, "erased", "idle"));
    later(f, d + e.n, () => { body(f, "remains", "idle"); });
    later(f, d + e.n + 50, () => {                                                 // THE LAST BOLT: two things to pick up
      const spots = [["hilt", "qol:broken_hilt"], ["eye", "qol:humbaba_eye"]].map(([k, item]) => { const v = BODIES.remains[k]; return [at(f, v[0], v[1] + 0.2, v[2]), item]; }), mid = { x: (spots[0][0].x + spots[1][0].x) / 2, y: f.loc.y, z: (spots[0][0].z + spots[1][0].z) / 2 };
      bolt(f, mid); white(f, 1.1); try { f.e.remove(); } catch {}
      later(f, CLEAR, () => { for (const [p, item] of spots) { dust(f, "qol:gore", p); try { const it = f.dim.spawnItem(new ItemStack(item, 1), p); it.clearVelocity?.(); it.applyImpulse?.({ x: 0, y: 0.25, z: 0 }); } catch (x) { warnOnce("humbaba-drop", x); } } });          // after the fire is out: lightning burns what lies on the ground
      if (f.id) keep(f.id, { ...towerState(f.id), dead: 1 });
      for (const p of around(f, 60)) { try { p.onScreenDisplay.setTitle("§4Humbaba is no more", { fadeInDuration: 10, stayDuration: 70, fadeOutDuration: 30 }); } catch {} }
      f.song = undefined; f.stage = "over"; later(f, 60, () => drop(f));
    });
  }
}
const gore = (f, p, h, n) => { for (let i = 0; i < n; i++) dust(f, "qol:gore", { x: p.x + rnd(-1.2, 1.2), y: p.y + h + rnd(-1.5, 1.5), z: p.z + rnd(-1.2, 1.2) }); };
function happens(f, what, power) {
  const l = f.loc;
  if (what === "crash") return slam(f, { ...l }, 4.6, 12);
  if (what === "roar") { sound(f, "mob.warden.roar", l, f.ph === "4" ? 0.6 : 0.85, 5); shake(f, l, 0.4, 1.1, 34); push(f, 5, 0.9); return; }
  if (what === "tug") { const q = pose(f)?.[20]; sound(f, "land.stone", l, 0.6, 2); if (q) dust(f, "qol:dust_ring", { x: q[0], y: f.loc.y + 0.2, z: q[2] }); return; }
  if (what === "belly") return sound(f, "mob.hoglin.ambient", l, 0.4, 3);
  if (what === "push") { const q = pose(f)?.[8]; sound(f, "mob.slime.squish", l, 0.45 + Math.random() * 0.15, 3); sound(f, "mob.pig.death", l, 0.3, 1.2); if (q) dust(f, "qol:muck", xyz(q)); return; }
  if (what === "sling") return sling(f, power);
  if (what === "mess") {                                                          // who has it in the face is waited for by nobody
    const p = f.stuckOn && around(f, 40).find((q) => q.id === f.stuckOn.id && f.clock - f.stuckOn.at < 40); f.stuckOn = undefined; if (!p || Math.random() > 0.8) return;
    const s = see(f, p); if (Math.abs(s.a) < 70) begin(f, s.d < 8 ? "grab_now" : "lunge"); return;
  }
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
  if (what === "breath") return sound(f, "mob.horse.breathe", l, f.ph === "4" ? 0.35 : 0.45, 3);
  if (what === "crack") return sound(f, "mob.zombie.woodbreak", l, 0.7, 1.5);
}
// ---- caught
function seize(f) {
  if (f.caught) return; const s = BODIES[f.ph].acts.grab_bites.held[0], q = at(f, ...s), z = at(f, s[0] * 0.4, s[1], s[2] * 0.45), A = [q.x, 0, q.z], B = [z.x, 0, z.z];
  for (const p of around(f, 40)) if (fair(p) && nearest(A, B, [p.location.x, 0, p.location.z], [p.location.x, 0, p.location.z]).d < 1.35 && Math.abs(p.location.y - q.y) < 1.8) { f.caught = { p }; harm(f, p, 2, undefined); return; }
}
/** One fifth of the swoop: three clods, near, middle, far, in the direction the hand has at this tick. The middle fifth goes straight at you. */
function sling(f, k) {
  const q = pose(f)?.[8]; if (!q) return; if (k === 1) { f.muck = new Set(); sound(f, "mob.phantom.swoop", f.loc, 0.5, 3); } 
  for (const [far, n] of [[3.6, 5], [6, 7], [8.8, 9]]) {                             // where it shall come down to your belly, and in how many ticks
    const a = ([46, 23, 0, -22, -44][k - 1] + rnd(-3, 3)) * Math.PI / 180, d = far * rnd(0.94, 1.06), t = at(f, -Math.sin(a) * d, 1.0, -Math.cos(a) * d);
    K.toss(f, q, [(t.x - q[0]) / n, (t.y - q[1]) / n + 0.045 * (n + 1) / 2, (t.z - q[2]) / n], { met: f.muck, trail: (z) => dust(f, "qol:muck", xyz(z)), lands: (z) => { dust(f, "qol:muck_splat", xyz(z)); sound(f, "mob.slime.small", xyz(z), 0.6, 0.8); }, meets: (p, z) => {
      dust(f, "qol:muck_splat", xyz(z)); sound(f, "mob.slime.attack", xyz(z), 0.6, 1.5); f.landed = true; f.stuckOn = { id: p.id, at: f.clock }; harm(f, p, 2, undefined);
      try { p.addEffect("slowness", 40, { amplifier: 2 }); p.addEffect("poison", 60, { amplifier: 0 }); } catch (e) { warnOnce("humbaba-muck", e); }
    } });
  }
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
export function humbabaReset() { fights.clear(); }
export function initHumbaba() {
  bigTargets.push(limbAt); K.listen();
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => { try { onUse(e); } catch (x) { warnOnce("humbaba-use", x); } });
  system.runInterval(timed("humbaba", () => { for (const f of [...fights.values()]) try { step(f); } catch (e) { warnOnce("humbaba-step", e); } }), 1);
  system.runInterval(timed("humbaba", () => { try { summitTick(); } catch (e) { warnOnce("humbaba-summit", e); } }), 20);
}
