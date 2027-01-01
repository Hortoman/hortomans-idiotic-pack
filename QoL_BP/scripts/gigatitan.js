// THE GIGATITAN, the mantis that glides: a second jump opens the wings, and from then on it only ever loses height. Look to steer; looking down is faster.
// With the wings open the game's own riding controls are off (event qol:open) and the server gives it its speed every tick, so its path never depends on the rider's client.
// Reins: it scrapes its wings together, and spiders and small life near it keep still for some seconds. Taming, attack and the wild: mounts.js, mantis.js.
import { system } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const GIGA = "qol:gigatitan";
export const SINK = 0.05;                                            // the least it loses each tick, whatever the rider does
export const CALL_CD = 240, CALL_TICKS = 48, HUSH = 100, HUSH_R = 16, HUSH_MOST = 24;
// spiders, and those a hand can hold
export const HUSHED = new Set(["spider", "cave_spider", "silverfish", "endermite", "chicken", "rabbit", "bat", "parrot", "bee", "frog"].map((n) => `minecraft:${n}`).concat(["qol:shrew", "qol:sharovipteryx", "qol:microraptor", "qol:worker_ant"]));
const flying = new Map();     // mount id -> { m, p, v }
const called = new Map();     // mount id -> { m, at }
const drifting = new Map();   // player id -> player: got off in the air, let down softly until something carries them

const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };
const riderOf = (p) => { try { return p.getComponent("minecraft:riding")?.entityRidingOn?.id; } catch { return undefined; } };
/** The whole rule of the glide, and pure: speed a tick from the speed before and where the rider looks. It turns and speeds up slowly, and y is never above -SINK. */
export function glideSpeed(was, look) {
  const flat = Math.hypot(look.x, look.z), dir = flat > 0.05 ? { x: look.x / flat, z: look.z / flat } : { x: 0, z: 0 }, down = Math.max(0, -look.y), up = Math.max(0, look.y);
  const h = flat > 0.05 ? 0.5 + 0.45 * Math.min(1, down * 1.6) - 0.22 * up : 0.3, sink = 0.075 + 0.5 * down * down + 0.05 * up, ease = 0.12;
  const v = { x: was.x + (dir.x * h - was.x) * ease, y: was.y + (-sink - was.y) * 0.2, z: was.z + (dir.z * h - was.z) * ease };
  return { x: v.x, y: Math.min(-SINK, v.y), z: v.z };
}
export const gliding = (m) => flying.has(m?.id);
export function openWings(m, p) {
  if (flying.has(m.id)) return false;
  let v = { x: 0, y: 0, z: 0 }, d = { x: 0, y: 0, z: 1 };
  try { v = m.getVelocity(); } catch { /* */ }
  try { d = p.getViewDirection(); } catch { /* */ }
  // a ridden mount hardly reports the speed its rider gives it, so it starts with a push the way you look
  const f = Math.hypot(d.x, d.z) || 1, n = Math.max(0.35, Math.min(0.6, Math.hypot(v.x, v.z)));
  try { m.triggerEvent("qol:open"); } catch (e) { warnOnce("giga-open", e); return false; }
  flying.set(m.id, { m, p, v: { x: d.x / f * n, y: Math.max(-0.6, Math.min(-SINK, v.y)), z: d.z / f * n } });
  return true;
}
export function shutWings(m) {
  flying.delete(m.id);
  try { m.triggerEvent("qol:shut"); } catch (e) { warnOnce("giga-shut", e); }
}
/** why the glide ends here, or undefined */
export function landed(m, p) {
  if (!valid(p) || riderOf(p) !== m.id) return "rider";
  if (m.isOnGround === true) return "ground";
  if (m.isInWater === true) return "water";
  let feet; try { feet = m.dimension.getBlock(m.location); } catch { /* */ }
  return feet ? undefined : "unloaded";
}
function driftStep() {
  for (const [id, p] of drifting) {
    try {
      if (!valid(p) || p.isOnGround || p.isInWater || p.isFlying || riderOf(p)) { drifting.delete(id); continue; }
      if (system.currentTick % 20 === 0) p.addEffect("slow_falling", 60, { showParticles: false });
    } catch { drifting.delete(id); }
  }
}
export function drift(p) {
  if (!valid(p)) return;
  drifting.set(p.id, p); try { p.addEffect("slow_falling", 60, { showParticles: false }); } catch { /* */ }
}
export function glideStep() {
  driftStep();
  for (const [id, f] of flying) {
    if (!valid(f.m)) { flying.delete(id); drift(f.p); continue; }
    try {
      const why = landed(f.m, f.p);
      if (why) { shutWings(f.m); if (why === "rider") drift(f.p); continue; }
      f.v = glideSpeed(f.v, f.p.getViewDirection());
      f.m.clearVelocity(); f.m.applyImpulse(f.v);
      const want = f.p.getRotation().y, have = f.m.getRotation().y, d = ((want - have + 540) % 360) - 180;
      if (Math.abs(d) > 1) f.m.setRotation({ x: 0, y: have + Math.max(-9, Math.min(9, d)) });
    } catch (e) { warnOnce("giga-glide", e); shutWings(f.m); }
  }
  for (const [id, c] of called) if (system.currentTick >= c.at + CALL_TICKS && !c.done) { c.done = true; if (valid(c.m)) try { c.m.setProperty("qol:call", false); } catch { /* */ } } else if (system.currentTick >= c.at + CALL_CD) called.delete(id);
}
/** a server that stopped in mid air left it with open wings and nobody to move it */
export function mend(m) {
  try { if (m.getProperty("qol:wings") === true && !flying.has(m.id)) m.triggerEvent("qol:shut"); } catch { /* */ }
}
const scrape = (m) => { try { if (valid(m)) m.dimension.playSound("hit.wood", m.location, { pitch: 0.55, volume: 1.6 }); } catch { /* */ } };
export function callOut(m, tell) {
  if (flying.has(m.id)) { tell?.("§8It needs its wings to glide."); return false; }
  const c = called.get(m.id);
  if (c && system.currentTick - c.at < CALL_CD) { tell?.("§8Its wings are resting."); return false; }
  called.set(m.id, { m, at: system.currentTick });
  try { m.setProperty("qol:call", true); } catch { /* */ }
  for (const t of [9, 13, 20, 24, 30, 34]) system.runTimeout(() => scrape(m), t);      // three strokes, there and back
  let near = []; try { near = m.dimension.getEntities({ location: m.location, maxDistance: HUSH_R }); } catch { /* */ }
  let n = 0;
  for (const e of near) {
    if (n >= HUSH_MOST) break;
    if (!HUSHED.has(e.typeId)) continue;
    try { e.addEffect("slowness", HUSH, { amplifier: 9, showParticles: false }); n += 1; } catch { /* */ }
  }
  return true;
}
