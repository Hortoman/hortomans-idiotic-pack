// NYARLATHOTEP, boss of the Martian temple (T36). His orders: .synaptic/playgrounds/T36-nyarlathotep/fight.md. The kit: boss_kit.js · the blood account: nyar_blood.js · the worms: nyar_worms.js
// Bodies: 1 the mummy with the sceptre · 2 the worm wears the skull · 3 carried by ropes · 4 the mouth tower, 6 the towers that come after it. There is one skull: in a tower, or outside as 5 the worm, 2 and 3 in tendrils only (qol:dress 1), and then a tower again (skull-cycle.md). 7 is the skeleton the first tower leaves lying. Each of them is a fight of the kit of its own, and they share one account (f.party).
// NOT TESTED IN GAME, not in main.js yet.
import { system, world } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { bigTargets } from "./chainsword.js";
import { BODIES } from "./nyarlathotep_data.js";
import { bossKit, later, sound, dust, shake, facing, bolt, white, push, prey, fair, say, xyz, at, health, around } from "./boss_kit.js";
import { cry } from "./boss_voice.js";
import { angle } from "./boss_brain.js";
import { base, flowing, joined } from "./boss_flow.js";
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
  1: { rake: { at: N(1.6, 4.4), w: 26, cd: 40, cost: 1, any: true }, reap: { at: N(1.6, 4.6), w: 20, cd: 70, cost: 2 }, mace: { at: N(2.6, 6.2), w: 14, cd: 120, cost: 2, heavy: true }, late: { slow: true, at: N(3.4, 5.6), w: 15, cd: 180, cost: 2, heavy: true }, flail: { at: N(2.6, 6.2), w: 14, cd: 140, cost: 2, heavy: true, cover: 2 }, stab: { at: N(3, 7.4), w: 15, cd: 90, cost: 1, far: true },
    leap: { at: N(5, 10), w: 18, cd: 150, cost: 2, heavy: true, far: true, soft: 2, aim: 2.5 }, lash: { at: N(0, 4.4), w: 22, cd: 90, cost: 1, behind: true, all: true, cover: 1.6 }, embrace: { fit: { d: 2.2, by: 0.14 }, lock: 42, at: N(0, 3.4), w: 24, cd: 220, cost: 2, heavy: true, grab: true, close: true, strikes: [], danger: [20, 27] }, shed: { at: N(0, 30), w: 1, cd: 40, cost: 0, any: true, all: true, sheds: true }, crown: { at: N(5, 16), w: 7, cd: 700, cost: 3, heavy: true, fire: true, strikes: [], danger: [41, 61], until: 40, far: true } },
  2: { strike: { at: N(2.6, 6.4), w: 26, cd: 40, cost: 1, any: true }, held: { slow: true, at: N(2.6, 6.4), w: 14, cd: 90, cost: 1 }, maul: { at: N(2.6, 6.4), w: 18, cd: 90, cost: 2 }, scythe: { at: N(2.6, 6.4), w: 20, cd: 120, cost: 2, heavy: true, cover: 2.4 }, anvil: { at: N(2.6, 6.4), w: 19, cd: 130, cost: 2, heavy: true }, spew: { at: N(4.5, 12.5), w: 15, cd: 260, cost: 3, heavy: true, far: true, fire: true, cover: 1.6, strikes: [], danger: [29, 60], until: 26 }, haul: { at: N(5, 8.6), w: 26, cd: 110, cost: 2, heavy: true, far: true, soft: 4, aim: 1.5 },
    behind: { at: N(0, 5.4), w: 24, cd: 80, cost: 1, behind: true, all: true }, seize: { at: N(0, 3.4), w: 22, cd: 240, cost: 2, heavy: true, grab: true, close: true, strikes: [], danger: [16, 20] }, rend: { at: N(1.8, 3.8), w: 20, cd: 60, cost: 1, any: true, close: true }, spears: { at: N(2.6, 5.8), w: 16, cd: 200, cost: 3, heavy: true, until: 49 }, shed: { at: N(0, 30), w: 1, cd: 40, cost: 0, any: true, all: true, sheds: true } },
  3: { snap: { at: N(3.4, 6.6), w: 24, cd: 40, cost: 1, any: true }, later: { slow: true, at: N(3.4, 6.6), w: 20, cd: 110, cost: 1 }, puppet: { at: N(1.8, 4.6), w: 18, cd: 90, cost: 2, close: true }, pillars: { at: N(2.8, 6.6), w: 26, cd: 130, cost: 2, heavy: true }, sweep: { at: N(2.6, 7.4), w: 16, cd: 120, cost: 2, heavy: true, cover: 2.4 }, roots: { at: N(5, 18), w: 17, cd: 260, cost: 3, heavy: true, far: true, floor: true, strikes: [], danger: [36, 67] }, fall: { at: N(5, 10), w: 22, cd: 130, cost: 2, heavy: true, far: true, soft: 3, aim: 2, strikes: [], danger: [27, 31], until: 16 },
    ring: { at: N(3.4, 8.4), w: 9, cd: 900, cost: 3, heavy: true, fire: true, all: true, strikes: [], danger: [29, 73], cover: 1.4 }, offer: { at: N(1, 5.4), w: 18, cd: 260, cost: 2, heavy: true, grab: true, strikes: [], danger: [16, 20] }, kick: { at: N(2.5, 7.4), w: 18, cd: 70, cost: 1, behind: true, all: true }, shed: { at: N(0, 30), w: 1, cd: 40, cost: 0, any: true, all: true, sheds: true } },
};
const giant = { sweep: { at: N(4.4, 9.4), w: 20, cd: 100, cost: 2, heavy: true, cover: 2.4 }, crush: { at: N(5.4, 8.6), w: 34, cd: 110, cost: 2, heavy: true }, maw: { at: N(2.4, 7.4), w: 18, cd: 130, cost: 2, heavy: true, close: true }, scream: { at: N(3, 12.4), w: 4, cd: 800, cost: 3, heavy: true, far: true, fire: true, strikes: [], danger: [39, 75], until: 20 }, gather: { at: N(1.5, 9.8), w: 16, cd: 240, cost: 2, heavy: true, grab: true, strikes: [], danger: [20, 25] }, forest: { at: N(5, 20), w: 12, cd: 240, cost: 3, heavy: true, far: true, floor: true, all: true, strikes: [], danger: [40, 75] } };
MOVES[4] = { ...giant, rain: { at: N(0, 30), w: 1, cd: 40, cost: 0, any: true, all: true, sheds: true } }; MOVES[6] = { ...giant };
MOVES[5] = { snap: { at: N(2.4, 8), w: 26, cd: 36, cost: 1, any: true }, twice: { at: N(1.4, 4.6), w: 18, cd: 80, cost: 2 }, whirl: { at: N(0, 4), w: 20, cd: 90, cost: 1, any: true, all: true, behind: true }, spring: { at: N(5, 13.5), w: 24, cd: 90, cost: 2, heavy: true, far: true, soft: 3, aim: 3, lock: 10 }, bore: { at: N(6, 20), w: 18, cd: 200, cost: 3, heavy: true, far: true, floor: true, strikes: [], danger: [50, 51] }, spit: { at: N(5, 14), w: 18, cd: 170, cost: 2, far: true, fire: true, strikes: [], danger: [17, 45], until: 37 }, clutch: { at: N(1, 7), w: 18, cd: 240, cost: 2, heavy: true, grab: true, strikes: [], danger: [17, 22] } };
/** 1 is even, 2 early or late, 3 long and in waves, 4 one slow voice and one quick one (fight.md, 2). */
export const TEMPER = {
  1: { think: [12, 34], ring: 4.2, turn: 4, breath: 7, rest: [54, 76], on: 0.5, lead: 0.5, stand: 0.45, prowl: 0, heft: 0.012 }, 2: { think: [6, 28], ring: 4.8, turn: 6, breath: 7, rest: [52, 72], on: 0.6, lead: 0.65, stand: 0.35, prowl: 0, heft: 0.014 },
  3: { think: [10, 30], ring: 5.4, turn: 4.5, breath: 9, rest: [56, 76], on: 0.6, lead: 0.7, stand: 0.35, prowl: 0, heft: 0.014 }, 4: { think: [26, 58], ring: 6.4, turn: 3, breath: 8, rest: [60, 84], on: 0.5, lead: 0.7, stand: 0.5, prowl: 0, heft: 0.01 },
  5: { think: [10, 30], ring: 4.6, turn: 9, breath: 6, rest: [44, 60], on: 0.6, lead: 0.75, stand: 0.2, prowl: 0.4, heft: 0.05 }, 6: { think: [20, 46], ring: 6.4, turn: 3, breath: 7, rest: [60, 84], on: 0.5, lead: 0.65, stand: 0.5, prowl: 0, heft: 0.01 },
};
for (const n of "123456") { TEMPER[n].pace = (BODIES[n].acts.walk.pace ?? 1.6) / 20 * (n === "5" ? 0.62 : 1.25); TEMPER[n].aim ??= 4.5; }          // the legs follow the speed; he may hurry a little more than he was drawn
const SEEN = 1.25, SOFT = 1.35, TENDER = 1.14;                                                    // the head is worth more, and so is an opening. TENDER: all of it, so that one alone has the same odds as against the other two bosses
const flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), blood = (f) => f.party.A, skull = (f) => f.party.A.skull, grownUp = (f) => f.ph === "4" || f.ph === "6", open = (f) => { const a = K.act(f), o = a?.open; return f.act === "pant" || f.act === "stagger" || !!o && f.t >= o[0] && f.t <= o[1]; };
const all = (f, t) => { for (const p of around(f, 60)) say(p, t); };

