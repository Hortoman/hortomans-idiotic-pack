// The 2.5D HD map's painter. It knows no block: a point has a height, one of 64 inks, and a hint of what it is made of (planks, bricks, furrows, rails, leaves).
// Light, directional cast shadows, contact shade, ridgelines and edges come from real sampled heights only, so unknown cells never invent terrain or shadows.
// Two stages, each in plain numbers: the land (light, slopes), then the picture (2.5D lift + facades, directional NW->SE cast shadows, contact AO, shores, letters).
// Only what changed is worked out again: a step of the player moves the finished picture and paints its new rim. map_ink_test holds that against a picture painted whole.
import { INKS, EDGES, PLAIN, PLAIN_STEP, FRONT, WATER, WATER_SHADOWS, HINTS, FRONTS, LEAF_EDGES, MARKS } from "./map_ink_data.js";

export const GAP = -32768;
const M = 3;                                            // points of margin round the picture: how far a rule looks (and cast-shadow reach)
// What one point is, in one number: ink 0-5, hint 6-8, water 9, depth 10-12, nothing seen 13.
// Then the land's answer: light 14-16, slope to the north 17, to the west 18; part of a front 19-21, gentle land 22.
export const HINT = { none: 0, p: 1, b: 2, r: 3, x: 4, l: 5, w: 6 };
const LEAF = 5 << 6, HINT_MASK = 7 << 6, WET = 1 << 9, VOID = 1 << 13, LIGHT = 14, HILL_N = 1 << 17, HILL_W = 1 << 18, PART = 19, GENTLE = 1 << 22;
export const codeOf = (ink, hint = 0, depth = 0) => ink | hint << 6 | (depth ? WET | Math.min(4, depth - 1 >> 1) << 10 : 0);

// By zoom: from how many blocks on a step is an edge, a tall edge, a soft step on gentle land, and half of what counts as high or low land.
const STEEP = [0, 2, 3, 5, 6], LONG = [0, 4, 6, 10, 12], SOFT = [0, 1, 1, 2, 3], BAND = [0, 6, 7, 9, 10];
const EDGE_NO = new Uint8Array(64);                    // north | west << 3 -> place in EDGES
EDGES.forEach(([n, w], i) => { EDGE_NO[n | w << 3] = i; });
const LEAF_NO = new Int8Array(EDGES.length).fill(-1);
LEAF_EDGES.forEach((e, i) => { LEAF_NO[e] = i; });
const BY_HINT = [null, HINTS.p, HINTS.b, HINTS.r, HINTS.x, HINTS.l], FRONT_BY = [null, FRONTS.p, FRONTS.b, null, null, FRONTS.l, FRONTS.w];
const UNKNOWN = MARKS.unknown.charCodeAt(0);
const GRAIN = new Uint8Array(4096);                    // deterministic world-anchored micro-variation (zero shimmer on walk/pan)
for (let i = 0; i < 4096; i++) { let h = Math.imul(i & 63, 374761393) ^ Math.imul(i >> 6, 668265263); h = Math.imul(h ^ h >>> 13, 1274126177); GRAIN[i] = ((h ^ h >>> 16) >>> 0) % 100 < 22 ? 1 : 0; }

/** A step d that goes on the same way before it (b) or after it (a), both over two points: a slope, not an edge. */
function slopes(d, b, a) {
  if (d < 0) { d = -d; b = -b; a = -a; }
  const g = b > a ? b : a;
  return g >= 1 && d < 2 + 0.75 * g;
}

