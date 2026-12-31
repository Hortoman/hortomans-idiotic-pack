// THE PALE HYDRA (T50). His orders and answers: .synaptic/playgrounds/T50-pale-hydra/fight.md. How a fight is made: .synaptic/knowledge/building/boss-fights.md
//   1 whole            only the head can be hurt. Spent: it cracks into one mouth, four ways
//   2 four-way mouth   head blows, or a wall it runs into, bring it down. Then climb: the stakes along the neck. Torn out: the neck parts, and it throws you
//   3 two heads        each has its own strength and comes back if you leave it. Both down: climb, the stakes over the ribs. The chest opens
//   4 open chest       the heads share you out: caught by them, you go into the chest. Down again: the stakes at the hips. It tears in two
//   R, L the twins     nothing to hit. What bites at you and meets the other half makes both angrier. Enough of that, and they find each other
// It counts its health itself (S.own): the entity takes no damage. Joints, blows and clips: hydra_data.js, written by tools/hydra/install.py. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { BODIES } from "./hydra_data.js";
import { bigTargets } from "./chainsword.js";
import { near as nearest } from "./boss_brain.js";
import { bossKit, set, rnd, xyz, say, sound, dust, shake, later, fair, around, prey, at, facing, solid, alive } from "./boss_kit.js";

export const JOINTS = 21, FAMILY = "qol_hydra", HOME_R = 24;                          // 0 middle, 1 shoulders, 2 hips, 3 tail, then right 4 to 8 and left 9 to 13: neck, neck, nape, snout, chin; 14, 15 hands, 16, 17 feet, 18, 19 elbows, 20 the hollow
const LIMB = { headR: [[6, 7, 0.75], [6, 8, 0.6]], headL: [[11, 12, 0.75], [11, 13, 0.6]], head: [[6, 7, 0.9], [6, 8, 0.7]], neck: [[4, 5, 0.65], [5, 6, 0.65], [9, 10, 0.65], [10, 11, 0.65]], handR: [[18, 14, 0.6]], handL: [[19, 15, 0.6]], footR: [[2, 16, 0.6]], footL: [[2, 17, 0.6]], belly: [[1, 0, 1.7], [0, 2, 1.7]], maw: [[1, 20, 1.5], [20, 0, 1.5]] };
const FLESH = [[6, 7, 0.8, "headR"], [6, 8, 0.65, "headR"], [11, 12, 0.8, "headL"], [11, 13, 0.65, "headL"], [20, 20, 1.1, "maw"], [1, 0, 1.7, "trunk"], [0, 2, 1.6, "trunk"], [4, 5, 0.6, "trunk"], [5, 6, 0.6, "trunk"], [9, 10, 0.6, "trunk"], [10, 11, 0.6, "trunk"], [18, 14, 0.5, "trunk"], [19, 15, 0.5, "trunk"], [2, 16, 0.6, "trunk"], [2, 17, 0.6, "trunk"]];
const GONE = { 1: new Set(["maw"]), 2: new Set(["maw"]), 3: new Set(["maw"]), R: new Set(["headL", "maw"]), L: new Set(["headL", "maw"]) };
// ---- what it can do. at: from the table of reach (REACH in hydra_test.mjs), never guessed
const legs = (w = 1) => ({
  paw_r: { at: [2.4, 6.6], w: 19 * w, cd: 50, cost: 1, any: true, close: true, when: (s) => s.a > -20 }, paw_l: { at: [2.4, 6.6], w: 19 * w, cd: 50, cost: 1, any: true, close: true, when: (s) => s.a < 20 },
  mule_r: { at: [3.6, 8.4], w: 20, cd: 70, cost: 1, behind: true, when: (s) => s.a > 0 }, mule_l: { at: [3.6, 8.4], w: 20, cd: 70, cost: 1, behind: true, when: (s) => s.a <= 0 },
  mince: { at: [1.8, 8.6], fit: { d: 6.6, by: 0.2 }, w: 34 * w, cd: 130, cost: 2, heavy: true, close: true, strikes: [], danger: [28, 46], until: 24, lock: 41 }, nip: { at: [6.6, 10.6], w: 20 * w, cd: 44, cost: 1, any: true, lock: 6 }, belly: { at: [0, 3.6], w: 24, cd: 64, cost: 1, any: true, all: true, close: true }, charge: { at: [9.5, 24], w: 26, cd: 170, cost: 2.5, heavy: true, far: true, soft: 5, lock: 8 },
});
export const MOVES = {
  1: { ...legs(), snap: { at: [8.5, 15.5], far: true, fit: { d: 13.5, by: 0.12 }, w: 34, cd: 60, cost: 1.5, lock: 7 }, peck: { at: [8, 16.5], fit: { d: 13.5, by: 0.2 }, w: 30, cd: 40, cost: 1, lock: 11 }, reap_r: { at: [7.5, 15.5], fit: { d: 13, by: 0.12 }, w: 37, cd: 110, cost: 2, any: true }, reap_l: { at: [7.5, 15.5], fit: { d: 13, by: 0.12 }, w: 37, cd: 110, cost: 2, any: true }, hammer: { at: [8, 15.5], fit: { d: 12.5, by: 0.12 }, lock: 11, w: 14, cd: 130, cost: 2, heavy: true }, hammer_late: { slow: true, at: [8, 15.5], fit: { d: 13, by: 0.12 }, lock: 11, w: 26, cd: 150, cost: 2, heavy: true } },
  2: { ...legs(), gape: { at: [8.5, 17], far: true, fit: { d: 13.5, by: 0.12 }, w: 34, cd: 110, cost: 2, heavy: true, strikes: [], danger: BODIES[2].acts.gape.danger, lock: 7 }, peck: { at: [9.5, 16.5], fit: { d: 13.5, by: 0.1 }, w: 26, cd: 36, cost: 1, lock: 11 }, reap_r: { at: [7.5, 14.6], fit: { d: 13, by: 0.12 }, w: 25, cd: 110, cost: 2, any: true }, reap_l: { at: [7.5, 14.6], fit: { d: 13, by: 0.12 }, w: 25, cd: 110, cost: 2, any: true }, hammer: { at: [8, 15.5], fit: { d: 12.5, by: 0.12 }, lock: 11, w: 14, cd: 120, cost: 2, heavy: true }, scream: { at: [0, 10], w: 16, cd: 420, cost: 2, any: true, strikes: [], danger: BODIES[2].acts.scream.danger } },
  3: { ...legs(), peck_r: { at: [9, 16.5], w: 20, cd: 36, cost: 1, arm: "headR", lock: 11 }, peck_l: { at: [9, 16.5], w: 20, cd: 36, cost: 1, arm: "headL", lock: 11 }, pecks: { strikes: BODIES[3].acts.pecks.hit.map(([a, b, l, n]) => [a, b, l, n * 0.8]), at: [8.5, 15.5], fit: { d: 13, by: 0.12 }, w: 22, cd: 150, cost: 2.5, lock: 11 }, scissor: { at: [9, 15.5], fit: { d: 13.5, by: 0.12 }, lock: 11, w: 20, cd: 120, cost: 2, heavy: true }, feint: { slow: true, at: [10, 16.5], w: 16, cd: 170, cost: 1.5, arm: "headL", lock: 11 }, hammers: { at: [8, 16], fit: { d: 12.5, by: 0.12 }, lock: 11, w: 14, cd: 150, cost: 2, heavy: true }, reap_r: { at: [7.5, 15.5], fit: { d: 13, by: 0.12 }, w: 18, cd: 110, cost: 2, any: true }, reap_l: { at: [7.5, 15.5], fit: { d: 13, by: 0.12 }, w: 18, cd: 110, cost: 2, any: true } },
  4: { ...legs(0.8), herd: { at: [9, 18], fit: { d: 14.5, by: 0.12 }, w: 32, cd: 150, cost: 2, heavy: true, strikes: [], danger: BODIES[4].acts.herd.danger, lock: 6 }, maw: { at: [2, 9.5], w: 26, cd: 130, cost: 2, heavy: true, aim: 1.4 }, inhale: { at: [4, 15], w: 18, cd: 300, cost: 2, far: true, soft: 3, strikes: [], danger: BODIES[4].acts.inhale.danger, until: 50 }, pecks: { at: [8.5, 16], fit: { d: 13, by: 0.12 }, w: 22, cd: 110, cost: 2 }, scissor: { at: [9, 16.5], fit: { d: 15.6, by: 0.12 }, lock: 11, w: 17, cd: 120, cost: 2 }, hammers: { at: [8, 15.5], fit: { d: 12.5, by: 0.12 }, lock: 15, w: 13, cd: 130, cost: 2, heavy: true } },
};
const half = { mince: { at: [1.8, 8.6], fit: { d: 6.6, by: 0.2 }, w: 34, cd: 150, cost: 0, close: true, strikes: [], danger: [27, 45], until: 23, lock: 39 },  snatch: { at: [6, 14], w: 40, cd: 34, cost: 0, strikes: [], danger: BODIES.R.acts.snatch.danger, aim: 6, far: true, soft: 5, lock: 7 }, whip: { at: [7, 12.5], fit: { d: 9.8, by: 0.16 }, w: 18, cd: 60, cost: 0, any: true }, pounce: { at: [11, 20], w: 24, cd: 70, cost: 0, aim: 5.4, soft: 4 } };
MOVES.R = half; MOVES.L = { ...half };
export const TEMPER = {
  1: { think: [20, 48], ring: 13, aim: 10, turn: 3.13, breath: 8, rest: [50, 70], on: 0.5, lead: 0.45, stand: 0.35, heft: 0.012, prowl: 0.25 }, 2: { think: [12, 36], ring: 13, aim: 10, turn: 3.83, breath: 9, rest: [46, 64], on: 0.6, lead: 0.53, stand: 0.3, heft: 0.016, prowl: 0.35, mix: { p: 0.3, light: true } },
  3: { think: [8, 28], ring: 13, aim: 10, turn: 4.0, breath: 10, rest: [44, 60], on: 0.65, lead: 0.56, stand: 0.3, heft: 0.016, prowl: 0.35, mix: { p: 0.4, light: true } }, 4: { think: [8, 26], ring: 12.5, aim: 9, turn: 4.0, breath: 10, rest: [44, 60], on: 0.6, lead: 0.61, stand: 0.3, heft: 0.016, prowl: 0.3, mix: { p: 0.35, light: true } },
  R: { think: [4, 22], ring: 10, aim: 6, turn: 6.95, breath: 999, rest: [20, 30], on: 0.3, lead: 0.73, stand: 0.05, heft: 0.05, prowl: 0.95 },
};
TEMPER.L = { ...TEMPER.R, think: [8, 30] };
for (const n in TEMPER) TEMPER[n].pace = BODIES[n].acts.walk.pace / 20;

