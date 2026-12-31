import { world, system, ItemStack, BlockPermutation } from "@minecraft/server";
import { warnOnce, isCreative } from "./util.js";
import { raidSpot, registerPopulator } from "./anthill.js";
import { soldierStep, onCells } from "./colony.js";
import { porterStep, isPorter } from "./porter.js";
import { layCrumbs } from "./crumbs.js";
import { timed } from "./ruler.js";

// The ant colony (worker, soldier, larva; the queen is in queen.js). Everything here is script logic around the data-driven pieces:
//   entities  qol:worker_ant, qol:soldier_ant (hostile by default, calmed by the pheromone tag, `qol:anger` makes one hostile for good), qol:ant_larva
//   block     qol:larval_cell (states qol:holes 1-4, qol:larvae 0-holes): an empty cell holds a larva as block state only
//   items     qol:larva (spawns a live larva; the larva always drops exactly one), qol:pheromone (5 minutes of calm), qol:larval_cell
// The rules come from the user (HANDOFF "Ant colony mechanics"); numbers marked (guess) are the assistant's and are meant to be tuned.
export const WORKER = "qol:worker_ant";
export const SOLDIER = "qol:soldier_ant";
export const LARVA = "qol:ant_larva";
export const CELL = "qol:larval_cell";
export const LARVA_ITEM = "qol:larva";
export const PHEROMONE = "qol:pheromone";
const ANGRY = "qol_angry", WAVE = "qol_ant_wave", NEST = "qol_nest", PHER = "qol_pheromone", EVENT = "qol_event";
const OVERWORLD = "minecraft:overworld";
const ANGER_RADIUS = 15;            // ants this close to the player who harmed the nest turn angry
const HEAT_TICKS = 200;             // the player counts as "engaged in ant combat" this long after the last harm (guess)
const PHER_MS = 5 * 60 * 1000;      // pheromone: 5 minutes (user)
const SURFACE_PHEROMONE = 0.05;     // chance every surface ant drops one; the LAST one always does (user: "low chance", guess 5%)
const NEST_PHEROMONE = 0.2;         // nest workers (user: 20%)
const GROW_P = 1 / 36, WRIGGLE_P = 1 / 48;   // per held larva per 5 s: grows into an adult (about 3 min) / wriggles out (about 4 min) (guess)
const SOLDIER_SHARE = 0.1;          // user: only 10% of grown larvae become soldiers
const ADD_HOLE_P = 0.04;            // per worker next to a cell per 5 s: the cell gets one more hole (user: "an ant randomly interacts")
const DIRT = new Set(["dirt", "grass_block", "podzol", "coarse_dirt", "dirt_with_roots", "rooted_dirt", "mycelium", "moss_block", "mud"]);
const short = (id) => id.replace("minecraft:", "");
const rnd = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
const dimOf = (id) => { try { return world.getDimension(id); } catch { return undefined; } };
const players = () => { try { return world.getAllPlayers(); } catch { return []; } };
const isPlayer = (e) => e?.typeId === "minecraft:player";

// ================= larval cells: registry =================
// Cells are listed in a world property so the colony can find them without scanning blocks: "dim,x,y,z,nest" (nest = placed by a generated nest).
const KEY = "qol:cells", MAX_CELLS = 1200;
let cells = null, cellsDirty = false;
const DIMS = [OVERWORLD, "minecraft:nether", "minecraft:the_end"];
const ck = (d, x, y, z) => `${d}|${x},${y},${z}`;
function loadCells() {
  if (cells) return cells;
  cells = new Map();
  try {
    const raw = world.getDynamicProperty(KEY);
    if (typeof raw === "string") for (const s of raw.split(";")) { const [d, x, y, z, n] = s.split(",").map(Number); if (s && Number.isFinite(z)) cells.set(ck(DIMS[d] ?? OVERWORLD, x, y, z), { d: DIMS[d] ?? OVERWORLD, x, y, z, n: n === 1 }); }
  } catch { /* none yet */ }
  return cells;
}
function saveCells() {
  if (!cellsDirty || !cells) return;
  cellsDirty = false;
  try { world.setDynamicProperty(KEY, [...cells.values()].map((c) => `${Math.max(0, DIMS.indexOf(c.d))},${c.x},${c.y},${c.z},${c.n ? 1 : 0}`).join(";")); } catch (e) { warnOnce("cells-save", e); }
}
export function addCell(dimId, x, y, z, nest = false) {
  const m = loadCells(); m.set(ck(dimId, x, y, z), { d: dimId, x, y, z, n: nest }); cellsDirty = true;
  while (m.size > MAX_CELLS) m.delete(m.keys().next().value);
}
export function removeCell(dimId, x, y, z) { if (loadCells().delete(ck(dimId, x, y, z))) cellsDirty = true; }
export const cellCount = () => loadCells().size;

