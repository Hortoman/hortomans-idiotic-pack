// FOR CLAUDE (any instance): read ../HANDOFF.md before changing anything here, run ../handoff_check.py, and update both before handing the files back.
// ANTHILL. No entrance block since 2.35.0 (his order, 2026-12-27): a mound of loose earth with a stair going down under it, and the nest dug by
// itself (nests.js). The nest is a thin spiral from a real nest cast: larva rooms above, the queen's chamber at the bottom (y 0), lined with dirt.
// It is never dug through anything built: then the mound stays empty.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";

const KEY = "qol:anthills";
const RING = 4;            // spiral = the boundary of a (2R+1)^2 square: 32 path cells per turn
const MIN_DEPTH = 36;      // spiral steps needed (the entrance must be at least this far above the queen's chamber)
const QUEEN_Y = 0;         // the queen's floor: where the deepslate starts (never above the bottom bedrock layers)
const MAX_RECORDS = 12;
const WARN_BUILT = 3;      // built blocks that would be destroyed before we warn (a lone torch does not count)
const WARN_TOUCH = 8;      // built blocks the dirt walls would replace (outside the nest itself)

// ---------- what counts as natural (everything else is "built") ----------
const NATURAL = /^(air|cave_air|void_air|stone|granite|diorite|andesite|deepslate|tuff|calcite|dripstone_block|pointed_dripstone|amethyst_block|amethyst_cluster|budding_amethyst|(small|medium|large)_amethyst_bud|smooth_basalt|basalt|bedrock|dirt|grass_block|podzol|mycelium|coarse_dirt|rooted_dirt|mud|packed_mud|clay|gravel|sand|red_sand|sandstone|red_sandstone|terracotta|[a-z_]+_terracotta|snow|snow_layer|powder_snow|ice|packed_ice|blue_ice|water|flowing_water|lava|flowing_lava|[a-z_]+_ore|moss_block|moss_carpet|glow_lichen|[a-z_]*vine[a-z_]*|spore_blossom|[a-z_]*azalea[a-z_]*|[a-z_]*dripleaf[a-z_]*|hanging_roots|[a-z_]+_roots|[a-z_]+_leaves|[a-z_]+_log|[a-z_]+_wood|short_grass|tallgrass|fern|large_fern|double_plant|[a-z_]*flower|poppy|dandelion|[a-z_]*tulip|[a-z_]*orchid|allium|azure_bluet|oxeye_daisy|cornflower|lily_of_the_valley|wither_rose|lilac|rose_bush|peony|sunflower|brown_mushroom|red_mushroom|[a-z_]*mushroom_block|mushroom_stem|sugar_cane|cactus|bamboo[a-z_]*|dead_bush|seagrass|kelp|sweet_berry_bush|sea_pickle|[a-z_]+_sapling|pumpkin|melon_block|sculk[a-z_]*|obsidian|magma)$/;
const KEYBLOCK = /chest|barrel|spawner|shulker_box|furnace|smoker|crafting_table|(^|_)bed$|beacon|end_portal|enchanting_table|anvil|brewing_stand|vault|trial_spawner|decorated_pot|bookshelf/;
const WALL_OK = /^(dirt|coarse_dirt|rooted_dirt)$/;   // already a nest wall: left alone
const short = (id) => String(id).replace(/^minecraft:/, "");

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

export function planNest(ex, y0, ez, minY, seed) {
  const rnd = mulberry32(seed);
  const dir = rnd() < 0.5 ? 1 : -1;
  const R = RING, ring = ringCells(R, dir), P = ring.length;
  const f0 = y0 - 3;               // feet level of the first shaft cell: directly under the entrance block
  const Fq = Math.max(minY + 6, QUEEN_Y);   // the queen's floor: y 0 in the overworld
  const N = f0 - Fq;               // blocks of descent
  if (N < MIN_DEPTH) return null;
  const cx = ex - ring[0][0], cz = ez - ring[0][1];
  const sp = { ex, ez, cx, cz, dir, R, f0, steps: N, cells: SHAFT + (N - SHAFT + 1) * PER };
  const air = new Set(), floor = new Set(), rooms = [];
  const addAir = (x, y, z) => { if (y >= minY + 5) air.add(k3(x, y, z)); };

  // 1) the way down: a 1-wide shaft, then the 3 x 4 corridor (never above the first shaft cells: the ground stays shut over it)
  for (let k = 0; k <= sp.cells; k++) {
    const [x, y, z] = nestCell(sp, k), w = k < SHAFT ? 0 : WIDE, top = Math.min(y + (k < SHAFT ? 3 : TALL) - 1, y0 - 1);
    for (let ox = -w; ox <= w; ox++) for (let oz = -w; oz <= w; oz++) for (let yy = y; yy <= top; yy++) addAir(x + ox, yy, z + oz);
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

  // larva rooms: the UPPER part of the nest, never closer than 9 levels
  const zoneTop = 10, zoneBot = Math.floor(N * 0.55);
  const n = Math.max(3, Math.min(5, Math.floor((zoneBot - zoneTop) / 10)));
  const gap = (zoneBot - zoneTop) / n;
  let lastD = -99;
  for (let i = 0; i < n; i++) {
    let d = Math.round(zoneTop + gap * i + (rnd() - 0.3) * Math.min(3, gap / 3));
    d = Math.max(lastD + 10, Math.min(zoneBot, d)); lastD = d;
    room(kAt(d), "larva", 7 + Math.floor(rnd() * 2), 5 + Math.floor(rnd() * 2), 4);
  }
  // the queen's chamber: the very bottom, big (the queen is 3.4 blocks long, eggs go on the floor around her)
  room(sp.cells, "queen", 11, 8, 8);

  for (const key of air) floor.delete(key);   // a stair hole in a floor stays open
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity, ya = Infinity, yb = -Infinity;
  for (const key of air) { const [x, y, z] = unk(key); x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); ya = Math.min(ya, y); yb = Math.max(yb, y); }
  return { air, floor, rooms, spiral: sp, queenY: Fq, ground: y0, box: [x0, ya, z0, x1, yb, z1], seed };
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
          if (ny < plan.ground && !WALL_OK.test(nid)) res.shell.push(nk);     // stone, ore, cave air, water, lava, structures...: all become dirt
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
const wallBlock = (key) => { const [x, y, z] = unk(key); const h = (((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) >>> 0) % 100; return h < 62 ? "minecraft:dirt" : h < 92 ? "minecraft:coarse_dirt" : "minecraft:rooted_dirt"; };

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
    } catch (e) { warnOnce("anthill-carve", e); }
    onDone(skipped);
  })());
}

