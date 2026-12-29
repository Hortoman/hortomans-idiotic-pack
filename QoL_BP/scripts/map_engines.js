// Swappable surface map engine registry (zero world.* access at import time).
// Keeps surface sampling, shapes, bezels and radar overlays independent of the renderer.
import { tileFor, WATER_TILES, SONAR } from "./map_atlas.js";
import { paintRelief, tileCell } from "./map_relief.js";

const NO_LIFTS = Object.freeze([]);
const clampDepth = (d) => Math.max(0, Math.min(7, d));

// Perfected Rei-style 2D Satellite renderer:
// - 1:1 top-down fidelity (zero lift/occlusion from overhead arches or tall walls)
// - 1-block terrace NW hillshade with sunlit drop-off rims on roofs & ledges
// - Tight 2-tile NW->SE cast shadow and bank shadow darkening on water
export function paintRei2D(samples, zoom = 1) {
  const rows = samples.length;
  const cols = samples[0]?.length ?? 0;
  const grid = Array.from({ length: rows }, () => new Array(cols).fill(tileCell(SONAR.unknown)));
  const z = Math.max(1, zoom || 1);
  const s1Min = Math.max(3, z * 2);
  const s2Min = Math.max(5, z * 4);
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const s = samples[r][c];
      if (!s) continue;
      const north = samples[Math.max(0, r - 1)][c] ?? s;
      const west = samples[r][Math.max(0, c - 1)] ?? s;
      const south = samples[Math.min(rows - 1, r + 1)][c] ?? s;
      const east = samples[r][Math.min(cols - 1, c + 1)] ?? s;
      if (s.water) {
        let idx = clampDepth((s.depth || 1) - 1);
        if ((!north.water && north.y - s.y >= 2) || (!west.water && west.y - s.y >= 2)) {
          idx = clampDepth(idx + 1);
        }
        grid[r][c] = tileCell(WATER_TILES[idx]);
        continue;
      }
      const dn = s.y - north.y;
      const dw = s.y - west.y;
      const slope = dn + dw;
      let shade = dn <= -2 || dw <= -2 || slope <= -2 ? 3 :
        dn >= 2 || dw >= 2 || slope >= 1 ? 0 :
          slope <= -1 ? 2 : 1;
      if (shade === 1 && (s.y - south.y >= 3 || s.y - east.y >= 3)) shade = 0;
      const c1 = r >= 1 && c >= 1 ? samples[r - 1][c - 1] : null;
      if (c1 && c1.y - s.y >= s1Min) {
        shade = 3;
      } else {
        const c2 = r >= 2 && c >= 2 ? samples[r - 2][c - 2] : null;
        if (c2 && c2.y - s.y >= s2Min) shade = Math.max(shade, 2);
      }
      grid[r][c] = tileCell(tileFor(s.mat, shade));
    }
  }
  return { grid, lifts: NO_LIFTS };
}

export const SURFACE_ENGINES = Object.freeze([
  Object.freeze({
    id: "relief",
    index: 0,
    label: "2.5D Relief",
    short: "2.5D",
    badge: "2.5D",
    projection: "2.5D",
    icon: "view_surface",
    option: "2.5D Relief · volume at 1x–2x, Rei 2D at 3x–4x",
    paint: (samples, { zoom } = {}) => paintRelief(samples, zoom, true),
  }),
  Object.freeze({
    id: "rei2d",
    index: 1,
    label: "Rei 2D Satellite",
    short: "Rei 2D",
    badge: "Rei 2D",
    projection: "2D",
    icon: "map",
    option: "Rei 2D Satellite · pure top-down",
    paint: (samples, { zoom } = {}) => paintRei2D(samples, zoom),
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
  if (chosen.id === "relief" && (dimId === "minecraft:nether" || (cfg?.mapZoom ?? 1) > 2)) {
    return SURFACE_ENGINES[1];
  }
  return chosen;
}

export function paintSurface(engineId, samples, ctx = {}) {
  const eng = SURFACE_ENGINES.find((e) => e.id === engineId) ?? SURFACE_ENGINES[1];
  return eng.paint(samples, ctx);
}
