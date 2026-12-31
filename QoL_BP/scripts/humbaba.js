// HUMBABA, the boss on top of Babel (T11). His orders and answers: .synaptic/playgrounds/T11-humbaba/fight.md. How a fight is made: .synaptic/knowledge/building/boss-fights.md
//   the offering   four altars with an item frame, one each of Dark Pact, kippah, Mecca block, Communion. Lightning burns each gift into the fire before its altar, and the fire runs along the lines of the pentagram. The fourth closes it, and the eye opens (humbaba_summit.js draws it)
//   the fight      four bodies, one after the other. This script moves him, chooses, and measures every blow limb by limb against humbaba_data.js (written from the drawn moves: never by hand)
//   the changes    a bolt for each: he is given flesh; the skin bursts; twice he falls apart; and at the end it breaks what is left of him into two things to pick up
// NOT TESTED IN GAME.
import { stink, M as MUCK } from "./stink.js";
import { gloom } from "./gloom.js";
import { brood } from "./nyar_worms.js";
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { babelSites } from "./babel.js";
import { ARENA_Y } from "./babel_rooms.js";
import { BODIES } from "./humbaba_data.js";
import * as S from "./humbaba_summit.js";
import { bigTargets } from "./chainsword.js";
import { isDancing } from "./boogie.js";
import { near as nearest, turn } from "./boss_brain.js";
import { bossKit, rnd, xyz, set, say, sound, dust, shake, later, health, fair, around, prey, at, facing, white, push, bolt, spill } from "./boss_kit.js";
import { cry, chatter, speak, WORDS } from "./boss_voice.js";

export const HARM = 2.0;                 // his blows times this, before armour. He said: numbers later
export const JOINTS = 21, HAND = 4, OUT = 1.65, HOME_R = 17, SEEN = 96;
const FAMILY = "qol_humbaba", KEY = "qol:humbaba";
const LIMB = { jaw: [[0, 1, 0.65]], trunk: [[3, 4, 1.0]], R: [[6, 7, 0.4], [7, 8, 0.5]], L: [[10, 11, 0.4], [11, 12, 0.5]], blade: [[19, 20, 0.42]], footL: [[16, 17, 0.4], [17, 18, 0.5]] };
// what of him can be struck: [from joint, to joint, radius, part]. The third body has no left arm and no right leg
const FLESH = [[0, 1, 0.55, "head"], [2, 0, 0.45, "head"], [3, 4, 0.75, "trunk"], [2, 3, 0.7, "trunk"], [5, 6, 0.42, "armR"], [6, 7, 0.38, "armR"], [7, 8, 0.45, "armR"], [9, 10, 0.42, "armL"], [10, 11, 0.38, "armL"], [11, 12, 0.45, "armL"],
  [4, 13, 0.5, "legR"], [13, 14, 0.38, "legR"], [14, 15, 0.38, "legR"], [4, 16, 0.5, "legL"], [16, 17, 0.38, "legL"], [17, 18, 0.38, "legL"]];
const PART = { a: "armR", b: "armL", c: "legR", d: "legL" }, LETTER = Object.fromEntries(Object.entries(PART).map(([k, v]) => [v, k]));
/** Body 4 comes apart: "4" is whole, "4ac" has lost the right arm and the right leg. Each of the fifteen is a body of its own, with its own gait, blows and death (tools/humbaba/living/limbs.py). */
export const STATES = Object.keys(BODIES).filter((k) => /^4[abcd]+$/.test(k));
const GONE = { 3: new Set(["armL", "legR"]), ...Object.fromEntries(STATES.map((k) => [k, new Set([...k.slice(1)].map((c) => PART[c]))])) };
/** What a crippled body can do, read off its own clips: how far each blow reaches says how far away it is good for. Which blows it has at all was decided when it was drawn: with two limbs he fights another fight than with three. */
const HOW = { cut: { late: 3, w: 26, cd: 50, cost: 1, any: true }, slash: { w: 30, cd: 44, cost: 1, any: true }, slash_late: { w: 13, cd: 120, cost: 1 }, chop: { late: 9, w: 20, cd: 90, cost: 1, heavy: true }, chop_late: { late: 7, w: 13, cd: 140, cost: 1, heavy: true }, stab: { w: 22, cd: 90, cost: 1, heavy: true }, claw: { w: 24, cd: 40, cost: 1, any: true }, maul: { w: 16, cd: 80, cost: 1 }, bite: { late: 8, w: 18, cd: 70, cost: 1 }, thrash: { late: 11, w: 16, cd: 170, cost: 2, any: true }, leap: { w: 26, cd: 130, cost: 2, heavy: true, far: true, soft: 1.5 }, roll: { w: 24, cd: 130, cost: 2, heavy: true, far: true, soft: 1.5 }, spin: { tire: true, late: 5, w: 34, cd: 90, cost: 1, behind: true } };
function crippled(k) {
  const A = BODIES[k].acts, out = {};
  for (const [n, h] of Object.entries(HOW)) { const a = A[n], z = a?.reach?.[0]; if (!a) continue; const go = a.road ? Math.max(...a.road) : 0, near = n === "spin" ? Math.max(0, (z?.[0] ?? 0) - 2) : Math.max(0, Math.min((z?.[0] ?? 0) + go * 0.35, 6)), far = n === "spin" ? Math.max(4, (z?.[1] ?? 4) + 0.6) : Math.max(near + 1.5, (z?.[1] || 3) + go * (h.far ? 1.5 : 1.15) + 0.6); out[n] = { ...h, at: [Math.round(near * 10) / 10, Math.round(far * 10) / 10], ...(n === "spin" ? { round: { whip: k === "4acd" ? 19.5 : k === "4bd" ? 20 : 24 }, ...(k === "4acd" ? { strikes: a.hit.map((h) => [Math.max(14, h[0]), ...h.slice(1)]) } : {}) } : {}), ...(h.far ? { stretch: 12 } : {}) }; }
  if (k === "4ad") delete out.thrash;          // in this state nobody could get out of it
  if (A.seize) out.seize = { grabs: true, strikes: [], danger: [9, 13], until: 4, at: [1.4, 5.2], w: 22, cd: 110, cost: 1, any: true };
  if (A.snap) out.snap = { grabs: true, strikes: [], danger: [11, 15], until: 5, at: [2.4, k === "4bcd" ? 4 : k === "4acd" ? 4.8 : 6.2], w: 24, cd: 110, cost: 1 };
  for (const n of ["slash", "slash_late"]) if (out[n]) out[n].at[1] = Math.round((out[n].at[1] - 1) * 10) / 10;
  return out;
}
export const PART_NAME = { armR: "right arm", armL: "left arm", legR: "right leg", legL: "left leg", head: "head" };

