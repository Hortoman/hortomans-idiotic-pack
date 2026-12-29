import { system } from "@minecraft/server";
import { miniView, frame, footerLine, waterShade, stampPlayer, maskCircle, gridToText, PX, ORE_UP, ORE_DN } from "./map.js";
import { nearbyMobs, drawMobIcons, countHostiles } from "./mobs.js";
import { warnOnce, isPassThrough } from "./util.js";

// Sonar view. Bedrock scripts can't change how the world is rendered, so this is a HUD map.
//
// 1) The slice. Every cell is a column of four blocks around you:
//        ceiling  (feet + 2)   <- what would fall on your head
//        head     (feet + 1)
//        body     (feet)
//        floor    (feet - 1)   <- what you would step into
//    Lava, water and voids in those four override solid blocks, so a cell tells you what happens if you
//    tunnel/walk into it:
//        dark red = lava in the column         blue  = water in the column
//        black = void: open air at body or head height, or a floor that drops away (3+ open blocks)
//        gray  = solid rock
//    Hazards are checked exactly, at 1 block per cell.
//
// 2) Ores. A background job scans the 4 block layers of the slice plus 4 layers above and 4 below them (dy -5..+6
//    around your feet) every few seconds and draws each ore, coloured by tier (the same colours the side view uses):
//        white = common (coal, copper, lapis, redstone, nether quartz, nether gold)
//        gold  = iron, gold, emerald
//        pink  = diamond, ancient debris
//    Depth is shown by the SHAPE of the cell, not by shading (1.9.0): a full block = in the 4 layers of the slice
//    (floor, body, head, ceiling), an upper half block = 3-6 blocks ABOVE them, a lower half block = 3-6 blocks BELOW.
//    The half blocks only keep their colour; the other half of the cell shows what is behind the HUD.
const BELOW = -5, ABOVE = 6; // ore scan layers around your feet: floor is -1, ceiling +2
const RESCAN = 40;  // ticks between ore scans (200 for the giant map)
const VOID_DEPTH = 3; // floor open and this many open blocks in a row below you = a drop (void)

// Ore colour per tier. Every cell is a glyph of the same width as a full block, so the grid keeps a constant width.
export const TIER_COLOR = ["§f", "§p", "§d"];
const GLYPH_UP = "▀", GLYPH_DOWN = "▄", GLYPH_LEVEL = "█";

const COLORS = {
  solid: ["§7", PX, false],
  void: ["§0", PX, false],
  lava: ["§4", PX, true],
  unknown: ["§8", PX, false],
};

const S = 0, O = 1, WATER = 2, LAVA = 3, UNK = 4;
// Plants that grow under water are part of the water column (their blocks are not "liquid" to the API).
const WET = /kelp|seagrass|bubble_column/;
const tierCache = new Map();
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
  const s = id.replace("minecraft:", "");
  if (/(^|_)diamond_ore$|ancient_debris$/.test(s)) t = 2;
  else if (/nether_gold_ore$|quartz_ore$/.test(s)) t = 0;
  else if (/(^|_)(iron|gold|emerald)_ore$/.test(s)) t = 1;
  else if (/_ore$/.test(s)) t = 0;
  else t = -1;
  tierCache.set(id, t);
  return t;
}

// Depth of the WHOLE water column through (x, y, z): contiguous water counted up and down from the cell that
// was hit, whichever of the four layers it was (kelp / seagrass count as water). The shade stops changing at 7+
// (dark blue), so counting stops there too: that keeps it to about 14 reads per cell however deep the lake is.
function waterCell(dim, x, y, z) {
  const isWater = (yy) => {
    try { const b = dim.getBlock({ x, y: yy, z }); return !!b && ((b.isLiquid && !/lava/.test(b.typeId)) || WET.test(b.typeId)); } catch { return false; }
  };
  let n = 1;
  for (let yy = y + 1; n < 7 && isWater(yy); yy++) n++;
  for (let yy = y - 1; n < 7 && isWater(yy); yy--) n++;
  return [waterShade(n), PX, true];
}

