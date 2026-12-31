// Buttons on the HUD. A HUD button can only press keys, so each one presses ONE hotbar key and the script reads the change of slot:
//   main button   slot 9: the Quick Wheel. Proved on Android.
//   gun button    slot 8 while a gun is in the hand (T52): its ability. The map button then presses slot 9 and the wheel opens, with the map in it.
//   map button    slot 8: the Map page. Slot 8 in use: it presses slot 9 and the wheel opens, with the map in it.
// One key each: a phone sends only the first key of a press (seen on Android with 2.84: two keys only moved the hand).
// A slot counts as a button only while it is empty (or holds the Pack Menu), so nobody's item is ever out of reach.
import { world, system, ItemStack } from "@minecraft/server";
import { getCfg, saveCfg } from "./config.js";
import { warnOnce } from "./util.js";

export const MENU_ITEM = "qol:mod_menu";
export const MENU_SLOT = 8;
export const MAP_SLOT = 7;
const GOT = "qol:got_menu", TAKEN = "qol:menu_item_taken", REVIVED = "qol:map_button_one_key";
// hud_gen.py draws the button of each code. compass: the map button stands round the compass, so its own map sign is not drawn.
export const CODES = { main: "1", map: "4", mapByNine: "5", compass: "c", gun: "6" };
/** where the gun button stands: cfg.gunButtonAt (hud_gen.py, GUN_PLACES) */
export const GUN_AT = ["6", "7", "8"];
// the sign on the gun button: golden when the ability is ready, dark while it is not
export const GUN_SIGNS = { gun: ["g", "m"], shotgun: ["h", "n"], rifle: ["i", "o"], postal: ["j", "p"], postal_rifle: ["k", "s"], nailgun: ["t", "q"], hose: ["u", "v"] };
const REST = 20, SAY_AFTER = 60;

const live = new Map();
const of = (id) => {
  let s = live.get(id);
  if (!s) { s = { hand: 0, rest: 0, taken: 0, said: false, ride: undefined, rideAt: -999, mapOn: false, gunOn: false, n: { nine: 0, map: 0, gun: 0 } }; live.set(id, s); }
  return s;
};
export function buttonsForget(id) { live.delete(id); }
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const flag = (p, k) => { try { return p.getDynamicProperty(k) === true; } catch { return false; } };

/** For the diagnostics: presses of slot 9 and of slot 8 that opened something. */
export const pressCounts = (id) => ({ ...of(id).n });

const bagOf = (p) => { try { return p.getComponent("minecraft:inventory")?.container; } catch { return undefined; } };
/** "free" (empty or the Pack Menu), "taken" or "unknown": a slot that cannot be read never counts as empty. */
function slotState(player, slot) {
  try {
    const bag = bagOf(player);
    if (!bag) return "unknown";
    const item = bag.getItem(slot);
    return !item || item.typeId === MENU_ITEM ? "free" : "taken";
  } catch { return "unknown"; }
}
/** true on a phone or tablet, false on a keyboard or pad, undefined when the game does not say. */
export function onTouch(player) {
  try { const t = player.clientSystemInfo?.platformType; return t === undefined ? undefined : t === "Mobile"; } catch { return undefined; }
}

/** The tamed animal he rides, looked up twice a second. */
export function ridden(player) {
  const s = of(player.id), now = system.currentTick ?? 0;
  if (now - s.rideAt >= 10) {
    s.rideAt = now; s.ride = undefined;
    try {
      const m = player.getComponent("minecraft:riding")?.entityRidingOn;
      if (m && mountTest(m)) s.ride = m;
    } catch {}
  }
  return s.ride;
}
let mountTest = () => false;
export function setMountTest(fn) { mountTest = fn; }
let gunState = () => undefined;
/** f(player) -> { kind, ready } with a gun in the hand, else undefined */
export function setGunState(fn) { gunState = fn; }

/** The map button was dead before 2.86.1, and the pack told people to switch it off, or did it by itself: it comes back on, once. */
function reviveMapButton(player, cfg) {
  if (cfg.mapButton !== false || flag(player, REVIVED)) return;
  try { player.setDynamicProperty(REVIVED, true); cfg.mapButton = true; saveCfg(player); } catch (e) { warnOnce("map-button", e); }
}

/** One call for each drawn tick: the button codes the HUD must show, as text of single letters. Also keeps the buttons alive (see the lines that move the hand and speak). */
export function buttonCodes(player, { mini, giant, compass }) {
  const cfg = getCfg(player);
  const s = of(player.id);
  let hand = 0;
  try { hand = player.selectedSlotIndex ?? 0; } catch {}
  s.mapOn = s.gunOn = false;
  if (cfg.hudButton === false) { s.rest = s.taken = 0; return ""; }
  reviveMapButton(player, cfg);
  const nine = slotState(player, MENU_SLOT), wantsMap = cfg.mapButton !== false && (mini || giant);
  let gun; if (cfg.gunButton !== false && !giant && onTouch(player) !== false && slotState(player, MAP_SLOT) === "free") { try { gun = gunState(player); } catch (e) { warnOnce("gun-button", e); } }
  // the hand jumps to slot 8 for a moment when the button is pressed: until it is back the button stays as it was
  s.gunOn = !!gun;
  s.mapOn = wantsMap && !gun && onTouch(player) !== false && slotState(player, MAP_SLOT) === "free";
  // The game reports no change when the slot is already in the hand, and its button would be dead: step off it.
  const dead = hand === MENU_SLOT && nine === "free" || hand === MAP_SLOT && (s.mapOn || s.gunOn);
  if (!dead) { s.hand = hand; s.rest = 0; }
  else if (++s.rest >= REST) { s.rest = 0; try { player.selectedSlotIndex = s.hand; } catch {} }
  let out = "";
  if (nine === "free") { s.taken = 0; out += CODES.main; }
  else if (nine === "taken" && onTouch(player) !== false && !s.said && ++s.taken >= SAY_AFTER) {
    s.said = true;
    say(player, "§eThe pack's button is hidden: slot 9 holds something else. §7Empty slot 9 to get it back, or look straight down and crouch.");
  }
  if (gun) out += (GUN_AT[cfg.gunButtonAt] ?? CODES.gun) + GUN_SIGNS[gun.kind][gun.ready ? 0 : 1];
  // With the Full Map open slot 9 closes it, so its options button needs slot 8.
  const code = s.mapOn ? CODES.map : wantsMap && mini && nine === "free" ? CODES.mapByNine : "";
  if (code) out += code + (compass ? CODES.compass : "");
  return out;
}

/** Reads one change of slot. Gives undefined for an ordinary one, or { button: "map", "gun" or "nine", from }: from is the slot the hand goes back to. */
export function readPress(player, was, now, item) {
  const s = of(player.id), empty = !item || item.typeId === MENU_ITEM;
  if (now === MAP_SLOT && s.gunOn && empty) { s.n.gun++; return { button: "gun", from: was === MENU_SLOT ? s.hand : was }; }
  if (now === MAP_SLOT && s.mapOn && empty) { s.n.map++; return { button: "map", from: was === MENU_SLOT ? s.hand : was }; }
  if (now !== MENU_SLOT) return undefined;
  if (empty) s.n.nine++;
  return { button: "nine", from: was === MAP_SLOT && (s.mapOn || s.gunOn) ? s.hand : was };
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
      if (auto && (flag(player, TAKEN) || slotState(player, MENU_SLOT) !== "free")) return;   // taken once; and not while the button could not show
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
