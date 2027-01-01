// NATURE, the island of the zoo's own dimension (qol:zoo), as plain lists of block fills [x0, y0, z0, x1, y1, z1, block] in the order they are placed. Pure: no game, so the test can read it.
// READ .synaptic/knowledge/game/zoo-spirit.md BEFORE CHANGING ANYTHING IN THE ZOO: what is sacred and who owns which ground.
// In the middle the plaza, where one arrives, with the pavilion over the stair down to the living animals (zoo_safari.js). Paths leave it for the residence, the cliffs, the woods and the lake, four avenues for the road round the island and the lands beyond.
// The land itself, hills, water, woods and plots, is worked out in zoo_island.js; past it four lands go on for ever (zoo_terrain.js), which is why this island keeps its place while museum, games and tests have dimensions of their own (zoo_isles.js).
import { FLOOR, slab, stair } from "./zoo_base.js";
import { safari, safariPlan } from "./zoo_safari.js";
import * as O from "./zoo_outdoors.js";
export { FLOOR } from "./zoo_base.js";
const F = FLOOR;
export const LAB = { x0: 97, x1: 123, z0: 85, z1: 121, high: 10, board: 99, front: 101, stand: { x: 110.5, y: F + 1, z: 88.5 }, post: { x: 107, y: F + 1, z: 90 },
  pen: { x0: 99, x1: 121, z0: 103, z1: 118 } };   // the test hall on the Tests island (zoo_lab.js): stand at the north end and look south
export const CORE = 128;                          // what stands on the island stays inside this square
export const HALF = 224;                          // the island is -HALF .. HALF - 1 both ways
export const PLAZA = 20, AVENUE = 28;             // how far the plaza reaches, and where the land takes its paths over (zoo_island.js)
/** The pavilion west on the plaza: under its roof the stair to the safari begins. into: from there it goes down, westward. */
export const PAVILION = { x0: -31, x1: -21, z0: 10, z1: 16, into: -24 };

const noise = (a, b) => (Math.imul(a, 73856093) ^ Math.imul(b, 19349663) ^ Math.imul(a + b, 83492791)) >>> 7;
/** What zoo.js tends here: only the living ones under the ground. Rooms with figures are on the museum island (zoo_museum.js). */
export function plan(data) { const wild = safariPlan(data); return { boxes: wild.flatMap((r) => r.members), safari: wild, rooms: [], plates: [{ sign: { x: PAVILION.x1 + 1, y: F + 2, z: PAVILION.z0 }, title: "LIVING\nANIMALS", face: 5 }] }; }
export const land = () => [{ x0: -HALF, x1: HALF - 1, z0: -HALF, z1: HALF - 1 }];

