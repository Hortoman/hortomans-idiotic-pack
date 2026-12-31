// The grabbers (2.28.0 scorpion, 2.29.0 amblypygid and uropygid): a victim weaker than the animal is GRABBED (held in front of it and squeezed); something
// bigger is only hurt. The scorpion also STINGS: the tail takes a moment to come over, then it hits (sound + sparks) and poisons.
// Used by the wild ones' own hits and by mounts.js while a player rides one.
import { world, system } from "@minecraft/server";
import { gripped } from "./thirdview.js";
import { warnOnce, stageDamage } from "./util.js";
import { timed } from "./ruler.js";

export const SCORPION = "qol:scorpion";
export const HOLD = 60, GRAB_CD = 100, STING_CD = 60, SQUEEZE = 2, CRUSH_BIG = 6, STING = 3, POISON = 120, STRONG = 40;
export const AMBLY = "qol:amblypygid";
export const URO = "qol:uropygid";
export const STRIKE_AT = 9, STING_REACH = 7;          // ticks from the press to the stab; how far the victim may have got by then
// squeeze = per second while held, crush = a ridden grab attempt on something too big, fwd / up = where the victim hangs
export const GRAB = {
  [SCORPION]: { squeeze: SQUEEZE, crush: CRUSH_BIG, sting: true, fwd: 2.6, up: 0.7 },
  [AMBLY]: { squeeze: 1, crush: 4, sting: false, fwd: 1.8, up: 0.4 },
  [URO]: { squeeze: 3, crush: 9, sting: false, fwd: 2.3, up: 0.5 },
};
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
  if (!valid(v) || GRAB[v.typeId] || BIG.has(v.typeId) || maxHp(v) > STRONG) return false;
  if (v.typeId === "minecraft:player") { try { const m = String(v.getGameMode?.()).toLowerCase(); if (m === "creative" || m === "spectator") return false; } catch { /* */ } }
  try { if (v.getComponent("minecraft:is_tamed")) return false; } catch { /* */ }
  return true;
}
const hurt = (v, n, s) => { try { return v.applyDamage(n * stageDamage(s), { cause: "entityAttack", damagingEntity: s }) !== false; } catch (e) { warnOnce("scorp-hurt", e); return true; } };
const stings = [];   // { s, v, at, tries }: stabs on their way
const fx = (e, sound, particle) => {
  const at = e.location;
  try { e.dimension.playSound(sound, at); } catch { /* */ }
  if (particle) try { e.dimension.spawnParticle(particle, { x: at.x, y: at.y + 1, z: at.z }); } catch { /* */ }
};
/** the tail goes over now; the hit lands STRIKE_AT ticks later. v may be undefined (a stab at the air). False while recharging. */
export function sting(s, v) {
  const x = st(s);
  if (system.currentTick < x.sting) return false;
  x.sting = system.currentTick + STING_CD; x.act = system.currentTick; pose(s, "sting", 13);
  fx(s, "mob.spider.say");
  if (valid(v)) stings.push({ s, v, at: system.currentTick + STRIKE_AT, tries: 0 });
  return true;
}
export function stingStep() {
  const now = system.currentTick;
  for (let i = stings.length - 1; i >= 0; i--) {
    const q = stings[i];
    if (now < q.at) continue;
    stings.splice(i, 1);
    if (!valid(q.s) || !valid(q.v)) continue;
    const a = q.s.location, b = q.v.location;
    if (a && b && Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) > STING_REACH) continue;
    st(q.s).act = now;
    // a victim hit a moment ago shrugs off damage for half a second: try again instead of losing the sting
    if (!hurt(q.v, STING, q.s) && q.tries < 3) { stings.push({ ...q, at: now + 4, tries: q.tries + 1 }); continue; }
    try { q.v.addEffect("poison", POISON, { amplifier: 0 }); } catch { /* the undead do not take poison */ }
    fx(q.v, "random.bowhit", "minecraft:critical_hit_emitter");
  }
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
  const g = GRAB[s.typeId] ?? GRAB[SCORPION];
  if (extra) hurt(v, BIG.has(v.typeId) || maxHp(v) > STRONG ? g.crush : g.squeeze, s);
  if (venom && g.sting) sting(s, v);
}
export function holdStep() {
  const now = system.currentTick;
  stingStep();
  for (const [id, h] of held) {
    if (now >= h.until || !valid(h.s) || !valid(h.v)) { held.delete(id); continue; }
    try {
      const yaw = (h.s.getRotation().y * Math.PI) / 180, at = h.s.location;
      const g = GRAB[h.s.typeId] ?? GRAB[SCORPION];
      h.v.teleport({ x: at.x - Math.sin(yaw) * g.fwd, y: at.y + g.up, z: at.z + Math.cos(yaw) * g.fwd });
      gripped(h.v, now);
    } catch (e) { warnOnce("scorp-hold", e); held.delete(id); continue; }
    if (now >= h.next) { const g = GRAB[h.s.typeId] ?? GRAB[SCORPION]; h.next = now + 20; hurt(h.v, g.squeeze, h.s); if (g.sting) sting(h.s, h.v); }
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
      if (GRAB[s?.typeId] && e.damageSource.cause === "entityAttack") attack(s, e.hurtEntity);
    } catch (err) { warnOnce("scorp-ev", err); }
  });
  system.runInterval(timed("scorpion", () => { try { holdStep(); } catch (e) { warnOnce("scorp-step", e); } }), 2);
}