const states = (b) => { try { return { holes: b.permutation.getState("qol:holes") ?? 1, larvae: b.permutation.getState("qol:larvae") ?? 0 }; } catch { return { holes: 1, larvae: 0 }; } };
function setCell(b, holes, larvae) {
  holes = Math.max(1, Math.min(4, holes)); larvae = Math.max(0, Math.min(holes, larvae));
  b.setPermutation(BlockPermutation.resolve(CELL, { "qol:holes": holes, "qol:larvae": larvae }));
}
const drop = (dim, id, n, x, y, z) => { if (n > 0) { try { dim.spawnItem(new ItemStack(id, n), { x: x + 0.5, y: y + 0.3, z: z + 0.5 }); } catch (e) { warnOnce("ant-drop", e); } } };
function consumeHand(player) {
  try {
    if (isCreative(player)) return;
    const slot = player.getComponent("minecraft:equippable").getEquipmentSlot("Mainhand"), it = slot.getItem();
    if (!it) return;
    if (it.amount > 1) { it.amount -= 1; slot.setItem(it); } else slot.setItem(undefined);
  } catch (e) { warnOnce("ant-consume", e); }
}
// All that the cell held comes out (one cell per hole, one larva per held larva); `anger` only for a player breaking it.
function popCell(dim, b, anger) {
  const { holes, larvae } = states(b), { x, y, z } = b.location;
  b.setType("minecraft:air"); removeCell(dim.id, x, y, z);
  drop(dim, CELL, holes, x, y, z); drop(dim, LARVA_ITEM, larvae, x, y, z);
  if (anger) angerAround(anger);
}

// ================= anger =================
const heat = new Map(); // playerId -> tick until which he counts as fighting the ants
function angerSweep(player) {
  let near = [];
  try { near = player.dimension.getEntities({ families: ["qol_ant"], location: player.location, maxDistance: ANGER_RADIUS }); } catch { return; }
  for (const e of near) { try { if (!e.hasTag(ANGRY) && !e.getComponent("minecraft:is_tamed")) { e.addTag(ANGRY); e.triggerEvent("qol:anger"); } } catch (err) { warnOnce("anger", err); } }
}
// A player killed a larva or an ant, or broke a cell: every ant within 15 blocks turns angry for good, and ants that walk into that radius
// while he keeps fighting them join in (heat).
export function angerAround(player) { heat.set(player.id, system.currentTick + HEAT_TICKS); angerSweep(player); }

// ================= pheromone =================
function pheromoneTick() {
  for (const p of players()) {
    try {
      if (!p.hasTag(PHER)) continue;
      const until = p.getDynamicProperty("qol:pher");
      if (typeof until !== "number" || Date.now() > until) { p.removeTag(PHER); p.onScreenDisplay.setActionBar("§7The pheromone wore off."); }
    } catch (e) { warnOnce("pher-tick", e); }
  }
}

