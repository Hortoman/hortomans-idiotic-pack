// Draws a dungeon from its plan (dungeon.js) with the map's tiles. Pure: a picture is rows of tile cells, no game API and no block of the world is read.
// Light is floor, dark is rock, as in the cave view. A sign is 3 x 3 tiles and says by its shape what its colour says too.
import { SONAR } from "./map_atlas.js";
import { tileCell } from "./map_relief.js";
import { FLOOR, MARK, SIGNS, ME } from "./dungeon_tiles.js";
import { firstTurn } from "./dungeon.js";

const cellsOf = (t) => Object.fromEntries(Object.entries(t).map(([k, v]) => [k, tileCell(v)]));
const ROOM = cellsOf(FLOOR), MARKS = cellsOf(MARK), ROAD = tileCell(SONAR.open_level), SLOPE = tileCell(SONAR.open_step);
const EDGE = tileCell(SONAR.wall_edge), CORNER = tileCell(SONAR.wall_corner);
export const DARK = tileCell(SONAR.unknown);
const nine = (text) => [...text].map(tileCell);
const SIGN = Object.fromEntries(Object.entries(SIGNS).map(([k, v]) => [k, nine(v)])), FACE = ME.map(nine);
const ground = (p) => (p.kind === "room" ? ROOM[p.sign] ?? ROOM.room : ROAD);

export function stamp(rows, r, c, tiles, setCell) {
  for (let i = 0; i < 9; i++) { const rr = r - 1 + (i / 3 | 0), cc = c - 1 + i % 3; if (!rows[rr]?.[cc]) continue; if (setCell) setCell(rows, rr, cc, tiles[i]); else rows[rr][cc] = tiles[i]; }
}
export const signTiles = (name) => SIGN[name];
export const faceTiles = (arrow16) => FACE[Math.round(arrow16 / 2) % 8], BODY = FACE[8];   // BODY: from the side nobody faces anywhere

/** The signs of one storey, the most useful first: [{ sign, x, z, patch }]. Only on patches that `seen` allows. */
export function signsOf(d, storey, seen, turn, live) {
  const out = [], air = live?.air ?? {}, shut = new Set(live?.shut ?? []);
  d.patches.forEach((p, i) => { if (p.mouth && p.storey === storey && seen(i)) out.push({ sign: "out", patch: i, x: d.centres[i][0], z: d.centres[i][1] }); });
  // The slope the known way out takes. The way may cross beside the arrow's own patch, so the nearest arrow of that direction speaks for it.
  let home = null;
  if (turn && turn.to >= 0) { const [x, z] = d.centres[turn.patch], into = d.patches[turn.to].storey; let best = 9; for (const s of d.slopes) if (s.storey === d.patches[turn.patch].storey && s.into === into) { const far = Math.hypot(s.x - x, s.z - z); if (far < best) { best = far; home = s; } } }
  for (const s of d.slopes) if (s.storey === storey && seen(s.from)) out.push({ sign: (s.up ? "up" : "down") + (s === home ? "_out" : ""), patch: s.from, x: s.x, z: s.z, slope: s });
  for (const h of d.shafts ?? []) for (const end of [h.a, h.b]) if (d.patches[end].storey === storey && seen(end)) { const way = air[h.id] ?? 0; out.push({ sign: way > 0 ? "air_up" : way < 0 ? "air_down" : "air_dead", patch: end, x: h.x, z: h.z, shaft: h }); }
  d.patches.forEach((p, i) => { if (p.storey !== storey || !seen(i)) return; if (shut.has(i)) out.push({ sign: "shut", patch: i, x: d.centres[i][0], z: d.centres[i][1] }); else if (p.sign && SIGN[p.sign]) out.push({ sign: p.sign, patch: i, x: d.centres[i][0], z: d.centres[i][1] }); });
  return out;
}

/**
 * One storey from above, and the first steps of every slope that leaves it. view: { seen(patch), scale = 1, focus: the height that wins where two floors share a column, turn, live, marks: [[x, y, z, 1 hole | 2 block]], window: [x0, z0, x1, z1] in blocks,
 *   fits(r, c): may a sign stand on this tile? }
 * Gives { rows, x0, z0, scale, signs, steps }: rows[r][c] is a tile, x0 and z0 the block under the first one; steps are the patches of other storeys that show.
 */
