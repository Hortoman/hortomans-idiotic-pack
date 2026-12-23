// FOR CLAUDE: read ../HANDOFF.md and docs/MARS.md first. MARS GEOMETRY + TERRAIN (2.10.0): pure maths, NO game API (testable in node). Real topography in mars_data.js.
// The planet is a CUBE: six square faces of S x S blocks, each a separate slab floating in one void dimension, so every edge is a SHEER DROP and every corner is a real corner.
// The outer columns of a face go WALL blocks down and are painted with the NEIGHBOUR face's surface, so looking over the edge shows the next face falling away.
// Face frame: N outward normal, U = dimension +x, V = U x N = dimension +z, so U x V = -N for every face (crossing an edge is a yaw turn only).
// Local (u, v) in 0..S. P = N*S/2 + (u - S/2) U + (v - S/2) V is the point on the cube; its direction gives latitude and longitude (face 0 looks at longitude L0, +Y = north).
import { HW, HH, RW, RH, H, RIM } from "./mars_data.js";

export const S = 2048, PITCH = S + 512, ORIGIN = 10240, L0 = 280;   // ORIGIN keeps clear of the flat Mars 2.9.0 built near 0,0. S and ORIGIN are multiples of 16.
export const BASE_Y = 128, PER_KM = 12, MIN_TOP = 16, MAX_TOP = 440, WALL = 160, CRUST = 16, MIN_Y = 0, MAX_Y = 511, INSET = 2.5;
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const neg = (a) => [-a[0], -a[1], -a[2]];
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const DEFS = [["front", [0, 0, 1], [1, 0, 0]], ["right", [1, 0, 0], [0, 0, -1]], ["back", [0, 0, -1], [-1, 0, 0]], ["left", [-1, 0, 0], [0, 0, 1]], ["north pole", [0, 1, 0], [1, 0, 0]], ["south pole", [0, -1, 0], [1, 0, 0]]];
export const FACES = DEFS.map(([name, N, U], i) => ({ i, name, N, U, V: cross(U, N), ox: ORIGIN + (i % 3) * PITCH, oz: ORIGIN + Math.floor(i / 3) * PITCH }));

export const pointOf = (f, u, v) => add(add(mul(f.N, S / 2), mul(f.U, u - S / 2)), mul(f.V, v - S / 2));
const faceByNormal = (n) => FACES.find((f) => f.N[0] === n[0] && f.N[1] === n[1] && f.N[2] === n[2]);
export const localOf = (g, P) => [dot(P, g.U) + S / 2, dot(P, g.V) + S / 2];

// A point d blocks beyond an edge of f = the point d blocks inside the neighbour face. Beyond two edges at once = a corner: nothing.
export function resolve(f, u, v) {
  const inU = u >= 0 && u <= S, inV = v >= 0 && v <= S;
  if (inU && inV) return { f, u, v, d: 0 };
  if (!inU && !inV) return { corner: true };
  const dir = !inU ? (u > S ? f.U : neg(f.U)) : (v > S ? f.V : neg(f.V));
  const d = !inU ? (u > S ? u - S : -u) : (v > S ? v - S : -v);
  const g = faceByNormal(dir), along = !inU ? f.V : f.U;
  const P = add(add(mul(dir, S / 2), mul(f.N, S / 2 - d)), mul(along, (!inU ? v : u) - S / 2));
  const [lu, lv] = localOf(g, P);
  return { f: g, u: lu, v: lv, d, via: f };
}
export const toWorld = (f, u, v) => [f.ox + u, f.oz + v];
export const FALL_ZONE = 200;   // how far outside its square a point still belongs to a face
export function faceAt(x, z) {
  for (const f of FACES) { const u = x - f.ox, v = z - f.oz; if (u >= -FALL_ZONE && u <= S + FALL_ZONE && v >= -FALL_ZONE && v <= S + FALL_ZONE) return { f, u, v }; }
  return undefined;
}
// Beyond an edge: where on the neighbour face, and the view turned. undefined while on the face. Over a corner, the edge he is further past wins.
export function crossing(x, z, yaw) {
  const at = faceAt(x, z); if (!at) return undefined;
  const { f, u, v } = at;
  const ou = u > S ? u - S : u < 0 ? -u : 0, ov = v > S ? v - S : v < 0 ? -v : 0;
  if (!ou && !ov) return undefined;
  const useU = ou >= ov;
  const edge = useU ? (u > S ? f.U : neg(f.U)) : (v > S ? f.V : neg(f.V));
  const r = resolve(f, useU ? (u > S ? S + INSET : -INSET) : clamp(u, INSET, S - INSET), useU ? clamp(v, INSET, S - INSET) : (v > S ? S + INSET : -INSET));
  const rad = (yaw * Math.PI) / 180, t = add(mul(f.U, -Math.sin(rad)), mul(f.V, Math.cos(rad)));
  const out = dot(t, edge), tc = add(add(t, neg(mul(edge, out))), mul(neg(f.N), out));   // the outward part now points into the neighbour
  return { to: r.f, x: r.f.ox + r.u, z: r.f.oz + r.v, yaw: (Math.atan2(-dot(tc, r.f.U), dot(tc, r.f.V)) * 180) / Math.PI, via: f };
}