// ---- sounds: the game's own, borrowed. Its own voice comes later
const NOISE = {
  chatter_short: (f, q) => { for (let i = 0; i < 9; i++) later(f, i * 2, () => sound(f, "hit.bone_block", q(), 1.6 + Math.random() * 0.3, 1.6)); }, click: (f, q) => sound(f, "hit.bone_block", q(), 1.8, 1.5), snap: (f, q) => { sound(f, "mob.ravager.bite", q(), 0.7, 3); sound(f, "land.bone_block", q(), 0.6, 3); }, creak: (f, q) => sound(f, "mob.zombie.woodbreak", q(), 0.35, 1.2), swish: (f, q) => sound(f, "mob.phantom.swoop", q(), 0.5, 2.4),
  grunt: (f, q) => sound(f, "mob.hoglin.angry", q(), 0.5, 2), breath: (f, q) => sound(f, "mob.horse.breathe", q(), 0.35, 2.4), gasp: (f, q) => sound(f, "mob.horse.breathe", q(), 0.6, 3), roar: (f, q) => { sound(f, "mob.warden.roar", q(), 1.25, 4); shake(f, f.loc, 0.25, 0.8, 34); }, wail: (f, q) => { sound(f, "mob.ghast.scream", q(), 0.55, 3); sound(f, "mob.warden.roar", q(), 1.7, 2); }, pain: (f, q) => sound(f, "mob.ravager.hurt", q(), 0.5, 3),
  thud: (f) => { sound(f, "mace.heavy_smash_ground", f.loc, 0.6, 3); shake(f, f.loc, 0.35, 0.4, 34); ring(f, f.loc, 3); }, step: (f) => sound(f, "mob.ravager.step", f.loc, 0.5, 1.6), gallop: (f) => { sound(f, "mob.ravager.step", f.loc, 0.8, 2); dust(f, "qol:dust_ring", f.loc); }, drag: (f) => sound(f, "mob.slime.squish", f.loc, 0.35, 1.2),
  crash: (f, q) => { sound(f, "random.explode", q(), 1.2, 2); sound(f, "land.bone_block", q(), 0.4, 3); shake(f, f.loc, 0.5, 0.5, 34); }, tear: (f, q) => { sound(f, "mob.slime.squish", q(), 0.4, 4); sound(f, "mob.zombie.woodbreak", q(), 0.5, 3); gore(f, q(), 10); }, burst: (f, q) => { sound(f, "mob.slime.squish", q(), 0.6, 4); gore(f, q(), 16); }, chew: (f, q) => { sound(f, "mob.ravager.bite", q(), 0.6 + Math.random() * 0.3, 2.4); gore(f, q(), 6); },
  clack: (f, q) => { sound(f, "hit.bone_block", q(), 1.5 + Math.random() * 0.25, 1.7); }, clack_low: (f) => sound(f, "hit.bone_block", J(f, 20), 0.8 + Math.random() * 0.15, 2),
  grind: (f) => { const q = J(f, 20); q.y += 0.7; sound(f, "hit.bone_block", q, 0.6 + Math.random() * 0.2, 2.2); sound(f, "mob.ravager.bite", q, 0.55 + Math.random() * 0.2, 1.8); sound(f, "mob.slime.squish", q, 0.5, 2); gore(f, q, 9); for (let i = 1; i < 4; i++) later(f, i * 2, () => sound(f, "land.bone_block", q, 0.9 + Math.random() * 0.4, 1.4)); },
  ram: (f) => { sound(f, "mace.heavy_smash_ground", f.loc, 1, 2.4); sound(f, "land.bone_block", f.loc, 0.45, 3); shake(f, f.loc, 0.25, 0.3, 30); gore(f, { x: f.loc.x, y: f.loc.y + 3, z: f.loc.z }, 6); },
  goop: (f) => { puddle(f); sound(f, "mob.slime.big", f.loc, 0.4, 3); }, slump: (f) => { sound(f, "mob.slime.big", f.loc, 0.35, 3); sound(f, "mob.slime.squish", f.loc, 0.3, 3); for (let i = 0; i < 5; i++) gore(f, { x: f.loc.x + rnd(-6, 6), y: f.loc.y + 0.4, z: f.loc.z + rnd(-6, 6) }, 6); shake(f, f.loc, 0.12, 0.3, 30); }, bubble: (f) => { for (let i = 0; i < 6; i++) later(f, i * 3 + 1, () => { sound(f, "bubble.pop", f.loc, 0.4 + Math.random() * 0.4, 2); sound(f, "mob.slime.small", f.loc, 0.4, 1.4); }); },
  inhale: (f, q) => sound(f, "mob.warden.sonic_charge", q(), 0.5, 3), scream: (f, q) => sound(f, "mob.ghast.scream", q(), 0.8, 4), twitch: (f, q) => sound(f, "land.bone_block", q(), 1.2, 1), hit: () => {}, throw: () => {}, bite1: () => {}, bite2: () => {},
  staples_head: (f, q) => { for (let i = 0; i < 5; i++) later(f, i * 2, () => { sound(f, "fall.chain", q(), 1.4 + Math.random() * 0.4, 1.4); gore(f, q(), 2); }); }, staples_neck: (f) => { for (let i = 0; i < 6; i++) later(f, i * 2, () => sound(f, "fall.chain", f.loc, 1.2 + Math.random() * 0.5, 1.6)); }, laces: (f) => { sound(f, "fall.chain", f.loc, 0.8, 3); sound(f, "mob.zombie.woodbreak", f.loc, 0.7, 3); },
};
/** what it dissolves into. It outlives the fight by some seconds, so it is cleared by the world's clock, not by the fight's */
function puddle(f) { try { const e = f.dim.spawnEntity("qol:hydra_goop", { x: f.loc.x, y: f.loc.y + 0.02, z: f.loc.z }); system.runTimeout(() => { try { if (alive(e)) e.remove(); } catch {} }, 342); } catch (e) { warnOnce("hydra-goop", e); } }
const J = (f, i) => { const p = K.pose(f); return p ? xyz(p[i]) : { ...f.loc }; };
/** n: how bloody. One puff of qol:gore is 12 drops already, so a third of n puffs is plenty: 30 of them at once were 360 drops in one tick */
const gore = (f, q, n) => { for (let i = 0; i < Math.max(1, Math.round(n / 3)); i++) dust(f, "qol:gore", { x: q.x + rnd(-1, 1), y: q.y + rnd(-0.5, 0.9), z: q.z + rnd(-1, 1) }); };
const ring = (f, q, r) => { for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; dust(f, "qol:dust_ring", { x: q.x + Math.cos(a) * r, y: f.loc.y + 0.2, z: q.z + Math.sin(a) * r }); } };
const TWIN = (f) => f.ph === "R" || f.ph === "L", D2 = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), all = (f, t) => { if (f.foes && !t.startsWith("§4")) return; for (const p of around(f, 48)) say(p, t); };          // among beasts nobody needs to be told how to climb it

