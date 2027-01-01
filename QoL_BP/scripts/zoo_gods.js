// THE HOUSE OF GODS AND MONSTERS, on plot 5 (layout 24, waits for his yes). Above the ground a small ziggurat in the blocks of Babel, with the monsters in six rooms; then one straight stair down, and at its foot, in a cavern of hell, the three gods at their full size.
// NOTHING IN IT IS ALIVE. Only figures (qol:still_*, make_stills.py) stand here: no mind, no fight, no drops, no boss bar, no music; and no "Tame One" at the pedestals (zoo_pedestal.js). Never put the real thing in a scene of this house: tests/gods_house_test.mjs asks.
// Who stands in which room: HALLS in zoo_catalog.js. What a room shows: zoo_dioramas.js. How a room is put up: zoo_rooms.js. Here: the places, and the house round them. Pure: no game.
import { HALLS } from "./zoo_catalog.js";
import { layRoom, seat } from "./zoo_rooms.js";

export const TEMPLE = { x: -109, z0: 153, z1: 190, half: 19, deep: 16 };         // the ziggurat, on plot 5; deep = how far under the ground the gods' floor lies
export const PIT = { half: 25, z0: 199, z1: 222, high: 13, brink: 208 };          // the cavern, under the hills between the plot and the island's edge (z 223 stays the island's own rock); brink = where the visitor's floor ends
const FRONT = 5, LONG = 10, HIGH = 7, STAIR = 184;
const beside = ([side, a]) => ({ side, floor: 7, level: 0, u0: TEMPLE.z0 + 1 + a * LONG, u1: TEMPLE.z0 + 1 + (a + 1) * LONG, front: FRONT, back: TEMPLE.half, high: HIGH });
/** The rooms, in the order of HALLS.gods: three to each side from the door inwards; below, one god at the end and one to each hand. open: no walls between them, they share the cavern. */
const places = (y) => [[[1, 0], [-1, 0], [1, 1], [-1, 1], [1, 2], [-1, 2]].map((q) => ({ ...beside(q), y })),
  [{ end: true, u0: -9, u1: 9, front: PIT.brink, back: PIT.z1, mid: 0 }, { side: -1, u0: PIT.z0, u1: PIT.z1, front: 11, back: PIT.half, mid: 204 }, { side: 1, u0: PIT.z0, u1: 215, front: 11, back: PIT.half, mid: 204 }].map((q) => ({ ...q, open: true, floor: 6, level: -1, y: y - TEMPLE.deep, high: PIT.high }))];
export const templePlan = (groups, y) => seat(groups, HALLS.gods, places(y), TEMPLE.x);
/** The board beside the gate. */
export const templePlate = (y) => ({ sign: { x: TEMPLE.x + 4, y: y + 2, z: TEMPLE.z0 - 3 }, title: "GODS AND\nMONSTERS", face: 2 });

const MUD = "mud_bricks", CLAY = "packed_mud", BLUE = "lapis_block", GOLD = "gold_block", BLACK = "polished_blackstone_bricks", ROCK = "blackstone", RED = "netherrack", GLOW = "shroomlight";
const roll = (a, b, c = 0) => (Math.imul(a + 300, 73856093) ^ Math.imul(b + 300, 19349663) ^ Math.imul(c + 300, 83492791)) >>> 7;

