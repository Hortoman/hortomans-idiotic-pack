// THE DIORAMAS OF THE MUSEUM (T39, his design 2026-12-30): "still models in action poses", "a small scene and every age, mixed. A humanoid or another animal may join". Pure: no game.
// An exhibit whose title stands here shows a frozen scene instead of living animals. Every wing and the basement since 2.84.0: "the dioramas are a replacement to the zoo exhibits". One scene per species.
// A scene is written as the visitor sees it: x = left to right, v = steps in from the glass, y = above the floor; face 0 = looks at the visitor, 90 = to his right, -90 = to his left, 180 = away.
//   A room is `long` - 1 wide; on the ground 13 deep and 9 high, upstairs 11 deep and 6 high, the basement 23, 11, 7. The houses beside the museum: zoo_bugs.js, zoo_gods.js. Stay a step from walls and glass.
//   cast: [still, pose, age, coat, x, v, face, y above the ground]. Poses: make_stills.py. ground(x, v) = height of the ground (0 = the floor). dress(t): t.at(x, v, x2, v2, y0, y1, block) above the floor.
//   The first of the cast is the star: floor and painted distance are picked so that its coat stands out, and the button under the sign plays its moves. near: the whole scene stands so many steps closer to the visitor; side: so many steps further right, for a room that became longer (`long`, wall to wall); what it then does at the left edge is written from t.L on.
import { STILLS, TONES } from "./zoo_stills.js";
const hash = (a, b, s) => { let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export const leaf = (t) => `${t}_leaves ["persistent_bit"=true]`;
export const rise = (from, to, high) => (x, v) => Math.round(high * Math.max(0, Math.min(1, (v - from) / (to - from))));
/** A tree fern, a dead tree, a boulder: the small things every scene needs. */
export const fernTree = (t, x, v, h, wood = "jungle") => { const y = t.g(x, v); t.at(x, v, x, v, y + 1, y + h, `${wood}_log`); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { t.soft(x + a, v + b, x + a, v + b, y + h + 1, y + h + 1, leaf(wood)); t.soft(x + 2 * a, v + 2 * b, x + 2 * a, v + 2 * b, y + h, y + h + 1, leaf(wood)); } t.soft(x, v, x, v, y + h + 1, y + h + 1, leaf(wood)); };
export const rock = (t, x, v, r, h, kind = "stone") => { for (let y = 0; y < h; y++) { const w = Math.max(0, Math.round(r - y * r / h)); t.at(x - w, v, x + w, v, t.g(x, v) + 1 + y, t.g(x, v) + 1 + y, kind); t.at(x, v - w, x, v + w, t.g(x, v) + 1 + y, t.g(x, v) + 1 + y, y % 2 ? "andesite" : kind); } };
const CORAL = ["brain_coral_block", "tube_coral_block", "fire_coral_block", "horn_coral_block", "bubble_coral_block"];
/** A knob of rock with coral on it. */
const reef = (t, x, v, r, h, seed) => { for (let y = 1; y <= h; y++) for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) { const w = r + 0.4 - (y / (h + 1)) * r; if (Math.hypot(a, b) > w + (hash(a + 9, b * 7 + y, seed) - 0.5) * 0.8) continue; const k = hash(a * 5 + y, b + 11, seed + 3); t.at(x + a, v + b, x + a, v + b, t.g(x, v) + y, t.g(x, v) + y, k < 0.42 ? CORAL[(seed + ((k * 12) | 0)) % 5] : k < 0.7 ? "stone" : "andesite"); } };
/** A track: one print each time in another block of the ground, left and right of the way it went. */
const track = (t, from, to, n, wide, block) => { const [a, b] = from, [c, d] = to, L = Math.hypot(c - a, d - b) || 1; for (let i = 0; i < n; i++) { const k = i / (n - 1), w = (i % 2 ? 1 : -1) * wide, x = Math.floor(a + (c - a) * k - ((d - b) / L) * w), v = Math.floor(b + (d - b) * k + ((c - a) / L) * w); if (x >= t.L && v >= 0 && x < t.W && v < t.D) t.at(x, v, x, v, t.g(x, v), t.g(x, v), block); } };
/** What is left of a big animal: backbone along x, ribs standing up on both sides. */
const ribs = (t, x, x2, v, high) => { const y = t.g(x, v) + 1; t.at(x, v, x2, v, y, y, 'bone_block ["pillar_axis"="x"]'); for (let a = x; a < x2; a += 2) for (const b of [-1, 1]) t.at(a, v + b, a, v + b, y, y + high - 1 - (b < 0 ? 1 : 0), "bone_block"); };
export const strew = (t, n, seed, list) => { for (let i = 0; i < n; i++) { const x = t.L + ((hash(i, 1, seed) * (t.W - t.L)) | 0), v = (hash(i, 2, seed) * t.D) | 0; t.plant(x, v, list[i % list.length]); } };

