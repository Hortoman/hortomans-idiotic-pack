// THE FOUR LANDS OF THE ZOO (S9, his order 2026-12-28): round the central island the ground goes on for ever, one dimension to each quarter:
// north-west Overworld, south-west Nether, north-east Mars, south-east End. A custom dimension can only be empty, so it is filled as you walk:
// Overworld, Nether and End chunks are COPIED from his world (the game generates them far from spawn, we take a structure of them and place it),
// Mars chunks come from our own generator (marsgeo.js). Only mock-tested: that the game generates a ticking area nobody has visited is not proven.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import * as G from "./marsgeo.js";
import { FLOOR, land } from "./zoo_land.js";

export const SIZE = 64;                  // a tile: 4 x 4 chunks, copied in one go
export const AHEAD = 96;                 // how far round a player the ground is made
const MIN_Y = -64, MAX_Y = 319, STRUCT = "qol:zoo_chunk", KEY = "qol:zoo_land_", DY_KEY = "qol:zoo_over_dy";
const SRC_AREA = "qolzoosrc", DST_AREA = "qolzooland", CMDS = 100, MARS_SOUTH = 400;
// where each quarter's ground is taken from: zoo position + offset (whole tiles), source heights y0..y1 and how far they are moved up
export const QUARTERS = {
  overworld: { name: "Overworld", dim: "overworld", dx: -48000, dz: -48000, y0: -64, y1: 255 },
  nether: { name: "Nether", dim: "nether", dx: -8000, dz: 8000, y0: 5, y1: 62, dy: 32 },        // cut below the roof; the lava sea meets the floor
  mars: { name: "Mars" },
  end: { name: "End", dim: "the_end", dx: 1024, dz: 1024, y0: 0, y1: 127, dy: 0 },            // out among the outer islands
};
export const quarterAt = (x, z) => (x < 0 ? (z < 0 ? "overworld" : "nether") : z < 0 ? "mars" : "end");

const done = new Map();                  // region key -> 256 characters, one per tile
const region = (tx, tz) => {
  const k = KEY + (tx >> 4) + "_" + (tz >> 4);
  if (!done.has(k)) { let s; try { s = world.getDynamicProperty(k); } catch {} done.set(k, typeof s === "string" && s.length === 256 ? s.split("") : new Array(256).fill("0")); }
  return { k, bits: done.get(k), i: (tz & 15) * 16 + (tx & 15) };
};
export const isDone = (tx, tz) => { const r = region(tx, tz); return r.bits[r.i] === "1"; };
const setDone = (tx, tz) => { const r = region(tx, tz); r.bits[r.i] = "1"; world.setDynamicProperty(r.k, r.bits.join("")); };

/** After the museum is rebuilt: ground that an arm no longer covers was left open, so those tiles are made again. */
export function forget(rects) {
  for (const r of rects) for (let tx = Math.floor(r.x0 / SIZE); tx <= Math.floor(r.x1 / SIZE); tx++)
    for (let tz = Math.floor(r.z0 / SIZE); tz <= Math.floor(r.z1 / SIZE); tz++) {
      const g = region(tx, tz);
      if (g.bits[g.i] === "1") { g.bits[g.i] = "0"; world.setDynamicProperty(g.k, g.bits.join("")); }
    }
}
/** The chunks [x, z] of a tile that are open ground: not the central island, not under a museum wing. */
export function openChunks(tx, tz, p) {
  const out = [], taken = land(p);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
    const x = tx * SIZE + i * 16, z = tz * SIZE + j * 16;
    if (!taken.some((r) => x <= r.x1 && x + 15 >= r.x0 && z <= r.z1 && z + 15 >= r.z0)) out.push([x, z]);
  }
  return out;
}
/** Tiles round these positions still to be made, nearest first. */
export function wanted(spots, p) {
  const out = new Map();
  for (const s of spots) {
    for (let tx = Math.floor((s.x - AHEAD) / SIZE); tx <= Math.floor((s.x + AHEAD) / SIZE); tx++)
      for (let tz = Math.floor((s.z - AHEAD) / SIZE); tz <= Math.floor((s.z + AHEAD) / SIZE); tz++) {
        if (isDone(tx, tz) || !openChunks(tx, tz, p).length) continue;
        const d = Math.hypot(tx * SIZE + SIZE / 2 - s.x, tz * SIZE + SIZE / 2 - s.z), k = tx + "," + tz;
        if (!(out.get(k)?.d <= d)) out.set(k, { tx, tz, d, q: quarterAt(tx * SIZE, tz * SIZE) });
      }
  }
  return [...out.values()].sort((a, b) => a.d - b.d);
}

