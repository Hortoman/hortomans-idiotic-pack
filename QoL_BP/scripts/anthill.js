// FOR CLAUDE (any instance): read ../HANDOFF.md before changing anything here, run ../handoff_check.py, and update both before handing the files back.
// ANTHILL. No entrance block since 2.35.0 (his order, 2026-12-27): a mound of loose earth with a stair going down under it, and the nest dug by
// itself (nests.js). The nest is a thin spiral from a real nest cast: larva rooms above, the queen's chamber at the bottom (y 0), lined with dirt.
// It is never dug through anything built: then the mound stays empty.
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { short, surf, SURFACE } from "./mound.js";

const KEY = "qol:anthills";
const RING = 4;            // spiral = the boundary of a (2R+1)^2 square: 32 path cells per turn
const MIN_DEPTH = 36;      // spiral steps needed (the entrance must be at least this far above the queen's chamber)
const QUEEN_Y = 0;         // the queen's floor: where the deepslate starts (never above the bottom bedrock layers)
const MAX_RECORDS = 12;
const WARN_BUILT = 3;      // built blocks that would be destroyed before we warn (a lone torch does not count)
const WARN_TOUCH = 8;      // built blocks the dirt walls would replace (outside the nest itself)

// ---------- what counts as natural (everything else is "built") ----------
const NATURAL = /^(air|cave_air|void_air|stone|granite|diorite|andesite|deepslate|tuff|calcite|dripstone_block|pointed_dripstone|amethyst_block|amethyst_cluster|budding_amethyst|(small|medium|large)_amethyst_bud|smooth_basalt|basalt|bedrock|dirt|grass_block|podzol|mycelium|coarse_dirt|rooted_dirt|mud|packed_mud|clay|gravel|sand|red_sand|sandstone|red_sandstone|terracotta|[a-z_]+_terracotta|snow|snow_layer|powder_snow|ice|packed_ice|blue_ice|water|flowing_water|lava|flowing_lava|[a-z_]+_ore|moss_block|moss_carpet|glow_lichen|[a-z_]*vine[a-z_]*|spore_blossom|[a-z_]*azalea[a-z_]*|[a-z_]*dripleaf[a-z_]*|hanging_roots|[a-z_]+_roots|[a-z_]+_leaves|[a-z_]+_log|[a-z_]+_wood|short_grass|tallgrass|fern|large_fern|double_plant|[a-z_]*flower|poppy|dandelion|[a-z_]*tulip|[a-z_]*orchid|allium|azure_bluet|oxeye_daisy|cornflower|lily_of_the_valley|wither_rose|lilac|rose_bush|peony|sunflower|brown_mushroom|red_mushroom|[a-z_]*mushroom_block|mushroom_stem|sugar_cane|cactus|bamboo[a-z_]*|dead_bush|seagrass|kelp|sweet_berry_bush|sea_pickle|[a-z_]+_sapling|pumpkin|melon_block|sculk[a-z_]*|obsidian|magma|hardened_clay|dirt_with_roots|deadbush|leaf_litter|bush|firefly_bush|short_dry_grass|tall_dry_grass|soul_soil)$/;
const KEYBLOCK = /chest|barrel|spawner|shulker_box|furnace|smoker|crafting_table|(^|_)bed$|beacon|end_portal|enchanting_table|anvil|brewing_stand|vault|trial_spawner|decorated_pot|bookshelf/;
const WALL_OK = /^(dirt|coarse_dirt|dirt_with_roots)$/;   // already a nest wall: left alone

// ---------- small helpers ----------
function mulberry32(a) { return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const seedAt = (x, z) => (((x | 0) * 73856093) ^ ((z | 0) * 19349663) ^ 0x9e3779b9) >>> 0;
const k3 = (x, y, z) => `${x},${y},${z}`;
const unk = (k) => k.split(",").map(Number);
const NB = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];

