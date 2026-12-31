// THE CENOTE, on paper. One number (the seed) draws one cavern: a round hall full of pillars, a long shaft from the surface down into its roof, right over the middle, a stream that comes in by one tunnel and leaves by another.
// Pure maths, no game API: cenote.js digs it, tools/hydra/arena shows it, cenote_test.mjs measures it. Everything is said in columns: [dx, dz] from the middle, then runs [y1, y2, what] in world heights.
export const ARENA = 31;          // the floor is flat and free as far out as this: the hydra needs it (its own reach is 24)
export const BIG = 44;            // nothing of the hall lies further out
export const REACH = 100;         // the tunnels neither
const T = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), mix = (a, b, t) => a + (b - a) * t;
export function rng(seed) { let s = seed >>> 0; return () => { s = s + 0x6d2b79f5 >>> 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const h2 = (x, z, s) => { let h = Math.imul(x, 374761393) ^ Math.imul(z, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
/** smooth noise, 0 to 1 */
export function noise(x, z, size, s) { x /= size; z /= size; const i = Math.floor(x), k = Math.floor(z), f = (t) => t * t * (3 - 2 * t), u = f(x - i), v = f(z - k); return mix(mix(h2(i, k, s), h2(i + 1, k, s), u), mix(h2(i, k + 1, s), h2(i + 1, k + 1, s), u), v); }
const turn = (a) => ((a % T) + T) % T;

/** site: { seed, F the floor's block, S the ground over the middle, up, down: where the tunnels meet a wild cave { x, y, z } from the middle and in world heights, or undefined } */
export function design(site) {
  const r = rng(site.seed), s = site.seed & 0xffff, F = site.F, D = { site, s, F, R: 38 + r() * 3, H: site.H ?? 24 + Math.floor(r() * 5) };
  const w = [2, 3, 5].map((n) => [n, r() * T, 0.012 + r() * 0.03]); D.rim = (a) => D.R * (1 + w.reduce((q, [n, p, k]) => q + k * Math.sin(n * a + p), 0));
  D.hole = 6 + r() * 0.8; D.low = -48 + Math.floor(r() * 7); D.glade = 10; D.twist = r() * T; D.coil = r() < 0.5 ? 1 : -1; const hw = [3, 4, 7].map((n) => [n, r() * T, 0.03 + r() * 0.05]); D.lip = (a) => D.hole * (1 + hw.reduce((q, [n, p, k]) => q + k * Math.sin(n * a + p), 0));
  // the way of the water: along the wall, from one mouth to the other, by the longer side if they lie close
  const way = (q, d) => q ? Math.atan2(q.z, q.x) : d; const a0 = r() * T; D.aUp = turn(way(site.up, site.down ? way(site.down) + 2.6 + r() : a0)); D.aDown = turn(way(site.down, D.aUp + 2.6 + r()));
  const arc = turn(D.aDown - D.aUp); D.arc = [arc, arc - T].filter((q) => Math.abs(q) > 1.5).sort((q, v) => Math.abs(q) - Math.abs(v))[0];
  D.bed = (a) => D.rim(a) * 0.86 + (noise(Math.cos(a) * 30 + 50, Math.sin(a) * 30 + 50, 9, s + 1) - 0.5) * 2.5; D.wide = (a) => 1.7 + noise(Math.cos(a) * 30, Math.sin(a) * 30, 8, s + 2) * 2.6;
  D.tunnels = [tunnel(D, D.aUp, site.up, 1, r), tunnel(D, D.aDown, site.down, -1, r)];
  // pillars: never in the middle, never in the water, never shoulder to shoulder
  D.pillars = []; const want = 11 + Math.floor(r() * 5); for (let k = 0; k < 900 && D.pillars.length < want; k++) { const a = r() * T, d = 15.5 + Math.sqrt(r()) * 18, x = Math.cos(a) * d, z = Math.sin(a) * d, big = d > 24 ? 1.3 + r() * 1.2 : 1 + r() * 0.7; if (water(D, x, z, big + 1.6)) continue; if (D.pillars.some((p) => Math.hypot(p.x - x, p.z - z) < 8.5 + big + p.r)) continue; D.pillars.push({ x, z, r: big, lean: [(r() - 0.5) * 3, (r() - 0.5) * 3], waist: 0.35 + r() * 0.3 }); }
  // roots of the trees above: down through the hole. The long ones are the ladder
  D.roots = []; const b = r() * T; for (let k = 0; k < 4; k++) { const a = b + k / 4 * T + (r() - 0.5) * 0.4, d = D.lip(a) - 1.2; D.roots.push({ x: Math.round(Math.cos(a) * d), z: Math.round(Math.sin(a) * d), end: k % 2 ? 9 + Math.floor(r() * 7) : 3 }); }
  return D;
}
/** a winding way from the stream out to a wild cave, level for the first stretch, then one step at a time */
function tunnel(D, a, to, dir, r) {
  const { F, s } = D, d0 = D.bed(a), p0 = [Math.cos(a) * d0, Math.sin(a) * d0]; let end = to ? [to.x, to.z] : [Math.cos(a + 0.3) * (d0 + 34), Math.sin(a + 0.3) * (d0 + 34)], y1 = to ? to.y : F + dir * 5; const wild = !!to;
  const len = Math.hypot(end[0] - p0[0], end[1] - p0[1]), n = Math.ceil(len * 1.15), side = [-(end[1] - p0[1]) / len, (end[0] - p0[0]) / len], amp = Math.min(7, len * 0.13) * (r() < 0.5 ? 1 : -1), P = []; y1 = clamp(y1, F - (len - 10) * 0.55, F + (len - 10) * 0.55);
  for (let i = 0; i <= n; i++) { const u = i / n, b = Math.sin(u * Math.PI) * amp * (0.7 + 0.6 * Math.sin(u * 5)) , t = clamp((u * len - 10) / Math.max(1, len - 12), 0, 1); P.push([mix(p0[0], end[0], u) + side[0] * b, Math.round(mix(F, y1, t)), mix(p0[1], end[1], u) + side[1] * b]); }
  return { P, dir, wild, a, s: s + (dir > 0 ? 11 : 12), wide: 3.1 + r() * 0.5 };
}
/** how deep the stream is here, 0 for dry. more: how far beyond its edge still counts */
export function water(D, x, z, more = 0) {
  const a = Math.atan2(z, x), d = Math.hypot(x, z); if (d < 20) return 0; let u = turn(a - D.aUp); if (D.arc < 0) u = T - u; const L = Math.abs(D.arc), off = u <= L ? 0 : Math.min(u - L, T - u) * d, q = Math.hypot(d - D.bed(a), off), w = D.wide(a) + more; if (q > w) return 0; return more ? 1 : q < w * 0.45 ? 3 : q < w * 0.78 ? 2 : 1;
}
/** the height of the roof over the floor, in blocks of air; below 1 it is wall */
function roof(D, x, z, d, a) { const u = d / D.rim(a); if (u >= 1) return 0; return Math.round(4 + (D.H - 4) * Math.pow(1 - Math.pow(u, 3.2), 0.55) + (noise(x + 90, z + 90, 7, D.s + 3) - 0.5) * 4.5 * Math.min(1, (1 - u) * 6) + (noise(x, z, 3, D.s + 4) - 0.5) * 1.6); }
const SHAFT = (D, a, y, ya, yb) => { const t = clamp((y - ya) / Math.max(1, yb - ya), 0, 1); return D.lip(a) + 3 * Math.pow(1 - t, 9) + 2.6 * Math.pow(t, 22) + noise(a * 9 + 40, y, 4, D.s + 5) * 1.1 + noise(y, 3, 11, D.s + 14) * 1.1; };
/** The shelf that winds down along the wall of the shaft: a way for feet, one step in two or three blocks. It ends where the hall begins; from there on it is roots */
export const COIL = 15; const shelf = (D, a, d, y) => { const k = ((y - D.coil * (a + D.twist) / T * COIL) % COIL + COIL) % COIL, w = 2.4 + (noise(a * 6 + 9, y, 3, D.s + 15) - 0.5) * 0.5; return d > D.lip(a) - w && k < (d > D.lip(a) - w + 1.4 ? 2 : 1.01); };

/** what the floor is made of */
function soil(D, x, z, d) {
  const n = noise(x, z, 5, D.s + 6), m = noise(x + 40, z, 9, D.s + 7), e = h2(Math.round(x), Math.round(z), D.s); if (d < D.glade - 5 * (n - 0.5)) return n > 0.36 ? "moss_block" : e < 0.6 ? "dirt_with_roots" : "coarse_dirt";
  if (water(D, x, z, 2.6)) return m > 0.55 ? "clay" : "mud"; return m > 0.62 ? "dripstone_block" : m < 0.3 ? "packed_mud" : n > 0.7 ? "tuff" : e < 0.12 ? "cobblestone" : "stone";
}
/** Every column that is touched, in the order in which it is dug: the tunnels, the hall from its wall inwards, last the hole. */
export function columns(D) {
  const seen = new Map(), out = []; const put = (x, z, w) => { const k = x + "," + z, c = seen.get(k); if (c) { c.w = Math.min(c.w, w); return; } const q = { x, z, w }; seen.set(k, q); out.push(q); };
  for (const t of D.tunnels) t.P.forEach(([x, , z]) => { for (let i = -6; i <= 6; i++) for (let k = -6; k <= 6; k++) if (i * i + k * k < 38) put(Math.round(x) + i, Math.round(z) + k, 0); });
  for (let x = -BIG - 2; x <= BIG + 2; x++) for (let z = -BIG - 2; z <= BIG + 2; z++) { const d = Math.hypot(x, z); if (d < D.rim(Math.atan2(z, x)) + 2.6) put(x, z, 100 - d); }
  return out.sort((a, b) => a.w - b.w);
}
/** The runs of one column. ground: the natural surface there, undefined where it does not matter. "seal" closes liquids and loose earth, "bed" also closes air. */
export function runs(D, x, z, ground) {
  const { F } = D, d = Math.hypot(x, z), a = Math.atan2(z, x), out = [], h = roof(D, x, z, d, a), rim = D.rim(a), pillar = (y) => D.pillars.find((p) => { const u = clamp((y - F) / D.H, 0, 1), v = Math.abs(2 * u - 1), k = p.r * (p.waist + (1 - p.waist) * v + 1.15 * Math.pow(v, 5)) + (noise(x + y * 0.7, z - y * 0.4, 2.2, D.s + 8) - 0.5) * 0.9, e = Math.sin(u * Math.PI); return Math.hypot(x - p.x - p.lean[0] * e, z - p.z - p.lean[1] * e) < k; });
  // ---- the tunnels first: the hall has the last word where they meet
  for (const t of D.tunnels) {
    let best = 1e9, i0 = 0; t.P.forEach((p, i) => { const q = (p[0] - x) ** 2 + (p[2] - z) ** 2; if (q < best) { best = q; i0 = i; } }); best = Math.sqrt(best); const L = t.P[i0][1], end = i0 === t.P.length - 1, last = t.P.length - 1 - i0, wide = t.wide + (noise(x, z, 4, t.s) - 0.5) * 1.6 + (!t.wild && last < 7 ? 2.2 : 0); if (d < rim - 1.5) continue;
    if (best < wide) {
      const up = Math.max(2, Math.round(2.2 + 2.6 * Math.sqrt(1 - (best / wide) ** 2))), dry = t.dir > 0 && t.wild && last < 5, wet = best < 1.35 + (!t.wild && last < 7 ? 2.4 : 0) && !dry; out.push([L - 2, L - 1, "bed"]);
      out.push([L, L, wet ? "water" : "bed"]); if (!wet) out.push([L, L, h2(x, z, t.s) < 0.3 ? "gravel" : best < 2.4 ? "clay" : "stone"]); out.push([L + 1, L + up, "air"]); out.push([L + up + 1, L + up + 2, "seal"]);
    } else if (best < wide + 1.8) out.push([L - 2, L + 6, "seal"]);
  }
  if (d >= rim + 2.6) return out;
  if (h < 1) { if (!out.length) out.push([F - 3, F + (d < rim + 1.3 ? D.H : 7), "seal"]); return out; }
  // ---- the hall
  const w = water(D, x, z), bump = d > ARENA && !water(D, x, z, 1.2) && !D.tunnels.some((t) => Math.hypot(t.P[0][0] - x, t.P[0][2] - z) < 9) ? Math.round(Math.max(0, (d - ARENA) / (rim - ARENA)) * 3 * noise(x, z, 6, D.s + 9)) : 0;
  out.push([F - w - 2, F - w, "bed"]); if (w) { out.push([F - w, F - w, noise(x, z, 4, D.s) > 0.5 ? "clay" : "gravel"]); out.push([F - w + 1, F, "water"]); } else { out.push([F, F, soil(D, x, z, d)]); if (bump) out.push([F + 1, F + bump, soil(D, x, z, d)]); }
  let y0 = F + bump + 1; const top = F + h; for (let y = y0; y <= top + 1; y++) { const p = y <= top && !w && pillar(y); if (p || y > top) { if (y > y0) out.push([y0, y - 1, "air"]); if (p) { let e = y; while (e < top && pillar(e + 1)) e++; out.push([y, e, "dripstone_block"]); y = e; } y0 = y + 1; } }
  // ---- and the hole
  if (ground !== undefined && d < D.hole + 9) {
    let from; for (let y = top + 1; y <= ground + 1; y++) { const wall = SHAFT(D, a, y, F + D.H, ground), open = y <= ground && d < wall && !(y > F + D.H + 3 && y < ground + 1 && shelf(D, a, d, y)); if (open && from === undefined) from = y; if (!open && from !== undefined) { out.push([from, y - 1, "air"]); from = undefined; } }
    if (d < SHAFT(D, a, ground, F + D.H, ground)) out.push([ground + 1, ground + 14, "sky"]); else { const k = d - SHAFT(D, a, ground, F + D.H, ground), low = Math.max(0, Math.round(2.4 - k * 0.7 + (noise(x, z, 3, D.s + 10) - 0.5) * 2)); if (low) out.push([ground - low + 1, ground, "lower"]); }
    if (d >= D.lip(a)) out.push([top + 1, top + 2, "seal"]); if (d >= D.lip(a) - 2 && d < D.lip(a) + 5) out.push([F + D.H, ground - 3, "seal"]);
  } else out.push([top + 1, top + 2, "seal"]);
  return out;
}
/** What grows and hangs, once all is open. [x, y, z, what, n]: "roof" and "floor" are looked for by the one who builds (y is where to begin) */
export function finery(D) {
  const r = rng(D.site.seed ^ 0x5bd1e995), F = D.F, out = [], free = (x, z) => D.pillars.every((p) => Math.hypot(p.x - x, p.z - z) > p.r + 2.4), mid = F + 5;
  for (let i = -BIG; i <= BIG; i += 9) for (let k = -BIG; k <= BIG; k += 9) { const d = Math.hypot(i, k); if (d < D.rim(Math.atan2(k, i)) - 3 && d > 14) out.push([i, mid, k, "light"]); }          // so faint that it is hardly seen, enough that nothing hatches in the dark corners
  for (const q of D.roots) out.push([q.x, F + q.end, q.z, "root", q.end > 3 ? 1 : 0]);
  for (let i = -BIG; i <= BIG; i += 3) for (let k = -BIG; k <= BIG; k += 3) {
    const x = i + Math.floor(r() * 3), z = k + Math.floor(r() * 3), d = Math.hypot(x, z), a = Math.atan2(z, x), e = r(), g = noise(x, z, 8, D.s + 13); if (d > D.rim(a) - 1.5 || !free(x, z)) continue;
    if (d > D.hole + 3) { if (e < 0.34 * g + 0.1) out.push([x, mid, z, "spike", 1 + Math.floor(r() * r() * 6)]); else if (e < 0.52 && (water(D, x, z, 3) || g > 0.72)) out.push([x, mid, z, "berries", 2 + Math.floor(r() * 6)]); else if (e < 0.6) out.push([x, mid, z, "hair"]); }
    if (d > ARENA + 1 && !water(D, x, z, 1) && r() < 0.3) out.push([x, mid, z, "stub", 1 + Math.floor(r() * 3)]);
  }
  for (let n = 0; n < 150; n++) { const a = r() * T, d = Math.sqrt(r()) * (D.glade + 1), x = Math.round(Math.cos(a) * d), z = Math.round(Math.sin(a) * d), e = r(); out.push([x, mid, z, e < 0.42 ? "grass" : e < 0.7 ? "fern" : e < 0.93 ? "carpet" : "azalea"]); }
  for (let n = 0; n < 110; n++) { const a = n / 110 * T; for (let y = F + D.H + 1, q = 0; q < 7; q++) out.push([Math.round(Math.cos(a) * (D.lip(a) + 1.5 - q % 3)), y + 2 + Math.floor(r() * Math.max(4, D.site.S - y)), Math.round(Math.sin(a) * (D.lip(a) + 1.5 - q % 3)), "vine", 2 + Math.floor(r() * 7)]); }
  for (let n = 0; n < 8; n++) { const a = D.aUp + D.arc * (0.1 + 0.8 * r()), d = D.bed(a) + (r() - 0.5) * D.wide(a); out.push([Math.round(Math.cos(a) * d), F + 1, Math.round(Math.sin(a) * d), "pad"]); }
  return out;
}
