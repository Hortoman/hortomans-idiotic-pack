import { miniView, materialOf, gridToText } from "./map.js";
import { oreTier, oreClass, poiClass, TIER_COLOR, oreGlyph } from "./sonar.js";
import { nearbyMobs, drawMobIcons, bodyOf } from "./mobs.js";
import { isPassThrough } from "./util.js";
import { tileFor, WATER_TILES, SONAR } from "./map_atlas.js";

// Side view (sagittal slice): shown while you crouch.
// Keep cell() / paint() / FWD / NAMES / sidePlacer() unchanged for sidemap.js.
// HUD renderSlice() uses true-color E2 Terraria cross-section tiles (sky, cave rims, glowing ores, POIs, player).
export const FWD = [[0, 1], [-1, 0], [0, -1], [1, 0]]; // S, W, N, E
export const NAMES = ["S", "W", "N", "E"];

const ORE = TIER_COLOR;
const STONE = "§7", BROWN = "§n", SAND = "§h", GRASS = "§q", LEAF = "§2";
const AIR = ["§0", "█"];
const LAVA = ["§4", "█"];
const UNKNOWN = ["§8", "█"];
const RAMP = ["§b", "§s", "§3", "§9", "§t", "§1"].map((c) => [c, "█"]);
const DEEP = RAMP[RAMP.length - 1];
const LIGHT_BLOCKS = 3;
const MAX_UP = 40;

function waterInfo(dim, x, y, z, memo) {
  const k = (yy) => `${x},${yy},${z}`;
  const seen = [y];
  let top = y, info;
  for (;;) {
    const known = memo.get(k(top + 1));
    if (known) { info = known; break; }
    if (top - y >= MAX_UP) { info = { top: top + 1, open: true }; break; }
    let b;
    try { b = dim.getBlock({ x, y: top + 1, z }); } catch { info = { top, open: false }; break; }
    if (b && b.isLiquid && !/lava/.test(b.typeId)) { top++; seen.push(top); continue; }
    info = { top, open: !!b && (b.isAir || (!b.isLiquid && b.isSolid === false)) };
    break;
  }
  for (const yy of seen) memo.set(k(yy), info);
  return info;
}

function waterCell(dim, x, y, z, memo) {
  const info = memo.get(`${x},${y},${z}`) ?? waterInfo(dim, x, y, z, memo);
  return info.open ? RAMP[Math.min(Math.max(info.top - y + 1 - LIGHT_BLOCKS, 0), RAMP.length - 1)] : DEEP;
}

const RULES = [
  [/_leaves$/, LEAF, true],
  [/^(grass_block|mycelium)$|grass$|^tallgrass$|fern|bush|flower|sapling|^kelp$|seagrass|vine|lily|(^|_)moss(_|$)|^reeds$|^sugar_cane$|^cactus$|^bamboo$|wheat|^carrots$|^potatoes$|^beetroot$|berries|dandelion|poppy|tulip|orchid|allium|bluet|daisy|cornflower|lilac|peony|sunflower/, GRASS, true],
  [/dirt|farmland|path$|(^|_)mud(_|$)|podzol|^clay$/, BROWN],
  [/_log$|_wood$|planks$|_stem$|_hyphae$|mangrove_roots/, BROWN],
  [/^(red_)?sand$|sandstone/, SAND],
];
const paintCache = new Map();

export function paint(id) {
  let p = paintCache.get(id);
  if (!p) {
    const short = id.replace("minecraft:", "");
    const r = RULES.find((x) => x[0].test(short));
    p = r ? { col: r[1], soft: !!r[2] } : { col: STONE, soft: false };
    paintCache.set(id, p);
  }
  return p;
}

export function cell(dim, x, y, z, memo, dy = 0, marks = false) {
  let b;
  try { b = dim.getBlock({ x, y, z }); } catch { return UNKNOWN; }
  if (!b) return UNKNOWN;
  if (b.isLiquid) return /lava/.test(b.typeId) ? LAVA : waterCell(dim, x, y, z, memo);
  if (b.isAir || isPassThrough(b.typeId)) return AIR;
  const tier = oreTier(b.typeId);
  if (tier >= 0) return [ORE[tier] ?? ORE[0], oreGlyph(dy, marks)];
  const p = paint(b.typeId);
  const solid = typeof b.isSolid === "boolean" ? b.isSolid : true;
  if (!solid && !p.soft) return AIR;
  return [p.col, "█"];
}

