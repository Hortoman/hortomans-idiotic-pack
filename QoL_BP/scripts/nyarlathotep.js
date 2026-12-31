// NYARLATHOTEP, boss of the Martian temple (T36). His orders: .synaptic/playgrounds/T36-nyarlathotep/fight.md. The kit: boss_kit.js · the blood account: nyar_blood.js · the worms: nyar_worms.js
// Bodies: 1 the mummy with the sceptre · 2 the worm wears the skull · 3 carried by ropes · 4 the mouth tower, and beside it 5 the skull worm, which grows into 6 and falls again. 4 and 5/6 are two fights of the kit that share one account (f.mate).
// NOT TESTED IN GAME, not in main.js yet.
import { system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { BODIES } from "./nyarlathotep_data.js";
import { bossKit, later, sound, dust, shake, facing, bolt, white, push, prey, fair, say, xyz, at, health, around } from "./boss_kit.js";
import { angle } from "./boss_brain.js";
import { account } from "./nyar_blood.js";
import { brood } from "./nyar_worms.js";
import { ACTS } from "./nyar_worms_data.js";

export const JOINTS = 28;                                                          // in the order of POINTS in tools/nyarlathotep/fight/install.py
const cape = (c) => [[18 + 2 * c, 19 + 2 * c, 0.42]], legs = (b, r) => Object.fromEntries([0, 1, 4, 5].map((k) => [`${b}l${k}5`, b === 3 ? [[11 + 3 * k, 12 + 3 * k, r], [10 + 3 * k, 11 + 3 * k, r * 1.2]] : [[12 + 2 * k, 13 + 2 * k, r]]]));
/** What strikes, by body. The skull is as wide as it is drawn. */
export const LIMB = {
  "1skull": [[0, 1, 0.7], [2, 0, 0.4]], "1handR": [[7, 8, 0.4], [8, 9, 0.5], [0, 1, 0.55]], "1arms": [0, 1, 2, 3, 4].flatMap(cape),
  "2skull": [[2, 0, 0.5], [0, 1, 0.75]], "2handR": [[7, 8, 0.4], [8, 9, 0.5]], "2handL": [[11, 12, 0.4], [12, 13, 0.5]], ...Object.fromEntries([0, 1, 2, 3, 4].map((c) => [`2cape${c}5`, cape(c)])),
  "3skull": [[2, 0, 0.6], [0, 1, 0.8]], "3handR": [[7, 6, 0.5]], "3handL": [[9, 8, 0.5]], ...legs(3, 0.6), "3l06": [[11, 12, 0.6]],
  "4a05": [[4, 5, 0.65]], "4a04": [[4, 5, 0.65]], ...legs(4, 0.8), "4lip1R": [[1, 24, 0.9], [2, 25, 0.9]], "4lip2R": [[1, 2, 1]], "6a05": [[4, 5, 0.65]], "6a04": [[4, 5, 0.65]], ...legs(6, 0.8), "6lip1R": [[1, 24, 0.9], [2, 25, 0.9]], "6lip2R": [[26, 27, 1]],
  "5skull": [[3, 0, 0.6], [0, 1, 0.8]], "5b7": [[9, 10, 0.5]], "5b8": [[10, 12, 0.45]],
};
const king = (neck) => [[0, 1, 0.65, "head"], [4, 5, 0.75, "trunk"], ...(neck ? [[4, 2, 0.5, "neck"], [2, 0, 0.5, "neck"]] : []), [6, 7, 0.4, "armR"], [7, 8, 0.4, "armR"], [10, 11, 0.4, "armL"], [11, 12, 0.4, "armL"], [5, 14, 0.5, "legR"], [14, 15, 0.4, "legR"], [5, 16, 0.5, "legL"], [16, 17, 0.4, "legL"], ...[0, 1, 2, 3, 4].map((c) => [18 + 2 * c, 19 + 2 * c, 0.4, "cape" + c])];
const tower = (own) => [...(own ? [[26, 27, 0.9, "head"]] : []), [0, 1, 1.35, "trunk"], [1, 2, 1.2, "trunk"], ...[0, 1, 2, 3].map((k) => [4 + 2 * k, 5 + 2 * k, 0.55, "arm" + k]), ...[0, 1, 2, 3, 4, 5].flatMap((k) => [[0, 12 + 2 * k, 0.8, "leg" + k], [12 + 2 * k, 13 + 2 * k, 0.6, "leg" + k]])];
export const FLESH = {
  1: king(false), 2: king(true), 3: [[0, 1, 0.75, "head"], [2, 0, 0.6, "neck"], [4, 2, 0.7, "neck"], [4, 5, 1.1, "trunk"], [7, 6, 0.4, "armR"], [9, 8, 0.4, "armL"], ...[0, 1, 2, 3, 4, 5].flatMap((k) => [[4, 10 + 3 * k, 0.8, "leg" + k], [10 + 3 * k, 11 + 3 * k, 0.6, "leg" + k], [11 + 3 * k, 12 + 3 * k, 0.45, "leg" + k]])],
  4: tower(false), 6: tower(true), 5: [[0, 1, 0.8, "head"], ...[3, 4, 5, 6, 7, 8, 9, 10, 11].map((i) => [i, i + 1, 0.55, "trunk"])],
};
const N = (x, z) => [x, z];
/** at: from the table of reach (REACH=1 nyar_card.mjs), never guessed. cover: keeps you away from a fat worm on its way home. floor, fire, grab: never two of these at once with the other one in phase 4. */
export const MOVES = {
  1: { rake: { at: N(1.6, 4.4), w: 26, cd: 40, cost: 1, any: true }, reap: { at: N(1.6, 4.6), w: 20, cd: 70, cost: 2 }, mace: { at: N(2.6, 6.2), w: 14, cd: 120, cost: 2, heavy: true }, late: { at: N(3.4, 5.6), w: 15, cd: 180, cost: 2, heavy: true }, flail: { at: N(2.6, 6.2), w: 14, cd: 140, cost: 2, heavy: true, cover: 2 }, stab: { at: N(3, 7.4), w: 15, cd: 90, cost: 1, far: true },
    leap: { at: N(5, 10), w: 18, cd: 150, cost: 2, heavy: true, far: true, soft: 2, aim: 2.5 }, lash: { at: N(0, 4.4), w: 22, cd: 90, cost: 1, behind: true, all: true, cover: 1.6 }, embrace: { at: N(0, 3.4), w: 24, cd: 220, cost: 2, heavy: true, grab: true, close: true, strikes: [], danger: [20, 27] }, shed: { at: N(0, 30), w: 1, cd: 40, cost: 0, any: true, all: true, sheds: true }, crown: { at: N(5, 16), w: 10, cd: 420, cost: 3, heavy: true, fire: true, strikes: [], danger: [41, 61], until: 40, far: true } },
  2: { strike: { at: N(2.6, 6.4), w: 26, cd: 40, cost: 1, any: true }, held: { at: N(2.6, 6.4), w: 14, cd: 90, cost: 1 }, maul: { at: N(2.6, 6.4), w: 18, cd: 90, cost: 2 }, scythe: { at: N(2.6, 6.4), w: 20, cd: 120, cost: 2, heavy: true, cover: 2.4 }, anvil: { at: N(2.6, 6.4), w: 19, cd: 130, cost: 2, heavy: true }, spew: { at: N(4.5, 12.5), w: 15, cd: 260, cost: 3, heavy: true, far: true, fire: true, cover: 1.6, strikes: [], danger: [29, 60], until: 26 }, haul: { at: N(5, 8.6), w: 26, cd: 110, cost: 2, heavy: true, far: true, soft: 4, aim: 1.5 },
    behind: { at: N(0, 5.4), w: 24, cd: 80, cost: 1, behind: true, all: true }, seize: { at: N(0, 3.4), w: 22, cd: 240, cost: 2, heavy: true, grab: true, close: true, strikes: [], danger: [16, 20] }, rend: { at: N(1.8, 3.8), w: 20, cd: 60, cost: 1, any: true, close: true }, spears: { at: N(2.6, 5.8), w: 16, cd: 200, cost: 3, heavy: true, until: 49 }, shed: { at: N(0, 30), w: 1, cd: 40, cost: 0, any: true, all: true, sheds: true } },
  3: { snap: { at: N(3.4, 6.6), w: 24, cd: 40, cost: 1, any: true }, later: { at: N(3.4, 6.6), w: 20, cd: 110, cost: 1 }, puppet: { at: N(1.8, 4.6), w: 18, cd: 90, cost: 2, close: true }, pillars: { at: N(2.8, 6.6), w: 26, cd: 130, cost: 2, heavy: true }, sweep: { at: N(2.6, 7.4), w: 16, cd: 120, cost: 2, heavy: true, cover: 2.4 }, roots: { at: N(5, 18), w: 17, cd: 260, cost: 3, heavy: true, far: true, floor: true, strikes: [], danger: [36, 67] }, fall: { at: N(5, 10), w: 22, cd: 130, cost: 2, heavy: true, far: true, soft: 3, aim: 2, strikes: [], danger: [27, 31], until: 16 },
    ring: { at: N(3.4, 8.4), w: 12, cd: 420, cost: 3, heavy: true, fire: true, all: true, strikes: [], danger: [29, 73], cover: 1.4 }, offer: { at: N(1, 5.4), w: 18, cd: 260, cost: 2, heavy: true, grab: true, strikes: [], danger: [16, 20] }, kick: { at: N(2.5, 7.4), w: 18, cd: 70, cost: 1, behind: true, all: true }, shed: { at: N(0, 30), w: 1, cd: 40, cost: 0, any: true, all: true, sheds: true } },
};
const giant = { sweep: { at: N(4.4, 9.4), w: 20, cd: 100, cost: 2, heavy: true, cover: 2.4 }, crush: { at: N(5.4, 8.6), w: 34, cd: 110, cost: 2, heavy: true }, maw: { at: N(2.4, 7.4), w: 18, cd: 130, cost: 2, heavy: true, close: true }, scream: { at: N(3, 12.4), w: 8, cd: 360, cost: 3, heavy: true, far: true, fire: true, strikes: [], danger: [39, 75], until: 20 }, gather: { at: N(1.5, 9.8), w: 16, cd: 240, cost: 2, heavy: true, grab: true, strikes: [], danger: [20, 25] }, forest: { at: N(5, 20), w: 12, cd: 240, cost: 3, heavy: true, far: true, floor: true, all: true, strikes: [], danger: [40, 75] } };
MOVES[4] = { ...giant, rain: { at: N(0, 30), w: 1, cd: 40, cost: 0, any: true, all: true, sheds: true } }; MOVES[6] = { ...giant };
MOVES[5] = { snap: { at: N(2.4, 8), w: 26, cd: 36, cost: 1, any: true }, twice: { at: N(1.4, 4.6), w: 18, cd: 80, cost: 2 }, whirl: { at: N(0, 4), w: 20, cd: 90, cost: 1, any: true, all: true, behind: true }, spring: { at: N(5, 13.5), w: 24, cd: 90, cost: 2, heavy: true, far: true, soft: 3, aim: 3, lock: 10 }, bore: { at: N(6, 20), w: 18, cd: 200, cost: 3, heavy: true, far: true, floor: true, strikes: [], danger: [50, 51] }, spit: { at: N(5, 14), w: 18, cd: 170, cost: 2, far: true, fire: true, strikes: [], danger: [17, 45], until: 37 }, clutch: { at: N(1, 7), w: 18, cd: 240, cost: 2, heavy: true, grab: true, strikes: [], danger: [17, 22] } };
/** 1 is even, 2 early or late, 3 long and in waves, 4 one slow voice and one quick one (fight.md, 2). */
export const TEMPER = {
  1: { think: [22, 50], ring: 4.2, turn: 4, breath: 7, rest: [54, 76], on: 0.5, lead: 0.5, stand: 0.45, prowl: 0, heft: 0.012 }, 2: { think: [10, 38], ring: 4.8, turn: 6, breath: 7, rest: [52, 72], on: 0.6, lead: 0.65, stand: 0.35, prowl: 0, heft: 0.014 },
  3: { think: [14, 40], ring: 5.4, turn: 4.5, breath: 9, rest: [56, 76], on: 0.6, lead: 0.7, stand: 0.35, prowl: 0, heft: 0.014 }, 4: { think: [26, 58], ring: 6.4, turn: 3, breath: 8, rest: [60, 84], on: 0.5, lead: 0.7, stand: 0.5, prowl: 0, heft: 0.01 },
  5: { think: [10, 30], ring: 4.6, turn: 9, breath: 6, rest: [44, 60], on: 0.6, lead: 0.75, stand: 0.2, prowl: 0.4, heft: 0.05 }, 6: { think: [30, 62], ring: 6.4, turn: 3, breath: 7, rest: [60, 84], on: 0.5, lead: 0.65, stand: 0.5, prowl: 0, heft: 0.01 },
};
for (const n of "123456") { TEMPER[n].pace = (BODIES[n].acts.walk.pace ?? 1.6) / 20 * (n === "5" ? 0.62 : 1.25); TEMPER[n].aim ??= 4.5; }          // the legs follow the speed; he may hurry a little more than he was drawn
const SEEN = 1.25, SOFT = 1.35;                                                    // the head is worth more, and so is an opening
const flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), blood = (f) => f.party.A, skull = (f) => f.party.A.skull, open = (f) => { const a = K.act(f), o = a?.open; return f.act === "pant" || f.act === "stagger" || !!o && f.t >= o[0] && f.t <= o[1]; };
const all = (f, t) => { for (const p of around(f, 60)) say(p, t); };