const DARK = "deepslate_tiles", BUFF = "smooth_sandstone", BASE = "tuff_bricks", leaf = (t) => `${t} ["persistent_bit"=true]`;
/** The round plaza: a fountain one can walk across, a compass rose, benches and trees, and the ways out. */
function plaza(box) {
  for (let x = -PLAZA; x <= PLAZA; x++) { const w = Math.floor(Math.sqrt(Math.max(0, (PLAZA + 0.5) ** 2 - x * x))), i = Math.floor(Math.sqrt(Math.max(0, (PLAZA - 1.5) ** 2 - x * x))); box(x, F, -w, x, F, w, BUFF); if (Math.abs(x) < PLAZA - 1) box(x, F, -i, x, F, i, "polished_andesite"); }
  box(-3, F, -3, 3, F, 3, "water"); box(-3, F, -1, 3, F, 1, "smooth_stone"); box(-1, F, -3, 1, F, 3, "smooth_stone");
  for (let x = -9; x <= 9; x++) for (let z = -9; z <= 9; z++) { const a = Math.abs(x), b = Math.abs(z), r = Math.hypot(x, z); if (r < 4.6) continue; const long = Math.min(a, b) <= (9.5 - Math.max(a, b)) * 0.45, short = Math.abs(a - b) <= 1 && r < 8.2, ring = r > 8.8 && r < 9.8; if (long || short || ring) box(x, F, z, x, F, z, long ? ((x > 0) === (z > 0) || !x || !z ? "blue_terracotta" : DARK) : short ? "polished_deepslate" : "yellow_terracotta"); }
  box(0, F, 0, 0, F, 0, "sea_lantern");
  for (const s of [-1, 1]) {                                                                                  // four ways straight out, four towards the corners
    const q = [s * (PLAZA - 1), s * (AVENUE + 1)].sort((a, b) => a - b); box(q[0], F, -3, q[1], F, 3, "grass_path"); box(-3, F, q[0], 3, F, q[1], "grass_path");
    for (const e of [-1, 1]) for (let i = 14; i <= 34; i++) { const x = [s * i, s * (i + 2)].sort((a, b) => a - b), z = [e * i, e * (i + 2)].sort((a, b) => a - b); box(x[0], F, z[0], x[1], F, z[1], "grass_path"); }
  }
  for (const [x, z] of [[-6, -17], [6, -17], [6, 17], [-6, 17], [17, -6], [17, 6], [-17, -6], [-17, 6]]) O.lampPost(box, F, x, z);
  for (const s of [-1, 1]) { box(8, F + 1, s * 15, 10, F + 1, s * 15, "dark_oak_planks"); box(s < 0 ? -10 : 15, F + 1, s < 0 ? -15 : 8, s < 0 ? -8 : 15, F + 1, s < 0 ? -15 : 10, "dark_oak_planks"); }
  for (const [x, z, h, w] of [[9, -25, 5, "oak"], [-9, -25, 6, "birch"], [25, 9, 6, "oak"], [25, -9, 5, "birch"], [9, 25, 6, "birch"], [-9, 26, 5, "oak"], [-26, -9, 6, "oak"]]) O.tree(box, F, x, z, h, w);
}
/** Over the head of the stair: dark posts, a hipped roof, a rail round the opening and a board that says who lives below. */
function pavilion(box) {
  const p = PAVILION; box(p.x1 + 1, F, p.z0, -14, F, p.z1, BUFF);
  box(p.x0, F, p.z0, p.x1, F, p.z1, BASE);
  for (let i = 0; i <= 6; i++) { const x = p.into - i; if (i) box(x, F - i + 1, p.z0 + 2, x, F, p.z1 - 2, "air"); box(x, F - i, p.z0 + 2, x, F - i, p.z1 - 2, stair("stone_brick", "+x", false)); }      // the paving is opened again over the steps
  for (const z of [p.z0 + 1, p.z1 - 1]) { box(p.x0 + 1, F + 1, z, p.into, F + 1, z, "stone_brick_wall"); } box(p.x0 + 1, F + 1, p.z0 + 1, p.x0 + 1, F + 1, p.z1 - 1, "stone_brick_wall");
  for (const x of [p.x0, -26, p.x1]) for (const z of [p.z0, p.z1]) { box(x, F + 1, z, x, F + 1, z, BASE); box(x, F + 2, z, x, F + 5, z, "dark_oak_log"); }
  for (let k = 0; k < 3; k++) { box(p.x0 - 1 + k, F + 6 + k, p.z0 - 1 + k, p.x1 + 1 - k, F + 6 + k, p.z1 + 1 - k, k === 2 ? DARK : slab("deepslate_tile", false)); box(p.x0 + k, F + 6 + k, p.z0 + k, p.x1 - k, F + 6 + k, p.z1 - k, DARK); }
  box(p.x0 + 2, F + 6, p.z0 + 2, p.x1 - 2, F + 7, p.z1 - 2, "air"); box(-26, F + 6, 13, -26, F + 7, 13, "iron_chain"); box(-26, F + 5, 13, -26, F + 5, 13, 'lantern ["hanging"=true]');
  for (const z of [p.z0, p.z1]) box(p.x1 + 1, F + 1, z + (z === p.z0 ? -1 : 1), p.x1 + 1, F + 1, z + (z === p.z0 ? -1 : 1), leaf("azalea_leaves_flowered"));
  const s = plan({ mobs: [] }).plates[0].sign; box(s.x, s.y, s.z, s.x, s.y, s.z, 'wall_sign ["facing_direction"=5]'); box(s.x + 1, F + 4, s.z, s.x + 1, F + 4, s.z, "light_block_15");
}

