import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { showBanner } from "./events.js";
import { floorsTick, rotate } from "./babel_floors.js";
import { PIT, PIT_Y0, SEAMS, WATER } from "./babel_pit.js";
import { graded, column, levelOf, REACH } from "./blend.js";
import { timed } from "./ruler.js";

// ---------------------------------------------------------------------------------------------------------------------
// THE TOWER OF BABEL (his order: it generates with the world and the pit is dug layer by layer). Spec: .synaptic/knowledge/game/babel.md.
//   1. WORLD GENERATION places the nine pieces (solids and jigsaws only; air is void), so the tower stands there and the pit is still ordinary ground.
//   2. This script finds it by the gold crown, works out how the game rotated it (the two gate lanterns), loads the footprint and DIGS: layer by layer from the highest ground down,
//      the layer above is cleared (only cells that are air in the finished tower, babel_pit.js) and the surface blocks that were on top are laid one layer lower.
//   3. Houses with roof entry go up around the outside of the rim; the floors are populated (babel_floors.js) once the dig is done.
// Where the pit reaches, what stands there (a player too) rides the sand down. NOT TESTED IN GAME.
export const TOWER_ROLES = { c: [1, 1], n: [0, 1], s: [2, 1], w: [1, 0], e: [1, 2], nw: [0, 0], ne: [0, 2], sw: [2, 0], se: [2, 2] };   // [row (z), col (x)]
export const TOWER_ORDER = ["c", "n", "s", "w", "e", "nw", "ne", "sw", "se"];
export const RIM = 64, CROWN_Y = 317, LAMP_Y = 68, TOWER_HALF = 48, DIG_EVERY = 8, CMDS_PER_TICK = 200, SCAN_R = 112, SCAN_CHUNKS = 24, DIG_NEAR = 220;
const SITES = "qol:babelSites";
const scanned = new Set();       // "chunkX,chunkZ" already probed for the crown
// T13: the crown is only readable within simulation distance of the middle. So a crown with its rim unloaded is `pending`, and any very tall
// sandstone is `tall`: in both cases ticking areas load what is missing and the tower is found from much further away.
// 90: with the shortest simulation distance (64 blocks) only the lower terraces are readable from the rim.
export const TALL_Y = 90, WAIT = 1200;
const TALL = /:(cut_|chiseled_|smooth_)?sandstone|stone_bricks|moss_block|gold_block|lapis_block/;
let pending, tall, probe;
const probeArea = (dim, p) => { const x = Math.floor(p.x / 16) * 16 - 64, z = Math.floor(p.z / 16) * 16 - 64; cmd(dim, `tickingarea add ${x} 64 ${z} ${x + 143} 64 ${z + 143} qolbabelp`); };
const known = (p, r) => babelSites().some((s) => Math.abs(s.x - p.x) < r && Math.abs(s.z - p.z) < r);
let dig, placing;                // the one dig that is running; a "Build Babel here" still waiting for its ground

export function babelSites() { try { const a = JSON.parse(world.getDynamicProperty(SITES) || "[]"); return Array.isArray(a) ? a : []; } catch { return []; } }
const saveSites = (a) => { try { world.setDynamicProperty(SITES, JSON.stringify(a)); } catch (e) { warnOnce("babel-save", e); } };
const same = (a, b) => Math.abs(a.x - b.x) < 32 && Math.abs(a.z - b.z) < 32;
function putSite(s) { const a = babelSites(), k = a.findIndex((q) => same(q, s)); if (k >= 0) a[k] = { ...a[k], ...s }; else a.push(s); saveSites(a); }
const say = (p, m) => { try { p.sendMessage(m); } catch {} };
function cmd(dim, c) { try { return dim.runCommand(c); } catch (e) { warnOnce("babelcmd", e); return null; } }
// T13 (2026-12-30): in land that is not loaded the game may hand out a block that throws when it is READ, not when it is asked for. Such a block is no block:
// before, one of them killed the survey half way and the dig waited for it for ever.
const readable = (b) => (b && b.typeId ? b : undefined);
const block = (dim, x, y, z) => { try { return readable(dim.getBlock({ x, y, z })); } catch { return undefined; } };
const top = (dim, x, z) => { try { return readable(dim.getTopmostBlock({ x, z })); } catch { return undefined; } };
const overworld = () => world.getDimension("overworld");
const near = (s, r) => world.getAllPlayers().filter((p) => { try { return p.dimension.id === "minecraft:overworld" && Math.abs(p.location.x - s.x) < r && Math.abs(p.location.z - s.z) < r; } catch { return false; } });