const K = bossKit({
  family: "qol_nyarlathotep", bodies: BODIES, joints: JOINTS, limb: LIMB, flesh: FLESH, moves: MOVES, temper: TEMPER, harm: 3, heft: 0.3, reach: 19, fury: 0.35, rage: 0.45, own: true, hand: 4.2, lap: 2.8, hind: 7, gap: 13, tread: 1.6, light: 0.5, beasts: 1.7,
  feet: { 1: [15, 17], 2: [15, 17], 3: [12, 15, 18, 21, 24, 27], 4: [13, 15, 17, 19, 21, 23], 6: [13, 15, 17, 19, 21, 23] },
  on: { favour, during, event, stage, cue, tick: think, hurt, ended: (f, p, m) => { if (m?.grab) { f.held = undefined; } return false; }, change: () => {}, lost: (f) => { if (f.foes) { f.alone = 0; return; } over(f); },          // against another boss (which is out of reach while it changes) he waits
   
    swing: (f, s, q, first) => { if (first) sound(f, f.ph === "4" || f.ph === "6" ? "mob.ravager.stun" : "mob.phantom.swoop", q, 0.6, 1.8); }, step: (f, q) => { sound(f, "mob.slime.big", q, 0.5, 0.8); if (f.ph === "4" || f.ph === "6") shake(f, q, 0.12, 0.2, 12); }, tired: (f) => sound(f, "mob.warden.listening", f.loc, 0.5, 3), rage: (f) => sound(f, "mob.warden.roar", f.loc, 0.6, 5),
    shot: (f, e) => { const l = e.location ?? f.loc, m = K.limbAt(f.dim, l); if (m && m.e === f.e) m.struck(5, e.source, l); else hurt(f, "trunk", l, true, 5, e.source); },          // his health is counted by the script: without this an arrow did nothing
    broken: (f, part, q) => { for (let i = 0; i < 5; i++) dust(f, "qol:gore", q ?? f.loc); sound(f, "mob.zombie.woodbreak", f.loc, 0.5, 3); }, slam: (f, q) => { sound(f, "mace.heavy_smash_ground", q, 0.6, 3); shake(f, q, 0.4); }, bit: (f, p) => dust(f, "qol:gore", { ...p.location, y: p.location.y + 1 }) },
});
export const kit = { ...K, step }, bossSong = K.songFor;

