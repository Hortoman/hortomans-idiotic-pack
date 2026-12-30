// 2.34.0 (T17) sharovipteryx and microraptor: no powered flight. They sit, then glide in a straight line down to a wall or the top of a raised block,
// cling there, and scramble back up walls when there is nothing lower to glide to. A player coming close startles them off.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";

export const GLIDERS = ["qol:sharovipteryx", "qol:microraptor"];
export const SPEED = 0.35, CLIMB = 0.15, MIN_GLIDE = 4, MAX_GLIDE = 14, SCARE = 5, TRIES = 12;
const PASS = /(short_grass|tall_grass|tallgrass|fern|flower|poppy|dandelion|sapling|snow_layer|vine|torch|mushroom|tulip|orchid|daisy|bluet|allium|petals|litter|bush)/;
const busy = new Map();   // id -> { m, mode: "glide" | "climb" | "cling", ... }
const next = new Map();   // id -> tick of its next move

const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };
export const solid = (dim, x, y, z) => {
  try { const b = dim.getBlock({ x: Math.floor(x), y: Math.floor(y), z: Math.floor(z) }); return !!b && !b.isAir && !b.isLiquid && !PASS.test(b.typeId ?? ""); } catch { return false; }
};
const set = (m, k, v) => { try { m.setProperty(k, v); } catch { /* */ } };
const move = (m, loc, yaw) => { try { m.teleport(loc, { rotation: { x: 0, y: yaw }, keepVelocity: false }); return true; } catch (e) { warnOnce("glide-move", e); return false; } };
const yawTo = (dx, dz) => Math.atan2(-dx, dz) * 180 / Math.PI;

