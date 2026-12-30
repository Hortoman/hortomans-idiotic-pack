// 2.29.0: dead astronauts wander Mars (the vanilla husk and parched in a broken suit). Mars has no spawn rules, so they are placed by script,
// a few around each player, away from the landing complex.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { MARS_ID, PAD, topAt, isBuilt } from "./mars.js";
import { timed } from "./ruler.js";

export const HUSK = "qol:astronaut_husk", OLD = "qol:astronaut_parched";
export const EVERY = 300, CAP = 4, NEAR = 24, FAR = 40, SAFE = 64, CHANCE = 0.5, OLD_SHARE = 0.35;

export function astronautStep(rnd = Math.random, built = isBuilt) {
  for (const p of world.getAllPlayers()) {
    if (p.dimension.id !== MARS_ID || rnd() >= CHANCE) continue;
    const dim = p.dimension;
    let n = 0; try { for (const type of [HUSK, OLD]) n += dim.getEntities({ type, location: p.location, maxDistance: 72 }).length; } catch { continue; }
    if (n >= CAP) continue;
    const a = rnd() * Math.PI * 2, r = NEAR + rnd() * (FAR - NEAR);
    const x = Math.floor(p.location.x + Math.cos(a) * r) + 0.5, z = Math.floor(p.location.z + Math.sin(a) * r) + 0.5;
    if (Math.hypot(x - PAD.x, z - PAD.z) < SAFE || !built(Math.floor(x / 16), Math.floor(z / 16))) continue;
    try { dim.spawnEntity(rnd() < OLD_SHARE ? OLD : HUSK, { x, y: topAt(x, z) + 1.2, z }); } catch (e) { warnOnce("astronaut-spawn", e); }
  }
}
export function initAstronauts() {
  system.runInterval(timed("astronauts", () => { try { astronautStep(); } catch (e) { warnOnce("astronaut", e); } }), EVERY);
}