/** CHAINS: what opens what, once it has hit. Every one ends in his arms. A worm that has just bitten counts as a link too: whoever lets them feed is open for him */
const big = { forest: { to: ["crush", "sweep"], slow: 36 }, scream: { to: ["crush", "gather"], slow: 30 }, sweep: { to: ["maw", "crush"], slow: 24 }, crush: { to: ["gather", "maw"], slow: 34 }, maw: { to: ["gather"], slow: 20 } };
export const SETS = {
  1: { crown: { to: ["leap"], slow: 40 }, leap: { to: ["embrace", "rake"], slow: 34 }, stab: { to: ["leap", "mace"], p: 0.6 }, flail: { to: ["embrace", "stab"], p: 0.6 }, mace: { to: ["embrace", "stab"], slow: 34 }, late: { to: ["embrace", "reap"], slow: 34 } },
  2: { spew: { to: ["haul"], slow: 40 }, haul: { to: ["seize", "rend"], slow: 34 }, scythe: { to: ["haul", "anvil"], slow: 20 }, anvil: { to: ["seize", "haul"], slow: 24 }, held: { to: ["maul", "seize"], p: 0.6 } },
  3: { roots: { to: ["fall", "sweep"], slow: 36 }, fall: { to: ["offer", "snap"], slow: 34 }, ring: { to: ["fall", "sweep"], slow: 24 }, sweep: { to: ["pillars", "offer"], slow: 20 }, pillars: { to: ["offer", "snap"], slow: 24 } },
  4: big, 6: big,
  5: { spit: { to: ["spring"], slow: 36 }, spring: { to: ["clutch", "whirl"], slow: 24 }, bore: { to: ["clutch", "twice"], slow: 24 }, whirl: { to: ["twice", "clutch"], p: 0.5 } },
};
export const NEXT = joined(MOVES, BODIES, SETS);          // one blow out of the other: boss_flow.js
const K = bossKit({
  family: "qol_nyarlathotep", bodies: BODIES, joints: JOINTS, limb: LIMB, flesh: FLESH, moves: MOVES, temper: TEMPER, harm: 2.5, heft: 0.35, learn: true, combo: { window: 50, step: 0.2, cap: 1.7 }, sets: SETS, heals: true, earn: { ticks: 40, near: 2.4, every: 120, soft: 1.8, brace: 0.55 }, counter: 1.4, crowd: 1.05, reach: 19, fury: 0.35, own: true, hand: 4.2, lap: 2.8, hind: 7, gap: 13, tread: 1.6, light: 0.5, beasts: 2,
  feet: { 1: [15, 17], 2: [15, 17], 3: [12, 15, 18, 21, 24, 27], 4: [13, 15, 17, 19, 21, 23], 6: [13, 15, 17, 19, 21, 23] },
  on: { own, favour, during, event, stage, cue, tick: think, hurt, ended: (f, p, m) => { if (m?.grab) { f.held = undefined; } return false; }, change: () => {}, lost: (f) => { if (f.foes) { f.alone = 0; return; } over(f); },          // against another boss (which is out of reach while it changes) he waits
   
    swing: (f, s, q, first) => { if (!first) return; if (f.ph === "4" || f.ph === "6") says(f, "heave"); else sound(f, "mob.phantom.swoop", q, 0.6, 1.8); }, step: (f, q) => { sound(f, "mob.slime.big", q, 0.5, 0.8); if (f.ph === "4" || f.ph === "6") shake(f, q, 0.12, 0.2, 12); }, tired: (f) => says(f, "listen"), 
    shot: (f, e) => { const l = e.location ?? f.loc, m = K.limbAt(f.dim, l); if (m && m.e === f.e) m.struck(5, e.source, l); else hurt(f, "trunk", l, true, 5, e.source); },          // his health is counted by the script: without this an arrow did nothing
    broken: (f, part, q) => { for (let i = 0; i < 5; i++) dust(f, "qol:gore", q ?? f.loc); sound(f, "mob.zombie.woodbreak", f.loc, 0.5, 3); }, slam: (f, q) => { sound(f, "mace.heavy_smash_ground", q, 0.6, 3); shake(f, q, 0.4); }, bit: (f, p) => dust(f, "qol:gore", { ...p.location, y: p.location.y + 1 }) },
});
const flow = flowing(K, NEXT, { most: { 1: 1, 2: 2, 3: 2, 4: 1, 5: 2, 6: 1 }, odds: { 1: 0.4, 2: 0.55, 3: 0.5, 4: 0.3, 5: 0.6, 6: 0.3 } });
export const kit = { ...K, step }, bossSong = K.songFor;

