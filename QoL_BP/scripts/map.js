import { world, system } from "@minecraft/server";
import { getDeath, isPassThrough } from "./util.js";
import { getWaypoint } from "./config.js";
import { signsFor, PANELS, checking, checkSpots, leadOf, homeOf, asksCreatures } from "./map_signs.js";
import { goalIn, placeName } from "./zoo_guide.js";
import { isZoo } from "./zoo_isles.js";
import { nearbyMobs, drawMobIcons, countHostiles } from "./mobs.js";
import { tileFor, RADAR } from "./map_atlas.js";

import { samplePlane, planeReader, resetPlanes, forgetPlane, invalidatePlanes } from "./map_work.js";
import { tileCell, liftAt, lookOf, overlay, setCell } from "./map_relief.js";
import { resolveSurfaceEngine, paintSurface, sharpFor } from "./map_engines.js";
import { Brush } from "./map_ink.js";
import { learn, tintedInk, traceOf } from "./map_colors.js";
import { strideOf, zoomOf, zoomLevel } from "./map_zoom.js";
import { panOf } from "./map_pan.js";
import { recall, recallFar, surveyLand, memoryRevision, memoryForget, touchLand, forgetLand } from "./map_memory.js";

// True-color 10x16 Rei-style tile glyphs in QoL_RP/font/glyph_E2.png (U+E200..U+E2FF).
export const PX = tileFor("stone", 1);
export const SPACER = "";
export const ORE_UP = "▀";
export const ORE_DN = "▄";
export const GLYPH_CROSS = RADAR.cross;
export const GLYPH_SPAWN = RADAR.spawn;
export const GLYPH_DEATH = RADAR.death;
export const GLYPH_WP = RADAR.wp;

export const MINI = [
  { cols: 37, rows: 37, code: "c", name: "Compact 37x37" },
  { cols: 45, rows: 45, code: "m", name: "Medium 45x45" },
  { cols: 55, rows: 55, code: "l", name: "Large 55x55" },
];
export const miniView = (cfg) => MINI[cfg?.mapSize] ?? MINI[0];
// The same windows for the sharp letters, which are square: 2.25 units of the screen each way (hud_gen.py, SHARP). slack: how far the round and the hex window reach past the middle of the last point.
const sharpView = (cols, rows, code, slack, name) => Object.freeze({ cols, rows, code, name, giant: code === "h", sharp: true, geo: Object.freeze({ aspect: 1, circle: slack, hex: slack, unit: 2.25 }) });
export const SHARP_VIEWS = { c: sharpView(31, 31, "c", 0.2, "31x31"), m: sharpView(39, 39, "m", 0.2, "39x39"), l: sharpView(47, 47, "l", -0.24, "47x47"), h: sharpView(89, 55, "h", 0, "89x55") };
/** The window a map of this size is drawn in, with the letters he has chosen. */
export const surfaceView = (cfg, view) => (sharpFor(cfg) ? SHARP_VIEWS[view?.giant ? "h" : (view ?? miniView(cfg)).code] : view ?? miniView(cfg));
export const CORNERS = ["TL", "TR", "BL", "BR"];

// See-through roofs/canopies skipped by surface() so aquariums, glass domes & rooms reveal what is underneath.
export const TRANSPARENT_TOP = /(^|_)(glass|glass_pane)$|^barrier$|^iron_bars$|^chain$/;

// Material mapping for the 42 true-color terrain entries in map_atlas.js (first match wins).
const MAT_RULES = [
  [/lava|magma/, "lava"],
  [/cherry.*leaves|azalea_leaves_flowered/, "leaves_cherry"],
  [/spruce_leaves|pine_leaves/, "leaves_spruce"],
  [/birch_leaves/, "leaves_birch"],
  [/acacia_leaves/, "leaves_acacia"],
  [/jungle_leaves/, "leaves_jungle"],
  [/leaves|vine|lily|fern|bush|mangrove_propagule/, "leaves_oak"],
  [/moss/, "moss"],
  [/podzol/, "podzol"],
  [/mycelium/, "mycelium"],
  [/grass_block|^grass$|^tall_grass$|^short_grass$/, "grass"],
  [/snow|powder_snow/, "snow"],
  [/^(blue_|packed_|frosted_)?ice$/, "ice"],
  [/red_sand/, "red_sand"],
  [/sand|suspicious_sand/, "sand"],
  [/farmland/, "farmland"],
  [/grass_path|dirt_path/, "path"],
  [/mud_brick/, "cobble"],
  [/mud/, "mud"],
  [/clay/, "clay"],
  [/dirt|rooted_dirt/, "dirt"],
  [/stone_brick|polished_tuff/, "cobble"],
  [/red_terracotta|red_concrete|brick|nether_brick|mangrove_planks/, "red_terracotta"],
  [/orange_terracotta|orange_concrete/, "orange_terracotta"],
  [/white_terracotta|white_concrete|calcite|quartz_block|bone_block/, "white_terracotta"],
  [/brown_terracotta|brown_concrete/, "brown_terracotta"],
  [/terracotta|concrete/, "terracotta"],
  [/crimson_(planks|stem|hyphae|nylium|wart)/, "wood_crimson"],
  [/warped_(planks|stem|hyphae|nylium|wart)/, "wood_warped"],
  [/dark_oak|spruce_(planks|log|wood)|log2/, "wood_dark"],
  [/birch_(planks|log|wood)|bamboo/, "wood_birch"],
  [/_log$|_wood$|planks|mangrove_roots|fence|door|chest|barrel|bed$|bookshelf|^(oak|jungle|acacia|mangrove|cherry)_(slab|stairs)$/, "wood_oak"],
  [/red_wool|red_carpet|poppy|red_mushroom_block|red_glazed|roof_red/, "roof_red"],
  [/blue_wool|blue_carpet|light_blue_wool|cyan_wool|roof_blue/, "roof_blue"],
  [/iron_block|anvil|cauldron|hopper|copper_block|gold_block|rail|bell/, "metal"],
  [/deepslate|blackstone|basalt/, "deepslate"],
  [/obsidian|crying_obsidian|respawn_anchor|bedrock/, "obsidian"],
  [/netherrack|soul_sand|soul_soil|nether_wart/, "netherrack"],
  [/end_stone|purpur|chorus/, "end_stone"],
  [/granite/, "granite"],
  [/diorite|andesite_polished/, "diorite"],
  [/gravel|suspicious_gravel/, "gravel"],
  [/cobblestone|mossy_cobble|stone_bricks|tuff|wall$/, "cobble"],
  [/stone|andesite|ore|dripstone/, "stone"],
];
const matCache = new Map();

export function materialOf(id) {
  let m = matCache.get(id);
  if (m === undefined) {
    const short = String(id ?? "").replace("minecraft:", "");
    const hit = MAT_RULES.find((r) => r[0].test(short));
    m = hit ? hit[1] : "stone";
    matCache.set(id, m);
  }
  return m;
}

// Legacy 4-tier water colour code kept for sidemap.js / external callers.
export function waterShade(depth) {
  return depth <= 2 ? "§b" : depth <= 4 ? "§s" : depth <= 7 ? "§9" : "§1";
}

