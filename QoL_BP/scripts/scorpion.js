// Giant scorpion (2.28.0): what its pincers and tail do. A victim weaker than itself is GRABBED (held in front of it and squeezed); something bigger is
// only hurt. The sting is weaker than the pinch and poisons. Used by the wild one's own hits and by mounts.js while a player rides it.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const SCORPION = "qol:scorpion";
export const HOLD = 60, GRAB_CD = 100, STING_CD = 60, SQUEEZE = 2, CRUSH_BIG = 6, STING = 3, POISON = 120, STRONG = 40;
const BIG = new Set(["iron_golem", "ravager", "warden", "wither", "ender_dragon", "elder_guardian", "hoglin", "zoglin", "ghast", "camel", "sniffer"].map((n) => `minecraft:${n}`));

export const held = new Map();   // victim id -> { s, v, until, next }
const state = new Map();         // scorpion id -> { grab, sting, act }
const posing = new Map();        // scorpion id -> { e, strike, sting }: when to drop the animation flags

const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };
const set = (e, k, v) => { try { e.setProperty(k, v); } catch { /* */ } };
const st = (s) => { let x = state.get(s.id); if (!x) state.set(s.id, x = { grab: 0, sting: 0, act: -100 }); return x; };
function pose(s, what, ticks) {
  set(s, `qol:${what}`, true);
  const p = posing.get(s.id) ?? { e: s }; p[what] = system.currentTick + ticks; posing.set(s.id, p);
}
const maxHp = (v) => { try { return v.getComponent("minecraft:health")?.effectiveMax ?? 999; } catch { return 999; } };
export function grabbable(v) {
  if (!valid(v) || v.typeId === SCORPION || BIG.has(v.typeId) || maxHp(v) > STRONG) return false;
  if (v.typeId === "minecraft:player") { try { const m = String(v.getGameMode?.()).toLowerCase(); if (m === "creative" || m === "spectator") return false; } catch { /* */ } }
  try { if (v.getComponent("minecraft:is_tamed")) return false; } catch { /* */ }
  return true;
}
const hurt = (v, n, s) => { try { v.applyDamage(n, { cause: "entityAttack", damagingEntity: s }); } catch (e) { warnOnce("scorp-hurt", e); } };
export function sting(s, v) {
  const x = st(s);
  if (system.currentTick < x.sting || !valid(v)) return false;
  x.sting = system.currentTick + STING_CD; x.act = system.currentTick; pose(s, "sting", 28);
  hurt(v, STING, s);
  try { v.addEffect("poison", POISON, { amplifier: 0 }); } catch { /* the undead do not take poison */ }
  return true;
}
export function grab(s, v) {
  const x = st(s);
  if (system.currentTick < x.grab || held.has(v.id) || !grabbable(v)) return false;
  for (const h of held.values()) if (h.s.id === s.id) return false;       // one at a time
  const now = system.currentTick;
  x.grab = now + HOLD + GRAB_CD; x.act = now;
  held.set(v.id, { s, v, until: now + HOLD, next: now + 20 });
  pose(s, "strike", HOLD);
  return true;
}
/** one attack on v: grab it if it is small enough (then the tail follows), otherwise crush and sting */
export function attack(s, v, extra = false, venom = true) {
  const x = st(s);
  if (system.currentTick - x.act < 10 || held.has(v.id)) return;           // its own damage comes back as a hit: ignore it
  x.act = system.currentTick;
  if (grab(s, v)) return;
  pose(s, "strike", 20);
  if (extra) hurt(v, BIG.has(v.typeId) || maxHp(v) > STRONG ? CRUSH_BIG : SQUEEZE, s);
  if (venom) sting(s, v);
}
export function holdStep() {
  const now = system.currentTick;
  for (const [id, h] of held) {
    if (now >= h.until || !valid(h.s) || !valid(h.v)) { held.delete(id); continue; }
    try {
      const yaw = (h.s.getRotation().y * Math.PI) / 180, at = h.s.location;
      h.v.teleport({ x: at.x - Math.sin(yaw) * 2.6, y: at.y + 0.7, z: at.z + Math.cos(yaw) * 2.6 });
    } catch (e) { warnOnce("scorp-hold", e); held.delete(id); continue; }
    if (now >= h.next) { h.next = now + 20; hurt(h.v, SQUEEZE, h.s); sting(h.s, h.v); }
  }
  for (const [id, p] of posing) {
    if (!valid(p.e)) { posing.delete(id); continue; }
    for (const k of ["strike", "sting"]) if (p[k] !== undefined && now >= p[k]) { set(p.e, `qol:${k}`, false); delete p[k]; }
    if (p.strike === undefined && p.sting === undefined) posing.delete(id);
  }
}
export function initScorpion() {
  world.afterEvents.entityHurt.subscribe((e) => {
    try {
      const s = e.damageSource?.damagingEntity;
      if (s?.typeId === SCORPION && e.damageSource.cause === "entityAttack") attack(s, e.hurtEntity);
    } catch (err) { warnOnce("scorp-ev", err); }
  });
  system.runInterval(() => { try { holdStep(); } catch (e) { warnOnce("scorp-step", e); } }, 2);
}
