// The ruined town round Babel's pit (T40.5, his pick: "a ruined town that follows the land"). Pure: no game. babel.js asks for the plan, then for the commands of one element at a time.
// Like the old quarters of Ur: a processional way to the north gate, crooked lanes, mud-brick houses wall to wall along them, some round a court; a dry canal with bridges, dead fields
// on its banks, a shrine, kilns, wells, a broken town wall. Dense and half whole by the rim, foundations and rubble further out, then nothing.
import { graded, column, levelOf, REACH } from "./blend.js";
export const HALF = 224, TILE = 16, RIM_AT = 97;
const N = HALF * 2, at = (x, z) => (x + HALF) * N + z + HALF, inside = (x, z) => x >= -HALF && x < HALF && z >= -HALF && z < HALF;
const ring = (x, z) => Math.max(Math.abs(x + 0.5), Math.abs(z + 0.5));
export const LANE = 1, WAY = 2, BANK = 3, FURROW = 4, RIDGE = 5, YARD = 6, BED = 10, DECK = 20;      // what the ground wears: BED + depth is the canal, DECK + depth the same under a bridge

const hash = (a, b, c = 0) => { let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(c, 2147483647); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
/** Soft noise, 0 to 1, in blobs `cell` wide. */
export function noise(x, z, cell, seed = 0) {
  const fx = Math.floor(x / cell), fz = Math.floor(z / cell), s = (t) => t * t * (3 - 2 * t), u = s(x / cell - fx), v = s(z / cell - fz), h = (a, b) => hash(fx + a, fz + b, seed);
  return (h(0, 0) * (1 - u) + h(1, 0) * u) * (1 - v) + (h(0, 1) * (1 - u) + h(1, 1) * u) * v;
}
const dice = (seed) => { let s = (Math.abs(seed) % 2147483646) + 1; const next = () => (s = (s * 48271) % 2147483647) / 2147483647; next(); next(); return next; };

const cache = new Map();
/** The whole plan, relative to the tower's middle; the same site always gives the same town. { ground: codes per block, list: elements } */
export function townPlan(s) {
  const key = `${s.x},${s.z}`; if (cache.has(key)) return cache.get(key);
  const seed = Math.imul(s.x, 73856093) ^ Math.imul(s.z, 19349663), rnd = dice(seed), int = (a, b) => a + Math.floor(rnd() * (b - a + 1)), ground = new Uint8Array(N * N), used = new Uint8Array(N * N), list = [];
  const stamp = (x, z, r, code, test) => { for (let a = Math.floor(x - r); a <= x + r; a++) for (let b = Math.floor(z - r); b <= z + r; b++) if (inside(a, b) && ring(a, b) > RIM_AT && (a - x) ** 2 + (b - z) ** 2 <= (r + 0.3) ** 2 && (!test || test(a, b))) ground[at(a, b)] = typeof code === "function" ? code(a, b) : code; };
  const polar = (a, r) => { const c = Math.cos(a), d = Math.sin(a), m = Math.max(Math.abs(c), Math.abs(d)); return [(c / m) * r, (d / m) * r]; };      // on a square ring, as the pit is
  // the canal comes from far away, bends round part of the town and goes off again
  const bend = (a, r) => { const c = Math.cos(a), d = Math.sin(a), m = (c ** 4 + d ** 4) ** 0.25; return [(c / m) * r, (d / m) * r]; };      // rounder than the pit
  const from = rnd() * 6.28, long = 2.6 + rnd() * 1.2, way = rnd() < 0.5 ? 1 : -1, wave = rnd() * 6, canal = [];
  for (let t = 0; t <= 1; t += 0.0012) { const far = Math.max(0, Math.abs(t - 0.5) - 0.34) * 420, [x, z] = bend(from + way * t * long, 150 + 11 * Math.sin(t * 11 + wave) + 9 * Math.sin(t * 27 + wave * 2) + 5 * Math.sin(t * 61) + far); if (inside(Math.round(x), Math.round(z))) canal.push([x, z]); }
  const deep = new Float32Array(N * N).fill(9);
  for (const [x, z] of canal) for (let a = Math.floor(x - 5); a <= x + 5; a++) for (let b = Math.floor(z - 5); b <= z + 5; b++) if (inside(a, b)) deep[at(a, b)] = Math.min(deep[at(a, b)], Math.hypot(a - x, b - z));
  for (let i = 0; i < N * N; i++) if (deep[i] < 5) ground[i] = deep[i] < 1.3 ? BED + 3 : deep[i] < 2.4 ? BED + 2 : deep[i] < 3.3 ? BED + 1 : BANK;
  // lanes: over the canal they become bridges
  const paved = (code) => (a, b) => { const g = ground[at(a, b)]; return g >= DECK ? g : g >= BED ? g + DECK - BED : g === WAY ? WAY : code; };
  const walk = (x, z, dir, r1, r, code) => { let turn = 0; for (let n = 0; n < 260 && inside(Math.round(x), Math.round(z)) && ring(x, z) < r1; n++) { turn = turn * 0.94 + (rnd() - 0.5) * 0.09; const [ox, oz] = [x, z].map((v) => v / Math.hypot(x, z)); let dx = Math.cos(dir + turn * 4) * 0.8 + ox * 0.35, dz = Math.sin(dir + turn * 4) * 0.8 + oz * 0.35; const m = Math.hypot(dx, dz); x += dx / m; z += dz / m; stamp(x, z, r, paved(code)); } };
  for (let z = -98; z > -206; z--) stamp(3 * Math.sin((z + 98) / 31), z, 3, paved(WAY));
  for (let a = -101; a <= 101; a += 1) for (const [x, z] of [[a, -100], [a, 100], [-100, a], [100, a]]) stamp(x + noise(x, z, 9, seed) * 2 - 1, z, 1, paved(LANE));
  const spokes = []; for (let k = 0; k < 15; k++) { const a = -Math.PI / 2 + ((k + 1) / 16) * 6.283 + (rnd() - 0.5) * 0.22; spokes.push(a); const [x, z] = polar(a, 100); walk(x, z, Math.atan2(z, x), 150 + rnd() * 52, 1, LANE); }
  for (const r of [111, 122, 134, 147, 162]) for (let a = 0; a < 6.283; ) { const span = 0.35 + rnd() * 0.75; if (rnd() < (r < 125 ? 0.8 : r < 140 ? 0.62 : 0.34)) for (let t = a; t < a + span; t += 0.006) { const [x, z] = polar(t, r + 5 * noise(t * 40, r, 6, seed) + 3 * Math.sin(t * 7)); stamp(x, z, 1, paved(LANE)); } a += span; }
  const free = (x1, z1, x2, z2, gap = 0) => { for (let x = x1 - gap; x <= x2 + gap; x++) for (let z = z1 - gap; z <= z2 + gap; z++) if (!inside(x, z) || ring(x, z) < RIM_AT + 1.5 || used[at(x, z)] || (ground[at(x, z)] && ground[at(x, z)] !== YARD)) return false; return true; };
  const claim = (x1, z1, x2, z2) => { for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) used[at(x, z)] = 1; };
  const decay = (x, z) => Math.min(1, Math.max(0.05, 0.22 + (ring(x, z) - 98) / 105 + (rnd() - 0.5) * 0.5));
  // first what needs room: the shrine on the way to the gate, a market place, the fields by the water that is gone
  for (let n = 0; n < 60; n++) { const side = rnd() < 0.5 ? -1 : 1, x = side * int(13, 18), z = -int(116, 150); if (free(x - 7, z - 7, x + 7, z + 7, 1)) { claim(x - 8, z - 8, x + 8, z + 8); list.push({ t: "shrine", x1: x - 7, z1: z - 7, x2: x + 7, z2: z + 7, d: 0.4, door: side > 0 ? 1 : 0 }); break; } }
  for (let n = 0, made = 0; n < 900 && made < 16; n++) {
    const [cx, cz] = canal[Math.floor(rnd() * canal.length)], w = int(9, 19), l = int(8, 14), x = Math.round(cx) + int(-22, 22), z = Math.round(cz) + int(-22, 22);
    if (ring(x, z) < 132 || !free(x, z, x + w, z + l, 1)) continue; const turn = rnd() < 0.5; claim(x, z, x + w, z + l); made++;
    for (let a = x; a <= x + w; a++) for (let b = z; b <= z + l; b++) if (noise(a, b, 7, seed + 5) > 0.22) ground[at(a, b)] = a === x || a === x + w || b === z || b === z + l ? BANK : (turn ? a - x : b - z) % 3 === 0 ? RIDGE : FURROW;
  }
  // houses stand along the lanes, door to the lane, wall to wall with their neighbours
  const lanes = []; for (let x = -HALF; x < HALF; x++) for (let z = -HALF; z < HALF; z++) if ([LANE, WAY].includes(ground[at(x, z)])) lanes.push([x, z]);
  for (let n = 0, made = 0; n < 16000 && made < 250; n++) {
    let [x, z] = lanes[Math.floor(rnd() * lanes.length)]; const dir = int(0, 3), [dx, dz] = [[1, 0], [-1, 0], [0, 1], [0, -1]][dir]; if (rnd() > (182 - ring(x, z)) / 58) continue;
    let k = 0; while (k++ < 9 && inside(x, z) && ground[at(x, z)]) { x += dx; z += dz; }
    const big = rnd() < 0.3, wide = big ? int(11, 13) : int(6, 9), depth = big ? int(11, 13) : int(6, 9), off = int(0, wide - 1);
    const x1 = dx > 0 ? x : dx < 0 ? x - depth + 1 : x - off, z1 = dz > 0 ? z : dz < 0 ? z - depth + 1 : z - off, x2 = x1 + (dx ? depth : wide) - 1, z2 = z1 + (dz ? depth : wide) - 1;
    if (!free(x1, z1, x2, z2)) continue; claim(x1, z1, x2, z2); made++;
    list.push({ t: "house", x1, z1, x2, z2, door: dir ^ 1, court: big, d: decay(x, z), h: int(3, 4), plaster: rnd() < 0.68, roofway: rnd() < 0.3, seed: int(1, 1e6) });
  }
  for (const q of [...list]) if (q.t === "house") for (let x = q.x1 - 4; x <= q.x2 + 4; x++) for (let z = q.z1 - 4; z <= q.z2 + 4; z++) {      // trodden earth round the houses, less where they are long gone
    if (!inside(x, z) || used[at(x, z)] || ground[at(x, z)] || ring(x, z) < RIM_AT) continue; const far = Math.max(q.x1 - x, x - q.x2, q.z1 - z, z - q.z2); if (noise(x, z, 6, seed + 9) > 0.22 + far * 0.1 + q.d * 0.25) ground[at(x, z)] = YARD;
  }
  const spot = (kind, count, r, near, extra = {}) => { for (let n = 0, made = 0; n < 4000 && made < count; n++) { const [px, pz] = near[Math.floor(rnd() * near.length)], x = Math.round(px) + int(-7, 7), z = Math.round(pz) + int(-7, 7); if (!free(x - r, z - r, x + r, z + r)) continue; claim(x - r, z - r, x + r, z + r); made++; list.push({ t: kind, x1: x - r, z1: z - r, x2: x + r, z2: z + r, d: decay(x, z), seed: int(1, 1e6), ...extra }); } };
  spot("well", 5, 1, lanes); spot("kiln", 5, 2, lanes); spot("jars", 14, 1, lanes); spot("palm", 34, 1, canal); spot("palm", 16, 1, lanes); spot("dead", 26, 0, canal);
  // the town wall: long pieces with towers, many gaps
  for (let a = 0; a < 6.283; ) { const [x, z] = polar(a, 188 + 6 * Math.sin(a * 3 + wave)).map(Math.round), flat = Math.abs(x) > Math.abs(z), len = int(12, 24), w = flat ? [x - 1, z, x + 1, z + len] : [x, z - 1, x + len, z + 1]; if (rnd() < 0.72 && free(...w)) { claim(...w); list.push({ t: "wall", x1: w[0], z1: w[1], x2: w[2], z2: w[3], d: 0.35 + rnd() * 0.5, tower: rnd() < 0.4, seed: int(1, 1e6) }); } a += (len + int(0, 3)) / 188; }
  for (let k = 0, z = -106; z > -190; z -= 12, k++) for (const side of [-1, 1]) { const x = Math.round(3 * Math.sin((z + 98) / 31)) + side * 5; if (free(x, z, x, z)) { claim(x, z, x, z); list.push({ t: "pillar", x1: x, z1: z, x2: x, z2: z, d: decay(x, z), seed: k * 2 + side }); } }
  // and the ground itself, a tile at a time
  for (let tx = -HALF; tx < HALF; tx += TILE) for (let tz = -HALF; tz < HALF; tz += TILE) { let any = 0; for (let x = tx; x < tx + TILE && !any; x++) for (let z = tz; z < tz + TILE; z++) if (ground[at(x, z)]) { any = 1; break; } if (any) list.push({ t: "ground", x1: tx, z1: tz, x2: tx + TILE - 1, z2: tz + TILE - 1 }); }
  const plan = { ground, used, list }; cache.set(key, plan); if (cache.size > 3) cache.delete(cache.keys().next().value);
  return plan;
}

