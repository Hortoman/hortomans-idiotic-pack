// The larder and its porters (the owner's answer, 2026-12-31), only in nests dug since then (`c` in their record). Prey is killed in the one larder; what is of iron goes into its chest, for the player;
// a worker takes each piece of meat on its back and walks the tunnels to a cell with a larva, which grows from it. Whoever is disturbed drops the piece, and another fetches it.
// No animal can be sent to a place, so the way is worked out from the nest's own plan and walked in the short steps of ants.js. Untested in game.
import { system } from "@minecraft/server";
import { nestRecords, planSteps, nestCell } from "./anthill.js";
import { warnOnce } from "./util.js";

const TRIP = 2400, KEPT = 5600;                                // ticks a trip may take, and a piece is waited for (the game takes any item away after 6000)
const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const loads = new Map();                                       // item entity id -> { item, dim, rec, hungry, feed, since, by, way, i, cell, until, fails }
const porters = new Map();                                     // worker id -> its load
export const isPorter = (id) => porters.has(id);
export const waiting = () => loads;

/** The larder of the nest round this place, or null: no nest, one from before the larders, or one without a store. */
export function larderAt(dimId, l) {
  for (const rec of nestRecords()) {
    if (!rec.c || rec.dim !== dimId) continue;
    const [x0, y0, z0, x1, y1, z1] = rec.box; if (l.x < x0 - 1 || l.x > x1 + 2 || l.y < y0 - 1 || l.y > y1 + 1 || l.z < z0 - 1 || l.z > z1 + 2) continue;
    const room = rec.rooms.find((r) => r.type === "store"); return room ? { rec, room, at: { x: room.x + 0.5, y: room.y, z: room.z + 0.5 } } : null;
  }
  return null;
}
/** What is not to be eaten goes into the chest; without one, or a full one, it stays on the floor. */
export function putAway(dim, room, items) {
  if (!room.chest || !items.length) return;
  const [x, y, z] = room.chest; let box; try { box = dim.getBlock({ x, y, z })?.getComponent("minecraft:inventory")?.container; } catch { return; }
  if (!box) return;
  for (const e of items) try { if (!box.emptySlotsCount) return; box.addItem(e.getComponent("minecraft:item").itemStack); e.remove(); } catch (err) { warnOnce("larder-chest", err); }
}
/** hungry(room): cells with a larva in that room; feed(dim, cell): the larva grows. */
export function lay(dim, rec, items, hungry, feed) { for (const item of items) loads.set(item.id, { item, dim, rec, hungry, feed, since: system.currentTick, by: null }); }

// ---- the ways: worked out once for a nest and a session, in a job
const ways = new Map();                                        // record id -> "busy" | null | rooms, each with the middle line of its tunnel
function roomsOf(rec) {
  if (!ways.has(rec.id)) {
    ways.set(rec.id, "busy");
    system.runJob((function* () {
      let out = null;
      try { const plan = yield* planSteps(rec); if (plan) out = plan.rooms.map((r) => ({ ...r, line: plan.roads.find((q) => q.kind === r.type && q.k === r.k)?.line })).filter((r) => r.line); } catch (e) { warnOnce("porter-way", e); }
      ways.set(rec.id, out);
    })());
  }
  return ways.get(rec.id);
}
const roomRound = (rooms, l) => rooms.find((r) => Math.abs(l.y - r.y) <= 3 && Math.hypot(l.x - r.x, l.z - r.z) <= Math.max(r.a, r.b) + 1.5);
/** From one room to another: out of its tunnel, along the spiral, into the other's. */
export function wayBetween(rec, a, b) {
  if (a.k === b.k) return [];
  const main = []; for (let k = a.k, d = Math.sign(b.k - a.k); k !== b.k + d; k += d) main.push(nestCell(rec.spiral, k).slice(0, 3));
  return [...[...a.line].reverse(), ...main, ...b.line, [b.x, b.y, b.z]];
}

