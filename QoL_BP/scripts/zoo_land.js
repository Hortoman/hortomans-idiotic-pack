// What the zoo looks like, as a plain list of block fills [x0, y0, z0, x1, y1, z1, block] in the order they are placed. Pure: no game, so the test can read it.
// A flat floating island like a superflat world: the museum under a glass dome, forests and cliffs to the north, a large pond and a race track to the south,
// platforms to the east, and waterfalls running off the edges into the void.
export const FLOOR = 64;
const F = FLOOR;
export const DOME = { half: 20, high: 18, cap: 18 };       // half width, height, length of the rounded ends
export const Z0 = -96;
export const Z1 = 95;
export const X0 = -32;
export const POND = { x0: 40, x1: 110, z0: 32, z1: 84, depth: 10 };
export const TRACK = { x0: 130, x1: 230, z0: 30, z1: 86, wide: 6 };

const noise = (a, b) => (Math.imul(a, 73856093) ^ Math.imul(b, 19349663) ^ Math.imul(a + b, 83492791)) >>> 7;

/** Where every exhibit goes. A box: walls at x0 and x1 (shared with the neighbour), interior between them; side -1 is north of the hall, 1 south. */
export function plan(data) {
  const order = [...data.mobs].sort((a, b) => (a.water - b.water) || (a.large - b.large) || a.name.localeCompare(b.name));
  const ends = { [-1]: 8, [1]: 8 };
  const boxes = order.map((m) => {
    const side = ends[-1] <= ends[1] ? -1 : 1, inner = m.large ? 9 : 5, high = m.large ? 8 : 4;
    const x0 = ends[side], x1 = x0 + inner + 1;
    ends[side] = x1;
    const z0 = side < 0 ? -3 - inner - 1 : 3, z1 = z0 + inner + 1;
    return { ...m, side, x0, x1, z0, z1, high };
  });
  const hallEnd = Math.max(ends[-1], ends[1]);
  const maxX = Math.max(hallEnd + 100, 240);               // the island grows with the museum
  return { boxes, hallEnd, maxX, yard: { x: hallEnd + DOME.cap + 6, z: 0 } };
}

