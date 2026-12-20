// FOR CLAUDE: the religion system's state (micropatch M1, 2.1.8). See docs/RELIGION.md (contracts + board).
// THE ONLY writer of the faith and circumcision properties is in this file: no other module may set `qol:faith` / `qol:circ`.
// Nothing else reads them yet except days.js (M2: per-player calendar) and observe() below; every later religion hook must check faithOn(cfg) first.
import { system } from "@minecraft/server";
import { getCfg } from "./config.js";
import { warnOnce } from "./util.js";

export const FAITHS = ["atheist", "christian", "jewish", "muslim", "satanist"];
export const FAITH_LABEL = { atheist: "Atheist", christian: "Christian", jewish: "Jewish", muslim: "Muslim", satanist: "Satanist" };
const K_FAITH = "qol:faith";
const K_CIRC = "qol:circ";
const hooks = [];

export const faithOn = (cfg) => !!cfg && cfg.faith === true;

export function getFaith(player) {
  const v = player.getDynamicProperty(K_FAITH);
  return FAITHS.includes(v) ? v : "atheist";
}
export function getCirc(player) { return player.getDynamicProperty(K_CIRC) === 1 ? 1 : 0; }

// Cleanup registry: fn(player, from, to, why) runs after every real change of faith (a throwing hook never stops the others).
export function onFaithChange(fn) { hooks.push(fn); }
function fire(player, from, to, why) {
  for (const fn of hooks) { try { fn(player, from, to, why); } catch (e) { warnOnce("faith-hook", e); } }
}

// -> { ok, changed, reason }. Judaism and Islam need a circumcised player (the invariant: jewish / muslim => circ 1).
export function setFaith(player, to, why = "menu") {
  if (!FAITHS.includes(to)) return { ok: false, changed: false, reason: "Unknown faith." };
  const from = getFaith(player);
  if (to === from) return { ok: true, changed: false, reason: `Already ${FAITH_LABEL[to]}.` };
  if ((to === "jewish" || to === "muslim") && getCirc(player) !== 1) return { ok: false, changed: false, reason: `${FAITH_LABEL[to]} needs a circumcised player.` };
  player.setDynamicProperty(K_FAITH, to);
  fire(player, from, to, why);
  return { ok: true, changed: true, reason: "" };
}

// v = 1 circumcise, 0 restore. Restoring a Jew or a Muslim makes them atheist first (the invariant). -> { ok, changed, reason, faith }
export function setCirc(player, v, why = "menu") {
  const to = v ? 1 : 0;
  if (to === getCirc(player)) return { ok: true, changed: false, reason: to ? "Already circumcised." : "Already uncircumcised.", faith: getFaith(player) };
  if (to === 0) {
    const f = getFaith(player);
    if (f === "jewish" || f === "muslim") setFaith(player, "atheist", "invariant");
  }
  player.setDynamicProperty(K_CIRC, to);
  return { ok: true, changed: true, reason: "", faith: getFaith(player) };
}

// ---------- observance bonus (M2, 2.1.9) ----------
// On its own day window each faith can earn an EXTRA buff by ONE act (docs/RELIGION.md "Observance bonus"). Hooks only REPORT the act with
// observe(player, "communion" | "hajj" | "kippa" | "babykill"); THIS file decides: right faith + inside that faith's day window + not repeated within the cooldown.
// The same act done by a non-member converts instead: that is the hook's job (M4..M7), never observe()'s. The atheist has no act yet (the user will brainstorm it).
// ALL buff numbers are PLACEHOLDERS until the design pass.
export const OBSERVE_COOLDOWN = 6000;   // ticks (5 minutes), placeholder
export const OBSERVANCE = {
  christian: { act: "communion", day: "Holy Sunday", effect: "absorption", amp: 1, sec: 180 },
  muslim: { act: "hajj", day: "Jumu'ah", effect: "resistance", amp: 0, sec: 180 },
  jewish: { act: "kippa", day: "Sabbath", effect: "strength", amp: 0, sec: 180 },
  satanist: { act: "babykill", day: "Black Sabbath", effect: "speed", amp: 1, sec: 180 },
};
// days.js hands in its calendar check (faith.js must not import days.js: that would be a circular import)
let dayCheck = () => false;
export function setFaithDayCheck(fn) { dayCheck = fn; }
const lastObs = new Map();   // `${playerId}|${act}` -> tick

// Would observe(player, act) give the buff right now? -> { ok, cooling, reason }: ok = the faith, act and day are right; cooling = ... but the cooldown is still running.
// (The Communion uses this to refuse a Christian's bite that would be wasted.)
export function observeCheck(player, act) {
  if (!faithOn(getCfg(player))) return { ok: false, cooling: false, reason: "The religion system is off." };
  const faith = getFaith(player), row = OBSERVANCE[faith];
  if (!row) return { ok: false, cooling: false, reason: `${FAITH_LABEL[faith]} has no observance act.` };
  if (row.act !== act) return { ok: false, cooling: false, reason: `${FAITH_LABEL[faith]} observes with a different act.` };
  if (!dayCheck(player, faith)) return { ok: false, cooling: false, reason: `Not during ${row.day}.` };
  const cooling = system.currentTick - (lastObs.get(`${player.id}|${act}`) ?? -1e9) < OBSERVE_COOLDOWN;
  return { ok: true, cooling, reason: cooling ? "Already observed a moment ago." : "" };
}
export function observeReady(player, act) { try { const c = observeCheck(player, act); return { ok: c.ok && !c.cooling, reason: c.reason }; } catch { return { ok: false, reason: "Error." }; } }

// -> { ok, applied, reason }. applied = the buff was given. Never throws.
export function observe(player, act, opts) {
  try {
    const c = observeCheck(player, act);
    if (!c.ok) return { ok: false, applied: false, reason: c.reason };
    if (c.cooling && !opts?.refresh) return { ok: true, applied: false, reason: c.reason };   // refresh (Communion, 2.1.13): the item is the cost, so no cooldown
    const faith = getFaith(player), row = OBSERVANCE[faith];
    lastObs.set(`${player.id}|${act}`, system.currentTick);
    try { player.addEffect(row.effect, row.sec * 20, { amplifier: row.amp }); } catch (e) { warnOnce("faith-observe", e); }
    try { player.sendMessage(`§6${row.day} observed: ${row.effect} for ${row.sec} s.`); } catch {}
    return { ok: true, applied: true, reason: "" };
  } catch (e) { warnOnce("faith-observe2", e); return { ok: false, applied: false, reason: "Error." }; }
}

export function initFaith() { /* nothing to subscribe yet: later micropatches add their events here */ }
export function faithForget(playerId) { for (const k of [...lastObs.keys()]) if (k.startsWith(playerId + "|")) lastObs.delete(k); }
