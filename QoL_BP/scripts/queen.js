// 2.24.0: the ant queen's behaviour and the ant eggs (his design, docs/ANTS.md "colony"). NOT TESTED IN GAME.
// Queen: lays eggs around her, eats food thrown to her (heals, may lay), starved too long she lashes out at the nearest creature and lays a clutch,
// strikes whoever fights her, calls two soldiers at half health. Eggs: stack 1-4 like turtle eggs, can be picked up and placed, hatch into larvae.
import { world, system, ItemStack, BlockPermutation } from "@minecraft/server";
import { warnOnce, isCreative } from "./util.js";
import { angerAround, LARVA, SOLDIER, PHEROMONE } from "./ants.js";
import { timed } from "./ruler.js";

export const QUEEN = "qol:ant_queen", EGG = "qol:ant_egg";
export const LAY_MIN = 2400, LAY_MAX = 4800, HATCH_MIN = 2400, HATCH_MAX = 4800;   // 2-4 minutes each (guess)
export const HUNGER = 12000, TANTRUM_DAMAGE = 12, STRIKE_DAMAGE = 7, STRIKE_EVERY = 40, MAX_ANTS = 40, MAX_EGGS = 64;
const KEY = "qol:ant_eggs";
const rnd = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const FOODS = /beef|porkchop|chicken|mutton|rabbit|cod$|salmon|fish|rotten_flesh|spider_eye|apple|bread|carrot|potato|melon|berries|sugar|honey|cookie|pie|stew|leather|feather|wool|string|bone|slime_ball|ink_sac|egg$/;

// ---------------- eggs ----------------
let eggs = null;
export function loadEggs() {
  if (eggs) return eggs;
  eggs = new Map();
  try { for (const e of JSON.parse(world.getDynamicProperty(KEY) ?? "[]")) eggs.set(`${e.d}|${e.x},${e.y},${e.z}`, e); } catch { /* none */ }
  return eggs;
}
const save = () => { try { world.setDynamicProperty(KEY, JSON.stringify([...loadEggs().values()])); } catch (e) { warnOnce("eggs-save", e); } };
const count = (b) => { try { return b.permutation.getState("qol:eggs") ?? 1; } catch { return 1; } };
const setEggs = (b, n) => b.setPermutation(BlockPermutation.resolve(EGG, { "qol:eggs": Math.max(1, Math.min(4, n)) }));
export function register(dimId, x, y, z, at = system.currentTick + rnd(HATCH_MIN, HATCH_MAX)) {
  const m = loadEggs(); m.set(`${dimId}|${x},${y},${z}`, { d: dimId, x, y, z, at });
  while (m.size > MAX_EGGS) m.delete(m.keys().next().value);
  save();
}
export const unregister = (dimId, x, y, z) => { if (loadEggs().delete(`${dimId}|${x},${y},${z}`)) save(); };

export function hatchStep() {
  for (const [k, e] of loadEggs()) {
    if (system.currentTick < e.at) continue;
    try {
      const dim = world.getDimension(e.d), b = dim.getBlock({ x: e.x, y: e.y, z: e.z });
      if (!b) continue;   // not loaded: try later
      if (b.typeId === EGG) {
        const n = count(b); b.setType("minecraft:air");
        for (let i = 0; i < n; i++) dim.spawnEntity(LARVA, { x: e.x + 0.35 + 0.1 * i, y: e.y + 0.1, z: e.z + 0.5 });
      }
      loadEggs().delete(k); save();
    } catch (err) { warnOnce("egg-hatch", err); }
  }
}

/** Put a clutch of `n` eggs on free ground near the queen. Returns how many were laid. */
export function lay(queen, n) {
  const dim = queen.dimension, q = queen.location; let laid = 0;
  for (let tries = 0; tries < 30 && laid < n; tries++) {
    const x = Math.floor(q.x) + rnd(-5, 5), z = Math.floor(q.z) + rnd(-5, 5);
    for (let y = Math.floor(q.y) + 1; y >= Math.floor(q.y) - 2; y--) {
      let at, under; try { at = dim.getBlock({ x, y, z }); under = dim.getBlock({ x, y: y - 1, z }); } catch { break; }
      if (!at || !under || !at.isAir || under.isAir || under.isLiquid || under.typeId === EGG) continue;
      const k = Math.min(rnd(1, 3), n - laid);
      try { setEggs(at, k); register(dim.id, x, y, z); laid += k; } catch (e) { warnOnce("egg-lay", e); }
      break;
    }
  }
  return laid;
}

// ---------------- queen ----------------
const minds = new Map();   // queen id -> { fed, next, struck, called }
function mind(q) {
  let m = minds.get(q.id);
  if (!m) { m = { fed: system.currentTick, next: system.currentTick + rnd(LAY_MIN, LAY_MAX), struck: -1e9, hurtBy: null, hurtAt: -1e9, called: false }; minds.set(q.id, m); }
  return m;
}
const crowded = (q) => { try { return q.dimension.getEntities({ families: ["qol_ant"], location: q.location, maxDistance: 32 }).length >= MAX_ANTS; } catch { return true; } };
function pose(q) { try { q.setProperty("qol:strike", true); } catch {} system.runTimeout(() => { try { if (valid(q)) q.setProperty("qol:strike", false); } catch {} }, 18); }
function hit(q, target, dmg) { pose(q); try { target.applyDamage(dmg, { cause: "entityAttack", damagingEntity: q }); } catch (e) { warnOnce("queen-hit", e); } }