// The square ring walked by the spiral: 2R cells per side, starting at a corner. `dir` -1 mirrors it (the spiral turns the other way).
function ringCells(R, dir) {
  const o = [];
  for (let x = -R; x < R; x++) o.push([x, -R]);
  for (let z = -R; z < R; z++) o.push([R, z]);
  for (let x = R; x > -R; x--) o.push([x, R]);
  for (let z = R; z > -R; z--) o.push([-R, z]);
  return dir < 0 ? o.map(([x, z]) => [-x, z]) : o;
}
const outward = (rx, rz, R, rnd) => {
  const corner = Math.abs(rx) === R && Math.abs(rz) === R;
  if (corner) return rnd() < 0.5 ? [0, rz < 0 ? -1 : 1] : [rx < 0 ? -1 : 1, 0];
  if (Math.abs(rz) === R) return [0, rz < 0 ? -1 : 1];
  return [rx < 0 ? -1 : 1, 0];
};

// ---------- the plan: every cell that becomes air (`air`) and the rooms' coarse-dirt floor (`floor`) ----------
// NEST v2 (2.1.3), big enough for the ants to live in: a straight SHAFT of 4 cells under the entrance (1 wide, 3 tall), then a square spiral
// whose corridor is 3 WIDE and 4 TALL (a 9x9 ring, 32 path cells per turn) that drops ONE block every 3 path cells (a stair of 1-block steps with
// 2 flat cells between, so a walking ant steps down instead of climbing a wall). Larva rooms hang off the spiral on short 3-wide connectors, the
// queen's chamber is at the bottom. `nestPath(spiral)` gives the walkable centre line (used to route the ants).
// (ex, y0, ez) = the first free block above the ground over the shaft; the stair runs from there toward -z, minY = the world's lowest y. Returns null when the world is too shallow here.
const SHAFT = 4;           // vertical cells under the entrance block before the spiral starts
const PER = 3;             // path cells per block of descent
const WIDE = 1;            // corridor half width: 1 = 3 wide
const TALL = 4;            // corridor height
export const STAIR = 7;    // blocks the way in runs toward -z: it comes out on the surface
export const nestCell = (sp, k) => {          // the path cell k of a nest: [x, floorY, z, ringIndex]
  if (k < SHAFT) return [sp.ex, sp.f0 - k, sp.ez, -1];
  const j = k - SHAFT, ring = ringCells(sp.R, sp.dir), [rx, rz] = ring[j % ring.length];
  return [sp.cx + rx, sp.f0 - (SHAFT - 1) - Math.floor(j / PER), sp.cz + rz, j % ring.length];
};
export function nestPath(sp) { const out = []; for (let k = 0; k <= sp.cells; k++) { const [x, y, z] = nestCell(sp, k); out.push([x, y, z]); } return out; }

