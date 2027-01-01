// THE POOP WORM (T57, his order 2026-12-31): seldom, a medium turd turns at once into a worm of Nyarlathotep, the species he calls "the turd" (corn for teeth), a giant one into two. It hunts what is near, draws back, trembles (the warning) and springs; who is bitten carries it for four gulps, stinks, and a player sees nothing for a moment.
// Then it is fat, crawls a little and goes into the ground. If it finds nobody, or misses three times, it goes hungry. Body and moves: make_worm.py. Everything it does is led from here. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { sound } from "./gun_feel.js";
import { massive, size } from "./nailgun.js";
import { stink } from "./stink.js";
import { isDown } from "./gun_damage.js";
export const WORM = "qol:poop_worm", CHANCE = 0.02, MOST = 6;      // of every medium or giant turd one in fifty; so many worms at a time
export const ACT = { crawl: 0, burst: 1, spring: 2, feast: 3, home: 4, sink: 5 };
const LAST = { burst: 43, spring: 58, feast: 64, home: 32, sink: 43 };                                  // ticks
const SEE = 14, REACH = 3.9, SPEED = 0.08, LEAP = [26, 34, 3.3], GULP = 16, BITE = 2, BLIND = 30, PATIENCE = 900;   // LEAP: from tick, to tick, blocks
const worms = new Map();        // id -> { e, act, t0, born, missed, prey, dir, y }
const valid = (e) => { try { return !!e && e.isValid !== false; } catch { return false; } };
const family = (e, ...f) => { try { const t = e.getComponent("minecraft:type_family"); return f.some((x) => t?.hasTypeFamily(x)); } catch { return false; } };
const tame = (e) => { try { return !!e.getComponent("minecraft:is_tamed") || family(e, "qol_tamed"); } catch { return false; } };
const spared = (p) => { try { return /creative|spectator/i.test(String(p.getGameMode())); } catch { return false; } };
const dust = (dim, id, at) => { try { dim.spawnParticle(id, at); } catch { /* out of the loaded land */ } };
const yawTo = (a, b) => (Math.atan2(a.x - b.x, b.z - a.z) * 180) / Math.PI;
function act(w, name) { w.act = name; w.t0 = system.currentTick; try { w.e.setProperty("qol:act", ACT[name]); } catch (e) { warnOnce("worm-act", e); } }
/** One worm out of the ground at this place */
export function hatch(dim, at, yaw = Math.random() * 360) {
  let near = 0; for (const w of worms.values()) if (valid(w.e)) near++; if (near >= MOST) return undefined;
  let e; try { e = dim.spawnEntity(WORM, at); e.setRotation({ x: 0, y: yaw }); } catch (err) { warnOnce("worm-spawn", err); return undefined; }
  const w = { e, born: system.currentTick, missed: 0, dir: yaw }; worms.set(e.id, w); act(w, "burst"); dust(dim, "qol:muck_splat", at); sound(dim, "mob.slime.squish", at, 0.5, 1.5); sound(dim, "mob.silverfish.say", at, 0.5, 1); return e;
}
/** A turd was just left (bowels.js). By a small chance it lives: the block goes, and one or two worms come out of its place. Returns how many */
export function turdLives(dim, block, kind, rnd = Math.random) {
  const n = kind === "medium" ? 1 : kind === "giant" ? 2 : 0; if (!n || !block || rnd() >= CHANCE) return 0;
  const { x, y, z } = block; system.runTimeout(() => { try { const b = dim.getBlock({ x, y, z }); if (!/^qol:poop_/.test(b?.typeId ?? "")) return; b.setType("minecraft:air"); for (let i = 0; i < n; i++) hatch(dim, { x: x + 0.5 + (n > 1 ? i * 0.8 - 0.4 : 0), y, z: z + 0.5 }); } catch (e) { warnOnce("worm-turd", e); } }, 12); return n;
}
/** who smells best: the nearest living thing that is not huge, tame or a worm */
function prey(w) {
  const e = w.e, l = e.location; let best, near = SEE;
  for (const q of e.dimension.getEntities({ location: l, maxDistance: SEE, excludeFamilies: ["qol_poop_worm", "inanimate", "qol_still", "qol_humbaba", "qol_hydra", "qol_nyarlathotep", "qol_ares", "qol_nyarlathotep_worm"], excludeTypes: ["minecraft:item", "minecraft:armor_stand"] })) { try { if (!q.getComponent("minecraft:health") || isDown(q)) continue; if (q.typeId === "minecraft:player" ? spared(q) : massive(q) || tame(q)) continue; const d = Math.hypot(q.location.x - l.x, (q.location.y - l.y) * 1.5, q.location.z - l.z); if (d < near) { near = d; best = q; } } catch { /* gone */ } }
  return best && { q: best, d: near };
}
const leave = (w) => { act(w, "sink"); sound(w.e.dimension, "mob.slime.small", w.e.location, 0.5, 1); };
/** the ground under it, a few blocks down: after a meal it may hang in the air */
function ground(dim, l) { for (let k = 0; k < 12; k++) { try { const b = dim.getBlock({ x: Math.floor(l.x), y: Math.floor(l.y) - k, z: Math.floor(l.z) }); if (b && !b.isAir && !b.isLiquid && b.isSolid !== false) return Math.floor(l.y) - k + 1; } catch { return l.y; } } return l.y; }
function let_go(w) { const l = w.e.location; try { w.e.teleport({ x: l.x, y: ground(w.e.dimension, l), z: l.z }, { rotation: { x: 0, y: w.dir } }); } catch { /* it falls */ } w.prey = undefined; }
const creep = (w, pace) => { const v = w.e.getVelocity(), a = w.dir * Math.PI / 180; w.e.applyImpulse({ x: -Math.sin(a) * pace - v.x, y: 0, z: Math.cos(a) * pace - v.z }); };
function step(w, now) {
  const e = w.e, dim = e.dimension, l = e.location, t = now - w.t0;
  if (w.act === "burst") { if (t < 10 && t % 3 === 0) dust(dim, "qol:muck_splat", { x: l.x, y: l.y + 0.2, z: l.z }); if (t >= LAST.burst) act(w, "crawl"); return true; }
  if (w.act === "crawl") {
    if (now - w.born > PATIENCE || w.missed >= 3) { leave(w); return true; }
    if (t % 10 === 0 || !w.near) w.near = prey(w); const p = w.near?.q; if (!p || !valid(p)) { w.near = undefined; return true; }
    const q = p.location, d = Math.hypot(q.x - l.x, q.z - l.z); w.dir = yawTo(l, q); e.setRotation({ x: 0, y: w.dir });
    if (d < REACH && Math.abs(q.y - l.y) < 2 && t > 12) { w.prey = p; act(w, "spring"); sound(dim, "mob.silverfish.say", l, 0.4, 1.3); return true; }
    creep(w, SPEED); return true;
  }
  if (w.act === "spring") {
    const [from, to, far] = LEAP, a = w.dir * Math.PI / 180, fx = -Math.sin(a), fz = Math.cos(a);
    if (t < from - 5 && valid(w.prey)) { w.dir = yawTo(l, w.prey.location); e.setRotation({ x: 0, y: w.dir }); }             // it stops aiming a quarter of a second before: that is the time to step aside
    if (t === from) sound(dim, "mob.phantom.swoop", l, 1.3, 1);
    if (t >= from && t < to) {
      const s = far / (to - from), next = { x: l.x + fx * s, y: l.y, z: l.z + fz * s }; try { e.tryTeleport ? e.tryTeleport(next, { checkForBlocks: true, rotation: { x: 0, y: w.dir } }) : e.teleport(next, { checkForBlocks: true, rotation: { x: 0, y: w.dir } }); } catch { /* a wall */ }
      const p = w.prey; if (valid(p) && !isDown(p)) { const q = p.location, r = size(p).half + 0.75, dx = q.x - (next.x + fx * 0.5), dz = q.z - (next.z + fz * 0.5); if (Math.hypot(dx, dz) < r && Math.abs(q.y - l.y) < 1.8) { act(w, "feast"); sound(dim, "mob.slime.attack", q, 0.5, 1.5); return true; } }
    }
    if (t >= LAST.spring) { w.missed++; w.prey = undefined; act(w, "crawl"); } return true;
  }
  if (w.act === "feast") {
    const p = w.prey; if (!valid(p) || isDown(p) || p.dimension.id !== dim.id) { let_go(w); if (t >= GULP) { full(w); } else act(w, "crawl"); return true; }
    const q = p.location, z = size(p), a = w.dir * Math.PI / 180, off = z.half + 0.5; try { e.teleport({ x: q.x + Math.sin(a) * off, y: q.y + Math.max(0, z.tall * 0.65 - 0.68), z: q.z - Math.cos(a) * off }, { rotation: { x: 0, y: w.dir }, keepVelocity: false }); } catch { /* it holds on */ }
    if (t && t % GULP === 0) { swell(w, Math.min(3, t / GULP)); if (t === GULP) { stink(p, 1, e); if (p.typeId === "minecraft:player") try { p.addEffect("blindness", BLIND, { showParticles: false }); } catch { /* it cannot be blinded */ } } try { p.applyDamage(BITE, { cause: "entityAttack", damagingEntity: e }); } catch (err) { warnOnce("worm-bite", err); } sound(dim, "random.drink", q, 0.5, 1); dust(dim, "qol:muck", { x: q.x, y: q.y + z.tall * 0.65, z: q.z }); }
    if (t >= LAST.feast) { let_go(w); full(w); } return true;
  }
  if (w.act === "home") { creep(w, 0.012); if (t >= LAST.home) leave(w); return true; }
  if (t % 4 === 0) dust(dim, "qol:muck_splat", { x: l.x, y: l.y + 0.15, z: l.z }); if (t < LAST.sink) return true; try { e.remove(); } catch { /* gone */ } return false;
}
const swell = (w, n) => { try { w.e.setProperty("qol:fat", n); } catch (e) { warnOnce("worm-fat", e); } };
function full(w) { swell(w, 3); act(w, "home"); sound(w.e.dimension, "random.burp", w.e.location, 0.6, 1); }
export const wormsNow = () => worms;
export function wormTick(tick) {
  if (tick % 100 === 0) for (const p of world.getAllPlayers()) { try { for (const e of p.dimension.getEntities({ type: WORM, location: p.location, maxDistance: 48 })) if (!worms.has(e.id)) { const w = { e, born: tick, missed: 0, dir: 0 }; worms.set(e.id, w); act(w, "crawl"); } } catch (e) { warnOnce("worm-find", e); } }          // after the world was closed
  for (const [id, w] of worms) { let on = false; try { on = valid(w.e) && !isDown(w.e) && step(w, tick); } catch (e) { warnOnce("worm-step", e); } if (!on) worms.delete(id); }
}
