// The nest's hunt (T9.5, his design): a nest soldier carries a creature home, idle ants kill it together, the organic drops go to the queen or a larva.
// Armour and minerals stay on the floor for the player. Named and tamed creatures, players and bosses are never taken. Numbers are my choice. Only mock-tested.
import { world, system, BlockPermutation } from "@minecraft/server";
import { isZoo } from "./zoo_isles.js";
import { warnOnce } from "./util.js";
import { larderAt, putAway, lay } from "./porter.js";

export const HUNT_RANGE = 32, REST = 2400, LIMIT = 1200, BITE = 3;
const WORKER = "qol:worker_ant", SOLDIER = "qol:soldier_ant", QUEEN = "qol:ant_queen", CELL = "qol:larval_cell";
const NEST = "qol_nest", ANGRY = "qol_angry", PREY = "qol_prey", PHER = "qol_pheromone", HOME = "qol:home";
const NEVER = new Set(["minecraft:player", "minecraft:item", "minecraft:xp_orb", "minecraft:armor_stand", "minecraft:ender_dragon", "minecraft:wither", "minecraft:warden"]);
const ORGANIC = /beef|porkchop|chicken|mutton|rabbit|cod|salmon|fish|flesh|spider_eye|apple|bread|carrot|potato|melon|berries|sugar|honey|leather|feather|wool|string|bone|slime_ball|ink_sac|egg$|hide|scute|membrane/;
const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
const hunts = new Map();   // soldier id -> { prey, until, home, bite, fails }
const resting = new Map(); // soldier id -> tick

