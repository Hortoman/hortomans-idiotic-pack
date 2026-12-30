// The land of the zoo's island (T40.7, his order 2026-12-30): hills, a mountain, a lake, woods, a road round it all. Pure: no game.
// WHAT IS SACRED (his word): the museum's corridors stay flat and free to the edge, every amenity keeps its place and its flat ground, and room is kept for what comes.
//   - A corridor holds an avenue only from the wing's far door outwards. A longer wing simply takes ground from its avenue.
//   - PADS: flat ground under the amenities of zoo_land.js. A new amenity needs a line there or, better, a plot.
//   - PLOTS: eight lawns of 40 x 40 beyond the road. A plot's NUMBER has a fixed place: never renumber or move one. Building on it: give it a `use`.
// The land is worked out column by column, one tile at a time (country), so that a phone never has to do all of it at once.
import { FLOOR as F, HALF, LAB, TRACK, DOME } from "./zoo_land.js";
import * as G from "./marsgeo.js";
import { sewer, SINK } from "./zoo_sewer.js";

const TILE = 64;
/** How high the endless land of Mars is at a place of the zoo: the island rises to meet it. */
// ONE BEDROCK FOR ALL (his order): every land's bedrock lies at BED, and its ground still meets the island at F. Mars can do that because its map is finite: MARS_AT is the place on it
// whose ground is 128 above its bedrock all along the island's edge (searched for: 124 to 133), with the rim of Valles Marineris 10 to 110 blocks past the north edge. Whole chunks.
export const BED = -64;
export const MARS_AT = { x: 4096, z: 2592 };
export const MARS_DY = BED;
export const marsAt = (x, z) => G.heightIn((((MARS_AT.x + x) % G.W) + G.W) % G.W + 0.5, MARS_AT.z + z + 0.5) + MARS_DY;

export const PLOTS = [[152, -76], [157, -142], [152, 37], [37, 152], [-129, 152], [-191, 37], [-191, -76], [-76, -191]].map(([x0, z0], i) => ({ n: i + 1, x0, z0, x1: x0 + 39, z1: z0 + 39, use: undefined }));
const PADS = [[-40, 40, -40, 40], [TRACK.x0 - 3, TRACK.x1 + 3, TRACK.z0 - 3, TRACK.z1 + 3], [38, 96, 83, 124], [LAB.x0 - 3, LAB.x1 + 3, LAB.z0 - 6, LAB.z1 + 3], [40, 122, -68, -31], [48, 121, -83, -69], [33, 43, -104, -92], [32, 42, -124, -104], [-127, -114, -67, -53]];
export const TRAIL = [[-30, -30], [-60, -30], [-60, -54], [-36, -54], [-36, -82], [-74, -82], [-74, -112], [-110, -112], [-110, -34], [-60, -34]];
const STREAMS = [[[86, -73], [120, -73], [134, -84], [158, -93], [184, -90]], [[-72, 118], [-72, 134], [-60, 152], [-70, 172], [-66, 184]]];
/** The river of the north-west: from a spring near the edge to the sinkhole, from there through the sewer to the lake. */
export const RIVER = [[-208, -118], [-188, -107], [-166, -114], [-150, -102], [-138, -97], [SINK.x, SINK.z]];
export const GATES = [["overworld", -1, -1], ["mars", 1, -1], ["nether", -1, 1], ["end", 1, 1]].map(([key, sx, sz]) => ({ key, sx, sz, x: sx * 194, z: sz * 194 }));