// ---- building one element. `look(x, z)`: { y, id, roof } the natural surface in the world, or undefined where it is not loaded
const EARTH = /grass|dirt|sand|gravel|stone|clay|podzol|mud$|terracotta|snow|moss_block|mycelium|andesite|diorite|granite|calcite|tuff|ore$/, MADE = /brick|cobble|smooth|polished|cut_|chiseled|slab|stairs|wall|planks|glazed|redstone/, NATURAL = { test: (id) => EARTH.test(id) && !MADE.test(id) }, WET = /water|ice$/;
export const UNDER = { grass_block: "dirt", podzol: "dirt", mycelium: "dirt", sand: "sandstone", red_sand: "red_sandstone", gravel: "stone", snow: "dirt", grass_path: "dirt" };
const clean = (id) => id.replace("minecraft:", "");
/** Blocks set one by one, given back as as few fills as rows allow. */
export function canvas() {
  const m = new Map(), key = (x, y, z) => `${x},${y},${z}`;
  return { set: (x, y, z, id) => m.set(key(x, y, z), [x, y, z, id]), get: (x, y, z) => m.get(key(x, y, z))?.[3],
    commands() {
      const rows = [...m.values()].sort((a, b) => a[1] - b[1] || a[2] - b[2] || a[0] - b[0]), out = [];
      for (let i = 0; i < rows.length; ) { const [x, y, z, id] = rows[i]; let j = i + 1; while (j < rows.length && rows[j][1] === y && rows[j][2] === z && rows[j][3] === id && rows[j][0] === x + j - i) j++; out.push(j - i > 1 ? `fill ${x} ${y} ${z} ${x + j - i - 1} ${y} ${z} ${id}` : `setblock ${x} ${y} ${z} ${id}`); i = j; }
      return out;
    } };
}
/** The commands of one element; [] when it cannot stand there; undefined while its ground is not loaded. */
export function townElement(s, plan, q, look) {
  const X = s.x, Z = s.z, code = (x, z) => (inside(x - X, z - Z) ? plan.ground[at(x - X, z - Z)] : 0), x1 = q.x1 + X, x2 = q.x2 + X, z1 = q.z1 + Z, z2 = q.z2 + Z;
  if (q.t === "ground") return groundTile(q, code, look, x1, z1, x2, z2);
  const seen = []; for (let x = x1; x <= x2; x += Math.max(1, Math.min(2, x2 - x1))) for (let z = z1; z <= z2; z += Math.max(1, Math.min(2, z2 - z1))) { const n = look(x, z); if (!n) return undefined; seen.push(n); }
  if (seen.some((n) => WET.test(n.over ?? n.id) || !NATURAL.test(n.id))) return [];               // water, or something somebody built
  const ys = seen.map((n) => n.y), low = Math.min(...ys), high = Math.max(...ys), g = levelOf(ys); if (high - low > 6) return [];
  const c = canvas(), rnd = dice(q.seed ?? 7), worn = (x, z, cell = 4, n = 0) => noise(x, z, cell, 31 + n), out = [];
  const tint = [["mud_bricks", "packed_mud"], ["mud_bricks", "packed_mud"], ["packed_mud", "hardened_clay"], ["mud_bricks", "packed_mud"], ["sandstone", "packed_mud"], ["brick_block", "mud_bricks"]][q.t === "house" ? (q.seed ?? 0) % 6 : 0];
  const brick = (x, y, z) => (worn(x + y, z - y, 5, 1) + hash(x, y, z) * 0.12 < 0.52 ? tint[0] : tint[1]), rubble = (x, y, z) => c.set(x, y, z, ["mud_brick_slab", "mud_bricks", "coarse_dirt", "mud_brick_slab"][Math.floor(hash(x, z, y) * 4)]);
  if (q.t === "palm" || q.t === "dead") {
    const x = (x1 + x2) >> 1, z = (z1 + z2) >> 1, y = g + 1; if (q.t === "dead") return [`setblock ${x} ${g} ${z} coarse_dirt`, `setblock ${x} ${y} ${z} deadbush`];
    const tall = 5 + Math.floor(rnd() * 4), lean = [[1, 0], [-1, 0], [0, 1], [0, -1]][Math.floor(rnd() * 4)], tx = x + lean[0], tz = z + lean[1], alive = rnd() > q.d * 0.6;
    for (let k = 0; k < tall; k++) c.set(k > tall / 2 ? tx : x, y + k, k > tall / 2 ? tz : z, alive ? "jungle_wood" : "stripped_spruce_log");
    if (alive) { const leaf = 'jungle_leaves ["persistent_bit"=true]', t = y + tall; c.set(tx, t, tz, leaf); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { c.set(tx + a, t, tz + b, leaf); c.set(tx + 2 * a, t, tz + 2 * b, leaf); c.set(tx + 3 * a, t - 1, tz + 3 * b, leaf); } for (const a of [-1, 1]) for (const b of [-1, 1]) c.set(tx + a, t - 1 + (hash(tx + a, tz + b) > 0.5 ? 1 : 0), tz + b, leaf); }
    return c.commands();
  }
  const box = (a, b, d, e, f, h, id) => out.push(`fill ${a} ${b} ${d} ${e} ${f} ${h} ${id}`);
  // the land is eased to the building, one block a step; lanes keep their paving, neighbours their floor
  const pad = { x1, x2, z1, z2, g }, taken = (x, z) => inside(x - X, z - Z) && plan.used[at(x - X, z - Z)];
  if (q.t !== "pillar" && q.t !== "jars" && q.t !== "wall") for (let x = x1 - REACH; x <= x2 + REACH; x++) for (let z = z1 - REACH; z <= z2 + REACH; z++) {
    if ((x >= x1 && x <= x2 && z >= z1 && z <= z2) || taken(x, z) || ring(x - X, z - Z) < RIM_AT || code(x, z) >= BED) continue;
    const n = look(x, z); if (!n || WET.test(n.over ?? n.id) || !NATURAL.test(n.id)) continue; const to = graded([pad], x, z, n.y); if (to === n.y) continue;
    const id = clean(n.id); for (const [a, b, d] of column(n.y, to, id, UNDER[id] ?? id, n.roof)) box(x, a, z, x, b, z, d);
  }
  const roof = Math.max(...seen.map((n) => n.roof ?? n.y)), base = () => { box(x1, Math.min(low - 1, g), z1, x2, g, z2, "packed_mud"); if (Math.max(roof, high) > g) box(x1, g + 1, z1, x2, Math.max(roof, high), z2, "air"); };
  if (q.t === "house") { base(); house(c, q, { x1, z1, x2, z2, g, rnd, worn, brick, rubble, taken: (x, z) => taken(x, z) || code(x, z) >= BED, look }); }
  else if (q.t === "shrine") { base(); shrine(c, q, { x1, z1, x2, z2, g, worn, brick }); }
  else if (q.t === "well") { base(); for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) { const mid = x === x1 + 1 && z === z1 + 1; if (mid) { for (let y = g - 5; y <= g; y++) c.set(x, y, z, "air"); c.set(x, g - 6, z, "mud"); } else { for (let y = g - 6; y < g; y++) c.set(x, y, z, "mud_bricks"); if (worn(x * 3, z * 3) > q.d * 0.7) c.set(x, g + 1, z, "mud_brick_slab"); } } }
  else if (q.t === "kiln") { base(); for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) { const d = Math.max(Math.abs(x - x1 - 2), Math.abs(z - z1 - 2)), corner = Math.abs(x - x1 - 2) + Math.abs(z - z1 - 2) === 4; if (d === 2 && !corner) for (let y = 1; y <= 3 - Math.round(q.d * 2 * worn(x, z, 2)); y++) if (!(z === z2 && x === x1 + 2 && y < 3)) c.set(x, g + y, z, y === 1 ? "brick_block" : brick(x, g + y, z)); if (d === 1 && worn(x, z, 2, 3) > q.d) c.set(x, g + 4, z, "brick_block"); if (d === 0) { c.set(x, g, z, "coal_block"); c.set(x, g + 1, z, 'campfire ["extinguished"=true]'); } } }
  else if (q.t === "jars") for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) { const n = look(x, z), h = hash(x, z, 3); if (n && h < 0.5) c.set(x, n.y + 1, z, h < 0.3 ? "decorated_pot" : h < 0.4 ? "mud_brick_slab" : "coarse_dirt"); }
  else if (q.t === "pillar") { const tall = Math.max(1, Math.round(6 * (1 - q.d) + 2 * hash(x1, z1))); for (let y = 1; y <= tall; y++) c.set(x1, g + y, z1, y === 1 ? "chiseled_sandstone" : "cut_sandstone"); if (tall >= 6) c.set(x1, g + tall + 1, z1, "lapis_block"); }
  else if (q.t === "wall") {
    const alongX = x2 - x1 > z2 - z1, len = alongX ? x2 - x1 : z2 - z1;
    for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) {
      const n = look(x, z), k = alongX ? x - x1 : z - z1, side = alongX ? z - z1 : x - x1, tower = q.tower && k < 5; if (!n) continue;
      const end = Math.min(1, Math.min(k, len - k) / 3 + 0.35), tall = Math.round(((tower ? 9 : 6) - (side === 1 ? 0 : 1)) * end * Math.max(0.12, 1.25 - q.d + (worn(x, z, 5) - 0.5) * 1.1));
      for (let y = -1; y <= tall; y++) c.set(x, n.y + y, z, brick(x, n.y + y, z)); if (tall < 3 && hash(x, z, 9) < 0.4) rubble(x, n.y + tall + 1, z);
    }
  }
  return [...out, ...c.commands()];
}