export function paintStorey(d, storey, view) {
  const f = d.floors[storey], n = view.scale ?? 1, W = d.cols, H = d.rows, [bx, , bz] = d.box, focus = view.focus ?? (f.n ? f.sum / f.n : 0), seen = view.seen;
  const known = new Uint8Array(d.patches.length); for (let i = 0; i < known.length; i++) known[i] = seen(i) ? 1 : 0;
  let patch = f.patch, y = f.y;
  if (f.twice.length) {
    patch = patch.slice(); y = y.slice();
    for (let i = 0; i < f.twice.length; i += 3) {
      const at = f.twice[i], yy = f.twice[i + 1], p = f.twice[i + 2]; if (!known[p - 1]) continue;
      if (!known[patch[at] - 1] || Math.abs(yy - focus) < Math.abs(y[at] - focus)) { patch[at] = p; y[at] = yy; }
    }
  }
  const [wx0, wz0, wx1, wz1] = view.window ?? [bx, bz, bx + W - 1, bz + H - 1];
  const cols = Math.ceil((wx1 - wx0 + 1) / n) + 2, rows = Math.ceil((wz1 - wz0 + 1) / n) + 2, x0 = wx0 - n, z0 = wz0 - n;
  const cls = new Uint16Array(cols * rows), FOG = 65535, CUT = 65534, STEPS = 65533;
  const tileAt = (x, z) => ((z - z0) / n | 0) * cols + ((x - x0) / n | 0);
  for (let z = Math.max(0, wz0 - bz); z <= Math.min(H - 1, wz1 - bz); z++) for (let x = Math.max(0, wx0 - bx), at = z * W + x; x <= Math.min(W - 1, wx1 - bx); x++, at++) {
    const p = patch[at]; if (!p) continue;
    const t = tileAt(x + bx, z + bz), mine = known[p - 1];
    let beside = false, cliff = false;
    for (let k = 0; k < 4; k++) {
      const xx = x + (k === 0) - (k === 1), zz = z + (k === 2) - (k === 3); if (xx < 0 || zz < 0 || xx >= W || zz >= H) continue;
      const q = patch[zz * W + xx]; if (!q || !known[q - 1]) continue;
      const dy = Math.abs(y[zz * W + xx] - y[at]);
      if (mine) { if (dy > 2 && Math.abs(y[at] - focus) > Math.abs(y[zz * W + xx] - focus)) cliff = true; } else if (dy <= 1) beside = true;
    }
    if (mine && !cliff) { if (!cls[t] || cls[t] >= STEPS) cls[t] = p; }       // floor wins its tile
    else if (cliff) { if (!cls[t]) cls[t] = CUT; } else if (beside && (!cls[t] || cls[t] === CUT)) cls[t] = FOG;
  }
  const steps = new Set();
  const walked = (q, into) => known[q] && d.patches[q].storey === into && d.patches[q].kind === "road";
  for (const s of d.slopes) if (s.storey === storey && known[s.from] && walked(s.to, s.into)) { steps.add(s.to); for (const q of d.joins[s.to]) if (walked(q, s.into)) steps.add(q); }
  for (const p of steps) { const c = d.patches[p].cells; for (let i = 0; i < c.length; i += 3) if (c[i] >= wx0 && c[i] <= wx1 && c[i + 2] >= wz0 && c[i + 2] <= wz1) { const t = tileAt(c[i], c[i + 2]); if (!cls[t] || cls[t] >= CUT) cls[t] = STEPS; } }
  const tile = (r, c) => (r >= 0 && c >= 0 && r < rows && c < cols ? cls[r * cols + c] : 0);
  const open = (r, c) => { const v = tile(r, c); return v > 0 && v < STEPS; }, bare = (r, c) => { const v = tile(r, c); return v > 0 && v <= STEPS; };
  const out = [];
  for (let r = 0; r < rows; r++) {
    const row = new Array(cols); out.push(row);
    for (let c = 0; c < cols; c++) {
      const v = cls[r * cols + c];
      row[c] = v > 0 && v < STEPS ? ground(d.patches[v - 1]) : v === STEPS ? SLOPE : v === FOG ? MARKS.fog : bare(r - 1, c) || bare(r + 1, c) || bare(r, c - 1) || bare(r, c + 1) ? EDGE :
        bare(r - 1, c - 1) || bare(r - 1, c + 1) || bare(r + 1, c - 1) || bare(r + 1, c + 1) ? CORNER : DARK;
    }
  }
  for (const [x, yy, z, what] of view.marks ?? []) {
    const r = Math.floor((z - z0) / n), c = Math.floor((x - x0) / n); if (!out[r]?.[c]) continue;
    const near = [[r, c], [r - 1, c], [r + 1, c], [r, c - 1], [r, c + 1]].some(([a, b]) => { if (!open(a, b)) return false; const p = d.patches[cls[a * cols + b] - 1]; return Math.abs(p.cells[1] - yy) < 8; });
    if (near) out[r][c] = what === 1 ? MARKS.hole : MARKS.block;
  }
  const signs = [];
  for (const s of signsOf(d, storey, seen, view.turn, view.live)) {
    const r = Math.floor((s.z - z0) / n), c = Math.floor((s.x - x0) / n); if (r < 0 || c < 0 || r >= rows || c >= cols) continue;
    // Two signs never lie on each other: the lesser one steps aside, and a room's stays away if there is no place.
    const spot = ASIDE.map(([a, b]) => [r + a, c + b]).find(([a, b]) => signs.every((o) => Math.abs(o.r - a) > 2 || Math.abs(o.c - b) > 2) && (open(a, b) || s.shaft) && (!view.fits || view.fits(a, b)));
    if (!spot) continue;
    signs.push({ ...s, r: spot[0], c: spot[1] }); stamp(out, spot[0], spot[1], SIGN[s.sign]);
  }
  return { rows: out, x0, z0, scale: n, signs, steps };
}
const ASIDE = [[0, 0]]; for (let k = 1; k <= 4; k++) for (let a = -k; a <= k; a++) for (let b = -k; b <= k; b++) if (Math.max(Math.abs(a), Math.abs(b)) === k) ASIDE.push([a, b]);