const PLANT = /^(short_grass|tall_grass|tallgrass|fern|large_fern|deadbush)$/;
function isSkippableTop(typeId) {
  const short = String(typeId ?? "").replace("minecraft:", "");
  return isPassThrough(typeId) || TRANSPARENT_TOP.test(short) || PLANT.test(short);
}

// One native read (typeId) decides everything the surface probe asks about a block.
const OPEN = 0, SOLID = 1, WATER = 2, LAVA = 3;
const kinds = new Map();
function kindOf(id) {
  let k = kinds.get(id);
  if (!k) {
    const short = String(id ?? "").replace("minecraft:", "");
    const mat = materialOf(id);
    k = {
      k: /^(air|cave_air|void_air)$/.test(short) || isSkippableTop(id) ? OPEN : /lava/.test(short) ? LAVA :
        /^(flowing_)?water$|kelp|seagrass|bubble_column/.test(short) ? WATER : SOLID,
      mat,
      look: lookOf(mat),
      leaves: /leaves/.test(short),
      // Something that lies on the ground and has a colour of its own on the map (snow, moss, dyed carpet, bushes).
      cover: MAT_RULES.some((r) => r[0].test(short)),
      wet: /coral|sea_pickle/.test(short),
      turf: short === "moss_block",
      masonry: /terracotta|sandstone|brick|concrete/.test(short),
      short, trunk: /(_log|_wood|_stem)$/.test(short), trace: traceOf(short), code: undefined, hint: 0, tint: undefined, inked: undefined,
    };
    kinds.set(id, k);
  }
  return k;
}
// For the sharp letters a kind also has its ink. The climate gives grass and leaves another one every few blocks: such a kind has a twin for each ink.
let inking = false, crowns = null;
const tints = new Map();
function kindAt(rd, b, x, z) {
  const k = kindOf(b.typeId);
  if (!inking || k.k === OPEN && !k.trace) return k;
  if (k.code === undefined) learn(k, k.short, b);
  if (!k.tint) return k;
  const key = `${rd.id}${k.tint}${x >> 2},${z >> 2}`;
  let ink = tints.get(key);
  if (ink === undefined) {
    rd.left--;
    ink = tintedInk(b) ?? k.code & 63;
    if (tints.size > 20000) tints.clear();
    tints.set(key, ink);
  }
  k.inked ??= new Map();
  let twin = k.inked.get(ink);
  if (!twin) k.inked.set(ink, twin = { ...k, code: k.code & ~63 | ink });
  return twin;
}
const readKind = (rd, x, y, z) => {
  const b = rd.at(x, y, z);
  if (!b) throw UNLOADED;
  return inking ? kindAt(rd, b, x, z) : kindOf(b.typeId);
};
const UNLOADED = new Error("unloaded");

const record = (k, y, depth, water, code = k.code) => ({ y, mat: k.mat, look: k.look, depth, water, tick: system.currentTick, code: code === undefined || !water ? code : code & 511 | 512 | Math.min(4, depth - 1 >> 1) << 10, wall: undefined });
// Rails keep the colour of the ground they lie on; a crop or a carpet has its own.
const laid = (ground, up) => (!inking || !up.trace || ground.code === undefined ? ground.code : up.trace === 1 ? ground.code & 63 | 4 << 6 : up.code);

// The liquid that starts at `lo` and stands on `ground`: find its top in O(log depth) reads.
function liquid(rd, x, z, lo, k, ground) {
  const wet = (y) => {
    if (y >= rd.max) return false;
    const n = readKind(rd, x, y, z);
    if (n.k !== WATER && n.k !== LAVA) return false;
    k = n;
    return true;
  };
  let stride = 1, hi = lo + 1;
  while (stride < 512 && wet(hi)) { lo = hi; stride *= 2; hi = lo + stride; }
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (wet(mid)) lo = mid; else hi = mid;
  }
  return record(k, lo, lo - ground, k.k === WATER);
}

// What you see looking down at solid ground: the block on top of it decides. `up` spares a read when it is known.
function onGround(rd, x, y, z, ground, up) {
  if (!up) {
    if (y + 1 >= rd.max) return record(ground, y, 1, false);
    up = readKind(rd, x, y + 1, z);
  }
  if (up.k === WATER || up.k === LAVA) return liquid(rd, x, z, y + 1, up, y);
  if (up.wet && y + 2 < rd.max) {
    const over = readKind(rd, x, y + 2, z);
    if (over.k === WATER) return liquid(rd, x, z, y + 2, over, y);
  }
  if (up.k === SOLID && up.cover) {
    if (up.leaves && ground.trunk && crowns) foundCrown(rd, x, y, z);
    return up.leaves ? record(up, y + 1, 1, false) : record(up, y, 1, false, laid(ground, up) ?? up.code);
  }
  // Every terrace of the Tower of Babel is a moss garden on a terracotta wall: seen from above it would be a green tower on
  // green grass. Moss laid on masonry shows the masonry; natural moss lies on soil or stone and stays moss.
  if (ground.turf && y > rd.min) {
    const under = readKind(rd, x, y - 1, z);
    if (under.masonry) return record(under, y, 1, false);
  }
  return record(ground, y, 1, false, laid(ground, up));
}

// A block met on the way down that is itself the visible surface. `bed` is the solid floor below it, when known.
function hit(rd, x, y, z, k, bed) {
  if (k.k !== WATER) return record(k, y, 1, false);
  if (bed !== undefined) return record(k, y, Math.min(8, y - bed), true);
  let depth = 1;
  while (depth < 8 && y - depth >= rd.min && readKind(rd, x, y - depth, z).k === WATER) depth++;
  return record(k, y, depth, true);
}

const PANES = 3, REACH = 32;

// Measured on Bedrock 1.26.71: getTopmostBlock returns glass and ice but skips water, lava, leaves, plants, snow layers
// and carpet, so the block above its answer must always be read. An unloaded column gives a block that throws.
function surface(rd, x, z) {
  const b = rd.top(x, z);
  if (!b) return null;
  let y = b.y ?? b.location?.y;
  let k = kindAt(rd, b, x, z);
  if (k.k === SOLID) return onGround(rd, x, y, z, k);
  if (k.k !== OPEN) return hit(rd, x, y, z, k);
  // Glass at the bottom of the sea is under water, not a window to look through.
  if (y + 1 < rd.max) {
    const up = readKind(rd, x, y + 1, z);
    if (up.k === WATER) return liquid(rd, x, z, y + 1, up, y);
  }
  // Ask for the next solid below the pane. An engine that ignores the start height answers the same block again.
  let floor = null, bed;
  for (let n = 0; n < PANES; n++) {
    const next = rd.top(x, z, y - 1);
    const ny = next ? next.y ?? next.location?.y : undefined;
    if (ny === undefined || ny >= y) break;
    const nk = kindAt(rd, next, x, z);
    if (nk.k !== OPEN) { floor = nk; bed = ny; break; }
    y = ny;
  }
  // Nothing solid lies between the pane and that floor: every second block is enough to find canopies and water.
  const low = floor ? bed + 2 : Math.max(rd.min, y - REACH);
  for (let last = y, probe = y - 1; probe >= low;) {
    k = readKind(rd, x, probe, z);
    if (k.k !== OPEN) {
      if (probe + 1 < last) {
        const above = readKind(rd, x, probe + 1, z);
        if (above.k !== OPEN) return hit(rd, x, probe + 1, z, above, bed);
      }
      if (floor && k.k === SOLID && !k.leaves) break;
      return hit(rd, x, probe, z, k, bed);
    }
    if (probe === low) break;
    last = probe;
    probe = Math.max(low, probe - 2);
  }
  return floor ? onGround(rd, x, bed, z, floor, bed + 1 === y ? kindOf("minecraft:air") : undefined) : null;
}

