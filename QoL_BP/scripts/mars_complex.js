// FOR CLAUDE: read ../HANDOFF.md and docs/MARS_COMPLEX.md first. THE TOMB OF THE IRON PHARAOH (2.11.0): pure data, NO game API (testable in node).
// The whole complex is a list of `fill` boxes written in coordinates RELATIVE TO THE LANDING PAD (dx east, dz south) with absolute y. The chunk builder (mars.js) fills them after the ground,
// so it appears as the land appears. It sits in the canyon wall just south of the pad: facade + rooms (dz 16..46), bridge and towers over the trench (dz 57..108), mines in the far wall (dz 108..140).
import { LAND_Y } from "./marsgeo.js";
// Heights below are written for a landing field at y 185; DY (end of file) moves the whole complex with the real landing height.
export const DY = LAND_Y - 185;
export const LEDGE = 99 + DY;                       // y of the floor blocks of the facade ledge, hall, cells and bridge (a player stands at 100)
export const DEEP = { dx1: -40, dx2: 32, dz1: -4, dz2: 144, y: Math.max(1, 60 + DY) };   // the ground under these chunks is solid down to y 60
export const CELL = { dx: -25, y: LEDGE + 1, dz: 37 };                 // where the abducted wake up
export const ops = [], chests = [], spawns = [];
const box = (x1, y1, z1, x2, y2, z2, id) => ops.push([Math.min(x1, x2), Math.min(y1, y2), Math.min(z1, z2), Math.max(x1, x2), Math.max(y1, y2), Math.max(z1, z2), id]);
const air = (x1, y1, z1, x2, y2, z2) => box(x1, y1, z1, x2, y2, z2, "air");
const one = (x, y, z, id) => box(x, y, z, x, y, z, id);
const chest = (x, y, z, loot) => { one(x, y, z, "chest"); chests.push({ dx: x, y, dz: z, loot }); };
const alien = (kind, x, y, z) => spawns.push({ id: "qol:alien_" + kind, dx: x + 0.5, y, dz: z + 0.5 });
const L = 99, F = 44;   // F = the plane of the facade

// ---- the rock mass behind the facade, and the ledge in front of it
box(-28, 60, 26, 28, 160, F, "red_sandstone");
for (const y of [112, 130, 148]) box(-28, y, 26, 28, y + 1, F, "orange_terracotta");
air(-34, L + 1, F + 1, 26, 166, F + 14);
box(-34, L - 2, F + 1, 26, L, F + 12, "smooth_red_sandstone");
for (let x = -32; x <= 24; x += 8) box(x, 60, F + 1, x + 1, L - 3, F + 3, "red_sandstone");   // buttresses
for (let x = -34; x <= 26; x += 4) one(x, L + 1, F + 12, "red_sandstone_wall");

