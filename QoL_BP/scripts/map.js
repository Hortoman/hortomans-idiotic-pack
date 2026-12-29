import { world, system } from "@minecraft/server";
import { getDeath, isPassThrough } from "./util.js";
import { getWaypoint } from "./config.js";
import { nearbyMobs, drawMobIcons, countHostiles } from "./mobs.js";
import { tileFor, RADAR } from "./map_atlas.js";

import { samplePlane, planeReader, resetPlanes, forgetPlane, invalidatePlanes } from "./map_work.js";
import { tileCell, liftAt } from "./map_relief.js";
import { resolveSurfaceEngine, paintSurface } from "./map_engines.js";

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

function isSkippableTop(typeId) {
  const short = String(typeId ?? "").replace("minecraft:", "");
  return isPassThrough(typeId) || TRANSPARENT_TOP.test(short) ||
    /^(short_grass|tall_grass|tallgrass|fern|large_fern|deadbush)$/.test(short);
}

function isWaterBlock(b) {
  return !!b && ((b.isLiquid && !/lava/.test(b.typeId)) || /kelp|seagrass|bubble_column/.test(b.typeId));
}

function surface(dim, x, z) {
  try {
    let b = dim.getTopmostBlock({ x, z });
    if (!b) return null;
    let by = b.y ?? b.location?.y;
    if (b.isAir || isSkippableTop(b.typeId)) {
      const minY = dim.heightRange?.min ?? -64;
      const floor = Math.max(minY, by - 32);
      if (by <= floor) return null;
      const first = dim.getBlock({ x, y: by - 1, z });
      if (!first) return null;
      b = first;
      by--;
      if (b.isAir || isSkippableTop(b.typeId)) {
        while (by > floor) {
          const nextY = Math.max(floor, by - 2);
          const probe = dim.getBlock({ x, y: nextY, z });
          if (!probe) return null;
          if (!probe.isAir && !isSkippableTop(probe.typeId)) {
            if (nextY + 1 < by) {
              const above = dim.getBlock({ x, y: nextY + 1, z });
              if (above && !above.isAir && !isSkippableTop(above.typeId)) {
                b = above;
                by = nextY + 1;
                break;
              }
            }
            b = probe;
            by = nextY;
            break;
          }
          b = probe;
          by = nextY;
        }
      }
      if (b.isAir || isSkippableTop(b.typeId)) return null;
    }
    let top;
    const liquidAt = (y) => {
      if (y >= (dim.heightRange?.max ?? 320)) return false;
      try {
        const t = dim.getBlock({ x, y, z });
        if (!t?.isLiquid && !isWaterBlock(t)) return false;
        top = t;
        return true;
      } catch { return false; }
    };
    if (b.isLiquid || isWaterBlock(b)) {
      if (/lava/.test(b.typeId)) return { id: b.typeId, y: by, depth: 1, water: false };
      let depth = 1;
      for (let dy = 1; dy < 8; dy++) {
        try {
          const under = dim.getBlock({ x, y: by - dy, z });
          if (isWaterBlock(under)) depth++;
          else break;
        } catch { break; }
      }
      return { id: b.typeId, y: by, depth, water: true };
    }
    if (!liquidAt(by + 1)) return { id: b.typeId, y: by, water: false };
    let lo = by + 1;
    let stride = 1;
    let hi = lo + stride;
    while (stride < 512 && liquidAt(hi)) { lo = hi; stride *= 2; hi = lo + stride; }
    while (hi - lo > 1) {
      const mid = (lo + hi) >> 1;
      if (liquidAt(mid)) lo = mid; else hi = mid;
    }
    // The last successful probe is exactly lo; do not read it twice.
    const water = isWaterBlock(top);
    return { id: top.typeId, y: lo, depth: lo - by, water };
  } catch { return null; }
}

// ---- Incremental surface cache (cap 20000, evict oldest 2000, TTL 600 ticks / 30s; live edits invalidate immediately)
const CACHE_CAP = 20000;
const CACHE_EVICT = 2000;
const CACHE_TTL = 600;

const surfaceCache = new Map();