export { rotate };

// ---- finding a generated tower
export function findTower(dim, px, pz) {
  const c0x = Math.floor(px / 16), c0z = Math.floor(pz / 16), R = Math.ceil(SCAN_R / 16);
  let looked = 0;
  for (let ring = 0; ring <= R; ring++) for (let dx = -ring; dx <= ring; dx++) for (let dz = -ring; dz <= ring; dz++) {
    if (Math.max(Math.abs(dx), Math.abs(dz)) !== ring) continue;
    const x0 = (c0x + dx) * 16, z0 = (c0z + dz) * 16, key = `${c0x + dx},${c0z + dz}`;
    if (scanned.has(key) || !block(dim, x0 + 8, 0, z0 + 8)) continue;
    if (++looked > SCAN_CHUNKS) return undefined;
    let hit;
    for (let ox = 0; ox < 16 && !hit; ox += 4) for (let oz = 0; oz < 16 && !hit; oz += 4) { const b = top(dim, x0 + ox, z0 + oz); if (b && b.y >= CROWN_Y && b.typeId === "minecraft:gold_block") hit = { x: x0 + ox, z: z0 + oz }; else if (b && b.y >= TALL_Y && TALL.test(b.typeId) && !known({ x: x0, z: z0 }, 112)) tall = { x: x0 + ox, z: z0 + oz, key }; }
    if (!hit) { scanned.add(key); continue; }
    const gold = (x, z) => block(dim, x, CROWN_Y, z)?.typeId === "minecraft:gold_block";
    let mx = hit.x, mz = hit.z;
    for (let i = 0; i < 4 && gold(mx - 1, hit.z); i++) mx--;
    for (let i = 0; i < 4 && gold(mx, mz - 1); i++) mz--;
    const site = { x: mx + 2, z: mz + 2 };       // the crown is the cells -2..1 around the centre
    const rot = rotationOf(dim, site);
    if (rot === undefined) { pending = { ...site, at: system.currentTick }; continue; }   // the rim is not loaded yet
    scanned.add(key);
    return { ...site, rot };
  }
  return undefined;
}
export function rotationOf(dim, s) {
  for (let r = 0; r < 4; r++) {
    const lamp = (cx) => { const [x, z] = rotate(cx, -96, r); return block(dim, s.x + x, LAMP_Y, s.z + z)?.typeId === "minecraft:sea_lantern"; };
    if (lamp(-2) && lamp(1)) return r;
  }
  return undefined;
}

// ---- the dig
const NOT_GROUND = /(leaves|_log|_wood|_stem|mushroom|bamboo|vine|short_grass|tall_grass|tallgrass|fern|flower|poppy|dandelion|tulip|orchid|allium|daisy|cornflower|bush|lily|rose|peony|lilac|snow_layer|water|:air|cactus|reeds|sugar_cane|pumpkin|melon_block)/;
export function groundAt(dim, x, z) {      // the natural surface under trees and plants: { y, id }
  let b = top(dim, x, z);
  for (let i = 0; b && i < 40 && NOT_GROUND.test(b.typeId); i++) b = block(dim, x, b.y - 1, z);
  return b ? { y: b.y, id: b.typeId, roof: top(dim, x, z).y } : undefined;
}
function areaOf(s, role) { const [row, col] = TOWER_ROLES[role]; return { ox: s.x - 96 + col * 64, oz: s.z - 96 + row * 64 }; }
let refused = "";                // what the game answered the last time it refused a ticking area
function areas(dim, s, add) {    // two halves: the game allows 10 areas in all
  refused = "";
  [-96, 0].forEach((dz, n) => {
    if (!add) { cmd(dim, `tickingarea remove qolbabel${n}`); return; }
    try {
      const r = dim.runCommand(`tickingarea add ${s.x - 96} 64 ${s.z + dz} ${s.x + 95} 64 ${s.z + dz + 95} qolbabel${n}`);
      if (r && r.successCount === 0) refused = "no ticking area left";
    } catch (e) { refused = String(e?.message ?? e).replace(/\s+/g, " ").slice(0, 90); warnOnce("babel-area", e); }
  });
}
/** Chunks of the footprint that cannot be read yet: every one is asked, not only the corners of the pieces. */
export function missing(dim, s) {
  let n = 0;
  for (let x = Math.floor((s.x - 96) / 16) * 16; x <= s.x + 95; x += 16) for (let z = Math.floor((s.z - 96) / 16) * 16; z <= s.z + 95; z += 16) if (!block(dim, x + 8, 0, z + 8)) n++;
  return n;
}
const loaded = (dim, s) => missing(dim, s) === 0;
export const LOOK_EVERY = 10, ASK_AGAIN = 200, TELL_EVERY = 1200;
/** While the ground is not all there: say so, ask the game again, and say why when it takes long. */
function waitForGround(dim, d) {
  if (d.waited++ % LOOK_EVERY) return false;
  const n = missing(dim, d.s);
  if (!n) return true;
  for (const p of near(d.s, DIG_NEAR)) { try { p.onScreenDisplay.setActionBar(`§7Babel: loading the ground, ${n} chunks to go`); } catch {} }
  if (d.waited > ASK_AGAIN && d.waited % ASK_AGAIN === 1) { areas(dim, d.s, false); areas(dim, d.s, true); }
  if (d.waited > TELL_EVERY && d.waited % TELL_EVERY === 1) for (const p of near(d.s, DIG_NEAR)) say(p, `§eBabel cannot dig yet: ${n} chunks of its ground do not load.${refused ? ` §8[${refused}]` : ""} §eI keep trying; standing at the foot of the tower helps.`);
  return false;
}

