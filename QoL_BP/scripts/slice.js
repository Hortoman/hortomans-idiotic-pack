import { tileCell, lookOf, overlay, setCell, WATER_CELLS } from "./map_relief.js";
import { miniView, materialOf, gridToText } from "./map.js";
import { samplePlane } from "./map_work.js";
import { carvedMap, wallCell, oreTier, oreClass, poiClass, TIER_COLOR, oreGlyph } from "./sonar.js";
import { nearbyMobs, drawMobIcons, bodyOf } from "./mobs.js";
import { isPassThrough } from "./util.js";
import { SONAR } from "./map_atlas.js";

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

// ---- HUD slice. A cell value is one of these shared objects, never a fresh one per block.
// `open` cells are carved (they give the rock its cyan rim); `sky` lights the block below it.
const plain = (glyph, open = false, sky = false) => Object.freeze({ cell: tileCell(glyph), open, sky });
const SKY = plain(SONAR.sky, false, true), CAVE = plain(SONAR.open_level, true), HOT = plain(SONAR.lava, true);
const WET = WATER_CELLS.map((cell) => Object.freeze({ cell, open: true, sky: false }));
const WATERY = /^(flowing_)?water$|kelp|seagrass|bubble_column/;
const solids = new Map();

function sliceKind(id) {
  let k = solids.get(id);
  if (!k) {
    const short = id.replace("minecraft:", "");
    const poi = poiClass(id), cls = oreClass(id), mat = materialOf(id);
    if (/lava/.test(short)) k = HOT;
    else if (WATERY.test(short)) k = { water: true };
    else if (poi) k = plain(SONAR[`poi_${poi}`]);
    else if (cls >= 0) k = plain(SONAR.ore[cls][0]);
    else if (/^(air|cave_air|void_air)$/.test(short) || isPassThrough(id)) k = { air: true };
    else k = { cell: lookOf(mat).top[1], lit: lookOf(mat).top[0], rock: mat === "stone" || mat === "cobble" || mat === "deepslate", ask: !paint(id).soft };
    solids.set(id, k);
  }
  return k;
}

// Terraria-style true-color side-slice HUD renderer (sky silhouette, cyan-rimmed caves, glowing ores & POIs).
export function renderSlice(player, cfg, view) {
  const dim = player.dimension;
  const loc = player.location;
  const px = Math.floor(loc.x), py = Math.floor(loc.y), pz = Math.floor(loc.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  let yaw = 0;
  try { yaw = ((player.getRotation().y % 360) + 360) % 360; } catch {}
  const [fx, fz] = FWD[Math.round(yaw / 90) % 4];

  const job = samplePlane(player.id, dim, ["slice", cols, rows, px, py, pz, fx, fz].join("/"), () => {
    // One entry per map column, for the length of one pass.
    const tops = new Array(cols), water = new Array(cols);
    return {
      kind: "slice", cols, rows, ttl: 30, refresh: 10,
      x0: px + fx * hc, z0: pz + fz * hc, fx, fz, y0: py + hr,
      same: (a, b) => a === b,
      begin: () => { tops.fill(undefined); water.fill(undefined); },
      invalidate: () => { tops.fill(undefined); water.fill(undefined); },
      read: (rd, x, z, y, c) => {
        try {
          const b = rd.at(x, y, z);
          if (!b) return null;
          const k = sliceKind(b.typeId);
          if (k.water) {
            let info = water[c];
            if (!info || y > info.top || y < info.bottom - 1) {
              let top = y, open = false;
              while (top - y < 7) {
                const u = rd.at(x, top + 1, z);
                const above = u && sliceKind(u.typeId);
                if (!above?.water) {
                  open = !!above && above !== HOT && (above.air || u.isSolid === false);
                  break;
                }
                top++;
              }
              info = water[c] = { top, open, bottom: y };
            }
            info.bottom = Math.min(info.bottom, y);
            return WET[info.open ? Math.min(7, info.top - y) : 7];
          }
          if (k.air || k.ask && b.isSolid === false) {
            if (tops[c] === undefined) {
              const tb = rd.top(x, z);
              tops[c] = tb?.y ?? tb?.location?.y ?? -Infinity;
            }
            return y > tops[c] ? SKY : CAVE;
          }
          return k;
        } catch { return null; }
      },
    };
  });

  if (!job.base) {
    const { values } = job, w = cols + 2, picture = [];
    const open = carvedMap(cols, rows, (i) => values[i]?.open);
    const unknown = tileCell(SONAR.unknown);
    for (let r = 0, i = 0; r < rows; r++) {
      const row = new Array(cols);
      for (let c = 0; c < cols; c++, i++) {
        const s = values[i];
        row[c] = !s ? unknown : s.lit && r && values[i - cols]?.sky ? s.lit : s.rock ? wallCell(open, (r + 1) * w + c + 1, w) : s.cell;
      }
      picture.push(row);
    }
    job.base = { grid: picture, text: [] };
  }
  const grid = overlay(job.base.grid, job.base.text);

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
    if (grid[hr - 1]?.[hc]) setCell(grid, hr - 1, hc, tileCell(SONAR.player_head));
    if (grid[hr]?.[hc]) setCell(grid, hr, hc, tileCell(SONAR.player_body));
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
