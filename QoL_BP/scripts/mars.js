// FOR CLAUDE: read ../HANDOFF.md and docs/MARS.md first. MARS (2.11.0): the game side of ONE FLAT CONTINUOUS MARS; maths and terrain are in marsgeo.js (+ mars_data.js), the alien
// complex is data in mars_complex.js.
// - The dimension `qol:mars` is a custom VOID dimension (dimensions/mars.json). This script BUILDS the land chunk by chunk around whoever is there, with `fill` commands, remembered in world
//   properties "qol:mars3_<rx>_<rz>" (32 x 32 chunk regions, one '0'/'1' per chunk). Nothing is regenerated, so what you dig stays dug. A chunk's chests are filled and its aliens
//   spawned once, when the chunk is built.
// - East-west the map wraps: past the wrap line the player is moved one map width, onto identical ground (built ahead with a ticking area).
// - Whenever the destination is not built yet, the player HOVERS above it (held by teleport) until the ground exists. His own presence loads the chunks.
// - Getting there: menu Beta > Mars, `/scriptevent qol:mars go`, or the saucer's abduction (wakes up in a cell). Home: a crafted Tantalum Return Pad (portal.js), the menu, `/scriptevent qol:mars home`, or die.
// NOT TESTED IN GAME beyond: the 2.9.0 / 2.10.0 dimension loaded and the terrain looked good (owner, 2026-12-23).
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";
import * as G from "./marsgeo.js";
import * as C from "./mars_complex.js";
import * as T from "./mars_towns.js";
import * as F from "./mars_factory_data.js";
import * as Q from "./mars_posts.js";
import { rank, spotOf, rushReady, rushRun, rushNeed, rushHeld } from "./rush.js";

export const MARS_ID = "qol:mars", FOG_ID = "qol:mars_fog", BUILT_KEY = "qol:mars3_", HOME_KEY = "qol:mars_home", ON_KEY = "qol:on_mars";
export const RADIUS = 5, RUSH_RADIUS = 10, RUSH_AREA = "qolmarsrush", CMDS_PER_TICK = 200, HOVER_LIMIT = 1200, SEAM_NEAR = 200, SEAM_AREA = "qolmarsseam", VISTA_AREA = "qolmarsvista";
export const PAD = { x: Math.floor(G.LANDING.x), z: Math.floor(G.LANDING.z) };

export function marsDim() {
  try { const d = world.getDimension(MARS_ID); return d && d.id === MARS_ID ? d : undefined; } catch { return undefined; }
}
// top of the natural ground at a dimension position (undefined off the map)
export function topAt(x, z) {
  if (!G.inMap(x, z)) return undefined;
  return G.heightIn(Math.floor(x) + 0.5 - G.X0, Math.max(0.5, Math.min(G.HZ - 0.5, Math.floor(z) + 0.5 - G.Z0)));
}

// ---- built-map (persisted per region)
const regions = new Map(), changed = new Set();
const keyOf = (cx, cz) => BUILT_KEY + (cx >> 5) + "_" + (cz >> 5);
function region(cx, cz) {
  const k = keyOf(cx, cz); let r = regions.get(k);
  if (!r) { let s; try { s = world.getDynamicProperty(k); } catch {} r = typeof s === "string" && s.length === 1024 ? s.split("") : new Array(1024).fill("0"); regions.set(k, r); }
  return r;
}
export const isBuilt = (cx, cz) => region(cx, cz)[(cz & 31) * 32 + (cx & 31)] !== "0";   // "1" ground, "2" ground and the land below it
function setBuilt(cx, cz, v = "1") { region(cx, cz)[(cz & 31) * 32 + (cx & 31)] = v; changed.add(keyOf(cx, cz)); }
export function saveBuilt() { for (const k of changed) { try { world.setDynamicProperty(k, regions.get(k).join("")); changed.delete(k); } catch (e) { warnOnce("mars-save", e); } } }