function* survey(dim, d) {       // the surface of the whole footprint, a few hundred columns at a time
  let highest = -64, n = 0, lost = 0;
  d.types.length = 0;
  for (let x = -96; x < 96; x++) for (let z = -96; z < 96; z++) {
    const [rx, rz] = rotate(x, z, d.s.rot), g = groundAt(dim, d.s.x + rx, d.s.z + rz), i = (x + 96) * 192 + (z + 96);
    if (g) {
      let id = d.types.indexOf(g.id); if (id < 0) id = d.types.push(g.id) - 1;
      d.ground[i] = g.y; d.skin[i] = id;
      if (Math.max(Math.abs(x + 0.5), Math.abs(z + 0.5)) > TOWER_HALF) highest = Math.max(highest, g.roof);   // not the tower itself: its crown is not ground
    } else { d.ground[i] = -999; lost++; }
    if (++n % 256 === 0) yield;
  }
  if (lost && ++d.tries < 5) { d.job = false; return; }   // some of it was unloaded meanwhile: look again
  if (d.s.lv === undefined) d.s.lv = Math.min(highest + 6, PIT_Y0 + PIT.length - 1);   // + 6: a knoll over the tower's own footprint
  else { d.s.from ??= d.s.lv + 2; d.s.lv = Math.min(d.s.from, d.s.lv + 1); }   // resumed: the last layer may be half done, do it again
  d.from = d.s.from ??= d.s.lv; d.ready = true;
}
const decode = (s) => { const out = []; for (let i = 0; i < s.length; i += 8) out.push([0, 2, 4, 6].map((k) => parseInt(s.substr(i + k, 2), 16) - 96)); return out; };
export const rectsOf = (y) => decode(PIT[y - PIT_Y0] ?? "");
export const waterOf = (y) => decode(WATER[y - PIT_Y0] ?? "");
function fillCell(d, y, x1, z1, x2, z2, id) {   // a rectangle of cells (tower coordinates) as fill commands (at most 128 wide: the fill limit)
  for (let a = x1; a <= x2; a += 128) {
    const [ax, az] = rotate(a, z1, d.s.rot), [bx, bz] = rotate(Math.min(x2, a + 127), z2, d.s.rot);
    d.queue.push(`fill ${d.s.x + Math.min(ax, bx)} ${y} ${d.s.z + Math.min(az, bz)} ${d.s.x + Math.max(ax, bx)} ${y} ${d.s.z + Math.max(az, bz)} ${id.replace("minecraft:", "")}`);
  }
}
/** Commands for one step: clear layer y + 1 (the old surface), lay the surface on layer y. */
export function layerStep(d, y) {
  if (y + 1 <= d.from) for (const [x1, z1, x2, z2] of rectsOf(y + 1)) fillCell(d, y + 1, x1, z1, x2, z2, "air");
  const grid = new Int16Array(192 * 192).fill(-1);
  for (const [x1, z1, x2, z2] of rectsOf(y)) for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) {
    const i = (x + 96) * 192 + (z + 96);
    if (d.ground[i] >= y && Math.max(Math.abs(x + 0.5), Math.abs(z + 0.5)) > TOWER_HALF) grid[i] = d.skin[i];
    else grid[i] = -2;   // nothing to lay here (inside the tower, or the ground was never this high): cleared at once
  }
  greedy(grid, (x1, z1, x2, z2, v) => fillCell(d, y, x1, z1, x2, z2, v === -2 ? "air" : d.types[v]));
}
function greedy(grid, emit) {
  for (let x = 0; x < 192; x++) for (let z = 0; z < 192; z++) {
    const v = grid[x * 192 + z]; if (v === -1) continue;
    let z2 = z; while (z2 < 191 && grid[x * 192 + z2 + 1] === v) z2++;
    const row = (a) => { for (let k = z; k <= z2; k++) if (grid[a * 192 + k] !== v) return false; return true; };
    let x2 = x; while (x2 < 191 && row(x2 + 1)) x2++;
    for (let a = x; a <= x2; a++) grid.fill(-1, a * 192 + z, a * 192 + z2 + 1);
    emit(x - 96, z - 96, x2 - 96, z2 - 96, v);
  }
}
// ---- 2.16.0 (owner: "massive water columns by accident"): water the world had in the ground pours down the pit. Natural water in the pit WALLS becomes sandstone; loose water inside is removed.
export function sealLayer(dim, d, y) {
  const inside = new Set(), keep = new Set();
  for (const [x1, z1, x2, z2] of rectsOf(y)) for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) inside.add(x * 512 + z);
  for (const [x1, z1, x2, z2] of waterOf(y)) for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) keep.add(x * 512 + z);
  const looked = new Set(); let sealed = 0;
  const look = (x, z) => {
    const k = x * 512 + z; if (inside.has(k) || keep.has(k) || looked.has(k)) return; looked.add(k);
    const [rx, rz] = rotate(x, z, d.s.rot), b = block(dim, d.s.x + rx, y, d.s.z + rz);
    if (b && /(^|:)(flowing_)?water$/.test(b.typeId)) { cmd(dim, `setblock ${d.s.x + rx} ${y} ${d.s.z + rz} sandstone`); sealed++; }
  };
  for (const [x1, z1, x2, z2] of rectsOf(y)) {
    for (let x = x1; x <= x2; x++) { look(x, z1 - 1); look(x, z2 + 1); }
    for (let z = z1; z <= z2; z++) { look(x1 - 1, z); look(x2 + 1, z); }
  }
  return sealed;
}
function drainLayer(d, y) {
  for (const [x1, z1, x2, z2] of rectsOf(y)) for (const id of ["air replace water", "air replace flowing_water"]) fillCell(d, y, x1, z1, x2, z2, id);
}
/** Cheats > Babel > Drain: an already dug tower (made before 2.16.0). */
export function drainBabel(player) {
  const s = babelSites().find((q) => q.st === "done" && near(q, DIG_NEAR).length);
  if (!s) { say(player, "§7Stand at a dug tower first."); return false; }
  if (dig) { say(player, "§7The tower is busy."); return false; }
  const topY = PIT_Y0 + PIT.length - 1;
  dig = { s: { ...s }, queue: [], wait: 0, waited: 0, ready: true, job: true, drain: topY };
  areas(overworld(), s, true);
  say(player, "§7§oThe water starts to sink away.");
  return true;
}
export function startDig(site) {
  if (dig) return false;
  dig = { s: { ...site }, ground: new Int16Array(192 * 192), skin: new Int16Array(192 * 192), types: [], queue: [], wait: 0, waited: 0, tries: 0, ready: false, job: false };
  putSite({ ...site, st: "digging" });
  areas(overworld(), site, true);
  for (const p of near(site, 160)) say(p, "§7§oThe sand under the great tower begins to move.");
  return true;
}
export function digTick(tick) {
  const d = dig; if (!d) return;
  const dim = overworld();
  if (!d.ready) {
    if (!d.job && waitForGround(dim, d)) { d.job = true; system.runJob(survey(dim, d)); }
    return;
  }
  for (let k = 0; k < CMDS_PER_TICK && d.queue.length; k++) cmd(dim, d.queue.shift());
  if (d.queue.length || ++d.wait < DIG_EVERY) return;
  d.wait = 0;
  if (d.drain !== undefined) {
    if (!loaded(dim, d.s)) { waitForGround(dim, d); return; }
    for (let k = 0; k < 4 && d.drain >= PIT_Y0; k++, d.drain--) { sealLayer(dim, d, d.drain); drainLayer(d, d.drain); }
    if (d.drain >= PIT_Y0 || d.queue.length) return;
  }
  if (d.drain !== undefined || d.s.lv < PIT_Y0 - 1) {
    if (d.drain === undefined) { d.drain = Math.min(d.from, PIT_Y0 + PIT.length - 1); return; }   // the last pass: drain what has run in
    const still = stillFull(dim, d.s);
    areas(dim, d.s, false); putSite({ ...d.s, st: "done", rim: RIM, lv: undefined, from: undefined, looked: 1 }); dig = undefined;
    if (still > 0.1) { for (const p of near(d.s, 160)) say(p, `§eBabel: the dig went through, but ${Math.round(still * 100)}% of the pit is still full. §8[the game refused the digging]`); return; }
    for (const p of near(d.s, 160)) { try { showBanner(p.id, system.currentTick, 11); } catch {} say(p, "§6§oThe ruins stand uncovered."); }
    return;
  }
  if (!loaded(dim, d.s)) { waitForGround(dim, d); return; }   // a fill in unloaded land is refused without a word: wait, do not skip the layer
  sealLayer(dim, d, d.s.lv); layerStep(d, d.s.lv); d.s.lv--;
  putSite({ ...d.s, st: "digging" });
  for (const p of near(d.s, 130)) {
    try { if (d.s.lv % 8 === 0) p.onScreenDisplay.setActionBar(`§7The pit is being dug: ${Math.max(0, d.s.lv - PIT_Y0)} layers to go`); } catch {}
    try { p.addEffect("resistance", 100, { amplifier: 4, showParticles: false }); p.addEffect("slow_falling", 60, { showParticles: false }); } catch {}
    if (d.s.lv % 4 === 0) { try { p.playSound("dig.sand", { volume: 1, pitch: 0.5 }); } catch {} }
  }
}

