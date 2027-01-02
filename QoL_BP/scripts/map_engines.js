// Swappable surface map engine registry (zero world.* access at import time).
// Keeps surface sampling, shapes, bezels and radar overlays independent of the renderer.
import { SONAR } from "./map_atlas.js";
import { strideOf } from "./map_zoom.js";
import { paintRelief, tileCell, lookOf, flatten, heightsOf, WATER_CELLS, GAP } from "./map_relief.js";

const NO_LIFTS = Object.freeze([]);
const clampDepth = (d) => (d < 0 ? 0 : d > 7 ? 7 : d);

// Perfected Rei-style 2D Satellite renderer:
// - 1:1 top-down fidelity (zero lift/occlusion from overhead arches or tall walls)
// - 1-block terrace NW hillshade with sunlit drop-off rims on roofs & ledges
// - Direct-south overhang/wall contact shadows (any drop of 2+ from the north or west), 8-block topographic contours & canopy clump relief
// - Tight 2-tile NW->SE cast shadow and bank/bridge shadow darkening on water
export function paintRei2D(samples, zoom = 1, width) {
  const cols = width ?? samples[0]?.length ?? 0, flat = flatten(samples, width);
  const total = flat.length, rows = cols ? total / cols : 0;
  const H = heightsOf(flat, total);
  const unk = tileCell(SONAR.unknown);
  const grid = new Array(rows);
  const z = Math.max(1, zoom || 1);
  const s1Min = Math.max(3, z * 2);
  const s2Min = Math.max(5, z * 4);
  // Two points side by side lie z blocks apart. Measured with the rules for one block, every slope farther out is a cliff
  // and the map turns to noise: what counts as steep, and the height between two contours, grow with the zoom.
  const steep = Math.max(2, z), gentle = z <= 2 ? 1 : Math.ceil(z / 2), lines = z <= 2 ? 3 : z <= 4 ? 4 : 5;
  for (let r = 0, i = 0; r < rows; r++) {
    const row = grid[r] = new Array(cols);
    for (let c = 0; c < cols; c++, i++) {
      const y = H[i];
      if (y === GAP) { row[c] = unk; continue; }
      const s = flat[i];
      let ny = r ? H[i - cols] : y, wy = c ? H[i - 1] : y;
      if (ny === GAP) ny = y;
      if (wy === GAP) wy = y;
      const y1 = r && c ? H[i - cols - 1] : GAP;
      if (s.water) {
        let idx = clampDepth((s.depth || 1) - 1);
        const bank = Math.max(ny > y && !flat[i - cols].water ? ny - y : 0, wy > y && !flat[i - 1].water ? wy - y : 0);
        if (bank >= 4) idx = clampDepth(idx + 2);
        else if (bank >= 2) idx = clampDepth(idx + 1);
        if (y1 - y >= s1Min && !flat[i - cols - 1].water) idx = clampDepth(idx + 2);
        row[c] = WATER_CELLS[idx];
        continue;
      }
      const look = s.look ?? lookOf(s.mat);
      if (y1 - y >= s1Min) { row[c] = look.top[3]; continue; }
      const dn = y - ny, dw = y - wy, slope = dn + dw;
      let shade = dn <= -steep || dw <= -steep || slope <= -steep ? 3 :
        dn >= steep || dw >= steep || slope >= gentle ? 0 :
          slope <= -gentle ? 2 : 1;
      if (shade === 1) {
        const sy = r + 1 < rows ? H[i + cols] : y, ey = c + 1 < cols ? H[i + 1] : y;
        // Sunlit crest rim above sharp SE drop-off.
        if (sy !== GAP && y - sy >= steep || ey !== GAP && y - ey >= steep) shade = 0;
        // Topographic elevation contour on smooth slopes.
        else if (look.contour) {
          const b0 = y >> lines, bn = ny >> lines, bw = wy >> lines;
          if (b0 > bn || b0 > bw) shade = 0;
          else if (b0 < bn || b0 < bw) shade = 2;
        }
        // Subtle forest canopy clump relief.
        if (shade === 1 && look.leaves) {
          if (!leafy(flat, i, r + 1 < rows, cols) || !leafy(flat, i, c + 1 < cols, 1)) shade = 2;
          else if (!leafy(flat, i, r > 0, -cols) || !leafy(flat, i, c > 0, -1)) shade = 0;
        }
      }
      if (shade < 2 && r >= 2 && c >= 2 && H[i - 2 * cols - 2] - y >= s2Min) shade = 2;
      row[c] = look.top[shade];
    }
  }
  return { grid, lifts: NO_LIFTS };
}

function leafy(flat, i, exists, step) {
  const s = exists ? flat[i + step] : null;
  return !s || (s.look ?? lookOf(s.mat)).leaves;
}

export const SURFACE_ENGINES = Object.freeze([
  Object.freeze({
    id: "relief",
    index: 0,
    label: "2.5D Diorama",
    short: "2.5D",
    badge: "2.5D",
    projection: "2.5D",
    icon: "view_surface",
    option: "2.5D Diorama · Close and Near; farther out it is Rei 2D",
    paint: (samples, { zoom, cols } = {}) => paintRelief(samples, zoom, true, cols),
  }),
  Object.freeze({
    id: "rei2d",
    index: 1,
    label: "Rei 2D Satellite",
    short: "Rei 2D",
    badge: "Rei 2D",
    projection: "2D",
    icon: "map",
    option: "Rei 2D Satellite · pure top-down + contours",
    paint: (samples, { zoom, cols } = {}) => paintRei2D(samples, zoom, cols),
  }),
]);

export function surfaceEngineByIndex(idx) {
  const n = Number(idx);
  return Number.isInteger(n) && n >= 0 && n < SURFACE_ENGINES.length
    ? SURFACE_ENGINES[n]
    : SURFACE_ENGINES[0];
}

export function nextSurfaceEngineIndex(idx) {
  const cur = surfaceEngineByIndex(idx).index;
  return (cur + 1) % SURFACE_ENGINES.length;
}

export function resolveSurfaceEngine(cfg, dimId = "") {
  const chosen = surfaceEngineByIndex(cfg?.mapProjection ?? 0);
  if (chosen.id === "relief" && (dimId === "minecraft:nether" || strideOf(cfg) > 2)) {
    return SURFACE_ENGINES[1];
  }
  return chosen;
}

// The two ways of drawing the same land: today's letters, or the sharp ones of map_ink.js, which are smaller, square and have the colours of the blocks.
// Whoever has not chosen gets what his engine has here. What the sharp ones cost is in the pack's notes (building/map-letters.md).
export const SHARP_DEFAULT = Object.freeze({ relief: false, rei2d: false });
/** cfg.mapSharp: true or false as he chose, null as the engine he chose has it (not the one that stands in for it farther out, or the map would change its looks with the zoom). */
export const sharpFor = (cfg) => (cfg?.mapSharp === null ? SHARP_DEFAULT[surfaceEngineByIndex(cfg?.mapProjection ?? 0).id] : cfg?.mapSharp === true);

export function paintSurface(engineId, samples, ctx = {}) {
  const eng = SURFACE_ENGINES.find((e) => e.id === engineId) ?? SURFACE_ENGINES[1];
  return eng.paint(samples, ctx);
}