// ---- real data
const CODE = new Int16Array(128).fill(0); "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/".split("").forEach((c, i) => { CODE[c.charCodeAt(0)] = i; });
const sample = (str, w, h, x, y) => { const xi = ((x % w) + w) % w, yi = clamp(y, 0, h - 1), k = (yi * w + xi) * 2; return (CODE[str.charCodeAt(k)] * 64 + CODE[str.charCodeAt(k + 1)]) * 8 - 8500; };
const cr = (a, b, c, d, t) => b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)));
function smooth(str, w, h, lat, lon) {
  const x = (lon / 360) * w - 0.5, y = ((90 - lat) / 180) * h - 0.5, xi = Math.floor(x), yi = Math.floor(y), tx = x - xi, ty = y - yi, row = [0, 0, 0, 0];
  for (let j = 0; j < 4; j++) row[j] = cr(sample(str, w, h, xi - 1, yi + j - 1), sample(str, w, h, xi, yi + j - 1), sample(str, w, h, xi + 1, yi + j - 1), sample(str, w, h, xi + 2, yi + j - 1), tx);
  return cr(row[0], row[1], row[2], row[3], ty);
}
export const elevation = (lat, lon) => smooth(H, HW, HH, lat, lon);   // metres
export function latLon(P) { const r = Math.hypot(P[0], P[1], P[2]); return [(Math.asin(P[1] / r) * 180) / Math.PI, (L0 + (Math.atan2(P[0], P[2]) * 180) / Math.PI + 720) % 360]; }
// latitude, longitude -> face point
export function place(lat, lon) {
  const la = (lat * Math.PI) / 180, lo = ((lon - L0) * Math.PI) / 180, d = [Math.cos(la) * Math.sin(lo), Math.sin(la), Math.cos(la) * Math.cos(lo)];
  const f = FACES.reduce((a, b) => (dot(d, b.N) > dot(d, a.N) ? b : a)), q = mul(d, S / 2 / dot(d, f.N)), [u, v] = localOf(f, q);
  return { f, u, v, x: f.ox + u, z: f.oz + v };
}
const degrees = (lat, lon, la2, lo2) => { const k = Math.PI / 180, c = Math.sin(lat * k) * Math.sin(la2 * k) + Math.cos(lat * k) * Math.cos(la2 * k) * Math.cos((lon - lo2) * k); return Math.acos(clamp(c, -1, 1)) / k; };

