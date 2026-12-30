// 2.31.0 THE CLAWED MOBS (T18 to T20). Giants: rear up as a warning, then attack whoever stays. Hunters: stalk slowly, then leap and slash.
// Chupacabra: goes for farm animals and players, leaps with open wings and heals from what it bites.
import { world, system } from "@minecraft/server";
import { warnOnce, stageOf } from "./util.js";
import { timed } from "./ruler.js";

export const GIANTS = ["qol:gigantoraptor", "qol:therizinosaurus", "qol:deinocheirus"];
export const HUNTERS = ["qol:maip", "qol:baryonyx", "qol:saurophaganax"];
export const CHUPA = "qol:chupacabra";
export const WARN_AT = 14, WARNING = 60, STALK = 24, LEAP_AT = 9, AGAIN = 80, DRAIN = 4;
const state = new Map();     // id -> { s, at }
const leapt = new Map();     // id -> tick
const posing = new Map();    // id -> { m, until }

const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };
const prey = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g !== "creative" && g !== "spectator"; } catch { return true; } };
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
function become(m, s) {
  if (state.get(m.id)?.s === s) return;
  state.set(m.id, { s, at: system.currentTick });
  try { m.triggerEvent(`qol:${s}`); } catch (e) { warnOnce("claw-state", e); }
}
function pose(m, ticks) {
  try { m.setProperty("qol:strike", true); } catch { /* */ }
  posing.set(m.id, { m, until: system.currentTick + ticks });
}
export function leapAt(m, t) {
  if (system.currentTick - (leapt.get(m.id) ?? -AGAIN) < AGAIN) return false;
  leapt.set(m.id, system.currentTick);
  const x = t.location.x - m.location.x, z = t.location.z - m.location.z, n = Math.hypot(x, z) || 1;
  const wings = m.typeId === CHUPA;
  try { m.applyImpulse({ x: (x / n) * (wings ? 0.9 : 1.4), y: wings ? 0.7 : 0.35, z: (z / n) * (wings ? 0.9 : 1.4) }); } catch (e) { warnOnce("claw-leap", e); }
  pose(m, 30);
  return true;
}
const face = (m, t) => { try { m.setRotation({ x: 0, y: Math.atan2(-(t.location.x - m.location.x), t.location.z - m.location.z) * 180 / Math.PI }); } catch { /* */ } };
export function clawStep() {
  const now = system.currentTick;
  for (const [id, a] of posing) if (now >= a.until || !valid(a.m)) { if (valid(a.m)) try { a.m.setProperty("qol:strike", false); } catch { /* */ } posing.delete(id); }
  const players = world.getAllPlayers().filter(prey), seen = new Map();
  for (const p of world.getAllPlayers()) {
    try { for (const m of p.dimension.getEntities({ families: ["qol_claw"], location: p.location, maxDistance: STALK + 8 })) seen.set(m.id, m); } catch { /* */ }
  }
  for (const m of seen.values()) {
    if (stageOf(m) === 0) continue;   // the young only wander
    if (!valid(m) || m.hasTag?.("qolzoo_fight") || m.hasTag?.("qolzoo_calm")) continue;
    let t, d = Infinity;
    for (const p of players) { if (p.dimension.id !== m.dimension.id) continue; const n = dist(p.location, m.location); if (n < d) { d = n; t = p; } }
    const was = state.get(m.id), s = was?.s, near = !!t && Math.abs(t.location.y - m.location.y) <= 5;
    if (!t || d > STALK + 4) { become(m, "roam"); continue; }
    if (GIANTS.includes(m.typeId)) {
      if (s === "pounce") continue;                                  // once angry it stays angry until you are gone
      if (d > WARN_AT) { become(m, "roam"); continue; }
      face(m, t);
      if (s !== "watch") { become(m, "watch"); pose(m, WARNING - 10); }
      else if (now - was.at >= WARNING) become(m, "pounce");
    } else if (HUNTERS.includes(m.typeId)) {
      if (d <= LEAP_AT && near) { become(m, "pounce"); if (d > 3) leapAt(m, t); }
      else if (s !== "pounce") become(m, d <= STALK ? "stalk" : "roam");
    } else {
      become(m, d <= 16 ? "pounce" : "roam");
      if (d <= LEAP_AT && d > 3 && near) leapAt(m, t);
    }
  }
}
export function onHurt(e) {
  const m = e.hurtEntity, by = e.damageSource?.damagingEntity;
  if ((GIANTS.includes(m?.typeId) || HUNTERS.includes(m?.typeId) || m?.typeId === CHUPA) && by?.typeId === "minecraft:player") become(m, "pounce");
  if (by?.typeId === CHUPA && e.damageSource.cause === "entityAttack" && valid(by)) {      // it drinks
    try { const h = by.getComponent("minecraft:health"); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + DRAIN)); } catch (err) { warnOnce("claw-drain", err); }
  }
}
export function initClaws() {
  world.afterEvents.entityHurt.subscribe((e) => { try { onHurt(e); } catch (err) { warnOnce("claw-hurt", err); } });
  system.runInterval(timed("claws", () => { try { clawStep(); } catch (e) { warnOnce("claw-step", e); } }), 5);
}
