// FOR CLAUDE: religion micropatch M5 (2.1.13), amended 2.1.14. Read docs/RELIGION.md (contracts + board) and ../HANDOFF.md before changing this.
// THE KIPPA (`qol:kippa`, a wearable head item with an attachable). Put it on during the Sabbath's sunlit window (Saturday, the calendar row of the Jewish faith):
//   a JEW gets the observance buff (`observe(player, "kippa")`); a CIRCUMCISED non-Jew becomes Jewish (why = "kippa"); an UNCIRCUMCISED player gets a message, nothing else.
//   2.1.14 (user): ANY non-Jew who puts it on, ANY day, is told "You're not Jewish, idiot." and gets +10 idiot points (KIPPA_IDIOT, raw points, before any conversion);
//   the Sabbath conversion above still happens afterwards when its conditions are met. A Jew is never insulted.
//   Any other time nothing else happens. No clean-window rule, no progress state. Everything is gated by `cfg.faith` of the player.
//   Crafted (recipes/qol_kippa*.json): 5 white wool + a Foreskin, then dyed like leather armour (2.6.0).
// There is no wear event in the script API: the head slot is read every 10 ticks and the Kippa counts when it goes from "not worn" to "worn".
// The first look after joining only records the state (a Kippa already on the head at login does not fire).
// NOT built (design pass): the base buff "Absorption I while the Kippa is worn".
import { ItemStack, world } from "@minecraft/server";
import { getCfg } from "./config.js";
import { faithOn, getFaith, getCirc, setFaith, observe, FAITH_LABEL } from "./faith.js";
import { FAITH_EVENTS, faithRowActive } from "./days.js";
import { addIdiot } from "./idiot.js";
import { warnOnce } from "./util.js";

export const KIPPA = "qol:kippa";   // 2.6.0: ONE dyeable item (leather-helmet pattern, see make_kippa.py); the 16 colour items of 2.1.28 are erased
export const isKippa = (id) => id === KIPPA;
export const GLASSES = "qol:glasses";   // 2.14.0: the atheist's kippa (scripts/aliens.js, daybuff.js)
const isHeadItem = (id) => id === KIPPA || id === GLASSES;
export const KIPPA_IDIOT = 10;
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const sabbathNow = () => faithRowActive(FAITH_EVENTS.find((r) => r.faith === "jewish"));   // pure calendar: Saturday + sunlit window

// -> { ok, changed, reason }. Called when the Kippa goes on.
export function kippaWorn(player) {
  try {
    if (!faithOn(getCfg(player))) return { ok: false, changed: false, reason: "The religion system is off." };
    if (getFaith(player) !== "jewish") {   // 2.1.14: a gentile in a Kippa, any day
      say(player, "§cYou're not Jewish, idiot.");
      addIdiot(player, KIPPA_IDIOT, "you're not Jewish, idiot");
    }
    if (!sabbathNow()) return { ok: false, changed: false, reason: "Not the Sabbath." };
    if (getFaith(player) === "jewish") { const r = observe(player, "kippa"); return { ok: r.applied, changed: false, reason: r.reason }; }
    if (getCirc(player) !== 1) { say(player, "§cThe Kippa needs a circumcised head. Nothing happens."); return { ok: false, changed: false, reason: "Uncircumcised." }; }
    const r = setFaith(player, "jewish", "kippa");
    if (r.ok && r.changed) say(player, `§9You put on the Kippa on the Sabbath. You are now ${FAITH_LABEL.jewish}.`);
    return r;
  } catch (e) { warnOnce("kippa-worn", e); return { ok: false, changed: false, reason: "Error." }; }
}

const worn = new Map();   // playerId -> bool: Kippa on the head at the last look
export function kippaTick(player, tick) {
  if (tick % 10 !== 0 || !faithOn(getCfg(player))) return;
  let on;
  try { on = player.getComponent("minecraft:equippable")?.getEquipmentSlot("Head")?.getItem()?.typeId; on = isKippa(on); } catch { return; }
  const was = worn.get(player.id);
  worn.set(player.id, on);
  if (on && was === false) kippaWorn(player);
}
export function kippaForget(playerId) { worn.delete(playerId); }

// Test menu helper (the real source is the recipe since 2.1.14): put a Kippa in the player's inventory.
export function giveKippa(player) {
  try { player.getComponent("minecraft:inventory").container.addItem(new ItemStack(KIPPA, 1)); return true; } catch (e) { warnOnce("give-kippa", e); return false; }
}

// 2.2.10 (user: "the Kippa only shows up blocking the screen when held, it is still not clothing or armor"): the item's `minecraft:wearable` component did not make it equippable, so
// using (right click / tap) a Kippa in the hand now puts it on the head through the script API (the old head item goes to the hand); the attachable is a small cap model now
// (models/entity/qol_kippa.geo.json) instead of the full helmet geometry that filled the screen. Not tested in game.
export function equipKippa(player) {
  const eq = player.getComponent("minecraft:equippable");
  if (!eq) return false;
  const hand = eq.getEquipmentSlot("Mainhand"), head = eq.getEquipmentSlot("Head");
  const h = hand.getItem();
  if (!h || !isHeadItem(h.typeId)) return false;
  const old = head.getItem();
  head.setItem(h);
  if (old) hand.setItem(old); else hand.setItem(undefined);
  return true;
}
export function initKippa() {
  world.afterEvents.itemUse.subscribe((e) => {
    try { if (isHeadItem(e.itemStack?.typeId)) equipKippa(e.source); } catch (err) { warnOnce("kippa-equip", err); }
  });
}