// ================= worker AI =================
// Workers find a loose larva, take it in their mouth (the larva rides them) and carry it to a larval cell with a free hole. The stable API has no
// path-to-block call for mobs, so the walking is done in short steps (a teleport toward the goal that only moves onto free ground one block up or two down).
const wk = new Map();       // workerId -> state
const claimed = new Map();  // larvaId -> workerId
const passable = (b) => !b || b.isAir || (b.isSolid === false && !b.isLiquid);
const solidAt = (b) => !!b && !b.isAir && !b.isLiquid && b.isSolid !== false;
function stepToward(e, tx, tz, dist) {
  const l = e.location, dx = tx - l.x, dz = tz - l.z, d = Math.hypot(dx, dz);
  if (d < 0.01) return true;
  const s = Math.min(dist, d), nx = l.x + (dx / d) * s, nz = l.z + (dz / d) * s, dim = e.dimension, y0 = Math.floor(l.y + 0.01);
  for (const y of [y0, y0 + 1, y0 - 1, y0 - 2]) {
    const at = (yy) => { try { return dim.getBlock({ x: Math.floor(nx), y: yy, z: Math.floor(nz) }); } catch { return undefined; } };
    if (passable(at(y)) && passable(at(y + 1)) && solidAt(at(y - 1))) { try { e.teleport({ x: nx, y, z: nz }, { facingLocation: { x: tx, y, z: tz } }); return true; } catch { return false; } }
  }
  return false;
}
const dist2 = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
function freeCellNear(dim, loc, range) {
  let best = null, bd = range;
  for (const c of loadCells().values()) {
    if (c.d !== dim.id) continue;
    const d = Math.hypot(c.x + 0.5 - loc.x, c.z + 0.5 - loc.z); if (d > bd || Math.abs(c.y - loc.y) > 12) continue;
    let b; try { b = dim.getBlock({ x: c.x, y: c.y, z: c.z }); } catch { continue; }
    if (!b || b.typeId !== CELL) continue;
    const s = states(b); if (s.larvae < s.holes) { best = c; bd = d; }
  }
  return best;
}
const carriedBy = (larva) => { try { return !!larva.getComponent("minecraft:riding"); } catch { return false; } };
function release(w, st) {
  const larva = st.larvaId ? world.getEntity?.(st.larvaId) : undefined;
  try { if (larva && w) w.getComponent("minecraft:rideable")?.ejectRider(larva); } catch { /* not riding */ }
  if (st.larvaId) claimed.delete(st.larvaId);
}
const atPeace = (w) => !w.hasTag(ANGRY) && !players().some((p) => p.dimension.id === w.dimension.id && !p.hasTag(PHER) && dist2(p.location, w.location) < 10);
const mayCarry = (w) => w.hasTag(NEST) && atPeace(w) && (wk.get(w.id)?.mode ?? "idle") === "idle";
function workerStep(w, tick) {
  if (isPorter(w.id)) return;                                  // porter.js walks it
  const st = wk.get(w.id) ?? { mode: "idle", until: 0, fails: 0 };
  wk.set(w.id, st);
  const dim = w.dimension;
  // not while it fights: an angry worker, or a player without pheromone close by, leaves it to the normal combat AI
  if (!atPeace(w)) { if (st.mode !== "idle") { release(w, st); st.mode = "idle"; } return; }
  if (st.mode !== "idle" && tick > st.until) { release(w, st); st.mode = "idle"; st.fails = 0; return; }
  if (st.mode === "idle") {
    if (tick < (st.rest ?? 0)) return;
    st.rest = tick + 40;
    let loose = [];
    try { loose = dim.getEntities({ type: LARVA, location: w.location, maxDistance: 14 }); } catch { return; }
    const larva = loose.find((l) => !claimed.has(l.id) && !carriedBy(l));
    if (!larva || !freeCellNear(dim, w.location, 40)) return;     // nothing to fetch, or nowhere to put it
    claimed.set(larva.id, w.id); Object.assign(st, { mode: "toLarva", larvaId: larva.id, until: tick + 600, fails: 0 });
    return;
  }
  const larva = st.larvaId ? world.getEntity?.(st.larvaId) : undefined;
  if (!larva || !larva.isValid) { st.mode = "idle"; claimed.delete(st.larvaId); return; }
  if (st.mode === "toLarva") {
    if (dist2(w.location, larva.location) < 1.6) {                 // grab it
      let ok = false; try { ok = !!w.getComponent("minecraft:rideable")?.addRider(larva); } catch { ok = false; }
      st.manual = !ok;
      const c = freeCellNear(dim, w.location, 48);
      if (!c) { release(w, st); st.mode = "idle"; return; }
      Object.assign(st, { mode: "toCell", cell: c, until: tick + 600, fails: 0 });
      return;
    }
    if (!stepToward(w, larva.location.x, larva.location.z, 0.5)) { if (++st.fails > 6) { release(w, st); st.mode = "idle"; } }
    return;
  }
  if (st.mode === "toCell") {
    const c = st.cell; let b; try { b = dim.getBlock({ x: c.x, y: c.y, z: c.z }); } catch { b = undefined; }
    const s = b && b.typeId === CELL ? states(b) : null;
    if (!s || s.larvae >= s.holes) { st.cell = freeCellNear(dim, w.location, 48); if (!st.cell) { release(w, st); st.mode = "idle"; } return; }
    if (dist2(w.location, { x: c.x + 0.5, z: c.z + 0.5 }) < 1.8) {   // put it in
      setCell(b, s.holes, s.larvae + 1);
      try { w.getComponent("minecraft:rideable")?.ejectRider(larva); } catch { /* */ }
      claimed.delete(larva.id); try { larva.remove(); } catch { /* */ }
      st.mode = "idle"; st.rest = tick + 60;
      return;
    }
    if (!stepToward(w, c.x + 0.5, c.z + 0.5, 0.5)) { if (++st.fails > 6) { release(w, st); st.mode = "idle"; } }
    if (st.manual && larva.isValid) { try { larva.teleport({ x: w.location.x, y: w.location.y + 0.6, z: w.location.z }); } catch { /* */ } }
  }
}
function aiTick(tick) {
  const seen = new Set(), workers = []; let n = 0;
  for (const p of players()) {
    let ws = []; try { ws = p.dimension.getEntities({ type: WORKER, location: p.location, maxDistance: 48 }); } catch { continue; }
    for (const w of ws) { if (seen.has(w.id) || n++ > 40) continue; seen.add(w.id); workers.push(w); try { workerStep(w, tick); } catch (e) { warnOnce("worker-ai", e); } }
  }
  porterStep(tick, workers, stepToward, mayCarry);
  // the nest's soldiers hunt (colony.js); a player without pheromone close by is their business first
  const seenS = new Set();
  for (const p of players()) {
    let ss = []; try { ss = p.dimension.getEntities({ type: SOLDIER, tags: [NEST], location: p.location, maxDistance: 48 }); } catch { continue; }
    for (const s of ss) { if (seenS.has(s.id) || seenS.size > 12) continue; seenS.add(s.id); try { soldierStep(s, tick, stepToward); } catch (e) { warnOnce("soldier-ai", e); } }
  }
  for (const id of wk.keys()) if (!seen.has(id)) { const st = wk.get(id); if (!st || st.mode === "idle") wk.delete(id); }
}

