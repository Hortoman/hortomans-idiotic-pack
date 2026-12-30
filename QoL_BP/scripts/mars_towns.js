// FOR CLAUDE: read ../docs/ALIENS.md first. ALIEN TOWNS (2.14.0): pure data, NO game API (testable in node). Towns are a function of the map only, like the terrain.
import * as G from "./marsgeo.js";
import { HOUSES } from "./mars_tomb_data.js";
import { graded, column, levelOf, ringOf } from "./blend.js";

export const NX = 24, NZ = 12, CHANCE = 0.55, PAD_CLEAR = 300, POLAR_LAT = 68, CLIFF_RANGE = 13, MOUNTAIN_UP = 25;
export const VARIANTS = ["plain", "cliff", "polar", "mountain"];
export const KINDS = ["gun", "dome", "cat"];
const hash = (i, j, n) => { let h = Math.imul(i * 374761393 ^ j * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return ((h >>> 0) % 10000) / 10000; };
const heightAt = (mx, mz) => G.heightIn(mx, Math.max(0.5, Math.min(G.HZ - 0.5, mz)));

// houses: [min dx, min dz, door side +1 (south) / -1 (north)]. 2.16.0: no platforms; every house stands at its own ground height (blend.js), paths run to the middle.
const RING = [[-14, -14, 1], [-3, -15, 1], [10, -14, 1], [-15, -2, -1], [10, -2, -1], [-14, 10, -1], [-3, 11, -1], [10, 10, -1]];
const ROWS = [[-14, -14, 1], [-8, -14, 1], [4, -14, 1], [10, -14, 1], [-14, 8, 1], [4, 8, 1], [10, 8, 1]];
export const LAYOUTS = {
  plain:    { half: 20, round: true,  wall: "smooth_red_sandstone", floor: "red_sandstone", houses: RING },
  polar:    { half: 20, round: true,  wall: "packed_ice", floor: "snow", houses: [0, 1, 2, 5, 6, 7].map((i) => RING[i]) },
  mountain: { half: 20, round: false, wall: "blackstone", floor: "polished_deepslate", houses: ROWS },
  cliff:    { half: 20, round: false, wall: "cut_red_sandstone", floor: "smooth_red_sandstone", low: true,
    houses: [[-14, -18, 1], [-8, -18, 1], [4, -18, 1], [10, -18, 1], [-14, -7, 1], [-8, -7, 1], [4, -7, 1], [10, -7, 1], [-14, 8, 1], [10, 8, 1]] },
};
export const STEEP = 10;   // a house is never more than this above or below the middle of its town

const cache = new Map();
/** The town of grid cell (i, j), or null. { mx, mz, x, z, y (floor), top (cleared up to), bottom, variant } */
export function townIn(i, j) {
  const key = i + j * NX; let t = cache.get(key); if (t !== undefined) return t;
  t = null;
  if (hash(i, j, 1) < CHANCE) {
    const cw = G.W / NX, ch = G.HZ / NZ;
    const mx = Math.round((i * cw + cw / 2 + (hash(i, j, 2) - 0.5) * 160) / 16) * 16, mz = Math.round((j * ch + ch / 2 + (hash(i, j, 3) - 0.5) * 160) / 16) * 16;
    if (Math.hypot(mx - G.LANDING.mx, mz - G.LANDING.mz) > PAD_CLEAR && mz > 80 && mz < G.HZ - 80) {
      const y = heightAt(mx + 0.5, mz + 0.5), hs = [];
      for (let a = -24; a <= 24; a += 8) for (let b = -24; b <= 24; b += 8) hs.push(heightAt(mx + a + 0.5, mz + b + 0.5));
      const lo = Math.min(...hs), hi = Math.max(...hs), lat = G.latLonOf(mx, mz)[0];
      const variant = Math.abs(lat) >= POLAR_LAT ? "polar" : hi - lo >= CLIFF_RANGE ? "cliff" : y > G.BASE_Y + MOUNTAIN_UP || (hi - lo >= 8 && y > G.BASE_Y) ? "mountain" : "plain";
      t = { mx, mz, x: G.X0 + mx, z: G.Z0 + mz, y, top: Math.min(y + 60, Math.max(y + 18, hi + 4)), bottom: Math.max(1, Math.min(lo, y) - 3), variant };
    }
  }
  cache.set(key, t);
  return t;
}
export function allTowns() { const out = []; for (let i = 0; i < NX; i++) for (let j = 0; j < NZ; j++) { const t = townIn(i, j); if (t) out.push(t); } return out; }
// towns within r of a dimension position; the copy in the wrap margin keeps its own x
export function townsNear(x, z, r) {
  const out = [], cw = G.W / NX, ch = G.HZ / NZ, ci = Math.floor((x - G.X0) / cw), cj = Math.floor((z - G.Z0) / ch), R = Math.ceil((r + 100) / Math.min(cw, ch));
  for (let i = ci - R; i <= ci + R; i++) for (let j = cj - R; j <= cj + R; j++) {
    if (j < 0 || j >= NZ) continue;
    const wrap = Math.floor(i / NX), t = townIn(((i % NX) + NX) % NX, j); if (!t) continue;
    const tx = t.x + wrap * G.W;
    if (Math.abs(tx - x) <= r && Math.abs(t.z - z) <= r) out.push({ ...t, x: tx });
  }
  return out;
}
export function nearestTown(variant, x, z) {
  let best, d = Infinity;
  for (const t of allTowns()) if (t.variant === variant) { const n = Math.hypot(t.x - x, t.z - z); if (n < d) { d = n; best = t; } }
  return best;
}

const trapdoor = 'iron_trapdoor ["direction"=2,"open_bit"=true,"upside_down_bit"=false]';
const bed = (head) => `bed ["direction"=3,"head_piece_bit"=${head}]`;
// the natural surface of the map at a town offset: height and the two materials there
function land(t, dx, dz) {
  const mx = t.mx + dx + 0.5, mz = t.mz + dz + 0.5, h = heightAt(mx, mz);
  const slope = Math.max(Math.abs(heightAt(mx - 1, mz) - h), Math.abs(heightAt(mx + 1, mz) - h), Math.abs(heightAt(mx, mz - 1) - h), Math.abs(heightAt(mx, mz + 1) - h));
  const g = G.ground(mx, mz, slope), rock = G.strata(g.rock, mx, h, mz);
  return { h, top: g.surf || rock, under: g.under || rock };
}
// the shortest way from the middle to every doorstep, round the houses; then heights that never step more than one block
function paths(t, homes, H) {
  const blocked = (x, z) => homes.some((q) => x >= q.x1 && x <= q.x2 && z >= q.z1 && z <= q.z2);
  const key = (x, z) => x + "," + z, from = new Map([[key(0, 0), null]]), queue = [[0, 0]];
  for (let k = 0; k < queue.length; k++) {
    const [x, z] = queue[k];
    for (const [a, b] of [[x, z + 1], [x, z - 1], [x + 1, z], [x - 1, z]]) if (Math.abs(a) <= H && Math.abs(b) <= H && !from.has(key(a, b)) && !blocked(a, b)) { from.set(key(a, b), [x, z]); queue.push([a, b]); }
  }
  const at = new Map([[key(0, 0), t.y]]);
  for (const q of homes) {
    const way = []; for (let c = q.step; c; c = from.get(key(...c))) way.push(c);
    if (!from.has(key(...q.step))) continue;
    const fixed = way.map((c, i) => [i, at.get(key(...c))]).filter(([, v]) => v !== undefined);
    fixed.push([-1, q.g]);
    for (let i = 0, prev = q.g; i < way.length; i++) {
      const k = key(...way[i]); if (at.has(k)) { prev = at.get(k); continue; }
      let lo = prev - 1, hi = prev + 1; for (const [j, v] of fixed) { lo = Math.max(lo, v - Math.abs(i - j)); hi = Math.min(hi, v + Math.abs(i - j)); }
      prev = Math.max(lo, Math.min(hi, land(t, ...way[i]).h)); if (lo > hi) prev = Math.round((lo + hi) / 2);
      at.set(k, prev);
    }
  }
  return at;
}
const built = new Map();
/** The whole town as { boxes: [x1,y1,z1,x2,y2,z2,id] in order, houses: [{door, plate, bed, spawn, kind}], road } in dimension coordinates. */
export function build(t) {
  const memo = `${t.x},${t.z}`; if (built.has(memo)) return built.get(memo);
  const L = LAYOUTS[t.variant], boxes = [], houses = [], H = L.half;
  const box = (a, b, c, d, e, f, id) => boxes.push([t.x + a, b, t.z + c, t.x + d, e, t.z + f, id]);
  const one = (a, b, c, id) => box(a, b, c, a, b, c, id);
  // every house at its own height; its pad takes in the two blocks in front of the door
  const homes = L.houses.map(([x, z, side]) => {
    const hs = []; for (let a = 0; a < 5; a++) for (let b = 0; b < 5; b++) hs.push(land(t, x + a, z + b).h);
    const g = Math.max(t.y - STEEP, Math.min(t.y + STEEP, levelOf(hs, L.low)));
    return { x, z, side, g, x1: x, x2: x + 4, z1: side > 0 ? z : z - 2, z2: side > 0 ? z + 6 : z + 4, step: [x + 2, side > 0 ? z + 7 : z - 3] };
  });
  const road = paths(t, homes, H);
  const square = { x1: -3, x2: 3, z1: -2, z2: 2, g: t.y };   // 2.17.0: the town's workshop
  for (let dx = -H; dx <= H; dx++) for (let dz = -H; dz <= H; dz++) {
    const n = land(t, dx, dz), way = road.get(`${dx},${dz}`), home = [...homes, square].find((q) => ringOf(q, dx, dz) === 0);
    const to = home ? home.g : way ?? graded([...homes, square], dx, dz, n.h);
    const top = home || way !== undefined ? L.floor : n.top;
    for (const [y1, y2, id] of column(n.h, to, top, n.under, home || way !== undefined ? Math.max(n.h, to + 5) : n.h)) box(dx, y1, dz, dx, y2, dz, id);
    if (to === n.h && top !== n.top) one(dx, to, dz, top);
  }
  homes.forEach(({ x, z, side, g: f }, n) => {
    const front = side > 0 ? z + 4 : z, back = side > 0 ? z + 1 : z + 3;
    box(x, f + 1, z, x + 4, f + 3, z + 4, L.wall);
    if (L.round) {   // a low dome: corners off, a smaller cap
      for (const [a, c] of [[0, 0], [4, 0], [0, 4], [4, 4]]) one(x + a, f + 3, z + c, "air");
      box(x + 1, f + 4, z, x + 3, f + 4, z + 4, L.wall); box(x, f + 4, z + 1, x + 4, f + 4, z + 3, L.wall);
      box(x + 1, f + 5, z + 1, x + 3, f + 5, z + 3, L.wall);
    } else box(x, f + 4, z, x + 4, f + 4, z + 4, L.wall);
    box(x + 1, f + 1, z + 1, x + 3, f + 3, z + 3, "air");
    one(x, f + 2, z + 2, "glass"); one(x + 4, f + 2, z + 2, "glass");
    one(x + 2, f + 4, z + 2, "ochre_froglight");
    one(x + 2, f + 1, front, trapdoor);                                   // the doorway is ONE block high
    one(x + 2, f + 1, front + 2 * side, "stone_pressure_plate");          // the doormat
    one(x + 1, f + 1, back, bed(false)); one(x + 2, f + 1, back, bed(true));
    houses.push({ door: { x: t.x + x + 2, y: f + 1, z: t.z + front }, bed: { x: t.x + x + 1, y: f + 1, z: t.z + back }, spawn: { x: t.x + x + 2.5, y: f + 1, z: t.z + z + 2.5 }, kind: KINDS[n % 3] });
  });
  const stocks = [];
  const stock = (dx, dz, id, items) => { one(dx, t.y + 1, dz, id); stocks.push({ at: { x: t.x + dx, y: t.y + 1, z: t.z + dz }, items }); };
  stock(-2, -1, "furnace", [[0, "qol:raw_coltan", 5], [1, "minecraft:coal", 2]]);
  stock(2, -1, "furnace", [[0, "qol:raw_coltan", 4], [1, "minecraft:coal", 2]]);
  stock(2, 1, "barrel", [[0, "minecraft:redstone", 3], [1, "minecraft:coal", 4]]);
  one(-2, t.y + 1, 1, "crafting_table");
  const town = { boxes, houses, road, stocks };
  built.set(memo, town);
  return town;
}

/** The parts of any town inside the chunk at (x0, z0), clipped to it. */
export function boxesFor(x0, z0) {
  const out = [];
  for (const t of townsNear(x0 + 8, z0 + 8, 40)) for (const [a, b, c, d, e, f, id] of build(t).boxes) {
    const x1 = Math.max(a, x0), x2 = Math.min(d, x0 + 15), z1 = Math.max(c, z0), z2 = Math.min(f, z0 + 15);
    if (x1 <= x2 && z1 <= z2 && b <= e) out.push([x1, b, z1, x2, e, z2, id]);
  }
  return out;
}
// 2.76.0: the town at the landing is part of the temple's pieces (mars_tomb.py); its houses work like all others
const PADX = Math.floor(G.LANDING.x), PADZ = Math.floor(G.LANDING.z), abs = ([x, y, z]) => ({ x: PADX + x, y, z: PADZ + z });
export const HOME = HOUSES.map((h) => ({ door: abs(h.door), bed: abs(h.bed), spawn: abs(h.spawn), kind: h.kind }));
/** Houses of all towns within about r of a place, the one at the landing too. */
export const housesNear = (x, z, r) => [...HOME.filter((h) => Math.abs(h.door.x - x) <= r && Math.abs(h.door.z - z) <= r), ...townsNear(x, z, r).flatMap((t) => build(t).houses)];
export const housesIn = (cx, cz) => housesNear(cx * 16 + 8, cz * 16 + 8, 40).filter((q) => Math.floor(q.spawn.x / 16) === cx && Math.floor(q.spawn.z / 16) === cz);
export const stocksIn = (cx, cz) => townsNear(cx * 16 + 8, cz * 16 + 8, 40).flatMap((t) => build(t).stocks).filter((q) => Math.floor(q.at.x / 16) === cx && Math.floor(q.at.z / 16) === cz);
export const deepFor = (x0, z0) => { const t = townsNear(x0 + 8, z0 + 8, 30)[0]; return t ? t.bottom : undefined; };