// ---- what he can do. at: the distances it is good for, in blocks from his hips, as measured by the test (not guessed). The grabs decide their end themselves
const slings = (ph) => { const e = BODIES[ph].acts.fling.ev.filter((q) => q[1] === "sling").map((q) => q[0]); return [Math.min(...e), Math.max(...e) + 4]; };
/** the ticks in which a hand can close on you, or a thing lands: read from the clip, so that a faster clip needs no new numbers here */
const moment = (ph, act, what, a, b) => { const e = BODIES[ph].acts[act].ev.find((q) => q[1] === what)[0]; return [e + a, e + b]; }, flight = (ph) => [BODIES[ph].acts.chain.n - 3, BODIES[ph].acts.chain.n + 1];
const beast = (quick) => ({
  swat: { at: [3.2, 5.6], w: 26, cd: 40, cost: 1, any: true }, hooks: { at: [3.2, 7], w: 20, cd: 120, cost: 2 }, long_swipe: { at: [3.2, 6], w: 16, cd: 110, cost: 2 }, overhead: { at: [2.8, 6.8], w: 11, cd: 130, cost: 2, heavy: true },
  overhead_late: { at: [3.2, 7], w: quick ? 10 : 5, cd: 200, cost: 2, heavy: true }, lunge: { stretch: 9, lock: quick ? 8 : 6, at: [6.8, 11.4], w: 22, cd: 110, cost: 2, heavy: true, far: true, soft: 1.5 }, lunge_late: { stretch: 9, lock: quick ? 8 : 6, at: [6.8, 11.4], w: quick ? 13 : 7, cd: 200, cost: 2, heavy: true, far: true, soft: 1.5 },
  grab: { close: true, strikes: [], danger: moment(quick ? 2 : 1, "grab", "caught", -5, 2), at: [2.4, 6], w: 26, cd: 220, cost: 2, heavy: true }, frenzy: { close: true, at: [2, 6.3], w: quick ? 16 : 4, cd: 320, cost: 4 }, skitter: { then: { p: 0.6, move: quick ? "lunge" : "lunge_late" }, at: [0, 3.2], w: 5, cd: 260, cost: 1, any: true },
  // he showed me this one himself: into the hand, and slung in a swoop before him. Two seconds slow, a little poison; and while you wade, the hand comes (mess)
  fling: { strikes: [], danger: slings(quick ? 2 : 1), until: slings(quick ? 2 : 1)[0] - 6, at: [3, 13], w: quick ? 24 : 22, cd: 200, cost: 2, heavy: true, thrown: true, far: true, stretch: 12 }, grab_now: { strikes: [], danger: moment(quick ? 2 : 1, "grab_now", "caught", -5, 2), until: moment(quick ? 2 : 1, "grab_now", "caught", -10, 0)[0], fit: { d: 5, by: 0.09 }, at: [2.4, 6], w: 0, cd: 0, cost: 1, heavy: true },
  // the strings: two openings, two links, three ends for each side. How long one gets is drawn when it begins, and asked again at every joint
  open_a: { to: "a", at: [3.4, 6.4], w: quick ? 44 : 36, cd: 60, cost: 1 }, open_b: { to: "b", at: [3.4, 6.4], w: quick ? 44 : 36, cd: 60, cost: 1 },
  off_a: { to: "a", at: [0, 4.2], w: quick ? 24 : 18, cd: 110, cost: 1, any: true }, off_b: { to: "b", at: [0, 4.2], w: quick ? 24 : 18, cd: 110, cost: 1, any: true },
  a_b: { from: "a", to: "b", link: true, at: [2.4, 6.8], w: 20, cd: 0, cost: 0.6 }, b_a: { from: "b", to: "a", link: true, at: [2.4, 6.8], w: 20, cd: 0, cost: 0.6 },
  ...Object.fromEntries(["a", "b"].flatMap((q) => [[`slam_${q}`, { from: q, ender: true, at: [2.4, 6.8], w: 20, cd: 60, cost: 1, heavy: true }], [`slam_${q}_late`, { from: q, ender: true, at: [2.4, 6.8], w: quick ? 15 : 8, cd: 90, cost: 1, heavy: true }], [`reach_${q}`, { from: q, ender: true, aim: 5, at: [5.6, 10], w: quick ? 24 : 46, cd: 60, cost: 1, heavy: true }], [`back_${q}`, { from: q, stop: true, at: [0, 0], w: 0, cd: 0, cost: 0, strikes: [] }]])),
  backhand: { round: { since: 2, turn: 4.2, push: 0.24, room: 4.8 }, at: [2, 6], w: 20, cd: 90, cost: 1, behind: true }, kick: { at: [0, 2.6], w: 22, cd: 90, cost: 1, behind: true },
});
// the last two bodies throw no dung (his order, 2026-12-31): 3 heaves the dark out of his chest, 4 throws what his own arm is made of. Clips: tools/humbaba/living/dark.py
const when = (ph, act, what) => BODIES[ph].acts[act].ev.filter((e) => e[1] === what).map((e) => e[0]), leaves = when("4", "cast", "cast")[0];
const WELL = { strikes: [], danger: [when("3", "well", "well")[0], when("3", "well", "well").at(-1) + 6], until: when("3", "well", "well")[0] - 6, at: [4.5, 14], w: 44, cd: 150, cost: 1, heavy: true, thrown: true, far: true, stretch: 12 };
const CAST = { strikes: [], danger: [leaves, leaves + 10], until: leaves - 5, at: [5.5, 15], w: 44, cd: 170, cost: 1, heavy: true, thrown: true, far: true, stretch: 12 };
/** CHAINS. What opens what, once it has hit. The one he asked for: dung in the face, the thrown sword, and then his teeth (or your head). The idea of a grab as the end of a string, and of a throw that is followed by a leap, is FromSoftware's; the chains are ours */
export const SETS = {
  1: { fling: { to: ["lunge", "grab_now"], slow: 40 }, lunge: { to: ["grab_now"], slow: 26 }, lunge_late: { to: ["grab_now"], slow: 26 }, overhead: { to: ["grab_now"], p: 0.6 }, reach_a: { to: ["grab_now"], p: 0.5 }, reach_b: { to: ["grab_now"], p: 0.5 } },
  3: { well: { to: ["chain"], slow: 56, p: 1 }, yank: { to: ["drop", "chain"], slow: 26 }, reach_a: { to: ["chain"], p: 0.6 }, reach_b: { to: ["chain"], p: 0.6 }, slam_a: { to: ["yank", "chain"], p: 0.5 }, slam_b: { to: ["yank", "chain"], p: 0.5 } },
  4: { cast: { to: ["chain"], p: 1 }, pounce: { to: ["seize", "chain"], slow: 24 }, pounce_late: { to: ["seize", "chain"], slow: 24 }, blade_sweep: { to: ["chain", "seize"], p: 0.6 }, reach_a: { to: ["chain", "seize"], p: 0.6 }, reach_b: { to: ["chain", "seize"], p: 0.6 } },
};
SETS[2] = { ...SETS[1], long_swipe: { to: ["grab_now", "lunge"], p: 0.6 } }; for (const k of STATES) SETS[k] = Object.fromEntries(["leap", "roll", "stab", "chop"].filter((n) => BODIES[k].acts[n]).map((n) => [n, { to: ["seize", "snap"], slow: 20, p: 0.6 }]));
export const MOVES = {
  1: beast(false), 2: beast(true),
  3: { well: WELL, open_a: { to: "a", at: [6.2, 9.6], w: 40, cd: 60, cost: 1 }, open_b: { to: "b", at: [4.4, 8.4], w: 40, cd: 60, cost: 1 }, off_a: { to: "a", at: [0, 4.6], w: 26, cd: 100, cost: 1, any: true }, off_b: { to: "b", at: [0, 4.6], w: 26, cd: 100, cost: 1, any: true }, a_b: { from: "a", to: "b", link: true, at: [4.2, 9.2], w: 20, cd: 0, cost: 0.6 }, b_a: { from: "b", to: "a", link: true, at: [5.2, 10.4], w: 20, cd: 0, cost: 0.6 }, ...Object.fromEntries(["a", "b"].flatMap((q) => [[`slam_${q}`, { from: q, ender: true, at: [6.4, 11.6], w: 18, cd: 60, cost: 1, heavy: true }], [`slam_${q}_late`, { from: q, ender: true, at: [6.4, 11.6], w: 16, cd: 90, cost: 1, heavy: true }], [`reach_${q}`, { from: q, ender: true, aim: 6, at: [8.4, 15], w: 24, cd: 60, cost: 1, heavy: true }], [`back_${q}`, { from: q, stop: true, at: [0, 0], w: 0, cd: 0, cost: 0, strikes: [] }]])),
    glide: { at: [0, 4.6], w: 24, cd: 110, cost: 0, any: true, go: 0.3, for: 17 }, jab: { at: [5, 9], w: 24, cd: 40, cost: 1, any: true }, flail: { at: [4.8, 9], w: 22, cd: 130, cost: 3 }, yank: { at: [7.6, 14], w: 18, cd: 130, cost: 2, heavy: true, far: true, soft: 5 }, drop: { close: true, strikes: [], danger: moment(3, "drop", "crash", 0, 2), at: [0, 4.6], w: 16, cd: 200, cost: 2, heavy: true, any: true, all: true }, chain: { hands: true, danger: flight(3), lock: 5, fit: { d: 9.9, by: 0.09, far: 0.34 }, stretch: 0.5, at: [7, 12.6], w: 30, cd: 190, cost: 2, heavy: true, far: true, soft: 3 }, reel: { round: { since: 2, turn: 4.2, push: 0.26, room: 6.2 }, at: [0, 8.4], w: 30, cd: 90, cost: 1, behind: true } },
  4: { cast: CAST, open_a: { to: "a", at: [3.8, 8], w: 44, cd: 50, cost: 1 }, open_b: { to: "b", at: [3.8, 7.4], w: 44, cd: 50, cost: 1 }, off_a: { to: "a", at: [0, 4.6], w: 26, cd: 100, cost: 1, any: true }, off_b: { to: "b", at: [0, 4.6], w: 26, cd: 100, cost: 1, any: true }, a_b: { from: "a", to: "b", link: true, at: [2.6, 7], w: 20, cd: 0, cost: 0.6 }, b_a: { from: "b", to: "a", link: true, at: [2.6, 8.4], w: 20, cd: 0, cost: 0.6 },
    ...Object.fromEntries(["a", "b"].flatMap((q) => [[`slam_${q}`, { from: q, ender: true, at: [3, 8], w: 18, cd: 60, cost: 1, heavy: true }], [`slam_${q}_late`, { from: q, ender: true, at: [3, 8], w: 16, cd: 90, cost: 1, heavy: true }], [`reach_${q}`, { from: q, ender: true, aim: 6, at: [7, 11.5], w: 24, cd: 60, cost: 1, heavy: true }], [`back_${q}`, { from: q, stop: true, at: [0, 0], w: 0, cd: 0, cost: 0, strikes: [] }]])),
    slash: { at: [4, 6.4], w: 24, cd: 36, cost: 1, any: true }, combo: { at: [3.8, 8.4], w: 22, cd: 130, cost: 3 }, blade_sweep: { at: [4.2, 8.2], w: 30, cd: 120, cost: 2 }, cleave: { at: [3.6, 8.2], w: 10, cd: 140, cost: 2, heavy: true }, cleave_late: { at: [3.6, 8.2], w: 9, cd: 190, cost: 2, heavy: true },
    pounce: { stretch: 9, at: [8, 15.5], w: 20, cd: 130, cost: 2, heavy: true, far: true, soft: 1.5 }, pounce_late: { stretch: 9, at: [8, 15.5], w: 11, cd: 200, cost: 2, heavy: true, far: true, soft: 1.5 }, whirl: { close: true, strikes: [[44, 92, "blade", 9]], again: 14, at: [0, 9.4], w: 14, cd: 380, cost: 3, any: true, all: true }, seize: { strikes: [], danger: [9, 13], until: 4, at: [1.6, 5.4], w: 24, cd: 150, cost: 1, any: true }, chain: { hands: true, danger: flight(4), lock: 5, fit: { d: 11, by: 0.05, far: 0.34 }, stretch: 0.5, at: [8.6, 13], w: 26, cd: 180, cost: 2, heavy: true, far: true, soft: 3 }, kick: { at: [0, 2.6], w: 26, cd: 80, cost: 1, behind: true }, turn_cut: { round: { turn: 2.4, room: 6.2 }, at: [2, 8.4], w: 30, cd: 80, cost: 1, behind: true } },
};
for (const k of STATES) MOVES[k] = crippled(k);
// his temper: how long he thinks [from, to] ticks, how far he likes to be, how fast he walks and turns, breath before he must rest, and how likely a string goes on
export const TEMPER = {
  1: { heft: 0.012, prowl: 0.2, strings: [[1, 30], [2, 40], [3, 22], [4, 8]], lets: 0.3, think: [22, 54], ring: 7.5, aim: 5.2, turn: 4.5, breath: 7, rest: [54, 76], on: 0.55, lead: 0.55, stand: 0.45 }, 2: { heft: 0.03, prowl: 0.4, strings: [[2, 28], [3, 32], [4, 24], [5, 16]], lets: 0.12, think: [8, 30], ring: 8.5, aim: 5.2, mix: { p: 0.3, light: true }, turn: 7, breath: 9, rest: [44, 62], on: 0.72, lead: 0.75, stand: 0.15 },
  3: { heft: 0.014, prowl: 0.35, strings: [[1, 18], [2, 36], [3, 28], [4, 18]], lets: 0.2, think: [16, 44], ring: 9, aim: 7.4, turn: 5.5, breath: 7, rest: [50, 72], on: 0.6, lead: 0.7, stand: 0.4 }, 4: { heft: 0.02, prowl: 0.45, strings: [[2, 24], [3, 34], [4, 26], [5, 16]], lets: 0.18, think: [6, 26], ring: 6.5, aim: 6, mix: { p: 0.3 }, turn: 8, breath: 10, rest: [40, 58], on: 0.8, lead: 0.95, stand: 0.35 },
};
// 2.0: he hurries. Measured with tests/boss_states.mjs, not guessed: he thinks for a few ticks, aims where you will be, runs nearly as fast as you, and what he has just done he may do again soon
const HASTE = { 1: { think: [2, 14], lead: 0.9, rest: [30, 40], haste: 1.5, turn: 8, heft: 0.05, breath: 10, on: 0.75, stand: 0.15, prowl: 0.35 }, 2: { think: [0, 8], lead: 1, rest: [24, 34], haste: 1.45, turn: 11, heft: 0.08, breath: 12, on: 0.85, stand: 0.05, prowl: 0.45 }, 3: { think: [2, 12], lead: 0.95, rest: [28, 38], haste: 1.6, turn: 9, heft: 0.05, breath: 10, on: 0.8, stand: 0.15 }, 4: { think: [0, 6], lead: 1, rest: [22, 32], haste: 1.45, turn: 12, heft: 0.08, breath: 14, on: 0.9, stand: 0.05, prowl: 0.45 } };
for (const n of "1234") { Object.assign(TEMPER[n], HASTE[n]); for (const [k, m] of Object.entries(MOVES[n])) { m.cd = Math.round(m.cd * 0.5); if (/^(grab|seize|chain)/.test(k)) m.grabs = true; } }
for (const [n, c, q, ring] of [["1", 0.35, 1.35, 6], ["2", 0.5, 1.2, 6.5], ["3", 0.4, 1.3, 9], ["4", 0.6, 1.2, 5.5]]) Object.assign(TEMPER[n], { cancel: c, charge: q, ring });
for (const k of STATES) { const n = k.length - 1, legs = 2 - /c/.test(k) - /d/.test(k); TEMPER[k] = { ...TEMPER[4], strings: undefined, think: [0, 6 - n], ring: [3.6, 4.4, 5.2][legs], aim: 4, turn: [12, 13, 14][legs], breath: 9 + 2 * n, cancel: 0.65, charge: 1.15, rest: [12, 20], haste: 1.8, prowl: 0.5, stand: 0.15, heft: 0.09, mix: undefined }; }          // the less there is of him, the less he hesitates
// ruthless, after the Abhorrent Beast (his word, 31 December): long strings, one blow out of the other, quick on his feet; and then he is out of breath, and that is your turn
for (const [n, strings, lets, cancel, turn, breath, on] of [["1", [[2, 20], [3, 36], [4, 30], [5, 14]], 0.08, 0.7, 11, 11, 0.92], ["2", [[3, 26], [4, 34], [5, 28], [6, 12]], 0.04, 0.8, 14, 13, 0.96], ["3", [[2, 20], [3, 34], [4, 30], [5, 16]], 0.06, 0.7, 12, 12, 0.92], ["4", [[3, 26], [4, 34], [5, 26], [6, 14]], 0.04, 0.85, 15, 14, 0.97]]) Object.assign(TEMPER[n], { strings, lets, cancel, turn, breath, on, heft: 0.14, think: [0, n === "2" || n === "4" ? 3 : 6] });
TEMPER[4].ruth = { base: 1, step: 0.08, cap: 1.3, rage: 0.1 }; TEMPER[4].cancel = 0.7;          // he has the sword and the reach: more tempo on top of that nobody survives
for (const k of STATES) Object.assign(TEMPER[k], { cancel: 0.85, think: [0, 3], turn: TEMPER[k].turn + 5, heft: 0.2 });
for (const n of ["1", "2", "3", "4", ...STATES]) TEMPER[n].pace = (BODIES[n].acts.walk.pace ?? 2) / 20 * (TEMPER[n].haste ?? 1);          // exactly as fast as his feet: then they do not slide
export const SONG = { 1: "music.qol.raining_blood", 2: "music.qol.blood_and_thunder", 3: "music.qol.repulsive", 4: "music.qol.through_silver" };
export const OFFERINGS = { pact: ["qol:dark_pact"], kippah: ["qol:kippa", "qol:qol_kippa"], mecca: ["qol:mecca_block"], communion: ["qol:communion"] };
const OFFER_NAME = { pact: "the Dark Pact", kippah: "the kippah", mecca: "the Mecca block", communion: "the Communion" };

