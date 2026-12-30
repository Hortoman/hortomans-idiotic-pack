import { system, world } from "@minecraft/server";
import { getCfg } from "./config.js";
import { deathFresh } from "./map.js";
import { getDeath, isPassThrough, warnOnce } from "./util.js";

// Death trail (1.9.7). After you respawn, particles lead along the shortest WALKABLE path through open air from where you
// stand to where you died, so nothing has to be dug. It stays on until you get there, or the death is a day old.
//
// A step is: walk to a neighbouring cell (8 directions, corners must be open), hop up one block (with headroom), or
// drop down up to 3 blocks. A cell is open when its feet and head blocks are air or something you walk through (plants,
// torches, rails...); you need solid ground under it. Water and lava are never entered. It is an A* search over blocks
// that are already loaded, run in small slices so the game does not stall. If the whole way is not found (not loaded yet,
// walled in, too far) the trail leads to the closest point it reached and is searched again as you move; if there is no
// progress at all, a short straight line of particles points toward the spot.
const MAX_NODES = 6000;      // expansions per search
const SLICE = 120;           // expansions per tick budget slice
const REPLAN_TICKS = 100;    // search again every 5 s while walking
const SHOW_TICKS = 8;
const AHEAD = 44;            // path cells shown ahead of you (every 2nd one gets a particle)
const PARTICLE = "qol:idiot_trail"; // the idiot face, defined in QoL_RP/particles

const SOFT = /^(short_grass|tall_grass|grass|tallgrass|fern|large_fern|double_plant|[a-z_]*flower|dandelion|poppy|blue_orchid|allium|azure_bluet|[a-z]+_tulip|oxeye_daisy|cornflower|lily_of_the_valley|wither_rose|torchflower|pitcher_plant|[a-z_]*sapling|deadbush|dead_bush|vine|snow_layer|sweet_berry_bush|hanging_roots|[a-z_]*mushroom|crimson_roots|warped_roots|nether_sprouts|glow_lichen)$/;
const DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
const state = new Map(); // playerId -> { key, reached, path, i, planned, job, cancel, noted }

// playerId -> the `at` of the latest death when the player last (re)spawned or joined. The trail only runs for a death that the
// player has respawned after (1.9.15): until the respawn the dead player stands on the death spot, which used to end the trail.
const spawned = new Map();
export function initTrail() {
  world.afterEvents.playerSpawn.subscribe((e) => {
    try { spawned.set(e.player.id, getDeath(e.player)?.at ?? null); } catch (err) { warnOnce("trail-spawn", err); }
  });
}

export function trailForget(id) { const s = state.get(id); if (s) s.cancel = true; state.delete(id); spawned.delete(id); }

function probe(dim) {
  let minY = -64, maxY = 320;
  try { minY = dim.heightRange.min; maxY = dim.heightRange.max; } catch {}
  const cache = new Map();
  // 0 blocked / unknown / liquid, 1 open (walk through), 2 solid
  return (x, y, z) => {
    if (y < minY || y >= maxY) return 0;
    const k = `${x},${y},${z}`;
    let v = cache.get(k);
    if (v === undefined) {
      v = 0;
      try {
        const b = dim.getBlock({ x, y, z });
        if (b && !b.isLiquid) {
          const id = b.typeId.replace("minecraft:", "");
          if (b.isAir || isPassThrough(id) || SOFT.test(id)) v = 1;
          else if (b.isSolid ?? true) v = 2;
        }
      } catch {}
      cache.set(k, v);
    }
    return v;
  };
}

class Heap {
  constructor() { this.a = []; }
  get size() { return this.a.length; }
  push(f, id) {
    const a = this.a; a.push([f, id]);
    let i = a.length - 1;
    while (i > 0) { const p = (i - 1) >> 1; if (a[p][0] <= a[i][0]) break; [a[p], a[i]] = [a[i], a[p]]; i = p; }
  }
  pop() {
    const a = this.a, top = a[0], last = a.pop();
    if (a.length) {
      a[0] = last;
      let i = 0;
      for (;;) {
        const l = 2 * i + 1, r = l + 1; let m = i;
        if (l < a.length && a[l][0] < a[m][0]) m = l;
        if (r < a.length && a[r][0] < a[m][0]) m = r;
        if (m === i) break;
        [a[m], a[i]] = [a[i], a[m]]; i = m;
      }
    }
    return top;
  }
}

