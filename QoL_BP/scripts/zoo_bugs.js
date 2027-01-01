// THE INSECT HOUSE of the museum island: every bug worth a room has it here. Six rooms, all on the ground.
// A tall house of wood and glass, its gable to the garden: first the two largest hunters, then the beetles, and at the back, twice as long, the two nations that live in the ground, each with its nest in miniature, cut in half.
// What a room shows: zoo_dioramas.js. How a room is put up: zoo_rooms.js. Here: the places, and the house round them. Pure: no game.
import { layRoom, room } from "./zoo_rooms.js";

const ROWS = [[31, 49, "Mantis", "Gigatitan"], [49, 63, "Rhinoceros beetles", "Dung beetles"], [63, 93, "Leafcutter ants", "Termites"]];      // from, to, who is on the west side, who on the east
export const HOUSE = { x: 62, z0: 31, z1: 93, half: 23 };             // x = its middle; the gables stand one block outside
const FRONT = 6, HIGH = 11, EAVES = HIGH + 1, LAMPS = HIGH + 5;       // EAVES: the roof over the rooms; LAMPS: where the hall's own roof begins
/** The rooms with their figures. y: the island's floor. */
export const housePlan = (y) => ROWS.flatMap(([u0, u1, ...who]) => who.map((title, i) => room({ house: "insects", title, X: HOUSE.x, side: i ? -1 : 1, floor: 9, u0, u1, front: FRONT, back: HOUSE.half, y, high: HIGH })));
/** The board beside the door. */
export const plate = (y) => ({ sign: { x: HOUSE.x + 4, y: y + 2, z: HOUSE.z0 - 2 }, title: "INSECT HOUSE", face: 2 });

// the window over the door: a beetle from above, dark on honey
const BEETLE = ["..X...X..", "...X.X...", ".X.XXX.X.", "..XXXXX..", ".XXX.XXX.", "..XX.XX..", ".X.X.X.X."];
const FRAME = "dark_oak_log", PLANK = "oak_planks", DARK = "dark_oak_planks", SILL = "mud_bricks", LAMP = "ochre_froglight", SOFT = (t) => `${t} ["persistent_bit"=true]`;

