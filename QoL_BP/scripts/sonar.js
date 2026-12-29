import { tileCell } from "./map_relief.js";
import { samplePlane, forgetPlane } from "./map_work.js";
import { miniView, bearingText, stampPlayer, maskShape, insideShape, shapeName, otherPlayersInDim, radarMobs, gridToText } from "./map.js";
import { drawMobIcons, countHostiles } from "./mobs.js";
import { isPassThrough } from "./util.js";
import { SONAR } from "./map_atlas.js";

// Terraria-style Underground Scanner (glyph_E2.png true-color tiles):
//   - Cyan-rimmed cave walls (`wall_edge`) outline tunnels & caverns against muted charcoal rock (`wall_deep`)
//   - Dark indigo walkable cave floors (`open_level`), steps (`open_step`), abyssal drops (`void_drop`)
//   - 7 Spelunker ore classes x 3 height shapes (`level`, `above`, `below`)
//   - Dungeon/treasure POIs: chest, spawner, portal
//   - Metal Detector readout returning the highest-value nearby ore or POI with distance, bearing & ▲/▼/• arrow.
const BELOW = -5, ABOVE = 6;
const RESCAN = 40;
const VOID_DEPTH = 3;

// Legacy exports kept intact for sidemap.js
export const TIER_COLOR = ["§f", "§p", "§d"];
const GLYPH_UP = "▀", GLYPH_DOWN = "▄", GLYPH_LEVEL = "█";

const ORE_META = [
  { name: "Diamond",  color: "§b", icon: "◆", priority: 100 }, // 0
  { name: "Debris",   color: "§d", icon: "◆", priority: 105 }, // 1
  { name: "Emerald",  color: "§a", icon: "◆", priority: 90 },  // 2
  { name: "Gold",     color: "§6", icon: "●", priority: 70 },  // 3
  { name: "Iron",     color: "§p", icon: "●", priority: 50 },  // 4
  { name: "Redstone", color: "§c", icon: "●", priority: 40 },  // 5
  { name: "Ore",      color: "§f", icon: "·", priority: 20 },  // 6
];
const POI_META = {
  chest:   { name: "Chest",   color: "§e", icon: "■", priority: 110 },
  spawner: { name: "Spawner", color: "§5", icon: "✦", priority: 115 },
  portal:  { name: "Portal",  color: "§d", icon: "◈", priority: 120 },
};

const S = 0, O = 1, STEP = 2, VOID = 3, WATER = 4, LAVA = 5, UNK = 6;
const UNKNOWN_CELL = { k: UNK };
const WET = /kelp|seagrass|bubble_column/;
const tierCache = new Map();
const clsCache = new Map();
const poiCache = new Map();


function kind(b) {
  if (!b) return UNK;
  if (b.isLiquid) return /lava/.test(b.typeId) ? LAVA : WATER;
  if (WET.test(b.typeId)) return WATER;
  if (b.isAir || isPassThrough(b.typeId)) return O;
  const solid = typeof b.isSolid === "boolean" ? b.isSolid : true;
  return solid ? S : O;
}

export function oreTier(id) {
  let t = tierCache.get(id);
  if (t !== undefined) return t;
  const s = String(id ?? "").replace("minecraft:", "");
  if (/(^|_)diamond_ore$|ancient_debris$/.test(s)) t = 2;
  else if (/nether_gold_ore$|quartz_ore$/.test(s)) t = 0;
  else if (/(^|_)(iron|gold|emerald)_ore$/.test(s)) t = 1;
  else if (/_ore$/.test(s)) t = 0;
  else t = -1;
  tierCache.set(id, t);
  return t;
}

export function oreClass(id) {
  let c = clsCache.get(id);
  if (c !== undefined) return c;
  const s = String(id ?? "").replace("minecraft:", "");
  if (/(^|_)diamond_ore$/.test(s)) c = 0;
  else if (/ancient_debris$/.test(s)) c = 1;
  else if (/(^|_)emerald_ore$/.test(s)) c = 2;
  else if (/(^|_)(gold|nether_gold)_ore$/.test(s)) c = 3;
  else if (/(^|_)(iron|copper)_ore$/.test(s)) c = 4;
  else if (/(^|_)redstone_ore$/.test(s)) c = 5;
  else if (/_ore$/.test(s)) c = 6;
  else c = -1;
  clsCache.set(id, c);
  return c;
}

