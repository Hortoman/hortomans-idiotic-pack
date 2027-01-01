// THE INSECT HOUSE, on plot 4: every bug of the pack has its room here and nowhere else (layout 24, waits for his yes; until then nine of them stood in the museum as well).
// A tall house of wood and glass, its gable to the island's road: three rooms on each side of the hall for the hunters, and a stair in the middle down to the cellar, to those that live in the ground.
// Who stands in which room: HALLS in zoo_catalog.js. What a room shows: zoo_dioramas.js. How a room is put up: zoo_rooms.js. Here: the places, and the house round them. Pure: no game.
import { HALLS } from "./zoo_catalog.js";
import { layRoom, seat } from "./zoo_rooms.js";

export const HOUSE = { x: 56, z0: 153, z1: 189, half: 19, deep: 9 };             // x = its middle; deep = how far under the ground the cellar's floor lies
const FRONT = 5, LONG = 12, HIGH = 9, LOW = 6, EAVES = HIGH + 1, LAMPS = HIGH + 7, WELL = { z0: 177, z1: 185 };      // EAVES: the roof over the rooms; LAMPS: where the hall's own roof begins; WELL: the stair, one step a block
const along = (floor, level, y, high, [side, a, b]) => ({ stand: level === 0 && a === 2 ? 1 : 2, side, floor, level, u0: HOUSE.z0 + a * LONG, u1: HOUSE.z0 + b * LONG, front: FRONT, back: HOUSE.half, y, high });
const places = (y) => [[[1, 0, 1], [-1, 0, 1], [1, 1, 2], [-1, 1, 2], [1, 2, 3], [-1, 2, 3]].map((q) => along(9, 0, y, HIGH, q)), [[1, 0, 2], [-1, 0, 1], [-1, 1, 2], [1, 2, 3], [-1, 2, 3]].map((q) => along(8, -1, y - HOUSE.deep, LOW, q))];
/** The rooms with their figures. groups: the exhibits of this house; y: the island's floor. */
export const housePlan = (groups, y) => seat(groups, HALLS.insects, places(y), HOUSE.x);
/** The board beside the door. */
export const plate = (y) => ({ sign: { x: HOUSE.x + 4, y: y + 2, z: HOUSE.z0 - 2 }, title: "INSECT HOUSE", face: 2 });

// the window over the door: a beetle from above, dark on honey
const BEETLE = ["..X...X..", "...X.X...", ".X.XXX.X.", "..XXXXX..", ".XXX.XXX.", "..XX.XX..", ".X.X.X.X."];
const FRAME = "dark_oak_log", PLANK = "oak_planks", DARK = "dark_oak_planks", SILL = "mud_bricks", LAMP = "ochre_froglight", SOFT = (t) => `${t} ["persistent_bit"=true]`;