// ---- the facade
box(-28, L + 1, F, 28, 160, F, "smooth_red_sandstone");
for (const x of [-27, -5, 4, 26]) { box(x, L + 1, F + 1, x + 1, 140, F + 1, "red_sandstone"); box(x, 138, F + 1, x + 1, 140, F + 2, "chiseled_red_sandstone"); box(x, L + 1, F + 1, x + 1, L + 2, F + 2, "chiseled_red_sandstone"); }
box(-28, 141, F + 1, 28, 143, F + 2, "orange_terracotta");
for (let i = 0; i <= 12; i++) box(-24 + i * 2, 144 + i, F + 1, 24 - i * 2, 144 + i, F + 1, i % 3 === 2 ? "orange_terracotta" : "red_sandstone");
box(-2, 147, F + 2, 2, 151, F + 2, "gold_block"); one(0, 149, F + 2, "verdant_froglight");
// four seated colossi with alien dome heads
for (const c of [-21, -12, 12, 21]) {
  box(c - 3, L + 1, F + 1, c + 3, L + 2, F + 6, "cut_sandstone");                                    // plinth
  for (const s of [-2, 1]) { box(c + s, L + 3, F + 4, c + s + 1, L + 12, F + 5, "smooth_sandstone"); box(c + s, L + 3, F + 6, c + s + 1, L + 3, F + 6, "smooth_sandstone"); box(c + s, L + 11, F + 1, c + s + 1, L + 12, F + 3, "smooth_sandstone"); }
  box(c - 3, L + 3, F + 1, c + 3, L + 10, F + 2, "cut_sandstone");                                   // throne
  box(c - 2, L + 13, F + 1, c + 2, L + 24, F + 2, "smooth_sandstone");                               // torso
  for (const s of [-3, 3]) { box(c + s, L + 14, F + 1, c + s, L + 23, F + 2, "smooth_sandstone"); box(c + s, L + 13, F + 3, c + s, L + 14, F + 5, "smooth_sandstone"); }
  box(c - 2, L + 25, F + 1, c + 2, L + 26, F + 2, "gold_block");                                     // collar
  box(c - 2, L + 27, F + 1, c + 2, L + 28, F + 2, "smooth_sandstone");                               // chin
  box(c - 3, L + 29, F + 1, c + 3, L + 34, F + 3, "smooth_sandstone");                               // the dome
  box(c - 2, L + 35, F + 1, c + 2, L + 36, F + 2, "smooth_sandstone"); box(c - 1, L + 37, F + 1, c + 1, L + 37, F + 1, "smooth_sandstone");
  for (const s of [-2, 1]) box(c + s, L + 30, F + 3, c + s + 1, L + 32, F + 3, "blackstone");        // eyes
  one(c - 2, L + 31, F + 3, "verdant_froglight"); one(c + 2, L + 31, F + 3, "verdant_froglight");
}
// door
air(-3, L + 1, F - 1, 3, L + 11, F + 3);
box(-4, L + 1, F + 1, -4, L + 12, F + 1, "gold_block"); box(4, L + 1, F + 1, 4, L + 12, F + 1, "gold_block"); box(-4, L + 12, F + 1, 4, L + 12, F + 1, "gold_block");

// ---- great hall
air(-11, L + 1, 27, 9, L + 12, F - 1);
box(-11, L, 27, 9, L, F - 1, "smooth_sandstone"); box(-2, L, 27, 2, L, F, "orange_terracotta");
for (const x of [-8, 6]) for (let z = 30; z <= 40; z += 5) { box(x, L + 1, z, x + 1, L + 12, z + 1, "cut_red_sandstone"); box(x, L + 8, z, x + 1, L + 8, z + 1, "ochre_froglight"); }
for (let z = 29; z <= 41; z += 4) { one(-11, L + 1, z, "soul_lantern"); one(9, L + 1, z, "soul_lantern"); one(-1, L + 13, z, "ochre_froglight"); }
alien("dome", -4, L + 1, 34); alien("dome", 3, L + 1, 34);

// ---- cell block (west): a corridor with three cells on each side
air(-27, L + 1, 31, -12, L + 4, 33); air(-11, L + 1, 31, -11, L + 4, 33);
box(-27, L, 26, -12, L, 42, "hardened_clay");
for (const x of [-27, -22, -17]) for (const [z1, z2, bars] of [[26, 29, 30], [35, 41, 34]]) {
  air(x, L + 1, z1, x + 3, L + 4, z2);
  box(x, L + 1, bars, x + 3, L + 4, bars, "iron_bars");
  box(x + 1, L + 1, bars, x + 1, L + 2, bars, "gravel");                                              // the loose patch: punch it out
  one(x + 3, L + 1, z1 === 26 ? z1 : z2, "brown_wool"); one(x, L + 4, z1 === 26 ? z1 : z2, "ochre_froglight");
}
for (const x of [-25, -18]) one(x, L + 5, 32, "ochre_froglight");
chest(-13, L + 1, 31, "guard");