/** Which storeys somebody has set foot in. */
export function storeysSeen(d, seen) { const s = new Set(); d.patches.forEach((p, i) => { if (seen(i)) s.add(p.storey); }); return [...s].sort((a, b) => a - b); }

// Figures of light tiles, three wide and five high: a letter of the game's own font cannot stand in the grid.
const DIGITS = ["111101101101111", "010110010010111", "111001111100111", "111001111001111", "101101111001001", "111100111001111", "111100111101111", "111001010010010", "111101111101111", "111101111001111"];
function number(rows, r, c, value, tile) { for (const ch of String(value)) { for (let i = 0; i < 15; i++) if (DIGITS[ch][i] === "1" && rows[r + (i / 3 | 0)]?.[c + i % 3]) rows[r + (i / 3 | 0)][c + i % 3] = tile; c += 4; } }

/**
 * The whole known place on one sheet of cols x rows tiles: every storey somebody has been to, side by side in reading order from the top, all at one scale and with the same block under the same corner,
 * so that a slope is found in the same spot of the next one. here: the storey the player is on, or -1. view.turns: where the way out leaves each storey.
 * Gives { rows, at(storey, x, z) }: at says which tile [r, c] a block of the world falls on, or null.
 */
export function paintSheet(d, view, cols, rows, here) {
  const seen = view.seen, list = storeysSeen(d, seen), sheet = Array.from({ length: rows }, () => new Array(cols).fill(DARK)), corner = new Map();
  const [x0, z0, x1, z1] = knownBox(d, seen); let best = null;
  for (let n = 1; n <= 8 && !best; n++) for (let across = 1; across <= list.length; across++) {
    const down = Math.ceil(list.length / across), w = Math.max(9, Math.ceil((x1 - x0 + 1) / n) + 2), h = Math.max(9, Math.ceil((z1 - z0 + 1) / n) + 2);
    if (across * (w + 1) - 1 > cols || down * (h + 1) - 1 > rows) continue;
    const spare = Math.abs((cols - across * w) / across - (rows - down * h) / down); if (!best || spare < best.spare) best = { n, across, down, spare };
  }
  if (!best) return { rows: sheet, at: () => null };
  const { n, across, down } = best, pw = Math.floor((cols + 1) / across), ph = Math.floor((rows + 1) / down);
  list.forEach((storey, i) => {
    const pic = paintStorey(d, storey, { ...view, turn: view.turns?.get(storey), scale: n, window: [x0, z0, x1, z1], focus: here === storey ? view.focus : undefined });
    const pr = Math.floor(i / across) * ph, pc = i % across * pw, r0 = pr + Math.max(0, (ph - 1 - pic.rows.length) >> 1), c0 = pc + Math.max(0, (pw - 1 - pic.rows[0].length) >> 1);
    corner.set(storey, [r0, c0, pic.x0, pic.z0]);
    pic.rows.forEach((row, r) => row.forEach((t, c) => { if (t !== DARK && sheet[r0 + r] && c0 + c < cols) sheet[r0 + r][c0 + c] = t; }));
    if (i % across) for (let r = pr; r < Math.min(rows, pr + ph - 1); r++) sheet[r][pc - 1] = CORNER;
    if (pr) for (let c = pc; c < Math.min(cols, pc + pw - 1); c++) sheet[pr - 1][c] = CORNER;
    // The number takes the first corner where nothing is drawn.
    const wide = String(storey + 1).length * 4 - 1, bottom = Math.min(rows, pr + ph - 1) - 6, right = Math.min(cols, pc + pw - 1) - 1 - wide;
    const spots = [[pr + 1, pc + 1], [pr + 1, right], [bottom, pc + 1], [bottom, right]], clear = ([r, c]) => sheet.slice(r - 1, r + 6).every((row) => row.slice(c - 1, c + wide + 1).every((t) => t === DARK || t === CORNER));
    const [nr, nc] = spots.find(clear) ?? spots[0];
    number(sheet, nr, nc, storey + 1, here === storey ? MARKS.here : MARKS.been);
  });
  return { rows: sheet, at: (storey, x, z) => { const o = corner.get(storey); return o ? [o[0] + Math.floor((z - o[3]) / n), o[1] + Math.floor((x - o[2]) / n)] : null; } };
}
function knownBox(d, seen) {
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  d.patches.forEach((p, i) => { if (seen(i)) for (let k = 0; k < p.cells.length; k += 3) { x0 = Math.min(x0, p.cells[k]); x1 = Math.max(x1, p.cells[k]); z0 = Math.min(z0, p.cells[k + 2]); z1 = Math.max(z1, p.cells[k + 2]); } });
  return [x0, z0, x1, z1];
}