// The game's question for the top block passes through leaves, so from above a wood is a meadow with a leaf over every trunk.
// 2.5D HD asks once more in the canopy band (known trunk top or s.y + TREETOP), and when leaves are hit probes 2 blocks higher
// so tree crowns get real dome height (rim vs peak) with zero extra reads on open grass/paths/water.
const SOIL = /^(grass|podzol|mycelium|moss|dirt|mud|snow|path|gravel|stone)$/;
function crowned(rd, x, z, s) {
  if (!s || s.water || !SOIL.test(s.mat)) return s;
  const known = crowns.get(columnKey(x >> 2, z >> 2)), y = known > s.y + 1 ? known : s.y + TREETOP;
  if (y >= rd.max) return s;
  const k = readKind(rd, x, y, z);
  if (!k.leaves) return s;
  if (y + 2 < rd.max) {
    const hi = readKind(rd, x, y + 2, z);
    if (hi.leaves) return record(hi, y + 2, 1, false);
  }
  return record(k, y, 1, false);
}
function foundCrown(rd, x, y, z) {
  const store = crowns.store;
  for (let b = (z >> 2) - 1; b <= (z >> 2) + 1; b++) for (let a = (x >> 2) - 1; a <= (x >> 2) + 1; a++) {
    const key = columnKey(a, b);
    if (crowns.has(key)) continue;
    if (crowns.size > CACHE_CAP) crowns.clear();
    crowns.set(key, y);
    // What was read near here before the trunk was known looked in the wrong height.
    for (let i = 0; i < 16; i++) {
      const cx = a * 4 + (i & 3), cz = b * 4 + (i >> 2), s = store.cells.get(columnKey(cx, cz));
      if (s && SOIL.test(s.mat) && y > s.y + 1 && y !== s.y + TREETOP) { dropColumn(store.cells, columnKey(cx, cz)); invalidatePlanes(rd.id, cx, cz); }
    }
  }
}

// ---- Incremental surface cache (cap 20000, evict oldest 2000, TTL 600 ticks / 30s; live edits invalidate immediately)
const CACHE_CAP = 20000;
const CACHE_EVICT = 2000;
const CACHE_TTL = 600;
const GATE_TICKS = 12;
const SURVEY = 32, SURVEY_WIDE = 480;          // reads a tick for the map's memory, close and wide zooms

// Per dimension: columns by numeric key, and chunks that were not loaded a moment ago. Records are immutable and shared.
const surfaces = new Map();
let cached = 0, revision = 0;
const columnKey = (x, z) => (x + 0x2000000) * 0x4000000 + (z + 0x2000000);

// The sharp map knows more of a column than the other one, so each keeps its own.
function surfaceOf(dimId, sharp = false) {
  const key = sharp ? `${dimId}#` : dimId;
  let s = surfaces.get(key);
  if (!s) { surfaces.set(key, s = { cells: new Map(), gate: new Map(), crowns: null }); if (sharp) { s.crowns = new Map(); s.crowns.store = s; } }
  return s;
}

function dropColumn(cells, key) {
  if (cells.delete(key)) { cached--; revision++; }
}

function evict() {
  let n = 0;
  for (const s of surfaces.values()) for (const k of s.cells.keys()) {
    dropColumn(s.cells, k);
    if (++n >= CACHE_EVICT) return;
  }
}

// A question about land that is not loaded is refused and costs about seventy good ones, so the chunk is asked for first.
// gate: chunk -> the tick until which the answer holds, negative for "loaded".
function chunkOpen(store, rd, x, z) {
  const chunk = columnKey(x >> 4, z >> 4), tick = system.currentTick, gate = store.gate, until = gate.get(chunk);
  if (until !== undefined && Math.abs(until) > tick) return until < 0;
  let open = true;
  try { open = rd.dim.isChunkLoaded?.({ x, y: Math.max(rd.min, Math.min(rd.max - 1, 64)), z }) ?? true; } catch { open = false; }
  if (gate.size > 4096) gate.clear();
  gate.set(chunk, open ? -(tick + GATE_TICKS) : tick + GATE_TICKS);
  return open;
}

function probeSurface(store, rd, x, z) {
  const chunk = columnKey(x >> 4, z >> 4), tick = system.currentTick;
  if (!chunkOpen(store, rd, x, z)) return null;
  let value = null;
  // Loading is per chunk: after one refusal, do not make the engine throw for its other 255 columns.
  crowns = store.crowns; inking = !!crowns;
  try { value = surface(rd, x, z); if (crowns) value = crowned(rd, x, z, value); }
  catch { store.gate.set(chunk, tick + GATE_TICKS); }
  const key = columnKey(x, z), cells = store.cells;
  // Re-insert so eviction follows the last reading, not the first.
  dropColumn(cells, key);
  if (value) {
    if (cached >= CACHE_CAP) evict();
    cells.set(key, value);
    cached++;
    revision++;
  }
  return value;
}

const sameSurface = (a, b) => a.y === b.y && a.mat === b.mat && a.water === b.water && a.depth === b.depth && a.code === b.code;

function invalidateColumn(dimId, x, z) {
  for (let dx = -1; dx <= 1; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      for (const id of [dimId, `${dimId}#`]) { const cells = surfaces.get(id)?.cells; if (cells) dropColumn(cells, columnKey(x + dx, z + dz)); }
      invalidatePlanes(dimId, x + dx, z + dz);
    }
  }
  touchLand(dimId, x, z);
  for (const st of ugState.values()) if (st.dim === dimId && st.px === x && st.pz === z) st.at = -COVER_TICKS;
}

export function initMap() {
  const onBlock = (ev) => {
    try {
      const b = ev?.block;
      if (!b?.location) return;
      invalidateColumn(b.dimension?.id ?? ev?.player?.dimension?.id ?? "minecraft:overworld", b.location.x, b.location.z);
    } catch {}
  };
  world.afterEvents?.playerBreakBlock?.subscribe?.(onBlock);
  world.afterEvents?.playerPlaceBlock?.subscribe?.(onBlock);
  world.afterEvents?.blockExplode?.subscribe?.(onBlock);
}

export function mapCacheSize() {
  return cached;
}

export function mapClearCache() {
  surfaces.clear(); brushes.clear(); tints.clear();
  cached = 0;
  revision++;
  forgetLand();
  resetPlanes();
}

function floorAt(rd, x, y, z, sharp) {
  inking = sharp;
  // Start at feet, not the roof. Clamp at dimension limits before probing.
  const hi = Math.min(y, rd.max - 1);
  const lo = Math.max(y - 12, rd.min);
  try {
    for (let by = hi; by >= lo; by--) {
      const k = readKind(rd, x, by, z);
      if (k.k !== OPEN) return record(k, by, 1, k.k === WATER);
    }
  } catch {}
  return null;
}

