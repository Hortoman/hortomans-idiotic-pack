// The light of an island worked out from its list of blocks, the way the game does it: a lamp loses one level a block, more through leaves and water, all of it in a solid block. Shared by light_test.mjs and the pictures (tools/light_view.py).
// Checked cell by cell against what the official server answered (`getLightLevel`) in the museum, Games and Tests. A block that is in none of these lists stops the test: say what it does to light, never guess.
export const LAMP = { lantern: 15, sea_lantern: 15, ochre_froglight: 15, pearlescent_froglight: 15, verdant_froglight: 15, shroomlight: 15, glowstone: 15, end_rod: 14, soul_lantern: 10, soul_campfire: 10, campfire: 15, magma: 3, crying_obsidian: 10, brewing_stand: 1, enchanting_table: 7, ender_chest: 7, brown_mushroom: 1, lava: 15, flowing_lava: 15, torch: 14, soul_torch: 10, redstone_lamp: 0 };
export const lampOf = (n) => (n.startsWith("light_block_") ? +n.slice(12) : LAMP[n] ?? 0);
const CLEAR = /^(air|barrier|light_block_\d+|(soul_)?lantern|(soul_)?torch|end_rod|iron_chain|ladder|lightning_rod|stone_button|web|waterlily|cactus|scaffolding|turtle_egg|hanging_roots|snow_layer|deadbush|azalea|flowering_azalea|short_grass|tall_grass|fern|large_fern|poppy|dandelion|azure_bluet|cornflower|oxeye_daisy|(brown|red)_mushroom|short_dry_grass|tall_dry_grass|crimson_(roots|fungus)|warped_(roots|fungus)|vine|chest|ender_chest|brewing_stand|enchanting_table|anvil|grindstone|cake|campfire|soul_campfire|bell)$|_sign$|glass$|glass_pane$|_fence$|fence_gate$|^fence|_wall$|_bars$|_carpet$|_button$|_grate$|_door$|trapdoor$|_rail$|_banner$|_bed$|coral_fan|pointed_dripstone|^qol:/;
const SOLID = /(_bricks?|_planks|_logs?|_wood|_stem|_tiles|_block|concrete|terracotta|_wool|_froglight|_ice|_basalt|_diorite|_andesite|_deepslate|_quartz|_blackstone|stone|_copper|_table|_furnace|_pillar|_with_roots)$|^(grass_path|hardened_clay|dirt|coarse_dirt|podzol|andesite|diorite|granite|calcite|tuff|clay|mud|packed_mud|sand|red_sand|gravel|snow|sea_lantern|shroomlight|prismarine|furnace|smoker|loom|barrel|bookshelf|deepslate|basalt|blackstone|netherrack|crimson_nylium|crying_obsidian|obsidian|bedrock|soul_soil|magma|bed)$/;
const SOME = { water: 1, flowing_water: 1 };
/** What a block takes from light that enters it, beyond the one level a step: 0 clear, 15 nothing passes. */
export function takes(n, unknown) {
  if (CLEAR.test(n)) return 0;
  if (/leaves/.test(n)) return LEAF;
  if (n in SOME) return SOME[n];
  if (/_slab$|_stairs$/.test(n)) return HALF[n.endsWith("slab") ? "slab" : "stairs"];
  if (SOLID.test(n)) return 15;
  unknown?.add(n); return 15;
}
export let LEAF = 1; export const HALF = { slab: 0, stairs: 0 }; export const setLeaf = (v) => { LEAF = v; };
export function lay(ops, pad = 1) {
  let x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9; for (const [a, b, c, d, e, f] of ops) { if (a < x0) x0 = a; if (b < y0) y0 = b; if (c < z0) z0 = c; if (d > x1) x1 = d; if (e > y1) y1 = e; if (f > z1) z1 = f; }
  x0 -= pad; y0 -= pad; z0 -= pad; x1 += pad; y1 += pad; z1 += pad;
  const W = x1 - x0 + 1, H = y1 - y0 + 1, D = z1 - z0 + 1, names = ["air"], no = new Map([["air", 0]]), cells = new Uint16Array(W * H * D), at = (x, y, z) => ((y - y0) * D + (z - z0)) * W + x - x0;
  for (const [a, b, c, d, e, f, t] of ops) { const [n, ...rest] = t.split(" "), keep = rest.includes("keep"), swap = rest.includes("replace") && rest[rest.indexOf("replace") + 1]; let k = no.get(n); if (k === undefined) { k = names.push(n) - 1; no.set(n, k); }
    for (let y = b; y <= e; y++) for (let z = c; z <= f; z++) { const i = at(a, y, z); if (swap) { for (let q = i; q <= i + d - a; q++) if (names[cells[q]] === swap) cells[q] = k; } else if (keep) { for (let q = i; q <= i + d - a; q++) if (!cells[q]) cells[q] = k; } else cells.fill(k, i, i + d - a + 1); } }
  const inside = (x, y, z) => x >= x0 && x <= x1 && y >= y0 && y <= y1 && z >= z0 && z <= z1;
  return { x0, y0, z0, x1, y1, z1, W, H, D, names, cells, at, inside, name: (x, y, z) => { x = Math.floor(x); y = Math.floor(y); z = Math.floor(z); return inside(x, y, z) ? names[cells[at(x, y, z)]] : "air"; } };
}
function spread(g, light, front, cost) {
  const { W, D, H, cells } = g, steps = [1, -1, W, -W, W * D, -W * D], levels = Array.from({ length: 16 }, () => []); for (const i of front) levels[light[i]].push(i);
  for (let v = 15; v > 1; v--) for (let n = 0; n < levels[v].length; n++) { const i = levels[v][n]; if (light[i] !== v) continue; const x = i % W, z = ((i / W) | 0) % D, y = (i / (W * D)) | 0;
    for (let s = 0; s < 6; s++) { if (s === 0 && x === W - 1 || s === 1 && !x || s === 2 && z === D - 1 || s === 3 && !z || s === 4 && y === H - 1 || s === 5 && !y) continue; const q = i + steps[s], to = v - Math.max(1, cost[cells[q]]); if (to > light[q]) { light[q] = to; levels[to].push(q); } } }
  return light;
}
/** { lamps, sky }: the level of every cell by the lamps alone, and by an open sky at noon. At night the sky gives 4 where noon gives 15: eleven less. */
export function lightOf(g, sky = true) {
  const unknown = new Set(), cost = g.names.map((n) => { const t = takes(n, unknown); return t; }); if (unknown.size) throw new Error("what do these do to light? " + [...unknown].join(", "));
  const lamps = new Uint8Array(g.cells.length), front = [], power = g.names.map(lampOf); for (let i = 0; i < g.cells.length; i++) { const v = power[g.cells[i]]; if (v) { lamps[i] = v; front.push(i); } }
  spread(g, lamps, front, cost); if (!sky) return { lamps };
  const day = new Uint8Array(g.cells.length), top = []; for (let z = g.z0; z <= g.z1; z++) for (let x = g.x0; x <= g.x1; x++) { let v = 15; for (let y = g.y1; y >= g.y0 && v > 0; y--) { const i = g.at(x, y, z); v -= cost[g.cells[i]]; if (v <= 0) break; day[i] = v; top.push(i); } }
  return { lamps, sky: spread(g, day, top, cost) };
}