// ---- the builder: one chunk at a time, CMDS_PER_TICK commands per tick
let queue = [], job;
export function plan(spots, far = []) {   // chunks wanted around the given positions [{x, z, r, yaw}], in the order of `rank` (rush.js); far = chunks for afterwards
  const want = new Map();
  for (const s of spots) {
    const cx = Math.floor(s.x / 16), cz = Math.floor(s.z / 16);
    for (let dx = -s.r; dx <= s.r; dx++) for (let dz = -s.r; dz <= s.r; dz++) {
      const x = cx + dx, z = cz + dz, k = x + "," + z, d = rank(x * 16, z * 16, 16, s) - (Math.abs(dx) < 2 && Math.abs(dz) < 2 ? 1000 : 0);   // the nine under and round his feet before all: a held player is let down on them
      if (G.inMap(x * 16 + 8, z * 16 + 8) && !isBuilt(x, z) && !(want.get(k)?.d <= d)) want.set(k, { cx: x, cz: z, d });
    }
  }
  for (const [x, z] of far) if (!want.has(x + "," + z) && !isBuilt(x, z)) want.set(x + "," + z, { cx: x, cz: z, d: 1e6 });
  queue = [...want.values()].sort((a, b) => a.d - b.d);
  return queue.length;
}
const loaded = (dim, cx, cz) => { try { return !!dim.getBlock({ x: cx * 16 + 1, y: 1, z: cz * 16 + 1 }) && !!dim.getBlock({ x: cx * 16 + 14, y: 1, z: cz * 16 + 14 }); } catch { return false; } };
export const command = (b) => `fill ${b[0]} ${b[1]} ${b[2]} ${b[3]} ${b[4]} ${b[5]} ${b[6]}`;
export function buildTick(dim) {
  if (job && !loaded(dim, job.cx, job.cz)) job = undefined;   // walked away: started again later
  if (!job) {
    const i = queue.findIndex((q) => !isBuilt(q.cx, q.cz) && loaded(dim, q.cx, q.cz));
    if (i < 0) return false;
    const [q] = queue.splice(i, 1);
    const c = G.chunkBoxes(q.cx, q.cz, (a, b) => T.boxesFor(a, b));
    if (!c) return false;
    const [x, z] = [q.cx * 16, q.cz * 16], wipe = C.wiped(PAD).some(([a, b]) => a === q.cx && b === q.cz) ? [[1, 100], [101, 210]].map(([a, b]) => [x, a, z, x + 15, b, z + 15, "air"]) : [];
    job = { cx: q.cx, cz: q.cz, boxes: [...wipe, ...c.boxes], at: 0, failed: 0 };
  }
  for (let k = 0; k < CMDS_PER_TICK && job.at < job.boxes.length; k++, job.at++) {
    try { dim.runCommand(command(job.boxes[job.at])); } catch (e) { job.failed++; warnOnce("mars-fill", e); }
  }
  if (job.at >= job.boxes.length) {
    const piece = C.pieceAt(job.cx, job.cz, PAD);
    if (piece) { try { world.structureManager.place(piece.id, dim, { x: piece.x, y: piece.y, z: piece.z }); } catch (e) { warnOnce("mars-temple", e); } }
    setBuilt(job.cx, job.cz); layFactory(dim, job.cx, job.cz); digBelow(dim, job.cx, job.cz); try { furnish(dim, job.cx, job.cz); } catch (e) { warnOnce("mars-furnish", e); } job = undefined; }
}
// the abandoned factory on the south wall of Argyre (mars_factory.py): its chunks are "3" once it stands; land that was built before gets it when somebody comes near
const factoryPieces = new Map(F.PIECES.map(([i, j, y]) => [`${i},${j}`, { id: `qol:factory_${i}_${j}`, y }]));
export const factoryAt = (cx, cz) => factoryPieces.get(`${cx - (PAD.x + F.CORNER[0]) / 16},${cz - (PAD.z + F.CORNER[1]) / 16}`);
function layFactory(dim, cx, cz) {
  const p = factoryAt(cx, cz); if (!p) return false; try { world.structureManager.place(p.id, dim, { x: cx * 16, y: p.y, z: cz * 16 }); } catch (e) { warnOnce("mars-factory", e); return false; }
  for (const [dx, y, dz, loot] of F.CHESTS) { const at = { x: PAD.x + dx, y, z: PAD.z + dz }; if (at.x >> 4 !== cx || at.z >> 4 !== cz) continue; try { const b = dim.getBlock(at); b?.setType?.("minecraft:chest"); const inv = b?.getComponent("minecraft:inventory")?.container; if (inv) for (const [id, n] of C.LOOT[loot]) inv.addItem(new ItemStack(id, n)); } catch (e) { warnOnce("mars-factory-chest", e); } }
  setBuilt(cx, cz, "3"); return true;
}
/** Cheats: the factory is laid again from its files, chunk by chunk as somebody comes near */
export function rebuildFactory() { for (const [i, j] of F.PIECES) { const cx = (PAD.x + F.CORNER[0]) / 16 + i, cz = (PAD.z + F.CORNER[1]) / 16 + j; if (isBuilt(cx, cz)) setBuilt(cx, cz, "1"); } saveBuilt(); }
// 2.77.0: the land below the temple, laid into the finished ground
function digBelow(dim, cx, cz) {
  const b = C.belowAt(cx, cz, PAD); if (!b) return;
  const x = cx * 16, z = cz * 16;
  for (const [y1, y2] of b.air) { try { dim.runCommand(command([x, y1, z, x + 15, y2, z + 15, "air"])); } catch (e) { warnOnce("mars-below", e); } }
  for (const [id, y] of b.pieces) { try { world.structureManager.place(id, dim, { x, y, z }); } catch (e) { warnOnce("mars-below", e); } }
  setBuilt(cx, cz, "2");
}
// ground from before 2.77.0 gets it too, when somebody comes near: one chunk at a time
export function olderGround(dim, players) {
  for (const p of players) {
    const cx = Math.floor(p.location.x / 16), cz = Math.floor(p.location.z / 16);
    for (let dx = -RADIUS; dx <= RADIUS; dx++) for (let dz = -RADIUS; dz <= RADIUS; dz++) {
      const x = cx + dx, z = cz + dz; if (factoryAt(x, z) && region(x, z)[(z & 31) * 32 + (x & 31)] === "1" && loaded(dim, x, z)) { layFactory(dim, x, z); return true; }
      if (!C.belowAt(x, z, PAD) || region(x, z)[(z & 31) * 32 + (x & 31)] !== "1" || !loaded(dim, x, z)) continue;
      digBelow(dim, x, z);
      const [gx, gy, gz] = C.HELL, a = Math.max(x * 16, PAD.x + gx - 2), b = Math.min(x * 16 + 15, PAD.x + gx + 2);   // the gate was still shut in 2.76.0
      if (a <= b && Math.floor((PAD.z + gz + 2) / 16) === z) { try { dim.runCommand(command([a, gy, PAD.z + gz + 2, b, gy + 5, PAD.z + gz + 3, "air"])); } catch (e) { warnOnce("mars-gate", e); } }
      try { furnish(dim, x, z, true); } catch (e) { warnOnce("mars-furnish", e); } return true;
    }
  }
  return false;
}
let settler;   // aliens.js hands in how a house gets its alien (it imports this file, so not the other way round)
export const onHouse = (fn) => { settler = fn; };
// chests and aliens of the complex and of the towns that stand in this chunk (a chunk is built once, so this happens once)
function furnish(dim, cx, cz, onlyBelow = false) {
  const inChunk = (x, z) => Math.floor(x / 16) === cx && Math.floor(z / 16) === cz;
  const skip = (at) => !inChunk(at.x, at.z) || (onlyBelow && !C.isBelow(at, PAD));
  for (const c of C.chests) {
    const at = { x: PAD.x + c.dx, y: c.y, z: PAD.z + c.dz }; if (skip(at)) continue;
    try { const b = dim.getBlock(at); if (b && b.typeId !== "minecraft:chest") b.setType?.("minecraft:chest"); const inv = b?.getComponent("minecraft:inventory")?.container; if (inv) for (const [id, n] of C.LOOT[c.loot]) inv.addItem(new ItemStack(id, n)); } catch (e) { warnOnce("mars-chest", e); }
  }
  for (const s of C.spawns) {
    const at = { x: PAD.x + s.dx, y: s.y, z: PAD.z + s.dz }; if (skip(at)) continue;
    try { dim.spawnEntity(s.id, at); } catch (e) { warnOnce("mars-alien", e); }
  }
  if (onlyBelow) return;
  for (const s of T.stocksIn(cx, cz)) {   // 2.17.0: what a town leaves lying about: coltan in the furnaces, redstone in the barrel
    try { const inv = dim.getBlock(s.at)?.getComponent("minecraft:inventory")?.container; if (inv) for (const [slot, id, n] of s.items) inv.setItem(slot, new ItemStack(id, n)); } catch (e) { warnOnce("mars-stock", e); }
  }
  const mx0 = cx * 16 - G.X0, mz0 = cz * 16 - G.Z0, here = (q) => dim.getBlock({ x: cx * 16 + q.i, y: q.y, z: cz * 16 + q.k });          // camps, huts and the signs at the crossroads
  for (const q of Q.stocksIn(mx0, mz0, G.groundAt)) { try { const inv = here(q)?.getComponent("minecraft:inventory")?.container; if (inv) for (const [id, n] of C.LOOT[q.loot]) inv.addItem(new ItemStack(id, n)); } catch (e) { warnOnce("mars-post", e); } }
  for (const q of Q.signsIn(mx0, mz0, G.groundAt)) { try { here(q)?.getComponent("minecraft:sign")?.setText(q.text); } catch (e) { warnOnce("mars-sign", e); } }
  for (const h of T.housesIn(cx, cz)) { try { settler?.(dim, h); } catch (e) { warnOnce("mars-town", e); } }
}
export const pendingJobs = () => queue.length + (job ? 1 : 0);
export function ready(x, z, r) {
  const cx = Math.floor(x / 16), cz = Math.floor(z / 16); let ok = 0, all = 0;
  for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) { if (!G.inMap((cx + dx) * 16 + 8, (cz + dz) * 16 + 8)) continue; all++; if (isBuilt(cx + dx, cz + dz)) ok++; }
  return { ok, all, done: ok === all };
}

