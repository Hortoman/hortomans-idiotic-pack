// POOP (T54, his order 2026-12-31): shells for the chocolate hose, thrown like a snowball, eight round gunpowder make a bomb. Whoever is hit gets what Humbaba's fling does to you (humbaba.js, `clod`): slow and poisoned.
// Where it comes from (my choice): animals leave it, chocolate rain brings it. Nothing here breaks blocks. NOT TESTED IN GAME.
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { SPECS } from "./gun_data.js";
import { sound } from "./gun_feel.js";
import { chocolateEvent } from "./chocolate.js";
export const POOP = "qol:poop", THROWN = "qol:poop_thrown", BOMB = "qol:poop_bomb_thrown", MUCK = SPECS.muck;
const valid = (e) => { try { return !!e && e.isValid !== false; } catch { return false; } };
const family = (e, f) => { try { return !!e.getComponent("minecraft:type_family")?.hasTypeFamily(f); } catch { return false; } };
const mine = (e) => { try { return !!e.getComponent("minecraft:is_tamed") || family(e, "qol_tamed"); } catch { return false; } };
/** what Humbaba's fling gives */
export function muck(e, slow = MUCK.slow, poison = MUCK.poison) {
  if (!valid(e) || e.struck) return;
  try { e.addEffect("slowness", slow, { amplifier: MUCK.level }); e.addEffect("poison", poison, { amplifier: 0 }); } catch (err) { warnOnce("poop-effect", err); }
}
const dust = (dim, id, at) => { try { dim.spawnParticle(id, at); } catch { /* out of the loaded land */ } };
/** where the stuff from the hose flies and lands */
export function squirt(dim, a, b) { const n = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z), k = Math.min(5, Math.ceil(n / 2.5)); for (let i = 1; i < k; i++) dust(dim, "qol:muck", { x: a.x + (b.x - a.x) * i / k, y: a.y + (b.y - a.y) * i / k, z: a.z + (b.z - a.z) * i / k }); dust(dim, "qol:muck_splat", b); }
const hurt = (e, n, by) => { try { e.applyDamage(n, valid(by) ? { cause: "entityAttack", damagingEntity: by } : { cause: "entityAttack" }); } catch (err) { warnOnce("poop-hurt", err); } };
/** The bomb. Everybody near, except who threw it and what is tame */
export function splat(dim, at, by) {
  const b = MUCK.bomb; let n = 0;
  for (const e of dim.getEntities({ location: at, maxDistance: b.radius })) { try { if (e.id === by?.id || mine(e) || !e.getComponent("minecraft:health")) continue; const l = e.location, d = Math.hypot(l.x - at.x, l.y - at.y, l.z - at.z); hurt(e, Math.max(1, Math.round(b.damage * (1 - d / b.radius / 1.5))), by); muck(e, b.slow, b.poison); n++; } catch (err) { warnOnce("poop-one", err); } }
  for (let i = 0; i < 14; i++) { const a = i * 2.4, r = b.radius * Math.sqrt(i / 14); dust(dim, "qol:muck_splat", { x: at.x + Math.cos(a) * r, y: at.y + 0.4, z: at.z + Math.sin(a) * r }); }
  sound(dim, "mob.slime.big", at, 0.5, 2); sound(dim, "random.explode", at, 1.6, 0.6); return n;
}
function landed(ev) {
  try {
    const p = ev.projectile, id = p?.typeId; if (id !== THROWN && id !== BOMB) return;
    const at = { ...ev.location }, dim = ev.dimension, by = ev.source; let hit; try { hit = ev.getEntityHit?.()?.entity; } catch { /* it hit a block */ }
    try { p.remove(); } catch { /* already gone */ }
    if (id === BOMB) { splat(dim, at, by); return; }
    dust(dim, "qol:muck_splat", at); sound(dim, "mob.slime.attack", at, 0.7, 1); if (hit && hit.id !== by?.id && hit.getComponent("minecraft:health")) { hurt(hit, MUCK.throw, by); muck(hit); }
  } catch (e) { warnOnce("poop-landed", e); }
}
const EVERY = 400, LYING = 6, GIVERS = ["cow", "pig", "sheep", "horse", "goat", "llama", "camel", "mooshroom", "wolf", "cat", "panda", "qol_mount"];
/** One animal near each player, every twenty seconds or so; never more than six on the ground around him */
export function drops(player, rnd = Math.random) {
  const dim = player.dimension, at = player.location; if (dim.getEntities({ type: "minecraft:item", location: at, maxDistance: 32 }).filter((i) => { try { return i.getComponent("minecraft:item").itemStack.typeId === POOP; } catch { return false; } }).length >= LYING) return false;
  const near = dim.getEntities({ location: at, maxDistance: 24, excludeTypes: ["minecraft:player", "minecraft:item"] }).filter((e) => GIVERS.some((f) => family(e, f) || e.typeId === "minecraft:" + f)), rain = chocolateEvent.active(player);
  let spot; if (near.length) spot = near[Math.floor(rnd() * near.length)].location; if (rain && (!spot || rnd() < 0.7)) { const a = rnd() * 6.283, r = 2 + rnd() * 5; spot = { x: at.x + Math.cos(a) * r, y: at.y + 5, z: at.z + Math.sin(a) * r }; }
  if (!spot) return false;
  try { dim.spawnItem(new ItemStack(POOP, 1), { x: spot.x, y: spot.y + 0.3, z: spot.z }); } catch (e) { warnOnce("poop-drop", e); return false; }
  sound(dim, "mob.slime.small", spot, 0.6, 0.5); return true;
}
export function poopTick() { const t = system.currentTick; if (t % 40) return; for (const p of world.getAllPlayers()) { try { if (t % EVERY === 0 || chocolateEvent.active(p)) drops(p); } catch (e) { warnOnce("poop-tick", e); } } }
export function initPoop() { world.afterEvents.projectileHitBlock.subscribe(landed); world.afterEvents.projectileHitEntity.subscribe(landed); }