const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), sm = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const hash = (x, z, s) => { let h = Math.imul(x, 374761393) ^ Math.imul(z, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
function noise(x, z, s) { const a = Math.floor(x), b = Math.floor(z), u = x - a, v = z - b, p = u * u * (3 - 2 * u), q = v * v * (3 - 2 * v), m = hash(a, b, s), n = hash(a + 1, b, s), o = hash(a, b + 1, s), r = hash(a + 1, b + 1, s); return m + (n - m) * p + (o - m) * q + (m - n - o + r) * p * q; }
const wave = (x, z, size, s) => (noise(x / size, z / size, s) * 4 + noise(x / size * 2, z / size * 2, s + 1) * 2 + noise(x / size * 4, z / size * 4, s + 2)) / 7;
const toRect = (x, z, x0, x1, z0, z1) => Math.max(x0 - x, x - x1, z0 - z, z - z1);
function toLine(x, z, line) { let d = 1e9; for (let i = 1; i < line.length; i++) { const [ax, az] = line[i - 1], [bx, bz] = line[i], t = clamp(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1), e = Math.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)); if (e < d) d = e; } return d; }
/** The road round the island: how far a place is from its middle. */
export function toRoad(x, z) { const a = Math.atan2(z, x), r = (x ** 8 + z ** 8) ** 0.125; return Math.abs(r - 139.5 + 2.5 * Math.cos(4 * a) - Math.sin(5 * a + 1)); }
const inside = (x, z) => { const a = Math.atan2(z, x); return 139.5 - 2.5 * Math.cos(4 * a) + Math.sin(5 * a + 1) - (x ** 8 + z ** 8) ** 0.125; };
/** The lake, south-west: blocks from its shore, inside is positive. It keeps clear of the corridors and the road. */
export function lakeAt(x, z) {
  if (x > -34 || z < 34) return -99;
  const s = (1 - Math.hypot((x + 86) / 50, (z - 82) / 46)) * 44 + (wave(x, z, 30, 71) - 0.5) * 30;
  return Math.min(s, -34 - x, z - 34, inside(x, z) - 8, Math.hypot(x + 102, z - 90) - 7);
}
const streamAt = (x, z) => { let d = 99; if ((x > 80 && z < -66) || (x < -50 && z > 110)) for (const s of STREAMS) { const e = s.at(-1); d = Math.min(d, toLine(x, z, s) - 1.4 - wave(x, z, 9, 73), Math.hypot(x - e[0], z - e[1]) - 6.5 + 3 * wave(x, z, 7, 74)); } if (x < -112 && z < -70 && z > -140) d = Math.min(d, toLine(x, z, RIVER) - 2.2 - 1.6 * wave(x, z, 9, 73)); return d; };
/** The sheer steps in the north-east, for climbing and gliding: where they were, with weathered edges. */
function tier(x, z) {
  let top = 0; const w = (hash(x >> 2, z >> 2, 80) * 4) | 0, stair = z >= -101 && z <= -95 && x < 50;
  for (const [x0, x1, z0, z1, h] of [[44, 122, -120, -84, 8], [58, 106, -120, -94, 16], [74, 94, -120, -102, 24]]) if (x >= x0 + (stair ? 0 : w >> 1) && x <= x1 - (w >> 1) && z >= z0 && z <= z1 + (x >= 80 && x <= 90 ? 0 : hash(x >> 2, h, 81) * 4 | 0)) top = h;
  return top;
}
function mountain(x, z) {
  if (x < 30 || z > -96) return 0;
  const d = Math.hypot((x - 90) / 62, (z + 158) / 50) + (wave(x, z, 34, 82) - 0.5) * 0.9 - Math.max(0, 0.16 - Math.abs(noise(x / 26, z / 26, 84) - 0.5)) * 1.1; if (d >= 1) return 0;
  const b = Math.min(58, 56 * (1 - d) ** 1.05) * sm((-108 - z) / 16), off = wave(x, z, 38, 83) * 26, k = (b + off) % 9;
  return Math.max(0, b - (k < 4 ? k * 0.75 : (9 - k) * 0.6));                         // ledges: a sheer step, then a gentle one
}
const quarter = (x, z) => { const a = x + (wave(x, z, 22, 90) - 0.5) * 26, b = z + (wave(x, z, 22, 91) - 0.5) * 26; return a < 0 ? (b < 0 ? "overworld" : "nether") : b < 0 ? "mars" : "end"; };

