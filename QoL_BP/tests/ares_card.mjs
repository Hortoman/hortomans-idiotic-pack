// Ares in the lab. REACH=1: the table of reach (then the `at` of MOVES)     FAIR=1: who stands is hit, who runs has ways out     otherwise whole fights, one line each: N=3 BOTS=learner,archer PH=2
import { lab, warned } from "./boss_lab.mjs"; import * as H from "./scripts/ares.js";
const E = process.env, L = lab(H.kit, { ring: 30, size: 2.4 }), S = H.kit.S;
if (E.REACH) { for (const q of L.reach(26)) console.log(`${q.ph} ${q.name.padEnd(9)} hits ${String(q.from).padStart(2)} to ${String(q.to).padStart(2)}   table ${JSON.stringify(q.at)}   ${q.row.map((v) => Math.round(v * 9)).join("")}`); process.exit(0); }
if (E.FAIR) { for (const q of L.fairness()) console.log(`${q.ph} ${q.name.padEnd(9)} standing ${Math.round(q.still * 100)} %   ways out ${q.ways}${q.still < 0.5 || q.ways < 2 ? "   LOOK" : ""}`); process.exit(0); }
const used = {}; for (const bot of (E.BOTS ?? "greedy,circler,learner,backer,archer,behind").split(",")) for (let i = 0; i < +(E.N ?? 1); i++) { const r = L.whole(() => H.labStart(L.dim, { x: 0, y: 0, z: 0 }, E.PH ?? 1), bot); for (const [k, v] of Object.entries(r.used)) used[k] = (used[k] ?? 0) + v; console.log(L.line(bot, r), r.bodies.map((b) => b[0]).join("")); }
for (const [ph, m] of Object.entries(S.moves)) { const t = Object.keys(m).reduce((a, k) => a + (used[ph + k] ?? 0), 0); if (t) console.log(ph, Object.keys(m).map((k) => `${k} ${Math.round(100 * (used[ph + k] ?? 0) / t)}`).join(" · ")); }
console.log(warned.length ? "WARNED " + [...new Set(warned)].slice(0, 8).join(" | ") : "no warnings"); process.exit(0);