/** How much of the pit (0 to 1) is still ground, from cells spread over it; undefined when too few of them can be read. */
export function stillFull(dim, s) {
  let seen = 0, full = 0;
  for (let y = PIT_Y0 + 8; y < 56; y += 8) rectsOf(y).forEach(([x1, z1, x2, z2], i) => {
    if (i % 5) return;
    const [x, z] = rotate((x1 + x2) >> 1, (z1 + z2) >> 1, s.rot), b = block(dim, s.x + x, y, s.z + z);
    if (!b) return;
    seen++; if (!/(:air|water)$/.test(b.typeId)) full++;
  });
  return seen < 20 ? undefined : full / seen;
}

// ---- the houses around the rim: flat mud-brick rooms joined in clusters, entered through the roof (Catalhoyuk / pueblo)
export function houseList(s) {
  let seed = (Math.abs(s.x * 73856093 ^ s.z * 19349663) % 2147483647) || 1;
  const r = (n) => { seed = (seed * 48271) % 2147483647; return seed % n; };
  const out = [];
  for (let side = 0; side < 4; side++) for (let along = -92; along < 88;) {
    const w = 5 + r(3), depth = 5 + r(2), off = 98 + r(4), h = 3 + r(2), gap = r(3) === 0 ? 7 + r(9) : 1 + r(2);
    if (!(side === 0 && along + w > -16 && along < 16)) {   // the north gate stays open
      const [x1, z1, x2, z2] = side === 0 ? [along, -off - depth, along + w - 1, -off - 1] : side === 1 ? [off, along, off + depth - 1, along + w - 1] : side === 2 ? [along, off, along + w - 1, off + depth - 1] : [-off - depth, along, -off - 1, along + w - 1];
      const a = rotate(x1, z1, s.rot), b = rotate(x2, z2, s.rot);
      out.push({ x1: s.x + Math.min(a[0], b[0]), z1: s.z + Math.min(a[1], b[1]), x2: s.x + Math.max(a[0], b[0]), z2: s.z + Math.max(a[1], b[1]), h, upper: r(3) === 0, wall: ["packed_mud", "mud_bricks", "brown_terracotta", "hardened_clay"][r(4)] });
    }
    along += w + gap;
  }
  return out;
}
const UNDER = { grass_block: "dirt", podzol: "dirt", mycelium: "dirt", sand: "sandstone", red_sand: "red_sandstone", gravel: "stone", snow: "dirt", grass_path: "dirt" };
const wet = (dim, x, z) => /water|ice$/.test(top(dim, x, z)?.typeId ?? "");
// 2.16.0: the ground is eased into the house's base, one block a step (blend.js), never into the pit or a neighbour
function easeGround(dim, pad, site, others) {
  for (let x = pad.x1 - REACH; x <= pad.x2 + REACH; x++) for (let z = pad.z1 - REACH; z <= pad.z2 + REACH; z++) {
    if (x >= pad.x1 && x <= pad.x2 && z >= pad.z1 && z <= pad.z2) continue;
    if (site && Math.max(Math.abs(x + 0.5 - site.x), Math.abs(z + 0.5 - site.z)) < 97) continue;
    if (others.some((o) => x >= o.x1 - 1 && x <= o.x2 + 1 && z >= o.z1 - 1 && z <= o.z2 + 1)) continue;
    const n = groundAt(dim, x, z); if (!n || wet(dim, x, z)) continue;
    const to = graded([pad], x, z, n.y); if (to === n.y) continue;
    const id = n.id.replace("minecraft:", "");
    for (const [y1, y2, b] of column(n.y, to, id, UNDER[id] ?? id, n.roof)) cmd(dim, `fill ${x} ${y1} ${z} ${x} ${y2} ${z} ${b}`);
  }
}
export function buildHouse(dim, q, site, list = []) {
  const spots = [];
  for (let x = q.x1; x <= q.x2; x += 2) for (let z = q.z1; z <= q.z2; z += 2) spots.push(groundAt(dim, x, z));
  if (spots.some((g) => !g)) return false;                              // not loaded yet
  if ([[q.x1, q.z1], [q.x2, q.z1], [q.x1, q.z2], [q.x2, q.z2]].some(([x, z]) => wet(dim, x, z))) return true;   // on a lake: no house here
  const low = Math.min(...spots.map((s) => s.y)), high = Math.max(...spots.map((s) => s.roof ?? s.y)), g = levelOf(spots.map((s) => s.y)), { x1, z1, x2, z2, h, wall } = q, roof = g + h + 1;
  easeGround(dim, { x1, x2: x2 + 1, z1, z2, g }, site, list.filter((o) => o !== q));
  const F = (a, b, c, d2, e, f, id) => cmd(dim, `fill ${a} ${b} ${c} ${d2} ${e} ${f} ${id}`), S = (x, y, z, id) => cmd(dim, `setblock ${x} ${y} ${z} ${id}`);
  F(x1, low - 1, z1, x2 + 1, g, z2, wall);                              // foundation down to the lowest ground
  F(x1, g + 1, z1, x2, roof, z2, wall); F(x1 + 1, g + 1, z1 + 1, x2 - 1, g + h, z2 - 1, "air");
  F(x1, roof + 1, z1, x2 + 1, Math.max(roof + h + 3, high), z2, "air"); F(x2 + 1, g + 1, z1, x2 + 1, roof, z2, "air");
  S(x1, g + h, z1 + 2, "stripped_spruce_log"); S(x2, g + h, z1 + 2, "stripped_spruce_log"); S(x1, g + h, z2 - 2, "stripped_spruce_log"); S(x2, g + h, z2 - 2, "stripped_spruce_log");   // roof beams
  S(x1 + 2, g + 2, z2, "air");                                          // a small window
  // inside: ladder up to the roof hole, a hearth and stores
  for (let y = g + 1; y <= roof; y++) S(x1 + 1, y, z1 + 1, 'ladder ["facing_direction"=3]');
  S(x2 - 1, g + 1, z1 + 1, "furnace"); S(x2 - 1, g + 1, z2 - 1, "barrel"); S(x1 + 1, g + 1, z2 - 1, "decorated_pot"); S(x2 - 2, g + 1, z2 - 1, "crafting_table");
  F(x1 + 2, g + 1, z1 + 2, x2 - 2, g + 1, z2 - 2, "brown_carpet"); S(x2 - 2, g + h, z1 + 2, 'lantern ["hanging"=true]');
  // outside: a ladder on the east wall up to the roof (the only way in is from above)
  for (let y = g + 1; y <= roof; y++) { S(x2 + 1, y, z1 + 1, "air"); S(x2 + 1, y, z1 + 1, 'ladder ["facing_direction"=5]'); }
  F(x1, roof + 1, z1, x2, roof + 1, z1, `${wall === "mud_bricks" ? "mud_brick" : "sandstone"}_slab`);       // low parapet on the back edge
  if (q.upper && x2 - x1 >= 4) { F(x1, roof + 1, z1 + 2, x1 + 3, roof + 3, z2, wall); F(x1 + 1, roof + 1, z1 + 3, x1 + 2, roof + 2, z2 - 1, "air"); F(x1 + 3, roof + 1, z2 - 1, x1 + 3, roof + 2, z2 - 1, "air"); }   // a room on the roof, clear of the hole the ladder comes out of
  return true;
}
export function housesTick() {
  for (const s of babelSites()) {
    if (s.st !== "done" || s.rot === undefined || !near(s, DIG_NEAR).length) continue;
    const list = houseList(s), got = (s.h ?? "0".repeat(list.length)).split(""), dim = overworld();
    let made = 0;
    for (let i = 0; i < list.length && made < 2; i++) {
      const q = list[i];
      if (got[i] === "1" || !block(dim, q.x1, 0, q.z1) || !block(dim, q.x2 + 1, 0, q.z2)) continue;
      if (buildHouse(dim, q, s, list)) { got[i] = "1"; made++; }
    }
    if (made) putSite({ ...s, h: got.join("") });
  }
}