const K = bossKit({
  family: FAMILY, bodies: BODIES, joints: JOINTS, limb: LIMB, flesh: FLESH, gone: GONE, moves: MOVES, temper: TEMPER, harm: HARM, reach: HOME_R, hand: HAND, late: { lock: 1, heavy: 5, leap: 10, turn: 0.45, step: 0.17, stretch: 1.25 }, topple: { r: 7.5, hurt: 5, keep: /pale_|bone_block|reinforced|blackstone|nether_brick|redstone|frame|campfire|lantern/ }, guard: { ticks: 90, through: 0.09, slap: 0.02 }, ruth: { base: 1, step: 0.12, cap: 1.45, rage: 0.15, step2: 0.24, beast: { base: 1.15, step: 0.15, cap: 1.6, rage: 0.2 } }, hurl: { gap: 12, p: 0.55, cd: 26, from: { 3: ["jab", "open_a", "open_b"], 4: ["slash", "open_a", "open_b", "cleave"], ...Object.fromEntries(STATES.map((k) => [k, ["cut", "slash", "chop", "claw", "bite", "thrash"].filter((n) => MOVES[k][n]).slice(0, 4)])) } }, trample: { r: 2.3, after: 24, every: 34, hurt: 5, force: 1.3 }, // after the wiki of Bloodborne: the Abhorrent Beast has strings of one to three, below 75 % with a second pair, below 50 % with more; the longest of any beast there is five or six, and after it comes your turn. blows: weights for 1, 2, 3 ... of them, by what is left of the body
  phrase: { blows: [[14, 34, 40, 12], [4, 20, 34, 28, 14], [0, 12, 28, 30, 20, 10]], still: 12, each: 6, any: 10, beast: { more: 1, less: 0.5 } }, heft: 0.48, learn: true, combo: { window: 50, step: 0.2, cap: 1.7 }, sets: SETS, earn: { ticks: 34, near: 2.2, every: 110, soft: 1, brace: 0.6 }, counter: 1.35, crowd: 0.6, slack: 4, share: { 4: 0.13 }, limbs: true, fury: 0.4, rage: 0.45, feet: { 1: [8, 12, 15, 18], 2: [8, 12, 15, 18], 4: [12, 15, 18], ...Object.fromEntries(STATES.map((k) => [k, [[8, "a"], [12, "b"], [15, "c"], [18, "d"]].filter(([, c]) => !k.includes(c)).map(([j]) => j)])) },
  victims: "animation.qol_humbaba_victim", on: { favour: (f, k, m, s, p) => k === "cast" && !hangs(f) && (f.brood?.list.size ?? 0) > 1 ? 0 : (k === "cast" || k === "well") && p?.typeId === "minecraft:player" && s.d > 4.5 ? (k === "cast" && hangs(f) ? 6 : 3.2) : 1, tick: (f) => { worms(f); flees(f); chatter(f, SELF[f.ph[0]] ?? SELF[1], f.ph[0] > "2" ? 130 : 190); }, lose, hurl, busy: (f) => isDancing(f.e), cue, event: happens, during: (f) => { if (f.held?.doomed) bleed(f); if ((f.act === "seize" || f.act === "snap") && f.t >= closes(f) - 2) seize(f, f.act === "seize" ? "seize_slam" : "snap_shake"); else if (f.act === "grab" && f.t >= 27 || f.act === "grab_now" && f.t >= 19) seize(f); else if (f.act === "chain") flying(f); }, ended, change: (f) => change(f), lost: (f) => lost(f), stage: (f) => { if (f.act !== "break_free" || f.stage !== "change") return false; pounceDown(f); K.playMove(f, undefined); if (f.act !== "break_free") K.ready(f); return true; },
    glide: (f) => { if (f.clock % 4 === 0) dust(f, "qol:violet", { x: f.loc.x, y: f.loc.y + 0.3, z: f.loc.z }); },
    bit: (f, p) => { const l = p.location; dust(f, "qol:gore", { x: l.x, y: l.y + 1.2, z: l.z }); sound(f, "mob.ravager.bite", l, 0.8); },
    slam: (f, q, r) => { sound(f, "mace.heavy_smash_ground", q, 0.7, 3); shake(f, q, 0.35, 0.35); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283; dust(f, "qol:dust_ring", { x: q.x + Math.cos(a) * r * 0.5, y: q.y + 0.2, z: q.z + Math.sin(a) * r * 0.5 }); } },
    hurt: (f, part, q) => { dust(f, "qol:gore", q); sound(f, "hit.bone_block", q, 0.7 + Math.random() * 0.2, 1.2); if (f.ph !== "3") sound(f, "mob.slime.squish", q, 0.7, 0.8); if (f.clock > (f.cry ?? 0)) { f.cry = f.clock + 30 + Math.random() * 40; cry(f, "hurt"); } },
    swing: (f, [, , limb, power], q, first) => { if (first) sound(f, limb === "blade" ? "item.trident.throw" : "mob.phantom.swoop", q, power > 7 ? 0.5 : 0.8, 1.6); if (limb === "blade") dust(f, "qol:violet", q); },
    step: (f, q, j) => { const hand = j < 13; sound(f, "mob.ravager.step", q, hand ? 0.9 : 0.6, hand ? 0.8 : 1.6); if (!hand) { dust(f, "qol:dust_ring", q); shake(f, q, 0.06, 0.12, 9); } },
    tired: (f) => cry(f, "breath"), rage: (f) => { for (const p of around(f, 40)) say(p, "§4§o" + RAGE[f.ph[0]]); talk(f, "fuck"); },
    broken: (f, part, q) => { sound(f, "mob.zombie.woodbreak", f.loc, 0.5, 4); gore(f, q ?? { x: f.loc.x, y: f.loc.y + 2, z: f.loc.z }, 0, 7); shake(f, f.loc, 0.25, 0.4); } },
});
export const { fights, act, setAct, pose, body, extra, drop, ready, watch, see, begin, playMove, rest, harm, bite, slam, freeHeld, limbUnder, wound, onStruck, onSwing, limbAt, step } = K;
export const kit = K, bossSong = K.songFor, start = (dim, base, opts = {}) => K.start(dim, base, { stage: "hung", ...opts });
/** On a laid summit (c: the block in its middle): the post on the northern point, he looks at the middle, and he goes round what stands there. */
export function standing(dim, c, opts = {}) {
  const r = opts.r ?? S.R, [px, pz] = S.points(r)[0], pole = { x: c.x + px + 0.5, y: c.y, z: c.z + pz + 0.5 }, posts = [{ x: pole.x, z: pole.z, r: 1.6 }]; if (opts.altars !== false) for (let i = 1; i < 5; i++) { const a = S.altar(i, r); posts.push({ x: c.x + a.x + 0.5, z: c.z + a.z + 0.5, r: 1.5 }); }
  if (opts.altars !== false) for (const s of [-4, 4]) posts.push({ x: pole.x + s, z: pole.z - 2, r: 1.2 });
  const f = start(dim, opts.base ?? { x: c.x + 0.5, y: c.y, z: c.z + 0.5 }, { yaw: S.turns(r) * 90, posts, ...opts }); f.pole = pole; f.star = { c, r, altars: opts.altars !== false }; return f;
}
/** A limb of body 4 has had enough: it comes off, and in the same tick another body stands there, thrown down by it. His health goes on where it was. */
function lose(f, part, q, thrown = false) {
  if (f.ph[0] !== "4" || !LETTER[part]) return false; const k = "4" + [...f.ph.slice(1), LETTER[part]].sort().join(""); if (!BODIES[k]) return false;
  let hp; try { hp = f.e.getComponent("minecraft:health").currentValue; } catch {} const left = { ...f.parts }, from = q ?? { x: f.loc.x, y: f.loc.y + 2, z: f.loc.z }; delete left[part];          // each limb has a count of its own and keeps it: what was done to the others stays done
  freeHeld(f); if (!thrown) liesThere(f, LETTER[part]);          // thrown: it does not lie there, it is on its way
  body(f, k, "stagger"); try { if (hp !== undefined) f.e.getComponent("minecraft:health").setCurrentValue(Math.max(1, hp)); } catch (e) { warnOnce("humbaba-limb", e); }
  f.mode = "act"; f.move = undefined; f.landed = true; f.parts = left; f.mem.steady = f.clock + 60; f.mem.breath = TEMPER[k].breath; f.mem.last = []; f.mem.ready = {}; f.vx = f.vz = f.slide = undefined; f.runs = f.prowl = f.tired = false; f.spin = 0; f.up = undefined; f.free = undefined;
  for (let i = 0; i < 3; i++) later(f, i * 3, () => gore(f, from, 0, 8)); sound(f, "mob.zombie.woodbreak", from, 0.5, 4); sound(f, "mob.slime.squish", from, 0.4, 4); if (!talk(f, "fuck")) cry(f, "heavy", { pitch: 1.1, over: true }); shake(f, f.loc, 0.35, 0.5); on_lost(f, k, part); return true;
}
/** It flies off, falls, closes its fingers twice more and lies there for half a minute. Then it sinks into what it has bled. */
function liesThere(f, c) {
  const a = BODIES.torn.acts[`off_${c}`], b = BODIES.torn.acts[`gone_${c}`], stay = 600, e = extra(f, "torn", `off_${c}`, { ...f.loc }, stay + b.n); if (!e) return;
  for (const [t, what, where] of a.ev) { const p = at(f, ...where); later(f, t, () => { sound(f, what === "limb_falls" ? "mob.slime.big" : "mob.slime.small", p, what === "limb_falls" ? 0.5 : 0.7, 1.5); dust(f, what === "limb_falls" ? "qol:muck_splat" : "qol:gore", { x: p.x, y: p.y + 0.4, z: p.z }); if (what === "limb_falls") gore(f, p, 0.5, 2); }); }
  later(f, stay, () => { try { if (e.isValid) set(e, "qol:act", b.i); } catch {} });
}
const LOST = { armR: "His right arm comes off. The left one catches the sword.", armL: "His left arm comes off.", legR: "His right leg comes off.", legL: "His left leg comes off." };
function on_lost(f, k, part) { const t = k === "4abcd" ? "There is nothing left to cut off. He bites." : /a/.test(k) && /b/.test(k) && part.startsWith("arm") ? "No arms. He takes the sword between his teeth." : LOST[part]; for (const p of around(f, 40)) say(p, "§4§o" + t); }
/** what he says to himself between two blows */
const SELF = { 1: ["breath"], 2: ["breath", "beg"], 3: ["words", "words", "laugh"], 4: ["mutter", "mutter", "breath"] };
const RAGE = { 1: "He has stopped being careful.", 2: "It hurts him. Good for nobody.", 3: "The threads pull harder.", 4: "He is not playing any more." };
/** What he says before a blow. The grab and the chain each have a voice of their own; a late blow sounds like the early one, that is its trick. */
const talk = (f, line) => { if (!speak(f, line)) return false; for (const p of around(f, 40)) say(p, `§4§l${WORDS[line]}`); return true; };
/** somebody runs away from him: he does not like that. And who stands there, small, while he has nothing else to say, hears what he is */
function flees(f) { if (f.clock % 20 || f.stage !== "fight" || f.held) return; const p = prey(f, 60).filter(fair).sort((a, b) => dist(a, f) - dist(b, f))[0]; f.away = p && dist(p, f) > 13 ? (f.away ?? 0) + 1 : 0; if (f.away >= 2 && talk(f, "back")) f.away = -20; else if (p && dist(p, f) < 9 && f.clock - (f.spoken?.any ?? (f.quiet ??= f.clock)) > 460) talk(f, "worm"); }
function cue(f, m) {
  if (m.go) return sound(f, "mob.slime.squish", f.loc, 0.4, 3);          // the shadow under him runs, and he is taken along
  if (m.from || m.to) return m.stop ? undefined : cry(f, m.ender ? "heavy" : "blow");          // one breath for each blow of a string
  if (f.act === "seize" || f.act === "snap") return cry(f, "grab", { pitch: 1.18 }); if (f.act === "fling") return cry(f, "blow", { pitch: 0.82 }); if (f.act === "well") return talk(f, "look") || cry(f, "words", { pitch: 0.8 }); if (f.act === "cast") return cry(f, "heavy", { pitch: 0.88 }); if (f.act === "grab" || f.act === "grab_now") return cry(f, "grab"); if (f.act === "chain") sound(f, "fall.chain", f.loc, 0.5, 4);
  cry(f, m.heavy ? "heavy" : "blow");
}
/** The ends that are decided by luck and feet: the hand closes on somebody or on nothing, and so does the chain. */
function ended(f) {
  if (f.act === "grab" || f.act === "grab_now") { const v = f.caught; f.caught = undefined; if (v) take(f, v, weak(v.p, f) ? pick(finish(f, v.p)) : "grab_bites"); else setAct(f, "grab_empty"); return true; }
  if (f.act === "seize" || f.act === "snap") { const v = f.caught, two = f.act === "seize"; f.caught = undefined; if (v) take(f, v, weak(v.p, f) ? pick(finish(f, v.p)) : two ? "seize_slam" : "snap_shake"); else rest(f); return true; }
  if (f.act !== "chain") return false;
  const v = f.caught; f.caught = undefined; f.landed = !!v; if (v) { harm(f, v.p, 9, undefined); f.held = { p: v.p }; const low = weak(v.p, f); take(f, v, low ? "chain_head" : "chain_held"); } else setAct(f, "chain_floor"); return true;
}
/** Somebody is in his hand, and this is what he does with him. */
function take(f, v, name) { f.held = v; if (f.phrase) f.blows = f.phrase;          // whoever has been in his hand gets his turn afterwards
  v.from = undefined; f.landed = true; setAct(f, name); K.act_on(f, v, name); talk(f, "guts"); }
