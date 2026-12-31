// WHAT STICKS TO A BODY (T56, his order 2026-12-31): poop, water, lava on the mob itself, without touching its model. Each mob has five places on its skin (coat_data.js), worked out from its model by tools/coat/make_points.py.
// In the game that costs one turn for a point: place of the mob, its yaw, done. No bones are read here: legs swing, so no place is on a leg. A blob lives a fifth of a second, flies along with the mob's own speed, and the next one takes its place.
// A new kind of stuff is one line in KINDS and a coat(mob, "kind", ticks) from whoever makes it. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { SPOTS } from "./coat_data.js";
import { spark } from "./gun_feel.js";
import { size } from "./nailgun.js";
/** blob: the particle that sits there (or none), drip: what falls off, every: ticks between two drips, r g b: its colour, off: what water does to it */
export const KINDS = {
  poop: { blob: "qol:coat_blob", drip: "qol:coat_drip", every: 9, rgb: [0.36, 0.2, 0.09] },
  dark: { blob: "qol:coat_dark", drip: "qol:coat_drip", every: 10, rgb: [0.1, 0.04, 0.17] },
  wet: { drip: "qol:coat_drip", every: 5, rgb: [0.45, 0.68, 1] },
  lava: { blob: "qol:coat_glow", drip: "qol:coat_drip", every: 6, rgb: [1, 0.45, 0.08] },
};
const FRAME = 3, FAR = 24, NEAR = 12, MOST = 60;           // ticks between two drawings; nobody farther than FAR is drawn; whole five places up to NEAR, two beyond; so many particles a drawing, for everybody together
const coats = new Map();        // mob -> { e, kinds: Map(kind -> { until, n }), was }
const valid = (e) => { try { return e.isValid !== false; } catch { return false; } };
const baby = (e) => { try { return e.hasComponent("minecraft:is_baby"); } catch { return false; } };
/** the places of a mob in blocks from its feet, looking south */
export function spots(e) {
  const q = SPOTS[e.typeId]; if (q) { const k = baby(e) ? 0.005 : 0.01, out = []; for (let i = 0; i < q.length; i += 3) out.push([q[i] * k, q[i + 1] * k, q[i + 2] * k]); return out; }
  const { half, tall } = size(e), r = half * 0.95; return [[0, tall, 0], [r, tall * 0.65, 0], [-r, tall * 0.5, r * 0.3], [0, tall * 0.7, r], [0, tall * 0.55, -r]];        // a mob we do not know: round its box
}
export const turned = ([x, y, z], yaw) => { const a = yaw * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return { x: x * c - z * s, y, z: x * s + z * c }; };
/** `e` is covered for so many ticks; n: on how many places */
export function coat(e, kind, ticks, n = 5) { if (!KINDS[kind] || !valid(e)) return; let c = coats.get(e.id); if (!c) coats.set(e.id, (c = { e, kinds: new Map() })); c.kinds.set(kind, { until: system.currentTick + ticks, n }); }
export function wipe(e, kind) { const c = coats.get(e.id); if (c) { c.kinds.delete(kind); if (!c.kinds.size) coats.delete(e.id); } }
export const coated = (e, kind) => (coats.get(e.id)?.kinds.get(kind)?.until ?? -1) > system.currentTick;
/** in water, or under open sky while it rains */
export function isWet(dim, e) { try { if (e.isInWater) return true; } catch { /* unknown */ } try { return dim.id === "minecraft:overworld" && dim.getWeather() !== "Clear" && (dim.getTopmostBlock({ x: e.location.x, z: e.location.z })?.location.y ?? 999) < e.location.y + 0.5; } catch { return false; } }
function draw(c, now, near, left) {
  const e = c.e, l = { ...e.location }, dim = e.dimension, yaw = e.getRotation().y, was = c.was; c.was = { l, now };
  const dt = was ? (now - was.now) / 20 : 0, v = dt > 0 && dt < 0.5 && Math.hypot(l.x - was.l.x, l.y - was.l.y, l.z - was.l.z) < 4 ? { vx: (l.x - was.l.x) / dt, vy: (l.y - was.l.y) / dt, vz: (l.z - was.l.z) / dt } : { vx: 0, vy: 0, vz: 0 };
  c.places ??= spots(e); let used = 0;
  for (const [kind, k] of c.kinds) {
    if (now >= k.until) { c.kinds.delete(kind); continue; } const K = KINDS[kind], n = Math.min(c.places.length, near ? k.n : Math.min(2, k.n)), [r, g, b] = K.rgb, at = (i) => { const o = turned(c.places[i], yaw); return { x: l.x + o.x, y: l.y + o.y, z: l.z + o.z }; };
    if (K.blob) for (let i = 0; i < n && used < left; i++, used++) spark(dim, K.blob, at(i), { ...v, pick: (i * 3 + e.id.length) % 4, big: 0.11 + 0.04 * (i % 3) });
    if (now % K.every < FRAME && used < left) { spark(dim, K.drip, at(Math.floor(Math.random() * n)), { r, g, b, ...v }); used++; }
  }
  return used;
}
export function coatTick() {
  const now = system.currentTick;
  if (now % 20 === 0) for (const p of world.getAllPlayers()) { try { if (p.isInWater) coat(p, "wet", 80); let n = 0; for (const e of p.dimension.getEntities({ location: p.location, maxDistance: 16, excludeTypes: ["minecraft:item", "minecraft:player"], excludeFamilies: ["aquatic", "inanimate"] })) { if (e.isInWater) coat(e, "wet", 80); if (++n >= 24) break; } } catch (e) { warnOnce("coat-wet", e); } }
  if (now % FRAME || !coats.size) return;
  const eyes = world.getAllPlayers().map((p) => ({ d: p.dimension.id, l: p.location })); let left = MOST;
  for (const [id, c] of coats) {
    if (!valid(c.e)) { coats.delete(id); continue; }
    try {
      const l = c.e.location, d = c.e.dimension.id; let far = 1e9; for (const q of eyes) if (q.d === d) far = Math.min(far, Math.hypot(q.l.x - l.x, q.l.y - l.y, q.l.z - l.z));
      if (c.kinds.size === 1 && c.kinds.has("wet") && c.e.isInWater) { if (now >= c.kinds.get("wet").until) coats.delete(id); continue; }                // under water nothing drips
      if (far < FAR && left > 0) left -= draw(c, now, far < NEAR, left); else { for (const [k, v] of c.kinds) if (now >= v.until) c.kinds.delete(k); }
    } catch (e) { warnOnce("coat-draw", e); coats.delete(id); continue; }
    if (!c.kinds.size) coats.delete(id);
  }
}
export function initCoat() { world.afterEvents.entityHurt.subscribe((ev) => { try { if (ev.damageSource?.cause === "lava") { wipe(ev.hurtEntity, "poop"); coat(ev.hurtEntity, "lava", 100); } } catch { /* it burned up */ } }); }