// ---- looking for towers, resuming a dig
export function scanTick() {
  if (dig) { if (!near(dig.s, DIG_NEAR).length) { areas(overworld(), dig.s, false); dig = undefined; } return; }   // walked away: resumed when he comes back
  const half = babelSites().find((s) => s.st === "digging" && near(s, DIG_NEAR).length);
  if (half) { startDig(half); return; }
  const dim = overworld(), now = system.currentTick;
  // a tower that an older version called finished: look into its pit once, and dig it if it was never dug
  const old = babelSites().find((s) => s.st === "done" && s.rot !== undefined && !s.looked && near(s, 112).length);
  if (old) {
    const still = stillFull(dim, old);
    if (still !== undefined) { putSite({ ...old, looked: 1 }); if (still > 0.5) { startDig({ x: old.x, z: old.z, rot: old.rot }); return; } }
  }
  const dropProbe = () => { cmd(dim, "tickingarea remove qolbabelp"); probe = undefined; };
  if (pending) {
    const rot = rotationOf(dim, pending);
    if (rot !== undefined) { const s = { x: pending.x, z: pending.z, rot }; pending = undefined; if (!known(s, 32)) startDig(s); }
    else if (!missing(dim, pending)) {       // all of it can be read and there is no gate: only the middle was generated
      const at = pending; pending = undefined;
      const s = known(at, 32) ? undefined : completeTower(dim, at);
      if (s) startDig(s); else areas(dim, at, false);
    } else if (now - pending.at > WAIT) {
      const n = missing(dim, pending);
      for (const p of near(pending, DIG_NEAR)) say(p, `§eBabel is here, but ${n} chunks of its ground do not load.${refused ? ` §8[${refused}]` : ""} §eCome closer to it.`);
      areas(dim, pending, false); pending = undefined;
    } else if (!pending.asked) { pending.asked = true; areas(dim, pending, true); }
    return;
  }
  if (probe) {
    const found = findTower(dim, probe.x, probe.z);
    if (found && !known(found, 32)) { dropProbe(); startDig(found); }
    else if (found || pending) dropProbe();
    else if (now - probe.at > WAIT) { scanned.delete(probe.key); dropProbe(); }   // it never loaded: look at that chunk again later
    return;
  }
  for (const player of world.getAllPlayers()) {
    try {
      if (player.dimension.id !== "minecraft:overworld") continue;
      tall = undefined;
      const found = findTower(player.dimension, player.location.x, player.location.z);
      if (found && !known(found, 32)) { startDig(found); return; }
      if (tall && !pending) { probe = { ...tall, at: now }; probeArea(dim, probe); return; }
    } catch (e) { warnOnce("babel-scan", e); }
  }
}
// Cheats > Babel > "Dig the nearest tower again": repairs a pit left half dug
export function redigBabel(player) {
  const l = player.location, s = babelSites().filter((q) => q.rot !== undefined && near(q, DIG_NEAR).length).sort((a, b) => Math.hypot(a.x - l.x, a.z - l.z) - Math.hypot(b.x - l.x, b.z - l.z))[0];
  if (!s) { say(player, "§7No tower I know is near you."); return false; }
  if (dig) { say(player, "§7The tower is busy."); return false; }
  startDig({ x: s.x, z: s.z, rot: s.rot });
  return true;
}

