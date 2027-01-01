// FOR CLAUDE: read ../HANDOFF.md and docs/MARS.md first. MARS GEOMETRY + TERRAIN (2.11.0): pure maths, NO game API (testable in node). Real topography in mars_data.js.
// ONE FLAT CONTINUOUS MAP (owner 2026-12-23: the cube edges were "janky"; "make it flat and continuous ... the least teleports"): an equirectangular map W x HZ blocks. East-west it wraps:
// a MARGIN of identical terrain is built beyond both ends and the player is moved exactly one map width while standing in it, so nothing visibly changes. North and south end in an ice wall.
// Map position (mx, mz) = dimension position minus (X0, Z0). mx grows east (longitude WEST at mx = 0), mz grows south. Every block is a function of longitude / latitude only, so the margins match.
import { HW, HH, RW, RH, H, RIM } from "./mars_data.js";
import { carve } from "./mars_caves.js";
import { carveTubes, tubeOf } from "./mars_tubes.js";
import { growFlora } from "./mars_flora.js";
import { makeForms } from "./mars_forms.js";
import { toTown, toFactory } from "./mars_spots.js";
import { trailAt, bedAt, trodden, marksIn } from "./mars_trails.js";
import { boxes as postBoxes, yard } from "./mars_posts.js";
import { makeDeep, WATER } from "./mars_deep.js";

export const W = 8192, HZ = 4096, X0 = 40960, Z0 = 40960, MARGIN = 384, WEST = 100;   // 22.75 blocks per degree; X0 / Z0 keep clear of older builds and are multiples of 16
// Owner 2026-12-23: keep it low for loading ("lowest naturally generated point not being much over bedrock"): the deepest ground is a few blocks above y 0, vertical scale 10 per km, thin crust.
export const BASE_Y = 96;
export const PER_KM = 10;
export const MIN_TOP = 5;
export const MAX_TOP = 440;
export const MIN_Y = 0;
export const MAX_Y = 511;
export const ICE_WALL = 40;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const NOISE_R = W / (2 * Math.PI);
// noise lives on a cylinder of circumference W, so it has no seam either
export const pointOf = (mx, mz) => { const t = (mx / W) * 2 * Math.PI; return [NOISE_R * Math.cos(t), mz, NOISE_R * Math.sin(t)]; };
export const latLonOf = (mx, mz) => [90 - (clamp(mz, 0, HZ) / HZ) * 180, (((WEST + (mx / W) * 360) % 360) + 360) % 360];
export const place = (lat, lon) => { const mx = ((((lon - WEST) % 360) + 360) % 360 / 360) * W, mz = ((90 - lat) / 180) * HZ; return { mx, mz, x: X0 + mx, z: Z0 + mz }; };
export const inMap = (x, z) => x >= X0 - MARGIN && x < X0 + W + MARGIN && z >= Z0 && z < Z0 + HZ;   // built ground (the margins included)
// past the wrap line: the x one map width away (same ground). undefined while inside the map.
export const SEAM_PAST = 24;
export const wrapX = (x) => (x < X0 - SEAM_PAST ? x + W : x > X0 + W + SEAM_PAST ? x - W : undefined);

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
export const LAND_LAT = -8.5, LAND_LON = 291.25;
export const LANDING = place(LAND_LAT, LAND_LON);
export const LAND_Y = Math.round(BASE_Y + (elevation(LAND_LAT, LAND_LON) / 1000) * PER_KM);
const DARK = [[10, 68, 13], [45, 330, 16], [-30, 150, 22], [-22, 350, 14]];   // the dark basalt regions seen from Earth: Syrtis, Acidalium, Cimmerium, Erythraeum
// the landing with the temple and the land below it, the towns and the menu's sights keep the ground of the real map: 0 there, 1 away from them
const SIGHTS = [[17.2, 226.2], [-10.5, 287], [-42, 70], [85, 280]].map(([a, o]) => place(a, o));
function wild(mx, mz) {
  const dx = Math.abs(mx - LANDING.mx), dz = Math.abs(mz - LANDING.mz - 215); let d = Math.min(Math.max(dx - 200, dz - 380) / 40, (toTown(mx, mz) - 34) / 16, (toFactory(mx, mz) - 4) / 30, (mz - 60) / 40, (HZ - 60 - mz) / 40);
  for (const s of SIGHTS) d = Math.min(d, (Math.hypot(mx - s.mx, mz - s.mz) - 10) / 12); return clamp(d, 0, 1);
}
export const forms = makeForms({ fbm, pointOf, latLonOf, elevation, W, shy: wild, base: (e) => BASE_Y + (e / 1000) * PER_KM, rim: (lat, lon) => smooth(RIM, RW, RH, lat, lon),
  dark: (lat, lon) => { let d = -1; for (const [a, o, r] of DARK) if (Math.abs(lat - a) < r) d = Math.max(d, 1 - degrees(lat, lon, a, o) / r); return d; } });