function cacheKey(dimId, x, z) {
  return `${dimId}|${x},${z}`;
}

function invalidateColumn(dimId, x, z) {
  for (let dx = -1; dx <= 1; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      surfaceCache.delete(cacheKey(dimId, x + dx, z + dz));
      invalidatePlanes(dimId, x + dx, z + dz);
    }
  }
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
}

export function mapCacheSize() {
  return surfaceCache.size;
}

export function mapClearCache() {
  surfaceCache.clear();
  resetPlanes();
}

function storeSurface(key, cell) {
  if (surfaceCache.size >= CACHE_CAP && !surfaceCache.has(key)) {
    let n = 0;
    for (const k of surfaceCache.keys()) {
      surfaceCache.delete(k);
      if (++n >= CACHE_EVICT) break;
    }
  }
  surfaceCache.set(key, cell);
}

function floorAt(dim, x, y, z) {
  // Start at feet, not the roof. Clamp at dimension limits before probing.
  const hi = Math.min(y, (dim.heightRange?.max ?? 128) - 1);
  const lo = Math.max(y - 12, dim.heightRange?.min ?? 0);
  for (let by = hi; by >= lo; by--) {
    try {
      const b = dim.getBlock({ x, y: by, z });
      if (!b) return null;
      if (!b.isAir && !isSkippableTop(b.typeId)) return { id: b.typeId, y: by, water: isWaterBlock(b), depth: 1 };
    } catch { return null; }
  }
  return null;
}

const TREE = /leaves|_log$|_wood$|^log$|^log2$|_stem$|_hyphae$|vine|azalea|mangrove|bamboo|cactus|^kelp|seagrass|fungus|wart_block|shroomlight|^(short_|tall_)?grass$|^tallgrass$|^large_fern$|^fern$|^short_dry_grass$|^tall_dry_grass$|bush|flower|sapling|lily|cocoa|snow_layer|^web$|^cobweb$/;
const ugState = new Map();
const DWELL = 20;

function isUnderground(player) {
  const dim = player.dimension;
  if (dim.id === "minecraft:nether") { ugState.delete(player.id); return true; }
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  let covered = false;
  try {
    const reader = planeReader(player.id, dim);
    const maxY = Math.min(py + 32, (dim.heightRange?.max ?? 320) - 1);
    for (let y = py + 2; y <= maxY && !covered; y++) {
      const b = reader.getBlock({ x: px, y, z: pz });
      if (b && !b.isAir && !b.isLiquid && !isSkippableTop(b.typeId) && !TREE.test(b.typeId.replace("minecraft:", ""))) covered = true;
    }
  } catch {}
  const now = system.currentTick;
  const st = ugState.get(player.id);
  if (!st || st.dim !== dim.id) {
    ugState.set(player.id, { dim: dim.id, on: covered, cand: covered, since: now });
    return covered;
  }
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

export function mapForget(id) { ugState.delete(id); forgetPlane(id); }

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
  return grid.map((row) => {
    let start = 0;
    let end = row.length - 1;
    while (start <= end && !row[start][1]) start++;
    while (end >= start && !row[end][1]) end--;
    let out = "";
    let last = "";
    for (let i = start; i <= end; i++) {
      const [col, ch] = row[i];
      if (!ch) continue;
      if (col && col !== last) { out += col; last = col; }
      out += ch;
    }
    return out;
  }).join("\n");
}

// Unified shape geometry for Round ("circle"), Flat-top Hexagon ("hex"), and Square ("square").
const HEX_SQRT3 = 1.7320508;
const HEX_HALF_SQRT3 = 0.8660254;

export function shapeName(mapShape) {
  return mapShape === 1 ? "hex" : mapShape === 2 ? "square" : "circle";
}

export function shapeRadius(hc, hr, shape) {
  if (shape === "circle") return Math.max(0.5, Math.min(hc, hr) - 0.15);
  if (shape === "hex") return Math.max(0.5, Math.min(hc, hr) - 0.1);
  return Math.max(0.5, Math.min(hc, hr));
}