// Terraria-style true-color side-slice HUD renderer (sky silhouette, cyan-rimmed caves, glowing ores & POIs).
export function renderSlice(player, cfg, view) {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  let yaw = 0;
  try { yaw = ((player.getRotation().y % 360) + 360) % 360; } catch {}
  const [fx, fz] = FWD[Math.round(yaw / 90) % 4];

  const memo = new Map();
  // Column surface tops so air above ground renders as night sky, air below ground renders as cave interior.
  const tops = [];
  for (let c = 0; c < cols; c++) {
    const k = hc - c;
    let ty = -9999;
    try { const tb = dim.getTopmostBlock({ x: px + fx * k, z: pz + fz * k }); if (tb) ty = tb.y; } catch {}
    tops.push(ty);
  }

  // Pass 1: sample slice cells
  const raw = [];
  for (let r = 0; r < rows; r++) {
    const row = [];
    const wy = py + (hr - r);
    for (let c = 0; c < cols; c++) {
      const k = hc - c;
      const wx = px + fx * k, wz = pz + fz * k;
      let b;
      try { b = dim.getBlock({ x: wx, y: wy, z: wz }); } catch { b = null; }
      if (!b) { row.push({ t: "unk" }); continue; }
      if (b.isLiquid) {
        if (/lava/.test(b.typeId)) { row.push({ t: "lava" }); continue; }
        const info = memo.get(`${wx},${wy},${wz}`) ?? waterInfo(dim, wx, wy, wz, memo);
        const depth = Math.max(0, info.top - wy);
        row.push({ t: "water", idx: info.open ? Math.min(7, depth) : 7 });
        continue;
      }
      if (b.isAir || isPassThrough(b.typeId)) {
        row.push({ t: wy > tops[c] ? "sky" : "cave" });
        continue;
      }
      const poi = poiClass(b.typeId);
      if (poi) { row.push({ t: "poi", poi }); continue; }
      const cls = oreClass(b.typeId);
      if (cls >= 0) { row.push({ t: "ore", cls }); continue; }
      const solid = typeof b.isSolid === "boolean" ? b.isSolid : true;
      const mat = materialOf(b.typeId);
      if (!solid && !paint(b.typeId).soft) {
        row.push({ t: wy > tops[c] ? "sky" : "cave" });
      } else {
        row.push({ t: "solid", mat, rock: mat === "stone" || mat === "cobble" || mat === "deepslate" });
      }
    }
    raw.push(row);
  }

  // Pass 2: convert to true-color E2 tiles with Terraria cyan-rimmed underground walls
  const isCaveAir = (rr, cc) => { const x = raw[rr]?.[cc]; return !!x && (x.t === "cave" || x.t === "lava" || x.t === "water"); };
  const grid = [];
  for (let r = 0; r < rows; r++) {
    const row = [];
    for (let c = 0; c < cols; c++) {
      const s = raw[r][c];
      let g = SONAR.wall_deep;
      if (s.t === "unk") g = SONAR.unknown;
      else if (s.t === "sky") g = SONAR.sky;
      else if (s.t === "cave") g = SONAR.open_level;
      else if (s.t === "lava") g = SONAR.lava;
      else if (s.t === "water") g = WATER_TILES[s.idx];
      else if (s.t === "poi") g = SONAR[`poi_${s.poi}`];
      else if (s.t === "ore") g = SONAR.ore[s.cls][0];
      else if (s.rock) {
        const edge = isCaveAir(r - 1, c) || isCaveAir(r + 1, c) || isCaveAir(r, c - 1) || isCaveAir(r, c + 1);
        g = edge ? SONAR.wall_edge : SONAR.wall_deep;
      } else {
        const topAir = raw[r - 1]?.[c]?.t === "sky";
        g = tileFor(s.mat, topAir ? 0 : 1);
      }
      row.push([null, g]);
    }
    grid.push(row);
  }

  if ((cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1)) > 0) {
    drawMobIcons(grid, nearbyMobs(player, Math.max(hc, hr) * 1.5), sidePlacer(px, py, pz, fx, fz, hc, hr), {
      style: 2,
      use2x2: false,
      circular: false,
    });
  }
  if ((cfg.mapPointer ?? 2) > 0) {
    if (grid[hr - 1]?.[hc]) grid[hr - 1][hc] = [null, SONAR.player_head];
    if (grid[hr]?.[hc]) grid[hr][hc] = [null, SONAR.player_body];
  }
  return gridToText(grid);
}

export function sidePlacer(px, py, pz, fx, fz, hc, hr, rowOf = (dy) => hr - dy) {
  return (e) => {
    const dx = e.location.x - (px + 0.5), dz = e.location.z - (pz + 0.5);
    const lateral = fx === 0 ? dx : dz;
    if (Math.abs(lateral) >= 0.5 + (bodyOf(e).W - 1) / 2) return null;
    const ahead = dx * fx + dz * fz;
    return [hc + 0.5 - ahead, rowOf(Math.floor(e.location.y) - py), "bottom"];
  };
}
