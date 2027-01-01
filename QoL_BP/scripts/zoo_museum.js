// THE MUSEUM ISLAND (qol:museum): three houses on one lawn, each scene with air round it. The hall for the great animals, the insect house (zoo_bugs.js), gods and monsters (zoo_gods.js). Pure: no game.
// WHO HANGS HERE: only the newest body of a species, and only who is worth stopping for. Every other body stands in the Pantheon, every living one walks in the safari. A new one: its scene in zoo_dioramas.js, its place in HALL here (or in its house), its mark "museum" in tools/roster.json.
// The visitor arrives before the hall and looks south at all three doors. What a room is and how it is put up: zoo_rooms.js. tools/museum_check.py measures every scene: who faces whom, feet on the ground, air round the animal in all its moves.
import { FLOOR as F, slab, stair } from "./zoo_base.js";
import * as O from "./zoo_outdoors.js";
import { HOUSE, housePlan, insectHouse, plate } from "./zoo_bugs.js";
import { gods, PIT, TEMPLE, templePlan, templePlate } from "./zoo_gods.js";
import { layRoom, room } from "./zoo_rooms.js";

export const MUSEUM_DIM = "qol:museum";
export const LAND = { x0: -96, x1: 95, z0: -14, z1: 146 };
export const HALL = { x: 0, z0: 30, lobby: 44, rooms: 106, z1: 112, back: 131, half: 23, end: 15 };      // facade, where the rooms begin and end, front and back of the last room
const FRONT = 6, HIGH = 10, TALL = 12, EAVES = HIGH + 1, SPRING = HIGH + 6;                             // EAVES: the flat roof over the rooms; SPRING: where the glass vault begins
const ROWS = [[44, 60, "Diprotodon", "Palorchestes"], [60, 74, "Pangolin", "Echidna"], [74, 88, "Thylacoleo", "Whollydooleya"], [88, 106, "Baryonyx", "Megatherium"]];      // from, to, who is on the west side, who on the east
/** Where the map hangs, outside on the front of the hall, right of the door; the table stands under it. */
export const WALL = { x0: -22, x1: -8, y0: F + 1, y1: F + 9, z: HALL.z0 };
export const HANG = { x: -14.5, y: F + 2.12, z: WALL.z - 0.03 }, DESK = { x: -15, y: F + 1, z: WALL.z - 2 };
/** The supply chests of the lobby, two levels, along its walls. */
export const CHESTS = [F + 1, F + 3].flatMap((y) => [...[-22, -20, -18, -16, -14, -12, 12, 14, 16, 18, 20, 22].map((x) => ({ x, y, z: HALL.lobby - 1 })), ...[-22, 22].flatMap((x) => [33, 35, 37, 39, 41].map((z) => ({ x, y, z })))]);
const UTILITIES = ["crafting_table", "furnace", "blast_furnace", "smoker", "anvil", "grindstone", "smithing_table", "enchanting_table", "brewing_stand", "cartography_table", "loom", "ender_chest"];

const hallPlan = (y) => { const all = { house: "hall", X: HALL.x, floor: 5, y }; return [...ROWS.flatMap(([u0, u1, ...who]) => who.map((title, i) => room({ ...all, title, side: i ? -1 : 1, u0, u1, front: FRONT, back: HALL.half, high: HIGH }))),
  room({ ...all, title: "Therizinosaurus", end: true, u0: 1 - HALL.end, u1: HALL.end - 1, front: HALL.z1, back: HALL.back, high: TALL })]; };
let made;
/** What stands on the island, in the shape zoo.js tends: rooms, figures (boxes) and the plates that belong to no room. keeps: tags of what somebody else looks after. Worked out once, read only. */
export const museumPlan = () => (made ??= (() => { const rooms = [...hallPlan(F), ...housePlan(F), ...templePlan(F)]; return { rooms, boxes: rooms.flatMap((r) => r.members), safari: [], plates: [plate(F), templePlate(F)], keeps: ["qolzoo_mural"] }; })());

