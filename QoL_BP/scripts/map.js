import { world, system } from "@minecraft/server";
import { getDeath, isPassThrough } from "./util.js";
import { nearbyMobs, drawMobs } from "./mobs.js";

// The HUD map is always 1 block per cell, drawn at ONE text scale (RP font_scale_factor 0.4, label letter "b").
// cfg.mapSize picks the minimap: Normal 41x23 or Large 61x33 cells (1.9.9: the old 15 / 21 / 27 detail levels are
// gone). The Huge map (101x45, hud.js `HUGE`) is a separate activate-only mode. sidemap.js shows the whole world
// height in the map settings form.
export const MINI = [{ cols: 41, rows: 23, name: "Normal 41x23" }, { cols: 61, rows: 33, name: "Large 61x33" }];
export const miniView = (cfg) => MINI[cfg?.mapSize] ?? MINI[0];
export const CORNERS = ["TL", "TR", "BL", "BR"];

// Muted palette built from Bedrock's material colour codes (§h-§u) plus the darker classic codes.
// [pattern, light shade, dark shade, category, flat-terrain-uses-dark]
const RULES = [
  [/water|kelp|seagrass/, "§t", "§1", "water", true],
  [/lava|magma/, "§4", "§m", "lava", false],
  [/snow|ice/, "§i", "§7", "snow", false],
  [/sand|suspicious/, "§h", "§n", "sand", false],
  [/leaves|azalea|vine|lily|moss|fern|bush/, "§2", "§2", "forest", false],
  [/grass|mycelium|podzol/, "§q", "§2", "grass", false],
  [/_log|_wood|planks|mangrove_roots|bamboo/, "§n", "§j", "forest", false],
  [/netherrack|crimson|warped|nylium|soul|basalt|blackstone|nether_brick|wart/, "§m", "§j", "nether", false],
  [/end_stone|purpur|chorus/, "§h", "§8", "end", false],
  [/terracotta|clay|mud|dirt|farmland|path/, "§n", "§j", "dirt", false],
  [/deepslate|obsidian|bedrock|tuff/, "§8", "§j", "rock", false],
  [/stone|cobble|andesite|diorite|granite|ore|gravel|calcite|dripstone/, "§7", "§8", "rock", false],
];
const FALLBACK = ["§7", "§8", "rock", false];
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


// Top of the column as the player sees it. getTopmostBlock skips liquids, so on its own it reports the
// seafloor; a liquid column is contiguous, so its real surface is found by galloping upward, then
// bisecting (about 8 block reads instead of one per block of depth).
// Water colour by depth in blocks: up to 3 = cyan (lightest), 4-6 = blue, 7+ = dark blue (darkest).
export function waterShade(depth) {
  return depth <= 3 ? "§b" : depth <= 6 ? "§9" : "§1";
}

