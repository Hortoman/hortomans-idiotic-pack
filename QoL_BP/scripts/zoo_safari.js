// The safari under the zoo (his order, 2026-12-30): whole ecosystems with living animals, deep under the island. Pure: no game.
// HOW IT GROWS FOR EVER: a room is a SLOT NUMBER with a fixed place. Slots are never renumbered or moved.
//   Level 0 (floor y 24): a corridor west to east with four rooms each side, 48 x 48 inside, 20 high. Slots 0-7.
//   Slots 8-15 are the same plan one level down (floor y 0), 16-23 below that: LEVEL blocks apart.
//   A new ecosystem is one entry in ECOSYSTEMS with the next free slot. An entry without animals is an empty room.
export const DEPTH = 24, LEVEL = 24, SIZE = 48, HIGH = 20, PER_LEVEL = 8;
const COLS = [-49, 0, -98, 49];                   // nearest the middle first
const HALL = { z0: 9, z1: 17 };                   // the corridor's two walls, which are the rooms' front walls
export const ECOSYSTEMS = [
  { slot: 0, key: "outback", name: "The Outback", animals: [["kangaroo", 4], ["look_diprotodon_adult", 2], ["look_megatherium_adult", 1], ["look_palorchestes_adult", 2],
    ["look_thylacoleo_adult", 2], ["look_whollydooleya_adult", 2], ["look_pangolin_adult", 2], ["look_echidna_adult", 3]] },
];
export const BUILT_SLOTS = 8;
/** The block of ground that belongs to the safari: four levels, 32 rooms, down to the bedrock. Nothing else may be dug in it (tests/island_test.mjs). */
export const RESERVE = { x0: -100, x1: 98, y0: -50, y1: DEPTH + HIGH + 1, z0: HALL.z0 - SIZE - 1, z1: HALL.z1 + SIZE + 1 };
/** Where a slot is. `front` is the z of its glass wall, `into` the way from there into the room. */
export function slot(n) {
  const level = Math.floor(n / PER_LEVEL), north = n % 2 === 0, x0 = COLS[Math.floor((n % PER_LEVEL) / 2)];
  return { n, level, y: DEPTH - level * LEVEL, x0, x1: x0 + SIZE - 1, z0: north ? HALL.z0 - SIZE : HALL.z1 + 1, z1: north ? HALL.z0 - 1 : HALL.z1 + SIZE, front: north ? HALL.z0 : HALL.z1, into: north ? -1 : 1 };
}
/** The rooms, and a place for every animal of those that have some. */
export function safariPlan(data) {
  return Array.from({ length: BUILT_SLOTS }, (_, n) => {
    const r = slot(n), eco = ECOSYSTEMS.find((e) => e.slot === n), members = [];
    for (const [id, count] of eco?.animals ?? []) {
      const mob = data.mobs.find((m) => m.id === "qol:" + id && !m.stage);
      for (let i = 0; mob && i < count; i++) {
        const k = members.length, a = 6 + (k % 6) * 7, d = 10 + Math.floor(k / 6) * 6;          // in rows on the dry ground, before the water
        members.push({ ...mob, stage: undefined, tag: `qolzoo_safari_${eco.key}_${id}_${i}`, x0: r.x0, x1: r.x1 + 1, z0: r.z0, z1: r.z1 + 1, y: r.y + 1,
          spot: { x: r.x0 + a + 0.5, z: r.front + r.into * d + 0.5 } });
      }
    }
    return { ...r, key: eco?.key, members, x1: r.x1 + 1, z1: r.z1 + 1, end: { x1: r.x1, z1: r.z1 },
      title: eco?.name ?? `Safari room ${n + 1}\nempty`, sign: { x: r.x0 + 25, y: r.y + 2, z: r.front - r.into }, face: r.into < 0 ? 3 : 2 };
  });
}

