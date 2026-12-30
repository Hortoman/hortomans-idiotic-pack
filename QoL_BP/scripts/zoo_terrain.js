// THE FOUR LANDS OF THE ZOO (S9, his order 2026-12-28): round the central island the ground goes on for ever, one dimension to each quarter:
// north-west Overworld, south-west Nether, north-east Mars, south-east End. A custom dimension can only be empty, so it is filled as you walk:
// Overworld, Nether and End chunks are COPIED from his world (the game generates them far from spawn, we take a structure of them and place it),
// Mars chunks come from our own generator (marsgeo.js). Only mock-tested: that the game generates a ticking area nobody has visited is not proven.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import * as G from "./marsgeo.js";
import { land, FLOOR, HALF } from "./zoo_land.js";
import { townBoxes, hasTown, stock } from "./zoo_mars.js";
import { rank, spotOf, rushing, rushReady, rushJob, rushNeed } from "./rush.js";
import { MARS_AT, MARS_DY, BED, marsAt } from "./zoo_island.js";

export const SIZE = 64;                  // a tile: 4 x 4 chunks, copied in one go
export const AHEAD = 96, RUSH_AHEAD = 256;  // how far round a player the ground is made; while everybody stands still (rush.js)
const MIN_Y = -64, MAX_Y = 319, STRUCT = "qol:zoo_chunk", OLD_KEY = "qol:zoo_land_", KEY = "qol:zoo_land2_", DY_KEY = "qol:zoo_end_dy", SRC_KEY = "qol:zoo_over_src";
const SRC_AREA = "qolzoosrc", DST_AREA = "qolzooland", CMDS = 100;
// ONE BEDROCK, ONE HEIGHT (T40.13, his order 2026-12-30): every land keeps its own terrain, its bedrock lies at -64 and its ground meets the island at 64.
//   Overworld  as it is, not moved. The place it is taken from is looked for once: ground as high as the island all along the edge (SCOUT below).
//   Nether     moved down by 64, so that its bedrock is the island's. A whole Nether is 128 high: its roof would end exactly at the island's floor. "The upper layer of waste netherrack is
//              entirely peeled to reveal the nether lowlands": copied up to CUT, then cut by netherTop(). A scree slope (apron) leads down to it from every border.
//   Mars       starts at a corner of its finite map whose ground is 128 above its bedrock (MARS_AT in zoo_island.js).
//   End        its real middle: the main island with the pillars begins at the corner, the rest is void as in the real one. It has no bedrock; its ground is measured and set level.
const CUT = 100;
export const QUARTERS = {
  overworld: { name: "Overworld", dim: "overworld", dx: -48000, dz: -48000, y0: -64, y1: 255, dy: 0 },
  nether: { name: "Nether", dim: "nether", dx: -8000, dz: 8000, y0: 0, y1: CUT, dy: BED },
  mars: { name: "Mars" },
  end: { name: "End", dim: "the_end", dx: -256, dz: -256, y0: 0, y1: 127, dy: 0 },            // 0 0 of the End, its portal and pillars, lies at 256 256
};
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), sm = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const soft = (x, z, size, s) => G.fbm([x, s * 7, z], 1 / size, 3, s);
/** How high the opened Nether may stand at a place: broad valleys down to the lava sea (-33), hills and stumps of old pillars between. */
export const netherTop = (x, z) => Math.round(-22 + 62 * sm((soft(x, z, 90, 701) - 0.34) / 0.4) + (soft(x, z, 17, 702) - 0.5) * 26);
/** The scree that leads down into it from the island and from its neighbours, whose seas it also holds back. Undefined where it has run out. */
export function apron(x, z) {
  const d = Math.min(Math.max(-HALF - x, z - HALF + 1), z + 1, -x), way = Math.abs(-x - 1 - z) <= 3 && x < -HALF, w = way ? 0 : Math.min(1, d / 14), h = FLOOR + 1 - d * 0.82 + (soft(x, z, 24, 703) - 0.5) * 34 * w + (soft(x, z, 7, 704) - 0.5) * 6 * w;
  return h < -40 ? undefined : { h: Math.min(FLOOR, Math.round(h)), way, d };
}
export const quarterAt = (x, z) => (x < 0 ? (z < 0 ? "overworld" : "nether") : z < 0 ? "mars" : "end");

