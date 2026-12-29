// North is up. Project the height field toward the north, paint far to near,
// joining each exposed south edge to the next top. The anchor plane is the
// local 5x5 center median, not player Y or a single overhead rib.
import { tileFor, WATER_TILES, SONAR, FACES, DIORAMA } from "./map_atlas.js";

// Renderers replace whole cells when overlaying icons. Share immutable tile
// pairs across frames instead of allocating two pairs per terrain pixel.
const tiles = new Map();
export function tileCell(glyph) {
  let cell = tiles.get(glyph);
  if (!cell) {
    cell = Object.freeze([null, glyph]);
    tiles.set(glyph, cell);
  }
  return cell;
}

export function liftAt(lifts, r, c, cols) {
  if (!lifts || !lifts.length || r < 0 || c < 0 || c >= cols) return undefined;
  if (Array.isArray(lifts)) return lifts[r]?.[c];
  const idx = r * cols + c;
  return idx < lifts.length ? lifts[idx] : undefined;
}

const clampLim = (n, limit) => (n < -limit ? -limit : n > limit ? limit : n);
const clampDepth = (d) => (d < 0 ? 0 : d > 7 ? 7 : d);

// Reused scratch buffers (never returned outside paintRelief).
const ysScratch = new Int16Array(25);
let aoBuf = new Uint8Array(0);

function facade(mat) {
  if (mat.startsWith("roof")) return "timber";
  if (mat.startsWith("leaves")) return "canopy";
  if (mat === "white_terracotta" || mat === "sand" || mat === "snow" || mat === "ice") return "pale";
  if (mat.includes("terracotta") || mat === "red_sand") return "brick";
  if (mat === "grass" || mat === "moss" || mat === "podzol" || mat === "dirt" ||
      mat === "path" || mat === "farmland" || mat === "mud" || mat === "mycelium") return "earth";
  return "rock";
}