// ---- going and coming back
const hover = new Map();   // hover: player id -> { x, y, z, yaw, t0, hello }
const say = (p, m) => { try { p.sendMessage(m); } catch {} };
const bar = (p, m) => { try { p.onScreenDisplay.setActionBar(m); } catch {} };
const run = (p, c) => { try { p.runCommand(c); } catch {} };
const soft = (p, t) => { try { p.addEffect("slow_falling", t, { showParticles: false }); } catch {} };
export function marsPrepare() { return !!marsDim(); }
function rememberHome(p) {
  if (p.dimension.id === MARS_ID) return;
  const l = p.location; try { p.setDynamicProperty(HOME_KEY, JSON.stringify({ d: p.dimension.id, x: Math.floor(l.x) + 0.5, y: Math.floor(l.y), z: Math.floor(l.z) + 0.5 })); } catch {}
}
// Put the player at (x, z) on Mars: at once when the ground exists, otherwise hovering above until it does. atY = stand there instead of on the ground (rooms of the complex).
function goTo(player, dim, x, z, yaw, hello, atY) {
  const built = ready(x, z, 1).done, ground = atY ?? topAt(x, z) + 1.2, y = built ? ground : Math.max(topAt(x, z) + 2, ground);
  const o = { dimension: dim }; if (yaw !== undefined) o.rotation = { x: 0, y: yaw };
  try { player.teleport({ x, y, z }, o); } catch (e) { warnOnce("mars-go", e); return false; }
  soft(player, 100);
  if (built) { hover.delete(player.id); if (hello) say(player, hello); } else hover.set(player.id, { x, y, z, to: ground, t0: system.currentTick, hello });
  return true;
}
/** Start the trip to Mars. Returns false (and says why) when the game has no Mars dimension. home = optional {d,x,y,z} to come back to instead of where he stands now.
 *  cell = arrive locked in the complex (the abduction). */
