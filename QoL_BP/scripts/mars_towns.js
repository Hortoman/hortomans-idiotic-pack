// FOR CLAUDE: read ../docs/ALIENS.md first. ALIEN TOWNS (2.14.0): pure data, NO game API (testable in node). Towns are a function of the map only, like the terrain.
import * as G from "./marsgeo.js";
import { HOUSES } from "./mars_tomb_data.js";
import { NX, NZ, spotHash, townSpot } from "./mars_spots.js";
export { NX };
import { graded, column, levelOf, ringOf } from "./blend.js";

export const PAD_CLEAR = 300, POLAR_LAT = 68, CLIFF_RANGE = 13, MOUNTAIN_UP = 25;
export const VARIANTS = ["plain", "cliff", "polar", "mountain"];
export const KINDS = ["gun", "dome", "cat"];
const hash = spotHash;
const heightAt = (mx, mz) => G.heightIn(mx, Math.max(0.5, Math.min(G.HZ - 0.5, mz)));

// houses: [middle dx, middle dz, door side +1 (south) / -1 (north)]. 2.16.0: no platforms; every house stands at its own ground height (blend.js), paths run to the middle.
// 2.80.0 (owner: "Alien settlers, lived in", domes half dug in, lights, farms; like the town at the landing): round shells of radius 4 with sand blown up their sides, a glass farm, lamps.
const RING = [[-14, -14, 1], [0, -15, 1], [14, -14, 1], [-15, 0, 1], [-14, 15, -1], [0, 15, -1], [14, 15, -1]];
export const LAYOUTS = {
  plain:    { half: 22, wall: "white_terracotta", floor: "red_sandstone", houses: RING },
  polar:    { half: 22, wall: "packed_ice", floor: "snow", houses: RING.filter((_, i) => i !== 3) },
  mountain: { half: 22, wall: "polished_deepslate", floor: "polished_blackstone", houses: RING },
  cliff:    { half: 22, wall: "orange_terracotta", floor: "smooth_red_sandstone", low: true, houses: RING },
};
const FARM = { x: 14, z: 0 };   // the middle of the glass farm, 11 x 7
export const STEEP = 10;   // a house is never more than this above or below the middle of its town