/** CHAINS: what opens what, once it has hit. The neck takes your feet, the hammer or the open mouth comes down on whoever lies there, and then it chews */
const reaps = (to) => ({ reap_r: { to: [...to, "reap_l"], slow: 30 }, reap_l: { to: [...to, "reap_r"], slow: 30 } });
export const SETS = {
  1: { ...reaps(["hammer", "snap"]), hammer: { to: ["mince", "snap"], slow: 24 }, hammer_late: { to: ["mince", "snap"], slow: 24 }, charge: { to: ["mince", "snap"], slow: 24 } },
  2: { ...reaps(["hammer", "gape"]), scream: { to: ["charge", "gape"], slow: 40 }, hammer: { to: ["gape", "mince"], slow: 24 }, charge: { to: ["mince", "gape"], slow: 24 } },
  3: { ...reaps(["scissor", "hammers"]), scissor: { to: ["mince", "hammers"], slow: 24 }, hammers: { to: ["mince", "scissor"], slow: 24 }, charge: { to: ["mince", "scissor"], slow: 24 } },
  4: { scissor: { to: ["herd", "hammers"], slow: 30 }, hammers: { to: ["herd", "mince"], slow: 24 }, pecks: { to: ["herd"], p: 0.6 }, maw: { to: ["mince", "herd"], slow: 24 }, charge: { to: ["maw", "mince"], slow: 24 } },
};
/** ONE BLOW OUT OF THE OTHER (T59): `hammer_from_reap_r` is drawn to begin where the neck lies when the sweep has gone by (tools/hydra/attacks.py: FLOWS). It is the same blow, only the way home is missing. NEXT: what may follow what, for each body */
export const base = (name) => name.split("_from_")[0], NEXT = {};
for (const b of "1234") { NEXT[b] = {}; for (const n of Object.keys(BODIES[b].acts)) { const [to, from] = n.split("_from_"); if (!from) continue; (NEXT[b][from] ??= []).push(n); const m = MOVES[b][to], a = BODIES[b].acts[n], off = (a.danger ?? a.hit[0])[0] - (BODIES[b].acts[to].danger ?? BODIES[b].acts[to].hit[0])[0]; MOVES[b][n] = { ...m, w: 0, cd: 0, cost: 0.6, far: undefined, when: undefined, flow: true, ...(m.danger ? { danger: a.danger } : m.strikes?.length ? { strikes: m.strikes.map((q) => [q[0] + off, q[1] + off, q[2], q[3]]) } : {}), ...(m.until ? { until: m.until + off } : {}) }; } if (NEXT[b].hammer && MOVES[b].hammer_late) NEXT[b].hammer_late = NEXT[b].hammer; }
for (const b of "1234") for (const n of Object.keys(MOVES[b])) if (n !== base(n) && SETS[b][base(n)]) SETS[b][n] = SETS[b][base(n)];
const MOST = { 1: 2, 2: 2, 3: 3, 4: 3 }, ODDS = { 1: 0.5, 2: 0.6, 3: 0.65, 4: 0.7 };          // how many blows may run into each other, and how often one does that has hit nobody
/** The blow has gone by. Does the next one come out of it, before the neck is back? After a hit nearly always; after a miss now and then, but never after one of the great blows: who has stepped out of that one has earned his turn */
function flow(f, p) {
  if (f.mode !== "act" || !f.move) { f.flows = 0; return; } const n = NEXT[f.ph]?.[base(f.move)]; if (!n || f.act !== f.move || f.held || !p || f.stage !== "fight" || f.clunk === f.said) return; const a = BODIES[f.ph].acts[f.move], end = Math.max(...(a.hit ?? [a.danger]).map((q) => q[1])) + 2; if (f.t !== end) return; if (!f.move.includes("_from_")) f.flows = 0;
  const hit = f.owed?.sure && f.owed.by === f.beganAt, q = hit ? f.owed.p : p; if ((f.flows ?? 0) >= MOST[f.ph] + (hit ? 1 : 0) || !hit && (MOVES[f.ph][f.move].heavy || Math.random() > ODDS[f.ph] * (1.35 - 0.7 * K.vigour(f)) || f.mem.breath <= 0)) return;
  const s = K.see(f, q); if (Math.abs(s.a) > (hit ? 75 : 50)) return; const can = n.filter((k) => { const m = MOVES[f.ph][k]; return s.d > m.at[0] - 1 && s.d < m.at[1] + 0.8 && !(m.arm && f.mem.broken.has(m.arm)); }); if (!can.length) return;
  const to = hit ? f.owed.q.to : [], wish = can.filter((k) => to.includes(k) || to.includes(base(k))), from_ = wish.length ? wish : can, k = from_[Math.floor(Math.random() * from_.length)], from = f.move, c = f.flows ?? 0; f.owed = undefined; f.target = q.id; K.begin(f, k); f.flows = c + 1; f.mem.breath = Math.max(hit ? 1 : 0, f.mem.breath); if (hit) { f.chain_ = (f.chain_ ?? 0) + 1; K.S.on.chained?.(f, from, k, q); }
}
const K = bossKit({
  family: FAMILY, bodies: BODIES, joints: JOINTS, limb: LIMB, flesh: FLESH, gone: GONE, moves: MOVES, temper: TEMPER, harm: 2.5, heft: 0.4, learn: true, combo: { window: 54, step: 0.2, cap: 1.7 }, sets: SETS, heals: true, earn: { ticks: 38, near: 3, every: 130, soft: 1.45, brace: 0.6 }, counter: 1.35, crowd: 0.8, beasts: 2, reach: HOME_R, fury: 0.35, rage: 0.4, tread: 3.4, lift: 0.55, floor: 0.36, own: true, lap: 4.2, hind: 9.5, gap: 17, hand: 4.5, meets: (f) => f.ph === "3" && f.pool?.R <= 0 ? "headL" : "headR", feet: { 1: [14, 15, 16], 2: [14, 15, 16], 3: [14, 15, 16], 4: [14, 15, 16], R: [14, 16], L: [14, 16] },
  on: {
    event, during, hurt, tick, stage, own: team, woken: (f) => wake(f),
    ended: (f, p, m) => { if (f.held) K.freeHeld(f); return false; }, lost: (f) => { if (f.foes) { f.alone = 0; return; } const h = home(f); if (h) h.won = true; gone(f); }, bit: (f, p) => { const l = p.location; dust(f, "qol:gore", { x: l.x, y: l.y + 1.2, z: l.z }); sound(f, "mob.ravager.bite", l, 0.8); },
    step: (f, q) => { sound(f, "mob.ravager.step", q, 0.5, 1.8); dust(f, "qol:dust_ring", q); shake(f, q, 0.05, 0.12, 12); }, slam: (f, q, r) => { sound(f, "mace.heavy_smash_ground", q, 0.7, 3); shake(f, q, 0.35, 0.35, 30); ring(f, q, r * 0.6); },
    tired: (f) => all(f, "§7§oIt has to breathe."), rage: (f) => all(f, "§4§o" + RAGE[f.ph]), broken: (f, part, q) => { gore(f, q ?? f.loc, 8); sound(f, "mob.zombie.woodbreak", f.loc, 0.5, 4); }, shot: (f, e) => { const l = e.location ?? f.loc, q = [l.x, l.y, l.z], M = K.pose(f); if (!M) return; let best; for (const [a, b, r, part] of FLESH) { if (GONE[f.ph]?.has(part)) continue; const n = nearest(q, q, M[a], M[b]).d - r; if (!best || n < best[0]) best = [n, part]; } if (best && best[0] < 1.2) hurt(f, best[1], l, true, 5, e.source); },
  },
});
const RAGE = { 1: "It has stopped watching.", 2: "It opens wider than it should.", 3: "They have begun to agree.", 4: "It is hungry in three places.", R: "", L: "" };
export const kit = K, hydraSong = K.songFor, { fights, step, pose } = K;
function event(f, what) { const head = 7; NOISE[what]?.(f, () => J(f, head)); if (what === "throw") fling(f); if (what === "bite1" && f.held) K.harm(f, f.held.p, 3); if (what === "bite2" && f.held) { K.harm(f, f.held.p, TWIN(f) ? 3.4 : 3.6); NOISE.grind(f); } }

// ---- what can be hurt, and what that does
/** the head that is hit is seen to be hit, whatever it is doing: a short clip laid over the move. 0 both, 1 right, 2 left */
function flinch(f, part) { const s = f.ph === "1" || f.ph === "2" ? 0 : part === "headR" ? 1 : part === "headL" ? 2 : 0, k = f.kick = (f.kick ?? 0) + 1; set(f.e, "qol:ouch", 1 + s * 2 + k % 2); }
const life = (f) => { try { return f.e.getComponent("minecraft:health"); } catch { return undefined; } };
/** Its health is a bar the script moves: never to nothing, for the last step is always a scene. */
function drain(f, n) { const h = life(f); if (!h) return 1; const v = Math.max(1, h.currentValue - n); try { h.setCurrentValue(v); } catch (e) { warnOnce("hydra-drain", e); } return v - 1; }
const refill = (f, share) => { const h = life(f); try { h?.setCurrentValue(BODIES[f.ph].health * share); } catch (e) { warnOnce("hydra-refill", e); } };
function hurt(f, part, q, game, n = 1, p) {
  if (f.stage === "sleep") return wake(f);
  if (f.stage !== "fight") return;
  if (TWIN(f)) { dust(f, "qol:gore", q); if (p && f.clock > (f.told ?? 0)) { f.told = f.clock + 160; say(p, "§7§oIt does not even notice. §fLet them find each other."); } return; }
  if (part === "trunk" || part === "maw" && f.act !== "maw" && f.act !== "inhale") { sound(f, "hit.bone_block", q, 0.5, 1); if (p && f.clock > (f.told ?? 0)) { f.told = f.clock + 200; say(p, "§7§oIt closes again. §fThe head."); } return; }
  flinch(f, part); dust(f, "qol:gore", q); sound(f, "hit.bone_block", q, 0.8 + Math.random() * 0.2, 1.4); sound(f, "mob.slime.squish", q, 0.7, 1); if (f.clock > (f.cry ?? 0)) { f.cry = f.clock + 30 + rnd(0, 40); NOISE.pain(f, () => q); }
  const open = f.act === "pant" || f.act === "crash" || f.act === "stagger", k = K.worth(f) * (open && !K.bared(f) ? 1.35 : 1);
  if (f.ph === "3" && part !== "maw") {                                             // two heads: each has half of the bar, and only what is left of it can be taken there
    const s = part === "headL" ? "L" : "R", was = f.pool[s]; if (was <= 0) return; f.pool[s] = Math.max(0, was - n * k); drain(f, was - f.pool[s]);
    if (f.pool[s] <= 0) { if (f.pool.L <= 0 && f.pool.R <= 0) return fall(f); f.dazed = { s, until: f.clock + 900 }; f.mem.broken.add(part); all(f, s === "R" ? "§fThe right head hangs. §7The other one has seen it." : "§fThe left head hangs. §7The other one has seen it."); stun(f, "stagger"); } return;
  }
  if (drain(f, n * k) > 0) return; f.ph === "1" ? crack(f) : fall(f);
}
function stun(f, name) { K.freeHeld(f); f.mode = "act"; f.move = undefined; f.landed = true; K.setAct(f, name); f.vx = f.vz = undefined; }
/** Its voice while it only watches: the nearer you are, the faster its teeth go, and right under it they do not stop. When it strikes, the drawn moves have teeth of their own and this is still. Rounds as in tools/hydra/install.py: CHAT */
const CHAT = { 1: [6, 24, 1], 2: [3, 27, 5], 3: [2, 16, 8] };
function teeth(f) {
  const c = f.chat ??= { n: 0, at: 0 }; if (f.clock % 8 === 0) { let n = 0; if (f.mode === "think" && !f.tired && f.act !== "idle") { const p = prey(f, 40).filter(fair).sort((a, b) => D2(a.location, f.loc) - D2(b.location, f.loc))[0], d = p ? D2(p.location, f.loc) : 99; n = d < 8 ? 3 : d < 13 ? 2 : d < 19 ? 1 : 0; } if (n !== c.n) { c.n = n; c.at = f.clock; set(f.e, "qol:chat", n); } } else if (c.n && f.mode !== "think") { c.n = 0; set(f.e, "qol:chat", 0); }
  if (!c.n) return; const [p, L, k] = CHAT[c.n], t = (f.clock - c.at) % (f.ph === "3" ? 2 * L : L), u = t % L; if (u > 0 && u <= k * p && u % p === 0 && (p > 2 || u % 4 === 0)) { const q = J(f, f.ph === "3" ? (t >= L ? 12 : 7) : f.ph === "L" ? 12 : 7); sound(f, "hit.bone_block", q, 1.55 + Math.random() * 0.25, 1.3); }
}
/** each tick of the fight */
function tick(f, p) {
  teeth(f); if (f.held) f.ate = { p: f.held.p, id: f.held.p.id, at: f.clock }; if (f.ate && f.clock - f.ate.at < 5 && spent(f.ate.p)) dissolve(f, f.ate.p);
  if (f.dazed && f.clock > f.dazed.until && f.ph === "3") { const s = f.dazed.s; f.pool[s] = BODIES[3].health * 0.25; f.dazed = undefined; f.mem.broken.delete("head" + s); refill(f, (f.pool.L + f.pool.R) / BODIES[3].health); all(f, "§4§oThe other head is awake again."); NOISE.roar(f, () => J(f, s === "R" ? 7 : 12)); }
  if (TWIN(f)) temperOfTwins(f); else flow(f, p);
}