// ---- noise (deterministic, integer hash)
function hash3(x, y, z, seed) { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 2147483647) ^ Math.imul(seed, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16; return (h >>> 0) / 4294967296; }
const sm = (t) => t * t * (3 - 2 * t);
function vnoise(x, y, z, seed) {
  const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z), xf = sm(x - xi), yf = sm(y - yi), zf = sm(z - zi);
  const c = (a, b, d) => hash3(xi + a, yi + b, zi + d, seed), l = (p, q, t) => p + (q - p) * t;
  return l(l(l(c(0, 0, 0), c(1, 0, 0), xf), l(c(0, 1, 0), c(1, 1, 0), xf), yf), l(l(c(0, 0, 1), c(1, 0, 1), xf), l(c(0, 1, 1), c(1, 1, 1), xf), yf), zf);
}
export function fbm(P, scale, octaves, seed) { let a = 1, f = scale, s = 0, n = 0; for (let o = 0; o < octaves; o++) { s += a * vnoise(P[0] * f + 100, P[1] * f + 100, P[2] * f + 100, seed + o); n += a; a *= 0.5; f *= 2; } return s / n; }
// small impact craters (the data only shows the big ones): one candidate per 40-block cell of space. Returns the height change.
const CELL = 40;
function craters(P, chance) {
  const c = [Math.floor(P[0] / CELL), Math.floor(P[1] / CELL), Math.floor(P[2] / CELL)];
  let h = 0;
  for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++) {
    const x = c[0] + dx, y = c[1] + dy, z = c[2] + dz;
    if (hash3(x, y, z, 501) > chance) continue;
    const r = 4 + hash3(x, y, z, 502) ** 2 * 14, d = Math.hypot(P[0] - (x + hash3(x, y, z, 503)) * CELL, P[1] - (y + hash3(x, y, z, 504)) * CELL, P[2] - (z + hash3(x, y, z, 505)) * CELL) / r;
    if (d < 1.4) h += d < 1 ? -(1 - d * d) * r * 0.35 + d * d * d * r * 0.12 : ((1.4 - d) / 0.4) * r * 0.12;
  }
  return h;
}

// ---- the landing field: a flat shelf on the rim of Melas Chasma (Valles Marineris), found by make_mars_data.py
export const LANDING = place(-8.5, 291.25);
const LAND_Y = Math.round(BASE_Y + (elevation(-8.5, 291.25) / 1000) * PER_KM);
export function heightIn(f, u, v) {
  const P = pointOf(f, u, v), [lat, lon] = latLon(P), e = elevation(lat, lon);
  const rough = e > 0 && lat < 20 ? 1 : 0.4;   // southern highlands are rough, northern plains smooth
  let h = BASE_Y + (e / 1000) * PER_KM + (fbm(P, 1 / 24, 3, 11) - 0.5) * (2 + 6 * rough) + craters(P, 0.1 + 0.25 * rough);
  if (f.i === LANDING.f.i) { const d = Math.hypot(u - LANDING.u, v - LANDING.v); if (d < 22) h = LAND_Y + (h - LAND_Y) * sm(clamp((d - 9) / 13, 0, 1)); }
  return clamp(Math.round(h), MIN_TOP, MAX_TOP);
}

