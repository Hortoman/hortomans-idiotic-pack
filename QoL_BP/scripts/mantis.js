// 2.31.0 THE MANTIS in the wild (T2): it wanders until it sees prey far off, then stands frozen and stares; when you come into range it lunges and
// hunts. The female leaves you alone while you wear a mantis head. Riding, taming, scythes and the double jump: mounts.js.
import { world, system } from "@minecraft/server";
import { warnOnce, stageOf } from "./util.js";
import { lunge, wearsHead, MANTIS } from "./mounts.js";
import { timed } from "./ruler.js";
import { GIGA } from "./gigatitan.js";

export const MALE = "qol:mantis_male";
export const SEE = 32, POUNCE = 9, LOSE = 28, AGAIN = 100;
const KIN = [MANTIS, MALE, GIGA];      // the Gigatitan hunts in the same way
const state = new Map();     // mantis id -> "roam" | "watch" | "pounce"
const lunged = new Map();    // mantis id -> tick of its last lunge

const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };
const tamed = (e) => { try { return !!e.getComponent("minecraft:is_tamed"); } catch { return false; } };
const prey = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g !== "creative" && g !== "spectator"; } catch { return true; } };
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
function become(m, what) {
  if (state.get(m.id) === what) return;
  state.set(m.id, what);
  try { m.triggerEvent(`qol:${what}`); } catch (e) { warnOnce("mantis-state", e); }
}
export function mantisStep() {
  const players = world.getAllPlayers().filter(prey), seen = new Map();
  for (const p of world.getAllPlayers()) for (const type of KIN) {
    try { for (const m of p.dimension.getEntities({ type, location: p.location, maxDistance: SEE + 8 })) seen.set(m.id, m); } catch { /* */ }
  }
  for (const m of seen.values()) {
    if (!valid(m) || m.hasTag?.("qolzoo_fight") || m.hasTag?.("qolzoo_calm") || tamed(m) || stageOf(m) === 0) continue;   // the young only wander
    let target, best = Infinity;
    for (const p of players) {
      if (p.dimension.id !== m.dimension.id || (m.typeId !== MALE && wearsHead(p))) continue;
      const d = dist(p.location, m.location);
      if (d < best) { best = d; target = p; }
    }
    const was = state.get(m.id);
    if (!target || best > (was === "pounce" ? LOSE : SEE)) { become(m, "roam"); continue; }
    const x = target.location.x - m.location.x, z = target.location.z - m.location.z, n = Math.hypot(x, z) || 1;
    const close = best <= POUNCE && Math.abs(target.location.y - m.location.y) <= 4;
    if (close || was === "pounce") {
      become(m, "pounce");
      if (close && best > 3 && system.currentTick - (lunged.get(m.id) ?? -AGAIN) >= AGAIN) { lunged.set(m.id, system.currentTick); lunge(m, { x: x / n, z: z / n }); }
    } else {
      become(m, "watch");
      try { m.setRotation({ x: 0, y: Math.atan2(-x, z) * 180 / Math.PI }); } catch { /* */ }
    }
  }
}
// hit it while it stands still and it comes for you
export function onHurt(e) {
  const m = e.hurtEntity, by = e.damageSource?.damagingEntity;
  if (KIN.includes(m?.typeId) && by?.typeId === "minecraft:player" && !tamed(m)) become(m, "pounce");
}
export function initMantis() {
  world.afterEvents.entityHurt.subscribe((e) => { try { onHurt(e); } catch (err) { warnOnce("mantis-hurt", err); } });
  system.runInterval(timed("mantis", () => { try { mantisStep(); } catch (e) { warnOnce("mantis-step", e); } }), 5);
}