// ---- moves that decide themselves on the way
function during(f, p, m) {
  const a = BODIES[f.ph].acts[f.act], A = base(f.act), t = f.t, d = a.danger; if (a.release === t) letGo(f);
  if (A === "charge" && t > 20 && t < 46) return ram(f); if (!TWIN(f) && !f.held && f.clunk !== f.said && clunk(f, a, t)) return;
  if (A === "scream" && t >= d[0] && t <= d[1] && t % 6 === 0) { for (const q of prey(f, 40)) { const l = q.location, r = D2(l, f.loc); if (r > 13 || !fair(q)) continue; try { q.applyKnockback({ x: (l.x - f.loc.x) / (r || 1) * 0.9, z: (l.z - f.loc.z) / (r || 1) * 0.9 }, 0.15); q.addEffect("slowness", 50, { amplifier: 1, showParticles: false }); if (r < 11) K.scored(f, q, "scream"); } catch {} } return; }
  if (A === "inhale") { const c = J(f, 20); if (t > 12 && t < d[0]) for (const q of prey(f, 40)) { const l = q.location, r = D2(l, c), b = Math.abs(((facing(f, l) - f.yaw + 540) % 360) - 180); if (r > 17 || r < 1 || b > 62 || !fair(q)) continue; if (t % 2 === 0) try { q.applyKnockback({ x: (c.x - l.x) / r * 0.62, z: (c.z - l.z) / r * 0.62 }, 0.02); } catch {} } if (t === d[0]) for (const q of prey(f, 40)) if (D2(q.location, c) < 3.6 && fair(q)) { K.harm(f, q, 9, { x: q.location.x - f.loc.x, z: q.location.z - f.loc.z }, 0.5, 1); f.landed = true; } return; }
  if (!d || f.held || t < d[0] || t > d[1]) return;
  const to = A === "mince" ? (TWIN(f) ? "swallow" : f.ph === "4" ? "fed" : "gnaw") : A === "gape" ? "shake" : A === "herd" ? "fed" : A === "snatch" ? "swallow" : undefined; if (!to) return;
  const M = K.pose(f), mid = TWIN(f) ? M[7] : [(M[7][0] + M[12][0]) / 2, (M[7][1] + M[12][1]) / 2, (M[7][2] + M[12][2]) / 2], reach = A === "herd" ? 2.4 : A === "mince" ? 1.35 : 1.7;
  const v = prey(f, 40).find((q) => fair(q) && (Math.hypot(q.location.x - mid[0], q.location.z - mid[2]) < reach && Math.abs(q.location.y + 0.9 - mid[1]) < 2.6 || K.meets(f, q, TWIN(f) ? "head" : "headR") || !TWIN(f) && K.meets(f, q, "headL")));
  if (v && !caughtBy(v) && !/humbaba/.test(v.typeId ?? "")) {          // he is as heavy as it is
    f.held = { p: v }; f.landed = true; NOISE.snap(f, () => xyz(mid)); K.harm(f, v, 3); K.setAct(f, to); }
}
const caughtBy = (p) => [...fights.values()].find((g) => g.held?.p.id === p.id);
/** Who dies while it has him goes the way it will go itself: he runs. Whatever he carried lies in it */
function dissolve(f, p) {
  let l; try { l = { ...p.location }; } catch { l = J(f, 7); } const y = f.loc.y, q = { x: l.x, y: l.y + 0.6, z: l.z }; f.ate = undefined; K.freeHeld(f); f.landed = true; all(f, "§4§oIt has eaten.");
  for (let i = 0; i < 9; i++) later(f, i * 2, () => { gore(f, { x: q.x + rnd(-0.4, 0.4), y: q.y - i * 0.12, z: q.z + rnd(-0.4, 0.4) }, 9); if (i % 3 === 0) { sound(f, "mob.slime.big", q, 0.6 - i * 0.03, 2); sound(f, "mob.slime.squish", q, 0.5, 2); } });
  try { const e = f.dim.spawnEntity("qol:hydra_goop", { x: q.x, y: y + 0.02, z: q.z }); set(e, "qol:small", true); system.runTimeout(() => { try { if (alive(e)) e.remove(); } catch {} }, 342); } catch (e) { warnOnce("hydra-puddle", e); }
}
const spent = (p) => { try { return p.isValid !== false && p.getComponent("minecraft:health")?.currentValue <= 0; } catch { return false; } };
/** the held one flies */
function letGo(f) { const v = f.held; if (!v) return; const l = v.p.location; K.freeHeld(f); const y = f.yaw * Math.PI / 180, s = Math.random() < 0.5 ? 0.7 : -0.7; try { v.p.applyKnockback({ x: (-Math.sin(y) + Math.cos(y) * s) * 1.5, z: (Math.cos(y) + Math.sin(y) * s) * 1.5 }, 0.75); } catch {} dust(f, "qol:gore", l); }
/** who stands on it or beside it when it rears is thrown */
function fling(f, r = 9) { if (f.held) return letGo(f); for (const p of prey(f, 40)) { const l = p.location, up = l.y > f.loc.y + 0.6, d = D2(l, f.loc); if (d > (up ? 17 : r) || !fair(p)) continue; const n = d || 1; try { p.applyKnockback({ x: (l.x - f.loc.x) / n * 1.7, z: (l.z - f.loc.z) / n * 1.7 }, up ? 0.95 : 0.45); p.addEffect("slow_falling", 24, { showParticles: false }); } catch {} } }
/** It runs with its head down: whatever is solid at the height of its skull stops it, and that is what you wanted. */
function ram(f) {
  const M = K.pose(f), y = f.yaw * Math.PI / 180; for (const i of [7, 12, 6]) for (const up of [0.2, 1.3]) {
    const q = { x: M[i][0] - Math.sin(y) * 0.7, y: Math.max(f.loc.y + 1.05, M[i][1]) + up, z: M[i][2] + Math.cos(y) * 0.7 }; if (!solid(f.dim, q)) continue;
    topple(f, q); stun(f, "crash"); f.mem.breath = TEMPER[f.ph].breath; all(f, "§fIt ran into it. §7Now."); const share = BODIES[f.ph].health * 0.24;
    if (f.ph === "3") { for (const s of ["R", "L"]) hurt(f, "head" + s, q, true, share / 2 / 1.35); } else hurt(f, "headR", q, true, share / 1.35); return;
  }
}
/** A head that strikes and meets dripstone instead of you: the stone comes down, the skull rings. A great blow costs it its feet for a moment, a small one only the teeth. */
function clunk(f, a, t) {
  const m = MOVES[f.ph]?.[f.act], live = (a.hit ?? []).filter(([x, y, l]) => t >= x && t <= y && l.startsWith("head")), d = a.danger; if (!m || base(f.act) === "nip" || !live.length && !(d && t >= d[0] && t <= d[1] && (base(f.act) === "gape" || base(f.act) === "herd" || base(f.act) === "mince"))) return false;
  const M = K.pose(f); for (const i of [7, 12]) { const b = f.dim.getBlock({ x: Math.floor(M[i][0]), y: Math.floor(Math.max(f.loc.y + 0.2, M[i][1])), z: Math.floor(M[i][2]) }); if (!b || !/dripstone/.test(b.typeId)) continue;
    f.clunk = f.said; const q = xyz(M[i]), part = i === 7 ? "headR" : "headL", n = BODIES[f.ph].health * (m.heavy || base(f.act) === "snap" ? 0.08 : 0.04); topple(f, q); hurt(f, part, q, true, n); if (f.stage === "fight" && f.mode === "act" && (m.heavy || base(f.act) === "snap")) { stun(f, "stagger"); all(f, "§fIt bit stone. §7Now."); } return true; }
  return false;
}
/** dripstone gives way: what it hits comes down */
function topple(f, q) { const x = Math.floor(q.x), y = Math.floor(q.y), z = Math.floor(q.z); let n = 0; for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) for (let dy = Math.min(-2, Math.floor(f.loc.y) - y); dy <= 9; dy++) { try { const b = f.dim.getBlock({ x: x + dx, y: y + dy, z: z + dz }); if (b && /dripstone/.test(b.typeId)) { n++; b.setType("minecraft:air"); if (n % 7 === 0) dust(f, "qol:dust_ring", b.location); } } catch {} } if (n) { sound(f, "random.explode", q, 0.8, 3); ring(f, q, 3); } }

