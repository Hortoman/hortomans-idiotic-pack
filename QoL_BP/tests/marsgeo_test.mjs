// 2.10.0: cube planet maths + terrain (pure). Run (from QoL_BP): sh tests/run_tests.sh marsgeo_test.mjs
const G = await import("./scripts/marsgeo.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const { S, FACES } = G;
// the same point on a shared edge from both faces: same spot on the cube, same height
let worst = 0, dp = 0;
for (const f of FACES) for (const t of [3, 200, 777, 1500, 2040]) for (const [u, v] of [[S, t], [0, t], [t, S], [t, 0]]) {
  const du = u === S ? 1e-6 : u === 0 ? -1e-6 : 0, dv = v === S ? 1e-6 : v === 0 ? -1e-6 : 0, r = G.resolve(f, u + du, v + dv);
  const a = G.pointOf(f, u, v), b = G.pointOf(r.f, r.u, r.v); dp = Math.max(dp, Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])); worst = Math.max(worst, Math.abs(G.heightIn(f, u, v) - G.heightIn(r.f, r.u, r.v)));
}
ok(dp < 0.01 && worst <= 1, "all edges meet: same point, heights within 1 (" + worst + ")");
ok(G.resolve(FACES[0], -5, -5).corner === true, "beyond two edges there is nothing");
// crossing: out over every edge, arrive inside the neighbour walking inwards, and turning round goes back
let n = 0, good = 0;
for (const f of FACES) for (const [du, dv, yaw] of [[S + 3, 500, -90], [-3, 900, 90], [1300, S + 3, 0], [700, -3, 180]]) {
  n++; const c = G.crossing(f.ox + du, f.oz + dv, yaw); const at = G.faceAt(c.x, c.z);
  const rad = c.yaw * Math.PI / 180, sx = c.x - Math.sin(rad) * 6, sz = c.z + Math.cos(rad) * 6, inward = G.faceAt(sx, sz);
  const edgeDist = (a) => Math.min(a.u, S - a.u, a.v, S - a.v);
  const back = G.crossing(c.x + Math.sin(rad) * 5, c.z - Math.cos(rad) * 5, c.yaw + 180);
  if (at.f === c.to && at.f !== f && Math.abs(edgeDist(at) - G.INSET) < 0.01 && edgeDist(inward) > edgeDist(at) && back && back.to === f) good++;
}
ok(good === n, "crossing all 24 edges: inside the neighbour, facing inwards, and back (" + good + "/" + n + ")");
ok(G.crossing(FACES[0].ox + 100, FACES[0].oz + 100, 0) === undefined, "no crossing in the middle");
// the real planet
const h = (lat, lon) => { const p = G.place(lat, lon); return G.heightIn(p.f, p.u, p.v); };
ok(G.place(18.65, 226.2).f.name === "left" && G.place(-10, 290).f.name === "front", "Olympus on the left face, the canyon on the front");
const summit = Math.max(...[-1, -0.5, 0, 0.5, 1].map((d) => h(18.6 + d, 226.2))), plain = h(8, 226.2);
ok(summit - plain > 200 && summit < 440, "Olympus Mons towers " + (summit - plain) + " blocks over the plain");
const rim = h(-8.5, 291.25), floor = Math.min(...[0.5, 1, 1.5, 2, 2.5, 3].map((d) => h(-8.5 - d, 291.25)));
ok(rim - floor > 120, "Valles Marineris: " + (rim - floor) + " blocks deep just south of the landing");
const L = G.LANDING; ok(Math.abs(G.heightIn(L.f, L.u + 7, L.v) - G.heightIn(L.f, L.u - 7, L.v)) === 0, "landing shelf is flat");
ok(G.ground(G.place(88, 10).f, G.place(88, 10).u, G.place(88, 10).v, 0).surf === "snow", "ice at the pole");
const o = G.place(18.0, 226.2); ok(G.ground(o.f, o.u, o.v, 0).rock === "basalt", "volcano = basalt");
// chunks as boxes
function voxels(c) { const m = new Map(); for (const [x1, y1, z1, x2, y2, z2, id] of c.boxes) { if ((x2 - x1 + 1) * (y2 - y1 + 1) * (z2 - z1 + 1) > 32768) throw new Error("box too big"); for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) for (let z = z1; z <= z2; z++) { if (m.has(x + "," + y + "," + z)) throw new Error("overlap"); m.set(x + "," + y + "," + z, id); } } return m; }
let bad = 0, maxBoxes = 0, maxMs = 0;
const f0 = FACES[0];
for (const [x, z] of [[L.x, L.z], [G.place(-10.5, 287).x, G.place(-10.5, 287).z], [G.place(18.65, 226.2).x, G.place(18.65, 226.2).z], [f0.ox + S - 1, f0.oz + 1000], [f0.ox + S - 1, f0.oz + S - 1], [G.place(-9.8, 291).x, G.place(-9.8, 291).z]]) {
  const cx = Math.floor(x / 16), cz = Math.floor(z / 16), t0 = Date.now(), c = G.chunkBoxes(cx, cz); maxMs = Math.max(maxMs, Date.now() - t0); maxBoxes = Math.max(maxBoxes, c.boxes.length);
  const m = voxels(c), f = c.f;
  for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) {
    const X = cx * 16 + i, Z = cz * 16 + j, u = X + 0.5 - f.ox, v = Z + 0.5 - f.oz, t = G.heightIn(f, u, v), edge = Math.min(u, S - u, v, S - v) < 2;
    if (!m.has(X + "," + t + "," + Z) || m.has(X + "," + (t + 1) + "," + Z) || !m.has(X + "," + (t - 12) + "," + Z)) bad++;
    if (edge && !m.has(X + "," + Math.max(1, t - G.WALL) + "," + Z)) bad++;
    let y = t; while (m.has(X + "," + (y - 1) + "," + Z)) y--; if (["red_sand", "gravel"].includes(m.get(X + "," + y + "," + Z))) bad++;
    // no gap visible from the next column inside the chunk
    if (i < 15 && !m.has(X + "," + Math.min(t, G.heightIn(f, u + 1, v)) + "," + Z)) bad++;
  }
}
ok(!bad, "chunks: right tops, walls at edges, no holes, nothing that falls at the bottom (" + bad + " wrong)");
ok(G.chunkBoxes(0, 0) === undefined && G.chunkBoxes((f0.ox + S + 40) >> 4, f0.oz >> 4) === undefined, "nothing between the faces (sheer drop)");
console.log("      most fill commands per chunk:", maxBoxes, " slowest chunk (ms, node):", maxMs);
ok(maxBoxes < 1500, "commands per chunk reasonable");
process.exit(fails ? 1 : 0);