export function design(p) {
  const ops = [], end = p.hallEnd, X1 = p.maxX;
  const box = (x0, y0, z0, x1, y1, z1, type) => ops.push([x0, y0, z0, x1, y1, z1, type]);
  const at = (x, y, z, type) => box(x, y, z, x, y, z, type);
  const walls = (x0, y0, z0, x1, y1, z1, type) => {
    box(x0, y0, z0, x1, y1, z0, type); box(x0, y0, z1, x1, y1, z1, type);
    box(x0, y0, z0, x0, y1, z1, type); box(x1, y0, z0, x1, y1, z1, type);
  };

  // ---- the ground: superflat layers, with a low glass rim so nothing walks off
  box(X0, F - 4, Z0, X1, F - 4, Z1, "stone");
  box(X0, F - 3, Z0, X1, F - 1, Z1, "dirt");
  box(X0, F, Z0, X1, F, Z1, "grass_block");
  walls(X0, F + 1, Z0, X1, F + 2, Z1, "glass");

  museum(p, box, walls);
  dome(end, box);

  // ---- paths out of the dome, lit at night
  for (const s of [-1, 1]) box(3, F, Math.min(s * 10, s * 30), 5, F, Math.max(s * 10, s * 30), "grass_path");
  box(end + 1, F, -2, p.yard.x + 8, F, 2, "grass_path");
  for (let x = end + 6; x <= p.yard.x + 8; x += 8) at(x, F, 0, "sea_lantern");
  // a trail through the north-west forest
  const trail = [[4, -30], [-18, -30], [-18, -48], [18, -48], [18, -70], [-14, -70], [-14, -86], [44, -86], [44, -30], [4, -30]];
  for (let i = 1; i < trail.length; i++) {
    const [ax, az] = trail[i - 1], [bx, bz] = trail[i];
    box(Math.min(ax, bx), F, Math.min(az, bz), Math.max(ax, bx) + 1, F, Math.max(az, bz) + 1, "grass_path");
  }

  // ---- cliffs: three sheer tiers, a stair only up to the first
  const tiers = [[60, 170, -92, -56, 8], [75, 150, -90, -66, 16], [95, 132, -88, -74, 24]];
  let base = 1;
  for (const [x0, x1, z0, z1, top] of tiers) {
    for (let x = x0; x <= x1; x++) {                          // a ragged south face, straight where the water comes over
      const edge = z1 + (x >= 105 && x <= 119 ? 0 : noise(x >> 2, top) % 4);
      box(x, F + base, z0, x, F + top - 1, edge, "stone");
      box(x, F + top, z0, x, F + top, edge, "grass_block");
    }
    base = top + 1;
  }
  for (const [x, z, h] of [[68, -52, 5], [90, -52, 7], [128, -52, 4], [156, -52, 6]]) box(x, F + 1, z, x + 4, F + h, z + 1, "cobblestone");   // ledges to climb
  for (let i = 1; i <= 8; i++) box(51 + i, F + 1, -72, 51 + i, F + i, -68, "stone");

  for (const [cx, cz, r] of [[68, -34, 9], [132, -32, 11], [160, -38, 7]])                 // hills, one block a step
    for (let i = 0; i < r - 2; i += 2) box(cx - r + i, F + 1 + i / 2, cz - r + i + 2, cx + r - i, F + 1 + i / 2, cz + r - i - 2, "grass_block");

  // ---- forests
  const kinds = ["oak", "birch", "spruce"];
  const forest = (x0, x1, z0, z1) => {
    for (let gx = x0; gx <= x1; gx += 9) for (let gz = z0; gz <= z1; gz += 9) {
      const n = noise(gx, gz);
      if (n % 7 === 0) continue;                             // a clearing
      const x = gx + (n % 5) - 2, z = gz + ((n >>> 3) % 5) - 2, h = 4 + ((n >>> 6) % 3), k = kinds[(n >>> 9) % 3];
      if (trail.some((q, i) => i && x >= Math.min(q[0], trail[i - 1][0]) - 2 && x <= Math.max(q[0], trail[i - 1][0]) + 3 && z >= Math.min(q[1], trail[i - 1][1]) - 2 && z <= Math.max(q[1], trail[i - 1][1]) + 3)) continue;
      if (x >= 27 && x <= 35 && z < -56) continue;           // the north stream
      if (z >= 37 && z <= 45 && x < -14) continue;           // the west stream
      const leaves = `${k}_leaves ["persistent_bit"=true]`;
      box(x - 2, F + h - 2, z - 2, x + 2, F + h - 1, z + 2, leaves);
      box(x - 1, F + h, z - 1, x + 1, F + h + 1, z + 1, leaves);
      box(x, F + 1, z, x, F + h, z, `${k}_log`);
    }
  };
  forest(-27, 45, -90, -28);
  forest(178, X1 - 6, -90, -54);
  forest(-27, 28, 28, 88);

  // ---- the large pond: deep enough for the swimmers and the leaping mounts
  const q = POND, bed = F - q.depth, cx = (q.x0 + q.x1) / 2, cz = (q.z0 + q.z1) / 2, rx = (q.x1 - q.x0) / 2, rz = (q.z1 - q.z0) / 2;
  const rows = [];
  for (let z = q.z0; z <= q.z1; z++) {
    const half = Math.max(8, Math.round(rx * Math.sqrt(1 - ((z - cz) / (rz + 1)) ** 2)));
    rows.push([z, Math.round(cx - half), Math.round(cx + half)]);
  }
  for (const [z, a, b] of rows) box(a - 1, bed, z - 1, b + 1, F - 1, z + 1, "stone");       // the whole shell first, then the water
  for (const [z, a, b] of rows) { box(a, bed, z, b, bed, z, "sand"); box(a, bed + 1, z, b, F, z, "water"); }

  // ---- the race track: a loop, hay hurdles on the far straight, a chequered start
  const t = TRACK, w = t.wide;
  box(t.x0, F, t.z0, t.x1, F, t.z1, "brown_terracotta");
  box(t.x0 + w, F, t.z0 + w, t.x1 - w, F, t.z1 - w, "grass_block");
  for (const [cx, sx] of [[t.x0, 1], [t.x1, -1]]) for (const [cz, sz] of [[t.z0, 1], [t.z1, -1]])       // rounded corners
    for (let i = 0; i < 3; i++) box(Math.min(cx, cx + sx * (2 - i)), F, cz + sz * i, Math.max(cx, cx + sx * (2 - i)), F, cz + sz * i, "grass_block");
  for (let x = t.x0 + 20; x <= t.x1 - 16; x += 14) box(x, F + 1, t.z1 - w + 1, x, F + 1, t.z1 - 1, "hay_block");
  for (let z = t.z0; z < t.z0 + w; z++) for (let x = t.x0 + 16; x <= t.x0 + 17; x++) at(x, F, z, (x + z) % 2 ? "black_concrete" : "white_concrete");

  // ---- platforms: widening gaps, rising steps, high pads to glide from, and a tower with a ladder
  const e = p.yard.x + 14;
  let x = e;
  for (let gap = 1; gap <= 6; gap++) { box(x, F + 3, -30, x + 3, F + 3, -26, "smooth_stone"); x += 4 + gap; }
  box(e - 3, F + 1, -30, e - 3, F + 1, -26, "smooth_stone"); box(e - 2, F + 1, -30, e - 1, F + 2, -26, "smooth_stone");   // the way up
  for (let i = 0; i < 6; i++) box(e + i * 8, F + 1 + i * 2, -18, e + i * 8 + 4, F + 1 + i * 2, -14, "smooth_quartz");
  box(e + 6, F + 14, 8, e + 12, F + 14, 14, "quartz_block");
  box(e + 30, F + 20, 10, e + 36, F + 20, 16, "quartz_block");
  box(e + 22, F + 1, -2 + 8, e + 22, F + 24, -2 + 8, "stone_bricks");
  box(e + 20, F + 25, 6, e + 24, F + 25, 10, "stone_bricks");
  box(e + 21, F + 1, 6, e + 21, F + 25, 6, 'ladder ["facing_direction"=4]');

  // ---- water: springs and streams that run off the island into the void
  for (const [cx0, cx1, y] of [[111, 113, F + 24]]) box(cx0, y, -86, cx1, y, -74, "water");                 // off the top cliff,
  box(110, F + 16, -73, 114, F + 16, -66, "water");                                                        // into the next tier,
  box(110, F + 8, -65, 114, F + 8, -56, "water");                                                          // and the next,
  box(108, F, -55, 116, F, -44, "water");                                                                  // to a pool at the foot
  box(117, F, -46, X1, F, -44, "water");                                                                   // and off the east edge
  box(27, F, -62, 35, F, -56, "water"); box(30, F, Z0, 32, F, -63, "water");                               // north
  box(74, F, q.z1 + 1, 76, F, Z1, "water");                                                                // the pond overflows south
  box(-22, F, 37, -15, F, 45, "water"); box(X0, F, 40, -23, F, 42, "water");                               // west
  return ops;
}