// 2.81.0 (his answer 2026-12-30: "A real colony"): off the spiral wind tunnels to rooms of five kinds: larva rooms, fungus gardens (the leaves the ants carry in feed the fungus, the fungus feeds
// them), a store of stolen things, a rubbish room low down as leafcutters have it, the queen at the bottom; two more mouths, and here and there a tunnel from room to room.
// groundAt(x, z): first free height over the ground there (for the extra mouths); without it the land is taken as flat.
const ROOMS = { larva: [7, 5.5, 4], garden: [8, 7, 7], store: [5.5, 5, 4], rubbish: [7, 6, 6] };
const ORDER = ["garden", "larva", "store", "garden", "larva", "larva", "rubbish", "garden", "larva"];
export function planNest(...where) { const work = nestSteps(...where); for (;;) { const step = work.next(); if (step.done) return step.value; } }
// The same in small pieces (it takes tens of milliseconds, far more on a phone): a job may stop at every yield.
export function* nestSteps(ex, y0, ez, minY, seed, groundAt = () => y0) {
  const rnd = mulberry32(seed);
  const dir = rnd() < 0.5 ? 1 : -1;
  const R = RING, ring = ringCells(R, dir), P = ring.length;
  const f0 = y0 - 3;               // feet level of the first shaft cell: directly under the entrance block
  const Fq = Math.max(minY + 6, QUEEN_Y);   // the queen's floor: y 0 in the overworld
  const N = f0 - Fq;               // blocks of descent
  if (N < MIN_DEPTH) return null;
  const cx = ex - ring[0][0], cz = ez - ring[0][1];
  const sp = { ex, ez, cx, cz, dir, R, f0, steps: N, cells: SHAFT + (N - SHAFT + 1) * PER };
  const air = new Set(), floor = new Set(), rooms = [], decor = new Map(), mouths = [], roads = [];   // roads: the middle line of every side tunnel, for the map (nest_plan.js)
  const addAir = (x, y, z) => { if (y >= minY + 5) air.add(k3(x, y, z)); };

  // 1) the way down: a 1-wide shaft, then the 3 x 4 corridor (never above the first shaft cells: the ground stays shut over it)
  for (let k = 0; k <= sp.cells; k++) {
    const [x, y, z] = nestCell(sp, k), w = k < SHAFT ? 0 : WIDE, top = Math.min(y + (k < SHAFT ? 3 : TALL) - 1, y0 - 1);
    for (let ox = -w; ox <= w; ox++) for (let oz = -w; oz <= w; oz++) for (let yy = y; yy <= top; yy++) addAir(x + ox, yy, z + oz);
    if (k % 24 === 23) yield;
  }

  // 1b) the way in: a 3-wide stair from the foot of the shaft up to the surface, one block up per block toward -z (its mouth is in the mound)
  const foot = f0 - (SHAFT - 1);
  for (let j = 0; j <= STAIR; j++) {
    const feet = foot + Math.max(0, j - 1);
    for (let ox = -WIDE; ox <= WIDE; ox++) {
      for (let dy = 0; dy < 3; dy++) addAir(ex + ox, feet + dy, ez - j);
      if (j >= 2) floor.add(k3(ex + ox, feet - 1, ez - j));
    }
  }

  // 2) a room: a 3-wide connector of 4 cells from the spiral cell k, then a flat lens-shaped ellipse (a = along the connector, b = across)
  const room = (k, type, a, b, hMax) => {
    const [x, F, z, ri] = nestCell(sp, k), [rx, rz] = ring[ri], [dx, dz] = outward(rx, rz, R, rnd), L = 4;
    for (let j = WIDE + 1; j <= WIDE + L; j++) for (let t = -WIDE; t <= WIDE; t++) for (let yy = F; yy < F + TALL; yy++) addAir(x + dx * j + (dx ? 0 : t), yy, z + dz * j + (dz ? 0 : t));
    const mx = x + dx * (WIDE + L + a), mz = z + dz * (WIDE + L + a);
    const rad = Math.ceil(Math.max(a, b)) + 1;
    for (let ox = -rad; ox <= rad; ox++) for (let oz = -rad; oz <= rad; oz++) {
      const u = dx !== 0 ? ox : oz, v = dx !== 0 ? oz : ox;      // u along the connector, v across
      const r2 = (u / a) ** 2 + (v / b) ** 2;
      if (r2 > 1) continue;
      const h = r2 < 0.35 ? hMax : r2 < 0.7 ? Math.max(3, hMax - 1) : Math.max(3, hMax - 2);   // lens: tall in the middle, lower at the edges, never under 3
      for (let dy = 0; dy < h; dy++) addAir(mx + ox, F + dy, mz + oz);
      floor.add(k3(mx + ox, F - 1, mz + oz));
    }
    rooms.push({ type, k, x: mx, y: F, z: mz, a, b, h: hMax, dx, dz });
  };
  const kAt = (depth) => SHAFT - 1 + depth * PER;   // path cell at a given number of blocks below the first shaft cell

  // 3) the winding tunnels and their rooms. Everything is worked out first and only kept when it touches nothing that is there already.
  const own = new Set(air), clear = (cells, free = 0) => { let n = 0; for (const key of cells) { if (n++ < free) continue; if (own.has(key)) return false; const [x, y, z] = unk(key); if (own.has(k3(x, y - 1, z)) || own.has(k3(x, y + 1, z)) || own.has(k3(x + 1, y, z)) || own.has(k3(x - 1, y, z)) || own.has(k3(x, y, z + 1)) || own.has(k3(x, y, z - 1))) return false; } return true; };
  const keep = (cells) => { for (const key of cells) { const [x, y, z] = unk(key); addAir(x, y, z); own.add(key); } };
  const tube = (cells, px, F, pz, tall = TALL) => { for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) if (Math.hypot(a + Math.round(px) - px, b + Math.round(pz) - pz) <= 1.55) for (let y = F; y < F + tall; y++) cells.push(k3(Math.round(px) + a, y, Math.round(pz) + b)); };
  // two more mouths: a stair straight out and up from the first turns of the spiral
  for (const d of [9, 15]) for (let t = 0; t < 8; t++) {
    yield;
    const k = SHAFT - 1 + (d + t) * PER, [x, F, z, ri] = nestCell(sp, k), [rx, rz] = ring[ri], [dx, dz] = outward(rx, rz, R, rnd); if (dz < 0) continue;      // north is the main mouth's
    const cells = [], steps = [], way = []; let out = null;
    for (let j = 2; j < 34 && !out; j++) { const bx = x + dx * j, bz = z + dz * j, feet = F + Math.max(0, j - 4); way.push([bx, feet, bz]); for (let w = -1; w <= 1; w++) { const cx = bx + (dx ? 0 : w), cz2 = bz + (dz ? 0 : w); for (let y = feet; y < feet + 3; y++) cells.push(k3(cx, y, cz2)); steps.push(k3(cx, feet - 1, cz2)); } if (feet >= groundAt(bx, bz)) out = { x: bx, y: feet, z: bz, dx, dz }; }
    if (!out || !clear(cells, 9)) continue;
    keep(cells); steps.forEach((q) => floor.add(q)); mouths.push(out); roads.push({ kind: "mouth", k, line: way }); break;
  }
  const chamber = (k, type) => {
    const [x, F, z, ri] = nestCell(sp, k), [rx, rz] = ring[ri], [dx, dz] = outward(rx, rz, R, rnd), [a, b, hMax] = ROOMS[type], cells = [], way = [], to = Math.atan2(dz, dx); let px = x, pz = z, f = F, turn = to; const L = 8 + Math.floor(rnd() * 6);
    for (let j = 1; j <= L; j++) { turn = Math.max(to - 0.7, Math.min(to + 0.7, turn + (rnd() - 0.5) * 0.5)); px += Math.cos(turn); pz += Math.sin(turn); if (j > 3 && j % 3 === 0) f--; way.push([Math.round(px), f, Math.round(pz)]); tube(cells, px, f, pz); }
    const first = 36, mx = Math.round(px + Math.cos(turn) * a), mz = Math.round(pz + Math.sin(turn) * a), c = Math.cos(turn), s2 = Math.sin(turn), base = []; if (f < Fq + 4) return false;
    for (let ox = -9; ox <= 9; ox++) for (let oz = -9; oz <= 9; oz++) {
      const u = (ox * c + oz * s2) / a, v = (-ox * s2 + oz * c) / b, r2 = u * u + v * v; if (r2 > 1) continue;
      const h = Math.max(3, Math.round(hMax * Math.sqrt(1 - r2 * 0.85))); for (let dy = 0; dy < h; dy++) cells.push(k3(mx + ox, f + dy, mz + oz)); base.push([mx + ox, mz + oz, r2, h]);
    }
    if (!clear([...new Set(cells)], first)) return false;
    keep(cells); base.forEach(([bx, bz]) => floor.add(k3(bx, f - 1, bz))); const r = { type, k, x: mx, y: f, z: mz, a, b, h: hMax, dx, dz }; rooms.push(r); roads.push({ kind: type, k, line: way }); furnish(r, base); return true;
  };
  const furnish = (r, base) => {
    const put = (x, y, z, t) => decor.set(k3(x, y, z), "minecraft:" + t), some = (p) => base.filter((q) => q[2] < p), one = (l) => l[Math.floor(rnd() * l.length)];
    if (r.type === "garden") {
      for (const [x, z, r2] of base) { const q = rnd(); put(x, r.y - 1, z, q < 0.55 ? "mycelium" : q < 0.8 ? "podzol" : "coarse_dirt"); if (r2 < 0.8 && q < 0.13) put(x, r.y, z, q < 0.09 ? "brown_mushroom" : "red_mushroom"); }
      for (let n = 0; n < 6; n++) { const [x, z] = one(some(0.55)); if (Math.hypot(x - r.x, z - r.z) < 1.5) continue; for (const [a, b] of [[0, 0], [1, 0], [0, 1], [-1, 0]]) if (!(a + b) || rnd() < 0.6) put(x + a, r.y, z + b, "moss_block"); put(x, r.y + 1, z, rnd() < 0.5 ? "brown_mushroom_block" : "moss_block"); if (rnd() < 0.7) put(x, r.y + 2, z, "brown_mushroom"); }
      for (let n = 0; n < 3; n++) { const [x, z, , h] = one(some(0.5)); put(x, r.y + h, z, "shroomlight"); }
    } else if (r.type === "rubbish") {
      for (const [x, z, r2] of base) { const q = rnd(); put(x, r.y - 1, z, q < 0.5 ? "mud" : q < 0.7 ? "gravel" : "soul_soil"); if (r2 > 0.35 && q < 0.45) { const h = 1 + Math.floor(rnd() * 2.4 * r2); for (let y = 0; y < h; y++) put(x, r.y + y, z, one(["bone_block", "mud", "dirt_with_roots", "coarse_dirt", "soul_soil"])); } else if (r2 > 0.6 && q > 0.93) put(x, r.y + 1, z, "web"); }
    } else if (r.type === "store") {
      const wall = base.filter((q) => q[2] > 0.5 && q[2] < 0.86).sort(() => rnd() - 0.5); wall.slice(0, 11).forEach(([x, z], n) => { put(x, r.y, z, n === 0 ? "chest" : one(["hay_block", "melon_block", "pumpkin", "honeycomb_block", "moss_block", "hay_block"])); }); if (wall.length) r.chest = [wall[0][0], r.y, wall[0][1]];
    }
  };
  const count = Math.max(6, Math.min(9, Math.floor((N - 20) / 5.5))), step = (N - 24) / (count - 1);
  for (const [i, type] of ORDER.slice(0, count).entries()) for (let t = 0; t < 14; t++) { yield; if (chamber(kAt(Math.round(9 + step * i + (t >> 1) * (t & 1 ? 1 : -1) * 0.8)), type)) break; }
  // 4) from one room to the next round the outside of the spiral, where nothing is in the way
  let links = 0;
  for (let i = 0; i < rooms.length && links < 2; i++) for (let j = i + 1; j < rooms.length && links < 2; j++) {
    yield;
    const A = rooms[i], B = rooms[j], pol = (r) => [Math.hypot(r.x - cx, r.z - cz), Math.atan2(r.z - cz, r.x - cx)], [ra, ta] = pol(A), [rb, tb] = pol(B); let dt = tb - ta; while (dt > Math.PI) dt -= 2 * Math.PI; while (dt < -Math.PI) dt += 2 * Math.PI;
    const n = Math.ceil(Math.abs(dt) * (ra + rb) / 2), inA = (x, z) => Math.hypot(x - A.x, z - A.z) < A.b - 0.5, inB = (x, z) => Math.hypot(x - B.x, z - B.z) < B.b - 0.5, line = []; if (n < 14 || n > 60) continue;
    for (let q = 0; q <= n; q++) { const r = ra + (rb - ra) * q / n, t = ta + dt * q / n; line.push([cx + r * Math.cos(t), cz + r * Math.sin(t)]); }
    const from = line.findIndex(([x, z]) => !inA(x, z)), to = line.length - 1 - [...line].reverse().findIndex(([x, z]) => !inB(x, z)); if (from < 0 || to - from < 6 || Math.abs(A.y - B.y) > (to - from - 5) * 0.55) continue;
    const cells = [], way = []; line.slice(from, to + 1).forEach(([x, z], q, l) => { const t = Math.max(0, Math.min(1, (q - 2) / (l.length - 5))), y = Math.round(A.y + (B.y - A.y) * t); way.push([Math.round(x), y, Math.round(z)]); tube(cells, x, y, z, 3); });
    const inside = (key) => { const [x, , z] = unk(key); return Math.hypot(x - A.x, z - A.z) < A.a + 2.5 || Math.hypot(x - B.x, z - B.z) < B.a + 2.5; }; if (!clear(cells.filter((q) => !inside(q)))) continue;
    if (cells.some((q) => { const [x, y, z] = unk(q); return floor.has(q) && inside(q) && y < Math.min(A.y, B.y) + 0 * x * z; })) continue;
    keep(cells); roads.push({ kind: "link", k: A.k, to: B.k, line: way }); links++;
  }
  // the queen's chamber: the very bottom, big (the queen is 3.4 blocks long, eggs go on the floor around her)
  room(sp.cells, "queen", 11, 8, 8);

  yield;
  for (const key of air) floor.delete(key);
  for (const [key, t] of decor) if (!air.has(key) && !floor.has(key) && t !== "minecraft:shroomlight") decor.delete(key);   // a stair hole in a floor stays open
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity, ya = Infinity, yb = -Infinity;
  for (const key of air) { const [x, y, z] = unk(key); x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); ya = Math.min(ya, y); yb = Math.max(yb, y); }
  return { air, floor, rooms, decor, mouths, roads, links, groundAt, spiral: sp, queenY: Fq, ground: y0, box: [x0, ya, z0, x1, yb, z1], seed };
}