// ---- what he wants
/** Where a fat worm creeps home, he stands in between; what the other one is doing forbids the unfair half of his moves. Everything else is left to the lot. */
const lands = (ph, name) => { const m = MOVES[ph][name], h = BODIES[ph].acts[name].hit; return h?.length && !m.danger ? h : [m.danger ?? [999, 999]]; };
/** everybody of his who stands: the first body, the grown towers, the small skull worm */
const crew = (P) => [P.main, ...P.towers.values(), P.second].filter((q) => q && alive(q.e)), busy = (q) => q.stage === "fight" && q.mode === "act" ? MOVES[q.ph][q.move] : undefined;
/** his blow has fallen: what is left of the move hurts nobody, so another may begin */
const spent = (q) => !!q.move && q.act === q.move && q.t > Math.max(...lands(q.ph, q.move).map(([, b]) => b));
function favour(f, name, m, s, p) {
  if (m.heavy && !m.fire) for (const w of f.party.B.list) { const h = ACTS[w.act].hit; if (h && w.t < h[1] && lands(f.ph, name).some(([a, b]) => a < h[1] - w.t + 6 && b > h[0] - w.t - 6)) return 0; }          // and he begins none that would land with a bite already on its way
  const P = f.party, A = P.A, others = crew(P).filter((o) => o !== f); if (m.sheds) return f !== P.second && A.due > 0 && P.dueFor > 200 && P.near < 4 ? 400 : 0;          // worms come out of his blows (during). Only when he has not struck for a while does he stop for it
  if (name === "crown" && s.d < 9) return 0;          // the stare is for who keeps away. Near him he has hands
  let k = 1, hard = 0; for (const o of others) { const q = busy(o); if (!q) continue; if (m.heavy && q.heavy && !spent(o)) hard++; if (m.grab || q.grab) { if (m.grab && q.grab) return 0; k *= 0.3; } if (m.floor && q.floor || m.fire && q.fire) return 0; }
  const wide = others.length > 3 ? 1 : 0; if (hard > wide) return 0;                  // one ticket for heavy blows; two when four and more of them stand
  if (!hard && m.heavy && others.some((o) => P.main.clock - (o.lastHeavy ?? -99) < 24)) return 0;          // it changes hands no quicker than 1.2 s
  if (m.heavy && grownUp(f) && p && others.some((o) => grownUp(o) && o.stage === "fight" && !o.held && flat(o.loc, p.location) < 11 && (o.lastHeavy ?? 0) < (f.lastHeavy ?? 0) - 50)) k *= 0.12;          // whoever has waited longest is next, or the first tower would do all the work
  if (P.carrier && m.cover) k *= m.cover; if (f.ph === "2" && s.a > 40 && !m.behind && !m.all) k *= 0.5;          // on the side of the cold eye he hardly sees you
  if (m.grab && P.near > 1) k *= 0.4;                                                // where worms are about to leap he does not grab as well
  if (name === f.lastMove) k *= 0.45;                                               // he has more than one idea
  if (p && m.grab && p.typeId === "minecraft:player" && p.isSneaking) k *= 2.6;       // behind a shield you are not safe from arms
  if (grownUp(f) && others.some(grownUp) && p) { const d = flat(f.loc, p.location), near = others.filter(grownUp).every((o) => flat(o.loc, p.location) >= d); if (m.floor || m.fire) k *= near ? 0.3 : 4; }          // the nearest tower presses, those behind it send things out of the floor
  return k;
}
function think(f, p) {
  if (f.ph === "2" && p) TEMPER[2].turn = angle(f.yaw, facing(f, p.location)) > 12 ? 3 : 6.4;          // the blind side: he comes round to it slowly
  if (f.mode === "act") { if (f.move) f.lastMove = f.move; if (MOVES[f.ph]?.[f.move]?.heavy && !spent(f)) f.lastHeavy = f.party.main.clock; }
  flow(f, p);
}
const says = (f, kind, pitch = 1, over = false) => cry(f, kind, { who: "ny", pitch, over });
/** He has one great voice and it is worth something because it is rare: never twice in half a minute, by whomever. In between his flesh is heard. */
function voice(f, pitch) { const P = f.party, m = P.main; if (m.clock - (P.spoke ?? -9999) < 600) { says(f, "sniff"); return false; } P.spoke = m.clock; says(f, "call", 0.7 + pitch * 0.45, true); shake(f, f.loc, 0.4, 1); return true; }
function cue(f, m, name) {
  const q = f.loc; f.marks = []; f.burnt = undefined;
  if (m.grab) { says(f, "grab"); return; } if (m.sheds) return sound(f, "mob.slime.attack", q, 0.4, 4); if (m.fire) return sound(f, "mob.blaze.breathe", q, 0.5, 4); if (m.floor) return sound(f, "mob.warden.dig", q, 0.8, 4);
  const dry = f.ph < "3"; sound(f, m.heavy ? dry ? "mob.skeleton.hurt" : "mob.slime.attack" : dry ? "mob.phantom.flap" : "mob.slime.small", q, (m.heavy ? 0.45 : 0.75) + Math.random() * 0.1, m.heavy ? 3 : 1.6);          // what is drawn back is heard: dry joints, wet ropes. No roar
}
// ---- what the drawn moves say
function event(f, what, power) {
  const [k, bone] = what.split(":"), q = f.loc;
  if (k === "shed") { if (!f.party) return; const A = blood(f); if (A.due <= 0 && f.said.size > 2) return; A.due = Math.max(0, A.due - 1); const J = K.pose(f), c = +(/\d/.exec(bone)?.[0] ?? 0), i = f.ph < "3" ? 19 + 2 * c : f.ph === "3" ? 4 : 5 + 2 * c, h = J?.[Math.min(JOINTS - 1, i)], a = Math.random() * 6.28, r = f.ph === "4" ? 2.5 : 1; f.party.B.drop(undefined, h ? { x: h[0] + Math.cos(a) * r, y: Math.max(q.y + 0.6, Math.min(h[1], q.y + 4)), z: h[2] + Math.sin(a) * r } : { ...q }); return; }
  if (k === "skull") { if (holds(f) && f.party.A.ph === 4) f.party.A.spat(); return; }          // its clip has got that far
  if (k === "grab") { f.reachFor = f.t + power; return; }
  if (k === "feast" || k === "claw") { const v = f.held; if (v) { K.harm(f, v.p, k === "feast" ? 3 : 1.6, undefined); sound(f, "mob.ravager.bite", v.p.location, 0.7, 2); } return; }
  if (k === "throw") { const v = f.held; if (v) { K.freeHeld(f); const r = f.yaw * Math.PI / 180; try { v.p.applyKnockback({ x: -Math.sin(r + 0.5) * 1.4, z: Math.cos(r + 0.5) * 1.4 }, 0.5); } catch {} } return; }
  if (k === "scream" && f.stage !== "fight" && f.ph !== "4") { sound(f, "mob.slime.big", q, 0.4, 4); return; }          // being born is wet, not loud; only the tower announces itself
  if (k === "voice" || k === "scream") { const loud = voice(f, f.ph === "5" ? 1.2 : 0.6); if (loud && k === "voice" && f.stage === "fight") { push(f, 6.5, 1.1); for (const p of prey(f, 9)) try { p.addEffect("darkness", 60, { amplifier: 0, showParticles: false }); } catch {} } return; }
  if (k === "slam" || k === "body") return void K.slam(f, k === "slam" ? ahead(f, 3) : { ...q }, k === "slam" ? 2.4 : 3.6, k === "slam" ? 3 : 5);
  if (k === "heave") { const p = nearest(f); if (p) { const v = f.pace?.id === p.id ? f.pace : { x: 0, z: 0 }, k9 = (f.marks?.length ?? 0) % 2 ? 8 : 4, m = { x: p.location.x + v.x * k9, y: q.y, z: p.location.z + v.z * k9 }; (f.marks ??= []).push(m); sound(f, "dig.gravel", m, 0.5, 2); for (let i = 0; i < 12; i++) later(f, i, () => dust(f, "minecraft:basic_smoke_particle", { x: m.x + Math.random() * 1.6 - 0.8, y: m.y + 0.1, z: m.z + Math.random() * 1.6 - 0.8 })); } return; }          // the earth moves where you will be; what comes up comes 9 to 14 ticks later
  if (k === "ground") { const m = f.marks?.shift(); if (m) { hitAt(f, m, 1.35, 4, 0.7); sound(f, "mob.evocation_fangs.attack", m, 0.6, 2.5); for (let i = 0; i < 6; i++) dust(f, "qol:gore", { x: m.x, y: m.y + i * 0.4, z: m.z }); } return; }
  if (k === "under") { f.buried = true; for (let i = 0; i < 8; i++) dust(f, "minecraft:basic_smoke_particle", q); return; }
  if (k === "over") { f.buried = false; const m = f.marks?.shift(); if (m && Math.hypot(m.x - f.base.x, m.z - f.base.z) < f.reach + 2) try { f.e.teleport(m, { rotation: { x: 0, y: f.yaw } }); f.loc = { ...m }; } catch (e) { warnOnce("nyar-bore", e); } if (m) { hitAt(f, m, 1.5, 4.5, 0.9); shake(f, m, 0.4); for (let i = 0; i < 8; i++) dust(f, "qol:gore", { x: m.x, y: m.y + i * 0.4, z: m.z }); } return; }
  if (k === "spit") { const p = nearest(f), J = K.pose(f), h = J?.[1]; if (!p || !h) return; const T = 15, v = f.pace?.id === p.id ? f.pace : { x: 0, z: 0 }, lead = (f.shotN = ((f.shotN ?? 0) + 1) % 3) === 1 ? 0.75 : 0.2, to = [p.location.x + v.x * T * lead, p.location.y + 0.4, p.location.z + v.z * T * lead], g = 0.05; sound(f, "mob.ghast.fireball", xyz(h), 0.7, 2); K.toss(f, h, [(to[0] - h[0]) / T, (to[1] - h[1]) / T + g * (T + 1) / 2, (to[2] - h[2]) / T], { fall: g, size: 0.8, trail: (z) => dust(f, "minecraft:basic_flame_particle", xyz(z)), meets: (z) => { K.harm(f, z, 2.6, undefined); K.scored(f, z, "spit"); try { z.setOnFire?.(3, true); } catch {} }, lands: (z) => hitAt(f, xyz(z), 1.1, 2, 0.4) }); return; }
}
const nearest = (f) => { const L = prey(f, 44).filter(fair); return L.find((p) => p.id === f.target) ?? L.sort((a, b) => flat(a.location, f.loc) - flat(b.location, f.loc))[0]; }, ahead = (f, d) => { const r = f.yaw * Math.PI / 180; return { x: f.loc.x - Math.sin(r) * d, y: f.loc.y, z: f.loc.z + Math.cos(r) * d }; };
function hitAt(f, m, r, n, up) { for (const p of prey(f, 44)) if (fair(p) && flat(p.location, m) < r && Math.abs(p.location.y - m.y) < 2.4) K.harm(f, p, n, { x: p.location.x - m.x, z: p.location.z - m.z }, up); }
function during(f, p, m) {
  if (f.party?.A.due > 0 && m && !m.sheds && f.act === f.move && f !== f.party.second && f.stage === "fight") for (const h of K.act(f).hit ?? []) if (f.t === h[1] && (f.threw?.at !== f.clock)) { const b = LIMB[h[2]]?.at(-1), J = b && K.pose(f); if (!J) break; f.threw = { at: f.clock }; f.party.A.due--; const q = J[b[1]], n = Math.hypot(q[0] - f.loc.x, q[2] - f.loc.z) || 1, out = Math.min(1, 7 / n); f.party.B.drop(undefined, { x: f.loc.x + (q[0] - f.loc.x) * out, y: Math.max(f.loc.y + 0.5, Math.min(q[1], f.loc.y + 3)), z: f.loc.z + (q[2] - f.loc.z) * out }, false, f.G); sound(f, "mob.slime.squish", f.loc, 0.6, 2); break; }          // the end of the limb that has struck comes off and lives
  const a = K.act(f); if (!m || f.act !== f.move) return;
  if (m.grab && a.held && !f.held && f.reachFor !== undefined && f.t <= f.reachFor && f.t >= a.ev[0][0]) {          // whom the hands reach: anywhere between his chest and where they close
    const q = at(f, ...a.held[Math.min(f.t, a.held.length - 1)]), l = f.loc, dx = q.x - l.x, dz = q.z - l.z, n = Math.hypot(dx, dz) || 1;
    for (const v of prey(f, 40)) { if (!fair(v)) continue; const x = v.location.x - l.x, z = v.location.z - l.z, on = (x * dx + z * dz) / n, off = Math.abs(x * dz - z * dx) / n; if (on > 0.2 && on < n + 1.1 && off < 1.15 && Math.abs(v.location.y - l.y) < 2) { f.held = { p: v }; f.landed = true; K.harm(f, v, 1, undefined); sound(f, "mob.warden.attack_impact", v.location, 0.8, 2); break; } }
  }
  if (m.grab && !f.held && f.reachFor !== undefined && f.t > f.reachFor + 9 && !f.landed) { f.reachFor = undefined; K.rest(f, 18); f.wait += 6; return; }          // nobody in his arms: he does not eat the air, he stands there with them empty
  if (base(f.move) === "embrace" && f.held && [34, 44, 54].includes(f.t - (m.off ?? 0))) event(f, "feast");          // the mummy had arms and no use for them: he bit nobody he held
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
function show(f) { if (!alive(f.e)) return; const A = blood(f), h = f === f.party.second ? skull(f).hp / skull(f).max : f.G ? f.G.hp / f.G.max : A.hp / 100; try { f.e.getComponent("minecraft:health")?.setCurrentValue(Math.max(1, Math.min(1, h) * BODIES[f.ph].health)); } catch (e) { warnOnce("nyar-show", e); } }
function hurt(f, part, q, game, n = 1) {
  if (f.stage !== "fight" || f.buried) return; const k = (part === "head" && !(grownUp(f) && !holds(f)) ? SEEN : 1) * (open(f) && !K.bared(f) ? SOFT : 1) * K.worth(f) * TENDER; dust(f, "qol:gore", q); f.hurtN = (f.hurtN ?? 0) + n;
  const share = n * k / BODIES[f.ph].health; if (f === f.party.second) blood(f).hurt("skull", n * k / BODIES[5].health * 34); else if (f.G) blood(f).hurt(f.G, share * f.G.max); else blood(f).hurt("him", share * 100); show(f);
}
function told(f, what, w, much) {
  const P = f.party, m = P.main, s = P.second, T = P.towers, A_ = (q) => q.party.A.skull;
  if (what === "home") { const q = [...T.values(), m].sort((a, b) => flat(a.loc, w.at ?? m.loc) - flat(b.loc, w.at ?? m.loc))[0]; sound(q, "mob.warden.heartbeat", q.loc, 0.7, 5); for (let i = 0; i < 6; i++) dust(q, "minecraft:heart_particle", { x: q.loc.x, y: q.loc.y + 2 + Math.random() * 2, z: q.loc.z }); all(m, "§4It came home full."); show(q); }
  if (what === "dead" && w) { const q = w.from.him ? m : T.get(w.from); if (q && q.stage === "fight") { show(q); if (w.fat && q.mode === "think" && q.act !== "stagger") { says(q, "heave", 1.2); q.wait += 12; } } }          // a fat one dies: he flinches
  if (what === "out") { const q = w.from.him ? m : T.get(w.from); if (q) show(q); }
  const of = (T_) => T_?.him ? m : T.get(T_);
  if (what === "spat") thrown(of(much) ?? m);
  if (what === "meal" && s) { sound(s, "mob.ravager.bite", s.loc, 0.6, 3); all(m, "§4It feeds the skull."); }
  if (what === "step" && s) { const skin = A_(f).skin; if (skin && P.bones) { s.loc = { ...P.bones.location }; try { P.bones.remove(); } catch {} P.bones = undefined; } bolt(s, { ...s.loc }); becomes(s, String(much), 60); all(m, skin ? "§4It has found his bones." : much === 2 ? "§4It stands up. §7There is not one bone in it." : "§4It walks. §7One more, and it is a tower."); }
  if (what === "down" && s) { becomes(s, "5", 0, "pant"); sound(s, "mob.warden.hurt", s.loc, 0.7, 4); all(m, "§fIt has fallen out. §7Everything that is his is coming."); }
  if (what === "fallout") { const g = of(much), n = newSkull(g ?? m, { ...(g ?? m).loc, y: m.base.y }, "pant"); if (g && g !== m) { T.delete(much); g.G = undefined; g.stage = "over"; if (alive(g.e)) try { g.e.remove(); } catch {} g.e = undefined; g.gone = true; } bolt(n, { ...n.loc }); K.ready(n); all(m, "§7The skull lies there. §fNow."); }
  if (what === "taken" && s) { const g = of(much); leaves(s); if (g) { sound(g, "mob.slime.attack", g.loc, 0.4, 5); for (let i = 0; i < 12; i++) dust(g, "qol:gore", { x: g.loc.x + Math.random() * 3 - 1.5, y: g.loc.y + 1 + Math.random() * 3, z: g.loc.z + Math.random() * 3 - 1.5 }); } all(m, "§4It has taken the skull back in."); }
  if (what === "again") all(m, "§7Something grows in the seam.");
  if (what === "fold" && T.get(much)) scene(T.get(much), "fold", undefined, () => {}); if (what === "gone" && m.ph === "4") P.done = true;
  if (what === "grown" && s) { P.second = undefined; s.G = much; T.set(much, s); grown(s); all(m, `§4It has become a tower. §7${P.A.standing().length} of them stand.`); }
  if (what === "husk") { const g = T.get(much); T.delete(much); if (g) dies(g, "fold", 1); }
  if (what === "dead" && !w && s) { P.second = undefined; dies(s, "death"); } if (what === "felled") { const l = { ...m.loc }; try { P.bones = m.dim.spawnEntity(BODIES[7].id, { ...l, y: m.base.y }); P.bones.setRotation?.({ x: 0, y: m.yaw }); for (const t of m.tags ?? []) P.bones.addTag(t); } catch (e) { warnOnce("nyar-bones", e); } dies(m, "death"); }
  if (what === "rage" && m.stage === "fight" && P.A.hp > 0) { m.mode = "act"; m.move = undefined; m.landed = true; K.setAct(m, "rage"); TEMPER[4].think = [8, 24]; }
}
// ---- the changes. In stage "change" the kit only plays the clip
function scene(f, name, ticks, then) { f.stage = "change"; f.mode = "act"; f.move = undefined; K.freeHeld(f); f.q = []; if (BODIES[f.ph].acts[name]) K.setAct(f, name); later(f, ticks ?? BODIES[f.ph].acts[name].n, () => { try { then(); } catch (e) { warnOnce("nyar-scene", e); } }); }
function next(f, ph, last) {                                                       // what is spent folds up; the new one begins in its pile, behind one bolt
  const P = f.party; P.B.end(); scene(f, last, last === "given" ? undefined : 34, () => { bolt(f, { ...f.loc }); white(f, 0.6); K.body(f, ph, "birth"); f.stage = "change"; f.q = []; show(f); later(f, BODIES[ph].acts.birth.n, () => { P.A.phase(+ph); show(f); K.ready(f); }); });
}
function grown(s) { bolt(s, { ...s.loc }); K.body(s, "6", "birth"); s.stage = "change"; s.q = []; show(s); later(s, Math.min(60, BODIES[6].acts.birth.n), () => K.ready(s)); }
function dies(f, name, ticks) { f.dead = true; scene(f, name, ticks, () => { bolt(f, { ...f.loc }); if (alive(f.e)) try { f.e.remove(); } catch {} f.e = undefined; if (f.second) { f.stage = "over"; f.gone = true; } }); }
const RUN = 0.19, HELP = 0.1;          // blocks a tick: the desperate skull, and a tower that goes to help it (they hurry, and still are not fast)
/** Between two moves: what somebody of his does for a reason of its own. */
function own(f, p) {
  const P = f.party, A = P?.A; if (!A || A.ph !== 4) return false; const K_ = A.skull;
  if (f === P.second) {
    if (f.hang) { hanging(f); return true; }
    if (K_.down) { if (f.act !== "pant") K.setAct(f, "pant"); K.drive(f, 0, 0); return true; }
    if (P.bones && A.wild()) { const to = P.bones.location, d = flat(to, f.loc); if (d < 1.8) { A.skinned(); return true; } go(f, to, RUN, 10, "run"); if (f.clock % 20 === 0) sound(f, "mob.silverfish.say", f.loc, 0.5, 2); return true; }
    return false;
  }
  if (!grownUp(f) || !K_.down || !P.second || P.second.stage !== "fight" || flat(P.second.loc, f.loc) > 26) return false;
  if (flat(P.second.loc, f.loc) < 4.4) { A.taken(f.G ?? A.him); return true; } go(f, P.second.loc, HELP, 3.4, "walk"); return true;          // it takes him in
}
function go(f, to, v, most, clip) { const w = ((facing(f, to) - f.yaw + 540) % 360 + 360) % 360 - 180; f.yaw += Math.max(-most, Math.min(most, w)); if (f.act !== clip) K.setAct(f, clip); f.rate = 1; const pace = Math.min(20, Math.round(v * 20 / (BODIES[f.ph].acts[clip].pace ?? 2) * 10)); if (f.paced !== pace) { f.paced = pace; try { f.e.setProperty("qol:pace", pace); } catch {} } const a = f.yaw * Math.PI / 180, k = Math.abs(w) > 60 ? 0.3 : 1; f.vx = f.vz = undefined; K.drive(f, -Math.sin(a) * v * k, Math.cos(a) * v * k); }
/** The tower that has the skull in it. */
const holds = (f) => { const S = f.party.A.skull; return f.party.A.ph < 4 || S.state === "in" && S.in === (f.G ?? f.party.A.him); };
/** What each of them looks like now: a tower with the skull or without, a body with bones or of ropes only. */
function clothe(f) { const n = f.ph === "4" ? +holds(f) : f.ph === "6" ? +!holds(f) : f === f.party.second && f.ph < "4" ? +!f.party.A.skull.skin : 0; if (f.wears === n && f.worn === f.e) return; f.wears = n; f.worn = f.e; if (BODIES[f.ph] && "2346".includes(f.ph)) try { f.e.setProperty("qol:dress", n); } catch (e) { warnOnce("nyar-dress", e); } }
// ---- the throw. It flies curled up; whom it meets it bites, and hangs on
const FLY = 14, HANG = 46, BITES = [8, 22, 36];
function thrown(from) {
  const P = from.party, J = K.pose(from), m = J?.[1] ?? [from.loc.x, from.loc.y + 5, from.loc.z], r = from.yaw * Math.PI / 180, p = nearest(from), far = p ? Math.min(20, flat(p.location, from.loc)) : 7, a = p ? Math.atan2(p.location.z - from.loc.z, p.location.x - from.loc.x) : Math.atan2(Math.cos(r), -Math.sin(r));
  const v = p && from.pace?.id === p.id ? from.pace : { x: 0, z: 0 }, lead = 0.35 * FLY, to = { x: from.loc.x + Math.cos(a) * far + v.x * lead, y: p ? p.location.y : from.base.y, z: from.loc.z + Math.sin(a) * far + v.z * lead };
  const s = newSkull(from, { x: m[0], y: Math.max(from.loc.y + 1, m[1] - 1.5), z: m[2] }, "spring"); s.yaw = facing(s, to); s.fly = { a: { ...s.loc }, to, t: 0 }; sound(from, "mob.ravager.stun", from.loc, 0.6, 5); shake(from, from.loc, 0.35, 0.4); for (let i = 0; i < 14; i++) dust(from, "qol:gore", { x: m[0] + Math.random() * 2 - 1, y: m[1] + Math.random() * 2 - 1, z: m[2] + Math.random() * 2 - 1 });
}
function flying(s) {
  const F = s.fly, t = ++F.t / FLY, l = { x: F.a.x + (F.to.x - F.a.x) * t, y: F.a.y + (F.to.y - F.a.y) * t + 9 * t * (1 - t), z: F.a.z + (F.to.z - F.a.z) * t }; try { s.e.teleport(l, { rotation: { x: 0, y: s.yaw } }); s.e.clearVelocity?.(); } catch (e) { warnOnce("nyar-fly", e); } s.loc = { ...l }; if (F.t % 3 === 0) dust(s, "qol:gore", l);
  const hit = F.t >= FLY - 4 ? prey(s, 60).filter(fair).find((p) => flat(p.location, l) < 1.5 && Math.abs(p.location.y - l.y) < 2.6) : undefined; if (!hit && F.t < FLY) return;
  s.fly = undefined; K.ready(s); sound(s, "mob.slime.big", l, 0.5, 3); if (!hit) { s.wait = 30; return; }          // past you: it has to find its feet first
  s.hang = { p: hit, t: 0, bit: 0, hp: blood(s).skull.hp }; K.setAct(s, "eat"); all(s.party.main, "§4It has bitten into you. §7Get it off."); K.harm(s, hit, 1.5, undefined); sound(s, "mob.ravager.bite", l, 1.2, 3);
}
/** It sits on whom it has hit and feeds. Blows tear it off; three bites are a meal. */
function hanging(s) {
  const H = s.hang, p = H.p, off = () => { s.hang = undefined; try { s.e.teleport({ ...s.loc, y: p.location.y }); } catch {} K.rest(s, 14); };
  if (!alive(p) || !fair(p)) return off(); if (H.hp - blood(s).skull.hp > 5) { all(s.party.main, "§fOff."); return off(); }
  H.t++; const a = s.yaw * Math.PI / 180, l = { x: p.location.x + Math.sin(a) * 1.7, y: p.location.y, z: p.location.z - Math.cos(a) * 1.7 }; try { s.e.teleport(l, { rotation: { x: 0, y: s.yaw } }); s.e.clearVelocity?.(); if (H.t % 10 === 1) p.addEffect("slowness", 16, { amplifier: 2, showParticles: false }); } catch (e) { warnOnce("nyar-hang", e); } s.loc = { ...l }; if (H.t === BODIES[5].acts.eat.n) K.setAct(s, "eat");
  if (BITES.includes(H.t)) { H.bit++; K.harm(s, p, 1.6, undefined); sound(s, "mob.ravager.bite", p.location, 1.1 + 0.1 * H.bit, 2.5); dust(s, "qol:gore", { ...p.location, y: p.location.y + 1.4 }); }
  if (H.t >= HANG) { off(); s.party.A.bitten(); }
}
function newSkull(from, l, act) {
  const P = from.party, m = P.main, id = `${m.id}_skull${P.born = (P.born ?? 0) + 1}`; if (P.second) leaves(P.second);
  const s = K.start(m.dim, m.base, { id, reach: m.reach, posts: [...P.posts], box: m.box, foes: m.foes, tags: m.tags, yaw: from.yaw }); s.id = id; s.party = P; s.second = true; P.second = s; s.loc = l; K.body(s, "5", act, l); s.stage = "change"; show(s); return s;
}
/** a body that is gone in this moment, without a scene */
function leaves(s) { const P = s.party; if (P.second === s) P.second = undefined; s.hang = s.fly = undefined; K.freeHeld(s); s.q = []; if (alive(s.e)) try { s.e.remove(); } catch {} s.e = undefined; s.stage = "over"; s.gone = true; }
/** the skull steps into another body where it stands */
function becomes(s, ph, ticks, act = "birth") { s.hang = s.fly = undefined; K.freeHeld(s); s.q = []; for (let i = 0; i < 16; i++) dust(s, "qol:gore", { x: s.loc.x + Math.random() * 3 - 1.5, y: s.loc.y + Math.random() * 3, z: s.loc.z + Math.random() * 3 - 1.5 }); const l = { ...s.loc, y: s.party.main.base.y > s.loc.y + 3 ? s.loc.y : s.loc.y }; K.body(s, ph, act, l); s.stage = "change"; clothe(s); show(s); if (ticks) later(s, Math.min(ticks, BODIES[ph].acts[act].n), () => K.ready(s)); else K.ready(s); }
const alive = (e) => { try { return !!e && e.isValid; } catch { return false; } };
function stage(f) { return f.dead && !alive(f.e); }
function over(f) { const P = f.party; P.B.clear(); for (const q of [...K.fights.values()]) if (q.party === P && q !== P.main) { q.stage = "over"; K.drop(q); } P.towers.clear(); P.second = undefined; if (P.bones) try { P.bones.remove(); } catch {} P.bones = undefined; K.drop(P.main); }

/** One tick of the whole party. In the game and in the lab the same. */
function step(f) {
  if (f.second) return; const P = f.party, A = P.A; K.step(f); for (const q of [...K.fights.values()]) if (q.second && q.party === P) { if (q.gone) K.drop(q); else K.step(q); }
  if (!K.fights.has(f.id)) return; const C = crew(P), s = P.second, said = f.stage === "fight" || f.dead || C.some((q) => q !== f && (q.stage === "fight" || q.stage === "change")); f.mate = C.find((q) => q !== f && q.stage === "fight");
  if (P.done) { if (!P.last) { P.last = f.clock; P.B.end(); } if (f.clock - P.last > 90) { P.won = true; over(f); } return tail(P); }
  if (f.ph < "4") { if (f.stage === "fight" && A.hp <= 0) { A.over = false; return next(f, String(+f.ph + 1), f.ph === "1" ? "given" : "stagger"); } }
  if (said && !P.second?.fly && !P.second?.hang) A.tick(0.05); for (const q of C) clothe(q); if (P.second?.fly) flying(P.second);
  if (A.ph === 4 && A.skull.state === "in") { const q = C.find((x) => grownUp(x) && holds(x)); if (q && q.stage === "fight" && q.act !== "spit" && !q.held && (q.mode !== "act" || q.act === "pant")) { q.mode = "act"; q.move = undefined; q.landed = true; K.setAct(q, "spit"); all(f, "§4It swallows."); } }          // at once, his word: feeding and spitting take 2.5 s
  if (C.length > 1) for (const q of C) {                                           // two towers are never in one place, and each keeps to its own piece of the ground
    if (!grownUp(q)) continue; let x = 0, z = 0; for (const o of C) { if (o === q || !grownUp(o)) continue; const d = flat(q.loc, o.loc) || 0.1; if (d < 8.5) { x += (q.loc.x - o.loc.x) / d * (8.5 - d); z += (q.loc.z - o.loc.z) / d * (8.5 - d); } } const n = Math.hypot(x, z), v = Math.min(0.09, n * 0.03); q.shove = n > 0.1 && q.stage === "fight" ? { x: x / n * v, z: z / n * v } : undefined;
  } else if (f.shove) f.shove = undefined;
  P.carrier = [...P.B.list].some((w) => w.m.home && w.m.fat > 0); P.near = [...P.B.list].filter((w) => !w.m.home).length;
  if (f.clock % 60 === 0) for (const q of C) if (q.stage === "fight") show(q);
  if (A.due > 0) { if ((P.dueFor = (P.dueFor ?? 0) + 1) > 300) { A.due--; const T = C.filter(grownUp), q = T[Math.floor(Math.random() * T.length)] ?? f, a = Math.random() * 6.28; if (alive(q.e)) P.B.drop(undefined, { x: q.loc.x + Math.cos(a) * 2, y: q.loc.y + 0.6, z: q.loc.z + Math.sin(a) * 2 }, false, q.G); } } else P.dueFor = 0;          // he had no time to shed them: they find their own way out
  tail(P);
}
const tail = (P) => P.B.tick();
/** opts: id, reach, posts, box, foes, tags; ph: with which body he begins. */
export function begin(dim, base, opts = {}) {
  const f = K.start(dim, base, { ...opts, id: opts.id ?? "nyar" + dim.id }), P = f.party = { main: f, towers: new Map(), posts: opts.posts ?? [] }, ph = String(opts.ph ?? 1), A = P.A = account({ auto: false, on: (what, w, much) => { try { told(f, what, w, much); } catch (e) { warnOnce("nyar-told", e); } } }); P.stink = undefined;
  const soon = () => crew(P).some((q) => q.stage === "fight" && q.mode === "act" && MOVES[q.ph][q.move]?.heavy && lands(q.ph, q.move).some(([a, b]) => a - q.t < 38 && b - q.t > 12));          // a leap bites 20 to 30 ticks after it begins: never in the same moment as a heavy blow
  P.B = brood({ A, dim, prey: () => prey(f, 44).filter(fair), calm: () => !soon() && !crew(P).some((q) => q.held), strike: (p, n) => K.harm(f, p, n, undefined), smell: (p) => { P.stink = { id: p.id, until: f.clock + 160 }; }, smells: () => P.stink && P.stink.until > f.clock ? P.stink.id : undefined,
    home: (w) => { const to = A.goal(w), q = to === "skull" ? P.second : to === "him" ? f : P.towers.get(to); return q && alive(q.e) ? { x: q.loc.x, y: q.loc.y, z: q.loc.z, r: grownUp(q) ? 2.2 : q.ph === "3" ? 1.8 : 1.1 } : null; }, fx: { sound: (id, q, a, b) => sound(f, id, q, a, b), dust: (id, q) => dust(f, id, q) } });
  A.phase(+ph); TEMPER[4].think = [16, 38]; K.body(f, ph, "idle"); show(f); K.ready(f); f.song = undefined; return f;
}
const HERE = "nyar_here";
/** Cheats only, until his temple on Mars has the things his summoning needs: any body on, right here, 12 blocks ahead. */
export function fightHere(player, ph = 1) {
  stopHere(player); const l = player.location, v = player.getViewDirection(), n = Math.hypot(v.x, v.z) || 1, dim = player.dimension, at_ = { x: Math.floor(l.x + v.x / n * 12) + 0.5, y: Math.floor(l.y), z: Math.floor(l.z + v.z / n * 12) + 0.5 };
  try { let k = 0; while (k++ < 6 && !dim.getBlock(at_)?.isAir) at_.y++; k = 0; while (k++ < 8 && dim.getBlock({ ...at_, y: at_.y - 1 })?.isAir) at_.y--; } catch {}
  const f = begin(dim, at_, { id: HERE + dim.id, reach: 40, ph }); f.yaw = facing(f, l); say(player, "§4§oSomething has been waiting for a head."); return f;
}
const OURS = /^qol:nyar(lathotep_|_worm$)/, his = (e) => [...K.fights.values()].some((f) => f.e?.id === e.id || f.more.some((m) => m.e?.id === e.id) || f.party?.bones?.id === e.id || !f.second && [...f.party.B.list].some((w) => w.e.id === e.id));
/** takes him away, and whatever a closed world left lying about. Returns how many went */
export function stopHere(player) { let n = 0; const dim = player.dimension; for (const f of [...K.fights.values()]) if (!f.second && f.dim.id === dim.id && f.id?.startsWith(HERE)) { over(f); n++; } try { for (const e of dim.getEntities({ location: player.location, maxDistance: 90 })) if (OURS.test(e.typeId) && !his(e)) { e.remove(); n++; } } catch (e) { warnOnce("nyar-stop", e); } return n; }
export const labStart = (dim, c, ph = 1) => begin(dim, c, { id: "t", ph });
export function initNyarlathotep() {
  bigTargets.push(K.limbAt); K.listen();
  try { world.afterEvents.entityLoad.subscribe(({ entity }) => { try { if (OURS.test(entity?.typeId ?? "")) system.runTimeout(() => { try { if (alive(entity) && !his(entity)) entity.remove(); } catch {} }, 3); } catch {} }); } catch (x) { warnOnce("nyar-load", x); }          // a body that the land gives back without its fight is an empty shell
  system.runInterval(timed("nyarlathotep", () => { for (const f of [...K.fights.values()]) if (!f.second) try { step(f); } catch (e) { warnOnce("nyar-step", e); } }), 1);
}
