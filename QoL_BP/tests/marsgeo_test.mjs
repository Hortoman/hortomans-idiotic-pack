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
    const above = m.get(X + "," + (t + 1) + "," + Z); if (!m.has(X + "," + t + "," + Z) || (above && !/crimson|wart|weeping|shroomlight|iron_bars|sandstone|verdant_froglight/.test(above))) bad++;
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
  ok(most < 2000, "forest chunks: most " + most + " commands");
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
ok(most < 2000, "worst of " + n + " chunks: " + most + " commands, mean " + Math.round(ms / n) + " ms");
const rel = (x) => G.chunkBoxes(Math.floor(x / 16), Math.floor((G.Z0 + 1600) / 16)).boxes.map((b) => [b[0] % 16, b[1], b[2], b[3] % 16, b[4], b[5], b[6]].join()).join(";");
ok([0, 16, 32, 48, 64, 80].every((d) => rel(G.X0 + d) === rel(G.X0 + d + G.W)), "caves match across the wrap");
// lava tubes and the green underworld (2.79.0)
let tubes = 0, bestD = 1e9, near;
for (let a = 0; a < 32; a++) for (let b = 0; b < 16; b++) { const t = G.tubeAt(a, b); if (!t) continue; tubes++; const x = a * 256 + t.pts[0][0], z = b * 256 + t.pts[0][2], d = Math.hypot(x - G.LANDING.mx, z - G.LANDING.mz); if (d < bestD) { bestD = d; near = t.pts.map(([p, y, q]) => [a * 256 + p, y, b * 256 + q]); } }
ok(tubes > 150 && bestD < 700, `${tubes} lava tubes, the nearest mouth ${Math.round(bestD)} from the landing`);
const block = (chunks) => { const w = new Map(); let n = 0; for (const k of chunks) { const [cx, cz] = k.split(",").map(Number), c = G.chunkBoxes(cx, cz); deepMost = Math.max(deepMost, c.boxes.length); for (const [q, v] of voxels(c.boxes)) w.set(q, v.split(" ")[0]); n++; } return w; };
let deepMost = 0; const cells = new Set(); for (const [x, , z] of near) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) cells.add((Math.floor((G.X0 + x) / 16) + a) + "," + (Math.floor((G.Z0 + z) / 16) + b));
{ const w = block(cells), soft = (v) => !v || ["air", "short_grass", "fern", "moss_carpet", "crimson_roots", "cave_vines", "cave_vines_head_with_berries"].includes(v), at = (x, y, z) => w.get(x + "," + y + "," + z);
  const go = (p) => { const x = Math.floor(G.X0 + p[0]), z = Math.floor(G.Z0 + p[2]); for (let y = Math.round(p[1]) - 5; y < p[1] + 12; y++) if (!soft(at(x, y - 1, z)) && soft(at(x, y, z)) && soft(at(x, y + 1, z))) return [x, y, z]; };
  const start = go(near[4]), end = go(near.at(-1)), seen = new Set([start + ""]), q = [start]; let there = false;
  for (let i = 0; i < q.length && !there; i++) { const [x, y, z] = q[i]; there = Math.abs(x - end[0]) + Math.abs(z - end[2]) < 4 && Math.abs(y - end[1]) < 4; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const c of [1, 0, -1, -2]) { const n = [x + a, y + c, z + b]; if (soft(at(n[0], n[1] - 1, n[2])) || !soft(at(...n)) || !soft(at(n[0], n[1] + 1, n[2])) || seen.has(n + "")) continue; seen.add(n + ""); q.push(n); } }
  ok(there, "one can walk from its mouth down into the underworld (" + seen.size + " cells)"); }
{ let water = 0, leaks = 0, moss = 0, reds = 0, float = 0; const all = new Set();
  for (const [x, z] of [[6080, 2140], [320, 1500], [320, 1564], [4300, 1500], [7700, 2990], [7500, 2900], [1000, 2500], [5600, 900]]) for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) all.add((Math.floor((G.X0 + x) / 16) + a) + "," + (Math.floor((G.Z0 + z) / 16) + b));
  const w = block(all);
  for (const [k, id] of w) { if (id === "moss_block") moss++; if (id === "crimson_nylium") reds++; const [x, y, z] = k.split(",").map(Number);
    if (id === "water") { water++; for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, -1, 0]]) { if (!all.has(((x + a) >> 4) + "," + ((z + c) >> 4))) continue; const n = w.get((x + a) + "," + (y + b) + "," + (z + c)); if (!n || n === "air") leaks++; } }
    if (["short_grass", "fern", "azalea", "flowering_azalea", "moss_carpet", "crimson_roots", "crimson_fungus"].includes(id)) { const u = w.get(x + "," + (y - 1) + "," + z); if (!u || u === "air" || u === "water") float++; } }
  ok(water > 500 && moss > 2000 && reds > 500, `water ${water}, moss ${moss}, red ground ${reds}`); ok(!leaks, "the lakes of the deep do not run out (" + leaks + ")"); ok(!float, "nothing green or red grows on air (" + float + ")"); }
