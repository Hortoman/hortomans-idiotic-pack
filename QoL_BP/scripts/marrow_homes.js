// Where Marrow lives (his answers, 2027-01-01): the top floors of Babel (babel_floors.js), the Nether (spawn_rules/marrow_skeleton.json), deep caves near lava and the hell under Mars (here).
// The game's own rules cannot ask for lava nearby, and they do not know Mars, so: one that was born by itself in a cave of the Overworld stays only if there is lava close by; and under the temple of Mars a few come out of the dark round a player.
import { world, system, BlockVolume } from "@minecraft/server";
import { MARROW } from "./evil_skeleton.js";
import { isBelow } from "./mars_complex.js";
import { MARS_ID, PAD } from "./mars.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";

export const LAVA = 10, HELL = { most: 4, near: 40, ring: [16, 28], odds: 0.25 };   // blocks; at most so many within `near`; one look every five seconds
/** Lava within LAVA blocks? Not sure (land not loaded): yes, he may stay. */
export function byLava(dim, l) {
  const f = Math.floor; try { return dim.containsBlock(new BlockVolume({ x: f(l.x) - LAVA, y: Math.max(-64, f(l.y) - 6), z: f(l.z) - LAVA }, { x: f(l.x) + LAVA, y: f(l.y) + 6, z: f(l.z) + LAVA }), { includeTypes: ["minecraft:lava", "minecraft:flowing_lava"] }, true); } catch { return true; }
}
export function born(e) {
  const m = e.entity; if (m?.typeId !== MARROW || e.cause !== "Spawned") return;
  try { if (m.dimension.id === "minecraft:overworld" && m.location.y < 50 && !(m.getTags?.() ?? []).length && !byLava(m.dimension, m.location)) m.remove(); } catch (err) { warnOnce("marrow-born", err); }
}
const fair = (p) => { try { return !/creative|spectator/i.test(String(p.getGameMode())); } catch { return true; } };
export function hellStep(rnd = Math.random) {
  for (const p of world.getAllPlayers()) {
    try {
      if (p.dimension.id !== MARS_ID || !fair(p) || !isBelow(p.location, PAD) || rnd() >= HELL.odds) continue;
      if (p.dimension.getEntities({ type: MARROW, location: p.location, maxDistance: HELL.near }).length >= HELL.most) continue;
      const a = rnd() * 2 * Math.PI, d = HELL.ring[0] + rnd() * (HELL.ring[1] - HELL.ring[0]), x = Math.floor(p.location.x + Math.cos(a) * d), z = Math.floor(p.location.z + Math.sin(a) * d); if (!isBelow({ x, y: p.location.y, z }, PAD)) continue;
      for (let y = Math.floor(p.location.y) + 6; y > p.location.y - 10; y--) {
        const g = p.dimension.getBlock({ x, y: y - 1, z }), b = p.dimension.getBlock({ x, y, z }), c = p.dimension.getBlock({ x, y: y + 1, z }), t = p.dimension.getBlock({ x, y: y + 2, z }); if (!g || !b || !c || !t) break;
        if (!g.isAir && !g.isLiquid && !/fire|magma/.test(g.typeId) && b.isAir && c.isAir && t.isAir) { p.dimension.spawnEntity(MARROW, { x: x + 0.5, y, z: z + 0.5 }); break; }
      }
    } catch (e) { warnOnce("marrow-hell", e); }
  }
}
export function initMarrow() {
  world.afterEvents.entitySpawn.subscribe((e) => { try { born(e); } catch (err) { warnOnce("marrow-spawn", err); } });
  system.runInterval(timed("marrow", () => { try { hellStep(); } catch (e) { warnOnce("marrow-step", e); } }), 100);
}