export function poiClass(id) {
  let poi = poiCache.get(id);
  if (poi === undefined) {
    poi = classifyPoi(id);
    poiCache.set(id, poi);
  }
  return poi;
}

function classifyPoi(id) {
  const s = String(id ?? "").replace("minecraft:", "");
  if (s === "chest" || s === "trapped_chest" || s === "barrel" || s === "ender_chest") return "chest";
  if (s === "mob_spawner" || s === "trial_spawner") return "spawner";
  if (s === "portal" || s === "end_portal" || s === "end_portal_frame") return "portal";
  return null;
}

// A scan reads a layer once. Keep only the small classification and hits across
// ticks, not native Block objects. Near cells are ready before the deeper sweep.
function inspect(dim, x, y, z, full) {
  const hits = [];
  let seen = 0, wet = 0, firstWater;
  function at(dy) {
    const k = probe(dim, x, y + dy, z, hits);
    const bit = dy >= BELOW && dy <= ABOVE ? 1 << (dy - BELOW) : 0;
    seen |= bit;
    if (k === WATER) {
      wet |= bit;
      firstWater ??= dy;
    }
    return k;
  }
  // Body/head/floor/void probes are distinct. Only water depth can revisit
  // one, and it needs just the wet bit, not a per-column map of block kinds.
  function waterAt(dy) {
    const bit = dy >= BELOW && dy <= ABOVE ? 1 << (dy - BELOW) : 0;
    return seen & bit ? (wet & bit) !== 0 : at(dy) === WATER;
  }
  const body = at(0);
  let k = body, depth = 1;
  if (full && body !== UNK) {
    const head = at(1), floor = at(-1), ceil = at(2);
    if (floor === LAVA || body === LAVA || head === LAVA || ceil === LAVA) k = LAVA;
    else if (wet) k = WATER;
    else if (head === S || body === S && ceil !== O) k = S;
    else if (floor === UNK || head === UNK || ceil === UNK) k = UNK;
    else if (body === S) k = STEP;
    else if (floor === O) {
      k = VOID;
      for (let d = 2; d <= VOID_DEPTH; d++) {
        const lower = at(-d);
        if (lower !== O) { k = lower === S ? STEP : lower; break; }
      }
    }
  }
  if (k === WATER) {
    const start = firstWater;
    for (let i = start + 1; depth < 7 && waterAt(i); i++) depth++;
    for (let i = start - 1; depth < 7 && waterAt(i); i--) depth++;
  }
  return { k, depth, seen, hits };
}

function probe(dim, x, y, z, hits) {
  try {
    const block = dim.getBlock({ x, y, z });
    if (!block) return UNK;
    const id = block.typeId;
    const poi = poiClass(id);
    if (poi) hits.push({ x, y, z, poi, priority: POI_META[poi].priority });
    else if (id.endsWith("_ore") || id.endsWith("ancient_debris")) {
      const cls = oreClass(id);
      if (cls >= 0) hits.push({ x, y, z, cls, priority: ORE_META[cls].priority,
        name: id.includes("copper") ? "Copper" : undefined });
    }
    return kind(block);
  } catch { return UNK; }
}

export function wallTile(open, r, c) {
  if (open(r - 1, c) || open(r + 1, c) || open(r, c - 1) || open(r, c + 1)) return SONAR.wall_edge;
  if (open(r - 1, c - 1) || open(r - 1, c + 1) || open(r + 1, c - 1) || open(r + 1, c + 1)) return SONAR.wall_corner;
  return SONAR.wall_deep;
}

const levelDist = (dy) => (dy > 2 ? dy - 2 : dy < -1 ? -1 - dy : 0);
export const oreGlyph = (dy, marks = true) => (!marks || levelDist(dy) === 0 ? GLYPH_LEVEL : dy > 2 ? GLYPH_UP : GLYPH_DOWN);

function waterTile(depth) {
  return SONAR.water[depth <= 2 ? 0 : depth <= 4 ? 1 : depth <= 6 ? 2 : 3];
}