// ---- stairs up to the living quarters (east side of the hall), y 100 -> 116
air(10, L + 1, 41, 15, L + 6, 43); box(10, L, 41, 15, L, 43, "smooth_sandstone");
for (let i = 1; i <= 16; i++) { const z = 41 - i; air(13, L + i + 1, z, 15, L + i + 5, z); box(13, L + i, z, 15, L + i, z, "smooth_sandstone"); }

// ---- living quarters (floor y 115)
const Q = 115;
air(-24, Q + 1, 28, 12, Q + 7, F - 1); air(13, Q + 1, 26, 15, Q + 6, 26);
box(-24, Q, 28, 12, Q, F - 1, "smooth_stone"); air(13, Q + 1, 25, 15, Q + 6, 25); box(10, Q, 25, 12, Q, 27, "smooth_stone"); air(10, Q + 1, 25, 12, Q + 4, 27);
box(-24, Q + 1, 34, 12, Q + 7, 34, "cut_red_sandstone"); box(-24, Q + 1, 37, 12, Q + 7, 37, "cut_red_sandstone"); air(-24, Q + 1, 35, 12, Q + 7, 36);   // corridor
for (const x of [-12, 0]) { box(x, Q + 1, 28, x, Q + 7, 33, "cut_red_sandstone"); box(x, Q + 1, 38, x, Q + 7, F - 1, "cut_red_sandstone"); }
for (const x of [-18, -6, 6]) { air(x, Q + 1, 34, x + 1, Q + 3, 34); air(x, Q + 1, 37, x + 1, Q + 3, 37); }
air(12, Q + 1, 35, 12, Q + 3, 36); air(10, Q + 1, 28, 11, Q + 3, 33);
for (let x = -22; x <= 10; x += 6) one(x, Q + 7, 35, "ochre_froglight");
// bunks (north west), mess (north middle), hatchery (north east), laser workshop (south west), store (south middle), shrine (south east)
for (let x = -23; x <= -15; x += 4) { box(x, Q + 1, 28, x + 1, Q + 1, 29, "red_wool"); box(x, Q + 3, 28, x + 1, Q + 3, 29, "red_wool"); }
box(-9, Q + 1, 30, -3, Q + 1, 30, "smooth_stone_slab"); chest(-10, Q + 1, 28, "food");
for (const [x, z] of [[2, 29], [4, 31], [7, 29], [9, 30]]) { one(x, Q + 1, z, "slime"); one(x, Q + 2, z, "verdant_froglight"); }
for (let x = -23; x <= -15; x += 3) one(x, Q + 1, F - 1, "smithing_table"); one(-22, Q + 1, F - 1, "furnace"); one(-19, Q + 1, F - 1, "crafting_table"); one(-21, Q + 1, F - 1, "redstone_block"); chest(-14, Q + 1, F - 1, "lasers");
for (let x = -10; x <= -3; x += 2) chest(x, Q + 1, F - 1, x % 4 === 0 ? "store" : "food");
box(3, Q + 1, F - 1, 9, Q + 3, F - 1, "gold_block"); one(6, Q + 4, F - 1, "verdant_froglight");
alien("dome", -19, Q + 1, 31); alien("dome", -6, Q + 1, 32); alien("cat", 5, Q + 1, 32); alien("gun", -19, Q + 1, 40); alien("cat", -5, Q + 1, 39);