function house(c, q, { x1, z1, x2, z2, g, rnd, worn, brick, rubble, taken, look }) {
  const H = q.h, d = q.d, w = x2 - x1, l = z2 - z1, midX = (x1 + x2) >> 1, midZ = (z1 + z2) >> 1, skin = ["white_terracotta", "smooth_sandstone", "hardened_clay"][Math.floor(rnd() * 3)], cut = w >= l;
  const court = q.court ? [x1 + 4, z1 + 4, x2 - 4, z2 - 4] : undefined, inCourt = (x, z) => court && x >= court[0] && x <= court[2] && z >= court[1] && z <= court[3];
  const edge = (x, z) => x === x1 || x === x2 || z === z1 || z === z2, split = !q.court && Math.max(w, l) >= 7, wallAt = (x, z) => edge(x, z) || (split && (cut ? x === midX : z === midZ)) || (court && !inCourt(x, z) && x >= court[0] - 1 && x <= court[2] + 1 && z >= court[1] - 1 && z <= court[3] + 1) || (court && !inCourt(x, z) && ((x === midX && (z < court[1] || z > court[3]) && z % 2 === 0 && false)));
  const [dx, dz] = [[1, 0], [-1, 0], [0, 1], [0, -1]][q.door], out = (x, z) => (dx > 0 ? x === x2 : dx < 0 ? x === x1 : dz > 0 ? z === z2 : z === z1), doorway = (x, z) => out(x, z) && (dx ? z === midZ + (split && !cut ? 1 : 0) : x === midX + (split && cut ? 1 : 0));
  const inner = (x, z) => !edge(x, z) && wallAt(x, z) && (court ? x === midX || z === midZ : cut ? z === midZ : x === midX), closed = q.roofway && d < 0.4 && !q.court;                 // a third of the whole houses are entered by the roof
  const keep = (x, z) => Math.min(1, Math.max(0, 1.42 - d * 1.35 + (worn(x, z, 4) - 0.5) * 1.5)), tops = new Map();
  for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) {
    if (!wallAt(x, z)) { const f = worn(x, z, 3, 5); if (d > 0.45 && f > 0.62) { c.set(x, g, z, "coarse_dirt"); if (hash(x, z) < 0.35) c.set(x, g + 1, z, "short_grass"); } else if (inCourt(x, z)) c.set(x, g, z, f > 0.5 ? "gravel" : "brick_block"); continue; }
    const corner = (x === x1 || x === x2) && (z === z1 || z === z2), tall = Math.min(H, Math.round(H * keep(x, z)) + (corner ? 1 : 0)); tops.set(`${x},${z}`, tall);
    for (let y = 1; y <= tall; y++) {
      if (((doorway(x, z) && !closed) || inner(x, z)) && y <= 2) continue;
      if (y === 3 && (doorway(x, z) || inner(x, z)) && tall >= 3) { c.set(x, g + y, z, "stripped_spruce_log"); continue; }
      if (y === 2 && edge(x, z) && !corner && tall >= 3 && !doorway(x, z) && hash(x, z, q.seed) < 0.09) continue;                                     // a small window
      c.set(x, g + y, z, q.plaster && edge(x, z) && worn(x + y * 2, z + y, 4, 7) > 0.38 + d * 0.45 && y > 1 ? skin : brick(x, g + y, z));
    }
    if (H - tall >= 2) for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const p = x + a, r = z + b; if (hash(p, r, 11) > 0.42 || wallAt(p, r) && p >= x1 && p <= x2 && r >= z1 && r <= z2) continue; if (p >= x1 && p <= x2 && r >= z1 && r <= z2) rubble(p, g + 1, r); else if (!taken(p, r)) { const n = look(p, r); if (n) rubble(p, graded([{ x1, x2, z1, z2, g }], p, r, n.y) + 1, r); } }
  }
  // the roof: beams, then mud on them, as much as is left
  const whole = d < 0.36, top = g + H + 1, short = w <= l, covered = (x, z) => !inCourt(x, z) && d < 0.62 && worn(x, z, 5, 9) > (whole ? -1 : (d - 0.3) * 2.3);
  for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) {
    if (d < 0.75 && !edge(x, z) && !wallAt(x, z) && !inCourt(x, z) && (short ? z - z1 : x - x1) % 3 === 2 && (whole || worn(x, z, 6, 9) > d - 0.25)) c.set(x, g + H, z, `stripped_spruce_log ["pillar_axis"="${short ? "x" : "z"}"]`);
    if (!covered(x, z) || (tops.has(`${x},${z}`) && tops.get(`${x},${z}`) < H)) continue;
    c.set(x, top, z, brick(x, top, z)); if (edge(x, z) && hash(x, z, 13) > (whole ? 0.12 : 0.5)) c.set(x, top + 1, z, hash(x, z, 17) < 0.5 ? "mud_brick_slab" : "mud_bricks");
  }
  const free = (x, z) => x > x1 && x < x2 && z > z1 && z < z2 && !wallAt(x, z) && !c.get(x, g + 1, z);
  if (whole) {                                                             // a ladder to the roof, and for the closed ones another outside
    const x = x1 + 1, z = z1 + 1; for (let y = 1; y <= H + 1; y++) c.set(x, g + y, z, 'ladder ["facing_direction"=3]'); c.set(x, top + 1, z, "air");
    if (closed) { const px = dx ? (dx > 0 ? x2 + 1 : x1 - 1) : midX, pz = dz ? (dz > 0 ? z2 + 1 : z1 - 1) : midZ, f = dx > 0 ? 5 : dx < 0 ? 4 : dz > 0 ? 3 : 2, qx = px - dx, qz = pz - dz; if (!taken(px, pz)) { for (let y = 1; y <= H + 1; y++) { c.set(qx, g + y, qz, "mud_bricks"); c.set(px, g + y, pz, `ladder ["facing_direction"=${f}]`); } c.set(qx, top + 1, qz, "air"); } }
    if (!q.court && w >= 7 && l >= 7 && rnd() < 0.5) for (let a = x2 - 4; a <= x2; a++) for (let b = z2 - 4; b <= z2; b++) { const e = a === x2 - 4 || a === x2 || b === z2 - 4 || b === z2; for (let y = 1; y <= 3; y++) if (e && !(a === x2 - 4 && b === z2 - 2 && y < 3)) c.set(a, top + y, b, brick(a, top + y, b)); else c.set(a, top + y, b, "air"); if (worn(a, b, 3, 21) > 0.25) c.set(a, top + 4, b, "mud_brick_slab"); }      // a room on the roof
  }
  const things = ["decorated_pot", "decorated_pot", "barrel", "furnace", "crafting_table", "loom", "hay_block", 'campfire ["extinguished"=true]'], count = Math.round((w * l) / 16);
  for (let k = 0, n = 0; k < 60 && n < (d > 0.7 ? count / 3 : count); k++) { const x = x1 + 1 + Math.floor(rnd() * (w - 1)), z = z1 + 1 + Math.floor(rnd() * (l - 1)); if (!free(x, z) || inCourt(x, z) || ![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => wallAt(x + a, z + b)) || [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => doorway(x + a, z + b) || inner(x + a, z + b))) continue; c.set(x, g + 1, z, things[Math.floor(rnd() * (d > 0.6 ? 2 : things.length))]); n++; }
  if (whole && !q.court) for (let k = 0; k < 40; k++) { const x = x1 + 2 + Math.floor(rnd() * (w - 3)), z = z1 + 2 + Math.floor(rnd() * (l - 3)); if (free(x, z)) { c.set(x, g + 1, z, "brown_carpet"); break; } }
  if (court) { if (d < 0.7) { c.set(midX, g, midZ, "grass_block"); c.set(midX, g + 1, midZ, rnd() < 0.5 ? "azalea" : "flowering_azalea"); } else c.set(midX, g + 1, midZ, "deadbush"), c.set(midX, g, midZ, "coarse_dirt"); }
}