const closes = (f) => act(f).ev.find((e) => e[1] === "caught")[0];
const pick = (w) => { let r = Math.random() * Object.values(w).reduce((a, b) => a + b, 0); for (const [k, n] of Object.entries(w)) if ((r -= n) <= 0) return k; return Object.keys(w)[0]; };
/** Who is low loses his head, and how depends on the moment: what is in his hands, whether you stood or jumped, whether he was running, how much is left of him. */
export function finish(f, p) {
  if (f.ph === "1" || f.ph === "2") return { grab_head: vigour(f) > 0.5 ? 6 : 3, grab_maw: vigour(f) > 0.5 ? 3 : 6 };          // unhurt he takes his time and lifts it off with two fingers; hurt he bites
  if (f.act === "snap") return { snap_maw: 1 };
  let air = false; try { air = !p.isOnGround; } catch {} const wild = vigour(f) < 0.35, ran = (f.sp ?? 0) > 0.15 || f.runs;
  return { seize_slice: (air ? 9 : 3) + (ran ? 4 : 0), seize_carrot: air ? 1 : wild ? 2 : 7, seize_bite: wild ? 9 : 3 };          // snatched out of the air: the sword is turned over and drawn through; standing there: laid on the floor and chopped; near his end he only bites
}
const vigour = (f) => K.vigour(f);
/** The neck, and the head wherever it is by now. */
function bleed(f) { const v = f.held, a = act(f), h = a.held?.[Math.min(f.t, a.held.length - 1)]; if (!h || f.t % 2) return; const q = at(f, ...h); dust(f, "qol:gore", { x: q.x, y: q.y + (h[1] > 0.6 ? 1.45 : 0.35), z: q.z }); }
/** The sword on its way down: the blade itself must touch you. Until then you can still step aside. */
function flying(f) {
  const go = BODIES[f.ph].acts.chain.ev?.find((e) => e[1] === "sword_flies")?.[0] ?? 52; if (f.t <= go || f.caught) return;
  const tip = pose(f)?.[20], p = prey(f, 40).find((q) => fair(q) && (K.meets(f, q, "blade") || tip && K.links(f, q) >= 1 && Math.hypot(tip[0] - q.location.x, tip[2] - q.location.z) < 1.9 && Math.abs(tip[1] - q.location.y - 0.9) < 2.2)); if (p) f.caught = { p };          // whoever wades in dung is not missed by a hand's breadth: two steps aside, or it has you
}
const weak = (p, f) => health(p) <= (K.links(f, p) >= 2 ? 13 : 9);          // four and a half hearts or less when he has you: then it is the head. At the end of a chain, six and a half: whoever fell for all of it was lost already

// ---- the memory of the world: what lies on the fires of each tower, and whether he is dead there
const whole = () => { try { return JSON.parse(world.getDynamicProperty(KEY) ?? "{}"); } catch { return {}; } };
export const towerState = (id) => whole()[id] ?? { o: [] };
const keep = (id, v) => { try { world.setDynamicProperty(KEY, JSON.stringify({ ...whole(), [id]: v })); } catch (e) { warnOnce("humbaba-save", e); } };
const idOf = (s) => `${s.x},${s.z}`;