/** What is built on the land: the walls to climb and the waterfall, north-east; the residence; the pond in the woods. Hills, woods, trail and lake are land (zoo_island.js). */
export function grounds() {
  const ops = [], box = (...o) => { ops.push(o); }, water = (x0, x1, y, z0, z1) => box(x0, y, z0, x1, y, z1, "water"), tools = { box, stair, slab, F };
  O.crags(tools);
  for (let i = 1; i <= 8; i++) { if (i > 1) box(35 + i, F + 1, -100, 35 + i, F + i - 1, -96, "stone_bricks"); box(35 + i, F + i, -100, 35 + i, F + i, -96, stair("stone_brick", "+x", false)); }
  water(83, 85, F + 24, -112, -102); water(82, 86, F + 16, -101, -94); water(82, 86, F + 8, -93, -84); water(80, 88, F, -83, -72); water(34, 40, F, -112, -106);
  O.residence(tools);
  water(-124, -117, F, -64, -56);
  return ops;
}

/** The test hall of the Tests island (zoo_isles.js): closed and plain, so that only what the test puts in it costs anything. box(x0, y0, z0, x1, y1, z1, block) */
export function hall(box) {
  const l = LAB, roof = F + l.high, half = (l.x0 + l.x1) / 2;
  box(l.x0, F, l.z0, l.x1, roof, l.z1, "stone_bricks"); box(l.x0 + 1, F + 1, l.z0 + 1, l.x1 - 1, roof - 1, l.z1 - 1, "white_concrete");
  box(l.x0 + 2, F + 1, l.z0 + 2, l.x1 - 2, roof - 1, l.z1 - 2, "air"); box(l.x0 + 2, F, l.z0 + 2, l.x1 - 2, F, l.z1 - 2, "light_gray_concrete");
  for (let z = l.front; z < l.z1 - 1; z += 5) box(l.x0 + 2, F, z, l.x1 - 2, F, z, "white_concrete");   // a line every five blocks, to judge sizes by
  for (let x = half - 10; x <= half + 10; x += 5) box(x, F, l.front, x, F, l.z1 - 2, "white_concrete");
  for (let z = l.z0 + 5; z < l.z1 - 2; z += 5) for (const x of [half - 7, half, half + 7]) box(x, roof - 1, z, x, roof - 1, z, "sea_lantern");
  for (const y of [F + 4, F + 7]) for (const x of [half - 9, half - 3, half + 3, half + 9]) box(x, y, l.z0 + 2, x, y, l.z1 - 2, "light_block_15");
  for (const [x, z] of [[l.x0, l.z0], [l.x1, l.z0], [l.x0, l.z1], [l.x1, l.z1], [half - 3, l.z0], [half + 3, l.z0]]) box(x, F + 1, z, x, roof, z, "polished_andesite");
  box(half - 1, F + 1, l.z0, half + 1, F + 3, l.z0 + 1, "air"); box(half - 1, F, l.z0, half + 1, F, l.z0 + 1, "smooth_stone");
  ["lime_concrete", "yellow_concrete", "red_concrete"].forEach((c, i) => box(half + 2 - i * 3, F + 5, l.z0, half + 4 - i * 3, F + 5, l.z0, c));   // a gauge over the door
  box(half - 6, F + 5, l.board, half + 6, F + 8, l.board, "black_concrete");                                    // the board hangs from the roof
  for (const x of [half - 5, half + 5]) box(x, F + 9, l.board, x, F + 9, l.board, "iron_chain");
  box(l.x0 + 2, F + 1, l.front, l.x1 - 2, roof - 1, l.front, "barrier");                                         // nobody walks out of the test
  box(l.post.x, l.post.y, l.post.z, l.post.x, l.post.y, l.post.z, "qol:lab_post");
}

export function design(p) {
  const ops = grounds(), box = (...o) => { ops.push(o); };
  plaza(box);
  safari(p, box, { stair, noise, top: F, from: PAVILION.into });
  pavilion(box);
  return ops;
}
