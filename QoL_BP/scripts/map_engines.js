// Swappable surface map engine registry (zero world.* access at import time).
// Keeps surface sampling, shapes, bezels and radar overlays independent of the renderer.
import { tileFor, WATER_TILES, SONAR } from "./map_atlas.js";
import { paintRelief, tileCell } from "./map_relief.js";

const NO_LIFTS = Object.freeze([]);
const clampDepth = (d) => Math.max(0, Math.min(7, d));

// Perfected Rei-style 2D Satellite renderer:
// - 1:1 top-down fidelity (zero lift/occlusion from overhead arches or tall walls)
// - 1-block terrace NW hillshade with sunlit drop-off rims on roofs & ledges
// - Direct-south overhang/wall contact shadows, 8-block topographic contours & canopy clump relief
// - Tight 2-tile NW->SE cast shadow and bank/bridge shadow darkening on water
export function paintRei2D(samples, zoom = 1) {
  const rows = samples.length;
  const cols = samples[0]?.length ?? 0;
  const unk = tileCell(SONAR.unknown);
  const grid = new Array(rows);
  const z = Math.max(1, zoom || 1);
  const s1Min = Math.max(3, z * 2);
  const s2Min = Math.max(5, z * 4);
  for (let r = 0; r < rows; r++) {
    const row = new Array(cols);
    const sRow = samples[r];
    const nRow = samples[r > 0 ? r - 1 : 0];
    const dRow = samples[r + 1 < rows ? r + 1 : rows - 1];
    const c1Row = r >= 1 ? samples[r - 1] : null;
    const c2Row = r >= 2 ? samples[r - 2] : null;
    for (let c = 0; c < cols; c++) {
      const s = sRow[c];
      if (!s) { row[c] = unk; continue; }
      const north = nRow[c] ?? s;
      const west = sRow[c > 0 ? c - 1 : 0] ?? s;
      const south = dRow[c] ?? s;
      const east = sRow[c + 1 < cols ? c + 1 : cols - 1] ?? s;
      if (s.water) {
        let idx = clampDepth((s.depth || 1) - 1);
        const bankN = !north.water ? north.y - s.y : 0;
        const bankW = !west.water ? west.y - s.y : 0;
        if (bankN >= 4 || bankW >= 4) idx = clampDepth(idx + 2);
        else if (bankN >= 2 || bankW >= 2) idx = clampDepth(idx + 1);
        const c1 = c1Row && c >= 1 ? c1Row[c - 1] : null;
        if (c1 && !c1.water && c1.y - s.y >= s1Min) idx = clampDepth(idx + 2);
        row[c] = tileCell(WATER_TILES[idx]);
        continue;
      }
      const dn = s.y - north.y;
      const dw = s.y - west.y;
      const ds = s.y - south.y;
      const de = s.y - east.y;
      const slope = dn + dw;
      let shade = dn <= -2 || dw <= -2 || slope <= -2 ? 3 :
        dn >= 2 || dw >= 2 || slope >= 1 ? 0 :
          slope <= -1 ? 2 : 1;
      // Direct-south contact shadow from overhangs, roofs, bridges, and cliffs.
      if (dn <= -5) shade = 3;
      else if (dn <= -3 && shade < 2) shade = 2;
      // Sunlit crest rim above sharp SE drop-off.
      if (shade === 1 && (ds >= 2 || de >= 2)) shade = 0;
      // 8-block topographic elevation contour on smooth slopes.
      if (shade === 1 && s.mat !== "path" && !s.mat.startsWith("roof") && !s.mat.startsWith("wood")) {
        const b0 = s.y >> 3;
        if (b0 > (north.y >> 3) || b0 > (west.y >> 3)) shade = 0;
        else if (b0 < (north.y >> 3) || b0 < (west.y >> 3)) shade = 2;
      }
      // Subtle forest canopy clump relief.
      if (shade === 1 && s.mat.startsWith("leaves")) {
        if (!south.mat.startsWith("leaves") || !east.mat.startsWith("leaves")) shade = 2;
        else if (!north.mat.startsWith("leaves") || !west.mat.startsWith("leaves")) shade = 0;
      }
      const c1 = c1Row && c >= 1 ? c1Row[c - 1] : null;
      if (c1 && c1.y - s.y >= s1Min) {
        shade = 3;
      } else {
        const c2 = c2Row && c >= 2 ? c2Row[c - 2] : null;
        if (c2 && c2.y - s.y >= s2Min && shade < 2) shade = 2;
      }
      row[c] = tileCell(tileFor(s.mat, shade));
    }
    grid[r] = row;
  }
  return { grid, lifts: NO_LIFTS };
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
    option: "2.5D Diorama · AO & cascades at 1x–2x, Rei 2D at 3x–4x",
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
    option: "Rei 2D Satellite · pure top-down + contours",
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
