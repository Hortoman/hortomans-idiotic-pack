// The pale hydra against made-up players: every stage reached, every move used, the stakes, the bait, the end. REACH=1 only prints how far the blows reach. LOOK=/tmp/x.json writes one whole fight for the simulation (tools/hydra/record.py)
import { lab, ok, finish, seed } from "./boss_lab.mjs"; import { writeFileSync } from "fs";
import * as H from "./scripts/hydra.js"; import { BODIES } from "./scripts/hydra_data.js"; import { near } from "./scripts/boss_brain.js";
const K = H.kit, L = lab(K, { ring: 27, size: 2.2 }), D = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
if (process.env.REACH) { for (const r of L.reach(20)) if (r.ph !== "L") console.log(JSON.stringify(r)); for (const q of L.fairness()) if (q.ph !== "L") console.log(q.ph, q.name, "still", Math.round(q.still * 100) + "%", "ways", q.ways); process.exit(0); }
// ---- made-up players who know where to hit: the head that is lowest and nearest. careful: runs from every blow it sees. brave: from two in three. stubborn: walks straight back. late: sees it a third of a second later
const HEAD = [[7, "headR"], [8, "headR"], [6, "headR"], [12, "headL"], [13, "headL"], [11, "headL"]], go = (p, x, z, v) => { const s = p.slow > L.tick ? p.mire : 1, dx = x - p.location.x, dz = z - p.location.z, n = Math.hypot(dx, dz) || 1; p.location.x += dx / n * Math.min(v * s, n); p.location.z += dz / n * Math.min(v * s, n); };
const hunter = ({ sees = 1, late = 0, back = false } = {}) => (f, p) => {
  const m = K.S.moves[f.ph]?.[f.act], a = BODIES[f.ph].acts[f.act], S = m?.strikes?.length ? m.strikes : a.hit ?? [], one = m?.danger; if (p.saw !== a || f.t < (p.sawT ?? 0)) { p.saw = a; p.brave = Math.random() > sees; p.side = Math.random() < 0.5 ? 1 : -1; } p.sawT = f.t;
  const soon = f.mode === "act" && !p.brave && (S.some(([x, y]) => f.t > x - 12 + late && f.t <= y) || (one && f.t > one[0] - 14 + late && f.t < one[1])), at = Math.atan2(p.location.z - f.loc.z, p.location.x - f.loc.x), J = K.pose(f); if (!J) return;
  if (soon) { const d = Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z); return back ? go(p, p.location.x + Math.cos(at) * 5, p.location.z + Math.sin(at) * 5, 0.26) : go(p, f.loc.x + Math.cos(at + p.side * 0.8) * Math.max(6, d - 2), f.loc.z + Math.sin(at + p.side * 0.8) * Math.max(6, d - 2), 0.28); }
  if (TWINS.has(f.ph[0])) return go(p, f.loc.x + Math.cos(at + 0.5) * 12, f.loc.z + Math.sin(at + 0.5) * 12, 0.26);
  const h = p.getHeadLocation(), q = HEAD.filter(([, n]) => !K.S.gone?.[f.ph]?.has(n) && !(f.ph === "3" && f.pool?.[n.slice(-1)] <= 0)).map(([i]) => J[i]).sort((x, y) => (x[1] * 1.5 + Math.hypot(x[0] - h.x, x[2] - h.z)) - (y[1] * 1.5 + Math.hypot(y[0] - h.x, y[2] - h.z)))[0], d = [q[0] - h.x, q[1] - h.y, q[2] - h.z], n = Math.hypot(...d) || 1, flat = Math.hypot(d[0], d[2]) || 1;
  if (flat > 1.7) go(p, q[0] - d[0] / flat * 1.6, q[2] - d[2] / flat * 1.6, 0.27); if (n < K.S.hand + 0.7 && S_.ticks % 12 === 0) { p.look = d.map((v) => v / n); K.onSwing({ player: p, swingSource: "Attack" }); p.swung = (p.swung ?? 0) + 1; }
};
const TWINS = new Set(["R", "L"]); let S_ = { ticks: 0 };
export const PEOPLE = { careful: hunter(), brave: hunter({ sees: 0.66 }), stubborn: hunter({ back: true }), late: hunter({ late: 7 }) };
/** One fight, from a body on. Tries to climb like a person: walks to the plates, stands on the nearest one to a stake, swings. */
export function fight(ph, bot, { limit = 12000, climbs = true, see, until } = {}) {
  L.clear(); L.players = [L.mk("p", 0, 15)]; const p = L.players[0], S = { ticks: 0, used: {}, stages: [], hits: 0, falls: 0, crashes: 0, anger: 0, caught: 0 }; S_ = S; bot = PEOPLE[bot] ?? bot; H.labStart(L.dim, { x: 0, y: 0, z: 0 }, ph); let was, stage;
  const people = (f) => {
    if (f.stage === "lie" && climbs) { const s = f.stakes?.find((q) => q.hp > 0); if (!s) return; const a = f.yaw * Math.PI / 180, w = { x: f.loc.x - s.q[0] * Math.cos(a) + s.q[2] * Math.sin(a), y: s.q[1], z: f.loc.z - s.q[0] * Math.sin(a) - s.q[2] * Math.cos(a) }, d = D(w, p.location); if (d > 1.6) { p.location.x += (w.x - p.location.x) / d * 0.25; p.location.z += (w.z - p.location.z) / d * 0.25; } const e = (f.plates ?? []).filter((q) => q?.isValid && D(q.location, p.location) < 0.9).sort((x, y) => y.location.y - x.location.y)[0]; if (e) p.location.y = e.location.y + 0.5;
      if (d < 2.4 && S.ticks % 8 === 0) { const h = p.getHeadLocation(), v = [w.x - h.x, w.y + 0.4 - h.y, w.z - h.z], n = Math.hypot(...v); p.look = v.map((q) => q / n); H.pull(p); } return; }
    if (f.stage !== "fight") return; if (typeof bot === "function") return bot(f, p); (L.BOTS[bot])(f);
  };
  while (K.fights.size && S.ticks < limit) {
    const F = [...K.fights.values()], f = F[0], h = p.hits; L.go(f, () => { const t = F.length > 1 ? F.sort((a, b) => D(a.loc, p.location) - D(b.loc, p.location))[0] : f; people(t); }); for (const g of F.slice(1)) if ([...K.fights.values()].includes(g)) K.step(g); S.ticks++; if (p.hits > h) S.hits += p.hits - h;
    for (const g of K.fights.values()) { const k = g.ph + g.act; if (g.act !== g.was) { S.used[k] = (S.used[k] ?? 0) + 1; if (g.act === "crash") S.crashes++; if (g.act === "fall") S.falls++; if (["shake", "fed", "swallow"].includes(g.act)) S.caught++; g.was = g.act; } if (g.both) S.anger = Math.max(S.anger, g.both.anger); S.far = Math.max(S.far ?? 0, Math.hypot(g.loc.x, g.loc.z)); }
    const now = [...K.fights.values()].map((g) => g.ph).join("+"); if (now !== stage) { S.stages.push([now, S.ticks]); stage = now; } see?.([...K.fights.values()], p, S); if (until?.([...K.fights.values()], S)) break;
  }
  S.taken = p.taken; return S;
}
const line = (n, S) => console.log(`     ${n.padEnd(9)} ${(S.ticks / 20).toFixed(0)} s, hurt ${S.hits} times for ${S.taken.toFixed(0)}, caught ${S.caught}, falls ${S.falls}, crashes ${S.crashes}, ran ${S.far.toFixed(0)} from the middle, ${S.stages.map(([a, t]) => (a || "end") + "@" + (t / 20).toFixed(0)).join(" ")}`);
if (process.env.ONLY) { for (const w of process.env.ONLY.split(",")) { const [ph, b] = w.split(":"), S = fight(ph, b, { limit: 2400, until: (F) => F[0]?.ph !== ph }); console.log(w, S.hits, JSON.stringify(S.used)); } process.exit(0); }
if (process.env.LOOK) await import("./scripts/hydra.js");
if (!process.env.LOOK) {
  const used = {}; for (const n of [1, 2, 3]) for (const bot of ["careful", "brave", "stubborn", "late"]) { seed(n * 11); const S = fight("1", bot); line(bot, S); for (const k in S.used) used[k] = (used[k] ?? 0) + S.used[k]; ok(!K.fights.size, `${bot}: it comes to an end`); ok(["1", "2", "3", "4"].every((q) => S.stages.some(([a]) => a === q)) && S.stages.some(([a]) => a.includes("R") && a.includes("L")) && S.stages.some(([a]) => a.includes("5")), `${bot}: whole, four ways, two heads, open, twins, the end`); ok(S.far < H.HOME_R + 8, `${bot}: it stays on its ground`); }
  for (const bot of ["greedy", "behind"]) for (const ph of ["1", "2", "3", "4"]) { const S = fight(ph, bot, { limit: 2400, until: (F) => F[0]?.ph !== ph }); for (const k in S.used) used[k] = (used[k] ?? 0) + S.used[k]; ok(S.hits / S.ticks * 1200 > 2, `${bot} against body ${ph} is not safe (${(S.hits / S.ticks * 1200).toFixed(1)} blows a minute)`); }
  for (const ph of ["1", "2", "3", "4", "R"]) { const never = Object.keys(H.MOVES[ph]).filter((k) => !used[ph + k] && !(ph === "R" && used["L" + k])); ok(!never.length, `body ${ph}: every move is used${never.length ? ", never: " + never.join(", ") : ""}`); }
  { const S = fight("2", "careful", { climbs: false, limit: 5000, until: (F, q) => q.falls > 1 }); ok(S.falls > 1 && S.used["2rise"], "nobody climbs: it gets up and must be brought down again"); }
  { L.clear(); L.players = [L.mk("p", 0, 20)]; const f = H.labStart(L.dim, { x: 0, y: 0, z: 0 }, "1"); f.yaw = 0; for (let x = -3; x < 4; x++) for (let y = 0; y < 5; y++) L.dim.blocks.set(`${x},${y},13`, "minecraft:dripstone_block"); K.begin(f, "charge"); let hit = false; for (let i = 0; i < 90; i++) { L.players[0].location = { x: 0, y: 0, z: 20 }; L.go(f); hit ||= f.act === "crash"; } ok(hit, "it runs into dripstone and folds up"); ok(![...L.dim.blocks.entries()].some(([k, v]) => k.startsWith("0,1,13") && /drip/.test(v)), "the dripstone comes down"); }
  { L.clear(); L.players = [L.mk("p", 0, 6)]; const f = H.labStart(L.dim, { x: 0, y: 0, z: 0 }, "1"), h0 = f.e.hp; f.e.hp = h0; K.S.on.hurt(f, "trunk", { x: 0, y: 1, z: 0 }, true, 50, L.players[0]); ok(f.e.hp === h0, "its hide cannot be hurt"); }
  finish();
}
