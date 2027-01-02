// ARES, the war engine (T64), last of the four before the Demiurge. His orders: .synaptic/playgrounds/T64-ares/fight.md. The kit: boss_kit.js
//   1 War Engine Ares        one body, one health bar. First his mouth is held shut by pistons: charges, sweeps and chops of the scythes, stamping. At half his health he rubs and claws the pistons off ("2" inside this file: the same entity with its mouth open, qol:dress 1): it bites, the tongue fetches you to be chewed, the blade runs you through
//   3 Forgotten Abomination  out of the silence, naked, nothing left that holds him back
//   4 the Black Phoenix      his back splits open and it comes out: phoenix.js
// The most blindly violent boss of the pack: what he runs into breaks him as well as you, and that is the way to beat him. Joints, blows, clips: ares_data.js, written by tools/ares/install.py. NOT TESTED IN GAME.
import { system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { BODIES as DRAWN } from "./ares_data.js";
import { base, flowing, joined } from "./boss_flow.js";
import { hatch } from "./phoenix.js";
import { born, bossKit, later, sound, dust, shake, facing, white, push, prey, fair, around, say, xyz, health, solid, rnd } from "./boss_kit.js";

/** The one body of iron, seen twice: with the mouth shut, and open (clips `o_`). The gaits are the same, only the jaw hangs (a layer, qol:dress) */
const halves = (b) => { const shut = {}, open = {}; for (const [n, a] of Object.entries(b.acts)) { if (n.startsWith("o_")) open[n.slice(2)] = a; else { shut[n] = a; if (a.pace || a.turns || n === "back") open[n] = a; } } return { 1: { ...b, acts: shut }, 2: { ...b, acts: open } }; };
export const BODIES = { ...halves(DRAWN[1]), 3: DRAWN[3] }, OPENS = 0.5;          // OPENS: the share of his health at which the pistons give way
export const JOINTS = 24;                                                          // the order: points() in tools/ares/fight.py
export const LIMB = { skull: [[4, 5, 1.08], [5, 6, 1.08], [5, 7, 0.9]], body: [[0, 1, 2.07]], belly: [[0, 1, 2.7]], tail: [[2, 3, 0.81]], tongue: [[7, 20, 0.63]], fistL: [[9, 10, 0.9], [10, 10, 1.35]], fistR: [[14, 15, 0.9], [15, 15, 1.35]], bladeL: [[10, 11, 0.95], [11, 12, 0.95]], bladeR: [[15, 16, 0.95], [16, 17, 0.95]] };
export const FLESH = [[4, 5, 1.35, "head"], [5, 6, 1.08, "head"], [5, 7, 0.99, "head"], [0, 1, 2.34, "trunk"], [1, 2, 1.62, "trunk"], [2, 3, 0.9, "trunk"], [0, 4, 1.44, "trunk"], [8, 9, 1.08, "armL"], [9, 10, 0.99, "armL"], [13, 14, 1.08, "armR"], [14, 15, 0.99, "armR"], [1, 22, 1.26, "legs"], [22, 18, 0.81, "legs"], [1, 23, 1.26, "legs"], [23, 19, 0.81, "legs"]];
const LOW = 8;                                                                     // so little health left once the blade is in you, and he does not throw you: he swallows you
/** at: from the table of reach (REACH=1 ares_card.mjs), never guessed */
const common = (k = 1, run = 34, again = 90) => ({
  ram: { at: [10, 27], w: run, cd: again, cost: 1.5, heavy: true, far: true, soft: 10, aim: -6, lock: 4 }, butt: { at: [6.2, 12.5], w: 20, cd: 46, cost: 1, any: true },
  sweep_l: { at: [6, 15], w: 24, cd: 50, cost: 1, any: true, arm: "armL" }, sweep_r: { at: [6, 15], w: 24, cd: 50, cost: 1, any: true, arm: "armR" }, chop_l: { at: [8, 16], w: 22, cd: 60, cost: 1, arm: "armL" }, chop_r: { at: [8, 16], w: 22, cd: 60, cost: 1, arm: "armR" },
  stomp: { at: [0, 8], w: 11, cd: 220, cost: 2, heavy: true, all: true }, drop: { at: [0, 5.5], w: 10, cd: 260, cost: 1, heavy: true, close: true, all: true }, back_l: { at: [5, 11], w: 24, cd: 50, cost: 1, behind: true, when: (s) => s.a > 0 }, back_r: { at: [5, 11], w: 24, cd: 50, cost: 1, behind: true, when: (s) => s.a <= 0 }, leap: { at: [11, 23], w: 20 * k, cd: 120, cost: 2, heavy: true, far: true, soft: 6, aim: 7 },
});
const mouth = () => ({ scissor: { at: [7.6, 13], w: 22, cd: 60, cost: 1, any: true }, harpoon: { at: [7.5, 14], w: 44, cd: 150, cost: 1.5, grab: true, strikes: [], danger: [15, 23], lock: 4, until: 11 }, reap: { at: [6, 15], w: 18, cd: 140, cost: 2, heavy: true }, skewer: { at: [9, 15], w: 44, cd: 220, cost: 2, heavy: true, grab: true, strikes: [], danger: [12, 16], lock: 5, until: 9 } });
export const MOVES = { 1: common(1, 36, 80), 2: { ...common(0.8, 96, 24), ...mouth() }, 3: { ...common(1.1, 34, 70), ...mouth(), frenzy: { at: [7.5, 14], w: 32, cd: 110, cost: 3, heavy: true } } };
export const TEMPER = {
  1: { think: [8, 22], ring: 15, aim: 11, turn: 4.2, breath: 13, rest: [44, 56], on: 0.5, lead: 0.55, stand: 0.15, heft: 0.02, prowl: 0.1, cancel: 0.39, charge: 1, haste: 0.8 },
  2: { think: [3, 11], ring: 16, aim: 11, turn: 5, breath: 17, rest: [42, 54], on: 0.6, lead: 0.6, stand: 0.04, heft: 0.03, prowl: 0.5, cancel: 0.65, charge: 1.05, haste: 0.85 },
  3: { think: [2, 8], ring: 13, aim: 11, turn: 5.8, breath: 20, rest: [40, 52], on: 0.7, lead: 0.6, stand: 0, heft: 0.04, prowl: 0.5, cancel: 0.9, charge: 1.1, haste: 0.9 },
};
for (const n of "123") TEMPER[n].pace = BODIES[n].acts.walk.pace / 20 * 1.1;
/** CHAINS: what opens what, once it has hit */
const shutSets = { ram: { to: ["butt", "stomp"], slow: 26 }, leap: { to: ["butt", "sweep_l", "sweep_r"], slow: 24 }, stomp: { to: ["butt", "sweep_r"], slow: 24 }, sweep_l: { to: ["sweep_r", "chop_r"], slow: 18 }, sweep_r: { to: ["sweep_l", "chop_l"], slow: 18 }, chop_l: { to: ["chop_r", "butt"], slow: 20 }, chop_r: { to: ["chop_l", "butt"], slow: 20 } };
const openSets = { ...shutSets, ram: { to: ["skewer", "stomp"], slow: 30 }, leap: { to: ["scissor", "harpoon"], slow: 26 }, stomp: { to: ["scissor", "harpoon"], slow: 24 }, scissor: { to: ["harpoon", "chop_l", "chop_r"], slow: 22 }, reap: { to: ["scissor", "harpoon"], slow: 22 }, chop_l: { to: ["scissor", "chop_r"], slow: 20 }, chop_r: { to: ["scissor", "chop_l"], slow: 20 } };
export const SETS = { 1: { ...shutSets }, 2: { ...openSets }, 3: { ...openSets, ram: { to: ["frenzy", "skewer"], slow: 30 }, leap: { to: ["frenzy", "scissor"], slow: 26 }, frenzy: { to: ["skewer", "harpoon"], slow: 24, p: 0.6 }, sweep_l: { to: ["reap", "sweep_r"], slow: 18 }, sweep_r: { to: ["reap", "sweep_l"], slow: 18 } } };
export const NEXT = joined(MOVES, BODIES, SETS);          // one blow out of the other: boss_flow.js, drawn by FLOWS in tools/ares/blows.py
const all = (f, t) => { if (!f.foes) for (const p of around(f, 48)) say(p, t); }, iron = (f) => f.ph !== "3", J = (f, i) => { const p = K.pose(f); return p ? xyz(p[i]) : { ...f.loc }; }, near2 = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const sparks = (f, q, n = 4) => { for (let i = 0; i < n; i++) dust(f, "minecraft:basic_crit_particle", { x: q.x + rnd(-0.6, 0.6), y: q.y + rnd(-0.3, 0.6), z: q.z + rnd(-0.6, 0.6) }); }, smoke = (f, q, n = 6, r = 1.6) => { for (let i = 0; i < n; i++) dust(f, "minecraft:basic_smoke_particle", { x: q.x + rnd(-r, r), y: q.y + rnd(0, 0.8), z: q.z + rnd(-r, r) }); };
const clang = (f, q, pitch = 1) => sound(f, "random.anvil_land", q, pitch * rnd(0.5, 0.65), 1.6);
// ---- what the drawn moves say
const SAYS = {
  creak: (f) => sound(f, "block.chain.break", J(f, 0), 0.4, 1.2), snap_chain: (f) => { const q = J(f, 0); for (const s of [0.5, 0.7]) sound(f, "block.chain.break", q, s, 5); sound(f, "random.anvil_break", q, 0.5, 4); sparks(f, q, 20); },
  scrape: (f) => { const q = J(f, 7); sound(f, "dig.gravel", q, 0.5, 2); if (iron(f)) { clang(f, q, 0.9); sparks(f, q); } smoke(f, { ...q, y: f.loc.y }, 4, 1); }, launch: (f) => { sound(f, "mob.ravager.roar", f.loc, f.ph === "1" ? 0.5 : 0.75, 3); smoke(f, f.loc, 8, 2); }, gallop: (f) => { sound(f, "mob.ravager.step", f.loc, 0.55, 2.4); shake(f, f.loc, 0.12, 0.15, 24); smoke(f, f.loc, 3, 1.5); },
  thud: (f) => { sound(f, "mob.ravager.step", f.loc, 0.4, 2.5); shake(f, f.loc, 0.18, 0.2); smoke(f, f.loc, 6, 2); }, swish: (f) => sound(f, "mob.phantom.swoop", J(f, 5), 0.5, 2.2), snap: (f) => { sound(f, "mob.ravager.bite", J(f, 6), 0.6, 2.6); if (iron(f)) clang(f, J(f, 6), 1.3); }, groan: (f) => { sound(f, "mob.hoglin.angry", f.loc, 0.45, 3); if (iron(f)) sound(f, "fall.chain", f.loc, 0.6, 2); },
  fall: (f) => { const q = J(f, 0); sound(f, "mace.heavy_smash_ground", q, 0.45, 4); sound(f, "random.explode", q, 0.5, 2); if (iron(f)) { clang(f, q, 0.5); sparks(f, q, 14); } smoke(f, { ...q, y: f.loc.y }, 20, 4); shake(f, q, 0.7, 0.6, 44); },
  skid: (f) => { sound(f, "dig.gravel", f.loc, 0.4, 3); if (iron(f)) { clang(f, J(f, 10), 1.2); sparks(f, J(f, 10), 8); sparks(f, J(f, 15), 8); } smoke(f, f.loc, 10, 2.4); },
  drag: (f) => { const q = J(f, f.move?.startsWith("sweep_r") || f.move?.startsWith("back_r") ? 17 : 12); sound(f, "dig.gravel", q, 0.7, 2.4); for (let i = 0; i < 3; i++) smoke(f, { ...q, y: f.loc.y }, 3, 1.4); sparks(f, { ...q, y: f.loc.y + 0.2 }, 4); }, stab: (f) => { const q = { ...J(f, base(f.move) === "chop_r" ? 17 : 12), y: f.loc.y }; sound(f, "random.anvil_land", q, 0.9, 1.8); sound(f, "dig.stone", q, 0.5, 3); smoke(f, q, 8, 1); sparks(f, { ...q, y: q.y + 0.4 }, 8); shake(f, q, 0.25, 0.25, 26); }, clash: (f) => { const q = J(f, 12); sound(f, "random.anvil_land", q, 1.3, 2.5); sound(f, "random.anvil_land", q, 0.7, 2); sparks(f, q, 20); },
  /** both pillars at once: the ground goes up in a ring round them */
  stomp: (f) => { const a = J(f, 10), b = J(f, 15), q = { x: (a.x + b.x) / 2, y: f.loc.y, z: (a.z + b.z) / 2 }; sound(f, "mace.heavy_smash_ground", q, 0.45, 4); sound(f, "random.explode", q, 0.45, 3); shake(f, q, 0.9, 0.7, 48); if (iron(f)) clang(f, q, 0.5); for (let i = 0; i < 26; i++) { const t = i / 26 * 6.283, w = 2 + (i % 3) * 1.8; dust(f, "minecraft:basic_smoke_particle", { x: q.x + Math.cos(t) * w, y: q.y + 0.2, z: q.z + Math.sin(t) * w }); dust(f, "qol:dust_ring", { x: q.x + Math.cos(t) * w, y: q.y + 0.1, z: q.z + Math.sin(t) * w }); } if (f.stage === "fight" && !f.held) K.slam(f, q, 4.5, 4); else if (f.stage === "scene") push(f, 7, 0.8); },
  reel: (f) => { sound(f, "mob.slime.attack", J(f, 7), 0.6, 2.4); if (iron(f)) sound(f, "fall.chain", J(f, 7), 1.6, 2); }, crunch: (f) => { const q = J(f, 7); sound(f, "mob.ravager.bite", q, 0.7 + Math.random() * 0.15, 2.6); sound(f, "dig.bone_block", q, 0.6, 2.2); if (iron(f)) clang(f, q, 1.4); const v = f.held; if (v) { dust(f, "qol:gore", q); dust(f, "qol:gore", v.p.location); if (f.act !== "bolt" || f.t < 30) K.harm(f, v.p, 1.5, undefined); } },          // the last bite before he swallows does not wound: whoever has just been hurt cannot be hurt for half a second, not even swallowed
  slam: (f) => { const a = J(f, 10), b = J(f, 15), q = { x: (a.x + b.x) / 2, y: f.loc.y, z: (a.z + b.z) / 2 }; sound(f, "mace.heavy_smash_ground", q, 0.6, 3); shake(f, q, 0.45, 0.4, 32); smoke(f, q, 14, 2.6); if (iron(f)) clang(f, q, 0.7); if (f.stage === "fight" && !f.held) K.slam(f, q, f.act === "drop" ? 2.6 : 3.5, 3); }, pain: (f) => sound(f, "mob.ravager.stun", f.loc, 0.6, 3), breath: (f) => { sound(f, "mob.horse.breathe", J(f, 6), 0.4, 3); smoke(f, J(f, 6), 2, 0.3); },
  crash: (f) => { sound(f, "random.explode", J(f, 6), 1.1, 2); if (iron(f)) clang(f, J(f, 6), 0.6); shake(f, f.loc, 0.6, 0.5, 34); sparks(f, J(f, 6), 12); smoke(f, J(f, 6), 12, 1.5); }, tongue: (f) => sound(f, "mob.slime.attack", J(f, 7), 1.5, 2.4), claw: (f) => { const q = J(f, 6); clang(f, q, 1.5); sparks(f, q, 8); sound(f, "fall.chain", q, 1.3, 2); },
  roar: (f) => { const open = f.ph !== "1"; sound(f, "mob.warden.roar", J(f, 6), open ? 0.72 : 0.5, open ? 5 : 2); if (open) sound(f, "mob.ravager.roar", J(f, 6), 0.55, 4); shake(f, f.loc, open ? 0.5 : 0.25, 1.2, 44); if (open) push(f, 7, 1.0); }, roarlet: (f) => sound(f, "mob.ravager.roar", J(f, 6), 0.9, 3), gulp: (f) => sound(f, "mob.slime.big", J(f, 4), 0.5, 2.6),
  /** it comes out of his mouth, and each time more: the ticks it runs for */
  blood: (f) => spew(f, 12), blood2: (f) => spew(f, 18), blood3: (f) => spew(f, 30),
  knock: (f) => { const q = J(f, 0); sound(f, "mob.warden.heartbeat", q, 0.7, 5); sound(f, "dig.bone_block", q, 0.4, 3); shake(f, q, 0.15, 0.2, 30); }, rip: (f) => { const a = J(f, 0), b = J(f, 1); sound(f, "mob.sheep.shear", a, 0.35, 4); sound(f, "mob.slime.big", b, 0.4, 4); sound(f, "dig.bone_block", a, 0.6, 3); for (let i = 0; i < 9; i++) { const k = Math.random(); dust(f, "qol:gore", { x: a.x + (b.x - a.x) * k + rnd(-0.7, 0.7), y: a.y + 1.6 + rnd(0, 0.8), z: a.z + (b.z - a.z) * k + rnd(-0.7, 0.7) }); } shake(f, a, 0.25, 0.3, 30); },
  /** out of the open back: the bird stands where the hollow is */
  hatch: (f) => { const a = J(f, 0), b = J(f, 1), h = f.home; f.bird = hatch(f.dim, { x: a.x * 0.85 + b.x * 0.15, y: f.loc.y + 2, z: a.z * 0.85 + b.z * 0.15 }, f.yaw, { ...h?.bird, mid: h?.mid, ring: h?.ring, floor: f.loc.y }); },
  splash: (f) => { const q = { ...f.loc, y: f.loc.y + 2 }; sound(f, "random.fizz", q, 0.4, 4); sound(f, "liquid.lava", q, 0.5, 4); sound(f, "random.explode", q, 0.6, 2.5); seethe(f, 5); smoke(f, q, 16, 3); shake(f, q, 0.5, 0.5, 40); }, paw: (f) => { sound(f, "liquid.lavapop", f.loc, 0.4, 3); sound(f, "mob.ravager.stun", J(f, 7), 0.5, 2); if (iron(f)) clang(f, J(f, 10), 0.4); seethe(f, 1); }, drown: (f) => { sound(f, "mob.ravager.stun", J(f, 7), 0.35, 2.2); smoke(f, { ...f.loc, y: (f.home?.mid.y ?? f.loc.y) + 1 }, 8, 2); },
  erupt: (f) => { const q = { ...f.loc, y: (f.home?.mid.y ?? f.loc.y) + 1 }; sound(f, "random.explode", q, 0.6, 4); sound(f, "liquid.lava", q, 0.5, 4); seethe(f, 8); sparks(f, q, 16); smoke(f, q, 16, 3); shake(f, q, 0.8, 0.6, 50); },
  burst: (f) => { const q = J(f, 5); if (f.act === "rub") { f.torn = true; set(f); } sound(f, "random.explode", q, 0.9, 3); sparks(f, q, 16); smoke(f, q, 14, 2); shake(f, q, 0.7, 0.5, 44); white(f, 0.4); if (iron(f)) clang(f, q, 0.8); }, throw: (f) => hurl(f), swallow: (f) => swallow(f),
};
const spew = (f, n) => { f.gush = n; const q = J(f, 7); sound(f, "mob.slime.big", q, 0.45, 3); sound(f, "mob.ravager.stun", q, 0.55, 3); };
/** blood out of the jaws, and what has already run down spreads under him */
function bleeding(f) { if (f.gush > 0) { f.gush--; const q = J(f, 7); for (let i = 0; i < 3; i++) dust(f, "qol:gore", { x: q.x + rnd(-0.4, 0.4), y: q.y - rnd(0, 0.7), z: q.z + rnd(-0.4, 0.4) }); (f.pool ??= []).push({ x: q.x, z: q.z }); if (f.gush % 5 === 0) sound(f, "mob.slime.small", q, 0.5, 2); } if (f.pool && f.t % 4 === 0) for (let i = 0; i < 4; i++) { const p = f.pool[Math.floor(Math.random() * f.pool.length)]; dust(f, "qol:gore", { x: p.x + rnd(-1.3, 1.3), y: f.loc.y + 0.15, z: p.z + rnd(-1.3, 1.3) }); } }
const event = (f, what) => { try { SAYS[what]?.(f); } catch (e) { warnOnce("ares-event", e); } };
// ---- the grab
function hurl(f) { const v = f.held; if (!v) return; const l = { ...v.p.location }, y = f.yaw * Math.PI / 180; K.harm(f, v.p, 2, undefined); K.freeHeld(f); try { v.p.applyKnockback({ x: -Math.sin(y) * 2.1 + Math.cos(y) * 0.5, z: Math.cos(y) * 2.1 + Math.sin(y) * 0.5 }, 0.62); } catch {} dust(f, "qol:gore", l); sound(f, "mob.warden.attack_impact", l, 0.7, 2.5); }
function swallow(f) { const v = f.held; if (!v) return; all(f, "§4§oHe has swallowed you whole."); sound(f, "mob.ravager.bite", J(f, 6), 0.5, 4); for (let i = 0; i < 4; i++) dust(f, "qol:gore", J(f, 6)); v.doomed = true; K.freeHeld(f); }
/** What takes hold: the blade (skewer) or the tongue (harpoon). Each goes on into one of two clips: you live and are thrown away, or little was left of you before and you are swallowed */
const HOLDS = { skewer: { limb: "bladeL", hurt: 2.6, low: "devour" }, harpoon: { limb: "tongue", hurt: 1.2, full: "chew", low: "bolt" } };
function grabs(f, m) {          // another boss is too heavy for it
  const h = HOLDS[base(f.move)]; if (!h || f.held || !m.danger || f.t < m.danger[0] || f.t > m.danger[1]) return; const v = prey(f, 40).find((q) => fair(q) && !/^qol:(humbaba|hydra|nyar|ares)/.test(q.typeId ?? "") && K.meets(f, q, h.limb)); if (!v) return;
  const low = v.typeId === "minecraft:player" && health(v) <= LOW, t = f.t; f.held = { p: v }; f.landed = true; K.harm(f, v, h.hurt, undefined); dust(f, "qol:gore", { ...v.location, y: v.location.y + 1 }); sound(f, h.limb === "tongue" ? "mob.slime.attack" : "mob.warden.attack_impact", v.location, 0.9, 2.5);
  const to = low ? h.low : h.full; if (to) { K.setAct(f, to); if (base(f.move) === "skewer") f.t = t; }          // the first half of both blades is drawn alike: nobody can tell before the mouth opens. Off the tongue it begins with the tongue out
}
/** He runs and does not look. What is solid at the height of his skull stops him, and that costs him more than any sword */
const REACH = 28;          // so far from the middle of his ground he goes by his own will
const BEND = { 1: 1.5, 2: 2.1, 3: 2.4 };          // degrees a tick by which the charge still bends after you: so heavy, and it is not enough, or it is
function ram(f, p) {
  const a = BODIES[f.ph].acts.ram, h = a.hit[0]; if (f.t < h[0] || f.t > h[1]) return; if (p) { const a = ((facing(f, p.location) - f.yaw + 540) % 360) - 180, m = BEND[f.ph]; if (Math.abs(a) < 80) f.yaw += Math.max(-m, Math.min(m, a * 0.16)); } if (f.t < h[0] + 3) return; const y = f.yaw * Math.PI / 180, q = J(f, 6);
  for (const s of [-0.7, 0, 0.7]) { const at = { x: q.x - Math.sin(y) * 0.6 + Math.cos(y) * s, y: f.loc.y + 2.6, z: q.z + Math.cos(y) * 0.6 + Math.sin(y) * s }; if (!solid(f.dim, at)) continue; return stunned(f, "crash", 0.07); }
}
function stunned(f, name, share) { K.freeHeld(f); f.mode = "act"; f.move = undefined; f.landed = true; f.vx = f.vz = undefined; f.cut = undefined; K.setAct(f, name); f.mem.breath = TEMPER[f.ph].breath; bleed(f, share); all(f, "§fHe ran into it. §7Now."); }
/** He hurts himself: never to death, the last blow is always somebody's */
function bleed(f, share) { try { const h = f.e.getComponent("minecraft:health"); h.setCurrentValue(Math.max(2, h.currentValue - BODIES[f.ph].health * share)); } catch (e) { warnOnce("ares-bleed", e); } }
/** He has run past you and weighs too much to stop. Either his arms hold: he slides, whips round and comes again (RUNS in a row at most). Or they do not (SPILL): he goes down and slides on his belly as far as the weight carries him, and the mouth keeps going for you all the way. Then he has to get up, and that is your time */
const RUNS = { 1: 1, 2: 3, 3: 1 }, SPILL = { 1: 0.4, 2: 0.45, 3: 0.55 };
function again(f, p) {
  if (f.act === "ram" && f.move === "ram") {
    const e = BODIES[f.ph].acts.ram.hit[0][1]; if (f.t !== e - 2 || !p || f.landed) return; const y = f.yaw * Math.PI / 180, go = (v) => ({ x: -Math.sin(y) * v, z: Math.cos(y) * v }), side = ((facing(f, p.location) - f.yaw + 540) % 360) - 180;
    if (Math.random() < SPILL[f.ph]) { f.owes = undefined; f.runsLeft = undefined; f.move = undefined; f.landed = true; { const to = facing(f, p.location) * Math.PI / 180, g = go(0.5); f.belly = { x: g.x - Math.sin(to) * 0.3, z: g.z + Math.cos(to) * 0.3 }; } f.hits = new Set(); K.setAct(f, side > 0 ? "spill_r" : "spill_l"); all(f, "§fHe cannot stop."); return; }
    if ((f.runsLeft ?? RUNS[f.ph]) <= 0) return; f.runsLeft = (f.runsLeft ?? RUNS[f.ph]) - 1; f.owes = undefined; f.move = undefined; f.slide = go(0.6); f.landed = true; K.setAct(f, "skid"); return;
  }
  if (f.act === "skid" && f.t === 8) { f.slide = undefined; const a = Math.abs(((facing(f, p.location) - f.yaw + 540) % 360) - 180); if (a > 70) return; const left = f.runsLeft; K.begin(f, "ram"); f.runsLeft = left; f.t = 8; }          // he has hardly stopped: half the scraping
  if (/^spill/.test(f.act)) {                                                       // where he slides was decided when he fell; only the heap turns round after you
    const k = Math.max(0, 1 - f.t / 34) ** 0.7, a = ((facing(f, p.location) - f.yaw + 540) % 360) - 180; if (f.t < 34 && f.belly) { f.shove = { x: f.belly.x * k, z: f.belly.z * k }; f.yaw += Math.max(-3.6, Math.min(3.6, a * 0.12)); if (f.t % 2 === 0) { smoke(f, f.loc, 4, 3); if (iron(f)) sparks(f, { ...J(f, 0), y: f.loc.y + 0.3 }, 5); } if (f.t % 7 === 0) sound(f, "dig.gravel", f.loc, 0.35, 3);
      const q = J(f, 0), w = Math.hypot(f.belly.x, f.belly.z); if (k > 0.35 && solid(f.dim, { x: q.x + f.belly.x / w * 2.6, y: f.loc.y + 1.5, z: q.z + f.belly.z / w * 2.6 })) { f.shove = f.belly = undefined; return stunned(f, "crash", 0.07); } } else f.shove = f.belly = undefined;
  } else if (f.belly) f.shove = f.belly = undefined;
}
/** mouth open and hurt: no rim holds him. Near it he does not even try to stop */
function rim(f) {
  const go = /^(ram|skid|spill_[lr])$/.test(f.act) && mad(f); f.reach = go ? 99 : REACH; if (!go) return false; if (past(f) > 0.4) { plunge(f); return true; }
  if (f.act === "ram" && f.t === BODIES[2].acts.ram.hit[0][1] - 2 && toRim(f, f.yaw) < 13) { const a = f.yaw * Math.PI / 180; f.owes = f.runsLeft = f.move = undefined; f.landed = true; f.belly = { x: -Math.sin(a) * 0.72, z: Math.cos(a) * 0.72 }; f.hits = new Set(); K.setAct(f, Math.random() < 0.5 ? "spill_r" : "spill_l"); }
  return false;
}
function during(f, p, m) { if (rim(f)) return; if (p) again(f, p); if (f.act === "ram" && f.t === 1) f.runsLeft = undefined; if (f.move === "ram" && f.act === "ram") ram(f, p); if (m?.grab && f.act === f.move) { grabs(f, m); if (f.t === (m.danger?.[1] ?? 99) + 6 && !f.held) { K.rest(f, 16); f.wait += 8; } } }
// ---- from one body to the next. A scene is a stage of its own: he neither thinks nor can be hurt
/** HE COMES DOWN ON WHOEVER STANDS UNDER HIM (his order, 2027-01-02, 05:18): twice what an anvil does that falls as far. An anvil: 2 for each block after the first, 40 at most. Armour counts. Everybody once, beasts too */
export const anvil = (blocks) => Math.min(40, Math.max(0, Math.ceil(blocks - 1) * 2));
function crushes(f) {
  const pose = K.pose(f)?.map(xyz); if (!pose) return; const low = Math.min(...pose.map((q) => q.y)); if (f.t <= 24) { f.high = low; f.crushed = new Set(); return; } if (f.high === undefined || f.t > 48) return;
  const all = [...around(f, 20), ...f.dim.getEntities({ location: f.loc, maxDistance: 24 })];
  for (const e of all) { try { if (f.crushed.has(e.id) || e.typeId.startsWith("qol:ares") || e.typeId === "minecraft:item" || !(health(e) > 0)) continue; const l = e.location; if (!pose.some((q) => Math.hypot(q.x - l.x, q.z - l.z) < 2.2 && q.y > l.y - 1 && q.y < l.y + 3.5)) continue;
    f.crushed.add(e.id); e.applyDamage(2 * anvil(f.high - l.y), { cause: "anvil" }); } catch (x) { warnOnce("ares-crush", x); } }
}
function scene(f, name, then) { K.freeHeld(f); f.stage = "scene"; f.mode = undefined; f.move = undefined; f.then = then; f.vx = f.vz = undefined; K.setAct(f, name); }
function stage(f, a) {
  if (f.stage === "sleep") { for (const e of a.ev ?? []) if (e[0] === f.t) event(f, e[1]); f.t = (f.t + 1) % a.n; still(f); return true; }
  if (f.stage !== "scene") return false; K.drive(f, 0, 0); if (f.dash) { const r = f.road; if (past(f) > 0.5 || f.t >= r.b) { f.dash = false; plunge(f); return true; } if (f.t > r.a) mow(f); } if (f.road) { const r = f.road, k = Math.max(0, Math.min(1, (f.t - r.a) / (r.b - r.a))); f.loc.x = r.from.x + (r.to.x - r.from.x) * k; f.loc.z = r.from.z + (r.to.z - r.from.z) * k; if (r.ys) f.loc.y = r.floor + along(r.ys, f.t); try { f.e.teleport(f.loc, { rotation: { x: 0, y: f.yaw } }); } catch {} } for (const e of a.ev ?? []) if (e[0] === f.t) event(f, e[1]); if (f.act === "cut") crushes(f); f.t++; if (f.act === "die") bleeding(f); if (f.act === "sink" && f.t > 8 && f.t % 3 === 0) seethe(f, Math.max(0.15, 1 - f.t / a.n));
  if (f.t >= a.n && f.then) { const g = f.then; f.then = undefined; g(); } return true;
}
/** a stone on three chains: whatever pushes, turns or plays with him, he and his chains are back where they were in the same tick, and the pose is said again every second (his word, 2027-01-02: "completely still, regardless of what happens") */
function still(f) {
  for (const [e, name, b] of [[f.e, "hang", "1"], [f.chained, "idle", "5"]]) try {
    if (!e?.isValid) continue; const l = e.location, r = e.getRotation?.(); if (Math.hypot(l.x - f.base.x, l.y - f.base.y, l.z - f.base.z) > 0.02 || (r && Math.abs(((r.y - f.yaw + 540) % 360) - 180) > 0.5)) e.teleport(f.base, { rotation: { x: 0, y: f.yaw } }); e.setRotation({ x: 0, y: f.yaw });          // every tick: head and trunk together
    if (f.clock % 20 === 0) { const i = DRAWN[b].acts[name].i; if (e.getProperty("qol:act") !== i) e.setProperty("qol:act", i); if (b === "1") for (const k of ["qol:gaze", "qol:lean"]) if (e.getProperty(k)) e.setProperty(k, 0); }
  } catch (x) { warnOnce("ares-still", x); }
  f.loc = { ...f.base };
  if (f.clock % 40 === 0) try { for (const e of f.dim.getEntities({ location: f.base, maxDistance: 60, families: ["qol_ares"] })) if (e.id !== f.e?.id && e.id !== f.chained?.id) e.remove(); } catch (x) { warnOnce("ares-twin", x); }          // mobs load later than blocks: an old one that came after the new one was hung
}
/** the long chains from his stumps to the walls: a body of its own that stands where he hangs (body 5, tools/ares/wall_chains.py). They fall against the walls when he does, and stay there */
function wallChains(dim, loc, yaw) { const b = DRAWN[5]; if (!b) return undefined; try { const e = born(dim, b.id, loc, yaw); e.teleport(loc, { rotation: { x: 0, y: yaw } }); e.setProperty("qol:act", b.acts.idle.i); return e; } catch (e) { warnOnce("ares-chains", e); return undefined; } }
/** high in his chains over the arena of the factory. o: { mid, ring, yaw, woke(), over() } */
export function hangHere(dim, base, o = {}) { const f = K.start(dim, base, { id: "factory", reach: 28, yaw: o.yaw ?? 0 }); f.home = o; K.body(f, "1", "hang", f.loc, o.kept?.him); f.stage = "sleep"; f.song = null; set(f); f.chained = o.kept?.links ?? wallChains(dim, f.loc, f.yaw); return f; }
/** who hangs at this place already: after the world was closed, or everybody was far away, the script knows nothing of him, but he is there */
export function hanging(dim, base) {
  const all = dim.getEntities({ location: base, maxDistance: 60, families: ["qol_ares"] }), good = (b, name) => all.find((e) => { try { return e.isValid && e.typeId === DRAWN[b].id && e.getProperty("qol:act") === DRAWN[b].acts[name].i && Math.hypot(e.location.x - base.x, e.location.y - base.y, e.location.z - base.z) < 3; } catch { return false; } });
  const him = good("1", "hang"), links = good("5", "idle"); return { him, links, rest: all.filter((e) => e !== him && e !== links) };
}
export function wake(f) { if (f.stage !== "sleep") return false; f.home?.woke?.(); f.song = undefined; try { f.chained?.setProperty("qol:act", DRAWN[5].acts.cut.i); } catch {} all(f, "§4§oThe chains were all that held him."); const m = f.home?.mid ?? f.base; f.base = { ...f.base, x: m.x, z: m.z }; scene(f, "cut", () => scene(f, "roar", () => { K.ready(f); f.wait = 6; })); return true; }
/** THE LAVA (his word, 2027-01-01, 22:52). With his mouth open he runs as he likes, and when a third of that phase is gone nothing keeps him from the rim any more (MAD): where a charge carries him over it, he is in, and nobody is told beforehand. So whoever stands with the lava behind him can end the phase early.
 * If he never does it by himself, the blow that would have ended him sends him on one last charge, and it ends there. He sinks slowly, pawing. Then nothing, HUSH ticks long, and no health bar either. Then he is out of it, naked, and charges */
const MAD = 0.67, HUSH = 64, SPEED = 0.74, SINKS = [[0, 0], [9, -2.8], [18, -1.9], [30, -2.8], [60, -4.2], [95, -8], [130, -16]], LEAPS = [[0, -7], [4, -1.5], [8, 2.6], [11, 2.9], [16, 0]];
const along = (ks, t) => { for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) { const [a, u] = ks[i - 1], [b, v] = ks[i]; return u + (v - u) * Math.max(0, (t - a) / (b - a)); } return ks[ks.length - 1][1]; };
/** how far he stands over the rim of the iron floor, in blocks; less than 0 inside */
const past = (f) => { const h = f.home; return h?.ring ? Math.hypot(f.loc.x - h.mid.x, f.loc.z - h.mid.z) - (h.ring - 2.2) : -99; };
const mad = (f) => f.ph === "2" && !!f.home?.ring && f.e.getComponent("minecraft:health").currentValue < BODIES[2].health * OPENS * MAD;
/** blocks from here to the rim if he goes on in this direction */
function toRim(f, yaw) { const h = f.home, a = yaw * Math.PI / 180, dx = -Math.sin(a), dz = Math.cos(a), x = f.loc.x - h.mid.x, z = f.loc.z - h.mid.z, b = x * dx + z * dz, c = x * x + z * z - (h.ring - 1) ** 2; return -b + Math.sqrt(Math.max(0, b * b - c)); }
function seethe(f, k, n = 5) { const y = (f.home?.mid.y ?? f.loc.y) - 0.9; for (let i = 0; i < n * k; i++) { const at = { x: f.loc.x + rnd(-2.6, 2.6), y, z: f.loc.z + rnd(-2.6, 2.6) }; dust(f, "minecraft:lava_particle", at); dust(f, "minecraft:basic_smoke_particle", at); } if (f.clock % 9 === 0) sound(f, "liquid.lavapop", { ...f.loc, y }, 0.5 + Math.random() * 0.3, 2.5 * k + 0.5); }
/** his last charge does not look where it treads either */
function mow(f) { const q = J(f, 6); for (const p of prey(f, 40)) { const l = p.location; if (fair(p) && !f.hits?.has(p.id) && Math.hypot(l.x - q.x, l.z - q.z) < 3 && Math.abs(l.y - f.loc.y) < 3) { (f.hits ??= new Set()).add(p.id); K.harm(f, p, 5, undefined); } } }
function plunge(f) {
  const h = f.home, a = Math.atan2(f.loc.z - h.mid.z, f.loc.x - h.mid.x), r = h.ring + 1, y = f.yaw * Math.PI / 180; f.shove = f.belly = f.slide = undefined; f.hits = undefined; f.song = null; f.reach = REACH;
  const to = { x: h.mid.x + Math.cos(a) * r - Math.sin(y) * 0.6, z: h.mid.z + Math.sin(a) * r + Math.cos(y) * 0.6 }; try { f.e.addEffect("fire_resistance", 400, { showParticles: false }); } catch {}
  scene(f, "sink", () => { all(f, "§7§oThe lava closes over him."); try { f.e.triggerEvent("qol:dead"); } catch (e) { warnOnce("ares-bar", e); } f.road = undefined; f.act = "sink"; f.t = BODIES[2].acts.sink.n - 1; for (let i = 1; i < HUSH; i += 9) later(f, i, () => seethe(f, i < 30 ? 0.3 : 0.1)); later(f, HUSH, () => erupt(f)); });
  f.road = { from: { ...f.loc }, to, a: 0, b: 12, ys: SINKS, floor: h.mid.y };
}
/** out of it, towards whoever is nearest, and on without a breath */
function erupt(f) {
  const h = f.home, p = prey(f, 90).filter(fair).sort((a, b) => near2(a.location, f.loc) - near2(b.location, f.loc))[0], from = { ...f.loc, y: (h?.mid?.y ?? f.loc.y) + (h?.ring ? LEAPS[0][1] : 0) }; f.yaw = facing(f, p?.location ?? h?.mid ?? f.base); f.loc = from; K.body(f, "3", "breach", from); f.song = undefined;
  const a = f.yaw * Math.PI / 180, far = h?.ring ? Math.min(toInside(f, h, a), p ? Math.max(9, Math.hypot(p.location.x - from.x, p.location.z - from.z) - 7) : 12) : 0; scene(f, "breach", () => { f.road = undefined; K.ready(f); f.wait = 0; if (MOVES[3].ram) K.begin(f, "ram"); });
  if (h?.ring) f.road = { from, to: { x: from.x - Math.sin(a) * far, z: from.z + Math.cos(a) * far }, a: 1, b: 16, ys: LEAPS, floor: h.mid.y };
}
/** how far he must jump at least to stand on iron, and no further than sixteen blocks */
function toInside(f, h, a) { for (let d = 6; d < 16; d++) if (Math.hypot(f.loc.x - Math.sin(a) * d - h.mid.x, f.loc.z + Math.cos(a) * d - h.mid.z) < h.ring - 9) return Math.max(d, 10); return 16; }
/** Half way through his health the pistons of his mouth give way. It is the same animal with the same bar: he only rubs them off, and roars */
function opens(f) {
  f.opened = true; try { f.e.addEffect("resistance", 220, { amplifier: 4, showParticles: false }); } catch {} all(f, "§7§oHe rubs his face on the ground.");
  scene(f, "rub", () => { f.ph = "2"; f.torn = undefined; set(f); scene(f, "roar", () => { all(f, "§4§oNothing holds his mouth any more."); K.ready(f); f.mem.raged = true; f.wait = 6; }); });
}
const set = (f) => { const d = f.ph === "2" || f.torn ? 1 : 0; if (f.dressed === d && f.dressedOn === f.e.id) return; f.dressed = d; f.dressedOn = f.e.id; if (f.ph !== "3") try { f.e.setProperty("qol:dress", d); } catch (e) { warnOnce("ares-dress", e); } };
function tick(f, p) { set(f); if (f.home?.ring && f.mode === "think") f.reach = REACH; flow(f, p); if (f.ph === "1" && !f.opened && f.mode === "think" && !f.held && f.e.getComponent("minecraft:health").currentValue < BODIES[1].health * OPENS) opens(f); }
function change(f) {
  if (f.ph !== "3") {          // no strength left, and he charges all the same: at you, and past you
    f.ph = "2"; set(f); const p = f.quarry; if (!f.home?.ring) { f.song = null; return scene(f, "sink", () => { f.then = undefined; try { f.e.triggerEvent("qol:dead"); } catch {} later(f, HUSH, () => erupt(f)); }); }
    f.reach = 99; if (p) f.yaw = facing(f, p.location); let d = toRim(f, f.yaw); if (d > 27) { const out = (Math.atan2(-(f.loc.x - f.home.mid.x), f.loc.z - f.home.mid.z) * 180 / Math.PI + 360) % 360; for (let k = 5; k < 180 && d > 27; k += 5) for (const s of [-1, 1]) { const q = toRim(f, f.yaw + s * k); if (q < d && q <= 27) { f.yaw += s * k; d = q; break; } } if (d > 27) { f.yaw = out; d = toRim(f, out); } }
    const a = f.yaw * Math.PI / 180, go = d + 1.5; scene(f, "ram", () => {}); f.hits = undefined; f.dash = true; f.road = { from: { ...f.loc }, to: { x: f.loc.x - Math.sin(a) * go, z: f.loc.z + Math.cos(a) * go }, a: 20, b: 20 + Math.ceil(go / SPEED) }; return;
  }
  f.song = null; all(f, "§7§oHe stops."); scene(f, "die", () => {
    f.pool = undefined; f.won = true; const gone = () => { f.stage = "over"; K.drop(f); }; if (f.foes || !BODIES[3].acts.split) { smoke(f, f.loc, 20, 3); gone(); f.home?.over?.(); return; }
    all(f, "§7Nobody remembers who built him."); later(f, 50, () => scene(f, "split", () => { const e = f.e; try { e.setProperty("qol:act", BODIES[3].acts.husk.i); e.triggerEvent("qol:dead"); } catch (x) { warnOnce("ares-husk", x); } if (f.bird) { f.bird.husk = e; f.e = undefined; } gone(); f.home?.over?.(f.bird); }));          // what is left of him lies there until the bird has flown
  });
}
MOVES[2].ram.at = [6, 27]; Object.assign(MOVES[2].ram, { any: true, cost: 1, w: 600, cd: 4 }); for (const [k, w, cd] of [["harpoon", 190, 110], ["skewer", 190, 150], ["reap", 90, 120]]) for (const ph of [2, 3]) Object.assign(MOVES[ph][k], { w: ph === 2 ? w : w / 2, cd }); MOVES[2].stomp.w = 10; MOVES[2].stomp.cd = 220; MOVES[2].drop.cd = 360;          // his word: phase 2 is mostly charges. So he runs from wherever he stands
const K = bossKit({
  family: "qol_ares", bodies: BODIES, joints: JOINTS, limb: LIMB, flesh: FLESH, moves: MOVES, temper: TEMPER, harm: 2.6, heft: 0.4, learn: true, surge: true, combo: { window: 54, step: 0.2, cap: 1.7 }, sets: SETS, heals: true, slack: 3, late: { lock: 6, turn: 0.3, step: 0.16, stretch: 1.15, leap: 11, heavy: 8 }, earn: { ticks: 34, near: 3, every: 200, soft: 1.6, brace: 0.55 }, counter: 1.35, crowd: 1.7, beasts: 1.4, trample: { r: 4, after: 20, every: 30, hurt: 3, force: 1.3 },          // between his legs is no place to live
  reach: 24, fury: 0.45, rage: 0.45,
  tread: 3.2, lap: 5.5, hind: 12, gap: 20, hand: 4.5, lift: 1.25, floor: 0.95, long: 14, gaze: { from: 4, joints: [5, 6, 7, 20], most: 48, acts: { idle: 1, walk: 1, trot: 1, run: 1, ram: 1, skid: 1, spill_l: 1, spill_r: 1, pant: 1 } }, feet: { 1: [10, 15], 2: [10, 15], 3: [10, 15] },
  on: {
    event, during, stage, change, tick, lost: (f) => { if (f.foes) { f.alone = 0; return; } K.drop(f); },
    cue: (f, m) => { if (!m.grab) sound(f, m.heavy ? "mob.ravager.roar" : "mob.hoglin.angry", f.loc, (f.ph === "1" ? 0.5 : 0.7) + Math.random() * 0.1, m.heavy ? 2.4 : 1.4); }, step: (f, q) => { sound(f, "mob.ravager.step", q, 0.6, 1.4); if (iron(f)) sound(f, "mob.irongolem.walk", q, 0.6, 1); shake(f, q, 0.06, 0.12, 14); },
    hurt: (f, part, q) => { if (iron(f) && !(f.ph === "2" && part === "head")) { sparks(f, q); sound(f, "mob.irongolem.hit", q, rnd(0.7, 0.9), 1.4); } else dust(f, "qol:gore", q); }, broken: (f, part, q) => { sparks(f, q ?? f.loc, 14); sound(f, iron(f) ? "mob.irongolem.crack" : "mob.zombie.woodbreak", f.loc, 0.5, 4); }, slam: (f, q) => { sound(f, "mace.heavy_smash_ground", q, 0.7, 3); shake(f, q, 0.35); },
    tired: (f) => all(f, "§7§oHe has run himself empty."), rage: (f) => all(f, { 1: "§4§oThe steel is shaking.", 2: "§4§oHe no longer feels the walls.", 3: "§4§oThere is nobody in there to stop." }[f.ph]), bit: (f, p) => dust(f, "qol:gore", { ...p.location, y: p.location.y + 1 }),
  },
});
const flow = flowing(K, NEXT, { most: { 1: 2, 2: 2, 3: 3 }, odds: { 1: 0.3, 2: 0.45, 3: 0.6 } });          // so many may run into each other; so often one does that has hit nobody
export const kit = K, bossSong = K.songFor;
/** whoever begins with the open mouth begins with what is left of the bar by then */
export function halfway(f) { if (f.ph !== "1") f.opened = true; if (f.ph === "2") try { f.e.getComponent("minecraft:health").setCurrentValue(Math.round(BODIES[2].health * OPENS)); } catch {} set(f); }
/** he stands there and it begins. ph: with which body */
function begin(dim, c, ph = 1, opts = {}) { const f = K.start(dim, c, { reach: 28, ...opts }); K.body(f, String(ph), "idle"); K.ready(f); halfway(f); return f; }
export function fightHere(player, ph = 1) { const l = player.location, c = { x: l.x, y: Math.floor(l.y), z: l.z + 20 }; stopHere(player); const f = begin(player.dimension, c, ph); f.yaw = facing(f, l); return f; }
export function stopHere(player) { for (const f of [...K.fights.values()]) if (f.dim.id === player.dimension.id && near2(f.base, player.location) < 90) K.drop(f); }
export const labStart = (dim, c, ph = 1) => begin(dim, c, ph, { id: "t" });          // for the report card
export function initAres() { K.listen(); system.runInterval(timed("ares", () => { for (const f of [...K.fights.values()]) try { K.step(f); } catch (e) { warnOnce("ares-step", e); } }), 1); }