// One map cell. full=false is the old single-layer slice (body height only).
function sonarCell(dim, x, y, z, full) {
  const at = (dy) => { try { return kind(dim.getBlock({ x, y: y + dy, z })); } catch { return UNK; } };
  const body = at(0);
  if (body === UNK) return COLORS.unknown;
  if (!full) return body === LAVA ? COLORS.lava : body === WATER ? waterCell(dim, x, y, z) : body === O ? COLORS.void : COLORS.solid;

  const ceil = at(2), head = at(1), floor = at(-1);
  if (ceil === LAVA || head === LAVA || body === LAVA || floor === LAVA) return COLORS.lava;
  if (ceil === WATER) return waterCell(dim, x, y + 2, z);
  if (head === WATER) return waterCell(dim, x, y + 1, z);
  if (body === WATER) return waterCell(dim, x, y, z);
  if (floor === WATER) return waterCell(dim, x, y - 1, z);

  // Floor is open: look down. Stop at the first solid block (a short step is harmless); a liquid
  // underneath is the hazard; three open blocks in a row is a void.
  if (floor === O) {
    let open = 1;
    for (let d = 2; d <= VOID_DEPTH; d++) {
      const k = at(-d);
      if (k === LAVA) return COLORS.lava;
      if (k === WATER) return waterCell(dim, x, y - d, z);
      if (k === S) { open = 0; break; }
      open++;
    }
    if (open >= VOID_DEPTH) return COLORS.void;
  }

  return body === S && head === S ? COLORS.solid : COLORS.void;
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
            if (id.endsWith("_ore") || id.endsWith("ancient_debris")) {
              const tier = oreTier(id);
              if (tier >= 0) found.push({ x: c.x + dx, y: c.y + dy, z: c.z + dz, tier });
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

// Distance in blocks from the 4 layers of the slice (floor -1, body 0, head +1, ceiling +2); 0 = inside them.
const levelDist = (dy) => (dy > 2 ? dy - 2 : dy < -1 ? -1 - dy : 0);

// The ore height mark, shared by the sonar and both side maps (1.9.9): full block = inside the 4 layers (dy -1..+2),
// upper half = above them, lower half = below them. `marks` false (setting "Ore depth marks" off) = always a full block.
export const oreGlyph = (dy, marks = true) => (!marks || levelDist(dy) === 0 ? GLYPH_LEVEL : dy > 2 ? GLYPH_UP : GLYPH_DOWN);
const hudOreGlyph = (dy, marks = true) => (!marks || levelDist(dy) === 0 ? PX : dy > 2 ? ORE_UP : ORE_DN);

// Draws ore hits onto a grid. `locate(hit)` returns [row, col] for the hit or null when it is off the grid.
// Draw priority, highest first:
//   1. ore at your own level (feet or head height)  - beats everything, even hazards
//   2. hazards: lava (bright red) and water         - beat every ore that is above or below you
//   3. ore above or below you                       - beats gaps and rock
//   4. gaps (void, black)                           - beat rock
//   5. solid rock (gray)
// Within one cell, a level ore beats an off-level ore; after that the higher tier wins, then the
// ore closest to your level.
function mergeOres(grid, hits, py, arrows, locate) {
  const width = grid[0]?.length ?? 0;
  const rank = (tier, dy) => (levelDist(dy) === 0 ? 10 : 0) + tier;
  const best = new Map();
  for (const h of hits) {
    const rc = locate(h);
    if (!rc) continue;
    const [r, c] = rc;
    if (r < 0 || c < 0 || r >= grid.length || c >= width) continue;
    const dy = h.y - py;
    const k = r * width + c;
    const cur = best.get(k);
    if (!cur || rank(h.tier, dy) > rank(cur.tier, cur.dy) || (rank(h.tier, dy) === rank(cur.tier, cur.dy) && levelDist(dy) < levelDist(cur.dy))) best.set(k, { tier: h.tier, dy });
  }
  for (const [k, o] of best) {
    const row = grid[Math.floor(k / width)];
    const col = k % width;
    if (row[col][2] && levelDist(o.dy) !== 0) continue; // hazards hide off-level ore; level ore shows through
    const glyph = hudOreGlyph(o.dy, arrows);
    row[col] = [TIER_COLOR[o.tier] ?? TIER_COLOR[0], glyph, false];
  }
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

  const full = cfg.sonarHazards !== false;
  const grid = [];
  for (let r = 0; r < rows; r++) {
    const row = [];
    for (let c = 0; c < cols; c++) row.push(sonarCell(dim, px + c - hc, py, pz + r - hr, full));
    grid.push(row);
  }

  mergeOres(grid, st.hits, py, cfg.oreArrows !== false, (h) => [h.z - pz + hr, h.x - px + hc]);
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
    }, { style: entityStyle, use2x2: cols >= 33 && rows >= 25, circular });
  }

  stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, circular);
  if (circular) maskCircle(grid);
  return { gridText: gridToText(grid), hostiles, modeLabel: "§bSonar" };
}

export function renderSonar(player, cfg, tick, view) {
  const { gridText } = renderSonarHud(player, cfg, tick, view, cfg?.mapShape === 1 ? "square" : "circle");
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const foot = footerLine(px, py, pz, cfg);
  return `${gridText}${foot ? `\n${foot}` : ""}`;
}

function layerCell(dim, x, y, z) {
  let b;
  try { b = dim.getBlock({ x, y, z }); } catch { return COLORS.unknown; }
  if (!b) return COLORS.unknown;
  if (b.isLiquid) return /lava/.test(b.typeId) ? COLORS.lava : ["§9", PX, true];
  if (WET.test(b.typeId)) return ["§9", PX, true];
  const tier = oreTier(b.typeId);
  if (tier >= 0) return [TIER_COLOR[tier] ?? TIER_COLOR[0], PX, false];
  if (b.isAir || isPassThrough(b.typeId)) return COLORS.void;
  return (typeof b.isSolid === "boolean" ? b.isSolid : true) ? COLORS.solid : COLORS.void;
}

export function renderLayer(player, cfg, y, view, label = "Layer", shape = "square") {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const circular = shape === "circle" && !view?.giant;
  const grid = [];
  for (let r = 0; r < rows; r++) {
    const row = [];
    for (let c = 0; c < cols; c++) row.push(layerCell(dim, px + c - hc, y, pz + r - hr));
    grid.push(row);
  }
  if (circular) maskCircle(grid);
  if (label !== "Ping" || y === py || y === py + 1) stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, circular);
  if (circular) maskCircle(grid);
  return frame(`§7${label} §8y${y}`, grid, "");
}

export function sonarClear(id) { state.delete(id); }
