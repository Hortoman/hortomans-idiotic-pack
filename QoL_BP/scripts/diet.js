// FOR CLAUDE: religion micropatch M9 (2.1.21). Read docs/RELIGION.md (contracts + board) and ../HANDOFF.md before changing this.
// DIET PENALTIES, detected on `afterEvents.itemCompleteUse` (a food that was really eaten); nothing is ever blocked. USER (2026-12-17): ALL diet penalties give the
// SAME effects (Nausea + Weakness I + idiot points); the PERMANENT rules last proportionally LESS than the Christian one (it only bites on Friday).
//   Christian: meat on Friday (the whole effective Friday)                       -> the FULL penalty `FULL`
//   Jewish / Muslim: pork (porkchop, cooked porkchop), every day                  -> `FULL` x `PERM_SCALE`
//   Satanist: ANY food that is not meat (see SATANIST MEAT below), every day         -> `FULL` x `PERM_SCALE`
//   Muslim: eating ANYTHING during Jumu'ah (sunlit Friday = the fast)             -> the FULL penalty (an event-only rule, like the Christian Friday)
// The strongest applicable rule is used (one penalty per bite). For the Christian Friday fish is allowed and rotten flesh is not meat. All numbers are PLACEHOLDERS for the balance pass.
// Gated by `cfg.faith`; creative / spectator players are exempt (no effects; addIdiot ignores them itself).
// SATANIST MEAT (2.1.23; the 2.1.22 food BLOCK was REMOVED at the user's request: "vegetables in the nausea list, not a food block"): nothing is cancelled. Every vanilla food that is not meat
//   (vegetables, fruit, bread, fish and the rest, see NON_MEAT) is in the penalty list above. Rotten flesh counts as meat for him. Raw meat and rotten flesh are edible WITHOUT the Hunger effect
//   but give NO overheal (no golden hearts); only COOKED meat that fills the hunger bar while his health is full gives ABSORPTION (`OVERHEAL`: Absorption I = 2 golden hearts, the game's
//   smallest step; refreshed, never stacked). Saturation is NOT touched (user: he never wanted that).
// NOT covered: cake (eaten from a block, no item event), milk, potions; the custom Foreskin / Communion / Dark Pact are never penalised.
import { world } from "@minecraft/server";
import { getCfg } from "./config.js";
import { faithOn, getFaith } from "./faith.js";
import { weekdayOf, faithDayActive } from "./days.js";
import { addIdiot } from "./idiot.js";
import { warnOnce } from "./util.js";

export const FULL = { nausea: 15, weakness: 120, idiot: 10 };   // seconds, seconds, points
export const PERM_SCALE = 0.25;                                   // permanent rules last a quarter as long (Friday-only = full)
const MEAT = new Set(["beef", "cooked_beef", "porkchop", "cooked_porkchop", "mutton", "cooked_mutton", "chicken", "cooked_chicken", "rabbit", "cooked_rabbit", "rabbit_stew"].map((n) => "minecraft:" + n));
const PORK = new Set(["minecraft:porkchop", "minecraft:cooked_porkchop"]);
const SATAN_MEAT = new Set([...MEAT, "minecraft:rotten_flesh"]);   // what is meat for a Satanist (no penalty)
const RAW = new Set(["beef", "porkchop", "mutton", "chicken", "rabbit", "rotten_flesh"].map((n) => "minecraft:" + n));   // no Hunger effect and no overheal for a Satanist
// every vanilla food that is not meat, vegetables included (no component query exists for "is this edible", so the list is explicit; drinks are not here on purpose)
const NON_MEAT = new Set(["apple", "bread", "carrot", "potato", "baked_potato", "poisonous_potato", "beetroot", "beetroot_soup", "melon_slice", "sweet_berries", "glow_berries", "dried_kelp", "mushroom_stew", "cookie", "pumpkin_pie",
  "golden_apple", "enchanted_golden_apple", "golden_carrot", "chorus_fruit", "suspicious_stew", "cod", "salmon", "tropical_fish", "pufferfish", "cooked_cod", "cooked_salmon", "spider_eye"].map((n) => "minecraft:" + n));