const DARK = "deepslate_tiles", BUFF = "smooth_sandstone", BASE = "tuff_bricks", leaf = (t) => `${t} ["persistent_bit"=true]`, GLOW = "light_block_15";
const rise = (v) => Math.round(Math.sqrt(Math.max(0, 7.4 ** 2 - v * v)) * 0.8);                            // the vault over the hall
function hall(box, rooms) {
  const H = HALL, A = H.z0, B = H.rooms + 5, at = (v0, v1, z0, z1, y0, y1, t) => box(Math.min(v0, v1), F + y0, z0, Math.max(v0, v1), F + y1, z1, t), both = (v0, v1, z0, z1, y0, y1, t) => { at(-v0, -v1, z0, z1, y0, y1, t); at(v0, v1, z0, z1, y0, y1, t); };
  const ribs = [A, 37, H.lobby, 52, 60, 67, 74, 81, 88, 97, H.rooms, B];
  // floors: pale stone with dark borders, and a star round a lamp every ten steps
  at(-H.half, H.half, A, B, 0, 0, BASE); at(-H.half + 1, H.half - 1, A + 1, H.lobby - 1, 0, 0, "polished_andesite"); at(1 - H.half, H.half - 1, H.rooms + 1, B - 1, 0, 0, "polished_andesite"); at(1 - FRONT, FRONT - 1, A, H.z1 - 1, 0, 0, "polished_andesite"); both(FRONT - 1, FRONT - 1, H.lobby, H.rooms, 0, 0, DARK);
  for (let z = A + 7; z < B; z += 10) { for (let q = -3; q <= 3; q++) { const e = 3 - Math.abs(q); at(q, q, z - e, z + e, 0, 0, Math.abs(q) === 3 ? "smooth_quartz" : "polished_diorite"); } at(0, 0, z, z, 0, 0, "sea_lantern"); }
  both(12, 12, 33, 41, 0, 0, DARK); for (const z of [34, 40]) both(17, 17, z, z, 0, 0, "sea_lantern");
  // the long walls: dark foot, pale stone, a cornice, pilasters outside, and blind windows between them: the painted distance of a scene is behind them
  both(H.half, H.half, A, B, 1, 2, BASE); both(H.half, H.half, A, B, 3, EAVES, BUFF); both(H.half, H.half, A, B, EAVES + 1, EAVES + 1, slab("deepslate_tile", false));
  for (const z of ribs) { both(H.half + 1, H.half + 1, z, z, 0, EAVES, BASE); both(H.half + 1, H.half + 1, z, z, EAVES + 1, EAVES + 1, slab("deepslate_tile", false)); }
  ribs.slice(0, -1).forEach((z, i) => { const m = (z + ribs[i + 1]) >> 1, lobby = m < H.lobby; both(H.half, H.half, m - 1, m + 1, 4, 8, lobby ? "light_blue_stained_glass" : DARK); both(H.half + 1, H.half + 1, m - 1, m + 1, 3, 3, slab("deepslate_tile", true)); });
  both(H.half + 1, H.half + 1, A + 1, B - 1, 0, 0, "podzol");
  for (let z = A + 1; z < B; z++) if (!ribs.includes(z)) both(H.half + 1, H.half + 1, z, z, 1, 1, ["azalea", "fern", "flowering_azalea", "fern", "oxeye_daisy"][z % 5]);
  // flat roofs over the rooms, gravel and a dark edge; the hall between them rises through a band of windows into a vault of glass
  both(FRONT, H.half, A, B, EAVES, EAVES, "polished_andesite"); both(FRONT, H.half, A, A, EAVES, EAVES, DARK); both(FRONT, H.half, B, B, EAVES, EAVES, DARK);
  both(FRONT, FRONT, A, B, EAVES + 1, SPRING, "glass"); for (const y of [EAVES, SPRING]) both(FRONT, FRONT, A, B, y, y, DARK);
  for (const z of ribs) both(FRONT, FRONT, z, z, EAVES, SPRING, BUFF);
  for (let v = -FRONT; v <= FRONT; v++) {
    const y = SPRING + rise(v) - rise(FRONT), low = Math.min(y, Math.min(SPRING + rise(Math.abs(v) + 1) - rise(FRONT), y) + 1);
    at(v, v, A, B, Math.max(SPRING, low), y, "glass"); for (const z of ribs) at(v, v, z, z, Math.max(SPRING, low), y, DARK);
  }
  const top = SPRING + rise(0) - rise(FRONT);
  for (const z of ribs.slice(2, -1)) { at(0, 0, z, z, top - 3, top - 1, "iron_chain"); at(0, 0, z, z, top - 4, top - 4, 'lantern ["hanging"=true]'); }
  for (let z = A + 3; z < B; z += 6) { both(3, 3, z, z, 5, 5, GLOW); at(0, 0, z, z, 12, 12, GLOW); } for (const v of [9, 15, 20]) for (const z of [34, 40, 109]) both(v, v, z, z, 5, 5, GLOW);

  // the front: a door under a round window, a map on its right, a bed of flowers on its left
  const face = (z, v, top, t = BUFF) => { at(v, v, z, z, 1, 2, BASE); at(v, v, z, z, 3, top, t); };
  for (let v = -H.half; v <= H.half; v++) { const a = Math.abs(v), gable = SPRING + rise(Math.min(v < 0 ? -v : v, FRONT)) - rise(FRONT); face(A, v, a <= FRONT ? gable : EAVES, a === FRONT || a === H.half ? BASE : BUFF); face(B, v, a <= FRONT ? gable : EAVES); if (a > FRONT) at(v, v, A, A, EAVES + 1, EAVES + 1, slab("deepslate_tile", false)); }
  for (let v = -4; v <= 4; v++) for (let y = 9; y <= 17; y++) { const r = Math.hypot(v, y - 13); if (r < 4.6) at(v, v, A, A, y, y, r > 3.7 ? DARK : !v || y === 13 ? DARK : r < 2 ? "orange_stained_glass" : "yellow_stained_glass"); }
  at(-3, 3, A, A, 1, 7, DARK); at(-2, 2, A, A, 1, 6, "air"); for (const s of [-1, 1]) at(2 * s, 2 * s, A, A, 6, 6, stair(BUFF, s > 0 ? "+x" : "-x", true));
  both(4, 4, A - 1, A - 1, 1, 7, BASE); both(4, 4, A - 1, A - 1, 8, 8, slab("deepslate_tile", false)); both(4, 4, A - 2, A - 2, 1, 1, "polished_deepslate"); both(4, 4, A - 2, A - 2, 2, 2, "lantern");
  for (const v of [9, 10, 11, 14, 15, 16, 19, 20, 21]) at(v, v, A, A, 4, 8, "light_blue_stained_glass"); for (const v of [10, 15, 20]) at(v, v, A, A, 4, 8, DARK);
  for (let v = 7; v <= 22; v++) at(v, v, A - 1, A - 1, 1, 1, ["azalea", "oxeye_daisy", "flowering_azalea", "cornflower"][v % 4]); at(7, 22, A - 1, A - 1, 0, 0, "podzol");

  // the lobby: utilities inside the front, chests along the other walls, and a skeleton of bone on chains
  UTILITIES.forEach((t, i) => { const v = 8 + (i >> 1) * 2; at(i % 2 ? v : -v, i % 2 ? v : -v, A + 1, A + 1, 1, 1, t); });
  both(FRONT, H.half - 1, H.lobby, H.lobby, 1, 2, BASE); both(FRONT, H.half - 1, H.lobby, H.lobby, 3, HIGH, BUFF); both(FRONT, FRONT, H.lobby, H.lobby, 1, HIGH, BASE);
  const Y = 8, Z = 37, bone = (x0, y0, z0, x1 = x0, y1 = y0, z1 = z0) => at(x0, x1, Z + Math.min(z0, z1), Z + Math.max(z0, z1), y0, y1, "bone_block");
  bone(-9, Y, 0, 9, Y, 0);
  for (let x = -6; x <= 6; x += 3) for (const s of [-1, 1]) { bone(x, Y, s, x, Y, 2 * s); bone(x, Y - 2, 3 * s, x, Y - 1, 3 * s); }
  bone(10, Y - 1, -1, 12, Y + 1, 1); bone(13, Y - 1, 0, 14, Y - 1, 0); for (const s of [-1, 1]) at(11, 11, Z + s, Z + s, Y + 1, Y + 1, "black_concrete");
  bone(-12, Y - 1, 0, -10, Y - 1, 0); bone(-15, Y - 2, 0, -13, Y - 2, 0);
  both(7, 7, Z, Z, Y + 1, HIGH, "iron_chain");

  // the far end: a crossing with two side doors into the garden, and behind it the largest room
  for (const s of [-1, 1]) { at(s * H.half, s * H.half, 107, 109, 1, 4, "air"); at(s * (H.half + 1), s * (H.half + 1), 107, 109, 0, 1, "air"); at(s * (H.half + 1), s * (H.half + 1), 107, 109, 0, 0, "polished_andesite"); for (const v of [10, 16]) { at(s * v, s * (v + 2), 110, 110, 1, 1, "dark_oak_planks"); } at(s * 20, s * 20, 110, 110, 1, 1, leaf("azalea_leaves_flowered")); }
  const e = H.end;
  both(e, e, B, H.back + 1, 0, 2, BASE); both(e, e, B, H.back + 1, 3, TALL + 1, BUFF); at(-e, e, H.back + 1, H.back + 1, 0, 2, BASE); at(-e, e, H.back + 1, H.back + 1, 3, TALL + 1, BUFF);
  for (let z = B + 2; z <= H.back; z += 6) both(e + 1, e + 1, z, z, 0, TALL + 1, BASE); for (const v of [0, 6, 12]) both(v, v, H.back + 2, H.back + 2, 0, TALL + 1, BASE);
  at(-e, e, B, H.back + 1, TALL + 1, TALL + 1, "polished_andesite"); both(e, e, B, H.back + 1, TALL + 2, TALL + 2, slab("deepslate_tile", false)); at(-e, e, H.back + 1, H.back + 1, TALL + 2, TALL + 2, slab("deepslate_tile", false));
  at(1 - e, e - 1, B, B, 1, TALL, "air"); both(e, e, B, B, 1, TALL, BASE);                                // the whole end of the hall is open to it
  for (const r of rooms) layRoom(box, r, rooms, { post: BASE, edge: slab("deepslate_tile", false), foot: "smooth_quartz" });
}