function shrine(c, q, { x1, z1, x2, z2, g, worn, brick }) {               // a small stepped temple, blue tiles left on its top step
  for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) {
    const r = Math.min(x - x1, x2 - x, z - z1, z2 - z), high = r < 1 ? 0 : r < 3 ? 2 : r < 5 ? 4 : 6, side = q.door === 0 ? x2 - x : x - x1, axis = Math.abs(z - ((z1 + z2) >> 1)) <= 1, real = axis && side < 7 ? Math.min(6, side) : Math.max(0, high - (worn(x, z, 3) < 0.25 ? 1 : 0));
    for (let y = 1; y <= real; y++) c.set(x, g + y, z, axis && side < 7 && y === real ? `mud_brick_stairs ["weirdo_direction"=${q.door === 0 ? 1 : 0}]` : y === high && r % 2 === 1 && worn(x, z, 4, 2) > 0.4 ? "lapis_block" : y === real && hash(x, z) < 0.3 ? "brick_block" : brick(x, g + y, z));
    if (r === 5 && (x === x1 + 5 || x === x2 - 5) && (z === z1 + 5 || z === z2 - 5)) for (let y = 7; y <= 7 + Math.floor(4 * worn(x, z, 2, 6)); y++) c.set(x, g + y, z, "cut_sandstone");
    if (r === 7) { c.set(x, g + 7, z, "chiseled_sandstone"); c.set(x, g + 8, z, 'campfire ["extinguished"=true]'); }
  }
}

