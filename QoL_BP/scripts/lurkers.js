// FOR CLAUDE: read ../HANDOFF.md first. TREE LURKER (2.5.0, owner request): `qol:tree_lurker`, 5 blocks tall, deals no damage (nothing in its entity file attacks). A player who SHOVES it
// (stands within PUSH_R blocks of its centre, horizontally, and no more than its height above the ground) is launched about 10 blocks up: Levitation 10 for LAUNCH_TICKS (the
// effect is version-proof, `applyKnockback` changed signature between API versions) plus Slow Falling for the way down (no fall damage). Cooldown per player.
// NOT TESTED IN GAME: the exact height (Levitation X lifts about 0.9 blocks per second per level: tune LAUNCH_TICKS), whether touching counts as "within PUSH_R".
import { world } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const LURKER = "qol:tree_lurker";
export const PUSH_R = 1.45, LAUNCH_TICKS = 22, FALL_TICKS = 420, COOLDOWN = 80;
const cool = new Map();   // playerId -> tick of the last launch
export function lurkersTick(tick) {
  if (tick % 4 !== 0) return;
  for (const p of world.getAllPlayers()) {
    if ((cool.get(p.id) ?? -1e9) + COOLDOWN > tick) continue;
    let near = [];
    try { near = p.dimension.getEntities({ type: LURKER, location: p.location, maxDistance: 4 }); } catch { continue; }
    const l = p.location;
    for (const m of near) {
      const q = m.location;
      if (Math.hypot(q.x - l.x, q.z - l.z) <= PUSH_R && l.y - q.y > -1 && l.y - q.y < 5) {
        cool.set(p.id, tick);
        try { p.addEffect("levitation", LAUNCH_TICKS, { amplifier: 9, showParticles: false }); p.addEffect("slow_falling", FALL_TICKS, { amplifier: 0, showParticles: false }); } catch (e) { warnOnce("lurker-launch", e); }
        try { p.playSound("dig.wood", { volume: 1.5, pitch: 0.6 }); } catch {}
        break;
      }
    }
  }
}
export const lurkersForget = (id) => cool.delete(id);