// ---- what he wants
/** Where a fat worm creeps home, he stands in between; what the other one is doing forbids the unfair half of his moves. Everything else is left to the lot. */
const lands = (ph, name) => { const m = MOVES[ph][name], h = BODIES[ph].acts[name].hit; return h?.length && !m.danger ? h : [m.danger ?? [999, 999]]; };
function favour(f, name, m, s) {
  if (m.heavy && !m.fire) for (const w of f.party.B.list) { const h = ACTS[w.act].hit; if (h && w.t < h[1] && lands(f.ph, name).some(([a, b]) => a < h[1] - w.t + 6 && b > h[0] - w.t - 6)) return 0; }          // and he begins none that would land with a bite already on its way
  const P = f.party, A = P.A, o = f.mate; if (m.sheds) return A.due > 0 ? 400 : 0;
  if (o && o.stage === "fight" && o.mode === "act") { const q = MOVES[o.ph][o.move]; if (q) { if (m.heavy && q.heavy) return 0; if (m.grab || q.grab) return m.grab && q.grab ? 0 : 0.3; if (m.floor && q.floor || m.fire && q.fire) return 0; } }          // one ticket for heavy blows, never two grabs, two fires or two things out of the floor
  if (o && m.heavy && f.clock - (o.lastHeavy ?? -99) < 24) return 0;                // it changes hands no quicker than 1.2 s
  let k = 1; if (P.carrier && m.cover) k *= m.cover; if (f.ph === "2" && s.a > 40 && !m.behind && !m.all) k *= 0.5;          // on the side of the cold eye he hardly sees you
  if (P.near > 3 && m.sheds) k = 0; if (m.grab && P.near > 1) k *= 0.4;              // where worms are about to leap he does not grab as well
  return k;
}
function think(f, p) {
  if (f.ph === "2" && p) TEMPER[2].turn = angle(f.yaw, facing(f, p.location)) > 12 ? 3 : 6.4;          // the blind side: he comes round to it slowly
  if (f.mode === "act" && MOVES[f.ph]?.[f.move]?.heavy) f.lastHeavy = f.clock;
  if (blood(f).due > 0 && f.mode === "think" && !f.tired && f.wait > 6) f.wait = 6;
}
function cue(f, m, name) {
  const loud = m.heavy ? "mob.ravager.roar" : "mob.hoglin.angry", q = f.loc; f.marks = []; f.burnt = undefined;
  if (m.grab) { sound(f, "mob.warden.sonic_charge", q, 1.3, 2.5); return; } if (m.sheds) return sound(f, "mob.slime.attack", q, 0.4, 4); if (m.fire) return sound(f, "mob.blaze.breathe", q, 0.5, 4); if (m.floor) return sound(f, "mob.warden.dig", q, 0.8, 4);
  sound(f, loud, q, f.ph === "5" ? 1.4 : f.ph > "3" ? 0.45 : 0.7, 2);
}
// ---- what the drawn moves say
function event(f, what, power) {
  const [k, bone] = what.split(":"), q = f.loc;
  if (k === "shed") { if (!f.party) return; const A = blood(f); if (A.due <= 0 && f.said.size > 2) return; A.due = Math.max(0, A.due - 1); const J = K.pose(f), c = +(/\d/.exec(bone)?.[0] ?? 0), i = f.ph < "3" ? 19 + 2 * c : f.ph === "3" ? 4 : 5 + 2 * c, h = J?.[Math.min(JOINTS - 1, i)], a = Math.random() * 6.28, r = f.ph === "4" ? 2.5 : 1; f.party.B.drop(undefined, h ? { x: h[0] + Math.cos(a) * r, y: Math.max(q.y + 0.6, Math.min(h[1], q.y + 4)), z: h[2] + Math.sin(a) * r } : { ...q }); return; }
  if (k === "grab") { f.reachFor = f.t + power; return; }
  if (k === "feast" || k === "claw") { const v = f.held; if (v) { K.harm(f, v.p, k === "feast" ? 3 : 1.6, undefined); sound(f, "mob.ravager.bite", v.p.location, 0.7, 2); } return; }
  if (k === "throw") { const v = f.held; if (v) { K.freeHeld(f); const r = f.yaw * Math.PI / 180; try { v.p.applyKnockback({ x: -Math.sin(r + 0.5) * 1.4, z: Math.cos(r + 0.5) * 1.4 }, 0.5); } catch {} } return; }
  if (k === "voice" || k === "scream") { sound(f, "mob.warden.roar", q, f.ph === "5" ? 1.2 : 0.6, 6); shake(f, q, 0.4, 1); if (k === "voice" && f.stage === "fight") { push(f, 6.5, 1.1); for (const p of prey(f, 9)) try { p.addEffect("darkness", 60, { amplifier: 0, showParticles: false }); } catch {} } return; }
  if (k === "slam" || k === "body") return void K.slam(f, k === "slam" ? ahead(f, 3) : { ...q }, k === "slam" ? 2.4 : 3.6, k === "slam" ? 3 : 5);
  if (k === "heave") { const p = nearest(f); if (p) { const v = f.pace?.id === p.id ? f.pace : { x: 0, z: 0 }, k9 = (f.marks?.length ?? 0) % 2 ? 8 : 4, m = { x: p.location.x + v.x * k9, y: q.y, z: p.location.z + v.z * k9 }; (f.marks ??= []).push(m); sound(f, "dig.gravel", m, 0.5, 2); for (let i = 0; i < 12; i++) later(f, i, () => dust(f, "minecraft:basic_smoke_particle", { x: m.x + Math.random() * 1.6 - 0.8, y: m.y + 0.1, z: m.z + Math.random() * 1.6 - 0.8 })); } return; }          // the earth moves where you will be; what comes up comes 9 to 14 ticks later
  if (k === "ground") { const m = f.marks?.shift(); if (m) { hitAt(f, m, 1.35, 4, 0.7); sound(f, "mob.evocation_fangs.attack", m, 0.6, 2.5); for (let i = 0; i < 6; i++) dust(f, "qol:gore", { x: m.x, y: m.y + i * 0.4, z: m.z }); } return; }
  if (k === "under") { f.buried = true; for (let i = 0; i < 8; i++) dust(f, "minecraft:basic_smoke_particle", q); return; }
  if (k === "over") { f.buried = false; const m = f.marks?.shift(); if (m && Math.hypot(m.x - f.base.x, m.z - f.base.z) < f.reach + 2) try { f.e.teleport(m, { rotation: { x: 0, y: f.yaw } }); f.loc = { ...m }; } catch (e) { warnOnce("nyar-bore", e); } if (m) { hitAt(f, m, 1.5, 4.5, 0.9); shake(f, m, 0.4); for (let i = 0; i < 8; i++) dust(f, "qol:gore", { x: m.x, y: m.y + i * 0.4, z: m.z }); } return; }
  if (k === "spit") { const p = nearest(f), J = K.pose(f), h = J?.[1]; if (!p || !h) return; const T = 15, v = f.pace?.id === p.id ? f.pace : { x: 0, z: 0 }, to = [p.location.x + v.x * T * 0.7, p.location.y + 0.4, p.location.z + v.z * T * 0.7], g = 0.05; sound(f, "mob.ghast.fireball", xyz(h), 0.7, 2); K.toss(f, h, [(to[0] - h[0]) / T, (to[1] - h[1]) / T + g * (T + 1) / 2, (to[2] - h[2]) / T], { fall: g, size: 0.8, trail: (z) => dust(f, "minecraft:basic_flame_particle", xyz(z)), meets: (z) => { K.harm(f, z, 2.6, undefined); try { z.setOnFire?.(3, true); } catch {} }, lands: (z) => hitAt(f, xyz(z), 1.5, 2, 0.4) }); return; }
}
const nearest = (f) => { const L = prey(f, 44).filter(fair); return L.find((p) => p.id === f.target) ?? L.sort((a, b) => flat(a.location, f.loc) - flat(b.location, f.loc))[0]; }, ahead = (f, d) => { const r = f.yaw * Math.PI / 180; return { x: f.loc.x - Math.sin(r) * d, y: f.loc.y, z: f.loc.z + Math.cos(r) * d }; };
function hitAt(f, m, r, n, up) { for (const p of prey(f, 44)) if (fair(p) && flat(p.location, m) < r && Math.abs(p.location.y - m.y) < 2.4) K.harm(f, p, n, { x: p.location.x - m.x, z: p.location.z - m.z }, up); }
function during(f, p, m) {
  const a = K.act(f); if (!m || f.act !== f.move) return;
  if (m.grab && a.held && !f.held && f.reachFor !== undefined && f.t <= f.reachFor && f.t >= a.ev[0][0]) {          // whom the hands reach: anywhere between his chest and where they close
    const q = at(f, ...a.held[Math.min(f.t, a.held.length - 1)]), l = f.loc, dx = q.x - l.x, dz = q.z - l.z, n = Math.hypot(dx, dz) || 1;
    for (const v of prey(f, 40)) { if (!fair(v)) continue; const x = v.location.x - l.x, z = v.location.z - l.z, on = (x * dx + z * dz) / n, off = Math.abs(x * dz - z * dx) / n; if (on > 0.2 && on < n + 1.1 && off < 1.15 && Math.abs(v.location.y - l.y) < 2) { f.held = { p: v }; f.landed = true; K.harm(f, v, 1, undefined); sound(f, "mob.warden.attack_impact", v.location, 0.8, 2); break; } }
  }
  if (m.grab && !f.held && f.reachFor !== undefined && f.t > f.reachFor + 9 && !f.landed) { f.reachFor = undefined; K.rest(f, 18); f.wait += 6; return; }          // nobody in his arms: he does not eat the air, he stands there with them empty
  if (f.t === 1) f.reachFor = undefined;
  if (m.fire && a.ev) for (const [t, what, long] of a.ev) if ((what === "fire" || what === "gaze") && f.t >= t && f.t <= t + long) burn(f, what);
}
/** Fire out of the mouth, where the mouth looks. The ring is two waves that run outwards: at his chest it is safe, and one can jump them; the gaze is a line you can step out of. */
function burn(f, what) {
  const J = K.pose(f); if (!J) return; const big = f.ph === "4" || f.ph === "6", ring = f.move === "ring", R = 3.2 + (f.t - 29) % 22 / 22 * 6.4, a = big ? [J[1], [(J[24][0] + J[25][0]) / 2, J[1][1], (J[24][2] + J[25][2]) / 2]] : [J[0], J[1]], o = a[1]; let dx = o[0] - a[0][0], dz = o[2] - a[0][2]; const n = Math.hypot(dx, dz) || 1; dx /= n; dz /= n; if (what === "gaze") { const r = f.yaw * Math.PI / 180; dx = -Math.sin(r); dz = Math.cos(r); } f.burnt ??= new Map(); const len = big ? 12 : what === "gaze" ? 16 : 9, wide = what === "gaze" ? 0.75 : big ? 1.3 : 1.1;
  if (f.t % 2 === 0) for (let i = 1; i < (ring ? 14 : 6); i++) { const s = i / 5 * len, g = ring ? Math.random() * 6.28 : 0, x = ring ? f.loc.x + Math.cos(g) * R : o[0] + dx * s, z = ring ? f.loc.z + Math.sin(g) * R : o[2] + dz * s; dust(f, what === "gaze" ? "minecraft:soul_particle" : "minecraft:basic_flame_particle", { x, y: ring ? f.loc.y + 0.4 : what === "gaze" ? f.loc.y + 1.4 : Math.max(f.loc.y + 0.4, o[1] + (f.loc.y + 0.4 - o[1]) * Math.min(1, s / 4)), z }); }
  if (f.t % 6 === 0) sound(f, "mob.ghast.fireball", f.loc, 0.5, 1.5);
  for (const p of prey(f, 30)) { if (!fair(p) || f.t - (f.burnt.get(p.id) ?? -99) < 12) continue; const x = p.location.x - o[0], z = p.location.z - o[2], on = x * dx + z * dz, off = Math.abs(x * dz - z * dx), d = flat(p.location, f.loc); if (ring ? Math.abs(d - R) < 0.55 && p.location.y - f.loc.y < 0.7 : on > -0.3 && on < len && off < wide + on * (what === "gaze" ? 0 : 0.1) && p.location.y - f.loc.y < 3.2) { f.burnt.set(p.id, f.t); K.harm(f, p, what === "gaze" ? 2 : 2.4, undefined); try { if (what === "gaze") p.addEffect("wither", 40, { amplifier: 0 }); else p.setOnFire?.(2, true); } catch {} } }
}
// ---- being hurt, and what it does to the account
function show(f) { const h = f.ph === "5" || f.ph === "6" ? skull(f).hp / (f.ph === "6" ? 54 : 40) : blood(f).hp / 100; try { f.e.getComponent("minecraft:health")?.setCurrentValue(Math.max(1, Math.min(1, h) * BODIES[f.ph].health)); } catch (e) { warnOnce("nyar-show", e); } }
function hurt(f, part, q, game, n = 1) {
  if (f.stage !== "fight" || f.buried) return; const k = (part === "head" ? SEEN : 1) * (open(f) ? SOFT : 1), second = f.ph === "5" || f.ph === "6"; dust(f, "qol:gore", q); f.hurtN = (f.hurtN ?? 0) + n;
  blood(f).hurt(second ? "skull" : "him", n * k / BODIES[f.ph].health * (second ? f.ph === "6" ? 54 : 34 : 100)); show(f);
}
function told(f, what, w, much) {
  const P = f.party, m = P.main, s = P.second;
  if (what === "home") { sound(m, "mob.warden.heartbeat", m.loc, 0.7, 5); for (let i = 0; i < 6; i++) dust(m, "minecraft:heart_particle", { x: m.loc.x, y: m.loc.y + 2 + Math.random() * 2, z: m.loc.z }); all(m, "§4It came home full."); show(m); }
  if (what === "dead" && w && m.stage === "fight") { show(m); if (w.fat && m.mode === "think" && m.act !== "stagger") { sound(m, "mob.warden.hurt", m.loc, 0.8, 3); m.wait += 12; } }          // a fat one dies: he flinches
  if (what === "out") show(m);
  if (what === "small") { P.wake = true; } if (what === "meal" && s) { sound(s, "mob.ravager.bite", s.loc, 0.6, 3); if (s.stage === "fight" && s.mode === "think") { s.mode = "act"; s.move = undefined; s.landed = true; K.setAct(s, "eat"); } all(m, much === 1 ? "§4It feeds the skull." : "§4It has eaten " + much + ". §7It swells."); }
  if (what === "bloom" && s) bloom(s); if (what === "fold" && s) fold(s); if (what === "gone" && m.ph === "4") P.done = true;
  if (what === "dead" && !w && s) dies(s, "death"); if (what === "rage") { P.raged = much; if (m.ph === "4" && P.A.hp <= 0) dies(m, "death"); else if (m.stage === "fight") { m.mode = "act"; m.move = undefined; m.landed = true; K.setAct(m, "rage"); TEMPER[4].think = [14, 36]; } }
}
// ---- the changes. In stage "change" the kit only plays the clip
function scene(f, name, ticks, then) { f.stage = "change"; f.mode = "act"; f.move = undefined; K.freeHeld(f); f.q = []; if (BODIES[f.ph].acts[name]) K.setAct(f, name); later(f, ticks ?? BODIES[f.ph].acts[name].n, () => { try { then(); } catch (e) { warnOnce("nyar-scene", e); } }); }
function next(f, ph, last) {                                                       // what is spent folds up; the new one begins in its pile, behind one bolt
  const P = f.party; P.B.end(); scene(f, last, last === "given" ? undefined : 34, () => { bolt(f, { ...f.loc }); white(f, 0.6); K.body(f, ph, "birth"); f.stage = "change"; f.q = []; show(f); later(f, BODIES[ph].acts.birth.n, () => { P.A.phase(+ph); show(f); K.ready(f); }); });
}
function rise(f) {                                                                 // out of the foot of the tower
  const P = f.party, r = (f.yaw + 70) * Math.PI / 180, l = { x: f.loc.x - Math.sin(r) * 4, y: f.loc.y, z: f.loc.z + Math.cos(r) * 4 }; let s = P.second;
  if (!s || !K.fights.has(s.id)) { s = K.start(f.dim, f.base, { id: f.id + "_skull", reach: f.reach, posts: f.posts, box: f.box, foes: f.foes, tags: f.tags, yaw: f.yaw }); s.party = P; s.id ??= f.id + "_skull"; s.mate = f; f.mate = s; P.second = s; s.second = true; }
  if (s.e) l.x = s.loc.x, l.z = s.loc.z; s.loc = l; K.body(s, "5", "birth", l); s.stage = "change"; show(s); later(s, BODIES[5].acts.birth.n, () => { K.ready(s); });
}
function bloom(s) { scene(s, "bloom", undefined, () => {}); }
function grown(s) { bolt(s, { ...s.loc }); K.body(s, "6", "birth"); s.stage = "change"; s.q = []; show(s); later(s, Math.min(60, BODIES[6].acts.birth.n), () => K.ready(s)); }
function fold(s) { scene(s, "fold", undefined, () => {}); }
function dies(f, name) { f.dead = true; scene(f, name, undefined, () => { bolt(f, { ...f.loc }); if (alive(f.e)) try { f.e.remove(); } catch {} f.e = undefined; }); }
const alive = (e) => { try { return !!e && e.isValid; } catch { return false; } };
function stage(f) { return f.dead && !alive(f.e); }
function over(f) { const P = f.party; P.B.clear(); if (P.second) { P.second.stage = "over"; K.drop(P.second); } K.drop(P.main); }