export function gods({ box, stair, slab, F }, rooms) {
  const T = TEMPLE, P = PIT, X = T.x, D = -T.deep, at = (v0, v1, z0, z1, y0, y1, t) => box(X + Math.min(v0, v1), F + y0, z0, X + Math.max(v0, v1), F + y1, z1, t);
  const both = (v0, v1, z0, z1, y0, y1, t) => { at(-v0, -v1, z0, z1, y0, y1, t); at(v0, v1, z0, z1, y0, y1, t); };

  // the way from the road, cut through the rise before the plot, between two rows of braziers
  at(-6, 6, 143, T.z0 - 1, 1, 7, "air"); at(-5, 5, 143, T.z0 - 3, -1, 0, MUD); at(-2, 2, 143, T.z0 - 3, 0, 0, CLAY); at(-4, 4, T.z0 - 2, T.z0 - 1, 0, 0, MUD);
  for (const z of [144, 148]) { both(4, 4, z, z, 1, 1, MUD); both(4, 4, z, z, 2, 2, "soul_lantern"); }

  // the ziggurat: three steps, each with buttresses and a blue band under its edge
  at(-T.half, T.half, T.z0, T.z1, -1, 0, MUD); at(-T.half, T.half, T.z0, T.z1, 1, 20, "air");
  const tier = (v, a, b, y0, y1) => {
    at(-v, v, a, b, y0, y1, CLAY); at(-v, v, a, b, y1 - 1, y1 - 1, BLUE); at(-v, v, a, b, y1, y1, MUD);
    for (let u = -v; u <= v; u += 4) for (const z of [a, b]) at(u, u, z, z, y0, y1 - 2, MUD);
    for (let z = a; z <= b; z += 4) both(v, v, z, z, y0, y1 - 2, MUD);
  };
  tier(T.half, T.z0, T.z1, 1, 9); tier(12, 159, 185, 10, 14); tier(6, 165, 179, 15, 18);
  for (const [v, a, b, y] of [[T.half - 2, T.z0 + 2, T.z1 - 2, 10], [10, 161, 183, 15]]) for (const z of [a, b]) for (const u of [-v, v]) { at(u, u, z, z, y, y, 'azalea_leaves ["persistent_bit"=true]'); }
  // on the top a black horned altar
  at(-2, 2, 170, 174, 19, 19, BLACK); both(2, 2, 172, 172, 20, 21, "bone_block"); both(3, 3, 172, 172, 21, 22, "bone_block"); at(0, 0, 172, 172, 20, 20, GOLD); at(0, 0, 172, 172, 21, 21, "soul_lantern");

  // the nave: higher than the rooms, stepping in towards its roof
  at(-FRONT + 1, FRONT - 1, T.z0 + 1, STAIR - 1, 1, 8, "air"); at(-3, 3, 160, STAIR - 1, 9, 11, "air"); at(-2, 2, 161, STAIR - 2, 12, 12, "air");
  at(-FRONT + 1, FRONT - 1, T.z0, STAIR - 1, 0, 0, BLACK); at(-1, 1, T.z0, STAIR - 1, 0, 0, "red_nether_brick"); both(2, 2, T.z0, STAIR - 1, 0, 0, GOLD);
  for (const z of [158, 168, 178]) { at(0, 0, z, z, 0, 0, GLOW); at(0, 0, z, z, z < 160 ? 8 : 10, z < 160 ? 8 : 12, "iron_chain"); at(0, 0, z, z, z < 160 ? 7 : 9, z < 160 ? 7 : 9, 'soul_lantern ["hanging"=true]'); }
  for (let z = T.z0 + 2; z < STAIR; z += 5) both(2, 2, z, z, 6, 6, "light_block_15");

  for (const e of rooms) if (!e.open) box(Math.max(e.x0, X - T.half + 1), F + 1, e.z0, Math.min(e.x1, X + T.half - 1), F + HIGH, e.z1, "air");      // the outer wall stays

  // the gate: blue, framed in gold, with an eye over it
  at(-5, 5, T.z0 - 2, T.z0 - 1, 1, 12, BLUE); at(-5, 5, T.z0 - 2, T.z0, 13, 13, GOLD); both(5, 5, T.z0 - 2, T.z0 - 2, 1, 14, MUD); both(5, 5, T.z0 - 2, T.z0 - 2, 14, 14, "soul_lantern");
  at(-2, 2, T.z0 - 2, T.z0 - 2, 1, 6, GOLD); at(-1, 1, T.z0 - 2, T.z0, 1, 5, "air");
  for (const [y, w] of [[8, 1], [9, 3], [10, 1]]) at(-w, w, T.z0 - 2, T.z0 - 2, y, y, GOLD); at(0, 0, T.z0 - 2, T.z0 - 2, 8, 10, "black_concrete");

  // the cavern is dug before its stair: rock all round, ragged, redder towards the floor
  at(-P.half, P.half, P.z0, P.z1, D - 1, D + P.high + 1, ROCK); at(-P.half + 1, P.half - 1, P.z0 + 1, P.z1 - 1, D + 1, D + P.high, "air");
  const wall = (v, z, h) => { const r = roll(v, z); at(v, v, z, z, D + 1, D + 2 + (r % 3), h ? "crimson_nylium" : RED); if (r % 5 === 0) at(v, v, z, z, D + 4 + (r % 4), D + 6 + (r % 4), "basalt"); if (r % 11 === 0) at(v, v, z, z, D + 2, D + 3, GLOW); };
  for (let z = P.z0; z <= P.z1; z++) { wall(-P.half, z); wall(P.half, z); }
  for (let v = -P.half + 1; v < P.half; v++) { wall(v, P.z1); if (Math.abs(v) > 4) wall(v, P.z0); }
  for (let v = -P.half + 2; v < P.half; v += 3) for (let z = P.z0 + 2; z < P.z1; z += 3) { const r = roll(v, z, 7); if (r % 3 === 0) at(v, v, z, z, D + P.high - (r % 2), D + P.high, r % 2 ? "basalt" : ROCK); if (r % 7 === 0) at(v, v, z, z, D + P.high + 1, D + P.high + 1, GLOW); }
  for (let v = -20; v <= 20; v += 8) for (let z = P.z0 + 4; z < P.z1 - 2; z += 5) for (const y of [6, 11]) at(v, v, z, z, D + y, D + y, "light_block_15");
  at(-23, -23, 219, 219, D + 3, D + 3, "light_block_15");      // the corner behind Humbaba

  for (const z of [203, 207]) at(-9, 9, z, z, D + 5, D + 5, "light_block_15");
  for (const e of rooms) layRoom(box, e, rooms, e.open ? { post: BLACK, edge: slab("polished_blackstone_brick", false), foot: "gilded_blackstone" } : { post: "polished_blackstone_bricks", edge: slab("polished_blackstone_brick", false), foot: GOLD });

  // the visitor's floor before the gods: a black terrace with a gold line, its corners filled with what glows below
  at(-10, 10, P.z0 + 1, P.brink - 1, D, D, BLACK); at(-9, 9, P.z0 + 2, P.brink - 2, D, D, "red_nether_brick"); at(-8, 8, P.z0 + 3, P.brink - 3, D, D, BLACK); at(0, 0, 204, 204, D, D, GOLD);
  for (const s of [-1, 1]) { const q = (a, b, z0, z1, y0, y1, t) => at(s * a, s * b, z0, z1, y0, y1, t); q(10, 10, P.brink, P.brink, D + 1, D + 1, "soul_lantern"); }

  // the stair: seven wide, straight, down and down; its roof comes down with it
  for (let i = 0; i <= T.deep; i++) {
    const z = STAIR + i, last = i === T.deep, y = last ? D : -i;
    if (z > T.z1) { both(4, 4, z, z, y - 1, y + 6, BLACK); at(-3, 3, z, z, y + 6, y + 6, BLACK); } else { both(4, 4, z, z, y, y + 6, BLACK); at(-3, 3, z, z, y + 6, Math.max(y + 6, 8), BLACK); }
    at(-3, 3, z, z, y + 1, Math.min(y + 5, 8), "air"); at(-3, 3, z, z, y - 1, y - 1, BLACK);
    at(-3, 3, z, z, y, y, last ? BLACK : stair("polished_blackstone_brick", "-z", false));
    if (i % 4 === 2) { both(4, 4, z, z, y + 3, y + 3, GLOW); at(0, 0, z, z, y + 4, y + 4, "light_block_15"); }
  }
  both(4, 4, STAIR, STAIR, 1, 6, GOLD); at(-4, 4, STAIR, STAIR, 6, 6, GOLD);
  at(-3, 3, P.z0, P.z0, D + 2, D + 5, "air"); both(4, 4, P.z0, P.z0, D + 1, D + 6, GOLD); at(-3, 3, P.z0, P.z0, D + 6, D + 6, GOLD);

  const p = templePlate(F); box(p.sign.x, p.sign.y, p.sign.z, p.sign.x, p.sign.y, p.sign.z, `wall_sign ["facing_direction"=${p.face}]`);
}