/** The house. Tools come from zoo_museum.js. */
export function insectHouse({ box, stair, slab, F }, rooms) {
  const H = HOUSE, X = H.x, at = (v0, v1, z0, z1, y0, y1, t) => box(X + Math.min(v0, v1), F + y0, z0, X + Math.max(v0, v1), F + y1, z1, t);
  const both = (v0, v1, z0, z1, y0, y1, t) => { at(-v0, -v1, z0, z1, y0, y1, t); at(v0, v1, z0, z1, y0, y1, t); };
  const A = H.z0 - 1, B = H.z1 + 1, walls = [...ROWS.map((r) => r[0]), H.z1], ribs = [A, walls[1], walls[2], 78, B];      // A, B: the two gables, outside the painted end walls of the rooms

  // a bed along the back of the house
  at(-H.half, H.half, B + 1, B + 1, 0, 0, "podzol");
  for (let v = -H.half, i = 0; v <= H.half; v++, i++) at(v, v, B + 1, B + 1, 1, 1, ["oxeye_daisy", SOFT("azalea_leaves"), "fern", "cornflower", SOFT("azalea_leaves_flowered"), "fern", "poppy"][i % 7]);

  // the shell, a brick foot, planks to the knee, glass in the hall's own walls
  at(-H.half, H.half, A, B, 0, 0, SILL);
  at(-FRONT + 1, FRONT - 1, A, B - 1, 0, 0, DARK); both(FRONT - 1, FRONT - 1, A + 1, B - 1, 0, 0, "honeycomb_block");
  for (let z = H.z0 + 5; z < B; z += 7) at(0, 0, z, z, 0, 0, LAMP);
  both(H.half, H.half, A, B, 1, 1, SILL); both(H.half, H.half, A, B, 2, EAVES, PLANK);
  for (const z of ribs) both(H.half, H.half, z, z, 1, EAVES, FRAME);
  for (let z = A + 4; z < B - 4; z += 9) both(H.half, H.half, z, z + 4, 4, 8, DARK);                   // blind windows: the painted distance of a scene is behind them
  // over the rooms a flat roof, planted; over the hall one of glass
  both(FRONT, H.half, A, B, EAVES, EAVES, PLANK); both(H.half, H.half, A, B, EAVES + 1, EAVES + 1, slab("dark_oak", false));
  for (let z = A + 2; z < B - 9; z += 12) {
    both(9, H.half - 2, z, z + 9, EAVES + 1, EAVES + 1, "moss_block");
    for (const [v, dz, t] of [[10, 2, SOFT("azalea_leaves")], [14, 7, SOFT("azalea_leaves_flowered")], [18, 1, SOFT("azalea_leaves")], [12, 8, "fern"], [16, 4, "short_grass"], [20, 6, "fern"]]) both(v, v, z + dz, z + dz, EAVES + 2, EAVES + 2, t);
  }
  both(FRONT, FRONT, A, B, EAVES, LAMPS, "glass"); for (const y of [EAVES, LAMPS]) both(FRONT, FRONT, A, B, y, y, PLANK);
  for (const z of ribs) both(FRONT, FRONT, z, z, EAVES, LAMPS, FRAME);
  for (let v = -FRONT; v <= FRONT; v++) { const k = FRONT - Math.abs(v), y = LAMPS + 1 + (k >> 1); at(v, v, A, B, y - (k && k % 2 === 0 ? 1 : 0), y, "glass"); for (const z of ribs) at(v, v, z, z, y, y, k % 2 ? DARK : slab("dark_oak", false)); }
  at(0, 0, A - 1, B, LAMPS + 4, LAMPS + 4, `${FRAME} ["pillar_axis"="z"]`); both(FRONT + 1, FRONT + 1, A - 1, B, LAMPS, LAMPS, slab("dark_oak", true));

  // both gables: wood, a door, and over it the beetle; at the far end a tall window
  for (const z of [A, B]) for (let v = -H.half; v <= H.half; v++) { const a = Math.abs(v), up = a > FRONT ? EAVES : LAMPS + ((FRONT - a) >> 1); at(v, v, z, z, 1, 1, SILL); at(v, v, z, z, 2, up, a === FRONT || a === 14 || a === H.half ? FRAME : PLANK); if (a >= 9 && a <= 11 || a >= 17 && a <= 20) at(v, v, z, z, 4, 8, DARK); }
  at(-4, 4, B, B, 2, LAMPS - 1, "glass"); for (const y of [5, 9, 13]) at(-4, 4, B, B, y, y, DARK); at(0, 0, B, B, 2, LAMPS - 1, FRAME);
  at(-3, 3, A, A, 1, 6, FRAME); at(-1, 1, A, A, 1, 4, "air");
  at(-1, -1, A, A, 4, 4, stair("dark_oak", "-x", true)); at(1, 1, A, A, 4, 4, stair("dark_oak", "+x", true));
  BEETLE.forEach((row, i) => [...row].forEach((c, k) => { const v = k - 4, y = LAMPS - 1 - i, r = Math.hypot(v, y - LAMPS + 4); if (r > 4.3) return; at(v, v, A, A, y, y, c === "X" ? "black_concrete" : r > 3 ? "orange_stained_glass" : "yellow_stained_glass"); }));
  both(2, 2, A - 1, A - 1, 4, 4, "lantern");

  for (const e of rooms) layRoom(box, e, rooms, { post: FRAME, edge: slab("dark_oak", false), foot: FRAME });

  for (let z = H.z0 + 2; z < H.z1; z += 6) { both(3, 3, z, z, 5, 5, "light_block_15"); at(0, 0, z, z, 11, 11, "light_block_15"); }
  for (let z = H.z0 + 8; z < H.z1; z += 15) { at(0, 0, z, z, 13, LAMPS + 3, "iron_chain"); at(0, 0, z, z, 12, 12, 'lantern ["hanging"=true]'); }
}