const TREE = /leaves|_log$|_wood$|^log$|^log2$|_stem$|_hyphae$|vine|azalea|mangrove|bamboo|cactus|^kelp|seagrass|fungus|wart_block|shroomlight|^(short_|tall_)?grass$|^tallgrass$|^large_fern$|^fern$|^short_dry_grass$|^tall_dry_grass$|bush|flower|sapling|lily|cocoa|snow_layer|^web$|^cobweb$/;
const ugState = new Map();
const DWELL = 20, COVER_TICKS = 20;

const covers = (b) => !!b && !b.isAir && !b.isLiquid && !isSkippableTop(b.typeId) && !TREE.test(b.typeId.replace("minecraft:", ""));

const ROOF_DIAGS = [[3, 2], [-2, 3], [-3, -2], [2, -3]];

function colCovered(rd, cells, x, py, z, maxY, hintY) {
  if (hintY >= py + 2 && hintY <= maxY && covers(rd.at(x, hintY, z))) return hintY;
  const known = cells?.get(columnKey(x, z));
  if (known && system.currentTick - known.tick < CACHE_TTL && known.y < py + 2) return null;
  const top = rd.top(x, z);
  if (!top) return null;
  const end = Math.min(maxY, top.y ?? top.location?.y ?? maxY);
  if (end < py + 2) return null;
  for (let y = py + 2; y <= end; y++) if (covers(rd.at(x, y, z))) return y;
  return null;
}

function overhead(player, dim, st, px, py, pz) {
  try {
    const rd = planeReader(player.id, dim);
    const maxY = Math.min(py + 32, rd.max - 1);
    const cells = (surfaces.get(dim.id) ?? surfaces.get(`${dim.id}#`))?.cells;
    const cRoof = colCovered(rd, cells, px, py, pz, maxY, st.roof);
    if (cRoof === null) return false;
    st.roof = cRoof;
    // Narrow ribs/arches (such as the Zoo glass-dome cross-ribs at 0,0) must not flip Auto to Cave Scanner.
    let hits = 0;
    for (let i = 0; i < ROOF_DIAGS.length; i++) {
      if (colCovered(rd, cells, px + ROOF_DIAGS[i][0], py, pz + ROOF_DIAGS[i][1], maxY, cRoof) !== null) {
        if (++hits >= 2) return true;
      } else if (hits + (ROOF_DIAGS.length - 1 - i) < 2) {
        return false;
      }
    }
  } catch {}
  return false;
}

function isUnderground(player) {
  const dim = player.dimension, dimId = dim.id;
  if (dimId === "minecraft:nether") { ugState.delete(player.id); return true; }
  const loc = player.location;
  const px = Math.floor(loc.x), py = Math.floor(loc.y), pz = Math.floor(loc.z);
  const now = system.currentTick;
  let st = ugState.get(player.id);
  const fresh = !st || st.dim !== dimId;
  if (fresh) ugState.set(player.id, st = { dim: dimId, on: false, cand: false, since: now, px, py, pz, at: -COVER_TICKS, roof: -Infinity, covered: false });
  if (st.px !== px || st.py !== py || st.pz !== pz || now - st.at >= COVER_TICKS) {
    st.covered = overhead(player, dim, st, px, py, pz);
    st.px = px; st.py = py; st.pz = pz; st.at = now;
  }
  const covered = st.covered;
  if (fresh) { st.on = st.cand = covered; return covered; }
  if (covered === st.on) st.cand = covered;
  else if (st.cand !== covered) { st.cand = covered; st.since = now; }
  else if (now - st.since >= DWELL) { st.on = covered; }
  return st.on;
}

export function pickView(player, cfg) {
  if (cfg.mapView === 1) return "over";
  if (cfg.mapView === 2) return "sonar";
  return isUnderground(player) ? "sonar" : "over";
}

export function mapForget(id) { ugState.delete(id); brushes.delete(id); forgetPlane(id); memoryForget(id); }

export function facing(player) {
  try {
    const yaw = ((player.getRotation().y % 360) + 360) % 360;
    return ["S", "W", "N", "E"][Math.round(yaw / 90) % 4];
  } catch { return "?"; }
}

export function facing8(player) {
  try {
    const yaw = ((player.getRotation().y % 360) + 360) % 360;
    return ["S", "SW", "W", "NW", "N", "NE", "E", "SE"][Math.round(yaw / 45) % 8];
  } catch { return "?"; }
}

export function arrowIndex(player) {
  try {
    const yaw = ((player.getRotation().y % 360) + 360) % 360;
    return Math.round(yaw / 22.5) % 16;
  } catch { return 0; }
}

// Emits zero § codes for pre-colored E2 glyphs (col === null || col === ""), preserves § codes for legacy callers.
export function gridToText(grid) {
  const { base, text } = grid;
  let out = "";
  for (let r = 0; r < grid.length; r++) {
    if (r) out += "\n";
    // A row no icon touched is the same row as last frame.
    out += base && grid[r] === base[r] ? (text[r] ??= rowText(base[r])) : rowText(grid[r]);
  }
  return out;
}

function rowText(row) {
  if (row instanceof Uint16Array) {        // the sharp map: numbers of letters, 0 outside the window
    let a = 0, b = row.length;
    while (a < b && !row[a]) a++;
    while (b > a && !row[b - 1]) b--;
    return String.fromCharCode.apply(null, a || b < row.length ? row.subarray(a, b) : row);
  }
  let start = 0;
  let end = row.length - 1;
  while (start <= end && !row[start][1]) start++;
  while (end >= start && !row[end][1]) end--;
  let out = "";
  let last = "";
  for (let i = start; i <= end; i++) {
    const cell = row[i], ch = cell[1];
    if (!ch) continue;
    const col = cell[0];
    if (col && col !== last) { out += col; last = col; }
    out += ch;
  }
  return out;
}

// Unified shape geometry for Round ("circle"), Flat-top Hexagon ("hex"), and Square ("square").
// Empirically measured on Android 2000x898 with 10x16 glyph_E2.png and line_padding: -1.
export const CELL_ASPECT = 1.195;
const HEX_SQRT3 = 1.7320508;
const HEX_HALF_SQRT3 = 0.8660254;

export function shapeName(mapShape) {
  return mapShape === 1 ? "hex" : mapShape === 2 ? "square" : "circle";
}

// geo: the shape of a point and how far the window reaches. The sharp letters are square and bring their own.
const TALL = Object.freeze({ aspect: CELL_ASPECT, circle: -0.15, hex: -0.1 });
export function shapeRadius(hc, hr, shape, geo = TALL) {
  if (shape === "circle") return Math.max(0.5, Math.min(hc, hr) + geo.circle);
  if (shape === "hex") return Math.max(0.5, Math.min(hc, hr) + geo.hex);
  return Math.max(0.5, Math.min(hc, hr));
}

export function insideShape(dx, dy, hc, hr, shape = "circle", geo = TALL) {
  if (shape === "square") return Math.abs(dx) <= hc && Math.abs(dy) <= hr;
  const r = shapeRadius(hc, hr, shape, geo);
  if (shape === "hex") {
    const adx = Math.abs(dx) * geo.aspect, ady = Math.abs(dy);
    return ady <= r * HEX_HALF_SQRT3 && adx + ady / HEX_SQRT3 <= r;
  }
  const ax = dx * geo.aspect;
  return ax * ax + dy * dy <= r * r;
}