/** How far this wing's building and its porch reach: its avenue starts there. */
const doorOf = (p, wing) => (p.ends[wing] ?? 20) + DOME.cap + 2;
const armOf = (x, z) => (Math.abs(x) >= Math.abs(z) ? (x > 0 ? "east" : "west") : z > 0 ? "south" : "north");
/** One column of land: { h: its top, skin, body, water: how deep, tunnel, way, wild: how far into another world's ground } */
export function column(x, z, p) {
  const ax = Math.abs(x), az = Math.abs(z), u = Math.max(ax, az), v = Math.min(ax, az), out = HALF - 1 - u, road = toRoad(x, z), arm = v < 32 ? armOf(x, z) : undefined, door = arm ? doorOf(p, arm) : 0;
  const lake = Math.max(lakeAt(x, z), (SINK.r + wave(x, z, 6, 75) * 2 - 1 - Math.hypot(x - SINK.x, z - SINK.z)) * 2), stream = streamAt(x, z), trail = x < 0 && z < 0 ? toLine(x, z, TRAIL) - 2.2 : 99, spur = v > 126 ? Math.abs(ax - az) * 0.71 : 99;
  let flat = v - 31; for (const r of PADS) flat = Math.min(flat, toRect(x, z, ...r)); for (const q of PLOTS) flat = Math.min(flat, toRect(x, z, q.x0 - 1, q.x1 + 1, q.z0 - 1, q.z1 + 1));
  const plaza = Math.hypot(ax - 194, az - 194); flat = Math.max(0, Math.min(flat, -lake - 8, stream - 1, trail - 1, spur - 3, plaza - 11));
  const q = quarter(x, z), wild = clamp((u - 168) / 46, 0, 1) + (wave(x, z, 16, 92) - 0.5) * 1.1, strange = q !== "overworld" && u > 150 && wild > 0.5 ? q : undefined;
  let m = Math.max(0, (wave(x, z, 46, 60) - 0.4) * ({ overworld: 46, nether: 34, mars: 26, end: 28 })[q]); m = Math.min(m, 17, flat * 0.5);
  const peak = mountain(x, z), step = tier(x, z); if (peak > m) m = Math.min(peak, Math.max(flat, 0) * 1.7);
  if (step) m = Math.max(m, step);
  // the land beside the island: it meets Mars at its height, the others at the floor's
  if (out < 26) { const far = arm && door > HALF - 34; let e = 0; if (x > 0 && z < 0 && !far) e = Math.max(0, marsAt(Math.min(x, HALF), Math.max(z, -HALF)) - F) * sm((v - 2) / 24); m = e + (m - e) * sm(out / 26); }
  if ((m < 11 || peak < m) && !step) m = Math.min(m, Math.max(0, road - 2.6) * 1.3);
  let h = F + Math.round(m), skin, way, water = 0, tunnel = false;
  const tone = wave(x, z, 11, 93), grain = hash(x >> 1, z >> 1, 94), path = grain < 0.1 ? "coarse_dirt" : "grass_path", avenue = arm && u > door && v <= 3;
  if (road <= 2.5) { way = "road"; if (h > F + 6) { tunnel = true; } else skin = v < 32 && v > 3 ? path : path; }
  else if (avenue) { way = "avenue"; skin = v === 3 ? "stone_bricks" : path; }
  else if (arm && u > door - 3 && u <= door && v <= 6) skin = "stone_bricks";
  else if (trail <= -0.8) { way = "trail"; skin = path; }
  else if (spur <= 2.2 && inside(x, z) < 0 && plaza > 8) { way = "spur"; skin = path; }
  else if (plaza <= 8.4) skin = plaza > 7.3 ? { overworld: "mossy_cobblestone", mars: "chiseled_red_sandstone", nether: "polished_blackstone_bricks", end: "purpur_block" }[q] : { overworld: "mossy_stone_bricks", mars: "smooth_red_sandstone", nether: "red_nether_brick", end: "end_bricks" }[q];
  else for (const l of PLOTS) if (toRect(x, z, l.x0 - 1, l.x1 + 1, l.z0 - 1, l.z1 + 1) <= 0) { way = "plot"; skin = toRect(x, z, l.x0, l.x1, l.z0, l.z1) > 0 ? "cobblestone" : "grass_block"; }
  if (lake > 0) { water = clamp(Math.round(lake * 0.9), 1, 13); skin = water < 3 ? (tone > 0.55 ? "gravel" : "sand") : tone > 0.6 ? "clay" : tone > 0.45 ? "sand" : "gravel"; h = F; }
  else if (stream <= 0) { water = way === "road" ? 0 : 2 + Math.min(2, Math.floor(-stream)); skin = way ? "spruce_planks" : tone > 0.5 ? "gravel" : "sand"; h = F; }
  else if (!skin && lake > -3 - 3 * tone) skin = tone > 0.62 ? "mud" : "sand";
  else if (!skin && lake > -7.5 && lake <= -5) { way = "shore"; skin = path; }
  else if (!skin && stream < 1.6 && tone > 0.5) skin = "gravel";
  if (Math.hypot(x + 102, z - 90) < 4.5) { h = F + 1; skin = "grass_block"; }
  const body = strange ? { mars: "red_sandstone", nether: "netherrack", end: "end_stone" }[strange] : undefined;
  if (!skin && strange) skin = strange === "mars" ? (tone > 0.6 ? "hardened_clay" : "red_sand") : strange === "nether" ? (tone > 0.62 ? "crimson_nylium" : tone < 0.36 ? "blackstone" : grain < 0.08 ? "soul_soil" : "netherrack") : tone > 0.72 ? "obsidian" : "end_stone";
  return { h, skin, body, water, tunnel, way, peak, step, flat, q, strange, tone, grain, road, lake, stream, arm, u, v, door };
}
const ROCK = (y, tone) => { const k = (y + Math.floor(tone * 3.5) * 2) % 11; return k < 5 ? "stone" : k < 7 ? "andesite" : k < 10 ? "stone" : "tuff"; };

