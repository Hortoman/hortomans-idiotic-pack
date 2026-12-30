// THE SEWER OF THE ZOO (T40.13, his design 2026-12-30): from the lake to the river in the north-west. "Both entrances would be underwater (a cave in the lake and the sinkhole where the river ends)
// and somewhere inside it it opens to a huge tunnel ... big enough to carry both water and air". Pure: no game. Written cell by cell into a grid, then merged into fills.
// It runs north to south past the safari, x -128 in the middle. Under the west wing's corridor there is only the plain vault, whose crown stays below y 59: the wing may grow over it for ever.
// The round hall with its light shaft stands north of that corridor (HALL). Its water stands at WATER; both caves reach it below that line, so nothing can run out.
import { FLOOR as F } from "./zoo_land.js";
const BANK = 39;
export const AXIS = -128;
export const LONG = 60;
export const WATER = 38;
export const HALL = -38;
export const SINK = { x: AXIS, z: -84, r: 7.5 };                                  // where the river ends
const SPRING = 45, R = 11, ROUND = 17, CROWN = 14;                                // the vault and the round hall in the middle
export const CAVES = [[[-107, 57, 70], [-117, 52, 69], [-126, 42, 67], [AXIS, 35, 60]], [[AXIS, 56, -84], [AXIS + 2, 47, -80], [AXIS - 1, 39, -71], [AXIS, 35, -60]]];
const X0 = AXIS - 20, X1 = AXIS + 23, Y0 = 26, Y1 = F, Z0 = -90, Z1 = 78, NX = X1 - X0 + 1, NY = Y1 - Y0 + 1, NZ = Z1 - Z0 + 1;
const hash = (x, y, z) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const stair = (b, to, up) => `${b}_stairs ["weirdo_direction"=${{ "+x": 0, "-x": 1, "+z": 2, "-z": 3 }[to]},"upside_down_bit"=${up}]`, slab = (b, top) => `${b}_slab ["minecraft:vertical_half"="${top ? "top" : "bottom"}"]`;
const LAMP = 'lantern ["hanging"=true]', leafy = 'azalea_leaves ["persistent_bit"=true]';
/** Blocks from the middle line of a cave. */
function toCave(x, y, z) { let best = 99; for (const c of CAVES) for (let i = 1; i < c.length; i++) { const [ax, ay, az] = c[i - 1], b = c[i], u = b[0] - ax, v = b[1] - ay, w = b[2] - az, t = Math.max(0, Math.min(1, ((x - ax) * u + (y - ay) * v + (z - az) * w) / (u * u + v * v + w * w))); best = Math.min(best, Math.hypot(x - ax - t * u, y - ay - t * v, z - az - t * w)); } return best; }
/** How wide the hall is at a height, to each side. */
const half = (y) => (y <= SPRING ? R : Math.sqrt(Math.max(0, (R + 0.5) ** 2 - (y - SPRING) ** 2)));
const round = (y) => (y <= SPRING - 1 ? ROUND : y > SPRING - 1 + CROWN - 1 ? 0 : ROUND * Math.sqrt(1 - ((y - SPRING + 1) / CROWN) ** 2));
const NEAR = []; for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) for (let c = -2; c <= 2; c++) if ((a || b || c) && Math.abs(a) + Math.abs(b) + Math.abs(c) <= 3) NEAR.push([a, b, c]);
NEAR.sort((p, q) => q[0] ** 2 + q[1] ** 2 + q[2] ** 2 - p[0] ** 2 - p[1] ** 2 - p[2] ** 2);
export const hollow = (v, y, z) => (Math.abs(z) <= LONG && Math.abs(v) <= half(y) && y <= SPRING + R) || Math.hypot(v, z - HALL) <= round(y);