export function clampToShape(dx, dy, hc, hr, shape = "circle", inset = 0.35, geo = TALL) {
  if (shape === "square") {
    const maxX = Math.max(0.5, hc === hr ? (hc - inset) / geo.aspect : hc - inset);
    const maxY = Math.max(0.5, hr - inset);
    const sx = Math.abs(dx) > 1e-6 ? maxX / Math.abs(dx) : Infinity;
    const sy = Math.abs(dy) > 1e-6 ? maxY / Math.abs(dy) : Infinity;
    const t = Math.min(1, sx, sy);
    return [dx * t, dy * t];
  }
  const r = Math.max(0.5, shapeRadius(hc, hr, shape, geo) - inset);
  const vx = dx * geo.aspect;
  if (shape === "hex") {
    const adx = Math.abs(vx), ady = Math.abs(dy);
    const k1 = ady > 1e-6 ? (r * HEX_HALF_SQRT3) / ady : Infinity;
    const k2 = (adx + ady / HEX_SQRT3) > 1e-6 ? r / (adx + ady / HEX_SQRT3) : Infinity;
    const t = Math.min(1, k1, k2);
    return [(vx * t) / geo.aspect, dy * t];
  }
  const dist = Math.hypot(vx, dy);
  if (dist <= r || dist < 1e-6) return [dx, dy];
  return [((vx / dist) * r) / geo.aspect, (dy / dist) * r];
}

// Each supported mask is symmetric and contiguous on a scanline.
const margins = new Map();
function marginsOf(cols, rows, shape, geo = TALL) {
  const key = shape + ":" + cols + ":" + rows + ":" + geo.aspect;
  let widths = margins.get(key);
  if (!widths) {
    const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
    widths = [];
    for (let r = 0; r < rows; r++) {
      let c = 0;
      while (c <= hc && !insideShape(c - hc, r - hr, hc, hr, shape, geo)) c++;
      widths.push(c);
    }
    margins.set(key, widths);
  }
  return widths;
}
export function maskShape(grid, shape = "circle", geo = TALL) {
  if (shape === "square") return grid;
  const rows = grid.length, cols = grid[0]?.length ?? 0, widths = marginsOf(cols, rows, shape, geo);
  const blank = grid[0] instanceof Uint16Array ? 0 : tileCell("");
  for (let r = 0; r < rows; r++) {
    const n = widths[r];
    // The base picture is masked once, before it is kept.
    if (n && !(grid.base && grid[r] === grid.base[r])) grid[r].fill(blank, 0, n).fill(blank, cols - n);
  }
  return grid;
}

export function maskCircle(grid) {
  return maskShape(grid, "circle");
}

function resolveShape(shape) {
  if (shape === true) return "circle";
  if (shape === false || !shape) return "square";
  return shape;
}

function putMarker(grid, half, halfRows, px, pz, x, z, ch, clamp, shapeArg = "circle", zoom = 1, lifts = null, reserved = null, geo = TALL) {
  const shape = resolveShape(shapeArg);
  let dx = (Math.floor(x) - px) / zoom, dz = (Math.floor(z) - pz) / zoom;
  const col = (snap(x, zoom) - px) / zoom;
  const row = (snap(z, zoom) - pz) / zoom;
  // On the map, stand on the cell that covers the block, like terrain and mobs do. Off the map, keep the exact bearing.
  if (Math.abs(col) <= half && Math.abs(row) <= halfRows) {
    dx = col;
    dz = row - (liftAt(lifts, row + halfRows, col + half, grid[0]?.length ?? 0) ?? 0);
  }
  if (!insideShape(dx, dz, half, halfRows, shape, geo)) {
    if (!clamp) return;
    [dx, dz] = clampToShape(dx, dz, half, halfRows, shape, 0.72, geo);
  }
  let c = Math.round(dx) + half;
  let r = Math.round(dz) + halfRows;
  if (clamp && !insideShape(c - half, r - halfRows, half, halfRows, shape, geo)) {
    c += c > half ? -1 : c < half ? 1 : 0;
    if (!insideShape(c - half, r - halfRows, half, halfRows, shape, geo)) r += r > halfRows ? -1 : r < halfRows ? 1 : 0;
  }
  const maxR = grid.length - 1, maxC = (grid[0]?.length ?? 1) - 1;
  if (c < 0 || r < 0 || c > maxC || r > maxR) {
    if (!clamp) return;
    c = Math.min(maxC, Math.max(0, c));
    r = Math.min(maxR, Math.max(0, r));
  }
  if (reserved && Math.hypot(c - half, r - halfRows) < reserved.radius) return;
  setCell(grid, r, c, tileCell(ch));
  reserved?.cells.push(r * grid[0].length + c);
  // One point is lost among the others: a pin stands in a white cross, and the player, on a map that was moved, is a cross of his own sign.
  for (const [a, b] of CROSS) {
    const rr = r + b, cc = c + a;
    if (rr < 0 || cc < 0 || rr > maxR || cc > maxC || !insideShape(cc - half, rr - halfRows, half, halfRows, shape, geo)) continue;
    const at = rr * grid[0].length + cc;
    if (reserved?.cells.includes(at)) continue;
    setCell(grid, rr, cc, ch === RADAR.player ? tileCell(ch) : PIN_ARM);
  }
}

const CROSS = [[0, -1], [-1, 0], [1, 0], [0, 1]];
const PIN_ARM = tileCell(tileFor("snow", 0));

export function frame(header, grid, footer) {
  return `${header ? `${header}\n` : ""}${gridToText(grid)}${footer ? `\n${footer}` : ""}`;
}

export function footerLine(px, py, pz, cfg) {
  return cfg && cfg.mapCoords === false ? "" : `§f${px}, ${py}, ${pz}`;
}

export const POINTER_MODES = ["No pointer", "Crosshair", "Arrow", "Arrow + edge aim"];
const LAVA_COLS = new Set(["§4", "§m"]);

export function dot(grid, r, c) {
  const under = grid[r]?.[c];
  if (!under) return;
  grid[r][c] = [LAVA_COLS.has(under[0]) ? "§0" : "§c", "█"];
}

function stampEdgeAim(grid, half, player, halfRows, shapeArg, geo) {
  const shape = resolveShape(shapeArg);
  let yaw = 0;
  try { yaw = (((player.getRotation().y % 360) + 360) % 360); } catch {}
  const rad = (yaw * Math.PI) / 180;
  const dx = -Math.sin(rad), dz = Math.cos(rad);
  const far = Math.max(half, halfRows) * 4;
  const [ex, ez] = clampToShape(dx * far, dz * far, half, halfRows, shape, 0.72, geo);
  let c = Math.min((grid[0]?.length ?? 1) - 1, Math.max(0, Math.round(half + ex)));
  let r = Math.min(grid.length - 1, Math.max(0, Math.round(halfRows + ez)));
  if (!insideShape(c - half, r - halfRows, half, halfRows, shape, geo)) {
    c += c > half ? -1 : c < half ? 1 : 0;
    if (!insideShape(c - half, r - halfRows, half, halfRows, shape, geo)) r += r > halfRows ? -1 : r < halfRows ? 1 : 0;
  }
  setCell(grid, r, c, tileCell(RADAR.aim));
}

