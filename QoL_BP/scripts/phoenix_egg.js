// THE EGG AND THE REARING OF THE PHOENIX (T64; the owner, 2027-01-01, 20:20 and 23:19: the egg hatches into a chick that fights beside you and grows into your own phoenix, which can be ridden).
// Egg: put it down, it must lie WARM: fire, lava, magma or a campfire within two blocks. One Minecraft day of warmth, half of that with two kinds of heat or more. It never goes cold for good. Crouch and tap: back into the bag. Tap: what it is doing.
// Rearing: one body, qol:black_phoenix, from a hen's size to full size; how far it has come is its dynamic property "qol:grow", 0 to 100. It grows by itself while it is fed (meat, one meal lasts a day; about three days in all), a little with each meal and with each thing it has killed.
//   under 40 a chick, under 100 a fledgling (both on foot, both fight for you), 100: full grown, and it can be ridden (phoenix_ride.js, mounts.js). NOT TESTED IN GAME.
import { world, system, ItemStack } from "@minecraft/server";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";
import { PHOENIX } from "./phoenix_ride.js";
import { tame } from "./mounts.js";
export const EGG = "qol:phoenix_egg_laid", EGG_ITEM = "qol:phoenix_egg", DAY = 24000;
export const MEAT = new Set(["beef", "porkchop", "chicken", "mutton", "rabbit", "cod", "salmon", "tropical_fish", "rotten_flesh", "cooked_beef", "cooked_porkchop", "cooked_chicken", "cooked_mutton", "cooked_rabbit", "cooked_cod", "cooked_salmon"].map((n) => `minecraft:${n}`));
export const ALONE = 100 / 3 / DAY, MEAL = 5, KILL = 3, AGAIN = 2400, TEEN = 40;          // growth a tick while it is fed, for a meal, for a kill; ticks before another meal counts; when the chick becomes a fledgling
const HOT = { "minecraft:lava": "lava", "minecraft:flowing_lava": "lava", "minecraft:fire": "fire", "minecraft:soul_fire": "fire", "minecraft:magma": "magma", "minecraft:campfire": "campfire", "minecraft:soul_campfire": "campfire", "minecraft:lit_furnace": "oven", "minecraft:lit_blast_furnace": "oven", "minecraft:lit_smoker": "oven" };
const get = (e, k) => { try { return e.getDynamicProperty(k); } catch { return undefined; } }, put = (e, k, v) => { try { e.setDynamicProperty(k, v); } catch (x) { warnOnce("phoenix-keep", x); } }, set = (e, k, v) => { try { if (e.getProperty(k) !== v) e.setProperty(k, v); } catch (x) { warnOnce("phoenix-show", x); } };
const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} }, say = (p, t) => { try { p.sendMessage(t); } catch {} }, sound = (e, id, pitch = 1, volume = 1) => { try { e.dimension.playSound(id, e.location, { pitch, volume }); } catch {} }, puff = (e, id, n = 1, r = 0.4, h = 0.6) => { for (let i = 0; i < n; i++) try { e.dimension.spawnParticle(id, { x: e.location.x + (Math.random() - 0.5) * 2 * r, y: e.location.y + Math.random() * h, z: e.location.z + (Math.random() - 0.5) * 2 * r }); } catch {} };
const who = (id) => world.getAllPlayers().find((p) => p.id === id);
/** how many kinds of heat are near enough */
export function heat(d, l) { const kinds = new Set(), x = Math.floor(l.x), y = Math.floor(l.y + 0.1), z = Math.floor(l.z); for (let a = -2; a <= 2; a++) for (let b = -2; b <= 1; b++) for (let c = -2; c <= 2; c++) { let q; try { q = d.getBlock({ x: x + a, y: y + b, z: z + c }); } catch { continue; } const k = HOT[q?.typeId]; if (!k) continue; if (k === "campfire") { try { if (q.permutation.getState("extinguished") === true) continue; } catch {} } kinds.add(k); } return kinds.size; }
const STEP = 20;
/** one second of an egg that somebody has put down */
export function warm(e) {
  if (e.getProperty("qol:nest") === true) { if (Math.random() < 0.3) puff(e, "minecraft:basic_smoke_particle"); return; } const h = heat(e.dimension, e.location), was = get(e, "qol:warmth") ?? 0, now = Math.min(100, was + (h ? 100 * STEP / DAY * Math.min(2, h) : 0)); if (now !== was) put(e, "qol:warmth", now); set(e, "qol:cracks", now >= 85 ? 3 : now >= 55 ? 2 : now >= 25 ? 1 : 0);
  if (h) { puff(e, "minecraft:basic_flame_particle", 1, 0.5, 0.2); if (now > 25 && Math.random() < now / 260) { set(e, "qol:rocks", true); system.runTimeout(() => { try { set(e, "qol:rocks", false); } catch {} }, 16); sound(e, "block.turtle_egg.crack", 0.6 + Math.random() * 0.3, 0.8); } } if (now >= 100) hatchEgg(e);
}
function hatchEgg(e) {
  const d = e.dimension, l = { ...e.location }, owner = who(get(e, "qol:owner")) ?? d.getPlayers({ location: l, maxDistance: 24 })[0]; if (!owner) return;          // it waits until somebody is there
  let b; try { b = d.spawnEntity(PHOENIX, l); b.triggerEvent("qol:hatched"); } catch (x) { warnOnce("phoenix-hatch", x); return; } try { b.getComponent("minecraft:tameable")?.tame(owner); } catch (x) { warnOnce("phoenix-tame", x); } put(b, "qol:owner", owner.id); put(b, "qol:grow", 0); put(b, "qol:fed", clock() + DAY / 2); set(b, "qol:age", 0);
  puff(e, "minecraft:lava_particle", 14, 0.5, 1); puff(e, "minecraft:basic_smoke_particle", 14, 0.7, 1); sound(e, "block.turtle_egg.hatch", 0.6, 2); sound(e, "mob.chicken.say", 0.5, 2); e.remove(); say(owner, "§6§oIt is black, wet and furious, and it has decided that you are its mother."); say(owner, "§7Feed it meat. It fights beside you. Crouch + tap: wait or follow.");
}
const clock = () => { try { return world.getAbsoluteTime(); } catch { return system.currentTick; } };
export const grown = (b) => get(b, "qol:grow") ?? 100;
/** puts on it what it has come to: size, health, strength, the saddle */
export function raise(b, by) {
  const was = grown(b), now = Math.max(0, Math.min(100, was + by)); if (now === was) return now; put(b, "qol:grow", now); set(b, "qol:age", Math.round(now)); const p = who(get(b, "qol:owner"));
  if (was < TEEN && now >= TEEN) { try { b.triggerEvent("qol:fledged"); } catch (e) { warnOnce("phoenix-fledged", e); } sound(b, "mob.phantom.flap", 0.9, 2); if (p) say(p, "§6§oThe down is gone. It has feathers now, and opinions."); }
  if (was < 100 && now >= 100) { try { b.triggerEvent("qol:tamed"); } catch (e) { warnOnce("phoenix-grown", e); } sound(b, "mob.enderdragon.growl", 1.25, 3); puff(b, "minecraft:lava_particle", 20, 3, 3); if (p) say(p, "§6§oIt is as big as what it came from. It lowers its back to you."); } return now;
}
/** a piece of meat in the hand, a tap. @returns whether it ate */
export function feed(b, p) {
  const t = clock(), last = get(b, "qol:meal") ?? -AGAIN, hungry = (get(b, "qol:fed") ?? 0) < t; if (grown(b) >= 100) { let h; try { h = b.getComponent("minecraft:health"); } catch {} if (!h || h.currentValue >= h.effectiveMax) return false; h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 20)); }
  else if (t - last < AGAIN && !hungry) { bar(p, "§7It is full. §8Try again in a while."); return false; }
  put(b, "qol:fed", t + DAY); put(b, "qol:meal", t); const now = raise(b, MEAL); try { b.playAnimation("animation.qol_ares_phoenix.bite", { controller: "qol_phoenix_bite", blendOutTime: 0.1 }); const h = b.getComponent("minecraft:health"); h?.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + 10)); } catch {} sound(b, "mob.phantom.bite", 1.3 - now / 200, 1); puff(b, "minecraft:heart_particle", 2, 0.5, 1.2); if (now < 100) bar(p, `§6Grown: ${Math.floor(now)} %`); return true;
}
/** ticks: how many have gone by */
export function rear(b, ticks) { const g = grown(b); if (g >= 100) return; const t = clock(); if ((get(b, "qol:fed") ?? 0) > t) { raise(b, ALONE * ticks); return; } const p = who(get(b, "qol:owner")); if (p && p.dimension.id === b.dimension.id && t - (get(b, "qol:cried") ?? -9999) > 1200) { put(b, "qol:cried", t); sound(b, "mob.chicken.say", 0.5 - g / 400, 2); bar(p, "§7Your phoenix is hungry. §8Meat."); } }
/** the rod that ends the waiting, for the cheat menu */
export function hurry(p) { let n = 0; for (const b of p.dimension.getEntities({ type: PHOENIX, location: p.location, maxDistance: 32 })) if (grown(b) < 100) { raise(b, 30); n++; } for (const e of p.dimension.getEntities({ type: EGG, location: p.location, maxDistance: 32 })) if (e.getProperty("qol:nest") !== true) { put(e, "qol:warmth", Math.min(99.9, (get(e, "qol:warmth") ?? 0) + 50)); n++; } return n; }
function lay(p, block, face) {
  const at = { x: block.location.x + 0.5, y: block.location.y, z: block.location.z + 0.5 }, by = { Up: [0, 1, 0], Down: [0, -1, 0], North: [0, 0, -1], South: [0, 0, 1], West: [-1, 0, 0], East: [1, 0, 0] }[String(face)] ?? [0, 1, 0]; at.x += by[0]; at.y += by[1]; at.z += by[2]; let free; try { free = p.dimension.getBlock(at); } catch {} if (!free || !(free.isAir || /carpet/.test(free.typeId))) return;
  const c = p.getComponent("minecraft:inventory").container, i = p.selectedSlotIndex, s = c.getItem(i); if (s?.typeId !== EGG_ITEM) return; try { const e = p.dimension.spawnEntity(EGG, at); put(e, "qol:owner", p.id); const w = Number(s.getDynamicProperty?.("warmth") ?? 0); if (w) put(e, "qol:warmth", w); c.setItem(i, undefined); sound(e, "dig.stone", 0.7); bar(p, heat(p.dimension, at) ? "§6It lies warm." : "§7It is too cold here. §8Fire, lava, magma or a campfire beside it."); } catch (x) { warnOnce("phoenix-lay", x); }
}
function touch(e, p) {
  if (p.isSneaking) { const it = new ItemStack(EGG_ITEM, 1); try { it.setDynamicProperty("warmth", get(e, "qol:warmth") ?? 0); } catch {} const left = p.getComponent("minecraft:inventory").container.addItem(it); if (left) { bar(p, "§7No room for it."); return; } e.remove(); return; }
  const w = get(e, "qol:warmth") ?? 0; bar(p, !heat(e.dimension, e.location) ? "§7It is too cold here. §8Fire, lava, magma or a campfire beside it." : w < 25 ? "§6Warm. §7Nothing moves yet." : w < 55 ? "§6Something knocks." : w < 85 ? "§6It knocks back." : "§6Not long now.");
}
let nestOf = () => false; export const onNest = (f) => { nestOf = f; };          // phoenix_nest.js says who may take the one in the nest
/** Out of a spawn egg or a command: grown, and it belongs to whoever stands nearest. One that hatched or came from the menu has its owner already */
export function stray(b) { try { if (!b.isValid || b.typeId !== PHOENIX || get(b, "qol:owner") !== undefined || b.getTags().length) return false; const near = b.dimension.getPlayers({ location: b.location, maxDistance: 16, closest: 1 })[0]; if (!near) return false; tame(b, near); return true; } catch (x) { warnOnce("phoenix-stray", x); return false; } }
export function initEgg() {
  world.afterEvents.entitySpawn.subscribe((e) => { try { if (e.entity?.typeId !== PHOENIX || (e.cause !== undefined && e.cause !== "Spawned")) return; const b = e.entity; system.runTimeout(() => stray(b), 3); } catch { /* gone already */ } });
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => { if (e.itemStack?.typeId !== EGG_ITEM || e.isFirstEvent === false) return; e.cancel = true; const { player, block, blockFace } = e; system.run(() => lay(player, block, blockFace)); });
  world.beforeEvents.playerInteractWithEntity.subscribe((e) => { const t = e.target, p = e.player; if (t?.typeId === EGG) { e.cancel = true; system.run(() => { try { t.getProperty("qol:nest") === true ? nestOf(p) : touch(t, p); } catch (x) { warnOnce("phoenix-touch", x); } }); return; } if (t?.typeId !== PHOENIX || p.isSneaking || !MEAT.has(e.itemStack?.typeId)) return; if (grown(t) >= 100) { const h = t.getComponent("minecraft:health"); if (!h || h.currentValue >= h.effectiveMax) return; } e.cancel = true; system.run(() => { if (!feed(t, p)) return; try { const c = p.getComponent("minecraft:inventory").container, i = p.selectedSlotIndex, s = c.getItem(i); if (!s || !MEAT.has(s.typeId) || String(p.getGameMode()).toLowerCase() === "creative") return; if (s.amount > 1) { s.amount--; c.setItem(i, s); } else c.setItem(i, undefined); } catch (x) { warnOnce("phoenix-feed", x); } }); });
  world.afterEvents.entityDie.subscribe((e) => { const b = e.damageSource?.damagingEntity; if (b?.typeId !== PHOENIX || grown(b) >= 100) return; put(b, "qol:fed", Math.max(get(b, "qol:fed") ?? 0, clock() + DAY / 2)); raise(b, KILL); });
  system.runInterval(timed("phoenix-egg", () => { const seen = new Set(); for (const p of world.getAllPlayers()) { let all = []; try { all = [...p.dimension.getEntities({ type: EGG, location: p.location, maxDistance: 64 }), ...p.dimension.getEntities({ type: PHOENIX, location: p.location, maxDistance: 96 })]; } catch { continue; } for (const e of all) { if (seen.has(e.id)) continue; seen.add(e.id); try { e.typeId === EGG ? warm(e) : rear(e, STEP); } catch (x) { warnOnce("phoenix-rear", x); } } } }), STEP);
}
