import { miniView, dot, gridToText, PX, ORE_UP, ORE_DN } from "./map.js";
import { oreTier, TIER_COLOR, oreGlyph } from "./sonar.js";
import { nearbyMobs, drawMobs, bodyOf } from "./mobs.js";
import { isPassThrough } from "./util.js";

// Side view (sagittal slice), shown while you crouch and gone again when you uncrouch (the map returns to
// the view you selected). A vertical cut through the world along the cardinal direction you face most,
// drawn like a side-scroller: forward is the LEFT of the map, back is the RIGHT, up is up, down is down.
//
// It reads like the sonar (gray rock, ores by rarity, black caves, lava, water) with just enough surface
// colour to recognise the ground:
//   ores         the sonar's tier colours (common white, iron / gold / emerald gold, diamond / ancient debris pink) and
//                the sonar's height marks (1.9.9, `oreGlyph`): full block = in the 4 layers around your feet (floor to
//                ceiling), upper half = above them, lower half = below them; setting "Ore depth marks" off = all full
//   mobs         the same sprites as every other view (mobs.js), only mobs standing in this slice
//   stone        gray: every stone type, andesite, gravel, deepslate... and anything not listed below
//   surface      grass and plants green, leaves dark green, dirt and wood brown, sand light brown
//   water        lightest at a surface that has air above it, top 3 blocks lightest, then one step darker per block;
//                water with no air above it (a pocket in a cave) is dark       lava  dark red       air / caves  black
//   you          two bright red dots (head and body) in the centre column
export const FWD = [[0, 1], [-1, 0], [0, -1], [1, 0]]; // S, W, N, E (yaw 0, 90, 180, 270)
export const NAMES = ["S", "W", "N", "E"];

const ORE = TIER_COLOR; // the sonar's ore colours, so ores can be matched between the two views
const STONE = "§7", BROWN = "§n", SAND = "§h", GRASS = "§q", LEAF = "§2";
const AIR = ["§0", "█"];
const LAVA = ["§4", "█"];
const UNKNOWN = ["§8", "█"]; // chunk not loaded
// Water ramp. The top 3 blocks of water under an open surface are all the lightest colour; from the 4th block
// down it gets one step darker per block: bright cyan (blocks 1-3), teal, aqua, blue, lapis, navy (8th and below).
const RAMP = ["§b", "§s", "§3", "§9", "§t", "§1"].map((c) => [c, "█"]);
const DEEP = RAMP[RAMP.length - 1];
const LIGHT_BLOCKS = 3; // how many blocks under the surface stay the lightest colour
const MAX_UP = 40; // how far above a water cell the surface is looked for

// Water column above (x, y, z): where its top is and whether air (or a plant, lily pad...) sits on it. The
// result is memoised for every cell it passed, so a whole column costs about one read per block.
function waterInfo(dim, x, y, z, memo) {
  const k = (yy) => `${x},${yy},${z}`;
  const seen = [y];
  let top = y, info;
  for (;;) {
    const known = memo.get(k(top + 1));
    if (known) { info = known; break; }
    if (top - y >= MAX_UP) { info = { top: top + 1, open: true }; break; } // very deep: dark anyway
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

// [pattern on the id without "minecraft:", colour, soft]. First match wins; no match = stone gray. "soft"
// blocks have no collision but are still drawn (plants); every other non-solid block (torches, rails...)
// reads as open air.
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

// `dy` = height of the cell relative to your feet and `marks` = draw the ore height marks (see `oreGlyph`).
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

// `view` = { cols, rows } (odd numbers); without it the cfg.mapSize minimap size is used.
export function renderSlice(player, cfg, view) {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const { cols, rows } = view ?? miniView(cfg);
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  let yaw = 0;
  try { yaw = ((player.getRotation().y % 360) + 360) % 360; } catch {}
  const i = Math.round(yaw / 90) % 4;
  const [fx, fz] = FWD[i];

  const memo = new Map();
  const marks = cfg.oreArrows !== false;
  const grid = [];
  for (let r = 0; r < rows; r++) {
    const row = [];
    const dy = hr - r;
    for (let c = 0; c < cols; c++) {
      const k = hc - c; // left = forward
      const [col, ch] = cell(dim, px + fx * k, py + dy, pz + fz * k, memo, dy, marks);
      row.push([col, ch === "▀" ? ORE_UP : ch === "▄" ? ORE_DN : PX]);
    }
    grid.push(row);
  }
  if (cfg.mapEntities !== false) drawMobs(grid, nearbyMobs(player, Math.max(hc, hr) * 1.5), sidePlacer(px, py, pz, fx, fz, hc, hr), "side", PX);
  if ((cfg.mapPointer ?? 2) > 0) { dot(grid, hr - 1, hc); dot(grid, hr, hc); } // head, body
  return gridToText(grid);
}

// Places a mob on a side view (1.9.10): a mob shows when its body reaches into the slice plane (its centre is less than half a
// block away for a 1-wide mob, 1 block for a 2-wide one, ...); its centre column is where it really stands along the view
// direction (fractional), its row is the row of its feet block. `rowOf(dy)` maps a height difference to a grid row (default:
// the HUD view, up is up around the middle row hr).
export function sidePlacer(px, py, pz, fx, fz, hc, hr, rowOf = (dy) => hr - dy) {
  return (e) => {
    const dx = e.location.x - (px + 0.5), dz = e.location.z - (pz + 0.5);
    const lateral = fx === 0 ? dx : dz;
    if (Math.abs(lateral) >= 0.5 + (bodyOf(e).W - 1) / 2) return null;
    const ahead = dx * fx + dz * fz; // blocks in front of you
    return [hc + 0.5 - ahead, rowOf(Math.floor(e.location.y) - py), "bottom"];
  };
}
