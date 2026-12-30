// Buttons on the HUD. A HUD button can only press keys, so each one presses hotbar keys and the script reads the change of slot:
//   main button   slot 9 alone (proved on Android). It needs slot 9 empty or holding the Pack Menu.
//   other buttons slot K, then slot 9, in one press. K says which button it was. NOT proved in the game yet, so it opens by stages:
//                 at first only the map button uses it; once K and 9 have been seen together for a player, the buttons that depend on it appear.
// If the client sends only the 9, the Quick Wheel opens, and the map is in it. If it sends only the K, the button does nothing but move the hand: one line says where to switch it off.
// It never switches itself off: two blocks swapped by hand in slots 5 and 6, or a tool the pack picks by itself, look the same from here.
import { world, system, ItemStack } from "@minecraft/server";
import { getCfg } from "./config.js";
import { warnOnce } from "./util.js";

export const MENU_ITEM = "qol:mod_menu";
export const MENU_SLOT = 8;
const PROVED = "qol:hud_pairs", GOT = "qol:got_menu", LONE_TOLD = "qol:hud_lone_told", TAKEN = "qol:menu_item_taken";
// Two keys for each button, so that one of them always differs from the slot in the hand. hud_gen.py holds the same table.
export const PAIRS = { main: [2, 3], map: [4, 5], extra: [1, 6] };
export const CODES = { nine: "1", main: ["2", "3"], map: ["4", "5"], extra: ["6", "7"], compass: "c", mount: "d", zoo: "e" };
const BUTTON_OF = new Map(Object.entries(PAIRS).flatMap(([name, ks]) => ks.map((k) => [k, name])));
const REST = 20, SAY_AFTER = 60, ONLY_K = 4;

const live = new Map();
const of = (id) => {
  let s = live.get(id);
  if (!s) { s = { hand: 0, rest: 0, taken: 0, said: false, proved: undefined, last: null, nine: null, lone: 0, loneAt: -999, ride: undefined, rideAt: -999, map: false, n: { pair: 0, nine: 0, late: 0, lone: 0 } }; live.set(id, s); }
  return s;
};
export function buttonsForget(id) { live.delete(id); }
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const flag = (p, k) => { try { return p.getDynamicProperty(k) === true; } catch { return false; } };

export function pairsProved(player) {
  const s = of(player.id);
  return s.proved ??= flag(player, PROVED);
}
/** For the diagnostics: K then 9 seen, 9 alone, 9 then K, longest run of K without 9. */
export const pressCounts = (id) => ({ ...of(id).n });

const bagOf = (p) => { try { return p.getComponent("minecraft:inventory")?.container; } catch { return undefined; } };
/** "free" (empty or the Pack Menu), "taken" or "unknown": a slot that cannot be read never counts as empty. */
function slotNine(player) {
  try {
    const bag = bagOf(player);
    if (!bag) return "unknown";
    const item = bag.getItem(MENU_SLOT);
    return !item || item.typeId === MENU_ITEM ? "free" : "taken";
  } catch { return "unknown"; }
}
/** true on a phone or tablet, false on a keyboard or pad, undefined when the game does not say. */
export function onTouch(player) {
  try { const t = player.clientSystemInfo?.platformType; return t === undefined ? undefined : t === "Mobile"; } catch { return undefined; }
}

/** What the third button stands for now: "mount", "zoo" or nothing. */
export function circumstance(player) {
  const s = of(player.id), now = system.currentTick ?? 0;
  if (now - s.rideAt >= 10) {
    s.rideAt = now; s.ride = undefined;
    try {
      const m = player.getComponent("minecraft:riding")?.entityRidingOn;
      if (m && mountTest(m)) s.ride = m;
    } catch {}
  }
  if (s.ride) return "mount";
  return player.dimension?.id === "qol:zoo" ? "zoo" : "";
}
export const ridden = (player) => { circumstance(player); return of(player.id).ride; };
let mountTest = () => false;
export function setMountTest(fn) { mountTest = fn; }

/** One call for each drawn tick: the button codes the HUD must show, as text of single letters. Also keeps the buttons alive (see the lines that move the hand and speak). */
export function buttonCodes(player, { mini, giant, compass }) {
  const cfg = getCfg(player);
  const s = of(player.id);
  let hand = 0;
  try { hand = player.selectedSlotIndex ?? 0; } catch {}
  s.map = false;
  if (cfg.hudButton === false) { s.rest = s.taken = 0; return ""; }
  const nine = slotNine(player), proved = pairsProved(player);
  const pick = (name) => CODES[name][hand === PAIRS[name][0] ? 1 : 0];
  let out = "";
  if (nine === "free") {
    s.taken = 0;
    // The game reports no change when slot 9 is already in the hand, and the button would be dead: step off it.
    if (hand !== MENU_SLOT) { s.hand = hand; s.rest = 0; }
    else if (++s.rest >= REST) { s.rest = 0; try { player.selectedSlotIndex = s.hand; } catch {} }
    out += CODES.nine;
  } else {
    if (hand !== MENU_SLOT) s.hand = hand;
    if (proved) out += pick("main");
    else if (nine === "taken" && onTouch(player) !== false && !s.said && ++s.taken >= SAY_AFTER) {
      s.said = true;
      say(player, "§eThe pack's button is hidden: slot 9 holds something else. §7Empty slot 9 to get it back, or look straight down and crouch.");
    }
  }
  const pairs = nine === "free" || proved;
  if (pairs && cfg.mapButton !== false && (mini || giant && proved)) { s.map = true; out += pick("map") + (compass ? CODES.compass : ""); }
  if (proved && !giant) { const c = circumstance(player); if (c) out += pick("extra") + CODES[c]; }
  return out;
}