/** One picture that is kept and moved. paint() gives { grid, text, lifts }: rows of letter numbers, 0 outside the window. */
export class Brush {
  constructor(cols, rows, margins) {
    const w = this.w = cols + 2 * M, n = w * (rows + 2 * M);
    this.cols = cols; this.rows = rows; this.margins = margins;
    this.H = new Int16Array(n); this.K = new Int32Array(n); this.G = new Int32Array(n);          // the land: height, what it is, its light
    this.PH = this.PK = null; this.S = null;                                                     // the 2.5D HD picture: height, what, and where it comes from
    this.out = new Uint16Array(cols * rows);
    this.all = new Int32Array(cols * rows);
    for (let r = 0, k = 0; r < rows; r++) for (let c = 0; c < cols; c++) this.all[k++] = (r + M) * w + c + M;
    this.seen = new Uint8Array(n); this.list = new Int32Array(n); this.moved = new Int32Array(2 * n);
    // Every neighbor or directional SE shadow receiver that reads a point that changed (guarantees 100% full-redraw parity).
    this.GROUND = [0, 1, 2, 3, -1, -2, -3, w, 2 * w, 3 * w, -w, -2 * w, -3 * w, w + 1, w - 1, 1 - w, 2 * w + 2, 3 * w + 3];
    this.NEAR = [0, 1, -1, w, -w, w + 1, w - 1, 1 - w, -w - 1, 2 * w + 2, 3 * w + 3];
    this.key = ""; this.grid = null; this.text = null; this.painted = 0;
  }

  paint(values, { zoom = 1, tilted = false, x0 = 0, z0 = 0, place = "", feet = undefined }) {
    this.values = values; this.edges = [];
    const { cols, rows, w, H, K } = this, key = `${zoom}${tilted}${place}`, cx = Math.round(x0 / zoom), cz = Math.round(z0 / zoom);
    const Z = zoom > 4 ? 4 : zoom, dc = cx - this.cx, dr = cz - this.cz;
    const fresh = key !== this.key || !(Math.abs(dc) < cols / 2 && Math.abs(dr) < rows / 2);
    let whole = fresh;
    const shifted = !fresh && (dc || dr);
    if (shifted) this.shift(dc, dr, tilted);
    this.key = key; this.cx = cx; this.cz = cz;
    if (tilted && !this.PH) { this.PH = new Int16Array(H.length); this.PK = new Int32Array(H.length); this.S = new Int32Array(H.length); whole = true; }
    // ---- what the world says now, against what the picture was made of
    const { moved } = this;
    let n = 0;
    for (let r = 0, j = 0; r < rows; r++) {
      let i = (r + M) * w + M, c = 0, y = GAP, k = VOID;
      const end = j + cols;
      let first = j; while (first < end && !values[first]) first++;
      if (first === end) { const up = r ? i - w : -1; if (up < 0) y = 64; for (; c < cols; c++, i++, j++) { const v = up < 0 ? y : H[up + c]; if (H[i] !== v || K[i] !== VOID) { H[i] = v; K[i] = VOID; moved[n++] = i; } } }
      else {
        y = values[first].y;
        for (; c < cols; c++, i++, j++) {
          const s = values[j];
          if (s) { y = s.y; k = s.code; } else k = VOID;
          if (H[i] !== y || K[i] !== k) { H[i] = y; K[i] = k; moved[n++] = i; }
        }
      }
      // The land goes on flat beyond the rim: nothing is invented there.
      const a = (r + M) * w, hl = H[a + M], hr = H[a + M + cols - 1];
      if (H[a] !== hl || H[a + 1] !== hl || H[a + 2] !== hl) { H[a] = H[a + 1] = H[a + 2] = hl; moved[n++] = a + 2; moved[n++] = a + 1; moved[n++] = a; }
      const b = a + M + cols;
      if (H[b] !== hr || H[b + 1] !== hr || H[b + 2] !== hr) { H[b] = H[b + 1] = H[b + 2] = hr; moved[n++] = b; moved[n++] = b + 1; moved[n++] = b + 2; }
      if (K[a + 2] !== K[a + M]) { K[a + 2] = K[a + M]; moved[n++] = a + 2; }
      if (K[b] !== K[b - 1]) { K[b] = K[b - 1]; moved[n++] = b; }
    }
    for (let q = 0; q < 2; q++) {
      const from = (q ? M + rows - 1 : M) * w;
      for (let e = 1; e <= M; e++) { const to = q ? from + e * w : from - e * w; for (let c = 0; c < w; c++) if (H[to + c] !== H[from + c]) { H[to + c] = H[from + c]; moved[n++] = to + c; } }
      const to = q ? from + w : from - w;
      for (let c = 0; c < w; c++) if (K[to + c] !== K[from + c]) { K[to + c] = K[from + c]; moved[n++] = to + c; }
    }
    // ---- the height the picture is measured from: what lies under the player, kept until he has clearly left it
    const near = this.middle(), mid = feet !== undefined && Math.abs(feet - near) <= 8 ? feet : near;
    const risen = !fresh && Math.abs(mid - this.level) >= BAND[Z];
    if (fresh || risen) this.level = mid;
    if (fresh || Math.abs(mid - this.origin) >= 2) this.origin = mid;
    const total = cols * rows;
    if (n * 5 > total * 3) whole = true;
    let list = this.all, count = total;
    if (!whole) { list = this.list; count = this.spread(moved, n, this.GROUND); }
    if (risen && !whole) count = this.relevel(list, count, BAND[Z] * 2);
    this.ground(list, count, zoom, Z);
    let lifts = null, PH = H, PK = K;
    if (tilted) {
      lifts = new Int8Array(total); PH = this.PH; PK = this.PK;
      n = this.project(lifts, zoom);
      if (whole || n * 2 > total) { list = this.all; count = total; whole = true; } else { list = this.list; count = this.spread(moved, n, this.NEAR); }
    }
    this.painted = count;
    this.picture(PH, PK, list, count, zoom, Z, tilted);
    return this.result(shifted || whole, list, count, lifts);
  }

