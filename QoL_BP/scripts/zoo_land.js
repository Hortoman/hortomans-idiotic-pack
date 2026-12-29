// What the zoo looks like, as plain lists of block fills [x0, y0, z0, x1, y1, z1, block] in the order they are placed. Pure: no game, so the test can read it.
// THE PLAN THAT LETS IT GROW FOR EVER (his order, 2026-12-28):
//   - The hub (spawn, supply chests, utilities) is the exact centre, 0 0.
//   - Museum wings leave the hub along the four axes. A wing only ever gets longer, inside a corridor CORRIDOR blocks to each side of its axis.
//   - Everything else is in the four corners between the corridors, inside a central square of HALF blocks, so no wing can ever reach it.
//   - Paths leave the hub diagonally, so they never cross a wing.
// All four wings are open (2026-12-29). Which wing an animal goes to, and its place in it: tools/roster.json. No upper limit in this file.
export const FLOOR = 64;
const F = FLOOR;
export const WINGS = ["east", "west", "north", "south"];
export const TRACK = { x0: 34, x1: 122, z0: 34, z1: 80, wide: 6, line: 50, hurdles: [54, 68, 82, 96, 110] };   // the race track (zoo_race.js)
export const COURT = { x0: 64, x1: 92, z0: 49, z1: 63 };   // the fighting court inside the race track (zoo_arena.js)
export const HALF = 128;                         // the central square is -HALF .. HALF - 1 both ways
export const CORRIDOR = 28;                      // half width reserved for a wing
export const DOME = { half: 20, high: 18, cap: 18 };
const HUB = 22, HALL0 = 14, BOX0 = 24;           // hub dome radius; where a wing's vault starts; where its first box starts
/** A wing is built in its own terms (u = out from the centre, v = across) and turned into the world here. */
const TURN = { east: (u, v) => [u, v], west: (u, v) => [-u, -v], south: (u, v) => [-v, u], north: (u, v) => [v, -u] };

const noise = (a, b) => (Math.imul(a, 73856093) ^ Math.imul(b, 19349663) ^ Math.imul(a + b, 83492791)) >>> 7;
const rect = (wing, u0, u1, v0, v1) => {
  const [ax, az] = TURN[wing](u0, v0), [bx, bz] = TURN[wing](u1, v1);
  return { x0: Math.min(ax, bx), x1: Math.max(ax, bx), z0: Math.min(az, bz), z1: Math.max(az, bz) };
};
const list = () => {
  const ops = [];
  const box = (x0, y0, z0, x1, y1, z1, type) => ops.push([x0, y0, z0, x1, y1, z1, type]);
  const walls = (x0, y0, z0, x1, y1, z1, type) => {
    box(x0, y0, z0, x1, y1, z0, type); box(x0, y0, z1, x1, y1, z1, type);
    box(x0, y0, z0, x0, y1, z1, type); box(x1, y0, z0, x1, y1, z1, type);
  };
  return { ops, box, walls };
};

// One wing for the large, two for the medium, one for the small (his order). The ones waiting for a basement go last, wherever there is room.
const HALLS = { large: ["east"], medium: ["north", "south"], small: ["west"] };
/** Where every exhibit goes, in the order of tools/roster.json: a family is never split between wings, and the ages of an animal stand together. */
export function plan(data, wings = WINGS) {
  const turn = (m) => { const n = Object.keys(HALLS).indexOf(m.hall); return n < 0 ? 9 : n; };
  const order = [...data.mobs].sort((a, b) => turn(a) - turn(b) || a.place - b.place);
  const sides = wings.flatMap((wing) => [-1, 1].map((side) => ({ wing, side, end: BOX0 })));
  const shortest = (list) => list.reduce((a, b) => (b.end < a.end ? b : a));
  const wingEnd = (wing) => ({ wing, end: Math.max(...sides.filter((s) => s.wing === wing).map((s) => s.end)) });
  let kin, wing;
  const boxes = order.map((m) => {
    if (kin !== m.hall + m.family) {
      const open = wings.filter((w) => HALLS[m.hall]?.includes(w));
      wing = shortest((open.length ? open : wings).map(wingEnd)).wing; kin = m.hall + m.family;
    }
    const s = shortest(sides.filter((q) => q.wing === wing));
    const inner = m.large ? 9 : 5, high = m.large ? 8 : 4, u0 = s.end, u1 = u0 + inner + 1;
    s.end = u1;
    const v0 = s.side < 0 ? -3 - inner - 1 : 3, v1 = v0 + inner + 1;
    return { ...m, wing: s.wing, side: s.side, u0, u1, v0, v1, high, ...rect(s.wing, u0, u1, v0, v1) };
  });
  const ends = Object.fromEntries(wings.map((w) => [w, Math.max(...sides.filter((s) => s.wing === w).map((s) => s.end))]));
  return { boxes, wings, ends };
}

