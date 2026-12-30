// FOR CLAUDE: what an anthill looks like on the surface (T40, 2026-12-30; his answer: "By biome"). Craters of thrown-out soil on grass, a clay tower on dry land, a heap of needles in woods.
// All of it follows the ground column by column. Round it: bare earth, a worn trail to a tree the ants strip (the cycles of the megafauna notes: "Ants carry leaves", "Ants strip leaves"), and a
// patch of black earth with flowers where an old mound was opened ("Black earth stays"). Only air, plants and natural ground ever change.
export const short = (id) => String(id).replace(/^minecraft:/, "");
export const SURFACE = /^(grass_block|dirt|podzol|coarse_dirt|rooted_dirt|dirt_with_roots|mycelium|moss_block|mud|sand|red_sand|gravel|clay|stone|andesite|diorite|granite|snow_block|packed_mud|terracotta|hardened_clay|[a-z_]+_terracotta|sandstone|red_sandstone)$/;
export const SOFT = /^(air|cave_air|void_air|short_grass|tallgrass|tall_grass|fern|large_fern|double_plant|[a-z_]*flower|poppy|dandelion|[a-z_]*tulip|[a-z_]*orchid|allium|azure_bluet|oxeye_daisy|cornflower|lily_of_the_valley|lilac|rose_bush|peony|sunflower|dead_bush|deadbush|leaf_litter|bush|firefly_bush|short_dry_grass|tall_dry_grass|snow_layer|sweet_berry_bush|brown_mushroom|red_mushroom|glow_lichen)$/;
const LOG = /_(log|stem)$|^(log|log2)$/, LEAF = /leaves/;
const read = (dim, x, y, z) => { try { return dim.getBlock({ x, y, z }); } catch { return undefined; } };
const idOf = (b) => { try { return b ? short(b.typeId) : ""; } catch { return ""; } };
/** First free height over the natural ground of a column, looked for from `up` above to `down` below y0; undefined = nothing natural there (or not loaded). Trees are looked through. */
export function surf(dim, x, z, y0, up = 7, down = 9) {
  for (let y = y0 + up; y >= y0 - down; y--) { const id = idOf(read(dim, x, y, z)); if (!id) return undefined; if (SOFT.test(id) || LEAF.test(id) || LOG.test(id)) continue; return SURFACE.test(id) ? y + 1 : undefined; }
  return undefined;
}
export const STYLES = ["craters", "tower", "needles"];
/** Which look belongs here: the biome when the game tells it, else what lies and grows about. */
export function styleOf(dim, x, y0, z) {
  let biome = ""; try { biome = short(dim.getBiome?.({ x, y: y0, z })?.id ?? ""); } catch { /* older game */ }
  if (/desert|mesa|badlands|savanna/.test(biome)) return "tower";
  if (/taiga|forest|grove|jungle|redwood/.test(biome) && !/flower_forest/.test(biome)) return "needles";
  if (biome) return "craters";
  const under = idOf(read(dim, x, y0 - 1, z)); if (/sand|terracotta|clay/.test(under)) return "tower"; if (under === "podzol") return "needles";
  let logs = 0; for (let a = -15; a <= 15; a += 3) for (let b = -15; b <= 15; b += 3) if (LOG.test(idOf(read(dim, x + a, y0 + 1, z + b)))) logs++;
  return logs >= 3 ? "needles" : "craters";
}
// where the craters lie, as [dx, dz, radius of the hole's ring]
export const CRATERS = [[-7, -8, 2.6], [7, -9, 2.6], [-9, 2, 3.4], [8, 3, 3], [0, 8, 3.2], [-6, 11, 2.2], [13, -3, 2.2], [12, 11, 2.6], [-14, -4, 2.2], [-13, 9, 2.4]];
export const REACH = 17;   // nothing of the mound itself goes farther than this from its middle
/** Raises the anthill whose stair starts under (x, y0, z) and comes out toward -z. Returns { x, y, z, style, tree? } or null when that spot is not free. */
export function buildMound(dim, x, y0, z, rnd = Math.random, style = styleOf(dim, x, y0, z)) {
  if (!SOFT.test(idOf(read(dim, x, y0, z)))) return null;
  const pick = (list) => "minecraft:" + list[Math.floor(rnd() * list.length)], tops = new Map();
  const top = (bx, bz) => { const k = bx + "," + bz; if (!tops.has(k)) tops.set(k, surf(dim, bx, bz, y0)); return tops.get(k); };
  const mouth = (bx, bz) => Math.abs(bx - x) <= 1 && bz <= z - 3 && bz >= z - 14;             // the way in stays open
  const ground = (bx, bz, type) => { const y = top(bx, bz); if (y === undefined) return; const b = read(dim, bx, y - 1, bz); if (b && SURFACE.test(idOf(b))) b.setType(type); const p = read(dim, bx, y, bz); if (p && SOFT.test(idOf(p)) && !/air/.test(idOf(p))) p.setType("minecraft:air"); };
  const pile = (bx, bz, h, list) => { const y = top(bx, bz); if (y === undefined || mouth(bx, bz)) return; for (let d = 0; d < h; d++) { const b = read(dim, bx, y + d, bz); if (!b || !SOFT.test(idOf(b))) return; b.setType(pick(list)); } };
  const SOIL = ["packed_mud", "packed_mud", "dirt", "coarse_dirt"], bare = style === "needles" ? ["podzol", "podzol", "coarse_dirt"] : style === "tower" ? ["packed_mud", "coarse_dirt", "hardened_clay"] : ["coarse_dirt", "dirt", "packed_mud"];
  const wide = style === "craters" ? 15 : 9, wob = [rnd() * 6, rnd() * 6];
  for (let a = -REACH; a <= REACH; a++) for (let b = -REACH; b <= REACH; b++) { const d = Math.hypot(a, b), t = Math.atan2(b, a), edge = wide + 1.6 * Math.sin(t * 3 + wob[0]) + 1.1 * Math.sin(t * 5 + wob[1]); if (d < edge - 1.5 || (d < edge && rnd() < 0.5)) ground(x + a, z + b, pick(bare)); }
  const dome = (r, h, list, cz = -2) => { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) { const q = Math.hypot(a, b) / (r + 0.3); if (q <= 1) pile(x + a, z + cz + b, Math.round((1 - q * q) * h + rnd() * 0.6), list); } };
  if (style === "craters") {
    for (const [cx, cz, r] of CRATERS) for (let a = -5; a <= 5; a++) for (let b = -5; b <= 5; b++) {
      const d = Math.hypot(a, b); if (d > r + 0.4) continue;
      if (d > r - 1.5) pile(x + cx + a, z + cz + b, d < r - 0.4 ? 2 : 1, SOIL);
      else if (d <= 1) { const y = top(x + cx, z + cz); if (y !== undefined) for (const dy of d < 0.5 ? [1, 2] : [1]) { const g = read(dim, x + cx + a, y - dy, z + cz + b); if (g && SURFACE.test(idOf(g))) g.setType("minecraft:air"); } }
    }
    dome(5, 4, SOIL);
  } else if (style === "needles") {
    dome(8, 7, ["podzol", "podzol", "podzol", "coarse_dirt", "dirt_with_roots"], 0);
    for (let n = 0; n < 7; n++) { const t = rnd() * 6.28, r = 8 + rnd() * 4; pile(x + Math.round(r * Math.cos(t)), z + Math.round(r * Math.sin(t)), 1, ["podzol", "moss_block", "brown_mushroom"]); }
  } else {
    // a tower of clay with fins and flues, drawn in as it rises, leaning a little
    const H = 10 + Math.floor(rnd() * 5), lean = rnd() * 6.28, clay = ["packed_mud"], band = (h) => { const q = h / H + (rnd() - 0.5) * 0.22; return q < 0.16 ? "coarse_dirt" : q < 0.72 ? "packed_mud" : "hardened_clay"; };      // damp and dark at the foot, baked at the top
    for (let a = -7; a <= 7; a++) for (let b = -7; b <= 7; b++) {
      const y = top(x + a, z + 1 + b); if (y === undefined || mouth(x + a, z + 1 + b)) continue; const t = Math.atan2(b, a);
      for (let h = 0; h <= H; h++) { const s = 1 - h / H, r = 1 + 3.2 * s ** 0.7 + 1.5 * Math.max(0, Math.cos(t * 3 + wob[0])) * s ** 1.5 * 1.7, d = Math.hypot(a - Math.cos(lean) * h * 0.13, b - Math.sin(lean) * h * 0.13); if (d > r) continue; if (d < 0.6 && h > 2) continue; if (h && SOFT.test(idOf(read(dim, x + a, y + h - 1, z + 1 + b)))) break; const c = read(dim, x + a, y + h, z + 1 + b); if (!c || !SOFT.test(idOf(c))) break; c.setType("minecraft:" + band(h)); }
    }
    for (const [cx, cz, h] of [[-9, 4, 4], [8, 6, 5], [7, -6, 3]]) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) pile(x + cx + a, z + cz + b, a || b ? Math.max(1, h - 2 - Math.abs(a) - Math.abs(b)) : h, clay);
  }
  // before the mouth the ground is opened until the stair is out in the light, also on a slope
  for (let j = 8; j <= 14; j++) for (let a = -1; a <= 1; a++) { const y = top(x + a, z - j), feet = y0 + Math.max(0, j - 8); if (y === undefined || y <= feet) continue; for (let h = feet; h < y + 1; h++) { const b = read(dim, x + a, h, z - j); if (b && (SURFACE.test(idOf(b)) || SOFT.test(idOf(b)))) b.setType("minecraft:air"); } }
  const tree = findTree(dim, x, y0, z);
  trail(dim, x, z - 9, tree ?? { x: x + Math.round((rnd() - 0.5) * 16), z: z - 24 }, y0, rnd, top);
  blackEarth(dim, x, y0, z, rnd, top, style === "tower" ? ["short_grass", "short_grass", "deadbush"] : ["fern", "short_grass", "short_grass", "poppy", "dandelion", "azure_bluet", "brown_mushroom"]);
  return { x, y: y0, z, style, tree };
}
/** The nearest tree with leaves within 28 blocks: { x, y, z } of its trunk at the ground, or undefined. */
export function findTree(dim, x, y0, z) {
  for (let r = 14; r <= 28; r += 2) for (let n = 0; n < r * 2; n++) {
    const t = (n / (r * 2)) * 6.283, bx = Math.round(x + r * Math.cos(t)), bz = Math.round(z + r * Math.sin(t)), y = surf(dim, bx, bz, y0); if (y === undefined || !LOG.test(idOf(read(dim, bx, y + 1, bz)))) continue;
    for (let h = 3; h < 14; h++) if (LEAF.test(idOf(read(dim, bx + 1, y + h, bz))) || LEAF.test(idOf(read(dim, bx, y + h, bz + 1)))) return { x: bx, y, z: bz };
  }
  return undefined;
}
function trail(dim, x, z, to, y0, rnd, top) {
  const n = Math.max(Math.abs(to.x - x), Math.abs(to.z - z), 1), bend = (rnd() - 0.5) * 9, len = Math.hypot(to.x - x, to.z - z) || 1;
  for (let i = 0; i <= n; i++) {
    const t = i / n, off = bend * Math.sin(Math.PI * t), bx = Math.round(x + (to.x - x) * t - ((to.z - z) / len) * off), bz = Math.round(z + (to.z - z) * t + ((to.x - x) / len) * off);
    for (const [a, b] of [[0, 0], [1, 0], [0, 1]]) {
      const y = top(bx + a, bz + b); if (y === undefined || (a + b && rnd() < 0.35)) continue;
      const g = read(dim, bx + a, y - 1, bz + b), p = read(dim, bx + a, y, bz + b); if (!g || !SURFACE.test(idOf(g)) || !p || !SOFT.test(idOf(p))) continue;
      g.setType(rnd() < 0.7 ? "minecraft:packed_mud" : "minecraft:coarse_dirt"); p.setType(rnd() < 0.12 ? "minecraft:moss_carpet" : "minecraft:air");       // bits of leaf dropped on the way
    }
  }
}
function blackEarth(dim, x, y0, z, rnd, top, plants) {
  const t = 0.6 + rnd() * 1.9, cx = Math.round(x + 22 * Math.cos(t)), cz = Math.round(z + 22 * Math.sin(t));
  for (let a = -4; a <= 4; a++) for (let b = -4; b <= 4; b++) {
    if (Math.hypot(a, b) > 3.4 + rnd()) continue; const y = top(cx + a, cz + b); if (y === undefined) continue; const g = read(dim, cx + a, y - 1, cz + b), p = read(dim, cx + a, y, cz + b);
    if (!g || !/^(grass_block|dirt|podzol|coarse_dirt|sand|red_sand)$/.test(idOf(g)) || !p || !SOFT.test(idOf(p))) continue; g.setType(rnd() < 0.55 ? "minecraft:podzol" : "minecraft:mud"); p.setType(rnd() < 0.5 && g.typeId !== "minecraft:mud" ? "minecraft:" + plants[Math.floor(rnd() * plants.length)] : "minecraft:air");
  }
}