// ---- stairs down and the Pharaoh's room (17 x 17, floor y 83)
const P = 83;
for (let i = 1; i <= 16; i++) { const z = 43 - i; air(10, L - i + 1, z, 12, Math.min(L - i + 5, L + 6), z); box(10, L - i, z, 12, L - i, z, "smooth_sandstone"); }
air(9, P + 1, 26, 12, P + 4, 28); box(9, P, 26, 12, P, 28, "smooth_sandstone");
air(-8, P + 1, 26, 8, P + 9, 42);
box(-8, P - 1, 26, 8, P - 1, 42, "cut_red_sandstone"); box(-8, P, 26, 8, P, 42, "smooth_sandstone");
for (const x of [-9, 9]) for (let z = 28; z <= 40; z += 4) { box(x, P + 1, z, x, P + 9, z, x < 0 || z > 30 ? "gold_block" : "smooth_sandstone"); }
box(-4, P, 30, 5, P, 37, "gold_block"); box(-3, P, 31, 4, P, 36, "lapis_block");
chest(0, P, 33, "bones"); chest(1, P, 33, "bones");                      // the "sarcophagus": a buried double chest
box(-2, P + 1, 32, 3, P + 1, 35, "red_carpet");
for (const [x, z] of [[-4, 30], [5, 30], [-4, 37], [5, 37]]) { one(x, P + 1, z, "gold_block"); one(x, P + 2, z, "candle"); }
for (const [x, z] of [[-3, 33], [4, 33], [-3, 34], [4, 34]]) one(x, P + 1, z, "decorated_pot");
for (const x of [-7, -3, 3, 7]) { one(x, P + 9, 27, "ochre_froglight"); one(x, P + 9, 41, "ochre_froglight"); one(x, P + 9, 34, "ochre_froglight"); }
box(-7, P + 1, 40, -5, P + 1, 41, "gold_block"); box(5, P + 1, 40, 7, P + 1, 41, "emerald_block"); one(-7, P + 2, 41, "gold_block"); one(7, P + 2, 41, "emerald_block");
for (const x of [-7, -5, 5, 7]) chest(x, P + 1, 27, "treasure");
alien("cat", -5, P + 1, 36); alien("cat", 6, P + 1, 36); alien("cat", 0, P + 1, 39);

// ---- the way down from the rim: a slot with switchback stairs west of the facade (y 184 -> 99)
{
  let y = 184, z = 24, dir = 1, lane = 0;
  const x = () => (lane ? -33 : -37);
  // the causeway from the pad to the head of the stairs
  box(-37, 150, 20, 0, 183, 24, "cut_sandstone"); box(-37, 184, 20, 0, 184, 24, "smooth_sandstone"); air(-37, 185, 20, 0, 189, 24);
  box(-4, 150, 3, 0, 183, 19, "cut_sandstone"); box(-4, 184, 3, 0, 184, 19, "smooth_sandstone"); air(-4, 185, 3, 0, 189, 19);
  while (y > L) {
    const n = Math.min(20, y - L);
    for (let i = 1; i <= n; i++) { y--; z += dir; air(x(), y + 1, z, x() + 3, y + 5, z); box(x(), y - 1, z, x() + 3, y, z, "smooth_red_sandstone"); if (i % 7 === 0) one(x(), y + 1, z, "soul_lantern"); }
    // landing, then turn into the other lane
    const a = z + dir, b = z + dir * 4; air(-37, y + 1, Math.min(a, b), -30, y + 5, Math.max(a, b)); box(-37, y - 1, Math.min(a, b), -30, y, Math.max(a, b), "smooth_red_sandstone");
    z = a; lane ^= 1; dir = -dir;
    if (y > L) z = a - dir;
  }
  // flat passage from the foot of the stairs to the ledge
  air(-37, L + 1, Math.min(z, F), -30, L + 5, F + 2); box(-37, L - 1, Math.min(z, F), -30, L, F + 6, "smooth_red_sandstone"); air(-37, L + 1, F, -30, L + 5, F + 8);
}

// ---- the iron bridge over the trench, two towers
box(-2, L, F + 13, 2, L, 109, "iron_block"); air(-2, L + 1, F + 13, 2, L + 4, 109);
for (const x of [-3, 3]) { box(x, L, F + 13, x, L, 109, "iron_block"); box(x, L + 1, F + 13, x, L + 1, 109, "iron_bars"); }
for (const z of [70, 92]) {
  for (const x of [-5, 4]) for (const dz of [-4, 3]) box(x, 20, z + dz, x + 1, L + 13, z + dz + 1, "iron_block");
  box(-5, L, z - 4, 5, L, z + 4, "iron_block");
  for (const x of [-5, 5]) box(x, L + 1, z - 4, x, L + 1, z + 4, "iron_bars");
  box(-5, L + 13, z - 4, 5, L + 13, z + 4, "iron_block");
  for (const x of [-5, 5]) box(x, L + 14, z - 4, x, L + 14, z + 4, "iron_bars");
  for (const dz of [-4, 4]) box(-5, L + 14, z + dz, 5, L + 14, z + dz, "iron_bars");
  one(0, L + 14, z, "sea_lantern"); one(0, L + 12, z, "sea_lantern");
  alien("gun", -3, L + 14, z - 2); alien("gun", 3, L + 14, z + 2);
}

