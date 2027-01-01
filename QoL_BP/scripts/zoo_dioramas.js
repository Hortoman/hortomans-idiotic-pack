// THE SCENES OF THE MUSEUM ISLAND: still models in action poses, each species in a small piece of its world. Pure: no game.
// ONE BODY A SPECIES, and only those with `"show": "museum"` in tools/roster.json: no older design beside a new one, no other animal as an extra or as prey. One scene per species; the title is its name on the sign.
// A scene is written as the visitor sees it: x = left to right, v = steps in from the low edge, y = above the floor; face 0 = looks at the visitor, 90 = to his right, -90 = to his left.
//   HE COMES FROM THE LEFT. In the rooms where he comes from the right the whole scene is mirrored (zoo_rooms.js), so that every star looks his way.
//   RULES (tools/museum_check.py measures them in the pose and through every move): the star, first of the cast, within 45 degrees of whoever stands before the room, nobody over 90; feet within a tenth of a block of the ground;
//   nobody touches a wall, the ceiling or a neighbour; two blocks of air round the star. A room is made as large as its animal needs, not the other way round. Keep the ground flat under an animal.
//   cast: [still, pose, age, coat, x, v, face, blocks above the ground]. Poses: make_stills.py, which also says how far a pose must be lifted to stand on its feet. ground(x, v) = height of the ground (0 = the floor). dress(t): t.at(x, v, x2, v2, y0, y1, block) above the floor.
//   Floor and painted distance are picked so that the star's coat stands out, and the button plays its moves. labels: [x, name] small plates on the low edge. mid: the column of the pedestal, if not 2; eye: the one a visitor of the map stands before, if not the middle. CASTE: names of those that are not simply called like their room.
import { STILLS, TONES } from "./zoo_stills.js";
const hash = (a, b, s) => { let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const leaf = (t) => `${t}_leaves ["persistent_bit"=true]`;
const rise = (from, to, high) => (x, v) => Math.round(high * Math.max(0, Math.min(1, (v - from) / (to - from))));
/** A tree fern, a boulder: the small things every scene needs. */
const fernTree = (t, x, v, h, wood = "jungle") => { const y = t.g(x, v); t.at(x, v, x, v, y + 1, y + h, `${wood}_log`); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { t.soft(x + a, v + b, x + a, v + b, y + h + 1, y + h + 1, leaf(wood)); t.soft(x + 2 * a, v + 2 * b, x + 2 * a, v + 2 * b, y + h, y + h + 1, leaf(wood)); } t.soft(x, v, x, v, y + h + 1, y + h + 1, leaf(wood)); };
const rock = (t, x, v, r, h, kind = "stone") => { for (let y = 0; y < h; y++) { const w = Math.max(0, Math.round(r - y * r / h)); t.at(x - w, v, x + w, v, t.g(x, v) + 1 + y, t.g(x, v) + 1 + y, kind); t.at(x, v - w, x, v + w, t.g(x, v) + 1 + y, t.g(x, v) + 1 + y, y % 2 ? "andesite" : kind); } };
/** A track: one print each time in another block of the ground, left and right of the way it went. */
const track = (t, from, to, n, wide, block) => { const [a, b] = from, [c, d] = to, L = Math.hypot(c - a, d - b) || 1; for (let i = 0; i < n; i++) { const k = i / (n - 1), w = (i % 2 ? 1 : -1) * wide, x = Math.floor(a + (c - a) * k - ((d - b) / L) * w), v = Math.floor(b + (d - b) * k + ((c - a) / L) * w); if (x >= 0 && v >= 0 && x < t.W && v < t.D) t.at(x, v, x, v, t.g(x, v), t.g(x, v), block); } };
/** What is left of a big animal: backbone along x, ribs standing up on both sides. */
const ribs = (t, x, x2, v, high) => { const y = t.g(x, v) + 1; t.at(x, v, x2, v, y, y, 'bone_block ["pillar_axis"="x"]'); for (let a = x; a < x2; a += 2) for (const b of [-1, 1]) t.at(a, v + b, a, v + b, y, y + high - 1 - (b < 0 ? 1 : 0), "bone_block"); };
const strew = (t, n, seed, list) => { for (let i = 0; i < n; i++) { const x = (hash(i, 1, seed) * t.W) | 0, v = (hash(i, 2, seed) * t.D) | 0; t.plant(x, v, list[i % list.length]); } };
/** A nest in miniature, cut in half towards the visitor. rows: from the top down, a letter a block: in `solid` it is earth, three deep; in `rooms` a chamber: open in front, its content one step in, dark behind. A space is nothing at all. Only to look at, made of blocks. */
function cutNest(t, x0, v0, rows, solid, rooms, back) {
  rows.forEach((row, i) => { const y = rows.length - i; let run = 0; while (run < row.length) { const c = row[run]; let end = run; while (row[end + 1] === c) end++; const a = x0 + run, b = x0 + end; run = end + 1;
    if (solid[c]) t.at(a, v0, b, v0 + 2, y, y, solid[c]); else if (c !== " ") { t.at(a, v0 + 2, b, v0 + 2, y, y, back); if (rooms[c]) t.at(a, v0 + 1, b, v0 + 1, y, y, rooms[c]); } } });
}
export const CASTE = { mantis: "Female Mantis", mantis_male: "Male Mantis", ant_queen: "Queen Ant", soldier_ant: "Soldier Ant", worker_ant: "Worker Ant", ant_larva: "Ant Larva", look_termite_queen: "Termite Queen", look_termite_king: "Termite King", look_termite_jaws: "Jaw Soldier", look_termite_glue: "Glue Soldier", look_termite_worker: "Termite Worker",
  look_beetle_adult: "Dung Beetle", look_beetle_ball: "Dung Beetle with its Ball", look_rhino_male: "Rhinoceros Beetle, male", look_rhino_female: "Rhinoceros Beetle, female", look_rhino_grub: "Rhinoceros Beetle, grub" };
const NIGHTLIGHT = "light_block_15", EGGS = 'turtle_egg ["turtle_egg_count"="four_egg"]';

export const DIORAMAS = {
  // ---- the hall: 15 deep, 10 high
  // the salt lake that kept so many of them: crust over soft mud, one that never got out, and a bull who will not have anybody near it
  "Diprotodon": { sky: "day", far: "hills", skin: ["calcite", "diorite", "calcite"], ground: (x, v) => (v > 12 ? 1 : 0),
    cast: [["look_diprotodon_adult", "charge", "adult", 0, 6.2, 5.4, -14, 0], ["look_diprotodon_adult", "eat", "adult", 1, 11.4, 9.6, -40, 0]],
    dress(t) { for (let x = 0; x < t.W; x++) for (let v = 6; v < 13; v++) { const r = Math.hypot((x - 3.5) / 3.6, (v - 10) / 2.6); if (r < 1) t.at(x, v, x, v, 0, 0, r < 0.75 ? "mud" : "packed_mud"); } ribs(t, 2, 5, 10, 2); track(t, [13, 14], [7, 7], 9, 0.8, "packed_mud"); t.at(13, 12, 13, 12, 1, 6, "stripped_birch_log"); t.at(11, 12, 12, 12, 5, 5, 'stripped_birch_log ["pillar_axis"="x"]'); for (const [x, v] of [[0, 13], [1, 14], [14, 9], [8, 13]]) t.soft(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + 1, leaf("azalea")); } },
  // it pulls a trunk to pieces for the bark; another one sleeps beside what is left of yesterday's
  "Palorchestes": { sky: "day", far: "forest", skin: ["podzol", "grass_block", "coarse_dirt"], ground: rise(12, 14, 1),
    cast: [["look_palorchestes_adult", "rake", "adult", 0, 8, 6.6, -36, 0], ["look_palorchestes_adult", "sleep", "adult", 2, 11.2, 11, 20, 0]],
    dress(t) { t.at(4, 3, 4, 4, 1, 8, "stripped_oak_log"); t.at(4, 3, 4, 4, 7, 9, "oak_log"); t.at(3, 2, 3, 2, 1, 1, "oak_wood"); t.at(5, 1, 6, 1, 1, 1, 'stripped_oak_log ["pillar_axis"="x"]'); fernTree(t, 1, 12, 5, "oak"); fernTree(t, 13, 13, 4, "oak"); strew(t, 26, 36, ["fern", "short_grass", "fern"]); } },
  // dinner at the mound; the other one has heard somebody come, and is a ball now
  "Pangolin": { sky: "night", far: "jungle", skin: ["dirt_with_roots", "moss_block", "podzol"], ground: rise(11, 14, 1),
    cast: [["look_pangolin_adult", "tongue", "adult", 0, 7.6, 7, -34, 0], ["look_pangolin_adult", "curl", "adult", 2, 9.6, 3.6, 0, 0]],
    dress(t) { t.at(3, 1, 3, 3, 1, 3, "packed_mud"); t.at(2, 2, 4, 2, 1, 2, "packed_mud"); t.at(3, 2, 3, 2, 4, 5, "packed_mud"); t.at(4, 3, 4, 3, 1, 1, "packed_mud"); fernTree(t, 1, 11, 5); fernTree(t, 11, 12, 4); t.at(6, 12, 9, 12, 1, 1, 'jungle_log ["pillar_axis"="x"]'); strew(t, 22, 37, ["fern", "brown_mushroom", "fern"]); } },
  // the echidna train: she walks in front, the others hope. One has sat down to smell who is there
  "Echidna": { sky: "dawn", far: "forest", skin: ["podzol", "grass_block", "coarse_dirt"], ground: rise(12, 14, 1),
    cast: [["look_echidna_adult", "walk", "adult", 2, 4.4, 3.6, -20, 0], ["look_echidna_adult", "walk", "adult", 0, 5.6, 7.2, -18, 0], ["look_echidna_adult", "walk", "adult", 3, 6.8, 10.8, -18, 0], ["look_echidna_adult", "trunk", "adult", 1, 9.8, 5.2, -8, 0]],
    dress(t) { t.at(9, 10, 12, 10, 1, 1, 'oak_log ["pillar_axis"="x"]'); t.at(10, 11, 11, 11, 1, 1, 'oak_log ["pillar_axis"="x"]'); fernTree(t, 1, 12, 5, "oak"); strew(t, 28, 38, ["short_grass", "fern", "short_grass", "brown_mushroom"]); } },
  // a limestone cave with a hole in its roof: claws like hers have marked such walls, and the floor is full of what fell in. She has the floor, the other one the ledge
  "Thylacoleo": { sky: "cavern", far: "rocks", skin: ["calcite", "diorite", "calcite"], ground: (x, v) => (v > 8 && x > 5 ? 2 : v > 8 && x > 3 ? 1 : 0),
    cast: [["look_thylacoleo_adult", "bite", "adult", 0, 5.4, 5, -20, 0], ["look_thylacoleo_adult", "drop", "adult", 2, 9.4, 11.6, -20, 0]],
    dress(t) { t.at(0, 12, 2, 14, 1, 7, "calcite"); t.at(3, 13, 4, 14, 2, 4, "diorite"); t.at(0, 8, 0, 11, 1, 2, "diorite"); t.at(1, 9, 1, 9, 1, 9, "dripstone_block"); for (const [x, v, h] of [[0, 4, 3], [3, 7, 2], [6, 13, 2], [11, 6, 3], [11, 2, 2], [8, 7, 1]]) t.at(x, v, x, v, 10 - h, 9, "dripstone_block"); t.at(4, 9, 7, 12, 9, 9, "light_blue_concrete"); for (const [x, v] of [[3, 9], [8, 10], [5, 13]]) t.at(x, v, x, v, 9, 9, leaf("azalea")); ribs(t, 9, 11, 4, 2); t.at(1, 2, 1, 2, 1, 1, "bone_block"); t.at(11, 1, 12, 1, 1, 1, 'bone_block ["pillar_axis"="x"]'); } },
  // two of them over one rib, and neither will let go of it
  "Whollydooleya": { sky: "storm", far: "hills", skin: ["mud", "grass_block", "coarse_dirt"], ground: rise(8, 13, 2),
    cast: [["look_whollydooleya_adult", "scream", "adult", 0, 8, 3.8, -36, 0], ["look_whollydooleya_adult", "brawl", "adult", 1, 3.6, 4.4, 56, 0]],
    dress(t) { t.at(5, 2, 6, 2, 1, 1, 'bone_block ["pillar_axis"="x"]'); t.at(5, 6, 8, 6, 1, 1, 'bone_block ["pillar_axis"="x"]'); for (const x of [5, 7]) t.at(x, 7, x, 7, 1, 2, "bone_block"); fernTree(t, 1, 11, 5, "mangrove"); fernTree(t, 11, 11, 4, "mangrove"); strew(t, 28, 35, ["fern", "short_grass", "brown_mushroom"]); } },
  // it stands in the shallows, and something has moved
  "Baryonyx": { sky: "day", far: "hills", skin: ["sand", "gravel", "sand"], ground: rise(11, 14, 2), stream: [0.5, 4.4],
    cast: [["look_baryonyx_concept", "strike", "adult", 0, 9.6, 7.2, -30, 0]],
    dress(t) { fernTree(t, 15, 12, 5, "mangrove"); fernTree(t, 1, 12, 5, "mangrove"); for (const [x, v, h] of [[1, 2, 3], [0, 3, 2], [14, 1, 3], [15, 2, 2], [13, 3, 2]]) t.at(x, v, x, v, 1, h, "bamboo_block"); t.at(2, 6, 4, 6, 1, 1, 'stripped_spruce_log ["pillar_axis"="x"]'); track(t, [15, 9], [11, 7.5], 4, 0.6, "packed_mud"); strew(t, 26, 3, ["waterlily"]); } },
  // as tall as the boughs it wants: it stands on its hind legs and pulls them down
  "Megatherium": { sky: "dawn", far: "forest", skin: ["grass_block", "podzol", "moss_block"], ground: rise(12, 14, 1),
    cast: [["look_megatherium_adult", "harvest", "adult", 1, 10, 8, -28, 0]],
    dress(t) { t.at(2, 4, 2, 4, 1, 8, "oak_log"); t.at(3, 4, 5, 4, 8, 8, 'oak_log ["pillar_axis"="x"]'); for (const [a, b, c, d, y0, y1] of [[0, 2, 5, 6, 9, 9], [1, 3, 6, 5, 8, 8], [5, 3, 6, 4, 7, 7]]) t.soft(a, b, c, d, y0, y1, leaf("oak")); t.at(4, 2, 5, 2, 1, 1, leaf("oak")); fernTree(t, 15, 13, 5, "oak"); fernTree(t, 1, 13, 4, "oak"); strew(t, 30, 33, ["short_grass", "fern", "short_grass", "dandelion"]); } },
  // across the end of the hall, 27 wide, 17 deep, 12 high. A cold dry winter among the araucarias, the river frozen over: a pair, and somebody has come too near
  "Therizinosaurus": { sky: "day", far: "forest", skin: ["snow"], ground: (x, v) => (v > 14 ? 2 : v > 13 ? 1 : 0),
    cast: [["look_therizinosaurus_canon", "warn", "adult", 0, 10.4, 7, 8, 0], ["look_therizinosaurus_canon", "stand", "adult", 1, 20, 8.6, -26, 0]],
    dress(t) { for (let v = 0; v < t.D - 3; v++) { const x = Math.round(13 + Math.sin(v / 2) * 1.5 - v * 0.15); t.at(x - 1, v, x + 1, v, 0, 0, "packed_ice"); } track(t, [14, 0], [13, 9], 9, 0.7, "blue_ice"); for (const [x, v, h] of [[1, 13, 8], [5, 14, 6], [13, 15, 7], [21, 15, 6], [25, 13, 8], [25, 3, 4]]) { fernTree(t, x, v, h, "spruce"); t.soft(x - 1, v, x + 1, v, t.g(x, v) + h + 2, t.g(x, v) + h + 2, "snow"); } t.at(0, 2, 2, 2, 1, 1, 'spruce_log ["pillar_axis"="x"]'); rock(t, 24, 8, 1, 2); rock(t, 1, 8, 1, 2); } },

  // ---- the insect house: 15 deep, 11 high
  // a dangerous courtship: he comes from behind, she has seen him
  "Mantis": { sky: "dawn", far: "dunes", skin: ["sand", "smooth_sandstone", "coarse_dirt"], ground: rise(11, 14, 2),
    cast: [["mantis", "threat", "adult", 1, 6, 6.4, -24, 0], ["mantis_male", "creep", "adult", 0, 12.6, 7.6, -52, 0]],
    dress(t) { fernTree(t, 15, 12, 5, "acacia"); fernTree(t, 1, 12, 6, "acacia"); rock(t, 11, 12, 1, 2, "red_sandstone"); strew(t, 28, 21, ["short_dry_grass", "deadbush", "short_dry_grass"]); } },
  // the largest of them all waits under the ferns
  "Gigatitan": { sky: "dawn", far: "jungle", skin: ["moss_block", "podzol", "mud"], ground: rise(12, 14, 1),
    cast: [["gigatitan", "watch", "adult", 0, 8.6, 7.4, -14, 0]],
    dress(t) { fernTree(t, 1, 12, 6); fernTree(t, 15, 12, 7); fernTree(t, 8, 14, 5); t.at(1, 1, 4, 1, 1, 1, 'jungle_log ["pillar_axis"="x"]'); strew(t, 30, 29, ["fern", "short_grass", "fern", "brown_mushroom"]); } },
  // two males, one branch. She digs, and leaves them to it
  "Rhinoceros beetles": { sky: "evening", far: "jungle", skin: ["podzol", "moss_block", "dirt_with_roots"], ground: rise(8, 12, 1), mid: 6, labels: [[3, "Grub"], [11, "Female"]],
    cast: [["look_rhino_male", "lift", "adult", 0, 7.5, 3.5, -38, 1], ["look_rhino_male", "brace", "adult", 0, 4.5, 3.5, 50, 1], ["look_rhino_female", "dig", "adult", 0, 9.6, 2.2, -20, 0], ["look_rhino_grub", "coil", "adult", 0, 2.6, 1.4, 10, 0], ["look_rhino_grub", "coil", "adult", 0, 1.6, 2.4, 30, 0]],
    dress(t) { t.at(3, 3, 9, 3, 1, 1, 'jungle_log ["pillar_axis"="x"]'); t.at(0, 9, 4, 9, 1, 2, 'jungle_log ["pillar_axis"="x"]'); fernTree(t, 11, 10, 5); fernTree(t, 1, 12, 5); strew(t, 24, 28, ["fern", "short_grass", "brown_mushroom", "fern"]); } },
  "Dung beetles": { sky: "day", far: "hills", skin: ["grass_block", "coarse_dirt", "grass_block"], ground: rise(8, 12, 1),
    cast: [["look_beetle_ball", "push", "adult", 0, 4, 4, -14, 0], ["look_beetle_ball", "dance", "adult", 0, 8.6, 5, -20, 0], ["look_beetle_adult", "walk", "adult", 0, 9.6, 2, -36, 0], ["look_beetle_adult", "toss", "adult", 0, 1.6, 7, 10, 0]],
    dress(t) { t.at(10, 7, 12, 8, 1, 1, "mud"); t.at(11, 7, 12, 8, 2, 2, "mud"); t.at(12, 8, 12, 8, 3, 3, "mud"); strew(t, 30, 27, ["short_grass", "dandelion", "short_grass", "oxeye_daisy"]); } },
  // the workers bring leaves, the soldiers look at whoever comes, the queen has the middle; beside them their nest, cut in half
  "Leafcutter ants": { sky: "cavern", far: "earth", skin: ["dirt", "coarse_dirt", "dirt_with_roots"], ground: (x) => (x < 12 ? 1 : 0), mid: 7, eye: 9, labels: [[2, "Worker"], [4, "Queen"], [9, "Larva"], [11, "Soldier"]],
    cast: [["ant_queen", "rest", "adult", 0, 5.4, 6.2, -14, 0], ["worker_ant", "carry", "adult", 0, 1.8, 1.6, 48, 0], ["worker_ant", "carry", "adult", 0, 3.6, 1.5, 50, 0], ["worker_ant", "carry", "adult", 0, 5.6, 1.3, 42, 0], ["worker_ant", "walk", "adult", 0, 7.8, 1.5, -60, 0], ["soldier_ant", "guard", "adult", 0, 11, 2.6, -40, 0], ["soldier_ant", "guard", "adult", 0, 1.9, 8.4, 20, 0], ["ant_larva", "lie", "adult", 0, 9, 4.2, -20, 0], ["ant_larva", "curl", "adult", 0, 9.9, 4.9, 10, 0], ["ant_larva", "lie", "adult", 0, 8.8, 5.6, -40, 0]],
    dress(t) { for (const [x, v, h] of [[9, 9, 2], [10, 10, 3], [8, 11, 2], [11, 11, 2]]) { t.at(x, v, x, v, 2, h + 1, "white_wool"); } t.at(0, 4, 0, 4, 2, 3, leaf("jungle")); t.at(0, 12, 2, 13, 2, 4, "dirt"); for (const [x, v] of [[2, 6], [6, 9], [4, 12], [9, 5]]) t.at(x, v, x, v, t.H - 1, t.H - 1, "hanging_roots");
      cutNest(t, 12, 5, ["      mm mm      ", "    mmmmommmm    ", "=======#o#=======", "#ggg###oo####ggg#", "#gGgoooo##ooogGg#", "#####o##oo######", "##bbbb###oo#ggg##", "##eeeboo##oogGg##", "######o#qqqqq####", "#rrrooo#qqqqqoo##", "#RRR####Qqqq#####"], { m: "coarse_dirt", "=": "grass_block", "#": "dirt" }, { G: "white_wool", e: EGGS, Q: "red_nether_brick", R: "podzol" }, "brown_terracotta");
      t.at(21, 6, 23, 6, 1, 1, "red_terracotta"); t.at(20, 6, 20, 6, 1, 2, "red_nether_brick"); t.at(22, 6, 24, 6, 2, 2, "red_terracotta"); for (const [x, y] of [[13, 7], [25, 7], [24, 4]]) t.at(x, 6, x + 2, 6, y, y, "white_wool"); for (const [x, y] of [[14, 8], [26, 8], [25, 5], [21, 3], [15, 5], [14, 2]]) t.at(x, 5, x, 5, y, y, NIGHTLIGHT); } },
  // the royal pair in the middle, the two kinds of soldiers before them, workers all round; beside them their mound, cut in half
  "Termites": { sky: "cavern", far: "earth", skin: ["mud", "podzol", "mud"], ground: (x) => (x < 12 ? 1 : 0), mid: 7, eye: 9, labels: [[1, "Jaw Soldier"], [3, "Glue Soldier"], [5, "Queen"], [9, "King"], [11, "Worker"]],
    cast: [["look_termite_queen", "lay", "adult", 0, 5.6, 3.2, -8, 0], ["look_termite_king", "bow", "adult", 0, 8.8, 2, -44, 0], ["look_termite_jaws", "snap", "adult", 0, 1.5, 1.6, 0, 0], ["look_termite_jaws", "drum", "adult", 0, 2, 4, 20, 0], ["look_termite_glue", "squirt", "adult", 0, 3.4, 1.5, 8, 0], ["look_termite_worker", "walk", "adult", 0, 10.9, 1.5, -60, 0], ["look_termite_worker", "gnaw", "adult", 0, 10.6, 3.4, -30, 0], ["look_termite_worker", "walk", "adult", 0, 8.4, 4.4, -70, 0], ["look_termite_worker", "gnaw", "adult", 0, 3.4, 5.6, 40, 0]],
    dress(t) { t.at(9, 6, 11, 6, 2, 2, 'stripped_oak_log ["pillar_axis"="x"]'); t.at(0, 8, 2, 11, 2, 4, "packed_mud"); t.at(0, 9, 1, 11, 5, 6, "packed_mud"); t.at(6, 11, 8, 12, 2, 5, "packed_mud");
      cutNest(t, 13, 5, ["      cc       ", "     mcc       ", "     mccm      ", "    mmccm  m   ", "    mmccmm mm  ", "   mmccccmmmm  ", "  mmfffcfffmm  ", "  mFFFccFFFmmm ", " mmmeebqqqbmmm ", " mmFFmkQQqmFFmm", "mmmcccccccccmmm"], { m: "packed_mud" }, { F: "brown_mushroom_block", e: EGGS, k: "brown_terracotta", Q: "bone_block" }, "brown_terracotta");
      for (const [x, y] of [[20, 9], [20, 6], [17, 4], [22, 4], [20, 3], [16, 2], [24, 2], [18, 1]]) t.at(x, 5, x, 5, y, y, NIGHTLIGHT); } },

  // ---- the house of gods and monsters: above 11 wide, 12 deep, 8 high. Only figures, never the real thing
  // a natural habitat
  "Idiot": { sky: "day", far: "hills", skin: ["grass_block", "grass_block", "coarse_dirt"], ground: () => 1,
    cast: [["idiot", "tilt", "adult", 0, 4, 2.6, -12, 0], ["idiot", "stand", "adult", 0, 6.6, 2.2, -4, 0], ["idiot", "fall", "adult", 0, 5.2, 4.2, 20, 0], ["idiot", "stand", "adult", 0, 2.6, 5.2, 8, 0], ["idiot", "tilt", "adult", 0, 8.2, 4.8, -20, 0]],
    dress(t) { t.at(8, 7, 8, 7, 2, 2, "melon_block"); t.at(2, 9, 8, 9, 2, 2, "oak_fence"); strew(t, 9, 46, ["dandelion", "short_grass", "poppy", "short_grass"]); } },
  "Rock Troll": { sky: "cavern", far: "rocks", skin: ["cobbled_deepslate"], ground: rise(9, 11, 1),
    cast: [["rock_troll", "strain", "adult", 0, 4, 3.6, -22, 0], ["rock_troll", "walk", "adult", 0, 7.6, 6.4, -16, 0]],
    dress(t) { rock(t, 8, 2, 1, 1, "cobbled_deepslate"); t.at(0, 8, 0, 9, 1, 4, "cobbled_deepslate"); t.at(10, 9, 10, 10, 1, 6, "cobbled_deepslate"); t.at(1, 10, 2, 10, 1, 3, "deepslate_bricks"); for (const [x, v, h] of [[2, 6, 2], [6, 9, 1], [9, 4, 2]]) t.at(x, v, x, v, t.H - h, t.H - 1, "dripstone_block"); } },
  // it was a tree a moment ago
  "Tree Lurker": { sky: "night", far: "forest", skin: ["grass_block", "podzol", "grass_block"], ground: rise(9, 11, 1),
    cast: [["tree_lurker", "reach", "adult", 0, 5.4, 5, -14, 0]],
    dress(t) { for (const [x, v] of [[1, 9], [9, 10], [5, 10]]) t.at(x, v, x, v, 1, 7, "oak_log"); for (let x = 0; x < t.W; x++) t.soft(x, 9, x, 11, 7, 7, leaf("oak")); strew(t, 18, 44, ["short_grass", "fern", "short_grass"]); } },
  // night in the desert, and it has heard you
  "Chupacabra": { sky: "night", far: "dunes", skin: ["sand", "red_sand", "coarse_dirt"], ground: rise(9, 11, 1),
    cast: [["chupacabra", "pounce", "adult", 0, 5.6, 5, -22, 0]],
    dress(t) { t.at(9, 2, 9, 2, 1, 1, "lantern"); t.at(1, 9, 1, 9, 1, 3, "cactus", "sand"); t.at(9, 9, 9, 9, 1, 2, "cactus", "sand"); t.at(3, 10, 4, 10, 1, 1, 'bone_block ["pillar_axis"="x"]'); strew(t, 9, 9, ["deadbush"]); } },
  // the whole gang, one of each kind, round a hole they have just come out of
  "Evil Fucking Skeletons": { sky: "storm", far: "hills", skin: ["podzol", "coarse_dirt", "dirt_with_roots"], ground: rise(9, 11, 1),
    cast: [["evil_skeleton", "jawbone", "adult", 0, 3, 3.6, -12, 0], ["evil_skeleton", "legless", "adult", 3, 5.9, 1.9, -6, 0], ["evil_skeleton", "thighbone", "adult", 1, 8.4, 4.2, -30, 0], ["evil_skeleton", "spare_arm", "adult", 2, 5.7, 6, -6, 0], ["evil_skeleton", "legs", "adult", 4, 2.8, 7.2, 10, 0]],
    dress(t) { for (const [x, v, h] of [[1, 9, 2], [5, 10, 2], [8, 9, 1]]) { t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + h, "mossy_cobblestone"); t.at(x, v - 1, x, v - 1, t.g(x, v - 1), t.g(x, v - 1), "coarse_dirt"); } t.at(10, 11, 10, 11, 2, 7, "spruce_log"); t.at(8, 11, 9, 11, 7, 7, 'spruce_log ["pillar_axis"="x"]'); t.at(9, 7, 9, 7, 1, 1, "bone_block"); t.at(0, 6, 0, 6, 1, 1, "soul_lantern"); strew(t, 14, 61, ["deadbush", "brown_mushroom", "fern"]); } },
  // the burnt ones, where they were burnt
  "Marrow Skeletons": { sky: "hell", far: "pit", skin: ["netherrack", "soul_soil", "crimson_nylium"], ground: rise(9, 11, 2),
    cast: [["marrow_skeleton", "jawbone", "adult", 0, 3, 3.8, -12, 0], ["marrow_skeleton", "legless", "adult", 3, 5.6, 1.9, -20, 0], ["marrow_skeleton", "spare_arm", "adult", 2, 8.4, 4.4, -30, 0], ["marrow_skeleton", "thighbone", "adult", 1, 5.6, 6.2, 0, 0], ["marrow_skeleton", "legs", "adult", 4, 8, 7.4, -16, 0]],
    dress(t) { for (const [x, v, h] of [[0, 9, 6], [10, 8, 4], [9, 11, 7]]) t.at(x, v, x, v, 1, h, "basalt"); for (const [x, v] of [[1, 10], [4, 11], [8, 10]]) t.at(x, v, x, v, t.g(x, v), t.g(x, v), "shroomlight"); t.at(0, 6, 0, 6, 1, 1, "bone_block"); t.at(10, 5, 10, 5, 1, 1, "soul_lantern"); } },
  // ---- below, in one cavern 14 high: the Hydra across its end, Nyarlathotep to the right of whoever comes down, Humbaba to the left
  "Nyarlathotep": { sky: "hell", far: "pit", skin: ["blackstone", "soul_soil", "basalt"], ground: () => 0,
    cast: [["nyarlathotep_phase3", "loom", "adult", 1, 10, 9.4, -16, 0]],
    dress(t) { for (const [x, v, h] of [[1, 16, 8], [18, 16, 6], [1, 1, 3], [18, 2, 4]]) { t.at(x, v, x, v, 1, h, "polished_basalt"); t.at(x, v, x, v, h + 1, h + 1, "gilded_blackstone"); } for (const [x, v] of [[5, 18], [10, 18], [15, 18]]) t.at(x, v, x, v, 1, 3, "crying_obsidian"); } },
  "Pale Hydra": { sky: "hell", far: "pit", skin: ["netherrack", "crimson_nylium", "soul_soil"], ground: () => 0,
    cast: [["hydra_1", "coil", "adult", 0, 16.6, 16.4, -28, 0]],
    dress(t) { ribs(t, 2, 7, 24, 4); t.at(29, 25, 29, 25, 1, 7, "basalt"); t.at(27, 27, 28, 27, 1, 3, "nether_wart_block"); t.at(1, 20, 1, 20, 1, 2, "bone_block"); t.at(28, 4, 28, 4, 1, 1, "bone_block"); t.at(29, 10, 29, 11, 1, 2, "nether_wart_block"); } },
  // the last of his shapes, in his cave
  "Humbaba": { sky: "cavern", far: "rocks", skin: ["blackstone", "soul_soil", "netherrack"], ground: () => 0,
    cast: [["look_humbaba_phase4", "sweep", "adult", 0, 9, 8, -14, 0]],
    dress(t) { for (const [x, v, h] of [[1, 13, 6], [18, 14, 7], [18, 4, 3], [1, 4, 3]]) t.at(x, v, x, v, 1, h, "basalt"); for (const [x, v] of [[3, 2], [15, 2], [16, 8], [3, 9]]) t.at(x, v, x, v, 1, 1, "bone_block"); for (const x of [0, 19]) t.at(x, 1, x, 1, 1, 1, "soul_lantern"); strew(t, 6, 40, ["brown_mushroom"]); } },
};
const apart = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), DIM = 20, seenAs = new WeakMap();
/** A scene in the colours its star stands out from. DIM: nearer than this (CIELAB) two colours run into one another. */
export function staged(d) {
  if (seenAs.has(d)) return seenAs.get(d);
  const c = d.cast[0], tone = STILLS[c[0]].tone, mine = tone[Math.min(c[3], tone.length - 1)], off = (b) => (TONES[b] ? apart(TONES[b], mine) : 99);
  const best = [...new Set(d.skin)].sort((a, b) => off(b) - off(a)), skin = d.skin.filter((b) => b === best[0] || off(b) >= DIM);
  const worst = (pale) => Math.min(...paint(d.sky, d.far, pale).map(off)), out = { ...d, skin, pale: worst(true) > worst(false) };
  seenAs.set(d, out); return out;
}
const TURN = { south: (u, v) => [-v, u], end: (u, v) => [u, v] };      // a room beside the walk of a house that runs south; a room across its end
/** The still members of a room: where and how each stands. front = the depth of its low edge. Each is lifted until its feet are on the ground (`foot`, measured by make_stills.py). */
export function cast(e, front, d = DIORAMAS[e.title]) {
  const D = staged(d), [ox, oz] = TURN[e.wing](0, e.side), [rx, rz] = e.mirror ? [oz, -ox] : [-oz, ox], at = seat(e, front);      // o: into the room; r: where x grows
  return D.cast.map(([mob, pose, age, coat, x, v, face, up], i) => {
    const S = STILLS[mob], [wx, wz] = at(x, v), a = (face * Math.PI) / 180, dx = -ox * Math.cos(a) + rx * Math.sin(a), dz = -oz * Math.cos(a) + rz * Math.sin(a), k = S.poses.indexOf(pose);
    return { id: "qol:still_" + mob, alive: "qol:" + mob, name: CASTE[mob] ?? e.title, tag: `qolzoo_still_${e.wing}${e.floor}${e.side > 0 ? "b" : "a"}${e.u0}_${i}`, w: S.w, h: S.h, spot: { x: wx, z: wz }, y: e.y + 1 + heights(D)(Math.floor(x), Math.floor(v)) + up + (S.foot?.[k] ?? 0),
      still: { pose: k, coat, age: S.ages.includes(age) ? age : undefined, yaw: Math.round((Math.atan2(-dx, dz) * 180) / Math.PI) } };
  });
}
const heights = (D) => (x, v) => Math.max(0, D.ground(x, v));
/** From the visitor's x, v to the world. seat: a point (x 0 = the inside of the left wall, v 0 = behind the low edge). cell: a block. In a mirrored room x runs the other way. */
export const cell = (e, front) => { const [ox, oz] = TURN[e.wing](0, e.side), [ux, uz] = TURN[e.wing](1, 0), flip = (ux * -oz + uz * ox < 0) !== !!e.mirror; return (x, v) => TURN[e.wing](flip ? e.u1 - 1 - x : e.u0 + 1 + x, e.side * (front + 1 + v)); };
export const seat = (e, front) => { const at = cell(e, front); return (x, v) => at(x - 0.5, v - 0.5).map((k) => k + 0.5); };
const SKIES = { day: ["light_blue_concrete", "light_blue_concrete", "blue_concrete"], dawn: ["pink_terracotta", "light_blue_terracotta", "light_blue_concrete"], evening: ["orange_concrete", "orange_terracotta", "magenta_terracotta"], storm: ["light_gray_concrete", "cyan_terracotta", "gray_concrete"], night: ["blue_terracotta", "black_concrete", "black_concrete"], cavern: ["gray_concrete", "black_concrete", "black_concrete"], hell: ["red_terracotta", "red_nether_brick", "black_concrete"] };
const FAR = { forest: ["green_concrete", "green_terracotta"], jungle: ["green_concrete", "lime_terracotta"], mesa: ["brown_terracotta", "red_terracotta"], dunes: ["yellow_terracotta", "brown_terracotta"], hills: ["cyan_terracotta", "gray_terracotta"], sea: ["blue_concrete", "light_blue_concrete"], rocks: ["black_concrete", "gray_terracotta"], earth: ["brown_concrete", "brown_terracotta"], pit: ["black_concrete", "blackstone"] };
// the same in mist, as the painters of such halls do it: behind a dark coat the distance is pale
const MIST = { forest: ["lime_terracotta", "smooth_stone"], jungle: ["lime_terracotta", "smooth_stone"], mesa: ["orange_terracotta", "white_terracotta"], dunes: ["sandstone", "smooth_sandstone"], hills: ["andesite", "smooth_stone"], sea: ["light_blue_concrete", "smooth_stone"], rocks: ["andesite", "stone"], earth: ["packed_mud", "light_gray_terracotta"], pit: ["orange_terracotta", "brown_terracotta"] };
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
// What grows by itself in each kind of land, after the scene's own things: [low plants for the front corners, a tall one for the sides and the back]. No flowers, so nothing blooms beside an animal that never saw a flower. The nests stay bare.
const GROWS = { forest: [["fern", "short_grass", "moss_carpet"], "large_fern"], jungle: [["fern", "moss_carpet", "fern"], "large_fern"], hills: [["short_grass", "fern", "short_grass"], "tall_grass"], mesa: [["short_dry_grass", "deadbush"], "tall_dry_grass"], dunes: [["short_dry_grass", "deadbush"], "tall_dry_grass"], rocks: [["moss_carpet"], undefined] };
const EARTH = /^(grass_block|podzol|moss_block|mud|dirt_with_roots|coarse_dirt)$/, SANDY = /^(sand|red_sand|coarse_dirt)$/;
/** Plants a little of it: never on the scene's own things, never where it would stand before a figure. */
function garden(d, W, D, { soil, clear, lay }) {
  const [low, tall] = GROWS[d.far] ?? [[]], wild = (x, v, k) => hash(x * 3 + k, v * 5 + 1, d.cast.length * 7 + d.cast[0][0].length);
  const fits = (t, x, v) => (t === "moss_carpet" ? !SANDY.test(soil(x, v)) : /dry|deadbush/.test(t) ? SANDY.test(soil(x, v)) : EARTH.test(soil(x, v)));
  for (let v = 0; v < D; v++) for (let x = 0; x < W; x++) {
    const side = Math.min(x, W - 1 - x), front = v <= 2 && side <= 2, far = v > 2 && (side === 0 || v >= D - 2), t = front ? low[(wild(x, v, 1) * low.length) | 0] : far ? tall : undefined;
    if (t && wild(x, v, 2) < (front ? 0.5 - side * 0.1 : 0.3) && fits(t, x, v) && clear(x, v)) lay(x, v, t, /^(large_fern|tall_grass)$/.test(t) ? 2 : 1);
  }
}
/** Ground, water and things of one scene. put(x, v, x2, v2, y0, y1, block) in the visitor's terms; W wide, deep D, high H. */
export function stage(title, put, W, D, H, scene = DIORAMAS[title]) {
  const d = staged(scene), g = heights(d), skins = (x, v) => d.skin[(hash(x >> 1, v >> 1, title.length) * d.skin.length) | 0], wet = (x, v) => v > 0 && !!d.stream && v >= d.stream[0] && v <= d.stream[1] - 1 + Math.sin(x / 2.2) && g(x, v) === 0, soft = [], firm = [], taken = new Set(d.cast.flatMap((c) => { const r = Math.min(2, Math.ceil(STILLS[c[0]].w * 0.6)); const out = []; for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) out.push(Math.floor(c[4]) + a + "," + (Math.floor(c[5]) + b)); return out; }));
  for (let v = 0; v < D; v++) for (let x = 0; x < W; x++) { const h = g(x, v), skin = skins(x, v); if (wet(x, v)) { put(x, v, x, v, h, h, "water"); continue; } if (h > 0) put(x, v, x, v, 0, h - 1, /sand/.test(skin) ? "sandstone" : "dirt"); put(x, v, x, v, h, h, skin); }
  const before = (x, v) => d.cast.some((c) => c[5] > v && Math.abs(c[4] - x - 0.5) < 1 + Math.min(1, STILLS[c[0]].w * 0.3));
  const clip = (l) => (x, v, x2, v2, y0, y1, t) => { x = Math.max(0, x); v = Math.max(0, v); x2 = Math.min(W - 1, x2); v2 = Math.min(D - 1, v2); y1 = Math.min(H - 1, y1); if (x <= x2 && v <= v2 && y0 <= y1) l.push([x, v, x2, v2, y0, y1, t]); };
  const at = clip(firm); d.dress({ W, D, H, g: (x, v) => g(Math.max(0, Math.min(W - 1, x)), Math.max(0, Math.min(D - 1, v))), at: (x, v, x2, v2, y0, y1, t, under) => { at(x, v, x2, v2, y0, y1, t); if (under) put(x, v, x2, v2, y0 - 1, y0 - 1, under); for (let a = x; a <= x2; a++) for (let b = v; b <= v2; b++) taken.add(a + "," + b); }, soft: clip(soft),
    plant: (x, v, t) => { const k = x + "," + v; if (x < 0 || v < 0 || x >= W || v >= D || taken.has(k) || (t === "waterlily") !== wet(x, v) || (t !== "waterlily" && before(x, v))) return; taken.add(k); soft.unshift([x, v, x, v, g(x, v) + 1, g(x, v) + 1, t]); } });
  garden(d, W, D, { soil: skins, clear: (x, v) => !taken.has(x + "," + v) && !wet(x, v) && !before(x, v),
    lay: (x, v, t, high) => { const y = g(x, v) + 1; if (high === 1) return soft.unshift([x, v, x, v, y, y, t]); soft.unshift([x, v, x, v, y, y, t], [x, v, x, v, y + 1, y + 1, `${t} ["upper_block_bit"=true]`]); } });
  for (const o of soft) put(...o); for (const o of firm) put(...o);
}