/** The lawn with its rock below, the ways and what grows beside them. */
function garden(box) {
  const l = LAND, leafy = 'oak_leaves ["persistent_bit"=true]'; box(l.x0, F, l.z0, l.x1, F, l.z1, "grass_block");
  box(l.x0, F - 3, l.z0, l.x1, F - 1, l.z1, "dirt");
  for (const [i, k] of [[2, 4], [9, 7], [20, 10], [34, 14]]) box(l.x0 + i, F - k - 2, l.z0 + i, l.x1 - i, F - k, l.z1 - i, k > 9 ? "andesite" : "stone");      // it hangs in the air: seen from its edge it has a root
  const p = PIT, d = F - TEMPLE.deep; for (const [i, y0, y1] of [[0, d - 2, F - 4], [5, d - 5, d - 3], [13, d - 8, d - 6]]) box(TEMPLE.x - p.half + i - 1, y0, p.z0 + i - 10, TEMPLE.x + p.half - i + 1, y1, p.z1 - i + 1, "stone");      // the rock the gods' cavern is cut from
  for (const [x0, z0, x1, z1] of [[l.x0, l.z0, l.x1, l.z0], [l.x0, l.z1, l.x1, l.z1], [l.x0, l.z0, l.x0, l.z1], [l.x1, l.z0, l.x1, l.z1]]) { box(x0, F + 1, z0, x1, F + 1, z1, leafy); box(x0, F + 2, z0, x1, F + 5, z1, "barrier"); }
  const way = (x0, z0, x1, z1) => box(x0, F, z0, x1, F, z1, "grass_path"), W = TEMPLE.x, E = HOUSE.x;
  way(W - 1, 14, E + 1, 16); way(W - 1, 14, W + 1, 28); way(E - 1, 14, E + 1, HOUSE.z0 - 2);                   // from door to door
  way(-35, 17, -33, 140); way(31, 17, 33, 140); way(-35, 138, 33, 140); way(-32, 107, -24, 109); way(24, 107, 30, 109);      // round the hall, in by its side doors
  // the square before the hall: paving, a compass rose, water on both sides
  box(-16, F, -8, 16, F, 29, BUFF); box(-15, F, -7, 15, F, 28, "polished_andesite"); box(-3, F, -6, 3, F, 29, BUFF);
  for (let x = -9; x <= 9; x++) for (let z = -9; z <= 9; z++) { const a = Math.abs(x), b = Math.abs(z), r = Math.hypot(x, z), long = Math.min(a, b) <= (9.5 - Math.max(a, b)) * 0.45, short = Math.abs(a - b) <= 1 && r < 8.2, ring = r > 8.8 && r < 9.8; if (long || short || ring) box(x, F, z + 15, x, F, z + 15, long ? ((x > 0) === (z > 0) || !x || !z ? "blue_terracotta" : DARK) : short ? "polished_deepslate" : "yellow_terracotta"); }
  box(0, F, 15, 0, F, 15, "sea_lantern");
  for (const s of [-1, 1]) { const q = (a, b, z0, z1, y0, y1, t) => box(Math.min(s * a, s * b), F + y0, z0, Math.max(s * a, s * b), F + y1, z1, t); q(7, 13, -4, 2, 0, 1, BUFF); q(8, 12, -3, 1, -1, 1, "water"); q(8, 12, -3, 1, -1, -1, "prismarine"); q(10, 10, -1, -1, 0, 2, BUFF); q(10, 10, -1, -1, 3, 3, "sea_lantern"); q(7, 13, 4, 4, 1, 1, "dark_oak_planks"); }
  for (const [x, z] of [[15, -7], [15, 7], [6, 26]]) for (const s of [-1, 1]) O.lampPost(box, F, s * x, z);      // none before the map
  for (let x = 26; x < E; x += 14) for (const s of [-1, 1]) O.lampPost(box, F, s * x, 18); for (let z = 30; z < 138; z += 18) for (const x of [-36, 34]) O.lampPost(box, F, x, z); for (let x = -22; x < 30; x += 15) O.lampPost(box, F, x, 141);
  for (const z of [26, 50, 80, 122]) for (const x of [-31, 29]) { box(x, F + 1, z, x, F + 1, z + 1, "dark_oak_planks"); box(x + (x < 0 ? 1 : -1), F + 1, z, x + (x < 0 ? 1 : -1), F + 1, z + 1, leaf("azalea_leaves")); }      // benches beside the walk
  for (const [x, z, h, w] of [[-24, -6, 6, "oak"], [-44, 2, 5, "birch"], [-66, -4, 6, "oak"], [-86, 6, 5, "oak"], [-88, 28, 6, "birch"], [-88, 56, 5, "oak"], [-66, 82, 5, "birch"], [-88, 92, 6, "oak"], [-50, 94, 6, "oak"], [-72, 108, 5, "birch"], [-46, 118, 5, "oak"], [-86, 128, 6, "oak"], [-62, 136, 5, "birch"],
    [24, -6, 5, "birch"], [42, 3, 6, "oak"], [64, -5, 5, "oak"], [84, 6, 6, "birch"], [90, 40, 5, "oak"], [90, 72, 6, "birch"], [46, 104, 6, "oak"], [66, 110, 5, "birch"], [84, 104, 6, "oak"], [52, 128, 5, "oak"], [76, 134, 6, "birch"], [-24, 122, 5, "birch"], [23, 120, 6, "oak"], [-25, 24, 5, "oak"], [25, 24, 5, "oak"]]) O.tree(box, F, x, z, h, w);
  for (let i = 0; i < 170; i++) { const x = l.x0 + 3 + ((i * 73) % 186), z = l.z0 + 3 + ((i * 41 + (i >> 3) * 17) % 155); if (Math.abs(x) < 38 && z > 12 || Math.abs(x) < 18 || z > 11 && z < 30 || Math.abs(x - W) < 24 && z > 16 && z < 76 || Math.abs(x - E) < 27 && z > 16 && z < 99) continue; box(x, F + 1, z, x, F + 1, z, ["short_grass", "poppy", "short_grass", "oxeye_daisy", "fern", "cornflower", "short_grass"][i % 7]); }
}
export function museum() {
  const ops = [], box = (...o) => { ops.push(o); }, rooms = museumPlan().rooms, of = (h) => rooms.filter((r) => r.house === h), tools = { box, stair, slab, F };
  garden(box); hall(box, of("hall")); insectHouse(tools, of("insects")); gods(tools, of("gods"));
  for (const p of museumPlan().plates) box(p.sign.x, p.sign.y, p.sign.z, p.sign.x, p.sign.y, p.sign.z, `wall_sign ["facing_direction"=${p.face}]`);
  return ops;
}
const at = (x, y, z) => ({ x: x + 0.5, y, z: z + 0.5 });
export const ARRIVE = at(0, F + 1, 4), LOOK = at(0, F + 8, HALL.z0);
/** Its houses as places, for the line under the minimap and for Zoo Map. key: the house of the rooms in it. */
export const PLACES = [
  { key: "hall", title: "Museum Hall", note: "the great animals, chests and tools", icon: "zoo", x0: -HALL.half, x1: HALL.half, z0: HALL.z0, z1: HALL.back, to: at(0, F + 1, 20), look: LOOK },
  { key: "insects", title: "Insect House", note: "hunters, beetles, ants and termites", icon: "zoo", x0: HOUSE.x - HOUSE.half, x1: HOUSE.x + HOUSE.half, z0: HOUSE.z0 - 8, z1: HOUSE.z1 + 1, to: at(HOUSE.x, F + 1, HOUSE.z0 - 9), look: at(HOUSE.x, F + 8, HOUSE.z0) },
  { key: "gods", title: "Gods and Monsters", note: "six monsters, and three gods below", icon: "zoo", x0: TEMPLE.x - PIT.half, x1: TEMPLE.x + PIT.half, z0: TEMPLE.z0 - 8, z1: PIT.z1, to: at(TEMPLE.x, F + 1, TEMPLE.z0 - 11), look: at(TEMPLE.x, F + 8, TEMPLE.z0) },
].map((p) => ({ ...p, y: F + 1 }));
/** Below this nobody has ground under him any more. */
export const LOW = F - 34;