// ---- the post and the bones on it
const pole = (f) => f.pole ?? f.base, postFront = (f) => ({ x: pole(f).x + -Math.sin(f.yaw * Math.PI / 180) * OUT, y: f.base.y, z: pole(f).z + Math.cos(f.yaw * Math.PI / 180) * OUT });
export function hang(f) {
  f.stage = "hung"; f.busy = f.waits = false; f.song = undefined; f.mem = {}; f.parts = {}; f.held = undefined; f.target = undefined; f.q = []; body(f, "0", "idle", postFront(f));
}
/** What is heard and seen while he turns over on the nails, tears his hands out and goes up the post backwards. how: 0 at the bottom of the scene, 1 at its end. */
function onPole(f, what, how) {
  const y = f.base.y + (what === "on_top" ? S.POST_HIGH : how < 0.7 ? 12 + how * 4 : 15 + (how - 0.7) * 20), l = { x: postFront(f).x, y, z: postFront(f).z };
  if (what === "eye") return sound(f, "mob.warden.heartbeat", l, 0.5, 4);
  if (what === "creak") { sound(f, "mob.skeleton.hurt", l, 0.45, 4); return sound(f, "dig.wood", l, 0.4, 4); }
  if (what === "strains") { sound(f, "mob.skeleton.hurt", l, 0.4 + Math.random() * 0.1, 4); sound(f, "land.chain", l, 0.6, 3); return shake(f, l, 0.06, 0.2); }
  if (what === "rips") { gore(f, l, 0, 5); sound(f, "mob.zombie.woodbreak", l, 0.5, 5); sound(f, "mob.slime.squish", l, 0.4, 5); return shake(f, l, 0.2, 0.4); }
  if (what === "grips") return sound(f, "hit.wood", l, 0.45 + Math.random() * 0.2, 5);
  if (what === "draws") { return cry(f, "breath", { who: "h1", at: l, pitch: 0.75 }); }          // he fills a chest that has no lungs
  if (what === "hush") return sound(f, "ambient.weather.thunder", l, 1.6, 1.2);
  if (what === "on_top") sound(f, "mob.warden.heartbeat", l, 0.4, 5);
}
/** From the top of the post he jumps on whoever is nearest: he steers until shortly before he lands, then it is thrown. */
function pounceDown(f) {
  const a = act(f), from = a.ev.find((e) => e[1] === "leaps")[0], to = a.ev.find((e) => e[1] === "comes_down")[0], t = f.t, p = prey(f, 60).filter(fair).sort((x, y) => dist(x, f) - dist(y, f))[0]; if (t < from) { f.k = 1; return; }
  if (!p || t >= to - 9) return; const v = f.pace?.id === p.id ? f.pace : { x: 0, z: 0 }, q = { x: p.location.x + v.x * (to - t) * 0.6, y: 0, z: p.location.z + v.z * (to - t) * 0.6 }, left = Math.abs(a.road[to] - a.road[t]), d = Math.max(0, Math.hypot(q.x - f.loc.x, q.z - f.loc.z) - 2);
  f.yaw = turn(f.yaw, facing(f, q), 24); f.k = Math.min(5, d / Math.max(0.2, left));
}
/** The four are given: an eye opens; he looks; and then the sky gives him his flesh back. */
export function wake(f) {
  if (f.stage !== "hung") return false;
  const p = around(f, 40)[0], a = BODIES[0].acts.wake; f.stage = "eye"; f.song = null; f.t = 0; setAct(f, "wake"); for (const k of [4, 16, 28]) later(f, k, () => { sound(f, "mob.warden.heartbeat", pole(f), 0.7 + k / 200); shake(f, pole(f), 0.08, 0.2); });
  for (const [k, what] of a.ev) later(f, k, () => onPole(f, what, k / a.n));
  later(f, a.n - 1, () => {                                                        // THE FIRST BOLT: up on the post it gives him his flesh, and he roars with it
    const top = { x: pole(f).x, y: f.base.y + S.POST_HIGH, z: pole(f).z }; bolt(f, top); white(f, 0.9); f.song = SONG[1]; body(f, "1", "break_free", postFront(f)); f.stage = "change";
  });
  if (p) say(p, "§e§oIt sees you."); return true;
}
/** His health is spent. Each body ends in its own way, and each end has its bolt. */
export function change(f) {
  freeHeld(f); f.stage = "change"; f.mode = undefined; f.q = []; const here = () => ({ ...f.loc }), up = () => ({ x: f.loc.x, y: f.loc.y + 4, z: f.loc.z });
  if (f.ph === "1") {                                                              // THE SECOND BOLT: in the very picture in which the skin goes
    setAct(f, "burst"); const s = 64; cry(f, "heavy", { pitch: 0.92, over: true });
    later(f, s, () => { bolt(f, up()); white(f, 0.7); f.song = SONG[2]; extra(f, "skin", "idle", here(), 48); body(f, "2", "opened"); sound(f, "mob.slime.squish", f.loc, 0.5, 4); sound(f, "random.explode", f.loc, 0.7, 3); gore(f, f.loc, 3, 6); push(f, 7, 1.1); later(f, BODIES[2].acts.opened.n, () => { setAct(f, "roar"); later(f, BODIES[2].acts.roar.n, () => ready(f)); }); });
  } else if (f.ph === "2" || f.ph === "3") {                                       // THE THIRD AND THE FOURTH: he falls apart
    const next = f.ph === "2" ? "3" : "4", n = BODIES[f.ph].acts.fall_apart.n;
    bolt(f, up()); white(f, 0.5); f.song = null; setAct(f, "fall_apart"); if (f.ph === "2") cry(f, "roar", { pitch: 0.9, over: true }); else cry(f, "laugh", { over: true }); for (const t of [14, 20, 26, 33, 41]) later(f, t, () => sound(f, "land.bone_block", f.loc, 0.6 + Math.random() * 0.4, 2));
    later(f, n - 14, () => {
      f.song = SONG[next]; const old = f.e; set(old, "qol:act", BODIES[f.ph].acts.sink.i); f.e = undefined; f.more.push({ e: old, until: f.clock + BODIES[f.ph].acts.sink.n }); for (const t of [34, 42, 49, 57, 66, 74]) later(f, t, () => sound(f, "land.bone_block", f.loc, 0.35 + Math.random() * 0.2, 2)); f.ph = next; sound(f, "mob.warden.dig", f.loc, 0.5, 3);
      later(f, next === "3" ? 12 : 34, () => { body(f, next, next === "3" ? "gather" : "rise"); const a = act(f); later(f, a.n, () => { if (next === "3") { setAct(f, "roar"); later(f, BODIES[3].acts.roar.n, () => ready(f)); } else ready(f); }); });
    });
  } else if (f.ph.length > 1) {                                                    // crippled: each state has a death of its own, and lies there. Then the dark goes out of the skull, the eye opens, and the last bolt takes both
    f.stage = "dying"; f.song = null; setAct(f, "death"); const a = act(f), n = a.n; cry(f, "death", { over: true }); shake(f, f.loc, 0.3, 0.6);
    later(f, 84, () => sound(f, "mob.warden.heartbeat", f.loc, 0.5, 4)); later(f, 88, () => { sound(f, "beacon.deactivate", f.loc, 0.5, 3); for (const p of around(f, 40)) say(p, "§e§oThe dark goes out. The eye opens, one last time."); }); later(f, 104, () => cry(f, "beg", { who: "h2", pitch: 0.9, over: true }));
    later(f, n - 12, () => {                                                       // the bolt takes his flesh (event flesh_off), the bones look up and beg, and go to dust begging
      const k = f.ph.slice(1), d = BODIES.dying.acts[k].n, e = BODIES.erased.acts[k]; body(f, "dying", k);
      later(f, d, () => body(f, "erased", k)); const last = d + lone(e, 5); later(f, last - 9, () => sound(f, "ambient.weather.thunder", f.loc, 1.5, 1.5));
      later(f, last, () => theEnd(f, [["hilt", "qol:broken_hilt"], ["eye", "qol:humbaba_eye"]].map(([w, item]) => { const v = e[`${w}_at`]; return [at(f, v[0], Math.max(0.2, v[1] + 0.2), v[2]), item]; })));
    });
  } else {                                                                         // whole, and undone
    f.stage = "dying"; f.song = null; const d = BODIES.dying.acts.idle.n, e = BODIES.erased.acts.idle; body(f, "dying", "idle"); cry(f, "death", { over: true }); shake(f, f.loc, 0.3, 0.6);
    later(f, d, () => body(f, "erased", "idle"));
    const last = d + lone(e, 9); later(f, last - 9, () => sound(f, "ambient.weather.thunder", f.loc, 1.5, 1.5));
    later(f, last, () => theEnd(f, [["hilt", "qol:broken_hilt"], ["eye", "qol:humbaba_eye"]].map(([k, item]) => { const v = BODIES.remains[k]; return [at(f, v[0], v[1] + 0.2, v[2]), item]; })));
  }
}
/** The middle of him as he lies, sits or kneels there: from where his dust will rise. A cripple lies low and beside the spot he fell from, and a bolt four blocks above that spot missed him. */
function trunkOf(f) { const d = (BODIES.erased.acts[f.act]?.ev ?? []).filter((e) => e[1] === "dust").map((e) => e[2]), n = d.length || 1, m = [0, 1, 2].map((i) => d.reduce((s, v) => s + v[i], 0) / n); return d.length ? at(f, m[0], m[1] + 0.4, m[2]) : { x: f.loc.x, y: f.loc.y + 2.5, z: f.loc.z }; }
/** When the last of him is dust and the eye has just come to rest: into that tick goes the last bolt. It used to come half a second later, over two things that had long been lying there. */
const lone = (e, rest) => Math.min(e.n - 1, e.ev.find((q) => q[1] === "only_the_eye")[0] + rest);
/** THE LAST BOLT: two things to pick up. */
function theEnd(f, spots, flesh = false) {
  const mid = { x: (spots[0][0].x + spots[1][0].x) / 2, y: f.loc.y, z: (spots[0][0].z + spots[1][0].z) / 2 };
  const eye = spots.find(([, item]) => /eye/.test(item))?.[0] ?? mid; bolt(f, { x: eye.x, y: f.loc.y, z: eye.z }); white(f, flesh ? 0.8 : 0.5); if (flesh) { for (let i = 0; i < 4; i++) gore(f, f.loc, 1, 8); sound(f, "random.explode", f.loc, 0.7, 3); sound(f, "mob.slime.squish", f.loc, 0.4, 4); } try { f.e.remove(); } catch {}
  for (const [p, item] of spots) { dust(f, /eye/.test(item) ? "qol:eye_shards" : "qol:hilt_shards", { x: p.x, y: p.y + 0.3, z: p.z }); dust(f, "qol:gore", p); } sound(f, "random.glass", mid, 0.6, 3); sound(f, "random.break", mid, 0.5, 3);
  if (!f.show) spill(f, spots);                                                    // in the very tick of the bolt they break and jump up as things to pick up
  if (f.star) goesCold(f); if (f.id) keep(f.id, { ...towerState(f.id), dead: 1 });
  for (const p of around(f, 60)) { try { p.onScreenDisplay.setTitle("§4Humbaba is no more", { fadeInDuration: 10, stayDuration: 70, fadeOutDuration: 30 }); } catch {} }
  f.song = undefined; f.stage = "over"; later(f, 60, () => { drop(f); f.after?.(); });
}
const gore = (f, p, h, n) => { for (let i = 0; i < n; i++) dust(f, "qol:gore", { x: p.x + rnd(-1.2, 1.2), y: p.y + h + rnd(-1.5, 1.5), z: p.z + rnd(-1.2, 1.2) }); };
function happens(f, what, power) {
  const l = f.loc;
  if (what === "flesh_off") { bolt(f, trunkOf(f)); white(f, 0.7); push(f, 4.5, 0.9); gore(f, l, 3, 9); sound(f, "mob.slime.squish", l, 0.4, 4); sound(f, "random.explode", l, 0.8, 2); return; }          // THE FIFTH BOLT: it takes the flesh back
  if (what === "skid") { sound(f, "land.gravel", l, 0.5, 4); for (let i = 0; i < 5; i++) later(f, i * 2, () => { for (const j of [8, 12, 15, 18]) { const q = pose(f)?.[j]; if (q && q[1] < f.loc.y + 0.8) dust(f, "qol:dust_ring", { x: q[0], y: f.loc.y + 0.15, z: q[2] }); } }); return; }
  if (what === "torn") return gore(f, l, 2.5, 8);
  if (what === "begs") return cry(f, "beg", { who: "h2" });
  if (what === "dust") return dust(f, "qol:bone_dust", at(f, ...power));
  if (what === "crash") return f.ph.length > 1 ? slam(f, { ...l }, 2.9, 7) : slam(f, { ...l }, 4.6, 12);          // half of him falls half as hard
  if (what === "roar") { cry(f, "roar"); shake(f, l, 0.4, 1.1, 34); push(f, 5, 0.9); return; }
  if (what === "tug") { const q = pose(f)?.[20]; sound(f, "land.stone", l, 0.6, 2); if (q) dust(f, "qol:dust_ring", { x: q[0], y: f.loc.y + 0.2, z: q[2] }); return; }
  if (what === "belly") return sound(f, "mob.hoglin.ambient", l, 0.4, 3);
  if (what === "push") { const q = pose(f)?.[8]; sound(f, "mob.slime.squish", l, 0.45 + Math.random() * 0.15, 3); cry(f, "blow", { pitch: 0.8 }); if (q) dust(f, "qol:muck", xyz(q)); return; }
  if (what === "sling") return sling(f, power);
  if (what === "swells") { const q = pose(f)?.[3]; sound(f, "mob.warden.heartbeat", l, 0.4, 4); if (q) for (let i = 0; i < 4; i++) dust(f, "qol:dark_clot", { x: q[0] + rnd(-0.8, 0.8), y: q[1] + rnd(-0.6, 0.6), z: q[2] + rnd(-0.8, 0.8) }); return; }
  if (what === "well") return sling(f, power, 3, blot);
  if (what === "veins") { const q = pose(f)?.[11]; sound(f, hangs(f) ? "mob.zombie.woodbreak" : "mob.slime.squish", l, 0.5, 2.5); if (q) gore(f, xyz(q), 0, hangs(f) ? 5 : 2); return; }
  if (what === "cast") return hangs(f) ? hand(f) : worm(f);
  if (what === "mess") return;          // who has it in the face is waited for by nobody: SETS, in the kit
  if (what === "jerk") return sound(f, "hit.chain", l, 0.5);
  if (what === "sword_flies") return sound(f, "item.trident.throw", l, 0.6, 3);
  if (what === "in_the_ground" || what === "in_the_victim") { const q = pose(f)?.[20]; if (q) { sound(f, "item.trident.hit_ground", xyz(q), 0.6, 3); dust(f, "qol:dust_ring", xyz(q)); } return; }
  if (what === "sword_in_hand" && f.act === "chain_floor") later(f, 5, () => { if (f.act === "chain_floor" && f.mode === "act") K.rest(f); });          // he has it again: on he goes
  if (what === "sword_in_hand" || what === "torn_out") return sound(f, "item.trident.return", l, 0.6, 2);
  if (what === "slam") { const v = f.held; if (v) { slam(f, { ...v.p.location }, 2, 3); harm(f, v.p, 9, undefined); } return; }
  if (what === "bite") { const v = f.held; if (v) harm(f, v.p, (power ?? 3) * 1.1, undefined); return; }
  if (what === "head_off") {                                                       // seen first, died of after: the head falls, the body goes slack, and then the screen goes red
    const v = f.held; if (!v) return; const q = v.p.location; gore(f, q, 1.6, 8); sound(f, "mob.ravager.bite", q, 0.5, 4); sound(f, "mob.zombie.woodbreak", q, 0.8, 3); if (!act(f).victim) { const p = v.p; freeHeld(f); try { p.applyDamage(1000, { cause: "entityAttack", damagingEntity: f.e }); } catch {} return; }
    v.doomed = true; try { const h = v.p.getComponent("minecraft:health"); if (h.currentValue > 1) h.setCurrentValue(1); } catch {} return;
  }
  if (what === "head_dropped") { const v = f.held; if (v) sound(f, "land.bone_block", v.p.location, 0.6, 2); if (v?.doomed) later(f, 8, () => { if (f.held === v && v.doomed) K.execute(f, v); }); return; }
  if (what === "chew") return sound(f, "random.eat", l, 0.5, 4);
  if (what === "spat") return sound(f, "mob.llama.spit", l, 0.6, 3);
  if (what === "tap") return sound(f, "random.anvil_land", l, 1.8, 0.7);
  if (what === "turned_over") return sound(f, "item.trident.return", l, 1.4, 1.5);
  if (what === "thrown" || what === "let_go" || what === "body_dropped") { const v = f.held; if (v?.doomed) return; if (v) { freeHeld(f); const r = f.yaw * Math.PI / 180, k = what === "thrown" ? 1.5 : 0.5; try { v.p.applyKnockback({ x: -Math.sin(r + 0.6) * k, z: Math.cos(r + 0.6) * k }, what === "thrown" ? 0.6 : 0.2); } catch {} } return; }
  if (what === "heave" || what === "foot" || what === "hand_down" || what === "sword_down") { sound(f, "mob.ravager.step", l, 0.5, 3); shake(f, l, 0.18, 0.25); return; }
  if (what === "roars") { cry(f, "roar", { who: "h1", at: { ...l, y: l.y + S.POST_HIGH }, pitch: 0.92, over: true }); shake(f, l, 0.5, 1.3, 50); return; }
  if (what === "leaps") { sound(f, "mob.phantom.swoop", { ...l, y: l.y + S.POST_HIGH }, 0.4, 5); return; }
  if (what === "lands") return slam(f, { ...l }, 2, 0);
  if (what === "comes_down") { slam(f, { ...l }, 3.3, 14); sound(f, "random.explode", l, 0.6, 3); shake(f, l, 0.7, 0.6); push(f, 6, 0.8); return; }
  if (what === "breath") return cry(f, "breath");
  if (what === "crack") return sound(f, "mob.zombie.woodbreak", l, 0.7, 1.5);
}
// ---- caught
function seize(f, then = "grab_bites") {
  if (f.caught) return; const s = BODIES[f.ph].acts[then].held[0], q = at(f, ...s), z = at(f, s[0] * 0.4, s[1], s[2] * 0.45), A = [q.x, 0, q.z], B = [z.x, 0, z.z];
  for (const p of prey(f, 40)) if (fair(p) && nearest(A, B, [p.location.x, 0, p.location.z], [p.location.x, 0, p.location.z]).d < (f.act === "seize" || f.act === "snap" ? 1.15 : 1.35) && Math.abs(p.location.y - q.y) < 1.8) { f.caught = { p }; harm(f, p, 2, undefined); return; }
}
const clod = (f) => ({ size: 0.62, met: f.muck, trail: (z) => dust(f, "qol:muck", xyz(z)), lands: (z) => { dust(f, "qol:muck_splat", xyz(z)); sound(f, "mob.slime.small", xyz(z), 0.6, 0.8); }, meets: (p, z) => {
      dust(f, "qol:muck_splat", xyz(z)); sound(f, "mob.slime.attack", xyz(z), 0.6, 1.5); f.landed = true; f.stuckOn = { id: p.id, at: f.clock }; harm(f, p, 2, undefined); K.scored(f, p, "fling");
      stink(p, MUCK.fling);
    } });
