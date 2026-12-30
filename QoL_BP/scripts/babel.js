import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { showBanner } from "./events.js";
import { floorsTick, rotate } from "./babel_floors.js";
import { MARK_Y } from "./babel_rooms.js";
import { graded, column, levelOf, REACH } from "./blend.js";
import { timed } from "./ruler.js";

// ---------------------------------------------------------------------------------------------------------------------
// THE TOWER OF BABEL. Spec: .synaptic/knowledge/game/babel.md. Version 3 (T40, 2026-12-30).
//   1. WORLD GENERATION places the middle piece of nine (it never makes the other eight, seen on the official server 1.26.71), so the tower stands on the horizon.
//   2. This script finds it by the gold hidden under the summit's floor, loads its ground, and places all nine whole pieces: tower AND open pit, since a piece placed by script
//      takes the ground away where it holds air. Nothing is dug layer by layer any more.
//   3. The land round the rim is eased down or up to it, houses go up, and the mazes are filled as players come near (babel_floors.js).
export const TOWER_ROLES = { c: [1, 1], n: [0, 1], s: [2, 1], w: [1, 0], e: [1, 2], nw: [0, 0], ne: [0, 2], sw: [2, 0], se: [2, 2] };   // [row (z), col (x)]
export const TOWER_ORDER = ["c", "n", "s", "w", "e", "nw", "ne", "sw", "se"];
export const VERSION = 3, RIM = 64, OLD_CROWN_Y = 317, SCAN_R = 112, SCAN_CHUNKS = 24, NEAR = 220, TALL_Y = 150, WAIT = 1200, PIECE_EVERY = 20, SKIRT = 15, SKIRT_PER_TICK = 60;
const SITES = "qol:babelSites", TALL = /sandstone|mud|terracotta|brick|blackstone|lapis|calcite|diorite|quartz|soul_soil|deepslate|moss_block|gold_block/;
const scanned = new Set();       // "chunkX,chunkZ" already probed
let tall, probe, job;            // a very tall column seen from afar; the ticking area that looks at it; the one tower being placed
const probeArea = (dim, p) => { const x = Math.floor(p.x / 16) * 16 - 64, z = Math.floor(p.z / 16) * 16 - 64; cmd(dim, `tickingarea add ${x} 64 ${z} ${x + 143} 64 ${z + 143} qolbabelp`); };
const known = (p, r) => babelSites().some((s) => Math.abs(s.x - p.x) < r && Math.abs(s.z - p.z) < r);

export function babelSites() { try { const a = JSON.parse(world.getDynamicProperty(SITES) || "[]"); return Array.isArray(a) ? a : []; } catch { return []; } }
const saveSites = (a) => { try { world.setDynamicProperty(SITES, JSON.stringify(a)); } catch (e) { warnOnce("babel-save", e); } };
const same = (a, b) => Math.abs(a.x - b.x) < 32 && Math.abs(a.z - b.z) < 32;
function putSite(s) { const a = babelSites(), k = a.findIndex((q) => same(q, s)); if (k >= 0) a[k] = { ...a[k], ...s }; else a.push(s); saveSites(a); }
const say = (p, m) => { try { p.sendMessage(m); } catch {} };
function cmd(dim, c) { try { return dim.runCommand(c); } catch (e) { warnOnce("babelcmd", e); return null; } }
// in land that is not loaded the game may hand out a block that throws when it is READ, not when it is asked for. Such a block is no block
const readable = (b) => (b && b.typeId ? b : undefined);
const block = (dim, x, y, z) => { try { return readable(dim.getBlock({ x, y, z })); } catch { return undefined; } };
const top = (dim, x, z) => { try { return readable(dim.getTopmostBlock({ x, z })); } catch { return undefined; } };
const overworld = () => world.getDimension("overworld");
const near = (s, r) => world.getAllPlayers().filter((p) => { try { return p.dimension.id === "minecraft:overworld" && Math.abs(p.location.x - s.x) < r && Math.abs(p.location.z - s.z) < r; } catch { return false; } });

export { rotate };

