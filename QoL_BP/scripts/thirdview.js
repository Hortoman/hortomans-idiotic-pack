// THE VIEW FROM BEHIND (T51, owner 2026-12-31): whoever climbs on a mount, or is grabbed by a boss or an enemy, sees himself from behind; the moment he walks again he has his own view back.
// The game's own camera does it (`setCamera("minecraft:third_person")`, `clear()`): crosshair, aiming and steering stay the game's. `clear` gives back what he chose in his own settings, which is first person unless he changed it.
// A mount is anything he rides, a boat and a horse too. A grab is told by whoever holds him: call `gripped(player)` in every tick (or every second one) of the hold. Nobody has to say that it is over: when the word
// stops coming, it is. So a boss that dies, leaves or breaks with somebody in its claws can never leave him stuck outside his own head. After a grab the view waits for his feet to touch the ground, LAND ticks at most.
// How far the camera stands on the big mounts: `third_person_camera_radius` at the seat, as on the happy ghast. NOT TESTED IN GAME.
import { system } from "@minecraft/server";
import { getCfg } from "./config.js";
import { warnOnce } from "./util.js";

export const GRACE = 3, LAND = 30, AGAIN = 20;   // ticks: silence that ends a grab; longest wait for the ground; when an order is given a second time
const grips = new Map();    // player id -> tick of the last word
const views = new Map();    // player id -> { on, dim, redo }

/** `e` is being held right now. Creatures that are no players are ignored, so a holder need not ask. */
export function gripped(e, tick = system.currentTick) { try { if (e?.typeId === "minecraft:player") grips.set(e.id, tick); } catch { /* gone */ } }
/** Does the pack show him from behind? Pictures painted over the first person view ask this. */
export const fromBehind = (id) => !!views.get(id)?.on;

const riding = (p) => { try { return !!p.getComponent("minecraft:riding"); } catch { return false; } };
const dead = (p) => { try { return (p.getComponent("minecraft:health")?.currentValue ?? 1) <= 0; } catch { return false; } };
const landed = (p) => { try { return p.isOnGround || p.isInWater || p.isFlying || p.isGliding; } catch { return true; } };
function wanted(p, on, tick) {
  if (getCfg(p).thirdView === false || dead(p)) { grips.delete(p.id); return false; }
  if (riding(p)) return true;
  const g = grips.get(p.id); if (g === undefined) return false;
  if (tick - g <= GRACE || (on && tick - g <= LAND && !landed(p))) return true;
  grips.delete(p.id); return false;
}
function order(p, on) {
  try { if (on) p.camera.setCamera("minecraft:third_person"); else p.camera.clear(); return true; } catch (e) { warnOnce(`third-view-${on ? "set" : "clear"}`, e); return false; }
}
export function thirdViewForget(id) { grips.delete(id); views.delete(id); }
/** Once a tick for each player. It speaks to the camera only when something changes. */
export function thirdViewTick(p, tick) {
  const s = views.get(p.id), on = wanted(p, !!s?.on, tick), dim = p.dimension.id;
  if (!s && !on) return;
  const moved = !!s && s.dim !== dim;                                  // while a world loads an order can be lost: once more when he is there
  if (!s || s.on !== on) { views.set(p.id, { on, dim, redo: order(p, on) && !moved && !s?.redo ? 0 : tick + AGAIN }); return; }
  if (moved) { s.dim = dim; s.redo = tick + AGAIN; }
  if (s.redo && tick >= s.redo) s.redo = order(p, on) ? 0 : tick + AGAIN;
  else if (!on && !s.redo) views.delete(p.id);
}