/** The island: the central square, plus a strip under any wing that has grown out of it. */
export function land(p) {
  const out = [{ x0: -HALF, x1: HALF - 1, z0: -HALF, z1: HALF - 1 }];
  for (const wing of p.wings) {
    const far = p.ends[wing] + DOME.cap + 8;
    if (far < HALF) continue;
    const E = Math.ceil((far + 1) / 16) * 16;             // whole chunks, whichever way the arm points
    out.push({ wing, far, ...{ east: { x0: HALF, x1: E - 1, z0: -32, z1: 31 }, west: { x0: -E, x1: -HALF - 1, z0: -32, z1: 31 },
      south: { x0: -32, x1: 31, z0: HALF, z1: E - 1 }, north: { x0: -32, x1: 31, z0: -E, z1: -HALF - 1 } }[wing] });
  }
  return out;
}

function ground(p, box) {
  const parts = land(p);
  for (const r of parts) {
    box(r.x0, F - 4, r.z0, r.x1, F - 4, r.z1, "stone");
    box(r.x0, F - 3, r.z0, r.x1, F - 1, r.z1, "dirt");
    box(r.x0, F, r.z0, r.x1, F, r.z1, "grass_block");
  }
}

const vault = (v, du = 0) => {
  const s = 1 - (v / DOME.half) ** 2 - (du / DOME.cap) ** 2;
  return s < 0 ? 0 : Math.max(1, Math.round(DOME.high * Math.sqrt(s)));
};
// a column of shell reaches down to just above its lowest neighbour, so a dome has no holes
const low = (h, a, b) => Math.max(1, Math.min(h(a, b), Math.min(h(a - 1, b), h(a + 1, b), h(a, b - 1), h(a, b + 1)) + 1));

function domes(p, box) {
  const hub = (x, z) => { const s = 1 - (x * x + z * z) / (HUB * HUB); return s < 0 ? 0 : Math.max(1, Math.round(HUB * Math.sqrt(s))); };
  for (let x = -HUB; x <= HUB; x++) for (let z = -HUB; z <= HUB; z++)
    if (hub(x, z)) box(x, F + low(hub, x, z), z, x, F + hub(x, z), z, x === 0 || z === 0 ? "quartz_block" : "glass");
  for (const wing of p.wings) {
    const end = p.ends[wing], part = (u0, u1, v0, v1, y0, y1, type) => { const r = rect(wing, u0, u1, v0, v1); box(r.x0, y0, r.z0, r.x1, y1, r.z1, type); };
    const h = (u, v) => (u < HALL0 ? vault(v) : vault(v, Math.max(0, u - end)));
    for (let v = -DOME.half; v <= DOME.half; v++) {
      part(HALL0, end, v, v, F + low(h, HALL0, v), F + h(HALL0, v), "glass");
      for (let u = BOX0; u <= end; u += 12) part(u, u, v, v, F + low(h, u, v), F + h(u, v), "quartz_block");
      for (let u = end + 1; u <= end + DOME.cap; u++) if (h(u, v)) part(u, u, v, v, F + low(h, u, v), F + h(u, v), "glass");
    }
  }
  for (const wing of p.wings) {                                             // open afterwards, so no wing's wall is left inside another
    const end = p.ends[wing], part = (u0, u1, v0, v1, y0, y1, type) => { const r = rect(wing, u0, u1, v0, v1); box(r.x0, y0, r.z0, r.x1, y1, r.z1, type); };
    for (let v = -DOME.half + 1; v < DOME.half; v++)                        // the hub into the vault
      if (vault(v) > 1) part(HALL0, BOX0 - 1, v, v, F + 1, F + low(vault, v, 0) - 1, "air");
    part(end + DOME.cap - 5, end + DOME.cap, -2, 2, F + 1, F + 4, "air");   // the far door
  }
}