export const OVERHEAL = { effect: "absorption", sec: 120, amp: 0 };
export const isMeat = (id) => MEAT.has(id);
export const isPork = (id) => PORK.has(id);
export const isNonMeat = (id) => NON_MEAT.has(id);
export const isRaw = (id) => RAW.has(id);
export const satanMeat = (id) => SATAN_MEAT.has(id);
export const scaled = (p, k = PERM_SCALE) => ({ nausea: Math.max(1, Math.round(p.nausea * k)), weakness: Math.max(1, Math.round(p.weakness * k)), idiot: Math.max(1, Math.round(p.idiot * k)) });
const strength = (p) => p.nausea + p.weakness;

// -> { penalty, why } | null : which rule (if any) this bite breaks for this player right now
export function violation(player, id) {
  const faith = getFaith(player), perm = scaled(FULL), found = [];
  if (faith === "christian" && isMeat(id) && weekdayOf() === 5) found.push({ penalty: FULL, why: "meat on a Friday" });
  if ((faith === "jewish" || faith === "muslim") && isPork(id)) found.push({ penalty: perm, why: "pork" });
  if (faith === "satanist" && isNonMeat(id)) found.push({ penalty: perm, why: "food that is not meat" });
  if (faith === "muslim" && faithDayActive(player, "muslim")) found.push({ penalty: FULL, why: "eating during the Jumu'ah fast" });
  found.sort((a, b) => strength(b.penalty) - strength(a.penalty));
  return found[0] ?? null;
}
export function punish(player, id) {
  try {
    if (!faithOn(getCfg(player))) return null;
    const v = violation(player, id); if (!v) return null;
    const g = String(player.getGameMode()).toLowerCase();
    if (g !== "creative" && g !== "spectator") {
      try { player.addEffect("nausea", v.penalty.nausea * 20, { amplifier: 0 }); } catch (e) { warnOnce("diet-nausea", e); }
      try { player.addEffect("weakness", v.penalty.weakness * 20, { amplifier: 0 }); } catch (e) { warnOnce("diet-weakness", e); }
    }
    try { player.sendMessage(`§c${v.why[0].toUpperCase() + v.why.slice(1)}: your faith forbids it. Sinner.`); } catch {}
    addIdiot(player, v.penalty.idiot, `forbidden: ${v.why}`);
    return v;
  } catch (e) { warnOnce("diet", e); return null; }
}
// ---- the Satanist's meat rules (2.1.23) ----
const hunger = (p) => { try { const h = p.getComponent("minecraft:player.hunger"); return h ? { v: h.currentValue, max: h.effectiveMax } : null; } catch { return false; } };
const healthFull = (p) => { try { const h = p.getComponent("minecraft:health"); return h ? h.currentValue >= h.effectiveMax : false; } catch { return false; } };
const satanOn = (p) => faithOn(getCfg(p)) && getFaith(p) === "satanist";
const exempt = (p) => { const g = String(p.getGameMode()).toLowerCase(); return g === "creative" || g === "spectator"; };

// the bite is done: raw meat / rotten flesh give no Hunger effect and NO overheal; COOKED meat that fills the hunger bar while his health is full gives overheal. -> what happened
export function biteDone(player, id) {
  const out = { raw: false, overheal: false };
  try {
    if (!satanOn(player) || !satanMeat(id)) return out;
    if (isRaw(id)) {
      out.raw = true;
      try { player.removeEffect("hunger"); } catch (e) { warnOnce("diet-hunger", e); }
      return out;                                                   // bad meat: edible, but no golden hearts
    }
    const h = hunger(player);
    if (h && h.v >= h.max && healthFull(player) && !exempt(player)) {
      try { player.addEffect(OVERHEAL.effect, OVERHEAL.sec * 20, { amplifier: OVERHEAL.amp }); out.overheal = true; } catch (e) { warnOnce("diet-overheal", e); }
    }
  } catch (e) { warnOnce("diet-bite-done", e); }
  return out;
}

export function initDiet() {
  world.afterEvents.itemCompleteUse.subscribe((e) => {
    try {
      const p = e.source, id = e.itemStack?.typeId;
      if (!id || p?.typeId !== "minecraft:player") return;
      punish(p, id);
      biteDone(p, id);
    } catch (err) { warnOnce("diet-eat", err); }
  });
}