function placePieces(dim, s) {   // the nine pieces, unturned; answers what the game refused
  const failed = [];
  for (const role of TOWER_ORDER) {
    const { ox, oz } = areaOf(s, role);
    try { world.structureManager.place(`qol:babel_${role}`, dim, { x: ox, y: -64, z: oz }, {}); for (const [x, y, z] of SEAMS[role]) cmd(dim, `setblock ${ox + x} ${y} ${oz + z} air`); }
    catch (e) { failed.push(`${role}: ${e && e.message ? e.message : e}`); }
  }
  return failed;
}
/** T13, seen on the official server 1.26.71 (2026-12-30): world generation places only the MIDDLE piece of the nine, turned any way; no rim, no gate lamps, so the dig never began.
 *  The middle is taken away and the whole tower is placed in its stead, unturned, like "Build Babel here". */
export function completeTower(dim, at) {
  const s = { x: at.x, z: at.z, rot: 0 };
  for (let y = -64; y < 320; y += 8) cmd(dim, `fill ${s.x - 32} ${y} ${s.z - 32} ${s.x + 31} ${y + 7} ${s.z + 31} air`);
  const failed = placePieces(dim, s);
  if (failed.length) for (const p of near(s, DIG_NEAR)) say(p, `§cThe tower shudders and stays half buried. §8[Babel ${failed[0]}]`);
  return failed.length ? undefined : s;
}

