// 2.11.0: flat Mars maths + terrain + the complex (pure). Run (from QoL_BP): sh tests/run_tests.sh marsgeo_test.mjs
const G = await import("./scripts/marsgeo.js"); const C = await import("./scripts/mars_complex.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
// the wrap: one map width apart is the same ground
let worst = 0;
for (let mz = 40; mz < G.HZ; mz += 397) for (let mx = -G.MARGIN; mx < G.MARGIN; mx += 61) worst = Math.max(worst, Math.abs(G.heightIn(mx + 0.5, mz + 0.5) - G.heightIn(mx + G.W + 0.5, mz + 0.5)));
ok(worst === 0, "both sides of the wrap are identical");
ok(G.wrapX(G.X0 + 100) === undefined && G.wrapX(G.X0 - G.SEAM_PAST - 1) === G.X0 - G.SEAM_PAST - 1 + G.W && G.wrapX(G.X0 + G.W + G.SEAM_PAST + 1) === G.X0 + G.SEAM_PAST + 1, "wrap moves by exactly one width");
const h = (lat, lon) => { const p = G.place(lat, lon); return G.heightIn(p.mx, p.mz); };
let lo = 1e9, hi = 0; for (let mx = 0.5; mx < G.W; mx += 9) for (let mz = 2.5; mz < G.HZ - 2; mz += 9) { const v = G.heightIn(mx, mz); lo = Math.min(lo, v); hi = Math.max(hi, v); }
ok(lo <= 16 && lo >= G.MIN_TOP, "the lowest ground is close to the bottom (y " + lo + ")");
ok(hi < G.MAX_Y - 40, "the highest fits (y " + hi + ")");
const summit = Math.max(...[-1, -0.5, 0, 0.5, 1].map((d) => h(18.6 + d, 226.2))), plain = h(8, 226.2);
ok(summit - plain > 160, "Olympus Mons towers " + (summit - plain) + " blocks over the plain");
const rim = h(-8.5, 291.25), floor = Math.min(...[0.5, 1, 1.5, 2, 2.5, 3].map((d) => h(-8.5 - d, 291.25)));
ok(rim - floor > 90, "Valles Marineris: " + (rim - floor) + " blocks deep just south of the landing");
ok(floor < C.LEDGE - 15, "the complex's ledge (y " + C.LEDGE + ") is well above the canyon floor (y " + floor + ")");
const ice = G.place(88, 10); ok(G.ground(ice.mx, ice.mz, 0).surf === "snow", "ice at the pole");
// chunks as boxes: ground only
function voxels(boxes) { const m = new Map(); for (const [x1, y1, z1, x2, y2, z2, id] of boxes) { if ((x2 - x1 + 1) * (y2 - y1 + 1) * (z2 - z1 + 1) > 32768) throw new Error("box too big"); for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) for (let z = z1; z <= z2; z++) m.set(x + "," + y + "," + z, id); } return m; }
let bad = 0, maxBoxes = 0, maxMs = 0;
for (const at of [G.LANDING, G.place(-10.5, 287), G.place(18.65, 226.2), G.place(-42, 70), { x: G.X0 + 1, z: G.Z0 + 1 }]) {
  const cx = Math.floor(at.x / 16), cz = Math.floor(at.z / 16), t0 = Date.now(), c = G.chunkBoxes(cx, cz); maxMs = Math.max(maxMs, Date.now() - t0); maxBoxes = Math.max(maxBoxes, c.boxes.length);
  const m = voxels(c.boxes);
  for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) {
    const X = cx * 16 + i, Z = cz * 16 + j, mz = Z + 0.5 - G.Z0, t = G.heightIn(X + 0.5 - G.X0, Math.max(0.5, mz)) + (mz < 2 ? G.ICE_WALL : 0);
    const above = m.get(X + "," + (t + 1) + "," + Z); if (!m.has(X + "," + t + "," + Z) || (above && !/crimson|wart|weeping|shroomlight/.test(above))) bad++;
    for (let y = 0; y < 5; y++) if (!m.has(X + "," + y + "," + Z) || m.get(X + "," + y + "," + Z) === "air") bad++; if (m.get(X + ",0," + Z) !== "bedrock") bad++;
  }
}
ok(!bad, "chunks: right tops, no holes under them, bedrock at y 0 (" + bad + " wrong)");
{ // red weed and forests
  let found = 0, stems = 0, floating = 0, near = 0, most = 0;
  for (let mz = 8; mz < G.HZ; mz += 16) for (let mx = 8; mx < G.W; mx += 16) {
    if (G.redZone(mx, mz) !== 2) continue;
    if (Math.hypot(mx - G.LANDING.mx, mz - G.LANDING.mz) < G.FAR) near++;
    if (found++ % 97) continue;
    const c = G.chunkBoxes((G.X0 + mx - 8) / 16, (G.Z0 + mz - 8) / 16), m = voxels(c.boxes); most = Math.max(most, c.boxes.length);
    for (const [k, id] of m) {
      const [x, y, z] = k.split(",").map(Number), under = m.get(x + "," + (y - 1) + "," + z);
      if (id === "crimson_stem") stems++;
      if (id === "crimson_roots" || id === "crimson_fungus") if (under !== "crimson_nylium") floating++;
    }
  }
  ok(found > 0 && !near && stems > 0, "red forests exist, none near the landing (" + found + " chunks, " + stems + " stem blocks)");
  ok(!floating, "red plants stand on nylium (" + floating + " do not)");
  ok(most < 1500, "forest chunks: most " + most + " commands");
}
ok(G.chunkBoxes(0, 0) === undefined, "nothing outside the map");
// ores: rarer at the surface than deep down, redstone only low
ok(G.richness("qol:red_terracotta_iron_ore", 99, 100) < G.richness("qol:red_terracotta_iron_ore", 55, 100), "iron is rarer at the surface");
ok(G.richness("qol:brown_terracotta_redstone_ore", 70, 100) === 0 && G.richness("qol:brown_terracotta_redstone_ore", 10, 100) === 1, "redstone only low down");
// one sediment column: rock and canyon agree everywhere
ok([...Array(100).keys()].every((y) => G.strata("rock", 900, y, 900) === G.strata("canyon", 900, y, 900)), "one sediment sequence");
// caves: present, never in the bedrock, the same across the wrap, no loose block over a hole, commands within budget
let cave = 0, loose = 0, most = 0, ms = 0, n = 0;
for (let a = 0; a < 20; a++) for (let b = 0; b < 15; b++) {
  const p = G.place(-60 + b * 8, a * 18), cx = Math.floor(p.x / 16), cz = Math.floor(p.z / 16), t0 = Date.now(), c = G.chunkBoxes(cx, cz); ms += Date.now() - t0; n++;
  most = Math.max(most, c.boxes.length);
  const holes = c.boxes.filter((x) => x[6] === "air"); if (holes.some((x) => x[1] < 5)) loose++;
  if (holes.length) { cave++; const m = voxels(c.boxes); for (const [k, id] of m) if (id === "red_sand" || id === "gravel") { const [x, y, z] = k.split(",").map(Number); if (m.get(x + "," + (y - 1) + "," + z) === "air") loose++; } }
}
ok(cave > n * 0.3 && cave < n, "caves in " + cave + " of " + n + " chunks");
ok(!loose, "no cave in the bedrock and no sand or gravel over a hole (" + loose + ")");
ok(most < 1500, "worst of " + n + " chunks: " + most + " commands, mean " + Math.round(ms / n) + " ms");
const rel = (x) => G.chunkBoxes(Math.floor(x / 16), Math.floor((G.Z0 + 1600) / 16)).boxes.map((b) => [b[0] % 16, b[1], b[2], b[3] % 16, b[4], b[5], b[6]].join()).join(";");
ok([0, 16, 32, 48, 64, 80].every((d) => rel(G.X0 + d) === rel(G.X0 + d + G.W)), "caves match across the wrap");
// magma tubes: there is one near the landing, with water that cannot run out
const T = await import("./scripts/mars_tubes.js");
const heightAt = (mx, mz) => G.heightIn((mx + G.W) % G.W, Math.max(0.5, mz));
let found, bestD = 1e9;
for (let cx = 10; cx < 24; cx++) for (let cz = 4; cz < 14; cz++) { const t = T.tubeOf(cx, cz, 32, heightAt); if (!t) continue; const [px, pz] = t.pts[Math.floor(t.pts.length / 2)], x = cx * 256 + px, z = cz * 256 + pz, d = Math.hypot(x - G.LANDING.mx, z - G.LANDING.mz); if (d > 250 && d < bestD) { bestD = d; found = { x: Math.floor(G.X0 + x), y: t.floor + 1, z: Math.floor(G.Z0 + z), pts: t.pts.map(([a, b]) => [G.X0 + cx * 256 + a, G.Z0 + cz * 256 + b]) }; } }
const world = new Map(), done = new Set(); let tubeMost = 0;
for (const [x, z] of found.pts) for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) { const cx = Math.floor(x / 16) + dx, cz = Math.floor(z / 16) + dz; if (done.has(cx + "," + cz)) continue; done.add(cx + "," + cz); const c = G.chunkBoxes(cx, cz); tubeMost = Math.max(tubeMost, c.boxes.length); for (const [k, v] of voxels(c.boxes)) world.set(k, v); }
let water = 0, leaks = 0, moss = 0;
for (const [k, id] of world) { if (id === "moss_block") moss++; if (id !== "water") continue; water++; const [x, y, z] = k.split(",").map(Number); for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, -1, 0]]) { const n = world.get((x + a) + "," + (y + b) + "," + (z + c)); if (!n || n === "air" || n === "moss_carpet") leaks++; } }
ok(water > 100 && moss > 100 && !leaks, "tube has water and moss and does not leak (" + water + " water, " + leaks + " leaks)");
ok(tubeMost < 1500, "tube chunks: most " + tubeMost + " commands");
console.log("      nearest tube to the landing: x", found.x, "y", found.y, "z", found.z, "distance", Math.round(bestD));
// the complex: walk from the abduction cell
const pad = { x: Math.floor(G.LANDING.x), z: Math.floor(G.LANDING.z) }, groundAt = (dx, dz) => G.heightIn(pad.x + dx + 0.5 - G.X0, pad.z + dz + 0.5 - G.Z0);
const cells = new Map();
for (let cx = (pad.x - 56) >> 4; cx <= (pad.x + 56) >> 4; cx++) for (let cz = (pad.z - 24) >> 4; cz <= (pad.z + 168) >> 4; cz++) {
  const x0 = cx * 16, z0 = cz * 16, c = G.chunkBoxes(cx, cz, (a, b) => C.boxesFor(a, b, pad, groundAt), C.deepFor(x0, z0, pad)); maxBoxes = Math.max(maxBoxes, c.boxes.length);
  for (const [x1, y1, z1, x2, y2, z2, id] of c.boxes) for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) for (let z = z1; z <= z2; z++) { const k = (x - pad.x) + "," + y + "," + (z - pad.z); if (id === "air") cells.delete(k); else cells.set(k, id); }
}
const pass = (x, y, z) => { const b = cells.get(x + "," + y + "," + z); return !b || ["rail", "red_carpet", "soul_lantern", "gravel", "candle"].includes(b); };
const stand = (x, y, z) => { const u = cells.get(x + "," + (y - 1) + "," + z); return pass(x, y, z) && pass(x, y + 1, z) && !!u && !["iron_bars", "oak_fence", "rail", "soul_lantern"].includes(u); };
const start = [C.CELL.dx, C.CELL.y, C.CELL.dz], seen = new Set([start.join()]), q = [start];
for (let n = 0; n < q.length; n++) { const [x, y, z] = q[n]; for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (let dy = 2; dy >= -3; dy--) { const t = [x + dx, y + dy, z + dz], k = t.join(); if (seen.has(k) || t[0] < -45 || t[0] > 40 || t[2] < -16 || t[2] > 158 || !stand(...t)) continue; if (dy > 0 && !(pass(x, y + 2, z) && (dy < 2 || pass(x, y + 3, z)))) continue; if (dy < 0 && !pass(t[0], y + 1, t[2])) continue; seen.add(k); q.push(t); } }
const near = (x, y, z, r) => q.some(([a, b, c]) => Math.abs(a - x) <= r && Math.abs(c - z) <= r && Math.abs(b - y) <= 1);
ok(stand(...start) && near(0, G.LAND_Y + 1, 0, 3), "from the abduction cell you can walk out to the pad");
const lost = C.chests.filter((c) => !near(c.dx, c.y === 83 + C.DY ? c.y + 1 : c.y, c.dz, 3));
ok(!lost.length, "every chest can be reached (" + C.chests.length + ") " + lost.map((c) => c.loot).join());
const { SITES } = { SITES: { stairs: [-2, 22, 185], hall: [-1, 29, 100], cell: [C.CELL.dx, C.CELL.dz, 100], pharaoh: [10, 27, 84], mines: [1, 118, 100] } };
for (const [k, [x, z, y]] of Object.entries(SITES)) ok(pass(x, y + C.DY, z) && pass(x, y + C.DY + 1, z) && cells.has(x + "," + (y + C.DY - 1) + "," + z), "jump " + k + " lands in free space on a floor");
console.log("      most fill commands per chunk:", maxBoxes, " slowest ground chunk (ms, node):", maxMs);
ok(maxBoxes < 1500, "commands per chunk reasonable");
process.exit(fails ? 1 : 0);