/** the dark that he heaves up: slow, and it withers (gloom.js) */
const blot = (f) => ({ size: 0.62, met: f.muck, trail: (z) => dust(f, "qol:dark_clot", xyz(z)), lands: (z) => { dust(f, "qol:dark_wave", xyz(z)); sound(f, "mob.slime.small", xyz(z), 0.4, 0.7); }, meets: (p, z) => {
      dust(f, "qol:dark_wave", xyz(z)); sound(f, "mob.warden.sonic_boom", xyz(z), 1.9, 0.7); f.landed = true; harm(f, p, 2, undefined); K.scored(f, p, "well"); gloom(p, 2, f.e); } });
const ARM = () => BODIES[4].health * K.S.share[4];
/** his free arm has had two fifths of what tears it off: then he throws all of it */
export const hangs = (f) => f.ph === "4" && (f.parts.armL ?? 0) > ARM() * 0.4;
const mark = (f, reach = 45) => prey(f, reach).filter(fair).sort((a, b) => dist(a, f) - dist(b, f))[0];
/** from q to where he will be, in n ticks, with a drop of `fall` a tick */
function aim(f, q, p, n, fall, lead = 0.35) { const v = f.pace?.id === p.id ? f.pace : { x: 0, z: 0 }, l = p.location; return [(l.x + v.x * n * lead - q[0]) / n, (l.y + 0.9 - q[1]) / n + fall * (n + 1) / 2, (l.z + v.z * n * lead - q[2]) / n]; }
const ride = (e, z, v) => { try { e.teleport(xyz(z), { rotation: { x: 0, y: Math.atan2(-v[0], v[2]) * 180 / Math.PI } }); } catch {} };
/** THE WORM out of his arm: vein, muscle, flesh. It bites, drinks, crawls back to him and mends the arm, unless somebody kills it. It does not hold you. It is there to be looked at while the sword comes (his idea) */
function worm(f) {
  const q = pose(f)?.[12], p = mark(f); if (!q || !p) return; const B = nest(f), w = B.drop(Math.random() < 0.6 ? "vein" : "arm", xyz(q), true); f.landed = true; if (!w) return; talk(f, "worm"); w.fly = true; f.more.push({ e: w.e, until: f.clock + 1200 });
  const n = Math.max(6, Math.round(Math.hypot(p.location.x - q[0], p.location.z - q[2]) / 1.35)), v = aim(f, q, p, n, 0.05); sound(f, "mob.phantom.swoop", f.loc, 0.6, 3); gore(f, xyz(q), 0, 4);
  K.toss(f, q, v, { size: 0.8, fall: 0.05, trail: (z) => { ride(w.e, z, v); dust(f, "qol:gore", xyz(z)); }, lands: (z) => { ride(w.e, z, v); B.land(w); sound(f, "mob.slime.squish", xyz(z), 0.7, 1.2); }, meets: (o, z) => { ride(w.e, z, v); B.land(w, o); K.scored(f, o, "cast"); } });
  f.spear = { at: f.clock + 12, id: p.id };          // and whether it hit or not: the sword is on its way
}
/** THE HAND: it was nearly off. He tears it off himself and throws it. It closes on you, you stand still for less than a second, and the rest of him comes after it */
function hand(f) {
  const q = pose(f)?.[12], p = mark(f); if (!q || !p) return; const n = Math.max(6, Math.round(Math.hypot(p.location.x - q[0], p.location.z - q[2]) / 1.6)), v = aim(f, q, p, n, 0.03), a = xyz(q);
  lose(f, "armL", a, true); const e = extra(f, "torn", "fly_b", a, 200); ride(e, q, v); sound(f, "mob.phantom.swoop", f.loc, 0.4, 4); cry(f, "heavy", { pitch: 1.12, over: true });
  const still = () => { try { if (e?.isValid) { gore(f, e.location, 0.4, 5); e.remove(); } } catch {} };
  K.toss(f, q, v, { size: 0.95, fall: 0.03, trail: (z) => { ride(e, z, v); dust(f, "qol:gore", xyz(z)); }, lands: (z) => { sound(f, "mob.slime.big", xyz(z), 0.5, 2); still(); }, meets: (o) => {
    harm(f, o, 3, undefined); K.scored(f, o, "cast"); f.owed = undefined; if (o.typeId === "minecraft:player") say(o, "§4§oIt has you."); sound(f, "mob.zombie.woodbreak", o.location, 0.7, 3); try { o.clearVelocity?.(); o.addEffect("slowness", FREEZE, { amplifier: 255, showParticles: false }); o.addEffect("weakness", FREEZE, { amplifier: 0, showParticles: false }); } catch {}
    for (let i = 0; i < FREEZE; i++) later(f, i, () => { try { if (e?.isValid && o.isValid) e.teleport({ x: o.location.x, y: o.location.y + 0.5, z: o.location.z }); } catch {} }); later(f, FREEZE, still);
    later(f, 3, () => { if (f.stage !== "fight" || f.held || f.ph !== "4b") return; const d = dist(o, f); f.yaw = facing(f, o.location); f.target = o.id; f.mem.steady = f.clock + 40; begin(f, d > 5.4 ? "leap" : "stab"); }); } });
}
export const FREEZE = 16;
/** what his worms owe him: a bite brings one home, home it mends the arm it came from */
function nest(f) {
  if (f.brood) return f.brood; const A = { ph: 2, worms: new Set(), pace: (w) => (w.home ? 2.2 : 3.4), send(kind) { const w = { kind, leaps: 0, fat: 0, home: false }; A.worms.add(w); return w; }, leapt(w, hit) { w.leaps++; if (hit) w.fat++; if (hit || w.leaps >= 3) w.home = true; },
    arrived(w) { A.worms.delete(w); if (!w.fat || f.stage !== "fight" || !/^4[^b]*$/.test(f.ph)) return; f.parts.armL = Math.max(0, (f.parts.armL ?? 0) - 40); try { const h = f.e.getComponent("minecraft:health"); h.setCurrentValue(Math.min(h.effectiveMax ?? BODIES[4].health, h.currentValue + 15)); } catch {} sound(f, "mob.warden.heartbeat", f.loc, 1.2, 3); const q = pose(f)?.[10]; if (q) gore(f, xyz(q), 0, 3); },
    killed(w) { A.worms.delete(w); if (f.stage === "fight" && !/b/.test(f.ph)) f.parts.armL = (f.parts.armL ?? 0) + 12; } };
  return (f.brood = brood({ A, dim: f.dim, prey: () => prey(f, 44).filter(fair), calm: () => !f.held, strike: (p, n) => harm(f, p, 2 * n, undefined), home: () => ({ x: f.loc.x, y: f.loc.y, z: f.loc.z, r: 1.9 }), fx: { sound: (id, q, a, b) => sound(f, id, q, a, b), dust: (id, q) => dust(f, id, q) } }));
}
/** every tick: his worms creep, and the sword follows the throw. While everybody looks at the worm he turns to whoever it was thrown at */
function worms(f) {
  if (f.brood) { if (f.stage !== "fight" && !f.brood.over) { f.brood.over = true; f.brood.end(); } f.brood.tick(); }
  const s = f.spear; if (!s || f.clock < s.at) return; if (f.stage !== "fight" || f.ph !== "4" || f.held || f.clock - s.at > 60) { f.spear = undefined; return; } if (f.mode === "act" && f.move === "cast" && f.t < leaves + 9) return; if (f.mode === "act" && f.move && f.move !== "cast") { f.spear = undefined; return; }
  const p = prey(f, 40).find((q) => q.id === s.id && fair(q)); if (!p) { f.spear = undefined; return; } const w = see(f, p), m = MOVES[4].chain; if (w.d < m.at[0] - 1.6 || w.d > m.at[1] + 1.6 || Math.abs(w.a) > 60) return; f.spear = f.owed = undefined; f.target = p.id; begin(f, "chain"); f.mem.breath = Math.max(1, f.mem.breath);
}
const dist = (p, f) => Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z);
/** THE BLACK WAVE: what holds him together leaves the edge of the sword, or the claw, or the jaw, and goes where no limb can. Flat and as wide as two doors: aside is a way out, back is none. */
function hurl(f, q, power = 8) {
  const p = prey(f, 45).filter(fair).sort((a, b) => dist(a, f) - dist(b, f))[0]; if (!p) return; const l = p.location, d = Math.hypot(l.x - q[0], l.y + 1 - q[1], l.z - q[2]) || 1, n = Math.max(4, Math.round(d / 1.25)), v = f.pace?.id === p.id ? f.pace : { x: 0, z: 0 }, met = new Set(), g = Math.hypot(l.x - q[0], l.z - q[2]) || 1, sx = -(l.z - q[2]) / g, sz = (l.x - q[0]) / g;
  sound(f, "mob.warden.sonic_boom", xyz(q), 1.7, 1.2); sound(f, "mob.phantom.swoop", xyz(q), 0.5, 2);
  for (const w of [-1.8, -0.9, 0, 0.9, 1.8]) K.toss(f, q, [(l.x + v.x * n * 0.7 + sx * w - q[0]) / n, (l.y + 1 - q[1]) / n, (l.z + v.z * n * 0.7 + sz * w - q[2]) / n], { met, fall: 0, size: 0.7, trail: (z) => dust(f, "qol:dark_wave", xyz(z)), lands: (z) => dust(f, "qol:dust_ring", xyz(z)), meets: (o, z) => { dust(f, "qol:gore", xyz(z)); f.landed = true; harm(f, o, Math.min(9, power), { x: l.x - q[0], z: l.z - q[2] }, 0.25, 0.8); } });
}
/** One fifth of the swoop: three clods, near, middle, far, in the direction the hand has at this tick. The middle fifth goes straight at you. */
function sling(f, k, from = 8, stuff = clod) {
  const q = pose(f)?.[from], who = prey(f, 40).filter(fair).sort((a, b) => dist(a, f) - dist(b, f))[0], far0 = who ? dist(who, f) : 0, high = who ? who.location.y - f.loc.y : 0; if (!q) return; if (k === 1) { f.muck = new Set(); sound(f, "mob.phantom.swoop", f.loc, 0.5, 3); } 
  if (far0 > 8.8 || high > 2.2) {                                                    // you are far off, or above him: the whole handful goes at you, a little before you and a little behind
    const n = Math.max(5, Math.round(Math.hypot(far0, high) / 1.5)), v = f.pace?.id === who.id ? f.pace : { x: 0, z: 0 }, px = -(who.location.z - f.loc.z) / (far0 || 1), pz = (who.location.x - f.loc.x) / (far0 || 1);
    if (k === 1 || k === 5) return; for (const lead of [0, f.away > 60 || f.shots >= 3 ? 0.95 : 0.4]) {          // one where you are, one where you are going: whoever turns on his heel is missed by both
      const w = (k - 3) * (f.away > 60 ? 0.9 : 0.4), t = { x: who.location.x + v.x * n * lead + px * w, y: who.location.y + 1, z: who.location.z + v.z * n * lead + pz * w }; K.toss(f, q, [(t.x - q[0]) / n, (t.y - q[1]) / n + 0.045 * (n + 1) / 2, (t.z - q[2]) / n], stuff(f)); }
    return;
  }
  for (const [far, n] of [[3.6, 5], [6, 7], [8.8, 9]]) {                             // where it shall come down to your belly, and in how many ticks
    const a = ([46, 23, 0, -22, -44][k - 1] + rnd(-3, 3)) * Math.PI / 180, d = far * rnd(0.94, 1.06), t = at(f, -Math.sin(a) * d, 1.0, -Math.cos(a) * d);
    K.toss(f, q, [(t.x - q[0]) / n, (t.y - q[1]) / n + 0.045 * (n + 1) / 2, (t.z - q[2]) / n], stuff(f));
  }
}
/** Nobody left to kill: back on the post. What was offered stays offered. */
export function lost(f) {
  if (f.foes) { f.alone = 0; return; } f.won = true; freeHeld(f); if (!f.id) { drop(f); f.after?.(); return; } for (const p of around(f, 90)) say(p, "§8§oHe hangs again, and waits."); f.yaw = f.pole ? 0 : f.yaw; f.loc = { ...f.base }; hang(f);
}

