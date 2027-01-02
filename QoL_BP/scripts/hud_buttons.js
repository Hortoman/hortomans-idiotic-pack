// Buttons on the HUD. A HUD button can only press keys, so each one presses ONE hotbar key and the script reads the change of slot:
//   main button   slot 9: the Quick Wheel. Proved on Android.
//   gun button    slot 8 while a gun is in the hand (T52): its ability. The map button then presses slot 9 and the wheel opens, with the map in it.
//   map button    slot 8: the Map page. Slot 8 in use: it presses slot 9 and the wheel opens, with the map in it.
//   the map's own     slots 7 and 6: its zoom, and hide; slot 5: a tap on the map itself opens the Full Map. Too few empty: hide goes first, then the zoom. Hidden, one button brings it back (slot 8, 7 or 6). On the Full Map the zoom too, and a
//                 target when the map was moved: slot 8 in place of the options, or slot 9 in place of the x; and a pin in the place of hide.
// One key each: a phone sends only the first key of a press (seen on Android with 2.84: two keys only moved the hand).
// A slot counts as a button only while it is empty (or holds the Pack Menu), so nobody's item is ever out of reach.
import { world, system, ItemStack } from "@minecraft/server";
import { getCfg, saveCfg } from "./config.js";
import { warnOnce } from "./util.js";
import { zoomLevel } from "./map_zoom.js";

export const MENU_ITEM = "qol:mod_menu";
export const MENU_SLOT = 8;
export const MAP_SLOT = 7;
const GOT = "qol:got_menu", TAKEN = "qol:menu_item_taken", REVIVED = "qol:map_button_one_key", COMPASS_BACK = "qol:compass_back";
// hud_gen.py draws the button of each code. compass: the map button stands round the compass, so its own map sign is not drawn.
export const CODES = { main: "1", map: "4", mapByNine: "5", compass: "c", gun: "6" };
// Codes in capitals stand for a token of another family: the letters behind \u00a7d are nearly used up. hud_gen.py holds the same tokens.
export const ZOOM_KEY = { 6: "A", 5: "B" }, HIDE_KEY = { 6: "C", 5: "D" }, OPEN_KEY = { 6: "O", 5: "P", 4: "Q" }, SHOW_KEY = { 7: "E", 6: "F", 5: "G" }, ME_KEY = { 7: "2", 8: "3" }, PIN_KEY = { 6: "9", 5: "b" }, FAR_STEP = "JKLMN";
const FAMILY = { A: "e3", B: "e4", C: "e5", D: "e6", E: "e7", F: "e8", G: "e9", J: "ba", K: "bb", L: "bc", M: "bd", N: "be", O: "bf", P: "bg", Q: "bh" };
/** The token of one code as it goes into the subtitle. */
export const codeToken = (c) => { const t = FAMILY[c] ?? "d" + c; return `\u00a7r\u00a7${t[0]}\u00a7${t[1]}`; };
/** where the gun button stands: cfg.gunButtonAt (hud_gen.py, GUN_PLACES) */
export const GUN_AT = ["6", "7", "8"];
// the sign on the gun button: golden when the ability is ready, dark while it is not
export const GUN_SIGNS = { gun: ["g", "m"], shotgun: ["h", "n"], rifle: ["i", "o"], postal: ["j", "p"], postal_rifle: ["k", "s"], nailgun: ["t", "q"], hose: ["u", "v"] };
const TAP_SLOT = 4, LOOKS = 6, TURN = 4;      // the slot of a tap on the map; how many ticks of his view are kept, and from how many degrees on he was turning it
const STICK = 2;                 // the lower left corner: there the map lies on the game's own stick, and a field that takes the finger would take his steps
const QUICK = [6, 5];            // the slots of the map's own buttons, the first before the second
const REST = 20, SAY_AFTER = 60, HELD = 5;

