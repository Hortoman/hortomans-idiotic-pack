// THE STINK (T56, his pick 2026-12-31): the pack's own effect of poop, in place of slowness and poison. The game lets no add-on make a real effect, so it is counted here. It works on everybody, the undead too (poison healed or passed them by).
// Up to five layers, seen on the body (coat.js). Each makes slower and hurts more; at the fifth it stops and throws up, and begins again. Water, rain and milk wash it off. Numbers: design/gun_specs.json, "muck". NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { SPECS } from "./gun_data.js";
import { wound, isDown } from "./gun_damage.js";
import { coat, wipe, isWet } from "./coat.js";
import { massive } from "./nailgun.js";
import { sound } from "./gun_feel.js";
export const M = SPECS.muck;
const stinks = new Map();       // body -> { e, n: layers, by, last: tick of the last hit, counted: of the last one that made a layer, bite, free: from when it may throw up again, seen: places on his screen }
const valid = (e) => { try { return !!e && e.isValid !== false; } catch { return false; } };
const man = (e) => e.typeId === "minecraft:player";
export const layers = (e) => stinks.get(e?.id)?.n ?? 0;
const fx = (e, name, ticks, amplifier) => { try { e.addEffect(name, ticks, { amplifier, showParticles: false }); } catch { /* it cannot be slowed */ } };
/** it hurts: a player through his armour, a mob in the way of the guns, so that it never spoils their count */
function hurt(s, n) { try { if (man(s.e)) s.e.applyDamage(n, { cause: "magic" }); else wound(s.e, n, valid(s.by) ? s.by : undefined); } catch (e) { warnOnce("stink-hurt", e); } }
/** One or more layers of it. From a hose at most one in half a second */
export function stink(e, more = 1, by) {
  if (!valid(e) || e.struck || isDown(e)) return 0; const now = system.currentTick; let s = stinks.get(e.id);
  if (s && now - s.last > M.hold + M.most * M.fade) s = undefined;              // long over, only not swept up yet
  if (!s) stinks.set(e.id, (s = { e, n: 0, last: -99, counted: -99, bite: now + M.every, free: 0, seen: [] })); if (now - s.counted < M.gap && more === 1) { s.last = now; return s.n; }
  s.by = by ?? s.by; s.last = s.counted = now; s.n += more; if (s.n >= M.most) { if (now >= s.free) { puke(s, now); return 0; } s.n = M.most - 1; }
  if (man(e)) while (s.seen.length < s.n * 2) { const i = Math.floor(Math.random() * SPLATS); if (!s.seen.includes(i)) s.seen.push(i); }
  coat(e, "poop", 60, s.n); return s.n;
}
function puke(s, now) {
  const e = s.e, dim = e.dimension; s.n = 0; s.seen = []; s.free = now + M.puke.stop + M.puke.rest; wipe(e, "poop"); s.last = now; if (!massive(e) || man(e)) { fx(e, "slowness", M.puke.stop, 255); if (!man(e)) fx(e, "weakness", M.puke.stop, 255); }
  const spit = (i) => { if (!valid(e)) return; try { const h = e.getHeadLocation(), r = e.getRotation().y * Math.PI / 180, at = { x: h.x - Math.sin(r) * 0.5, y: h.y - 0.15, z: h.z + Math.cos(r) * 0.5 }; dim.spawnParticle("qol:puke", at); if (i % 2 === 0) sound(dim, "mob.slime.squish", at, 0.7, 1); } catch (err) { warnOnce("stink-puke", err); } if (i < 5) system.runTimeout(() => spit(i + 1), 6); };
  spit(0); hurt(s, M.puke.damage);
}
export function clean(e) { if (!stinks.delete(e.id)) return; wipe(e, "poop"); try { if ((e.getEffect("slowness")?.amplifier ?? 9) <= 2) e.removeEffect("slowness"); } catch { /* none */ } }
/** places of the splashes on a player's screen (hud.js); few, small, at the rim */
export const SPLATS = 10;
export const splats = (id) => stinks.get(id)?.seen ?? [];
export function stinkTick() {
  const now = system.currentTick; if (!stinks.size || now % 5) return;
  for (const [id, s] of stinks) {
    try {
      if (!valid(s.e) || isDown(s.e)) { stinks.delete(id); continue; }
      if (now % 10 === 0 && s.n && isWet(s.e.dimension, s.e)) { const l = s.e.location; sound(s.e.dimension, "random.splash", l, 1.4, 0.4); clean(s.e); continue; }
      if (s.n && now - s.last >= M.hold && now % M.fade === 0) { s.n--; s.seen.length = Math.min(s.seen.length, s.n * 2); }
      if (!s.n) { if (now >= s.free) stinks.delete(id); continue; }
      coat(s.e, "poop", 20, s.n); if (now % 20 === 0) fx(s.e, "slowness", 30, Math.min(2, s.n - 1));
      if (now >= s.bite) { s.bite = now + M.every; hurt(s, Math.ceil(s.n / 2)); }
    } catch (e) { warnOnce("stink", e); stinks.delete(id); }
  }
}
export function initStink() { world.afterEvents.itemCompleteUse.subscribe((e) => { try { if (e.itemStack?.typeId === "minecraft:milk_bucket") clean(e.source); } catch (err) { warnOnce("stink-milk", err); } }); }
export function stinkForget(id) { stinks.delete(id); }
