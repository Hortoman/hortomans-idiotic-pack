// FOR CLAUDE: read ../HANDOFF.md and docs/MARS.md first. MARS GEOMETRY (2.9.0): pure maths, NO game API (so it is testable in node). The planet is a cube of six faces of S x S blocks laid out in a 3 x 2 grid in
// one flat dimension, each face with a margin of M blocks that shows the neighbour face's terrain. Everything here is deterministic (same numbers on every machine).
// Face frame: N outward normal, U = dimension +x, V = U x N = dimension +z, so U x V = -N for every face (any face-to-face move is a pure rotation: a yaw turn is enough).
// Local coords (u, v) in 0..S. P(u, v) = N*S/2 + (u - S/2) U + (v - S/2) V is the point on the cube surface (cube centred on 0, half edge S/2).
export const S = 256, M = 64, GAP = 64, PITCH = S + 2 * M + GAP;   // PITCH 448 = 28 chunks
export const BASE_Y = 64, FLOOR_Y = 32, SLAB_TOP = 47, MIN_Y = 0, MAX_Y = 255;
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const neg = (a) => [-a[0], -a[1], -a[2]];
// id, name, normal, U. Face 0 (+Z "front") is where visitors land.
const DEFS = [["front", [0, 0, 1], [1, 0, 0]], ["right", [1, 0, 0], [0, 0, -1]], ["back", [0, 0, -1], [-1, 0, 0]], ["left", [-1, 0, 0], [0, 0, 1]], ["north pole", [0, 1, 0], [1, 0, 0]], ["south pole", [0, -1, 0], [1, 0, 0]]];
export const FACES = DEFS.map(([name, N, U], i) => ({ i, name, N, U, V: cross(U, N), ox: M + (i % 3) * PITCH, oz: M + Math.floor(i / 3) * PITCH }));
export const WORLD_X = 3 * PITCH, WORLD_Z = 2 * PITCH;

export const pointOf = (f, u, v) => add(add(mul(f.N, S / 2), mul(f.U, u - S / 2)), mul(f.V, v - S / 2));
// The face whose normal is n.
const faceByNormal = (n) => FACES.find((f) => f.N[0] === n[0] && f.N[1] === n[1] && f.N[2] === n[2]);

// Resolve a point of a face's square + margin (u, v may be -M..S+M) into the face whose terrain it shows: { f, u, v } in that face's own 0..S square, or { corner: true } in the four margin corner squares.
export function resolve(f, u, v) {
  const inU = u >= 0 && u <= S, inV = v >= 0 && v <= S;
  if (inU && inV) return { f, u, v, d: 0 };
  if (!inU && !inV) return { corner: true };
  let dir, d, along;   // which edge: dir = the direction on f that we walked out through; d = distance beyond; along = the other coordinate
  if (!inU) { dir = u > S ? f.U : neg(f.U); d = u > S ? u - S : -u; along = v; } else { dir = v > S ? f.V : neg(f.V); d = v > S ? v - S : -v; along = v > S || v < 0 ? u : u; }
  const g = faceByNormal(dir);
  // 3D point: on the edge line, d blocks "down" the neighbour (towards -N of f)
  const alongAxis = !inU ? f.V : f.U;
  const P = add(add(mul(dir, S / 2), mul(f.N, S / 2 - d)), mul(alongAxis, along - S / 2));
  const lu = dot(P, g.U) + S / 2, lv = dot(P, g.V) + S / 2;
  return { f: g, u: lu, v: lv, d, via: f };
}
// The same 3D point expressed in another face's local coordinates (used by the teleport). Valid when the point lies on that face's square.
export const localOf = (g, P) => [dot(P, g.U) + S / 2, dot(P, g.V) + S / 2];

// The dimension position of local (u, v) of face f (and back).
export const toWorld = (f, u, v) => [f.ox + u, f.oz + v];
export function faceAt(x, z) {   // which face square-with-margin contains the dimension point, or undefined
  for (const f of FACES) { const u = x - f.ox, v = z - f.oz; if (u >= -M && u <= S + M && v >= -M && v <= S + M) return { f, u, v }; }
  return undefined;
}

// ---- crossing an edge. Returns { to: face, x, z, yaw } or undefined. (x, z) = dimension position, yaw = Minecraft yaw after the crossing.
// `dx, dz` = the player's facing direction in the dimension (x east, z south). Yaw convention of Minecraft: facing (dx, dz) has yaw = atan2(-dx, dz) in degrees.
export const HYST = 0.5;
export function crossing(x, z, yaw) {
  const at = faceAt(x, z); if (!at) return undefined;
  const { f, u, v } = at;
  const outU = u > S + HYST || u < -HYST, outV = v > S + HYST || v < -HYST;
  if (outU === outV) return undefined;   // inside, or in a corner square (rock)
  const r = resolve(f, u, v); if (r.corner) return undefined;
  const g = r.f;
  // facing direction as a 3D tangent in the CURRENT face's frame, then carried over the edge: the component along the outward edge direction turns into "down the neighbour" (-N of f) .. and then expressed in g's frame.
  const rad = (yaw * Math.PI) / 180, fx = -Math.sin(rad), fz = Math.cos(rad);   // dimension direction = (U, V) components
  const t = add(mul(f.U, fx), mul(f.V, fz));
  const edge = !(u >= 0 && u <= S) ? (u > S ? f.U : neg(f.U)) : (v > S ? f.V : neg(f.V));
  const along = dot(t, edge);   // how much of the walk goes outward
  const tc = add(add(t, neg(mul(edge, along))), mul(neg(f.N), along));   // outward part now points into the neighbour
  const gx = dot(tc, g.U), gz = dot(tc, g.V);
  const newYaw = (Math.atan2(-gx, gz) * 180) / Math.PI;
  // land HYST inside g: the 3D point of the player, nudged along the new direction by the hysteresis
  const [lu, lv] = [r.u, r.v];
  const k = (r.d > 0 ? 0 : 0);
  return { to: g, x: g.ox + lu, z: g.oz + lv, yaw: newYaw, via: f, d: r.d + k };
}

