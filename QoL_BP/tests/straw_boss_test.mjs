// THE STRAW BOSS: the smallest boss boss_kit.js can carry. A stick with one arm, three moves, two bodies, nothing drawn: his "clips" are written here by hand.
// It proves that the kit needs nothing of Humbaba, and it is the shortest example to copy. The real ones come from drawings: .synaptic/knowledge/building/boss-pipeline.md
import { lab, ok, finish } from "./boss_lab.mjs";
import { bossKit } from "./scripts/boss_kit.js";
// ---- what the exporter would write. Joints: 0 hips, 1 head, 2 shoulder, 3 hand. x to one side, y up, front is -z, in blocks
const pack = (rows) => rows.filter((_, i) => i % 2 === 0).map((r) => r.flat().map((v) => String.fromCharCode(0x100 + Math.round((v + 20) * 25))).join("")).join("");
const hand = (deg, long, y) => { const a = deg * Math.PI / 180; return [Math.sin(a) * long, y, -Math.cos(a) * long]; };
const clip = (i, n, arm, more = {}) => ({ i, n, j: pack([...Array(n + 1).keys()].map((t) => [[0, 1.5, 0], [0, 3.4, 0], [0, 2.6, 0], arm(t)])), ...more });
const lerp = (t, a, b, x, y) => x + (y - x) * Math.max(0, Math.min(1, (t - a) / (b - a))), rest = () => hand(-60, 1.6, 1);
const acts = () => ({
  idle: clip(0, 20, rest, { loop: 1 }), walk: clip(1, 20, rest, { loop: 1, pace: 2.6 }), stagger: clip(2, 40, rest), pant: clip(3, 50, rest, { open: [4, 44] }),
  sweep: clip(4, 44, (t) => hand(t < 18 ? lerp(t, 0, 14, -60, -110) : lerp(t, 18, 26, -110, 80), t < 18 ? 2 : 4, 1.2), { hit: [[19, 26, "arm", 6]], links: [32] }),
  stab: clip(5, 50, (t) => hand(0, t < 20 ? 1.2 : lerp(t, 20, 24, 1.2, 4.6), 1.2), { hit: [[21, 26, "arm", 8]], road: [...Array(50).keys()].map((t) => +lerp(t, 16, 24, 0, 5).toFixed(2)) }),
  back: clip(6, 40, (t) => hand(t < 16 ? -60 : lerp(t, 16, 26, -60, -200), 3.6, 1.1), { hit: [[17, 26, "arm", 5]], behind: 1 }),
});
const bodies = { 1: { id: "qol:straw_1", health: 200, acts: acts() }, 2: { id: "qol:straw_2", health: 200, acts: acts() } };
const moves = { sweep: { at: [2, 4.4], w: 20, cd: 40, cost: 1, any: true }, stab: { at: [4, 10], w: 20, cd: 80, cost: 2, heavy: true, far: true, soft: 4 }, back: { at: [0, 4], w: 20, cd: 60, cost: 1, behind: true, round: { turn: 2, room: 3 } } };
const temper = (think) => ({ think, ring: 4.5, pace: 2.6 / 20, turn: 6, breath: 6, rest: [40, 50], on: 0.6, lead: 0.7, stand: 0.3, aim: 4 }), heard = {};
export const K = bossKit({
  family: "qol_straw", bodies, joints: 4, limb: { arm: [[2, 3, 0.4]] }, flesh: [[0, 1, 0.5, "trunk"], [1, 1, 0.5, "head"], [2, 3, 0.35, "armR"]], moves: { 1: moves, 2: moves }, temper: { 1: temper([20, 40]), 2: temper([6, 20]) }, harm: 1, reach: 16, rage: 0.4,
  on: { cue: (f, m, n) => { heard[n] = (heard[n] ?? 0) + 1; }, change: (f) => { if (f.ph === "1") { K.body(f, "2", "idle"); K.ready(f); } else { f.stage = "over"; K.drop(f); } }, lost: (f) => K.drop(f) },
});
const L = lab(K, { ring: 18, size: 0.9 }), begin = () => { const f = K.start(L.dim, { x: 0, y: 0, z: 0 }, { id: "s" }); K.body(f, "1", "idle"); K.ready(f); return f; };
for (const bot of ["greedy", "circler", "learner", "archer", "behind"]) { const r = L.whole(begin, bot); ok((r.mill ?? 0) < 12, `${bot}: legs never go while he stands (${r.mill ?? 0})`); console.log(L.line(bot, r)); ok(r.bodies.map((b) => b[0]).join() === "1,2" && !K.fights.size, `${bot}: two bodies, and an end`); ok(!r.far, `${bot}: he stays on his ground`); }
ok(["sweep", "stab", "back"].every((n) => heard[n]), "all three moves are used");
{ const T = L.fairness(); console.log("     hit when standing / ways out of 12:", T.map((q) => `${q.name} ${Math.round(q.still * 100)}%/${q.ways}`).join(", ")); ok(T.every((q) => q.still >= 0.5 && q.ways >= 2), "his blows hit, and can be escaped"); }
{ L.clear(); L.players = [L.mk("p", 0, 6)]; const f = begin(); L.players[0].hp = 0; for (let i = 0; i < 130; i++) L.go(f); ok(!K.fights.size && !L.dim.ents.length, "nobody left: he is gone"); }
finish();
