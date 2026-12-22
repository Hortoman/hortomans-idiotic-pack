// FOR CLAUDE: read ../HANDOFF.md first. THE LURKERS (2.5.0 made them harmless and reacting to a shove; REWRITTEN in 2.6.0, owner: "i want it to be a hit with a lot of knockback like golems, and without
// feather falling ... it needs to shove you. Not respond to a shove"): `qol:tree_lurker` (5 blocks tall) and `qol:devils_horse` (the flying damselfly / dragonfly / water lurker, ONE mob) now ATTACK like any
// hostile mob (melee, see mob_import.py). Whoever one of them HITS is thrown: `afterEvents.entityHurt` with the lurker as the damaging entity -> `applyKnockback` away from the lurker with a big
// vertical part (an iron golem's toss). NO Slow Falling: the landing hurts, that is intended. Replaces the old proximity / Levitation trigger.
// NOT TESTED IN GAME: the height (VERTICAL_* is a guess: about 6-8 blocks), `applyKnockback`'s argument order (1.17.0 API: directionX, directionZ, horizontalStrength, verticalStrength; the object form of newer API
// versions is tried as a fallback).
import { world } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const LURKER = "qol:tree_lurker", HORSE = "qol:devils_horse", TROLL = "qol:rock_troll";
export const LAUNCH = { [LURKER]: { h: 1.6, v: 1.15 }, [HORSE]: { h: 1.1, v: 0.8 }, [TROLL]: { h: 1.4, v: 0.95 } };

export function launch(victim, from, strength) {
  const q = victim.location;
  let dx = q.x - from.x, dz = q.z - from.z; const d = Math.hypot(dx, dz);
  if (d < 0.01) { const a = Math.random() * Math.PI * 2; dx = Math.cos(a); dz = Math.sin(a); } else { dx /= d; dz /= d; }
  try { victim.applyKnockback(dx, dz, strength.h, strength.v); return true; }
  catch (e1) {
    try { victim.applyKnockback({ x: dx * strength.h, z: dz * strength.h }, strength.v); return true; }
    catch (e2) { warnOnce("lurker-knockback", e2); return false; }
  }
}

export function initLurkers() {
  world.afterEvents.entityHurt.subscribe((e) => {
    try {
      const src = e.damageSource?.damagingEntity, strength = src && LAUNCH[src.typeId];
      if (!strength || e.damageSource.cause !== "entityAttack") return;
      if (launch(e.hurtEntity, src.location, strength)) { try { e.hurtEntity.dimension.playSound?.("dig.wood", e.hurtEntity.location, { volume: 1.5, pitch: 0.6 }); } catch {} }
    } catch (err) { warnOnce("lurker-hit", err); }
  });
}
export const lurkersTick = () => {};      // kept so main.js keeps its slot (nothing to do per tick any more)
export const lurkersForget = () => {};