const live = new Map();
const of = (id) => {
  let s = live.get(id);
  if (!s) { s = { hand: 0, rest: 0, taken: 0, said: false, ride: undefined, rideAt: -999, mapOn: false, gunOn: false, keys: {}, looks: [], sat: 0, sits: 0, n: { nine: 0, map: 0, gun: 0, quick: 0 } }; live.set(id, s); }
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
/** f(player, slot?) -> { kind, ready } with a gun in the hand, or in that slot, else undefined */
export function setGunState(fn) { gunState = fn; }

/** The map button was dead before 2.86.1, and the pack told people to switch it off, or did it by itself: it comes back on, once. */
function reviveMapButton(player, cfg) {
  if (cfg.mapButton !== false || flag(player, REVIVED)) return;
  try { player.setDynamicProperty(REVIVED, true); cfg.mapButton = true; saveCfg(player); } catch (e) { warnOnce("map-button", e); }
}

/** The compass is the map's button and its best picture: whoever had it switched off when it lost its plate gets it back, once. After that the switch is his again. */
function reviveCompass(player, cfg, s) {
  if (s.compassSeen) return;
  s.compassSeen = true;
  if (flag(player, COMPASS_BACK)) return;
  try { player.setDynamicProperty(COMPASS_BACK, true); if (cfg.mapCompass === false) { cfg.mapCompass = true; saveCfg(player); } } catch (e) { warnOnce("compass-back", e); }
}

const lookOf = (player) => { try { const r = player.getRotation(); return [r.y, r.x]; } catch { return [0, 0]; } };
const turned = (a, b) => Math.abs((a[0] - b[0] + 540) % 360 - 180) + Math.abs(a[1] - b[1]) > TURN;
/** f() once a tap on the map was a tap: not while he turns his view, a moment before or after it. Whether Android sends the key as the finger comes down or as it goes up is not known, so both sides are looked at. */
export function whenStill(player, f) {
  const at = lookOf(player), before = of(player.id).looks[0];
  if (before && turned(before, at)) return;
  system.runTimeout(() => { try { if (!turned(at, lookOf(player))) f(); } catch (e) { warnOnce("map-tap", e); } }, 3);
}
/** One call for each drawn tick: the button codes the HUD must show, as text of single letters. Also keeps the buttons alive (see the lines that move the hand and speak). */
export function buttonCodes(player, { mini, giant, compass, zoomable = false, away = false, pins = false }) {
  const cfg = getCfg(player);
  const s = of(player.id);
  reviveCompass(player, cfg, s);
  let hand = 0;
  try { hand = player.selectedSlotIndex ?? 0; } catch {}
  s.mapOn = s.gunOn = false; s.keys = {};
  if (mini && cfg.mapTap !== false) { s.looks.push(lookOf(player)); if (s.looks.length > LOOKS) s.looks.shift(); } else if (s.looks.length) s.looks = [];
  if (hand === s.sat) s.sits++; else { s.sat = hand; s.sits = 0; }
  if (cfg.hudButton === false) { s.rest = s.taken = 0; if (!giant || !away) return ""; s.keys[MENU_SLOT] = "me"; return ME_KEY[MENU_SLOT]; }
  reviveMapButton(player, cfg);
  const nine = slotState(player, MENU_SLOT), wantsMap = cfg.mapButton !== false && (mini || giant);
  let gun; if (cfg.gunButton !== false && !giant && onTouch(player) !== false && slotState(player, MAP_SLOT) === "free") { try { gun = gunState(player); } catch (e) { warnOnce("gun-button", e); } if (gun) s.gun = gun; else if (hand === MAP_SLOT && s.gunWas) gun = s.gun; }
  // the hand jumps to slot 8 for a moment when the button is pressed: until it is back the button stays as it was
  s.gunOn = s.gunWas = !!gun;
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
  if (giant && away) { const key = s.mapOn ? MAP_SLOT : MENU_SLOT; s.keys[key] = "me"; return out + ME_KEY[key] + quickCodes(player, cfg, s, { giant, zoomable, pins, hand }); }
  const code = s.mapOn ? CODES.map : wantsMap && mini && nine === "free" ? CODES.mapByNine : "";
  if (code) out += code + (compass ? CODES.compass : "");
  return out + quickCodes(player, cfg, s, { mini, giant, zoomable, pins, hand, compass });
}
/** The map's own buttons, on slots he has nothing in. A slot his hand rests on is his: an empty hand is a choice too. */
function quickCodes(player, cfg, s, { mini, giant, zoomable, pins, hand, compass }) {
  const tap = mini && cfg.mapTap !== false && cfg.mapCorner !== STICK;
  if (cfg.mapQuick === false && !tap || onTouch(player) === false) return "";
  const free = (slot) => !(hand === slot && s.sits >= HELD) && slotState(player, slot) === "free";
  let out = "";
  if (!mini && !giant) {
    if (!cfg.mapTucked) return "";
    const slot = [...(s.gunOn ? [] : [MAP_SLOT]), ...QUICK].find(free);
    if (slot === undefined) return "";
    s.keys[slot] = "show";
    return SHOW_KEY[slot] + (compass ? CODES.compass : "");
  }
  if (mini) {
    // The first wishes stay when slots are short; the slots are dealt the other way round, so that zoom and hide keep their own.
    const wishes = [...(tap ? ["open"] : []), ...(cfg.mapQuick === false ? [] : [...(zoomable ? ["zoom"] : []), "hide"])], slots = (tap ? [...QUICK, TAP_SLOT] : QUICK).filter(free), kept = wishes.slice(0, slots.length);
    for (const own of ["zoom", "hide", "open"]) {
      if (!kept.includes(own)) continue;
      const slot = slots.shift(); s.keys[slot] = own;
      out += own === "zoom" ? ZOOM_KEY[slot] + FAR_STEP[zoomLevel(cfg) - 1] : (own === "hide" ? HIDE_KEY : OPEN_KEY)[slot];
    }
    return out;
  }
  const slots = QUICK.filter(free);
  if (zoomable && slots.length) { const slot = slots.shift(); s.keys[slot] = "zoom"; out += ZOOM_KEY[slot] + FAR_STEP[zoomLevel(cfg) - 1]; }
  if (pins && slots.length) { const slot = slots.shift(); s.keys[slot] = "pin"; out += PIN_KEY[slot]; }
  return out;
}

const cfgGun = (player) => { const c = getCfg(player); return c.gunButton !== false && c.hudButton !== false && onTouch(player) !== false && !(c.giantMap || c.giantLayer != null); };
/** Reads one change of slot. Gives undefined for an ordinary one, or { button: "map", "gun", "nine", "me", "zoom", "hide", "open", "pin" or "show", from }: from is the slot the hand goes back to. */
export function readPress(player, was, now, item) {
  const s = of(player.id), empty = !item || item.typeId === MENU_ITEM;
  const own = s.keys[now];
  if (own && (empty || now === MENU_SLOT)) { s.n.quick++; return { button: own, from: was === MENU_SLOT || s.keys[was] ? s.hand : was }; }
  if (now === MAP_SLOT && empty && (s.gunOn || cfgGun(player) && gunState(player, was))) {          // what the hand came from decides, not what was drawn last: the map opened in place of the ability (his test, 2027-01-02)
    s.n.gun++; return { button: "gun", from: was === MENU_SLOT ? s.hand : was }; }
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