let made;
/** The fills, worked out once. A generator: it stops for breath, a phone needs seconds for this. */
export function* sewer(lakeAt) {
  if (made) return made;
  const grid = new Uint8Array(NX * NY * NZ), ids = [""], num = (t) => { let k = ids.indexOf(t); if (k < 0) k = ids.push(t) - 1; return k; };
  const at = (v, y, z) => (y - Y0) * NX * NZ + (z - Z0) * NX + v + AXIS - X0, put = (v, y, z, t) => { const x = v + AXIS; if (x >= X0 && x <= X1 && y >= Y0 && y <= Y1 && z >= Z0 && z <= Z1) grid[at(v, y, z)] = num(t); }, get = (v, y, z) => ids[grid[at(v, y, z)]];
  const free = (v, y, z) => get(v, y, z) === "air";
  // stone by height: moss where it is wet, plain above, cracked anywhere, dark in the crown
  const brick = (v, y, z) => { const q = hash(v >> 1, y >> 1, z >> 1), wet = (44 - y) / 7 + (hash(v >> 2, y >> 2, z >> 2) - 0.5) * 0.9; return wet > 0.6 ? (q < 0.65 ? "mossy_stone_bricks" : q < 0.85 ? "mossy_cobblestone" : "stone_bricks") : y > 53 && q < 0.75 ? "deepslate_bricks" : q < 0.14 ? "cracked_stone_bricks" : q < 0.2 ? "cobblestone" : "stone_bricks"; };
  const wetAt = (v, z) => (Math.abs(z) <= LONG && Math.abs(v) <= 5) || Math.hypot(v, z - HALL) <= 10.4;
  for (let z = -LONG - 3; z <= LONG + 3; z++, (yield)) for (let v = -20; v <= 20; v++) for (let y = 29; y <= 59; y++) {
    if (hollow(v, y, z) && y >= 32) { if (y <= WATER && wetAt(v, z)) { put(v, y, z, "water"); continue; } if (y > BANK || (y > WATER && wetAt(v, z))) { put(v, y, z, "air"); continue; } }
    const shell = NEAR.some(([a, b, c]) => y + b >= 31 && hollow(v + a, y + b, z + c));
    if (shell) put(v, y, z, y <= 31 ? (hash(v, 1, z) < 0.3 ? "gravel" : hash(v, 1, z) < 0.4 ? "clay" : "stone_bricks") : brick(v, y, z));
  }
  yield; for (let z = -LONG; z <= LONG; z += 6) put(0, 31, z, "sea_lantern");
  // the banks: a paved walk, its gutter, the edge
  for (let z = -LONG; z <= LONG; z++) for (let v = -R; v <= R; v++) { const a = Math.abs(v), r = Math.hypot(v, z - HALL); if (wetAt(v, z)) continue; const edge = a === 6 && r > 11 || r > 10.4 && r < 11.5; put(v, BANK, z, edge ? "polished_andesite" : a === 10 && r > 17 ? "deepslate_tiles" : hash(v, 2, z) < 0.2 ? "cracked_stone_bricks" : hash(v, 2, z) < 0.42 ? "mossy_stone_bricks" : hash(v, 2, z) < 0.5 ? "andesite" : "stone_bricks"); }
  // ---- ribs: a pier with foot and capital on either side, and an arch drawn in half blocks, so that slabs and stairs round it off
  const ring = (y0, r0, r1, z, block, only) => { for (let v = -R - 1; v <= R + 1; v++) for (let y = y0; y <= y0 + R + 1; y++) { if (only && !only(v, y)) continue; const q = [];
    for (const i of [0, 1]) for (const j of [0, 1]) { const d = Math.hypot(v - 0.25 + i * 0.5, y - y0 - 0.25 + j * 0.5); if (d >= r0 && d <= r1) q.push([i, j]); }
    if (!q.length || !free(v, y, z)) continue; const flat = q.every((c) => c[1] === q[0][1]), up = q.every((c) => c[0] === q[0][0]);
    if (q.length === 4 || (q.length === 2 && up)) put(v, y, z, block + "s"); else if (q.length === 3) { const miss = [[0, 0], [0, 1], [1, 0], [1, 1]].find((m) => !q.some((c) => c[0] === m[0] && c[1] === m[1])); put(v, y, z, stair(block, miss[0] ? "-x" : "+x", miss[1] === 0)); } else if (q.length === 1 || flat) put(v, y, z, slab(block, q[0][1] === 1)); } };
  const RIBS = [-58, -18, -8, 2, 12, 22, 32, 42, 52];
  for (const z of RIBS) {
    for (const s of [-1, 1]) { const to = s > 0 ? "+x" : "-x", away = s > 0 ? "-x" : "+x";
      for (let y = 40; y <= 44; y++) { put(s * 11, y, z, "deepslate_bricks"); put(s * 10, y, z, y === 42 ? "chiseled_stone_bricks" : "deepslate_bricks"); }
      put(s * 9, 40, z, stair("deepslate_brick", to, false)); for (const e of [-1, 1]) if (Math.abs(z + e) <= LONG) { put(s * 11, 40, z + e, "polished_deepslate"); put(s * 10, 40, z + e, stair("deepslate_brick", e > 0 ? "-z" : "+z", false)); put(s * 11, 44, z + e, stair("deepslate_brick", e > 0 ? "-z" : "+z", true)); }
      put(s * 9, 45, z, stair("deepslate_brick", to, true)); put(s * 10, 45, z, "polished_deepslate"); put(s * 11, 45, z, "polished_deepslate"); put(s * 9, 44, z, LAMP); void away; }
    ring(SPRING, 9.6, 11.8, z, "deepslate_brick", (v, y) => y > SPRING); for (const e of [-1, 1]) if (Math.abs(z + e) <= LONG) ring(SPRING, 10.6, 11.8, z + e, "stone_brick", (v, y) => y > SPRING + 1);
    put(0, SPRING + 10, z, "chiseled_stone_bricks"); yield;
  }
  // ---- between the ribs: each side of each bay is something else, never the same twice in a row
  const bays = [-13, -3, 7, 17, 27, 37, 47];
  bays.forEach((z, i) => { for (const s of [-1, 1]) { const kind = i + (s > 0 ? 2 : 0);
    if (kind % 4 === 0) {                                                       // an outfall: a round drain behind bars, stained below
      for (let y = 40; y <= 46; y++) for (let a = -3; a <= 3; a++) { const d = Math.hypot(y - 43, a); if (d <= 3.4) for (let v = 12; v <= 17; v++) if (d > 2.4) put(s * v, y, z + a, v === 12 ? "polished_deepslate" : "stone_bricks"); else put(s * v, y, z + a, v === 12 ? "iron_bars" : v === 17 ? "black_concrete" : "air"); }
      for (let y = 40; y <= 40; y++) for (let a = -1; a <= 1; a++) { put(s * 11, y, z + a, stair("mossy_stone_brick", s > 0 ? "+x" : "-x", false)); put(s * 10, BANK, z + a, "moss_block"); put(s * 9, BANK, z + a, a ? "moss_block" : "waxed_oxidized_copper_grate"); }
    } else if (kind % 4 === 1) {                                                // pipes with a valve and a gauge
      for (const a of [-2, 2]) { for (let y = 40; y <= 48; y++) if (hollow(s * 11, y, z)) put(s * 11, y, z + a, y % 4 === 0 ? "waxed_weathered_copper" : "waxed_oxidized_cut_copper"); }
      for (let a = -1; a <= 1; a++) put(s * 11, 43, z + a, a ? "waxed_oxidized_cut_copper" : "waxed_weathered_copper"); put(s * 10, 43, z, `grindstone ["attachment"="side","direction"=${s > 0 ? 1 : 3}]`); put(s * 11, 40, z, "barrel"); put(s * 11, 41, z, "iron_bars");
    } else if (kind % 4 === 2) {                                                // a workmen's niche under a round arch
      for (let a = -3; a <= 3; a++) for (let y = 40; y <= 46; y++) { const open = Math.abs(a) <= 2 && (y <= 43 || Math.hypot(a, y - 43) <= 2.6); for (let v = 12; v <= 14; v++) if (open) put(s * v, y, z + a, "air"); else if (v === 12 && Math.hypot(a, Math.max(0, y - 43)) <= 3.7) put(s * v, y, z + a, "chiseled_stone_bricks"); else put(s * v, y, z + a, "stone_bricks"); }
      for (let a = -3; a <= 3; a++) for (let y = 39; y <= 47; y++) put(s * 15, y, z + a, "stone_bricks"); for (let a = -2; a <= 2; a++) for (let v = 12; v <= 14; v++) put(s * v, BANK, z + a, "spruce_planks");
      put(s * 14, 40, z - 2, "barrel"); put(s * 14, 41, z - 2, "barrel"); put(s * 14, 40, z - 1, "barrel"); put(s * 14, 40, z + 2, "crafting_table"); put(s * 14, 42, z + 1, slab("spruce", true)); put(s * 14, 42, z + 2, slab("spruce", true)); put(s * 14, 45, z, LAMP); put(s * 14, 44, z - 2, "web");
    } else {                                                                    // the wall has given way
      for (let a = -3; a <= 3; a++) for (let y = 40; y <= 48; y++) for (let v = 12; v <= 14; v++) if (Math.hypot(a, (y - 43) * 0.7, (v - 11) * 1.4) + hash(a, y, v + i) < 3.6) put(s * v, y, z + a, y > 40 + (v - 11) * 1.5 ? "air" : "cobblestone"); 
      for (let a = -4; a <= 4; a++) for (let y = 38; y <= 50; y++) for (let v = 12; v <= 16; v++) if (get(s * v, y, z + a) !== "air" && [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]].some(([p, q, o]) => Math.abs(s * v + p) >= 12 && free(s * v + p, y + q, z + a + o))) put(s * v, y, z + a, hash(v, y, a) < 0.5 ? "dirt_with_roots" : hash(v, y, a) < 0.75 ? "cobblestone" : "coarse_dirt");
      for (let v = 8; v <= 11; v++) for (let a = -2; a <= 2; a++) if (hash(v, i, a) < (v - 6) / 6) { put(s * v, 40, z + a, hash(v, a, 9) < 0.5 ? "cobblestone" : "mossy_cobblestone"); if (v > 9 && hash(v, a, 11) < 0.5) put(s * v, 41, z + a, slab("cobblestone", false)); }
    } } });
  // a main of copper runs the whole length, high on the east side; a thin one on the west
  for (let z = -LONG; z <= LONG; z++) if (Math.abs(z - HALL) > 17) for (const [v, y] of [[11, 47], [10, 48], [-11, 47]]) if (free(v, y, z)) put(v, y, z, (z + 60) % 10 === 7 ? "waxed_weathered_copper" : "waxed_oxidized_cut_copper");
  // lamps on chains down the middle, roots and webs in the crown, moss on the walks
  for (const z of bays) { for (let y = SPRING + R; y > SPRING + 6; y--) put(0, y, z, "iron_chain"); put(0, SPRING + 6, z, LAMP); }
  for (let z = -LONG; z <= LONG; z++) for (let v = -17; v <= 17; v++) { for (let y = 57; y > 47; y--) if (free(v, y, z)) { if (/bricks|cobble/.test(get(v, y + 1, z) ?? "") && hash(v, 5, z) < 0.025) put(v, y, z, "hanging_roots"); break; }
    if (free(v, 40, z) && !wetAt(v, z) && /stone|andesite|cobble/.test(get(v, BANK, z))) { const q = hash(v, 6, z); if (q < 0.09) put(v, 40, z, "moss_carpet"); else if (q < 0.1 && Math.abs(v) > 9) put(v, 40, z, leafy); } }
  // the railing, with gaps; stone posts
  for (let z = -LONG; z <= LONG; z++) for (const v of [-6, 6]) if (Math.hypot(v, z - HALL) > 12 && (free(v, 40, z) || get(v, 40, z) === "moss_carpet")) { if (z % 5 === 0) put(v, 40, z, "stone_brick_wall"); else if (hash(v, 7, z >> 1) > 0.22) put(v, 40, z, "iron_bars"); }
  // two bridges, humped, high enough for a rider below
  for (const c of [-3, 37]) for (let z = c - 1; z <= c + 1; z++) for (const s of [-1, 1]) {
    const to = s > 0 ? "-x" : "+x"; put(s * 8, 40, z, stair("stone_brick", to, false)); put(s * 7, 40, z, "stone_bricks"); put(s * 7, 41, z, stair("stone_brick", to, false)); put(s * 6, 40, z, "stone_bricks"); put(s * 6, 41, z, "stone_bricks"); put(s * 5, 40, z, stair("stone_brick", s > 0 ? "+x" : "-x", true));
    for (let v = 0; v <= 5; v++) put(s * v, 41, z, v === 0 && z === c ? "chiseled_stone_bricks" : z === c ? "polished_andesite" : "stone_bricks"); if (z !== c) for (let v = 0; v <= 7; v++) put(s * v, v === 7 ? 42 : 42, z, v === 7 ? "air" : v % 3 === 0 ? "stone_brick_wall" : "iron_bars");
  }
  // ---- the round hall: eight piers, ribs that meet under a grating, a ring of lamps, the great valve in its pool
  yield; for (let y = 40; y <= SPRING + CROWN - 2; y++, (yield)) for (let v = -18; v <= 18; v++) for (let z = -18; z <= 18; z++) { if (!free(v, y, z + HALL)) continue; const r = Math.hypot(v, z), a = Math.atan2(z, v), k = Math.round((a - Math.PI / 8) / (Math.PI / 4)) * (Math.PI / 4) + Math.PI / 8, off = Math.abs(Math.sin(a - k)) * r, wall = round(y) - r;
    if (r > 3 && off < 0.85 && wall < 1.7) put(v, y, z + HALL, y === 40 || y === 45 ? "polished_deepslate" : "deepslate_bricks"); else if (y === 46 && wall < 1.2 && Math.hypot(v, z) > 12) put(v, y, z + HALL, slab("deepslate_tile", false)); }
  for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4 + Math.PI / 8, v = Math.round(Math.cos(a) * 14.4), z = Math.round(Math.sin(a) * 14.4); if (free(v, 46, z + HALL)) { put(v, 46, z + HALL, slab("deepslate_tile", true)); put(v, 45, z + HALL, LAMP); } }
  for (let y = 50; y <= 58; y++) for (const [v, z] of [[3, 0], [-3, 0], [0, 3], [0, -3]]) if (free(v, y, z + HALL)) put(v, y, z + HALL, "iron_chain");
  for (let v = -3; v <= 3; v++) for (let z = -3; z <= 3; z++) { const r = Math.hypot(v, z); if (r > 2.4 && r < 3.7) { put(v, 49, z + HALL, "waxed_oxidized_cut_copper"); if ((v + z) % 2) put(v, 48, z + HALL, LAMP); } }
  for (let y = 32; y <= 43; y++) for (let v = -2; v <= 2; v++) for (let z = -2; z <= 2; z++) { const r = Math.hypot(v, z); if (r < 1.5 && y < 43 || r < 2.3 && (y < 34 || y === 40)) put(v, y, z + HALL, y === 40 ? "waxed_weathered_copper" : r > 0.5 && y > 40 ? "waxed_oxidized_copper_grate" : "waxed_oxidized_cut_copper"); }
  for (const [v, z] of [[1, 0], [-1, 0], [0, 1], [0, -1], [2, 0], [-2, 0], [0, 2], [0, -2]]) put(v, 43, z + HALL, "iron_bars"); put(0, 43, HALL, "waxed_weathered_copper"); put(0, 44, HALL, 'lightning_rod ["facing_direction"=1]');
  // the light shaft up to a grating in the grass
  for (let y = SPRING + CROWN - 2; y <= F; y++) for (let v = -2; v <= 2; v++) for (let z = -2; z <= 2; z++) { const m = Math.max(Math.abs(v), Math.abs(z)); put(v, y, z + HALL, m === 2 ? (y === F ? "polished_andesite" : "stone_bricks") : y === F ? "waxed_oxidized_copper_grate" : "air"); }
  // ---- the two caves, full of water, and the great arches they come out under
  for (let x = X0; x <= X1; x++, (yield)) for (let y = 30; y <= F - 3; y++) for (let z = Z0; z <= Z1; z++) { const v = x - AXIS; if (Math.abs(z) <= LONG && hollow(v, y, z)) continue; if (Math.abs(z) < LONG - 6) continue; const d = toCave(x, y, z) + (hash(x >> 1, y >> 1, z >> 1) - 0.5) * 1.1, inWall = Math.abs(z) <= LONG + 3;
    if (y <= (inWall ? WATER : F - 3) && d < 3.4) put(v, y, z, "water"); else if (d < 5 && !get(v, y, z) && y < F - 6 && !(z > 40 ? y > F - 1 - lakeAt(x, z) * 0.9 : Math.hypot(v, z - SINK.z) < SINK.r + 1.5 && y > 50)) put(v, y, z, hash(x >> 1, y >> 1, z >> 1) < 0.3 ? "mossy_cobblestone" : hash(x, y, z) < 0.018 ? "sea_lantern" : "stone"); }
  for (const s of [-1, 1]) { const w = s * (LONG + 1); for (let v = -9; v <= 9; v++) for (let y = 40; y <= 52; y++) { const d = Math.hypot(v, y - 41); if (d >= 6.6 && d <= 8.4) put(v, y, w - s, d < 7.5 ? "polished_deepslate" : "stone_bricks"); else if (d < 6.6) { put(v, y, w, y === 40 ? "stone_bricks" : (v + 20) % 3 === 0 ? "deepslate_bricks" : "iron_bars"); put(v, y, w + s, "black_concrete"); } } put(0, 48, w - s, "chiseled_stone_bricks"); }
  // cells that touch and are alike become one fill
  const out = [], L = NX * NZ;
  for (let y = 0; y < NY; y++, (yield)) for (let z = 0; z < NZ; z++) for (let x = 0; x < NX; x++) { const t = grid[y * L + z * NX + x]; if (!t) continue; let x2 = x; while (x2 < NX - 1 && grid[y * L + z * NX + x2 + 1] === t) x2++;
    const row = (a, b) => { for (let i = x; i <= x2; i++) if (grid[a * L + b * NX + i] !== t) return false; return true; }; let z2 = z; while (z2 < NZ - 1 && row(y, z2 + 1)) z2++; let y2 = y; more: while (y2 < NY - 1) { for (let b = z; b <= z2; b++) if (!row(y2 + 1, b)) break more; y2++; }
    for (let a = y; a <= y2; a++) for (let b = z; b <= z2; b++) grid.fill(0, a * L + b * NX + x, a * L + b * NX + x2 + 1); out.push([X0 + x, Y0 + y, Z0 + z, X0 + x2, Y0 + y2, Z0 + z2, ids[t]]); }
  return (made = out);
}