export function paintRelief(samples, zoom, raised) {
  const rows = samples.length, cols = samples[0].length;
  const total = rows * cols;
  const hr = rows >> 1, hc = cols >> 1;
  let yn = 0;
  const r0 = Math.max(0, hr - 2), r1 = Math.min(rows - 1, hr + 2);
  const c0 = Math.max(0, hc - 2), c1 = Math.min(cols - 1, hc + 2);
  for (let r = r0; r <= r1; r++) {
    const sr = samples[r];
    for (let c = c0; c <= c1; c++) {
      const y = sr[c]?.y;
      if (y != null) ysScratch[yn++] = y;
    }
  }
  for (let i = 1; i < yn; i++) {
    const v = ysScratch[i];
    let j = i - 1;
    while (j >= 0 && ysScratch[j] > v) { ysScratch[j + 1] = ysScratch[j]; j--; }
    ysScratch[j + 1] = v;
  }
  const origin = yn ? ysScratch[yn >> 1] : null;
  const limit = zoom === 1 ? 4 : 2;
  const step = zoom === 1 ? 2 : 3;
  // Fresh flat Int8Array per paint because job.base caches the returned lifts.
  const lifts = new Int8Array(total);
  if (raised && origin != null) {
    for (let r = 0; r < rows; r++) {
      const sr = samples[r];
      const base = r * cols;
      const edgeR = r < rows - 1 - r ? r : rows - 1 - r;
      const dr = Math.abs(r - hr);
      const nr = r > 0 ? samples[r - 1] : null;
      const dr2 = r + 1 < rows ? samples[r + 1] : null;
      for (let c = 0; c < cols; c++) {
        const s = sr[c];
        if (!s) continue;
        // Taper at the frame and player so neither the border nor the player can be occluded.
        const dc = Math.abs(c - hc);
        const halo = (dr > dc ? dr : dc) - 1;
        let cap = limit;
        if (edgeR < cap) cap = edgeR;
        if (halo < cap) cap = halo < 0 ? 0 : halo;
        // A 1-cell-thick ridge (e.g. an overhead dome arch or narrow wall) drops sharply on both N and S sides:
        // cap its lift to 1 so it stays crisp without extruding a 4-row blind curtain across the floor below.
        if (cap > 1 && nr && dr2) {
          const north = nr[c], south = dr2[c];
          if (north && south && s.y - north.y >= 3 && s.y - south.y >= 3) cap = 1;
        }
        lifts[base + c] = clampLim(Math.round((s.y - origin) / step), cap);
      }
    }
  }
  if (aoBuf.length < total) aoBuf = new Uint8Array(total);
  else aoBuf.fill(0, 0, total);
  const unk = tileCell(SONAR.unknown);
  const grid = new Array(rows);
  for (let r = 0; r < rows; r++) grid[r] = new Array(cols).fill(unk);
  const wfCell = tileCell(DIORAMA.waterfall);
  const lfCell = tileCell(DIORAMA.lavafall);
  const trCell = tileCell(DIORAMA.trunk);
  for (let r = 0; r < rows; r++) {
    const sr = samples[r];
    const base = r * cols;
    const nr = samples[r > 0 ? r - 1 : 0];
    const dr = r + 1 < rows ? samples[r + 1] : null;
    for (let c = 0; c < cols; c++) {
      const s = sr[c];
      if (!s) continue;
      const north = nr[c] ?? s;
      const west = sr[c > 0 ? c - 1 : 0] ?? s;
      const south = dr ? (dr[c] ?? s) : s;
      const east = sr[c + 1 < cols ? c + 1 : cols - 1] ?? s;
      const row = r - lifts[base + c];
      const cellAo = aoBuf[base + c];
      let top;
      if (s.water) {
        let idx = clampDepth((s.depth || 1) - 1);
        if ((!north.water && north.y - s.y >= 2) || (!west.water && west.y - s.y >= 2)) {
          idx = clampDepth(idx + 1);
        }
        if (cellAo >= 2) idx = clampDepth(idx + (cellAo >= 3 ? 2 : 1));
        top = WATER_TILES[idx];
      } else {
        const dn = s.y - north.y, dw = s.y - west.y;
        let shade = dn <= -2 || dw <= -2 || dn + dw <= -2 ? 3 :
          dn >= 2 || dw >= 2 || dn + dw >= 2 ? 0 : dn + dw < 0 ? 2 : 1;
        // Sunlit plateau/roof crest rim above a drop.
        if (shade === 1 && (s.y - south.y >= 2 || s.y - east.y >= 2)) shade = 0;
        // Atmospheric elevation depth cue relative to anchor median.
        if (origin != null && shade === 1) {
          const rel = s.y - origin;
          if (rel >= 9) shade = 0;
          else if (rel <= -7) shade = 2;
        }
        // Contact AO cast onto this floor by a wall/cliff/tree directly north.
        if (cellAo > shade) shade = cellAo;
        // Cast along the light vector, not along entire rows/columns.
        for (let k = 1; k <= 3 && k <= c && k <= r; k++) {
          const caster = samples[r - k][c - k];
          if (caster && caster.y - s.y >= k * zoom * 2) {
            const cs = k === 1 ? 3 : 2;
            if (cs > shade) shade = cs;
            break;
          }
        }
        top = tileFor(s.mat, shade);
      }
      grid[row][c] = tileCell(top);
      if (r + 1 >= rows) continue;
      const end = r + 1 - lifts[base + cols + c];
      if (end <= row + 1) continue;
      const southS = dr[c];
      const drop = southS ? s.y - southS.y : 4;
      const isDrop = drop >= 2;
      const heightRows = end - (row + 1);
      // Contact AO at the south foot of extruded walls/cliffs/trees.
      if (isDrop && southS) {
        const footAo = heightRows >= 2 || drop >= 5 ? 3 : 2;
        if (footAo > aoBuf[base + cols + c]) aoBuf[base + cols + c] = footAo;
        if (heightRows >= 2 && r + 2 < rows && 2 > aoBuf[base + cols * 2 + c]) aoBuf[base + cols * 2 + c] = 2;
      }
      if (!isDrop) {
        const tc = tileCell(top);
        for (let y = row + 1; y < end; y++) grid[y][c] = tc;
      } else if (s.water) {
        for (let y = row + 1; y < end; y++) grid[y][c] = wfCell;
      } else if (s.mat === "lava") {
        for (let y = row + 1; y < end; y++) grid[y][c] = lfCell;
      } else {
        const isLeaves = s.mat.startsWith("leaves");
        // Wood decks use plain courses; reserve window details for roofs.
        const face = s.mat.startsWith("wood") ? [tileFor(s.mat, 2), tileFor(s.mat, 3)] : FACES[facade(s.mat)];
        for (let y = row + 1; y < end; y++) {
          grid[y][c] = (isLeaves && y === end - 1 && drop >= 3) ? trCell : tileCell(face[y === end - 1 ? 1 : 0]);
        }
      }
    }
  }
  return { grid, lifts };
}
