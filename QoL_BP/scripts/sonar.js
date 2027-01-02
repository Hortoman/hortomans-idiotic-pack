import { tileCell, overlay } from "./map_relief.js";
import { samplePlane, forgetPlane } from "./map_work.js";
import { asksCreatures } from "./map_signs.js";
import { miniView, bearingText, stampPlayer, maskShape, insideShape, shapeName, otherPlayersInDim, radarMobs, gridToText, drawSigns, underPointer } from "./map.js";
import { drawMobIcons, countHostiles } from "./mobs.js";
import { isPassThrough, warnOnce } from "./util.js";
import { SONAR } from "./map_atlas.js";

// The cave view (glyph_E2.png true-color tiles; what each one means to the player is in cave_legend.js):
//   - light floor where you can walk (`open_level`), treads for a step (`open_step`), red hatching for a drop (`void_drop`)
//   - dark rock (`wall_deep`) with a paler line where it meets the cave (`wall_edge`, `wall_corner`)
//   - 7 Spelunker ore classes x 3 height shapes (`level`, `above`, `below`)
//   - Dungeon/treasure POIs: chest, spawner, portal
//   - Metal Detector readout returning the highest-value nearby ore or POI with distance, bearing & ▲/▼/• arrow.
const BELOW = -5, ABOVE = 6;
// Blocks change by themselves only where something flows, falls or grows. What you can reach is re-read every 2 s;
// the rest every 12 s, because breaking, placing and explosions refresh their columns at once.
const RESCAN = 40, FAR_RESCAN = 240, NEAR_CELLS = 121;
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

const S = 0, O = 1, STEP = 2, VOID = 3, WATER = 4, LAVA = 5, UNK = 6, UNSEEN = 7;
const tierCache = new Map();
const clsCache = new Map();
const poiCache = new Map();