// ================= colony sweep (every 5 s) =================
const antAt = (dim, type, x, y, z) => { const e = dim.spawnEntity(type, { x: x + 0.5, y: y + 0.1, z: z + 0.5 }); return e; };
function colonySweep() {
  const near = players().map((p) => ({ id: p.dimension.id, l: p.location }));
  for (const c of [...loadCells().values()]) {
    try {
      if (!near.some((p) => p.id === c.d && Math.hypot(p.l.x - c.x, p.l.z - c.z) < 64)) continue;
      const dim = dimOf(c.d); if (!dim) continue;
      let b; try { b = dim.getBlock({ x: c.x, y: c.y, z: c.z }); } catch { continue; }
      if (!b) continue;
      if (b.typeId !== CELL) { removeCell(c.d, c.x, c.y, c.z); continue; }
      let under; try { under = dim.getBlock({ x: c.x, y: c.y - 1, z: c.z }); } catch { under = undefined; }
      if (under && !DIRT.has(short(under.typeId))) { popCell(dim, b, null); continue; }   // the ground was removed
      let { holes, larvae } = states(b), changed = false;
      for (let i = 0; i < larvae; i++) {
        const r = Math.random();
        if (r < GROW_P) {                                      // grows up inside the cell
          larvae--; changed = true;
          const e = antAt(dim, Math.random() < SOLDIER_SHARE ? SOLDIER : WORKER, c.x, c.y + 1, c.z); if (c.n) e.addTag(NEST);
        } else if (r < GROW_P + WRIGGLE_P) {                   // wriggles out
          larvae--; changed = true;
          const e = antAt(dim, LARVA, c.x, c.y + 1, c.z); void e;
        }
      }
      if (holes < 4) {
        let ws = 0; try { ws = dim.getEntities({ type: WORKER, location: { x: c.x + 0.5, y: c.y, z: c.z + 0.5 }, maxDistance: 4 }).length; } catch { /* */ }
        if (ws && Math.random() < Math.min(3, ws) * ADD_HOLE_P) { holes++; changed = true; }
      }
      if (changed) setCell(b, holes, larvae);
    } catch (e) { warnOnce("colony-sweep", e); }
  }
  saveCells();
}

