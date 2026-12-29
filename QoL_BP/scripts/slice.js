import { tileCell } from "./map_relief.js";
import { miniView, materialOf, gridToText } from "./map.js";
import { samplePlane } from "./map_work.js";
import { wallTile, oreTier, oreClass, poiClass, TIER_COLOR, oreGlyph } from "./sonar.js";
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
const UNKNOWN_CELL = { t: "unk" };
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

  let tops, water;
  const job = samplePlane(player.id, dim, {
    kind: "slice", key: ["slice", cols, rows, px, py, pz, fx, fz].join("/"),
    cols, rows, ttl: 30, refresh: 10,
    position: (c, r) => [px + fx * (hc - c), pz + fz * (hc - c), py + hr - r],
    invalidate: (x, z) => {
      tops?.delete(x + "," + z);
      water?.delete(x + "," + z);
    },
    read: (reader, x, z, y) => {
      try {
        const b = reader.getBlock({ x, y, z });
        if (!b) return null;
        const id = b.typeId;
        if (b.isLiquid || /kelp|seagrass|bubble_column/.test(id)) {
          if (/lava/.test(id)) return { t: "lava" };
          const key = x + "," + z;
          water ??= new Map();
          let info = water.get(key);
          if (!info || y > info.top || y < info.bottom - 1) {
            let top = y, open = false;
            while (top - y < 7) {
              const u = reader.getBlock({ x, z, y: top + 1 });
              if (!u || !(u.isLiquid || /kelp|seagrass|bubble_column/.test(u.typeId)) || /lava/.test(u.typeId)) {
                open = u?.isAir || u?.isSolid === false && !u?.isLiquid;
                break;
              }
              top++;
            }
            info = { top, open, bottom: y };
            water.set(key, info);
          }
          info.bottom = Math.min(info.bottom, y);
          return { t: "water", idx: info.open ? Math.min(7, info.top - y) : 7 };
        }
        const poi = poiClass(id);
        if (poi) return { t: "poi", poi };
        const cls = oreClass(id);
        if (cls >= 0) return { t: "ore", cls };
        if (b.isAir || isPassThrough(id) || b.isSolid === false && !paint(id).soft) {
          const key = x + "," + z;
          tops ??= new Map();
          if (!tops.has(key)) {
            const tb = reader.getTopmostBlock({ x, z });
            tops.set(key, tb?.y ?? tb?.location?.y ?? -Infinity);
          }
          return { t: y > tops.get(key) ? "sky" : "cave" };
        }
        const mat = materialOf(id);
        return { t: "solid", mat, rock: mat === "stone" || mat === "cobble" || mat === "deepslate" };
      } catch { return null; }
    },
  });
  const raw = Array.from({ length: rows }, (_, r) => Array.from({ length: cols }, (_, c) =>
    job.cells[r * cols + c]?.value ?? UNKNOWN_CELL));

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
        g = raw[r - 1]?.[c]?.t === "sky" ? tileFor(s.mat, 0) : wallTile(isCaveAir, r, c);
      } else {
        const topAir = raw[r - 1]?.[c]?.t === "sky";
        g = tileFor(s.mat, topAir ? 0 : 1);
      }
      row.push(tileCell(g));
    }
    grid.push(row);
  }

  if ((cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1)) > 0) {
    const place = sidePlacer(px, py, pz, fx, fz, hc, hr);
    drawMobIcons(grid, nearbyMobs(player, Math.max(hc, hr) * 1.5), (e) => {
      const pos = place(e);
      return pos && [pos[0] - 0.5, pos[1]];
    }, {
      style: cfg.mapEntityStyle ?? 1,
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
