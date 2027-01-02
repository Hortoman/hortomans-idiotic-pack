// Swappable surface map engine registry (zero world.* access at import time).
// Three distinct render tiers from fastest to highest quality:
//   1: Rei 2D (lightweight top-down E2 satellite, fastest)
//   0: 2.5D Diorama (standard E2 relief, default — preserves saved index 0)
//   2: 2.5D HD (high-resolution sharp ink glyphs, directional cast shadows, contact AO & depth)
// Saved indices 0 (relief) and 1 (rei2d) are preserved verbatim; 2 adds 2.5D HD without silently forcing it.
import { SONAR } from "./map_atlas.js";
import { strideOf } from "./map_zoom.js";
import { paintRelief, tileCell, lookOf, flatten, heightsOf, WATER_CELLS, GAP } from "./map_relief.js";

const NO_LIFTS = Object.freeze([]);
const clampDepth = (d) => (d < 0 ? 0 : d > 7 ? 7 : d);

// Lightweight Rei-style 2D Satellite renderer (fast tier):
// - 1:1 top-down fidelity (zero lift/occlusion, zero tint/canopy/wall probes)
// - 1-block terrace NW hillshade with sunlit drop-off rims on roofs & ledges
// - Direct-south overhang/wall contact shadows, 8-block topographic contours & canopy clump relief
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
        if (sy !== GAP && y - sy >= steep || ey !== GAP && y - ey >= steep) shade = 0;
        else if (look.contour) {
          const b0 = y >> lines, bn = ny >> lines, bw = wy >> lines;
          if (b0 > bn || b0 > bw) shade = 0;
          else if (b0 < bn || b0 < bw) shade = 2;
        }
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
    tier: 1,
    label: "2.5D Diorama",
    short: "2.5D",
    badge: "2.5D",
    projection: "2.5D",
    sharp: false,
    tilted: true,
    icon: "view_surface",
    option: "2.5D Diorama · Standard relief (default; 2D at Middle+ / Nether)",
    paint: (samples, { zoom, cols } = {}) => paintRelief(samples, zoom, true, cols),
  }),
  Object.freeze({
    id: "rei2d",
    index: 1,
    tier: 0,
    label: "Rei 2D Fast",
    short: "Rei 2D",
    badge: "Rei 2D",
    projection: "2D",
    sharp: false,
    tilted: false,
    icon: "map",
    option: "Rei 2D · Fast pure top-down satellite",
    paint: (samples, { zoom, cols } = {}) => paintRei2D(samples, zoom, cols),
  }),
  Object.freeze({
    id: "hd",
    index: 2,
    tier: 2,
    label: "2.5D HD",
    short: "2.5D HD",
    badge: "2.5D HD",
    projection: "2.5D HD",
    sharp: true,
    tilted: true,
    icon: "frame_cyan",
    option: "2.5D HD · Cast shadows, crisp detail & depth (HD 2D at Middle+ / Nether)",
    paint: (samples, { zoom, cols } = {}) => paintRelief(samples, zoom, true, cols),
  }),
]);

// Resolved top-down HD fallback (keeps the crisp HD ink grid without oblique tilt in Nether or wide zooms).
const HD_2D = Object.freeze({
  ...SURFACE_ENGINES[2],
  label: "2.5D HD (2D)",
  short: "HD 2D",
  badge: "HD 2D",
  projection: "2D HD",
  tilted: false,
});

// UI progression order: Fast (Rei 2D, 1) -> Standard (2.5D, 0) -> Quality (2.5D HD, 2).
export const ENGINE_ORDER = Object.freeze([1, 0, 2]);

export function surfaceEngineByIndex(idx) {
  const n = Number(idx);
  return Number.isInteger(n) && n >= 0 && n < SURFACE_ENGINES.length
    ? SURFACE_ENGINES[n]
    : SURFACE_ENGINES[0];
}

/** Cycles Fast (1: Rei 2D) -> Standard (0: 2.5D) -> Quality (2: 2.5D HD) -> Fast (1).
 * From default Standard (0), the first tap moves straight to 2.5D HD (2). */
export function nextSurfaceEngineIndex(idx) {
  const cur = surfaceEngineByIndex(idx).index;
  const pos = ENGINE_ORDER.indexOf(cur);
  return ENGINE_ORDER[(pos + 1) % ENGINE_ORDER.length];
}

/** Why the chosen 2.5D engine is temporarily drawing in 2D right now (null when running natively). */
export function surfaceFallbackReason(cfg, dimId = "") {
  const chosen = surfaceEngineByIndex(cfg?.mapProjection ?? 0);
  if (!chosen.tilted) return null;
  if (dimId === "minecraft:nether") return "nether";
  if (strideOf(cfg) > 2) return "zoom";
  return null;
}

export function resolveSurfaceEngine(cfg, dimId = "") {
  const chosen = surfaceEngineByIndex(cfg?.mapProjection ?? 0);
  const reason = surfaceFallbackReason(cfg, dimId);
  if (!reason) return chosen;
  return chosen.id === "hd" ? HD_2D : SURFACE_ENGINES[1];
}

// Single source of truth: sharp ink letters belong strictly to 2.5D HD (index 2), avoiding a confusing 4th mode.
export const SHARP_DEFAULT = Object.freeze({ relief: false, rei2d: false, hd: true });
export const sharpFor = (cfg) => surfaceEngineByIndex(cfg?.mapProjection ?? 0).sharp === true;

export function paintSurface(engineId, samples, ctx = {}) {
  const eng = SURFACE_ENGINES.find((e) => e.id === engineId) ?? SURFACE_ENGINES[1];
  return eng.paint(samples, ctx);
}