/** The ground as people find it: nature, and the trails trodden into it (mars_trails.js). */
export function heightIn(mx, mz) {
  const h = natural(mx, mz), t = trailAt(mx, mz); return t ? bedAt(t, h) : h;
}
export function natural(mx, mz) {
  const P = pointOf(mx, mz), [lat, lon] = latLonOf(mx, mz), e = elevation(lat, lon);
  const rough = e > 0 && lat < 20 ? 1 : 0.4;   // southern highlands are rough, northern plains smooth
  let h = BASE_Y + (e / 1000) * PER_KM + (fbm(P, 1 / 24, 3, 11) - 0.5) * (2 + 6 * rough) + craters(P, 0.1 + 0.25 * rough);
  const d = Math.hypot(mx - LANDING.mx, mz - LANDING.mz); if (d < 22) h = LAND_Y + (h - LAND_Y) * sm(clamp((d - 9) / 13, 0, 1));
  return clamp(Math.round(forms.shape(mx, mz, h, e)), MIN_TOP, MAX_TOP);
}

// ---- geology
const VOLCANOES = [[18.65, 226.2, 9], [-8.4, 239.9, 5], [1.5, 247, 4], [11.9, 255.5, 4.5], [25, 147, 6]];   // Olympus, Arsia, Pavonis, Ascraeus, Elysium (lat, lon, radius in degrees)
// 2.41.0 (owner: no "unconformities"): ONE sediment column for the whole planet. Lava and ice only lie on top of it.
const SEDIMENT = ["red_sandstone", "red_terracotta", "orange_terracotta", "hardened_clay", "brown_terracotta", "red_sandstone", "white_terracotta", "red_terracotta", "granite", "orange_terracotta", "hardened_clay", "brown_terracotta"];
const LAVA = ["basalt", "smooth_basalt", "basalt", "blackstone", "basalt"];
const LAVA_FROM = BASE_Y + 50;   // 5 km up: only the big volcanoes' own rock
const ICE = ["packed_ice", "packed_ice", "white_terracotta"];
// What the ground is like at a point: { rock: strata name, surf: top block, under: the 2 blocks below it }
export function ground(mx, mz, slope) {
  const P = pointOf(mx, mz), [lat, lon] = latLonOf(mx, mz), e = elevation(lat, lon), n = fbm(P, 1 / 17, 2, 41), wide = fbm(P, 1 / 90, 3, 7);
  const warped = Math.abs(lat) + (fbm(P, 1 / 60, 3, 5) - 0.5) * 16;
  if (warped > (lat > 0 ? 77 : 80)) return { rock: "ice", surf: "snow", under: "packed_ice" };
  const skin = forms.skin(mx, mz, slope); if (skin && skin.surf) return { rock: "rock", ...skin };
  if (skin) slope = Math.max(slope, 3);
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
// 2.44.0: red weed and red forests (owner 2026-12-28): northern lowlands and deep basins, never the canyons, far from the landing. 0 bare, 1 weed, 2 forest.
export const FAR = 700;
const HELLAS = place(-42, 70);   // the menu's jump lands here: keep it clear
export function redZone(mx, mz) {
  if (mz < 2 || mz > HZ - 2 || Math.hypot(mx - LANDING.mx, mz - LANDING.mz) < FAR || Math.hypot(mx - HELLAS.mx, mz - HELLAS.mz) < 6) return 0;
  const [lat, lon] = latLonOf(mx, mz), e = elevation(lat, lon);
  if (!(e < -3500 || (lat > 30 && e < -2500)) || Math.abs(lat) + (fbm(pointOf(mx, mz), 1 / 60, 3, 5) - 0.5) * 16 > 69) return 0;   // the same ragged line as the ice, 8 degrees before it
  if (lat < 4 && lat > -22 && lon > 255 && lon < 333) return 0;   // Valles Marineris
  const n = fbm(pointOf(mx, mz), 1 / 110, 3, 61);
  return n > 0.52 ? 2 : n > 0.45 ? 1 : 0;
}
export function strata(rock, mx, y, mz, depth = 0) {
  const P = pointOf(mx, mz), k = Math.floor((y + vnoise(P[0] / 140, P[2] / 140, P[1] / 140, 3) * 6) / 6);
  const list = rock === "basalt" && y > LAVA_FROM ? LAVA : rock === "ice" && depth < 10 ? ICE : SEDIMENT;
  return list[((k % list.length) + list.length) % list.length];
}

// merge equal neighbours into boxes (greedy: along x, then z, then y); empties the grid
function merge(grid, H2, slab, x0, z0, ids, boxes) {
  for (let y = 0; y < H2; y++) for (let z = 0; z < 16; z++) for (let x = 0; x < 16; x++) {
    const k = (y * 16 + z) * 16 + x, m = grid[k]; if (!m) continue;
    let x2 = x; while (x2 < 15 && grid[k + x2 + 1 - x] === m) x2++;
    const row = (yy, zz) => { for (let i = x; i <= x2; i++) if (grid[(yy * 16 + zz) * 16 + i] !== m) return false; return true; };
    let z2 = z; while (z2 < 15 && row(y, z2 + 1)) z2++;
    let y2 = y; const slabOk = (yy) => { for (let zz = z; zz <= z2; zz++) if (!row(yy, zz)) return false; return true; };
    while (y2 < H2 - 1 && y2 - y < 127 && slabOk(y2 + 1)) y2++;
    for (let yy = y; yy <= y2; yy++) for (let zz = z; zz <= z2; zz++) grid.fill(0, (yy * 16 + zz) * 16 + x, (yy * 16 + zz) * 16 + x2 + 1);
    boxes.push([x0 + x, slab + y, z0 + z, x0 + x2, slab + y2, z0 + z2, ids[m]]);
  }
}
// 2.79.0: the green underworld and what must stay clear of it and of the lava tubes: the landing, the temple, the land below it, the menu's jump into Hellas
const wrapMx = (mx) => ((mx % W) + W) % W; export const groundAt = (mx, mz) => heightIn(wrapMx(mx), clamp(mz, 0.5, HZ - 0.5)), bareAt = (mx, mz) => natural(wrapMx(mx), clamp(mz, 0.5, HZ - 0.5));
const shy = (mx, mz) => { const dx = Math.abs(mx - LANDING.mx), dz = mz - LANDING.mz - 215, a = Math.max(dx - 190, Math.abs(dz) - 370) / 60, b = (Math.hypot(mx - HELLAS.mx, mz - HELLAS.mz) - 14) / 12, c = Math.min(mz - 40, HZ - 40 - mz) / 40; return clamp(Math.min(a, b, c, (toFactory(mx, mz) - 8) / 60), 0, 1); };
export const deep = makeDeep({ fbm, pointOf, heightAt: bareAt, redZone, shy, wrap: wrapMx });
const shut = (mx, mz) => shy(wrapMx(mx), mz) < 1;
export const tubeAt = (cx, cz) => tubeOf(cx, cz, W / 256, bareAt, deep, shut);   // the lava tube that begins in a 256 x 256 cell, see mars_tubes.js
// ---- one chunk as blocks: fill boxes [[x1,y1,z1,x2,y2,z2,id]] in dimension coordinates, or undefined when the chunk is off the map.
// `extra(x0, z0)` may return more boxes (the alien complex) that are filled AFTER the ground.
// 2.19.0 MINERALS, MARS ONLY (owner 2026-12-25): LARGE coltan veins only in plain terracotta; iron only in red, gold only in white (cream), redstone only in brown. A vein is one blob per cell of space (kept inside its cell, so only one cell has to be looked at), a bit ragged.
const vh = (a, b, c, n) => { let h = Math.imul(a * 374761393 ^ b * 668265263 ^ c * 1274126177 ^ n, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return (h >>> 0) / 4294967296; };
function blob(x, y, z, cell, seed, chance, rMin, rMax, fill) {
  const cx = Math.floor(x / cell), cy = Math.floor(y / cell), cz = Math.floor(z / cell);
  if (vh(cx, cy, cz, seed) >= chance) return undefined;
  const r = rMin + vh(cx, cy, cz, seed + 1) * (rMax - rMin), at = (c, k) => c * cell + r + vh(cx, cy, cz, seed + k) * (cell - 2 * r);
  if (Math.hypot(x + 0.5 - at(cx, 2), y + 0.5 - at(cy, 3), z + 0.5 - at(cz, 4)) > r || vh(x, y, z, seed + 5) >= fill) return undefined;
  return vh(cx, cy, cz, seed + 6);   // which mineral this vein is
}
export const coltanAt = (x, y, z) => blob(x, y, z, 11, 11, 0.4, 3, 4.5, 0.93) !== undefined;
export const oreAt = (x, y, z) => blob(x, y, z, 9, 71, 0.55, 2, 3, 0.95) !== undefined;
export const ORE_OF = { red_terracotta: "qol:red_terracotta_iron_ore", white_terracotta: "qol:white_terracotta_gold_ore", brown_terracotta: "qol:brown_terracotta_redstone_ore" };   // one mineral per colour
// 2.41.0: ores by depth, in the manner of vanilla (my choice of numbers). f = height as a share of the column (0 bottom, 1 surface), so basins and mountains both get every ore.
const tri = (f, peak, half) => Math.max(0, 1 - Math.abs(f - peak) / half);
const DEPTH = {
  coltan: (f) => tri(f, 0.35, 0.5),
  "qol:red_terracotta_iron_ore": (f) => 0.25 + 0.75 * tri(f, 0.55, 0.45),
  "qol:white_terracotta_gold_ore": (f) => tri(f, 0.2, 0.4),
  "qol:brown_terracotta_redstone_ore": (f) => clamp((0.5 - f) / 0.4, 0, 1),
};
// rare in the first blocks under the ground
const buried = (d) => clamp((d - 2) / 14, 0.1, 1);
// the share of veins kept at this height; 1 when the column's top is not given
export function richness(ore, y, top) { return top === undefined ? 1 : DEPTH[ore](clamp(y / top, 0, 1)) * buried(top - y); }
export function mineral(id, x, y, z, top) {
  if (id === "hardened_clay") return coltanAt(x, y, z) && vh(x >> 2, y >> 2, z >> 2, 97) < richness("coltan", y, top) ? "qol:coltan_ore" : id;
  const ore = ORE_OF[id];
  return ore && oreAt(x, y, z) && vh(x >> 2, y >> 2, z >> 2, 98) < richness(ore, y, top) ? ore : id;
}
// the floor of the world: solid at y 0, ragged in small patches up to y 2 (block by block as in the overworld costs too many fill commands)
export const bedrockAt = (x, y, z) => y === 0 || (y < 3 && vh(x >> 2, y, z >> 2, 41) < (y === 1 ? 0.5 : 0.2));
export function chunkBoxes(cx, cz, extra) {
  const x0 = cx * 16, z0 = cz * 16;
  if (!inMap(x0 + 8, z0 + 8)) return undefined;
  const mx0 = x0 - X0, mz0 = z0 - Z0;
  const built = extra ? extra(x0, z0) : [], town = built.length > 0;
  const hs = [];   // 18 x 18 heights, one column around the chunk
  for (let i = -1; i <= 16; i++) for (let j = -1; j <= 16; j++) hs.push(heightIn(mx0 + i + 0.5, clamp(mz0 + j + 0.5, 0.5, HZ - 0.5)));
  const top = (i, j) => hs[(i + 1) * 18 + j + 1], slab = MIN_Y;   // the ground goes all the way down (2.41.0): no void under it
  const cols = [];
  for (let z = 0; z < 16; z++) for (let x = 0; x < 16; x++) {
    const mx = mx0 + x + 0.5, mz = mz0 + z + 0.5, wall = mz < 2 || mz > HZ - 2, t = top(x, z) + (wall ? ICE_WALL : 0);
    const slope = Math.max(Math.abs(top(x - 1, z) - top(x, z)), Math.abs(top(x + 1, z) - top(x, z)), Math.abs(top(x, z - 1) - top(x, z)), Math.abs(top(x, z + 1) - top(x, z)));
    const g = ground(mx, mz, slope), way = wall ? undefined : trailAt(mx, mz), on = way && way.e <= (way.w > 1 ? 0.5 : 0.3), lot = !wall && yard(mx, mz);
    if (on) { const was = g.surf ?? strata(g.rock, mx, t, mz), n = fbm(pointOf(mx, mz), 1 / 5, 2, 83), q = trodden(way, clamp((n - 0.5) * 1.9 + 0.5, 0, 1), was); g.surf = q ?? was; g.under ??= strata(g.rock, mx, t - 1, mz); }
    const red = !on && !lot && g.surf && g.rock !== "ice" && slope < 3 ? redZone(mx0 + x, mz0 + z) : 0;
    cols.push({ x, z, mx, mz, t, wall, bottom: slab, g, red, on, lot, green: red && deep.above(mx0 + x, mz0 + z) });
  }
  const yHi = Math.max(...cols.map((c) => c.t)), H2 = yHi - slab + 1;
  const ids = [""], idx = new Map(), grid = new Uint8Array(256 * H2);
  const num = (id) => { let n = idx.get(id); if (n === undefined) { n = ids.push(id) - 1; idx.set(id, n); } return n; };
  for (const c of cols) {
    const x = x0 + c.x, z = z0 + c.z;
    for (let y = slab; y <= c.t; y++) {
      const d = c.t - y;
      let id = c.wall ? "packed_ice" : d === 0 && c.g.surf ? (c.green ? "moss_block" : c.red ? "crimson_nylium" : c.g.surf) : d > 0 && d < 3 && c.g.under ? c.g.under : strata(c.g.rock, c.mx, y, c.mz, d);
      if (bedrockAt(Math.floor((c.mx + W) % W), y, z)) id = "bedrock";
      else if (!c.wall) id = mineral(id, Math.floor((c.mx + W) % W), y, Math.floor(c.mz), c.t);   // wrapped, so the two margins match
      grid[((y - slab) * 16 + c.z) * 16 + c.x] = num(id);
    }
  }
  const boxes = [];
  merge(grid, H2, slab, x0, z0, ids, boxes);
  // caves: cut as air afterwards, which costs far fewer commands than splitting the ground around them
  const air = new Uint8Array(256 * H2);
  const keep = Math.hypot(mx0 + 8 - LANDING.mx, mz0 + 8 - LANDING.mz - 95) < 160 || (Math.abs(mx0 + 8 - LANDING.mx) < 136 && mz0 + 8 - LANDING.mz > 200 && mz0 + 8 - LANDING.mz < 536) || toFactory(mx0 + 8, mz0 + 8) < 12;   // the landing, the temple, the land below it and the factory stay whole
  if (!keep) carve(mx0, mz0, W / 64, (mx, mz) => heightIn((mx + W) % W, clamp(mz, 0.5, HZ - 0.5)), (i, y, k, opens) => {
    const c = cols[k * 16 + i]; if ((c.on || c.lot) && c.t - y < 8) return;          // the way holds: no cave opens in it
    if (y <= WATER + 3 && deep.net(c.mx, c.mz) > -0.6) return;   // no worm under or beside the lakes of the deep
    if (c.wall || y > c.t || bedrockAt(Math.floor((c.mx + W) % W), y, z0 + k)) return;
    const near = c.t - y < 6;
    if (near && !opens && c.g.surf) return;   // only cliffs (no loose surface) and the rare opening reach daylight
    for (let yy = y; yy <= (near ? c.t : y); yy++) air[((yy - slab) * 16 + k) * 16 + i] = 1;   // near the top the cap goes too, so no sand hangs
  });
  merge(air.slice(), H2, slab, x0, z0, ["", "air"], boxes);   // a copy: what is dug is asked again below
  // the green underworld, then the lava tubes that lead down to it, both over the caves
  const low = new Uint8Array(256 * H2), names = [""], at = (i, y, k) => ((y - slab) * 16 + k) * 16 + i, num2 = (id) => { let n = names.indexOf(id); if (n < 0) n = names.push(id) - 1; return n; };
  const inside = (i, y, k) => y >= 3 && y <= cols[k * 16 + i].t - (cols[k * 16 + i].on || cols[k * 16 + i].lot ? 7 : 0) && !cols[k * 16 + i].wall, dug = new Uint8Array(256 * H2);
  if (!keep) deep.carve(mx0, mz0, town, (i, y, k, id) => { if (inside(i, y, k)) { low[at(i, y, k)] = num2(id); dug[at(i, y, k)] = 1; } });
  if (!keep) carveTubes(mx0, mz0, W / 256, bareAt, (i, k) => (cols[k * 16 + i].wall ? 0 : cols[k * 16 + i].t), (i) => wrapMx(mx0 + i), deep, shut, town, (i, y, k, id, lining, force) => {
    if (!inside(i, y, k)) return; const n = at(i, y, k); if ((dug[n] && !force) || (lining && (air[n] || low[n]))) return;   // the deep comes first; linings never close a cave
    low[n] = num2(id);
  });
  merge(low.slice(), H2, slab, x0, z0, names, boxes);
  if (!town) {   // no plants in a chunk that holds a town or the Tomb
    const H3 = H2 + 44, flora = new Uint8Array(256 * H3), kinds = [""];
    growFlora(mx0, mz0, W, (mx, mz) => heightIn(mx + 0.5, clamp(mz + 0.5, 0.5, HZ - 0.5)), redZone,
      (i, k) => { const c = cols[k * 16 + i]; return c.red && !c.green && !air[at(i, c.t, k)] && !low[at(i, c.t, k)] ? c.t : undefined; },
      (i, y, k, id) => {
        const c = cols[k * 16 + i]; if (c.wall || y <= c.t || (c.on && y <= c.t + 4) || (c.lot && y <= c.t + 9) || y - slab >= H3) return;
        let n = kinds.indexOf(id); if (n < 0) n = kinds.push(id) - 1;
        flora[((y - slab) * 16 + k) * 16 + i] = n;
      });
    for (const c of cols) if (c.green && !air[at(c.x, c.t, c.z)] && !low[at(c.x, c.t, c.z)]) {   // where the green has come up
      const q = vh(Math.floor(c.mx + W) % W, Math.floor(c.mz), 5, 77), n = q < 0.16 ? "short_grass" : q < 0.24 ? "fern" : q < 0.34 ? "moss_carpet" : q < 0.36 ? "azalea" : q < 0.37 ? "flowering_azalea" : ""; if (!n) continue;
      let m = kinds.indexOf(n); if (m < 0) m = kinds.push(n) - 1; const f = ((c.t + 1 - slab) * 16 + c.z) * 16 + c.x; if (!flora[f]) flora[f] = m;
    }
    if (cols.some((c) => c.red)) deep.growAbove(mx0, mz0, (i, y, k, id) => { const c = cols[k * 16 + i]; if (c.wall || y <= c.t || (c.on && y <= c.t + 4) || (c.lot && y <= c.t + 9) || y - slab >= H3) return; let n = kinds.indexOf(id); if (n < 0) n = kinds.push(id) - 1; flora[((y - slab) * 16 + k) * 16 + i] = n; });
    forms.furnish(mx0, mz0, groundAt, (x, y, z) => strata("rock", wrapMx(x) + 0.5, y, z + 0.5), (i, y, k, id) => { const c = cols[k * 16 + i]; if (c.wall || y <= c.t || (c.on && y <= c.t + 4) || (c.lot && y <= c.t + 9) || y - slab >= H3 || low[at(i, c.t, k)]) return; let n = kinds.indexOf(id); if (n < 0) n = kinds.push(id) - 1; flora[((y - slab) * 16 + k) * 16 + i] = n; });
    merge(flora, H3, slab, x0, z0, kinds, boxes);
  }
  for (const [i, k] of built.length ? [] : marksIn(mx0, mz0)) { const c = cols[k * 16 + i], x = x0 + i, z = z0 + k; if (c.wall || low[at(i, c.t, k)] || air[at(i, c.t, k)]) continue; boxes.push([x, c.t + 1, z, x, c.t + 2, z, "iron_bars"], [x, c.t + 3, z, x, c.t + 3, z, "verdant_froglight"]); }
  if (!town) postBoxes(mx0, mz0, groundAt, (i, y1, y2, k, id) => boxes.push([x0 + i, y1, z0 + k, x0 + i, y2, z0 + k, id]));
  boxes.push(...built);
  return { boxes, x0, z0 };
}