// ---- the changes. A scene is a stage of its own: it neither thinks nor can be hurt
function scene(f, name, then) { K.freeHeld(f); f.stage = "scene"; f.mode = undefined; f.then = then; f.vx = f.vz = undefined; K.setAct(f, name); }
function stage(f, a) {
  if (f.stage === "sleep") { if (prey(f, 16).some(fair)) wake(f); f.t++; return true; }
  if (f.stage !== "scene" && f.stage !== "lie") return false;
  K.drive(f, 0, 0); for (const e of a.ev ?? []) if (e[0] === f.t) event(f, e[1]); f.t++;
  if (f.stage === "lie") return lies(f), true;
  if (f.t >= a.n && f.then) { const g = f.then; f.then = undefined; g(); } return true;
}
function next(f, ph) { K.body(f, ph, "idle"); K.ready(f); f.pool = { R: BODIES[3].health / 2, L: BODIES[3].health / 2 }; f.dazed = undefined; f.falls = 0; f.told = 0; f.wait = 30; }
function crack(f) { all(f, "§4§oSomething in its head gives."); scene(f, "crack", () => next(f, "2")); }
export function wake(f) { all(f, "§7§oA small hand moves."); scene(f, "wake", () => { K.ready(f); f.pool = { R: 1, L: 1 }; }); }
const WHERE = { 2: "along its neck", 3: "over its ribs", 4: "at its hips" };
/** down: solid plates where its back is, stakes to tear out, and not for long */
function fall(f) { f.falls = (f.falls ?? 0) + 1; scene(f, "fall", () => { f.stage = "lie"; K.setAct(f, "lie"); const c = BODIES[f.ph].climb; f.until2 = f.clock + 320; f.stakes = c.stakes.map((q) => ({ q, hp: 2 }));
  f.plates = c.plates.map((q) => { const w = at(f, q[0], q[1] - 0.5, q[2]); try { const e = f.dim.spawnEntity("qol:hydra_plate", w); f.more.push({ e, until: f.clock + 330 }); return e; } catch (e) { warnOnce("hydra-plate", e); return undefined; } }); all(f, `§fIt is down. §eClimb, and tear out the stakes ${WHERE[f.ph]}.`); }); }
const clear = (f) => { for (const e of f.plates ?? []) try { if (alive(e)) e.remove(); } catch {} f.plates = undefined; };
function lies(f) {
  const left = f.stakes.filter((s) => s.hp > 0); if (f.clock % 8 === 0) for (const s of left) dust(f, "minecraft:basic_flame_particle", at(f, s.q[0], s.q[1] + 0.7, s.q[2]));
  const time = Math.ceil((f.until2 - f.clock) / 20); if (f.clock % 20 === 0) all(f, `§eStakes: ${left.length} §7· §f${time}`);
  if (f.foes && f.clock % 14 === 0 && left.length && prey(f, 60).some((e) => D2(e.location, f.loc) < (/^qol:(hydra|humbaba|nyar)/.test(e.typeId) ? 16 : 10))) { const s = left[0], w = at(f, ...s.q); s.hp -= 1; sound(f, "fall.chain", w, 0.7, 2.5); if (s.hp <= 0) gore(f, w, 7); }          // beasts tear at it as they can
  if (!left.length) { clear(f); f.stakes = undefined; const was = f.ph; return scene(f, "split", () => was === "2" ? next(f, "3") : was === "3" ? next(f, "4") : part(f)); }
  if (f.clock >= f.until2) { clear(f); f.stakes = undefined; all(f, "§4§oIt gets up."); scene(f, "rise", () => { K.ready(f); refill(f, 0.45); f.pool = { R: BODIES[3].health * 0.225, L: BODIES[3].health * 0.225 }; f.dazed = undefined; }); }
}
/** a swing while it lies there: does it meet a stake? Standing on it counts in full. From the ground only when it has already got up on you once */
export function pull(p) {
  for (const f of fights.values()) {
    if (f.stage === "sleep" && p.dimension.id === f.dim.id && D2(p.location, f.loc) < 11) { wake(f); return true; }
    if (f.stage !== "lie" || !f.stakes || p.dimension.id !== f.dim.id) continue; const t = system.currentTick; if (t - ((f.pulled ??= new Map()).get(p.id) ?? -99) < 6) return true;
    const h = p.getHeadLocation(), v = p.getViewDirection(), a = [h.x, h.y, h.z], b = [h.x + v.x * 5, h.y + v.y * 5, h.z + v.z * 5]; let best;
    for (const s of f.stakes) { if (s.hp <= 0) continue; const w = at(f, ...s.q), n = nearest(a, b, [w.x, w.y - 0.3, w.z], [w.x, w.y + 1.1, w.z]); if (n.d < 0.75 && (!best || n.d < best.d)) best = { s, d: n.d, w }; } if (!best) continue;
    f.pulled.set(p.id, t); const on = p.location.y > f.loc.y + 0.75; if (!on && (f.falls ?? 0) < 2) { say(p, "§7You need to be on top of it."); return true; }
    best.s.hp -= on ? 1 : 0.5; sound(f, "fall.chain", best.w, 0.7, 2.5); dust(f, "qol:gore", best.w); if (best.s.hp <= 0) { NOISE.laces(f); gore(f, best.w, 7); shake(f, f.loc, 0.15, 0.2, 30); } return true;
  }
  return false;
}
/** torn in two: from here on there are two of them */
function part(f) {
  const o = {}, sh = { anger: 0, from: f.clock, base: f.base }; for (const s of ["R", "L"]) { const w = at(f, s === "R" ? 4.625 : -4.625, 0, 0), g = K.start(f.dim, f.base, { id: `${f.id ?? "here" + f.dim.id}:${s}`, reach: f.reach, foes: f.foes, tags: f.tags, box: f.box }); g.yaw = f.yaw; g.loc = w; K.body(g, s, "idle", w); K.ready(g); g.wait = s === "R" ? 14 : 4; g.both = sh; g.root = f; o[s] = g; }
  o.R.twin = o.L; o.L.twin = o.R; K.drop(f); all(o.R, "§4§oThere is no head left to hit. §fStay alive. §7They bite at anything.");
}