export const DIORAMAS = {
  // a cold dry winter among the araucarias, the river frozen over: a pair before its young, and a Maip whose prints come straight across the ice. The body that lives in the wild has no young of its own yet, so theirs still wear the first one
  "Therizinosaurus": { long: 18, side: 1, sky: "day", far: "forest", skin: ["snow"], ground: (x, v) => (x > 8 + Math.sin(v / 2) ? 0 : v > 10 ? 2 : v > 7 ? 1 : 0),
    cast: [["look_therizinosaurus_canon", "warn", "adult", 0, 4.6, 4.2, 62, 0], ["therizinosaurus", "stand", "young", 1, 5.1, 8.2, 50, 0], ["therizinosaurus", "feed", "young", 0, 6.8, 7.1, 20, 0], ["look_therizinosaurus_canon", "stand", "adult", 1, 7.8, 8.4, 50, 0], ["maip", "step", "teen", 0, 11.1, 5.4, -62, 0]],
    dress(t) { for (let v = 0; v < t.D; v++) { const x = Math.round(10 + Math.sin(v / 2)); t.at(x, v, t.W - 1, v, 0, 0, "packed_ice"); } track(t, [13, 12], [12, 6], 6, 0.6, "blue_ice"); for (const [x, v, h] of [[0, 12, 6], [6, 12, 5], [14, 12, 6]]) { fernTree(t, x, v, h, "spruce"); t.soft(x - 1, v, x + 1, v, t.g(x, v) + h + 2, t.g(x, v) + h + 2, "snow"); } t.at(0, 1, 1, 1, 1, 1, 'spruce_log ["pillar_axis"="x"]'); rock(t, 13, 9, 1, 2); } },
  // a catch: the grown one lifts a sea scorpion out of the river, the half-grown one wants its share, the small ones run in
  "Baryonyx": { long: 24, side: 4, near: 1, sky: "day", far: "hills", skin: ["sand", "gravel", "sand"], ground: rise(8, 12, 2), stream: [2, 6.4],
    cast: [["baryonyx", "grab", "adult", 0, 5.9, 5.7, 46, 0], ["mixopterus", "caught", "adult", 0, 9.5, 2.1, -100, 0.4], ["baryonyx", "roar", "teen", 1, 9.2, 9, -58, 0], ["baryonyx", "step", "young", 2, 2.2, 5.3, 70, 0], ["baryonyx", "step", "young", 0, 2.7, 10.4, 60, 0]],
    dress(t) { fernTree(t, 13, 11, 5, "mangrove"); fernTree(t, 0, 11, 5, "mangrove"); t.at(12, 1, 13, 1, 1, 1, "mossy_cobblestone"); t.at(1, 6, 1, 6, 1, 1, "mossy_cobblestone"); strew(t, 24, 3, ["waterlily"]); } },
  // a quiet one: wading and calling in the reeds, a young one on the bank
  "Deinocheirus": { long: 24, side: 4, near: 2, sky: "dawn", far: "forest", skin: ["mud", "moss_block", "grass_block"], ground: rise(9, 12, 2), stream: [0.5, 8],
    cast: [["deinocheirus", "call", "adult", 0, 6.2, 7.3, 44, -0.7], ["deinocheirus", "reach", "teen", 1, 12, 5.6, -40, -0.4], ["deinocheirus", "step", "young", 2, 9.3, 8.3, 30, 0], ["deinocheirus", "wade", "young", 0, 10.2, 12.4, 40, 0]],
    dress(t) { fernTree(t, 0, 12, 4, "mangrove"); fernTree(t, 13, 11, 5, "mangrove"); for (const [x, v] of [[1, 2], [8, 1], [13, 2], [10, 8], [3, 1], [7, 8]]) { t.at(x, v, x, v, 1, 2 + ((x * v) % 2), "bamboo_block"); } strew(t, 26, 5, ["waterlily", "fern", "short_grass", "waterlily"]); } },
  // a thief at the nest: the hen broods, the cock sees the shrew a moment too late
  "Gigantoraptor": { long: 18, side: 1, near: 2, sky: "day", far: "dunes", skin: ["sand", "coarse_dirt", "red_sand"], ground: rise(8, 12, 1),
    cast: [["gigantoraptor", "brood", "adult", 1, 4.4, 7, 20, 0.6], ["gigantoraptor", "scream", "adult", 0, 10.3, 9, -46, 0], ["gigantoraptor", "step", "teen", 2, 6.1, 11.1, 30, 0], ["gigantoraptor", "step", "young", 0, 7.7, 3.7, 70, 0], ["shrew", "steal", "adult", 0, 9.5, 6.2, 96, 0]],
    dress(t) { for (let a = 0; a < 20; a++) { const x = Math.round(4 + Math.cos(a / 20 * 6.283) * 3), v = Math.round(7 + Math.sin(a / 20 * 6.283) * 2.6); t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + 1, "hay_block"); } for (const [x, v] of [[2, 6], [3, 5], [6, 6], [6, 8]]) t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + 1, "bone_block"); t.at(10, 3, 10, 3, 1, 1, "bone_block"); rock(t, 13, 4, 1, 2, "red_sandstone"); rock(t, 8, 11, 1, 3, "red_sandstone"); strew(t, 12, 6, ["deadbush"]); } },
  // two giants over one carcass
  "Saurophaganax": { long: 24, side: 4, near: 4, sky: "evening", far: "mesa", skin: ["grass_block", "coarse_dirt", "podzol"], ground: rise(8, 12, 1),
    cast: [["saurophaganax", "roar", "adult", 0, 7.1, 10.4, 38, 0], ["saurophaganax", "bite", "teen", 1, 11, 6, -66, 0], ["saurophaganax", "step", "young", 2, 2, 11, 60, 0], ["saurophaganax", "step", "young", 0, 13.2, 6.9, -50, 0]],
    dress(t) { for (let x = 6; x <= 9; x++) { t.at(x, 5, x, 5, 1, 1, 'bone_block ["pillar_axis"="x"]'); if (x < 9) for (const v of [4, 6]) t.at(x, v, x, v, 1, 1, "bone_block"); } t.at(6, 4, 6, 6, 1, 1, "red_terracotta"); t.at(10, 5, 10, 5, 1, 1, "bone_block"); fernTree(t, 0, 12, 4, "acacia"); fernTree(t, 14, 12, 5, "acacia"); strew(t, 20, 7, ["short_grass", "deadbush", "short_grass"]); } },
  // the pack at work: one in the air, one cutting off the way, the smallest far behind; a kangaroo who should not have come
  "Maip": { long: 24, side: 4, near: 2, sky: "storm", far: "forest", skin: ["grass_block", "grass_block", "podzol"], ground: rise(8, 12, 1),
    cast: [["maip", "leap", "adult", 0, 7.6, 8.5, 40, 1.4], ["kangaroo", "flee", "adult", 0, 12.2, 4.9, 64, 0.8], ["maip", "run", "teen", 1, 12.4, 10.6, -28, 0], ["maip", "run", "young", 2, 2, 3.8, 66, 0], ["maip", "run", "young", 0, 2, 11, 60, 0]],
    dress(t) { fernTree(t, 8, 12, 5); rock(t, 13, 2, 1, 2); t.at(3, 5, 6, 5, 1, 1, 'oak_log ["pillar_axis"="x"]'); strew(t, 30, 8, ["short_grass", "fern", "short_grass", "short_grass"]); } },
  // two males wrestling, a young one safe on a trunk
  "Komodo Dragon": { long: 24, side: 6, near: 2, sky: "day", far: "jungle", skin: ["coarse_dirt", "grass_block", "podzol"], ground: rise(7, 10, 1),
    cast: [["komodo", "wrestle", "adult", 0, 3.4, 3.1, 86, 0], ["komodo", "wrestle", "adult", 0, 5.4, 3.1, -86, 0], ["komodo", "rest", "young", 0, 9, 7, -40, 1]],
    dress(t) { t.at(8, 7, 10, 7, t.g(9, 7) + 1, t.g(9, 7) + 1, 'jungle_log ["pillar_axis"="x"]'); fernTree(t, 1, 9, 3); strew(t, 18, 10, ["short_grass", "fern", "short_grass"]); } },
  // the frill goes up: an alien learns what it is for
  "Spitter": { long: 24, side: 6, near: 3, sky: "dawn", far: "jungle", skin: ["moss_block", "grass_block", "podzol"], ground: rise(7, 10, 1),
    cast: [["spitter", "frill", "adult", 0, 2.7, 4.1, 70, 0], ["spitter", "run", "young", 0, 3.9, 7.1, 60, 0], ["alien_dome", "run", "adult", 0, 7.7, 4.3, 74, 0]],
    dress(t) { fernTree(t, 9, 9, 3); fernTree(t, 0, 9, 3); t.at(6, 3, 6, 3, 1, 1, "iron_trapdoor"); strew(t, 18, 11, ["fern", "short_grass", "brown_mushroom", "short_grass"]); } },

  // ---- north: the sea. sea = how high the water stands
  "Mosasaur": { long: 20, side: 2, sky: "water", far: "reef", sea: 8, skin: ["sand", "sand", "gravel"], ground: rise(9, 13, 2),
    cast: [["mosasaur", "bite", "adult", 0, 8.75, 5, 80, 1.4], ["elasmosaur", "turn", "young", 0, 12.9, 1.6, 70, 2.6], ["mosasaur", "swim", "young", 0, 3.8, 7.8, 60, 2.4], ["mosasaur", "turn", "teen", 0, 7, 9.9, -64, 2.6], ["trilobite", "walk", "adult", 0, 9, 2.4, -60, 0], ["trilobite", "walk", "young", 0, 11, 3.2, -40, 0]],
    dress(t) { reef(t, 1, 11, 2, 4, 0); reef(t, 13, 11, 2, 5, 1); reef(t, 13, 2, 1, 2, 2); } },
  "Elasmosaur": { long: 20, side: 2, sky: "water", far: "reef", sea: 8, skin: ["sand", "gravel", "sand"], ground: rise(9, 13, 2),
    cast: [["elasmosaur", "strike", "adult", 0, 6.9, 7.5, 46, 2.4], ["elasmosaur", "swim", "teen", 0, 3.4, 4, 74, 4.4], ["elasmosaur", "swim", "young", 0, 13.6, 7.6, -60, 4.6], ["mixopterus", "walk", "adult", 1, 11, 2.6, 40, 0], ["trilobite", "walk", "adult", 0, 2.4, 2, 30, 0]],
    dress(t) { reef(t, 1, 11, 2, 5, 2); reef(t, 13, 6, 1, 3, 3); reef(t, 7, 12, 2, 4, 4); } },
  // it turns them over to get at the soft side
  "Anomalocaris": { long: 20, side: 3, near: 3, sky: "water", far: "reef", sea: 8, skin: ["sand", "mud", "gravel"], ground: rise(8, 12, 2),
    cast: [["anomalocaris", "grab", "adult", 0, 2.8, 7.5, 50, 1.2], ["trilobite", "turned", "adult", 0, 6, 4.5, 30, 0.2], ["trilobite", "walk", "adult", 0, 9.2, 4.2, 70, 0], ["anomalocaris", "swim", "teen", 0, 8.4, 8.8, -40, 3], ["anomalocaris", "swim", "young", 0, 1.9, 10.3, 40, 4]],
    dress(t) { reef(t, 1, 11, 1, 4, 1); reef(t, 10, 11, 2, 3, 3); reef(t, 1, 2, 1, 1, 4); } },
  "Jaekelopterus": { long: 20, side: 3, near: 3, sky: "storm", far: "reef", sea: 8, skin: ["mud", "gravel", "clay"], ground: rise(8, 12, 2),
    cast: [["jaekelopterus", "grab", "adult", 0, 3.4, 5.6, 62, 0], ["mixopterus", "caught", "adult", 2, 7.4, 3.4, -100, 0.4], ["jaekelopterus", "walk", "teen", 1, 6.9, 9.4, -52, 0], ["jaekelopterus", "walk", "young", 2, 2.2, 10.4, 40, 0], ["jaekelopterus", "walk", "young", 0, 4.2, 11, 60, 0]],
    dress(t) { t.at(1, 2, 1, 3, 1, 1, "mossy_cobblestone"); t.at(8, 11, 10, 11, t.g(9, 11) + 1, t.g(9, 11) + 1, 'stripped_spruce_log ["pillar_axis"="x"]'); reef(t, 10, 2, 1, 1, 3); } },
  "Mixopterus": { long: 20, side: 3, near: 1, sky: "water", far: "reef", sea: 8, skin: ["mud", "sand", "clay"], ground: rise(4, 9, 2),
    cast: [["mixopterus", "caught", "adult", 0, 4.4, 2, 80, 0], ["mixopterus", "walk", "adult", 1, 6.6, 2, -80, 0], ["mixopterus", "walk", "adult", 2, 9, 6.1, -30, 0], ["mixopterus", "walk", "young", 0, 2.4, 2, 30, 0], ["mixopterus", "walk", "young", 1, 1.6, 5.4, 10, 0], ["trilobite", "walk", "young", 0, 9.2, 2.2, 20, 0]],
    dress(t) { t.at(1, 7, 4, 7, t.g(2, 7) + 1, t.g(2, 7) + 1, 'stripped_spruce_log ["pillar_axis"="x"]'); reef(t, 8, 10, 2, 4, 0); reef(t, 1, 10, 1, 3, 2); } },
  // the slow crowd on the sea floor; one lies on its back
  "Trilobite": { long: 20, side: 6, sky: "water", far: "reef", sea: 5, skin: ["sand", "gravel", "sand"], ground: rise(3, 9, 2),
    cast: [["trilobite", "walk", "adult", 0, 1.5, 1.7, 50, 0], ["trilobite", "turned", "adult", 0, 5.6, 1.8, 10, 0.2], ["trilobite", "walk", "adult", 0, 7.2, 1.7, -70, 0], ["trilobite", "walk", "adult", 0, 4.6, 5.4, 20, 0], ["trilobite", "walk", "young", 0, 4.6, 4.3, 30, 0], ["trilobite", "walk", "young", 0, 6.4, 6.4, -20, 0], ["trilobite", "walk", "young", 0, 2.8, 6, 60, 0]],
    dress(t) { reef(t, 1, 9, 1, 2, 0); reef(t, 7, 9, 1, 3, 2); } },
  // ---- the insect house: 11 wide, 12 deep, 9 high; its cellar 11 wide (the ants 23), 12 deep, 6 high
  // a dangerous courtship: he comes from behind, she has seen him
  "Mantis": { near: 4, sky: "dawn", far: "dunes", skin: ["sand", "smooth_sandstone", "coarse_dirt"], ground: rise(8, 12, 2),
    cast: [["mantis", "threat", "adult", 1, 4, 7.8, 58, 0], ["mantis_male", "jump", "adult", 0, 8.6, 8.2, -62, 0.6], ["mantis", "walk", "young", 1, 1.5, 13.5, 30, 0], ["mantis", "strike", "teen", 0, 3.8, 12.7, -30, 0], ["mantis_male", "creep", "young", 1, 6.7, 9.4, -20, 0]],
    dress(t) { fernTree(t, 9, 11, 4, "acacia"); fernTree(t, 0, 11, 5, "acacia"); strew(t, 24, 21, ["short_dry_grass", "deadbush", "short_dry_grass"]); } },
  // a damselfly as long as a man: one lifts off the reed it sat on
  "Devils Horse": { side: 2, near: 2, sky: "day", far: "hills", skin: ["mud", "gravel", "mud"], ground: rise(6, 10, 1),
    cast: [["devils_horse", "rear", "adult", 0, 2.4, 3.4, 50, 1.6], ["devils_horse", "walk", "adult", 0, 5, 6.6, -30, 2.8], ["shrew", "steal", "adult", 0, 5.8, 3.1, 70, 0]],
    dress(t) { fernTree(t, 0, 9, 4, "oak"); t.at(6, 9, 6, 9, 2, 5, "oak_log"); strew(t, 16, 45, ["short_grass", "poppy", "short_grass", "dandelion"]); } },
  // the largest of them all waits under the ferns; a second one, as grey as the lichen, has already struck
  "Gigatitan": { near: 2, sky: "dawn", far: "jungle", skin: ["moss_block", "podzol", "mud"], ground: rise(8, 11, 1),
    cast: [["gigatitan", "watch", "adult", 0, 3.9, 6.6, 44, 0], ["gigatitan", "glide", "adult", 1, 6.4, 9.4, -40, 3.2], ["gigatitan", "walk", "young", 1, 8.6, 3.6, 60, 0], ["gigatitan", "walk", "teen", 0, 8.7, 6.6, -50, 0], ["shrew", "steal", "adult", 0, 9.6, 2.9, 70, 0]],
    dress(t) { fernTree(t, 0, 11, 5); fernTree(t, 10, 10, 6); t.at(8, 8, 10, 8, t.g(8, 8) + 1, t.g(8, 8) + 1, 'jungle_log ["pillar_axis"="x"]'); strew(t, 24, 29, ["fern", "short_grass", "fern", "brown_mushroom"]); } },
  // she carries her young on her back, as scorpions do, and still wins
  "Giant Scorpion": { sky: "night", far: "dunes", skin: ["sand", "red_sand", "sand"], ground: rise(8, 12, 2),
    cast: [["scorpion", "sting", "adult", 0, 3.3, 4.4, 56, 0], ["scorpion", "walk", "young", 0, 3, 5.1, 30, 1.5], ["scorpion", "walk", "young", 0, 2.4, 5.7, 80, 1.5], ["solifuge", "bite", "teen", 1, 8.5, 2.1, -62, 0], ["scorpion", "threat", "teen", 2, 8.5, 9.6, -30, 0]],
    dress(t) { rock(t, 1, 11, 1, 3, "red_sandstone"); t.at(9, 1, 9, 1, 1, 1, "bone_block"); strew(t, 8, 22, ["deadbush"]); } },
  "Giant Solifuge": { near: 3, sky: "evening", far: "dunes", skin: ["sand", "coarse_dirt", "red_sand"], ground: rise(8, 12, 1),
    cast: [["solifuge", "run", "adult", 0, 5, 6.1, 66, 0], ["alien_dome", "run", "adult", 0, 9.4, 3.9, 60, 0], ["solifuge", "bite", "teen", 2, 9.3, 7.8, -40, 0], ["solifuge", "run", "young", 1, 0.9, 7.6, 60, 0]],
    dress(t) { rock(t, 9, 11, 1, 3, "red_sandstone"); t.at(1, 2, 1, 2, 1, 2, "cactus", "sand"); strew(t, 10, 23, ["deadbush"]); } },
  // two males measuring their arms, which is how whip spiders fight
  "Whip Spider": { near: 1, sky: "cavern", far: "rocks", skin: ["stone", "tuff", "gravel"], ground: rise(8, 12, 2),
    cast: [["amblypygid", "grab", "adult", 0, 3.2, 6, 88, 0], ["amblypygid", "grab", "adult", 1, 7.8, 6, -88, 0], ["amblypygid", "walk", "teen", 2, 8.4, 11.1, -20, 0], ["amblypygid", "walk", "young", 0, 1.3, 11, 40, 0]],
    dress(t) { for (const [x, v, h] of [[0, 2, 3], [10, 1, 2], [5, 12, 3], [10, 12, 4]]) t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + h, "dripstone_block"); for (const [x, v, h] of [[2, 8, 3], [8, 7, 2], [5, 3, 1]]) t.at(x, v, x, v, t.H - h, t.H - 1, "dripstone_block"); t.at(0, 7, 0, 7, 1, 1, "shroomlight"); strew(t, 7, 24, ["brown_mushroom", "red_mushroom"]); } },
  // the vinegar works: the shrew turns on its heel
  "Whip Scorpion": { near: 1, sky: "dawn", far: "jungle", skin: ["podzol", "moss_block", "dirt_with_roots"], ground: rise(8, 12, 1),
    cast: [["uropygid", "spray", "adult", 0, 6.1, 6.9, -118, 0], ["shrew", "steal", "adult", 0, 10.1, 4.3, 80, 0], ["shrew", "steal", "adult", 0, 8.8, 4.7, 60, 0], ["uropygid", "grab", "teen", 1, 7.5, 11, -40, 0], ["uropygid", "walk", "young", 2, 1.1, 8.2, 40, 0]],
    dress(t) { t.at(1, 11, 5, 11, t.g(2, 11) + 1, t.g(2, 11) + 2, 'jungle_log ["pillar_axis"="x"]'); fernTree(t, 9, 11, 4); strew(t, 22, 25, ["fern", "brown_mushroom", "short_grass", "fern"]); } },
  // a slice through the nest: leaves come in, the garden grows, the queen sits at the back
  "Leafcutter ants": { side: 7, near: 1, sky: "cavern", far: "earth", skin: ["dirt", "coarse_dirt", "dirt_with_roots"], ground: rise(4, 7, 1),
    cast: [["ant_queen", "rest", "adult", 0, 4.6, 7.4, 60, 0], ["soldier_ant", "guard", "adult", 0, 7.2, 2.6, -40, 0], ["worker_ant", "carry", "adult", 0, 0.8, 2.8, 80, 0], ["worker_ant", "carry", "adult", 0, 3.9, 2.5, 84, 0], ["worker_ant", "bite", "adult", 0, 5.4, 3.4, 30, 0], ["worker_ant", "carry", "adult", 0, -2.4, 2.8, 80, 0], ["worker_ant", "carry", "adult", 0, -5, 3.1, 84, 0], ["soldier_ant", "guard", "adult", 0, 11, 4.2, -60, 0], ["ant_larva", "lie", "adult", 0, 1.6, 6.4, 20, 0], ["ant_larva", "curl", "adult", 0, 2.4, 7.2, -30, 0], ["ant_larva", "lie", "adult", 0, 1.6, 8.2, 60, 0]],
    dress(t) { for (const [x, v, h] of [[8, 6, 2], [8, 8, 3], [7, 9, 2]]) t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + h, "white_wool"); t.at(0, 1, 0, 1, 1, 1, leaf("azalea")); t.at(0, 4, 0, 4, 1, 2, leaf("jungle")); for (const [x, v] of [[2, 4], [6, 6], [4, 10], [8, 3]]) t.at(x, v, x, v, t.H - 1, t.H - 1, "hanging_roots"); strew(t, 5, 26, ["brown_mushroom", "red_mushroom"]); } },
  // the wall is broken: soldiers in the gap, workers at the repair, the royal pair behind
  "Termites": { side: 1, near: 2, sky: "cavern", far: "earth", skin: ["mud", "podzol", "mud"], ground: rise(4, 7, 1),
    cast: [["look_termite_queen", "lay", "adult", 0, 4.4, 7.6, 70, 0], ["look_termite_king", "bow", "adult", 0, 6.4, 6.6, -60, 0], ["worker_ant", "bite", "adult", 0, 1.9, 5.1, 84, 0], ["look_termite_jaws", "snap", "adult", 0, 1.1, 3.7, -86, 0], ["look_termite_glue", "squirt", "adult", 0, 2.8, 3.6, -70, 0], ["look_termite_worker", "gnaw", "adult", 0, 7.5, 7.8, 60, 0], ["look_termite_worker", "walk", "adult", 0, 2, 7, 40, 0]],
    dress(t) { t.at(7, 2, 8, 2, 1, 1, 'stripped_oak_log ["pillar_axis"="x"]'); t.at(8, 9, 8, 9, 1, 5, "packed_mud"); t.at(0, 9, 0, 9, 1, 5, "packed_mud"); t.at(0, 6, 0, 6, 1, 3, "mud_bricks"); } },
  "Dung beetles": { side: 1, near: 3, sky: "day", far: "hills", skin: ["grass_block", "coarse_dirt", "grass_block"], ground: rise(5, 9, 1),
    cast: [["look_beetle_ball", "push", "adult", 0, 2.2, 4.1, 70, 0.1], ["look_beetle_ball", "dance", "adult", 0, 6.4, 5.8, -30, 0], ["look_beetle_adult", "toss", "adult", 0, 7.6, 4.3, -70, 0], ["look_beetle_adult", "walk", "adult", 0, 2.2, 7.6, 40, 0]],
    dress(t) { t.at(7, 8, 8, 9, t.g(7, 8) + 1, t.g(7, 8) + 1, "mud"); t.at(8, 8, 8, 8, t.g(8, 8) + 2, t.g(8, 8) + 2, "mud"); strew(t, 26, 27, ["short_grass", "dandelion", "short_grass", "oxeye_daisy"]); } },
  // two males, one branch: the loser is already in the air
  "Rhinoceros beetles": { side: 1, near: 2, sky: "evening", far: "jungle", skin: ["podzol", "moss_block", "dirt_with_roots"], ground: rise(6, 9, 1),
    cast: [["look_rhino_male", "lift", "adult", 0, 1.6, 4.1, 80, 0.1], ["look_rhino_male", "thrown", "adult", 0, 4.5, 4.1, -60, 1], ["look_rhino_female", "dig", "adult", 0, 6.3, 8.1, -40, 0], ["look_rhino_grub", "coil", "adult", 0, 2.2, 7.3, 20, 0], ["look_rhino_grub", "coil", "adult", 0, 3.5, 6.1, -30, 0]],
    dress(t) { t.at(0, 9, 4, 9, t.g(1, 9) + 1, t.g(1, 9) + 2, 'jungle_log ["pillar_axis"="x"]'); fernTree(t, 8, 9, 3); strew(t, 18, 28, ["fern", "short_grass", "brown_mushroom", "fern"]); } },
  // ---- west: the giants
  // the shore of its island: no big theropod here, so it hunts on foot. Hands and feet leave one narrow track from the surf; the tide has left the ribs of something larger
  "Hatzegopteryx": { long: 18, side: 1, sky: "day", far: "sea", skin: ["sand", "sand", "smooth_sandstone"], ground: (x, v) => (v > 7 && x < 5 - (v - 8) * 0.3 ? 1 : 0), stream: [8.5, 13],
    cast: [["hatzegopteryx", "stalk", "adult", 0, 5.2, 6, 60, 0], ["kangaroo", "flee", "young", 0, 10.8, 3.2, 74, 0.5], ["hatzegopteryx", "fly", "teen", 0, 3, 9, 40, 4.2], ["hatzegopteryx", "stand", "young", 0, 2, 10.6, 40, 0]],
    dress(t) { for (const [x, v, h] of [[12, 11, 5], [13, 11, 6], [13, 12, 7], [14, 12, 5], [14, 10, 3]]) { t.at(x, v, x, v, 0, h, "stone"); t.at(x, v, x, v, h + 1, h + 1, "moss_block"); } t.at(8, 12, 8, 12, 0, 2, "andesite"); track(t, [7, 8], [3, 1], 8, 0.5, "packed_mud"); ribs(t, 10, 13, 6, 2); t.at(0, 3, 2, 3, 1, 1, 'stripped_oak_log ["pillar_axis"="x"]'); t.at(0, 9, 0, 10, 2, 2, "mossy_cobblestone"); } },
  // the salt lake that kept so many of them: crust over soft mud, one that never got out, and the track of a bull that did, hind foot in the print of the hand
  "New Diprotodon": { long: 24, side: 6, sky: "day", far: "hills", skin: ["calcite", "diorite", "calcite"], ground: (x, v) => (v > 10 || (x < 2 && v > 7) ? 1 : 0),
    cast: [["look_diprotodon_adult", "charge", "adult", 0, 1.7, 2.3, 70, 0], ["look_thylacoleo_adult", "bite", "adult", 3, 7.0, 1.1, -80, 0], ["look_diprotodon_adult", "eat", "adult", 1, 6.7, 11, -60, 0]],
    dress(t) { for (let x = 0; x < t.W; x++) for (let v = 5; v < 10; v++) if (Math.hypot((x - 8) / 3.4, (v - 7) / 2.3) < 1) t.at(x, v, x, v, 0, 0, Math.hypot((x - 8) / 3.4, (v - 7) / 2.3) < 0.75 ? "mud" : "packed_mud"); ribs(t, 7, 10, 7, 2); track(t, [0, 9], [3, 1], 7, 0.8, "packed_mud"); t.at(10, 11, 10, 11, 2, 6, "stripped_birch_log"); t.at(8, 11, 9, 11, 5, 5, 'stripped_birch_log ["pillar_axis"="x"]'); for (const [x, v] of [[0, 9], [0, 11], [5, 12]]) t.soft(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + 1, leaf("azalea")); } },
  "New Megatherium": { long: 24, side: 6, near: 3, sky: "dawn", far: "forest", skin: ["grass_block", "podzol", "moss_block"], ground: rise(9, 12, 1),
    cast: [["look_megatherium_adult", "harvest", "adult", 1, 3.6, 5.6, 64, 0], ["look_megatherium_adult", "eat", "adult", 3, 6.5, 11.3, -70, 0]],
    dress(t) { fernTree(t, 8, 4, 5, "oak"); fernTree(t, 0, 11, 4, "oak"); strew(t, 28, 33, ["short_grass", "fern", "short_grass", "dandelion"]); } },
  // a limestone cave with a hole in its roof: claws like hers have marked such walls, and the floor is full of what fell in. She waits on the ledge, the small one practises on a pillar
  "New Thylacoleo": { long: 18, side: 3, near: 2, sky: "cavern", far: "rocks", skin: ["calcite", "diorite", "calcite"], ground: (x, v) => (v > 12 ? 1 : 0),
    cast: [["look_thylacoleo_adult", "drop", "adult", 0, 4.4, 5.4, 70, 2.4], ["kangaroo", "alert", "adult", 0, 8.2, 4.6, 40, 0], ["look_thylacoleo_adult", "climb", "adult", 2, 8, 9, 100, 0.4]],
    dress(t) { t.at(0, 5, 2, 7, 1, 2, "calcite"); t.at(0, 6, 1, 8, 3, 3, "diorite"); t.at(0, 14, 10, 14, 1, 8, "calcite"); t.at(0, 12, 2, 13, 1, 7, "calcite"); t.at(3, 13, 5, 13, 2, 4, "diorite"); t.at(9, 9, 9, 9, 1, 9, "dripstone_block"); t.at(10, 11, 10, 13, 2, 9, "calcite"); for (const [x, v, h] of [[0, 9, 3], [3, 9, 2], [6, 11, 2], [10, 7, 2], [10, 3, 1]]) t.at(x, v, x, v, 10 - h, 9, "dripstone_block"); t.at(5, 6, 7, 8, 9, 9, "light_blue_concrete"); for (const [x, v] of [[4, 7], [8, 7], [6, 9]]) t.at(x, v, x, v, 9, 9, leaf("azalea")); ribs(t, 4, 7, 11, 2); t.at(9, 2, 10, 2, 1, 1, 'bone_block ["pillar_axis"="x"]'); t.at(1, 2, 1, 2, 1, 1, "bone_block"); } },
  "New Whollydooleya": { long: 18, side: 3, near: 1, sky: "storm", far: "hills", skin: ["mud", "grass_block", "coarse_dirt"], ground: rise(5, 10, 1),
    cast: [["look_whollydooleya_adult", "scream", "adult", 0, 2.9, 4, 80, 0], ["look_whollydooleya_adult", "brawl", "adult", 1, 6.9, 4, -80, 0], ["look_whollydooleya_adult", "eat", "adult", 2, 9.2, 5.6, -84, 0]],
    dress(t) { t.at(4, 5, 7, 5, 1, 1, 'bone_block ["pillar_axis"="x"]'); t.at(5, 4, 5, 4, 1, 1, "bone_block"); t.at(7, 6, 7, 6, t.g(7, 6) + 1, t.g(7, 6) + 1, "red_terracotta"); fernTree(t, 0, 10, 4, "mangrove"); fernTree(t, 10, 10, 5, "mangrove"); strew(t, 26, 35, ["fern", "short_grass", "brown_mushroom"]); } },
  "New Palorchestes": { long: 18, side: 3, near: 3, sky: "day", far: "forest", skin: ["podzol", "grass_block", "coarse_dirt"], ground: rise(8, 12, 1),
    cast: [["look_palorchestes_adult", "rake", "adult", 0, 4.2, 5, 74, 0], ["look_palorchestes_adult", "sleep", "adult", 2, 5.6, 7.6, 60, 0]],
    dress(t) { t.at(8, 4, 8, 5, 1, 7, "stripped_oak_log"); t.at(8, 4, 8, 5, 6, 8, "oak_log"); t.at(7, 3, 9, 3, 1, 1, "oak_wood"); fernTree(t, 0, 11, 4, "oak"); strew(t, 24, 36, ["fern", "short_grass", "fern"]); } },
  // dinner at the mound; the other one has met somebody worse and is a ball now
  "New Pangolin": { long: 24, side: 6, near: 1, sky: "night", far: "jungle", skin: ["dirt_with_roots", "moss_block", "podzol"], ground: rise(8, 12, 1),
    cast: [["look_pangolin_adult", "tongue", "adult", 0, 3, 4.4, 70, 0], ["look_termite_jaws", "drum", "adult", 0, 5.6, 2.6, -60, 0], ["look_termite_worker", "walk", "adult", 0, 8.8, 3.6, 40, 0], ["look_pangolin_adult", "curl", "adult", 2, 5.6, 10.1, 0, 0], ["look_whollydooleya_adult", "eat", "adult", 1, 3.6, 10.5, 86, 0]],
    dress(t) { t.at(7, 4, 7, 6, 1, 3, "packed_mud"); t.at(6, 5, 8, 5, 1, 2, "packed_mud"); t.at(7, 5, 7, 5, 4, 5, "packed_mud"); fernTree(t, 0, 11, 4); strew(t, 20, 37, ["fern", "brown_mushroom", "fern"]); } },
  // the echidna train: she walks in front, everybody else hopes
  "New Echidna": { long: 24, side: 6, near: 2, sky: "dawn", far: "forest", skin: ["podzol", "grass_block", "coarse_dirt"], ground: rise(6, 11, 1),
    cast: [["look_echidna_adult", "walk", "adult", 2, 8.3, 4.3, 84, 0], ["look_echidna_adult", "walk", "adult", 0, 5.1, 4.5, 88, 0], ["look_echidna_adult", "walk", "adult", 3, 1.9, 4.9, 80, 0], ["look_echidna_adult", "trunk", "adult", 1, 6.4, 9, 40, 0]],
    dress(t) { t.at(7, 10, 10, 10, t.g(8, 10) + 1, t.g(8, 10) + 1, 'oak_log ["pillar_axis"="x"]'); fernTree(t, 1, 11, 4, "oak"); strew(t, 26, 38, ["short_grass", "fern", "short_grass", "brown_mushroom"]); } },
  // the last water for a day's walk: two males box before it, a flying doe leaves over the red ledge, the small ones wait in the shade of the gum
  "Kangaroo": { long: 18, side: 3, sky: "day", far: "mesa", skin: ["sand", "smooth_sandstone", "sand"], ground: (x, v) => (x < 3 && v > 8 ? (v > 9 ? 2 : 1) : v > 11 ? 1 : 0), pool: [6, 8.4, 3.2, 2],
    cast: [["kangaroo", "alert", "adult", 0, 5.1, 0.9, 84, 0], ["kangaroo", "alert", "adult", 0, 7.7, 0.9, -84, 0], ["kangaroo", "flee", "adult", 0, 8.2, 9.5, 50, 0.7], ["kangaroo", "alert", "young", 0, 2.4, 9, 50, 0], ["kangaroo", "flee", "young", 0, 3.8, 10.1, 60, 0.3]],
    dress(t) { t.at(10, 10, 10, 11, 1, 8, "stripped_birch_log"); t.at(9, 11, 9, 11, 1, 2, "stripped_birch_log"); t.at(6, 10, 9, 10, 6, 6, 'stripped_birch_log ["pillar_axis"="x"]'); for (const [x, v] of [[5, 10], [6, 9], [7, 10], [9, 9], [8, 11], [10, 9], [6, 11]]) t.soft(x, v, x, v, 7, 8, leaf("acacia")); for (const [x, v, h] of [[0, 9, 2], [1, 9, 1], [0, 10, 4], [1, 11, 4], [0, 12, 6], [2, 12, 3], [3, 12, 3]]) t.at(x, v, x, v, t.g(x, v), h, "red_sandstone"); track(t, [5, 6], [9, 1], 6, 0.6, "packed_mud"); t.at(9, 2, 10, 2, 1, 1, 'stripped_birch_log ["pillar_axis"="x"]'); } },
  // ---- west, upstairs: the little fliers
  // a lake in the woods, in the mist: there was fish in the stomach of one of them. Four wings over the water, and another on a fallen trunk, at the visitor's eye
  "Microraptor": { long: 18, side: 4, sky: "storm", far: "forest", skin: ["moss_block", "mud", "moss_block"], ground: (x, v) => (v > 9 ? 1 : 0), raised: true, stream: [3, 10],
    cast: [["microraptor", "glide", "adult", 0, 4.8, 1.9, 54, 0.9], ["microraptor", "stand", "adult", 0, 1.6, 2.4, 40, 1], ["shrew", "steal", "adult", 0, 5.9, 1.2, 80, 0]],
    dress(t) { const y = t.g(1, 2) + 1; t.at(0, 2, 2, 2, y, y, 'spruce_log ["pillar_axis"="x"]'); t.at(0, 3, 0, 3, y, y + 3, "spruce_log"); t.at(8, 7, 8, 7, 1, 6, "spruce_log"); t.at(6, 7, 7, 7, 5, 5, 'spruce_log ["pillar_axis"="x"]'); for (const [x, v] of [[7, 8], [8, 8], [6, 8], [8, 6], [0, 4], [1, 3]]) t.soft(x, v, x, v, 6, 6, leaf("birch")); for (const [x, v] of [[2, 6], [5, 8], [3, 8], [6, 5]]) t.plant(x, v, "waterlily"); t.at(4, 7, 4, 7, 1, 2, "mossy_cobblestone"); strew(t, 18, 41, ["fern", "moss_carpet", "fern"]); } },
  "Sharovipteryx": { long: 18, side: 4, near: 3, sky: "day", far: "hills", skin: ["moss_block", "grass_block", "podzol"], ground: rise(6, 9, 1),
    cast: [["sharovipteryx", "glide", "adult", 0, 6.2, 3.5, 56, 2], ["sharovipteryx", "glide", "adult", 1, 2.6, 4, 40, 3.2], ["sharovipteryx", "stand", "adult", 0, 4.7, 3.6, -30, 0]],
    dress(t) { fernTree(t, 1, 8, 3); fernTree(t, 7, 8, 4); strew(t, 18, 42, ["fern", "short_grass", "fern"]); } },
  "Pelican": { long: 18, side: 4, near: 4, sky: "day", far: "sea", skin: ["sand", "sand", "gravel"], ground: rise(5, 9, 1), raised: true, stream: [0.5, 3.6],
    cast: [["pelican", "fly", "adult", 0, 1.7, 5.5, 54, 1.6], ["pelican", "wait", "adult", 0, 2.2, 6, 40, 0], ["pelican", "walk", "young", 0, 4.5, 5.4, -20, 0], ["pelican", "walk", "young", 0, 5.8, 7, -60, 0]],
    dress(t) { t.at(7, 8, 7, 9, 3, 4, "stripped_oak_log"); t.at(0, 9, 0, 9, 3, 3, "stripped_oak_log"); } },
  // robbery in the air
  "Frigatebird": { long: 18, side: 4, near: 3, sky: "storm", far: "sea", skin: ["sand", "gravel", "sand"], ground: rise(5, 9, 1), raised: true, stream: [0.5, 4],
    cast: [["frigatebird", "bank", "adult", 0, 1.4, 4.9, 62, 2.2], ["seagull", "fly", "adult", 0, 5.6, 4, 60, 2.2], ["frigatebird", "wait", "young", 0, 2, 6.2, 30, 1]],
    dress(t) { t.at(1, 7, 2, 8, 3, 3, "stone"); rock(t, 7, 8, 1, 2); } },
  "Seagull": { long: 18, side: 4, near: 2, sky: "day", far: "sea", skin: ["sand", "sand", "sand"], ground: rise(6, 9, 1), raised: true, stream: [0.5, 2],
    cast: [["seagull", "walk", "adult", 0, 6.5, 3.3, -70, 0], ["seagull", "swoop", "adult", 0, 3, 5, 80, 2.2], ["alien_dome", "sit", "adult", 0, 4.6, 4.4, 0, 0.2], ["seagull", "walk", "adult", 0, 2, 3.2, 60, 0], ["seagull", "walk", "young", 0, 3.9, 7.2, -30, 0]],
    dress(t) { t.at(4, 4, 5, 6, 1, 1, "red_wool"); t.at(1, 8, 1, 8, 3, 3, "stripped_oak_log"); } },
  "Shrew": { long: 18, side: 4, sky: "night", far: "forest", skin: ["podzol", "moss_block", "podzol"], ground: rise(4, 8, 1),
    cast: [["shrew", "bite", "adult", 0, 2.9, 2.1, 55, 0], ["devils_horse", "rear", "adult", 0, 4.6, 3, 10, 0.6], ["shrew", "bite", "adult", 0, 5.6, 1.8, -40, 0], ["shrew", "steal", "adult", 0, 1.6, 3.4, 70, 0], ["shrew", "steal", "adult", 0, 6.8, 4.2, -60, 0]],
    dress(t) { t.at(1, 6, 7, 6, t.g(3, 6) + 1, t.g(3, 6) + 1, 'spruce_log ["pillar_axis"="x"]'); fernTree(t, 8, 9, 3, "spruce"); strew(t, 14, 43, ["brown_mushroom", "fern", "red_mushroom"]); } },
  // ---- the basement: 23 wide, 11 deep, 7 high
  "Aliens": { long: 24, side: 6, near: 3, sky: "mars", far: "mesa", skin: ["red_sand", "red_sandstone", "red_sand"], ground: rise(6, 10, 1),
    cast: [["alien_cat", "sit", "adult", 0, 2, 3.4, 60, 0.1], ["alien_dome", "sit", "adult", 0, 5, 3.4, -60, 0.2], ["alien_gun", "aim", "adult", 0, 2.2, 5.5, 0, 0], ["alien_dome", "sleep", "adult", 0, 5.4, 7, 30, 0.2], ["alien_dome", "run", "adult", 0, 8.6, 4.2, -50, 0], ["alien_gun", "aim", "adult", 0, 11, 5, -30, 0], ["alien_cat", "run", "adult", 0, 10.4, 3.5, 60, 0]],
    dress(t) { t.at(3, 5, 3, 5, 1, 1, "lantern"); t.at(0, 9, 2, 10, 2, 3, "white_concrete"); t.at(1, 9, 1, 9, 2, 3, "black_concrete"); t.at(6, 9, 6, 9, 2, 3, "red_nether_brick"); } },
  // the last pages of the log
  "Astronauts": { long: 24, side: 8, near: 4, sky: "mars", far: "mesa", skin: ["red_sandstone", "red_sand", "red_sand"], ground: rise(6, 10, 1),
    cast: [["astronaut_husk", "reach", "adult", 0, 6.1, 4.9, -20, 0], ["astronaut_parched", "sit", "adult", 0, 1.6, 6, 20, -0.6], ["astronaut_husk", "look", "adult", 0, 5.3, 6.3, -10, 0], ["alien_cat", "run", "adult", 0, 0.9, 5.3, 60, 0]],
    dress(t) { t.at(0, 7, 2, 8, 1, 2, "iron_block"); t.at(0, 8, 1, 8, 3, 3, "iron_block"); t.at(2, 7, 2, 7, 3, 4, "iron_bars"); t.at(6, 10, 6, 10, 2, 5, "iron_bars"); t.at(6, 10, 6, 10, 5, 5, "red_concrete"); t.at(5, 2, 5, 2, 1, 1, "gray_concrete"); } },
  // ---- the house of gods and monsters: above 9 wide, 12 deep, 7 high. Only figures, never the real thing
  // a natural habitat
  "Idiot": { side: 1, near: 1, sky: "day", far: "hills", skin: ["grass_block", "grass_block", "coarse_dirt"], ground: rise(6, 10, 1),
    cast: [["idiot", "tilt", "adult", 0, 2, 2.8, 14, 0], ["idiot", "stand", "adult", 0, 4.8, 3, -12, 0], ["idiot", "fall", "adult", 0, 3.4, 5, 30, 0], ["idiot", "stand", "adult", 0, 2.2, 7, 6, 0]],
    dress(t) { t.at(6, 4, 6, 4, 1, 1, "melon_block"); t.at(5, 8, 5, 8, t.g(5, 8) + 1, t.g(5, 8) + 2, "oak_fence"); strew(t, 7, 46, ["dandelion", "short_grass", "poppy", "short_grass"]); } },
  // it was a tree a moment ago
  "Tree Lurker": { side: 1, near: 4, sky: "night", far: "forest", skin: ["grass_block", "podzol", "grass_block"], ground: rise(8, 11, 1),
    cast: [["tree_lurker", "reach", "adult", 0, 2.3, 6, 10, 0], ["idiot", "tilt", "adult", 0, 6, 5.1, 12, 0]],
    dress(t) { for (const [x, v] of [[0, 9], [6, 8], [3, 10]]) { t.at(x, v, x, v, 1, 7, "oak_log"); } for (let x = 0; x < 7; x++) t.soft(x, 9, x, 10, 7, 7, leaf("oak")); strew(t, 14, 44, ["short_grass", "fern", "short_grass"]); } },
  "Rock Troll": { side: 1, near: 2, sky: "cavern", far: "rocks", skin: ["cobbled_deepslate"], ground: rise(6, 10, 1),
    cast: [["rock_troll", "strain", "adult", 0, 2.2, 3.4, 40, 0], ["rock_troll", "walk", "adult", 0, 4.2, 7, -20, 0]],
    dress(t) { rock(t, 5, 3, 1, 1, "cobbled_deepslate"); t.at(0, 6, 0, 7, 1, 3, "cobbled_deepslate"); t.at(6, 9, 6, 10, 1, 5, "cobbled_deepslate"); t.at(0, 10, 0, 10, 1, 4, "deepslate_bricks"); for (const [x, v, h] of [[1, 5, 2], [4, 8, 1]]) t.at(x, v, x, v, t.H - h, t.H - 1, "dripstone_block"); } },
  // night. An alien sleeps beside its lamp
  "Chupacabra": { near: 3, side: -1, sky: "night", far: "dunes", skin: ["sand", "red_sand", "coarse_dirt"], ground: rise(7, 10, 1),
    cast: [["chupacabra", "pounce", "adult", 0, 3.5, 5.7, 66, 1.3], ["alien_dome", "sleep", "adult", 0, 5.9, 3.5, -20, 0], ["alien_gun", "run", "adult", 0, 8.4, 3.5, 70, 0]],
    dress(t) { t.at(8, 2, 8, 2, 1, 1, "lantern"); t.at(1, 9, 1, 9, t.g(1, 9) + 1, t.g(1, 9) + 3, "cactus", "sand"); t.at(10, 9, 10, 9, t.g(10, 9) + 1, t.g(10, 9) + 2, "cactus", "sand"); strew(t, 8, 9, ["deadbush"]); } },
  // the whole gang, one of each kind, round a hole they have just come out of
  "Evil Fucking Skeletons": { near: 1, sky: "storm", far: "hills", skin: ["podzol", "coarse_dirt", "dirt_with_roots"], ground: rise(7, 10, 1),
    cast: [["evil_skeleton", "jawbone", "adult", 0, 2.4, 3.2, 40, 0], ["evil_skeleton", "thighbone", "adult", 1, 7.4, 4.2, -36, 0], ["evil_skeleton", "spare_arm", "adult", 2, 3.9, 6.2, 6, 0], ["evil_skeleton", "legless", "adult", 3, 6.5, 2.2, 30, 0], ["evil_skeleton", "legs", "adult", 4, 6.2, 6.6, -20, 0]],
    dress(t) { for (const [x, v, h] of [[1, 8, 2], [4, 9, 2], [7, 8, 1]]) { t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + h, "mossy_cobblestone"); t.at(x, v - 1, x, v - 1, t.g(x, v - 1), t.g(x, v - 1), "coarse_dirt"); } t.at(0, 10, 0, 10, 2, 6, "spruce_log"); t.at(1, 10, 2, 10, 6, 6, 'spruce_log ["pillar_axis"="x"]'); t.at(8, 7, 8, 7, 1, 1, "bone_block"); t.at(0, 5, 0, 5, 1, 1, "soul_lantern"); strew(t, 12, 61, ["deadbush", "brown_mushroom", "fern"]); } },
  // the burnt ones, where they were burnt
  "Marrow Skeletons": { near: 1, sky: "hell", far: "pit", skin: ["netherrack", "soul_soil", "crimson_nylium"], ground: rise(6, 10, 2),
    cast: [["marrow_skeleton", "jawbone", "adult", 0, 1.9, 3.2, 46, 0], ["marrow_skeleton", "thighbone", "adult", 1, 4.6, 7.9, 10, 0], ["marrow_skeleton", "spare_arm", "adult", 2, 7.3, 5, -30, 0], ["marrow_skeleton", "legless", "adult", 3, 5.8, 2.6, -40, 0], ["marrow_skeleton", "legs", "adult", 4, 2.6, 6.4, 30, 0]],
    dress(t) { for (const [x, v, h] of [[0, 9, 6], [8, 8, 4], [8, 10, 7]]) t.at(x, v, x, v, 1, h, "basalt"); for (const [x, v] of [[1, 9], [3, 10], [7, 9]]) t.at(x, v, x, v, t.g(x, v), t.g(x, v), "shroomlight"); t.at(0, 6, 0, 6, 1, 1, "bone_block"); t.at(8, 7, 8, 7, 1, 1, "soul_lantern"); } },
  // ---- below, in one cavern 13 high: Nyarlathotep before the visitor (17 wide, 12 deep), the Hydra to the left (23 wide), Humbaba to the right (15 wide)
  "Nyarlathotep": { sky: "hell", far: "pit", skin: ["blackstone", "soul_soil", "basalt"], ground: rise(9, 12, 1),
    cast: [["nyarlathotep_phase3", "loom", "adult", 1, 8.5, 5.9, 0, 0]],
    dress(t) { for (const [x, v, h] of [[1, 9, 7], [15, 9, 5], [2, 1, 2], [14, 1, 3]]) { t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + h, "polished_basalt"); t.at(x, v, x, v, t.g(x, v) + h + 1, t.g(x, v) + h + 1, "gilded_blackstone"); } for (const [x, v] of [[4, 11], [8, 11], [12, 11]]) t.at(x, v, x, v, 2, 3, "crying_obsidian"); } },
  // in profile: nobody sees how long it is from the front
  "Pale Hydra": { sky: "hell", far: "pit", skin: ["netherrack", "crimson_nylium", "soul_soil"], ground: rise(9, 12, 2),
    cast: [["hydra_1", "coil", "adult", 0, 13.65, 5.9, -74, 0]],
    dress(t) { ribs(t, 12, 17, 10, 3); t.at(3, 10, 3, 10, 2, 6, "basalt"); t.at(5, 11, 6, 11, 3, 4, "nether_wart_block"); t.at(1, 9, 1, 9, 1, 2, "bone_block"); t.at(16, 1, 16, 1, 1, 1, "bone_block"); } },
  // somebody has found his cave
  "Humbaba": { side: 1, sky: "cavern", far: "rocks", skin: ["blackstone", "soul_soil", "netherrack"], ground: rise(9, 13, 1),
    cast: [["look_humbaba_phase4", "stand", "adult", 0, 7.6, 5.4, 16, 0], ["idiot", "stand", "adult", 0, 3.2, 3.8, -16, 0], ["idiot", "tilt", "adult", 0, 12.3, 4.6, 18, 0]],
    dress(t) { for (const [x, v, h] of [[0, 10, 5], [14, 11, 6], [13, 4, 2], [1, 4, 3]]) t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + h, "basalt"); for (const [x, v] of [[2, 2], [9, 2], [12, 6], [3, 6]]) t.at(x, v, x, v, 1, 1, "bone_block"); for (const x of [0, 14]) t.at(x, 1, x, 1, 1, 1, "soul_lantern"); strew(t, 6, 40, ["brown_mushroom"]); } },
};
const apart = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), DIM = 20, seenAs = new WeakMap();
/** A scene as it is built: moved closer by `near`, and in the colours its star stands out from. DIM: nearer than this (CIELAB) two colours run into one another. */
export function staged(d) {
  if (seenAs.has(d)) return seenAs.get(d);
  const k = d.near ?? 0, r = d.side ?? 0, c = d.cast[0], tone = STILLS[c[0]].tone, mine = tone[Math.min(c[3], tone.length - 1)], off = (b) => (TONES[b] ? apart(TONES[b], mine) : 99);
  const best = [...new Set(d.skin)].sort((a, b) => off(b) - off(a)), skin = d.skin.filter((b) => b === best[0] || off(b) >= DIM);
  const worst = (pale) => Math.min(...paint(d.sky, d.far, pale).map(off)), out = { ...d, skin, pale: !!d.sky && !d.sea && worst(true) > worst(false), cast: k || r ? d.cast.map((q) => q.map((n, i) => (i === 5 ? n - k : i === 4 ? n + r : n))) : d.cast };
  if (k || r) {
    out.ground = (x, v) => d.ground(x - r, v + k); if (d.stream) out.stream = d.stream.map((v) => v - k); if (d.pool) out.pool = [d.pool[0] + r, d.pool[1] - k, d.pool[2], d.pool[3]];
    out.dress = (t) => d.dress({ ...t, W: t.W - r, L: -r, g: (x, v) => t.g(x + r, v - k), at: (x, v, x2, v2, ...q) => t.at(x + r, v - k, x2 + r, v2 - k, ...q), soft: (x, v, x2, v2, ...q) => t.soft(x + r, v - k, x2 + r, v2 - k, ...q), plant: (x, v, b) => t.plant(x + r, v - k, b) });
  }
  seenAs.set(d, out); return out;
}
const TURN = { east: (u, v) => [u, v], west: (u, v) => [-u, -v], south: (u, v) => [-v, u], north: (u, v) => [v, -u], basement: (u, v) => [u, v] };      // basement: seen from its passage, looking south
/** The still members of an exhibit: where and how each stands. front = the depth of its glass. */
export function cast(e, front, d = DIORAMAS[e.title]) {
  if (!d) return undefined;
  const D = staged(d);
  const [ox, oz] = TURN[e.wing](0, e.side), at = seat(e, front);                         // into the room; to the visitor's right is (-oz, ox)
  return D.cast.map(([mob, pose, age, coat, x, v, face, up], i) => {
    const S = STILLS[mob], [wx, wz] = at(x, v), a = (face * Math.PI) / 180, dx = -ox * Math.cos(a) - oz * Math.sin(a), dz = -oz * Math.cos(a) + ox * Math.sin(a), h = heights(D)(Math.floor(x), Math.floor(v));
    return { id: "qol:still_" + mob, alive: "qol:" + mob, name: e.title.length > 20 ? mob : e.title, tag: `qolzoo_still_${e.wing}${e.floor}${e.side > 0 ? "b" : "a"}${e.u0}_${i}`, w: S.w, h: S.h, spot: { x: wx, z: wz }, y: e.y + 1 + h + up,
      still: { pose: S.poses.indexOf(pose), coat, age: S.ages.includes(age) ? age : undefined, yaw: Math.round((Math.atan2(-dx, dz) * 180) / Math.PI) } };
  });
}
const heights = (D) => (x, v) => Math.max(0, D.ground(x, v)) + (D.raised ? 1 : 0);          // raised: upstairs with water, whose bed needs a block under it
/** From the visitor's x, v to the world. seat: a point (x 0 = the inside of the left wall, v 0 = behind the glass). cell: a block. */
const index = (e, front) => { const [ox, oz] = TURN[e.wing](0, e.side), [ux, uz] = TURN[e.wing](1, 0), flip = ux * -oz + uz * ox < 0; return (x, v) => TURN[e.wing](flip ? e.u1 - 1 - x : e.u0 + 1 + x, e.side * (front + 1 + v)); };
export const seat = (e, front) => { const at = index(e, front); return (x, v) => at(x - 0.5, v - 0.5).map((k) => k + 0.5); };
export const cell = index;
const SKIES = { day: ["light_blue_concrete", "light_blue_concrete", "blue_concrete"], dawn: ["pink_terracotta", "light_blue_terracotta", "light_blue_concrete"], evening: ["orange_concrete", "orange_terracotta", "magenta_terracotta"], storm: ["light_gray_concrete", "cyan_terracotta", "gray_concrete"], night: ["blue_terracotta", "black_concrete", "black_concrete"], water: ["blue_concrete", "blue_concrete", "light_blue_concrete"], cavern: ["gray_concrete", "black_concrete", "black_concrete"], mars: ["orange_terracotta", "orange_terracotta", "orange_concrete"], hell: ["red_terracotta", "red_nether_brick", "black_concrete"] };
const FAR = { forest: ["green_concrete", "green_terracotta"], jungle: ["green_concrete", "lime_terracotta"], mesa: ["brown_terracotta", "red_terracotta"], dunes: ["yellow_terracotta", "brown_terracotta"], hills: ["cyan_terracotta", "gray_terracotta"], sea: ["blue_concrete", "light_blue_concrete"], reef: ["blue_terracotta", "cyan_terracotta"], rocks: ["black_concrete", "gray_terracotta"], earth: ["brown_concrete", "brown_terracotta"], pit: ["black_concrete", "blackstone"] };
// the same in mist, as the painters of such halls do it: behind a dark coat the distance is pale
const MIST = { forest: ["lime_terracotta", "smooth_stone"], jungle: ["lime_terracotta", "smooth_stone"], mesa: ["orange_terracotta", "white_terracotta"], dunes: ["sandstone", "smooth_sandstone"], hills: ["andesite", "smooth_stone"], sea: ["light_blue_concrete", "smooth_stone"], reef: ["cyan_terracotta", "light_blue_terracotta"], rocks: ["andesite", "stone"], earth: ["packed_mud", "light_gray_terracotta"], pit: ["orange_terracotta", "brown_terracotta"] };
const LOW = { night: "light_blue_terracotta", cavern: "stone", storm: "light_gray_concrete", evening: "white_terracotta", dawn: "white_terracotta" };      // and the sky over it
/** What stands behind the animals: near range, far range, the lowest sky. */
const paint = (sky, far, pale) => [...(pale ? MIST[far] : FAR[far]), (pale && LOW[sky]) || SKIES[sky][0]];
/** A painted distance on the back wall: sky in three tones, two ranges behind one another. at(i, y0, y1, block), i = 0 .. n - 1. */
export function backdrop(at, n, high, sky, far, seed, pale = false) {
  const [near, back, low] = paint(sky, far, pale), S = [low, ...SKIES[sky].slice(1)];
  for (let i = 0; i < n; i++) { const wob = (s, k) => Math.sin((i + seed * 3) / s + k); const t1 = Math.round(high * 0.45 + wob(3, 1) * 0.6), t2 = Math.round(high * 0.75 + wob(4, 2) * 0.6), h2 = Math.max(1, Math.round(high * 0.36 + wob(2.4, 0) * high * 0.13)), h1 = Math.max(1, Math.round(high * 0.2 + wob(1.7, 3) * high * 0.09));
    at(i, 1, t1, S[0]); if (t2 > t1) at(i, t1 + 1, t2, S[1]); if (high > t2) at(i, t2 + 1, high, S[2]); at(i, 1, h2, back); at(i, 1, h1, near); if (sky === "night" && hash(i, seed, 3) < 0.4) at(i, high - 1 - ((hash(i, seed, 4) * 3) | 0), high - 1 - ((hash(i, seed, 4) * 3) | 0), "white_concrete"); }
  if (sky === "evening" || sky === "night") { const m = 2 + ((hash(seed, 1, 5) * (n - 5)) | 0), y = Math.round(high * 0.62); at(m, y, y + 1, sky === "night" ? "white_concrete" : "yellow_concrete"); at(m + 1, y, y + 1, sky === "night" ? "white_concrete" : "yellow_concrete"); }
}
// What grows by itself in each kind of land, after the scene's own things: [low plants for the front corners, a tall one for the sides and the back]. No flowers, so nothing blooms beside an animal that never saw a flower. Mars and the nests stay bare.
const GROWS = { forest: [["fern", "short_grass", "moss_carpet"], "large_fern"], jungle: [["fern", "moss_carpet", "fern"], "large_fern"], hills: [["short_grass", "fern", "short_grass"], "tall_grass"], mesa: [["short_dry_grass", "deadbush"], "tall_dry_grass"], dunes: [["short_dry_grass", "deadbush"], "tall_dry_grass"], reef: [["seagrass"], "kelp"], rocks: [["moss_carpet"], undefined] };
const EARTH = /^(grass_block|podzol|moss_block|mud|dirt_with_roots|coarse_dirt)$/, SANDY = /^(sand|red_sand|coarse_dirt)$/;
/** Plants a little of it: never on the scene's own things, never where it would stand before a figure. */
function garden(d, W, D, { soil, clear, lay }) {
  const [low, tall] = (d.sky !== "mars" && GROWS[d.far]) || [[]], wild = (x, v, k) => hash(x * 3 + k, v * 5 + 1, d.cast.length * 7 + d.cast[0][0].length);
  const fits = (t, x, v) => (t === "moss_carpet" ? !SANDY.test(soil(x, v)) : /dry|deadbush/.test(t) ? SANDY.test(soil(x, v)) : /seagrass|kelp/.test(t) || EARTH.test(soil(x, v)));
  for (let v = 0; v < D; v++) for (let x = 0; x < W; x++) {
    const side = Math.min(x, W - 1 - x), front = v <= 2 && side <= 2, far = v > 2 && (side === 0 || v >= D - 2), t = front ? low[(wild(x, v, 1) * low.length) | 0] : far ? tall : undefined;
    if (t && wild(x, v, 2) < (front ? 0.5 - side * 0.1 : 0.3) && fits(t, x, v) && clear(x, v)) lay(x, v, t, t === "kelp" ? 2 + ((wild(x, v, 3) * 3) | 0) : /^(large_fern|tall_grass)$/.test(t) ? 2 : 1);
  }
}
/** Ground, water and things of one scene. put(x, v, x2, v2, y0, y1, block) in the visitor's terms; W wide, deep D, high H. */
export function stage(title, put, W, D, H, scene = DIORAMAS[title]) {
  const d = staged(scene), g = heights(d), skins = (x, v) => d.skin[(hash(x >> 1, v >> 1, title.length) * d.skin.length) | 0], wet = (x, v) => v > 0 && (d.pool ? Math.hypot((x - d.pool[0]) / d.pool[2], (v - d.pool[1]) / d.pool[3]) < 1 : d.stream ? v >= d.stream[0] && v <= d.stream[1] - 1 + Math.sin(x / 2.2) && g(x, v) === (d.raised ? 1 : 0) : false), soft = [], firm = [], taken = new Set(d.cast.flatMap((c) => { const r = Math.min(2, Math.ceil(STILLS[c[0]].w * 0.6)); const out = []; for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) out.push(Math.floor(c[4]) + a + "," + (Math.floor(c[5]) + b)); return out; }));
  if (d.sea) put(0, 0, W - 1, D - 1, 1, Math.min(d.sea, H - 1), "water");                // the ground then takes its place
  for (let v = 0; v < D; v++) for (let x = 0; x < W; x++) { const h = g(x, v), skin = skins(x, v); if (wet(x, v)) { if (d.raised) put(x, v, x, v, 0, 0, "stone"); put(x, v, x, v, h, h, "water"); continue; } if (h > 0) put(x, v, x, v, 0, h - 1, /sand/.test(skin) ? "sandstone" : "dirt"); put(x, v, x, v, h, h, skin); }
  const before = (x, v) => d.cast.some((c) => c[5] > v && Math.abs(c[4] - x - 0.5) < 1 + Math.min(1, STILLS[c[0]].w * 0.3));
  const clip = (l) => (x, v, x2, v2, y0, y1, t) => { x = Math.max(0, x); v = Math.max(0, v); x2 = Math.min(W - 1, x2); v2 = Math.min(D - 1, v2); y1 = Math.min(H - 1, y1); if (x <= x2 && v <= v2 && y0 <= y1) l.push([x, v, x2, v2, y0, y1, t]); };
  const at = clip(firm); d.dress({ W, D, H, L: 0, g: (x, v) => g(Math.max(0, Math.min(W - 1, x)), Math.max(0, Math.min(D - 1, v))), at: (x, v, x2, v2, y0, y1, t, under) => { at(x, v, x2, v2, y0, y1, t); if (under) put(x, v, x2, v2, y0 - 1, y0 - 1, under); for (let a = x; a <= x2; a++) for (let b = v; b <= v2; b++) taken.add(a + "," + b); }, soft: clip(soft),
    plant: (x, v, t) => { const k = x + "," + v; if (x < 0 || v < 0 || x >= W || v >= D || taken.has(k) || (t === "waterlily") !== wet(x, v) || (t !== "waterlily" && before(x, v))) return; taken.add(k); soft.unshift([x, v, x, v, g(x, v) + 1, g(x, v) + 1, t]); } });
  garden(d, W, D, { soil: (x, v) => (H < 7 && /sand$/.test(skins(x, v)) ? "sandstone" : skins(x, v)), clear: (x, v) => !taken.has(x + "," + v) && !wet(x, v) && !before(x, v) && !(d.sea && g(x, v) + 2 > d.sea),
    lay: (x, v, t, high) => { const y = g(x, v) + 1; if (high === 1) return soft.unshift([x, v, x, v, y, y, t]); if (t === "kelp") return soft.unshift([x, v, x, v, y, Math.min(y + high, d.sea - 1), t]); soft.unshift([x, v, x, v, y, y, t], [x, v, x, v, y + 1, y + 1, `${t} ["upper_block_bit"=true]`]); } });
  for (const o of soft) put(...o); for (const o of firm) put(...o);
}
