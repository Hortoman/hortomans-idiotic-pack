import { system } from "@minecraft/server";
import { miniView, bearingText, stampPlayer, maskCircle, gridToText } from "./map.js";
import { nearbyMobs, drawMobIcons, countHostiles } from "./mobs.js";
import { warnOnce, isPassThrough } from "./util.js";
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
const WET = /kelp|seagrass|bubble_column/;
const tierCache = new Map();
const clsCache = new Map();
const state = new Map(); // playerId -> { key, hits, scanning, last }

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
  const s = String(id ?? "").replace("minecraft:", "");
  if (s === "chest" || s === "trapped_chest" || s === "barrel" || s === "ender_chest") return "chest";
  if (s === "mob_spawner" || s === "trial_spawner") return "spawner";
  if (s === "portal" || s === "end_portal" || s === "end_portal_frame") return "portal";
  return null;
}

function waterDepthAt(dim, x, y, z) {
  const isWater = (yy) => {
    try { const b = dim.getBlock({ x, y: yy, z }); return !!b && ((b.isLiquid && !/lava/.test(b.typeId)) || WET.test(b.typeId)); } catch { return false; }
  };
  let n = 1;
  for (let yy = y + 1; n < 7 && isWater(yy); yy++) n++;
  for (let yy = y - 1; n < 7 && isWater(yy); yy--) n++;
  return n;
}

function classifyCell(dim, x, y, z, full) {
  const at = (dy) => { try { return kind(dim.getBlock({ x, y: y + dy, z })); } catch { return UNK; } };
  const body = at(0);
  if (body === UNK) return { k: UNK };
  if (!full) {
    if (body === LAVA) return { k: LAVA };
    if (body === WATER) return { k: WATER, depth: waterDepthAt(dim, x, y, z) };
    return { k: body === O ? O : S };
  }

  const ceil = at(2), head = at(1), floor = at(-1);
  if (ceil === LAVA || head === LAVA || body === LAVA || floor === LAVA) return { k: LAVA };
  if (ceil === WATER) return { k: WATER, depth: waterDepthAt(dim, x, y + 2, z) };
  if (head === WATER) return { k: WATER, depth: waterDepthAt(dim, x, y + 1, z) };
  if (body === WATER) return { k: WATER, depth: waterDepthAt(dim, x, y, z) };
  if (floor === WATER) return { k: WATER, depth: waterDepthAt(dim, x, y - 1, z) };

  if (floor === O) {
    let open = 1;
    for (let d = 2; d <= VOID_DEPTH; d++) {
      const k = at(-d);
      if (k === LAVA) return { k: LAVA };
      if (k === WATER) return { k: WATER, depth: waterDepthAt(dim, x, y - d, z) };
      if (k === S) return { k: STEP };
      open++;
    }
    if (open >= VOID_DEPTH) return { k: VOID };
  }
  return { k: body === S && head === S ? S : O };
}

function startScan(player, st, cols, rows) {
  st.scanning = true;
  const dim = player.dimension;
  const HC = (cols - 1) / 2, HR = (rows - 1) / 2;
  const c = { x: Math.floor(player.location.x), y: Math.floor(player.location.y), z: Math.floor(player.location.z) };
  system.runJob((function* () {
    const found = [];
    try {
      let n = 0;
      for (let dy = BELOW; dy <= ABOVE; dy++) for (let dx = -HC; dx <= HC; dx++) for (let dz = -HR; dz <= HR; dz++) {
        try {
          const b = dim.getBlock({ x: c.x + dx, y: c.y + dy, z: c.z + dz });
          if (b) {
            const id = b.typeId;
            const poi = poiClass(id);
            if (poi) {
              const pm = POI_META[poi];
              found.push({ x: c.x + dx, y: c.y + dy, z: c.z + dz, poi, priority: pm.priority, name: pm.name });
            } else if (id.endsWith("_ore") || id.endsWith("ancient_debris")) {
              const cls = oreClass(id);
              if (cls >= 0) {
                const om = ORE_META[cls];
                found.push({ x: c.x + dx, y: c.y + dy, z: c.z + dz, cls, priority: om.priority, name: om.name });
              }
            }
          }
        } catch {}
        if (++n % 1500 === 0) yield;
      }
      st.hits = found;
    } catch (e) { warnOnce("sonar-scan", e); }
    st.scanning = false;
    st.last = system.currentTick;
  })());
}

const levelDist = (dy) => (dy > 2 ? dy - 2 : dy < -1 ? -1 - dy : 0);
export const oreGlyph = (dy, marks = true) => (!marks || levelDist(dy) === 0 ? GLYPH_LEVEL : dy > 2 ? GLYPH_UP : GLYPH_DOWN);