// ---- the twins. They bite at you; what they meet instead is each other
function temperOfTwins(f) {
  const o = f.twin, b = f.both; if (!o || !b || !alive(o.e)) return; if (f.ph === "R") { if ((b.age = (b.age ?? 0) + 1) % (f.foes ? 220 : 560) === 0) grudge(f, 1, "§7§oThey are getting tired of missing you."); if (b.anger >= ENOUGH && !b.end) return ends(f, o); plan(f, o, b); }
  if (f.shove) { f.shove.x *= 0.74; f.shove.z *= 0.74; if (Math.hypot(f.shove.x, f.shove.z) < 0.015) f.shove = undefined; } if (f.ph === "R") jostle(f, o, b);
  const t = f.t, act = f.act, live = act === "snatch" && t >= 7 && t <= 15 || act === "whip" && t >= 12 && t <= 19 || act === "pounce" && t >= 14 && t <= 23; if (!live || f.met === f.said || ["stumble", "chomp", "snagged", "swallow"].includes(o.act) || o.stage !== "fight" || f.held || f.clock < (b.calm ?? 0)) return;
  const A = K.pose(f), B = K.pose(o); if (!A || !B) return; for (const [i, j, r] of [[6, 7, 1.0], [6, 8, 0.9]]) for (const [k, l, q] of [[1, 0, 1.6], [0, 2, 1.5], [4, 5, 0.9], [5, 6, 0.9], [6, 7, 0.9]]) if (nearest(A[i], A[j], B[k], B[l]).d < r + q) { f.met = f.said; b.calm = f.clock + (k < 2 ? 64 : 24); gore(f, xyz(B[k]), 14); NOISE.snap(f, () => xyz(A[7])); if (b.anger < 5) { jolt(o, "nip", f); o.shove = { x: (o.loc.x - f.loc.x) * 0.03, z: (o.loc.z - f.loc.z) * 0.03 }; } else if (k < 2) mesh(f, o); else stun(o, "stumble"); f.landed = true; return grudge(f, 1, BITTEN[Math.min(BITTEN.length - 1, Math.floor(b.anger))]); }
}
const TRUNK = [[1, 0, 1.15], [0, 2, 1.05], [1, 4, 0.8], [4, 5, 0.55]], TIED = new Set(["snagged", "chomp"]), DEAF = new Set(["snagged", "chomp", "swallow", "mince", "stumble", "slam_r", "slam_l", "butt"]);
/** TWO EXCITED HORSES before one carriage (his order, 2026-12-31): they bash heads and snap at each other and still run the same way. JOLT is laid over the gallop (tools/hydra/install.py: jolt), so a knock never stops the legs. Only when they have had enough of each other, QUARREL, do they stand and fight, and soon after that comes the end */
const JOLT = ["bash_r", "bash_l", "bump_r", "bump_l", "nip_r", "nip_l"], QUARREL = 8;
const right = (f, o) => (((facing(f, o.loc) - f.yaw + 540) % 360) + 360) % 360 - 180 > 0;
function jolt(f, kind, o = f.twin) { f.jolts = (f.jolts ?? 0) + 1; set(f.e, "qol:jolt", 1 + 2 * JOLT.indexOf(`${kind}_${right(f, o) ? "r" : "l"}`) + f.jolts % 2); }
const free = (g) => !g.held && !DEAF.has(g.act);
/** Two heavy things in one place. They push each other out of it, always, and it shows on their necks. */
function jostle(f, o, b) {
  if (f.stage !== "fight" || o.stage !== "fight" || TIED.has(f.act) || TIED.has(o.act)) return; if (D2(f.loc, o.loc) > 15) return; const A = K.pose(f), B = K.pose(o); if (!A || !B) return; let best;
  for (const [i, j, r] of TRUNK) for (const [k, l, q] of TRUNK) { const n = nearest(A[i], A[j], B[k], B[l]), g = n.d - r - q; if (g < 0 && (!best || g < best.g)) best = { g, a: [0, 1, 2].map((v) => A[i][v] + (A[j][v] - A[i][v]) * n.s), c: [0, 1, 2].map((v) => B[k][v] + (B[l][v] - B[k][v]) * n.t) }; }
  if (!best) return; let x = best.a[0] - best.c[0], z = best.a[2] - best.c[2], d = Math.hypot(x, z); if (d < 0.25) { x = f.loc.x - o.loc.x; z = f.loc.z - o.loc.z; d = Math.hypot(x, z); if (d < 0.1) { x = 1; z = 0; d = 1; } } x /= d; z /= d;          // from the other to this one
  const go = (g) => g.before ? [g.loc.x - g.before.x, g.loc.z - g.before.z] : [0, 0], u = go(f), v = go(o), fast = -((u[0] - v[0]) * x + (u[1] - v[1]) * z), k = Math.min(0.36, 0.05 - best.g * 0.45), push = (g, s, m) => { g.shove = { x: (g.shove?.x ?? 0) * 0.4 + x * s * m, z: (g.shove?.z ?? 0) * 0.4 + z * s * m }; }; push(f, 1, k); push(o, -1, k);
  if (f.clock < (b.bump ?? 0)) return; const hard = fast > 0.16, side = (g, s) => (((Math.atan2(s * x, -s * z) * 180 / Math.PI - g.yaw + 540) % 360) + 360) % 360 - 180, sf = side(f, 1), so = side(o, -1), front = Math.abs(sf) < 62 && Math.abs(so) < 62, at_ = { x: (best.a[0] + best.c[0]) / 2, y: (best.a[1] + best.c[1]) / 2, z: (best.a[2] + best.c[2]) / 2 };
  if (b.anger >= QUARREL) {                                                        // now they mean it
    if (!free(f) && !free(o)) return; b.bump = f.clock + (hard ? 95 : 130); b.calm = Math.max(b.calm ?? 0, f.clock + 34);
    for (const [g, a, s] of [[f, sf, 1], [o, so, -1]]) { if (!free(g)) continue; stun(g, hard && front ? "butt" : (hard ? "slam" : "bicker") + (a > 0 ? "_r" : "_l")); if (hard) push(g, s, Math.min(0.62, 0.28 + fast * 0.55)); }
  } else {
    b.bump = f.clock + (hard ? 40 : 28); const first = Math.random() < 0.5, kind = hard ? "bump" : "nip"; jolt(f, hard || first ? kind : "bump", o); jolt(o, hard || !first ? kind : "bump", f);
    if (hard) { push(f, 1, Math.min(0.4, 0.2 + fast * 0.4)); push(o, -1, Math.min(0.4, 0.2 + fast * 0.4)); if (front) for (const g of [f, o]) if (free(g)) stun(g, "stumble"); } else NOISE.snap(f, () => at_);
    grudge(f, hard ? front ? 1 : 0.5 : 0.25, front && hard ? "§fThey ran into each other." : "§7They get in each other's way.");
  }
  if (hard) { sound(f, "mace.heavy_smash_ground", at_, 1.1, 2.4); sound(f, "land.bone_block", at_, 0.4, 3); sound(f, "mob.ravager.step", at_, 0.5, 3); shake(f, at_, 0.3, 0.3, 30); gore(f, at_, 6); ring(f, f.loc, 2); }
}
// ---- how they hunt: side by side, past you, apart, and at you from two sides. It would work if they were not so stupid
const GALLOP = BODIES.R.acts.run.pace / 20, inside = (f, q) => { const x = q.x - f.base.x, z = q.z - f.base.z, d = Math.hypot(x, z), r = HOME_R - 3; let o = d > r ? { x: f.base.x + x / d * r, z: f.base.z + z / d * r } : { x: q.x, z: q.z }; if (f.box) o.z = f.base.z + Math.max(-f.box.z, Math.min(f.box.z, o.z - f.base.z)); return o; };
function gallop(f, to, k = 1, most = 6.5) {
  const w = ((facing(f, { ...to, y: f.loc.y }) - f.yaw + 540) % 360 + 360) % 360 - 180; f.yaw += Math.max(-most, Math.min(most, w)); if (f.act !== "run") K.setAct(f, "run"); f.rate = k; const r = f.yaw * Math.PI / 180, v = GALLOP * k * (Math.abs(w) > 70 ? 0.6 : 1); K.drive(f, -Math.sin(r) * v, Math.cos(r) * v); return Math.abs(w);
}
/** once a tick, by the right half, for both */
function plan(f, o, b) {
  const c = f.clock, r = b.run ??= { how: "split", until: c + 30 }, p = f.quarry ?? o.quarry; if (!p || b.anger >= QUARREL && r.how !== "split") { b.run = { how: "split", until: c + 100 }; return; }
  const l = p.location, df = D2(l, f.loc), d_o = D2(l, o.loc), both = f.mode === "think" && o.mode === "think";
  if (c > (b.bash ?? 0) && f.act === "run" && o.act === "run" && f.mode === "think" && o.mode === "think" && D2(f.loc, o.loc) < 7 && Math.abs(((f.yaw - o.yaw + 540) % 360 + 360) % 360 - 180) < 45) {                    // heads together, and on they run
    b.bash = c + 18 + Math.random() * 22; if (Math.random() < 0.3) { const [a, z] = Math.random() < 0.5 ? [f, o] : [o, f]; jolt(a, "nip"); later(f, 3, () => jolt(z, "bump")); later(f, 6, () => NOISE.snap(a, () => J(a, 7))); } else { jolt(f, "bash"); jolt(o, "bash"); }
    later(f, 5, () => { if (!alive(f.e) || !alive(o.e)) return; const h = J(f, 7), q = J(o, 7), m = { x: (h.x + q.x) / 2, y: (h.y + q.y) / 2, z: (h.z + q.z) / 2 }; sound(f, "land.bone_block", m, 0.5, 3); sound(f, "mob.hoglin.angry", m, 0.7, 2); gore(f, m, 3); const s = right(f, o) ? 1 : -1; f.yaw -= 5 * s; o.yaw += 5 * s; }); grudge(f, 0.25, "§7They bash their heads together and run on.");
  }
  if (r.how === "split") { if (c > r.until && b.anger < QUARREL) b.run = Math.random() < 0.45 ? { how: "cross", from: c, until: c + 170 } : { how: "form", from: c, until: c + 110 }; return; }
  if (r.how === "form") { if (!r.at) { const mx = (f.loc.x + o.loc.x) / 2 - l.x, mz = (f.loc.z + o.loc.z) / 2 - l.z, a0 = Math.atan2(mz, mx); let best; for (let i = 0; i < 12; i++) { const a = a0 + i * 0.5236, q = inside(f, { x: l.x + Math.cos(a) * 19, z: l.z + Math.sin(a) * 19 }), room = D2(q, l) - (i < 7 ? i : 12 - i) * 0.9; if (!best || room > best.room) best = { ...q, room }; } r.at = best; } if (both && (D2(f.loc, r.at) < 5.5 && D2(o.loc, r.at) < 5.5 || c - r.from > 80)) b.run = { how: "team", from: c, until: c + 170 }; else if (c > r.until) b.run = { how: "split", until: c + 30 }; return; }
  if (r.how === "past") { if (c > r.until || f.done && o.done) { b.run = Math.random() < 0.6 ? { how: "form", from: c, until: c + 110 } : { how: "split", until: c + 16 + Math.random() * 40 }; f.done = o.done = false; } return; }
  if (c > r.until) { b.run = { how: "split", until: c + 60 }; return; } if (!both) return;
  const heading = (g) => { const y = g.yaw * Math.PI / 180; return { x: -Math.sin(y), z: Math.cos(y) }; }, away = (first, second, late) => { b.run = { how: "past", until: c + 130 }; f.done = o.done = false; f.on_ = o.on_ = heading(df < d_o ? f : o); const near = (g, d) => { if (g.stage !== "fight" || g.mode !== "think" || b.end) return; const q = D2(l0(), g.loc), can = ["snatch", "whip", "pounce"].filter((n) => q > MOVES.R[n].at[0] - 0.5 && q < MOVES.R[n].at[1] + 0.5); if (can.length) { g.target = p.id; K.begin(g, can.includes(d) ? d : can[0]); } }, l0 = () => p.location; near(first, second); later(f, late, () => near(first === f ? o : f, second === "pounce" ? "pounce" : Math.random() < 0.35 ? "whip" : "snatch")); };
  if (r.how === "team") {
    if (Math.min(df, d_o) < 10.5 && Math.min(f.off ?? 99, o.off ?? 99) < 32) return away(df < d_o ? f : o, "snatch", 3 + Math.floor(Math.random() * 7));          // one after the other, and both at the same place: yours, or by now each other's
    return;
  }
  if (r.how === "cross" && r.go === undefined) { if (f.there && o.there || c - r.from > 70) r.go = c; return; }
  if (r.how === "cross" && Math.min(df, d_o) < 15 && Math.max(df, d_o) < 21) { f.there = o.there = false; away(df < d_o ? f : o, "pounce", Math.floor(Math.random() * 6)); }
}
/** between two bites: where this half runs. true: it is on its way and does not think */
function team(f, p) {
  const o = f.twin, b = f.both, r = b?.run; if (!r || !o || b.end || r.how === "split" || f.tired || !alive(o.e)) return false; const l = p.location, d = D2(l, f.loc); f.runs = true;
  if (r.how === "past") {                                                          // on past you, both the same way, until there is room to turn round
    if (f.done) return false; f.gone_ = (f.gone_ ?? 0) + 1; const s = right(f, o) ? -1 : 1, h = f.on_ ?? { x: 0, z: 1 }, to = { x: f.loc.x + h.x * 8 - h.z * s * (D2(f.loc, o.loc) < 5 ? 1.2 : -1), z: f.loc.z + h.z * 8 + h.x * s * (D2(f.loc, o.loc) < 5 ? 1.2 : -1) }, q = inside(f, to); if (f.gone_ > 26 || D2(q, to) > 5) { f.done = true; f.gone_ = 0; return false; } gallop(f, q); return true;
  }
  if (r.how === "form") { if (!r.at) return false; const s = right(f, o) ? -1 : 1, x = r.at.x - l.x, z = r.at.z - l.z, n = Math.hypot(x, z) || 1; if (D2(f.loc, r.at) < 4) { const w = gallop(f, l, 0.5, 9); return w >= 0; } gallop(f, inside(f, { x: r.at.x - z / n * s * -1.9, z: r.at.z + x / n * s * -1.9 }), 1.15, 8); return true; }          // they turn round and fall in beside each other
  if (r.how === "team") {
    const mx = (f.loc.x + o.loc.x) / 2, mz = (f.loc.z + o.loc.z) / 2, n = Math.hypot(l.x - mx, l.z - mz) || 1, hx = (l.x - mx) / n, hz = (l.z - mz) / n, mine = (f.loc.x - mx) * -hz + (f.loc.z - mz) * hx, s = mine >= 0 ? 1 : -1, ahead = (f.loc.x - o.loc.x) * hx + (f.loc.z - o.loc.z) * hz, gap = D2(f.loc, o.loc);
    const far = Math.min(n, 9), to = { x: mx + hx * far - hz * s * 1.75, z: mz + hz * far + hx * s * 1.75 }; f.off = gallop(f, inside(f, to), ahead > 1.2 ? 0.8 : ahead < -1.2 ? 1.2 : 1); if (gap > 13) f.off = 90; return true;
  }
  const x = f.loc.x - o.loc.x, z = f.loc.z - o.loc.z, n = Math.hypot(x, z) || 1;   // cross: one to each side of you, then both at you
  if (r.go === undefined) { const to = inside(f, { x: l.x + x / n * 15, z: l.z + z / n * 15 }); if (D2(to, f.loc) < 3.5) f.there = true; if (f.there) { const w = ((facing(f, l) - f.yaw + 540) % 360 + 360) % 360 - 180; f.yaw += Math.max(-9, Math.min(9, w)); if (f.act !== "idle") K.setAct(f, "idle"); K.drive(f, 0, 0); return true; } gallop(f, to, 1.1, 8); return true; }
  gallop(f, l, 1.15, 5); return d > 6;
}
/** It bit into the back of the other one, and that back has teeth too: the head goes into the grinder, and both know it. He is moved the last bit so that his head hangs in the hole. */
function mesh(f, o) {
  stun(o, "chomp"); stun(f, "snagged"); const h = J(o, 20), a = Math.atan2(h.x - f.loc.x, h.z - f.loc.z), to = { x: h.x - Math.sin(a) * 7.3, y: f.loc.y, z: h.z - Math.cos(a) * 7.3 }, yaw = -a * 180 / Math.PI;
  for (let i = 1; i <= 5; i++) later(f, i, () => { if (f.act !== "snagged" || !alive(f.e)) return; f.yaw += (((yaw - f.yaw + 540) % 360) - 180) / (6 - i); const l = f.e.location, k = 1 / (6 - i); try { f.e.teleport({ x: l.x + (to.x - l.x) * k, y: l.y, z: l.z + (to.z - l.z) * k }, { rotation: { x: 0, y: f.yaw } }); } catch {} });
}
export const ENOUGH = 10; const BITTEN = ["§fIt bit the other one.", "§fAgain. §7The other half has noticed.", "§fThey snap at each other now.", "§cThey hardly look at you.", "§4§oOnce more."];
function grudge(f, n, text) { const was = Math.floor(f.both.anger); f.both.anger += n; if (Math.floor(f.both.anger) === was) return; all(f, `${text} §8[${"§4|".repeat(Math.min(ENOUGH, Math.floor(f.both.anger)))}§8${"|".repeat(Math.max(0, ENOUGH - Math.floor(f.both.anger)))}]`); }
/** The last picture has four beginnings: past each other, head on, and one hunting the other, either way. The one that needs the least running from how they stand now is taken, and they run into it along a curve, never sideways. slots: where each half stands in the drawing and how it is turned */
function meeting(f, o, only) {
  let best; const turn = (a, b) => Math.abs(((b - a) % 360 + 540) % 360 - 180), P = { [f.ph]: f, [o.ph]: o }, S = BODIES[5].slots;
  for (const how in S) if (!only || how === only) for (let a = 0; a < 360; a += 10) {
    const g = { loc: { x: 0, y: 0, z: 0 }, yaw: a }, q = {}, c = { x: 0, y: f.base.y, z: 0 }; let cost = how === "idle" ? 2 : how === "clash" ? -9 : 0;          // head on needs a long run-up, so it would hardly ever be the shortest way
    for (const s of ["R", "L"]) { q[s] = at(g, S[how][s][0], 0, S[how][s][1]); c.x += (P[s].loc.x - q[s].x) / 2; c.z += (P[s].loc.z - q[s].z) / 2; }
    const out = Math.hypot(c.x - f.base.x, c.z - f.base.z); if (out > HOME_R - 4) { const k = (HOME_R - 4) / out; c.x = f.base.x + (c.x - f.base.x) * k; c.z = f.base.z + (c.z - f.base.z) * k; } if (f.box) c.z = f.base.z + Math.max(-f.box.z, Math.min(f.box.z, c.z - f.base.z));
    for (const s of ["R", "L"]) { const t = q[s] = { x: q[s].x + c.x, z: q[s].z + c.z, yaw: a - S[how][s][2] }, l = P[s].loc, d = D2(t, l), w = Math.min(1, d / 5), way = Math.atan2(-(t.x - l.x), t.z - l.z) * 180 / Math.PI; cost += d + (turn(P[s].yaw, way) * w + turn(way, t.yaw) * w + turn(P[s].yaw, t.yaw) * (1 - w)) * 0.06; }
    if (!best || cost < best.cost) best = { cost, how, a, c, q };
  } return best;
}
/** how: only for looking at one of them (arena, cheat) */
export function ends(f, o, how) {
  f.both.end = true; for (const g of [f, o]) { K.freeHeld(g); g.shove = undefined; g.stage = "scene"; g.mode = undefined; g.then = undefined; g.act !== "run" && K.setAct(g, "run"); } all(f, "§4§oThey have found each other.");
  const m = meeting(f, o, how), W = [f, o].map((g) => { const t = m.q[g.ph], d = D2(t, g.loc), r = Math.PI / 180, k = d * 1.15 + 1.5; return { g, p: { ...g.loc }, t, a: [-Math.sin(g.yaw * r) * k, Math.cos(g.yaw * r) * k], b: [-Math.sin(t.yaw * r) * k, Math.cos(t.yaw * r) * k], d }; }), N = Math.max(7, Math.min(64, Math.round(Math.max(...W.map((w) => w.d)) * 1.18 / 0.5)));
  for (let i = 1; i <= N; i++) later(f, i, () => { const u = i / N, u2 = u * u, u3 = u2 * u, h = [2 * u3 - 3 * u2 + 1, u3 - 2 * u2 + u, 3 * u2 - 2 * u3, u3 - u2]; for (const { g, p, t, a, b } of W) { if (!alive(g.e)) continue; const l = g.e.location, x = h[0] * p.x + h[1] * a[0] + h[2] * t.x + h[3] * b[0], z = h[0] * p.z + h[1] * a[1] + h[2] * t.z + h[3] * b[1], mv = Math.hypot(x - l.x, z - l.z), way = mv > 0.06 ? Math.atan2(-(x - l.x), z - l.z) * 180 / Math.PI : t.yaw, wish = way + (((t.yaw - way) % 360 + 540) % 360 - 180) * Math.max(0, (u - 0.7) / 0.3), left = N - i + 1; g.yaw += Math.max(-13, Math.min(13, ((wish - g.yaw) % 360 + 540) % 360 - 180)); if (left < 8) g.yaw += (((t.yaw - g.yaw) % 360 + 540) % 360 - 180) / left; try { g.e.teleport({ x, y: p.y, z }, { rotation: { x: 0, y: g.yaw } }); } catch {} } });
  later(f, N + 1, () => { const g = K.start(f.dim, f.base, { id: `${f.id}:5`, reach: f.reach }), last = m.how === "chase_r" ? "death_r" : m.how === "chase_l" ? "death_l" : m.how === "clash" ? "death" : ["death", "death_r", "death_l"][Math.floor(Math.random() * 3)]; g.root = f.root; g.yaw = m.a; g.loc = m.c; K.body(g, "5", m.how, m.c); g.stage = "scene"; g.then = () => { K.setAct(g, last); g.then = () => { g.stage = "over"; all(g, "§7§oNothing is left that could be called it."); const over = home(g)?.over; K.drop(g); over?.(); }; }; K.drop(o); K.drop(f); });
}
function gone(f) { const o = f.twin; clear(f); K.drop(f); if (o) K.drop(o); }

