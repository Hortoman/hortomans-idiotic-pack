// North is up. Project the height field toward the north, paint far to near,
// joining each exposed south edge to the next top. The anchor plane is the
// local 5x5 center median, not player Y or a single overhead rib.
import { tileFor, WATER_TILES, SONAR, FACES, DIORAMA, RADAR } from "./map_atlas.js";
import { MARKS } from "./map_ink_data.js";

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

// A finished picture is kept as `grid.base` and only the rows an icon lands on are copied.
export function overlay(base, text) {
  const grid = base.slice();
  grid.base = base;
  grid.text = text;
  return grid;
}

// The sharp picture holds numbers of letters, and its marks are letters of its own size (map_ink_data.js).
const MARK_OF = new Map(Object.entries(RADAR).filter(([k]) => MARKS[k]).map(([k, ch]) => [ch, MARKS[k].charCodeAt(0)]));
MARK_OF.set(tileFor("snow", 0), MARKS.arm.charCodeAt(0));
export function setCell(grid, r, c, cell) {
  const base = grid.base;
  if (base && grid[r] === base[r]) grid[r] = base[r].slice();
  grid[r][c] = grid[r] instanceof Uint16Array ? MARK_OF.get(cell[1]) ?? cell[1].charCodeAt(0) : cell;
}
/** Is this mark drawn here? */
export const isMark = (grid, r, c, glyph) => { const v = grid[r][c]; return typeof v === "number" ? v === MARK_OF.get(glyph) : v[1] === glyph; };

const clampDepth = (d) => (d < 0 ? 0 : d > 7 ? 7 : d);

function facade(mat) {
  if (mat.startsWith("roof")) return "timber";
  if (mat.startsWith("leaves")) return "canopy";
  if (mat === "white_terracotta" || mat === "sand" || mat === "snow" || mat === "ice") return "pale";
  if (mat.includes("terracotta") || mat === "red_sand") return "brick";
  if (mat === "grass" || mat === "moss" || mat === "podzol" || mat === "dirt" ||
      mat === "path" || mat === "farmland" || mat === "mud" || mat === "mycelium") return "earth";
  return "rock";
}

// Everything a painter asks about a material, worked out once.
const looks = new Map();
export function lookOf(mat) {
  let look = looks.get(mat);
  if (!look) {
    const wood = mat.startsWith("wood");
    // Wood decks use plain courses; reserve window details for roofs.
    const face = wood ? [tileFor(mat, 2), tileFor(mat, 3)] : FACES[facade(mat)];
    look = Object.freeze({
      top: Object.freeze([0, 1, 2, 3].map((s) => tileCell(tileFor(mat, s)))),
      wall: tileCell(face[0]), foot: tileCell(face[1]),
      leaves: mat.startsWith("leaves"), lava: mat === "lava",
      contour: mat !== "path" && !wood && !mat.startsWith("roof"),
      keep: mat === "path" || wood,
    });
    looks.set(mat, look);
  }
  return look;
}
export const WATER_CELLS = WATER_TILES.map(tileCell);

// Painters read a flat, row-major list; nested rows are accepted too.
export function flatten(samples, cols) {
  return cols ? samples : samples.flat();
}

// Reused scratch buffers (never returned).
const ysScratch = new Int16Array(25);
let aoBuf = new Uint8Array(0), heights = new Int16Array(0);
export const GAP = -32768;

export function heightsOf(flat, total) {
  if (heights.length < total) heights = new Int16Array(total);
  for (let i = 0; i < total; i++) {
    const s = flat[i];
    heights[i] = s ? s.y : GAP;
  }
  return heights;
}

// How far a cell may rise: nothing at the frame or beside the player, so neither can be occluded.
const caps = new Map();
function capTable(cols, rows, limit) {
  const key = (cols * 1000 + rows) * 8 + limit;
  let table = caps.get(key);
  if (!table) {
    const hr = rows >> 1, hc = cols >> 1;
    table = new Int8Array(cols * rows);
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const halo = Math.max(Math.abs(r - hr), Math.abs(c - hc)) - 1;
      table[r * cols + c] = Math.max(0, Math.min(limit, r, rows - 1 - r, halo));
    }
    caps.set(key, table);
  }
  return table;
}

function anchorOf(H, cols, rows) {
  let yn = 0;
  const hr = rows >> 1, hc = cols >> 1;
  const r0 = Math.max(0, hr - 2), r1 = Math.min(rows - 1, hr + 2);
  const c0 = Math.max(0, hc - 2), c1 = Math.min(cols - 1, hc + 2);
  for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
    const v = H[r * cols + c];
    if (v === GAP) continue;
    let j = yn++ - 1;
    while (j >= 0 && ysScratch[j] > v) { ysScratch[j + 1] = ysScratch[j]; j--; }
    ysScratch[j + 1] = v;
  }
  return yn ? ysScratch[yn >> 1] : GAP;
}