export function marsEnter(player, home, cell, spot) {
  const dim = marsDim();
  if (!dim) { say(player, "§cThis game could not open the Mars dimension (it needs Minecraft 26.50 or newer). Tell Claude you saw this message."); return false; }
  if (player.dimension.id === MARS_ID) { say(player, "§7You are already on Mars."); return false; }
  if (home) { try { player.setDynamicProperty(HOME_KEY, JSON.stringify(home)); } catch {} } else rememberHome(player);
  const went = cell
    ? goTo(player, dim, PAD.x + C.CELL.dx + 0.5, PAD.z + C.CELL.dz + 0.5, 180, "§8§oYou wake up in a cell. One of the bars feels loose.", C.CELL.y + 0.2)
    : spot ? goTo(player, dim, spot.x, spot.z, undefined, "§c§lMARS.§r §7Back where you left off.", spot.y)
    : goTo(player, dim, PAD.x + 0.5, PAD.z + 0.5, 0, "§c§lMARS.§r §7Walk south between the sphinxes: steps, the bridge, the temple. To get home: coltan in a furnace, then a §bMartian Beacon§7 (8 tantalum round 1 redstone).");
  if (!went) return false;
  try { player.setDynamicProperty(ON_KEY, true); } catch {}
  run(player, `fog @s push ${FOG_ID} qol_mars`);
  return true;
}
// Sights (menu): [title, latitude, longitude]
export const SPOTS = { olympus: ["Olympus Mons", 17.2, 226.2], pavonis: ["Pavonis Mons", -1.0, 247], canyon: ["The canyon floor", -10.5, 287], hellas: ["Hellas basin", -42, 70], pole: ["The north pole", 85, 280] };
// Test jumps inside the temple: [title, key of its place in mars_tomb_data.js]
export const SITES = { stairs: ["The balcony over the canyon", "stairs"], court: ["The court of the temple", "court"], hall: ["The great hall", "hall"], cell: ["The aliens' cells", "cell"], pharaoh: ["The hall of the coffin", "coffin"], gate: ["The gate under the coffin", "gate"], below: ["Below. Mind your step", "balcony"], stand: ["The summoning place", "stand"], skull: ["The skull", "skull"], mines: ["The mines", "mines"], factory: ["The gate of the factory", "factory_gate"], factory_hall: ["The hall", "factory_hall"], factory_bridge: ["The bridge over the pit", "factory_bridge"], factory_gallery: ["The gallery", "factory_gallery"], factory_quarry: ["The quarry under the cliff", "factory_quarry"] };
/** Cheats > Mars > "Rebuild the temple": its chunks are forgotten, so the ground and today's temple are laid again as somebody comes near. */
export function rebuildTemple(player) {
  const dim = marsDim();
  if (!dim || player.dimension.id !== MARS_ID) { say(player, "§7Go to Mars first."); return false; }
  for (const [cx, cz] of C.wiped(PAD)) { region(cx, cz)[(cz & 31) * 32 + (cx & 31)] = "0"; changed.add(keyOf(cx, cz)); }
  saveBuilt();
  return goTo(player, dim, PAD.x + 0.5, PAD.z + 0.5, 0, "§7The temple rises again. Go towards it: it is built as you come near.");
}
/** The nearest mouth of a lava tube, green hall or fallen-in hollow round a place: { x, y, z } or undefined. */
export function wonder(key, x, z) {
  const mx = x - G.X0, mz = z - G.Z0; let best, d = Infinity;
  if (key === "tube") {
    for (let i = 0; i < 32; i++) for (let j = 0; j < 16; j++) { const t = G.tubeAt(i, j); if (!t) continue; const [a, y, b] = t.pts[2], X = i * 256 + a, Z = j * 256 + b, n = Math.hypot(X - mx, Z - mz); if (n < d) { d = n; best = { x: G.X0 + X, y: y + 2, z: G.Z0 + Z }; } }
    return best;
  }
  if (LANDFORMS.includes(key)) {
    for (let r = 0; r <= 4200 && !best; r += 40) for (let a = 0; a < Math.max(1, r / 7); a++) {
      const t = (a / Math.max(1, r / 7)) * 6.283, X = Math.floor(mx + r * Math.cos(t)) + 0.5, Z = Math.floor(mz + r * Math.sin(t)) + 0.5; if (Z < 80 || Z > G.HZ - 80) continue;
      const f = G.forms.kindAt(X, Z); if (f.w < 0.9 || f.kind !== (key === "lake" ? "dry" : key) || (key === "lake" && G.forms.skin(X, Z, 0)?.under !== "white_terracotta")) continue;
      best = { x: G.X0 + X, y: G.heightIn(((X % G.W) + G.W) % G.W, Z) + 3, z: G.Z0 + Z }; break;
    }
    return best;
  }
  for (let r = 0; r <= 4000 && !best; r += 32) for (let a = 0; a < Math.max(1, r / 6); a++) {
    const t = (a / Math.max(1, r / 6)) * 6.283, X = Math.floor(mx + r * Math.cos(t)), Z = Math.floor(mz + r * Math.sin(t)); if (Z < 60 || Z > G.HZ - 60) continue;
    const c = G.deep.at(X, Z); if (c && !c.lake && (key === "hollow" ? c.open && c.floor < 40 : !c.open && c.room > 34)) { best = { x: G.X0 + X, y: c.floor + 1.2, z: G.Z0 + Z }; break; }
  }
  return best;
}
export const LANDFORMS = ["bad", "broken", "dune", "lake"];
export const WONDERS = { bad: "Badlands on the canyon rim", broken: "Broken land", dune: "Dunes", lake: "A lake that dried up long ago", tube: "A lava tube. It goes a long way down", deep: "The green underworld", hollow: "Red forest above, green below" };
export function marsGo(player, key) {
  const dim = marsDim();
  if (!dim || player.dimension.id !== MARS_ID) { say(player, "§7Go to Mars first."); return false; }
  if (T.VARIANTS.includes(key)) {
    const t = T.nearestTown(key, player.location.x, player.location.z);
    if (!t) { say(player, `§7No ${key} town on this map.`); return false; }
    return goTo(player, dim, t.x + 0.5, t.z + 0.5, undefined, `§7A ${key} town. If it is missing, the land here was built before 2.14.`, t.y + 1.2);
  }
  if (WONDERS[key]) { const w = wonder(key, player.location.x, player.location.z); return w ? goTo(player, dim, Math.floor(w.x) + 0.5, Math.floor(w.z) + 0.5, undefined, `§7${WONDERS[key]}.`, w.y) : false; }
  if (key === "seam") return goTo(player, dim, G.X0 + G.W - 12.5, G.Z0 + G.HZ / 2 + 0.5, -90, "§7The wrap line is a few steps ahead. Walk east: nothing should change.");
  if (SITES[key]) { const [title, place] = SITES[key], [dx, y, dz] = C.PLACES[place]; return goTo(player, dim, PAD.x + dx + 0.5, PAD.z + dz + 0.5, undefined, `§7${title}.`, y + 0.2); }
  const [title, lat, lon] = SPOTS[key], p = G.place(lat, lon);
  return goTo(player, dim, Math.floor(p.x) + 0.5, Math.floor(p.z) + 0.5, undefined, `§7${title}.`);
}
function leftMars(player) {   // effects and fog off, whatever way he got out (pad, death, command)
  try { player.setDynamicProperty(ON_KEY, false); } catch {}
  run(player, "fog @s remove qol_mars"); run(player, "fog @s remove qol_hell"); below.delete(player.id);
  try { player.removeEffect("jump_boost"); } catch {}
  hover.delete(player.id);
}
export function marsLeave(player) {
  if (player.dimension.id !== MARS_ID) { say(player, "§7You are not on Mars."); return false; }
  let h; try { h = JSON.parse(player.getDynamicProperty(HOME_KEY)); } catch {}
  let dim, to;
  try { if (h) { dim = world.getDimension(h.d.replace("minecraft:", "")); to = { x: h.x, y: h.y, z: h.z }; } } catch {}
  if (!dim) { dim = world.getDimension("overworld"); const s = world.getDefaultSpawnLocation(); to = { x: s.x + 0.5, y: s.y > 320 ? 100 : s.y, z: s.z + 0.5 }; }
  try { player.teleport(to, { dimension: dim }); } catch (e) { warnOnce("mars-leave", e); return false; }
  soft(player, 200);
  leftMars(player);
  say(player, "§a§oHome.");
  return true;
}

