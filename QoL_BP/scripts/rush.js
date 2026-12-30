// STAND STILL AND THE LAND IS MADE FASTER (T43, his order 2026-12-30). Mars and the zoo are laid by script while you play, in small helpings so that the game stays smooth.
// Someone who stands completely still cannot see the game pause: then, if he has agreed, each tick may work for BUDGET milliseconds. The first step, turn, blow or hit ends it at the next tick.
// The game stops a script only after 3000 ms in ONE tick (and never for a slow average), so BUDGET keeps far away from that. Everyone in the world must stand still and have agreed: one tick is everybody's.
// Only LAND goes faster. Animals and dioramas still depend on distance alone (zoo.js, tend).
// Also here: `rank`, the order in which land is made. Compared with others in tools/rush_sim.py.
import { world, system } from "@minecraft/server";
import { MessageFormData } from "@minecraft/server-ui";
import { getCfg, saveCfg } from "./config.js";
import { showForm } from "./forms.js";
import { warnOnce } from "./util.js";

export const BUDGET = 220, STILL = 30, AHEAD_BONUS = 0.45, WORTH_ASKING = 12;
const seen = new Map();                  // player id -> { x, y, z, rx, ry, n } n = ticks without moving
let on = false, quiet = false, burst = -1, need = { left: 0, worth: 0, tick: -999, what: "" }, asking = -9999;
const notNow = new Set();                // closed the question without an answer: not asked again until he comes back

/** Smaller = made sooner. The piece under the feet first, then by the distance of its nearest edge; what lies where he looks counts as up to 45 % nearer. */
export function rank(x0, z0, size, spot) {
  const dx = Math.max(x0 - spot.x, 0, spot.x - x0 - size), dz = Math.max(z0 - spot.z, 0, spot.z - z0 - size), mx = x0 + size / 2 - spot.x, mz = z0 + size / 2 - spot.z, far = Math.hypot(mx, mz);
  const cos = spot.yaw === undefined || far < 1 ? 0 : (-Math.sin(spot.yaw * Math.PI / 180) * mx + Math.cos(spot.yaw * Math.PI / 180) * mz) / far;
  return Math.hypot(dx, dz) * (1 - AHEAD_BONUS * cos) + far * 1e-3;
}
/** Where a player stands and which way he looks, for `rank`. */
export function spotOf(p, at = p.location) { let yaw; try { yaw = p.getRotation().y; } catch {} return { x: at.x, z: at.z, yaw }; }

export const rushing = () => on;
/** Everybody stands still and has agreed, whether there is work or not: the land makers then look for work farther out. */
export const rushReady = () => quiet;
/** A land maker tells every tick how many pieces are still to do; `worth` = the same in chunks (a small rest is not worth the question). */
export function rushNeed(left, what, worth = left) { need = { left, what, worth, tick: system.currentTick }; }
/** Calls `step` until it returns false or this tick's time is used up. Only one burst per tick, whoever comes first. */
export function rushRun(step) {
  if (!on || burst === system.currentTick) return false;
  burst = system.currentTick; const end = Date.now() + BUDGET;
  while (Date.now() < end) if (step() === false) break;
  return true;
}
/** Like system.runJob, but in bursts while everybody stands still. */
export function rushJob(gen) {
  system.runJob((function* () {
    for (;;) {
      let over = false;
      const step = () => { over = gen.next().done; return !over; };
      if (!rushRun(step)) step();
      if (over) return;
      yield;
    }
  })());
}

function ask(p) {
  asking = system.currentTick;
  const f = new MessageFormData().title("Build faster while you stand still?").button1("Yes, build faster").button2("No, always gently")
    .body("The land round you is still being made.\n\nWhile you stand completely still, the pack can use far more of your device for it. The game then stutters, animals and water too, but the land is ready much sooner. Move or turn and it stops at once.\n\nThe device may get warm. You can change this in Menu > Settings > Controls & HUD.");
  showForm(p, f, (r) => {
    asking = -9999;
    if (r?.canceled) { if (r.cancelationReason !== "UserBusy") notNow.add(p.id); return; }
    getCfg(p).rush = r.selection === 0; saveCfg(p);
  }, (e) => { notNow.add(p.id); warnOnce("rush-ask", e); });
}
const near = (a, b, d) => Math.abs(a - b) < d;
/** Every tick, before the land makers. */
export function rushTick(players = world.getAllPlayers()) {
  for (const p of players) {
    const l = p.location, r = p.getRotation?.() ?? { x: 0, y: 0 }, s = seen.get(p.id);
    if (s && s.d === p.dimension.id && near(s.x, l.x, 0.02) && near(s.z, l.z, 0.02) && (near(s.y, l.y, 0.02) || system.currentTick - (s.held ?? -99) <= 10) && near(s.rx, r.x, 0.3) && near(s.ry, r.y, 0.3)) s.n++;
    else seen.set(p.id, { x: l.x, y: l.y, z: l.z, rx: r.x, ry: r.y, d: p.dimension.id, n: 0, held: s?.held });
  }
  const work = system.currentTick - need.tick <= 20 && need.left > 0, still = players.length > 0 && players.every((p) => seen.get(p.id).n >= STILL), was = on;
  quiet = still && players.every((p) => getCfg(p).rush === true); on = quiet && work;
  if (on && (!was || system.currentTick % 20 === 0)) for (const p of players) bar(p, `§bStanding still: §f${need.what} §bis made faster §7(${need.left} to go). Move and it stops.`);
  if (was && !on && still && !work) for (const p of players) bar(p, "§aThe land round you is ready.");
  if (work && system.currentTick - asking > 1200 && need.worth >= WORTH_ASKING) { const p = players.find((q) => getCfg(q).rush === null && !notNow.has(q.id) && seen.get(q.id).n >= STILL); if (p) ask(p); }
}
const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
/** The pack itself holds him in the air until there is ground: small falls between two holds do not count as moving. */
export const rushHeld = (id) => { const s = seen.get(id); if (s) s.held = system.currentTick; };
/** For how many ticks he has not moved, looked about, dug or fought. */
export const stillFor = (id) => seen.get(id)?.n ?? 0;
export const heldLately = (id) => system.currentTick - (seen.get(id)?.held ?? -99) <= 20;
const stir = (e) => { const s = e && seen.get(e.id); if (s) { s.n = -100; on = quiet = false; } };      // a fight or digging: some seconds of peace first
export function initRush() {
  const A = world.afterEvents, sub = (name, who) => { try { A[name]?.subscribe((e) => { try { stir(who(e)); } catch {} }); } catch (e) { warnOnce("rush-" + name, e); } };
  sub("entityHurt", (e) => e.hurtEntity); sub("entityHitEntity", (e) => e.damagingEntity); sub("entityHitBlock", (e) => e.damagingEntity); sub("itemUse", (e) => e.source); sub("playerPlaceBlock", (e) => e.player);
}
export function rushForget(id) { seen.delete(id); notNow.delete(id); }
export function rushReset() { seen.clear(); notNow.clear(); on = quiet = false; burst = -1; asking = -9999; need = { left: 0, worth: 0, tick: -999, what: "" }; }   // test hook
