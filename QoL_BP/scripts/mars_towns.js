// FOR CLAUDE: read ../docs/ALIENS.md first. ALIEN TOWNS (2.14.0): pure data, NO game API (testable in node). Towns are a function of the map only, like the terrain.
import * as G from "./marsgeo.js";

export const NX = 24, NZ = 12, CHANCE = 0.55, PAD_CLEAR = 300, POLAR_LAT = 68, CLIFF_RANGE = 13, MOUNTAIN_UP = 25;
export const VARIANTS = ["plain", "cliff", "polar", "mountain"];
export const KINDS = ["gun", "dome", "cat"];
const hash = (i, j, n) => { let h = Math.imul(i * 374761393 ^ j * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return ((h >>> 0) % 10000) / 10000; };
const heightAt = (mx, mz) => G.heightIn(mx, Math.max(0.5, Math.min(G.HZ - 0.5, mz)));

// terraces: rectangles [dz0, dz1, level]; dx always -half..half. houses: [min dx, min dz, level, door side +1 (south) / -1 (north)]
const RING = [[-14, -14, 1], [-3, -15, 1], [10, -14, 1], [-15, -2, -1], [10, -2, -1], [-14, 10, -1], [-3, 11, -1], [10, 10, -1]];
export const LAYOUTS = {
  plain:    { half: 20, round: true,  wall: "smooth_red_sandstone", floor: "red_sandstone", terraces: [[-20, 20, 0]], houses: RING.map(([x, z, f]) => [x, z, 0, f]) },
  polar:    { half: 20, round: true,  wall: "packed_ice", floor: "snow", terraces: [[-20, 20, 0]], houses: [0, 1, 2, 5, 6, 7].map((i) => [RING[i][0], RING[i][1], 0, RING[i][2]]) },
  mountain: { half: 20, round: false, wall: "blackstone", floor: "polished_deepslate", terraces: [[-20, -3, 3], [-2, 20, 0]],
    houses: [[-14, -14, 3, 1], [-8, -14, 3, 1], [4, -14, 3, 1], [10, -14, 3, 1], [-14, 8, 0, 1], [4, 8, 0, 1], [10, 8, 0, 1]] },
  cliff:    { half: 20, round: false, wall: "cut_red_sandstone", floor: "smooth_red_sandstone", terraces: [[-20, -9, 8], [-8, 3, 4], [4, 20, 0]],
    houses: [[-14, -18, 8, 1], [-8, -18, 8, 1], [4, -18, 8, 1], [10, -18, 8, 1], [-14, -7, 4, 1], [-8, -7, 4, 1], [4, -7, 4, 1], [10, -7, 4, 1], [-14, 8, 0, 1], [10, 8, 0, 1]] },
};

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
/** The whole town as { boxes: [x1,y1,z1,x2,y2,z2,id] in order, houses: [{door, plate, bed, spawn, kind}] } in dimension coordinates. */
export function build(t) {
  const L = LAYOUTS[t.variant], boxes = [], houses = [], Y = t.y;
  const box = (a, b, c, d, e, f, id) => boxes.push([t.x + a, b, t.z + c, t.x + d, e, t.z + f, id]);
  const one = (a, b, c, id) => box(a, b, c, a, b, c, id);
  const h = L.half;
  for (const [z0, z1, lv] of L.terraces) {
    box(-h, t.bottom, z0, h, Y + lv - 1, z1, L.wall);
    box(-h, Y + lv, z0, h, Y + lv, z1, L.floor);
    box(-h, Y + lv + 1, z0, h, t.top, z1, "air");
  }
  for (let k = 1; k < L.terraces.length; k++) {   // single-block steps (the aliens can jump one) down the middle
    const [, , high] = L.terraces[k - 1], [z0, , low] = L.terraces[k];
    for (let i = 0; i < high - low - 1; i++) box(-1, Y + low + 1, z0 + i, 1, Y + high - 1 - i, z0 + i, L.floor);
  }
  houses.length = 0;
  L.houses.forEach(([x, z, lv, side], n) => {
    const f = Y + lv, front = side > 0 ? z + 4 : z, back = side > 0 ? z + 1 : z + 3;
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
  return { boxes, houses };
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
export const housesIn = (cx, cz) => townsNear(cx * 16 + 8, cz * 16 + 8, 40).flatMap((t) => build(t).houses).filter((q) => Math.floor(q.spawn.x / 16) === cx && Math.floor(q.spawn.z / 16) === cz);
export const deepFor = (x0, z0) => { const t = townsNear(x0 + 8, z0 + 8, 30)[0]; return t ? t.bottom : undefined; };