// While everybody stands still, land beyond the game's own reach is made too: the two best patches of 4 x 4 chunks that are not loaded are held by ticking areas until they are built.
const patches = new Map();               // patch "px,pz" -> its area's name
const PATCH = 4, SLOTS = 2;
let swept = false;                       // areas left over from before a restart are taken away once
export function rushAreas(dim, want = rushReady()) {
  if (!swept) { swept = true; for (let i = 0; i < SLOTS; i++) try { dim.runCommand(`tickingarea remove ${RUSH_AREA}${i}`); } catch {} }
  const todo = want ? new Set(queue.map((q) => (q.cx >> 2) + "," + (q.cz >> 2))) : new Set(); if (want && job) todo.add((job.cx >> 2) + "," + (job.cz >> 2));
  for (const [k, name] of patches) if (!todo.has(k)) { patches.delete(k); try { dim.runCommand(`tickingarea remove ${name}`); } catch {} }
  if (!want) return;
  for (const q of queue) {
    if (patches.size >= SLOTS) return;
    const px = q.cx >> 2, pz = q.cz >> 2, k = px + "," + pz; if (patches.has(k) || loaded(dim, q.cx, q.cz)) continue;
    const name = RUSH_AREA + [0, 1].find((i) => ![...patches.values()].includes(RUSH_AREA + i)), x = px * PATCH * 16, z = pz * PATCH * 16, w = PATCH * 16 - 1;
    patches.set(k, name); try { dim.runCommand(`tickingarea add ${x} 0 ${z} ${x + w} 0 ${z + w} ${name}`); } catch (e) { warnOnce("mars-rush", e); }
  }
}