export function insideShape(dx, dy, hc, hr, shape = "circle") {
  if (shape === "square") return Math.abs(dx) <= hc && Math.abs(dy) <= hr;
  const r = shapeRadius(hc, hr, shape);
  if (shape === "hex") {
    const adx = Math.abs(dx), ady = Math.abs(dy);
    return ady <= r * HEX_HALF_SQRT3 && adx + ady / HEX_SQRT3 <= r;
  }
  return dx * dx + dy * dy <= r * r;
}

export function clampToShape(dx, dy, hc, hr, shape = "circle", inset = 0.35) {
  if (shape === "square") {
    const maxX = Math.max(0.5, hc - inset), maxY = Math.max(0.5, hr - inset);
    const sx = Math.abs(dx) > 1e-6 ? maxX / Math.abs(dx) : Infinity;
    const sy = Math.abs(dy) > 1e-6 ? maxY / Math.abs(dy) : Infinity;
    const t = Math.min(1, sx, sy);
    return [dx * t, dy * t];
  }
  const r = Math.max(0.5, shapeRadius(hc, hr, shape) - inset);
  if (shape === "hex") {
    const adx = Math.abs(dx), ady = Math.abs(dy);
    const k1 = ady > 1e-6 ? (r * HEX_HALF_SQRT3) / ady : Infinity;
    const k2 = (adx + ady / HEX_SQRT3) > 1e-6 ? r / (adx + ady / HEX_SQRT3) : Infinity;
    const t = Math.min(1, k1, k2);
    return [dx * t, dy * t];
  }
  const dist = Math.hypot(dx, dy);
  if (dist <= r || dist < 1e-6) return [dx, dy];
  return [(dx / dist) * r, (dy / dist) * r];
}