/** One tick of the whole party. In the game and in the lab the same. */
function step(f) {
  if (f.second) return; const P = f.party, A = P.A, s = P.second; K.step(f); if (s && K.fights.has(s.id)) { K.step(s); }
  if (!K.fights.has(f.id)) return; const said = f.stage === "fight" || f.dead || s?.stage === "fight" || s?.stage === "change";
  if (P.done) { if (!P.last) { P.last = f.clock; P.B.end(); } if (f.clock - P.last > 90) { P.won = true; over(f); } return tail(P); }
  if (f.ph < "4") { if (f.stage === "fight" && A.hp <= 0) { A.over = false; return next(f, String(+f.ph + 1), f.ph === "1" ? "given" : "stagger"); } }
  if (said) A.tick(0.05); if (P.wake && f.ph === "4") { P.wake = false; rise(f); } if (s && A.skull.state === "giant" && s.ph === "5") grown(s);
  P.carrier = [...P.B.list].some((w) => w.m.home && w.m.fat > 0); P.near = [...P.B.list].filter((w) => !w.m.home).length;
  if (f.clock % 60 === 0 && s && s.stage === "fight") show(s); if (A.due > 0) { if ((P.dueFor = (P.dueFor ?? 0) + 1) > 200) { A.due--; const a = Math.random() * 6.28; P.B.drop(undefined, { x: f.loc.x + Math.cos(a) * 2, y: f.loc.y + 0.6, z: f.loc.z + Math.sin(a) * 2 }); } } else P.dueFor = 0;          // he had no time to shed them: they find their own way out
  tail(P);
}
const tail = (P) => P.B.tick();
/** opts: id, reach, posts, box, foes, tags; ph: with which body he begins. */
export function begin(dim, base, opts = {}) {
  const f = K.start(dim, base, { ...opts, id: opts.id ?? "nyar" + dim.id }), P = f.party = { main: f }, ph = String(opts.ph ?? 1), A = P.A = account({ auto: false, on: (what, w, much) => { try { told(f, what, w, much); } catch (e) { warnOnce("nyar-told", e); } } }); P.stink = undefined;
  const soon = () => [f, P.second].some((q) => q && q.stage === "fight" && q.mode === "act" && MOVES[q.ph][q.move]?.heavy && lands(q.ph, q.move).some(([a, b]) => a - q.t < 38 && b - q.t > 12));          // a leap bites 20 to 30 ticks after it begins: never in the same moment as a heavy blow
  P.B = brood({ A, dim, prey: () => prey(f, 44).filter(fair), calm: () => !soon() && !f.held && !P.second?.held, strike: (p, n) => K.harm(f, p, n, undefined), smell: (p) => { P.stink = { id: p.id, until: f.clock + 160 }; }, smells: () => P.stink && P.stink.until > f.clock ? P.stink.id : undefined,
    home: (w) => { const to = A.goal(w), q = to === "skull" ? P.second : to === "him" ? f : undefined; return q && alive(q.e) ? { x: q.loc.x, y: q.loc.y, z: q.loc.z, r: q.ph === "4" ? 2.2 : q.ph === "3" ? 1.8 : 1.1 } : null; }, fx: { sound: (id, q, a, b) => sound(f, id, q, a, b), dust: (id, q) => dust(f, id, q) } });
  A.phase(+ph); TEMPER[4].think = [26, 58]; K.body(f, ph, "idle"); show(f); K.ready(f); f.song = undefined; return f;
}
export function fightHere(player, ph = 1) { const l = player.location, f = begin(player.dimension, { x: l.x, y: Math.floor(l.y), z: l.z + 12 }, { reach: 40, ph }); f.yaw = facing(f, l); return f; }
export const labStart = (dim, c, ph = 1) => begin(dim, c, { id: "t", ph });
export function initNyarlathotep() { K.listen(); system.runInterval(timed("nyar", () => { for (const f of [...K.fights.values()]) if (!f.second) try { step(f); } catch (e) { warnOnce("nyar-step", e); } }), 1); }