const cache = new Map();
/** The town of grid cell (i, j), or null. { mx, mz, x, z, y (floor), top (cleared up to), bottom, variant } */
export function townIn(i, j) {
  const key = i + j * NX; let t = cache.get(key); if (t !== undefined) return t;
  t = null;
  if (townSpot(i, j)) {
    const [mx, mz] = townSpot(i, j);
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
    const hs = []; for (let a = -4; a <= 4; a++) for (let b = -4; b <= 4; b++) hs.push(land(t, x + a, z + b).h);
    const g = Math.max(t.y - STEEP, Math.min(t.y + STEEP, levelOf(hs, L.low)));
    return { x, z, side, g, x1: x - 4, x2: x + 4, z1: side > 0 ? z - 4 : z - 7, z2: side > 0 ? z + 7 : z + 4, step: [x, z + side * 8] };
  });
  { const hs = []; for (let a = -5; a <= 5; a++) for (let b = -3; b <= 3; b++) hs.push(land(t, FARM.x + a, FARM.z + b).h);
    homes.push({ farm: true, x: FARM.x, z: FARM.z, g: Math.max(t.y - STEEP, Math.min(t.y + STEEP, levelOf(hs, L.low))), x1: FARM.x - 5, x2: FARM.x + 5, z1: FARM.z - 3, z2: FARM.z + 3, step: [FARM.x - 6, FARM.z] }); }
  const road = paths(t, homes, H);
  const square = { x1: -3, x2: 3, z1: -2, z2: 2, g: t.y };   // 2.17.0: the town's workshop
  const level = new Map();
  for (let dx = -H; dx <= H; dx++) for (let dz = -H; dz <= H; dz++) {
    const n = land(t, dx, dz), way = road.get(`${dx},${dz}`), home = [...homes, square].find((q) => ringOf(q, dx, dz) === 0);
    const to = home ? home.g : way ?? graded([...homes, square], dx, dz, n.h);
    const top = home || way !== undefined ? L.floor : n.top; level.set(`${dx},${dz}`, [to, home ? "" : n.top, way !== undefined]);
    for (const [y1, y2, id] of column(n.h, to, top, n.under, home || way !== undefined ? Math.max(n.h, to + 5) : n.h)) box(dx, y1, dz, dx, y2, dz, id);
    if (to === n.h && top !== n.top) one(dx, to, dz, top);
  }
  const bank = (x, z, dx, dz, r) => {                                                       // sand blown against a shell
    const at = level.get(`${x + dx},${z + dz}`); if (!at || !at[1] || at[2]) return; const d = Math.hypot(dx, dz), high = (d < r + 0.9 ? 2 : 1) + (hash(t.mx + x + dx, t.mz + z + dz, 21) < 0.35 ? -1 : 0);
    if (high > 0) box(x + dx, at[0] + 1, z + dz, x + dx, at[0] + high, z + dz, at[1]);
  };
  homes.filter((q) => !q.farm).forEach(({ x, z, side, g: f }, n) => {
    for (let a = -4; a <= 4; a++) for (let b = -4; b <= 4; b++) {
      let from = 0; const wall = []; for (let q = 1; q <= 5; q++) { const d = Math.sqrt(a * a + b * b + (q - 0.5) ** 2 * 1.15); if (d < 3.5) from = q; else if (d < 4.6) wall.push(q); }
      for (const q of wall) one(x + a, f + q, z + b, q === 3 && (Math.abs(a) <= 1 || Math.abs(b) <= 1) ? "glass" : a === 0 || b === 0 ? "iron_block" : L.wall);
      if (from) box(x + a, f + 1, z + b, x + a, f + from, z + b, "air");
    }
    one(x, f + 5, z, "ochre_froglight");
    for (let a = -6; a <= 6; a++) for (let b = -6; b <= 6; b++) { const d = Math.hypot(a, b); if (d > 4.4 && d < 6.3) bank(x, z, a, b, 4.4); }
    const front = z + 5 * side, back = z - 2 * side, bx = (((x % 16) + 16) % 16) === 0 ? x : x - 1;   // a bed is never split between chunks
    box(x - 1, f + 1, Math.min(z + 4 * side, front), x + 1, f + 2, Math.max(z + 4 * side, front), L.wall); box(x, f + 1, Math.min(z + 3 * side, front), x, f + 1, Math.max(z + 3 * side, front), "air");
    box(x - 1, f + 1, Math.min(z + 6 * side, z + 7 * side), x + 1, f + 3, Math.max(z + 6 * side, z + 7 * side), "air");
    one(x, f + 3, front, "verdant_froglight");
    one(x, f + 1, front, trapdoor);                                        // the doorway is ONE block high
    one(x, f + 1, front + side, "stone_pressure_plate");                   // the doormat
    one(bx, f + 1, back, bed(false)); one(bx + 1, f + 1, back, bed(true));
    houses.push({ door: { x: t.x + x, y: f + 1, z: t.z + front }, bed: { x: t.x + bx, y: f + 1, z: t.z + back }, spawn: { x: t.x + x + 0.5, y: f + 1, z: t.z + z + 0.5 }, kind: KINDS[n % 3] });
  });
  { const { x, z, g: f } = homes.at(-1);                                                    // the farm: a glass barrel, a ditch, two beds of crops
    box(x - 5, f, z - 3, x + 5, f, z + 3, "red_sandstone"); box(x - 4, f, z - 2, x + 4, f, z - 1, 'farmland ["moisturized_amount"=7]'); box(x - 4, f, z + 2, x + 4, f, z + 2, 'farmland ["moisturized_amount"=7]'); box(x - 4, f, z + 1, x + 4, f, z + 1, "water");
    for (let b = -3; b <= 3; b++) { const wall = []; let from = 0; for (let q = 1; q <= 4; q++) { const d = Math.hypot(b, q - 0.5); if (d < 2.7) from = q; else if (d < 3.7) wall.push(q); }
      if (from) box(x - 5, f + 1, z + b, x + 5, f + from, z + b, "air"); for (const q of wall) { box(x - 5, f + q, z + b, x + 5, f + q, z + b, "glass"); for (const a of [-5, 0, 5]) one(x + a, f + q, z + b, "iron_block"); } }
    for (let a = -4; a <= 4; a++) for (const b of [-2, -1, 2]) one(x + a, f + 1, z + b, `${b > 0 ? "beetroot" : "wheat"} ["growth"=${hash(t.mx + a, t.mz + b, 22) < 0.7 ? 7 : 4}]`);
    for (const a of [-5, 5]) one(x + a, f + 4, z, "ochre_froglight"); }
  for (const [x, z] of [[-6, -5], [6, -5], [-6, 7], [6, 7]]) { const at = level.get(`${x},${z}`); if (!at || !at[1] || at[2]) continue; box(x, at[0] + 1, z, x, at[0] + 3, z, "iron_bars"); one(x, at[0] + 4, z, "verdant_froglight"); }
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