/** Cells that touch and are alike become one box. Empties the grid. */
function merge(grid, high, y0, tx, tz, ids, out, N = TILE) {
  const L = N * N;
  for (let y = 0; y < high; y++) for (let z = 0; z < N; z++) for (let x = 0; x < N; x++) {
    const k = y * L + z * N + x, t = grid[k]; if (!t) continue;
    let x2 = x; while (x2 < N - 1 && grid[k + x2 + 1 - x] === t) x2++;
    const row = (a, b) => { const s = a * L + b * N; for (let i = x; i <= x2; i++) if (grid[s + i] !== t) return false; return true; };
    let z2 = z; while (z2 < N - 1 && row(y, z2 + 1)) z2++;
    let y2 = y; more: while (y2 < high - 1) { for (let b = z; b <= z2; b++) if (!row(y2 + 1, b)) break more; y2++; }
    for (let a = y; a <= y2; a++) for (let b = z; b <= z2; b++) grid.fill(0, a * L + b * N + x, a * L + b * N + x2 + 1);
    out.push([tx + x, y0 + y, tz + z, tx + x2, y0 + y2, tz + z2, ids[t]]);
  }
}
const leaf = (t) => `${t}_leaves ["persistent_bit"=true]`;
/** Trees that are not boxes: a crown of several clumps, a cone of rings, a slim birch, and what grows in the other lands. */
function tree(box, kind, x, y, z, r) {
  const b = (a0, b0, c0, a1, b1, c1, t) => box(x + a0, y + b0, z + c0, x + a1, y + b1, z + c1, t);
  if (kind === "spruce") {
    const h = 9 + ((r * 6) | 0);
    for (let i = 2, w = 3; i <= h; i++) { const e = i > h - 2 ? 0 : i % 2 ? Math.max(1, Math.round((h - i) * 0.34)) : Math.max(1, Math.round((h - i) * 0.2)); b(-e, i, -Math.max(0, e - 1), e, i, Math.max(0, e - 1), leaf("spruce")); if (e) b(-(e - 1), i, -e, e - 1, i, e, leaf("spruce")); w = e; }
    b(0, h + 1, 0, 0, h + 1, 0, leaf("spruce")); return b(0, 0, 0, 0, h - 1, 0, "spruce_log");
  }
  if (kind === "birch") { const h = 6 + ((r * 3) | 0); b(-1, h - 3, -2, 1, h - 1, 2, leaf("birch")); b(-2, h - 3, -1, 2, h - 1, 1, leaf("birch")); b(-1, h, -1, 1, h, 1, leaf("birch")); b(0, h + 1, 0, 0, h + 1, 0, leaf("birch")); return b(0, 0, 0, 0, h - 1, 0, "birch_log"); }
  if (kind === "oak" || kind === "cherry") {
    const big = r > 0.72, h = big ? 8 : 5 + ((r * 2.8) | 0), L = leaf(kind), clump = (a, c, d, s) => { b(a - s, c, d - s + 1, a + s, c + s - 1, d + s - 1, L); b(a - s + 1, c - 1, d - s, a + s - 1, c + s - 1, d + s, L); b(a - s + 1, c + s, d - s + 1, a + s - 1, c + s, d + s - 1, L); };
    if (!big) { clump(0, h - 1, 0, 2); return b(0, 0, 0, 0, h - 1, 0, `${kind}_log`); }
    const s = r > 0.86 ? 1 : -1; clump(3 * s, h - 3, 1, 2); clump(-2 * s, h - 2, -2, 2); clump(0, h, 1, 3); b(0, h - 3, 0, 0, h - 3, 0, L);
    b(0, 0, 0, 0, h, 0, `${kind}_log`); b(Math.min(0, 2 * s), h - 3, 1, Math.max(0, 2 * s), h - 3, 1, `${kind}_log ["pillar_axis"="x"]`); return b(1, -1, 0, 1, 1, 0, `${kind}_log`);
  }
  if (kind === "nether") { const h = 5 + ((r * 5) | 0), red = r > 0.4, w = red ? "nether_wart_block" : "warped_wart_block"; b(-2, h - 1, -2, 2, h, 2, w); b(-1, h + 1, -1, 1, h + 1, 1, w); b(-2, h - 2, -2, -2, h - 2, 1, w); b(2, h - 3, 0, 2, h - 2, 2, w); b(1, h - 1, 1, 1, h - 1, 1, "shroomlight"); return b(0, 0, 0, 0, h, 0, red ? "crimson_stem" : "warped_stem"); }
  if (kind === "mars") { const s = r > 0.6 ? 2 : 1; b(-s, -1, -s + 1, s, s - 1, s - 1, "red_sandstone"); b(-s + 1, -1, -s, s - 1, s, s, "red_sandstone"); return s > 1 ? b(-1, s, 0, 0, s + 2, 1, "hardened_clay") : 0; }
  const h = 4 + ((r * 7) | 0); b(-1, -1, -1, 1, (h / 2) | 0, 1, "obsidian"); b(-1, 0, 0, 0, h, 0, "obsidian"); if (r > 0.7) b(0, h + 1, 0, 0, h + 1, 0, "end_rod");
}
const FLOWERS = ["poppy", "dandelion", "azure_bluet", "cornflower", "oxeye_daisy"];