export function paintRelief(samples, zoom, raised, width) {
  const cols = width ?? samples[0].length, flat = flatten(samples, width);
  const total = flat.length, rows = total / cols;
  const H = heightsOf(flat, total);
  const origin = anchorOf(H, cols, rows);
  const step = zoom === 1 ? 2 : 3;
  const datum = origin === GAP ? null : origin;
  // Fresh flat Int8Array per paint because the cached picture keeps it.
  const lifts = new Int8Array(total);
  if (raised && origin !== GAP) {
    const cap = capTable(cols, rows, zoom === 1 ? 4 : 2);
    for (let i = 0; i < total; i++) {
      const y = H[i];
      let max = cap[i];
      if (!max || y === GAP) continue;
      const lift = Math.round((y - origin) / step);
      if (!lift) continue;
      // A 1-cell-thick ridge (e.g. an overhead dome arch or narrow wall) drops sharply on both N and S sides:
      // cap its lift to 1 so it stays crisp without extruding a 4-row blind curtain across the floor below.
      if (max > 1 && (lift > 1 || lift < -1)) {
        const n = H[i - cols], s = H[i + cols];
        if (n !== GAP && s !== GAP && y - n >= 3 && y - s >= 3) max = 1;
      }
      if (lift < 0) {
        // The top of a round or hexagonal window is a frame too: ground sinks by at most the rows sampled north of it,
        // or the cells it leaves would stay unpainted.
        let room = 0;
        for (let j = i - cols; room < max && j >= 0 && H[j] !== GAP; j -= cols) room++;
        max = room;
      }
      lifts[i] = lift > max ? max : lift < -max ? -max : lift;
    }
  }
  if (aoBuf.length < total) aoBuf = new Uint8Array(total);
  else aoBuf.fill(0, 0, total);
  const ao = aoBuf;
  const unk = tileCell(SONAR.unknown);
  const grid = new Array(rows);
  for (let r = 0; r < rows; r++) grid[r] = new Array(cols).fill(unk);
  const wfCell = tileCell(DIORAMA.waterfall);
  const lfCell = tileCell(DIORAMA.lavafall);
  const trCell = tileCell(DIORAMA.trunk);
  const reach = zoom * 2;
  // Neighbours are one block apart only at 1x; farther apart, lighting every one-block rise would be noise.
  const rise = zoom === 1 ? 1 : 2;
  for (let r = 0, i = 0; r < rows; r++) {
    const last = r + 1 >= rows;
    for (let c = 0; c < cols; c++, i++) {
      const y = H[i];
      if (y === GAP) continue;
      const s = flat[i];
      const look = s.look ?? lookOf(s.mat);
      let ny = r ? H[i - cols] : y, wy = c ? H[i - 1] : y;
      if (ny === GAP) ny = y;
      if (wy === GAP) wy = y;
      const cellAo = ao[i];
      let top;
      if (s.water) {
        let idx = clampDepth((s.depth || 1) - 1);
        if (ny - y >= 2 && !flat[i - cols].water || wy - y >= 2 && !flat[i - 1].water) idx = clampDepth(idx + 1);
        if (cellAo >= 2) idx = clampDepth(idx + (cellAo >= 3 ? 2 : 1));
        top = WATER_CELLS[idx];
      } else {
        const dn = y - ny, dw = y - wy;
        let shade = dn <= -2 || dw <= -2 || dn + dw <= -2 ? 3 :
          dn >= 2 || dw >= 2 || dn + dw >= rise ? 0 : dn + dw < 0 ? 2 : 1;
        if (shade === 1) {
          // Sunlit plateau/roof crest rim above a drop, then an atmospheric cue relative to the anchor median.
          const sy = last ? y : H[i + cols], ey = c + 1 < cols ? H[i + 1] : y;
          if (sy !== GAP && y - sy >= 2 || ey !== GAP && y - ey >= 2) shade = 0;
          else if (datum !== null && y - datum >= 9) shade = 0;
          else if (datum !== null && y - datum <= -7) shade = 2;
          else if (look.contour) {
            const band = y >> 3, bn = ny >> 3, bw = wy >> 3;
            if (band > bn || band > bw) shade = 0;
            else if (band < bn || band < bw) shade = 2;
          }
        }
        // Contact AO cast onto this floor by a wall/cliff/tree directly north.
        if (cellAo > shade) shade = cellAo;
        // Cast along the light vector, not along entire rows/columns.
        if (shade < 3) for (let k = 1, j = i - cols - 1; k <= 3 && k <= c && k <= r; k++, j -= cols + 1) {
          if (H[j] - y >= k * reach) {
            const cs = k === 1 ? 3 : 2;
            if (cs > shade) shade = cs;
            break;
          }
        }
        top = look.top[shade];
      }
      const row = r - lifts[i];
      grid[row][c] = top;
      if (last) continue;
      const end = r + 1 - lifts[i + cols];
      if (end <= row + 1) continue;
      // A cell that was never sampled (outside a round window, or still loading) is no cliff: carry the ground on.
      const sy = H[i + cols];
      const drop = sy === GAP ? 0 : y - sy;
      if (drop < 2) {
        for (let k = row + 1; k < end; k++) grid[k][c] = top;
        continue;
      }
      // Contact AO at the south foot of extruded walls/cliffs/trees.
      const tall = end - row > 2;
      const footAo = tall || drop >= 5 ? 3 : 2;
      if (footAo > ao[i + cols]) ao[i + cols] = footAo;
      if (tall && r + 2 < rows && 2 > ao[i + cols * 2]) ao[i + cols * 2] = 2;
      const wall = s.water ? wfCell : look.lava ? lfCell : look.wall;
      const foot = s.water ? wfCell : look.lava ? lfCell : look.leaves && drop >= 3 ? trCell : look.foot;
      for (let k = row + 1; k < end - 1; k++) grid[k][c] = wall;
      grid[end - 1][c] = foot;
    }
  }
  return { grid, lifts };
}