// ---- geology
const VOLCANOES = [[18.65, 226.2, 9], [-8.4, 239.9, 5], [1.5, 247, 4], [11.9, 255.5, 4.5], [25, 147, 6]];   // Olympus, Arsia, Pavonis, Ascraeus, Elysium (lat, lon, radius in degrees)
const DARK = [[10, 68, 13], [45, 330, 16], [-30, 150, 22], [-22, 350, 14]];   // the dark basalt regions seen from Earth: Syrtis, Acidalium, Cimmerium, Erythraeum
const STRATA = {
  canyon: ["red_sandstone", "red_sandstone", "orange_terracotta", "hardened_clay", "red_terracotta", "red_sandstone", "white_terracotta", "brown_terracotta", "orange_terracotta", "red_terracotta"],
  rock: ["red_sandstone", "red_sandstone", "granite", "hardened_clay", "red_sandstone", "brown_terracotta"],
  basalt: ["basalt", "smooth_basalt", "brown_terracotta", "blackstone", "basalt"],
  ice: ["packed_ice", "packed_ice", "white_terracotta"],
};
// What the ground is like at a point: { rock: strata name, surf: top block, under: the 2 blocks below it }
export function ground(f, u, v, slope) {
  const P = pointOf(f, u, v), [lat, lon] = latLon(P), e = elevation(lat, lon), n = fbm(P, 1 / 17, 2, 41), wide = fbm(P, 1 / 90, 3, 7);
  const warped = Math.abs(lat) + (fbm(P, 1 / 60, 3, 5) - 0.5) * 16;
  if (warped > (lat > 0 ? 77 : 80)) return { rock: "ice", surf: "snow", under: "packed_ice" };
  const canyon = lat < 4 && lat > -22 && lon > 255 && lon < 333 && smooth(RIM, RW, RH, lat, lon) - e > 1500;
  const volcano = e > 5000 && VOLCANOES.some(([a, o, r]) => degrees(lat, lon, a, o) < r);
  const rock = canyon ? "canyon" : volcano ? "basalt" : "rock";
  if (slope >= 3) return { rock: slope >= 5 && !volcano ? "canyon" : rock };   // cliffs show the layers
  if (volcano) return e > 18500 ? { rock, surf: "blackstone", under: "basalt" } : { rock, surf: n > 0.62 ? "smooth_basalt" : n < 0.34 ? "basalt" : "brown_terracotta", under: "basalt" };
  if (canyon) return { rock, surf: wide > 0.62 && n > 0.45 ? "white_terracotta" : n > 0.68 ? "gravel" : "red_sand", under: "red_sandstone" };
  if (DARK.some(([a, o, r]) => degrees(lat, lon, a, o) < r + (wide - 0.5) * 18)) return { rock: "basalt", surf: n > 0.72 ? "gravel" : n < 0.24 ? "tuff" : "brown_terracotta", under: "brown_terracotta" };
  if (e < -3500) return { rock, surf: n > 0.78 ? "smooth_sandstone" : wide > 0.55 ? "orange_terracotta" : "red_sand", under: "red_sandstone" };   // deep basins: pale settled dust
  if (e < -1500 && lat > 0) return { rock, surf: wide > 0.6 ? "hardened_clay" : "red_sand", under: "red_sandstone" };   // northern plains
  if (e > 6000) return { rock, surf: wide > 0.55 ? "orange_terracotta" : "red_sand", under: "red_sandstone" };   // high bright dust (Tharsis)
  return { rock, surf: n > 0.7 ? "granite" : wide > 0.6 ? "smooth_red_sandstone" : "red_sand", under: "red_sandstone" };
}
export function strata(rock, x, y, z) { const list = STRATA[rock], k = Math.floor((y + vnoise(x / 70, 0, z / 70, 3) * 6) / 5); return list[((k % list.length) + list.length) % list.length]; }