/**
 * From the side: everything known, as if the rock were glass, on cols x rows tiles. (ux, uz) is the way that runs from left to right; me: [x, y, z].
 * Whole if it fits at one or two blocks to a tile, otherwise the part around the player.
 */
export function paintCut(d, seen, ux, uz, cols, rows, me) {
  let u0 = Infinity, u1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  const high = (p) => (p.kind === "room" ? p.high : 3), across = (x, z) => x * ux + z * uz;
  d.patches.forEach((p, i) => { if (seen(i)) for (let k = 0; k < p.cells.length; k += 3) { const u = across(p.cells[k], p.cells[k + 2]), y = p.cells[k + 1]; u0 = Math.min(u0, u); u1 = Math.max(u1, u); y0 = Math.min(y0, y); y1 = Math.max(y1, y + high(p)); } });
  const n = u1 - u0 + 3 <= cols && y1 - y0 + 3 <= rows ? 1 : 2, w = (cols - 1) / 2 | 0, h = (rows - 1) / 2 | 0;
  const centre = (lo, hi, at, tiles) => (Math.ceil((hi - lo + 3) / n) <= tiles ? (lo + hi) / 2 : at);
  const left = Math.floor(centre(u0, u1, across(me[0], me[2]), cols) / n) - w, top = Math.floor(centre(y0, y1, me[1], rows) / n) + h;
  const col = (x, z) => Math.floor(across(x, z) / n) - left, row = (y) => top - Math.floor(y / n);
  const cell = new Int16Array(cols * rows).fill(-1);
  d.patches.forEach((p, i) => { if (seen(i)) for (let k = 0; k < p.cells.length; k += 3) { const c = col(p.cells[k], p.cells[k + 2]); if (c >= 0 && c < cols) for (let q = high(p) - 1; q >= 0; q--) { const r = row(p.cells[k + 1] + q); if (r >= 0 && r < rows) { const at = r * cols + c; if (cell[at] < 0 || p.kind === "room") cell[at] = i; } } } });
  const open = (r, c) => r >= 0 && c >= 0 && r < rows && c < cols && cell[r * cols + c] >= 0, out = [];
  for (let r = 0; r < rows; r++) { const line = new Array(cols); out.push(line); for (let c = 0; c < cols; c++) line[c] = open(r, c) ? ground(d.patches[cell[r * cols + c]]) : open(r - 1, c) || open(r + 1, c) || open(r, c - 1) || open(r, c + 1) ? EDGE : DARK; }
  const mine = [row(me[1] + 1), col(me[0], me[2])], put = [mine];
  const sign = (r, c, name) => { if (put.every(([a, b]) => Math.abs(a - r) > 2 || Math.abs(b - c) > 2)) { put.push([r, c]); stamp(out, r, c, SIGN[name]); } };
  d.patches.forEach((p, i) => { if (!seen(i)) return; const [x, z] = d.centres[i], y = p.cells[1]; if (p.mouth) sign(row(y + 1), col(x, z), "out"); else if (p.sign && SIGN[p.sign]) sign(row(y + (p.high >> 1)), col(x, z), p.sign); });
  return { rows: out, me: mine };
}
export { firstTurn, MARKS };
