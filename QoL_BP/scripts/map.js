import { world, system } from "@minecraft/server";
import { getDeath, isPassThrough } from "./util.js";
import { getWaypoint } from "./config.js";
import { nearbyMobs, drawMobIcons, countHostiles } from "./mobs.js";
import { tileFor, WATER_TILES, RADAR } from "./map_atlas.js";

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
  [/ice/, "ice"],
  [/red_sand/, "red_sand"],
  [/sand|suspicious_sand/, "sand"],
  [/farmland/, "farmland"],
  [/grass_path|dirt_path/, "path"],
  [/mud/, "mud"],
  [/clay/, "clay"],
  [/dirt|rooted_dirt/, "dirt"],
  [/red_terracotta|red_concrete|brick|nether_brick|mangrove_planks/, "red_terracotta"],
  [/orange_terracotta|orange_concrete/, "orange_terracotta"],
  [/white_terracotta|white_concrete|calcite|quartz_block|bone_block/, "white_terracotta"],
  [/brown_terracotta|brown_concrete/, "brown_terracotta"],
  [/terracotta|concrete/, "terracotta"],
  [/crimson_(planks|stem|hyphae|nylium|wart)/, "wood_crimson"],
  [/warped_(planks|stem|hyphae|nylium|wart)/, "wood_warped"],
  [/dark_oak|spruce_(planks|log|wood)|log2/, "wood_dark"],
  [/birch_(planks|log|wood)|bamboo/, "wood_birch"],
  [/_log$|_wood$|planks|mangrove_roots|fence|door|chest|barrel|bed|bookshelf/, "wood_oak"],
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
  return isPassThrough(typeId) || TRANSPARENT_TOP.test(short);
}

function isWaterBlock(b) {
  return !!b && b.isLiquid && !/lava/.test(b.typeId);
}

