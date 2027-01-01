// T40.7: the land of the zoo's island. What is sacred stays flat and free, water stays in its bed, the road can be walked.
import { World } from "./world_mock.mjs";
const Z = await import("./scripts/zoo.js"), L = await import("./scripts/zoo_land.js"), I = await import("./scripts/zoo_island.js"), { ZOO } = await import("./scripts/zoo_data.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t), F = L.FLOOR, H = L.HALF, p = Z.plan(), W = 2 * H, Y0 = -64, HI = 192;
const lay = (ops, ids, g = new Uint8Array(W * W * HI)) => { for (const [a, b, c, d, e, f, t] of ops) { const n = t.split(" ")[0]; let v = ids.indexOf(n); if (v < 0) v = ids.push(n) - 1; if (n === "air" || n === "light_block_15") v = 0;
  for (let y = Math.max(b, Y0); y <= Math.min(e, Y0 + HI - 1); y++) for (let x = Math.max(a, -H); x <= Math.min(d, H - 1); x++) g.fill(v, ((y - Y0) * W + x + H) * W + Math.max(c, -H) + H, ((y - Y0) * W + x + H) * W + Math.min(f, H - 1) + H + 1); } return g; };
const ids = ["air"], land = I.wholeLand(p), only = lay(land, ids), at = (g, x, y, z) => (x < -H || x >= H || z < -H || z >= H || y < Y0 || y >= Y0 + HI ? "edge" : ids[g[((y - Y0) * W + x + H) * W + z + H]]);
ok(land.every(([a, b, c, d, e, f]) => a <= d && b <= e && c <= f && a >= -H && d < H && c >= -H && f < H && e < 128 && b >= -64), "the land stays on the island and inside the dimension: " + land.length);
const PLANT = /short_grass|fern|poppy|dandelion|bluet|cornflower|daisy|deadbush|crimson_roots|crimson_fungus|waterlily/, SOFT = /^(air|water|edge)$/;
const above = (x, z) => { const y = F + 1; return [at(only, x, y, z), at(only, x, y + 1, z), at(only, x, y + 2, z)].filter((t) => !PLANT.test(t) && t !== "air").length; };
// amenities: their own ground, taken from the fills themselves. Not what lies wholly under the island, nor the way to the gate of the gods, which is cut through a rise
const bad = new Set(), LAND = new Set();
for (const [a, b, c, d, e, f, t] of L.grounds()) { if (t === "water" || b > F + 30) continue; for (let x = a; x <= d; x += 2) for (let z = c; z <= f; z += 2) { if (z < -84 && x > 40) continue; if (e < F || (z < 152 && z > 142 && Math.abs(x + 109) <= 6)) continue; if (above(x, z) || at(only, x, F, z) === "water") bad.add(`${t} ${x},${z}`); } }
ok(!bad.size, "every amenity stands on flat, free ground " + [...bad].slice(0, 5));
for (const [n, r] of [["race track", L.TRACK], ["performance hall", L.LAB]]) { let q = 0; for (let x = r.x0 - 2; x <= r.x1 + 2; x++) for (let z = r.z0 - 2; z <= r.z1 + 2; z++) q += above(x, z) > 0; ok(!q, n + ": level with two blocks to spare all round"); }
let q = 0; for (const s of I.PLOTS) for (let x = s.x0; x <= s.x1; x++) for (let z = s.z0; z <= s.z1; z++) q += above(x, z) > 0 || at(only, x, F, z) !== "grass_block"; ok(!q && I.PLOTS.length === 8 && new Set(I.PLOTS.map((s) => s.n)).size === 8, "eight plots of 40 x 40, level and bare");
ok(I.PLOTS.every((a, i) => I.PLOTS.every((b, j) => i === j || a.x1 < b.x0 || b.x1 < a.x0 || a.z1 < b.z0 || b.z1 < a.z0) && [[a.x0, a.x1], [a.z0, a.z1]].every(([m, n]) => m > L.CORRIDOR || n < -L.CORRIDOR)), "no plot on another or in a corridor");
// the museum may grow to the edge and past it: nothing but its avenue in the corridors, and that gives way
const many = (n) => ({ ...ZOO, mobs: Array.from({ length: n }, (_, i) => ({ ...ZOO.mobs[i % ZOO.mobs.length], id: "qol:x" + i, name: "x" + i })) });
for (const n of [420, 900]) { const g = Z.plan(many(n)), far = lay(I.wholeLand(g), ids); let hit = 0; for (const w of g.wings) { const e = Math.min(H - 1, g.ends[w] + L.DOME.cap + 1), [dx, dz] = { east: [1, 0], west: [-1, 0], south: [0, 1], north: [0, -1] }[w];
  for (let u = 20; u <= e; u++) for (let v = -22; v <= 22; v++) { const x = dx * u - dz * v, z = dz * u + dx * v; for (let y = F + 1; y < F + 30; y++) hit += at(far, x, y, z) !== "air"; } } ok(!hit, `${n} animals: nothing of the land stands in the longer wings (${Object.values(g.ends)}) ` + hit); }
// water lies in beds
let leak = 0, where = ""; for (let x = -H; x < H; x++) for (let z = -H; z < H; z++) for (let y = Y0 + 1; y <= F; y++) if (at(only, x, y, z) === "water") for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, -1, 0]]) { const t = at(only, x + a, y + b, z + c); if (t === "air" || t === "edge" || PLANT.test(t)) { leak++; where = `${x},${y},${z} ${t}`; } }
ok(!leak, "no water beside or over air " + where);
const deepest = (() => { let d = 0; for (let y = F; at(only, -77, y, 66) === "water"; y--) d++; return d; })(); ok(deepest >= 10, "the lake is deep where the pond was: " + deepest);
// under the ground: solid to the shared bedrock, but for what is dug
{ let hole = 0, n = 0; for (let x = -H; x < 100; x += 5) for (let z = -H; z < 150; z += 5) { if (at(only, x, -64, z) !== "bedrock") hole++; for (let y = -60; y < 26; y += 7) { n++; if (at(only, x, y, z) === "air") hole++; } } ok(!hole, "the island is solid down to the bedrock all lands share " + hole);
  const cliff = [-50, 0, 40].map((y) => { let c = 0; for (let z = 60; z < 200; z++) { let d = 0; while (at(only, H - 1 - d, y, z) === "air") d++; c += d; } return Math.round(c / 140); }); ok(cliff[0] > cliff[2] && cliff[2] < 14 && at(only, H - 1, F, 100) !== "air", "towards the End it is a cliff that draws in with depth: " + cliff); }