// ---- one chunk as blocks. Returns { boxes: [[x1,y1,z1,x2,y2,z2,id]], x0, z0 } or undefined when the chunk is not on a face.
export function chunkBoxes(cx, cz) {
  const x0 = cx * 16, z0 = cz * 16, at = faceAt(x0 + 8, z0 + 8);
  if (!at || at.u < 0 || at.u > S || at.v < 0 || at.v > S) return undefined;
  const f = at.f, u0 = x0 - f.ox, v0 = z0 - f.oz;
  const hs = [];   // 18 x 18 heights, one column around the chunk
  for (let i = -1; i <= 16; i++) for (let j = -1; j <= 16; j++) hs.push(heightIn(f, clamp(u0 + i + 0.5, 0.5, S - 0.5), clamp(v0 + j + 0.5, 0.5, S - 0.5)));
  const top = (i, j) => hs[(i + 1) * 18 + j + 1], slab = Math.max(1, Math.min(...hs) - CRUST);
  const cols = [];
  for (let z = 0; z < 16; z++) for (let x = 0; x < 16; x++) {
    const u = u0 + x + 0.5, v = v0 + z + 0.5, t = top(x, z), edge = Math.min(u, S - u, v, S - v) < 2;
    const slope = Math.max(Math.abs(top(x - 1, z) - t), Math.abs(top(x + 1, z) - t), Math.abs(top(x, z - 1) - t), Math.abs(top(x, z + 1) - t));
    cols.push({ x, z, u, v, t, edge, slope, bottom: edge ? Math.max(1, Math.min(t - WALL, slab)) : slab, g: ground(f, u, v, slope) });
  }
  const yLo = Math.min(...cols.map((c) => c.bottom)), yHi = Math.max(...cols.map((c) => c.t)), H2 = yHi - yLo + 1;
  const ids = [""], idx = new Map(), grid = new Uint8Array(256 * H2);
  const num = (id) => { let n = idx.get(id); if (n === undefined) { n = ids.push(id) - 1; idx.set(id, n); } return n; };
  for (const c of cols) {
    const x = x0 + c.x, z = z0 + c.z, pad = f.i === LANDING.f.i && Math.max(Math.abs(x - Math.floor(LANDING.x)), Math.abs(z - Math.floor(LANDING.z))) <= 2;
    for (let y = c.bottom; y <= c.t; y++) {
      const d = c.t - y;
      let id = d === 0 && c.g.surf ? c.g.surf : d > 0 && d < 3 && c.g.under ? c.g.under : strata(c.g.rock, x, y, z);
      if (c.edge && d >= 4) {   // the cliff: the neighbour face's surface, d blocks in from the edge
        const eu = Math.min(c.u, S - c.u), ev = Math.min(c.v, S - c.v);
        const r = eu < ev ? resolve(f, c.u < S / 2 ? -d : S + d, c.v) : resolve(f, c.u, c.v < S / 2 ? -d : S + d);
        if (!r.corner) { const g = ground(r.f, r.u, r.v, 0); id = g.surf ?? id; }
      }
      if (y === c.bottom && (id === "red_sand" || id === "gravel")) id = "red_sandstone";   // nothing that falls at the bottom
      if (pad && d === 0) id = Math.max(Math.abs(x - Math.floor(LANDING.x)), Math.abs(z - Math.floor(LANDING.z))) <= 1 ? "gold_block" : "quartz_block";
      grid[((y - yLo) * 16 + c.z) * 16 + c.x] = num(id);
    }
  }
  // merge equal neighbours into boxes (greedy: along x, then z, then y)
  const boxes = [];
  for (let y = 0; y < H2; y++) for (let z = 0; z < 16; z++) for (let x = 0; x < 16; x++) {
    const k = (y * 16 + z) * 16 + x, m = grid[k]; if (!m) continue;
    let x2 = x; while (x2 < 15 && grid[k + x2 + 1 - x] === m) x2++;
    const row = (yy, zz) => { for (let i = x; i <= x2; i++) if (grid[(yy * 16 + zz) * 16 + i] !== m) return false; return true; };
    let z2 = z; while (z2 < 15 && row(y, z2 + 1)) z2++;
    let y2 = y; const slabOk = (yy) => { for (let zz = z; zz <= z2; zz++) if (!row(yy, zz)) return false; return true; };
    while (y2 < H2 - 1 && y2 - y < 127 && slabOk(y2 + 1)) y2++;
    for (let yy = y; yy <= y2; yy++) for (let zz = z; zz <= z2; zz++) grid.fill(0, (yy * 16 + zz) * 16 + x, (yy * 16 + zz) * 16 + x2 + 1);
    boxes.push([x0 + x, yLo + y, z0 + z, x0 + x2, yLo + y2, z0 + z2, ids[m]]);
  }
  return { boxes, x0, z0, f };
}
