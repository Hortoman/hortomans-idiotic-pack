// Not a test: can somebody who is slowed still get out of the grab that follows?   sh tests/run_tests.sh boss_combo.mjs
import { lab } from "./boss_lab.mjs"; import * as H from "./scripts/humbaba.js"; import { BODIES } from "./scripts/humbaba_data.js"; import { ARENA_Y } from "./scripts/babel_rooms.js";
const Y = ARENA_Y + 1, L = lab(H.kit, { y: Y, ring: 60, post: 0 });
for (const ph of ["1", "2"]) for (const react of [6, 12, 18]) {
  const row = []; for (const d of [3, 4, 5, 6, 7]) { let out = 0; for (let k = 0; k < 12; k++) {
    L.clear(); const p = L.mk("p", 0, d); L.players = [p]; const g = H.kit.start(L.dim, { x: 0, y: Y, z: 0 }, { reach: 60 }); g.ph = ph; g.e = L.dim.spawnEntity(BODIES[ph].id, { x: 0, y: Y, z: 0 }); H.kit.ready(g); g.mode = "act"; H.begin(g, "grab_now"); let caught = 0; const slow = 28, a = k / 12 * 6.2832;
    for (let t = 0; t < 40 && !caught; t++) { if (t > react) { const v = 0.28 * (t < slow ? 0.55 : 1); p.location.x += Math.cos(a) * v; p.location.z += Math.sin(a) * v; } L.go(g); if (g.caught || g.held) caught = 1; }
    out += 1 - caught; } row.push(`${d}m ${out}`); }
  console.log(`body ${ph}, reacts after ${react} ticks: ways out of 12 at`, row.join(", "));
}
process.exit(0);