function museum(p, box, walls) {
  for (const wing of p.wings) {
    const end = p.ends[wing], part = (u0, u1, v0, v1, y0, y1, type) => { const r = rect(wing, u0, u1, v0, v1); box(r.x0, y0, r.z0, r.x1, y1, r.z1, type); };
    part(HALL0, end, -2, 2, F, F, "smooth_stone");
    for (let u = BOX0; u <= end; u += 6) part(u, u, 0, 0, F, F, "sea_lantern");
    for (const side of [-1, 1]) {                                            // glass where one side is shorter
      const stop = Math.max(BOX0, ...p.boxes.filter((e) => e.wing === wing && e.side === side).map((e) => e.u1));
      if (stop < end) part(stop, end, 3 * side, 3 * side, F + 1, F + 2, "glass");
    }
  }
  for (const e of p.boxes) {
    box(e.x0, F, e.z0, e.x1, F, e.z1, e.water ? "sand" : "grass_block");
    walls(e.x0, F + 1, e.z0, e.x1, F + e.high, e.z1, "glass");
    box(e.x0, F + e.high + 1, e.z0, e.x1, F + e.high + 1, e.z1, "glass");
    if (e.water) box(e.x0 + 1, F + 1, e.z0 + 1, e.x1 - 1, F + e.high, e.z1 - 1, "water");
    for (const x of [e.x0 + 1, e.x1 - 1]) for (const z of [e.z0 + 1, e.z1 - 1]) box(x, F, z, x, F, z, "sea_lantern");
  }
}

// ---- the hub: spawn at 0 0, utilities round it, ways out
const UTILITIES = ["crafting_table", "furnace", "blast_furnace", "smoker", "anvil", "grindstone", "smithing_table", "enchanting_table", "brewing_stand", "cartography_table", "loom", "ender_chest"];
/** Where the supply chests stand: two floors, the lower ones open under the upper. */
export const CHESTS = [F + 1, F + 3].flatMap((y) => [-11, 11].flatMap((x) => [-9, -7, -5, -3, 3, 5, 7, 9].map((z) => ({ x, y, z }))));
function hubFittings(p, box) {
  box(-16, F, -16, 16, F, 16, "quartz_block");
  box(-2, F, -2, 2, F, 2, "smooth_stone"); box(0, F, 0, 0, F, 0, "sea_lantern");
  const spots = [-11, 11].flatMap((z) => [-7, -5, -3, 3, 5, 7].map((x) => [x, z]));
  UTILITIES.forEach((type, i) => { const [x, z] = spots[i]; box(x, F + 1, z, x, F + 1, z, type); });
  for (const [x, z] of [[-14, -6], [-14, 6], [14, -6], [14, 6], [-6, -14], [6, -14], [-6, 14], [6, 14]]) box(x, F, z, x, F, z, "sea_lantern");
  // diagonal ways out to the four corners: they never cross a wing
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) for (let i = 12; i <= 34; i++) {
    const x = [sx * i, sx * (i + 2)].sort((a, b) => a - b), z = [sz * i, sz * (i + 2)].sort((a, b) => a - b);
    if (i <= 24) box(x[0], F + 1, z[0], x[1], F + 4, z[1], "air");
    box(x[0], F, z[0], x[1], F, z[1], "grass_path");
  }
  // a side whose wing is not open yet keeps a door and a path
  for (const wing of Object.keys(TURN).filter((w) => !p.wings.includes(w))) {
    const door = rect(wing, 17, HUB + 1, -2, 2), path = rect(wing, 17, 60, -1, 1);
    box(door.x0, F + 1, door.z0, door.x1, F + 4, door.z1, "air");
    box(path.x0, F, path.z0, path.x1, F, path.z1, "grass_path");
  }
}