function letGo(load) { porters.delete(load.by?.id); load.by = null; load.cell = null; }
function forget(load) { letGo(load); loads.delete(load.item.id); }
/** One short step along the way; true when it is behind him. */
function follow(w, load, walk) {
  const p = load.way[load.i]; if (!p) return true;
  const to = { x: p[0] + 0.5, y: p[1], z: p[2] + 0.5 };
  if (flat(w.location, to) < 0.9 && Math.abs(w.location.y - to.y) < 2) { load.i++; load.fails = 0; return load.i >= load.way.length; }
  if (Math.abs(w.location.y - to.y) > 3 || !walk(w, to.x, to.z, 0.6)) { if (++load.fails > 6) { load.fails = 0; load.i++; w.teleport(to); } }
  return false;
}
function start(load, rooms, workers, free, tick) {
  const larder = roomRound(rooms, load.item.location); if (!larder) return;
  let best = null, near = Infinity, from = null;
  for (const w of workers) {
    if (porters.has(w.id) || w.dimension.id !== load.dim.id || !free(w)) continue;
    const r = roomRound(rooms, w.location), d = r ? Math.abs(r.k - larder.k) : Infinity; if (d < near) { best = w; near = d; from = r; }
  }
  if (!best) return;
  Object.assign(load, { by: best, way: wayBetween(load.rec, from, larder), i: 0, cell: null, until: tick + TRIP, fails: 0 }); porters.set(best.id, load);
}
function hold(w, item) {
  item.teleport({ x: w.location.x, y: w.location.y + 0.75, z: w.location.z });
  try { item.clearVelocity(); item.applyImpulse({ x: 0, y: 0.08, z: 0 }); } catch { /* it only bobs a little more */ }   // so that it floats until the next step
}
function goOn(load, rooms, walk) {
  const w = load.by, arrived = follow(w, load, walk);
  if (load.cell) hold(w, load.item);
  if (!arrived) return;
  if (!load.cell) {                                            // in the larder: over to the piece, take it, choose a cell
    const at = load.item.location; if (flat(w.location, at) > 1.4) { if (!walk(w, at.x, at.z, 0.6) && ++load.fails > 6) { load.fails = 0; w.teleport(at); } return; }
    const larder = roomRound(rooms, at), brood = rooms.filter((r) => r.type === "larva"); if (!larder) return forget(load);
    for (const r of brood.sort((a, b) => Math.abs(a.k - larder.k) - Math.abs(b.k - larder.k))) { const c = load.hungry(r)[0]; if (c) { load.cell = c; load.room = r; load.way = wayBetween(load.rec, larder, r); load.i = 0; return; } }
    return forget(load);                                       // nobody is hungry: the meat stays where it is
  }
  const c = load.cell, to = { x: c.x + 0.5, y: c.y, z: c.z + 0.5 };
  if (flat(w.location, to) > 1.8) { if (!walk(w, to.x, to.z, 0.6) && ++load.fails > 6) { load.fails = 0; w.teleport({ ...to, y: to.y + 1 }); } return; }
  const still = load.hungry(load.room), it = still.find((o) => o.x === c.x && o.z === c.z) ?? still[0];
  if (!it) return forget(load);
  if (it.x !== c.x || it.z !== c.z) { load.cell = it; return; }
  load.item.remove(); load.feed(load.dim, it); forget(load);
}
/** workers: those near a player; free(w): nothing keeps it from its work. */
export function porterStep(tick, workers, walk, free) {
  for (const load of [...loads.values()]) try {
    if (!valid(load.item) || tick - load.since > KEPT) { forget(load); continue; }
    if (load.by && (!valid(load.by) || tick > load.until || !free(load.by))) letGo(load);
    const rooms = roomsOf(load.rec);
    if (rooms === null) forget(load); else if (rooms === "busy") continue; else if (load.by) goOn(load, rooms, walk); else start(load, rooms, workers, free, tick);
  } catch (e) { warnOnce("porter", e); forget(load); }
}