function surface(dim, x, z) {
  try {
    let b = dim.getTopmostBlock({ x, z });
    if (!b) return null;
    let by = b.y ?? b.location?.y;
    if (isSkippableTop(b.typeId)) {
      for (let n = 0; n < 32; n++) {
        b = dim.getBlock({ x, y: by - 1, z });
        if (!b) return null;
        by = b.y ?? b.location?.y;
        if (!b.isAir && !isSkippableTop(b.typeId)) break;
      }
      if (b.isAir || isSkippableTop(b.typeId)) return null;
    }
    const liquidAt = (y) => { try { return !!dim.getBlock({ x, y, z })?.isLiquid; } catch { return false; } };
    if (b.isLiquid) {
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
    while (liquidAt(hi) && stride < 512) { lo = hi; stride *= 2; hi = lo + stride; }
    while (hi - lo > 1) {
      const mid = (lo + hi) >> 1;
      if (liquidAt(mid)) lo = mid; else hi = mid;
    }
    const top = dim.getBlock({ x, y: lo, z });
    const water = !top || !/lava/.test(top.typeId);
    return { id: top ? top.typeId : "minecraft:water", y: lo, depth: lo - by, water };
  } catch { return null; }
}

// ---- Incremental surface cache (cap 10000, evict oldest 1000, TTL 200 ticks, refresh budget per render)
const CACHE_CAP = 10000;
const CACHE_EVICT = 1000;
const CACHE_TTL = 200;
const REFRESH_BUDGET = 140;
const surfaceCache = new Map();

function cacheKey(dimId, x, z) {
  return `${dimId}|${x},${z}`;
}

function invalidateColumn(dimId, x, z) {
  for (let dx = -1; dx <= 1; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      surfaceCache.delete(cacheKey(dimId, x + dx, z + dz));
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
}

function cachedSurface(dim, x, z, tick, budget) {
  const k = cacheKey(dim.id, x, z);
  const hit = surfaceCache.get(k);
  if (hit) {
    if (tick - hit.tick < CACHE_TTL || budget.left <= 0) return hit.val;
    budget.left--;
  }
  const val = surface(dim, x, z);
  if (surfaceCache.size >= CACHE_CAP) {
    let n = 0;
    for (const oldKey of surfaceCache.keys()) {
      surfaceCache.delete(oldKey);
      if (++n >= CACHE_EVICT) break;
    }
  }
  surfaceCache.set(k, { val, tick });
  return val;
}

function floorAt(dim, x, y, z) {
  try {
    for (let dy = 1; dy >= -6; dy--) {
      const b = dim.getBlock({ x, y: y + dy, z });
      if (b && !b.isAir && !isSkippableTop(b.typeId)) return { id: b.typeId, y: y + dy, water: isWaterBlock(b), depth: 1 };
    }
  } catch {}
  return null;
}

const TREE = /leaves|_log$|_wood$|^log$|^log2$|_stem$|_hyphae$|vine|azalea|mangrove|bamboo|cactus|^kelp|seagrass|fungus|wart_block|shroomlight|^(short_|tall_)?grass$|^tallgrass$|^large_fern$|^fern$|^short_dry_grass$|^tall_dry_grass$|bush|flower|sapling|lily|cocoa|snow_layer|^web$|^cobweb$/;
const ugState = new Map();
const DWELL = 20;

function isUnderground(player) {
  const dim = player.dimension;
  if (dim.id === "minecraft:nether") return true;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  let covered = false;
  try {
    const maxY = Math.min(py + 32, (dim.heightRange?.max ?? 320) - 1);
    for (let y = py + 2; y <= maxY && !covered; y++) {
      const b = dim.getBlock({ x: px, y, z: pz });
      if (b && !b.isAir && !b.isLiquid && !isSkippableTop(b.typeId) && !TREE.test(b.typeId.replace("minecraft:", ""))) covered = true;
    }
  } catch {}
  const now = system.currentTick;
  const st = ugState.get(player.id);
  if (!st) { ugState.set(player.id, { on: covered, cand: covered, since: now }); return covered; }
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

export function mapForget(id) { ugState.delete(id); }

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

export function maskCircle(grid) {
  const rows = grid.length, cols = grid[0]?.length ?? 0;
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const rLim = Math.max(0.5, Math.min(hc, hr) - 0.35);
  const r2 = rLim * rLim;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const dx = c - hc, dy = r - hr;
      if (dx * dx + dy * dy > r2) grid[r][c] = [null, ""];
    }
  }
  return grid;
}

function putMarker(grid, half, halfRows, px, pz, x, z, ch, clamp, circular = false, zoom = 1) {
  let dx = (x - px) / zoom, dz = (z - pz) / zoom;
  if (circular) {
    const maxR = Math.max(0.5, Math.min(half, halfRows) - 0.85);
    const dist = Math.hypot(dx, dz);
    if (dist > maxR) {
      if (!clamp) return;
      dx = (dx / dist) * maxR;
      dz = (dz / dist) * maxR;
    }
  }
  let c = Math.round(dx) + half;
  let r = Math.round(dz) + halfRows;
  const maxR = grid.length - 1, maxC = (grid[0]?.length ?? 1) - 1;
  if (c < 0 || r < 0 || c > maxC || r > maxR) {
    if (!clamp) return;
    c = Math.min(maxC, Math.max(0, c));
    r = Math.min(maxR, Math.max(0, r));
  }
  grid[r][c] = [null, ch];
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

function stampEdgeAim(grid, half, player, halfRows, circular) {
  let yaw = 0;
  try { yaw = (((player.getRotation().y % 360) + 360) % 360); } catch {}
  const rad = (yaw * Math.PI) / 180;
  const dx = -Math.sin(rad), dz = Math.cos(rad);
  let r, c;
  if (circular) {
    const radLim = Math.max(0.5, Math.min(half, halfRows) - 0.85);
    c = Math.round(half + dx * radLim);
    r = Math.round(halfRows + dz * radLim);
  } else {
    const t = Math.min(half / Math.max(Math.abs(dx), 1e-6), halfRows / Math.max(Math.abs(dz), 1e-6));
    c = Math.round(half + dx * t);
    r = Math.round(halfRows + dz * t);
  }
  c = Math.min((grid[0]?.length ?? 1) - 1, Math.max(0, c));
  r = Math.min(grid.length - 1, Math.max(0, r));
  grid[r][c] = [null, RADAR.aim];
}

export function stampPlayer(grid, half, player, mode = 2, halfRows = half, circular = false) {
  if (mode <= 0) return;
  if (mode === 1) {
    if (grid[halfRows]?.[half]) grid[halfRows][half] = [null, GLYPH_CROSS];
  } else if (mode >= 3) {
    stampEdgeAim(grid, half, player, halfRows, circular);
  }
}

// 4-level cartographic NW relief terrain grid with zoom stride (1..4) and incremental surface cache.
export function terrainGrid(dim, py, cols, rows, px, pz, zoom = 1) {
  const z = Math.max(1, Math.min(4, Math.round(Number(zoom) || 1)));
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const nether = dim.id === "minecraft:nether";
  const tick = system.currentTick ?? 0;
  const budget = { left: REFRESH_BUDGET };
  const sample = (c, r) => {
    const wx = Math.floor(px + (c - hc) * z);
    const wz = Math.floor(pz + (r - hr) * z);
    return nether ? floorAt(dim, wx, py, wz) : cachedSurface(dim, wx, wz, tick, budget);
  };

  const grid = [];
  let north = [];
  for (let c = 0; c < cols; c++) north.push(sample(c, -1));
  for (let r = 0; r < rows; r++) {
    const row = [];
    const cur = [];
    let west = sample(-1, r);
    for (let c = 0; c < cols; c++) {
      const s = sample(c, r);
      cur.push(s);
      if (!s) { row.push([null, tileFor("obsidian", 3)]); west = null; continue; }
      if (s.water) {
        const idx = Math.min(7, Math.max(0, (s.depth ?? 1) - 1));
        row.push([null, WATER_TILES[idx]]);
        west = s;
        continue;
      }
      const mat = materialOf(s.id);
      let shade = 1;
      if (nether) {
        shade = s.y > py + 2 ? 3 : s.y > py ? 2 : s.y < py - 1 ? 0 : 1;
      } else {
        const dn = north[c] ? s.y - north[c].y : 0;
        const dw = west ? s.y - west.y : 0;
        const slope = dn + dw;
        if (dn <= -2 || dw <= -2 || slope <= -2) shade = 3;
        else if (dn >= 2 || dw >= 2 || slope > 0) shade = 0;
        else if (slope < 0) shade = 2;
        else shade = 1;
      }
      row.push([null, tileFor(mat, shade)]);
      west = s;
    }
    grid.push(row);
    north = cur;
  }
  return grid;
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

export function contextLines(player, cfg, modeLabel, hostileCount = 0, detector = null) {
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const zoom = Math.max(1, Math.min(4, Math.round(Number(cfg?.mapZoom) || 1)));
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
      marker = `${detector.color}${detector.icon} ${detector.name} ${detector.dist}m ${detector.vArrow}${detector.dir}`;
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

function drawWaypoints(grid, player, cfg, hc, hr, circular, zoom = 1) {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const pz = Math.floor(player.location.z);
  if (cfg.mapSpawn) {
    try {
      const sp = player.getSpawnPoint();
      if (sp && sp.dimension?.id === dim.id) putMarker(grid, hc, hr, px, pz, sp.x, sp.z, GLYPH_SPAWN, true, circular, zoom);
    } catch {}
  }
  const wp = getWaypoint(player);
  if (wp && wp.dim === dim.id) {
    putMarker(grid, hc, hr, px, pz, wp.x, wp.z, GLYPH_WP, true, circular, zoom);
  }
  const death = getDeath(player);
  if (cfg.deathCoords && death && death.dim === dim.id && deathFresh(death)) {
    putMarker(grid, hc, hr, px, pz, death.x, death.z, GLYPH_DEATH, true, circular, zoom);
  }
}

export function renderMapHud(player, cfg, view, shape = "circle") {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const zoom = view?.giant ? 1 : Math.max(1, Math.min(4, Math.round(Number(cfg?.mapZoom) || 1)));
  const circular = shape === "circle" && !view?.giant;

  const grid = terrainGrid(dim, py, cols, rows, px, pz, zoom);
  if (circular) maskCircle(grid);

  const mobs = nearbyMobs(player, Math.max(hc, hr) * zoom * 1.45);
  const hostiles = countHostiles(mobs);
  const entityStyle = cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1);
  if (entityStyle > 0) {
    drawMobIcons(grid, mobs, (e) => {
      const l = e.location;
      if (Math.abs(l.y - py) > 24 + zoom * 4) return null;
      const cx = (l.x - px) / zoom + hc, cz = (l.z - pz) / zoom + hr;
      return cx < -1 || cz < -1 || cx > cols + 1 || cz > rows + 1 ? null : [cx, cz];
    }, { style: entityStyle, use2x2: cols >= 45 && rows >= 45, circular });
  }

  drawWaypoints(grid, player, cfg, hc, hr, circular, zoom);
  stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, circular);
  if (circular) maskCircle(grid);

  return { gridText: gridToText(grid), hostiles, modeLabel: dimLabel(dim.id), detector: null };
}

export function renderTerrain(player, cfg, view) {
  const { gridText } = renderMapHud(player, cfg, view, cfg?.mapShape === 1 ? "square" : "circle");
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  return gridText + (cfg?.mapCoords === false ? "" : `\n§f${px}, ${py}, ${pz}`);
}

function solidTop(dim, x, z, minY) {
  try {
    let b = dim.getTopmostBlock({ x, z });
    for (let n = 0; b && n < 24 && (b.y ?? b.location?.y) > minY && (isSkippableTop(b.typeId) || TREE.test(b.typeId.replace("minecraft:", ""))); n++) b = dim.getBlock({ x, y: (b.y ?? b.location?.y) - 1, z });
    return b ? (b.y ?? b.location?.y) : undefined;
  } catch { return undefined; }
}

export function areaTop(player, cols, rows, minY) {
  const px = Math.floor(player.location.x), pz = Math.floor(player.location.z);
  let top;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const y = solidTop(player.dimension, px + c - ((cols - 1) >> 1), pz + r - ((rows - 1) >> 1), minY);
    if (y !== undefined && (top === undefined || y > top)) top = y;
  }
  return top;
}

export function surfaceChance(player, y, minY) {
  const px = Math.floor(player.location.x), pz = Math.floor(player.location.z);
  let open = 0, n = 0;
  for (let r = -10; r <= 10; r++) for (let c = -10; c <= 10; c++) {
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
