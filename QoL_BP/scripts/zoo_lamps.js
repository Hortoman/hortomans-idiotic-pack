// THE LIGHT OF THE ISLANDS: lamps and unseen light laid over an island once it stands, as a list of its own. Pure: no game. Who lays it: zoo_isle.js.
// WHY APART: an island whose list of blocks changes is cleared and built anew, with everything a player put there. This list is only added, in seconds, and nothing is cleared: a world that exists gets it on the next visit.
// So every row must leave alone what is not its own: ` keep` fills air only, ` replace x` changes only the block x. tests/light_test.mjs says what falls short, tests/light_map.mjs works the light out.
// A lamp taken from this list again stays in the worlds that have it: lay `air replace <lamp>` at its place.
import { FLOOR as F, slab } from "./zoo_base.js";
import { GROUND, pantheon, STAGE } from "./pantheon.js";
import { ZOO } from "./zoo_data.js";
import { DIORAMAS } from "./zoo_dioramas.js";
import { HOUSE } from "./zoo_bugs.js";
import { COURT, EAST, PLACES, PLAZA, SOUTH, TRACK, WEST } from "./zoo_games.js";
import { PIT, TEMPLE } from "./zoo_gods.js";
import { PAVILION, plan as naturePlan } from "./zoo_land.js";
import { HALL, museumPlan } from "./zoo_museum.js";
import { lampPost, STANDS } from "./zoo_outdoors.js";
import { DEPTH } from "./zoo_safari.js";
import { AXIS, HALL as ROUND, LONG } from "./zoo_sewer.js";

const GLOW = "light_block_15 keep", DIM = "light_block_13 keep", PALE = "light_block_11 keep", SOFT = "light_block_12 keep", HANGING = 'lantern ["hanging"=true] keep', MOOD = /^(night|cavern)$/;
// what a house sets into its own stone: the lamp, and the blocks it takes the place of in the corner posts and in the low edge before a scene
const SET = { hall: ["sea_lantern", "tuff_bricks", "deepslate_tile_slab"], insects: ["ochre_froglight", "dark_oak_log", "dark_oak_slab"], gods: ["shroomlight", "polished_blackstone_bricks", "polished_blackstone_brick_slab"] };
function scene(box, e) {
  const { X, y, u0, u1, front, back } = e, s = e.end ? 1 : e.side, [lamp, post, edge] = SET[e.house], glow = MOOD.test(DIORAMAS[e.title].sky) ? DIM : GLOW;
  const at = (a, b, v, y0, t) => { const q = e.end ? [X + a, v, X + b, v] : [X - s * v, a, X - s * v, b]; box(Math.min(q[0], q[2]), y + y0, q[1], Math.max(q[0], q[2]), y + y0, q[3], t); };
  if (!e.open) for (const u of [u0, u1]) at(u, u, front, 4, `${lamp} replace ${post}`);
  for (const u of [u0 + 1, u1 - 1]) at(u, u, front, 1, `${lamp} replace ${edge}`);
  for (let v = front + 2; v < back - 1; v += 4) at(u0 + 2, u1 - 2, v, 4, glow);
  for (const m of e.members) { const x = Math.floor(m.spot.x), z = Math.floor(m.spot.z), q = Math.ceil(m.y - 0.01); for (const up of [0, m.h > 2 ? 2 : 1]) box(x, q + up, z, x, q + up, z, glow); }
  // Therizinosaurus pilot: unobtrusive interior key, wall-sconce, and backdrop fill so faces, flanks, feet, corners and upper scenery stay bright across both patrol paths without touching other rooms or player blocks
  if (e.title === "Therizinosaurus") {
    for (const v of [front + 6, front + 12]) for (const u of [u0, u1]) at(u, u, v, 6, `${lamp} replace clay`);
    for (const v of [front + 2, front + 6, front + 10, front + 14]) at(u0 + 2, u1 - 2, v, 9, glow);
    for (const v of [front + 4, front + 8, front + 12]) at(u0 + 3, u1 - 3, v, 2, SOFT);
    for (const y0 of [4, 9]) { at(u0 + 1, u1 - 1, back - 2, y0, glow); for (const u of [u0 + 1, u1 - 1]) box(X + u, y + y0, front + 2, X + u, y + y0, back - 2, glow); }
  }
}
// unseen light in lines just over head height: one on every line of xs, from z0 to z1
const lines = (box, xs, y, z0, z1, t = GLOW) => { for (const x of xs) box(x, y, z0, x, y, z1, t); }, rows = (box, zs, y, x0, x1, t = GLOW) => { for (const z of zs) box(x0, y, z, x1, y, z, t); };
const post = (box, x, z) => lampPost((...o) => box(...o.slice(0, 6), o[6] + " keep"), F, x, z), every = (a, b, step) => Array.from({ length: Math.floor((b - a) / step) + 1 }, (_, i) => a + i * step);

