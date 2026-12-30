// THE SCENERY OF THE SAFARI'S ROOMS (T38, built 2026-12-30). Pure: no game. A room is 48 x 48 and 20 high; a = along its glass front from the west wall, d = steps in from the glass, y = above its floor.
// A new ecosystem: one entry in ECOSYSTEMS (zoo_safari.js) and one here under the same key: { sky, ground(a, d), dress(tools) }. ground() is what the animals stand on, so it is also asked for their places.
// Rules: the gate is at a 23, so a 21 to 26 stays level for the first steps; no step in the ground higher than 1 on the way in; tools.busy(a, d, r) says where an animal starts, keep off.
const hash = (a, d, s) => { let h = Math.imul(a, 374761393) ^ Math.imul(d, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
function soft(a, d, size, s) { a /= size; d /= size; const i = Math.floor(a), j = Math.floor(d), u = a - i, v = d - j, p = u * u * (3 - 2 * u), q = v * v * (3 - 2 * v), m = hash(i, j, s), n = hash(i + 1, j, s), o = hash(i, j + 1, s), r = hash(i + 1, j + 1, s); return m + (n - m) * p + (o - m) * q + (m - n - o + r) * p * q; }
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), sm = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
/** 0 at the gate, 1 a few steps further: keeps the way in level. */
const open = (a, d) => sm((Math.max(d - 1, (Math.abs(a - 23.5) - 3) * 1.1)) / 7);
/** The ground rises slowly from the glass, so that one looks over it: how high it may be at a distance. */
const low = (h, d, step = 6) => Math.min(h, Math.floor((d + 1) / step));
const leaf = (t) => `${t}_leaves ["persistent_bit"=true]`, CHAIN = "iron_chain";
const pick = (list, r) => list[Math.min(list.length - 1, (r * list.length) | 0)];

const river = (a) => 25 + 5 * Math.sin(a / 8) + 2 * Math.sin(a / 3.4);
export const SCENES = {
  // the valley of the great claws: a river, tree ferns and giant redwoods, mountains painted behind
  valley: {
    sky: [[1, 4, "green_terracotta"], [5, 9, "light_blue_concrete"], [10, 20, "light_blue_concrete"]], far: { type: "cyan_terracotta", snow: "white_concrete", high: 9 },
    ground(a, d) {
      const r = Math.abs(d - river(a)), n = soft(a, d, 9, 1), back = sm((d - 34) / 12) * 4;
      if (r < 3.4) return { h: r < 2 ? 0 : 1, wet: 2, skin: r < 2 ? "gravel" : "clay" };
      const h = Math.round((2 + sm((r - 3.4) / 5) * (1 + n * 2) + back) * open(a, d) * 0.999); return { h: r < 9 ? Math.max(2, low(h, d)) : low(h, d), skin: r < 4.6 ? "mud" : n > 0.66 ? "podzol" : n < 0.3 ? "moss_block" : "grass_block", body: "dirt" };
    },
    dress(t) {
      for (const [a, d, h] of [[5, 38, 17], [14, 42, 18], [31, 40, 17], [41, 43, 18], [43, 13, 16], [4, 12, 17], [23, 45, 18]]) { const y = t.h(a, d); if (t.busy(a, d, 4)) continue; t.at(a, d, a + 1, d + 1, y, h, "spruce_log"); t.at(a - 1, d, a + 2, d + 1, y, y + 1, "spruce_log"); t.at(a, d - 1, a + 1, d + 2, y, y + 1, "spruce_log"); for (let k = 7; k <= h + 1; k++) { const w = Math.max(k > h ? 0 : 1, Math.round((h + 3 - k) * 0.3) + (k % 3 ? 0 : 1)); t.air(a - w, d - w + 1, a + 1 + w, d + w, k, k, leaf("spruce")); t.air(a - w + 1, d - w, a + w, d + 1 + w, k, k, leaf("spruce")); } }
      for (let i = 0; i < 26; i++) { const a = 2 + ((hash(i, 1, 5) * 44) | 0), d = 6 + ((hash(i, 2, 5) * 39) | 0), g = t.g(a, d); if (g.wet || t.busy(a, d, 3) || (Math.abs(a - 23) < 4 && d < 12) || !t.clear(a, d)) continue; const y = g.h; if (i % 3) { t.air(a, d, a, d, y + 1, y + 1, hash(i, 3, 5) < 0.6 ? "large_fern" : "fern"); continue; } const h = 3 + (i % 4); t.at(a, d, a, d, y + 1, y + h, "jungle_log"); for (const [p, q] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { t.air(a + Math.min(0, 3 * p), d + Math.min(0, 3 * q), a + Math.max(0, 3 * p), d + Math.max(0, 3 * q), y + h + 1, y + h + 1, leaf("jungle")); t.air(a + 3 * p, d + 3 * q, a + 3 * p, d + 3 * q, y + h, y + h, leaf("jungle")); } }
      // a fallen trunk over the river to cross by, a nest with eggs, stones in the ford
      for (let d = 17; d <= 33; d++) t.at(34, d, 35, d, 4, 4, 'spruce_log ["pillar_axis"="z"]'); for (const d of [16, 34]) { const y = t.h(34, d); for (let k = y + 1; k <= 3; k++) t.at(34, d, 35, d, k, k, "spruce_log"); if (y < 3) t.at(34, d + (d < 20 ? -1 : 1), 35, d + (d < 20 ? -1 : 1), y + 1, 2, "dirt"); }
      const y = t.h(9, 14); t.at(7, 12, 11, 16, y, y, "coarse_dirt"); for (const [a, d] of [[8, 12], [10, 12], [7, 13], [11, 14], [8, 16], [10, 16], [7, 15]]) t.at(a, d, a, d, y + 1, y + 1, "dirt_with_roots"); for (const [a, d] of [[9, 14], [9, 13], [10, 14]]) t.at(a, d, a, d, y + 1, y + 1, "bone_block");
      for (const a of [11, 27]) for (const k of [-2, 0, 2]) t.at(a + (k === 0 ? 1 : 0), Math.round(river(a)) + k, a + 1 + (k === 0 ? 1 : 0), Math.round(river(a)) + k, 1, 2, "mossy_cobblestone");
    },
  },
  // the old sea: a room full of water, and a glass tunnel through the middle of it with a dome at its end
  sea: {
    water: 17, sky: [[1, 7, "blue_concrete"], [8, 14, "light_blue_terracotta"], [15, 20, "light_blue_concrete"]],
    ground(a, d) { const mid = Math.min(Math.abs(a - 23) - 3, 99), dome = Math.hypot(a - 23, d - 34) - 7.5, keep = d < 30 ? Math.min(mid, dome) : dome, n = soft(a, d, 10, 2); if (keep <= 0) return { h: 0, skin: "smooth_quartz" }; return { h: Math.round(clamp(keep / 3, 0, 1) * (1 + n * 5)), skin: n > 0.7 ? "gravel" : n < 0.25 ? "clay" : "sand", body: "sandstone" }; },
    dress(t) {
      const W = 17; t.at(0, 0, 47, 47, 18, 18, "light_blue_stained_glass"); for (let a = 2; a < 47; a += 4) for (let d = 1; d < 47; d += 4) { t.at(a, d, a, d, 19, 19, "sea_lantern"); const y = t.h(a, d); if (Math.abs(a - 23) > 3 && Math.hypot(a - 23, d - 34) > 8) t.at(a, d, a, d, y, y, "sea_lantern"); }
      // rock and reef
      const CORAL = ["brain_coral_block", "tube_coral_block", "fire_coral_block", "horn_coral_block", "bubble_coral_block"];
      for (const [a, d, r, h] of [[6, 8, 4, 9], [40, 10, 5, 7], [8, 38, 5, 12], [41, 40, 4, 10], [38, 26, 3, 5], [9, 22, 3, 4]]) for (let y = 1; y <= h; y++) { const w = Math.round(r * (1 - (y / (h + 2)) ** 2) + (hash(a, y, 3) - 0.5)); for (let q = -w; q <= w; q++) { const e = Math.round(Math.sqrt(Math.max(0, w * w - q * q)) - 0.3); t.at(clamp(a - e, 0, 47), clamp(d + q, 0, 47), clamp(a + e, 0, 47), clamp(d + q, 0, 47), y, y, y > h - 2 || hash(q, y, a) < 0.3 ? pick(CORAL, hash(q, y, a + 1)) : hash(y, q, 9) < 0.5 ? "stone" : "prismarine"); } }
      t.at(29, 6, 31, 14, 5, 6, "stone"); t.at(30, 5, 32, 7, 1, 6, "stone"); t.at(29, 13, 31, 15, 1, 6, "stone");                                    // an arch to swim under
      for (let i = 0; i < 60; i++) { const a = 1 + ((hash(i, 1, 6) * 46) | 0), d = 1 + ((hash(i, 2, 6) * 46) | 0), g = t.g(a, d); if (g.h < 1 || t.busy(a, d, 2) || !t.clear(a, d) || (a % 4 === 2 && d % 4 === 1)) continue; if (i % 3) t.at(a, d, a, d, g.h + 1, g.h + 2 + ((hash(i, 3, 6) * 6) | 0), "kelp"); else t.at(a, d, a, d, g.h + 1, g.h + 1, "seagrass"); }
      for (let k = 0; k < 6; k++) t.at(33 + k, 32 - (k % 2), 33 + k, 32 - (k % 2), t.h(33 + k, 32 - (k % 2)) + 1, t.h(33 + k, 32 - (k % 2)) + 1, "bone_block");      // something that sank
      for (let i = 0; i < 46; i++) { const a = 2 + ((hash(i, 1, 16) * 43) | 0), d = 2 + ((hash(i, 2, 16) * 43) | 0), y = 7 + ((hash(i, 3, 16) * 8) | 0); if (t.busy(a, d, 2) || Math.abs(a - 23) < 4 || Math.hypot(a - 23, d - 34) < 10) continue; t.at(a, d, a, d, y, y, "pearlescent_froglight"); t.at(a - 1, d, a + 1, d, y + 1, y + 1, "pink_stained_glass"); t.at(a, d - 1, a, d + 1, y + 1, y + 1, "pink_stained_glass"); }      // jellyfish, which are its lamps
      // the tunnel and the dome; last, so that they are whole
      t.at(21, 0, 25, 28, 0, 4, "glass"); t.at(22, 0, 24, 28, 1, 3, "air"); t.at(22, 0, 24, 28, 0, 0, "smooth_quartz"); for (let d = 3; d < 28; d += 6) { t.at(23, d, 23, d, 0, 0, "sea_lantern"); t.at(21, d + 3, 25, d + 3, 4, 4, "deepslate_tiles"); for (const a of [21, 25]) t.at(a, d + 3, a, d + 3, 0, 4, "deepslate_tiles"); }
      for (let y = 0; y <= 8; y++) for (let q = -7; q <= 7; q++) { const o = Math.sqrt(Math.max(0, 56 - y * y * 0.9 - q * q)), i = Math.sqrt(Math.max(0, 40 - y * y * 0.9 - q * q)); if (o > 0.4) t.at(23 - Math.round(o), 34 + q, 23 + Math.round(o), 34 + q, y, y, y ? "glass" : "smooth_quartz"); if (y && i > 0.4) t.at(23 - Math.round(i), 34 + q, 23 + Math.round(i), 34 + q, y, y, "air"); }
      t.at(22, 26, 24, 29, 1, 3, "air"); t.at(23, 34, 23, 34, 0, 0, "sea_lantern"); for (const [a, d] of [[20, 34], [26, 34], [23, 37]]) t.at(a, d, a, d, 1, 1, 'spruce_stairs ["weirdo_direction"=0,"upside_down_bit"=false]'); void W;
    },
  },
  // the dry night: dunes and red rock under a painted moon, for those who hunt after dark
  night: {
    sky: [[1, 5, "gray_terracotta"], [6, 11, "blue_terracotta"], [12, 20, "black_concrete"]], stars: 0.03, moon: [33, 14, 3], dim: true,
    ground(a, d) { const n = soft(a, d, 11, 3), dune = Math.abs(((a * 0.8 + d * 0.6 + n * 14) % 16) - 8) / 8, h = low(Math.round((dune * 3 + n * 2.6) * open(a, d)), d, 5); return { h, skin: n > 0.74 ? "red_sand" : hash(a >> 1, d >> 1, 7) < 0.05 ? "coarse_dirt" : "sand", body: "sandstone" }; },
    dress(t) {
      for (const [a, d, r, h] of [[8, 36, 6, 11], [38, 38, 7, 8], [41, 14, 4, 6], [5, 15, 3, 7]]) for (let y = 0; y <= h; y++) { const w = r * (y < h * 0.7 ? 1 - y * 0.03 : 0.72) + (hash(y, a, 8) - 0.5); for (let q = -Math.ceil(w); q <= w; q++) { const e = Math.round(Math.sqrt(Math.max(0, w * w - q * q)) + hash(q >> 1, y >> 1, a) * 1.2); t.at(clamp(a - e, 0, 47), clamp(d + q, 0, 47), clamp(a + e, 0, 47), clamp(d + q, 0, 47), y, y, ["red_sandstone", "orange_terracotta", "red_sandstone", "brown_terracotta", "smooth_red_sandstone"][(y + (a & 3)) % 5]); } }
      for (const [a, d, w] of [[8, 29, 2], [36, 30, 2]]) { const y = t.h(a, d); t.at(a - w, d, a + w, d + 6, y + 1, y + 3, "air"); t.at(a - w, d, a + w, d + 6, y, y, "sand"); t.at(a, d + 6, a, d + 6, y + 3, y + 3, "shroomlight"); }      // two dens
      for (let i = 0; i < 5; i++) { const d = 16 + i * 3, y = t.h(22, d), s = 4 - Math.abs(i - 2); if (t.busy(20, d, 2) || t.busy(24, d, 2)) continue; for (const e of [-1, 1]) { t.at(23 + e * 3, d, 23 + e * 3, d, Math.min(y, t.h(23 + e * 3, d)), y + s, "bone_block"); t.at(23 + Math.min(e, e * 2), d, 23 + Math.max(e, e * 2), d, y + s + 1, y + s + 1, 'bone_block ["pillar_axis"="x"]'); } }      // the ribs of something large, to walk through
      for (let i = 0; i < 34; i++) { const a = 1 + ((hash(i, 1, 9) * 46) | 0), d = 5 + ((hash(i, 2, 9) * 41) | 0), g = t.g(a, d); if (t.busy(a, d, 2) || !t.clear(a, d) || (Math.abs(a - 23) < 5 && d < 30)) continue; if (i % 4 === 0) { t.sand(a, d); t.at(a, d, a, d, g.h + 1, g.h + 2 + (i % 3), "cactus"); } else t.air(a, d, a, d, g.h + 1, g.h + 1, "deadbush"); }
    },
  },
  // the undergrowth: the wood floor as its small hunters see it, grass like towers, a rotten log to walk through
  undergrowth: {
    sky: [[1, 8, "green_concrete"], [9, 14, "green_terracotta"], [15, 20, "lime_terracotta"]], dim: true,
    ground(a, d) { const n = soft(a, d, 8, 4), pool = Math.hypot((a - 37) / 6, (d - 13) / 5); if (pool < 1) return { h: pool < 0.6 ? 0 : 1, wet: 1, skin: "mud" }; const h = Math.round((n * 3.4 + sm((d - 36) / 10) * 2) * open(a, d) * sm((pool - 1) * 2 + 0.4)); return { h: Math.max(low(h, d), pool < 1.35 ? 1 : 0), skin: n > 0.62 ? "podzol" : n < 0.32 ? "moss_block" : hash(a >> 1, d >> 1, 10) < 0.2 ? "dirt_with_roots" : "grass_block", body: "dirt" }; },
    dress(t) {
      // the hollow log, lying across: outer radius 5, inner 3.4
      for (let a = 4; a <= 30; a++) { const c = 30 + Math.round(Math.sin(a / 9) * 1.5), base = 4; for (let q = -5; q <= 5; q++) for (let y = 0; y <= 10; y++) { const r = Math.hypot(q, y - base); if (r > 5.2 || (r > 4.6 && hash(a, q, y) < 0.35) || (y > 7 && a > 14 && a < 20)) continue; if (r > 3.4) t.at(a, c + q, a, c + q, y, y, hash(a >> 1, q, y) < 0.18 ? "moss_block" : r > 4.3 ? 'dark_oak_log ["pillar_axis"="x"]' : 'stripped_dark_oak_log ["pillar_axis"="x"]'); else if (y > 0) t.at(a, c + q, a, c + q, y, y, y === 1 ? "podzol" : "air"); } }
      for (const a of [10, 25]) t.at(a, 30, a, 30, 6, 6, "shroomlight");
      for (const [a, d, h, cap, w] of [[40, 34, 11, "red_mushroom_block", 4], [34, 41, 7, "brown_mushroom_block", 4], [5, 15, 8, "red_mushroom_block", 3], [44, 24, 6, "brown_mushroom_block", 3], [13, 42, 9, "brown_mushroom_block", 5]]) { if (t.busy(a, d, 2)) continue; const y = t.h(a, d); t.at(a, d, a, d, y, y + h - 1, "mushroom_stem"); t.air(a - w, d - w + 1, a + w, d + w - 1, y + h, y + h, cap); t.air(a - w + 1, d - w, a + w - 1, d + w, y + h, y + h, cap); if (cap[0] === "r") { t.air(a - w + 1, d - w + 1, a + w - 1, d + w - 1, y + h + 1, y + h + 1, cap); t.air(a - w, d - w + 1, a - w, d + w - 1, y + h - 1, y + h - 1, cap); t.air(a + w, d - w + 1, a + w, d + w - 1, y + h - 1, y + h - 1, cap); } }
      for (let i = 0; i < 70; i++) { const a = 1 + ((hash(i, 1, 11) * 46) | 0), d = 4 + ((hash(i, 2, 11) * 42) | 0), g = t.g(a, d); if (g.wet || t.busy(a, d, 2) || !t.clear(a, d) || (Math.abs(a - 23) < 4 && d < 24)) continue; const h = 4 + ((hash(i, 3, 11) * 11) | 0), lean = hash(i, 4, 11) < 0.5 ? 1 : -1; if (i % 3 === 0) { for (let y = 1; y <= h; y++) t.air(a + (y > h * 0.7 ? lean : 0), d, a + (y > h * 0.7 ? lean : 0), d, g.h + y, g.h + y, y % 4 === 3 ? "lime_concrete" : "green_concrete"); t.air(a + 2 * lean, d, a + 2 * lean, d, g.h + h, g.h + h, "lime_concrete"); } else t.air(a, d, a, d, g.h + 1, g.h + 1, i % 3 === 1 ? "fern" : "short_grass"); }      // blades of grass
      for (let i = 0; i < 9; i++) { const a = 4 + ((hash(i, 5, 11) * 38) | 0), d = 8 + ((hash(i, 6, 11) * 36) | 0); t.air(a, d, a + 3, d + 1, t.h(a, d) + 1, t.h(a, d) + 1, i % 2 ? leaf("dark_oak") : "orange_terracotta"); }      // fallen leaves, larger than their hunters
    },
  },
  // the cliffs: sea, a beach with a wreck, a sheer wall with ledges for nests
  cliffs: {
    sky: [[1, 3, "blue_concrete"], [4, 12, "light_blue_concrete"], [13, 20, "light_blue_concrete"]], clouds: true, sun: [10, 15, 2],
    ground(a, d) { const wall = a - 31 - soft(d, 3, 7, 5) * 5 - (d < 9 ? (9 - d) * 1.6 : 0), n = soft(a, d, 8, 6); if (wall > 0) return { h: Math.round(clamp(Math.floor(wall / 3.2) * 4 + 5 + (n - 0.5) * 2, 4, 15)), skin: n > 0.45 ? "grass_block" : "stone", body: hash(a >> 2, d >> 2, 12) < 0.25 ? "andesite" : "stone" }; const sea = 13 + (d - 24) * 0.12 + n * 6 - a; if (sea > 0 && d > 15) return { h: sea > 4 ? 0 : 1, wet: 3, skin: sea > 4 ? "gravel" : "sand" }; if (wall > -3 && d < 9) return { h: low(3, d, 3), skin: "sand", body: "sandstone" }; const h = Math.round((3 + Math.min(2, Math.max(0, -sea) * 0.2)) * open(a, d)); return { h: sea > -3 && d > 13 ? 3 : low(h, d, 5), skin: n > 0.72 ? "gravel" : "sand", body: "sandstone" }; },
    dress(t) {
      for (const [a, d] of [[36, 10], [40, 22], [35, 33], [43, 40], [38, 44], [44, 14]]) { const y = t.h(a, d); if (t.busy(a, d, 1)) continue; t.at(a - 1, d - 1, a + 1, d + 1, y + 1, y + 1, "hay_block"); t.air(a, d, a, d, y + 1, y + 1, "air"); t.at(a, d, a, d, y, y, "hay_block"); }
      for (const [a, d, h] of [[6, 36, 11], [4, 20, 6], [11, 43, 5]]) for (let y = 0; y <= h; y++) { const w = Math.max(0, Math.round(2.4 * (1 - y / (h + 3)) + hash(y, a, 13))); t.at(clamp(a - w, 0, 47), clamp(d - w, 0, 47), clamp(a + w, 0, 47), clamp(d + w, 0, 47), y, y, y > h - 1 ? "grass_block" : y < 4 ? "mossy_cobblestone" : "stone"); }
      // the wreck: keel, ribs, planks that are left, a mast
      for (let d = 26; d <= 39; d++) { const y = t.h(20, d); t.at(20, d, 20, d, y + 1, y + 1, 'spruce_log ["pillar_axis"="z"]'); if (d % 3 === 0) for (const s of [-1, 1]) { t.at(20 + s, d, 20 + s, d, y + 1, y + 1, "spruce_log"); t.at(20 + 2 * s, d, 20 + 2 * s, d, y + 1, y + 3 + (s > 0 ? 1 : 0), "spruce_log"); } else if (d < 35) t.at(18, d, 18, d, y + 1, y + 1 + (d % 2), "spruce_planks"); } if (!t.busy(20, 31, 1)) t.at(20, 31, 20, 31, t.h(20, 31) + 2, t.h(20, 31) + 9, "stripped_spruce_log"); t.at(17, 31, 23, 31, t.h(20, 31) + 8, t.h(20, 31) + 8, 'stripped_spruce_log ["pillar_axis"="x"]'); t.at(18, 30, 19, 30, t.h(18, 30) + 1, t.h(18, 30) + 1, "barrel");
      for (let i = 0; i < 22; i++) { const a = 14 + ((hash(i, 1, 14) * 32) | 0), d = 7 + ((hash(i, 2, 14) * 39) | 0), g = t.g(a, d); if (g.wet || g.skin !== "grass_block" || t.busy(a, d, 1) || !t.clear(a, d)) continue; t.air(a, d, a, d, g.h + 1, g.h + 1, i % 2 ? "short_grass" : "oxeye_daisy"); }
    },
  },
  // the old wood: trunks up to the roof, for those who climb and glide from one to the next
  wood: {
    sky: [[1, 6, "green_terracotta"], [7, 13, "lime_terracotta"], [14, 20, "light_blue_concrete"]],
    ground(a, d) { const n = soft(a, d, 9, 7), brook = Math.abs(a - 12 - 4 * Math.sin(d / 7)); if (brook < 1.6 && d > 14) return { h: 1, wet: 2, skin: "gravel" }; const h = Math.round((2 + n * 3 + sm((d - 30) / 14) * 2) * open(a, d)); return { h: brook < 4 && d > 11 ? clamp(h, 2, 3) : low(h, d), skin: n > 0.55 ? "podzol" : n < 0.28 ? "moss_block" : "grass_block", body: "dirt" }; },
    dress(t) {
      for (const [a, d, k, w] of [[5, 13, "oak", 2], [18, 20, "dark_oak", 2], [31, 14, "oak", 2], [41, 22, "dark_oak", 2], [6, 32, "dark_oak", 2], [22, 36, "oak", 3], [36, 36, "dark_oak", 2], [43, 43, "oak", 2], [14, 44, "oak", 2], [43, 7, "oak", 1]]) {
        if (t.busy(a, d, 2)) continue; const y = t.h(a, d), top = 17; t.at(a, d, a + w - 1, d + w - 1, 0, top, `${k}_log`); for (const [p, q] of [[-1, 0], [w, w - 1], [0, w], [w - 1, -1]]) t.at(clamp(a + p, 0, 47), clamp(d + q, 0, 47), clamp(a + p, 0, 47), clamp(d + q, 0, 47), Math.min(y, t.h(clamp(a + p, 0, 47), clamp(d + q, 0, 47))), y + 1 + (hash(a, p, q) * 2 | 0), `${k}_log`);
        t.air(a - 4, d - 3, a + w + 3, d + w + 2, 16, 18, leaf(k)); t.air(a - 3, d - 4, a + w + 2, d + w + 3, 16, 18, leaf(k)); t.air(a - 2, d - 2, a + w + 1, d + w + 1, 19, 19, leaf(k));
        const [p, q] = [[1, 0], [-1, 0], [0, 1], [0, -1]][(a + d) & 3]; for (const [yy, s] of [[9, 1], [12, -1]]) { const x0 = p ? (p * s > 0 ? a + w : a - 4) : a, z0 = q ? (q * s > 0 ? d + w : d - 4) : d; t.air(x0, z0, x0 + (p ? 3 : 0), z0 + (q ? 3 : 0), yy, yy, `${k}_log ["pillar_axis"="${p ? "x" : "z"}"]`); t.air(x0 + (p * s > 0 ? 2 : p ? -1 : -1), z0 + (q * s > 0 ? 2 : q ? -1 : -1), x0 + (p * s > 0 ? 4 : p ? 1 : 1), z0 + (q * s > 0 ? 4 : q ? 1 : 1), yy + 1, yy + 1, leaf(k)); }      // a bough to land on
      }
      for (let i = 0; i < 60; i++) { const a = 1 + ((hash(i, 1, 15) * 46) | 0), d = 5 + ((hash(i, 2, 15) * 41) | 0), g = t.g(a, d); if (g.wet || t.busy(a, d, 1) || !t.clear(a, d) || (Math.abs(a - 23) < 3 && d < 16)) continue; t.air(a, d, a, d, g.h + 1, g.h + 1, ["fern", "short_grass", "brown_mushroom", "fern", "large_fern"][i % 5]); }
      t.at(27, 26, 27, 32, t.h(27, 29) + 1, t.h(27, 29) + 1, 'oak_log ["pillar_axis"="z"]'); t.at(28, 28, 28, 28, t.h(28, 28) + 1, t.h(28, 28) + 2, "mossy_cobblestone");
    },
  },
};
/** Draws one scene. put(a, d, a2, d2, y0, y1, type) writes into the room; spots are the animals' places [a, d]. */
export function scene(key, put, spots) {
  const S = SCENES[key], G = []; for (let d = 0; d < 48; d++) for (let a = 0; a < 48; a++) G.push(S.ground(a, d)); const g = (a, d) => G[clamp(d, 0, 47) * 48 + clamp(a, 0, 47)], taken = new Uint8Array(48 * 48);
  // sky on all four walls, with what is painted on it
  const wall = (y0, y1, t) => { put(0, 47, 47, 47, y0, y1, t); put(0, 0, 0, 47, y0, y1, t); put(47, 0, 47, 47, y0, y1, t); put(0, -1, 47, -1, Math.max(y0, 6), Math.max(y1, 6), t); };
  // the ground, in boxes of like columns
  const boxes = (of, write) => { const seen = new Uint8Array(48 * 48); for (let d = 0; d < 48; d++) for (let a = 0; a < 48; a++) { if (seen[d * 48 + a]) continue; const k = of(a, d); if (k === undefined) continue; let a2 = a; while (a2 < 47 && !seen[d * 48 + a2 + 1] && of(a2 + 1, d) === k) a2++; let d2 = d; more: while (d2 < 47) { for (let i = a; i <= a2; i++) if (seen[(d2 + 1) * 48 + i] || of(i, d2 + 1) !== k) break more; d2++; } for (let i = d; i <= d2; i++) seen.fill(1, i * 48 + a, i * 48 + a2 + 1); write(k, a, d, a2, d2); } };
  boxes((a, d) => { const c = g(a, d); return c.h > 0 ? c.h + "|" + (c.body ?? c.skin) : undefined; }, (k, a, d, a2, d2) => { const [h, t] = k.split("|"); put(a, d, a2, d2, 0, +h - 1, t); });
  boxes((a, d) => { const c = g(a, d); return c.h + "|" + c.skin; }, (k, a, d, a2, d2) => { const [h, t] = k.split("|"); put(a, d, a2, d2, +h, +h, t); });
  if (S.water) boxes((a, d) => String(g(a, d).h), (k, a, d, a2, d2) => put(a, d, a2, d2, +k + 1, S.water, "water"));
  else boxes((a, d) => { const c = g(a, d); return c.wet > c.h ? c.h + "|" + c.wet : undefined; }, (k, a, d, a2, d2) => { const [h, w] = k.split("|"); put(a, d, a2, d2, +h + 1, +w, "water"); });
  for (const [y0, y1, t] of S.sky) wall(y0, y1, t);
  if (S.far) for (let a = 0; a < 48; a++) { const h = Math.round(S.far.high + 3.5 * Math.sin(a / 5) + 2 * Math.sin(a / 2.3)); put(a, 47, a, 47, 3, Math.max(3, h), S.far.type); if (h > S.far.high + 1) put(a, 47, a, 47, h, h, S.far.snow); }
  if (S.stars) for (let k = 0; k < 47; k++) for (let y = 12; y < 20; y++) for (const [i, a, d] of [[1, k, 47], [2, 0, k], [3, 47, k]]) if (hash(k, y, 20 + i) < S.stars) put(a, d, a, d, y, y, "white_concrete");
  for (const [spot, t] of [[S.moon, "white_concrete"], [S.sun, "shroomlight"]]) if (spot) for (let q = -spot[2]; q <= spot[2]; q++) { const e = Math.round(Math.sqrt(spot[2] ** 2 + 1 - q * q) - 0.2); put(spot[0] - e, 47, spot[0] + e, 47, spot[1] + q, spot[1] + q, t); }
  if (S.clouds) for (let i = 0; i < 9; i++) { const a = 4 + ((hash(i, 1, 30) * 36) | 0), y = 9 + ((hash(i, 2, 30) * 9) | 0), w = 3 + ((hash(i, 3, 30) * 5) | 0); if (i % 3 === 2) put(47, a, 47, Math.min(46, a + w), y, y, "white_concrete"); else put(a, 47, Math.min(46, a + w), 47, y, y, "white_concrete"); }
  const cl = (v) => clamp(v, 0, 47), firm = [], loose = [];         // leaves and plants first, then what is solid, so that no crown cuts a trunk
  S.dress({ g, h: (a, d) => { const c = g(a, d); return c.h; }, busy: (a, d, r) => spots.some(([x, z]) => Math.hypot(x - a, z - d) <= r + 0.7), clear: (a, d) => { const k = cl(d) * 48 + cl(a); if (taken[k]) return false; taken[k] = 1; return true; },
    at: (a, d, a2, d2, y0, y1, t) => { y0 = Math.max(0, y0); y1 = Math.min(19, y1); if (y0 > y1 || a > a2 || d > d2 || a > 47 || d > 47 || a2 < 0 || d2 < 0) return; for (let i = cl(d); i <= cl(d2); i++) for (let j = cl(a); j <= cl(a2); j++) taken[i * 48 + j] = 1; firm.push([cl(a), Math.max(0, d), cl(a2), Math.min(47, d2), Math.max(0, y0), Math.min(19, y1), t]); },
    air: (a, d, a2, d2, y0, y1, t) => { a = Math.max(1, a); d = Math.max(0, d); a2 = Math.min(46, a2); d2 = Math.min(46, d2); if (a > a2 || d > d2 || y0 > 19) return; let low = true; for (let i = d; i <= d2 && low; i++) for (let j = a; j <= a2; j++) if (g(j, i).h >= y0) { low = false; break; }
      if (low) return loose.push([a, d, a2, d2, y0, Math.min(19, y1), t]); for (let i = d; i <= d2; i++) for (let j = a; j <= a2; j++) { const y = Math.max(y0, g(j, i).h + 1); if (y <= Math.min(19, y1)) loose.push([j, i, j, i, y, Math.min(19, y1), t]); } },
    sand: (a, d) => put(a, d, a, d, g(a, d).h, g(a, d).h, "sand") });
  for (const o of loose) put(...o); for (const o of firm) put(...o);
}