function groundTile(q, code, look, x1, z1, x2, z2) {
  const c = canvas(), out = [];
  for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) {
    const k = code(x, z); if (!k) continue;
    const n = look(x, z); if (!n) return undefined; if (WET.test(n.over ?? n.id) || !NATURAL.test(n.id)) continue;
    const v = noise(x, z, 5, 3) * 0.92 + hash(x, z, 1) * 0.08, y = n.y, clear = (from) => { const t = Math.max(n.roof ?? y, y + 1); if (t >= from) out.push(`fill ${x} ${from} ${z} ${x} ${t} ${z} air`); };
    if (k >= BED) {
      const deck = k >= DECK, depth = k - (deck ? DECK : BED); clear(y - depth + 1); c.set(x, y - depth - 1, z, "dirt"); c.set(x, y - depth, z, depth >= 3 && v < 0.5 ? "mud" : v < 0.6 ? "packed_mud" : v < 0.85 ? "coarse_dirt" : "gravel");
      if (deck) { if (noise(x, z, 3, 8) > 0.24) c.set(x, y, z, "spruce_planks"); } else if (hash(x, z, 2) < 0.05) { c.set(x, y - depth, z, "coarse_dirt"); c.set(x, y - depth + 1, z, "deadbush"); }
    } else if (k === LANE || k === WAY) {
      const far = Math.max(0, noise(x, z, 6, 12) - 0.45); if (far > 0.32) continue; clear(y + 1);          // here and there the grass has won
      c.set(x, y, z, k === WAY ? (v < 0.3 ? "coarse_dirt" : v < 0.62 ? "brick_block" : v < 0.8 ? "cut_sandstone" : "packed_mud") : v < 0.3 ? "coarse_dirt" : v < 0.6 ? "packed_mud" : v < 0.8 ? "grass_path" : "gravel");
    } else if (k === YARD) { clear(y + 1); c.set(x, y, z, v < 0.42 ? "coarse_dirt" : v < 0.68 ? "dirt_with_roots" : "packed_mud");
    } else if (k === BANK) { if (v > 0.3) c.set(x, y, z, v > 0.7 ? "dirt_with_roots" : "coarse_dirt"); if (hash(x, z, 4) < 0.05) { c.set(x, y, z, "coarse_dirt"); c.set(x, y + 1, z, "deadbush"); } }
    else { clear(y + 1); c.set(x, y, z, k === RIDGE ? "coarse_dirt" : v < 0.55 ? "dirt_with_roots" : "packed_mud"); if (k === RIDGE && hash(x, z, 6) < 0.16) c.set(x, y + 1, z, hash(x, z, 7) < 0.7 ? "deadbush" : "short_grass"); }
  }
  return [...out, ...c.commands()];
}
