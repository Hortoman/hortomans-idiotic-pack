// Nyarlathotep in the lab. REACH=1: the table of reach (then the `at` of MOVES)       FAIR=1: who stands is hit, who runs has ways out       otherwise: whole fights with players who also kill worms, one line each
//   N=6 sh tests/run_tests.sh nyar_card.mjs        PH=4 begins with that body
import { lab } from "./boss_lab.mjs"; import * as H from "./scripts/nyarlathotep.js"; import { BODIES } from "./scripts/nyarlathotep_data.js";
const E = process.env, L = lab(H.kit, { ring: 23, size: 1.5 }), S = H.kit.S;
if (E.REACH) { for (const q of L.reach(18)) console.log(`${q.ph} ${q.name.padEnd(9)} hits ${String(q.from).padStart(2)} to ${String(q.to).padStart(2)}   table ${JSON.stringify(q.at)}   ${q.row.map((v) => Math.round(v * 9)).join("")}`); process.exit(0); }
if (E.FAIR) { for (const q of L.fairness()) console.log(`${q.ph} ${q.name.padEnd(9)} standing ${Math.round(q.still * 100)} %   ways out ${q.ways}${q.still < 0.5 || q.ways < 2 ? "   LOOK" : ""}`); process.exit(0); }
/** a player who also has worms to think of: hunt 0..1 how often he goes for one, eyes: does he step aside when one leaps */
const player = (base, hunt, eyes) => (f) => {
  const p = L.players[0], P = f.party; let w; if (P) for (const q of P.B.list) { if (!q.l) continue; const d = Math.hypot(q.l.x - p.location.x, q.l.z - p.location.z); if (["spring", "nip", "late"].includes(q.act) && q.at === p.id && q.t > 17 && q.t < 30 && Math.random() < eyes) { const r = q.yaw * Math.PI / 180; p.location.x += Math.cos(r) * 0.22 * q.side; p.location.z += Math.sin(r) * 0.22 * q.side; } if (d < 9 && (!w || d < w.d || q.m.home && q.m.fat)) w = { q, d }; }
  p.goes = p.goes > 0 ? p.goes - 1 : w && Math.random() < hunt * 0.06 ? 44 : 0; const t = P?.second?.stage === "fight" && P.second.e?.isValid && (f.dead || L.tick % 400 < 170) ? P.second : f;
  if (w && p.goes > 0 && f.mode !== "act") { const n = w.d || 1; p.location.x += (w.q.l.x - p.location.x) / n * Math.min(0.24, n); p.location.z += (w.q.l.z - p.location.z) / n * Math.min(0.24, n); if (w.d < 3 && L.tick % 12 === 0) w.q.e.applyDamage(8, {}); return; }
  if (t.e?.isValid) L.BOTS[base](t);
};
for (const k of ["greedy", "behind"]) { const o = L.BOTS[k]; L.BOTS[k] = (f) => o(f.dead && f.mate ? f.mate : f); }
Object.assign(L.BOTS, { good: player("learner", 1, 0.9), careless: player("backer", 0, 0.3), hunter: player("circler", 1, 0.6) });
L.BOTS.archer = (f0) => { const f = f0.dead && f0.mate ? f0.mate : f0, p = L.players[0], a = Math.atan2(p.location.z - f.loc.z, p.location.x - f.loc.x), k = L.tick % 30, x = f.loc.x + Math.cos(a + 0.03) * 13, z = f.loc.z + Math.sin(a + 0.03) * 13, n = Math.hypot(x - p.location.x, z - p.location.z) || 1, v = Math.min(n, k < 18 ? 0.07 : 0.26); p.location.x += (x - p.location.x) / n * v; p.location.z += (z - p.location.z) / n * v; if (k === 17) { f.shots = Math.min(6, f.shots + 1); S.on.hurt(f, "trunk", f.loc, true, 9, p); } };          // his health is counted by the script, so an arrow must be told to the script
const n = +(E.N ?? 3), used = {};
for (const bot of (E.BOTS ?? "good,careless,hunter,greedy,archer,behind").split(",")) for (let i = 0; i < n; i++) {
  const c = {}, ev = []; let g; const r = L.whole(() => { g = H.labStart(L.dim, { x: 0, y: 0, z: 0 }, E.PH ?? 1); const A = g.party.A; for (const k of ["send", "killed", "arrived"]) { const o = A[k]; A[k] = (...a) => { const v = o(...a); if (k !== "send" || v) c[k] = (c[k] ?? 0) + 1; return v; }; } return g; }, bot, { limit: 20 * 60 * 14, stop: (q) => { const s = q.party.second; if (s && s.ph === "6" && !q.sawGiant) { q.sawGiant = true; ev.push("giant"); } } });
  const w = Object.values(r.used).length; for (const [k, v] of Object.entries(r.used)) used[k] = (used[k] ?? 0) + v;
  console.log(bot.padEnd(9), (r.ticks / 20).toFixed(0).padStart(4), "s", g.party.won ? "won " : "    ", "hurt", (r.taken / (r.ticks / 1200)).toFixed(0).padStart(3), "a min, struck", (r.hits / (r.ticks / 1200)).toFixed(1).padStart(4), " open", (100 * r.open / (r.act + r.think)).toFixed(0), "% dry", (r.longest / 20).toFixed(0), "s  worms", c.send ?? 0, "killed", c.killed ?? 0, "home", c.arrived ?? 0, " bodies", r.bodies.map(([p, t]) => p + "@" + (t / 20).toFixed(0)).join(" "), ev.join(" "));
}
for (const [ph, m] of Object.entries(S.moves)) { const t = Object.keys(m).reduce((a, k) => a + (used[ph + k] ?? 0), 0); if (t) console.log(ph, Object.keys(m).map((k) => `${k} ${Math.round(100 * (used[ph + k] ?? 0) / t)}`).join(" · ")); }
const { warned } = await import("./boss_lab.mjs"); console.log(warned.length ? "WARNED " + [...new Set(warned)].slice(0, 8).join(" | ") : "no warnings"); process.exit(0);
