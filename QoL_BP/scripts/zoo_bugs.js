// THE INSECT HOUSE: an area of its own beside the museum for the whole branch of the bugs (his yes, 2026-12-31). The museum keeps every one of its own halls.
// A low house of wood and glass on plot 4, its gable to the island's road. Three rooms on each side for the big ones, three across the far end for those that live in numbers.
// Rooms and scenes are written as in zoo_dioramas.js and stand here in terms of the house: x across (0 = the middle of the walk), z as in the world. Pure: no game.
import { cast, cell, stage, fernTree, rock, strew, rise, leaf } from "./zoo_dioramas.js";

export const HOUSE = { x: 56, z0: 153, z1: 191, half: 14 };                   // x = its middle; inside plot 4
const FRONT = 3, PITCH = 9, ROOMS_END = HOUSE.z0 + 3 * PITCH, GLASS = ROOMS_END + 4, WALL = 6;      // WALL: how high the sides are; the roof rises half a block a step from there
const log = (kind) => `${kind}_log ["pillar_axis"="x"]`;

export const SCENES = {
  // west side, from the door inwards
  "Whip Spiders": { side: 1, at: 0, skin: ["stone", "tuff", "gravel"], ground: rise(8, 10, 1),
    cast: [["amblypygid", "walk", "adult", 1, 3.1, 4.9, 90, 0], ["amblypygid", "walk", "young", 1, 1.8, 8.4, 60, 0], ["amblypygid", "grab", "young", 0, 6.4, 8.6, -40, 0]],
    dress(t) { for (const [x, v, h] of [[0, 9, 3], [7, 9, 4], [6, 9, 2]]) t.at(x, v, x, v, t.g(x, v) + 1, t.g(x, v) + h, "dripstone_block"); strew(t, 6, 51, ["brown_mushroom", "red_mushroom"]); } },
  "Whip Scorpions": { side: 1, at: 1, skin: ["podzol", "moss_block", "dirt_with_roots"], ground: rise(8, 10, 1),
    cast: [["uropygid", "walk", "adult", 0, 3.7, 4.8, 25, 0], ["uropygid", "grab", "young", 2, 6.6, 2, -70, 0]],
    dress(t) { t.at(0, 9, 3, 9, t.g(1, 9) + 1, t.g(1, 9) + 1, log("jungle")); fernTree(t, 7, 9, 3); strew(t, 16, 52, ["fern", "brown_mushroom", "short_grass"]); } },
  // she keeps still, he comes from behind
  "Praying Mantises": { side: 1, at: 2, skin: ["moss_block", "grass_block", "podzol"], ground: rise(8, 10, 1),
    cast: [["mantis", "threat", "adult", 0, 3.4, 3.8, 40, 0], ["mantis_male", "creep", "teen", 0, 5.8, 7.6, 40, 0], ["mantis", "walk", "young", 2, 6.8, 2.4, -50, 0]],
    dress(t) { fernTree(t, 0, 9, 4); strew(t, 18, 53, ["fern", "short_grass", "oxeye_daisy", "poppy"]); } },
  // east side
  "Giant Scorpions": { side: -1, at: 0, skin: ["sand", "red_sand", "sand"], ground: rise(8, 10, 1),
    cast: [["scorpion", "threat", "adult", 1, 3.6, 5.8, 30, 0], ["scorpion", "walk", "young", 1, 6.9, 1.5, 40, 0], ["scorpion", "walk", "young", 1, 6.6, 8.6, -20, 0]],
    dress(t) { rock(t, 1, 9, 1, 2, "red_sandstone"); strew(t, 6, 54, ["deadbush"]); } },
  "Camel Spiders": { side: -1, at: 1, skin: ["sand", "coarse_dirt", "red_sand"], ground: rise(8, 10, 1),
    cast: [["solifuge", "bite", "adult", 0, 4, 4.8, 40, 0], ["solifuge", "run", "young", 0, 6.6, 1.8, 70, 0]],
    dress(t) { t.at(6, 7, 6, 7, t.g(6, 7) + 1, t.g(6, 7) + 2, "cactus", "sand"); strew(t, 7, 55, ["deadbush"]); } },
  "Rhinoceros Beetles": { side: -1, at: 2, skin: ["podzol", "moss_block", "dirt_with_roots"], ground: rise(5, 8, 1),
    cast: [["look_rhino_male", "brace", "adult", 0, 3, 2.6, 80, 0], ["look_rhino_male", "lift", "adult", 0, 5.2, 2.6, -80, 0], ["look_rhino_female", "dig", "adult", 0, 6.2, 6.2, -40, 0], ["look_rhino_grub", "coil", "adult", 0, 1.8, 6, 20, 0]],
    dress(t) { t.at(0, 8, 5, 8, t.g(1, 8) + 1, t.g(1, 8) + 2, log("jungle")); fernTree(t, 7, 9, 3); strew(t, 18, 56, ["fern", "short_grass", "brown_mushroom"]); } },
  // across the end: whoever comes in looks straight at the queen
  "Termites at Home": { end: [-14, -6], skin: ["packed_mud", "coarse_dirt", "packed_mud"], ground: rise(2, 5, 1),
    cast: [["look_termite_queen", "lay", "adult", 0, 3.4, 3.4, 70, 0], ["look_termite_king", "bow", "adult", 0, 5.4, 2.8, -60, 0], ["look_termite_worker", "walk", "adult", 0, 1.6, 1.6, 40, 0], ["look_termite_jaws", "drum", "adult", 0, 5.6, 1.4, -30, 0]],
    dress(t) { t.at(0, 5, 1, 5, 1, 4, "packed_mud"); t.at(5, 5, 6, 5, 1, 5, "packed_mud"); t.at(0, 4, 0, 4, 1, 2, "mud_bricks"); t.at(3, 5, 3, 5, 2, 3, "mud_bricks"); } },
  "The Ant Queen": { end: [-6, 6], post: -5, skin: ["dirt", "coarse_dirt", "dirt_with_roots"], ground: rise(2, 5, 1),
    cast: [["ant_queen", "rear", "adult", 0, 5.5, 3.8, 74, 0], ["soldier_ant", "guard", "adult", 0, 1.8, 2, 30, 0], ["soldier_ant", "guard", "adult", 0, 9.4, 2, -30, 0], ["worker_ant", "carry", "adult", 0, 3.8, 1.4, 84, 0], ["worker_ant", "carry", "adult", 0, 6, 1.4, 84, 0], ["ant_larva", "lie", "adult", 0, 9.6, 4.2, 20, 0], ["ant_larva", "curl", "adult", 0, 8.8, 4.8, -30, 0]],
    dress(t) { for (const [x, h] of [[0, 3], [1, 2], [10, 2]]) t.at(x, 5, x, 5, t.g(x, 5) + 1, t.g(x, 5) + h, "moss_block"); t.at(10, 0, 10, 0, 1, 1, leaf("azalea")); strew(t, 6, 57, ["brown_mushroom", "red_mushroom"]); } },
  "Dung Beetles": { end: [6, 14], post: 6, skin: ["grass_block", "coarse_dirt", "grass_block"], ground: rise(3, 5, 1),
    cast: [["look_beetle_ball", "push", "adult", 0, 2.4, 2.2, 74, 0.1], ["look_beetle_adult", "dig", "adult", 0, 5.4, 3.2, -40, 0]],
    dress(t) { t.at(5, 5, 6, 5, t.g(5, 5) + 1, t.g(5, 5) + 1, "mud"); strew(t, 14, 58, ["short_grass", "dandelion", "short_grass", "oxeye_daisy"]); } },
};