/** Reads one change of slot. Gives undefined for an ordinary one, or { button, from } when slot 9 was chosen: button is "map", "extra", "main" or "nine". */
export function readPress(player, was, now, item) {
  const s = of(player.id), tick = system.currentTick ?? 0;
  if (now !== MENU_SLOT) {
    if (was === MENU_SLOT && s.nine && tick - s.nine.tick <= 1 && now !== s.nine.from && BUTTON_OF.has(now)) s.n.late++;
    // What a map button that sends only the K would look like: the hand jumps between its two slots and nothing opens.
    if (!s.proved && s.map && BUTTON_OF.get(now) === "map" && onTouch(player) !== false) {
      s.lone = tick - s.loneAt <= 60 && BUTTON_OF.get(was) === "map" ? s.lone + 1 : 1;
      s.loneAt = tick; s.n.lone = Math.max(s.n.lone, s.lone);
      if (s.lone === ONLY_K && !flag(player, LONE_TOLD)) {
        try { player.setDynamicProperty(LONE_TOLD, true); } catch (e) { warnOnce("hud-lone", e); }
        say(player, "§eDoes the map button only move your hand? §7Then it does not work on this device: switch it off in Settings > Controls & HUD. The map is in the wheel too.");
      }
    }
    s.last = { tick, was, now };
    return undefined;
  }
  const l = s.last; s.last = null; s.lone = 0;
  const pair = l && tick - l.tick <= 1 && l.now === was && BUTTON_OF.get(was);
  const from = pair ? l.was : was;
  s.nine = { tick, from };
  if (pair) {
    s.n.pair++;
    if (!pairsProved(player)) { s.proved = true; try { player.setDynamicProperty(PROVED, true); } catch (e) { warnOnce("hud-pairs", e); } }
    return { button: pair, from };
  }
  if (!item || item.typeId === MENU_ITEM) s.n.nine++;
  return { button: "nine", from };
}

// ---- the Pack Menu item
const holds = (bag) => { for (let i = 0; i < (bag.size ?? 0); i++) if (bag.getItem(i)?.typeId === MENU_ITEM) return true; return false; };
function put(player, bag) {
  const item = new ItemStack(MENU_ITEM, 1);
  if (!bag.getItem(MENU_SLOT)) bag.setItem(MENU_SLOT, item); else bag.addItem(item);
}
/** The setting: true or false once he has chosen; before that, off on phones (they have the button) and on elsewhere, unknown devices included. */
export function wantsItem(player) {
  const cfg = getCfg(player);
  if (typeof cfg.menuItem === "boolean" && (cfg.menuItem || cfg.hudButton !== false || onTouch(player) === false)) return cfg.menuItem;
  return cfg.hudButton === false || onTouch(player) !== true;
}
/** Makes the bag agree with the setting. chosen: he just changed it, so say what was done. */
export function settleMenuItem(player, chosen = false) {
  try {
    const bag = bagOf(player);
    if (!bag) return;
    const cfg = getCfg(player), first = !flag(player, GOT);
    if (wantsItem(player)) {
      if (!holds(bag) && (chosen || first)) {
        put(player, bag);
        if (chosen) say(player, holds(bag) ? "§aThe Pack Menu item is in your bag. §7Use it to open the wheel." : "§cYour bag is full: free one slot, then switch the item on again.");
      }
    } else {
      const auto = typeof cfg.menuItem !== "boolean";
      if (auto && (flag(player, TAKEN) || slotNine(player) !== "free")) return;   // taken once; and not while the button could not show
      const had = holds(bag);
      if (had) for (let i = 0; i < bag.size; i++) if (bag.getItem(i)?.typeId === MENU_ITEM) bag.setItem(i, undefined);
      if (had || first) say(player, "§aThe pack's menu is the button at the top of the screen, beside the game's own. §7Want an item for it instead? Settings > Controls & HUD > Pack Menu item, or /qol:menu.");
      if (auto) player.setDynamicProperty(TAKEN, true);
    }
    if (first) player.setDynamicProperty(GOT, true);
  } catch (e) { warnOnce("menu-item", e); }
}
export function initMenuItem() {
  world.afterEvents.playerSpawn?.subscribe?.((e) => { if (e.initialSpawn && e.player) settleMenuItem(e.player); });
}
