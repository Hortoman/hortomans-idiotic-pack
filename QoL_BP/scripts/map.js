import { world, system } from "@minecraft/server";
import { getDeath, isPassThrough } from "./util.js";
import { getWaypoint } from "./config.js";
import { nearbyMobs, drawMobIcons, countHostiles } from "./mobs.js";

// Standard tinted Unicode block glyphs (§ color codes render crisp colors on Android).
export const PX = "█";
export const SPACER = "";
export const ORE_UP = "▀";
export const ORE_DN = "▄";
export const GLYPH_CROSS = "█";
export const GLYPH_SPAWN = "█";
export const GLYPH_DEATH = "█";
export const GLYPH_WP = "█";

// Aspect-ratio-corrected visual-square minimap sizes for █ (w/h ≈ 0.74 at scale 0.40, line_padding -1)
export const MINI = [
  { cols: 25, rows: 19, code: "c", name: "Compact 25x19" },
  { cols: 33, rows: 25, code: "m", name: "Medium 33x25" },
  { cols: 41, rows: 31, code: "l", name: "Large 41x31" },
];
export const miniView = (cfg) => MINI[cfg?.mapSize] ?? MINI[0];
export const CORNERS = ["TL", "TR", "BL", "BR"];

// 3-shade palette [bright, mid, dark] for crisp NW diagonal elevation shading
const RULES = [
  [/water|kelp|seagrass/, "§b", "§9", "§1", "water"],
  [/lava|magma/, "§c", "§4", "§m", "lava"],
  [/snow|ice/, "§f", "§i", "§7", "snow"],
  [/sand|suspicious/, "§e", "§h", "§n", "sand"],
  [/leaves|azalea|vine|lily|moss|fern|bush/, "§a", "§2", "§2", "forest"],
  [/grass|mycelium|podzol/, "§a", "§q", "§2", "grass"],
  [/_log|_wood|planks|mangrove_roots|bamboo/, "§g", "§n", "§j", "wood"],
  [/netherrack|crimson|warped|nylium|soul|basalt|blackstone|nether_brick|wart/, "§c", "§m", "§j", "nether"],
  [/end_stone|purpur|chorus/, "§f", "§h", "§8", "end"],
  [/terracotta|clay|mud|dirt|farmland|path/, "§h", "§n", "§j", "dirt"],
  [/deepslate|obsidian|bedrock|tuff/, "§7", "§8", "§j", "rock"],
  [/stone|cobble|andesite|diorite|granite|ore|gravel|calcite|dripstone/, "§i", "§7", "§8", "rock"],
];
const FALLBACK = ["§i", "§7", "§8", "rock"];
const colorCache = new Map();

function rule(id) {
  let r = colorCache.get(id);
  if (!r) {
    const short = id.replace("minecraft:", "");
    const m = RULES.find((x) => x[0].test(short));
    r = m ? [m[1], m[2], m[3], m[4]] : FALLBACK;
    colorCache.set(id, r);
  }
  return r;
}

// 4-tier water colour by depth
export function waterShade(depth) {
  return depth <= 2 ? "§b" : depth <= 4 ? "§s" : depth <= 7 ? "§9" : "§1";
}

function surface(dim, x, z) {
  try {
    let b = dim.getTopmostBlock({ x, z });
    if (!b) return null;
    if (isPassThrough(b.typeId)) {
      for (let n = 0; n < 24; n++) {
        b = dim.getBlock({ x, y: b.y - 1, z });
        if (!b) return null;
        if (!(b.isAir || b.isLiquid || isPassThrough(b.typeId))) break;
      }
      if (b.isAir || b.isLiquid || isPassThrough(b.typeId)) return null;
    }
    const liquidAt = (y) => { try { return !!dim.getBlock({ x, y, z })?.isLiquid; } catch { return false; } };
    if (b.isLiquid) return { id: b.typeId, y: b.y, depth: 1 };
    if (!liquidAt(b.y + 1)) return { id: b.typeId, y: b.y };
    let lo = b.y + 1;
    let stride = 1;
    let hi = lo + stride;
    while (liquidAt(hi) && stride < 512) { lo = hi; stride *= 2; hi = lo + stride; }
    while (hi - lo > 1) {
      const mid = (lo + hi) >> 1;
      if (liquidAt(mid)) lo = mid; else hi = mid;
    }
    const top = dim.getBlock({ x, y: lo, z });
    return { id: top ? top.typeId : "minecraft:water", y: lo, depth: lo - b.y };
  } catch { return null; }
}