/** Mars fills for the zoo chunk at x, z: the map 400 blocks south of the landing field (higher, with the canyon in reach), set down so that its ground meets the island. */
export function marsFills(x, z) {
  const sx = Math.floor(G.LANDING.x / 16) * 16, sz = Math.floor((G.LANDING.z + MARS_SOUTH) / 16) * 16, dy = FLOOR - G.heightIn(G.LANDING.mx + 64, G.LANDING.mz + MARS_SOUTH - 64);
  const c = G.chunkBoxes((sx + x) / 16, (sz + z) / 16, () => []);
  if (!c) return [];
  return c.boxes.map((b) => [b[0] - sx, Math.max(MIN_Y, b[1] + dy), b[2] - sz, b[3] - sx, Math.min(MAX_Y, b[4] + dy), b[5] - sz, b[6]]).filter((b) => b[1] <= b[4]);
}

const run = (dim, c) => { try { dim.runCommand(c); } catch (e) { warnOnce("zoo-land", e); } };
const drop = (dim, name) => { try { dim.runCommand(`tickingarea remove ${name}`); } catch {} };
const blockAt = (dim, x, z) => { try { return !!dim.getBlock({ x, y: FLOOR, z }); } catch { return false; } };
function whenLoaded(checks, then, fail, tries = 0) {
  if (checks.every(([d, x, z]) => blockAt(d, x, z))) then();
  else if (tries > 240) fail("a part did not load");
  else system.runTimeout(() => whenLoaded(checks, then, fail, tries + 1), 5);
}
/** How far the Overworld is moved so that its ground at the source meets the island floor. Measured once, then kept. */
function overworldShift(src, x, z) {
  let dy = world.getDynamicProperty(DY_KEY);
  if (typeof dy === "number") return dy;
  const top = src.getTopmostBlock({ x, z });
  dy = top ? Math.max(-48, Math.min(48, FLOOR - top.location.y)) : 0;
  world.setDynamicProperty(DY_KEY, dy);
  return dy;
}

/** Walls just outside a Nether tile on every side where nothing is made yet, up to the lava sea, so its lava cannot run off into the void.
 *  The neighbour, when it is copied, replaces its wall. */
export function rim(tx, tz) {
  const x = tx * SIZE, z = tz * SIZE, q = QUARTERS.nether, y0 = q.y0 + q.dy, y1 = FLOOR - 1, out = [];
  if (!isDone(tx - 1, tz)) out.push([x - 1, y0, z, x - 1, y1, z + SIZE - 1]);
  if (!isDone(tx + 1, tz)) out.push([x + SIZE, y0, z, x + SIZE, y1, z + SIZE - 1]);
  if (!isDone(tx, tz - 1)) out.push([x, y0, z - 1, x + SIZE - 1, y1, z - 1]);
  if (!isDone(tx, tz + 1)) out.push([x, y0, z + SIZE, x + SIZE - 1, y1, z + SIZE]);
  return out;
}

