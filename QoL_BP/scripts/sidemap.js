import { frame, footerLine, dot } from "./map.js";
import { cell, FWD, NAMES, sidePlacer } from "./slice.js";
import { nearbyMobs, drawMobs } from "./mobs.js";

// Full side profile, shown at the bottom of the map settings form (look up + sneak). It replaces the fullscreen map
// (removed in 1.8.6): the form can't draw cells smaller than one block, so extra views gained nothing, and the one
// thing a form CAN do well is be tall.
//
// The same vertical cut as the crouch side view (slice.js: forward = LEFT, back = RIGHT, up is up), but not limited to
// a window around you: 21 columns (the width one form line holds without wrapping, measured in 1.8.5) and ONE ROW PER
// BLOCK OF WORLD HEIGHT, from just above the highest block (1.8.7: no sky above that) to the bottom of the world at the bottom (overworld -64..319 =
// 384 rows). The form scrolls, so the length is not a problem. Your two dots (body, head) mark where you are. It is
// a snapshot taken when the form opens; reopen it to refresh.
const COLS = 21; // odd: you are the middle column, 10 blocks forward and 10 back
const HEIGHTS = { "minecraft:overworld": [-64, 320], "minecraft:nether": [0, 128], "minecraft:the_end": [0, 256] };

// [lowest y, one above the highest y] of this dimension.
export function heightRange(dim) {
  try {
    const h = dim.heightRange;
    if (h && Number.isFinite(h.min) && Number.isFinite(h.max) && h.max > h.min) return [h.min, h.max];
  } catch {}
  return HEIGHTS[dim.id] ?? HEIGHTS["minecraft:overworld"];
}

// The sky is not drawn: the map ends SKY_GAP empty rows above the highest block of the 21 columns (or above your head,
// if you are higher, e.g. flying). Nether / end / caves are unchanged because their top is solid anyway. Uses the
// native topmost-block lookup (one call per column); if it fails for every column the full height is drawn.
const SKY_GAP = 2;
function skyStart(dim, px, pz, fx, fz, half, py, minY, worldMax) {
  let top = -Infinity;
  for (let c = 0; c < COLS; c++) {
    const k = half - c;
    try {
      const b = dim.getTopmostBlock({ x: px + fx * k, z: pz + fz * k });
      if (b) top = Math.max(top, b.y);
    } catch {}
  }
  if (top === -Infinity) return worldMax;
  top = Math.max(top, py + 1); // keep your head on the map
  return Math.min(worldMax, Math.max(minY + 1, top + 1 + SKY_GAP));
}

export function renderSide(player, cfg) {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  const [minY, worldMax] = heightRange(dim);
  const half = COLS >> 1;
  let yaw = 0;
  try { yaw = ((player.getRotation().y % 360) + 360) % 360; } catch {}
  const i = Math.round(yaw / 90) % 4;
  const [fx, fz] = FWD[i];

  const memo = new Map();
  const marks = cfg.oreArrows !== false;
  const maxY = skyStart(dim, px, pz, fx, fz, half, py, minY, worldMax);
  const rows = maxY - minY;
  const grid = [];
  for (let y = maxY - 1; y >= minY; y--) {
    const row = [];
    for (let c = 0; c < COLS; c++) {
      const k = half - c; // left = forward
      row.push(cell(dim, px + fx * k, y, pz + fz * k, memo, y - py, marks));
    }
    grid.push(row);
  }
  if (cfg.mapEntities !== false) drawMobs(grid, nearbyMobs(player, 40, 120), sidePlacer(px, py, pz, fx, fz, half, 0, (dy) => maxY - 1 - py - dy), "side");
  if ((cfg.mapPointer ?? 2) > 0) {
    const r = maxY - 1 - py; // row of your feet; your head is the row above
    dot(grid, r, half);
    dot(grid, r - 1, half);
  }
  // Both header lines stay well under the ~36 letters a form line holds, or they wrap.
  const head = `§7Side §8${COLS}x${rows} §7${NAMES[i]} §8(front = left)\n§8top y${maxY - 1} / bottom y${minY}`;
  return frame(head, grid, footerLine(px, py, pz, cfg));
}