function stairsDown(box, stair, top) {                // from the basement passage, westward to the safari corridor
  const lid = DEPTH + 8;
  for (let i = 0; i <= top - DEPTH; i++) {
    const x = -33 - i, y = top - i;
    if (y + 5 > lid) box(x, Math.max(y - 1, lid), 11, x, y + 5, 15, "stone_bricks");
    box(x, y + 1, 12, x, y + 4, 14, "air");
    if (y > DEPTH + 1) box(x, y > lid ? y - 1 : DEPTH + 1, 12, x, y - 1, 14, "stone_bricks");
    box(x, y, 12, x, y, 14, stair("stone_brick", "+x", false));
  }
  const end = -33 - (top - DEPTH) - 1;                // close what is left of the shaft behind the last step
  box(end, lid, 11, end, lid + 4, 15, "stone_bricks");
}

function room(box, r, { stair, noise }) {
  const { x0, y, z0, front, into } = r, x1 = r.end.x1, z1 = r.end.z1, open = !r.key, out = r.key === "outback";
  const at = (a, d, a2, d2, y0, y1, type) => {       // a = along the front from the room's west wall, d = steps in from the glass
    const z = [front + into * (d + 1), front + into * (d2 + 1)].sort((p, q) => p - q);
    box(x0 + a, y + y0, z[0], x0 + a2, y + y1, z[1], type);
  };
  box(x0 - 1, y - 1, z0 - 1, x1 + 1, y - 1, z1 + 1, out ? "red_sandstone" : "stone_bricks");       // what sand rests on
  box(x0, y, z0, x1, y, z1, out ? "red_sand" : "smooth_stone");
  box(x0, y + 1, z0, x1, y + HIGH, z1, "air");                              // since the island is solid (T40.13) a room is dug
  for (const x of [x0 - 1, x1 + 1]) box(x, y, z0 - 1, x, y + HIGH, z1 + 1, "stone_bricks");
  for (const z of [z0 - 1, z1 + 1]) box(x0 - 1, y, z, x1 + 1, y + HIGH, z, "stone_bricks");
  box(x0 - 1, y + HIGH + 1, z0 - 1, x1 + 1, y + HIGH + 1, z1 + 1, out ? "light_blue_concrete" : "stone_bricks");
  if (out) for (const [y0, y1, t] of [[1, 2, "red_sandstone"], [3, 4, "orange_terracotta"], [5, HIGH, "light_blue_concrete"]]) box(x0, y + y0, front, x1, y + y1, front, t);
  box(x0 + 4, y + 1, front, x0 + 21, y + 5, front, "glass"); box(x0 + 27, y + 1, front, x0 + 44, y + 5, front, "glass");
  box(x0 + 23, y + 1, front, x0 + 23, y + 1, front, "fence_gate");          // one wide: you fit, a diprotodon does not
  box(x0 + 23, y + 2, front, x0 + 23, y + 2, front, "air");
  if (open) for (let a = 5; a < SIZE; a += 12) for (let d = 5; d < SIZE; d += 12) at(a, d, a, d, 0, 0, "sea_lantern");
  for (const high of [5, 11]) for (let a = 2; a < SIZE; a += 6) at(a, 0, a, SIZE - 1, high, high, "light_block_15");   // light nobody sees
  if (!out) return;
  // the painted desert: three walls of bands under a blue sky, with far-off mesas and a low sun
  for (const [a, a2, d, d2] of [[0, 0, 0, 47], [47, 47, 0, 47], [1, 46, 47, 47]]) {
    at(a, d, a2, d2, 1, 2, "red_sandstone"); at(a, d, a2, d2, 3, 4, "orange_terracotta"); at(a, d, a2, d2, 5, HIGH, "light_blue_concrete");
  }
  for (const [a, w, h] of [[3, 9, 7], [20, 6, 6], [33, 11, 8]]) { at(a, 47, a + w, 47, 5, h - 1, "brown_terracotta"); at(a + 2, 47, a + w - 2, 47, h, h, "brown_terracotta"); }
  at(26, 47, 28, 47, 13, 15, "shroomlight");
  for (let a = 1; a < 47; a++) for (let d = 0; d < 46; d++) {
    const n = noise(a, d) % 23;
    if (n < 3) at(a, d, a, d, 0, 0, n ? "coarse_dirt" : "orange_terracotta");
  }
  // the great red rock, stepped like Uluru
  [[28, 31, 44, 42, 1, 2], [29, 32, 43, 41, 3, 4], [31, 32, 42, 41, 5, 6], [33, 33, 40, 40, 7, 7]].forEach(([a, d, a2, d2, lo, hi], i) => at(a, d, a2, d2, lo, hi, i % 2 ? "orange_terracotta" : "hardened_clay"));
  for (let a = 30; a <= 42; a += 3) at(a, 31, a, 31, 1, 4, "brown_terracotta");     // the gullies down its face
  // the billabong, its muddy shore first
  at(5, 30, 20, 43, 0, 0, "coarse_dirt"); at(7, 32, 18, 41, 0, 0, "water"); at(9, 31, 15, 42, 0, 0, "water");
  // a dirt track round the middle
  for (const [a, d, a2, d2] of [[3, 7, 44, 8], [3, 26, 44, 27], [3, 7, 4, 27], [43, 7, 44, 27], [23, 0, 24, 8]]) at(a, d, a2, d2, 0, 0, "brown_terracotta");
  // gum trees
  for (const [a, d, h] of [[2, 24, 7], [22, 36, 9], [45, 22, 6], [25, 44, 8], [3, 45, 7], [45, 45, 9], [44, 5, 6]]) {
    at(a, d, a, d, 1, h, "stripped_birch_log");
    for (const [da, dd, dy] of [[0, 0, 1], [-1, 0, 0], [1, 1, 0], [0, -1, -1]]) at(Math.max(1, a + da - 1), Math.max(0, d + dd - 1), Math.min(46, a + da + 1), Math.min(46, d + dd + 1), h + dy, h + dy, `acacia_leaves ["persistent_bit"=true]`);
  }
  for (const [a, d] of [[8, 4], [14, 15], [19, 23], [27, 12], [34, 19], [39, 4], [12, 29], [28, 28], [40, 29], [6, 19], [33, 11], [46, 36], [17, 5], [37, 24]]) at(a, d, a, d, 1, 1, "deadbush");
  // the lookout, left of the door: a deck you climb to, over the animals
  at(5, 1, 15, 5, 4, 4, "dark_oak_planks");
  for (const [a, d] of [[5, 5], [15, 5], [5, 1], [15, 1]]) at(a, d, a, d, 1, 3, "stripped_acacia_log");
  at(5, 5, 15, 5, 5, 5, "dark_oak_fence"); at(5, 1, 5, 4, 5, 5, "dark_oak_fence"); at(15, 1, 15, 4, 5, 5, "dark_oak_fence"); at(5, 1, 15, 1, 5, 5, "dark_oak_fence");
  for (let i = 0; i < 4; i++) at(19 - i, 2, 19 - i, 3, 1 + i, 1 + i, stair("dark_oak", "-x", false));
  at(15, 2, 15, 3, 5, 5, "air");
}

export function safari(p, box, tools) {
  for (const level of new Set(p.safari.map((r) => r.level))) {
    const y = DEPTH - level * LEVEL;
    box(-99, y, HALL.z0, 97, y + 8, HALL.z1, "stone_bricks");
    box(-98, y + 1, HALL.z0 + 1, 96, y + 7, HALL.z1 - 1, "air");
    for (let x = -94; x < 97; x += 8) box(x, y, 13, x, y, 13, "sea_lantern");
  }
  for (const r of p.safari) {
    room(box, r, tools);
    box(r.sign.x, r.sign.y, r.sign.z, r.sign.x, r.sign.y, r.sign.z, `wall_sign ["facing_direction"=${r.face}]`);
  }
  stairsDown(box, tools.stair, tools.top);
}
