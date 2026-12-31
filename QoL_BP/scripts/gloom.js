// THE GLOOM (T59, his order 2026-12-31): the dark that Humbaba is held together with, on somebody else. Built like the stink (stink.js), but it withers: slow, health goes, and the sight closes in from the edge, one layer after the other.
// His answers: it can kill, and only milk takes it off. Mine: it wears off by itself after a while, up to four layers, the numbers. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { wound, isDown } from "./gun_damage.js";
import { coat, wipe } from "./coat.js";
import { sound } from "./gun_feel.js";
export const G = { most: 4, hold: 120, fade: 30, every: 40, bite: [0, 1, 1, 2, 3], slow: [0, 0, 1, 1, 2] };          // ticks; bite: health taken, by layers; slow: how strong
const on = new Map();           // body -> { e, n, by, last, bite }
const valid = (e) => { try { return !!e && e.isValid !== false; } catch { return false; } }, man = (e) => e.typeId === "minecraft:player";
export const gloomOf = (id) => on.get(id)?.n ?? 0;
/** for the screen (hud.js): one sign for each layer, only the deepest is drawn */
export const gloomSign = (id) => ["", "f", "g", "h", "i"][gloomOf(id)] ?? "";
const drag = (e, n, ticks = 50) => { try { e.addEffect("slowness", ticks, { amplifier: G.slow[n], showParticles: false }); } catch { /* it cannot be slowed */ } };
export function gloom(e, more = 1, by) {
  if (!valid(e) || isDown(e)) return 0; const now = system.currentTick; let s = on.get(e.id); if (!s) on.set(e.id, (s = { e, n: 0, bite: now + G.every })); s.n = Math.min(G.most, s.n + more); s.by = by ?? s.by; s.last = now;
  coat(e, "dark", 60, s.n + 1); drag(e, s.n); if (man(e)) sound(e.dimension, "mob.warden.heartbeat", e.location, 0.7 + 0.1 * s.n, 1); return s.n;
}
export function lift(e) { if (!on.delete(e.id)) return; wipe(e, "dark"); try { if ((e.getEffect("slowness")?.amplifier ?? 9) <= 2) e.removeEffect("slowness"); } catch { /* none */ } }
export function gloomTick() {
  const now = system.currentTick; if (!on.size || now % 5) return;
  for (const [id, s] of on) {
    try {
      if (!valid(s.e) || isDown(s.e)) { on.delete(id); continue; } if (now - s.last >= G.hold && now % G.fade === 0) s.n--; if (s.n <= 0) { lift(s.e); continue; }
      coat(s.e, "dark", 20, s.n + 1); if (now % 20 === 0) drag(s.e, s.n, 30);
      if (now >= s.bite) { s.bite = now + G.every; const n = G.bite[s.n]; if (man(s.e)) { s.e.applyDamage(n, { cause: "wither" }); sound(s.e.dimension, "mob.warden.heartbeat", s.e.location, 0.8 + 0.1 * s.n, 0.8); } else wound(s.e, n, valid(s.by) ? s.by : undefined); }
    } catch (e) { warnOnce("gloom", e); on.delete(id); }
  }
}
export function initGloom() { world.afterEvents.itemCompleteUse.subscribe((e) => { try { if (e.itemStack?.typeId === "minecraft:milk_bucket") lift(e.source); } catch (x) { warnOnce("gloom-milk", x); } }); }
export function gloomForget(id) { on.delete(id); }
