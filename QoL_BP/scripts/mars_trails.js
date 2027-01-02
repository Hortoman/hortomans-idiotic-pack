// FOR CLAUDE: the trails of Mars (his order, 2027-01-01: "a slime mold algorythm to populate mars with trails between areas with towns and other actual landmarks ... as nodes of the network"). Pure maths, NO game API, imports only
// its data: marsgeo.js asks it for every column. The network is grown once by ../make_trails.py (Tero's model of Physarum) and kept in mars_trails_data.js; here it is only looked up.
// A trail is a line of points about 8 apart, each with the height of its bed, and a width: 5, 4 or 3 between towns and landmarks, after how much the mould sent through it; 2 and 1 are mere footpaths to ways down into the underworld (south, north), without a lamp. The bed is flat across and never steeper than one may walk; the land is drawn to it over
// four blocks on each side. What is trodden shows darker ground, as the tracks of dust devils do on the real Mars, where the bright dust is gone.
import { LINES } from "./mars_trails_data.js";
const W = 8192, CELL = 32, NC = W / CELL, SHOULDER = 4, cells = new Map();
const B = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", CODE = new Int16Array(128); [...B].forEach((c, i) => { CODE[c.charCodeAt(0)] = i; });
export const trails = [];          // { w, p: [[mx, mz, y], ...] }, mx runs on past the wrap line
for (const [w, x0, z0, y0, str] of LINES) { const p = [[x0, z0, y0]]; for (let i = 0; i < str.length; i += 3) { const q = p[p.length - 1]; p.push([q[0] + CODE[str.charCodeAt(i)] - 32, q[1] + CODE[str.charCodeAt(i + 1)] - 32, q[2] + CODE[str.charCodeAt(i + 2)] - 32]); } trails.push({ w, p }); }
trails.forEach((t, n) => { let run = 0; for (let i = 0; i + 1 < t.p.length; i++) {
  const a = t.p[i], b = t.p[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]), r = t.w / 2 + SHOULDER + 1, seg = { n, i, w: t.w, x: a[0], z: a[1], y: a[2], dx: b[0] - a[0], dz: b[1] - a[1], dy: b[2] - a[2], len, run }; run += len; if (!len) continue;
  for (let cx = Math.floor((Math.min(a[0], b[0]) - r) / CELL); cx <= Math.floor((Math.max(a[0], b[0]) + r) / CELL); cx++) for (let cz = Math.floor((Math.min(a[1], b[1]) - r) / CELL); cz <= Math.floor((Math.max(a[1], b[1]) + r) / CELL); cz++) {
    const k = (((cx % NC) + NC) % NC) * 1000 + cz; if (!cells.has(k)) cells.set(k, []); cells.get(k).push(seg); }
} });
/** The trail at a place: { d: how far beside its middle, w, y: its bed, n, run } or undefined when none is near. Where two meet, both beds are weighed by nearness, so crossings have no step. */
export function trailAt(mx, mz) {
  mx = ((mx % W) + W) % W; const list = cells.get(Math.floor(mx / CELL) * 1000 + Math.floor(mz / CELL)); if (!list) return undefined;
  let best, sum = 0, sy = 0; const own = new Map();
  for (const s of list) { let px = mx - s.x; if (px > W / 2) px -= W; else if (px < -W / 2) px += W; const pz = mz - s.z, k = Math.max(0, Math.min(1, (px * s.dx + pz * s.dz) / (s.len * s.len))), d = Math.hypot(px - s.dx * k, pz - s.dz * k), e = d - s.w / 2;
    if (e >= SHOULDER) continue; const o = own.get(s.n); if (!o || e < o.e) own.set(s.n, { e, y: s.y + s.dy * k }); if (!best || e < best.e) best = { e, d, w: s.w, n: s.n, run: s.run + s.len * k }; }
  if (!best) return undefined; for (const o of own.values()) { const q = (SHOULDER - Math.max(0, o.e)) ** 2 + 0.01; sum += q; sy += q * o.y; }
  best.y = sy / sum; return best;
}
/** The height of a column beside or on a trail, h = what nature has there. */
export function bedAt(t, h) { if (t.e <= 0) return Math.round(t.y); const k = t.e / SHOULDER, q = k * k * (3 - 2 * k); return Math.round(t.y + (h - t.y) * q); }
/** What the trodden ground is made of, n = noise 0..1; undefined: worn through, the land shows. Narrow ones are fainter. */
export function trodden(t, n, was) {
  if (t.e > 0) return undefined; if (n > (t.w > 4 ? 0.96 : t.w > 2 ? 0.86 : t.w > 1 ? 0.62 : 0.5) || (t.w > 2 && t.e > -0.6 && n > 0.55)) return undefined;
  if (was === "snow" || was === "packed_ice") return n < 0.15 ? "gravel" : "packed_mud"; if (/brown|basalt|tuff|blackstone|granite/.test(was ?? "")) return n < 0.3 ? "red_sandstone" : "smooth_red_sandstone";
  return n < 0.07 ? "gravel" : n < 0.56 ? "packed_mud" : "brown_terracotta";
}
const MARK = { 5: 56, 4: 84, 3: 112 };          // a lamp every so many blocks; footpaths have none
/** Lamps whose foot stands in a chunk: [i, k], left and right of the way in turn. Only between towns and landmarks. */
export function marksIn(mx0, mz0) {
  const out = [], x0 = ((mx0 % W) + W) % W, list = new Set([...(cells.get(Math.floor(x0 / CELL) * 1000 + Math.floor(mz0 / CELL)) ?? [])]);
  for (const s of list) for (let M = MARK[s.w], m = Math.ceil((s.run - M / 2) / M); m * M + M / 2 < s.run + s.len; m++) { const k = (m * M + M / 2 - s.run) / s.len, side = (m % 2 ? 1 : -1) * (s.w / 2 + 1.5), x = Math.floor(((s.x + s.dx * k - s.dz / s.len * side) % W + W) % W), z = Math.floor(s.z + s.dz * k + s.dx / s.len * side);
    if (x >= x0 && x < x0 + 16 && z >= mz0 && z < mz0 + 16) { const t = trailAt(x + 0.5, z + 0.5); if (t && t.e > 0.3 && t.n === s.n) out.push([x - x0, z - mz0]); } }
  return out;
}