// ---- called up by hand (cheat menu), until it has a cavern of its own
// in its cave (cenote.js). What it turns into keeps `root`, so the cave hears of its end
const home = (f) => { for (let q = f; q; q = q.root) if (q.home) return q.home; return undefined; };
export function layAsleep(dim, base, id, yaw, over) { for (const f of fights.values()) if (f.id?.startsWith(id)) return f; const f = K.start(dim, base, { id, reach: HOME_R }); f.yaw = yaw; f.home = { over }; K.body(f, "1", "limp"); f.stage = "sleep"; return f; }
/** what an unloaded piece of land kept of a fight that is over */
export function strays(dim, c) { try { for (const e of dim.getEntities({ families: [FAMILY], location: c, maxDistance: 70 })) if (e.typeId !== "qol:hydra_goop" && ![...fights.values()].some((f) => f.e?.id === e.id || f.more.some((m) => m.e?.id === e.id))) e.remove(); } catch (x) { warnOnce("hydra-strays", x); } }
// on the zoo's court (zoo_arena.js). o: yaw, foes, tags, box, stones. Everything it turns into is found through `home`
export function onCourt(dim, base, from, o) { const f = K.start(dim, base, { id: "court", reach: 30, box: o.box, foes: o.foes, tags: o.tags }); f.yaw = o.yaw; f.loc = { ...from }; const h = f.home = { court: true, over: () => { h.dead = true; } }; if (o.stones) lay(dim, base); K.body(f, "1", "limp", from); f.stage = "sleep"; return f; }
/** what there is of it now: one body, or two */
/** The spawn egg, `/summon` and Spawn Mobs: qol:hydra has no body. In its place the real one lies down, a few steps further from whoever called it, and wakes if he is near. */
export function hatch(e) {
  const l = { ...e.location }, dim = e.dimension, who = world.getAllPlayers().filter((p) => p.dimension.id === dim.id).sort((a, b) => D2(a.location, l) - D2(b.location, l))[0], d = who ? D2(who.location, l) : 0; try { e.remove(); } catch {}
  const v = !who ? { x: 0, z: 1 } : d > 0.5 ? { x: (l.x - who.location.x) / d, z: (l.z - who.location.z) / d } : who.getViewDirection(), k = Math.max(0, 13 - d), at_ = { x: Math.floor(l.x + v.x * k) + 0.5, y: Math.floor(l.y), z: Math.floor(l.z + v.z * k) + 0.5 };
  try { let n = 0; while (n++ < 6 && !dim.getBlock(at_)?.isAir) at_.y++; n = 0; while (n++ < 8 && dim.getBlock({ ...at_, y: at_.y - 1 })?.isAir) at_.y--; } catch {}
  const f = K.start(dim, at_, { id: `egg${e.id}`, reach: HOME_R }); f.yaw = who ? facing(f, who.location) : 0; K.body(f, "1", "limp"); f.stage = "sleep"; return f;
}
/** A body that a piece of land gives back without its fight is an empty shell */
function shell(e) { if (/^qol:hydra_/.test(e.typeId) && e.typeId !== "qol:hydra_goop" && ![...fights.values()].some((f) => f.e?.id === e.id || f.more.some((m) => m.e?.id === e.id))) try { e.remove(); } catch {} }
export const bodies = (f) => [...fights.values()].filter((g) => home(g) === f.home && g.e?.isValid !== false && g.stage !== "over");
export function offCourt(dim) { for (const f of [...fights.values()]) if (home(f)?.court) { clear(f); K.drop(f); } unlay(dim); }
const mine = (player) => [...fights.values()].filter((f) => f.dim.id === player.dimension.id && !home(f)), stones = new Map();
export function fightHere(player, ph = "1", opts = {}) {
  stopHere(player); const l = player.location, v = player.getViewDirection(), n = Math.hypot(v.x, v.z) || 1, base = { x: Math.floor(l.x + v.x / n * 18) + 0.5, y: Math.floor(l.y), z: Math.floor(l.z + v.z / n * 18) + 0.5 }; if (opts.stones) lay(player.dimension, base);
  const f = K.start(player.dimension, base, { reach: HOME_R }); f.yaw = facing(f, l); if (ph === "sleep") { K.body(f, "1", "limp"); f.stage = "sleep"; } else if (ph === "twins") { K.body(f, "4", "idle"); part(f); } else next(f, ph); return f;
}
/** seven thick dripstones to be run into. They go away with it */
function lay(dim, c) { unlay(dim); const was = []; for (const q of cells(c)) try { const b = dim.getBlock(q); if (b?.isAir) { b.setType("minecraft:dripstone_block"); was.push({ ...b.location }); } } catch {} stones.set(dim.id, was); }
function cells(c) { const out = []; for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283 + 0.4, x = Math.floor(c.x + Math.cos(a) * 17), z = Math.floor(c.z + Math.sin(a) * 17 * (c.flat ?? 1)), h = 6 + i % 3; for (let y = 0; y < h; y++) for (let dx = 0; dx < (y < 3 ? 3 : 2); dx++) for (let dz = 0; dz < (y < 3 ? 3 : 2); dz++) out.push({ x: x + dx, y: Math.floor(c.y) + y, z: z + dz }); } return out; }
function unlay(dim, list = stones.get(dim.id) ?? []) { for (const p of list) try { const b = dim.getBlock(p); if (b?.typeId === "minecraft:dripstone_block") b.setType("minecraft:air"); } catch {} stones.delete(dim.id); }
/** the court after a world that was closed in the middle of a fight: nobody remembers the stones, but where they stand is always the same */
export const sweep = (dim, c) => unlay(dim, cells(c));
export function stopHere(player) {
  let n = 0; for (const f of mine(player)) { clear(f); K.drop(f); n++; } unlay(player.dimension);
  try { for (const e of player.dimension.getEntities({ families: [FAMILY], location: player.location, maxDistance: 90 })) if (![...fights.values()].some((f) => f.e?.id === e.id)) { e.remove(); n++; } } catch (e) { warnOnce("hydra-stop", e); } return n;
}
/** For the arena page (tools/arena): a fight that K.start made stands up as this body, or as the two of them */
export const stand = (f, ph) => next(f, ph), tear = (f) => { K.body(f, "4", "idle"); part(f); };
export function labStart(dim, c, ph = "1") { const f = K.start(dim, c, { id: "t" }); f.yaw = 0; if (ph === "twins") { K.body(f, "4", "idle"); part(f); return [...fights.values()][0]; } next(f, ph); return f; }
export function initHydra() {
  bigTargets.push(K.limbAt); K.listen();
  world.afterEvents.entityHitEntity.subscribe((e) => { try { if (e.damagingEntity?.typeId === "minecraft:player" && e.hitEntity?.typeId?.startsWith("qol:hydra")) pull(e.damagingEntity); } catch (x) { warnOnce("hydra-pull", x); } });
  world.afterEvents.entitySpawn.subscribe(({ entity }) => { try { if (entity?.typeId === "qol:hydra") system.run(() => { try { hatch(entity); } catch (x) { warnOnce("hydra-hatch", x); } }); } catch {} });
  try { world.afterEvents.entityLoad.subscribe(({ entity }) => { try { if (entity?.typeId?.startsWith("qol:hydra_")) system.runTimeout(() => { try { shell(entity); } catch {} }, 3); } catch {} }); } catch (x) { warnOnce("hydra-load", x); }
  world.afterEvents.entityDie.subscribe((e) => { try { const p = e.deadEntity; if (p?.typeId !== "minecraft:player") return; for (const f of fights.values()) if (f.ate?.id === p.id && (f.held?.p.id === p.id || f.clock - f.ate.at < 5)) dissolve(f, p); } catch (x) { warnOnce("hydra-ate", x); } });          // with quick respawn he is gone before the next tick
  try { world.afterEvents.playerSwingStart.subscribe((e) => { try { if (!e.swingSource || ["Attack", "Mine", "None"].includes(e.swingSource)) pull(e.player); } catch (x) { warnOnce("hydra-pull2", x); } }); } catch (x) { warnOnce("hydra-noswing", x); }
  system.runInterval(timed("hydra", () => { for (const f of [...fights.values()]) try { K.step(f); } catch (e) { warnOnce("hydra-step", e); } }), 1);
}
