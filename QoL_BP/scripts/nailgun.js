// THE NAILGUN THAT IS ALSO A RAILGUN (T53, his order 2026-12-31). A nail in the legs holds a mob to the floor for a moment. The ability is HELD: up to twenty seconds, then three nails that take along whatever is not massive,
// up to ten blocks, and pin it to the wall for two seconds; one nail takes all it meets. Held too long it goes off in your hands. Numbers: design/gun_specs.json. NOT TESTED IN GAME.
// Holding: crouch and hold the trigger, let go to shoot. The button on the screen is only a tap for the game (hud_buttons.js), so there: tap to begin, tap again or shoot to let go.
import { system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { SPECS } from "./gun_data.js";
import { isDown } from "./gun_damage.js";
import { wire, sound, ping, shake, burst, splash, spark } from "./gun_feel.js";
const NAIL = SPECS.kinds.nailgun, RAIL = NAIL.alt, LEGS = NAIL.legs;
const family = (e, ...f) => { try { const t = e.getComponent("minecraft:type_family"); return f.some((x) => t?.hasTypeFamily(x)); } catch { return false; } };
/** half its width and its height */
export function size(e) {
  try { const { extent } = e.getAABB(); if (extent.x > 0) return { half: extent.x, tall: extent.y * 2 }; } catch { /* an older game */ }
  try { return { half: 0.4, tall: Math.max(0.6, e.getHeadLocation().y - e.location.y + 0.2) }; } catch { return { half: 0.4, tall: 1.8 }; }
}
const HUGE = ["minecraft:warden", "minecraft:wither", "minecraft:ender_dragon", "minecraft:ravager", "minecraft:elder_guardian"];
/** Too much body for a nail: bosses, what is two blocks wide or more than three and a half tall, and what has the life of a boss. Players are not carried either: their screen would not stand it */
export function massive(e) {
  if (e.struck || HUGE.includes(e.typeId) || e.typeId === "minecraft:player" || family(e, "boss", "qol_humbaba", "qol_hydra", "qol_nyarlathotep", "qol_ares")) return true;
  const { half, tall } = size(e); if (half >= 0.95 || tall > 3.5) return true;
  try { return e.getComponent("minecraft:health").effectiveMax >= 200; } catch { return false; }
}
const still = (e, ticks) => { try { e.addEffect("slowness", ticks, { amplifier: 255, showParticles: false }); } catch { /* it cannot be slowed */ } };

// ---- a nail in the legs
const nailed = new Map();       // mob -> the tick from which a nail can hold it again
/** Was it the legs? Then it stands still for a moment. After that it is free for a while: no mob is nailed down for good by holding the trigger */
export function legs(x, dim) {
  const e = x.e, now = system.currentTick; if (x.crit || x.kill || e.struck || massive(e) || now < (nailed.get(e.id) ?? 0)) return false;
  let low; try { low = x.at.y - e.location.y < size(e).tall * LEGS.part; } catch { return false; } if (!low) return false;
  nailed.set(e.id, now + LEGS.hold + LEGS.free); still(e, LEGS.hold); splash(dim, x.at, "steel"); sound(dim, "qol.gun.pin", x.at, 1.3, 0.8); return true;
}
/** the nail that stays where it hit, looking the way it flew */
export function leaveNail(dim, at, v, big = 1) { try { spark(dim, "qol:gun_nail", at, { dx: v.x, dy: v.y, dz: v.z, big }); } catch (e) { warnOnce("gun-nail", e); } }

// ---- carried and pinned
const flying = new Map();       // mob -> { e, dim, v, from, way, gone, wall, until, half }
const add = (a, v, k) => ({ x: a.x + v.x * k, y: a.y + v.y * k, z: a.z + v.z * k });
const taken = new Map();        // mob -> until when it cannot be taken along again: the second and third nail of a burst must not make thirty blocks of ten
/** The nail takes it along `v`, at most `far` blocks; a wall on the way and it hangs there */
export function carry(e, dim, v, far) {
  if (massive(e) || isDown(e) || flying.has(e.id) || system.currentTick < (taken.get(e.id) ?? 0)) return false;
  let from, wall; const { half, tall } = size(e); try { from = { ...e.location }; } catch { return false; }
  try { const b = dim.getBlockFromRay({ x: from.x, y: from.y + tall / 2, z: from.z }, v, { maxDistance: far + half + 0.3, includeLiquidBlocks: false, includePassableBlocks: false }); if (b) { const q = b.block.location, f = b.faceLocation; wall = Math.max(0, Math.hypot(q.x + f.x - from.x, q.y + f.y - from.y - tall / 2, q.z + f.z - from.z) - half - 0.05); } } catch (err) { warnOnce("gun-carry", err); }
  taken.set(e.id, system.currentTick + 20); flying.set(e.id, { e, dim, v, from, way: Math.min(far, wall ?? far), wall: wall !== undefined && wall <= far, gone: 0, half, tall }); still(e, 60); return true;
}
function pin(f, at, met = true) {
  f.at = at; f.until = system.currentTick + (met ? RAIL.pin : 0); if (!met) { try { f.e.applyKnockback({ x: f.v.x * 0.6, z: f.v.z * 0.6 }, 0.15); } catch { /* it does not move */ } return; }
  still(f.e, RAIL.pin); const q = add({ x: at.x, y: at.y + f.tall * 0.6, z: at.z }, f.v, f.half); leaveNail(f.dim, q, f.v, 2.2); splash(f.dim, q, "steel"); sound(f.dim, "qol.gun.pin", q, 0.8, 1.2);
}
function fly(f) {
  if (f.e.isValid === false || isDown(f.e)) return false;
  if (f.until !== undefined) { if (system.currentTick >= f.until) return false; try { f.e.teleport(f.at, { keepVelocity: false }); } catch { return false; } return true; }
  const next = Math.min(f.way, f.gone + RAIL.speed), to = add(f.from, f.v, next); let went = true;
  try { went = f.e.tryTeleport ? f.e.tryTeleport(to, { checkForBlocks: true, keepVelocity: false }) !== false : (f.e.teleport(to, { checkForBlocks: true }), true); } catch { return false; }
  if (!went) { pin(f, add(f.from, f.v, f.gone)); return true; }          // a corner, a step, a ceiling: that is a wall too
  f.gone = next; if (next >= f.way) pin(f, to, f.wall); return true;
}

// ---- the charge
const charging = new Map();     // player -> { player, id, from, tap, off: ticks without the gun in the hand }
export const chargeOf = (player) => charging.get(player.id);
/** how full: 0 to 1 */
export const full = (c, now = system.currentTick) => Math.min(1, (now - c.from) * (c.rate ?? 1) / RAIL.full);
/** what one of the three nails deals after so much of the charge */
export const force = (k) => RAIL.damage[0] + (RAIL.damage[1] - RAIL.damage[0]) * Math.pow(k, RAIL.curve);
export function beginCharge(player, id, tap, rate = 1) { charging.set(player.id, { player, id, tap, rate, from: system.currentTick, off: 0 }); wire(player, "charge", Math.round((RAIL.full + RAIL.grace) / rate)); ping(player, "qol.gun.coil", 0.6, 0.7); }
export function endCharge(player) { const c = charging.get(player.id); charging.delete(player.id); if (c) wire(player, "charge", 1); return c; }
/** Each tick. `api`: { hand(player) -> id, held(player) -> is the trigger down, dead(player), shoot(charge, k), blown(charge) } */
export function nailgunTick(api) {
  const now = system.currentTick;
  for (const [id, f] of flying) { let on = false; try { on = fly(f); } catch (e) { warnOnce("gun-fly", e); } if (!on) flying.delete(id); }
  if (now % 200 === 0) for (const m of [nailed, taken]) for (const [id, t] of m) if (now > t) m.delete(id);
  for (const c of [...charging.values()]) {
    const p = c.player, age = Math.round((now - c.from) * (c.rate ?? 1)); let id; try { id = api.hand(p); } catch { charging.delete(p.id); continue; }
    c.off = id === c.id ? 0 : c.off + 1;                                 // the button on the screen takes the hand away for a moment
    if (api.dead(p) || c.off > 6) { endCharge(p); api.lost?.(c); continue; }
    if (age >= RAIL.full + RAIL.grace) { endCharge(p); api.blown(c); continue; }
    if (!c.tap && age > 3 && !api.held(p)) { endCharge(p); api.shoot(c, full(c, now)); continue; }
    if (age >= RAIL.full) { if ((age - RAIL.full) % 5 === 0) { ping(p, "qol.gun.coil", 2, 1); shake(p, [0.12, 0.2]); } } else if (age && age % 20 === 0) ping(p, "qol.gun.coil", 0.6 + 1.1 * full(c, now), 0.5);
    if (age % 10 === 0) { const n = Math.floor(full(c, now) * 10); try { p.onScreenDisplay.setActionBar(age >= RAIL.full ? "§c§lLET GO" : `§b${"▮".repeat(n)}§8${"▮".repeat(10 - n)}`); } catch { /* no screen */ } }
  }
}
/** It went off in his hands */
export function blowUp(player, colour) {
  const dim = player.dimension, h = player.getHeadLocation(), v = player.getViewDirection(), n = Math.hypot(v.x, v.z) || 1;
  burst(dim, h, colour, 3); sound(dim, "qol.gun.both", h, 1.4, 1.2); sound(dim, "qol.gun.vent", h, 0.7, 1); shake(player, [0.9, 0.5]);
  try { player.applyDamage(RAIL.hurt, { cause: "magic" }); } catch (e) { warnOnce("gun-blown", e); } try { player.applyKnockback({ x: (-v.x / n) * 1.2, z: (-v.z / n) * 1.2 }, 0.4); } catch { /* he stands */ }
}
export function nailgunForget(id) { charging.delete(id); }