// The plan of a nest that stands already, from its record alone: the lie of the land then is only needed where a mouth came out, and the record knows that.
// null when it does not come out the same (dug by an older version of planNest): then nobody may trust it.
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
export function planFrom(rec) { const work = planSteps(rec); for (;;) { const step = work.next(); if (step.done) return step.value; } }
export function* planSteps(rec) {
  const out = new Map((rec.mouths ?? []).map((m) => [m.x + "," + m.z, m.y]));
  const plan = yield* nestSteps(rec.x, rec.y, rec.z, rec.queenY > QUEEN_Y ? rec.queenY - 6 : -64, seedAt(rec.x, rec.z), (x, z) => out.get(x + "," + z) ?? Infinity);
  return plan && same(plan.box, rec.box) && same(plan.rooms, rec.rooms) && same(plan.mouths, rec.mouths) ? plan : null;
}

// ---------- check the plan against the world: built blocks in the way, liquids / falling blocks to seal ----------
// Runs as a job (yields), calls done(result). `dim.getBlock` returning undefined = unloaded chunk.
export function scanPlan(dim, plan, done) {
  system.runJob((function* () {
    const res = { destroyed: new Map(), touching: new Map(), shell: [], unloaded: 0, keyHit: false };
    const bump = (m, id) => m.set(id, (m.get(id) || 0) + 1);
    const seen = new Set();
    let n = 0;
    try {
      const cells = [...plan.air, ...plan.floor];
      for (const key of cells) {
        const [x, y, z] = unk(key);
        let b; try { b = dim.getBlock({ x, y, z }); } catch { b = undefined; }
        if (!b) { res.unloaded++; continue; }
        const id = short(b.typeId);
        if (!NATURAL.test(id)) { bump(res.destroyed, id); if (KEYBLOCK.test(id)) res.keyHit = true; }
        for (const [dx, dy, dz] of NB) {
          const nx = x + dx, ny = y + dy, nz = z + dz, nk = k3(nx, ny, nz);
          if (plan.air.has(nk) || plan.floor.has(nk) || seen.has(nk)) continue;
          seen.add(nk);
          let nb; try { nb = dim.getBlock({ x: nx, y: ny, z: nz }); } catch { nb = undefined; }
          if (!nb) continue;
          const nid = short(nb.typeId);
          if (nid === "bedrock") continue;
          if (!NATURAL.test(nid)) { bump(res.touching, nid); if (KEYBLOCK.test(nid)) res.keyHit = true; }   // a structure block the wall replaces
          if (ny < plan.groundAt(nx, nz) && !WALL_OK.test(nid)) res.shell.push(nk);     // stone, ore, cave air, water, lava, structures...: all become dirt
        }
        if (++n % 1200 === 0) yield;
      }
    } catch (e) { warnOnce("anthill-scan", e); }
    done(res);
  })());
}
const total = (m) => { let s = 0; for (const v of m.values()) s += v; return s; };
const top3 = (m) => [...m.entries()].sort((a, b) => b[1] - a[1]).slice(0, 3).map(([id, n]) => `${id.replace(/_/g, " ")} x${n}`).join(", ");
export const needsWarning = (scan) => total(scan.destroyed) >= WARN_BUILT || total(scan.touching) >= WARN_TOUCH || scan.keyHit;