export function stampPlayer(grid, half, player, mode = 2, halfRows = half, shape = "circle", geo = TALL) {
  if (mode <= 0) return;
  if (mode === 1) {
    if (grid[halfRows]?.[half]) setCell(grid, halfRows, half, tileCell(GLYPH_CROSS));
  } else if (mode >= 3) {
    stampEdgeAim(grid, half, player, halfRows, shape, geo);
  }
}

export function projectionMode(cfg, giant = false, dimId = "") {
  return resolveSurfaceEngine(cfg, dimId).projection;
}

// The sharp picture of each player: the painter keeps it, moves it as he walks and mends what changed.
const brushes = new Map();
function brushOf(id, cols, rows, shape, geo) {
  const key = `${shape}/${cols}/${rows}`;
  let b = brushes.get(id);
  if (b?.size !== key) { brushes.set(id, b = new Brush(cols, rows, shape === "square" ? null : marginsOf(cols, rows, shape, geo))); b.size = key; }
  return b;
}
const WALL_READS = 96;
// What a wall is made of is read two blocks under its edge, where the picture shows the wall; under an eave it stands one block farther in.
function readWalls(id, dim, edges, px, pz, z, cols, rows) {
  const rd = planeReader(id, dim), stop = rd.left - Math.min(WALL_READS, rd.left - 64);
  let found = false;
  for (const [s, j] of edges) {
    if (rd.left <= stop) return found;
    if (s.wall !== undefined) continue;
    s.wall = 0;
    const c = j % cols, x = px + (c - (cols >> 1)) * z, wz = pz + ((j - c) / cols - (rows >> 1)) * z;
    if (s.mem || s.water || s.y - 2 < rd.min) continue;
    try {
      for (const back of [0, 1]) {
        const b = rd.at(x, s.y - 2, wz - back);
        if (!b) break;
        const k = kindAt(rd, b, x, wz);
        if (/glass/.test(k.short)) { s.wall = s.code & 63 | 6 << 6; break; }        // a pane has no colour of its own: a window in the wall
        if (k.k === SOLID && k.code !== undefined) { s.wall = k.code & 511 || 8 << 6; break; }
      }
    } catch {}
    found ||= !!s.wall;
  }
  return found;
}

function terrainFrame(dim, py, cols, rows, px, pz, z, engineArg, id, shape = "square", sharp = null) {
  const hc = cols >> 1, hr = rows >> 1;
  const dimId = dim.id;
  const nether = dimId === "minecraft:nether";
  const req = typeof engineArg === "string" ? engineArg : (engineArg ? "relief" : "rei2d");
  const tilted = (req === "relief" || req === "hd") && z <= 2 && !nether;
  const engineId = sharp ? (tilted ? "hd" : "hd2d") : (tilted ? "relief" : "rei2d");
  const kind = (nether ? "floor:" + py : "surface:" + z) + (sharp ? "#" : "");
  const store = surfaceOf(dimId, !!sharp);
  const far = z > 4 && !nether;            // drawn from the map's memory alone: it asks the world nothing
  const wide = z > 1 && !nether && !far;
  const job = samplePlane(id, dim, `${kind}/${z}/${shape}/${cols}/${rows}/${px}/${pz}`, () => {
    const fhc = (cols - 1) / 2, fhr = (rows - 1) / 2;
    return {
      kind, cols, rows, shape, stride: z, x0: px - hc * z, z0: pz - hr * z,
      ttl: nether ? 60 : far ? 200 : CACHE_TTL, refresh: far ? 20 : 40,
      skip: shape === "square" ? null : (c, r) => !insideShape(c - fhc, r - fhr, fhc, fhr, shape, sharp?.geo),
      same: sameSurface, fromMemory: far,
      lookup: nether || far ? null : (x, wz) => store.cells.get(columnKey(x, wz)),
      read: nether ? (rd, x, wz) => (chunkOpen(store, rd, x, wz) ? floorAt(rd, x, py, wz, !!sharp) : null) :
        far ? (rd, x, wz) => { rd.left--; return recallFar(dimId, x, wz); } :
          (rd, x, wz) => probeSurface(store, rd, x, wz) ?? recall(dimId, x, wz),
      // One staggered secondary probe per wide cell, after the base image.
      // Read through the canonical cache; never bake a stride-specific choice into it.
      detail: wide ? (rd, s, x, wz) => {
        if (!s || s.mem || x === px && wz === pz) return;
        const d = 1 + Math.abs((x + wz) / z | 0) % (z - 1);
        const off = d > z / 2 ? d - z : d;
        const known = store.cells.get(columnKey(x + off, wz + off));
        if (!known || system.currentTick - known.tick >= CACHE_TTL) probeSurface(store, rd, x + off, wz + off);
      } : null,
    };
  });
  // Wide cells consult neighboring cache entries that can change independently of this job.
  const base = job.base;
  if (base && base.engine === engineId && (!wide || base.revision === revision && (z < 3 || base.seen === memoryRevision()))) return base;
  const samples = wide ? job.values.map((s, i) => {
    if (!s || s.look.keep) return s;
    const c = i % cols, r = (i - c) / cols;
    if (c === hc && r === hr) return s;
    const x = px + (c - hc) * z, wz = pz + (r - hr) * z;
    for (let d = 1; d < z; d++) {
      const off = d > z / 2 ? d - z : d;
      const a = store.cells.get(columnKey(x + off, wz + off));
      if (!a || system.currentTick - a.tick >= CACHE_TTL) continue;
      if (a.mat === "path" || s.water && a.mat.startsWith("wood") || !s.water && a.water) return a;
    }
    // The game's own question for the top block passes through leaves: at the wide zooms a wood would look like a meadow.
    return z > 2 && !s.water && recall(dimId, x, wz)?.tree || s;
  }) : job.values;
  if (sharp) {
    const brush = brushOf(id, cols, rows, shape, sharp.geo), spec = { zoom: z, tilted, x0: px - hc * z, z0: pz - hr * z, place: dimId, feet: sharp.feet };
    let made = brush.paint(samples, spec);
    inking = true;
    if (tilted && brush.edges.length && readWalls(id, dim, brush.edges, px, pz, z, cols, rows)) made = brush.paint(samples, spec);
    return job.base = { engine: engineId, revision, seen: memoryRevision(), lifts: made.lifts ?? [], grid: made.grid, text: made.text };
  }
  const { grid, lifts } = paintSurface(engineId, samples, { zoom: z, cols, dimId });
  return job.base = { engine: engineId, revision, seen: memoryRevision(), lifts, grid: maskShape(grid, shape), text: [] };
}

export function terrainGrid(dim, py, cols, rows, px, pz, zoom = 1, raised = false) {
  return overlay(terrainFrame(dim, py, cols, rows, px, pz, strideOf({ mapZoom: zoom }), raised, dim).grid, []);
}

function dimLabel(dimId) {
  if (dimId === "minecraft:nether") return "§cNether";
  if (dimId === "minecraft:the_end") return "§5End";
  if (dimId === "qol:mars") return "§dMars";
  if (isZoo(dimId)) return "§eZoo";
  return "§aSurface";
}

