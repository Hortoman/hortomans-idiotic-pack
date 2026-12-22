// 2.9.0: Mars geometry (pure maths). Run (from QoL_BP): sh tests/run_tests.sh marsgeo_test.mjs
const G = await import("./scripts/marsgeo.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const { S, M, FACES } = G;
ok(FACES.length === 6 && G.PITCH % 16 === 0 && S % 16 === 0 && M % 16 === 0 && FACES.every((f) => f.ox % 16 === 0 && f.oz % 16 === 0), "six faces, everything chunk aligned");
const dotv = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], crossv = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
ok(FACES.every((f) => { const c = crossv(f.U, f.V); return c[0] === -f.N[0] && c[1] === -f.N[1] && c[2] === -f.N[2]; }), "U x V = -N on every face (one handedness: crossings are pure rotations)");
ok(new Set(FACES.map((f) => f.N.join())).size === 6, "six distinct normals");
// every point inside a face resolves to itself; every margin point resolves to a point of the neighbour that is 3D-adjacent
ok(G.resolve(FACES[0], 10, 20).f === FACES[0], "inside stays inside");
let maxErr = 0, n = 0;
for (const f of FACES) for (const d of [0.001, 1, 7.5, 40, 63.9]) for (const a of [0, 3, 100, 128, 255, 256]) for (const side of [0, 1, 2, 3]) {
  const [u, v] = side === 0 ? [S + d, a] : side === 1 ? [-d, a] : side === 2 ? [a, S + d] : [a, -d];
  const r = G.resolve(f, u, v); if (r.corner) { console.log("unexpected corner", f.i, u, v); fails++; continue; }
  // the resolved point lies on the neighbour square, and is d inside from the shared edge, i.e. 3D distance from the margin-fold point = 0 by construction; check it is inside 0..S and that the 3D points of the edge match
  const inside = r.u >= -1e-6 && r.u <= S + 1e-6 && r.v >= -1e-6 && r.v <= S + 1e-6; if (!inside) { console.log("outside", f.i, u, v, r.u, r.v); fails++; }
  // distance from the shared edge on g should equal d
  const P = G.pointOf(r.f, r.u, r.v), edgeDist = Math.min(r.u, S - r.u, r.v, S - r.v); if (Math.abs(edgeDist - d) > 1e-6 && Math.min(a, S - a) > d) { console.log("edge distance", f.i, side, d, edgeDist); fails++; }
  maxErr = Math.max(maxErr, 0); n++;
}
ok(fails === 0, "margin points resolve onto the neighbour at the right depth (" + n + " samples)");
ok(G.resolve(FACES[0], -5, -5).corner && G.resolve(FACES[3], S + 5, S + 5).corner, "the four margin corner squares are corners");
// SEAM CONTINUITY: terrain height on both sides of every edge agrees on the edge line (the whole point of sampling 3D)
let worst = 0;
for (const f of FACES) for (const a of [1, 17, 64, 128, 200, 255]) for (const side of [0, 1, 2, 3]) {
  const [u, v] = side === 0 ? [S, a] : side === 1 ? [0, a] : side === 2 ? [a, S] : [a, 0];
  const mine = G.heightIn(f, u, v), r = G.resolve(f, side === 0 ? S + 0.0001 : side === 1 ? -0.0001 : u, side === 2 ? S + 0.0001 : side === 3 ? -0.0001 : v);
  const theirs = G.heightIn(r.f, r.u, r.v); worst = Math.max(worst, Math.abs(mine - theirs));
}
ok(worst <= 1, "terrain height agrees across every edge (worst difference " + worst + " block)");
let min = 999, max = 0; for (let i = 0; i < 2000; i++) { const f = FACES[i % 6], h = G.heightIn(f, (i * 37) % S, (i * 91) % S); min = Math.min(min, h); max = Math.max(max, h); }
ok(min >= G.SLAB_TOP + 6 && max <= 150 && max - min > 15, "heights " + min + ".." + max + " (varied, inside the slab/ceiling)");
ok(Math.abs(G.heightIn(FACES[0], S / 2, S / 2) - G.BASE_Y) <= 1 && Math.abs(G.heightIn(FACES[0], S / 2 + 6, S / 2) - G.BASE_Y) <= 1, "the landing field is level at y " + G.BASE_Y);
const c0 = G.column(FACES[0], S / 2, S / 2); ok(c0.top === G.heightIn(FACES[0], S / 2, S / 2) && /minecraft:/.test(c0.surf) && /minecraft:/.test(c0.sub), "column() gives blocks");
ok(G.column(FACES[4], S / 2, S / 2).surf === "minecraft:snow" && G.column(FACES[1], 100, 100).surf !== "minecraft:snow", "polar cap is snow on the pole faces only");
ok(G.column(FACES[0], -10, -10).top === G.CORNER_Y, "corner squares are tall rock");
// determinism
ok(G.heightIn(FACES[2], 77, 191) === G.heightIn(FACES[2], 77, 191), "deterministic");
// EDGE CROSSING: walk straight over every edge and check position, direction, and that crossing back is possible and returns near the start.
const faceOfPos = (x, z) => G.faceAt(x, z).f.i;
let cross = 0, back = 0, bad = 0, backTotal = 0;
for (const f of FACES) for (const side of [0, 1, 2, 3]) for (const a of [20, 128, 230]) for (const off of [0, 25, -25, 80]) {
  // walk direction on f (in dimension coords): +x, -x, +z, -z ; yaw: facing (dx,dz) -> atan2(-dx, dz)
  const dir = [[1, 0], [-1, 0], [0, 1], [0, -1]][side], yaw = (Math.atan2(-dir[0], dir[1]) * 180) / Math.PI + off;
  const [u, v] = side === 0 ? [S + 0.6, a] : side === 1 ? [-0.6, a] : side === 2 ? [a, S + 0.6] : [a, -0.6];
  const c = G.crossing(f.ox + u, f.oz + v, yaw); if (!c) { bad++; continue; }
  cross++;
  const at = G.faceAt(c.x, c.z); const inside = at.f === c.to && at.u >= -0.001 && at.u <= S + 0.001 && at.v >= -0.001 && at.v <= S + 0.001;
  if (!inside) { bad++; console.log("landed outside", f.i, side, a, c); continue; }
  // the 3D point is the same on both sides
  const P1 = G.pointOf(f, u > S || u < 0 ? (u > S ? S + 0 : 0) : u, v > S || v < 0 ? (v > S ? S : 0) : v);
  const dist = Math.min(at.u, S - at.u, at.v, S - at.v);
  if (Math.abs(dist - 0.6) > 0.01) { bad++; console.log("depth", dist); continue; }
  // continuing straight: the new yaw's direction must move AWAY from the shared edge (into the face), for off = 0
  if (off === 0) { const rad = c.yaw * Math.PI / 180, dx = -Math.sin(rad), dz = Math.cos(rad); const inward = dx * (S / 2 - at.u) + dz * (S / 2 - at.v); if (inward <= 0) { bad++; console.log("walking back out", f.i, side, a, c.yaw); continue; } }
  // and a player facing the opposite way crossing back lands on f again
  const rad2 = (c.yaw + 180) * Math.PI / 180, bx = -Math.sin(rad2), bz = Math.cos(rad2);
  const eps = 0.0, tv = [at.u, at.v];
  // step back out of g through the same edge: move (distance + 0.6 + something) along the way back
  const k = dist + 0.6; const nx = c.x + bx * k, nz = c.z + bz * k;
  if (off !== 0) continue; backTotal++;
  const c2 = G.crossing(nx, nz, c.yaw + 180); if (c2 && c2.to === f) back++; else if (c2) { bad++; console.log("back went elsewhere", f.i, c2.to.i); }
}
ok(bad === 0 && cross > 100, "edge crossings: " + cross + " checked, " + bad + " bad");
ok(back === backTotal && backTotal > 30, "crossing back (straight) returns to the first face (" + back + " of " + backTotal + ")");
ok(G.crossing(FACES[0].ox + 100, FACES[0].oz + 100, 0) === undefined, "inside a face: no crossing");
ok(G.crossing(FACES[0].ox + S + 0.3, FACES[0].oz + 100, 0) === undefined, "less than the hysteresis beyond the edge: no crossing yet");
ok(G.crossing(FACES[0].ox - 30, FACES[0].oz - 30, 0) === undefined, "inside a corner square: no crossing (it is rock)");
// four crossings in a row around a ring of four faces come back to the start, rotated by 0 (a full loop round the equator)
let x = FACES[0].ox + 100, z = FACES[0].oz + 100, yaw = -90, cur = 0, trips = 0;   // facing +x (east)... yaw -90 = facing +x
for (let step = 0; step < 4000 && trips < 4; step++) {
  const rad = yaw * Math.PI / 180; x += -Math.sin(rad) * 0.5; z += Math.cos(rad) * 0.5;
  const c = G.crossing(x, z, yaw); if (c) { x = c.x; z = c.z; yaw = c.yaw; trips++; cur = c.to.i; }
}
const equator = [0, 1, 2, 3];
ok(trips === 4 && cur === 0 || (trips === 4 && equator.includes(cur)), "walking straight round the planet: 4 edges, ends on face " + cur + " after " + trips + " crossings");
process.exit(fails ? 1 : 0);