  shift(dc, dr, tilted) {
    const { cols, rows, w, out } = this, by = dr * w + dc, bo = dr * cols + dc, move = (a, b) => { if (b > 0) a.copyWithin(0, b); else a.copyWithin(-b, 0, a.length + b); };
    move(this.H, by); move(this.K, by); move(this.G, by); move(out, bo);
    if (tilted && this.PH) { move(this.PH, by); move(this.PK, by); }
    // What came in from the other side, plus the NW cast-shadow boundary strip when scrolling past the NW rim, counts as changed.
    const spoil = (r, a, b) => { const i = (r + M) * w + M; for (const A of tilted && this.PK ? [this.K, this.PK] : [this.K]) A.fill(-1, i + a, i + b); };
    for (let r = 0; r < rows; r++) {
      if (r + dr < 0 || r + dr >= rows) spoil(r, 0, cols);
      else {
        if (dr > 0 && r < M) spoil(r, 0, cols);
        if (dc > 0) { spoil(r, cols - dc, cols); spoil(r, 0, Math.min(M, cols)); }
        else if (dc < 0) spoil(r, 0, -dc);
      }
    }
  }

  /** Everybody who looks at a changed point has to be worked out again. Fills this.list with the points of the picture among them. */
  spread(from, n, offsets) {
    const { seen, list, w, cols, rows } = this, m = offsets.length;
    let count = 0;
    for (let k = 0; k < n; k++) for (let o = 0, i = from[k]; o < m; o++) {
      const j = i + offsets[o];
      if (seen[j]) continue;
      const c = j % w - M, r = (j / w | 0) - M;
      if (c < 0 || r < 0 || c >= cols || r >= rows || j < 0) continue;
      seen[j] = 1; list[count++] = j;
    }
    for (let k = 0; k < count; k++) seen[list[k]] = 0;
    return count;
  }

  middle() {
    const { H, K, w, cols, rows } = this, a = [];
    for (let r = (rows >> 1) - 2; r <= (rows >> 1) + 2; r++) for (let c = (cols >> 1) - 2; c <= (cols >> 1) + 2; c++) { const i = (r + M) * w + c + M; if (!(K[i] & VOID)) a.push(H[i]); }
    return a.length ? a.sort((x, y) => x - y)[a.length >> 1] : 64;
  }

