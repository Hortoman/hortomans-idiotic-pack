// FOR CLAUDE: read ../docs/LASER_GUNS.md first. THE PLAYER'S LASER GUNS (2.17.0, owner 2026-12-24): "make the aliens gun a weapon available to the player with the same properties".
// Same as the gun alien: 4 degree bloom, 20 % misfire (16 degrees). NO JAM (owner 2026-12-24 21:23: "make the gun dont jam for player"; only the alien's jams). Trail and light come from lasers.js. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { bloom, SPEED, BLOOM_DEG, WILD_CHANCE, WILD_DEG } from "./lasers.js";

export const GUNS = { "qol:laser_blaster": "qol:shot_blaster", "qol:laser_gun_iron": "qol:shot_iron", "qol:laser_gun_copper": "qol:shot_copper", "qol:laser_gun_gold": "qol:shot_gold" };
export const WAIT = 10;   // ticks between shots
const last = new Map();
const sound = (dim, id, at, pitch = 1) => { try { dim.runCommand(`playsound ${id} @a ${at.x.toFixed(1)} ${at.y.toFixed(1)} ${at.z.toFixed(1)} 1 ${pitch}`); } catch {} };
/** Pull the trigger. Returns "shot" or "no". */
export function fire(player, id, rnd = Math.random) {
  const shot = GUNS[id], now = system.currentTick;
  if (!shot || now - (last.get(player.id) ?? -WAIT) < WAIT) return "no";
  last.set(player.id, now);
  const h = player.getHeadLocation(), v = player.getViewDirection();
  const dir = bloom(v, rnd() < WILD_CHANCE ? WILD_DEG : BLOOM_DEG, rnd), vel = { x: dir.x * SPEED, y: dir.y * SPEED, z: dir.z * SPEED };
  let e; try { e = player.dimension.spawnEntity(shot, { x: h.x + v.x * 1.2, y: h.y + v.y * 1.2 - 0.15, z: h.z + v.z * 1.2 }); } catch (err) { warnOnce("gun-spawn", err); return "no"; }
  const p = e.getComponent("minecraft:projectile");
  try { p.owner = player; } catch {}
  try { p.shoot(vel); } catch (err) { warnOnce("gun-shoot", err); try { e.applyImpulse(vel); } catch {} }
  sound(player.dimension, "mob.blaze.shoot", h, 1.8);
  return "shot";
}
export function laserGunForget(id) { last.delete(id); }
export function initLaserGuns() {
  world.afterEvents.itemUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (GUNS[id]) fire(ev.source, id); } catch (e) { warnOnce("gun-use", e); } });
}