function mergeHits(grid, hazardMask, hits, py, marks, locate) {
  if (!hits.length) return;
  const width = grid[0]?.length ?? 0;
  const best = new Map();
  for (const h of hits) {
    const rc = locate(h);
    if (!rc) continue;
    const [r, c] = rc;
    if (r < 0 || c < 0 || r >= grid.length || c >= width) continue;
    const dy = h.y - py;
    const score = (levelDist(dy) === 0 ? 200 : 0) + (h.priority ?? 0);
    const k = r * width + c;
    const cur = best.get(k);
    if (!cur || score > cur.score || (score === cur.score && levelDist(dy) < levelDist(cur.dy))) {
      best.set(k, { h, dy, score });
    }
  }
  for (const [k, o] of best) {
    const r = Math.floor(k / width), c = k % width;
    if (hazardMask[r][c] && !o.h.poi && levelDist(o.dy) !== 0) continue;
    if (o.h.poi) {
      grid[r][c] = [null, SONAR[`poi_${o.h.poi}`]];
    } else {
      const shIdx = (!marks || levelDist(o.dy) === 0) ? 0 : o.dy > 2 ? 1 : 2;
      grid[r][c] = [null, SONAR.ore[o.h.cls]?.[shIdx] ?? SONAR.ore[6][shIdx]];
    }
  }
}

export function pickDetector(hits, px, py, pz) {
  let best = null;
  let bestScore = -Infinity;
  let bestDist = Infinity;
  for (const h of hits) {
    const dist = Math.hypot(h.x - px, h.y - py, h.z - pz);
    const meta = h.poi ? POI_META[h.poi] : ORE_META[h.cls];
    const score = (h.priority ?? meta?.priority ?? 0) - dist * 0.6;
    if (score > bestScore || (score === bestScore && dist < bestDist)) {
      best = h;
      bestScore = score;
      bestDist = dist;
    }
  }
  if (!best) return null;
  const meta = best.poi ? POI_META[best.poi] : (ORE_META[best.cls] ?? ORE_META[6]);
  const b = bearingText(px, pz, best.x, best.z);
  const dy = best.y - py;
  const vArrow = dy > 0 ? "▲" : dy < 0 ? "▼" : "•";
  return { name: best.name ?? meta.name, color: meta.color, icon: meta.icon, dist: Math.round(bestDist),
    dir: b.dist ? b.dir : "", dy, vArrow };
}

export function renderSonarHud(player, cfg, tick, view, shape = "circle", others, needCount = true) {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const activeShape = view?.giant ? "square" : (shape === true ? "circle" : shape === false ? "square" : shape);

  const full = cfg.sonarHazards !== false;
  const kind = "scanner:" + py + ":" + full;
  const skip = activeShape === "square" ? null : (c, r) => !insideShape(c - hc, r - hr, hc, hr, activeShape);
  const job = samplePlane(player.id, dim, {
    kind, key: [kind, activeShape, cols, rows, px, pz].join("/"), cols, rows,
    ttl: RESCAN, refresh: 30, skip, shape: activeShape, stride: 1,
    position: (c, r) => [px + c - hc, pz + r - hr],
    read: (reader, x, z) => inspect(reader, x, py, z, full),
    retain: (cell, old) => {
      // Keep deep finds stable until their own depth band is resampled.
      if (!old.hits.length && !old.pending?.length) return;
      cell.pending = [...old.hits, ...(old.pending ?? [])].filter(h =>
        !(cell.seen & (1 << (h.y - py - BELOW))));
    },
    detail: (reader, cell, x, z) => {
      cell.pending = null;
      for (let dy = BELOW; dy <= ABOVE; dy++) {
        if (!(cell.seen & (1 << (dy - BELOW)))) probe(reader, x, py + dy, z, cell.hits);
      }
    },
  });
  const hits = [];
  const raw = Array.from({ length: rows }, (_, r) => Array.from({ length: cols }, (_, c) => {
    const cell = job.cells[r * cols + c]?.value;
    if (!cell) return UNKNOWN_CELL;
    if (cell.pending || cell.hits.length) {
      if (cell.pending) hits.push(...cell.pending);
      for (const h of cell.hits) if (h.y >= py + BELOW && h.y <= py + ABOVE) hits.push(h);
    }
    return cell;
  }));

  // Pass 2: convert to Terraria cave-outline tiles (cyan rimmed walls adjacent to open/hazard)
  const grid = [];
  const hazardMask = [];
  const isCarved = (rr, cc) => {
    const cell = raw[rr]?.[cc];
    return !!cell && cell.k !== S && cell.k !== UNK;
  };
  for (let r = 0; r < rows; r++) {
    const row = [];
    const hrow = [];
    for (let c = 0; c < cols; c++) {
      const cell = raw[r][c];
      let g = SONAR.wall_deep;
      let haz = false;
      if (cell.k === UNK) g = SONAR.unknown;
      else if (cell.k === LAVA) { g = SONAR.lava; haz = true; }
      else if (cell.k === WATER) { g = waterTile(cell.depth ?? 1); haz = true; }
      else if (cell.k === VOID) g = SONAR.void_drop;
      else if (cell.k === STEP) g = SONAR.open_step;
      else if (cell.k === O) g = SONAR.open_level;
      else g = wallTile(isCarved, r, c);
      row.push(tileCell(g));
      hrow.push(haz);
    }
    grid.push(row);
    hazardMask.push(hrow);
  }

  mergeHits(grid, hazardMask, hits, py, cfg.oreArrows !== false, (h) => [h.z - pz + hr, h.x - px + hc]);
  stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, activeShape);
  const entityStyle = cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1);
  const mobs = entityStyle > 0 || needCount
    ? radarMobs(player, Math.max(Math.max(hc, hr) * 1.45, 64), others ?? otherPlayersInDim(player)) : null;
  const hostiles = needCount ? countHostiles(mobs) : 0;
  if (entityStyle > 0) {
    drawMobIcons(grid, mobs, (e) => {
      const l = e.location;
      const isPlayer = e.typeId === "minecraft:player";
      if (!isPlayer && Math.abs(l.y - py) > ABOVE + 1) return null;
      return [Math.floor(l.x) - px + hc, Math.floor(l.z) - pz + hr];
    }, {
      style: entityStyle,
      use2x2: cols >= 45 && rows >= 45,
      shape: activeShape,
      edgeTrack: cfg.mapEdgeTrack !== false,
      pointer: cfg.mapPointer ?? 2,
    });
  }

  maskShape(grid, activeShape);
  const detector = pickDetector(hits, px, py, pz);
  return { gridText: gridToText(grid), hostiles, modeLabel: "§bScanner", detector };
}