function surface(dim, x, z) {
  try {
    let b = dim.getTopmostBlock({ x, z });
    if (!b) return null;
    // Torches, rails, signs... read as air: draw what they stand on or hang beside instead.
    if (isPassThrough(b.typeId)) {
      for (let n = 0; n < 24; n++) {
        b = dim.getBlock({ x, y: b.y - 1, z });
        if (!b) return null;
        if (!(b.isAir || b.isLiquid || isPassThrough(b.typeId))) break;
      }
      if (b.isAir || b.isLiquid || isPassThrough(b.typeId)) return null;
    }
    const liquidAt = (y) => { try { return !!dim.getBlock({ x, y, z })?.isLiquid; } catch { return false; } };
    if (b.isLiquid) return { id: b.typeId, y: b.y };
    if (!liquidAt(b.y + 1)) return { id: b.typeId, y: b.y };
    let lo = b.y + 1; // known liquid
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

// Nether: the roof is bedrock, so the overworld-style view shows the floor around the player instead.
function floorAt(dim, x, y, z) {
  try {
    for (let dy = 1; dy >= -6; dy--) {
      const b = dim.getBlock({ x, y: y + dy, z });
      if (b && !b.isAir && !isPassThrough(b.typeId)) return { id: b.typeId, y: y + dy };
    }
  } catch {}
  return null;
}

// ---- Which view is active ------------------------------------------------------------------
// Auto mode: sonar when you are COVERED, overworld map in the open. Covered = the Nether, or any solid block above
// you that is not part of a tree (caves, mountains, houses, roofs, bridges). Leaves, logs, vines and other plants are
// ignored (1.9.0: before, only rock and dirt counted, so buildings kept the overworld map). Switching needs the
// new state to hold for DWELL ticks (counted from when it first appeared) so walking under an eave or a cave mouth does not flicker.
const TREE = /leaves|_log$|_wood$|^log$|^log2$|_stem$|_hyphae$|vine|azalea|mangrove|bamboo|cactus|^kelp|seagrass|fungus|wart_block|shroomlight|^(short_|tall_)?grass$|^tallgrass$|^large_fern$|^fern$|^short_dry_grass$|^tall_dry_grass$|bush|flower|sapling|lily|cocoa|snow_layer|^web$|^cobweb$/;
const ugState = new Map(); // playerId -> { on, since }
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
  if (covered === st.on) st.cand = covered; // nothing to change
  else if (st.cand !== covered) { st.cand = covered; st.since = now; } // a new state starts to hold
  else if (now - st.since >= DWELL) { st.on = covered; }
  return st.on;
}

// cfg.mapView: 0 = auto, 1 = overworld map, 2 = sonar
export function pickView(player, cfg) {
  if (cfg.mapView === 1) return "over";
  if (cfg.mapView === 2) return "sonar";
  return isUnderground(player) ? "sonar" : "over";
}

export function mapForget(id) { ugState.delete(id); }

// ---- Shared helpers ------------------------------------------------------------------------
export function facing(player) {
  try {
    const yaw = ((player.getRotation().y % 360) + 360) % 360;
    return ["S", "W", "N", "E"][Math.round(yaw / 90) % 4];
  } catch { return "?"; }
}

// Joins a 2D array of colour-coded glyph cells into text, only emitting a colour code when it changes.
function gridToText(grid) {
  return grid.map((row) => {
    let out = "";
    let last = "";
    for (const [col, ch] of row) {
      if (col !== last) { out += col; last = col; }
      out += ch;
    }
    return out;
  }).join("\n");
}

function putMarker(grid, half, halfRows, px, pz, x, z, col, ch, clamp) {
  let c = Math.round(x - px) + half;
  let r = Math.round(z - pz) + halfRows;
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

// Coordinates line under the map; empty when the player turned map coordinates off.
export function footerLine(px, py, pz, cfg) {
  return cfg && cfg.mapCoords === false ? "" : `§8${px} ${py} ${pz}`;
}

// ---- Player marker ---------------------------------------------------------------------------
// Only ordinary █ cells are used, so the grid never changes width. Dots are bright red, or black on lava. cfg.mapPointer:
//   0 none   - nothing drawn for the player
//   1 simple - one dot on your own cell
//   2 close  - your dot plus a second dot on the neighbouring cell you face (8 directions)
//   3 far    - your dot plus a pointer on the map border, about 56 positions around the edge
export const POINTER_MODES = ["No pointer", "Simple (one dot)", "Close (two dots, 8 directions)", "Far (edge pointer, fine aim)"];
const DIRS = [[0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1], [1, 0], [1, 1]]; // [dx, dz], yaw 0 = south

// Player dots are bright red; on lava (dark red) they turn black so they stay readable.
const LAVA_COLS = new Set(["§4", "§m"]);

export function dot(grid, r, c) {
  const under = grid[r]?.[c];
  if (!under) return;
  grid[r][c] = [LAVA_COLS.has(under[0]) ? "§0" : "§c", "█"];
}

// `half` = columns to the middle, `halfRows` = rows to the middle (equal on a square view).
export function stampPlayer(grid, half, player, mode = 2, halfRows = half) {
  if (mode <= 0) return;
  let yaw = 0;
  try { yaw = (((player.getRotation().y % 360) + 360) % 360); } catch {}
  if (mode === 2) {
    const [dx, dz] = DIRS[Math.round(yaw / 45) % 8];
    dot(grid, halfRows + dz, half + dx);
  } else if (mode >= 3) {
    const rad = (yaw * Math.PI) / 180;
    const dx = -Math.sin(rad), dz = Math.cos(rad);
    const t = Math.min(half / Math.max(Math.abs(dx), 1e-6), halfRows / Math.max(Math.abs(dz), 1e-6));
    dot(grid, Math.min(grid.length - 1, Math.max(0, Math.round(halfRows + dz * t))), Math.min((grid[0]?.length ?? 1) - 1, Math.max(0, Math.round(half + dx * t))));
  }
  dot(grid, halfRows, half);
}

// ---- Overworld view ------------------------------------------------------------------------
// Shaded top-down cells for a size x size grid, one block per cell: cell (c, r) is the block column at (x0 + c, z0 + r).
// In the Nether it shows the floor around py.
export function terrainGrid(dim, py, cols, rows, x0, z0) {
  const nether = dim.id === "minecraft:nether";
  const sample = (cx, cz) => (nether ? floorAt(dim, x0 + cx, py, z0 + cz) : surface(dim, x0 + cx, z0 + cz));
  const grid = [];
  let north = [];
  for (let c = 0; c < cols; c++) north.push(sample(c, -1));
  for (let r = 0; r < rows; r++) {
    const row = [];
    const cur = [];
    for (let c = 0; c < cols; c++) {
      const s = sample(c, r);
      cur.push(s);
      if (!s) { row.push(["§0", "█"]); continue; }
      const [hi, lo, cat, flatLo] = rule(s.id);
      if (cat === "water" && s.depth !== undefined) { row.push([waterShade(s.depth), "█"]); continue; }
      let col;
      if (nether) col = s.y > py ? lo : hi;
      else {
        const n = north[c];
        const diff = n ? s.y - n.y : 0;
        col = diff > 0 ? hi : diff < 0 ? lo : flatLo ? lo : hi;
      }
      row.push([col, "█"]);
    }
    grid.push(row);
    north = cur;
  }
  return grid;
}

// `view` = { cols, rows } (odd numbers); without it the minimap size from cfg.mapSize is used.
export function renderTerrain(player, cfg, view) {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const nether = dim.id === "minecraft:nether";
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;

  const grid = terrainGrid(dim, py, cols, rows, px - hc, pz - hr);

  if (cfg.mapEntities) {
    drawMobs(grid, nearbyMobs(player, Math.max(hc, hr) * 1.5), (e) => {
      const l = e.location;
      if (Math.abs(l.y - py) > 24) return null;
      const cx = l.x - px + hc, cz = l.z - pz + hr; // centre in cell units: the sprite is its footprint, turned to where it faces
      return cx < -3 || cz < -3 || cx > cols + 3 || cz > rows + 3 ? null : [cx, cz];
    });
  }

  // Current spawn point as a waypoint (sticks to the map edge when it is out of range).
  if (cfg.mapSpawn) {
    try {
      const sp = player.getSpawnPoint();
      if (sp && sp.dimension.id === dim.id) putMarker(grid, hc, hr, px, pz, sp.x, sp.z, "§d", "█", true);
    } catch {}
  }

  // Death marker: gone after one in-game day (24000 ticks).
  const death = getDeath(player);
  if (cfg.deathCoords && death && death.dim === dim.id && deathFresh(death)) {
    putMarker(grid, hc, hr, px, pz, death.x, death.z, "§5", "█", true);
  }
  stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr);

  const label = nether ? "Floor" : "Overworld";
  return frame("", grid, footerLine(px, py, pz, cfg)); // no header line since 1.9.12: the map sits at the top edge
}

// Top of a column ignoring trees, plants and small decorations (the first block a roof / the ground really is).
function solidTop(dim, x, z, minY) {
  try {
    let b = dim.getTopmostBlock({ x, z });
    for (let n = 0; b && n < 24 && b.y > minY && (isPassThrough(b.typeId) || TREE.test(b.typeId.replace("minecraft:", ""))); n++) b = dim.getBlock({ x, y: b.y - 1, z });
    return b ? b.y : undefined;
  } catch { return undefined; }
}

// Highest solid block (trees ignored) in a cols x rows area around the player; undefined if nothing is loaded.
export function areaTop(player, cols, rows, minY) {
  const px = Math.floor(player.location.x), pz = Math.floor(player.location.z);
  let top;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const y = solidTop(player.dimension, px + c - ((cols - 1) >> 1), pz + r - ((rows - 1) >> 1), minY);
    if (y !== undefined && (top === undefined || y > top)) top = y;
  }
  return top;
}

// Share (0..1) of the 21x21 columns around the player where someone standing at height y would be in the open (no
// solid non-tree block 2+ above y). The auto map view uses the overworld map there, so above 0.7 a layer "is the surface".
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
// A death point older than one in-game day (or saved without a time by an old version) is not drawn.
export function deathFresh(d) {
  try { return typeof d.at === "number" && world.getAbsoluteTime() - d.at < DAY_TICKS; } catch { return false; }
}