export function bearingText(px, pz, tx, tz) {
  const dx = tx - px, dz = tz - pz;
  const dist = Math.round(Math.hypot(dx, dz));
  const deg = ((Math.atan2(-dx, dz) * 180) / Math.PI + 360) % 360;
  const dir = ["S", "SW", "W", "NW", "N", "NE", "E", "SE"][Math.round(deg / 45) % 8];
  return { dist, dir };
}

export function otherPlayersInDim(player, roster) {
  const out = [];
  try {
    const dimId = player.dimension?.id;
    const all = roster ?? (typeof world.getAllPlayers === "function" ? world.getAllPlayers() : []);
    for (const op of all) {
      if (!op || op.id === player.id) continue;
      if (op.dimension?.id !== dimId) continue;
      out.push(op);
    }
  } catch {}
  return out;
}

// Do not append distant players to the short-lived nearby query cache.
export function radarMobs(player, range, others) {
  const nearby = nearbyMobs(player, range);
  if (!others.length) return nearby;
  const ids = new Set();
  for (const e of nearby) ids.add(e.id);
  const result = nearby.slice();
  for (const op of others) {
    if (!ids.has(op.id)) { result.push(op); ids.add(op.id); }
  }
  return result;
}

function dyTag(targetY, py) {
  if (!Number.isFinite(targetY)) return "";
  const d = Math.round(targetY) - py;
  if (Math.abs(d) < 4) return "";
  return d > 0 ? ` ▲+${d}` : ` ▼${d}`;
}

/** How many blocks the Full Map shows from side to side. */
export const wideOf = (cfg) => surfaceView(cfg, FULL).cols * strideOf(cfg);
export const FULL = Object.freeze({ cols: 81, rows: 61, giant: true });

export function contextLines(player, cfg, modeLabel, hostileCount = 0, detector = null, others) {
  const at = player.location;
  const px = Math.floor(at.x), py = Math.floor(at.y), pz = Math.floor(at.z);
  const zoomable = !/Cave View|Storey|Ping|Layer|Slice/.test(modeLabel), zoomed = zoomable && zoomLevel(cfg) > 1;
  const lines = [], away = cfg?.giantMap && zoomable ? panOf(player.id) : null;
  if (away) {
    const ax = Math.floor(away.x), az = Math.floor(away.z), b = bearingText(px, pz, ax, az);
    lines.push(`§e${b.dist}m ${b.dir} of you  §f${ax}, ${az}  §b${zoomOf(cfg).name} §7${wideOf(cfg)} blocks wide`);
  } else if (cfg?.mapCoords !== false) {
    lines.push(`§f${px}, ${py}, ${pz}  §7${facing8(player)}${cfg?.giantMap && zoomable ? `  §b${zoomOf(cfg).name} §7${wideOf(cfg)} blocks wide` : zoomed ? `  §b${zoomOf(cfg).name}` : ""}`);
  }
  if (cfg?.mapContext !== false) {
    const parts = [modeLabel || dimLabel(player.dimension?.id)];
    if (hostileCount > 0) parts.push(`§c!${hostileCount}`);
    const dimId = player.dimension?.id;
    // What he goes to has a name and comes first, whatever lies nearer; then what the cave view found, somebody near, and home.
    const lead = leadOf(player, cfg, dimId), leads = (t) => { const b = bearingText(px, pz, t.x, t.z); return `§e${String(t.name).slice(0, 14)} §f${b.dist}m ${b.dir}§7${dyTag(t.y, py)}`; };
    let marker = "";
    if (lead?.kind === "goal") marker = leads(lead);
    else if (detector?.name) {
      marker = `${detector.color}${detector.icon} ${detector.name} ${detector.dist}m ${detector.dir}${detector.vArrow}${detector.dy ? Math.abs(detector.dy) : ""}`;
      if (lead) marker += `\n${leads(lead)}`;
    } else if (lead) marker = leads(lead);
    else {
      others ??= otherPlayersInDim(player);
      let near = null, best = Infinity;
      for (const op of others) { const l = op.location, d = Math.hypot(l.x - px, l.z - pz); if (d < best) { best = d; near = { name: String(op.name ?? "Player").slice(0, 12), x: l.x, y: l.y, z: l.z }; } }
      const home = near ? null : homeOf(player, cfg, dimId);
      if (near) marker = leads(near);
      else if (home && Math.hypot(home.x - px, home.z - pz) > 8) marker = leads({ ...home, y: NaN });
    }
    if (marker) parts.push(marker);
    lines.push(parts.join("  "));
  }
  // Full Map readout sits directly under the frame above Minecraft's vanilla bottom actionbar:
  // keep it on one compact line so it never collides with Zoo build progress or other actionbar text.
  if (cfg?.giantMap && lines.length === 2 && !lines[1].includes("\n")) return lines.join("  §7·  ");
  return lines.join("\n");
}

/** His pin, the zoo's star, spawn and death: every view that looks from above draws them, or they are gone as soon as he stands under a roof. */
export function drawWaypoints(grid, player, cfg, hc, hr, shape, zoom, lifts, reserved, px, pz, geo) {
  const dim = player.dimension;
  if (cfg.mapSpawn) {
    try {
      const sp = player.getSpawnPoint();
      if (sp && sp.dimension?.id === dim.id) putMarker(grid, hc, hr, px, pz, sp.x, sp.z, GLYPH_SPAWN, true, shape, zoom, lifts, reserved, geo);
    } catch {}
  }
  const goal = goalIn(player.id, dim.id);
  if (goal) putMarker(grid, hc, hr, px, pz, goal.x, goal.z, GLYPH_WP, true, shape, zoom, lifts, reserved, geo);
  const wp = getWaypoint(player);
  if (wp && wp.dim === dim.id) {
    putMarker(grid, hc, hr, px, pz, wp.x, wp.z, GLYPH_WP, true, shape, zoom, lifts, reserved, geo);
  }
  const death = getDeath(player);
  if (cfg.deathCoords && death && death.dim === dim.id && deathFresh(death)) {
    putMarker(grid, hc, hr, px, pz, death.x, death.z, GLYPH_DEATH, true, shape, zoom, lifts, reserved, geo);
  }
}

// Snap the lattice (and every marker) to one world phase. Walking a single
// block at 4x must not replace all 3025 samples with a different lattice.
function snap(pos, zoom) {
  return Math.floor((Math.floor(pos) + (zoom - 1) / 2) / zoom) * zoom;
}

/** The signs as stickers over the map: what hud.js sends to move them. undefined: he has them as points of the map, and they are drawn into it. */
export function drawSigns(grid, player, cfg, at, reserved, creatures) {
  const check = checking(player.id, system.currentTick);
  if (!cfg.mapStickers && !check) { drawWaypoints(grid, player, cfg, at.hc, at.hr, at.shape, at.zoom, at.lifts, reserved, at.px, at.pz, at.geo); return undefined; }
  const signs = signsFor(player, cfg, { ...at, check, snap, panel: PANELS[at.giant ? "h" : at.code] ?? PANELS.c, rim: cfg.mapEdgeTrack !== false }, creatures);
  if (check) for (const [c, r] of checkSpots()) putMarker(grid, at.hc, at.hr, 0, 0, c, r, GLYPH_WP, false, at.shape, 1, null, null, at.geo);
  for (const i of signs.covered) reserved.cells.push(i);
  return signs;
}

