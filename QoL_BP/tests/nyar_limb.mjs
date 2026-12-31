// Where does a limb go while it may hit? height of its lowest point and how far in front, tick by tick, blocks.    ONLY=1rake,1stab sh tests/run_tests.sh nyar_limb.mjs
import { lab } from "./boss_lab.mjs"; import * as H from "./scripts/nyarlathotep.js"; import { BODIES } from "./scripts/nyarlathotep_data.js";
const L = lab(H.kit, {}), only = (process.env.ONLY ?? "").split(",");
for (const [ph, b] of Object.entries(BODIES)) for (const [n, a] of Object.entries(b.acts)) { if (!a.hit || !only.includes(ph + n)) continue; const f = { ph, act: n, t: 0, loc: { x: 0, y: 0, z: 0 }, yaw: 0 };
  for (const [t0, t1, limb] of a.hit) { const out = []; for (let t = t0 - 5; t <= t1 + 6; t++) { f.t = Math.max(0, t); f.memo = undefined; const J = H.kit.pose(f, f.t); out.push(`${t === t0 ? "[" : ""}${H.LIMB[limb].map(([i, j]) => { const q = J[i][1] < J[j][1] ? J[i] : J[j]; return `${q[1].toFixed(1)}@${(q[2] + (a.road ? 0 : 0)).toFixed(1)},${(-q[0]).toFixed(1)}`; }).join("/")}${t === t1 ? "]" : ""}`); } console.log(ph + n, limb, out.join("  ")); } }
process.exit(0);
