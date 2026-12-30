// The director: who may turn up near a player, so that the few animals a device can bear make a better show. Off unless switched on; then the spawn helper asks it.
// Three rules. A deck: every kind of a place comes once before any comes twice. A pause: after a few arrivals the land rests, if there is enough to look at. A ceiling: a phone with little memory gets less.
import { world, system } from "@minecraft/server";
import { classOf } from "./ecosystem.js";
import { warnOnce } from "./util.js";

const KEY = "qol:director";
const BURST = 3, REST = 1200, ENOUGH = 12;                     // guess: arrivals in a row, then ticks of quiet, where at least this much of the ceiling is taken
const BY_MEMORY = [8, 12, 16, 24, 24];                         // guess: ceiling for each memory tier, lowest first; 24 is the one of the land
let on, decks = new Map(), pace = new Map();
export const directorOn = () => (on ??= world.getDynamicProperty(KEY) === true);
export function setDirector(v) { on = !!v; decks.clear(); pace.clear(); try { world.setDynamicProperty(KEY, on); } catch (e) { warnOnce("director-save", e); } }
export function forgetDirector() { on = undefined; decks.clear(); pace.clear(); }

/** What fits round this player: less on a device with little memory. */
export function ceilingFor(player, most) {
  if (!directorOn()) return most;
  let tier; try { tier = player.clientSystemInfo?.memoryTier; } catch { /* a player just leaving */ }
  return Math.min(most, BY_MEMORY[tier] ?? most);
}
/** True while the land rests after a few arrivals. */
export function resting(player, tick = system.currentTick) { const q = pace.get(player.id); return directorOn() && !!q && tick < q.until; }
/** used: how much of the ceiling was taken before this one came. A pause only where there is already something to look at: with one everywhere, somebody walking met half as many. */
export function arrived(id, player, used = 0, tick = system.currentTick) {
  if (!directorOn()) return;
  const seen = decks.get(player.id) ?? []; decks.set(player.id, seen);
  if (seen.includes(id)) seen.splice(seen.indexOf(id), 1);
  seen.push(id); if (seen.length > 60) seen.shift();
  const q = pace.get(player.id) ?? { n: 0, until: 0 };
  if (++q.n >= BURST && used >= ENOUGH) { q.n = 0; q.until = tick + REST; }
  pace.set(player.id, q);
}
/** The next card for this player among ids: one not met lately, and a small one after a big one. arrived() takes it out of the deck. */
export function deal(ids, player) {
  const seen = decks.get(player.id) ?? [], last = seen[seen.length - 1], fresh = ids.filter((id) => !seen.includes(id));
  if (!fresh.length) return seen.find((id) => ids.includes(id));   // all have been: the one met longest ago
  const small = classOf(last) === "star" ? fresh.filter((id) => classOf(id) !== "star") : [], from = small.length ? small : fresh;
  return from[Math.floor(Math.random() * from.length)];
}
export function initDirector() {
  world.afterEvents.playerLeave.subscribe((e) => { decks.delete(e.playerId); pace.delete(e.playerId); });
  system.afterEvents.scriptEventReceive.subscribe((e) => { if (e.id === "qol:director" && /^(on|off)$/.test(e.message)) try { setDirector(e.message === "on"); } catch (err) { warnOnce("director-script", err); } });
}