const S = await import("./scripts/zoo_sewer.js");
{ const wet = new Set(), q = [[-107, 57, 70]], K = (x, y, z) => x + 512 + (z + 512) * 1024 + (y + 64) * 1048576; let lake = false, river = false, hall = false;
  while (q.length) { const [x, y, z] = q.pop(), k = K(x, y, z); if (wet.has(k) || at(only, x, y, z) !== "water") continue; wet.add(k); if (y === F && z > 40) lake = true; if (y === F && z < -78) river = true; if (Math.abs(z - S.HALL) < 8 && y < 39) hall = true; for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) q.push([x + a, y + b, z + c]); }
  ok(lake && river && hall, "one can swim from the lake through the sewer and out of the river's sinkhole: " + wet.size);
  const dry = new Set(), t = [[S.AXIS + 8, 40, 7]]; while (t.length) { const [x, y, z] = t.pop(), k = K(x, y, z); if (dry.has(k) || at(only, x, y, z) === "edge" || !/^(air|lantern|iron_chain|hanging_roots|moss_carpet|web|iron_bars|.*_slab|.*_stairs|.*_wall|grindstone|lightning_rod)$/.test(at(only, x, y, z))) continue; dry.add(k); if (dry.size > 90000) break; for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) t.push([x + a, y + b, z + c]); }
  ok(dry.size > 25000 && dry.size < 90000, "the hall holds air, and its air goes nowhere else: " + dry.size);
  let narrow = 0; for (let z = -S.LONG; z <= S.LONG; z++) if (Math.abs(z - S.HALL) > 3) for (let y = 34; y <= 38; y++) for (let v = -3; v <= 3; v++) if (at(only, S.AXIS + v, y, z) !== "water") narrow++; ok(!narrow, "seven wide and deep enough for a mosasaur all along"); 
  const A = await import("./scripts/zoo_safari.js"), R = A.RESERVE, it = S.sewer(I.lakeAt); let e; while (!(e = it.next()).done); const O = e.value;
  ok([...Array(32).keys()].every((n) => { const r = A.slot(n); return r.x0 > R.x0 && r.x1 < R.x1 && r.z0 > R.z0 && r.z1 < R.z1 && r.y - 1 >= R.y0 && r.y + A.HIGH < R.y1 + 1; }), "all 32 safari rooms lie in the ground kept for them");
  let dug = 0; for (let x = R.x0; x <= R.x1; x++) for (let z = R.z0; z <= R.z1; z++) for (let y = R.y0; y <= R.y1; y++) { const t = at(only, x, y, z); if (t === "air" || t === "water") dug++; } ok(!dug && O.every((o) => o[3] < R.x0), "and neither sewer nor lake nor river touches it: " + (R.x0 - Math.max(...O.map((o) => o[3]))) + " blocks between");
  ok(O.every(([, , c, , y, f]) => c > L.CORRIDOR + 4 || f < -L.CORRIDOR - 4 || y < F - 4), "under the west wing's corridor the sewer stays below its foundations, however long it grows"); }