// Each supported mask is symmetric and contiguous on a scanline.
const margins = new Map();
export function maskShape(grid, shape = "circle") {
  if (shape === "square") return grid;
  const rows = grid.length, cols = grid[0]?.length ?? 0;
  const key = shape + ":" + cols + ":" + rows;
  let widths = margins.get(key);
  if (!widths) {
    const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
    widths = [];
    for (let r = 0; r < rows; r++) {
      let c = 0;
      while (c <= hc && !insideShape(c - hc, r - hr, hc, hr, shape)) c++;
      widths.push(c);
    }
    margins.set(key, widths);
  }
  const blank = tileCell("");
  for (let r = 0; r < rows; r++) {
    const n = widths[r];
    if (n) grid[r].fill(blank, 0, n).fill(blank, cols - n);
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

function putMarker(grid, half, halfRows, px, pz, x, z, ch, clamp, shapeArg = "circle", zoom = 1, lifts = null, reserved = null) {
  const shape = resolveShape(shapeArg);
  let dx = (Math.floor(x) - px) / zoom, dz = (Math.floor(z) - pz) / zoom;
  const col = (snap(x, zoom) - px) / zoom;
  const row = (snap(z, zoom) - pz) / zoom;
  const li = liftAt(lifts, row + halfRows, col + half, grid[0]?.length ?? 0);
  if (li != null) {
    dx = col;
    dz = row - li;
  }
  if (!insideShape(dx, dz, half, halfRows, shape)) {
    if (!clamp) return;
    [dx, dz] = clampToShape(dx, dz, half, halfRows, shape, 0.55);
  }
  let c = Math.round(dx) + half;
  let r = Math.round(dz) + halfRows;
  const maxR = grid.length - 1, maxC = (grid[0]?.length ?? 1) - 1;
  if (c < 0 || r < 0 || c > maxC || r > maxR) {
    if (!clamp) return;
    c = Math.min(maxC, Math.max(0, c));
    r = Math.min(maxR, Math.max(0, r));
  }
  if (reserved && Math.hypot(c - half, r - halfRows) < reserved.radius) return;
  grid[r][c] = [null, ch];
  reserved?.cells.add(r * grid[0].length + c);
}

export function frame(header, grid, footer) {
  return `${header ? `${header}\n` : ""}${gridToText(grid)}${footer ? `\n${footer}` : ""}`;
}

export function footerLine(px, py, pz, cfg) {
  return cfg && cfg.mapCoords === false ? "" : `§f${px}, ${py}, ${pz}`;
}

export const POINTER_MODES = ["No pointer", "Crosshair", "Red arrow", "Red arrow + edge aim"];
const LAVA_COLS = new Set(["§4", "§m"]);

export function dot(grid, r, c) {
  const under = grid[r]?.[c];
  if (!under) return;
  grid[r][c] = [LAVA_COLS.has(under[0]) ? "§0" : "§c", "█"];
}

function stampEdgeAim(grid, half, player, halfRows, shapeArg) {
  const shape = resolveShape(shapeArg);
  let yaw = 0;
  try { yaw = (((player.getRotation().y % 360) + 360) % 360); } catch {}
  const rad = (yaw * Math.PI) / 180;
  const dx = -Math.sin(rad), dz = Math.cos(rad);
  const far = Math.max(half, halfRows) * 4;
  const [ex, ez] = clampToShape(dx * far, dz * far, half, halfRows, shape, 0.55);
  const c = Math.min((grid[0]?.length ?? 1) - 1, Math.max(0, Math.round(half + ex)));
  const r = Math.min(grid.length - 1, Math.max(0, Math.round(halfRows + ez)));
  grid[r][c] = [null, RADAR.aim];
}

export function stampPlayer(grid, half, player, mode = 2, halfRows = half, shape = "circle") {
  if (mode <= 0) return;
  if (mode === 1) {
    if (grid[halfRows]?.[half]) grid[halfRows][half] = [null, GLYPH_CROSS];
  } else if (mode >= 3) {
    stampEdgeAim(grid, half, player, halfRows, shape);
  }
}

export function projectionMode(cfg, giant = false, dimId = "") {
  return resolveSurfaceEngine(cfg, dimId).projection;
}

function terrainFrame(dim, py, cols, rows, px, pz, z, engineArg, id, shape = "square") {
  const hc = cols >> 1, hr = rows >> 1;
  const fhc = (cols - 1) / 2, fhr = (rows - 1) / 2;
  const nether = dim.id === "minecraft:nether";
  const req = typeof engineArg === "string" ? engineArg : (engineArg ? "relief" : "rei2d");
  const engineId = req === "relief" && z <= 2 && !nether ? "relief" : "rei2d";
  const kind = nether ? "floor:" + py : "surface:" + z;
  const key = ([x, wz]) => cacheKey(dim.id, x, wz);
  const skip = shape === "square" ? null : (c, r) => !insideShape(c - fhc, r - fhr, fhc, fhr, shape);
  const job = samplePlane(id, dim, {
    kind, key: [kind, shape, cols, rows, px, pz, z].join("/"), cols, rows,
    ttl: nether ? 60 : CACHE_TTL, refresh: 40, skip, shape, stride: z,
    position: (c, r) => [px + (c - hc) * z, pz + (r - hr) * z],
    lookup: nether ? null : pos => {
      const hit = surfaceCache.get(key(pos));
      return hit && { ...hit };
    },
    cache: nether ? null : (pos, cell) => storeSurface(key(pos), { ...cell }),
    // One staggered secondary probe per wide cell, after the base image.
    // Read through the canonical cache; never bake a stride-specific choice into it.
    detail: nether || z === 1 ? null : (reader, s, x, wz) => {
      if (!s || x === px && wz === pz) return;
      const d = 1 + Math.abs((x + wz) / z | 0) % (z - 1);
      const offset = d > z / 2 ? d - z : d;
      const k = cacheKey(dim.id, x + offset, wz + offset);
      const cached = surfaceCache.get(k);
      if (cached && system.currentTick - cached.tick < CACHE_TTL) return;
      const value = surface(reader, x + offset, wz + offset);
      if (value) value.mat = materialOf(value.id);
      storeSurface(k, { value, tick: system.currentTick });
    },
    read: (reader, x, wz) => {
      const s = nether ? floorAt(reader, x, py, wz) : surface(reader, x, wz);
      if (s) s.mat = materialOf(s.id);
      return s;
    },
  });
  // Wide cells consult neighboring cache entries that can change independently.
  // At 1x, only this job can change the terrain; overlay into fresh rows.
  if (z === 1 && job.base?.engine === engineId) {
    return { grid: job.base.grid.map(row => row.slice()), lifts: job.base.lifts };
  }
  const samples = Array.from({ length: rows }, (_, r) => Array.from({ length: cols }, (_, c) => {
    const i = r * cols + c;
    const s = job.cells[i]?.value;
    if (z === 1 || nether || !s || c === hc && r === hr || s.mat === "path" || s.mat.startsWith("wood")) return s;
    const x = px + (c - hc) * z, wz = pz + (r - hr) * z;
    for (let d = 1; d < z; d++) {
      const off = d > z / 2 ? d - z : d;
      const hit = surfaceCache.get(cacheKey(dim.id, x + off, wz + off));
      if (!hit?.value || system.currentTick - hit.tick >= CACHE_TTL) continue;
      const a = hit.value;
      if (a.mat === "path" || s.water && a.mat.startsWith("wood") || !s.water && a.water) return a;
    }
    return s;
  }));
  const frame = paintSurface(engineId, samples, { zoom: z, dimId: dim.id });
  if (z === 1) job.base = { engine: engineId, lifts: frame.lifts, grid: frame.grid.map(row => row.slice()) };
  return frame;
}

export function terrainGrid(dim, py, cols, rows, px, pz, zoom = 1, raised = false) {
  const z = Math.max(1, Math.min(4, Math.round(Number(zoom) || 1)));
  return terrainFrame(dim, py, cols, rows, px, pz, z, raised, dim).grid;
}

function dimLabel(dimId) {
  if (dimId === "minecraft:nether") return "§cNether";
  if (dimId === "minecraft:the_end") return "§5End";
  if (dimId === "qol:mars") return "§dMars";
  if (dimId === "qol:zoo") return "§eZoo";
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

export function contextLines(player, cfg, modeLabel, hostileCount = 0, detector = null, others) {
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const zoom = /Scanner|Ping|Layer|Slice/.test(modeLabel) ? 1 : Math.max(1, Math.min(4, Math.round(Number(cfg?.mapZoom) || 1)));
  const lines = [];
  if (cfg?.mapCoords !== false) {
    lines.push(`§f${px}, ${py}, ${pz}  §7${facing8(player)}${zoom > 1 ? `  §b${zoom}x` : ""}`);
  }
  if (cfg?.mapContext !== false) {
    const parts = [modeLabel || dimLabel(player.dimension?.id)];
    if (hostileCount > 0) parts.push(`§c!${hostileCount}`);
    const dimId = player.dimension?.id;
    let marker = "";
    if (detector && detector.name) {
      marker = `${detector.color}${detector.icon} ${detector.name} ${detector.dist}m ${detector.dir}${detector.vArrow}${detector.dy ? Math.abs(detector.dy) : ""}`;
    } else {
      let bestD = Infinity;
      const death = getDeath(player);
      if (cfg?.deathCoords && death && death.dim === dimId && deathFresh(death)) {
        const b = bearingText(px, pz, death.x, death.z);
        if (b.dist < bestD) { bestD = b.dist; marker = `§5☠ ${b.dist}m ${b.dir}`; }
      }
      const wp = getWaypoint(player);
      if (wp && wp.dim === dimId) {
        const b = bearingText(px, pz, wp.x, wp.z);
        if (b.dist < bestD) { bestD = b.dist; marker = `§b★ ${b.dist}m ${b.dir}`; }
      }
      if (!marker) {
        others ??= otherPlayersInDim(player);
        let nearP = null, nearPD = Infinity;
        for (const op of others) {
          const loc = op.location;
          const b = bearingText(px, pz, loc.x, loc.z);
          if (b.dist < nearPD) { nearPD = b.dist; nearP = { name: String(op.name ?? "Player").slice(0, 12), ...b }; }
        }
        if (nearP) marker = `§b☺ ${nearP.name} ${nearP.dist}m ${nearP.dir}`;
      }
      if (!marker && cfg?.mapSpawn) {
        try {
          const sp = player.getSpawnPoint();
          if (sp && sp.dimension?.id === dimId) {
            const b = bearingText(px, pz, sp.x, sp.z);
            if (b.dist > 8) marker = `§d⌂ ${b.dist}m ${b.dir}`;
          }
        } catch {}
      }
    }
    if (marker) parts.push(marker);
    lines.push(parts.join("  "));
  }
  return lines.join("\n");
}

function drawWaypoints(grid, player, cfg, hc, hr, shape, zoom, lifts, reserved) {
  const dim = player.dimension;
  const px = snap(player.location.x, zoom);
  const pz = snap(player.location.z, zoom);
  if (cfg.mapSpawn) {
    try {
      const sp = player.getSpawnPoint();
      if (sp && sp.dimension?.id === dim.id) putMarker(grid, hc, hr, px, pz, sp.x, sp.z, GLYPH_SPAWN, true, shape, zoom, lifts, reserved);
    } catch {}
  }
  const wp = getWaypoint(player);
  if (wp && wp.dim === dim.id) {
    putMarker(grid, hc, hr, px, pz, wp.x, wp.z, GLYPH_WP, true, shape, zoom, lifts, reserved);
  }
  const death = getDeath(player);
  if (cfg.deathCoords && death && death.dim === dim.id && deathFresh(death)) {
    putMarker(grid, hc, hr, px, pz, death.x, death.z, GLYPH_DEATH, true, shape, zoom, lifts, reserved);
  }
}

// Snap the lattice (and every marker) to one world phase. Walking a single
// block at 4x must not replace all 3025 samples with a different lattice.
function snap(pos, zoom) {
  return Math.floor((Math.floor(pos) + (zoom - 1) / 2) / zoom) * zoom;
}

export function renderMapHud(player, cfg, view, shape = "circle", others, needCount = true) {
  const dim = player.dimension;
  const py = Math.floor(player.location.y);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const zoom = Math.max(1, Math.min(4, Math.round(Number(cfg?.mapZoom) || 1)));
  const px = snap(player.location.x, zoom), pz = snap(player.location.z, zoom);
  const activeShape = view?.giant ? "square" : resolveShape(shape);

  const engine = resolveSurfaceEngine(cfg, dim.id);
  const { grid, lifts } = terrainFrame(dim, py, cols, rows, px, pz, zoom, engine.id, player.id, activeShape);
  const reserved = {
    cells: new Set(),
    radius: (cfg.mapPointer ?? 2) >= 2 ? 2.6 : cfg.mapPointer === 1 ? 1 : 0,
  };
  drawWaypoints(grid, player, cfg, hc, hr, activeShape, zoom, lifts, reserved);
  stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, activeShape);

  const entityStyle = cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1);
  const mobs = entityStyle > 0 || needCount
    ? radarMobs(player, Math.max(Math.max(hc, hr) * zoom * 1.45, 64), others ?? otherPlayersInDim(player)) : null;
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
      use2x2: cols >= 45 && rows >= 45,
      shape: activeShape,
      edgeTrack: cfg.mapEdgeTrack !== false,
      reserved: reserved.cells,
      pointer: cfg.mapPointer ?? 2,
    });
  }

  maskShape(grid, activeShape);

  return { gridText: gridToText(grid), hostiles, modeLabel: dimLabel(dim.id) + " " + engine.badge, projection: engine.projection, engine: engine.id, detector: null };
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
  const plane = samplePlane(player.id, player.dimension, {
    kind: "top", key: ["top", px, pz, cols, rows].join("/"), cols, rows,
    ttl: 60, refresh: 10, stride: 1,
    position: (c, r) => [px + c - (cols >> 1), pz + r - (rows >> 1)],
    read: (reader, x, z) => solidTop(reader, x, z, minY),
  });
  if (!plane.done) return null;
  let top;
  for (const cell of plane.cells) if (cell?.value != null && (top == null || cell.value > top)) top = cell.value;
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