// ---- finding a generated tower
/** The middle of a tower in the loaded chunks round (px, pz): four by four gold blocks at a fixed height, today's under the summit or the crown of an older version. */
export function findTower(dim, px, pz) {
  const c0x = Math.floor(px / 16), c0z = Math.floor(pz / 16), R = Math.ceil(SCAN_R / 16);
  let looked = 0;
  for (let ring = 0; ring <= R; ring++) for (let dx = -ring; dx <= ring; dx++) for (let dz = -ring; dz <= ring; dz++) {
    if (Math.max(Math.abs(dx), Math.abs(dz)) !== ring) continue;
    const x0 = (c0x + dx) * 16, z0 = (c0z + dz) * 16, key = `${c0x + dx},${c0z + dz}`;
    if (scanned.has(key) || !block(dim, x0 + 8, 0, z0 + 8)) continue;
    if (++looked > SCAN_CHUNKS) return undefined;
    scanned.add(key);
    for (let ox = 0; ox < 16; ox += 4) for (let oz = 0; oz < 16; oz += 4) for (const y of [MARK_Y, OLD_CROWN_Y]) {
      const gold = (x, z) => block(dim, x, y, z)?.typeId === "minecraft:gold_block";
      let mx = x0 + ox, mz = z0 + oz;
      if (!gold(mx, mz)) continue;
      for (let i = 0; i < 4 && gold(mx - 1, z0 + oz); i++) mx--;
      for (let i = 0; i < 4 && gold(mx, mz - 1); i++) mz--;
      return { x: mx + 2, z: mz + 2 };             // the gold is the cells -2..1 around the centre
    }
    const b = top(dim, x0 + 8, z0 + 8);
    if (b && b.y >= TALL_Y && TALL.test(b.typeId) && !known({ x: x0, z: z0 }, 112)) tall = { x: x0 + 8, z: z0 + 8, key };
  }
  return undefined;
}