  /** The player stands much higher or lower than before: gentle land is light where it lies high and dark where it lies low, as seen from there. */
  relevel(list, count, band) {
    const { H, G, all, seen, level } = this;
    for (let k = 0; k < count; k++) seen[list[k]] = 1;
    let n = count;
    for (let k = 0; k < all.length; k++) {
      const i = all[k], g = G[i];
      if (!(g & GENTLE) || seen[i]) continue;
      const up = Math.round((H[i] - level) / band);
      if ((up > 0 ? 2 : up < 0 ? 0 : 1) !== (g >> 23 & 3)) list[n++] = i;
    }
    for (let k = 0; k < count; k++) seen[list[k]] = 0;
    return n;
  }

  /** The light on the land. Steep land is lit by its slope over five points, with contour accents; gentle land by directional NW steps and elevation. */
  ground(list, count, zoom, Z) {
    const { H, K, G, w, level } = this, steep = STEEP[Z], soft = SOFT[Z], band = BAND[Z] * 2, one = 0.5 * zoom, two = 2.0 * zoom, three = 7.0 * zoom, lines = zoom === 1 ? 5 : zoom === 2 ? 6 : zoom < 5 ? 7 : 8, w2 = 2 * w, w3 = 3 * w;
    for (let q = 0; q < count; q++) {
      const i = list[q], y = H[i], n = y - H[i - w], l = y - H[i - 1], s = H[i + w] - y, e = H[i + 1] - y;
      let light = 0, hill = 0;
      if (n || l || s || e) {
        const hN = n && slopes(n, H[i - w] - H[i - w3], H[i + w2] - y), hW = l && slopes(l, H[i - 1] - H[i - 3], H[i + 2] - y), hS = s && slopes(-s, H[i + w] - H[i + w3], H[i - w2] - y), hE = e && slopes(-e, H[i + 1] - H[i + 3], H[i - 2] - y);
        if (hN || hW || hS || hE) {
          hill = (hN ? HILL_N : 0) | (hW ? HILL_W : 0) | 1;
          const g = ((hS ? (s + H[i + w2] - y) / 1.5 : s < steep && s > -steep ? s : 0) + (hN ? (n + y - H[i - w2]) / 1.5 : n < steep && n > -steep ? n : 0) +
            (hE ? (e + H[i + 2] - y) / 1.5 : e < steep && e > -steep ? e : 0) + (hW ? (l + y - H[i - 2]) / 1.5 : l < steep && l > -steep ? l : 0)) / 2;
          light = g >= three ? 3 : g >= two ? 2 : g >= one ? 1 : g <= -three ? -3 : g <= -two ? -2 : g <= -one ? -1 : 0;
          const z = y >> lines;
          if ((H[i - w] >> lines < z || H[i - 1] >> lines < z || H[i + w] >> lines < z || H[i + 1] >> lines < z) && (K[i] & HINT_MASK) !== LEAF && light > -3) light--;
        } else {
          const g = (n < steep && n > -steep ? n : 0) + (l < steep && l > -steep ? l : 0);
          light = g >= soft ? 1 : g <= -soft ? -1 : 0;
        }
      }
      if (!hill) { const high = Math.round((y - level) / band), up = high > 0 ? 1 : high < 0 ? -1 : 0; light += up; hill = GENTLE | up + 1 << 23; }
      G[i] = light + 3 << LIGHT | hill & ~1;
    }
  }