// The residence, north-east: a terrace, the main house with a porch, two guest cottages, a pool and a garden shelter. My own design.
function villas(box) {
  const house = (x0, x1, z0, z1, high, roof) => {
    box(x0, F + 1, z0, x1, F + high, z1, "white_concrete");
    box(x0 + 1, F + 1, z0 + 1, x1 - 1, F + high, z1 - 1, "air");
    box(x0, F, z0, x1, F, z1, "oak_planks");
    for (let y = F + 2; y < F + high; y += 5) {             // a band of windows on each floor
      for (const z of [z0, z1]) box(x0 + 2, y, z, x1 - 2, y + 1, z, "glass");
      for (const x of [x0, x1]) box(x, y, z0 + 2, x, y + 1, z1 - 2, "glass");
    }
    const door = Math.floor((x0 + x1) / 2);
    box(door - 1, F + 1, z1, door + 1, F + 3, z1, "air");
    for (let i = 0; i < 3; i++) box(x0 - 1 + i * 2, F + high + 1 + i, z0 - 1 + i * 2, x1 + 1 - i * 2, F + high + 1 + i, z1 + 1 - i * 2, roof);
    box(x0 + 2, F, z0 + 2, x0 + 2, F, z0 + 2, "sea_lantern"); box(x1 - 2, F, z0 + 2, x1 - 2, F, z0 + 2, "sea_lantern");
  };
  box(42, F, -66, 120, F, -32, "smooth_sandstone");
  box(34, F, -36, 42, F, -34, "grass_path");
  house(66, 92, -64, -50, 9, "red_terracotta");
  box(67, F + 5, -63, 91, F + 5, -51, "oak_planks");       // the upper floor, with its ladder
  box(68, F + 1, -63, 68, F + 5, -63, 'ladder ["facing_direction"=3]');
  box(66, F + 5, -49, 92, F + 5, -45, "smooth_quartz");    // the porch roof, a balcony on top
  for (let x = 66; x <= 92; x += 13) box(x, F + 1, -45, x, F + 4, -45, "quartz_pillar");
  house(46, 56, -56, -46, 4, "orange_terracotta");
  house(104, 114, -56, -46, 4, "orange_terracotta");
  box(68, F, -42, 90, F, -34, "smooth_quartz");
  box(70, F - 1, -41, 88, F, -35, "water");
  for (const [x, z] of [[100, -40], [108, -40], [100, -34], [108, -34]]) box(x, F + 1, z, x, F + 3, z, "stripped_oak_log");
  box(99, F + 4, -41, 109, F + 4, -33, "dark_oak_planks");
  for (let x = 44; x <= 118; x += 12) box(x, F, -33, x, F, -33, "sea_lantern");
}

