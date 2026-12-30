// 2.28.0: the spitter spits from script, so the spit is SEEN (a particle stream), poisons AND blinds, and the frill only opens while it spits.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";

export const SPITTER = "qol:spitter", RANGE = 12, WINDUP = 14, CD = 60, SPEED = 1.1, FLIGHT = 16, DAMAGE = 2, POISON = 120, BLIND = 80;
const busy = new Map();    // spitter id -> tick it may spit again
const casts = new Map();   // spitter id -> { m, target, launch, close }
export const globs = [];   // { m, at, v, until }

const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const prey = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g === "survival" || g === "adventure"; } catch { return true; } };
const mouth = (m) => ({ x: m.location.x, y: m.location.y + 1.0, z: m.location.z });
function clear(dim, a, b) {
  const d = { x: b.x - a.x, y: b.y - a.y, z: b.z - a.z }, n = Math.hypot(d.x, d.y, d.z);
  try { return !dim.getBlockFromRay(a, { x: d.x / n, y: d.y / n, z: d.z / n }, { maxDistance: n, includeLiquidBlocks: false, includePassableBlocks: false }); } catch { return true; }
}
export function lookStep() {
  const now = system.currentTick;
  for (const p of world.getAllPlayers()) {
    if (!prey(p)) continue;
    let near = []; try { near = p.dimension.getEntities({ type: SPITTER, location: p.location, maxDistance: RANGE }); } catch { continue; }
    for (const m of near) {
      if (!valid(m) || m.hasTag?.("qolzoo_fight") || m.hasTag?.("qolzoo_calm") || casts.has(m.id) || now < (busy.get(m.id) ?? 0)) continue;
      if (!clear(m.dimension, mouth(m), { x: p.location.x, y: p.location.y + 1.4, z: p.location.z })) continue;
      busy.set(m.id, now + CD);
      casts.set(m.id, { m, target: p, launch: now + WINDUP, close: now + WINDUP + 10 });
      try { m.setProperty("qol:spitting", true); } catch { /* */ }
    }
  }
}
export function spitStep() {
  const now = system.currentTick;
  for (const [id, c] of casts) {
    if (!valid(c.m)) { casts.delete(id); continue; }
    if (c.launch && now >= c.launch && valid(c.target)) {
      c.launch = 0;
      const a = mouth(c.m), t = c.target.location, d = { x: t.x - a.x, y: t.y + 1.2 - a.y, z: t.z - a.z }, n = Math.hypot(d.x, d.y, d.z) || 1;
      globs.push({ m: c.m, at: a, v: { x: (d.x / n) * SPEED, y: (d.y / n) * SPEED, z: (d.z / n) * SPEED }, until: now + FLIGHT });
      try { c.m.dimension.playSound("mob.llama.spit", a); } catch { /* */ }
    }
    if (now >= c.close) { casts.delete(id); try { c.m.setProperty("qol:spitting", false); } catch { /* */ } }
  }
  for (let i = globs.length - 1; i >= 0; i--) {
    const g = globs[i];
    if (now >= g.until || !valid(g.m)) { globs.splice(i, 1); continue; }
    const dim = g.m.dimension, next = { x: g.at.x + g.v.x, y: g.at.y + g.v.y, z: g.at.z + g.v.z };
    if (!clear(dim, g.at, next)) { globs.splice(i, 1); continue; }
    for (const f of [0.5, 1]) try { dim.spawnParticle("qol:spit", { x: g.at.x + g.v.x * f, y: g.at.y + g.v.y * f, z: g.at.z + g.v.z * f }); } catch (e) { warnOnce("spit-particle", e); }
    g.at = next;
    const hit = world.getAllPlayers().find((p) => prey(p) && p.dimension.id === dim.id && Math.hypot(p.location.x - next.x, p.location.z - next.z) < 0.9 && next.y > p.location.y - 0.3 && next.y < p.location.y + 2.1);
    if (!hit) continue;
    globs.splice(i, 1);
    try { hit.applyDamage(DAMAGE, { cause: "entityAttack", damagingEntity: g.m }); } catch (e) { warnOnce("spit-hurt", e); }
    try { hit.addEffect("poison", POISON); hit.addEffect("blindness", BLIND); } catch (e) { warnOnce("spit-fx", e); }
  }
}
export function initSpitter() {
  system.runInterval(timed("spitter", () => { try { lookStep(); } catch (e) { warnOnce("spit-look", e); } }), 5);
  system.runInterval(timed("spitter", () => { try { spitStep(); } catch (e) { warnOnce("spit-step", e); } }), 1);
}