// ---- on Mars
function holding(p, h, tick) {
  rushHeld(p.id);
  if (tick % 2 === 0) { try { p.teleport({ x: h.x, y: h.y, z: h.z }); } catch {} }
  if (tick % 20 === 0) soft(p, 100);
  const r = ready(h.x, h.z, 1);
  if (r.done) { hover.delete(p.id); try { p.teleport({ x: h.x, y: h.to, z: h.z }); } catch {} if (h.hello) say(p, h.hello); }
  else if (system.currentTick - h.t0 > HOVER_LIMIT) { say(p, `§cMars did not get built in time (${r.ok}/${r.all} chunks). Tell Claude these numbers.`); hover.delete(p.id); marsLeave(p); }
  else if (tick % 10 === 0) bar(p, `§6Preparing the ground ${r.ok}/${r.all}`);
}
// The wrap: near either end of the map the other end is kept loaded and built; past the line he is moved one map width.
let seam;   // the ticking area's "x z" ("" = none, undefined = unknown after a restart)
function seamArea(dim, players) {
  const p = players.find((q) => { const x = q.location.x - G.X0; return x < SEAM_NEAR || x > G.W - SEAM_NEAR; });
  let want = "";
  if (p) { const l = p.location, x = l.x - G.X0 < G.W / 2 ? l.x + G.W : l.x - G.W; want = `${Math.floor(x / 64) * 64} 0 ${Math.floor(l.z / 64) * 64}`; }
  if (want === seam) return;
  if (seam !== "") { try { dim.runCommand(`tickingarea remove ${SEAM_AREA}`); } catch {} }
  if (want) { try { dim.runCommand(`tickingarea add circle ${want} 4 ${SEAM_AREA}`); } catch (e) { warnOnce("mars-seam", e); } }
  seam = want;
}
// 2.76.0: from the landing one looks across the canyon at the temple, farther than the game keeps loaded: held by a ticking area until it is built once
let vistaOn;   // undefined = unknown after a restart
const farSide = () => { const out = [], x = (PAD.x + C.VISTA.x) >> 4, z = (PAD.z + C.VISTA.z) >> 4; for (let i = 0; i < C.VISTA.chunks; i++) for (let j = 0; j < C.VISTA.chunks; j++) out.push([x + i, z + j]); return out; };
export function vista(dim, players) {
  const near = players.some((p) => { const l = hover.get(p.id) ?? p.location; return Math.abs(l.x - PAD.x) < 130 && l.z - PAD.z > -90 && l.z - PAD.z < 130; });
  const todo = near ? farSide().filter(([x, z]) => !isBuilt(x, z)) : [], want = todo.length > 0;
  if (want !== vistaOn) {
    if (vistaOn !== false) { try { dim.runCommand(`tickingarea remove ${VISTA_AREA}`); } catch {} }
    const x = PAD.x + C.VISTA.x, z = PAD.z + C.VISTA.z, w = C.VISTA.chunks * 16 - 1;
    if (want) { try { dim.runCommand(`tickingarea add ${x} 0 ${z} ${x + w} 0 ${z + w} ${VISTA_AREA}`); } catch (e) { warnOnce("mars-vista", e); } }
    vistaOn = want;
  }
  return todo;
}
const otherSide = (l) => (l.x - G.X0 < SEAM_NEAR ? l.x + G.W : l.x - G.X0 > G.W - SEAM_NEAR ? l.x - G.W : undefined);
export function overSeam(p, dim) {
  const l = p.location, x = G.wrapX(l.x);
  if (x === undefined) return false;
  if (!ready(x, l.z, 2).done) return goTo(p, dim, x, l.z, undefined, undefined, Math.max(l.y, (topAt(x, l.z) ?? l.y) + 1.2));
  try { p.teleport({ x, y: l.y, z: l.z }, { keepVelocity: false }); } catch (e) { warnOnce("mars-wrap", e); return false; }
  soft(p, 20);
  return true;
}
const HELL_FOG = "qol:hell_fog", DEEP_FOG = "qol:deep_fog", below = new Map();   // player id -> the fog he stands in
// the green underworld's own air: under a roof and in a column of it
function airOf(l) {
  if (C.isBelow(l, PAD)) return HELL_FOG;
  if (l.y > 75 || !G.inMap(l.x, l.z)) return undefined;
  const c = G.deep.at(Math.floor(l.x) - G.X0, Math.floor(l.z) - G.Z0); return c && !c.open && l.y <= c.ceil + 1 ? DEEP_FOG : undefined;
}
function marsPlayer(p, dim, tick) {
  const h = hover.get(p.id);
  if (h) return holding(p, h, tick);
  if (tick % 2 === 0 && overSeam(p, dim)) return;
  const l = p.location;
  if (!G.inMap(l.x, l.z) || l.y < -8) {   // lost in the void (or dug through the crust): back up
    const ok = G.inMap(l.x, l.z);
    const x = ok ? l.x : Math.max(G.X0 + 3, Math.min(G.X0 + G.W - 3, l.x)), z = ok ? l.z : Math.max(G.Z0 + 3, Math.min(G.Z0 + G.HZ - 3, l.z));
    if (tick % 10 === 0 && goTo(p, dim, x, z)) say(p, "§7The void gives you back.");
    return;
  }
  if (tick % 20 === 0) {   // below the temple the air is another
    const air = airOf(l), was = below.get(p.id);
    if (air !== was) { if (was) run(p, "fog @s remove qol_hell"); if (air) { below.set(p.id, air); run(p, `fog @s push ${air} qol_hell`); } else below.delete(p.id); }
  }
  if (tick % 40 === 0) { try { p.addEffect("jump_boost", 100, { amplifier: 1, showParticles: false }); } catch {} }
}
export function marsTick(tick) {
  const players = world.getAllPlayers(), there = players.filter((p) => p.dimension.id === MARS_ID);
  if (tick % 20 === 0) for (const p of players) { try { if (p.dimension.id !== MARS_ID && p.getDynamicProperty(ON_KEY) === true) leftMars(p); } catch {} }
  if (!there.length) { if (tick % 100 === 0) { saveBuilt(); const d = seam || vistaOn || patches.size ? marsDim() : undefined; if (d) { seamArea(d, []); vista(d, []); rushAreas(d, false); } } return; }
  const dim = marsDim(); if (!dim) return;
  for (const p of there) { try { marsPlayer(p, dim, tick); } catch (e) { warnOnce("mars-player", e); } }
  if (tick % 10 === 0) {
    const r = rushReady() ? RUSH_RADIUS : RADIUS;
    plan(there.flatMap((p) => { const h = hover.get(p.id), s = { ...spotOf(p, h), r }, o = h ? undefined : otherSide(p.location); return o === undefined ? [s] : [s, { ...s, x: o }]; }), vista(dim, there));
    rushAreas(dim);
  }
  if (pendingJobs()) rushNeed(pendingJobs(), "Mars");
  if (tick % 20 === 0) seamArea(dim, there);
  if (tick % 5 === 0 && !job) olderGround(dim, there);
  try { if (!rushRun(() => buildTick(dim))) buildTick(dim); } catch (e) { warnOnce("mars-build", e); }
  if (tick % 100 === 0) saveBuilt();
}
export function marsForget(id) { hover.delete(id); below.delete(id); }

export function initMars() {
  system.afterEvents.scriptEventReceive.subscribe((ev) => {
    if (ev.id !== "qol:mars") return;
    const p = ev.sourceEntity; if (!p || p.typeId !== "minecraft:player") return;
    if (ev.message.trim() === "home") marsLeave(p); else marsEnter(p);
  });
}
// test hook: forget everything in memory (the saved world properties stay)
export function marsReset() { seam = undefined; vistaOn = undefined; patches.clear(); swept = false; regions.clear(); changed.clear(); queue = []; job = undefined; hover.clear(); }
