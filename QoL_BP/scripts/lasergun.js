// FOR CLAUDE: read ../docs/LASER_GUNS.md first. THE PLAYER'S LASER GUNS (2.17.0, owner 2026-12-24): "make the aliens gun a weapon available to the player with the same properties".
// Same as the gun alien: 4 degree bloom, 20 % misfire (16 degrees), 1 % jam (red beeping 2 s, then it blows up in your hand and is gone). Trail and light come from lasers.js. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { bloom, SPEED, BLOOM_DEG, WILD_CHANCE, WILD_DEG, JAM_CHANCE, JAM_FUSE } from "./lasers.js";

export const GUNS = { "qol:laser_blaster": "qol:shot_blaster", "qol:laser_gun_iron": "qol:shot_iron", "qol:laser_gun_copper": "qol:shot_copper", "qol:laser_gun_gold": "qol:shot_gold" };
export const WAIT = 10;   // ticks between shots
const last = new Map(), jammed = new Set();
const sound = (dim, id, at, pitch = 1) => { try { dim.runCommand(`playsound ${id} @a ${at.x.toFixed(1)} ${at.y.toFixed(1)} ${at.z.toFixed(1)} 1 ${pitch}`); } catch {} };
function takeGun(player, id) {
  const c = player.getComponent("minecraft:inventory").container, held = player.selectedSlotIndex ?? 0;
  for (const i of [held, ...Array(c.size).keys()]) if (c.getItem(i)?.typeId === id) { c.setItem(i, undefined); return true; }
  return false;
}
function jam(player, id) {
  jammed.add(player.id);
  try { player.onScreenDisplay.setActionBar("§c§lJAMMED."); } catch {}
  for (let i = 0; i < JAM_FUSE; i += 5) system.runTimeout(() => { try { const l = player.location; sound(player.dimension, "note.bit", l, (1.2 + i / JAM_FUSE).toFixed(2)); player.dimension.spawnParticle("minecraft:basic_smoke_particle", player.getHeadLocation()); player.onScreenDisplay.setActionBar(i % 10 ? "§4§lJAMMED" : "§c§lJAMMED"); } catch {} }, i);
  system.runTimeout(() => {
    jammed.delete(player.id);
    try { takeGun(player, id); player.dimension.createExplosion(player.location, 1.2, { breaksBlocks: false, causesFire: false }); } catch (e) { warnOnce("gun-jam", e); }
  }, JAM_FUSE);
}
/** Pull the trigger. Returns "shot", "jam" or "no". */
export function fire(player, id, rnd = Math.random) {
  const shot = GUNS[id], now = system.currentTick;
  if (!shot || jammed.has(player.id) || now - (last.get(player.id) ?? -WAIT) < WAIT) return "no";
  last.set(player.id, now);
  if (rnd() < JAM_CHANCE) { jam(player, id); return "jam"; }
  const h = player.getHeadLocation(), v = player.getViewDirection();
  const dir = bloom(v, rnd() < WILD_CHANCE ? WILD_DEG : BLOOM_DEG, rnd), vel = { x: dir.x * SPEED, y: dir.y * SPEED, z: dir.z * SPEED };
  let e; try { e = player.dimension.spawnEntity(shot, { x: h.x + v.x * 1.2, y: h.y + v.y * 1.2 - 0.15, z: h.z + v.z * 1.2 }); } catch (err) { warnOnce("gun-spawn", err); return "no"; }
  const p = e.getComponent("minecraft:projectile");
  try { p.owner = player; } catch {}
  try { p.shoot(vel); } catch (err) { warnOnce("gun-shoot", err); try { e.applyImpulse(vel); } catch {} }
  sound(player.dimension, "mob.blaze.shoot", h, 1.8);
  return "shot";
}
export function laserGunForget(id) { last.delete(id); jammed.delete(id); }
export function initLaserGuns() {
  world.afterEvents.itemUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (GUNS[id]) fire(ev.source, id); } catch (e) { warnOnce("gun-use", e); } });
}