const done = new Map();                  // region key -> 256 characters, one per tile
const region = (tx, tz) => {
  const k = KEY + (tx >> 4) + "_" + (tz >> 4);
  if (!done.has(k)) { let s; try { s = world.getDynamicProperty(k); } catch {} done.set(k, typeof s === "string" && s.length === 256 ? s.split("") : new Array(256).fill("0")); }
  return { k, bits: done.get(k), i: (tz & 15) * 16 + (tx & 15) };
};
/** Something of an older version stands on this tile: it is cleared first. */
const wasDone = (tx, tz) => { try { const s = world.getDynamicProperty(OLD_KEY + (tx >> 4) + "_" + (tz >> 4)); return typeof s === "string" && s[(tz & 15) * 16 + (tx & 15)] === "1"; } catch { return false; } };
const towns = new Map();                 // "tx,tz" -> does a town of the zoo's Mars stand there?
const town = (tx, tz) => { if (tx < 0 || tz >= 0) return false; const k = tx + "," + tz; if (!towns.has(k)) towns.set(k, hasTown(tx * SIZE, tz * SIZE, SIZE)); return towns.get(k); };
/** "2" = made. "1" = made before 2.84.0, when Mars had no towns here: such a tile is made again if one stands on it. */
export const isDone = (tx, tz) => { const r = region(tx, tz), b = r.bits[r.i]; return b === "2" || (b === "1" && !town(tx, tz)); };
const setDone = (tx, tz) => { const r = region(tx, tz); r.bits[r.i] = "2"; world.setDynamicProperty(r.k, r.bits.join("")); };