/** The house and its path. Tools come from zoo_land.js, as for the other amenities. */
export function insectHouse({ box, stair, slab, F }, rooms) {
  const H = HOUSE, X = H.x, D = -H.deep, at = (v0, v1, z0, z1, y0, y1, t) => box(X + Math.min(v0, v1), F + y0, z0, X + Math.max(v0, v1), F + y1, z1, t);
  const both = (v0, v1, z0, z1, y0, y1, t) => { at(-v0, -v1, z0, z1, y0, y1, t); at(v0, v1, z0, z1, y0, y1, t); };
  const walls = [0, 1, 2, 3].map((i) => H.z0 + i * LONG), A = H.z0 - 1, B = H.z1 + 1, ribs = [A, walls[1], walls[2], B];      // A, B: the two gables, outside the painted end walls of the rooms

  // the way from the road, lamps on both sides, and a bed along the back of the house
  at(-2, 2, 143, A - 1, 0, 0, "grass_path"); at(-2, 2, 143, A - 1, 1, 1, "air");
  for (const z of [145, 150]) { both(4, 4, z, z, 1, 1, "spruce_fence"); both(4, 4, z, z, 2, 2, "lantern"); }
  at(-H.half, H.half, B + 1, B + 1, 0, 0, "podzol");
  for (let v = -H.half, i = 0; v <= H.half; v++, i++) { const t = ["oxeye_daisy", SOFT("azalea_leaves"), "fern", "cornflower", SOFT("azalea_leaves_flowered"), "fern", "poppy"][i % 7]; at(v, v, B + 1, B + 1, 1, 1, t); }

  // the cellar is dug first: walls of mud brick, the walk in the middle, rooms to both sides
  at(-H.half, H.half, H.z0, H.z1, D - 1, -1, SILL); at(-FRONT + 1, FRONT - 1, H.z0 + 1, H.z1 - 1, D + 1, D + LOW, "air"); both(FRONT, H.half - 2, H.z0 + 1, H.z1 - 1, D + 1, D + LOW, "air");
  at(-FRONT + 1, FRONT - 1, H.z0 + 1, H.z1 - 1, D, D, "packed_mud"); both(FRONT - 1, FRONT - 1, H.z0 + 1, H.z1 - 1, D, D, "honeycomb_block");
  for (const z of walls) { const a = Math.max(H.z0 + 1, z), b = Math.min(H.z1 - 1, z); if (a === b) at(-FRONT + 1, FRONT - 1, z, z, D + LOW, D + LOW, `${FRAME} ["pillar_axis"="x"]`); }
  for (const z of [H.z0, H.z1]) { at(-3, 3, z, z, D + 1, D + LOW - 1, "packed_mud"); for (const v of [-3, 0, 3]) at(v, v, z, z, D + 1, D + LOW - 1, FRAME); at(-2, 2, z, z, D + 2, D + 2, LAMP); }
  for (let z = H.z0 + 4; z < H.z1; z += 6) { at(0, 0, z, z, D, D, LAMP); at(-3, 3, z, z, D + 4, D + 4, "light_block_15"); if (z < WELL.z0 - 1) at(0, 0, z + 2, z + 2, D + LOW, D + LOW, 'lantern ["hanging"=true]'); }

  // the ground floor: the shell, a brick foot, planks to the knee, glass in the hall's own walls
  at(-H.half, H.half, A, B, 0, 0, SILL); at(-H.half, H.half, A, B, 1, LAMPS + 4, "air");
  at(-FRONT + 1, FRONT - 1, A, B - 1, 0, 0, DARK); both(FRONT - 1, FRONT - 1, A + 1, B - 1, 0, 0, "honeycomb_block");
  for (let z = H.z0 + 6; z < WELL.z0; z += LONG) at(0, 0, z, z, 0, 0, LAMP);
  both(H.half, H.half, A, B, 1, 1, SILL); both(H.half, H.half, A, B, 2, EAVES, PLANK);
  for (const z of [A, ...walls.slice(1, 3), B]) both(H.half, H.half, z, z, 1, EAVES, FRAME);
  for (const z of walls.slice(0, 3)) both(H.half, H.half, z + 4, z + 8, 4, 7, DARK);                   // blind windows with a sill: the painted distance of a scene is behind them
  // over the rooms a flat roof, planted; over the hall one of glass
  both(FRONT, H.half, A, B, EAVES, EAVES, PLANK); both(H.half, H.half, A, B, EAVES + 1, EAVES + 1, slab("dark_oak", false));
  for (const z of walls.slice(0, 3)) both(8, H.half - 2, z + 2, z + 10, EAVES + 1, EAVES + 1, "moss_block");
  for (const z of walls.slice(0, 3)) for (const [v, dz, t] of [[9, 4, SOFT("azalea_leaves")], [13, 8, SOFT("azalea_leaves_flowered")], [16, 3, SOFT("azalea_leaves")], [11, 9, "fern"], [15, 6, "short_grass"], [8, 7, "fern"]]) both(v, v, z + dz, z + dz, EAVES + 2, EAVES + 2, t);
  both(FRONT, FRONT, A, B, EAVES, LAMPS, "glass"); for (const y of [EAVES, LAMPS]) both(FRONT, FRONT, A, B, y, y, PLANK);
  for (const z of ribs) both(FRONT, FRONT, z, z, EAVES, LAMPS, FRAME);
  for (let v = -FRONT; v <= FRONT; v++) { const k = FRONT - Math.abs(v), y = LAMPS + 1 + (k >> 1); at(v, v, A, B, y - (k && k % 2 === 0 ? 1 : 0), y, "glass"); for (const z of ribs) at(v, v, z, z, y, y, k % 2 ? DARK : slab("dark_oak", false)); }
  at(0, 0, A - 1, B, LAMPS + 3, LAMPS + 3, `${FRAME} ["pillar_axis"="z"]`); both(FRONT + 1, FRONT + 1, A - 1, B, LAMPS, LAMPS, slab("dark_oak", true));

  // both gables: wood, a door, and over it the beetle; at the far end a tall window
  for (const z of [A, B]) for (let v = -H.half; v <= H.half; v++) { const a = Math.abs(v), up = a > FRONT ? EAVES : LAMPS + ((FRONT - a) >> 1); at(v, v, z, z, 1, 1, SILL); at(v, v, z, z, 2, up, a === FRONT || a === 12 || a === H.half ? FRAME : PLANK); if (a === 8 || a === 9 || a === 15 || a === 16) at(v, v, z, z, 4, 7, DARK); }
  at(-3, 3, B, B, 2, LAMPS - 1, "glass"); for (const y of [5, 9, 13]) at(-3, 3, B, B, y, y, DARK); at(0, 0, B, B, 2, LAMPS - 1, FRAME);
  at(-3, 3, A, A, 1, 6, FRAME); at(-1, 1, A, A, 1, 4, "air");
  at(-1, -1, A, A, 4, 4, stair("dark_oak", "-x", true)); at(1, 1, A, A, 4, 4, stair("dark_oak", "+x", true));
  BEETLE.forEach((row, i) => [...row].forEach((c, k) => { const v = k - 4, y = LAMPS - 1 - i, r = Math.hypot(v, y - LAMPS + 4); if (r > 4.3) return; at(v, v, A, A, y, y, c === "X" ? "black_concrete" : r > 3 ? "orange_stained_glass" : "yellow_stained_glass"); }));
  both(2, 2, A - 1, A - 1, 4, 4, `lantern`);
  const p = plate(F); box(p.sign.x, p.sign.y, p.sign.z, p.sign.x, p.sign.y, p.sign.z, `wall_sign ["facing_direction"=${p.face}]`);

  for (const e of rooms) layRoom(box, e, rooms, { post: FRAME, edge: slab("dark_oak", false), foot: FRAME });

  // the stair down, in the middle of the hall, and a rail round its well
  for (let i = 0; i < H.deep; i++) { const z = WELL.z0 + i; if (i) at(-1, 1, z, z, 1 - i, 0, "air"); if (i < H.deep - 1) at(-1, 1, z, z, D + 1, -1 - i, SILL); at(-1, 1, z, z, -i, -i, stair("dark_oak", "-z", false)); }
  both(2, 2, WELL.z0, WELL.z1, 1, 1, "dark_oak_fence"); at(-2, 2, WELL.z1 + 1, WELL.z1 + 1, 1, 1, "dark_oak_fence"); both(2, 2, WELL.z0, WELL.z0, 2, 2, "lantern"); both(2, 2, WELL.z1 + 1, WELL.z1 + 1, 2, 2, "lantern");
  for (let z = H.z0 + 2; z < H.z1; z += 6) { both(3, 3, z, z, 5, 5, "light_block_15"); at(0, 0, z, z, 10, 10, "light_block_15"); }
  for (let z = H.z0 + 6; z < H.z1; z += LONG) { at(0, 0, z, z, 11, LAMPS + 2, "iron_chain"); at(0, 0, z, z, 10, 10, 'lantern ["hanging"=true]'); }
}