  /** The 2.5D HD relief projection: height layers lift clearly (step=2 at Close, step=3 at Near, capped at 3/2 rows; canopies up to 2/1; 1-block thin ridges capped at 1)
   * while keeping the center halo open and framing walls with their real block material. */
  project(lifts, zoom) {
    const { H, K, G, PH, PK, S, w, cols, rows, origin, moved } = this, step = zoom === 1 ? 2 : 3, hr = rows >> 1, hc = cols >> 1;
    S.fill(0);
    for (let r = 0, j = 0, i = M * w + M; r < rows; r++, i += 2 * M) {
      const hz = r > hr ? r - hr : hr - r, room = r < rows - 1 - r ? r : rows - 1 - r;
      for (let c = 0; c < cols; c++, i++, j++) {
        const y = H[i], k = K[i], d = y - origin;
        if (k & VOID || d < 2 && d > -2) continue;
        let lift = Math.round(d / step);
        if (!lift) continue;
        const hx = c > hc ? c - hc : hc - c;
        let max = (hx > hz ? hx : hz) - 1;                  // nothing may hide the player arrow
        if (max > room) max = room;
        const isLeaf = (k & HINT_MASK) === LEAF;
        const top = zoom === 1 ? (isLeaf ? 2 : 3) : (isLeaf ? 1 : 2);
        if (max > top) max = top;
        // A 1-cell-thick ridge (e.g. a narrow glass-dome arch) drops sharply on both N and S sides: cap lift to 1 so it never curtains the floor.
        if (max > 1 && (lift > 1 || lift < -1) && !(K[i - w] & VOID) && !(K[i + w] & VOID) && y - H[i - w] >= 3 && y - H[i + w] >= 3) max = 1;
        if (max <= 0) continue;
        if (lift < 0) { let open = 0; for (let b = i - w; open < max && !(K[b] & VOID) && b >= M * w; b -= w) open++; max = open; }
        lifts[j] = lift > max ? max : lift < -max ? -max : lift;
      }
    }
    for (let r = 0, j = 0, i = M * w + M; r < rows; r++, i += 2 * M) for (let c = 0; c < cols; c++, i++, j++) {
      const k = K[i];
      if (k & VOID) { if (!S[i]) S[i] = i; continue; }
      const at = i - lifts[j] * w;
      S[at] = i;
      if (r + 1 >= rows) continue;
      const end = i + w - lifts[j + cols] * w;
      if (end <= at + w) continue;
      const south = H[i + w], drop = K[i + w] & VOID ? 0 : H[i] - south;
      const cliff = drop >= 2 && !slopes(drop, south - H[i + 3 * w], H[i - 2 * w] - H[i]);
      if (cliff && drop > 2) { const s = this.values[j]; if (s && s.wall === undefined) this.edges.push([s, j]); }
      for (let b = at + w; b < end; b += w) S[b] = cliff ? i | (b === at + w ? (b + w >= end ? 4 : 1) : b + w >= end ? 3 : 2) << 20 : i;
    }
    let n = 0;
    for (let r = 0, i = M * w + M; r < rows; r++, i += 2 * M) for (let c = 0; c < cols; c++, i++) {
      const v = S[i] || i, s = v & 0xFFFFF, part = v >> 20, y = H[s], k = part ? this.front(s) | part << PART : K[s] | G[s] & ~(7 << 22);
      if (PH[i] !== y || PK[i] !== k) { PH[i] = y; PK[i] = k; moved[n++] = i; }
    }
    // the rim beyond the picture: as high as the rim itself
    const beyond = (to, from) => { const k = PK[from] & ~(7 << PART); if (PH[to] !== PH[from] || PK[to] !== k) { PH[to] = PH[from]; PK[to] = k; moved[n++] = to; } };
    for (let r = 0, a = M * w + M; r < rows; r++, a += w) { beyond(a - 1, a); beyond(a + cols, a + cols - 1); }
    for (let c = M - 1; c <= M + cols; c++) { beyond((M - 1) * w + c, M * w + c); beyond((M + rows) * w + c, (M + rows - 1) * w + c); }
    return n;
  }

  /** What a front is made of: the wall that was read under this edge, or one beside it, or else what lies on top. */
  front(i) {
    const { values: v, w, cols } = this, j = ((i / w | 0) - M) * cols + i % w - M;
    return (v[j]?.wall || v[j - 1]?.wall || v[j + 1]?.wall || this.K[i]) & 0x1FF;
  }