// ================= nest population (called by anthill.js after the dig) =================
export function populateNest(dim, plan) {
  const spawn = (type, x, y, z, tag) => { try { const e = dim.spawnEntity(type, { x: x + 0.5, y: y + 0.1, z: z + 0.5 }); e.addTag(NEST); void tag; return e; } catch (err) { warnOnce("nest-spawn", err); } };
  layCrumbs(dim, plan);
  for (const r of plan.rooms) {
    if (r.type === "larva") {
      const floor = [...plan.floor].map((k) => k.split(",").map(Number)).filter(([x, y, z]) => y === r.y - 1 && plan.air.has(`${x},${y + 1},${z}`) && Math.hypot(x - r.x, z - r.z) <= Math.max(r.a, r.b) + 1);
      const want = Math.max(3, Math.round(floor.length * 0.04));   // the rooms are big now: about 8 cells each
      for (let i = 0; i < want && floor.length; i++) {
        const [x, y, z] = floor.splice(rnd(0, floor.length - 1), 1)[0];
        const holes = [1, 1, 1, 2, 2, 2, 3, 3, 4][rnd(0, 8)];
        let held = 0; for (let h = 0; h < holes; h++) if (Math.random() < 0.55) held++;
        try { const b = dim.getBlock({ x, y: y + 1, z }); if (b) { setCell(b, holes, held); addCell(dim.id, x, y + 1, z, true); } } catch (e) { warnOnce("nest-cell", e); }
      }
      for (let i = 0; i < 2; i++) spawn(WORKER, r.x + rnd(-2, 2), r.y, r.z + rnd(-1, 1));
      if (Math.random() < 0.35) spawn(SOLDIER, r.x, r.y, r.z + 1);
    } else if (r.type === "garden") { for (let i = 0; i < 2; i++) spawn(WORKER, r.x + rnd(-1, 1), r.y, r.z + rnd(-1, 1));   // they tend the fungus
    } else if (r.type === "store") { spawn(SOLDIER, r.x, r.y, r.z); spawn(WORKER, r.x + 1, r.y, r.z);   // the porter of the larder
    } else if (r.type === "rubbish") { spawn(WORKER, r.x, r.y, r.z);
    } else if (r.type === "queen") {   // 2.24.0: the queen and her guards
      spawn("qol:ant_queen", r.x, r.y, r.z);
      for (let i = 0; i < 2; i++) spawn(SOLDIER, r.x + rnd(-3, 3), r.y, r.z + rnd(-2, 2));
      spawn(WORKER, r.x, r.y, r.z);
    }
  }
  saveCells();
}