const room = (y, [title, s]) => {
  const e = s.end ? { title, wing: "basement", side: 1, u0: s.end[0], u1: s.end[1] } : { title, wing: "south", side: s.side, u0: HOUSE.z0 + s.at * PITCH, u1: HOUSE.z0 + (s.at + 1) * PITCH };
  e.floor = 9; e.y = y; e.front = s.end ? GLASS : FRONT; e.back = s.end ? HOUSE.z1 : HOUSE.half; e.still = true; e.post = s.post ?? e.u1;
  const v = (a, b) => (s.end ? { x0: HOUSE.x + e.u0, x1: HOUSE.x + e.u1, z0: a, z1: b } : { x0: HOUSE.x + Math.min(-s.side * a, -s.side * b), x1: HOUSE.x + Math.max(-s.side * a, -s.side * b), z0: e.u0, z1: e.u1 });
  Object.assign(e, v(e.front, e.back));
  const at = v(e.front - 1, e.front - 1), x = s.end ? HOUSE.x + e.post : at.x0, z = s.end ? e.front - 1 : e.post;      // the sign hangs on a post, so that nothing stands before the glass
  e.sign = { x, y: y + 2, z }; e.button = { x, y: y + 1, z }; e.face = s.end ? 2 : s.side > 0 ? 5 : 4;
  e.members = cast(e, e.front, s).map((m) => ({ ...m, spot: { x: m.spot.x + HOUSE.x, z: m.spot.z }, x0: e.x0, x1: e.x1 + 1, z0: e.z0, z1: e.z1 + 1 }));
  e.shows = [...new Set(e.members.map((m) => m.alive))];
  return e;
};
/** The rooms with their statues. y = the island's floor. */
export const housePlan = (y) => Object.entries(SCENES).map((s) => room(y, s));
/** The board beside the door. */
export const plate = (y) => ({ sign: { x: HOUSE.x + 4, y: y + 2, z: HOUSE.z0 - 1 }, title: "INSECT HOUSE", face: 2 });

