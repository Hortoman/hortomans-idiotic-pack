// THE TEMPLE OF THE BLACK PHARAOH on Mars (T40.6): what the game side needs of it. The build itself is made by ../mars_tomb.py: one structure per chunk, which mars.js places when the
// ground of that chunk is there. Cells are dx, dz from the landing pad; y as in the world.
import { CORNER, PIECES, CHESTS, SPAWNS, SITES as PLACES, CELL as START, LEDGE, HELL, GROUND } from "./mars_tomb_data.js";
export { LEDGE, HELL, GROUND, PLACES };
export const CELL = { dx: START[0], y: START[1], dz: START[2] };             // where the abducted wake up
export const chests = CHESTS.map(([dx, y, dz, loot]) => ({ dx, y, dz, loot }));
export const spawns = SPAWNS.map(([id, dx, y, dz]) => ({ id, dx, y, dz }));
const byChunk = new Map(PIECES.map(([i, j, y]) => [`${i},${j}`, { id: `qol:tomb_${i}_${j}`, y, i, j }]));
/** The piece of the temple in a chunk of the dimension, or undefined: { id, x, y, z }. */
export function pieceAt(cx, cz, pad) {
  const p = byChunk.get(`${cx - (pad.x + CORNER[0]) / 16},${cz - (pad.z + CORNER[1]) / 16}`);
  return p && { id: p.id, x: cx * 16, y: p.y, z: cz * 16 };
}
export const chunksOf = (pad) => PIECES.map(([i, j]) => [(pad.x + CORNER[0]) / 16 + i, (pad.z + CORNER[1]) / 16 + j]);

// 2.76.0: the first temple stood in the north wall; everything it ever touched is wiped before the ground is laid here
const OLD = [-5, 4, -6, 8];   // chunks round the pad's own: from x, to x, from z, to z
export function wiped(pad) {
  const px = pad.x >> 4, pz = pad.z >> 4, out = new Map(chunksOf(pad).map((c) => [c.join(), c]));
  for (let i = OLD[0]; i <= OLD[1]; i++) for (let j = OLD[2]; j <= OLD[3]; j++) out.set([px + i, pz + j].join(), [px + i, pz + j]);
  return [...out.values()];
}
// what one sees across the canyon from the landing: 10 x 10 chunks, the most one ticking area may hold
export const VISTA = { x: -80, z: 63, chunks: 10 };

// ---- what goes into the chests: [item, amount] per slot
export const LOOT = {
  guard: [["minecraft:iron_pickaxe", 1], ["minecraft:bread", 6], ["minecraft:torch", 16]],
  food: [["minecraft:bread", 8], ["minecraft:cooked_beef", 6], ["minecraft:golden_carrot", 4]],
  lasers: [["qol:raw_coltan", 6], ["minecraft:redstone", 24], ["minecraft:glowstone_dust", 12], ["minecraft:iron_ingot", 8]],
  store: [["minecraft:iron_ingot", 16], ["minecraft:glass", 12], ["minecraft:stick", 16]],
  mine: [["qol:raw_coltan", 8], ["minecraft:coal", 8], ["minecraft:raw_iron", 14], ["minecraft:raw_gold", 8], ["minecraft:coal", 20], ["minecraft:rail", 12]],
  tomb: [["minecraft:gold_ingot", 6], ["minecraft:bone", 9], ["minecraft:lapis_lazuli", 12], ["minecraft:golden_apple", 1]],
  decoy: [["minecraft:gold_nugget", 11], ["minecraft:rotten_flesh", 6], ["minecraft:paper", 1]],
  treasure: [["qol:tantalum", 3], ["minecraft:redstone", 2], ["minecraft:gold_ingot", 24], ["minecraft:emerald", 12], ["minecraft:diamond", 5], ["minecraft:golden_apple", 3], ["minecraft:gold_block", 4]],
  bones: Array.from({ length: 27 }, () => ["minecraft:bone", 64]),
};