// ---- the mines in the far wall: three galleries joined by a stair
box(-10, L - 2, 106, 10, L, 112, "oak_planks"); air(-10, L + 1, 106, 10, L + 5, 112);
for (const fy of [87, 99, 111]) {
  box(-22, fy, 113, 22, fy, 140, "red_sandstone");
  for (const x of [-20, 0, 18]) { air(x, fy + 1, 113, x + 2, fy + 4, 138); box(x, fy, 113, x + 2, fy, 138, "oak_planks"); box(x + 1, fy + 1, 114, x + 1, fy + 1, 137, "rail"); for (let z = 116; z <= 136; z += 5) { one(x, fy + 4, z, "oak_planks"); one(x + 2, fy + 4, z, "oak_planks"); box(x, fy + 1, z, x, fy + 3, z, "oak_fence"); one(x, fy + 4, z + 1, "ochre_froglight"); } }
  for (const z of [113, 126, 137]) { air(-20, fy + 1, z, 20, fy + 3, z + 1); box(-20, fy, z, 20, fy, z + 1, "oak_planks"); }
  for (const [x, z, ore] of [[-17, 120, "iron_ore"], [-6, 131, "gold_ore"], [8, 119, "redstone_ore"], [14, 133, "emerald_ore"], [-12, 133, "iron_ore"], [5, 140, "diamond_ore"]]) box(x, fy + 1, z, x + 1, fy + 2, z + 1, ore);
  for (const [x, z] of [[-13, 126], [9, 137], [-2, 113]]) box(x, fy + 1, z, x + 1, fy + 2, z + 1, "qol:coltan_ore");   // 2.17.0: coltan showing in every gallery
  chest(-19, fy + 1, 139 - 1, "mine"); chest(19, fy + 1, 114, "mine");
  alien("dome", 1, fy + 1, 126);
}
for (let i = 1; i <= 12; i++) { air(8, L + i + 1, 112 + i, 10, L + i + 4, 112 + i); box(8, L + i, 112 + i, 10, L + i, 112 + i, "oak_planks"); air(-11, L - i + 1, 112 + i, -9, L - i + 4, 112 + i); box(-11, L - i, 112 + i, -9, L - i, 112 + i, "oak_planks"); }
box(8, 111, 125, 10, 111, 125, "oak_planks"); air(8, 112, 125, 10, 115, 125); box(-11, 87, 125, -9, 87, 125, "oak_planks"); air(-11, 88, 125, -9, 91, 125);
air(3, 112, 126, 10, 114, 127); box(3, 111, 126, 10, 111, 127, "oak_planks"); air(-18, 88, 126, -9, 90, 127); box(-18, 87, 126, -9, 87, 127, "oak_planks"); air(-9, L + 1, 113, 9, L + 3, 114);

// ---- move everything to the real landing height (nothing below y 1)
for (const o of ops) { o[1] = Math.max(1, o[1] + DY); o[4] = Math.max(1, o[4] + DY); }
for (const e of chests.concat(spawns)) e.y += DY;

