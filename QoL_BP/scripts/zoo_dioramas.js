// THE DIORAMAS OF THE MUSEUM (T39, his design 2026-12-30): "still models in action poses", "a small scene and every age, mixed. A humanoid or another animal may join". Pure: no game.
// An exhibit whose title stands here shows a frozen scene instead of living animals; those live in the safari. The first wing is the east (his answer: one wing first).
// A scene is written as the visitor sees it: x = left to right, v = steps in from the glass, y = above the floor; face 0 = looks at the visitor, 90 = to his right, -90 = to his left, 180 = away.
//   Large rooms are 15 wide, 13 deep, 9 high; the upper ones 11 wide, 11 deep, 6 high. Stay a step from walls and glass.
//   cast: [still, pose, age, coat, x, v, face, y above the ground]. Poses: make_stills.py. ground(x, v) = height of the ground (0 = the floor). dress(t): t.at(x, v, x2, v2, y0, y1, block) above the floor.
import { STILLS } from "./zoo_stills.js";
const hash = (a, b, s) => { let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const leaf = (t) => `${t}_leaves ["persistent_bit"=true]`;
const rise = (from, to, high) => (x, v) => Math.round(high * Math.max(0, Math.min(1, (v - from) / (to - from))));
/** A tree fern, a dead tree, a boulder: the small things every scene needs. */
const fernTree = (t, x, v, h, wood = "jungle") => { const y = t.g(x, v); t.at(x, v, x, v, y + 1, y + h, `${wood}_log`); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { t.soft(x + a, v + b, x + a, v + b, y + h + 1, y + h + 1, leaf(wood)); t.soft(x + 2 * a, v + 2 * b, x + 2 * a, v + 2 * b, y + h, y + h + 1, leaf(wood)); } t.soft(x, v, x, v, y + h + 1, y + h + 1, leaf(wood)); };
const rock = (t, x, v, r, h, kind = "stone") => { for (let y = 0; y < h; y++) { const w = Math.max(0, Math.round(r - y * r / h)); t.at(x - w, v, x + w, v, t.g(x, v) + 1 + y, t.g(x, v) + 1 + y, kind); t.at(x, v - w, x, v + w, t.g(x, v) + 1 + y, t.g(x, v) + 1 + y, y % 2 ? "andesite" : kind); } };
const strew = (t, n, seed, list) => { for (let i = 0; i < n; i++) { const x = (hash(i, 1, seed) * t.W) | 0, v = (hash(i, 2, seed) * t.D) | 0; t.plant(x, v, list[i % list.length]); } };

export const DIORAMAS = {
  // a mother between her young and a Maip that has come too close
  "Therizinosaurus": { sky: "dawn", far: "forest", skin: ["grass_block", "podzol", "moss_block"], ground: rise(6, 12, 2),
    cast: [["therizinosaurus", "threat", "adult", 0, 5, 6.5, 62, 0], ["therizinosaurus", "stand", "young", 1, 2.2, 8.4, 50, 0], ["therizinosaurus", "feed", "young", 0, 3.4, 10.4, 20, 0], ["therizinosaurus", "stand", "teen", 2, 2.2, 4.2, 74, 0], ["maip", "step", "teen", 0, 11.2, 4.4, -62, 0]],
    dress(t) { fernTree(t, 1, 11, 5); fernTree(t, 9, 11, 4); fernTree(t, 13, 9, 5); rock(t, 11, 9, 1, 2, "mossy_cobblestone"); t.at(6, 11, 9, 11, t.g(7, 11) + 1, t.g(7, 11) + 1, 'jungle_log ["pillar_axis"="x"]'); strew(t, 26, 1, ["fern", "short_grass", "fern", "short_grass", "brown_mushroom"]); } },
  // four ways to imagine the same animal, met at a watering place: one warns, one strikes, one combs, one feeds
  "Therizinosaurus designs": { sky: "evening", far: "mesa", skin: ["grass_block", "coarse_dirt", "grass_block"], ground: rise(7, 12, 1), pool: [7, 3.5, 3.2, 1.8],
    cast: [["look_therizinosaurus_canon", "warn", "adult", 0, 3.2, 5.6, 66, 0], ["look_therizinosaurus_condor", "attack", "adult", 0, 11.4, 5.6, -66, 0], ["look_therizinosaurus_cassowary", "comb", "adult", 0, 4.4, 10.2, -30, 0], ["look_therizinosaurus_crane", "soft", "adult", 0, 10.6, 9.8, 24, 0]],
    dress(t) { fernTree(t, 0, 11, 4, "acacia"); fernTree(t, 14, 11, 5, "acacia"); rock(t, 7, 11, 1, 2); strew(t, 20, 2, ["short_grass", "short_grass", "deadbush", "short_grass"]); } },
  // a catch: the grown one lifts a sea scorpion out of the river, the half-grown one wants its share, the small ones run in
  "Baryonyx": { sky: "day", far: "jungle", skin: ["moss_block", "mud", "grass_block"], ground: rise(8, 12, 2), stream: [2, 6.4],
    cast: [["baryonyx", "grab", "adult", 0, 5.6, 7.4, 46, 0], ["mixopterus", "caught", "adult", 0, 9.2, 3.8, -100, 0.4], ["baryonyx", "roar", "teen", 1, 11.8, 7.6, -58, 0], ["baryonyx", "step", "young", 2, 1.8, 10, 70, 0], ["baryonyx", "step", "young", 0, 3.6, 11, 60, 0]],
    dress(t) { fernTree(t, 13, 11, 5, "mangrove"); fernTree(t, 0, 11, 5, "mangrove"); t.at(12, 1, 13, 1, 1, 1, "mossy_cobblestone"); t.at(1, 6, 1, 6, 1, 1, "mossy_cobblestone"); strew(t, 24, 3, ["fern", "short_grass", "fern", "waterlily"]); } },
  // two readings of the river hunter: the runner of the drawings against the heavy one of the bones
  "Baryonyx designs": { sky: "storm", far: "forest", skin: ["mud", "grass_block", "gravel"], ground: rise(8, 12, 1), stream: [1, 4],
    cast: [["look_baryonyx_concept", "scream", "adult", 0, 4.2, 7.4, 60, 0], ["look_baryonyx_fossil_mix", "show", "adult", 0, 10, 7.4, -52, 0]],
    dress(t) { for (const x of [1, 13]) { const y = t.g(x, 11); t.at(x, 11, x, 11, y + 1, y + 6, "stripped_spruce_log"); t.at(x - 1, 11, x + 1, 11, y + 5, y + 5, 'stripped_spruce_log ["pillar_axis"="x"]'); } rock(t, 7, 11, 1, 2); t.at(6, 2, 7, 2, 1, 1, "bone_block"); strew(t, 14, 4, ["short_grass", "deadbush", "short_grass"]); } },
  // a quiet one: wading and calling in the reeds, a young one on the bank
  "Deinocheirus": { sky: "dawn", far: "forest", skin: ["mud", "moss_block", "grass_block"], ground: rise(9, 12, 2), stream: [0.5, 8],
    cast: [["deinocheirus", "call", "adult", 0, 5.4, 6.2, 44, -0.7], ["deinocheirus", "reach", "teen", 1, 11.6, 5, -40, -0.4], ["deinocheirus", "step", "young", 2, 9, 10.4, 30, 0], ["deinocheirus", "wade", "young", 0, 2, 10.2, 40, 0]],
    dress(t) { fernTree(t, 0, 12, 4, "mangrove"); fernTree(t, 13, 11, 5, "mangrove"); for (const [x, v] of [[1, 2], [8, 1], [13, 2], [10, 8], [3, 1], [7, 8]]) { t.at(x, v, x, v, 1, 2 + ((x * v) % 2), "bamboo_block"); } strew(t, 26, 5, ["waterlily", "fern", "short_grass", "waterlily"]); } },
  // a thief at the nest: the hen broods, the cock sees the shrew a moment too late
  "Gigantoraptor": { sky: "day", far: "dunes", skin: ["sand", "coarse_dirt", "red_sand"], ground: rise(8, 12, 1),
    cast: [["gigantoraptor", "brood", "adult", 1, 4.4, 7, 20, 0.6], ["gigantoraptor", "scream", "adult", 0, 10.3, 9, -46, 0], ["gigantoraptor", "step", "teen", 2, 2.2, 10.8, 30, 0], ["gigantoraptor", "step", "young", 0, 2.4, 3.4, 70, 0], ["shrew", "steal", "adult", 0, 9.4, 3.4, 96, 0]],
    dress(t) { for (let a = 0; a < 20; a++) { const x = Math.round(4 + Math.cos(a / 20 * 6.283) * 3), v = Math.round(7 + Math.sin(a / 20 * 6.283) * 2.6); t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + 1, "hay_block"); } for (const [x, v] of [[2, 6], [3, 5], [6, 6], [6, 8]]) t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + 1, "bone_block"); t.at(10, 3, 10, 3, 1, 1, "bone_block"); rock(t, 13, 4, 1, 2, "red_sandstone"); rock(t, 8, 11, 1, 3, "red_sandstone"); strew(t, 12, 6, ["deadbush"]); } },
  // two giants over one carcass
  "Saurophaganax": { sky: "evening", far: "mesa", skin: ["grass_block", "coarse_dirt", "podzol"], ground: rise(8, 12, 1),
    cast: [["saurophaganax", "roar", "adult", 0, 4.6, 8.2, 38, 0], ["saurophaganax", "bite", "teen", 1, 11, 6, -66, 0], ["saurophaganax", "step", "young", 2, 2, 11, 60, 0], ["saurophaganax", "step", "young", 0, 12.8, 10.6, -50, 0]],
    dress(t) { for (let x = 6; x <= 9; x++) { t.at(x, 5, x, 5, 1, 1, 'bone_block ["pillar_axis"="x"]'); if (x < 9) for (const v of [4, 6]) t.at(x, v, x, v, 1, x === 7 ? 3 : 2, "bone_block"); } t.at(6, 4, 6, 6, 1, 1, "red_terracotta"); t.at(10, 5, 10, 5, 1, 1, "bone_block"); fernTree(t, 0, 12, 4, "acacia"); fernTree(t, 14, 12, 5, "acacia"); strew(t, 20, 7, ["short_grass", "deadbush", "short_grass"]); } },
  // the pack at work: one in the air, one cutting off the way, the smallest far behind; a kangaroo who should not have come
  "Maip": { sky: "storm", far: "forest", skin: ["grass_block", "grass_block", "podzol"], ground: rise(8, 12, 1),
    cast: [["maip", "leap", "adult", 0, 5, 8.6, 40, 1.4], ["kangaroo", "flee", "adult", 0, 9.6, 5, 64, 0.8], ["maip", "run", "teen", 1, 12.6, 9.4, -28, 0], ["maip", "run", "young", 2, 2, 3.8, 66, 0], ["maip", "run", "young", 0, 2, 11, 60, 0]],
    dress(t) { fernTree(t, 8, 12, 5); rock(t, 13, 2, 1, 2); t.at(3, 5, 6, 5, 1, 1, 'oak_log ["pillar_axis"="x"]'); strew(t, 30, 8, ["short_grass", "fern", "short_grass", "short_grass"]); } },
  // night. An alien sleeps beside its lamp
  "Chupacabra": { sky: "night", far: "dunes", skin: ["sand", "red_sand", "coarse_dirt"], ground: rise(7, 10, 1),
    cast: [["chupacabra", "pounce", "adult", 0, 3.2, 5.4, 66, 1.3], ["alien_dome", "sleep", "adult", 0, 6.8, 3.2, -20, 0], ["alien_gun", "run", "adult", 0, 8.6, 4.4, 70, 0]],
    dress(t) { t.at(8, 2, 8, 2, 1, 1, "lantern"); t.at(1, 9, 1, 9, t.g(1, 9) + 1, t.g(1, 9) + 3, "cactus", "sand"); t.at(10, 9, 10, 9, t.g(10, 9) + 1, t.g(10, 9) + 2, "cactus", "sand"); strew(t, 8, 9, ["deadbush"]); } },
  // two males wrestling, a young one safe on a trunk
  "Komodo Dragon": { sky: "day", far: "jungle", skin: ["coarse_dirt", "grass_block", "podzol"], ground: rise(7, 10, 1),
    cast: [["komodo", "wrestle", "adult", 0, 4.3, 4.6, 86, 0], ["komodo", "wrestle", "adult", 0, 6.3, 4.6, -86, 0], ["komodo", "rest", "young", 0, 9, 7, -40, 1]],
    dress(t) { t.at(8, 7, 10, 7, t.g(9, 7) + 1, t.g(9, 7) + 1, 'jungle_log ["pillar_axis"="x"]'); fernTree(t, 1, 9, 3); strew(t, 18, 10, ["short_grass", "fern", "short_grass"]); } },
  // the frill goes up: an alien learns what it is for
  "Spitter": { sky: "dawn", far: "jungle", skin: ["moss_block", "grass_block", "podzol"], ground: rise(7, 10, 1),
    cast: [["spitter", "frill", "adult", 0, 3, 4.6, 70, 0], ["spitter", "run", "young", 0, 1.8, 7.6, 60, 0], ["alien_dome", "run", "adult", 0, 8, 4.8, 74, 0]],
    dress(t) { fernTree(t, 9, 9, 3); fernTree(t, 0, 9, 3); t.at(6, 3, 6, 3, 1, 1, "iron_trapdoor"); strew(t, 18, 11, ["fern", "short_grass", "brown_mushroom", "short_grass"]); } },
};
const TURN = { east: (u, v) => [u, v], west: (u, v) => [-u, -v], south: (u, v) => [-v, u], north: (u, v) => [v, -u] };
/** The still members of an exhibit: where and how each stands. front = the depth of its glass. */
export function cast(e, front) {
  const D = DIORAMAS[e.title]; if (!D) return undefined;
  const [ox, oz] = TURN[e.wing](0, e.side), at = seat(e, front);                         // into the room; to the visitor's right is (-oz, ox)
  return D.cast.map(([mob, pose, age, coat, x, v, face, up], i) => {
    const S = STILLS[mob], [wx, wz] = at(x, v), a = (face * Math.PI) / 180, dx = -ox * Math.cos(a) - oz * Math.sin(a), dz = -oz * Math.cos(a) + ox * Math.sin(a), h = heights(D)(Math.floor(x), Math.floor(v));
    return { id: "qol:still_" + mob, alive: "qol:" + mob, name: e.title.length > 20 ? mob : e.title, tag: `qolzoo_still_${e.wing}${e.floor}${e.side > 0 ? "b" : "a"}${e.u0}_${i}`, w: S.w, h: S.h, spot: { x: wx, z: wz }, y: e.y + 1 + h + up,
      still: { pose: S.poses.indexOf(pose), coat, age: S.ages.includes(age) ? age : undefined, yaw: Math.round((Math.atan2(-dx, dz) * 180) / Math.PI) } };
  });
}
const heights = (D) => (x, v) => Math.max(0, D.ground(x, v));
/** From the visitor's x, v to the world. seat: a point (x 0 = the inside of the left wall, v 0 = behind the glass). cell: a block. */
const index = (e, front) => { const [ox, oz] = TURN[e.wing](0, e.side), [ux, uz] = TURN[e.wing](1, 0), flip = ux * -oz + uz * ox < 0; return (x, v) => TURN[e.wing](flip ? e.u1 - 1 - x : e.u0 + 1 + x, e.side * (front + 1 + v)); };
export const seat = (e, front) => { const at = index(e, front); return (x, v) => at(x - 0.5, v - 0.5).map((k) => k + 0.5); };
export const cell = index;
const SKIES = { day: ["light_blue_concrete", "light_blue_concrete", "blue_concrete"], dawn: ["pink_terracotta", "light_blue_terracotta", "light_blue_concrete"], evening: ["orange_concrete", "orange_terracotta", "magenta_terracotta"], storm: ["light_gray_concrete", "cyan_terracotta", "gray_concrete"], night: ["blue_terracotta", "black_concrete", "black_concrete"] };
const FAR = { forest: ["green_concrete", "green_terracotta"], jungle: ["green_concrete", "lime_terracotta"], mesa: ["brown_terracotta", "red_terracotta"], dunes: ["yellow_terracotta", "brown_terracotta"], hills: ["cyan_terracotta", "gray_terracotta"], sea: ["blue_concrete", "light_blue_concrete"] };
/** A painted distance on the back wall: sky in three tones, two ranges behind one another. at(i, y0, y1, block), i = 0 .. n - 1. */
export function backdrop(at, n, high, sky, far, seed) {
  const S = SKIES[sky], [near, back] = FAR[far];
  for (let i = 0; i < n; i++) { const wob = (s, k) => Math.sin((i + seed * 3) / s + k); const t1 = Math.round(high * 0.45 + wob(3, 1) * 0.6), t2 = Math.round(high * 0.75 + wob(4, 2) * 0.6), h2 = Math.max(1, Math.round(high * 0.36 + wob(2.4, 0) * high * 0.13)), h1 = Math.max(1, Math.round(high * 0.2 + wob(1.7, 3) * high * 0.09));
    at(i, 1, t1, S[0]); if (t2 > t1) at(i, t1 + 1, t2, S[1]); if (high > t2) at(i, t2 + 1, high, S[2]); at(i, 1, h2, back); at(i, 1, h1, near); if (sky === "night" && hash(i, seed, 3) < 0.4) at(i, high - 1 - ((hash(i, seed, 4) * 3) | 0), high - 1 - ((hash(i, seed, 4) * 3) | 0), "white_concrete"); }
  if (sky === "evening" || sky === "night") { const m = 2 + ((hash(seed, 1, 5) * (n - 5)) | 0), y = Math.round(high * 0.62); at(m, y, y + 1, sky === "night" ? "white_concrete" : "yellow_concrete"); at(m + 1, y, y + 1, sky === "night" ? "white_concrete" : "yellow_concrete"); }
}
/** Ground, water and things of one scene. put(x, v, x2, v2, y0, y1, block) in the visitor's terms; W wide, deep D, high H. */
export function stage(title, put, W, D, H) {
  const d = DIORAMAS[title], g = heights(d), wet = (x, v) => (d.pool ? Math.hypot((x - d.pool[0]) / d.pool[2], (v - d.pool[1]) / d.pool[3]) < 1 : d.stream ? v >= d.stream[0] && v <= d.stream[1] - 1 + Math.sin(x / 2.2) && g(x, v) === 0 : false), soft = [], firm = [], taken = new Set(d.cast.flatMap((c) => { const r = Math.min(2, Math.ceil(STILLS[c[0]].w * 0.6)); const out = []; for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) out.push(Math.floor(c[4]) + a + "," + (Math.floor(c[5]) + b)); return out; }));
  for (let v = 0; v < D; v++) for (let x = 0; x < W; x++) { const h = g(x, v), skin = d.skin[(hash(x >> 1, v >> 1, title.length) * d.skin.length) | 0]; if (wet(x, v)) { put(x, v, x, v, 0, 0, "water"); continue; } if (h > 0) put(x, v, x, v, 0, h - 1, /sand/.test(skin) ? "sandstone" : "dirt"); put(x, v, x, v, h, h, skin); }
  const clip = (l) => (x, v, x2, v2, y0, y1, t) => { x = Math.max(0, x); v = Math.max(0, v); x2 = Math.min(W - 1, x2); v2 = Math.min(D - 1, v2); y1 = Math.min(H - 1, y1); if (x <= x2 && v <= v2 && y0 <= y1) l.push([x, v, x2, v2, y0, y1, t]); };
  const at = clip(firm); d.dress({ W, D, g: (x, v) => g(Math.max(0, Math.min(W - 1, x)), Math.max(0, Math.min(D - 1, v))), at: (x, v, x2, v2, y0, y1, t, under) => { at(x, v, x2, v2, y0, y1, t); if (under) put(x, v, x2, v2, y0 - 1, y0 - 1, under); for (let a = x; a <= x2; a++) for (let b = v; b <= v2; b++) taken.add(a + "," + b); }, soft: clip(soft),
    plant: (x, v, t) => { const k = x + "," + v; if (taken.has(k) || (t === "waterlily") !== wet(x, v)) return; taken.add(k); soft.unshift([x, v, x, v, g(x, v) + 1, g(x, v) + 1, t]); } });
  for (const o of soft) put(...o); for (const o of firm) put(...o);
}