// Cheats > Babel > "Build Babel here": the same pieces placed by hand 120 blocks east, then dug like a generated one.
export function placeTower(player) {
  const sm = world.structureManager, dim = overworld();
  if (!sm || typeof sm.place !== "function") { say(player, "§cNo structureManager in this script API. Tell Claude this exact line."); return false; }
  if (dig || placing) { say(player, "§7A dig is already running."); return false; }
  const s = { x: Math.round((player.location.x + 120) / 16) * 16, z: Math.round(player.location.z / 16) * 16, rot: 0 };
  areas(dim, s, true);
  placing = true;
  say(player, "§7§oA mirage to the east...");
  let waited = 0;
  const wait = system.runInterval(timed("babel", () => {
    waited += 5;
    if (!loaded(dim, s) && waited < 1200) return;
    system.clearRun(wait);
    placing = false;
    const failed = placePieces(dim, s);
    if (failed.length) { areas(dim, s, false); say(player, `§cThe tower shudders and crumbles. §8[Babel ${failed[0]}]`); return; }
    startDig(s);
  }), 5);
  return true;
}

export function whereBabel(player) {
  const a = babelSites().filter((s) => s.st !== "no");
  if (!a.length) { say(player, "§7No tower is known to you yet. Explore: they stand in plains, deserts and savannas."); return; }
  const p = player.location;
  const best = a.map((s) => ({ s, d: Math.hypot(s.x - p.x, s.z - p.z) })).sort((u, v) => u.d - v.d)[0];
  const dx = best.s.x - p.x, dz = best.s.z - p.z;
  const dir = (Math.abs(dx) > 2 * Math.abs(dz) ? (dx > 0 ? "east" : "west") : Math.abs(dz) > 2 * Math.abs(dx) ? (dz > 0 ? "south" : "north") : (dz > 0 ? "south" : "north") + (dx > 0 ? "-east" : "-west"));
  say(player, `§6A mighty tower: x ${best.s.x}, z ${best.s.z}, about ${Math.round(best.d)} blocks ${dir} of you.`);
}

export function babelReset() { scanned.clear(); dig = placing = pending = tall = probe = undefined; }   // test hook
export const digging = () => dig;
export function initBabel() {
  let first = true, n = 0;
  system.runInterval(timed("babel", () => {
    try {
      if (first) { first = false; try { const d = overworld(); for (let k = 0; k < 9; k++) cmd(d, `tickingarea remove qolbabel${k}`); cmd(d, "tickingarea remove qolbabelp"); } catch {} }   // leftovers of an interrupted dig
      scanTick();
      if (++n % 2 === 0) floorsTick(babelSites());       // 2.3.1: fill the rooms near the players (every 40 ticks)
      housesTick();
    } catch (e) { warnOnce("babel-tick", e); }
  }), 20);
  system.runInterval(timed("babel", () => { try { digTick(system.currentTick); } catch (e) { warnOnce("babel-dig", e); } }), 1);
}
