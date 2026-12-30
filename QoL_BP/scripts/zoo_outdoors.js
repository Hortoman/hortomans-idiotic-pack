// THE AMENITIES, DRESSED (T44, greenlit 2026-12-30). Pure: no game. Called from grounds() in zoo_land.js, which hands in its tools { box, stair, slab, F }.
// Nothing here changes how a race, a fight or a jump works: lanes, court, posts, heights and gaps are where they always were. New is only what stands round, under and over them.
const hash = (a, b, s) => { let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const BUFF = "smooth_sandstone", BASE = "tuff_bricks", DARK = "deepslate_tiles", POST = "deepslate_tile_wall", LAMP = 'lantern ["hanging"=false]', leaf = (t) => `${t}_leaves ["persistent_bit"=true]`;
const RUIN = ["stone_bricks", "mossy_stone_bricks", "stone_bricks", "cracked_stone_bricks"], CRAG = ["stone", "andesite", "stone", "mossy_cobblestone", "tuff"];
const from = (list, x, y, z, s) => list[Math.floor(hash(x + y * 3, z - y * 5, s) * list.length)];
const lampPost = (box, F, x, z) => { box(x, F + 1, z, x, F + 3, z, POST); box(x, F + 4, z, x, F + 4, z, LAMP); };
const tree = (box, F, x, z, h, wood) => { box(x, F + 1, z, x, F + h, z, `${wood}_log`); for (const [r, a, b] of [[2, h - 1, h], [1, h + 1, h + 1]]) for (let y = a; y <= b; y++) for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) if ((i || j || y > h) && Math.abs(i) + Math.abs(j) < 2 * r) box(x + i, F + y, z + j, x + i, F + y, z + j, leaf(wood)); };