/** What lies under the island, down to the bedrock all lands share: solid but for what is dug into it. In cells of 4, so that it stays cheap.
 *  Towards the End, which floats, the island ends in a cliff that draws in with depth. */
function* below(p, tx, tz) {
  const C = 4, N = TILE / C, LOW = BED + 4, H = (F - 4 - LOW) / C, grid = new Uint8Array(N * N * H), ids = ["", "stone", "granite", "andesite", "diorite", "tuff", "deepslate", "gravel", "dirt"], out = [], edge = tx + TILE > HALF - 48 && tz + TILE > 0 || tz + TILE > HALF - 48 && tx + TILE > 0;
  const gone = (x, y, z) => { if (!edge || x < 0 || z < 0) return false; const t = (F - 4 - y), inset = Math.min(44, t * 0.3 + (noise(x / 9 + y * 0.07, z / 9 - y * 0.05, 130) - 0.45) * 20 * Math.min(1, t / 14)); return HALF - x < inset * sm(z / 40) || HALF - z < inset * sm(x / 40); };
  for (let j = 0; j < N; j++) { for (let i = 0; i < N; i++) { const x = tx + i * C + 2, z = tz + j * C + 2;
    for (let k = 0; k < H; k++) { const y = LOW + k * C + 2; if (gone(x, y, z)) continue; const a = noise(x / 13 + y * 0.09, z / 13 + y * 0.05, 131), b = noise(x / 17 - y * 0.06, z / 17 + y * 0.08, 132); grid[(k * N + j) * N + i] = y < 2 + (b - 0.5) * 10 ? (a > 0.8 ? 5 : 6) : a > 0.8 ? 2 : a < 0.18 ? 3 : b > 0.84 ? 4 : b < 0.13 ? (y > 30 ? 8 : 7) : 1; }
    if (gone(x, BED, z)) continue; const up = (hash(x, z, 133) * 4) | 0; yield [x - 2, BED, z - 2, x + 1, BED + up, z + 1, "bedrock"]; if (up < 3) yield [x - 2, BED + up + 1, z - 2, x + 1, BED + 3, z + 1, "deepslate"]; } if (j % 4 === 3) yield; }
  merge(grid, H, 0, 0, 0, ids, out, N); for (const o of out) yield [tx + o[0] * C, LOW + o[1] * C, tz + o[2] * C, tx + o[3] * C + 3, LOW + o[4] * C + 3, tz + o[5] * C + 3, o[6]];
}
/** All land of one tile (its corner as zoo.js counts them), as fills in order. Yields nothing now and then, so that the game can breathe. */
export function* country(p, [tx, tz]) {
  if (tx >= HALF || tz >= HALF || tx + TILE <= -HALF || tz + TILE <= -HALF) return;
  const N = TILE, M = N + 2, cols = new Array(M * M), at = (x, z) => cols[(z - tz + 1) * M + x - tx + 1];
  let top = F, deep = false;
  for (let j = 0; j < M; j++) { for (let i = 0; i < M; i++) { const c = column(tx + i - 1, tz + j - 1, p); cols[j * M + i] = c; if (c.h > top) top = c.h; if (c.water) deep = true; } if (j % 2) yield; }
  yield* below(p, tx, tz); yield;
  yield [tx, F - 4, tz, tx + N - 1, F - 4, tz + N - 1, "stone"]; yield [tx, F - 3, tz, tx + N - 1, F - 1, tz + N - 1, "dirt"]; yield [tx, F, tz, tx + N - 1, F, tz + N - 1, "grass_block"];
  const y0 = deep ? F - 17 : F, high = top - y0 + 1, grid = new Uint8Array(N * N * high), ids = [""], id = (t) => { let k = ids.indexOf(t); if (k < 0) k = ids.push(t) - 1; return k; };
  for (let z = tz; z < tz + N; z++) {
    for (let x = tx; x < tx + N; x++) {
      const c = at(x, z), put = (y, t) => { if (y >= y0) grid[(y - y0) * N * N + (z - tz) * N + x - tx] = id(t); };
      if (c.water) { for (let y = F - c.water - 4; y < F - c.water; y++) put(y, "stone"); put(F - c.water, c.skin === "spruce_planks" ? "gravel" : c.skin); for (let y = F - c.water + 1; y <= F; y++) put(y, "water"); continue; }
      const low = Math.min(at(x - 1, z).h, at(x + 1, z).h, at(x, z - 1).h, at(x, z + 1).h), steep = c.h - low >= 2, rocky = c.body ?? (c.peak > 6 || c.step || steep ? undefined : "dirt");
      for (let y = F; y < c.h; y++) put(y, rocky ?? ROCK(y, c.tone));
      let skin = c.skin ?? "grass_block";
      if (!c.skin && !c.body) skin = steep && c.h - low > 2 ? ROCK(c.h, c.tone) : c.peak > 43 ? "snow" : c.peak > 32 ? (c.grain < 0.5 ? "stone" : "gravel") : c.peak > 20 && c.tone < 0.45 ? "coarse_dirt" : c.q === "overworld" && c.tone > 0.66 ? "podzol" : steep && c.grain < 0.4 ? "coarse_dirt" : "grass_block";
      if (c.tunnel) { for (let y = F + 1; y <= F + 5 - (c.road > 1.6); y++) grid[(y - y0) * N * N + (z - tz) * N + x - tx] = 0; put(F, c.road < 0.75 && !((x + z) % 6) ? "sea_lantern" : c.grain < 0.3 ? "cobblestone" : "stone_bricks"); }
      if (c.h > F || skin !== "grass_block") if (!(c.tunnel && c.h <= F)) put(c.h, skin);
    }
    if (z % 2) yield;
  }
  const out = []; merge(grid, high, y0, tx, tz, ids, out); yield; yield* out;
  // what grows and stands. A tree near a tile's border is written by both tiles, each its own part
  const ops = [], cut = (x0, y1, z0, x1, y2, z1, t) => { const a = Math.max(x0, tx), b = Math.min(x1, tx + N - 1), c = Math.max(z0, tz), d = Math.min(z1, tz + N - 1); if (a <= b && c <= d) ops.push([a, y1, c, b, y2, d, t]); };
  const near = (x, z) => (x >= tx - 1 && x <= tx + N && z >= tz - 1 && z <= tz + N ? at(x, z) : column(x, z, p));
  const GAP = 7;
  for (let gz = Math.floor((tz - 6) / GAP); gz <= (tz + N + 6) / GAP; gz++) { for (let gx = Math.floor((tx - 6) / GAP); gx <= (tx + N + 6) / GAP; gx++) {
    const x = gx * GAP + ((hash(gx, gz, 100) * 5) | 0), z = gz * GAP + ((hash(gx, gz, 101) * 5) | 0), roll = hash(gx, gz, 102), r = hash(gx, gz, 103);
    if (Math.max(Math.abs(x), Math.abs(z)) > HALF - 6 || Math.min(Math.abs(x), Math.abs(z)) < 34) continue;
    const c = near(x, z); if (c.water || c.way || c.skin && !c.strange || c.tunnel || c.flat < 3.5 && !(c.lake > -30 && c.lake < -9) || c.road < 5.5 || c.stream < 4 || c.step || c.peak > 30) continue;
    if (Math.abs(near(x + 1, z).h - c.h) > 1 || Math.abs(near(x, z + 1).h - c.h) > 1 || Math.abs(near(x - 1, z).h - c.h) > 1 || Math.abs(near(x, z - 1).h - c.h) > 1) continue;
    if ([[3, 0], [-3, 0], [0, 3], [0, -3], [2, 2], [-2, 2], [2, -2], [-2, -2], [3, 3], [-3, 3], [3, -3], [-3, -3]].some(([a, b]) => near(x + a, z + b).h > c.h + 2)) continue;      // no crown inside a hillside
    if (PADS.some((q) => toRect(x, z, ...q) < 4) || PLOTS.some((q) => toRect(x, z, q.x0, q.x1, q.z0, q.z1) < 4)) continue;
    const wood = wave(x, z, 40, 104), share = c.strange ? 0.3 : c.q === "overworld" ? (wood > 0.36 ? 0.92 : 0.25) : c.q === "nether" ? 0.5 : c.peak > 2 ? 0.6 : 0.28; if (roll > share) continue;
    const kind = c.strange ?? (c.peak > 2 ? "spruce" : c.q === "overworld" ? (wood > 0.58 ? "spruce" : wood > 0.47 ? "oak" : r > 0.5 ? "birch" : "oak") : c.q === "nether" ? (r > 0.35 ? "oak" : "birch") : c.q === "end" ? "cherry" : "spruce");
    tree(cut, kind, x, c.h + 1, z, hash(gx, gz, 105));
  } yield; }
  for (let gz = Math.floor(tz / 4); gz * 4 < tz + N; gz++) { for (let gx = Math.floor(tx / 4); gx * 4 < tx + N; gx++) {
    const x = gx * 4 + ((hash(gx, gz, 110) * 4) | 0), z = gz * 4 + ((hash(gx, gz, 111) * 4) | 0), r = hash(gx, gz, 112); if (x < tx || x >= tx + N || z < tz || z >= tz + N) continue; const c = at(x, z);
    if (c.water) { if (c.lake > 1 && c.lake < 5 && r < 0.4) ops.unshift([x, F + 1, z, x, F + 1, z, "waterlily"]); continue; }
    if (c.way || c.skin && c.skin !== "grass_block" && !c.strange || c.tunnel || c.h > F + 30 || x > 79 && x < 90 && z > -114 && z < -83 || PADS.some((q) => toRect(x, z, ...q) <= 0) || c.arm && c.u <= c.door + 1) continue;
    const t = c.strange === "nether" ? (r < 0.12 ? "crimson_roots" : r < 0.17 ? "crimson_fungus" : 0) : c.strange === "end" ? 0 : c.strange === "mars" ? (r < 0.1 ? "deadbush" : 0) : r < 0.34 ? "short_grass" : r < 0.4 && c.q === "overworld" ? "fern" : r < 0.5 ? FLOWERS[(wave(x, z, 12, 113) * 5) | 0] : 0;
    if (t && (!c.body && !c.skin && c.h - Math.min(at(x - 1, z).h, at(x + 1, z).h, at(x, z - 1).h, at(x, z + 1).h) < 2 && c.peak < 20 || c.strange)) if (!(c.strange === "nether" && c.skin !== "crimson_nylium") && !(c.strange === "mars" && c.skin === "blackstone")) ops.unshift([x, c.h + 1, z, x, c.h + 1, z, t]);
  } yield; }
  if (tx < -96 && tz < 96 && tz + N > -96) { const far = doorOf(p, "west") > 122; for (const [x, y1, z, x1, y2, z1, t] of yield* sewer()) if (!far || y2 < F - 4) cut(x, y1, z, x1, y2, z1, t); yield; }      // a wing that long stands on the light shaft
  for (const [x, y1, z, x1, y2, z1, t] of furniture(p, near)) cut(x, y1, z, x1, y2, z1, t);
  yield* ops;
}
/** Lamps, trees and beds along the avenues, lamps on the road, the corners of the plots, the jetty, the four gates. */
function furniture(p, col) {
  const ops = [], box = (...o) => ops.push(o), lamp = (x, z, post = "spruce_fence", light = "lantern") => { const h = col(x, z).h; box(x, h + 1, z, x, h + 2, z, post); box(x, h + 3, z, x, h + 3, z, light); };
  const kinds = { east: "oak", west: "oak", north: "spruce", south: "cherry" }, turn = { east: (u, v) => [u, v], west: (u, v) => [-u, -v], south: (u, v) => [-v, u], north: (u, v) => [v, -u] };
  for (const wing of Object.keys(turn)) for (let u = doorOf(p, wing) + 6, i = 0; u < HALF - 8; u += 12, i++) for (const s of [-1, 1]) {
    const put = (a, b) => turn[wing](a, s * b), clearOf = (x, z, d) => toRoad(x, z) > d && !col(x, z).water;
    let [x, z] = put(u, 5); if (clearOf(x, z, 3.5)) lamp(x, z);
    [x, z] = put(u + 6, 13); if (u + 6 < HALF - 6 && clearOf(x, z, 6)) tree(box, kinds[wing], x, col(x, z).h + 1, z, 0.2 + hash(i, s, 120) * 0.45);
    if (i % 2) for (let b = 7; b <= 9; b++) for (const a of [5, 6, 7]) { [x, z] = put(u + a, b); if (clearOf(x, z, 4) && !col(x, z).strange && u + a < HALF - 24) box(x, col(x, z).h + 1, z, x, col(x, z).h + 1, z, a === 6 && b === 8 ? leaf("cherry") : FLOWERS[(i + b) % 5]); }
  }
  for (let k = 0; k < 40; k++) {                                              // the road's lamps, on its outer side
    const a = ((k + 0.5) / 40) * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a); let r = 120; while (r < 220 && (inside(c * r, s * r) > 0 || toRoad(c * r, s * r) < 4)) r += 0.5;
    const x = Math.round(c * r), z = Math.round(s * r), q = col(x, z); if (!q.water && !q.way && q.h < F + 6 && Math.min(Math.abs(x), Math.abs(z)) > 8 && !(q.arm && q.u <= q.door)) lamp(x, z);
  }
  for (const q of PLOTS) if (!q.use) for (const x of [q.x0 - 1, q.x1 + 1]) for (const z of [q.z0 - 1, q.z1 + 1]) { box(x, F + 1, z, x, F + 1, z, "cobblestone_wall"); box(x, F + 2, z, x, F + 2, z, "lantern"); }
  // the jetty of the lake
  box(-50, F + 1, 74, -32, F + 1, 76, "spruce_planks"); for (const x of [-50, -44, -38]) for (const z of [74, 76]) { box(x, F - 6, z, x, F, z, "spruce_log"); box(x, F + 2, z, x, F + 2, z, "spruce_fence"); } box(-50, F + 3, 74, -50, F + 3, 74, "lantern"); box(-31, F + 1, 74, -31, F + 1, 76, 'spruce_stairs ["weirdo_direction"=1,"upside_down_bit"=false]');
  // four gates, one to each land: four piers, a lintel all round, something of that land in the middle
  for (const g of GATES) {
    const [A, B, C, mid] = { overworld: ["mossy_stone_bricks", "stone_bricks", "mossy_cobblestone", 0], mars: ["smooth_red_sandstone", "red_sandstone", "chiseled_red_sandstone", 0], nether: ["polished_blackstone_bricks", "red_nether_brick", "blackstone", 0], end: ["end_bricks", "purpur_block", "purpur_pillar", 0] }[g.key];
    for (const a of [-6, 6]) for (const b of [-6, 6]) { box(g.x + a - 1, F, g.z + b - 1, g.x + a + 1, F + 2, g.z + b + 1, B); box(g.x + a - 1, F + 3, g.z + b, g.x + a + 1, F + 8, g.z + b, A); box(g.x + a, F + 3, g.z + b - 1, g.x + a, F + 8, g.z + b + 1, A); box(g.x + a - 1, F + 9, g.z + b - 1, g.x + a + 1, F + 10, g.z + b + 1, B); box(g.x + a, F + 11, g.z + b, g.x + a, F + 12, g.z + b, C); }
    for (const s of [-6, 6]) { box(g.x - 4, F + 9, g.z + s, g.x + 4, F + 9, g.z + s, C); box(g.x - 2, F + 10, g.z + s, g.x + 2, F + 10, g.z + s, A); box(g.x + s, F + 9, g.z - 4, g.x + s, F + 9, g.z + 4, C); box(g.x + s, F + 10, g.z - 2, g.x + s, F + 10, g.z + 2, A); }
    if (g.key === "overworld") tree(box, "oak", g.x, F + 1, g.z, 0.5);
    else if (g.key === "nether") { box(g.x - 1, F + 1, g.z - 1, g.x + 1, F + 1, g.z + 1, "blackstone"); box(g.x, F + 1, g.z, g.x, F + 2, g.z, "shroomlight"); box(g.x, F + 3, g.z, g.x, F + 5, g.z, "crimson_stem"); }
    else { box(g.x - 1, F + 1, g.z - 1, g.x + 1, F + 1, g.z + 1, C); box(g.x, F + 2, g.z, g.x, F + 5, g.z, g.key === "mars" ? "red_sandstone" : "obsidian"); box(g.x, F + 6, g.z, g.x, F + 6, g.z, g.key === "mars" ? "sea_lantern" : "end_rod"); }
  }
  return ops;
}
/** The whole island's land at once: for tests and pictures, never in the game. */
export function wholeLand(p) {
  const ops = []; for (let x = -HALF; x < HALF; x += TILE) for (let z = -HALF; z < HALF; z += TILE) for (const o of country(p, [x, z])) if (o) ops.push(o);
  return ops;
}