// ================= the event: My ANTagonist =================
const events = new Map(); // playerId -> state
const waveOf = new Map(); // ant entity id -> player id
export const TOTAL = 20, MAX_ALIVE = 10, LIMIT = 9600;   // arack.js is held to them too
export const antEvent = {
  active: (p) => events.has(p.id),
  start(player, onEnd, opts = {}) {
    if (events.has(player.id)) return false;
    const spot = raidSpot(player);
    if (!spot) { if (opts.manual) { try { player.sendMessage("§cNo open ground nearby for a raid: try again on grass or dirt."); } catch { /* */ } return true; } return false; }
    const tick = system.currentTick;
    events.set(player.id, { dimId: player.dimension.id, spot, spawned: 0, next: tick + 80, alive: new Set(), t0: tick, onEnd, player });
    try { player.sendMessage(`§6§lMY ANTAGONIST.§r §7A raiding column is on its way. It is you they want. §8(${spot.x} ${spot.y} ${spot.z})`); } catch { /* */ }
    return true;
  },
  tick(player, tick) {
    const s = events.get(player.id); if (!s) return;
    const end = (msg) => { events.delete(player.id); try { player.sendMessage(msg); } catch { /* */ } try { s.onEnd?.(); } catch { /* */ } };
    if (player.dimension.id !== s.dimId) { end("§7The ants lost your trail."); return; }
    for (const id of [...s.alive]) { const e = world.getEntity?.(id); if (!e || !e.isValid) s.alive.delete(id); }
    if (s.spawned >= TOTAL && s.alive.size === 0) { end("§aThe raid is over."); return; }
    if (tick - s.t0 > LIMIT) { end("§7The ants lost interest."); return; }
    if (s.spawned < TOTAL && tick >= s.next && s.alive.size < MAX_ALIVE) {
      s.next = tick + rnd(50, 90);
      const n = Math.min(rnd(1, 3), TOTAL - s.spawned, MAX_ALIVE - s.alive.size);
      const dim = player.dimension, m = s.spot;
      for (let i = 0; i < n; i++) {
        try {
          const e = dim.spawnEntity(Math.random() < 0.8 ? WORKER : SOLDIER, { x: m.x + 0.5 + i * 0.8, y: m.y, z: m.z + 0.5 });
          e.addTag(WAVE); e.addTag(EVENT); waveOf.set(e.id, player.id); s.alive.add(e.id); s.spawned++;
        } catch (err) { warnOnce("ant-wave", err); s.spawned++; }
      }
    }
  },
};

// ================= items for testing =================
export function giveAntItems(player) {
  try {
    const c = player.getComponent("minecraft:inventory").container;
    for (const [id, n] of [[PHEROMONE, 4], [LARVA_ITEM, 4], [CELL, 4]]) c.addItem(new ItemStack(id, n));
    player.sendMessage("§7Given: 4 pheromone, 4 larvae, 4 larval cells.");
  } catch (e) { warnOnce("ant-give", e); }
}