/** A body whose own point lies under the ground its feet are on may be drawn by the light of that block: none. Half a block there keeps the ground and lets light in. */
const hollowed = (box, x, z, from, ground) => ground.forEach(([y, stone, was]) => { if (from < y + 0.9995) box(Math.floor(x), y, Math.floor(z), Math.floor(x), y, Math.floor(z), `${slab(stone, true)} replace ${was}`); });
function tests(box) { for (const s of pantheon().spots) hollowed(box, s.x, s.z, s.y, [[F + 1, "smooth_stone", STAGE], [F, "polished_andesite", GROUND]]); }

function museum(box) {
  for (const m of museumPlan().rooms.find((e) => e.title === "Idiot").members) if (m.y < F + 1.9995) { const x = Math.floor(m.spot.x), z = Math.floor(m.spot.z); hollowed(box, x, z, m.y, [[F + 1, "mossy_cobblestone", "grass_block"]]); box(x, F + 2, z, x, F + 2, z, "moss_carpet keep"); }
  for (const e of museumPlan().rooms) scene(box, e);
  // the hall, its lobby and the crossing at its end; the insect house; the gods' nave with its gate; the cavern between the scenes
  lines(box, [-4, 0, 4], F + 3, HALL.z0, HALL.z1 - 1); lines(box, every(-20, 20, 4).filter((x) => Math.abs(x) > 4), F + 3, HALL.z0 + 1, HALL.lobby - 1); rows(box, [HALL.rooms + 3], F + 3, -HALL.half - 1, HALL.half + 1);
  lines(box, [-4, 0, 4].map((v) => HOUSE.x + v), F + 3, HOUSE.z0 - 2, HOUSE.z1);
  lines(box, [-2, 2].map((v) => TEMPLE.x + v), F + 3, TEMPLE.z0 + 1, TEMPLE.z1 - 7); lines(box, [TEMPLE.x], F + 3, TEMPLE.z0 - 3, TEMPLE.z0);
  lines(box, every(-30, 30, 6).map((v) => TEMPLE.x + v), F - TEMPLE.deep + 4, PIT.z0 + 1, PIT.z1 - 1, DIM);
  // outside by night: lamps along the ways, and a little light to walk by
  for (const [x, z] of [[-5, -7], [5, -7], [-5, 3], [5, 3]]) post(box, x, z);
  for (const z of every(39, 129, 18)) for (const x of [-32, 30]) post(box, x, z);
  lines(box, [-14, -7, 0, 7, 14], F + 3, -7, HALL.z0 - 1, SOFT); lines(box, [-34, 32], F + 3, 17, 139, PALE); rows(box, [15], F + 3, TEMPLE.x - 1, HOUSE.x + 1, PALE); rows(box, [139], F + 3, -35, 33, PALE); rows(box, [HALL.rooms + 2], F + 3, -32, -25, PALE); rows(box, [HALL.rooms + 2], F + 3, 25, 30, PALE);
  for (const x of [TEMPLE.x, HOUSE.x]) lines(box, [x], F + 3, 16, 29, PALE);
}
function games(box) {
  // masts with four lamps each at the corners of the track, for whoever races or fights by night
  for (const x of [TRACK.x0 - 4, TRACK.x1 + 4]) for (const z of [TRACK.z0 - 4, TRACK.z1 + 4]) { const to = x < COURT.x0 ? 1 : -1; box(x, F + 1, z, x, F + 11, z, "deepslate_tile_wall keep"); box(Math.min(x, x + to), F + 12, z, Math.max(x, x + to), F + 13, z, "sea_lantern keep"); }
  rows(box, every(TRACK.z0 + 1, TRACK.z1, 4), F + 5, TRACK.x0, TRACK.x1);
  const { x0, x1, z0, z1 } = PLACES.find((p) => p.key === "ruins");
  rows(box, [18, SOUTH + 1], F + 3, WEST, EAST + 2, PALE); lines(box, [WEST + 1, EAST + 1], F + 3, 17, SOUTH + 2, PALE); lines(box, [51], F + 3, SOUTH, 140, PALE); lines(box, [54], F + 3, 26, 31, PALE);
  rows(box, [STANDS.south.z + 3], F + 4, STANDS.south.x0, STANDS.south.x1, PALE);
  rows(box, [12, 18, 24], F + 3, PLAZA.x0, PLAZA.x1, SOFT); rows(box, [33], F + 3, 44, 61, PALE);
  for (const y of every(F + 5, F + 29, 8)) lines(box, every(x0 + 2, x1, 6), y, z0, z1);
}
function nature(box) {
  // the stair to the living animals had no lamp at all: lamps in both its walls, every five steps
  for (let i = 8; i < F - DEPTH - 3; i += 5) { const x = PAVILION.into - i, y = F - i; for (const z of [11, 15]) box(x, y + 3, z, x, y + 3, z, "sea_lantern replace stone_bricks"); }
  for (let i = 1; i < F - DEPTH; i += 2) { const x = PAVILION.into - i, y = F - i; box(x, y + 3, 13, x, y + 3, 13, "light_block_13 keep"); }
  for (const r of naturePlan(ZOO).safari) for (const a of every(5, 47, 6)) box(r.x0 + a, r.y + 3, r.z0, r.x0 + a, r.y + 3, r.end.z1, r.key === "night" ? DIM : GLOW);
  rows(box, [11, 15], DEPTH + 3, -98, 96, DIM);
  // the sewer: a lantern on every other post of the railing, and a pale line along both banks
  for (const z of every(-50, 50, 10)) if (Math.hypot(6, z - ROUND) > 12) for (const s of [-6, 6]) box(AXIS + s, 41, z, AXIS + s, 41, z, 'lantern ["hanging"=false] keep');
  lines(box, [AXIS - 9, AXIS + 9], 42, -LONG, LONG, SOFT); for (const s of [-14, 14]) { lines(box, [AXIS + s], 42, ROUND - 8, ROUND + 8, SOFT); rows(box, [ROUND + s], 42, AXIS - 8, AXIS + 8, SOFT); }
  rows(box, [ROUND - 10, ROUND, ROUND + 10], 42, AXIS - 17, AXIS + 17, SOFT); rows(box, [58], 42, AXIS - 9, AXIS + 9, SOFT);
  // the residence: lanterns under the ceilings of both floors
  for (const [x, z] of [[71, -55], [88, -56], [79, -60], [79, -53]]) box(x, F + 4, z, x, F + 4, z, HANGING); for (const [x, z] of [[70, -55], [88, -58], [82, -54]]) box(x, F + 9, z, x, F + 9, z, HANGING);
  for (const y of [F + 3, F + 8]) rows(box, [-61, -57, -53], y, 67, 91, SOFT);
}
const LISTS = { museum, zoo: nature, games, tests }, made = new Map();
/** The lamps of an island in the order they are laid: [x0, y0, z0, x1, y1, z1, block]. Worked out once. */
export function lampsOf(key) {
  if (!made.has(key)) { const ops = []; LISTS[key]?.((...o) => ops.push(o)); made.set(key, ops); }
  return made.get(key);
}