// ---- the summit: the gifts, the fires, the pentagram
const middle = (s) => ({ x: s.x, y: ARENA_Y + 1, z: s.z }), RUN = 26, BURNS = 18;
const fireAt = (c, i, r = S.R) => { const [x, z] = S.points(r)[i]; return { x: c.x + x + 0.5, y: c.y, z: c.z + z + 0.5 }; };
/** The fire goes along the two lines of point i, to their middles. */
function runs(g, i) { const { c, r } = g.star, n = S.length(r); let was = 0; for (let t = 1; t <= RUN; t += 2) later(g, t, () => { const to = Math.ceil(n * t / (RUN - 1)); for (const q of S.run(g.dim, c, i, was, to, true, r)) dust(g, "minecraft:basic_flame_particle", q); was = to; if (t % 6 === 1) sound(g, "mob.blaze.shoot", fireAt(c, i, r), 0.5 + t / 60, 0.7); }); }
/** A gift is taken: the bolt goes into the fire before its altar, the fire burns, and the lines run. The fourth reaches the post, and there it goes up. */
export function strike(g, i, last) {
  const { c, r, altars } = g.star, q = fireAt(c, i, r); if (altars) { S.frame(g.dim, c, i, r); const a = S.altar(i, r); for (let k = 0; k < 8; k++) dust(g, "minecraft:basic_flame_particle", { x: c.x + a.frame.x + rnd(0.2, 0.8), y: c.y + 1 + rnd(0.2, 0.9), z: c.z + a.frame.z + rnd(0.2, 0.8) }); }
  bolt(g, q); S.fire(g.dim, c, i, true, r); runs(g, i); if (!last) return;
  later(g, RUN + 2, () => runs(g, 0));                                             // the star closes: from his own point the last two lines
  later(g, RUN * 2 + 6, () => { sound(g, "mob.warden.sonic_boom", pole(g), 0.5, 4); shake(g, pole(g), 0.35, 0.8, 40); for (let k = 0; k < 5; k++) { const p = k ? fireAt(c, k, r) : { x: pole(g).x, y: c.y, z: pole(g).z }; for (let h = 0; h < (k ? 8 : 26); h++) dust(g, "minecraft:basic_flame_particle", { x: p.x + rnd(-0.7, 0.7), y: p.y + 0.3 + h * (k ? 0.35 : 0.5), z: p.z + rnd(-0.7, 0.7) }); } });
  later(g, RUN * 2 + 26, () => wake(g));
}
/** He is dead: the lines go out, the fires too. */
function goesCold(f) { const { c, r } = f.star, n = S.length(r); for (let t = 0; t < 20; t += 2) later(f, 20 + t, () => { for (let i = 0; i < 5; i++) S.run(f.dim, c, i, Math.floor(n * (1 - (t + 2) / 20)), Math.ceil(n * (1 - t / 20)), false, r); }); later(f, 42, () => { for (let i = 1; i < 5; i++) S.fire(f.dim, c, i, false, r); }); }
/** What was given before. A gift from the version with four bare fires has no number: it gets the next free one. */
export const given = (st) => { const free = [1, 2, 3, 4].filter((i) => !st.o.some((q) => q.i === i)); return st.o.map((q) => q.i ? q : { ...q, i: free.shift() }); };
export function summitTick() {
  for (const s of babelSites()) {
    if (s.st !== "done") continue; const id = idOf(s), st = towerState(id); if (st.dead) continue;
    const dim = world.getDimension("overworld"), c = middle(s), close = world.getAllPlayers().some((p) => p.dimension.id === dim.id && Math.hypot(p.location.x - s.x, p.location.z - s.z) < SEEN);
    const f = fights.get(id); if (!close) { if (f && f.stage === "hung") drop(f); continue; }
    if (f) { if (f.stage === "hung" && !f.busy) for (let i = 1; i < 5; i++) if (!S.framed(dim, c, i)) S.frame(dim, c, i); continue; }          // a frame that was knocked off comes back
    const [px, pz] = S.points()[0], corners = [[px, pz - 2], ...[1, 2, 3, 4].map((i) => { const a = S.altar(i); return [a.x, a.z]; })]; try { if (corners.some(([x, z]) => !dim.getBlock({ x: c.x + x, y: c.y, z: c.z + z }))) continue; } catch { continue; }          // all of the summit must be awake
    for (const e of dim.getEntities({ families: [FAMILY], location: c, maxDistance: 60 })) try { e.remove(); } catch {}          // left over from a world that was closed in the middle
    let top; try { top = dim.getBlock({ x: c.x + px, y: c.y + S.POST_HIGH - 1, z: c.z + pz }); } catch {}
    if (!top || top.isAir) S.lay(dim, c);          // new, or a tower that was rebuilt
    const G = given(st).map((q) => q.i); for (const i of G) { S.fire(dim, c, i, true); S.run(dim, c, i, 0, 99); } if (G.length === 4) S.run(dim, c, 0, 0, 99);          // what was given still burns
    hang(standing(dim, c, { id }));
  }
}
const kindOf = (id) => Object.keys(OFFERINGS).find((k) => OFFERINGS[k].some((q) => id === q || id === `${q}_b` || id === `${q}_c`));
/** May this lie on altar i? "" or why not. */
function refused(st, i, typeId) {
  const k = kindOf(typeId ?? ""), G = given(st); if (G.some((q) => q.i === i)) return "This fire burns already.";
  if (!k) return "The frame is empty. It wants something holy, or something that is not."; return G.some((q) => q.k === k) ? `${OFFER_NAME[k][0].toUpperCase()}${OFFER_NAME[k].slice(1)} has been given already.` : "";
}
/** Something is given at altar i. hung: the game has put it into the frame itself; else it is taken from the hand here. Returns what happened. */
export function offer(player, site, i, typeId, hung = false) {
  const id = idOf(site), st = towerState(id), f = fights.get(id), k = kindOf(typeId ?? ""); if (st.dead) return "dead"; if (!f || f.stage !== "hung") return "no"; if (f.busy) return "busy";
  if (st.o.length >= 4) { wake(f); return "wake"; } const no = refused(st, i, typeId); if (no) { say(player, "§7§o" + no); return "no"; }
  if (!hung) try { if (String(player.getGameMode?.()).toLowerCase() !== "creative") { const c = player.getComponent("minecraft:inventory").container, n = player.selectedSlotIndex, it = c.getItem(n); if (it.amount > 1) { it.amount--; c.setItem(n, it); } else c.setItem(n, undefined); } } catch (e) { warnOnce("humbaba-take", e); }
  const o = [...given(st), { k, i }], last = o.length === 4; keep(id, { ...st, o }); f.busy = true; sound(f, "respawn_anchor.charge", fireAt(f.star.c, i), 0.6, 2); say(player, last ? "§4§oThat was the last one." : `§6§o${o.length} of 4.`);
  later(f, BURNS, () => { f.busy = false; strike(f, i, last); if (last) f.busy = true; });          // it hangs there for a moment, and then the sky takes it
  return "given";
}
/** The frame, the stone behind it and the fire before it all mean the same altar: on a phone nobody hits a frame at the first try. */
export function onUse(e) {
  const b = e.block; if (!b || Math.abs(b.y - ARENA_Y - 5) > 12) return; const s = babelSites().find((q) => Math.abs(q.x - b.x) <= 18 && Math.abs(q.z - b.z) <= 18); if (!s) return;
  const id = idOf(s), st = towerState(id), c = middle(s), P = S.points(), x = b.x - c.x, z = b.z - c.z, y = b.y - c.y, player = e.player, it = e.itemStack?.typeId, f = fights.get(id); if (st.dead) return;
  for (let i = 1; i < 5; i++) {
    const a = S.altar(i), inFrame = x === a.frame.x && z === a.frame.z && y === 1; if (!inFrame && !(x === a.x && z === a.z && y >= 0 && y < 4) && !(x === P[i][0] && z === P[i][1] && y === 0)) continue;
    const ok = f?.stage === "hung" && !f.busy && !f.waits && e.isFirstEvent !== false && (st.o.length >= 4 || !refused(st, i, it)), hang = ok && inFrame && st.o.length < 4; if (!hang) e.cancel = true;          // only the right thing gets into a frame at all
    if (hang) { f.waits = true; const slot = player.selectedSlotIndex, had = count(player, slot, it); system.runTimeout(() => { f.waits = false; try { offer(player, s, i, it, had === undefined || count(player, slot, it) < had); } catch (q) { warnOnce("humbaba-offer", q); } }, 2); }
    else if (e.isFirstEvent !== false) system.run(() => { try { offer(player, s, i, it); } catch (q) { warnOnce("humbaba-offer", q); } }); return;
  }
  if (x === P[0][0] && z === P[0][1] && st.o.length >= 4 && f?.stage === "hung" && !f.busy) { e.cancel = true; system.run(() => wake(f)); }
}
/** How many lie in that place of the hand; undefined for somebody whose hand never empties. */
function count(p, slot, id) { try { if (String(p.getGameMode?.()).toLowerCase() === "creative") return undefined; const it = p.getComponent("minecraft:inventory").container.getItem(slot); return it?.typeId === id ? it.amount : 0; } catch { return undefined; } }
/** All of it by itself, wherever you like: star, post, four bolts, the eye. What stood there is written down and comes back afterwards (cheat, and the zoo's court). */
const UNDO = "qol:humbaba_undo", undone = () => { try { return JSON.parse(world.getDynamicProperty(UNDO) ?? "{}"); } catch { return {}; } };
export function restore(dim) { const all = undone(), was = all[dim.id]; if (!was) return; const left = S.undo(dim, was); if (left.length) all[dim.id] = left; else delete all[dim.id]; try { world.setDynamicProperty(UNDO, JSON.stringify(all)); } catch (e) { warnOnce("humbaba-undo", e); } }
export function ceremony(dim, c, opts = {}) {
  restore(dim); const was = []; S.lay(dim, c, { r: opts.r, altars: opts.altars, was }); try { world.setDynamicProperty(UNDO, JSON.stringify({ ...undone(), [dim.id]: [...(undone()[dim.id] ?? []), ...was] })); } catch (e) { warnOnce("humbaba-undo", e); }
  const f = standing(dim, c, opts); f.show = true; f.after = () => restore(dim); hang(f); [1, 2, 3, 4].forEach((i, n) => later(f, 40 + n * 44, () => strike(f, i, n === 3))); return f;
}
/** Cheats: any part of the fight, right here, without a tower. */
export function fightHere(player, ph = "1") {
  const l = player.location, v = player.getViewDirection(), n = Math.hypot(v.x, v.z) || 1, base = { x: Math.floor(l.x + v.x / n * 12) + 0.5, y: Math.floor(l.y), z: Math.floor(l.z + v.z / n * 12) + 0.5 }, key = `here${player.dimension.id}`; const old = fights.get(key); if (old) drop(old); restore(player.dimension);
  const f = start(player.dimension, base, { reach: 40 }); f.yaw = facing(f, l); f.song = SONG[ph]; const up = BODIES[ph].acts.roar ? "roar" : "stagger"; body(f, String(ph), up); f.stage = "change"; later(f, BODIES[ph].acts[up].n, () => ready(f)); return f;
}
export function stopHere(player) { let n = 0; for (const f of [...fights.values()]) if (f.dim.id === player.dimension.id && !f.id && !f.arena) { drop(f); n++; } for (const e of player.dimension.getEntities({ families: [FAMILY], location: player.location, maxDistance: 90 })) if (![...fights.values()].some((f) => f.e?.id === e.id)) try { e.remove(); } catch {} restore(player.dimension); return n; }
/** Cheats: the whole of it from the first bolt, here, where you look. */
export function summonHere(player) { stopHere(player); const l = player.location, v = player.getViewDirection(), n = Math.hypot(v.x, v.z) || 1; return ceremony(player.dimension, { x: Math.floor(l.x + v.x / n * 6), y: Math.floor(l.y), z: Math.floor(l.z + v.z / n * 6) }, { reach: 15 }); }
export function toSummit(player) {
  const s = babelSites().filter((q) => q.st === "done").sort((a, b) => Math.hypot(a.x - player.location.x, a.z - player.location.z) - Math.hypot(b.x - player.location.x, b.z - player.location.z))[0]; if (!s) return false;
  player.teleport({ x: s.x + 0.5, y: ARENA_Y + 1.1, z: s.z + 12.5 }, { dimension: world.getDimension("overworld"), facingLocation: { x: s.x, y: ARENA_Y + 6, z: s.z - S.R } }); return true;
}
/** For the lab and the report card (tests/boss_card.mjs): one fight on a summit that is laid already. */
export function labStart(dim, c) { const f = standing(dim, c, { id: "t" }); hang(f); wake(f); return f; }
export function humbabaReset() { fights.clear(); }
export function initHumbaba() {
  bigTargets.push(limbAt); K.listen();
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => { try { onUse(e); } catch (x) { warnOnce("humbaba-use", x); } });
  system.runInterval(timed("humbaba", () => { for (const f of [...fights.values()]) try { step(f); } catch (e) { warnOnce("humbaba-step", e); } }), 1);
  system.runInterval(timed("humbaba", () => { try { summitTick(); } catch (e) { warnOnce("humbaba-summit", e); } }), 20);
}