// ================= wiring =================
export function initAnts() {
  registerPopulator(populateNest);
  onCells(loadCells);
  // pheromone
  world.afterEvents.itemCompleteUse.subscribe((e) => {
    try {
      if (e.itemStack?.typeId !== PHEROMONE || !isPlayer(e.source)) return;
      e.source.addTag(PHER); e.source.setDynamicProperty("qol:pher", Date.now() + PHER_MS);
      e.source.onScreenDisplay.setActionBar("§6Pheromone: the ants ignore you for 5 minutes.");
    } catch (err) { warnOnce("pheromone", err); }
  });
  // larva item / cell item used on a cell: fill a hole / add a hole (the item's normal effect would spawn a larva / place a block beside it)
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      if (e.block.typeId !== CELL || !e.isFirstEvent) return;
      const id = e.itemStack?.typeId, player = e.player, loc = e.block.location, dim = e.block.dimension;
      if (id !== LARVA_ITEM && id !== CELL) return;
      const s = states(e.block);
      if (id === LARVA_ITEM && s.larvae >= s.holes) return;      // full: the item just releases the larva as usual
      if (id === CELL && s.holes >= 4) return;
      e.cancel = true;
      system.run(() => { try { const b = dim.getBlock(loc); if (!b || b.typeId !== CELL) return; const t = states(b); if (id === LARVA_ITEM) setCell(b, t.holes, t.larvae + 1); else setCell(b, t.holes + 1, t.larvae); consumeHand(player); } catch (err) { warnOnce("cell-use", err); } });
    } catch (err) { warnOnce("cell-before", err); }
  });
  world.afterEvents.playerPlaceBlock.subscribe((e) => {
    try { if (e.block.typeId === CELL) { const l = e.block.location; addCell(e.block.dimension.id, l.x, l.y, l.z, false); } } catch (err) { warnOnce("cell-place", err); }
  });
  world.afterEvents.playerBreakBlock.subscribe((e) => {
    try {
      if (e.brokenBlockPermutation.type.id !== CELL) return;
      const l = e.block.location, p = e.brokenBlockPermutation, dim = e.block.dimension;
      removeCell(dim.id, l.x, l.y, l.z);
      drop(dim, CELL, p.getState("qol:holes") ?? 1, l.x, l.y, l.z); drop(dim, LARVA_ITEM, p.getState("qol:larvae") ?? 0, l.x, l.y, l.z);
      angerAround(e.player);
    } catch (err) { warnOnce("cell-break", err); }
  });
  // deaths: anger, pheromone drops
  world.afterEvents.entityDie.subscribe((e) => {
    try {
      const d = e.deadEntity, id = d.typeId;
      if (id !== WORKER && id !== SOLDIER && id !== LARVA) return;
      const killer = e.damageSource?.damagingEntity;
      if (isPlayer(killer)) angerAround(killer);
      claimed.delete(d.id); wk.delete(d.id);
      if (id === LARVA) return;
      let chance = 0, sure = false;
      const pid = waveOf.get(d.id);
      if (pid) {
        waveOf.delete(d.id); chance = SURFACE_PHEROMONE;
        const s = events.get(pid); if (s) { s.alive.delete(d.id); if (s.spawned >= TOTAL && s.alive.size === 0) sure = true; }   // the last one of the wave always drops it
      } else if (d.hasTag(NEST) && id === WORKER) chance = NEST_PHEROMONE;
      if (sure || Math.random() < chance) drop(d.dimension, PHEROMONE, 1, Math.floor(d.location.x), Math.floor(d.location.y), Math.floor(d.location.z));
    } catch (err) { warnOnce("ant-die", err); }
  });
  // a hurt larva = an attack on the brood; fighting angry ants keeps the player "hot"
  world.afterEvents.entityHurt.subscribe((e) => {
    try {
      const v = e.hurtEntity, who = e.damageSource?.damagingEntity;
      if (v.typeId === LARVA && isPlayer(who)) angerAround(who);
      else if (isPlayer(who) && v.hasTag(ANGRY)) heat.set(who.id, system.currentTick + HEAT_TICKS);
      else if (isPlayer(v) && who?.hasTag?.(ANGRY)) heat.set(v.id, system.currentTick + HEAT_TICKS);
    } catch (err) { warnOnce("ant-hurt", err); }
  });
  // A counter, not `tick % N`: an interval that started at a tick that is not a multiple of 4 would never land on a multiple of 100.
  let n = 0;
  system.runInterval(timed("ants", () => {
    n++;
    const tick = system.currentTick;
    try { aiTick(tick); } catch (e) { warnOnce("ants-ai", e); }
    if (n % 5 === 0) {                       // every 20 ticks
      try { pheromoneTick(); } catch (e) { warnOnce("ants-pher", e); }
      for (const p of players()) { const h = heat.get(p.id); if (h !== undefined) { if (system.currentTick > h) heat.delete(p.id); else angerSweep(p); } }
    }
    if (n % 25 === 0) { try { colonySweep(); } catch (e) { warnOnce("ants-colony", e); } }   // every 100 ticks
  }), 4);
}
export function antsForget(id) { heat.delete(id); events.delete(id); }
