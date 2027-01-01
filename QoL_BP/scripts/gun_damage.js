// DAMAGE OF THE GUNS (T52, 2026-12-31). A mob that was just hurt shrugs off blows for half a second, but not all: a blow that is BIGGER than the one it is shrugging off deals the difference. So instead of saving up what
// lands in that time and paying at its end (2.87.0: a kill could come half a second late, which is what made the guns feel soft), every round asks for the SUM of the burst so far and the game deals just the new part, at once.
// Whether this game really does so is not proved, so it is measured on the first mob hit twice (`learn`): "sum" as above, "each" (every blow counts whole), "none" (nothing gets through: save up and pay later, as before).
// A blow from elsewhere (a sword, fire) starts a half second whose size we do not know: then we save up too. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { once, quietly } from "./exo.js";
export const WINDOW = 10;
let way = "sum", doubt = 0;
export const wayNow = () => way;
export const setWay = (w) => { way = w; doubt = 0; };
const marks = new Map();       // target id -> { from: tick our half second began, asked: sum asked in it, rate: health lost per point asked, owed, due, foreign: tick until which somebody else's blow protects it }
const health = (e) => { try { return e.getComponent("minecraft:health")?.currentValue; } catch { return undefined; } };
const gone = (e) => { try { return e.isValid === false; } catch { return true; } };
export const isDown = (e) => { if (e.struck) return false; const h = health(e); return gone(e) || (h !== undefined && h <= 0); };
const at = (id) => { let m = marks.get(id); if (!m) marks.set(id, (m = { from: -99, asked: 0, rate: 1, owed: 0, due: false, foreign: -1, ours: -99 })); return m; };
function ask(e, m, amount, shooter) {
  let by; try { by = shooter && shooter.isValid !== false; } catch { by = false; }
  const h0 = health(e); m.ours = system.currentTick;
  try { quietly(() => e.applyDamage(amount, by ? { cause: "entityAttack", damagingEntity: shooter } : { cause: "entityAttack" })); } catch (err) { warnOnce("gun-damage", err); return undefined; }
  const h1 = health(e); return h0 === undefined || h1 === undefined ? undefined : h0 - h1;
}
/** What did the second blow within the half second really do? Two mobs must agree before we believe that the game is different. */
function learn(m, wanted, sum, lost) {
  if (lost === undefined) return true;
  if (m.rate === undefined) return lost > 0.05;                 // began with a blow of the game's own: we do not know what its armour lets through
  if (m.rate <= 0.05) return true;
  const got = lost / m.rate, ok = Math.abs(got - wanted) <= Math.max(0.75, wanted * 0.35);
  if (ok) { doubt = 0; return true; }
  if (got < wanted * 0.2) { if (++doubt >= 2) { way = "none"; } return false; }
  if (sum > wanted * 1.4 && got > sum * 0.8 && ++doubt >= 2) way = "each";
  return true;
}
/** Deal it now if the game lets us, else as soon as it does. Returns true if it is dealt. Damage may be a fraction; whole points are asked for. */
export function wound(e, damage, shooter) {
  const m = at(e.id), now = system.currentTick; m.owed += damage + once(shooter, e.id);          // Martian exo armour: +1 a piece, once in each half second
  const mine = now - m.from;
  if (m.due) return false;
  if (now < m.foreign) { later(e, m, shooter, m.foreign - now); return false; }
  if (mine >= WINDOW + 1 || m.asked === 0) return open(e, m, shooter);
  if (mine >= WINDOW - 1 || way === "none") { later(e, m, shooter, WINDOW + 1 - mine); return false; }   // at the very edge nobody knows whether the half second still holds: asking for the sum would deal it twice
  const n = Math.round(m.owed); if (n < 1) return false;
  const lost = ask(e, m, way === "each" ? n : m.asked + n, shooter), kept = way === "each" || learn(m, n, m.asked + n, lost);
  if (!kept && !isDown(e)) { later(e, m, shooter, WINDOW + 1 - mine); return false; }
  m.asked += n; m.owed -= n; return true;
}
function open(e, m, shooter) {
  const n = Math.round(m.owed); if (n < 1) return false;
  m.owed -= n; m.from = system.currentTick; m.asked = n; const lost = ask(e, m, n, shooter);
  if (lost !== undefined && !isDown(e)) m.rate = lost / n;
  return true;
}
function later(e, m, shooter, ticks) { m.due = true; system.runTimeout(() => { m.due = false; if (gone(e)) { marks.delete(e.id); return; } if (system.currentTick < m.foreign) { later(e, m, shooter, m.foreign - system.currentTick); return; } open(e, m, shooter); }, Math.max(1, ticks)); }
/** Somebody else hurt it: its half second is not ours. */
export function hurtByOther(id) { const m = marks.get(id), now = system.currentTick; if (!m) { marks.set(id, { from: -99, asked: 0, rate: 1, owed: 0, due: false, foreign: now + WINDOW + 1, ours: -99 }); return; } if (now - m.ours > 1 && now - m.from > WINDOW) m.foreign = now + WINDOW + 1; }
/** The player's own blow (`base`) has just landed, and it should be worth `total`: the rest is asked for as if it were the next round of a burst. */
export function atop(e, total, base, shooter) {
  const m = at(e.id), now = system.currentTick; if (now - m.from < WINDOW && m.asked > 0) return wound(e, total, shooter);
  if (m.due) { m.owed += total - base; return false; }
  Object.assign(m, { from: now, ours: now, asked: base, rate: undefined, foreign: -1 }); return wound(e, total - base, shooter);
}
let watching = 0;               // until when blows are written down: only while somebody shoots
export function gunsSpeak() { watching = system.currentTick + 100; }
export function initGunDamage() {
  world.afterEvents.entityHurt.subscribe((ev) => { try { if (system.currentTick < watching && ev.damage > 0) hurtByOther(ev.hurtEntity.id); } catch { /* it is gone */ } });
}
let swept = 0;
export function gunDamageTick() { const now = system.currentTick; if (now - swept < 200) return; swept = now; for (const [id, m] of marks) if (!m.due && now - Math.max(m.from, m.foreign) > 60) marks.delete(id); }