const onPicture = (at, px, pz, hc, hr, zoom) => Math.abs(at.x - px) <= hc * zoom && Math.abs(at.z - pz) <= hr * zoom;

/** The cells the arrow in the middle covers, and those a pin has taken. */
export const underPointer = (cfg) => ({ cells: [], radius: (cfg.mapPointer ?? 2) >= 2 ? 2.6 : cfg.mapPointer === 1 ? 1 : 0 });

export function renderMapHud(player, cfg, view, shape = "circle", others, needCount = true) {
  const dim = player.dimension;
  const at = player.location;
  const py = Math.floor(at.y);
  const win = surfaceView(cfg, view), { cols, rows, geo } = win;
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const zoom = strideOf(cfg), moved = view?.giant ? panOf(player.id) : null;
  const px = snap(moved?.x ?? at.x, zoom), pz = snap(moved?.z ?? at.z, zoom);
  const activeShape = view?.giant ? "square" : resolveShape(shape);

  const engine = resolveSurfaceEngine(cfg, dim.id);
  const { grid: picture, text, lifts } = terrainFrame(dim, py, cols, rows, px, pz, zoom, engine.id, player.id, activeShape, win.sharp ? { geo, feet: moved ? undefined : py } : null);
  const grid = overlay(picture, text);
  const reserved = underPointer(moved ? { mapPointer: 1 } : cfg);
  const entityStyle = cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1);
  const mobs = entityStyle > 0 || needCount || asksCreatures(cfg)
    ? radarMobs(player, Math.max(Math.max(hc, hr) * zoom * 1.45, 64), others ?? otherPlayersInDim(player)) : null;
  const signs = drawSigns(grid, player, cfg, { px, pz, py, reach: 24 + zoom * 4, hc, hr, shape: activeShape, zoom, lifts, moved: !!moved, giant: !!view?.giant, code: win.code, geo }, reserved, mobs);
  if (signs) { if (!moved) stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, activeShape, geo); }
  else if (moved) putMarker(grid, hc, hr, px, pz, at.x, at.z, onPicture(at, px, pz, hc, hr, zoom) ? RADAR.player : RADAR.player_edge, true, activeShape, zoom, lifts, reserved, geo);
  else stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, activeShape, geo);

  const hostiles = needCount ? countHostiles(mobs) : 0;
  if (entityStyle > 0) {
    drawMobIcons(grid, mobs, (e) => {
      const l = e.location;
      const isPlayer = e.typeId === "minecraft:player";
      if (!isPlayer && Math.abs(l.y - py) > 24 + zoom * 4) return null;
      const cx = (snap(l.x, zoom) - px) / zoom + hc;
      let cz = (snap(l.z, zoom) - pz) / zoom + hr;
      const li = liftAt(lifts, Math.round(cz), Math.round(cx), cols);
      if (li != null) cz -= li;
      return [cx, cz];
    }, {
      style: entityStyle,
      use2x2: win.code !== "c", geo,
      shape: activeShape,
      edgeTrack: !moved && cfg.mapEdgeTrack !== false,
      reserved: reserved.cells,
      pointer: moved ? 1 : cfg.mapPointer ?? 2,
      skip: signs?.met,
    });
  }

  maskShape(grid, activeShape, geo);

  return { sharp: !!win.sharp, gridText: gridToText(grid), signs: signs?.text ?? "", hostiles, modeLabel: isZoo(dim.id) ? `§e${placeName(at.x, at.y, at.z, dim.id)}` : dimLabel(dim.id), projection: engine.projection, engine: engine.id, detector: null };
}

const TREETOP = 4;                     // over the ground: in the leaves of oak, birch, spruce, acacia, jungle & cherry trees
// One note for the map's memory: the ground, and whether a tree stands over it.
function lookAt(store, rd, x, z) {
  crowns = store.crowns; inking = !!crowns;
  try {
    const old = store.cells.get(columnKey(x, z)), s = old && system.currentTick - old.tick < CACHE_TTL ? old : surface(rd, x, z);
    if (!s) return null;
    if (s.water || s.look.leaves || s.look.lava) return { s, leaf: s.look.leaves ? s.mat : undefined, ink: s.code };
    const known = crowns?.get(columnKey(x >> 2, z >> 2)), y = known > s.y + 1 ? known : s.y + TREETOP;
    if (y < rd.max) { const k = readKind(rd, x, y, z); if (k.leaves) return { s, leaf: k.mat, ink: k.code }; }
    return { s };
  } catch { return null; }
}
/** Once a tick while a map is on the screen, after it is drawn: the land round the player goes into the memory, with reads the picture did not need. */
export function rememberLand(player, cfg) {
  const dim = player.dimension;
  if (dim.id === "minecraft:nether") return;            // a roof over everything: from above there is nothing to see
  const sharp = sharpFor(cfg), rd = planeReader(player.id, dim), store = surfaceOf(dim.id, sharp), { x, z } = player.location;
  const reads = Math.min(strideOf(cfg) > 2 ? SURVEY_WIDE : SURVEY, rd.left - 64);
  if (reads > 0) surveyLand(player.id, dim.id, x, z, rd, reads, (r, a, b) => lookAt(store, r, a, b), (a, b) => chunkOpen(store, rd, a, b));
}

export function renderTerrain(player, cfg, view) {
  const { gridText } = renderMapHud(player, cfg, view, shapeName(cfg?.mapShape ?? 0));
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  return gridText + (cfg?.mapCoords === false ? "" : `\n§f${px}, ${py}, ${pz}`);
}

function solidTop(dim, x, z, minY) {
  try {
    let b = dim.getTopmostBlock({ x, z });
    for (let n = 0; b && n < 24 && (b.y ?? b.location?.y) > minY && (b.isAir || isSkippableTop(b.typeId) || TREE.test(b.typeId.replace("minecraft:", ""))); n++) b = dim.getBlock({ x, y: (b.y ?? b.location?.y) - 1, z });
    return b ? (b.y ?? b.location?.y) : undefined;
  } catch { return undefined; }
}

export function areaTop(player, cols, rows, minY) {
  const px = Math.floor(player.location.x), pz = Math.floor(player.location.z);
  const plane = samplePlane(player.id, player.dimension, ["top", px, pz, cols, rows].join("/"), () => ({
    kind: "top", cols, rows, stride: 1, x0: px - (cols >> 1), z0: pz - (rows >> 1),
    ttl: 60, refresh: 10,
    read: (reader, x, z) => solidTop(reader, x, z, minY),
  }));
  if (!plane.done) return null;
  let top;
  for (const y of plane.values) if (y != null && (top == null || y > top)) top = y;
  return top;
}

export function surfaceChance(player, y, minY) {
  const px = Math.floor(player.location.x), pz = Math.floor(player.location.z);
  let open = 0, n = 0;
  for (let r = -10; r <= 10; r += 5) for (let c = -10; c <= 10; c += 5) {
    const top = solidTop(player.dimension, px + c, pz + r, minY);
    if (top === undefined) continue;
    n++;
    if (top < y + 2) open++;
  }
  return n ? open / n : 0;
}

const DAY_TICKS = 24000;
export function deathFresh(d) {
  try { return typeof d.at === "number" && world.getAbsoluteTime() - d.at < DAY_TICKS; } catch { return false; }
}