ok(deepMost < 2000, "deepest chunks: most " + deepMost + " commands");
{ let bad = 0; for (let x = -190; x <= 190; x += 10) for (let z = -120; z <= 560; z += 10) if (G.deep.at(Math.floor(G.LANDING.mx) + x, Math.floor(G.LANDING.mz) + z)) bad++; ok(!bad, "nothing of it under the landing, the temple or hell"); }
{ let same = 0, n = 0; for (let z = 300; z < 3800; z += 50) for (const x of [0, 5, 12]) { const a = JSON.stringify(G.deep.at(x, z)), b = JSON.stringify(G.deep.at(x + G.W, z)); n++; if (a === b) same++; } ok(same === n, "the deep matches across the wrap"); }
// landforms (2.80.0): all of them exist, the towns, sights and landing keep the ground of the real map, and from far off the planet is the same
{ const n = {}; let far = 0, c = 0; for (let x = 8; x < 8192; x += 24) for (let z = 100; z < 4000; z += 24) { c++; const f = G.forms.kindAt(x + 0.5, z + 0.5); n[f.kind] = (n[f.kind] || 0) + 1; const [lat, lon] = G.latLonOf(x + 0.5, z + 0.5); if (Math.abs(G.heightIn(x + 0.5, z + 0.5) - (G.BASE_Y + G.elevation(lat, lon) / 100)) > 32) far++; }
  ok(["bad", "broken", "dune", "dry", "slide"].every((k) => n[k] > 20), "landforms: " + JSON.stringify(n)); ok(far < c * 0.01, "still the real map: " + (far / c * 100).toFixed(2) + "% of it is more than 32 off");
  const TW = await import("./scripts/mars_towns.js"); ok(TW.allTowns().every((t) => !G.forms.kindAt(t.mx, t.mz).kind && !G.forms.kindAt(t.mx + 24, t.mz - 24).kind), "no landform cuts into a town"); }
// the temple: built by mars_tomb.py, which proves the walks; here only that it stands on this map
const pad = { x: Math.floor(G.LANDING.x), z: Math.floor(G.LANDING.z) };
for (const [cx, cz] of C.chunksOf(pad)) { const c = G.chunkBoxes(cx, cz); maxBoxes = Math.max(maxBoxes, c.boxes.length); }
ok(C.GROUND.every(([x, z, y]) => G.heightIn(pad.x + x + 0.5 - G.X0, pad.z + z + 0.5 - G.Z0) === y), `the ground is still the one the temple and its town were made for (${C.GROUND.length} places)`);
ok(C.chunksOf(pad).every(([x, z]) => { const p = C.pieceAt(x, z, pad); return p && p.x === x * 16 && p.y > 0; }) && !C.pieceAt(0, 0, pad), "every piece of the temple has its chunk");
ok(C.chests.every((c) => C.LOOT[c.loot]) && [...C.chests, ...C.spawns].every((c) => [C.pieceAt, C.belowAt].some((f) => f(Math.floor((pad.x + c.dx) / 16), Math.floor((pad.z + c.dz) / 16), pad))), "every chest has loot, and it and every alien stand in a chunk of the temple");
console.log("      most fill commands per chunk:", maxBoxes, " slowest ground chunk (ms, node):", maxMs);
ok(maxBoxes < 2000, "commands per chunk reasonable");
process.exit(fails ? 1 : 0);