// One typeId read settles almost every underground block; only unknown shapes still ask the engine whether they are solid.
const ROCK = /^((cobbled_|polished_|mossy_)?(deepslate|cobblestone)|(smooth_)?stone|granite|diorite|andesite|tuff|calcite|dirt|coarse_dirt|grass_block|gravel|sand|red_sand|sandstone|clay|netherrack|soul_sand|soul_soil|basalt|smooth_basalt|blackstone|bedrock|obsidian|end_stone|ancient_debris)$|_ore$/;
const blocks = new Map();
function blockOf(id) {
  let b = blocks.get(id);
  if (!b) {
    const short = id.replace("minecraft:", "");
    const poi = poiClass(id);
    const cls = id.endsWith("_ore") || id.endsWith("ancient_debris") ? oreClass(id) : -1;
    b = {
      k: /^(flowing_)?lava$/.test(short) ? LAVA : /^(flowing_)?water$|kelp|seagrass|bubble_column/.test(short) ? WATER :
        /^(air|cave_air|void_air)$/.test(short) || isPassThrough(id) ? O : ROCK.test(short) ? S : UNSEEN,
      poi, cls,
      priority: poi ? POI_META[poi].priority : cls >= 0 ? ORE_META[cls].priority : 0,
      name: !poi && id.includes("copper") ? "Copper" : undefined,
    };
    blocks.set(id, b);
  }
  return b;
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

// ---- One column of the scan
// Its twelve layers live in two 18-bit words, three bits a layer, slotted by absolute height modulo 12. The band is
// exactly twelve layers deep, so walking up a step frees one slot and keeps the other eleven: stairs cost one read
// per column, not a new sweep.
const BAND = ABOVE - BELOW + 1;
const ALL_UNSEEN = 0o777777;
// Reading order of a cold column; also decides which of two equal finds is shown.
const RANK = [5, 6, 4, 7, 3, 2, 1, 0, 8, 9, 10, 11].reduce((rank, dy, n) => { rank[dy] = n; return rank; }, []);
const col = { rd: null, x: 0, y: 0, z: 0, lo: 0, hi: 0, hits: null, gap: false, k: 0, depth: 1 };

const slotOf = (y) => ((y % BAND) + BAND) % BAND;

function find(rd, x, y, z, hits) {
  try {
    const block = rd.at(x, y, z);
    if (!block) return UNK;
    const b = blockOf(block.typeId);
    if (hits !== false && (b.poi || b.cls >= 0)) {
      const entry = b.poi ? { x, y, z, poi: b.poi, priority: b.priority } : { x, y, z, cls: b.cls, priority: b.priority, name: b.name };
      if (hits) hits.push(entry);
      else (col.hits ??= []).push(entry);
    }
    if (b.k !== UNSEEN) return b.k;
    if (block.isLiquid) return WATER;
    return block.isAir || block.isSolid === false ? O : S;
  } catch { return UNK; }
}

function layer(dy) {
  const y = col.y + dy;
  const inBand = dy >= BELOW && dy <= ABOVE;
  const slot = inBand ? slotOf(y) : 0, bits = slot < 6 ? slot * 3 : (slot - 6) * 3;
  if (inBand) {
    const known = ((slot < 6 ? col.lo : col.hi) >> bits) & 7;
    if (known !== UNSEEN) return known;
  }
  if (!col.rd) { col.gap = true; return UNSEEN; }
  const k = find(col.rd, col.x, y, col.z, inBand ? null : false);
  if (inBand) {
    if (slot < 6) col.lo = col.lo & ~(7 << bits) | k << bits;
    else col.hi = col.hi & ~(7 << bits) | k << bits;
  }
  return k;
}

// What a body standing at this height meets here. Writes result into col.k / col.depth to avoid per-cell allocations.
function evalCell(full) {
  const body = layer(0);
  let k = body, depth = 1, water = body === WATER ? 0 : undefined;
  if (full && body !== UNK) {
    const head = layer(1), floor = layer(-1), ceil = layer(2);
    if (water === undefined) water = head === WATER ? 1 : floor === WATER ? -1 : ceil === WATER ? 2 : undefined;
    if (floor === LAVA || body === LAVA || head === LAVA || ceil === LAVA) k = LAVA;
    else if (water !== undefined) k = WATER;
    else if (head === S || body === S && ceil !== O) k = S;
    else if (floor === UNK || head === UNK || ceil === UNK) k = UNK;
    else if (body === S) k = STEP;
    else if (floor === O) {
      k = VOID;
      for (let d = 2; d <= VOID_DEPTH; d++) {
        const lower = layer(-d);
        if (lower !== O) {
          k = lower === S ? STEP : lower;
          if (lower === WATER) water = -d;
          break;
        }
      }
    }
  }
  if (k === WATER) {
    for (let i = water + 1; depth < 7 && layer(i) === WATER; i++) depth++;
    for (let i = water - 1; depth < 7 && layer(i) === WATER; i--) depth++;
  }
  col.k = k;
  col.depth = depth;
}

const byRank = (a, b) => RANK[a.y - col.y - BELOW] - RANK[b.y - col.y - BELOW];
const NO_HITS = Object.freeze([]);

function load(rd, x, y, z, lo, hi, hits) {
  col.rd = rd; col.x = x; col.y = y; col.z = z; col.gap = false;
  col.lo = lo; col.hi = hi; col.hits = hits;
}

function finish(cell) {
  if (col.hits && col.hits.length > 1) col.hits.sort(byRank);
  cell.lo = col.lo; cell.hi = col.hi;
  cell.hits = col.hits && col.hits.length ? col.hits : NO_HITS;
  return cell;
}

const seen = (lo, hi, slot) => ((slot < 6 ? lo >> slot * 3 : hi >> (slot - 6) * 3) & 7) !== UNSEEN;

function deepen(y) {
  for (let dy = BELOW, slot = slotOf(y + BELOW); dy <= ABOVE; dy++) {
    if (!seen(col.lo, col.hi, slot)) layer(dy);
    if (++slot === BAND) slot = 0;
  }
}

function inspect(rd, x, y, z, full, partial, deep) {
  if (partial) load(rd, x, y, z, partial.lo, partial.hi, partial.hits === NO_HITS ? null : partial.hits.slice());
  else load(rd, x, y, z, ALL_UNSEEN, ALL_UNSEEN, null);
  evalCell(full);
  const cell = { k: col.k, depth: col.depth, y: col.y, lo: col.lo, hi: col.hi, hits: NO_HITS };
  if (deep) deepen(y);
  return finish(cell);
}

// Carry a column to another height: drop the layers that left the band, keep the rest. False when reads are missing.
// Only this plane holds the cell and its picture is redrawn anyway, so it is updated in place without allocations.
function relevel(cell, y, full) {
  const step = y - cell.y, away = Math.abs(step);
  if (away >= BAND) { cell.lo = cell.hi = ALL_UNSEEN; cell.hits = NO_HITS; }
  else {
    for (let n = 0, slot = slotOf(step > 0 ? cell.y + BELOW : y + BELOW); n < away; n++) {
      if (slot < 6) cell.lo |= 7 << slot * 3; else cell.hi |= 7 << (slot - 6) * 3;
      if (++slot === BAND) slot = 0;
    }
    const hits = cell.hits;
    if (hits.length) {
      const loY = y + BELOW, hiY = y + ABOVE;
      let drop = false;
      for (let i = 0; i < hits.length; i++) {
        if (hits[i].y < loY || hits[i].y > hiY) { drop = true; break; }
      }
      if (drop) {
        const kept = hits.filter((h) => h.y >= loY && h.y <= hiY);
        cell.hits = kept.length ? kept : NO_HITS;
      }
    }
  }
  cell.y = y;
  load(null, 0, y, 0, cell.lo, cell.hi, cell.hits === NO_HITS ? null : cell.hits);
  evalCell(full);
  if (col.gap) return false;
  cell.k = col.k; cell.depth = col.depth;
  if (cell.hits.length > 1) cell.hits.sort(byRank);
  return true;
}

const sameColumn = (a, b) => a.k === b.k && a.depth === b.depth && sameHits(a.hits, b.hits);
const sameHits = (a, b) => a.length === b.length && a.every((h, i) => h.y === b[i].y && h.cls === b[i].cls && h.poi === b[i].poi);

export function wallTile(open, r, c) {
  if (open(r - 1, c) || open(r + 1, c) || open(r, c - 1) || open(r, c + 1)) return SONAR.wall_edge;
  if (open(r - 1, c - 1) || open(r - 1, c + 1) || open(r + 1, c - 1) || open(r + 1, c + 1)) return SONAR.wall_corner;
  return SONAR.wall_deep;
}

// The same outline over a bordered byte map (1 = carved), for whole pictures.
let carved = new Uint8Array(0);
export function carvedMap(cols, rows, open) {
  const w = cols + 2, n = w * (rows + 2);
  if (carved.length < n) carved = new Uint8Array(n);
  else carved.fill(0, 0, n);
  for (let r = 0, i = 0; r < rows; r++) for (let c = 0, j = (r + 1) * w + 1; c < cols; c++, i++, j++) if (open(i)) carved[j] = 1;
  return carved;
}
const EDGE = tileCell(SONAR.wall_edge), CORNER = tileCell(SONAR.wall_corner), DEEP = tileCell(SONAR.wall_deep);
export function wallCell(map, j, w) {
  if (map[j - w] || map[j + w] || map[j - 1] || map[j + 1]) return EDGE;
  if (map[j - w - 1] || map[j - w + 1] || map[j + w - 1] || map[j + w + 1]) return CORNER;
  return DEEP;
}

const levelDist = (dy) => (dy > 2 ? dy - 2 : dy < -1 ? -1 - dy : 0);
export const oreGlyph = (dy, marks = true) => (!marks || levelDist(dy) === 0 ? GLYPH_LEVEL : dy > 2 ? GLYPH_UP : GLYPH_DOWN);

const WATER_CELLS = SONAR.water.map(tileCell);
const waterCell = (depth) => WATER_CELLS[depth <= 2 ? 0 : depth <= 4 ? 1 : depth <= 6 ? 2 : 3];

// The find that speaks for its column: level with you first, then worth, then closeness.
function hitCell(cell, py, marks) {
  let best, bestScore = -1, bestDist = 0;
  for (const h of cell.hits) {
    const d = levelDist(h.y - py), score = (d === 0 ? 200 : 0) + (h.priority ?? 0);
    if (score > bestScore || score === bestScore && d < bestDist) { best = h; bestScore = score; bestDist = d; }
  }
  if (best.poi) return tileCell(SONAR[`poi_${best.poi}`]);
  if ((cell.k === LAVA || cell.k === WATER) && bestDist !== 0) return null;
  const shape = !marks || bestDist === 0 ? 0 : best.y - py > 2 ? 1 : 2;
  return tileCell((SONAR.ore[best.cls] ?? SONAR.ore[6])[shape]);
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

const TILE = [];
TILE[UNK] = tileCell(SONAR.unknown);
TILE[LAVA] = tileCell(SONAR.lava);
TILE[VOID] = tileCell(SONAR.void_drop);
TILE[STEP] = tileCell(SONAR.open_step);
TILE[O] = tileCell(SONAR.open_level);

const HINT = "qol:cave_hint", told = new Set();
// One line in the chat, once per player and world, the first time the cave view comes up.
function caveHint(player) {
  if (told.has(player.id)) return;
  told.add(player.id);
  try {
    if (player.getDynamicProperty(HINT)) return;
    player.setDynamicProperty(HINT, true);
    player.sendMessage(`§bCave View: §flight is floor, dark is rock, ${SONAR.void_drop}§r§f is a drop. §7All the signs: Map > Cave View Legend.`);
  } catch (e) { warnOnce("cave-hint", e); }
}

export function renderSonarHud(player, cfg, tick, view, shape = "circle", others, needCount = true) {
  const dim = player.dimension;
  const at = player.location;
  const px = Math.floor(at.x), py = Math.floor(at.y), pz = Math.floor(at.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const activeShape = view?.giant ? "square" : (shape === true ? "circle" : shape === false ? "square" : shape);

  const full = cfg.sonarHazards !== false, marks = cfg.oreArrows !== false;
  const kind = "scanner:" + full;
  const job = samplePlane(player.id, dim, `${kind}/${activeShape}/${cols}/${rows}/${px}/${py}/${pz}`, () => ({
    kind, cols, rows, shape: activeShape, stride: 1, x0: px - hc, z0: pz - hr, level: py,
    ttl: RESCAN, farTtl: FAR_RESCAN, near: NEAR_CELLS, refresh: 30,
    skip: activeShape === "square" ? null : (c, r) => !insideShape(c - hc, r - hr, hc, hr, activeShape),
    same: sameColumn,
    // A cold column is outlined first and gets its deep layers in the second pass. Later readings do both at once.
    read: (rd, x, z, y, c, partial, again) => inspect(rd, x, py, z, full, partial, again),
    adopt: (cell) => relevel(cell, py, full),
    // Deep layers can only add finds; what the body meets was settled by the first pass.
    detailCalm: true,
    detail: (rd, cell, x, z) => {
      const found = cell.hits.length;
      load(rd, x, py, z, cell.lo, cell.hi, cell.hits === NO_HITS ? null : cell.hits);
      deepen(py);
      cell.lo = col.lo; cell.hi = col.hi;
      if (!col.hits) return false;
      return finish(cell).hits.length !== found;
    },
  }));
  let picture = job.base;
  if (!picture || picture.marks !== marks) {
    const { values } = job, w = cols + 2;
    const open = carvedMap(cols, rows, (i) => { const v = values[i]; return v && v.k !== S && v.k !== UNK; });
    const hits = [], rowsOut = [];
    for (let r = 0, i = 0; r < rows; r++) {
      const row = new Array(cols);
      for (let c = 0; c < cols; c++, i++) {
        const v = values[i];
        if (!v) { row[c] = TILE[UNK]; continue; }
        row[c] = v.k === S ? wallCell(open, (r + 1) * w + c + 1, w) : v.k === WATER ? waterCell(v.depth) : TILE[v.k];
        if (v.hits.length) {
          for (const h of v.hits) hits.push(h);
          row[c] = hitCell(v, py, marks) ?? row[c];
        }
      }
      rowsOut.push(row);
    }
    picture = job.base = { marks, grid: maskShape(rowsOut, activeShape), text: [], detector: pickDetector(hits, px, py, pz) };
  }
  caveHint(player);
  const grid = overlay(picture.grid, picture.text);

  const reserved = underPointer(cfg);
  const entityStyle = cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1);
  const mobs = entityStyle > 0 || needCount || asksCreatures(cfg)
    ? radarMobs(player, Math.max(Math.max(hc, hr) * 1.45, 64), others ?? otherPlayersInDim(player)) : null;
  const signs = drawSigns(grid, player, cfg, { px, pz, py, reach: ABOVE + 1, hc, hr, shape: activeShape, zoom: 1, lifts: null, moved: false, giant: !!view?.giant, code: view?.code }, reserved, mobs);
  stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, activeShape);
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
      reserved: reserved.cells,
      pointer: cfg.mapPointer ?? 2,
      skip: signs?.met,
    });
  }

  maskShape(grid, activeShape);
  return { gridText: gridToText(grid), signs: signs?.text ?? "", hostiles, modeLabel: "§bCave View", detector: picture.detector };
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
  const at = player.location;
  const px = Math.floor(at.x), py = Math.floor(at.y), pz = Math.floor(at.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const activeShape = view?.giant ? "square" : (shape === true ? "circle" : shape === false ? "square" : shape);

  const kind = "layer:" + y;
  const job = samplePlane(player.id, dim, `${kind}/${activeShape}/${cols}/${rows}/${px}/${pz}`, () => ({
    kind, cols, rows, shape: activeShape, stride: 1, x0: px - hc, z0: pz - hr, ttl: 30, refresh: 30,
    skip: activeShape === "square" ? null : (c, r) => !insideShape(c - hc, r - hr, hc, hr, activeShape),
    same: (a, b) => a === b,
    read: (rd, x, z) => {
      const found = [];
      const k = find(rd, x, y, z, found);
      const h = found[0];
      return h ? tileCell(h.poi ? SONAR[`poi_${h.poi}`] : SONAR.ore[h.cls][0]) : k;
    },
  }));
  // Ping consumes whole planes, never advance Y because a partial frame was requested.
  if (label === "Ping" && !job.done) return null;
  if (!job.base) {
    const { values } = job, w = cols + 2, picture = [];
    const open = carvedMap(cols, rows, (i) => values[i] === O || values[i] === WATER || values[i] === LAVA);
    for (let r = 0, i = 0; r < rows; r++) {
      const row = new Array(cols);
      for (let c = 0; c < cols; c++, i++) {
        const v = values[i] ?? UNK;
        row[c] = typeof v === "object" ? v : v === S ? wallCell(open, (r + 1) * w + c + 1, w) : v === WATER ? WATER_CELLS[1] : TILE[v];
      }
      picture.push(row);
    }
    job.base = { grid: maskShape(picture, activeShape), text: [] };
  }
  const grid = overlay(job.base.grid, job.base.text);
  if (label !== "Ping" || y === py || y === py + 1) stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, activeShape);
  maskShape(grid, activeShape);
  return gridToText(grid);
}

export function sonarClear(id) { forgetPlane(id); }
