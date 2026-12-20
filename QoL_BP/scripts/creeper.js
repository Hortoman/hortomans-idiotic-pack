// FOR CLAUDE (any instance): read ../HANDOFF.md before changing anything here, run ../handoff_check.py, and update both before handing the files back.
// CREEPER LEAP (2.1.4, Beta, `cfg.creeperLeap`, default on; Beta > Creeper leap). A creeper looks for players in a CYLINDER over itself (radius R, no
// upper limit but what a rocket can climb in one fuse). It leaps only when ALL of these hold: the player is its current attack target (`Entity.target`),
// it can see the player (block ray), the player is at least MIN_RISE blocks ABOVE it, is inside the cylinder, is NOT inside its normal reach (3-D distance
// <= NEAR: the vanilla fuse handles that, so a creeper never flies away from a player next to it), the column above it is clear, and the climb fits in one
// fuse. Then:
//   1. the creeper starts to hiss: event `minecraft:start_exploding_forced` (the vanilla 1.5 s fuse, 30 ticks; forced = it cannot be cancelled, it is committed);
//   2. the LAUNCH is timed so that the climb ends exactly when the fuse ends: launchAt = fuseEnd - timeFor(height difference now); recomputed every tick
//      until the launch, so a player who moves up or down changes the moment;
//   3. the climb is rocket-like (starts at V0 b/t, speeds up by A b/t per tick to VMAX), never past the target's height (it hovers there), with a little
//      HOMING toward the player's x / z; velocity is set every tick (`clearVelocity` + `applyImpulse`);
//   4. the vanilla fuse finishes and the creeper blows up by itself: "naturally", at the player's height.
// Too high for one fuse (> MAX_RISE) = no leap at all. Everything the assistant chose (R, MIN_RISE, NEAR, speeds) is a constant here.
import { system } from "@minecraft/server";
import { getCfg } from "./config.js";
import { warnOnce } from "./util.js";

export const FUSE = 30;        // ticks, the vanilla creeper fuse (1.5 s)
export const R = 3;            // cylinder radius (blocks), the creeper's swell distance
export const MIN_RISE = 2;     // the player must be at least this far above the creeper
export const NEAR = 3.2;       // inside this 3-D distance the vanilla behaviour takes over
export const V0 = 0.25, A = 0.03, VMAX = 1.0;   // climb in blocks per tick: start, acceleration per tick, top speed
export const HOMING = 0.25;    // max horizontal speed toward the player while flying
const SCAN_EVERY = 5;          // ticks between looks for a new victim (per player)
const SEE_EVERY = 5;           // ticks between line-of-sight checks while arming
const SCAN_RADIUS = 28;

// blocks climbed T ticks after the launch
export const rise = (T) => {
  const Ta = (VMAX - V0) / A;
  return T <= Ta ? V0 * T + (A * T * T) / 2 : V0 * Ta + (A * Ta * Ta) / 2 + VMAX * (T - Ta);
};
export const MAX_RISE = rise(FUSE);
// the speed T ticks after the launch
export const speedAt = (T) => Math.min(VMAX, V0 + A * T);
// ticks needed to climb h blocks (Infinity if it cannot be done within one fuse)
export function timeFor(h) {
  if (h <= 0) return 0;
  for (let T = 1; T <= FUSE; T++) if (rise(T) >= h) return T;
  return Infinity;
}

const leaps = new Map();   // creeperId -> { pid, creeper, arm, fuseEnd, launched, tl, miss }

function clear(dim, a, b) {
  const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, d = Math.hypot(dx, dy, dz);
  if (d < 0.5) return true;
  try { return !dim.getBlockFromRay(a, { x: dx / d, y: dy / d, z: dz / d }, { maxDistance: d, includeLiquidBlocks: false, includePassableBlocks: false }); } catch { return true; }
}
// geometry + aggro only (cheap, every tick)
export function inCylinder(c, p) {
  const L = c.location, P = p.location, hd = Math.hypot(P.x - L.x, P.z - L.z), dy = P.y - L.y;
  return hd <= R && dy >= MIN_RISE && Math.hypot(hd, dy) > NEAR && timeFor(dy) !== Infinity;
}
const aggro = (c, p) => !("target" in c) || c.target?.id === p.id;   // if the game does not expose the target, every creeper counts as aggroed
// line of sight to the player and a clear column above the creeper (block rays, a bit dearer)
function sees(c, p) {
  const dim = c.dimension, L = c.location, P = p.location;
  const eye = { x: L.x, y: L.y + 1.5, z: L.z }, body = { x: P.x, y: P.y + 0.9, z: P.z };
  return clear(dim, eye, body) && clear(dim, { x: L.x, y: L.y + 1.8, z: L.z }, { x: L.x, y: P.y + 1.0, z: L.z });
}

function arm(c, p, now) {
  try { c.triggerEvent("minecraft:start_exploding_forced"); } catch (e) { warnOnce("creeper-hiss", e); return; }
  leaps.set(c.id, { pid: p.id, creeper: c, fuseEnd: now + FUSE, launched: false, tl: 0, miss: 0 });
}

function fly(st, p, now) {
  const c = st.creeper, L = c.location, P = p.location;
  const t = now - st.tl, dy = P.y - L.y;
  let vy = Math.min(speedAt(t), Math.max(0, dy));                 // rocket-like, never past the target's height
  const hx = P.x - L.x, hz = P.z - L.z, hd = Math.hypot(hx, hz), left = Math.max(1, st.fuseEnd - now);
  const vh = hd > 0.3 ? Math.min(HOMING, hd / left) : 0;
  try { c.clearVelocity(); c.applyImpulse({ x: hd > 0 ? (hx / hd) * vh : 0, y: vy + 0.08, z: hd > 0 ? (hz / hd) * vh : 0 }); } catch (e) { warnOnce("creeper-vel", e); }   // +0.08 = this tick's gravity
}

export function creeperTick(player, tick) {
  let cfg; try { cfg = getCfg(player); } catch { return; }
  if (cfg.creeperLeap === false) return;
  const dim = player.dimension;
  // 1. new victims
  if (tick % SCAN_EVERY === 0) {
    let found = []; try { found = dim.getEntities({ type: "minecraft:creeper", location: player.location, maxDistance: SCAN_RADIUS }); } catch { found = []; }
    for (const c of found) {
      if (leaps.has(c.id) || !aggro(c, player) || !inCylinder(c, player)) continue;
      if (!sees(c, player)) continue;
      arm(c, player, tick);
    }
  }
  // 2. the leaps this player owns
  for (const [id, st] of leaps) {
    if (st.pid !== player.id) continue;
    const c = st.creeper; let alive = false; try { alive = !!c && c.isValid; } catch {}
    if (!alive || tick > st.fuseEnd + 20) { leaps.delete(id); continue; }
    const dy = player.location.y - c.location.y;
    if (!st.launched) {
      const T = timeFor(dy);
      if (T === Infinity) { if (++st.miss > 15) leaps.delete(id); continue; }   // the player went too high: this hiss will just be a creeper blowing up
      if (tick >= st.fuseEnd - T) { st.launched = true; st.tl = tick; }
      else continue;
    }
    fly(st, player, tick);
  }
}
export function creeperForget(pid) { for (const [id, st] of leaps) if (st.pid === pid) leaps.delete(id); }