  /** Edges, directional cast shadows, contact AO, shores and letters. */
  picture(H, K, list, count, zoom, Z, tilted) {
    const { G, out, w, cols, cx, cz } = this, steep = STEEP[Z], long = LONG[Z], tall = 2 * steep;
    const sun = zoom === 1 ? 2 : zoom === 2 ? 3 : zoom * 2;
    const umbraPad = zoom === 1 ? 1 : 2;
    for (let q = 0; q < count; q++) {
      const i = list[q], c = i % w - M, r = (i / w | 0) - M, k = K[i], o = r * cols + c;
      if (k & VOID) { out[o] = UNKNOWN; continue; }
      const ink = k & 63, hint = k >> 6 & 7, part = tilted ? k >> PART : 0;
      if (part) { const t = FRONT_BY[hint], b = t ? t[ink] : -1; out[o] = (b < 0 ? FRONT + ink * 4 : b) + part - 1; continue; }
      const g = tilted ? k : G[i], y = H[i];
      let hn = H[i - w], hw = H[i - 1], nw = H[i - w - 1], N = 0, W = 0;
      const nVoid = !!(K[i - w] & VOID), wVoid = !!(K[i - 1] & VOID), nwVoid = !!(K[i - w - 1] & VOID);
      if (nVoid) hn = y;
      if (wVoid) hw = y;
      if (nwVoid) nw = y;
      if (hn !== y || hw !== y || nw !== y) {
        let he = K[i + 1] & VOID ? y : H[i + 1], hs = K[i + w] & VOID ? y : H[i + w], ne = K[i - w + 1] & VOID ? y : H[i - w + 1], sw = K[i + w - 1] & VOID ? y : H[i + w - 1];
        if (tilted) {                   // a front to the north is higher land; beside or below it is only what it is part of
          if (K[i - w] >> PART) hn = y + Math.max(steep, hn - y); if (K[i - w - 1] >> PART) nw = y + Math.max(steep, nw - y); if (K[i - w + 1] >> PART) ne = y + Math.max(steep, ne - y);
          if (K[i - 1] >> PART && hw - y < steep) hw = y; if (K[i + 1] >> PART && he - y < steep) he = y; if (K[i + w] >> PART) hs = y; if (K[i + w - 1] >> PART) sw = y;
        }
        const n = y - hn, l = y - hw;
        if (!(g & HILL_N)) N = n >= long ? 5 : n >= steep ? 1 : n <= -long ? 3 : n <= -steep ? 2 : 0;
        if (!(g & HILL_W)) W = l >= long ? 5 : l >= steep ? 1 : l <= -long ? 3 : l <= -steep ? 2 : 0;
        // A low step one point long is a speck on a slope, not an edge: it needs a companion beside it. Tall ones always count.
        if (N === 1) { if (hw - nw < steep && he - ne < steep) N = 0; } else if (N === 2 && hw - nw > -steep && he - ne > -steep) N = 0;
        if (W === 1) { if (hn - nw < steep && hs - sw < steep) W = 0; } else if (W === 2 && hn - nw > -steep && hs - sw > -steep) W = 0;
        // Direct south-foot contact AO under any extruded facade (wall or canopy trunk).
        if (tilted && (K[i - w] >> PART) && N !== 3) N = 2;
        if (!N && !W) { if (n >= 0 && l >= 0 && y - nw <= -steep) N = 4; }
        else if (N === 3 || W === 3) N = W = 3;
        if (hint === 5 && N !== 3) {     // a wood is one mass: inside it only a tall crown over a low one gets a hard step
          if (N === 5) N = 1; if (W === 5) W = 1;
          if ((K[i - w] & HINT_MASK) === LEAF && !(tilted && K[i - w] >> PART)) N = N === 2 && n <= -tall ? 2 : N === 4 ? 4 : 0;
          if ((K[i - 1] & HINT_MASK) === LEAF && !(tilted && K[i - 1] >> PART)) W = W === 2 && l <= -tall ? 2 : 0;
          if (N === 4 && (K[i - w - 1] & HINT_MASK) === LEAF) N = 0;
        }
        if (N === 5) { if (W === 1) W = 5; else if (W === 2) { N = 1; } } else if (W === 5) { if (N === 1) N = 5; else if (N === 2) W = 1; }
      }

      // Directional NW->SE cast shadow anchored strictly to real sampled cells inside the viewport (never VOID).
      let cast = 0;
      if (N !== 3) {
        for (let s = 1, j = i - w - 1; s <= 3 && s <= r && s <= c; s++, j -= w + 1) {
          const kj = K[j];
          if (kj & VOID) continue;
          const dh = H[j] - y;
          if (dh >= s * sun) {
            const umbra = s === 1 ? dh >= sun + umbraPad : s === 2 && dh >= s * sun + umbraPad + 1;
            if (umbra) { cast = 2; break; }
            if (cast < 1) cast = 1;
          }
        }
      }
      if (cast === 2) { N = W = 3; }
      else if (cast === 1 && N !== 2 && W !== 2 && N !== 5 && W !== 5) { N = 6; W = 0; }

      if (k & WET) {
        const dry = (j) => !(K[j] & (WET | VOID));
        const a = N === 3 ? 4 : N === 6 ? 6 : N === 4 ? 5 : (N === 2 ? 1 : 0) + (W === 2 ? 2 : 0);
        out[o] = WATER + ((k >> 10 & 7) * 16 + (a !== 1 && a !== 3 && a !== 4 && dry(i - w) ? 8 : 0) + (a !== 2 && a !== 3 && a !== 4 && dry(i - 1) ? 4 : 0) + (dry(i + w) ? 2 : 0) + (dry(i + 1) ? 1 : 0)) * WATER_SHADOWS + a;
        continue;
      }
      let light = (g >> LIGHT & 7) - 3;
      const edge = N || W ? EDGE_NO[N | W << 3] : 0;
      if (edge) {
        light = light > 1 ? 1 : light < -1 ? -1 : light;
        const leaf = hint === 5 ? HINTS.l[ink] : -1;
        out[o] = leaf >= 0 && LEAF_NO[edge] >= 0 ? leaf + 14 + LEAF_NO[edge] * 3 + light + 1 : PLAIN + ink * PLAIN_STEP + 8 + (edge - 1) * 3 + light + 1;
        continue;
      }
      const t = hint && (zoom < 3 || hint > 3) ? BY_HINT[hint] : null, b = t ? t[ink] : -1;
      if (b < 0) out[o] = PLAIN + ink * PLAIN_STEP + (!light && zoom < 3 && GRAIN[(c + cx & 63) | (r + cz & 63) << 6] ? 7 : light + 3);
      else if (hint === 5) out[o] = b + (c + cx & 1) * 7 + light + 3;
      else if (hint === 4) out[o] = b + (light > 0 ? 2 : light < 0 ? 0 : 1);
      else out[o] = b + light + 3;
    }
  }

  result(every, list, count, lifts) {
    const { cols, rows, w, out, margins } = this, grid = this.grid && !every ? this.grid.slice() : new Array(rows), text = this.grid && !every ? this.text : [];
    const row = (r) => { const a = out.slice(r * cols, (r + 1) * cols), m = margins ? margins[r] : 0; if (m) a.fill(0, 0, m).fill(0, cols - m); grid[r] = a; text[r] = undefined; };
    if (every || !this.grid) for (let r = 0; r < rows; r++) row(r);
    else { let last = -1; const hit = new Uint8Array(rows); for (let q = 0; q < count; q++) { const r = (list[q] / w | 0) - M; if (r !== last) { hit[r] = 1; last = r; } } for (let r = 0; r < rows; r++) if (hit[r]) row(r); }
    this.grid = grid; this.text = text;
    return { grid, text, lifts };
  }
}

/** What a letter number of this painter stands for, in words: for tests and for pictures of it. */
export const inkName = (i) => INKS[i];