// ---------- records (world property) ----------
function records() { try { const raw = world.getDynamicProperty(KEY); const r = typeof raw === "string" ? JSON.parse(raw) : []; return Array.isArray(r) ? r : []; } catch { return []; } }
function saveRecord(rec) {
  try {
    const list = records(); list.push(rec); while (list.length > MAX_RECORDS) list.shift();
    world.setDynamicProperty(KEY, JSON.stringify(list));
  } catch (e) { warnOnce("anthill-save", e); }
}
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
  const plan = planNest(loc.x, loc.y, loc.z, minY, seedAt(loc.x, loc.z));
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
        saveRecord({ id: lk, dim: dim.id, x: loc.x, y: loc.y, z: loc.z, depth: plan.spiral.steps, box: plan.box, spiral: plan.spiral, rooms: plan.rooms, queenY: plan.queenY });
        try { populator?.(dim, plan); } catch (e) { warnOnce("anthill-populate", e); }
        finish("done");
      });
    } catch (e) { warnOnce("anthill-flow", e); finish("unloaded"); }
  });
}

// ---------- the mound ----------
const SURFACE = /^(grass_block|dirt|podzol|coarse_dirt|rooted_dirt|mycelium|moss_block|mud|sand|red_sand|gravel|clay|stone|andesite|diorite|granite|snow_block|packed_mud|terracotta|[a-z_]+_terracotta)$/;
const SOFT = /^(air|cave_air|void_air|short_grass|tallgrass|tall_grass|fern|large_fern|double_plant|[a-z_]*flower|poppy|dandelion|[a-z_]*tulip|[a-z_]*orchid|allium|azure_bluet|oxeye_daisy|cornflower|lily_of_the_valley|lilac|rose_bush|peony|sunflower|dead_bush|snow_layer|sweet_berry_bush|brown_mushroom|red_mushroom|glow_lichen)$/;

// Leafcutter craters (his pick, 2026-12-27, design/anthills.py 2): a low dome over the stair that starts under (x, y0, z) and comes out toward -z,
// rings of thrown-out soil round shallow holes, and a worn trail with cut leaves leading away from the mouth. Only air, plants and ground change.
export const CRATERS = [[-6, -7], [6, -8], [-7, 1], [6, 2], [0, 6]];
export function buildMound(dim, x, y0, z, rnd = Math.random) {
  const blk = (bx, by, bz) => { try { return dim.getBlock({ x: bx, y: by, z: bz }); } catch { return undefined; } };
  const soft = (b) => !!b && SOFT.test(short(b.typeId));
  if (!soft(blk(x, y0, z))) return null;
  const pick = (list) => "minecraft:" + list[Math.floor(rnd() * list.length)];
  const ground = (bx, bz, type) => { const b = blk(bx, y0 - 1, bz); if (b && SURFACE.test(short(b.typeId)) && soft(blk(bx, y0, bz))) b.setType(type); };
  const pile = (bx, bz, h) => {
    const under = blk(bx, y0 - 1, bz); if (!under || soft(under)) return;   // nothing floats over a drop
    for (let dy = 0; dy < h; dy++) { const b = blk(bx, y0 + dy, bz); if (!soft(b)) return; b.setType(pick(["packed_mud", "packed_mud", "dirt", "coarse_dirt"])); }
  };
  for (let a = -9; a <= 9; a++) for (let b = -9; b <= 9; b++) if (Math.hypot(a, b) < 8.5 + rnd()) ground(x + a, z - 3 + b, pick(["coarse_dirt", "dirt", "packed_mud"]));
  for (const [cx, cz] of CRATERS) for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) {
    const d = Math.hypot(a, b);
    if (d > 1 && d <= 2.6) pile(x + cx + a, z + cz + b, d < 2 ? 2 : 1);
    else if (d <= 1) { const g = blk(x + cx + a, y0 - 1, z + cz + b); if (g && SURFACE.test(short(g.typeId))) g.setType("minecraft:air"); }
  }
  for (let a = -4; a <= 4; a++) for (let b = -4; b <= 4; b++) { const r = Math.hypot(a, b) / 3.8; if (r <= 1) pile(x + a, z - 3 + b, Math.round((1 - r * r) * 3 + rnd() * 0.6)); }
  for (let t = 8; t <= 15; t++) for (const a of [-1, 0]) {
    ground(x + a, z - t, "minecraft:packed_mud");
    const under = blk(x + a, y0 - 1, z - t), b = blk(x + a, y0, z - t);
    if (rnd() < 0.3 && under && SURFACE.test(short(under.typeId)) && soft(b)) b.setType("minecraft:moss_carpet");
  }
  return { x, y: y0, z };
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