/** After the museum is rebuilt: ground that an arm no longer covers was left open, so those tiles are made again. */
export function forget(rects) {
  for (const r of rects) for (let tx = Math.floor(r.x0 / SIZE); tx <= Math.floor(r.x1 / SIZE); tx++)
    for (let tz = Math.floor(r.z0 / SIZE); tz <= Math.floor(r.z1 / SIZE); tz++) {
      const g = region(tx, tz);
      if (g.bits[g.i] !== "0") { g.bits[g.i] = "0"; world.setDynamicProperty(g.k, g.bits.join("")); }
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
/** Tiles round these positions still to be made, in the order of `rank` (rush.js). */
export function wanted(spots, p, reach = AHEAD) {
  const out = new Map();
  for (const s of spots) {
    for (let tx = Math.floor((s.x - reach) / SIZE); tx <= Math.floor((s.x + reach) / SIZE); tx++)
      for (let tz = Math.floor((s.z - reach) / SIZE); tz <= Math.floor((s.z + reach) / SIZE); tz++) {
        if (isDone(tx, tz) || !openChunks(tx, tz, p).length) continue;
        const d = rank(tx * SIZE, tz * SIZE, SIZE, s), k = tx + "," + tz;
        if (!(out.get(k)?.d <= d)) out.set(k, { tx, tz, d, q: quarterAt(tx * SIZE, tz * SIZE) });
      }
  }
  return [...out.values()].sort((a, b) => a.d - b.d);
}

/** Mars fills for the zoo chunk at x, z. The map goes round east to west; past its northern ice there is nothing. */
export function marsFills(x, z) {
  const mx = (((MARS_AT.x + x) % G.W) + G.W) % G.W, c = G.chunkBoxes((G.X0 + mx) / 16, (G.Z0 + MARS_AT.z + z) / 16, townBoxes), sx = G.X0 + mx - x, sz = G.Z0 + MARS_AT.z;
  if (!c) return [];
  const out = c.boxes.map((b) => [b[0] - sx, Math.max(MIN_Y, b[1] + MARS_DY), b[2] - sz, b[3] - sx, Math.min(MAX_Y, b[4] + MARS_DY), b[5] - sz, b[6]]).filter((b) => b[1] <= b[4]);
  // where Mars lies a little lower than the island, a slope of sand
  if (x <= HALF + 8 && z >= -HALF - 24) for (let a = x; a < x + 16; a++) for (let b = z; b < z + 16; b++) { const d = Math.max(a - HALF + 1, -HALF - b); if (d < 1 || d > 7) continue; const h = marsAt(a, b); if (h < FLOOR - d) out.push([a, h + 1, b, a, FLOOR - d, b, "red_sand"]); }
  return x === 0 ? [[0, MIN_Y, z, 2, FLOOR - 2, z + 15, "red_sandstone"], ...out] : out;      // where a canyon meets the Overworld, a dam keeps its seas out
}
/** What is done to a copied Nether chunk: its roof goes, the scree comes. In columns of 2 x 2. */
export function netherFills(x, z) {
  const out = [];
  for (let a = x; a < x + 16; a += 2) for (let b = z; b < z + 16; b += 2) {
    const s = apron(a, b), top = Math.max(netherTop(a, b), s ? s.h : -99);
    if (top < CUT + BED) out.push([a, top + 1, b, a + 1, CUT + BED, b + 1, "air"]);
    if (!s) continue;
    const q = soft(a, b, 15, 705), skin = s.way ? "polished_blackstone_bricks" : s.d < 26 && s.h > 40 ? (q > 0.5 ? "netherrack" : "crimson_nylium") : q > 0.62 ? "crimson_nylium" : q > 0.5 ? "netherrack" : q > 0.4 ? "blackstone" : q > 0.33 ? "soul_soil" : "warped_nylium";
    out.push([a, -40, b, a + 1, s.h - 1, b + 1, q > 0.56 ? "blackstone" : "netherrack"], [a, s.h, b, a + 1, s.h, b + 1, skin]);
  }
  return out.filter((o) => o[1] <= o[4]);
}

const run = (dim, c) => { try { dim.runCommand(c); } catch (e) { warnOnce("zoo-land", e); } };
const drop = (dim, name) => { try { dim.runCommand(`tickingarea remove ${name}`); } catch {} };
const blockAt = (dim, x, z) => { try { return !!dim.getBlock({ x, y: FLOOR, z }); } catch { return false; } };
function whenLoaded(checks, then, fail, tries = 0) {
  if (checks.every(([d, x, z]) => blockAt(d, x, z))) then();
  else if (tries > 240) fail("a part did not load");
  else system.runTimeout(() => whenLoaded(checks, then, fail, tries + 1), 5);
}
const LEAFY = /leaves|_log$|_wood$|bamboo|vine|mushroom|cactus|flower|grass$|fern|bush|sapling|snow_layer|double_plant|sugar_cane|poppy|dandelion|tulip|orchid|allium|bluet|daisy|lily|lilac|peony|pumpkin|melon|petals|roots|litter|moss_carpet|azalea|cocoa|dripleaf/;
/** The ground under trees and plants: { y, type } or undefined over the void. */
export function groundOf(dim, x, z) {
  let b; try { b = dim.getTopmostBlock({ x, z }); } catch {}
  for (let i = 0; b && i < 48; i++) { const t = b.typeId.replace("minecraft:", ""); if (t !== "air" && !LEAFY.test(t)) return { y: b.location.y, type: t }; try { b = b.below?.() ?? dim.getBlock({ x, y: b.location.y - 1, z }); } catch { return undefined; } }
  return undefined;
}
// ---- SCOUT: where in his Overworld is ground as high as the island, all along its two edges? Looked for once, before the first tile; the answer is kept.
export const TRIES = 8;
const ENOUGH = 4, SPOTS = [...Array(8).keys()].flatMap((i) => [[-HALF - 6, -i * 30 - 8], [-i * 30 - 8, -HALF - 6]]);
export function overworldSource() { try { const v = JSON.parse(world.getDynamicProperty(SRC_KEY)); if (Number.isInteger(v?.dx)) return v; } catch {} return undefined; }
function scout(src, players, n = 0, best = undefined) {
  const dx = QUARTERS.overworld.dx - n * 4096, dz = QUARTERS.overworld.dz + (n % 3) * 2048, area = [SRC_AREA, SRC_AREA + "2"];
  for (const p of players) try { p.onScreenDisplay.setActionBar(`§7Looking for Overworld ground as high as the island (${n + 1}/${TRIES})...`); } catch {}
  const next = (score) => {
    for (const a of area) drop(src, a);
    if (score !== undefined && !(best?.score <= score)) best = { dx, dz, score };
    if (n + 1 < TRIES && !(best?.score < ENOUGH)) return system.runTimeout(() => scout(src, players, n + 1, best), 5);
    world.setDynamicProperty(SRC_KEY, JSON.stringify(best ?? { dx: QUARTERS.overworld.dx, dz: QUARTERS.overworld.dz, score: -1 })); job = undefined;
  };
  try {
    for (const a of area) drop(src, a);
    run(src, `tickingarea add ${dx - HALF - 16} 0 ${dz - HALF - 16} ${dx - HALF - 1} 0 ${dz - 1} ${area[0]}`); run(src, `tickingarea add ${dx - HALF} 0 ${dz - HALF - 16} ${dx - 1} 0 ${dz - HALF - 1} ${area[1]}`);
    whenLoaded(SPOTS.map(([x, z]) => [src, x + dx, z + dz]), () => { let sum = 0; for (const [x, z] of SPOTS) { const g = groundOf(src, x + dx, z + dz); sum += !g ? 60 : Math.abs(g.y - FLOOR) + (/water|ice|lava/.test(g.type) ? 14 : 0); } next(sum / SPOTS.length); }, () => next());
  } catch (e) { warnOnce("zoo-scout", e); next(); }
}
/** How far the End is moved so that the ground at its corner meets the island. Measured once, then kept. */
function endShift(src) {
  const kept = world.getDynamicProperty(DY_KEY); if (typeof kept === "number") return kept;
  const seen = []; for (let i = 2; i < 60; i += 6) for (const [x, z] of [[HALF + 2, HALF - i], [HALF - i, HALF + 2], [HALF + 2 + i / 6, HALF + 2]]) { const g = groundOf(src, x + QUARTERS.end.dx, z + QUARTERS.end.dz); if (g && /end_stone/.test(g.type)) seen.push(g.y); }
  const dy = seen.length ? clamp(FLOOR - seen.sort((a, b) => a - b)[seen.length >> 1], -32, 32) : 0;
  world.setDynamicProperty(DY_KEY, dy); return dy;
}
/** If the dragon is dead in his world, its portal and gateways are copied too. They would throw him out of the zoo: gone. */
function noPortals(zoo, x, z, dy) {
  for (let y = 40; y < 104; y += 32) run(zoo, `fill ${x} ${y} ${z} ${x + 15} ${y + 31} ${z + 15} air replace end_portal`);
  for (let i = 0; i < 20; i++) { const a = (i / 20) * 2 * Math.PI, gx = Math.floor(96 * Math.cos(a)) - QUARTERS.end.dx, gz = Math.floor(96 * Math.sin(a)) - QUARTERS.end.dz; if (gx >= x && gx < x + 16 && gz >= z && gz < z + 16) for (let y = 73; y < 78; y++) try { const b = zoo.getBlock({ x: gx, y: y + dy, z: gz }); if (/gateway/.test(b?.typeId)) b.setType("minecraft:air"); } catch {} }
}
/** The last step of a tile beside the island: its first SEAM blocks slope to the island's height. Trees on them go. */
export const SEAM = 16;
export function* seam(zoo, x0, z0) {
  for (let x = x0; x < x0 + 16; x++) { for (let z = z0; z < z0 + 16; z++) {
    const d = Math.max(-HALF - x, x - HALF + 1, -HALF - z, z - HALF + 1); if (d < 1 || d > SEAM) continue; const g = groundOf(zoo, x, z); if (!g || /obsidian|bedrock|torch|bars|fire/.test(g.type)) continue;
    const wet = /water|ice|kelp|seagrass/.test(g.type), want = Math.round(FLOOR + (g.y - FLOOR) * sm(d / SEAM)); if (wet ? d > 6 : want === g.y) continue;
    const top = /^(grass_block|podzol|mycelium|dirt|coarse_dirt)$/.test(g.type) || wet ? (wet && d > 2 ? "sand" : "grass_block") : g.type, h = wet ? Math.max(FLOOR - (d >> 1), 62) : want;
    if (h < g.y) run(zoo, `fill ${x} ${h + 1} ${z} ${x} ${g.y + 24} ${z} air`); else run(zoo, `fill ${x} ${wet ? h - 14 : g.y} ${z} ${x} ${h - 1} ${z} ${/end_stone/.test(g.type) ? "end_stone" : "dirt"}`);
    run(zoo, `setblock ${x} ${h} ${z} ${top}`);
  } yield; }
}

/** Walls just outside a Nether tile on every side where nothing is made yet, up to the lava sea, so its lava cannot run off into the void.
 *  The neighbour, when it is copied, replaces its wall. */
export function rim(tx, tz) {
  const x = tx * SIZE, z = tz * SIZE, q = QUARTERS.nether, y0 = q.y0 + q.dy, y1 = -30, out = [];
  const open = (a, b) => !isDone(a, b) && quarterAt(a * SIZE, b * SIZE) === "nether" && !(a * SIZE >= -HALF && (b + 1) * SIZE <= HALF);
  if (open(tx - 1, tz)) out.push([x - 1, y0, z, x - 1, y1, z + SIZE - 1]);
  if (open(tx + 1, tz)) out.push([x + SIZE, y0, z, x + SIZE, y1, z + SIZE - 1]);
  if (open(tx, tz - 1)) out.push([x, y0, z - 1, x + SIZE - 1, y1, z - 1]);
  if (open(tx, tz + 1)) out.push([x, y0, z + SIZE, x + SIZE - 1, y1, z + SIZE]);
  return out;
}

let job;                                 // the one tile being made: { tx, tz, area }
let after;                               // while everybody stands still: the next one, already loading in areas of its own
let held = false, todo = 0;
/** The performance hall stops the making of ground during a test, and waits for the tile in hand: its work would count as the animals'. */
export const holdTerrain = (on) => { held = on; };
export const terrainBusy = () => !!job || !!after;
function* copyChunk(zoo, src, q, x, z, dy) {
  const sm = world.structureManager, lo = Math.max(q.y0, MIN_Y - dy), hi = Math.min(q.y1, MAX_Y - dy);
  try { sm.delete(STRUCT); } catch {}
  sm.createFromWorld(STRUCT, src, { x: x + q.dx, y: lo, z: z + q.dz }, { x: x + q.dx + 15, y: hi, z: z + q.dz + 15 }, { includeEntities: false, saveMode: "Memory" });
  sm.place(STRUCT, zoo, { x, y: lo + dy, z });
  sm.delete(STRUCT);
  yield;
}
function make(zoo, t, p, slot = "") {
  const q = t.q === "overworld" ? { ...QUARTERS.overworld, ...overworldSource() } : QUARTERS[t.q], old = wasDone(t.tx, t.tz), x = t.tx * SIZE, z = t.tz * SIZE, chunks = openChunks(t.tx, t.tz, p);
  t.slot = slot; if (job) after = t; else job = t;
  const DST = DST_AREA + slot, SRC = SRC_AREA + slot;
  const end = () => { drop(zoo, DST); if (src) drop(src, SRC); if (after === t) after = undefined; else if (job === t) { job = after; after = undefined; job?.go?.(); } };
  const fail = (e) => { end(); warnOnce("zoo-land-" + t.q, e); };
  let src;
  try {
    if (q.dim) src = world.getDimension(q.dim);
    drop(zoo, DST);
    run(zoo, `tickingarea add ${x - 16} 0 ${z - 16} ${x + SIZE + 15} 0 ${z + SIZE + 15} ${DST}`);      // one chunk wider, for the rim
    const checks = chunks.map(([a, b]) => [zoo, a, b]);
    if (src) {
      drop(src, SRC);            // one chunk wider all round, so that trees and the like are finished at the edges
      run(src, `tickingarea add ${x + q.dx - 16} 0 ${z + q.dz - 16} ${x + q.dx + SIZE + 15} 0 ${z + q.dz + SIZE + 15} ${SRC}`);
      checks.push(...chunks.map(([a, b]) => [src, a + q.dx, b + q.dz]));
    }
    const go = () => {
      rushJob((function* () {
        try {
          const dy = t.q === "end" ? endShift(src) : q.dy, beside = (a, b) => a <= HALF + SEAM && a + 15 >= -HALF - SEAM && b <= HALF + SEAM && b + 15 >= -HALF - SEAM;
          for (const [a, b] of chunks) {
            if (old) for (let y = MIN_Y; y <= MAX_Y; y += 128) { run(zoo, `fill ${a} ${y} ${b} ${a + 15} ${y + 127} ${b + 15} air`); yield; }
            if (src) {
              yield* copyChunk(zoo, src, q, a, b, dy);
              if (t.q === "nether") { let n = 0; for (const f of netherFills(a, b)) { run(zoo, `fill ${f.join(" ")}`); if (++n % CMDS === 0) yield; } }
              if (t.q === "end") noPortals(zoo, a, b, dy);
              if (t.q !== "nether" && beside(a, b)) yield* seam(zoo, a, b);
              continue;
            }
            let n = 0;
            for (const f of marsFills(a, b)) { run(zoo, `fill ${f.join(" ")}`); if (++n % CMDS === 0) yield; }
            stock(zoo, a, b); yield;
          }
          setDone(t.tx, t.tz);
          if (t.q === "nether") for (const f of rim(t.tx, t.tz)) run(zoo, `fill ${f.join(" ")} nether_brick`);
          end();
        } catch (e) { fail(e); }
      })());
    };
    whenLoaded(checks, () => system.runTimeout(() => { if (job === t) go(); else if (after === t) t.go = go; }, src ? 60 : 2), fail);       // its turn comes when the one before is finished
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
  if (held || (job && (after || !rushing() || job.scouting))) { if (job) rushNeed(todo, "the land", todo * 8); return; }
  const list = wanted(players.map((pl) => spotOf(pl)), p, rushReady() ? RUSH_AHEAD : AHEAD).filter((t) => t.tx !== job?.tx || t.tz !== job?.tz), next = list[0];
  todo = list.length + (job ? 1 : 0); if (todo) rushNeed(todo, "the land", todo * 8);
  if (job) { if (next && (next.q !== "overworld" || overworldSource())) make(zoo, next, p, job.slot ? "" : "2nd"); return; }
  if (next?.q === "overworld" && !overworldSource()) { job = next; job.scouting = true; scout(world.getDimension("overworld"), players); }
  else if (next) make(zoo, next, p);
}
export function terrainReset() { done.clear(); safe.clear(); job = after = undefined; held = false; todo = 0; }   // test hook
