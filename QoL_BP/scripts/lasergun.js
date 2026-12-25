// FOR CLAUDE: read ../docs/LASER_GUNS.md first. THE PLAYER'S LASER GUNS (2.17.0, owner 2026-12-24): "make the aliens gun a weapon available to the player with the same properties".
// Same as the gun alien: 4 degree bloom, 20 % misfire (16 degrees). NO JAM (owner 2026-12-24 21:23: "make the gun dont jam for player"; only the alien's jams). The ray, beam and light are in lasers.js (hitscan since 2.19.0). NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { shoot } from "./lasers.js";

export const GUNS = { "qol:laser_blaster": { damage: 1, colour: "red" }, "qol:laser_gun_iron": { damage: 2, colour: "green" }, "qol:laser_gun_copper": { damage: 4, colour: "blue" }, "qol:laser_gun_gold": { damage: 3, colour: "red" } };   // damage in half hearts
export const WAIT = 10;   // ticks between shots while the button is held: one shot per damage window (a hurt mob cannot be hurt again for 10 ticks)
const last = new Map();
const sound = (dim, id, at, pitch = 1) => { try { dim.runCommand(`playsound ${id} @a ${at.x.toFixed(1)} ${at.y.toFixed(1)} ${at.z.toFixed(1)} 1 ${pitch}`); } catch {} };
/** Pull the trigger: hitscan from the eyes, the beam drawn from the hand. Returns "shot" or "no". */
export function fire(player, id) {
  const gun = GUNS[id], now = system.currentTick;
  if (!gun || now - (last.get(player.id) ?? -WAIT) < WAIT) return "no";
  last.set(player.id, now);
  const h = player.getHeadLocation(), v = player.getViewDirection();
  const dir = v;   // 2.20.0: no bloom for the player
  const side = Math.hypot(v.x, v.z) || 1;   // the gun is in the right hand
  const start = { x: h.x + v.x * 0.9 - (v.z / side) * 0.3, y: h.y + v.y * 0.9 - 0.25, z: h.z + v.z * 0.9 + (v.x / side) * 0.3 };
  shoot(player.dimension, h, dir, { shooter: player, damage: gun.damage, colour: gun.colour, start });
  sound(player.dimension, "mob.blaze.shoot", h, 1.8);
  return "shot";
}
// FULL AUTO: while the use button is held the gun keeps firing (itemStartUse .. itemStopUse; needs `minecraft:use_modifiers` on the item)
const held = new Map();   // player id -> { player, id }
export function laserGunTick() {
  for (const [key, h] of held) {
    let now; try { now = h.player.getComponent("minecraft:inventory").container.getItem(h.player.selectedSlotIndex)?.typeId; } catch { held.delete(key); continue; }
    if (now !== h.id) { held.delete(key); continue; }
    try { fire(h.player, h.id); } catch (e) { warnOnce("gun-auto", e); }
  }
}
export function laserGunForget(id) { last.delete(id); held.delete(id); }
export function initLaserGuns() {
  world.afterEvents.itemUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (GUNS[id]) fire(ev.source, id); } catch (e) { warnOnce("gun-use", e); } });
  world.afterEvents.itemStartUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (GUNS[id]) held.set(ev.source.id, { player: ev.source, id }); } catch (e) { warnOnce("gun-hold", e); } });
  world.afterEvents.itemStopUse.subscribe((ev) => { try { held.delete(ev.source.id); } catch (e) { warnOnce("gun-release", e); } });
}