// ---- the four corners. Everything here keeps CORRIDOR blocks away from both axes, whatever the wings do.
export function grounds() {
  const { ops, box } = list();
  const water = (x0, x1, y, z0, z1) => box(x0, y, z0, x1, y, z1, "water");
  const hill = (cx, cz, r) => { for (let i = 0; i < r - 2; i += 2) box(cx - r + i, F + 1 + i / 2, cz - r + i + 2, cx + r - i, F + 1 + i / 2, cz + r - i - 2, "grass_block"); };

  // north-east: cliffs, three sheer tiers with a stair to the first, and a waterfall
  let base = 1;
  for (const [x0, x1, z0, z1, top] of [[44, 122, -118, -84, 8], [58, 106, -116, -94, 16], [74, 94, -114, -102, 24]]) {
    for (let x = x0; x <= x1; x++) {
      const edge = z1 + (x >= 80 && x <= 90 ? 0 : noise(x >> 2, top) % 4);
      box(x, F + base, z0, x, F + top - 1, edge, "stone");
      box(x, F + top, z0, x, F + top, edge, "grass_block");
    }
    base = top + 1;
  }
  for (const [x, h] of [[50, 5], [66, 7], [100, 4], [114, 6]]) box(x, F + 1, -80, x + 4, F + h, -79, "cobblestone");
  for (let i = 1; i <= 8; i++) box(35 + i, F + 1, -100, 35 + i, F + i, -96, "stone");
  water(83, 85, F + 24, -112, -102); water(82, 86, F + 16, -101, -94); water(82, 86, F + 8, -93, -84);
  water(80, 88, F, -83, -72);
  water(89, HALF - 1, F, -74, -72);                        // off the east edge
  water(34, 40, F, -112, -106); water(36, 38, F, -HALF, -113);   // off the north edge
  villas(box);

  // north-west: forest, hills and a trail
  const trail = [[-30, -30], [-60, -30], [-60, -54], [-36, -54], [-36, -82], [-74, -82], [-74, -112], [-110, -112], [-110, -34], [-60, -34]];
  const onTrail = (x, z) => trail.some((q, i) => i && x >= Math.min(q[0], trail[i - 1][0]) - 2 && x <= Math.max(q[0], trail[i - 1][0]) + 3 && z >= Math.min(q[1], trail[i - 1][1]) - 2 && z <= Math.max(q[1], trail[i - 1][1]) + 3);
  for (let i = 1; i < trail.length; i++) {
    const [ax, az] = trail[i - 1], [bx, bz] = trail[i];
    box(Math.min(ax, bx), F, Math.min(az, bz), Math.max(ax, bx) + 1, F, Math.max(az, bz) + 1, "grass_path");
  }
  water(-124, -117, F, -64, -56); water(-HALF, -125, F, -61, -59);   // off the west edge
  hill(-90, -60, 11); hill(-48, -104, 9);
  const forest = (x0, x1, z0, z1) => {
    for (let gx = x0; gx <= x1; gx += 9) for (let gz = z0; gz <= z1; gz += 9) {
      const n = noise(gx, gz);
      if (n % 7 === 0) continue;                             // a clearing
      const x = gx + (n % 5) - 2, z = gz + ((n >>> 3) % 5) - 2, h = 4 + ((n >>> 6) % 3), k = ["oak", "birch", "spruce"][(n >>> 9) % 3];
      if (onTrail(x, z) || (x <= -114 && z >= -68 && z <= -52) || (Math.hypot(x + 90, z + 60) < 13) || (Math.hypot(x + 48, z + 104) < 11)) continue;
      const leaves = `${k}_leaves ["persistent_bit"=true]`;
      box(x - 2, F + h - 2, z - 2, x + 2, F + h - 1, z + 2, leaves);
      box(x - 1, F + h, z - 1, x + 1, F + h + 1, z + 1, leaves);
      box(x, F + 1, z, x, F + h, z, `${k}_log`);
    }
  };
  forest(-123, -34, -123, -34);

  // south-west: a large deep pond, and woods behind it
  const q = { x0: -118, x1: -36, z0: 36, z1: 98 }, depth = 10, bed = F - depth;
  const cx = (q.x0 + q.x1) / 2, cz = (q.z0 + q.z1) / 2, rows = [];
  for (let z = q.z0; z <= q.z1; z++) {
    const half = Math.max(8, Math.round(((q.x1 - q.x0) / 2) * Math.sqrt(1 - ((z - cz) / ((q.z1 - q.z0) / 2 + 1)) ** 2)));
    rows.push([z, Math.round(cx - half), Math.round(cx + half)]);
  }
  for (const [z, a, b] of rows) box(a - 1, bed, z - 1, b + 1, F - 1, z + 1, "stone");       // the whole shell first, then the water
  for (const [z, a, b] of rows) { box(a, bed, z, b, bed, z, "sand"); box(a, bed + 1, z, b, F, z, "water"); }
  water(-78, -76, F, q.z1 + 1, HALF - 1);                  // the pond overflows off the south edge
  forest(-123, -90, 108, 123); forest(-62, -34, 108, 123);

  // south-east: the race track (hay hurdles, a chequered start) ...
  const t = TRACK, w = t.wide;
  box(t.x0, F, t.z0, t.x1, F, t.z1, "brown_terracotta");
  box(t.x0 + w, F, t.z0 + w, t.x1 - w, F, t.z1 - w, "grass_block");
  for (const [px, sx] of [[t.x0, 1], [t.x1, -1]]) for (const [pz, sz] of [[t.z0, 1], [t.z1, -1]])
    for (let i = 0; i < 3; i++) box(Math.min(px, px + sx * (2 - i)), F, pz + sz * i, Math.max(px, px + sx * (2 - i)), F, pz + sz * i, "grass_block");
  for (const x of t.hurdles) box(x, F + 1, t.z1 - w + 1, x, F + 1, t.z1 - 1, "hay_block");
  for (let z = t.z0; z < t.z0 + w; z++) for (let x = t.x0 + 16; x <= t.x0 + 17; x++) box(x, F, z, x, F, z, (x + z) % 2 ? "black_concrete" : "white_concrete");
  box(t.line, F + 1, t.z0 - 2, t.line, F + 1, t.z0 - 2, "qol:race_post");      // beside the start line

  // ... the fighting court in its infield: planks, white lines, a centre circle, a red and a blue end ...
  const c = COURT, mx = (c.x0 + c.x1) / 2, mz = (c.z0 + c.z1) / 2, line = (x0, z0, x1, z1, type = "white_concrete") => box(x0, F, z0, x1, F, z1, type);
  line(c.x0, c.z0, c.x1, c.z1, "oak_planks");
  line(c.x0 + 1, c.z0 + 1, c.x0 + 8, c.z1 - 1, "red_terracotta"); line(c.x1 - 8, c.z0 + 1, c.x1 - 1, c.z1 - 1, "blue_terracotta");
  line(c.x0, c.z0, c.x1, c.z0); line(c.x0, c.z1, c.x1, c.z1); line(c.x0, c.z0, c.x0, c.z1); line(c.x1, c.z0, c.x1, c.z1); line(mx, c.z0, mx, c.z1);
  for (let x = mx - 3; x <= mx + 3; x++) for (let z = mz - 3; z <= mz + 3; z++) if (Math.round(Math.hypot(x - mx, z - mz)) === 3) line(x, z, x, z);
  box(mx, F + 1, c.z0 - 2, mx, F + 1, c.z0 - 2, "qol:arena_post");

  // ... and platforms: widening gaps, rising steps, high pads to glide from, a tower with a ladder
  let x = 44;
  for (let gap = 1; gap <= 6; gap++) { box(x, F + 3, 90, x + 3, F + 3, 94, "smooth_stone"); x += 4 + gap; }
  box(41, F + 1, 90, 41, F + 1, 94, "smooth_stone"); box(42, F + 1, 90, 43, F + 2, 94, "smooth_stone");
  for (let i = 0; i < 6; i++) box(44 + i * 8, F + 1 + i * 2, 102, 48 + i * 8, F + 1 + i * 2, 106, "smooth_quartz");
  box(48, F + 14, 114, 54, F + 14, 120, "quartz_block");
  box(84, F + 20, 114, 90, F + 20, 120, "quartz_block");
  box(70, F + 1, 118, 70, F + 24, 118, "stone_bricks");
  box(68, F + 25, 116, 72, F + 25, 120, "stone_bricks");
  box(69, F + 1, 116, 69, F + 25, 116, 'ladder ["facing_direction"=4]');
  box(70, F + 1, 116, 70, F + 24, 116, "stone_bricks");    // what the ladder hangs on
  return ops;
}

export function design(p) {
  const { ops, box, walls } = list();
  ground(p, box);
  ops.push(...grounds());
  domes(p, box);
  hubFittings(p, box);
  museum(p, box, walls);
  return ops;
}