/** One ring of stands between the court and the track (his word: "you only need a single set of stands for the race track and arena as they are concentrical"): the inner rows look at the court, the outer ones at the track. Four ways in. */
export const STANDS = { near: 3, far: 8, gate: 2 };
const RISE = { 3: 1, 4: 1, 5: 2, 6: 3, 7: 2, 8: 1 };             // steps from the court -> how high; 3 is the rail
export function stands({ box, stair, F }, c, t) {
  const mx = (c.x0 + c.x1) / 2, mz = (c.z0 + c.z1) / 2;
  for (let x = c.x0 - 9; x <= c.x1 + 9; x++) for (let z = c.z0 - 9; z <= c.z1 + 9; z++) {
    const dx = x < c.x0 ? x - c.x0 : x > c.x1 ? x - c.x1 : 0, dz = z < c.z0 ? z - c.z0 : z > c.z1 ? z - c.z1 : 0, d = Math.round(Math.hypot(dx, dz)); if (!d || d > STANDS.far) continue;
    const gateX = Math.abs(x - mx) <= STANDS.gate && dz !== 0, gateZ = Math.abs(z - mz) <= STANDS.gate && dx !== 0;
    box(x, F, z, x, F, z, d < 3 ? "sandstone" : BUFF);
    if (gateX || gateZ) continue;
    const side = Math.abs(x - mx) === STANDS.gate + 1 && dz !== 0 || Math.abs(z - mz) === STANDS.gate + 1 && dx !== 0, h = RISE[d]; if (!h) continue;
    if (d === 3) { box(x, F + 1, z, x, F + 1, z, BASE); box(x, F + 2, z, x, F + 2, z, "iron_bars"); continue; }
    if (h > 1) box(x, F + 1, z, x, F + h - 1, z, d === 6 || side ? BASE : BUFF);
    if (d === 6) { box(x, F + h, z, x, F + h, z, "dark_oak_planks"); continue; }
    // a seat is a stair whose back is towards the middle row; on the corners a full plank
    const up = d < 6 ? 1 : -1, way = dx && dz ? undefined : dx ? (Math.sign(dx) * up > 0 ? "+x" : "-x") : Math.sign(dz) * up > 0 ? "+z" : "-z";
    box(x, F + h, z, x, F + h, z, way ? stair("dark_oak", way, false) : "dark_oak_planks");
  }
  // posts along the middle row and a striped awning over it, open at the four ways in; an arch over each
  const cloth = (i) => (((i % 6) + 6) % 6 < 3 ? "red_wool" : "white_wool");
  for (const s of [-1, 1]) {
    const z = s < 0 ? c.z0 - 6 : c.z1 + 6, x = s < 0 ? c.x0 - 6 : c.x1 + 6;
    for (let i = c.x0; i <= c.x1; i++) if (Math.abs(i - mx) > STANDS.gate) { box(i, F + 8, z - 1, i, F + 8, z + 1, cloth(i)); if ((i - c.x0) % 5 === 0 || i === c.x1) box(i, F + 4, z, i, F + 7, z, POST); }
    for (let i = c.z0; i <= c.z1; i++) if (Math.abs(i - mz) > STANDS.gate) { box(x - 1, F + 8, i, x + 1, F + 8, i, cloth(i)); if ((i - c.z0) % 4 === 0 || i === c.z1) box(x, F + 4, i, x, F + 7, i, POST); }
    for (const e of [-1, 1]) { box(mx + 3 * e, F + 1, z, mx + 3 * e, F + 7, z, BASE); box(x, F + 1, mz + 3 * e, x, F + 7, mz + 3 * e, BASE); box(mx + 2 * e, F + 7, z, mx + 2 * e, F + 7, z, stair(BUFF, e > 0 ? "+x" : "-x", true)); box(x, F + 7, mz + 2 * e, x, F + 7, mz + 2 * e, stair(BUFF, e > 0 ? "+z" : "-z", true)); }
    box(mx - 3, F + 8, z, mx + 3, F + 8, z, BUFF); box(x, F + 8, mz - 3, x, F + 8, mz + 3, BUFF);
    box(mx, F + 7, z, mx, F + 7, z, 'lantern ["hanging"=true]'); box(x, F + 7, mz, x, F + 7, mz, 'lantern ["hanging"=true]');
    // the ways out to the track
    box(mx - 2, F, Math.min(z, s < 0 ? t.z0 + t.wide : t.z1 - t.wide), mx + 2, F, Math.max(z, s < 0 ? t.z0 + t.wide : t.z1 - t.wide), BUFF);
    const far = s < 0 ? t.x0 + t.wide : t.x1 - t.wide; box(Math.min(x, far), F, mz - 2, Math.max(x, far), F, mz + 2, BUFF);
    // the two ends of the field: trees, flower beds, lamps
    const m = Math.round((x + far) / 2); for (const e of [-1, 1]) { tree(box, F, m, Math.round(mz + 11 * e), 5, "oak"); lampPost(box, F, m, Math.round(mz + 4 * e)); for (let i = -3; i <= 3; i++) for (let j = 6; j <= 7; j++) box(m + i, F + 1, Math.round(mz + j * e), m + i, F + 1, Math.round(mz + j * e), i === -3 || i === 3 ? leaf("azalea") : ["poppy", "dandelion", "oxeye_daisy", "cornflower"][(i + j + 9) % 4]); }
  }
}
/** The track: worn lanes, kerbs on the bends, an arch over the start, flags on the corners. The lanes stay level and clear. */
export function track({ box, F }, t) {
  for (let x = t.x0; x <= t.x1; x++) for (let z = t.z0; z <= t.z1; z++) {
    const d = Math.min(x - t.x0, t.x1 - x, z - t.z0, t.z1 - z); if (d >= t.wide || (x >= t.x0 + 16 && x <= t.x0 + 17 && z < t.z0 + t.wide)) continue;
    const bend = Math.min(x - t.x0, t.x1 - x) < 12 && Math.min(z - t.z0, t.z1 - z) < 12, cut = Math.min(x - t.x0, t.x1 - x) + Math.min(z - t.z0, t.z1 - z) < 3; if (cut) continue;
    if (d === 0 || d === t.wide - 1) { if (bend) box(x, F, z, x, F, z, (x + z) % 4 < 2 ? "red_concrete" : "white_concrete"); }
    else if (hash(x >> 1, z >> 1, 61) < 0.26) box(x, F, z, x, F, z, hash(x, z, 62) < 0.5 ? "packed_mud" : "coarse_dirt");
  }
  const a = t.x0 + 16; for (const z of [t.z0 - 1, t.z0 + t.wide]) { box(a, F + 1, z, a + 1, F + 10, z, DARK); box(a, F + 1, z, a + 1, F + 1, z, BUFF); }       // high enough for the tallest runner
  for (let z = t.z0 - 1; z <= t.z0 + t.wide; z++) for (let y = 11; y <= 12; y++) box(a, F + y, z, a + 1, F + y, z, (y + z) % 2 ? "black_concrete" : "white_concrete");
  for (const z of [t.z0 + 1, t.z0 + 4]) box(a, F + 10, z, a, F + 10, z, 'lantern ["hanging"=true]');
  [[t.x0 - 1, t.z0 - 1, "red"], [t.x1 + 1, t.z0 - 1, "yellow"], [t.x0 - 1, t.z1 + 1, "lime"], [t.x1 + 1, t.z1 + 1, "blue"]].forEach(([x, z, k]) => { box(x, F + 1, z, x, F + 8, z, POST); const e = x < t.x1 ? 1 : -1; box(Math.min(x + e, x + 3 * e), F + 7, z, Math.max(x + e, x + 3 * e), F + 8, z, `${k}_wool`); });
}
/** The jumps as the ruin of something larger: every top stands where the old slabs stood. */
export function ruins({ box, stair, F }) {
  const top = (x0, y, z0, x1, z1, s) => { for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) box(x, y, z, x, y, z, from(RUIN, x, y, z, s)); };
  const pier = (x0, y0, z0, x1, y1, z1, s) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) if (y < y1 - 1 || hash(x, z + y, s) < 0.9) box(x, y, z, x, y, z, from(RUIN, x, y, z, s)); };
  // widening gaps: what is left of a causeway
  let x = 44; for (let gap = 1; gap <= 6; gap++) { top(x, F + 3, 90, x + 3, 94, gap); pier(x + 1, F + 1, 91, x + 2, F + 2, 93, gap); for (const [z, w] of [[90, "+z"], [94, "-z"]]) box(x + 1, F + 2, z, x + 2, F + 2, z, stair("stone_brick", w, true)); if (gap % 2) box(x, F + 1, 95, x + 1, F + 1, 95, "mossy_cobblestone"); x += 4 + gap; }
  top(41, F + 1, 90, 41, 94, 9); for (let y = 1; y <= 2; y++) top(42, F + y, 90, 43, 94, 9 + y);
  // rising steps: the stumps of a colonnade
  for (let i = 0; i < 6; i++) { const X = 44 + i * 8, y = F + 1 + i * 2; top(X, y, 102, X + 4, 106, 20 + i); if (y > F + 1) { pier(X + 1, F + 1, 103, X + 3, y - 1, 105, 30 + i); for (const [a, b, w] of [[X + 2, 102, "+z"], [X + 2, 106, "-z"], [X, 104, "+x"], [X + 4, 104, "-x"]]) box(a, y - 1, b, a, y - 1, b, stair("stone_brick", w, true)); } }
  // the two high pads: crags, narrow in the middle
  for (const [X, h] of [[48, 14], [84, 20]]) for (let y = 1; y <= h; y++) { const k = y / h, r = k > 0.86 ? 3.6 : 1.7 + 1.5 * Math.abs(k * 2 - 0.9) ** 1.6; for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) if (y === h || Math.hypot(a, b) < r + (hash(a * 7 + y, b * 5 + X, 71) - 0.5) * 0.9) box(X + 3 + a, F + y, 117 + b, X + 3 + a, F + y, 117 + b, y === h ? (hash(a, b, 72) < 0.75 ? "grass_block" : "mossy_cobblestone") : from(CRAG, X + a, y, b, 73)); }
  // the tower: ladder and its wall as before (x 69 and 70, z 116), a ruined keep behind it
  for (let y = 1; y <= 24; y++) for (let a = 70; a <= 72; a++) for (let b = 116; b <= 120; b++) box(a, F + y, b, a, F + y, b, a === 71 && b === 118 && y % 6 === 4 ? "sea_lantern" : from(RUIN, a, y, b, 74));
  for (const y of [8, 16, 24]) for (let b = 116; b <= 120; b++) box(73, F + y, b, 73, F + y, b, stair("stone_brick", "-x", true));
  top(68, F + 25, 116, 72, 120, 75); box(69, F + 25, 116, 69, F + 25, 116, 'ladder ["facing_direction"=4]');
  for (const [a, b] of [[72, 116], [68, 120], [72, 120]]) { box(a, F + 26, b, a, F + 26, b, "stone_brick_wall"); box(a, F + 27, b, a, F + 27, b, LAMP); }
  for (const [a, b, w, h] of [[58, 98, 3, 1], [80, 98, 2, 2], [62, 112, 2, 1], [78, 112, 3, 1]]) for (let y = 1; y <= h; y++) top(a, F + y, b, a + w - y, b, 80 + y);        // fallen blocks
}
/** The walls to climb, as crags in front of the cliffs: the face at z -79 stays sheer and as high as before (h). */
export function crags({ box, F }) {
  for (const [x, h] of [[50, 5], [66, 7], [100, 4], [114, 6]]) for (let a = -2; a <= 6; a++) for (let b = 0; b <= 1; b++) {
    const side = a < 0 ? -a : a > 4 ? a - 4 : 0, y = b < 2 && !side ? h : Math.round(h * (1 - side * 0.38 - (b > 1 ? (b - 1) * 0.3 : 0)) + (hash(a + x, b, 81) - 0.5)); if (y > 0 && !(side && b === 0)) for (let k = 1; k <= y; k++) box(x + a, F + k, -79 - b, x + a, F + k, -79 - b, from(CRAG, x + a, k, b, 82));
  }
}
/** The residence, in the museum's stone: a big house with a slate roof and two pavilions. Same ground plan, same pool, same porch. */
export function residence({ box, stair, slab, F }) {
  const roof = (x0, x1, z0, z1, y) => { const n = Math.floor(Math.min(x1 - x0, z1 - z0) / 2); for (let i = 0; i <= n; i++, y++) { const a = x0 + i, b = x1 - i, c = z0 + i, e = z1 - i;
    if (i === n || i >= 7) { box(a, y, c, b, y, e, slab("deepslate_tile", false)); break; }
    box(a, y, c, b, y, c, stair("deepslate_tile", "+z", false)); box(a, y, e, b, y, e, stair("deepslate_tile", "-z", false)); box(a, y, c, a, y, e, stair("deepslate_tile", "+x", false)); box(b, y, c, b, y, e, stair("deepslate_tile", "-x", false)); for (const [p, q] of [[a, c], [b, c], [a, e], [b, e]]) box(p, y, q, p, y, q, slab("deepslate_tile", false)); } };
  const pane = (x, z, y0, y1, along) => { box(x, y0, z, x, y1, z, "glass"); box(x, y0 - 1, z, x, y0 - 1, z, slab("deepslate_tile", true)); box(x, y1 + 1, z, x, y1 + 1, z, DARK); };
  const house = (x0, x1, z0, z1, high) => {
    box(x0, F + 1, z0, x1, F + high, z1, BUFF); box(x0, F + 1, z0, x1, F + 1, z1, BASE); box(x0, F + high, z0, x1, F + high, z1, "polished_andesite");
    box(x0 + 1, F + 1, z0 + 1, x1 - 1, F + high, z1 - 1, "air"); box(x0, F, z0, x1, F, z1, "dark_oak_planks"); box(x0 + 1, F + high + 1, z0 + 1, x1 - 1, F + high + 1, z1 - 1, "spruce_planks");
    for (const x of [x0, x1]) for (const z of [z0, z1]) for (let y = 2; y < high; y++) box(x, F + y, z, x, F + y, z, y % 2 ? BASE : "polished_andesite");              // the corners in two stones
    for (let y = F + 3; y < F + high; y += 5) { for (let x = x0 + 3; x <= x1 - 3; x += 4) for (const z of [z0, z1]) pane(x, z, y, y + (high > 5 ? 0 : 0)); for (let z = z0 + 3; z <= z1 - 3; z += 4) for (const x of [x0, x1]) pane(x, z, y, y); }
    roof(x0 - 1, x1 + 1, z0 - 1, z1 + 1, F + high + 1);
    const door = Math.floor((x0 + x1) / 2); box(door - 2, F + 1, z1, door + 2, F + 4, z1, BASE); box(door - 1, F + 1, z1, door + 1, F + 3, z1, "air"); for (const e of [-1, 1]) box(door + e, F + 3, z1, door + e, F + 3, z1, stair(BUFF, e > 0 ? "+x" : "-x", true));
    box(door, F + high - 1, Math.round((z0 + z1) / 2), door, F + high, Math.round((z0 + z1) / 2), "iron_chain"); box(door, F + high - 2, Math.round((z0 + z1) / 2), door, F + high - 2, Math.round((z0 + z1) / 2), 'lantern ["hanging"=true]');
    for (const x of [x0 + 2, x1 - 2]) box(x, F, z0 + 2, x, F, z0 + 2, "sea_lantern");
    return door;
  };
  box(42, F, -66, 120, F, -32, "grass_block"); box(34, F, -36, 42, F, -34, "grass_path");
  // main house: hall below, rooms above, real stairs between them
  const door = house(66, 92, -64, -50, 9); box(67, F + 5, -63, 91, F + 5, -51, "dark_oak_planks"); for (const z of [-61, -53]) box(68, F + 5, z, 68, F + 5, z, "sea_lantern");
  box(71, F + 5, -63, 74, F + 5, -62, "air"); for (let i = 0; i < 5; i++) { if (i) box(70 + i, F + 1, -63, 70 + i, F + i, -62, "dark_oak_planks"); box(70 + i, F + 1 + i, -63, 70 + i, F + 1 + i, -62, stair("dark_oak", "+x", false)); }
  for (let x = 71; x <= 74; x++) box(x, F + 6, -61, x, F + 6, -61, "dark_oak_fence"); box(70, F + 6, -63, 70, F + 6, -62, "dark_oak_fence");
  box(door - 1, F + 1, -59, door + 1, F + 1, -51, "red_carpet"); box(84, F + 1, -63, 90, F + 3, -63, "bookshelf"); box(91, F + 1, -58, 91, F + 3, -54, "stone_bricks"); box(91, F + 1, -57, 91, F + 2, -55, "air"); box(92, F + 1, -57, 92, F + 2, -55, "stone_bricks"); box(91, F + 1, -56, 91, F + 1, -56, "magma");
  for (const z of [-58, -54]) box(88, F + 1, z, 88, F + 1, z, stair("spruce", "+x", false)); box(69, F + 1, -56, 73, F + 1, -54, slab("spruce", true)); for (const x of [69, 71, 73]) { box(x, F + 1, -57, x, F + 1, -57, stair("dark_oak", "-z", false)); box(x, F + 1, -53, x, F + 1, -53, stair("dark_oak", "+z", false)); }
  for (const x of [84, 88]) { box(x, F + 6, -62, x, F + 6, -62, 'bed ["direction"=2,"head_piece_bit"=true]'); box(x, F + 6, -61, x, F + 6, -61, 'bed ["direction"=2,"head_piece_bit"=false]'); }
  for (const x of [72, 86]) { box(x, F + 11, -56, x + 1, F + 19, -56, "stone_bricks"); box(x, F + 20, -56, x + 1, F + 20, -56, "stone_brick_wall"); }                         // chimneys
  // the porch: iron columns, a balcony on top with its own door
  box(66, F + 5, -49, 92, F + 5, -45, BUFF); box(66, F + 5, -45, 92, F + 5, -45, "polished_andesite"); box(66, F + 6, -45, 92, F + 6, -45, "iron_bars"); for (const x of [66, 92]) box(x, F + 6, -49, x, F + 6, -46, "iron_bars"); box(door, F + 6, -50, door, F + 7, -50, "air");
  for (let x = 66; x <= 92; x += 13) { box(x, F + 1, -45, x, F + 4, -45, POST); for (const e of [-1, 1]) if (x + e >= 66 && x + e <= 92) box(x + e, F + 4, -45, x + e, F + 4, -45, stair("deepslate_tile", e > 0 ? "-x" : "+x", true)); } box(66, F, -49, 92, F, -45, "polished_andesite");
  for (const [a, b] of [[46, 56], [104, 114]]) { const m = house(a, b, -56, -46, 4); box(m - 1, F, -45, m + 1, F, -34, BUFF); for (let z = -44; z <= -36; z += 4) for (const e of [-2, 2]) box(m + e, F + 1, z, m + e, F + 1, z, leaf("azalea")); }
  // pool, terrace, pergola with leaves, garden
  box(66, F, -44, 92, F, -34, BUFF); box(69, F, -42, 89, F, -34, "polished_andesite"); box(70, F - 1, -41, 88, F, -35, "water"); for (const x of [67, 91]) for (const z of [-43, -34]) lampPost(box, F, x, z);
  for (const [x, z] of [[99, -40], [103, -40], [99, -34], [103, -34]]) box(x, F + 1, z, x, F + 3, z, "stripped_dark_oak_log"); for (let x = 98; x <= 104; x += 2) box(x, F + 4, -41, x, F + 4, -33, 'stripped_dark_oak_log ["pillar_axis"="z"]'); for (const [x, z] of [[99, -40], [100, -37], [102, -35], [103, -39], [101, -40]]) box(x, F + 5, z, x + 1, F + 5, z + 1, leaf("azalea")); box(100, F + 1, -37, 102, F + 1, -37, slab("spruce", false));
  for (const x of [43, 119]) box(x, F + 1, -64, x, F + 1, -40, leaf("oak")); box(43, F + 1, -66, 119, F + 1, -66, leaf("oak"));
  for (let i = 0; i < 60; i++) { const x = 44 + Math.floor(hash(i, 1, 90) * 74), z = i % 2 ? -33 : -65; if (z === -33 && ((x >= 66 && x <= 92) || (x - 44) % 12 === 0)) continue; box(x, F + 1, z, x, F + 1, z, ["poppy", "dandelion", "oxeye_daisy", "cornflower"][i % 4]); }
  for (let x = 44; x <= 118; x += 12) if (x < 66 || x > 92) box(x, F, -33, x, F, -33, "sea_lantern");
}
