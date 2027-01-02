// The land the map has seen. Scripts can only ask about land that is loaded, a few chunks round the player, and the map forgot
// the rest after half a minute: far zooms and a map that is moved would show almost nothing, and never where somebody came from.
// So one note is kept for every 4 x 4 blocks: what the ground is, how high, water and how deep, and a tree over it.
// In memory only, until the world is closed. Nothing here is guessed: a place nobody has been near stays unknown.
import { system } from "@minecraft/server";
import { MAT_BASE } from "./map_atlas.js";
import { lookOf } from "./map_relief.js";
import { materialCode } from "./map_colors.js";

const CELL = 4, SIDE = 16, REGION = CELL * SIDE;       // 64 x 64 blocks in one region: 1.5 KB
const CAP = 1500;                                      // regions: 2,400 x 2,400 blocks of land, 2.3 MB
const AGAIN = 6000;                                    // a chunk is looked at again after five minutes
const REACH = 10, CHECKS = 8;                          // chunks round the player; how many of them one tick asks about
const MATS = Object.keys(MAT_BASE), MAT_NO = new Map(MATS.map((m, i) => [m, i]));
const LEAVES = MATS.filter((m) => m.startsWith("leaves"));
const BUILT = /^(wood_|roof_|cobble$|metal$)/;

const lands = new Map();                               // dimension id -> Map(region key -> { cells, at })
let regions = 0, changes = 0;
/** Goes up when something on the map changes, so that a finished picture knows it is old. */
export const memoryRevision = () => changes;
export const memorySize = () => regions;

const key = (a, b) => (a + 0x100000) * 0x200000 + (b + 0x100000);
const cellNo = (v) => Math.floor((v + 1) / CELL);      // the cell of 4k holds the blocks 4k-1 to 4k+2, like the map's own lattice
function regionAt(dimId, i, j, make) {
  let land = lands.get(dimId);
  if (!land) { if (!make) return undefined; lands.set(dimId, land = new Map()); }
  const k = key(i >> 4, j >> 4);
  let r = land.get(k);
  if (!r && make) {
    if (regions >= CAP) { const [old] = land.size ? land.keys() : []; if (old !== undefined) { land.delete(old); regions--; } }
    land.set(k, r = { cells: new Int32Array(SIDE * SIDE), inks: new Uint16Array(SIDE * SIDE), at: new Int32Array(16).fill(-AGAIN) });
    regions++;
  }
  return r;
}

// The sharp map's share of a note: what the ground is (ink and hint), the ink of the leaves over it, and whether both were ever asked.
const packInk = (code, leaf) => (code === undefined ? 0 : code & 511 | ((leaf ?? 0) & 63) << 9 | 32768);
const pack = (s, leaf) => 1 | (MAT_NO.get(s.mat) ?? 0) << 1 | (s.water ? 128 : 0) | Math.min(7, Math.max(0, (s.depth || 1) - 1)) << 8 |
  (leaf ? LEAVES.indexOf(leaf) + 1 : 0) << 11 | Math.max(0, Math.min(1023, s.y + 128)) << 15;
// The same note gives the same object: a picture compares them by what they are, and nothing is made anew for each cell.
const notes = new Map();
function read(n, inks) {
  const key = n + inks * 4294967296;
  let s = notes.get(key);
  if (!s) {
    const mat = MATS[n >> 1 & 63], leaf = LEAVES[(n >> 11 & 15) - 1], y = (n >> 15 & 1023) - 128;
    s = { y, mat, look: lookOf(mat), depth: (n >> 8 & 7) + 1, water: !!(n & 128), tick: 0, mem: true, tree: undefined, code: undefined, wall: 0 };
    const code = inks ? inks & 511 : materialCode(mat);
    s.code = s.water ? code | 512 | Math.min(4, s.depth - 1 >> 1) << 10 : code;
    if (leaf) s.tree = { ...s, y: y + 5, mat: leaf, look: lookOf(leaf), depth: 1, water: false, code: inks ? inks >> 9 & 63 | 5 << 6 : materialCode(leaf) };
    s.rank = mat === "path" ? 5 : BUILT.test(mat) ? 4 : mat === "lava" ? 3 : s.water ? 2 : 0;
    if (notes.size > 20000) notes.clear();
    notes.set(key, s);
  }
  return s;
}