function feed(q, m) {
  let drops = []; try { drops = q.dimension.getEntities({ type: "minecraft:item", location: q.location, maxDistance: 6 }); } catch { return; }
  for (const d of drops) {
    let it; try { it = d.getComponent("minecraft:item")?.itemStack; } catch { continue; }
    if (!it || !FOODS.test(it.typeId.replace("minecraft:", ""))) continue;
    d.remove(); m.fed = system.currentTick;
    try { const h = q.getComponent("minecraft:health"); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 10)); } catch {}
    try { q.dimension.playSound?.("random.eat", q.location); } catch {}
    if (Math.random() < 0.5 && !crowded(q)) lay(q, rnd(1, 3));
    return;   // one mouthful at a time
  }
}

export function queenStep(q) {
  if (q.hasTag?.("qolzoo_calm")) return;          // a museum queen lays nothing
  const m = mind(q), now = system.currentTick;
  feed(q, m);
  if (now >= m.next) {
    m.next = now + rnd(LAY_MIN, LAY_MAX);
    if (!crowded(q)) lay(q, Math.random() < 0.15 ? rnd(4, 7) : 1);
  }
  // fighting back: whoever hurt her in the last 10 seconds, if within reach
  const foe = m.hurtBy;
  if (foe && now - m.hurtAt < 200 && valid(foe) && now - m.struck >= STRIKE_EVERY) {
    const a = foe.location, b = q.location;
    if (Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) <= 5) { m.struck = now; hit(q, foe, STRIKE_DAMAGE); }
  }
  // hunger tantrum: the closest creature, ants included (his rule)
  if (now - m.fed >= HUNGER) {
    let near = [];
    try { near = q.dimension.getEntities({ location: q.location, maxDistance: 8, closest: 6 }); } catch {}
    const t = near.find((e) => e.id !== q.id && e.typeId !== "minecraft:item" && !!e.getComponent?.("minecraft:health") && !(e.typeId === "minecraft:player" && isCreative(e)));
    if (t) { m.fed = now; hit(q, t, TANTRUM_DAMAGE); if (!crowded(q)) lay(q, rnd(3, 5)); }
  }
}

export function onHurt(e) {
  const q = e.hurtEntity; if (q?.typeId !== QUEEN) return;
  const who = e.damageSource?.damagingEntity; if (!who) return;
  const m = mind(q); m.hurtBy = who; m.hurtAt = system.currentTick;
  if (who.typeId === "minecraft:player") angerAround(who);
  if (Math.random() < 0.2) { try { q.dimension.spawnItem(new ItemStack(PHEROMONE, 1), q.location); } catch {} }
  if (!m.called) {
    const h = q.getComponent("minecraft:health");
    if (h && h.currentValue <= h.effectiveMax / 2) {
      m.called = true;
      for (const dx of [-2, 2]) { try { q.dimension.spawnEntity(SOLDIER, { x: q.location.x + dx, y: q.location.y, z: q.location.z }).addTag("qol_nest"); } catch (err) { warnOnce("queen-guard", err); } }
      if (who.typeId === "minecraft:player") angerAround(who);
    }
  }
}

export function onDie(e) {
  const q = e.deadEntity; if (q?.typeId !== QUEEN) return;
  minds.delete(q.id);
  try { q.dimension.spawnItem(new ItemStack(PHEROMONE, 4), q.location); q.dimension.spawnItem(new ItemStack(EGG, 3), q.location); } catch (err) { warnOnce("queen-die", err); }
}

export function initQueen() {
  world.afterEvents.entityHurt.subscribe((e) => { try { onHurt(e); } catch (err) { warnOnce("queen-hurt", err); } });
  world.afterEvents.entityDie.subscribe((e) => { try { onDie(e); } catch (err) { warnOnce("queen-die", err); } });
  // egg item on eggs: one more in the same block
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      if (e.block.typeId !== EGG || e.itemStack?.typeId !== EGG || !e.isFirstEvent || count(e.block) >= 4) return;
      e.cancel = true;
      const loc = e.block.location, dim = e.block.dimension, p = e.player;
      system.run(() => { try {
        const b = dim.getBlock(loc); if (!b || b.typeId !== EGG) return;
        setEggs(b, count(b) + 1);
        if (!isCreative(p)) { const slot = p.getComponent("minecraft:equippable").getEquipmentSlot("Mainhand"), it = slot.getItem(); if (it) { if (it.amount > 1) { it.amount -= 1; slot.setItem(it); } else slot.setItem(undefined); } }
      } catch (err) { warnOnce("egg-stack", err); } });
    } catch (err) { warnOnce("egg-before", err); }
  });
  world.afterEvents.playerPlaceBlock.subscribe((e) => { try { if (e.block.typeId === EGG) { const l = e.block.location; register(e.block.dimension.id, l.x, l.y, l.z); } } catch (err) { warnOnce("egg-place", err); } });
  world.afterEvents.playerBreakBlock.subscribe((e) => {
    try {
      if (e.brokenBlockPermutation.type.id !== EGG) return;
      const l = e.block.location, n = e.brokenBlockPermutation.getState("qol:eggs") ?? 1;
      unregister(e.block.dimension.id, l.x, l.y, l.z);
      e.block.dimension.spawnItem(new ItemStack(EGG, n), { x: l.x + 0.5, y: l.y + 0.3, z: l.z + 0.5 });
    } catch (err) { warnOnce("egg-break", err); }
  });
  system.runInterval(timed("queen", () => {
    try {
      hatchStep();
      const seen = new Set();
      for (const p of world.getAllPlayers()) for (const q of p.dimension.getEntities({ type: QUEEN, location: p.location, maxDistance: 48 })) {
        if (!seen.has(q.id)) { seen.add(q.id); try { queenStep(q); } catch (e) { warnOnce("queen-step", e); } }
      }
    } catch (err) { warnOnce("queen-tick", err); }
  }), 20);
}
