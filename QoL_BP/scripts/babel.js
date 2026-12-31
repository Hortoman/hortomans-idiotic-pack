import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { showBanner } from "./events.js";
import { floorsTick, rotate } from "./babel_floors.js";
import { MARK_Y } from "./babel_rooms.js";
import { graded, column } from "./blend.js";
import { HALF, UNDER, townPlan, townElement } from "./babel_town.js";
import { timed } from "./ruler.js";

// ---------------------------------------------------------------------------------------------------------------------
// THE TOWER OF BABEL. Spec: .synaptic/knowledge/game/babel.md. Version 3 (T40, 2026-12-30).
//   1. WORLD GENERATION places the middle piece of nine (it never makes the other eight, seen on the official server 1.26.71), so the tower stands on the horizon.
//   2. This script finds it by the gold hidden under the summit's floor, loads its ground, and places all nine whole pieces: tower AND open pit, since a piece placed by script
//      takes the ground away where it holds air. Nothing is dug layer by layer any more.
//   3. The land round the rim is eased down or up to it, a ruined town grows round it (babel_town.js), and the mazes are filled as players come near (babel_floors.js).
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
  putSite({ ...s, st: "building", n: job.step, rim: RIM, lv: undefined, from: undefined, looked: undefined, h: undefined, t: site.v === VERSION ? site.t : undefined });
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

// ---- the ruined town round the pit (babel_town.js plans and builds it, one element at a time, the nearest to a player first)
export const TOWN_NEAR = 90, TOWN_PER_TICK = 60;
let town;                        // the element being built: { s, i, queue }
const wet = (dim, x, z) => /water|ice$/.test(block(dim, x, top(dim, x, z)?.y + 1, z)?.typeId ?? "") || /water|ice$/.test(top(dim, x, z)?.typeId ?? "");
const look = (dim) => (x, z) => { const g = groundAt(dim, x, z); return g && { ...g, over: block(dim, x, g.y + 1, z)?.typeId }; };
export function townTick() {
  const dim = overworld();
  if (town) { for (let k = 0; k < TOWN_PER_TICK && town.queue.length; k++) cmd(dim, town.queue.shift()); if (town.queue.length) return; town = undefined; return; }
  for (const s of babelSites()) {
    if (s.st !== "done" || s.v !== VERSION || s.h || !near(s, HALF + TOWN_NEAR).length) continue;      // `h`: the ring of houses of 2.72.0 stands there
    const plan = townPlan(s), got = s.t ?? "", who = near(s, HALF + TOWN_NEAR), far = (q) => Math.min(...who.map((p) => Math.hypot(p.location.x - s.x - (q.x1 + q.x2) / 2, p.location.z - s.z - (q.z1 + q.z2) / 2)));
    const next = plan.list.map((q, i) => [got[i] === "1" ? 1e9 : far(q), i]).filter(([d]) => d < TOWN_NEAR).sort((a, b) => a[0] - b[0]);
    for (const [, i] of next.slice(0, 12)) {
      const queue = townElement(s, plan, plan.list[i], look(dim)); if (!queue) continue;                // its ground is not loaded: another one first
      putSite({ ...s, t: (got.padEnd(plan.list.length, "0").slice(0, i) + "1" + got.padEnd(plan.list.length, "0").slice(i + 1)) });      // noted first: half a wall is better than a house built twice
      town = { s, i, queue }; return;
    }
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

export const direction = (dx, dz) => (Math.abs(dx) > 2 * Math.abs(dz) ? (dx > 0 ? "east" : "west") : Math.abs(dz) > 2 * Math.abs(dx) ? (dz > 0 ? "south" : "north") : (dz > 0 ? "south" : "north") + (dx > 0 ? "-east" : "-west"));
export function whereBabel(player) {
  const a = babelSites().filter((s) => s.st !== "no");
  if (!a.length) { say(player, "§7No tower is known to you yet. Explore: they stand in plains, deserts and savannas."); return; }
  const p = player.location;
  const best = a.map((s) => ({ s, d: Math.hypot(s.x - p.x, s.z - p.z) })).sort((u, v) => u.d - v.d)[0];
  const dx = best.s.x - p.x, dz = best.s.z - p.z;
  const dir = direction(dx, dz);
  say(player, `§6A mighty tower: x ${best.s.x}, z ${best.s.z}, about ${Math.round(best.d)} blocks ${dir} of you.`);
}

export function babelReset() { scanned.clear(); town = job = tall = probe = undefined; }   // test hook
export const building = () => job;
export function initBabel() {
  let first = true, n = 0;
  system.runInterval(timed("babel", () => {
    try {
      if (first) { first = false; try { const d = overworld(); for (let k = 0; k < 2; k++) cmd(d, `tickingarea remove qolbabel${k}`); cmd(d, "tickingarea remove qolbabelp"); } catch {} }   // leftovers of an interrupted build
      scanTick();
      if (++n % 2 === 0) floorsTick(babelSites());       // fill the rooms near the players (every 40 ticks)
    } catch (e) { warnOnce("babel-tick", e); }
  }), 20);
  system.runInterval(timed("babel", () => { try { towerTick(); if (!job && system.currentTick % 4 === 0) townTick(); } catch (e) { warnOnce("babel-build", e); } }), 1);
}