export function renderSonar(player, cfg, tick, view) {
  const { gridText } = renderSonarHud(player, cfg, tick, view, shapeName(cfg?.mapShape ?? 0));
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  return `${gridText}${cfg?.mapCoords === false ? "" : `\n§f${px}, ${py}, ${pz}`}`;
}

// Pure true-color E2 grid for ping sweeps & pinned layers (no § header mixed into the glyph grid).
export function renderLayer(player, cfg, y, view, label = "Layer", shape = "square") {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const activeShape = view?.giant ? "square" : (shape === true ? "circle" : shape === false ? "square" : shape);

  const kind = "layer:" + y;
  const skip = activeShape === "square" ? null : (c, r) => !insideShape(c - hc, r - hr, hc, hr, activeShape);
  const job = samplePlane(player.id, dim, {
    kind, key: [kind, activeShape, cols, rows, px, pz].join("/"), cols, rows, ttl: 30, refresh: 30, skip, shape: activeShape, stride: 1,
    position: (c, r) => [px + c - hc, pz + r - hr],
    read: (reader, x, z) => {
      const found = [];
      const k = probe(reader, x, y, z, found);
      const h = found[0];
      return h ? { ...h, k: h.poi ? "POI" : "ORE" } : { k };
    },
  });
  // Ping consumes whole planes, never advance Y because a partial frame was requested.
  if (label === "Ping" && !job.done) return null;
  const raw = Array.from({ length: rows }, (_, r) => Array.from({ length: cols }, (_, c) =>
    job.cells[r * cols + c]?.value ?? UNKNOWN_CELL));

  const isOpen = (rr, cc) => { const x = raw[rr]?.[cc]; return !!x && (x.k === O || x.k === WATER || x.k === LAVA); };
  const grid = [];
  for (let r = 0; r < rows; r++) {
    const row = [];
    for (let c = 0; c < cols; c++) {
      const cell = raw[r][c];
      let g = SONAR.wall_deep;
      if (cell.k === UNK) g = SONAR.unknown;
      else if (cell.k === LAVA) g = SONAR.lava;
      else if (cell.k === WATER) g = SONAR.water[1];
      else if (cell.k === "POI") g = SONAR[`poi_${cell.poi}`];
      else if (cell.k === "ORE") g = SONAR.ore[cell.cls][0];
      else if (cell.k === O) g = SONAR.open_level;
      else g = wallTile(isOpen, r, c);
      row.push(tileCell(g));
    }
    grid.push(row);
  }
  if (label !== "Ping" || y === py || y === py + 1) stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, activeShape);
  maskShape(grid, activeShape);
  return gridToText(grid);
}

export function sonarClear(id) { forgetPlane(id); }