// ---- placing it
const NOT_GROUND = /(leaves|_log|_wood|_stem|mushroom|bamboo|vine|short_grass|tall_grass|tallgrass|fern|flower|poppy|dandelion|tulip|orchid|allium|daisy|cornflower|bush|lily|rose|peony|lilac|snow_layer|water|:air|cactus|reeds|sugar_cane|pumpkin|melon_block)/;
export function groundAt(dim, x, z) {      // the natural surface under trees and plants: { y, id }
  let b = top(dim, x, z);
  for (let i = 0; b && i < 40 && NOT_GROUND.test(b.typeId); i++) b = block(dim, x, b.y - 1, z);
  return b ? { y: b.y, id: b.typeId, roof: top(dim, x, z).y } : undefined;
}
function areaOf(s, role) { const [row, col] = TOWER_ROLES[role]; return { ox: s.x - 96 + col * 64, oz: s.z - 96 + row * 64 }; }
let refused = "";                // what the game answered the last time it refused a ticking area
function areas(dim, s, add) {    // two halves of at most 100 chunks each: the game allows 10 areas in all
  refused = "";
  const w = s.x % 16 === 0 && s.z % 16 === 0 ? 112 : 96;
  [-w, 0].forEach((dz, n) => {
    if (!add) { cmd(dim, `tickingarea remove qolbabel${n}`); return; }
    try {
      const r = dim.runCommand(`tickingarea add ${s.x - w} 64 ${s.z + dz} ${s.x + w - 1} 64 ${s.z + dz + w - 1} qolbabel${n}`);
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
export const LOOK_EVERY = 10, ASK_AGAIN = 200, TELL_EVERY = 1200;
/** While the ground is not all there: say so, ask the game again, and say why when it takes long. */
function waitForGround(dim, d) {
  if (d.waited++ % LOOK_EVERY) return false;
  const n = missing(dim, d.s);
  if (!n) return true;
  for (const p of near(d.s, NEAR)) { try { p.onScreenDisplay.setActionBar(`§7Babel: loading the ground, ${n} chunks to go`); } catch {} }
  if (d.waited > ASK_AGAIN && d.waited % ASK_AGAIN === 1) { areas(dim, d.s, false); areas(dim, d.s, true); }
  if (d.waited > TELL_EVERY && d.waited % TELL_EVERY === 1) for (const p of near(d.s, NEAR)) say(p, `§eBabel cannot rise yet: ${n} chunks of its ground do not load.${refused ? ` §8[${refused}]` : ""} §eI keep trying; standing closer helps.`);
  return false;
}
/** What the pieces do not overwrite: anything of an older or turned tower above the pit's opening. In fills of at most 32768 blocks. */
export function clearAbove(dim, s) {
  for (let y = 111; y < 320; y += 14) for (const a of [-48, 0]) for (const b of [-48, 0]) cmd(dim, `fill ${s.x + a} ${y} ${s.z + b} ${s.x + a + 47} ${Math.min(319, y + 13)} ${s.z + b + 47} air`);
}
export function startTower(site) {
  if (job) return false;
  const s = { x: site.x, z: site.z, rot: 0, v: VERSION };
  job = { s, waited: 0, wait: 0, step: site.v === VERSION ? site.n ?? 0 : 0, skirt: 0 };
  putSite({ ...s, st: "building", n: job.step, rim: RIM, lv: undefined, from: undefined, looked: undefined });
  areas(overworld(), s, true);
  for (const p of near(s, 160)) say(p, "§7§oThe ground under the great tower begins to move.");
  return true;
}
const finish = (dim, s, st) => { areas(dim, s, false); putSite({ ...s, st }); job = undefined; };
export function towerTick() {
  const d = job; if (!d) return;
  const dim = overworld();
  if (d.wait > 0) { d.wait--; return; }
  if (d.step < TOWER_ORDER.length) {
    if (!waitForGround(dim, d)) return;
    d.waited = 0;
    if (d.step === 0) clearAbove(dim, d.s);
    for (const p of near(d.s, 130)) { try { p.addEffect("slow_falling", 200, { showParticles: false }); p.addEffect("resistance", 200, { amplifier: 4, showParticles: false }); } catch {} try { p.playSound("dig.sand", { volume: 1, pitch: 0.5 }); } catch {} }
    const role = TOWER_ORDER[d.step], { ox, oz } = areaOf(d.s, role);
    try { world.structureManager.place(`qol:babel_${role}`, dim, { x: ox, y: -64, z: oz }, {}); }
    catch (e) { for (const p of near(d.s, NEAR)) say(p, `§cThe tower shudders and stays half buried. §8[Babel ${role}: ${e?.message ?? e}]`); warnOnce("babel-place", e); finish(dim, d.s, "failed"); return; }
    d.step++; d.wait = PIECE_EVERY; putSite({ ...d.s, st: "building", n: d.step });
    for (const p of near(d.s, NEAR)) { try { p.onScreenDisplay.setActionBar(`§7Babel uncovers itself: ${d.step} of ${TOWER_ORDER.length}`); } catch {} }
    return;
  }
  for (let k = 0; k < SKIRT_PER_TICK && d.skirt < SKIRT_CELLS.length; k++, d.skirt++) easeColumn(dim, d.s, SKIRT_CELLS[d.skirt]);
  if (d.skirt < SKIRT_CELLS.length) return;
  finish(dim, d.s, "done");
  for (const p of near(d.s, 160)) { try { showBanner(p.id, system.currentTick, 11); } catch {} say(p, "§6§oThe ruins stand uncovered."); }
}
// the land round the rim: no cliff and no wall, a slope of its own soil that ends where the wild ground begins, never quite even
const SKIRT_CELLS = (() => { const out = []; for (let r = 1; r <= SKIRT; r++) for (let a = -96 - r; a <= 95 + r; a++) { out.push([a, -96 - r, r], [a, 95 + r, r]); if (a > -96 - r && a < 95 + r) out.push([-96 - r, a, r], [95 + r, a, r]); } return out; })();
export function easeColumn(dim, s, [cx, cz, r]) {
  const x = s.x + cx, z = s.z + cz, n = groundAt(dim, x, z);
  if (!n || wet(dim, x, z)) return;
  const bump = r > 2 ? ((Math.imul(x >> 2, 73856093) ^ Math.imul(z >> 2, 19349663)) >>> 5) % 3 - 1 : 0;      // the same for four blocks, so it reads as a hump and not as noise
  const to = graded([{ x1: s.x - 96, x2: s.x + 95, z1: s.z - 96, z2: s.z + 95, g: RIM - 1 }], x, z, n.y, SKIRT); if (to === n.y) return;
  const y = Math.max(Math.min(n.y, RIM - 1), Math.min(Math.max(n.y, RIM - 1), to + bump)), id = n.id.replace("minecraft:", "");
  for (const [y1, y2, b] of column(n.y, y, id, UNDER[id] ?? id, n.roof)) cmd(dim, `fill ${x} ${y1} ${z} ${x} ${y2} ${z} ${b}`);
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
    if (s.st !== "done" || s.rot === undefined || !near(s, NEAR).length) continue;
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

// ---- looking for towers, going on with a half placed one
export function scanTick() {
  if (job) { if (!near(job.s, NEAR).length) { areas(overworld(), job.s, false); job = undefined; } return; }   // walked away: goes on when he comes back
  const half = babelSites().find((s) => (s.st === "digging" || s.st === "building") && near(s, NEAR).length);
  if (half) { startTower(half); return; }
  const dim = overworld(), now = system.currentTick;
  const dropProbe = () => { cmd(dim, "tickingarea remove qolbabelp"); probe = undefined; };
  if (probe) {
    const found = findTower(dim, probe.x, probe.z);
    if (found) { dropProbe(); if (!known(found, 32)) startTower(found); }
    else if (now - probe.at > WAIT) { scanned.delete(probe.key); dropProbe(); }   // it never loaded: look at that chunk again later
    return;
  }
  for (const player of world.getAllPlayers()) {
    try {
      if (player.dimension.id !== "minecraft:overworld") continue;
      tall = undefined;
      const found = findTower(player.dimension, player.location.x, player.location.z);
      if (found && !known(found, 32)) { startTower(found); return; }
      if (tall) { probe = { ...tall, at: now }; probeArea(dim, probe); return; }
    } catch (e) { warnOnce("babel-scan", e); }
  }
}
// Cheats > Babel > "Rebuild the nearest tower": puts today's tower in the place of an older one
export function rebuildBabel(player) {
  const l = player.location, s = babelSites().filter((q) => near(q, NEAR).length).sort((a, b) => Math.hypot(a.x - l.x, a.z - l.z) - Math.hypot(b.x - l.x, b.z - l.z))[0];
  if (!s) { say(player, "§7No tower I know is near you."); return false; }
  if (job) { say(player, "§7The tower is busy."); return false; }
  return startTower({ x: s.x, z: s.z });
}
// Cheats > Babel > "Build Babel here": the same tower 120 blocks east.
export function placeTower(player) {
  if (typeof world.structureManager?.place !== "function") { say(player, "§cNo structureManager in this script API. Tell Claude this exact line."); return false; }
  if (job) { say(player, "§7A tower is already rising."); return false; }
  say(player, "§7§oA mirage to the east...");
  return startTower({ x: Math.round((player.location.x + 120) / 16) * 16, z: Math.round(player.location.z / 16) * 16 });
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

export function babelReset() { scanned.clear(); job = tall = probe = undefined; }   // test hook
export const building = () => job;
export function initBabel() {
  let first = true, n = 0;
  system.runInterval(timed("babel", () => {
    try {
      if (first) { first = false; try { const d = overworld(); for (let k = 0; k < 2; k++) cmd(d, `tickingarea remove qolbabel${k}`); cmd(d, "tickingarea remove qolbabelp"); } catch {} }   // leftovers of an interrupted build
      scanTick();
      if (++n % 2 === 0) floorsTick(babelSites());       // fill the rooms near the players (every 40 ticks)
      housesTick();
    } catch (e) { warnOnce("babel-tick", e); }
  }), 20);
  system.runInterval(timed("babel", () => { try { towerTick(); } catch (e) { warnOnce("babel-build", e); } }), 1);
}