/** May the ants take this creature? */
export function prey(e) {
  try {
    if (!valid(e) || NEVER.has(e.typeId) || e.hasTag(PREY) || e.hasTag("qol_event") || e.getTags?.().some((t) => t.startsWith("qolzoo_"))) return false;
    const fam = e.getComponent("minecraft:type_family");
    if (["qol_ant", "qol_larva", "inanimate"].some((f) => fam?.hasTypeFamily(f))) return false;
    const hp = e.getComponent("minecraft:health"); if (!hp || hp.effectiveMax > 100) return false;
    const name = e.hasTag("qol_bar") ? e.getDynamicProperty("qol:orig") : e.nameTag;   // the health bar borrows the name tag
    if (name || e.getComponent("minecraft:is_tamed") || e.getProperty?.("qol:tamed")) return false;
    return !(e.getComponent("minecraft:rideable")?.getRiders?.().length);
  } catch { return false; }
}
const busy = (s) => hunts.has(s.id);
function end(s) {
  const h = hunts.get(s.id); hunts.delete(s.id); resting.set(s.id, system.currentTick + REST);
  if (h && valid(h.prey)) { try { h.prey.removeTag(PREY); } catch {} }
}
// walk there; where the straight line is blocked (the stair, the ground between), go the last way at once
function go(s, to, walk, h) {
  if (walk(s, to.x, to.z, 0.5) && Math.abs(s.location.y - to.y) < 3) { h.fails = 0; return; }
  if (++h.fails > 8) { try { s.teleport({ ...to }); h.fails = 0; } catch {} }
}
export function soldierStep(s, tick, walk) {
  if (s.getComponent("minecraft:is_tamed")) { if (hunts.has(s.id)) end(s); return; }   // yours now: it hunts for no nest
  if (!s.hasTag(NEST) || isZoo(s.dimension.id)) return;
  let home = s.getDynamicProperty(HOME);
  if (!home) { s.setDynamicProperty(HOME, larderAt(s.dimension.id, s.location)?.at ?? { ...s.location }); return; }   // the larder, in a nest that has one
  const h = hunts.get(s.id);
  if (s.hasTag(ANGRY)) { if (h) end(s); return; }
  if (!h) {
    if (tick < (resting.get(s.id) ?? 0)) return;
    resting.set(s.id, tick + 200);
    // one hunt per nest at a time
    for (const o of hunts.values()) if (dist(o.home, home) < 24) return;
    let near = []; try { near = s.dimension.getEntities({ location: s.location, maxDistance: HUNT_RANGE, closest: 12 }); } catch { return; }
    const v = near.find(prey); if (!v) return;
    v.addTag(PREY); hunts.set(s.id, { prey: v, until: tick + LIMIT, home, carried: false, fails: 0, bite: 0 });
    return;
  }
  const v = h.prey;
  if (!valid(v)) { end(s); return; }
  if (tick > h.until) { end(s); return; }
  if (!h.carried) {
    if (dist(s.location, v.location) < 2.2) { h.carried = true; h.fails = 0; } else go(s, v.location, walk, h);
    return;
  }
  if (dist(s.location, h.home) > 2.5) go(s, h.home, walk, h);
  else {
    if (tick < h.bite) return;
    h.bite = tick + 20;
    let gang = []; try { gang = s.dimension.getEntities({ families: ["qol_ant"], location: s.location, maxDistance: 8 }); } catch {}
    for (const a of gang) {
      if (!valid(v) || a.typeId === QUEEN || a.hasTag(ANGRY) || (a.id !== s.id && busy(a))) continue;
      if (dist(a.location, v.location) > 2.2) { walk(a, v.location.x, v.location.z, 1); continue; }
      bite(v, a, h.home);
    }
    if (!valid(v)) { end(s); return; }
  }
  if (valid(v)) { try { v.teleport({ x: s.location.x, y: s.location.y + 0.4, z: s.location.z }); } catch {} }
}
function bite(v, ant, home) {
  const at = { ...v.location }, dim = v.dimension;
  let left; try { left = v.getComponent("minecraft:health").currentValue - BITE; } catch { return; }
  try { v.applyDamage(BITE, { cause: "entityAttack", damagingEntity: ant }); } catch (e) { warnOnce("colony-bite", e); return; }
  if (left <= 0) system.runTimeout(() => { try { allot(dim, at, home); } catch (e) { warnOnce("colony-allot", e); } }, 3);
}
/** The organic drops of a kill: the queen eats them if she is near, otherwise a larva does and grows in 30 seconds. */
export function allot(dim, at, home) {
  let drops = []; try { drops = dim.getEntities({ type: "minecraft:item", location: at, maxDistance: 3 }); } catch { return; }
  const all = drops, larder = larderAt(dim.id, home);
  drops = drops.filter((d) => ORGANIC.test(d.getComponent("minecraft:item")?.itemStack?.typeId.replace("minecraft:", "") ?? ""));
  if (larder) putAway(dim, larder.room, all.filter((d) => !drops.includes(d)));
  if (!drops.length) return;
  let queen; try { queen = dim.getEntities({ type: QUEEN, location: home, maxDistance: 32 })[0]; } catch {}
  if (larder) {   // the queen's half is hers as before; the rest is walked to the larvae, where one can see it
    if (queen) drops.forEach((d, i) => { if (i % 2 === 0) try { d.teleport({ ...queen.location }); } catch (e) { warnOnce("colony-drop", e); } });
    lay(dim, larder.rec, drops.filter((d, i) => !queen || i % 2 === 1), (r) => larvaCells(dim, r, Math.max(r.a, r.b) + 3), feed);
    return;
  }
  const cells = larvaCells(dim, home);
  drops.forEach((d, i) => {
    try {
      if (cells.length && (!queen || i % 2 === 1)) { const c = cells.shift(); d.remove(); feed(dim, c); }
      else if (queen) d.teleport({ ...queen.location });
    } catch (e) { warnOnce("colony-drop", e); }
  });
}
let registry = () => new Map();   // ants.js hands in its cell list (it imports this file)
export const onCells = (fn) => { registry = fn; };
function larvaCells(dim, home, reach = 24) {
  return [...registry().values()].filter((c) => {
    if (c.d !== dim.id || dist(c, home) > reach) return false;
    try { const b = dim.getBlock(c); return b?.typeId === CELL && (b.permutation.getState("qol:larvae") ?? 0) > 0; } catch { return false; }
  });
}
function feed(dim, c) {
  try { dim.spawnParticle("minecraft:villager_happy", { x: c.x + 0.5, y: c.y + 0.8, z: c.z + 0.5 }); } catch {}
  system.runTimeout(() => {
    try {
      const b = dim.getBlock(c); if (b?.typeId !== CELL) return;
      const holes = b.permutation.getState("qol:holes") ?? 1, larvae = b.permutation.getState("qol:larvae") ?? 0; if (!larvae) return;
      b.setPermutation(BlockPermutation.resolve(CELL, { "qol:holes": holes, "qol:larvae": larvae - 1 }));
      dim.spawnEntity(Math.random() < 0.1 ? SOLDIER : WORKER, { x: c.x + 0.5, y: c.y + 1.1, z: c.z + 0.5 }).addTag(NEST);
    } catch (e) { warnOnce("colony-grow", e); }
  }, 600);
}
export const hunting = (id) => hunts.get(id);