/** march along a slightly falling line; the first solid block ends it: land on top of it, or cling to its side */
export function findGlide(dim, from, angle, dist) {
  const dx = Math.cos(angle), dz = Math.sin(angle), drop = (1 + dist * 0.25) / dist;
  let last = { x: from.x, y: from.y + 0.6, z: from.z };
  for (let s = 0.5; s <= MAX_GLIDE; s += 0.5) {
    const at = { x: from.x + dx * s, y: from.y + 0.6 - drop * s, z: from.z + dz * s };
    if (solid(dim, at.x, at.y, at.z)) {
      if (s < MIN_GLIDE) return undefined;
      const bx = Math.floor(at.x), by = Math.floor(at.y), bz = Math.floor(at.z);
      if (!solid(dim, bx, by + 1, bz)) return { to: { x: bx + 0.5, y: by + 1, z: bz + 0.5 }, cling: false, yaw: yawTo(dx, dz) };
      // the side it came through
      const fromX = Math.floor(last.x) !== bx;
      const to = fromX ? { x: dx > 0 ? bx - 0.3 : bx + 1.3, y: last.y, z: last.z } : { x: last.x, y: last.y, z: dz > 0 ? bz - 0.3 : bz + 1.3 };
      if (solid(dim, to.x, to.y, to.z)) return undefined;
      return { to, cling: true, wall: { x: bx, y: by, z: bz }, yaw: fromX ? yawTo(Math.sign(dx), 0) : yawTo(0, Math.sign(dz)) };
    }
    last = at;
  }
  return undefined;
}
/** a wall right beside it, at least two blocks tall: where it can scramble up */
export function findClimb(dim, at) {
  const fx = Math.floor(at.x), fy = Math.floor(at.y + 0.1), fz = Math.floor(at.z);
  for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    if (!solid(dim, fx + dx, fy, fz + dz) || !solid(dim, fx + dx, fy + 1, fz + dz)) continue;
    let h = 1;
    while (h < 6 && solid(dim, fx + dx, fy + h, fz + dz) && !solid(dim, fx, fy + h, fz)) h++;
    const x = dx ? fx + 0.5 + dx * 0.2 : at.x, z = dz ? fz + 0.5 + dz * 0.2 : at.z;
    const over = !solid(dim, fx + dx, fy + h, fz + dz);      // reached the top of the wall
    return { x, z, y0: at.y, y1: over ? fy + h : fy + h - 1, over: over ? { x: fx + dx + 0.5, y: fy + h, z: fz + dz + 0.5 } : undefined, wall: { x: fx + dx, y: fy, z: fz + dz }, yaw: yawTo(dx, dz) };
  }
  return undefined;
}
function release(id, s) {
  busy.delete(id);
  if (valid(s.m)) { set(s.m, "qol:glide", false); set(s.m, "qol:cling", false); }
}
const wait = (id, ticks) => next.set(id, system.currentTick + ticks);
export function decide(m, rand = Math.random) {
  const at = m.location, dim = m.dimension;
  for (let i = 0; i < TRIES; i++) {
    const g = findGlide(dim, at, rand() * Math.PI * 2, 4 + rand() * 10);
    if (!g) continue;
    const d = Math.hypot(g.to.x - at.x, g.to.y - at.y, g.to.z - at.z);
    busy.set(m.id, { m, mode: "glide", from: { ...at }, ...g, t: 0, ticks: Math.max(8, Math.round(d / SPEED)) });
    set(m, "qol:cling", false); set(m, "qol:glide", true);
    return "glide";
  }
  const c = findClimb(dim, at);
  if (c && c.y1 - at.y >= 1) {
    busy.set(m.id, { m, mode: "climb", ...c, y: at.y });
    set(m, "qol:glide", false); set(m, "qol:cling", true);
    return "climb";
  }
  return undefined;
}
export function moveStep() {
  const now = system.currentTick;
  for (const [id, s] of busy) {
    if (!valid(s.m)) { busy.delete(id); continue; }
    if (s.mode === "glide") {
      s.t++;
      const k = s.t / s.ticks, sag = Math.sin(Math.PI * k) * 0.4;
      move(s.m, { x: s.from.x + (s.to.x - s.from.x) * k, y: s.from.y + (s.to.y - s.from.y) * k - sag * (s.to.y < s.from.y ? 1 : 0), z: s.from.z + (s.to.z - s.from.z) * k }, s.yaw);
      if (s.t < s.ticks) continue;
      set(s.m, "qol:glide", false);
      if (s.cling) { set(s.m, "qol:cling", true); Object.assign(s, { mode: "cling", until: now + 80 + Math.floor(Math.random() * 120) }); }
      else { busy.delete(id); wait(id, 60 + Math.floor(Math.random() * 100)); }
    } else if (s.mode === "climb") {
      if (!solid(s.m.dimension, s.wall.x, s.wall.y, s.wall.z)) { release(id, s); continue; }
      s.y = Math.min(s.y1, s.y + CLIMB);
      move(s.m, { x: s.x, y: s.y, z: s.z }, s.yaw);
      if (s.y < s.y1) continue;
      if (s.over) { move(s.m, s.over, s.yaw); release(id, s); wait(id, 40); }
      else Object.assign(s, { mode: "cling", to: { x: s.x, y: s.y, z: s.z }, until: now + 80 });
    } else {
      if (now >= s.until || !solid(s.m.dimension, s.wall.x, s.wall.y, s.wall.z)) {
        const m = s.m; release(id, s);
        if (!decide(m)) wait(id, 60);
        continue;
      }
      move(s.m, s.to, s.yaw);
    }
  }
}
export function scanStep() {
  const now = system.currentTick, done = new Set();
  for (const p of world.getAllPlayers()) for (const type of GLIDERS) {
    let near = []; try { near = p.dimension.getEntities({ type, location: p.location, maxDistance: 40 }); } catch { continue; }
    for (const m of near) {
      if (done.has(m.id) || !valid(m)) continue;
      done.add(m.id);
      const scared = Math.hypot(m.location.x - p.location.x, m.location.y - p.location.y, m.location.z - p.location.z) < SCARE;
      const s = busy.get(m.id);
      if (s) { if (scared && s.mode === "cling") s.until = now; continue; }
      if (m.isOnGround === false || (!scared && now < (next.get(m.id) ?? 0))) continue;
      if (!decide(m)) wait(m.id, 100);
    }
  }
}
export function onHurt(e) { const s = busy.get(e.hurtEntity?.id); if (s) { release(e.hurtEntity.id, s); wait(e.hurtEntity.id, 40); } }
export function initGliders() {
  world.afterEvents.entityHurt.subscribe((e) => { try { onHurt(e); } catch (err) { warnOnce("glide-hurt", err); } });
  system.runInterval(timed("gliders", () => { try { moveStep(); } catch (e) { warnOnce("glide-step", e); } }), 1);
  system.runInterval(timed("gliders", () => { try { scanStep(); } catch (e) { warnOnce("glide-scan", e); } }), 20);
}