// ---- noise (deterministic, integer hash) ----
function hash3(x, y, z, seed) { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 2147483647) ^ Math.imul(seed, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16; return (h >>> 0) / 4294967296; }
const sm = (t) => t * t * (3 - 2 * t);
function vnoise(x, y, z, seed) {
  const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z), xf = sm(x - xi), yf = sm(y - yi), zf = sm(z - zi);
  const c = (a, b, d) => hash3(xi + a, yi + b, zi + d, seed);
  const l = (p, q, t) => p + (q - p) * t;
  return l(l(l(c(0, 0, 0), c(1, 0, 0), xf), l(c(0, 1, 0), c(1, 1, 0), xf), yf), l(l(c(0, 0, 1), c(1, 0, 1), xf), l(c(0, 1, 1), c(1, 1, 1), xf), yf), zf);
}
export function fbm(P, scale, octaves, seed) { let a = 1, f = scale, s = 0, n = 0; for (let o = 0; o < octaves; o++) { s += a * vnoise(P[0] * f + 100, P[1] * f + 100, P[2] * f + 100, seed + o); n += a; a *= 0.5; f *= 2; } return s / n; }

// ---- craters: per face, never closer than r+4 to an edge, so a crater never crosses a seam. Deterministic list.
function rng(seed) { let s = seed >>> 0; return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; }
export const CRATERS = FACES.map((f) => { const r = rng(9001 + f.i * 77), out = []; for (let k = 0; k < 7; k++) { const rad = 8 + Math.floor(r() * 16), lo = rad + 4; out.push({ u: lo + r() * (S - 2 * lo), v: lo + r() * (S - 2 * lo), r: rad }); } return out; });
// Keep the landing spot (face 0 centre) free of craters.
const LANDING = [S / 2, S / 2];
for (const c of CRATERS[0]) if (Math.hypot(c.u - LANDING[0], c.v - LANDING[1]) < c.r + 14) { c.u = (c.u + S / 2 + 90) % (S - 2 * (c.r + 4)) + c.r + 4; if (Math.hypot(c.u - LANDING[0], c.v - LANDING[1]) < c.r + 14) c.v = S - c.v; }
export const LANDING_UV = LANDING;

// ---- height at a point INSIDE a face (0..S). Surface y of the top solid block.
export function heightIn(f, u, v) {
  const P = pointOf(f, u, v);
  let n = fbm(P, 1 / 70, 4, 11) - 0.5;                       // rolling land -0.5..0.5
  const ridge = 1 - Math.abs(fbm(P, 1 / 110, 3, 29) * 2 - 1);  // ridged mountains 0..1
  let h = BASE_Y + n * 22 + Math.max(0, ridge - 0.72) * 70;
  for (const c of CRATERS[f.i]) {
    const d = Math.hypot(u - c.u, v - c.v) / c.r;
    if (d < 1.25) h += d < 1 ? -((1 - d * d) * (c.r * 0.45)) : Math.max(0, 1.25 - d) * (c.r * 0.25);   // bowl + raised rim
  }
  // the landing field is flat so the pad sits on level ground
  if (f.i === 0) { const d = Math.hypot(u - LANDING[0], v - LANDING[1]); if (d < 24) { const k = Math.min(1, Math.max(0, (d - 10) / 14)); h = BASE_Y + (h - BASE_Y) * sm(k); } }
  return Math.max(SLAB_TOP + 6, Math.min(150, Math.round(h)));
}
export const CORNER_Y = 140;   // the rock spurs in the margin corner squares

// Column description for the generator: { top, sub, surf } = height of the top solid block, block under the surface, block on top.
const SUBS = ["minecraft:red_sandstone", "minecraft:red_sandstone", "minecraft:orange_terracotta", "minecraft:granite", "minecraft:red_sandstone", "minecraft:brown_terracotta"];
export function column(f, u, v) {
  const r = resolve(f, u, v);
  if (r.corner) return { top: CORNER_Y, sub: "minecraft:granite", surf: "minecraft:granite" };
  const g = r.f, top = heightIn(g, r.u, r.v), P = pointOf(g, r.u, r.v);
  const pole = (g.i === 4 || g.i === 5) && Math.hypot(r.u - S / 2, r.v - S / 2) < S * 0.3 + (fbm(P, 1 / 12, 2, 5) - 0.5) * 24;
  const band = Math.floor(top / 4 + fbm(P, 1 / 40, 2, 7) * 3) % SUBS.length;
  const sub = pole ? "minecraft:packed_ice" : SUBS[(band + SUBS.length) % SUBS.length];
  const rock = !pole && fbm(P, 1 / 9, 2, 41) > 0.68;
  return { top, sub, surf: pole ? "minecraft:snow" : rock ? "minecraft:granite" : fbm(P, 1 / 23, 2, 3) > 0.62 ? "minecraft:gravel" : "minecraft:red_sand" };
}