function museum(p, box, walls) {
  box(0, F, -9, 8, F, 9, "quartz_block");
  box(8, F, -2, p.hallEnd, F, 2, "smooth_stone");
  walls(0, F + 1, -9, 8, F + 4, 9, "glass");
  box(8, F + 1, -2, 8, F + 4, 2, "air");                                   // into the hall
  for (const z of [-9, 9]) box(4, F + 1, z, 4, F + 3, z, "air");           // side doors to the grounds
  for (let x = 4; x <= p.hallEnd; x += 6) box(x, F, 0, x, F, 0, "sea_lantern");
  for (const e of p.boxes) {
    box(e.x0, F, e.z0, e.x1, F, e.z1, e.water ? "sand" : "grass_block");
    walls(e.x0, F + 1, e.z0, e.x1, F + e.high, e.z1, "glass");
    box(e.x0, F + e.high + 1, e.z0, e.x1, F + e.high + 1, e.z1, "glass");
    if (e.water) box(e.x0 + 1, F + 1, e.z0 + 1, e.x1 - 1, F + e.high, e.z1 - 1, "water");
    for (const x of [e.x0 + 1, e.x1 - 1]) for (const z of [e.z0 + 1, e.z1 - 1]) box(x, F, z, x, F, z, "sea_lantern");
  }
  for (const side of [-1, 1]) {                                            // gaps where one side is shorter
    const end = Math.max(8, ...p.boxes.filter((e) => e.side === side).map((e) => e.x1));
    if (end < p.hallEnd) box(end, F + 1, 3 * side, p.hallEnd, F + 2, 3 * side, "glass");
  }
}

// A long glass vault with rounded ends and quartz ribs, open at both sides of the lobby and at the far end.
function dome(end, box) {
  const { half, high, cap } = DOME;
  const h = (x, z) => {
    const dx = Math.max(0, -x, x - end) / cap, v = 1 - (z / half) ** 2 - dx * dx;
    return v < 0 ? 0 : Math.max(1, Math.round(high * Math.sqrt(v)));
  };
  // each column reaches down to just above its lowest neighbour, so the shell has no holes
  const low = (x, z) => Math.max(1, Math.min(h(x, z), Math.min(h(x - 1, z), h(x + 1, z), h(x, z - 1), h(x, z + 1)) + 1));
  for (let z = -half; z <= half; z++) {
    if (!h(0, z)) continue;
    box(0, F + low(0, z), z, end, F + h(0, z), z, "glass");
    for (let x = 0; x <= end; x += 12) box(x, F + low(x, z), z, x, F + h(x, z), z, "quartz_block");
  }
  for (const [a, b] of [[-cap, -1], [end + 1, end + cap]]) for (let x = a; x <= b; x++) for (let z = -half; z <= half; z++)
    if (h(x, z)) box(x, F + low(x, z), z, x, F + h(x, z), z, "glass");
  for (const [z0, z1] of [[-half, -half + 6], [half - 6, half]]) box(2, F + 1, z0, 6, F + 4, z1, "air");
  box(end + cap - 5, F + 1, -2, end + cap, F + 4, 2, "air");
}