/** What was seen at this block, or null. */
export function recall(dimId, x, z) {
  const i = cellNo(x), j = cellNo(z), r = regionAt(dimId, i, j), at = (j & 15) * SIDE + (i & 15), n = r?.cells[at];
  return n ? read(n, r.inks[at]) : null;
}
/** What one point of the far picture shows: of its four notes the one that helps to find the way (road, house, lava, water), then the trees. */
export function recallFar(dimId, x, z) {
  let best = null, first = null, trees = 0, tree = null;
  for (let b = 0; b < 2; b++) for (let a = 0; a < 2; a++) {
    const s = recall(dimId, x + a * CELL, z + b * CELL);
    if (!s) continue;
    first ??= s;
    if (s.tree || s.look.leaves) { trees++; tree ??= s.tree ?? s; }
    if (s.rank && (!best || s.rank > best.rank)) best = s;
  }
  return best ?? (trees > 1 ? tree : first);
}
/** Is anything known in this rectangle of blocks? */
export function knownIn(dimId, x0, z0, x1, z1) {
  const land = lands.get(dimId);
  if (!land) return false;
  for (let b = Math.floor(z0 / REGION); b <= Math.floor(z1 / REGION); b++) for (let a = Math.floor(x0 / REGION); a <= Math.floor(x1 / REGION); a++) if (land.has(key(a, b))) return true;
  return false;
}
/** A block was changed: its chunk is looked at again soon. */
export function touchLand(dimId, x, z) {
  const r = regionAt(dimId, cellNo(x), cellNo(z));
  if (r) r.at[(z >> 4 & 3) * 4 + (x >> 4 & 3)] = -AGAIN;
}
export function forgetLand() { lands.clear(); regions = 0; changes++; }

const ring = [];
for (let b = -REACH; b <= REACH; b++) for (let a = -REACH; a <= REACH; a++) if (a * a + b * b <= REACH * REACH) ring.push([a, b]);
ring.sort((p, q) => p[0] ** 2 + p[1] ** 2 - q[0] ** 2 - q[1] ** 2);
const walks = new Map();                               // player id -> where the walk over the chunks round them stands
export function memoryForget(id) { walks.delete(id); }

/**
 * Looks at the loaded land round the player, nearest first, with what is left of this tick's reads.
 * look(reader, x, z) gives { s, leaf } or null; loaded(x, z) says whether the chunk of this block may be asked.
 */
export function surveyLand(id, dimId, x, z, rd, reads, look, loaded) {
  const cx = Math.floor(x) >> 4, cz = Math.floor(z) >> 4, tick = system.currentTick;
  let w = walks.get(id);
  if (!w || w.cx !== cx || w.cz !== cz || w.dim !== dimId) walks.set(id, w = { cx, cz, dim: dimId, n: 0, c: 0 });
  const stop = rd.left - Math.min(reads, rd.left);
  for (let asked = 0; asked < CHECKS && rd.left > stop;) {
    const [a, b] = ring[w.n], i0 = (cx + a) * 4, j0 = (cz + b) * 4;
    const slot = ((cz + b) & 3) * 4 + ((cx + a) & 3);
    if (!w.c) {
      asked++;
      const at = regionAt(dimId, i0, j0)?.at[slot];
      if (at !== undefined && tick - at < AGAIN || !loaded(i0 * CELL, j0 * CELL)) { w.n = (w.n + 1) % ring.length; continue; }
    }
    const r = regionAt(dimId, i0, j0, true);
    while (w.c < 16 && rd.left > stop) {
      const i = i0 + (w.c & 3), j = j0 + (w.c >> 2), got = look(rd, i * CELL, j * CELL);
      w.c++;
      if (!got) continue;
      const n = pack(got.s, got.leaf), inks = packInk(got.s.code, got.ink), at = (j & 15) * SIDE + (i & 15);
      if (r.cells[at] !== n || inks && r.inks[at] !== inks) { r.cells[at] = n; if (inks) r.inks[at] = inks; changes++; }
    }
    if (w.c < 16) return;
    r.at[slot] = tick; w.c = 0; w.n = (w.n + 1) % ring.length;
  }
}