// The search, as a generator so it can be run in slices. Returns { path, complete }.
export function* searchPath(dim, start, goal, token = {}) {
  const info = probe(dim);
  const open2 = (x, y, z) => info(x, y, z) === 1 && info(x, y + 1, z) === 1;
  const ground = (x, y, z) => info(x, y - 1, z) === 2;
  const h = (x, y, z) => {
    const dx = Math.abs(x - goal.x), dz = Math.abs(z - goal.z), dy = Math.abs(y - goal.y);
    return 1.1 * (Math.max(dx, dz) + 0.414 * Math.min(dx, dz) + 0.5 * dy);
  };
  const atGoal = (x, y, z) => { const dx = x - goal.x, dz = z - goal.z; return dx * dx + dz * dz <= 4 && Math.abs(y - goal.y) <= 3; };
  const id = (x, y, z) => `${x},${y},${z}`;
  const nodes = new Map();
  const heap = new Heap();
  const s0 = { x: start.x, y: start.y, z: start.z, g: 0, parent: null, closed: false };
  nodes.set(id(s0.x, s0.y, s0.z), s0);
  heap.push(h(s0.x, s0.y, s0.z), id(s0.x, s0.y, s0.z));
  let best = s0, bestH = h(s0.x, s0.y, s0.z), n = 0;
  const build = (nd) => { const p = []; for (let c = nd; c; c = c.parent) p.push([c.x, c.y, c.z]); return p.reverse(); };
  const relax = (cur, x, y, z, cost) => {
    const k = id(x, y, z);
    const g = cur.g + cost;
    let nd = nodes.get(k);
    if (nd && nd.g <= g) return;
    if (!nd) { nd = { x, y, z, g, parent: cur, closed: false }; nodes.set(k, nd); }
    else { nd.g = g; nd.parent = cur; nd.closed = false; }
    heap.push(g + h(x, y, z), k);
  };
  while (heap.size && n < MAX_NODES) {
    const [, k] = heap.pop();
    const cur = nodes.get(k);
    if (!cur || cur.closed) continue;
    cur.closed = true;
    n++;
    if (token.cancel) return { path: [], complete: false };
    if (atGoal(cur.x, cur.y, cur.z)) return { path: build(cur), complete: true };
    const hv = h(cur.x, cur.y, cur.z);
    if (hv < bestH) { bestH = hv; best = cur; }
    const { x, y, z } = cur;
    for (const [dx, dz] of DIRS) {
      const diag = dx !== 0 && dz !== 0;
      if (diag && !(open2(x + dx, y, z) && open2(x, y, z + dz))) continue;
      const c = diag ? 1.414 : 1, nx = x + dx, nz = z + dz;
      if (open2(nx, y, nz)) {
        if (ground(nx, y, nz)) { relax(cur, nx, y, nz, c); continue; }
        for (let d = 1; d <= 3; d++) { // drop up to 3 blocks
          const ny = y - d;
          if (!open2(nx, ny, nz)) break;
          if (ground(nx, ny, nz)) { relax(cur, nx, ny, nz, c + 0.5 * d); break; }
        }
      } else if (!diag && info(nx, y, nz) === 2 && info(x, y + 2, z) === 1 && open2(nx, y + 1, nz)) {
        relax(cur, nx, y + 1, nz, c + 0.5); // hop up one block
      }
    }
    if (n % SLICE === 0) yield;
  }
  return { path: build(best), complete: false };
}

const key = (d) => `${d.x},${d.y},${d.z},${d.at}`;

function plan(player, st, goal) {
  const l = player.location;
  const start = { x: Math.floor(l.x), y: Math.floor(l.y), z: Math.floor(l.z) };
  const dim = player.dimension;
  const token = st;
  st.cancel = false;
  const gen = searchPath(dim, start, goal, token);
  st.job = true;
  const run = function* () {
    try {
      let r;
      for (;;) { r = gen.next(); if (r.done) break; yield; }
      st.path = r.value.path; st.complete = r.value.complete; st.i = 0; st.planned = system.currentTick;
    } catch (e) { warnOnce("trail-search", e); st.path = []; st.planned = system.currentTick; }
    st.job = false;
  };
  system.runJob(run());
}