// the window over the door: a beetle from above, dark on honey
const BEETLE = ["..X...X..", "...X.X...", ".X.XXX.X.", "..XXXXX..", ".XXX.XXX.", "..XX.XX..", ".X.X.X.X."];
const FRAME = "dark_oak_log", PLANK = "oak_planks", DARK = "dark_oak_planks", SILL = "mud_bricks", LAMP = "ochre_froglight", SOFT = (t) => `${t} ["persistent_bit"=true]`;

/** The house and its path. Tools come from zoo_land.js, as for the other amenities. */
export function insectHouse({ box, stair, slab, F }) {
  const H = HOUSE, X = H.x, at = (v0, v1, z0, z1, y0, y1, t) => box(X + Math.min(v0, v1), F + y0, z0, X + Math.max(v0, v1), F + y1, z1, t);
  const both = (v0, v1, z0, z1, y0, y1, t) => { at(-v0, -v1, z0, z1, y0, y1, t); at(v0, v1, z0, z1, y0, y1, t); };
  const step = (v) => H.half - Math.abs(v), roof = (v) => WALL + 1 + (step(v) >> 1);                       // the roof's block over v; every second one is only half a block high

  // the way from the road, lamps on both sides, and a bed along the walls
  at(-2, 2, 143, H.z0 - 1, 0, 0, "grass_path"); at(-2, 2, 143, H.z0 - 1, 1, 1, "air");
  for (const z of [145, 150]) { both(4, 4, z, z, 1, 1, "spruce_fence"); both(4, 4, z, z, 2, 2, "lantern"); }
  both(H.half + 1, H.half + 2, H.z0 + 1, H.z1, 0, 0, "podzol");
  for (let z = H.z0 + 1, i = 0; z <= H.z1; z++, i++) { both(H.half + 1, H.half + 1, z, z, 1, 1, SOFT(i % 5 === 2 ? "azalea_leaves_flowered" : "azalea_leaves")); both(H.half + 2, H.half + 2, z, z, 1, 1, ["oxeye_daisy", "cornflower", "fern", "dandelion", "fern", "poppy", "azure_bluet"][i % 7]); }

  // floor, then the shell: a brick foot, planks to the knee, glass between posts
  at(-H.half, H.half, H.z0, H.z1, 0, 0, SILL);
  at(-H.half, H.half, H.z0, H.z1, 1, WALL + 1 + (H.half >> 1), "air");
  at(-2, 2, H.z0, GLASS - 1, 0, 0, DARK); both(2, 2, H.z0 + 1, GLASS - 1, 0, 0, "honeycomb_block"); at(-H.half + 1, H.half - 1, ROOMS_END + 1, GLASS - 1, 0, 0, DARK);
  for (let z = H.z0 + 4; z < GLASS; z += PITCH) at(0, 0, z, z, 0, 0, LAMP);
  both(H.half, H.half, H.z0, H.z1, 1, 1, SILL); both(H.half, H.half, H.z0, H.z1, 2, 2, PLANK); both(H.half, H.half, H.z0, H.z1, 3, WALL - 1, "glass"); both(H.half, H.half, H.z0, H.z1, WALL, WALL, PLANK);
  for (let z = H.z0; z <= H.z1; z++) if ((z - H.z0) % PITCH === 0 || z === H.z1) both(H.half, H.half, z, z, 1, WALL, FRAME);

  // the roof: glass, a rib of wood over every wall between rooms, the gables, the ridge and the eaves
  for (let v = -H.half; v <= H.half; v++) {
    at(v, v, H.z0, H.z1, roof(v) - (step(v) % 2 || !step(v) ? 0 : 1), roof(v), "glass");
    for (const z of [H.z0, H.z0 + PITCH, H.z0 + 2 * PITCH, ROOMS_END, GLASS, H.z1]) at(v, v, z, z, roof(v), roof(v), step(v) % 2 ? DARK : slab("dark_oak", false));
  }
  for (const z of [H.z0, H.z1]) for (let v = -H.half; v <= H.half; v++) { at(v, v, z, z, 1, 1, SILL); at(v, v, z, z, 2, 2, PLANK); at(v, v, z, z, 3, WALL - 1, v && Math.abs(v) % 7 === 0 ? FRAME : "glass"); at(v, v, z, z, WALL, roof(v) - (step(v) % 2 ? 0 : 1), PLANK); }
  at(0, 0, H.z0 - 1, H.z1, roof(0), roof(0), FRAME + ' ["pillar_axis"="z"]');
  both(H.half + 1, H.half + 1, H.z0 - 1, H.z1, WALL, WALL, slab("dark_oak", true));

  // the gable: a door, and over it the beetle
  at(-3, 3, H.z0, H.z0, 1, WALL, FRAME); at(-1, 1, H.z0, H.z0, 1, 4, "air");
  at(-1, -1, H.z0, H.z0, 4, 4, stair("dark_oak", "-x", true)); at(1, 1, H.z0, H.z0, 4, 4, stair("dark_oak", "+x", true));
  BEETLE.forEach((row, i) => [...row].forEach((c, k) => { const v = k - 4, y = WALL + 6 - i; if (Math.hypot(v, y - WALL - 3) > 4.3) return; at(v, v, H.z0, H.z0, y, y, c === "X" ? "black_concrete" : Math.hypot(v, y - WALL - 3) > 3 ? "orange_stained_glass" : "yellow_stained_glass"); }));
  both(2, 2, H.z0 - 1, H.z0 - 1, 4, 4, `lantern`);
  const p = plate(F); box(p.sign.x, p.sign.y, p.sign.z, p.sign.x, p.sign.y, p.sign.z, `wall_sign ["facing_direction"=${p.face}]`);

  // the rooms
  for (const e of housePlan(F)) {
    const s = SCENES[e.title], end = !!s.end, W = e.u1 - e.u0 - 1, D = e.back - e.front - 1, where = cell(e, e.front), wood = (t) => (end ? t : t.replace('"pillar_axis"="x"', '"pillar_axis"="z"'));
    for (const u of [e.u0, e.u1]) if (end) at(u, u, GLASS, H.z1 - 1, 1, 5, PLANK); else if (u > H.z0) at(-s.side * FRONT, -s.side * (H.half - 1), u, u, 1, 5, PLANK);
    if (end) { at(e.u0 + 1, e.u1 - 1, GLASS, GLASS, 1, 1, slab("dark_oak", false)); at(e.u0, e.u1, GLASS, GLASS, 5, 5, FRAME + ' ["pillar_axis"="x"]'); for (const u of [e.u0, e.u1]) at(u, u, GLASS, GLASS, 1, 4, FRAME); }
    else { const f = -s.side * FRONT; at(f, f, e.u0 + 1, e.u1 - 1, 1, 1, slab("dark_oak", false)); at(f, f, e.u0, e.u1, 5, 5, FRAME + ' ["pillar_axis"="z"]'); for (const u of [e.u0, e.u1]) at(f, f, u, u, 1, 4, FRAME); }
    const put = (x, v, x2, v2, y0, y1, t) => { const [ax, az] = where(x, v), [bx, bz] = where(x2, v2); box(X + Math.min(ax, bx), F + y0, Math.min(az, bz), X + Math.max(ax, bx), F + y1, Math.max(az, bz), wood(t)); };
    stage(e.title, put, W, D, 6, s);
    put(W >> 1, 1, W >> 1, 1, 0, 0, LAMP); put(W >> 1, 1, W >> 1, 1, 1, 1, "air"); for (let v = 2; v < D; v += 4) put(1, v, W - 2, v, WALL - 1, WALL - 1, "light_block_15");      // seen by nobody, as in the museum
    if (end) at(e.post, e.post, GLASS, GLASS, 1, 4, FRAME);
    box(e.sign.x, e.sign.y, e.sign.z, e.sign.x, e.sign.y, e.sign.z, `wall_sign ["facing_direction"=${e.face}]`); box(e.button.x, e.button.y, e.button.z, e.button.x, e.button.y, e.button.z, `stone_button ["facing_direction"=${e.face}]`);
  }
  for (let z = H.z0 + 2; z < GLASS; z += 6) at(0, 0, z, z, 4, 4, "light_block_15"); both(8, 8, GLASS - 2, GLASS - 2, 4, 4, "light_block_15");
  // lanterns down the middle, plants where the end hall meets the walls
  for (let z = H.z0 + 5; z < GLASS; z += PITCH) { at(0, 0, z, z, 9, roof(0) - 1, "iron_chain"); at(0, 0, z, z, 8, 8, 'lantern ["hanging"=true]'); }
  both(H.half - 1, H.half - 1, ROOMS_END + 2, ROOMS_END + 2, 1, 1, SOFT("azalea_leaves_flowered")); both(H.half - 2, H.half - 1, GLASS - 1, GLASS - 1, 0, 0, LAMP);

}