let job;                                 // the one tile being made: { tx, tz }
let held = false;
/** The performance hall stops the making of ground during a test, and waits for the tile in hand: its work would count as the animals'. */
export const holdTerrain = (on) => { held = on; };
export const terrainBusy = () => !!job;
function* copyChunk(zoo, src, q, x, z, dy) {
  const sm = world.structureManager, lo = Math.max(q.y0, MIN_Y - dy), hi = Math.min(q.y1, MAX_Y - dy);
  try { sm.delete(STRUCT); } catch {}
  sm.createFromWorld(STRUCT, src, { x: x + q.dx, y: lo, z: z + q.dz }, { x: x + q.dx + 15, y: hi, z: z + q.dz + 15 }, { includeEntities: false, saveMode: "Memory" });
  sm.place(STRUCT, zoo, { x, y: lo + dy, z });
  sm.delete(STRUCT);
  yield;
}
function make(zoo, t, p) {
  const q = QUARTERS[t.q], x = t.tx * SIZE, z = t.tz * SIZE, chunks = openChunks(t.tx, t.tz, p);
  job = t;
  const end = () => { drop(zoo, DST_AREA); if (src) drop(src, SRC_AREA); job = undefined; };
  const fail = (e) => { end(); warnOnce("zoo-land-" + t.q, e); };
  let src;
  try {
    if (q.dim) src = world.getDimension(q.dim);
    drop(zoo, DST_AREA);
    run(zoo, `tickingarea add ${x - 16} 0 ${z - 16} ${x + SIZE + 15} 0 ${z + SIZE + 15} ${DST_AREA}`);      // one chunk wider, for the rim
    const checks = chunks.map(([a, b]) => [zoo, a, b]);
    if (src) {
      drop(src, SRC_AREA);       // one chunk wider all round, so that trees and the like are finished at the edges
      run(src, `tickingarea add ${x + q.dx - 16} 0 ${z + q.dz - 16} ${x + q.dx + SIZE + 15} 0 ${z + q.dz + SIZE + 15} ${SRC_AREA}`);
      checks.push(...chunks.map(([a, b]) => [src, a + q.dx, b + q.dz]));
    }
    whenLoaded(checks, () => system.runTimeout(() => {
      system.runJob((function* () {
        try {
          const dy = t.q === "overworld" ? overworldShift(src, x + q.dx + SIZE / 2, z + q.dz + SIZE / 2) : q.dy;
          for (const [a, b] of chunks) {
            if (src) { yield* copyChunk(zoo, src, q, a, b, dy); continue; }
            let n = 0;
            for (const f of marsFills(a, b)) { run(zoo, `fill ${f.join(" ")}`); if (++n % CMDS === 0) yield; }
            yield;
          }
          setDone(t.tx, t.tz);
          if (t.q === "nether") for (const f of rim(t.tx, t.tz)) run(zoo, `fill ${f.join(" ")} nether_brick`);
          end();
        } catch (e) { fail(e); }
      })());
    }, src ? 60 : 2), fail);
  } catch (e) { fail(e); }
}

const safe = new Map();                  // player id -> the last place he stood on ground that exists
/** Called while somebody is in the zoo: makes the next tile, and keeps players off ground that is not there yet. */
export function terrainTick(zoo, players, p) {
  for (const pl of players) {
    const l = pl.location, x = Math.floor(l.x), z = Math.floor(l.z), tx = Math.floor(x / SIZE), tz = Math.floor(z / SIZE);
    const missing = !isDone(tx, tz) && openChunks(tx, tz, p).some(([a, b]) => x >= a && x < a + 16 && z >= b && z < b + 16);
    if (!missing) { safe.set(pl.id, { x: l.x, y: l.y, z: l.z }); continue; }
    try {
      pl.addEffect("slow_falling", 100, { showParticles: false });
      pl.onScreenDisplay.setActionBar(`§7The ${QUARTERS[quarterAt(x, z)].name} is still arriving...`);
      const back = safe.get(pl.id);
      if (back) pl.teleport(back, { dimension: zoo });
    } catch (e) { warnOnce("zoo-land-hold", e); }
  }
  if (job || held) return;
  const next = wanted(players.map((pl) => pl.location), p)[0];
  if (next) make(zoo, next, p);
}
export function terrainReset() { done.clear(); safe.clear(); job = undefined; held = false; }   // test hook