// A path outlives the chunks it was searched in, and the straight line ignores the build limits: a particle in either place throws.
function puffer(player) {
  const dim = player.dimension, { min, max } = dim.heightRange ?? { min: -64, max: 320 };
  let cx, cz, loaded = false;
  return (x, y, z) => {
    if (y < min || y >= max) return;
    const at = { x, y, z }, nx = Math.floor(x / 16), nz = Math.floor(z / 16);
    if (nx !== cx || nz !== cz) { cx = nx; cz = nz; loaded = dim.isChunkLoaded?.(at) ?? true; }
    if (!loaded) return;
    try { player.spawnParticle(PARTICLE, at); } catch (e) { warnOnce("trail-particle", e); }
  };
}

export function trailTick(player, tick) {
  if (tick % SHOW_TICKS !== 0) return;
  const cfg = getCfg(player);
  const d = getDeath(player);
  if (cfg.deathTrail === false || !d || !deathFresh(d) || d.dim !== player.dimension.id) { const s = state.get(player.id); if (s) { s.cancel = true; state.delete(player.id); } return; }
  // 1.9.14: a dead player stands ON the death spot until they respawn, which used to count as "reached" at once, so the trail
  // never showed after respawning. Dead = no health left: do nothing until the respawn.
  try { const hp = player.getComponent("minecraft:health")?.currentValue; if (hp !== undefined && hp <= 0) return; } catch {}
  if (spawned.has(player.id) && spawned.get(player.id) !== d.at) return; // not respawned since this death yet
  let st = state.get(player.id);
  if (!st || st.key !== key(d)) {
    if (st) st.cancel = true;
    // "Reached" is saved (qol:trailDone = the death it was reached for), so rejoining the world does not start the trail again.
    let done = false;
    try { done = player.getDynamicProperty("qol:trailDone") === key(d); } catch {}
    st = { key: key(d), reached: done, path: null, i: 0, planned: -1e9, job: false, cancel: false, complete: false };
    state.set(player.id, st);
  }
  if (st.reached) return;
  const l = player.location;
  const hx = l.x - (d.x + 0.5), hz = l.z - (d.z + 0.5);
  if (hx * hx + hz * hz <= 9 && Math.abs(l.y - d.y) <= 4) {
    st.reached = true; st.cancel = true;
    try { player.setDynamicProperty("qol:trailDone", st.key); } catch {}
    try { player.onScreenDisplay.setActionBar("§aYou reached the spot where you died"); } catch {}
    return;
  }
  // Search again every 5 s, or at once when you leave the path.
  let off = false;
  if (st.path && st.path.length > 1) {
    let m = 1e9;
    for (let k = Math.max(0, st.i - 2); k < Math.min(st.path.length, st.i + 14); k++) {
      const p = st.path[k]; const dx = l.x - (p[0] + 0.5), dz = l.z - (p[2] + 0.5), dy = l.y - p[1];
      m = Math.min(m, dx * dx + dz * dz + dy * dy);
    }
    off = m > 36;
  }
  if (!st.job && (!st.path || off || tick - st.planned > REPLAN_TICKS)) plan(player, st, { x: d.x, y: d.y, z: d.z });
  if (!st.path) return;
  const puff = puffer(player);
  if (st.path.length > 1) {
    // nearest path cell at or after the last one you passed
    let bi = st.i, bm = 1e9;
    for (let k = st.i; k < Math.min(st.path.length, st.i + 30); k++) {
      const p = st.path[k]; const dx = l.x - (p[0] + 0.5), dz = l.z - (p[2] + 0.5), dy = l.y - p[1];
      const m = dx * dx + dz * dz + dy * dy;
      if (m < bm) { bm = m; bi = k; }
    }
    st.i = bi;
    for (let k = st.i + 2; k < Math.min(st.path.length, st.i + AHEAD); k += 2) { const p = st.path[k]; puff(p[0] + 0.5, p[1] + 0.6, p[2] + 0.5); }
  } else {
    // no way found at all: a short straight line toward the spot
    const dx = d.x + 0.5 - l.x, dz = d.z + 0.5 - l.z, len = Math.hypot(dx, dz) || 1;
    for (let t = 3; t <= 18; t += 2) puff(l.x + (dx / len) * t, l.y + 0.6, l.z + (dz / len) * t);
    if (!st.noted) { st.noted = true; try { player.sendMessage("§7No open path to your death spot found yet; the particles point the way."); } catch {} }
  }
}