// ---------- carving ----------
// Wall block by position: mostly dirt, some coarse dirt and a little rooted dirt (all dirt, so the nest reads as one).
const wallBlock = (key) => { const [x, y, z] = unk(key); const h = (((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) >>> 0) % 100; return h < 62 ? "minecraft:dirt" : h < 92 ? "minecraft:coarse_dirt" : "minecraft:dirt_with_roots"; };   // the game's name; "rooted_dirt" is Java's and was never set

function carve(dim, plan, scan, onDone) {
  system.runJob((function* () {
    let skipped = 0;
    const set = (key, type) => {
      const [x, y, z] = unk(key);
      try {
        const b = dim.getBlock({ x, y, z });
        if (!b) { skipped++; return; }
        const id = b.typeId;
        if (id === "minecraft:bedrock" || id === type) return;
        b.setType(type);
      } catch { skipped++; }
    };
    try {
      let i = 0;
      const tick = () => { if (++i % 220 === 0) return true; return false; };
      for (const key of scan.shell) { set(key, wallBlock(key)); if (tick()) yield; }
      for (const key of plan.floor) { set(key, "minecraft:coarse_dirt"); if (tick()) yield; }
      for (const key of plan.air) {
        set(key, "minecraft:air");
        if (tick()) yield;
      }
      for (const [key, type] of plan.decor) { set(key, type); if (tick()) yield; }
      for (const r of plan.rooms) if (r.chest) loot(dim, r.chest);
      for (const m of plan.mouths) rim(dim, m);
    } catch (e) { warnOnce("anthill-carve", e); }
    onDone(skipped);
  })());
}

// what the soldiers have dragged in over the years
const STOLEN = [["minecraft:wheat", 9], ["minecraft:beetroot_seeds", 6], ["minecraft:apple", 5], ["minecraft:honeycomb", 4], ["minecraft:gold_nugget", 11], ["minecraft:bone", 7], ["minecraft:leather", 4], ["minecraft:iron_nugget", 13], ["minecraft:emerald", 2], ["minecraft:name_tag", 1], ["minecraft:golden_carrot", 3], ["qol:pheromone", 1]];
function loot(dim, [x, y, z]) {
  try { const inv = dim.getBlock({ x, y, z })?.getComponent?.("minecraft:inventory")?.container; if (!inv) return; for (const [id, n] of STOLEN) if (Math.random() < 0.55) inv.setItem(Math.floor(Math.random() * inv.size), new ItemStack(id, 1 + Math.floor(Math.random() * n))); } catch (e) { warnOnce("anthill-loot", e); }
}
// thrown-out soil round an extra mouth, open on the side it looks to
function rim(dim, m) {
  for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) {
    const d = Math.hypot(a, b), ahead = a * m.dx + b * m.dz, side = Math.abs(a * m.dz) + Math.abs(b * m.dx); if (d < 2 || d > 3.5 || (ahead > 0 && side <= 1) || (ahead < 0 && side <= 1)) continue;
    const y = surf(dim, m.x + a, m.z + b, m.y, 3, 4); if (y === undefined) continue; for (let h = 0; h < (d < 2.9 ? 2 : 1); h++) { try { const c = dim.getBlock({ x: m.x + a, y: y + h, z: m.z + b }); if (c && (c.isAir ?? /air$/.test(c.typeId))) c.setType(wallBlock(k3(m.x + a, y + h, m.z + b))); } catch { /* not loaded */ } }
  }
}