// all together
const TWO = /^(large_fern|tall_grass|kelp)$/;                     // these stand on themselves
const all = lay(L.design(p), ids, only.slice()); let float = 0, loose = 0, f0 = "";
for (let x = -H; x < H; x++) for (let z = -H; z < H; z++) for (let y = F + 1; y < Y0 + HI; y++) { const t = at(all, x, y, z); if (t === "air") continue; const u = at(all, x, y - 1, z); if (PLANT.test(t) && t !== "waterlily" && (SOFT.test(u) || (PLANT.test(u) && !(t === u && TWO.test(t))) || /leaves|fence|lantern/.test(u))) { float++; f0 = `${t} ${x},${y},${z} on ${u}`; } if (/^(sand|red_sand|gravel)$/.test(t) && u === "air") loose++; }
ok(!float && !loose, "plants have ground under them, nothing loose hangs " + f0 + " " + loose);
for (let x = 0; x < 1; x++) { const logs = []; for (const [a, b, c, d, e, f, t] of land) if (/_log$|_stem$/.test(t) && b > F && a === d && c === f) { const u = at(all, a, b - 1, c); if (SOFT.test(u) || PLANT.test(u)) logs.push(`${a},${b},${c} ${u}`); } ok(!logs.length, "every trunk stands on the ground " + logs.slice(0, 4)); }
// on foot
const free = (x, y, z) => { const t = at(all, x, y, z); return t === "air" || PLANT.test(t) || /_path$/.test(t) && false; }, firm = (x, y, z) => { const t = at(all, x, y, z); return !SOFT.test(t) && !PLANT.test(t) && !/fence|_wall$|^lantern$|iron_bars/.test(t); };
const seen = new Set(), todo = [[0, F + 1, 0]], K = (x, y, z) => (x + 512) * 1048576 + (z + 512) * 512 + y;
while (todo.length) { const [x, y, z] = todo.pop(), k = K(x, y, z); if (seen.has(k) || Math.abs(x + .5) > H || Math.abs(z + .5) > H || y < F || !free(x, y, z) || !free(x, y + 1, z) || !firm(x, y - 1, z)) continue; seen.add(k); for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const d of [1, 0, -1, -2, -3]) todo.push([x + a, y + d, z + c]); }
const near = (x, z) => { for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) for (let y = F; y < F + 24; y++) if (seen.has(K(x + a, y, z + b))) return true; return false; };
const round = []; for (let i = 0; i < 180; i++) { const a = (i / 180) * 2 * Math.PI; let r = 120; while (I.toRoad(Math.cos(a) * r, Math.sin(a) * r) > 0.6 && r < 200) r += 0.25; const x = Math.round(Math.cos(a) * r), z = Math.round(Math.sin(a) * r); if (![0, 1, -1].some((d) => seen.has(K(x + d, F + 1, z)) || seen.has(K(x, F + 1, z + d)))) round.push([x, z]); }
ok(!round.length, "the road can be walked all the way round, at one height " + round.slice(0, 4).join(" "));
ok(I.GATES.every((g) => near(g.x + 3, g.z)) && I.PLOTS.every((s) => near(s.x0 + 20, s.z0 + 20)), "and from it to every gate and every plot");
ok([[222, 0], [-222, 0], [0, 222], [0, -222]].every(([x, z]) => near(x, z)), "all four avenues reach the edge");
const spots = { jetty: [-48, 75], trail: [-110, -80], residence: [60, -34], track: [37, 57], hall: [110, 83], cliffs: [70, -82], "first tier": [54, -98] }, lost = Object.keys(spots).filter((k) => !near(...spots[k])); ok(!lost.length, "reached on foot: " + Object.keys(spots) + (lost.length ? " NOT " + lost : ""));
// each tile alone gives the same as the whole
const key = (o) => o.join(), one = []; for (const o of I.country(p, [32, -96])) if (o) one.push(o); const some = new Set(land.map(key)); ok(one.length > 300 && one.every((o) => some.has(key(o))), "a tile made alone is the same tile: " + one.length);
for (const _ of S.sewer(I.lakeAt)); const least = Math.max(...[...Array(49).keys()].map((i) => { let n = 0; for (const o of I.country(p, [-H + (i % 7) * 64, -H + Math.floor(i / 7) * 64])) n += !!o; return n; })); ok(least < 9000, "no tile is too much work: " + least);
