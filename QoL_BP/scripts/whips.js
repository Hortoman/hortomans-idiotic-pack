// 2.29.0: the whip scorpion's second attack, a spray of poison droplets (scripted, so it is SEEN). Wild ones spray players a few blocks off,
// a ridden one sprays where you look (use button on the reins, scripts/mounts.js).
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { URO } from "./scorpion.js";

export const SPRAY_CD = 80, SPRAY_SPEED = 0.9, SPRAY_FLIGHT = 12, SPRAY_DAMAGE = 2, SPRAY_POISON = 160, SPREAD = 0.2;
export const sprays = [];          // { m, at, v, until, can, hit:Set }
const ready = new Map();    // uropygid id -> tick it may spray again
const posing = new Map();   // uropygid id -> { m, until }
const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };

/** three jets in a fan along dir; can(entity) says who they may hit. False while recharging. */
export function spray(m, dir, can) {
  const now = system.currentTick;
  if (now < (ready.get(m.id) ?? 0)) return false;
  ready.set(m.id, now + SPRAY_CD);
  const n = Math.hypot(dir.x, dir.y ?? 0, dir.z) || 1, d = { x: dir.x / n, y: (dir.y ?? 0) / n, z: dir.z / n };
  const at = { x: m.location.x + d.x * 1.4, y: m.location.y + 1.0, z: m.location.z + d.z * 1.4 }, hit = new Set();
  for (const a of [-SPREAD, 0, SPREAD]) {
    const c = Math.cos(a), s = Math.sin(a);
    sprays.push({ m, at: { ...at }, v: { x: (d.x * c - d.z * s) * SPRAY_SPEED, y: d.y * SPRAY_SPEED, z: (d.x * s + d.z * c) * SPRAY_SPEED }, until: now + SPRAY_FLIGHT, can, hit });
  }
  try { m.setProperty("qol:sting", true); } catch { /* */ }
  posing.set(m.id, { m, until: now + 16 });
  try { m.dimension.playSound("mob.llama.spit", at); } catch { /* */ }
  return true;
}
const open = (dim, a, b) => {
  const d = { x: b.x - a.x, y: b.y - a.y, z: b.z - a.z }, n = Math.hypot(d.x, d.y, d.z);
  try { return !dim.getBlockFromRay(a, { x: d.x / n, y: d.y / n, z: d.z / n }, { maxDistance: n, includeLiquidBlocks: false, includePassableBlocks: false }); } catch { return true; }
};
export function sprayStep() {
  const now = system.currentTick;
  for (const [id, p] of posing) if (now >= p.until || !valid(p.m)) { if (valid(p.m)) try { p.m.setProperty("qol:sting", false); } catch { /* */ } posing.delete(id); }
  for (let i = sprays.length - 1; i >= 0; i--) {
    const g = sprays[i];
    if (now >= g.until || !valid(g.m)) { sprays.splice(i, 1); continue; }
    const dim = g.m.dimension, next = { x: g.at.x + g.v.x, y: g.at.y + g.v.y, z: g.at.z + g.v.z };
    if (!open(dim, g.at, next)) { sprays.splice(i, 1); continue; }
    try { dim.spawnParticle("qol:venom", next); } catch (e) { warnOnce("uro-particle", e); }
    g.at = next;
    let near = []; try { near = dim.getEntities({ location: { x: next.x, y: next.y - 1, z: next.z }, maxDistance: 1.6 }); } catch { /* */ }
    for (const v of near) {
      if (v.id === g.m.id || g.hit.has(v.id) || !g.can(v)) continue;
      g.hit.add(v.id);
      try { v.applyDamage(SPRAY_DAMAGE, { cause: "entityAttack", damagingEntity: g.m }); } catch (e) { warnOnce("uro-hurt", e); }
      try { v.addEffect("poison", SPRAY_POISON); } catch { /* the undead do not take poison */ }
    }
  }
}
const prey = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g === "survival" || g === "adventure"; } catch { return true; } };
/** wild ones: spray a player 4 to 10 blocks away. calm(m) = being tamed, leaves you alone */
export function wildSprayStep(calm) {
  for (const p of world.getAllPlayers()) {
    if (!prey(p)) continue;
    let near = []; try { near = p.dimension.getEntities({ type: URO, location: p.location, maxDistance: 10 }); } catch { continue; }
    for (const m of near) {
      let tame = false; try { tame = !!m.getComponent("minecraft:is_tamed"); } catch { /* */ }
      if (!valid(m) || tame || calm(m) || m.hasTag?.("qolzoo_fight") || m.hasTag?.("qolzoo_calm")) continue;
      const d = { x: p.location.x - m.location.x, y: p.location.y - m.location.y, z: p.location.z - m.location.z };
      if (Math.hypot(d.x, d.z) < 4 || !open(p.dimension, { x: m.location.x, y: m.location.y + 1, z: m.location.z }, { x: p.location.x, y: p.location.y + 1.4, z: p.location.z })) continue;
      spray(m, d, (v) => v.typeId === "minecraft:player" && prey(v));
    }
  }
}