// ---- the rim: two obelisks and two cat sphinxes framing the way to the stairs
export function rimBoxes(groundAt) {   // they stand on the ground, so they need its height
  const out = [], b = (x1, y1, z1, x2, y2, z2, id) => out.push([x1, y1, z1, x2, y2, z2, id]);
  for (const x of [-10, 8]) { const g = groundAt(x, 14); b(x - 1, g - 4, 13, x + 3, g, 17, "cut_sandstone"); b(x, g + 1, 14, x + 2, g + 10, 16, "smooth_sandstone"); b(x + 1, g + 11, 15, x + 1, g + 14, 15, "smooth_sandstone"); b(x + 1, g + 15, 15, x + 1, g + 15, 15, "gold_block"); }
  for (const x of [-18, 12]) {   // lying cats facing the pad
    const g = groundAt(x, 8);
    b(x, g - 3, 6, x + 4, g, 16, "cut_sandstone");
    b(x + 1, g + 1, 9, x + 3, g + 3, 15, "smooth_sandstone");
    b(x + 1, g + 1, 6, x + 1, g + 1, 8, "smooth_sandstone"); b(x + 3, g + 1, 6, x + 3, g + 1, 8, "smooth_sandstone");
    b(x + 1, g + 2, 9, x + 3, g + 6, 10, "smooth_sandstone");
    b(x + 1, g + 7, 9, x + 1, g + 8, 10, "smooth_sandstone"); b(x + 3, g + 7, 9, x + 3, g + 8, 10, "smooth_sandstone");
    b(x + 1, g + 5, 8, x + 1, g + 5, 8, "verdant_froglight"); b(x + 3, g + 5, 8, x + 3, g + 5, 8, "verdant_froglight");
  }
  return out;
}

// ---- what goes into the chests: [item, amount] per slot
export const LOOT = {
  guard: [["minecraft:iron_pickaxe", 1], ["minecraft:bread", 6], ["minecraft:torch", 16]],
  food: [["minecraft:bread", 8], ["minecraft:cooked_beef", 6], ["minecraft:golden_carrot", 4]],
  lasers: [["qol:raw_coltan", 6], ["minecraft:redstone", 24], ["minecraft:glowstone_dust", 12], ["minecraft:iron_ingot", 8]],
  store: [["minecraft:iron_ingot", 16], ["minecraft:glass", 12], ["minecraft:stick", 16]],
  mine: [["qol:raw_coltan", 8], ["minecraft:coal", 8], ["minecraft:raw_iron", 14], ["minecraft:raw_gold", 8], ["minecraft:coal", 20], ["minecraft:rail", 12]],
  treasure: [["qol:tantalum", 3], ["minecraft:redstone", 2], ["minecraft:gold_ingot", 24], ["minecraft:emerald", 12], ["minecraft:diamond", 5], ["minecraft:golden_apple", 3], ["minecraft:gold_block", 4]],
  bones: Array.from({ length: 27 }, () => ["minecraft:bone", 64]),
};

// ---- clipped to one chunk, in dimension coordinates. pad = { x, z } of the landing pad; groundAt(dx, dz) = height of the land.
export function boxesFor(x0, z0, pad, groundAt) {
  const out = [], x1 = x0 - pad.x, z1 = z0 - pad.z;
  if (x1 + 15 < DEEP.dx1 || x1 > DEEP.dx2 || z1 + 15 < DEEP.dz1 || z1 > DEEP.dz2) return out;
  for (const o of ops.concat(rimBoxes(groundAt))) {
    const a = Math.max(o[0], x1), b = Math.min(o[3], x1 + 15), c = Math.max(o[2], z1), d = Math.min(o[5], z1 + 15);
    if (a > b || c > d) continue;
    for (let y = o[1]; y <= o[4]; y += 128) out.push([pad.x + a, y, pad.z + c, pad.x + b, Math.min(o[4], y + 127), pad.z + d, o[6]]);
  }
  return out;
}
export const deepFor = (x0, z0, pad) => (x0 - pad.x + 15 >= DEEP.dx1 && x0 - pad.x <= DEEP.dx2 && z0 - pad.z + 15 >= DEEP.dz1 && z0 - pad.z <= DEEP.dz2 ? DEEP.y : undefined);
