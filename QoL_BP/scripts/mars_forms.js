// FOR CLAUDE: LANDFORMS OF MARS (2.80.0, T42.4; owner 2026-12-30: "in areas of the map that fit ... the map wouldnt look any different really but people on the ground would notice the diversity").
// Pure maths, no game API. The real altitude stays; this adds what its 23 blocks per degree cannot show, only where Mars has it:
//   broken  chaos terrain east of Valles Marineris and Noctis Labyrinthus: sunk blocks as big as houses, gaps between them      slide  hummocks at the foot of the canyon walls
//   bad     badlands along the canyon rims: gullies in steps, towers with dark caps, arches                                     dune   on the dark basalt lands, below the north pole, in the far south
//   dry     riverbeds and cracked lake floors in the old highlands
const hash = (a, b, n) => { let h = Math.imul(a * 374761393 ^ b * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return (h >>> 0) / 4294967296; };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), sm = (t) => t * t * (3 - 2 * t);
const CHAOS = [[-4, 333, 9, 5], [-1, 342, 7, 4.5], [1, 326, 6, 5], [-10, 338, 7, 4], [-7, 259, 7, 4]];   // Aureum, Aram and Iani, Hydraotes, Margaritifer, Noctis: lat, lon, half width, half height in degrees
/** env: { fbm, pointOf, latLonOf, elevation, rim(lat, lon), dark(lat, lon) 0..1, shy(mx, mz) 0..1, base(e): height the real map gives, W } */
export function makeForms(env) {
  const { fbm, pointOf, W } = env, wrap = (x) => ((x % W) + W) % W, PER = 4096 / 180;
  const memo = new Map();
  /** { kind, w } of a place: w 0..1 how strongly. kind "" = as it was. */
  function kindAt(mx, mz) { mx = wrap(mx);
    const key = Math.floor(mx * 2) * 16384 + Math.floor(mz * 2); let r = memo.get(key); if (r) return r;
    if (memo.size > 50000) memo.clear(); r = find(mx, mz); memo.set(key, r); return r;
  }
  const NONE = { kind: "", w: 0 };
  function find(mx, mz) {
    const quiet = env.shy(mx, mz); if (quiet <= 0) return NONE;
    const [lat, lon] = env.latLonOf(mx, mz), P = pointOf(mx, mz), out = (kind, w) => (w > 0 ? { kind, w: Math.min(1, w) * quiet } : NONE);
    if (Math.abs(lat) < 14) for (const [a, o, rx, ry] of CHAOS) { const d = Math.hypot((lon - o) / rx, (lat - a) / ry); if (d < 1.25) { const w = (1 - d + (fbm(P, 1 / 60, 2, 401) - 0.5) * 0.9) * 5; if (w > 0) return out("broken", w); } }
    if (lat < 5 && lat > -22 && lon > 253 && lon < 333) {
      const deep = (dx, dz) => { const a = lat - dz / PER, o = lon + dx / PER; return env.rim(a, o) - env.elevation(a, o); }, here = deep(0, 0);
      if (here > 1700) { for (const [x, z] of [[30, 0], [-30, 0], [0, 30], [0, -30]]) if (here - deep(x, z) > 1500) return out("slide", (fbm(P, 1 / 40, 2, 402) - 0.42) * 8); }
      else if (here < 1100) for (const [x, z] of [[52, 0], [-52, 0], [0, 52], [0, -52], [105, 0], [-105, 0], [0, 105], [0, -105]]) if (deep(x, z) > 1700) return out("bad", (fbm(P, 1 / 75, 2, 403) - 0.41) * 9);
    }
    const dark = env.dark(lat, lon), ring = lat + (fbm(P, 1 / 60, 3, 5) - 0.5) * 16, belt = Math.min((ring - 70) / 1.5, (76 - ring) / 1.2), rag = ring - lat, south = Math.min(-45 - lat - rag, lat + rag + 65) / 3;
    if (dark > 0 || belt > 0 || south > 0) { const w = (fbm(P, 1 / 100, 3, 404) - (dark > 0 ? 0.47 : belt > 0 ? 0.44 : 0.58)) * 14; if (w > 0) return out("dune", dark > 0 ? Math.min(w, dark * 6) : Math.min(w, belt > 0 ? belt : south)); }
    const old = Math.min((22 - lat - rag) / 2, (lat + rag + 42) / 2);
    if (old > 0 && dark <= 0) { const e = env.elevation(lat, lon), hills = Math.min((e + 1000) / 500, (4200 - e) / 400); if (hills > 0) return out("dry", Math.min(old, hills, (fbm(P, 1 / 260, 2, 405) - 0.45) * 12)); }   // never on the volcanoes
    return NONE;
  }
  // cracks between irregular cells: [id a, id b, how far from the nearest crack]
  function cells(mx, mz, size, seed) {
    const ci = Math.floor(mx / size), cj = Math.floor(mz / size), n = W / size; let d1 = 1e9, d2 = 1e9, a = 0, b = 0;
    for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++) { const wi = ((i % n) + n) % n, d = Math.hypot((i + 0.15 + 0.7 * hash(wi, j, seed)) * size - mx, (j + 0.15 + 0.7 * hash(wi, j, seed + 1)) * size - mz); if (d < d1) { d2 = d1; d1 = d; a = wi; b = j; } else if (d < d2) d2 = d; }
    return [a, b, d2 - d1];
  }
  const gully = (P) => 25 * (1 - sm(clamp(Math.abs(fbm(P, 1 / 40, 3, 411) - 0.5) / 0.1, 0, 1)));   // how deep the badlands are cut
  /** Towers and arches near a place: calls hit(kind, x, z, radius, height 0..1, turn) with their middle. */
  const TOWER = 16, ARCH = 128;
  function tower(i, j) { const wi = wrap(i * TOWER) / TOWER; if (hash(wi, j, 420) > 0.55) return null; const x = (i + 0.2 + 0.6 * hash(wi, j, 421)) * TOWER, z = (j + 0.2 + 0.6 * hash(wi, j, 422)) * TOWER, k = kindAt(wrap(x), z); if (k.kind !== "bad" || k.w < 0.6 || gully(pointOf(wrap(x), z)) < 13) return null; return [x, z, 1.7 + 1.5 * hash(wi, j, 423), hash(wi, j, 424)]; }
  /** The height the ground gets here; h = what it was, e = real metres. */
  function shape(mx, mz, h, e) { mx = wrap(mx);
    const f = kindAt(mx, mz); if (!f.kind) return h;
    const P = pointOf(mx, mz), w = f.w, soft = sm(w); let d = 0;
    if (f.kind === "broken") { const [a, b, gap] = cells(mx, mz, 32, 430), cut = gap < 4.2; d = -(cut ? 17 : 13 * hash(a, b, 432) + (hash(a, b, 433) - 0.5) * 0.22 * ((mx % 32) - 16) + (hash(a, b, 434) - 0.5) * 0.22 * ((mz % 32) - 16)); }
    else if (f.kind === "slide") d = 13 * Math.abs(fbm(P, 1 / 15, 2, 440) - 0.5) * 4 * soft;
    else if (f.kind === "bad") {
      let g = gully(P) * soft; g = Math.floor(g / 5) * 5 + clamp((g % 5) * 2.4 - 3.5, 0, 5); d = -g;
      if (g > 9) { const i = Math.floor(mx / TOWER), j = Math.floor(mz / TOWER); for (let a = i - 1; a <= i + 1; a++) for (let b = j - 1; b <= j + 1; b++) { const t = tower(a, b); if (t && Math.hypot(t[0] - mx, t[1] - mz) < t[2]) d = -1 - Math.floor(t[3] * 9); } }
    } else if (f.kind === "dune") {
      const S = 64, ci = Math.floor(mx / S), cj = Math.floor(mz / S); let best = 0;
      for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++) { const wi = wrap(i * S) / S; if (hash(wi, j, 450) > 0.85) continue; const s = 17 + 17 * hash(wi, j, 451), u = (mx - (i + 0.25 + 0.5 * hash(wi, j, 452)) * S) / s, v = (mz - (j + 0.25 + 0.5 * hash(wi, j, 453)) * S) / s, edge = 0.25 - 0.9 * v * v; best = Math.max(best, s * 0.52 * (u < edge ? clamp(1 - ((u - edge) / 1.25) ** 2 - (v * 0.92) ** 2, 0, 1) : clamp(1 - (v * 0.92) ** 2 - (u - edge) * 1.9, 0, 1))); }
      const flat = env.base(e); h += (flat - h) * 0.72 * soft;                                  // the wind has filled the craters
      d = (best + (best > 1 ? 0.5 * Math.sin((mx + 5 * Math.sin(mz / 13)) / 2.1) : 0)) * soft;
    } else if (f.kind === "dry") {
      const lake = wet(P, w), bed = river(P, w);
      if (lake > 0) { const to = Math.floor(env.base(e) / 6) * 6 - 3; h += (to - h) * sm(Math.min(1, lake)); if (lake >= 1) return Math.max(9, to); }
      if (bed < 4) h += (env.base(e) - h) * 0.75 * sm(clamp((4 - bed) / 2.5, 0, 1)) * soft;       // a valley floor along it
      if (bed < 1) d = -8 * (1 - bed ** 5);
    }
    return Math.max(9, h + d);
  }
  const river = (P, w) => Math.abs(fbm(P, 1 / 170, 3, 460) - 0.5) / (0.012 + 0.009 * w) + (1 - Math.min(1, w * 4)) * 3, wet = (P, w) => (fbm(P, 1 / 90, 2, 461) - 0.655) / 0.03 - (1 - Math.min(1, w * 3)) * 9;
  /** What lies on the ground: { surf, under } or undefined = as before. slope as in ground(). */
  function skin(mx, mz, slope) { mx = wrap(mx);
    const f = kindAt(mx, mz); if (!f.kind) return undefined; const P = pointOf(mx, mz), q = hash(Math.floor(mx), Math.floor(mz), 470);
    if (f.kind === "dune" && f.w > 0.25 && slope < 4) { const low = fbm(P, 1 / 9, 2, 471); if (f.kind === "dune" && env.dark(...env.latLonOf(mx, mz)) > 0) return slope < 1 && low > 0.56 ? { surf: "tuff", under: "brown_terracotta" } : { surf: "brown_terracotta", under: "brown_terracotta" };   // dark sand on the dark lands
      return slope < 1 && low > 0.56 ? { surf: q < 0.5 ? "gravel" : "tuff", under: "brown_terracotta" } : { surf: "red_sand", under: "red_sandstone" }; }
    if (f.kind === "dry") {
      if (wet(P, f.w) >= 1) return { surf: cells(mx, mz, 8, 472)[2] < 0.9 ? "brown_terracotta" : fbm(P, 1 / 14, 2, 474) > 0.6 ? "smooth_sandstone" : "white_terracotta", under: "white_terracotta" };
      if (river(P, f.w) < 0.8 && slope < 3) { const n = fbm(P, 1 / 7, 2, 473); return { surf: n > 0.62 ? "gravel" : n > 0.52 ? "tuff" : n < 0.36 ? "smooth_sandstone" : "hardened_clay", under: "hardened_clay" }; }
    }
    if (f.kind === "bad" && f.w > 0.4 && slope >= 1) return {};                          // bare rock: the layers show
    if (f.kind === "broken" && f.w > 0.4 && slope >= 2) return {};
    return undefined;
  }
  // ---- what stands over the ground: caps of the towers, arches, boulders. put(i, y, k, block), rock(mx, y, mz) = the layer there
  function furnish(mx0, mz0, heightAt, rock, put) {
    const set = (x, y, z, id) => { const i = x - mx0, k = z - mz0; if (i >= 0 && i < 16 && k >= 0 && k < 16) put(i, y, k, id); };
    for (let a = Math.floor((mx0 - 6) / TOWER); a <= Math.floor((mx0 + 22) / TOWER); a++) for (let b = Math.floor((mz0 - 6) / TOWER); b <= Math.floor((mz0 + 22) / TOWER); b++) {
      const t = tower(a, b); if (!t) continue; const top = heightAt(t[0], t[1]), r = t[2] + 1.3;
      for (let x = Math.floor(t[0] - r); x <= t[0] + r; x++) for (let z = Math.floor(t[1] - r); z <= t[1] + r; z++) { const d = Math.hypot(x + 0.5 - t[0], z + 0.5 - t[1]); for (let y = -1; y <= 2; y++) if (d < r - (y === 2 ? 1.4 : y === -1 ? 0.8 : 0)) set(x, top + y, z, y < 1 ? "smooth_basalt" : "brown_terracotta"); }
    }
    for (let a = Math.floor((mx0 - 30) / ARCH); a <= Math.floor((mx0 + 46) / ARCH); a++) for (let b = Math.floor((mz0 - 30) / ARCH); b <= Math.floor((mz0 + 46) / ARCH); b++) {
      const wa = wrap(a * ARCH) / ARCH; for (let n = 0; n < 6; n++) {
        const x = (a + hash(wa, b, 480 + n)) * ARCH, z = (b + hash(wa, b, 490 + n)) * ARCH, k = kindAt(wrap(x), z); if (k.kind !== "bad" || k.w < 0.7 || gully(pointOf(wrap(x), z)) < 18) continue;
        const turn = hash(wa, b, 500) * 3.14, R = 11 + 6 * hash(wa, b, 501), c = Math.cos(turn), s = Math.sin(turn), foot = heightAt(x, z) - 2; if (x + R + 5 < mx0 || x - R - 5 > mx0 + 16 || z + R + 5 < mz0 || z - R - 5 > mz0 + 16) break;
        for (let i = 0; i < 16; i++) for (let q = 0; q < 16; q++) { const dx = mx0 + i + 0.5 - x, dz = mz0 + q + 0.5 - z, u = dx * c + dz * s, v = -dx * s + dz * c; if (Math.abs(u) > R + 4 || Math.abs(v) > 3.4) continue; for (let y = 0; y < R * 1.35 + 5; y++) { const d = Math.hypot(u, y / 1.3) - R; if (Math.abs(d) < 2.1 + 0.9 * Math.abs(u) / R - Math.abs(v) * 0.35) put(i, foot + y, q, rock(mx0 + i, foot + y, mz0 + q)); } }
        break;
      }
    }
    const B = 16; for (let a = Math.floor((mx0 - 4) / B); a <= Math.floor((mx0 + 19) / B); a++) for (let b = Math.floor((mz0 - 4) / B); b <= Math.floor((mz0 + 19) / B); b++) {
      const wa = wrap(a * B) / B, x = (a + 0.15 + 0.7 * hash(wa, b, 510)) * B, z = (b + 0.15 + 0.7 * hash(wa, b, 511)) * B, k = kindAt(wrap(x), z).kind;
      if (hash(wa, b, 512) > { broken: 0.6, slide: 0.75, bad: 0.2, dune: 0.12, dry: 0.2 }[k] || !k) continue;
      const r = 1 + 1.7 * hash(wa, b, 513) ** 2, top = heightAt(x, z), id = k === "dune" || k === "dry" ? "smooth_basalt" : rock(Math.floor(x), top + 7, Math.floor(z));
      for (let i = Math.floor(x - r); i <= x + r; i++) for (let j = Math.floor(z - r); j <= z + r; j++) for (let y = 0; y <= r + 1; y++) if (Math.hypot(i + 0.5 - x, (y - r * 0.4) * 1.1, j + 0.5 - z) <= r) set(i, top + 1 + y, j, id);
    }
  }
  return { kindAt, shape, skin, furnish };
}