// ---------- records (world property) ----------
function records() { try { const raw = world.getDynamicProperty(KEY); const r = typeof raw === "string" ? JSON.parse(raw) : []; return Array.isArray(r) ? r : []; } catch { return []; } }
function saveRecord(rec) {
  try {
    const list = records(); list.push(rec); while (list.length > MAX_RECORDS) list.shift();
    world.setDynamicProperty(KEY, JSON.stringify(list));
  } catch (e) { warnOnce("anthill-save", e); }
}
let known = [], knownRaw;
/** All records, for those who ask often: parsed again only when they changed. Not to be written to. */
export function nestRecords() { let raw; try { raw = world.getDynamicProperty(KEY); } catch { return known; } if (raw !== knownRaw) { known = records(); knownRaw = raw; } return known; }
export const recordAt = (dimId, x, y, z) => records().find((r) => r.dim === dimId && r.x === x && r.y === y && r.z === z) || null;

// ---------- digging a nest ----------
let populator = null;
export const registerPopulator = (fn) => { populator = fn; };   // ants.js fills a freshly dug nest with cells and ants
const busy = new Set();
// Dig the nest whose way in is at `loc` and fill it. done("done" | "unloaded" (try again later) | "built" (something built in the way) | "shallow" | "busy")
export function digNest(dim, loc, done = () => {}) {
  const lk = `${dim.id}|${loc.x},${loc.y},${loc.z}`;
  if (busy.has(lk)) return done("busy");
  if (recordAt(dim.id, loc.x, loc.y, loc.z)) return done("done");
  let minY = -64; try { minY = dim.heightRange.min; } catch {}
  const seen = new Map(), groundAt = (x, z) => { const k = x + "," + z; if (!seen.has(k)) seen.set(k, Math.hypot(x - loc.x, z - loc.z) < 11 ? loc.y : surf(dim, x, z, loc.y) ?? loc.y); return seen.get(k); };
  const plan = planNest(loc.x, loc.y, loc.z, minY, seedAt(loc.x, loc.z), groundAt);
  if (!plan) return done("shallow");
  // cheap look first: with part of the area not loaded there is no point reading eleven thousand blocks
  const [x0, y0, z0, x1, y1, z1] = plan.box;
  for (const x of [x0, x1]) for (const z of [z0, z1]) for (const y of [y0, y1]) { let b; try { b = dim.getBlock({ x, y, z }); } catch { b = undefined; } if (!b) return done("unloaded"); }
  busy.add(lk);
  const finish = (r) => { busy.delete(lk); done(r); };
  scanPlan(dim, plan, (scan) => {
    try {
      if (scan.unloaded > 0) return finish("unloaded");
      if (needsWarning(scan)) return finish("built");
      carve(dim, plan, scan, () => {
        saveRecord({ id: lk, dim: dim.id, x: loc.x, y: loc.y, z: loc.z, depth: plan.spiral.steps, box: plan.box, spiral: plan.spiral, rooms: plan.rooms, mouths: plan.mouths, queenY: plan.queenY, c: 1 });   // c: it has crumbs and a larder (2026-12-31); older records lack it and nothing changes for them
        try { populator?.(dim, plan); } catch (e) { warnOnce("anthill-populate", e); }
        finish("done");
      });
    } catch (e) { warnOnce("anthill-flow", e); finish("unloaded"); }
  });
}

// A spot 20-30 blocks from the player on open natural ground (where a raid comes from).
export function raidSpot(player) {
  const dim = player.dimension, l = player.location;
  for (let t = 0; t < 14; t++) {
    const ang = Math.random() * Math.PI * 2, dist = 20 + Math.random() * 10;
    const x = Math.floor(l.x + Math.cos(ang) * dist), z = Math.floor(l.z + Math.sin(ang) * dist);
    let top; try { top = dim.getTopmostBlock({ x, z }); } catch { top = undefined; }
    if (top && SURFACE.test(short(top.typeId))) return { x, y: top.y + 1, z };
  }
  return null;
}