function floorAt(dim, x, y, z) {
  try {
    for (let dy = 1; dy >= -6; dy--) {
      const b = dim.getBlock({ x, y: y + dy, z });
      if (b && !b.isAir && !isPassThrough(b.typeId)) return { id: b.typeId, y: y + dy };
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
      if (b && !b.isAir && !b.isLiquid && !isPassThrough(b.typeId) && !TREE.test(b.typeId.replace("minecraft:", ""))) covered = true;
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
  const rx = Math.max(0.5, hc + 0.15), ry = Math.max(0.5, hr + 0.15);
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (((c - hc) / rx) ** 2 + ((r - hr) / ry) ** 2 > 1) grid[r][c] = [null, ""];
    }
  }
  return grid;
}

function putMarker(grid, half, halfRows, px, pz, x, z, col, ch, clamp, circular = false) {
  let dx = x - px, dz = z - pz;
  if (circular) {
    const maxRx = Math.max(0.5, half - 0.6);
    const maxRy = Math.max(0.5, halfRows - 0.6);
    const dist = Math.hypot(dx / maxRx, dz / maxRy);
    if (dist > 1) {
      if (!clamp) return;
      dx /= dist;
      dz /= dist;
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
  grid[r][c] = [col, ch];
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
  grid[r][c] = [LAVA_COLS.has(under[0]) ? "§0" : "§c", PX];
}

function stampEdgeAim(grid, half, player, halfRows, circular) {
  let yaw = 0;
  try { yaw = (((player.getRotation().y % 360) + 360) % 360); } catch {}
  const rad = (yaw * Math.PI) / 180;
  const dx = -Math.sin(rad), dz = Math.cos(rad);
  let r, c;
  if (circular) {
    const rx = Math.max(0.5, half - 0.6), ry = Math.max(0.5, halfRows - 0.6);
    c = Math.round(half + dx * rx);
    r = Math.round(halfRows + dz * ry);
  } else {
    const t = Math.min(half / Math.max(Math.abs(dx), 1e-6), halfRows / Math.max(Math.abs(dz), 1e-6));
    c = Math.round(half + dx * t);
    r = Math.round(halfRows + dz * t);
  }
  c = Math.min((grid[0]?.length ?? 1) - 1, Math.max(0, c));
  r = Math.min(grid.length - 1, Math.max(0, r));
  grid[r][c] = ["§f", PX];
}

export function stampPlayer(grid, half, player, mode = 2, halfRows = half, circular = false) {
  if (mode <= 0) return;
  if (mode === 1) {
    if (grid[halfRows]?.[half]) grid[halfRows][half] = ["§f", GLYPH_CROSS];
  } else if (mode >= 3) {
    stampEdgeAim(grid, half, player, halfRows, circular);
  }
}

// 3-shade NW diagonal elevation terrain grid
export function terrainGrid(dim, py, cols, rows, x0, z0, glyph = PX) {
  const nether = dim.id === "minecraft:nether";
  const sample = (cx, cz) => (nether ? floorAt(dim, x0 + cx, py, z0 + cz) : surface(dim, x0 + cx, z0 + cz));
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
      if (!s) { row.push(["§0", glyph]); west = null; continue; }
      const [hi, mid, lo, cat] = rule(s.id);
      if (cat === "water" && s.depth !== undefined) {
        row.push([waterShade(s.depth), glyph]);
        west = s;
        continue;
      }
      let col;
      if (nether) col = s.y > py + 1 ? lo : s.y < py - 1 ? hi : mid;
      else {
        const dn = north[c] ? s.y - north[c].y : 0;
        const dw = west ? s.y - west.y : 0;
        const slope = dn + dw;
        col = slope > 0 ? hi : slope < 0 ? lo : mid;
      }
      row.push([col, glyph]);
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

function bearingText(px, pz, tx, tz) {
  const dx = tx - px, dz = tz - pz;
  const dist = Math.round(Math.hypot(dx, dz));
  const deg = ((Math.atan2(-dx, dz) * 180) / Math.PI + 360) % 360;
  const dir = ["S", "SW", "W", "NW", "N", "NE", "E", "SE"][Math.round(deg / 45) % 8];
  return { dist, dir };
}

export function contextLines(player, cfg, modeLabel, hostileCount = 0) {
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const lines = [];
  if (cfg?.mapCoords !== false) {
    lines.push(`§f${px}, ${py}, ${pz}  §7${facing8(player)}`);
  }
  if (cfg?.mapContext !== false) {
    const parts = [modeLabel || dimLabel(player.dimension?.id)];
    if (hostileCount > 0) parts.push(`§c!${hostileCount}`);
    const dimId = player.dimension?.id;
    let marker = "";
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
    if (marker) parts.push(marker);
    lines.push(parts.join("  "));
  }
  return lines.join("\n");
}

function drawWaypoints(grid, player, cfg, hc, hr, circular) {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const pz = Math.floor(player.location.z);
  if (cfg.mapSpawn) {
    try {
      const sp = player.getSpawnPoint();
      if (sp && sp.dimension?.id === dim.id) putMarker(grid, hc, hr, px, pz, sp.x, sp.z, "§d", GLYPH_SPAWN, true, circular);
    } catch {}
  }
  const wp = getWaypoint(player);
  if (wp && wp.dim === dim.id) {
    putMarker(grid, hc, hr, px, pz, wp.x, wp.z, "§b", GLYPH_WP, true, circular);
  }
  const death = getDeath(player);
  if (cfg.deathCoords && death && death.dim === dim.id && deathFresh(death)) {
    putMarker(grid, hc, hr, px, pz, death.x, death.z, "§5", GLYPH_DEATH, true, circular);
  }
}

export function renderMapHud(player, cfg, view, shape = "circle") {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const circular = shape === "circle" && !view?.giant;

  const grid = terrainGrid(dim, py, cols, rows, px - hc, pz - hr, PX);
  if (circular) maskCircle(grid);

  const mobs = nearbyMobs(player, Math.max(hc, hr) * 1.45);
  const hostiles = countHostiles(mobs);
  const entityStyle = cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1);
  if (entityStyle > 0) {
    drawMobIcons(grid, mobs, (e) => {
      const l = e.location;
      if (Math.abs(l.y - py) > 24) return null;
      const cx = l.x - px + hc, cz = l.z - pz + hr;
      return cx < -1 || cz < -1 || cx > cols + 1 || cz > rows + 1 ? null : [cx, cz];
    }, { style: entityStyle, use2x2: cols >= 33 && rows >= 25, circular });
  }

  drawWaypoints(grid, player, cfg, hc, hr, circular);
  stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, circular);
  if (circular) maskCircle(grid); // ensure no stray 2x2 corner pokes outside rim

  return { gridText: gridToText(grid), hostiles, modeLabel: dimLabel(dim.id) };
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
    for (let n = 0; b && n < 24 && b.y > minY && (isPassThrough(b.typeId) || TREE.test(b.typeId.replace("minecraft:", ""))); n++) b = dim.getBlock({ x, y: b.y - 1, z });
    return b ? b.y : undefined;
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