function waterTile(depth) {
  return SONAR.water[depth <= 2 ? 0 : depth <= 4 ? 1 : depth <= 6 ? 2 : 3];
}

function mergeHits(grid, hazardMask, hits, py, marks, locate) {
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
  let bestScore = -1;
  let bestDist = Infinity;
  for (const h of hits) {
    const dist = Math.hypot(h.x - px, h.y - py, h.z - pz);
    const score = (h.priority ?? 0) - dist * 0.6;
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
  const vArrow = dy > 2 ? "▲" : dy < -1 ? "▼" : "•";
  return { name: meta.name, color: meta.color, icon: meta.icon, dist: Math.round(bestDist), dir: b.dir, vArrow };
}

export function renderSonarHud(player, cfg, tick, view, shape = "circle") {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const circular = shape === "circle" && !view?.giant;

  const key = `${dim.id}|${cols}x${rows}`;
  let st = state.get(player.id);
  if (!st || st.key !== key) {
    st = { key, hits: [], scanning: false, last: -9999 };
    state.set(player.id, st);
  }
  if (!st.scanning && tick - st.last >= (view?.giant ? 5 * RESCAN : RESCAN)) startScan(player, st, cols, rows);

  // Pass 1: classify every cell
  const full = cfg.sonarHazards !== false;
  const raw = [];
  for (let r = 0; r < rows; r++) {
    const row = [];
    for (let c = 0; c < cols; c++) row.push(classifyCell(dim, px + c - hc, py, pz + r - hr, full));
    raw.push(row);
  }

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
      else {
        const edge = isCarved(r - 1, c) || isCarved(r + 1, c) || isCarved(r, c - 1) || isCarved(r, c + 1);
        g = edge ? SONAR.wall_edge : SONAR.wall_deep;
      }
      row.push([null, g]);
      hrow.push(haz);
    }
    grid.push(row);
    hazardMask.push(hrow);
  }

  mergeHits(grid, hazardMask, st.hits, py, cfg.oreArrows !== false, (h) => [h.z - pz + hr, h.x - px + hc]);
  if (circular) maskCircle(grid);

  const mobs = nearbyMobs(player, Math.max(hc, hr) * 1.45);
  const hostiles = countHostiles(mobs);
  const entityStyle = cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1);
  if (entityStyle > 0) {
    drawMobIcons(grid, mobs, (e) => {
      const l = e.location;
      if (Math.abs(l.y - py) > ABOVE + 1) return null;
      const cx = l.x - px + hc, cz = l.z - pz + hr;
      return cx < -1 || cz < -1 || cx > cols + 1 || cz > rows + 1 ? null : [cx, cz];
    }, { style: entityStyle, use2x2: cols >= 45 && rows >= 45, circular });
  }

  stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, circular);
  if (circular) maskCircle(grid);
  const detector = pickDetector(st.hits, px, py, pz);
  return { gridText: gridToText(grid), hostiles, modeLabel: "§bScanner", detector };
}

export function renderSonar(player, cfg, tick, view) {
  const { gridText } = renderSonarHud(player, cfg, tick, view, cfg?.mapShape === 1 ? "square" : "circle");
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
  const circular = shape === "circle" && !view?.giant;

  const raw = [];
  for (let r = 0; r < rows; r++) {
    const row = [];
    for (let c = 0; c < cols; c++) {
      let b;
      try { b = dim.getBlock({ x: px + c - hc, y, z: pz + r - hr }); } catch { b = null; }
      if (!b) { row.push({ k: UNK }); continue; }
      if (b.isLiquid) { row.push({ k: /lava/.test(b.typeId) ? LAVA : WATER }); continue; }
      if (WET.test(b.typeId)) { row.push({ k: WATER }); continue; }
      const poi = poiClass(b.typeId);
      if (poi) { row.push({ k: "POI", poi }); continue; }
      const cls = oreClass(b.typeId);
      if (cls >= 0) { row.push({ k: "ORE", cls }); continue; }
      if (b.isAir || isPassThrough(b.typeId)) { row.push({ k: O }); continue; }
      row.push({ k: (typeof b.isSolid === "boolean" ? b.isSolid : true) ? S : O });
    }
    raw.push(row);
  }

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
      else g = (isOpen(r - 1, c) || isOpen(r + 1, c) || isOpen(r, c - 1) || isOpen(r, c + 1)) ? SONAR.wall_edge : SONAR.wall_deep;
      row.push([null, g]);
    }
    grid.push(row);
  }
  if (circular) maskCircle(grid);
  if (label !== "Ping" || y === py || y === py + 1) stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, circular);
  if (circular) maskCircle(grid);
  return gridToText(grid);
}

export function sonarClear(id) { state.delete(id); }
