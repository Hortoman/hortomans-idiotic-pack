// The buttons of the HUD and the menus behind them: nothing stays stuck, nobody is left without a way in. Only mock-tested.
import { readFileSync } from "node:fs";
import { world, system, ItemStack } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const MENU = await import("./scripts/menu.js"), HUD = await import("./scripts/hud.js"), CFG = await import("./scripts/config.js"), WH = await import("./scripts/wheel.js");
const IDIOT = await import("./scripts/idiot.js"), PD = await import("./scripts/pack_diag.js");
const HB = await import("./scripts/hud_buttons.js").catch(() => ({}));
const RP = process.env.QOL_RP, hud = JSON.parse(readFileSync(`${RP}/ui/hud_screen.json`, "utf8")), form = JSON.parse(readFileSync(`${RP}/ui/server_form.json`, "utf8"));
const ITEM = MENU.MENU_ITEM, tick = async (n = 1) => { for (let i = 0; i < n; i++) { system.currentTick++; system.__flush(); await new Promise((r) => setTimeout(r, 0)); } };
const land = new World(); land.base = (x, y) => y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air";
let serial = 0;
function player({ os = "Mobile", mode = "survival", cfg = {} } = {}) {
  const p = mkPlayer("b" + ++serial, land, 0.5, 0.5), bag = new Array(36).fill(undefined);
  p.location = { x: 0.5, y: 65, z: 0.5 }; p.bag = bag; p.slot = 0; p.sent = []; p.bars = [];
  p.clientSystemInfo = os ? { platformType: os } : undefined; p.getGameMode = () => mode;
  Object.defineProperty(p, "selectedSlotIndex", { get() { return p.slot; }, set(v) { p.slot = v; } });
  const box = { size: 36, getItem: (i) => bag[i], setItem: (i, v) => { bag[i] = v; }, addItem: (v) => { const i = bag.findIndex((x) => !x); if (i >= 0) bag[i] = v; },
    swapItems: (a, b) => { [bag[a], bag[b]] = [bag[b], bag[a]]; }, moveItem: (a, b) => { bag[b] = bag[a]; bag[a] = undefined; } };
  p.getComponent = (k) => (k === "minecraft:inventory" ? { container: box } : k === "minecraft:riding" && p.mount ? { entityRidingOn: p.mount } : undefined);
  p.onScreenDisplay = { setTitle: (t, o) => p.sent.push({ t, s: o?.subtitle ?? "" }), setActionBar: (t) => p.bars.push(t) };
  Object.assign(CFG.getCfg(p), { mobHp: 0, ...cfg });
  return p;
}
// What the game does when a slot is chosen: the hand moves, then the event comes.
const choose = (p, n) => { const was = p.slot; if (was === n) return false; p.slot = n; return MENU.handleHotbarSlotSelect({ player: p, newSlotSelected: n, previousSlotSelected: was, itemStack: p.bag[n] }); };
const draw = (p, n = 1) => { for (let i = 0; i < n; i++) { system.currentTick++; HUD.hudTick(p, system.currentTick, [p]); } return p.sent.at(-1)?.s ?? ""; };
const fresh = () => { globalThis.__shown = []; globalThis.__answers = []; globalThis.__messages = []; globalThis.__messageAnswers = []; };
const busy = () => ({ canceled: true, cancelationReason: "UserBusy" });

// ---- S1: two taps while the chat is open give one menu, not one behind the other
{ const p = player(); fresh(); let open = true, seen = 0;
  const reply = () => { if (open) return busy(); seen++; return { canceled: true, cancelationReason: "UserClosed" }; };
  globalThis.__answers = new Array(40).fill(reply);
  MENU.openQuickWheel(p); await tick(2); MENU.openQuickWheel(p); await tick(1); MENU.openMenu(p); await tick(3); open = false; await tick(20);
  ok(seen === 1, `three menus asked for while the chat is open: one is shown when it closes (${seen})`);
  ok(HUD.getHudDiag(p.id).menuOpen === false, "and the HUD is back after it"); }

// ---- S2: standing on slot 9 with nothing in it, the button would be dead: the hand steps off it
{ const p = player(); fresh(); p.slot = 3; draw(p, 5); p.slot = 8; draw(p, 40);
  ok(p.slot === 3, `resting on an empty slot 9: the hand goes back to the slot before (${p.slot})`);
  const q = player(); q.bag[8] = { typeId: "minecraft:diamond_sword" }; q.slot = 8; draw(q, 40);
  ok(q.slot === 8, "a sword held in slot 9 stays in the hand");
  const r = player({ cfg: { hudButton: false } }); r.slot = 8; draw(r, 40);
  ok(r.slot === 8, "with the HUD button off nothing moves the hand"); }

// ---- S3: the wheel can be opened again as soon as it is closed
{ const p = player(); fresh(); system.currentTick += 40; choose(p, 8); await tick(4); const first = globalThis.__shown.length; choose(p, 8); await tick(1);
  ok(first === 1 && globalThis.__shown.length === 2, `closed and pressed again 4 ticks later: it opens (${first}, ${globalThis.__shown.length})`); }

// ---- S4: the yes/no box asks again when the game was busy
{ const p = player(); fresh(); let n = 0; globalThis.__messageAnswers = [() => { n++; return busy(); }, () => { n++; return { canceled: false, selection: 0 }; }];
  const SP = await import("./scripts/spawns.js"), was = SP.getSpawnCfg().enabled;
  const eco = (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => /Master Spawns/.test(b)) });
  globalThis.__answers = [(f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.startsWith("§t") && /World/.test(b)) }), (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => /Ecosystem/.test(b)) }), eco];
  MENU.openMenu(p); await tick(30);
  ok(n === 2 && SP.getSpawnCfg().enabled === !was, `refused once, asked again, and the change is done (${n})`); }

// ---- S5: one truth about "a menu is open", and it cannot last
{ const p = player(); fresh(); globalThis.__answers = [() => new Promise(() => {})]; MENU.openQuickWheel(p); HUD.setMenuOpen(p.id, false);
  fresh(); globalThis.__answers = [() => new Promise(() => {})]; MENU.openMenu(p);
  ok(HUD.getHudDiag(p.id).menuOpen === true, "a menu opened after diagnostics cleared the flag still counts as open");
  system.currentTick += 60; p.slot = 0; choose(p, 5); draw(p);
  ok(HUD.getHudDiag(p.id).menuOpen === false && p.sent.at(-1).t.startsWith("qolmap"), "choosing another slot proves that no menu is open: the HUD comes back"); }

// ---- S6: slot 9 taken by something else: said once
{ const p = player(); p.bag[8] = { typeId: "minecraft:torch" }; draw(p, 200);
  ok(p.msgs.filter((m) => /slot 9/i.test(m)).length === 1 && !p.sent.at(-1).s.includes("§d§1"), `the button cannot show: one line says why (${p.msgs.length})`); }

// ---- the main button is the one proved on Android: only its place and picture may change
{ const b = hud.qol_hud_btn, { size, offset, controls, bindings, ...rest } = b;
  ok(JSON.stringify(rest) === JSON.stringify({ type: "button", layer: 58, anchor_from: "top_middle", anchor_to: "top_middle", focus_enabled: false, default_focus_precedence: 10, always_handle_pointer: true, consume_event: true,
    prevent_touch_input: true, default_control: "def", hover_control: "hvr", pressed_control: "prs", button_mappings: [{ from_button_id: "button.menu_select", to_button_id: "button.slot_9", mapping_type: "pressed", consume_event: true }] }),
  "the main button keeps the mapping and touch settings proved on Android");
  const [w, h] = size, [x, y] = offset;
  ok(w >= 18 && h >= 18 && x - w / 2 >= 28.5 && x < 45 && y >= 0 && y <= 2, `it stands in line with Android's three, touching none (${size} at ${offset})`); }

// ---- one key for each button: slot 8 is the map, slot 9 the wheel. A phone sends only the first key of a press
const titles = () => globalThis.__shown.map((f) => f.title);
const TORCH = { typeId: "minecraft:torch" };
{ const p = player(); fresh(); p.slot = 2; const s = draw(p, 3); system.currentTick += 40; draw(p);
  ok(s.includes("§r§d§1") && s.includes("§r§d§4") && !/§d§[23567]/.test(s), "slots 8 and 9 empty: the wheel's button and the map's, each with its own key");
  choose(p, 7); await tick(2);
  ok(titles().length === 1 && /map/i.test(titles()[0]) && !/Wheel/.test(titles()[0]) && p.slot === 2, `one key, slot 8: the Map page opens and the hand is back (${titles()}, ${p.slot})`);
  fresh(); system.currentTick += 40; draw(p); choose(p, 8); await tick(2); ok(/Quick Wheel/.test(titles()[0]) && p.slot === 2, "slot 9: the wheel"); }
{ const p = player(); fresh(); p.slot = 2; p.bag[7] = TORCH; const s = draw(p, 3); system.currentTick += 40; draw(p); const r = choose(p, 7); await tick(2);
  ok(/§d§5/.test(s) && !/§d§4/.test(s) && !r && !titles().length && p.slot === 7, "a torch in slot 8 stays a torch: the map button presses slot 9 instead");
  p.bag[8] = TORCH; ok(!/§d§[145]/.test(draw(p, 3)), "both slots in use: no button that would do nothing"); }
{ const p = player(); fresh(); p.slot = 2; p.bag[8] = TORCH; const s = draw(p, 3); system.currentTick += 40; draw(p); choose(p, 7); await tick(2);
  ok(/§d§4/.test(s) && !/§d§1/.test(s) && /map/i.test(titles()[0] ?? ""), "only slot 9 in use: the map button works on its own"); }
{ const p = player(); p.slot = 3; draw(p, 5); p.slot = 7; draw(p, 40); ok(p.slot === 3, `resting on an empty slot 8: the hand steps off it, or the button would be dead (${p.slot})`);
  const q = player({ cfg: { minimap: false } }); q.slot = 3; draw(q, 5); q.slot = 7; draw(q, 40); fresh(); choose(q, 5); choose(q, 7); await tick(2);
  ok(q.slot === 7 && !titles().length, "no map button on the screen: slot 8 is a slot like any other"); }
{ const p = player({ os: "Desktop" }); fresh(); p.slot = 6; draw(p, 3); system.currentTick += 40; draw(p); choose(p, 7); await tick(2); ok(!titles().length && p.slot === 7, "a mouse wheel passes over slot 8 and nothing opens"); }
{ const p = player({ cfg: { mapButton: false } }); const s = draw(p, 2); CFG.getCfg(p).mapButton = false; const t = draw(p, 2);
  ok(/§d§4/.test(s) && !/§d§[45]/.test(t), "switched off while it was dead: back on once; switched off after that, it stays off"); }
{ const p = player(); fresh(); CFG.getCfg(p).giantMap = true; p.slot = 2; const s = draw(p, 2); ok(/§d§4/.test(s), "Full Map open: its options button shows");
  system.currentTick += 40; draw(p); choose(p, 7); await tick(2); ok(/map/i.test(titles()[0] ?? "") && CFG.getCfg(p).giantMap, "it opens the Map page and leaves the Full Map as it was");
  p.bag[7] = TORCH; ok(!/§d§[45]/.test(draw(p, 2)), "with slot 8 in use it hides: slot 9 would close the map"); }
{ const p = player(); fresh(); p.mount = { typeId: "qol:solifuge", id: "m", location: p.location, dimension: land, nameTag: "", hasTag: () => false, getProperty: () => 2, getComponent: (k) => (k === "minecraft:is_tamed" ? {} : undefined) };
  globalThis.__answers = [(f) => ({ canceled: false, selection: f.buttons.findIndex((b) => /Your Mount/.test(b)) })]; system.currentTick += 40; draw(p, 12); MENU.openQuickWheel(p); await tick(6);
  ok(/solifuge/.test(titles()[1] ?? ""), `riding, the wheel leads to the mount's own (${titles()})`); }

// ---- the compass switch, and the map button with it
{ const p = player(); const on = draw(p, 2); CFG.getCfg(p).mapCompass = false; const off = draw(p, 2);
  ok(/§r§c§[0-9a-f]/.test(on) && /§d§c/.test(on) && !/§r§c§[0-9a-f]/.test(off) && !/§d§c/.test(off) && /§d§4/.test(off), "compass switched off: its token goes, the map button stays with a map sign"); }

// ---- the meter
{ const line = (score, o) => { const p = player(o); p.setDynamicProperty("qol:idiot", score); return IDIOT.meterBar(p, 100); };
  ok((line(0).match(/█/g) ?? []).length === 10 && !line(0).includes("\n"), `at 0 points the meter is there, one line of ten cells (${line(0)})`);
  ok(/§c█{4}§8█{6}/.test(line(100)), `at 100 points four cells are lit (${line(100)})`);
  ok(/Creative/.test(line(100, { mode: "creative" })) && line(5, { cfg: { idiotMeter: false } }) === "", "in Creative it says that it rests; switched off it is gone");
  const bad = []; for (let s = 0; s <= 254; s++) if (/§.§/.test(line(s))) bad.push(s);
  ok(!bad.length, "no score puts two colour codes in a row (they are commands for the HUD)");
  const p = player(), bar = draw(p, 3).split("§r§")[0]; ok(!/§.§/.test(bar) && /Idiot/.test(bar), "nor does the whole readout"); }

// ---- the Pack Menu item
const has = (p) => p.bag.some((i) => i?.typeId === ITEM), settle = HB.settleMenuItem;
{ const p = player(); settle(p); ok(!has(p) && p.msgs.length === 1 && /button at the top/.test(p.msgs[0]), "new on a phone: no item, one line that says where the button is");
  settle(p); ok(p.msgs.length === 1, "said once"); }
{ const p = player(); p.setDynamicProperty("qol:got_menu", true); p.bag[8] = { typeId: ITEM }; p.bag[20] = { typeId: "minecraft:dirt" }; settle(p);
  ok(!has(p) && p.bag[20] && p.msgs.length === 1, "had it on a phone: taken once, nothing else touched"); p.bag[3] = { typeId: ITEM }; settle(p); ok(has(p), "one made or given later stays"); }
{ const p = player(); p.setDynamicProperty("qol:got_menu", true); p.bag[8] = { typeId: "minecraft:torch" }; p.bag[2] = { typeId: ITEM }; settle(p); ok(has(p), "slot 9 taken: the button cannot show, so the item is not taken"); }
for (const os of ["Desktop", "Console", null]) { const p = player({ os }); settle(p); ok(has(p), `${os ?? "unknown device"}: the item is given, as before`); }
{ const p = player({ cfg: { hudButton: false } }); settle(p, true); ok(has(p), "HUD button switched off on a phone: the item comes back");
  const q = player({ cfg: { hudButton: false, menuItem: false } }); settle(q, true); ok(has(q), "both switched off on a phone: the item comes back all the same"); }

// ---- T52: a gun in the hand, its ability on a button
{ const p = player({ cfg: { minimap: true } }), G = await import("./scripts/lasergun.js"); fresh(); p.isSneaking = false; Object.assign(p, { getEntitiesFromViewDirection: () => [], getHeadLocation: () => ({ x: 0.5, y: 66.6, z: 0.5 }), getViewDirection: () => ({ x: 1, y: 0, z: 0 }), startItemCooldown() {}, spawnParticle() {}, playSound() {}, runCommand() {} }); p.bag[2] = { typeId: "qol:laser_gun_iron" }; p.slot = 0; let s = draw(p, 3); ok(/§d§4/.test(s) && !/§d§6/.test(s), "no gun in the hand: the map button, as ever");
  p.slot = 2; s = draw(p, 3); ok(/§d§6/.test(s) && /§d§g/.test(s) && !/§d§4/.test(s) && /§d§5/.test(s), "a gun: its button with a golden sign, and the map moves into the wheel");
  p.bag[3] = { typeId: "qol:tantalum_nugget", amount: 9 }; system.currentTick += 40; choose(p, 7); ok(p.slot === 2 && G.gunInHand(p).ready === false, `pressed: the ability is used and the gun is back in the hand (${p.slot})`);
  { const M0 = HB.readPress, back = p.slot; draw(p, 3); p.slot = 7; const mid = draw(p, 2); ok(/§d§6/.test(mid) && !/§d§4/.test(mid), "drawn while the hand is on slot 8: still the gun's button, not the map's"); ok(M0(p, 2, 7, undefined)?.button === "gun", "and the press is the gun's"); const q = player({ cfg: { minimap: true } }); q.bag[2] = { typeId: "qol:laser_gun_iron" }; ok(M0(q, 2, 7, undefined)?.button === "gun", "also when nothing was drawn before: where the hand came from decides"); p.slot = back; draw(p, 3); } s = draw(p, 3); ok(/§d§6/.test(s) && /§d§m/.test(s) && !/§d§g/.test(s), "and the sign goes dark");
  p.bag[7] = { typeId: "minecraft:torch" }; ok(!/§d§6/.test(draw(p, 3)), "slot 8 in use: no gun button"); choose(p, 7); ok(p.slot === 7, "and the torch can be taken"); p.bag[7] = undefined; p.slot = 2; CFG.getCfg(p).gunButton = false; ok(/§d§4/.test(draw(p, 3)), "switched off: the map button is back"); }
// ---- every button of the HUD
{ const C = HB.CODES, bad = [], KEY = { [C.map]: 8, [C.mapByNine]: 9, ...Object.fromEntries(HB.GUN_AT.map((c) => [c, 8])) }; let n = 0;
  for (const [name, b] of Object.entries(hud)) if (b?.type === "button") {
    const keys = b.button_mappings.map((m) => m.to_button_id), code = /_(\d)$/.exec(name)?.[1]; n++;
    const own = /^qol_(?:mini|fullmap)_(zoom|hide|open|show|me|pin)(?:_btn)?_k?(\d)$/.exec(name), map = /^qol_map_btn_k(\d)$/.exec(name)?.[1];
    if (own) { const tok = HB.codeToken({ zoom: HB.ZOOM_KEY, hide: HB.HIDE_KEY, open: HB.OPEN_KEY, show: HB.SHOW_KEY, me: HB.ME_KEY, pin: HB.PIN_KEY }[own[1]][own[2] - 1]).slice(2); if (keys.join() !== `button.slot_${own[2]}` || !b.prevent_touch_input || !JSON.stringify(b.bindings).includes(tok)) bad.push(name); continue; }
    if (map) { if (keys.join() !== `button.slot_${map}` || !b.prevent_touch_input || !JSON.stringify(b.bindings).includes("§d§" + { 8: C.map, 9: C.mapByNine }[map])) bad.push(name); continue; }
    if (keys.length !== 1 || !b.prevent_touch_input || b.consume_event !== true || b.button_mappings[0].consume_event !== true) bad.push(name);
    if (keys[0] !== `button.slot_${KEY[code] ?? 9}` || code && !JSON.stringify(b.bindings).includes("§d§" + code)) bad.push(name);
  }
  ok(!bad.length && n === 24, `the ${n} buttons press one key each, the one hud_buttons.js reads (${bad})`);
  const art = JSON.stringify(hud).match(/textures\/ui\/qol_(btn|sign)_\w+/g), { existsSync } = await import("node:fs");
  ok(art.every((t) => existsSync(`${RP}/${t}.png`)), "every picture of theirs exists"); }

// ---- the map's own buttons: zoom and hide beside the minimap, and one that brings it back
const last = (p) => p.sent.at(-1), press = async (p, slot) => { system.currentTick += 40; draw(p); choose(p, slot); draw(p, 3); await tick(1); };
{ const p = player({ cfg: { mapView: 1, mapZoom: 1 } }), c = CFG.getCfg(p); fresh(); p.slot = 2; let s = draw(p, 20);
  ok(/§d§1/.test(s) && /§d§4/.test(s) && /§e§3/.test(s) && /§e§6/.test(s) && /§b§a/.test(s), "slots 6 to 9 empty: wheel, map, zoom (one step lit) and hide");
  await press(p, 6); ok(c.mapZoom === 2 && p.slot === 2 && /§b§b/.test(last(p).s) && !titles().length, `zoom: one tap, no menu, two steps lit, the hand is back (${c.mapZoom}, ${p.slot})`);
  for (let i = 0; i < 3; i++) await press(p, 6); ok(c.mapZoom === 5 && /§b§e/.test(last(p).s), "three more: Far, all five lit"); await press(p, 6); ok(c.mapZoom === 1, "and round to Close");
  await press(p, 5); ok(c.minimap === false && last(p).t === "qolmapOFFTR" && /§e§7/.test(last(p).s) && !/§e§[3-6]/.test(last(p).s) && !/§d§4/.test(last(p).s), `hide: the map is gone and one button stays in its corner (${last(p).t})`);
  await press(p, 7); ok(c.minimap === true && last(p).t.startsWith("qolmapTR") && p.slot === 2 && !titles().length, "one tap brings it back"); }
{ const p = player({ cfg: { mapView: 1 } }), c = CFG.getCfg(p); fresh(); p.slot = 2; p.bag[6] = TORCH; let s = draw(p, 20);
  ok(/§e§4/.test(s) && !/§e§[356]/.test(s), "slot 7 in use: the zoom takes slot 6, and hide waits in the wheel"); const r = choose(p, 6); ok(!r && p.slot === 6 && c.mapZoom === 1, "the torch in slot 7 can be taken");
  p.slot = 2; p.bag[5] = TORCH; s = draw(p, 5); ok(!/§e§[3-9]/.test(s) && /§d§1/.test(s) && /§d§4/.test(s), "both in use: wheel and map as before, and no slot is taken from him");
  p.bag[7] = TORCH; c.minimap = false; c.mapTucked = true; s = draw(p, 5); ok(last(p).t === "qolmapOFF" && /§d§1/.test(s), "hidden with 6, 7 and 8 in use: the wheel brings it back"); }
{ const p = player({ cfg: { mapView: 1 } }); p.slot = 6; const s = draw(p, 30); ok(p.slot === 6 && !/§e§3/.test(s) && /§e§4/.test(s), "his empty hand resting on slot 7 stays there, and the zoom goes to slot 6"); }
{ const p = player({ cfg: { minimap: false } }); ok(!/§e§[3-9]/.test(draw(p, 20)) && last(p).t === "qolmapOFF", "a map switched off by a preset leaves the screen bare"); }
{ ok(!/§e§[3-9]/.test(draw(player({ os: "Win10", cfg: { mapView: 1 } }), 20)), "a keyboard keeps its keys 6 and 7"); ok(!/§e§[3-9]/.test(draw(player({ cfg: { mapView: 1, mapQuick: false } }), 20)), "the setting switches them off");
  const s = draw(player({ cfg: { mapView: 2 } }), 20); ok(!/§b§[a-e]/.test(s) && /§e§5/.test(s), "the cave view has one zoom: no zoom button, hide stays"); }
{ const p = player({ cfg: { mapView: 1, giantMap: true, mapZoom: 3 } }), c = CFG.getCfg(p); fresh(); p.slot = 2; const s = draw(p, 20); ok(/§e§3/.test(s) && /§b§c/.test(s) && !/§e§[56]/.test(s), "the Full Map has the zoom too, and no hide"); await press(p, 6); ok(c.giantMap && c.mapZoom === 4, "tapping it zooms and does not close the map"); }

// ---- a tap on the map itself opens the Full Map
{ const at = (cfg = {}, used = []) => { const p = player({ cfg: { mapView: 1, minimap: true, ...cfg } }); p.turn = { x: 10, y: 30 }; p.getRotation = () => ({ ...p.turn }); for (const k of used) p.bag[k] = TORCH; p.slot = 2; return p; };
  const shows = (s) => [["open7", /§b§f/], ["open6", /§b§g/], ["open5", /§b§h/], ["zoom7", /§e§3/], ["zoom6", /§e§4/], ["hide7", /§e§5/], ["hide6", /§e§6/]].filter(([, r]) => r.test(s)).map(([n]) => n).join(" ");
  const tap = async (p, slot, mid = () => {}) => { system.currentTick += 40; draw(p, 8); const back = p.slot; choose(p, slot); mid(); await tick(6); return back === p.slot && !!CFG.getCfg(p).giantMap; };
  let p = at(); fresh(); ok(shows(draw(p, 20)) === "open5 zoom7 hide6", `slots 5 to 9 empty: zoom and hide keep their slots, the map has slot 5 (${shows(draw(p, 1))})`);
  ok(await tap(p, 4) && !titles().length, "one tap: the Full Map, no menu, and the hand is back"); system.currentTick += 40; draw(p, 5); ok(!/§b§[fgh]/.test(last(p).s), "on the Full Map the field is gone"); choose(p, 8); ok(!CFG.getCfg(p).giantMap, "and the × closes it as before");
  const bad = []; for (const [used, want] of [[[4], "open6 zoom7"], [[5], "open5 zoom7"], [[6], "open5 zoom6"], [[4, 5], "open7"], [[4, 6], "open6"], [[5, 6], "open5"], [[4, 5, 6], ""]]) { const q = at({}, used), got = shows(draw(q, 20)); if (got !== want || !/§d§4/.test(last(q).s)) bad.push(`${used.map((k) => k + 1)}: ${got}`); }
  ok(!bad.length, `fewer empty slots: hide goes first, then the zoom, then the map, and the compass is always there (${bad})`);
  ok(shows(draw(at({ mapView: 2 }), 20)) === "open6 hide7", "the cave view has no zoom: hide and the map"); ok(shows(draw(at({ mapTap: false }), 20)) === "zoom7 hide6", "switched off: as it was before"); ok(shows(draw(at({ mapCorner: 2 }), 20)) === "zoom7 hide6", "at the lower left the stick keeps its place: no tap there"); ok(shows(draw(at({ mapQuick: false }), 20)) === "open7", "zoom and hide switched off: the map keeps its tap");
  p = at(); draw(p, 20); p.bag[4] = TORCH; const r = choose(p, 4); ok(!r && p.slot === 4, "the torch in slot 5 can be taken");
  p = at(); ok(!(await tap(p, 4, () => { p.turn.y += 9; })), "the view turns just after the press: a thumb that looks round, no map"); ok(await tap(p, 4, () => { p.turn.y += 2; }), "a finger that trembles still opens it");
  p = at(); system.currentTick += 40; draw(p, 8); for (let i = 0; i < 4; i++) { p.turn.y += 4; draw(p, 1); } choose(p, 4); await tick(6); ok(!CFG.getCfg(p).giantMap, "the view was turning just before it: no map either");
  p = at(); p.turn.y = 179; ok(await tap(p, 4, () => { p.turn.y = -179; }), "over the seam of the circle two degrees are two degrees"); }

// ---- places: nothing lies over anything else (HUD units, a phone of 571 x 256)
const box = (cx, cy, [w, h]) => [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], hit = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
{ const W = 571, H = 256, bad = [], android = [W / 2 - 28.6, 1, W / 2 + 28.6, 19.5], hotbar = [W / 2 - 91, H - 40, W / 2 + 91, H];
  const top = ["qol_hud_btn"].map((n) => { const b = hud[n], x = W / 2 + b.offset[0]; return [x - 9, b.offset[1], x + 9, b.offset[1] + 18]; });
  const from = (b, [x, y]) => [x + (/right/.test(b.anchor_from) ? W - b.size[0] : 0) + b.offset[0] + b.size[0] / 2, y + (/bottom/.test(b.anchor_from) ? H - b.size[1] : 0) + b.offset[1] + b.size[1] / 2];
  const maps = Object.entries(hud).filter(([n]) => /^qol_mini_signs_/.test(n)).map(([n, b]) => [n, box(...from(b, Object.values(b.controls.find((c) => Object.keys(c)[0].startsWith("map_8@")))[0].offset), hud.qol_map_btn_k8.size)]);
  const right = [W - 135, 86, W, H], left = [0, 100, 135, H], guns = HB.GUN_AT.map((c) => { const b = hud["qol_gun_btn_" + c]; return ["gun " + c, box(W / 2 + b.offset[0], (b.anchor_from === "center" ? H / 2 : 0) + b.offset[1], b.size)]; });     // the game's own touch buttons: action, jump, sneak; the stick
  for (const [n, g] of guns) { for (const o of [...top, android, hotbar, right, left]) if (hit(g, o)) bad.push(n); if (g[1] < 0 || g[3] > H) bad.push(n + " outside"); }
  for (const t of top) if (hit(t, android)) bad.push("top/android");
  for (const [n, m] of maps) { for (const o of [...top, android, hotbar]) if (hit(m, o)) bad.push(n); if (m[0] < 0 || m[1] < 0 || m[2] > W || m[3] > H) bad.push(n + " outside"); }
  ok(!bad.length && maps.length === 36, `the buttons are clear of Android's, of the hotbar and of each other in every corner and size (${bad})`); }
// ---- the wheel: ten places and a hub on one set of lines, with the same air between all of them (QoL_BP/make_wheel.py writes them)
{ const part = (o, k) => o.controls.find((c) => Object.keys(c)[0].split("@")[0] === k), at = (o, k) => Object.values(part(o, k))[0], D = form.qol_wheel_dialog, bad = [], edges = (m) => box(...m.offset, m.size);
  const ids = [...Array(WH.MAX_SLOTS).keys(), "h"], M = ids.map((i) => at(D, `qol_wheel_mount_${i}`)), head = at(D, "wheel_head"), same = (what, ...v) => { if (new Set(v).size > 1) bad.push(`${what} ${v}`); };
  M.forEach((m, k) => { const i = ids[k], c = form[`qol_wheel_content_${i}`], item = form[`qol_wheel_item_${i}`]; if (!c || !item || JSON.stringify(item.size) !== JSON.stringify(m.size) || !JSON.stringify(item).includes(`§w${i}'`)) bad.push(`item ${i}`);
    if (hit(edges(m), edges(head)) || (i !== "h" && M.some((o, j) => j < k && hit(edges(m), edges(o))))) bad.push(`${i} over another`);
    if (!at(c, "slot_down").ignored.includes("$pressed_state")) bad.push(`no pressed look ${i}`); if (i === "h") return;
    if (!JSON.stringify(at(c, "slot_lit").bindings).includes("§aON")) bad.push(`no lit look ${i}`);
    const ic = at(c, "slot_icon"), lb = at(c, "slot_label"); if (i % 3 || i > 5 ? ic.offset[1] + ic.size[1] > m.size[1] / 2 + lb.offset[1] - lb.font_scale_factor * 10 : ic.offset[0] + ic.size[0] > (m.size[0] - lb.size[0]) / 2) bad.push(`picture over words ${i}`); });
  const [n, ne, se, so, sw, nw, a, b, c, d, hub] = M.map(edges), h = edges(head);
  same("left", nw[0], sw[0], h[0]); same("right", ne[2], se[2], h[2]); same("poles", n[0], so[0], a[0], c[0]); same("poles right", n[2], so[2], b[2], d[2]); same("rows", ne[1], nw[1], a[1], b[1]); same("second row", se[3], sw[3], c[3], d[3]);
  same("gaps", a[1] - n[3], so[1] - c[3], ne[0] - b[2], a[0] - nw[2], se[1] - ne[3], b[0] - a[2], c[1] - a[3]); same("hub across", (hub[0] + hub[2]) / 2, (a[2] + b[0]) / 2); same("hub down", (hub[1] + hub[3]) / 2, (a[3] + c[1]) / 2);
  if (a[1] - n[3] < 8 || hub[2] - hub[0] < 28) bad.push("too tight for a finger");
  if (so[3] - h[1] !== D.size[1] || h[2] - h[0] !== D.size[0] || D.size[0] > 340 || D.size[1] > 232) bad.push(`outside ${D.size}`);
  const art = new Set(JSON.stringify([D, ...ids.map((i) => form[`qol_wheel_content_${i}`]), form.qol_wheel_close_content]).match(/textures\/ui\/[\w/]+/g)), { existsSync } = await import("node:fs");
  for (const t of art) if (!existsSync(`${RP}/${t}.png`)) bad.push(t);
  ok(!bad.length, `the wheel: edges in line, equal gaps, the hub in the very middle, every key with its lit and pressed look (${bad})`); }

// ---- every wheel in every state: no empty place, nothing twice, a way out in the same place, and words that fit with the game's own letters
{ (await import("./scripts/zoo_guide.js")).usePlan((await import("./scripts/zoo.js")).planIn);
  const W = (t) => [...t.replace(/§./g, "")].reduce((n, c) => n + ("i.,:;|!'".includes(c) ? 2 : c === "l" ? 3 : " tI[]".includes(c) ? 4 : "fk".includes(c) ? 5 : 6), 0), bad = [], word = (b) => b.replace(/^§w.§r/, "").split("\n")[0].replace(/ ?§aON/, "");
  const room = (i) => Object.values(form[`qol_wheel_content_${i}`].controls.find((c) => c.slot_label))[0], seen = {}; let n = 0;
  for (const cfg of [{ mapView: 0 }, { mapView: 1, mapProjection: 1, mapCorner: 3, menuItem: true }, { mapView: 2, mapCorner: 2, mapSize: 1, mobHp: 0 }, { minimap: false, giantMap: true, treeCap: false, mobHp: 1, profile: "clean" }]) for (const dim of [undefined, "qol:zoo", "qol:mars", "minecraft:nether"]) for (const door of ["", "World & Cheats", "Map Options", "Gear & Tools", ...(dim === "qol:zoo" ? ["Zoo Map"] : [])]) {
    const p = player({ cfg: { minimap: true, ...cfg } }), shut = () => ({ canceled: true, cancelationReason: "UserClosed" }); if (dim) p.dimension = Object.assign(Object.create(p.dimension), { id: dim });
    fresh(); globalThis.__answers = [...(door ? [(f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.includes(door)) })] : []), shut]; MENU.openQuickWheel(p); await tick(8);
    const f = globalThis.__shown.at(-1), name = `${door || "root"} ${dim ?? ""} ${JSON.stringify(cfg)}`; n++;
    if (f.title.replace(/§./g, "") !== (door ? `Quick Wheel > ${door}` : "Quick Wheel")) bad.push(`title ${f.title}`);
    if (f.buttons.map((b) => b[2]).join("") !== "0123456789h" || !new RegExp(door ? "Back$" : "Close$").test(f.buttons[10])) bad.push(`places ${name}`);
    if (new Set(f.buttons.map(word)).size !== 11 || new Set(f.icons).size !== 11) bad.push(`twice in ${name}: ${f.buttons.map(word)}`);
    if (f.body.includes("\n") || W(f.body) * 0.75 > 262 || W(f.title) > 262) bad.push(f.body);
    for (const b of f.buttons.slice(0, 10)) { const L = room(b[2]), lines = b.slice(5).split("\n"); if (lines.length > 2 || lines.some((l) => W(l) * L.font_scale_factor > L.size[0])) bad.push(b); if (/^§w\d§r\d/.test(b)) bad.push(`digit first ${b}`); (seen[word(b)] ??= new Set()).add(door || "root"); } }
  const twice = Object.entries(seen).filter(([k, v]) => v.size > 1 && !["Minimap", "Full Map", "Close Map", "More"].includes(k)).map(([k]) => k);
  ok(!bad.length && n === 68, `${n} wheels: ten things to do in each and none empty or cut (${bad.slice(0, 4)})`);
  ok(!twice.length, `no thing is in two wheels, but the map's two (${twice})`); }

// ---- the keys in the middle of the wheel stay in it
{ const p = player(), cfg = CFG.getCfg(p); fresh(); cfg.minimap = true; const nv = !!cfg.nightVision;
  globalThis.__answers = [() => ({ canceled: false, selection: 6 }), () => ({ canceled: false, selection: 7 }), () => ({ canceled: true, cancelationReason: "UserClosed" })];
  MENU.openQuickWheel(p); await tick(8);
  ok(cfg.minimap === false && !!cfg.nightVision === !nv && globalThis.__shown.length === 3 && /Minimap\n§aON/.test(globalThis.__shown[0].buttons[6]) && /Minimap\n§cOFF/.test(globalThis.__shown[1].buttons[6]), "Minimap and Night switch from the middle, and the wheel stays open"); }
{ const p = player(), cfg = CFG.getCfg(p), pick = (w) => (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.includes(w)) }), shut = () => ({ canceled: true, cancelationReason: "UserClosed" }); fresh(); Object.assign(cfg, { autoTool: true, veinMiner: false, mobHp: 2, fillMode: true });
  globalThis.__answers = [pick("Gear"), pick("Auto tool"), pick("Veins"), pick("Health"), pick("Area"), pick("Back"), pick("Close")]; MENU.openQuickWheel(p); await tick(30);
  ok(!cfg.autoTool && cfg.veinMiner && cfg.mobHp === 0 && !cfg.fillMode && globalThis.__shown.length === 7 && /Quick Wheel$/.test(titles().at(-1)) && !HUD.getHudDiag(p.id).menuOpen, `Gear & Tools switches four things without leaving; the hub goes back, then closes (${titles().length})`); }

// ---- the diagnosis tells which presses the game sends
{ const p = player(); ok(/ key=0,0,0 /.test(PD.packQrPayload(p, 0) + " "), "no press yet"); fresh(); choose(p, 8); await tick(2);
  ok(/ key=1,0,0 /.test(PD.packQrPayload(p, 0) + " "), `one press of slot 9 is counted (${/key=\S+/.exec(PD.packQrPayload(p, 0))})`); }

// ---- the wheel leads to the legend and back, and nothing counts as open after it
{ const p = player(), pick = (w) => (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.includes(w)) }), shut = () => ({ canceled: true, cancelationReason: "UserClosed" });
  fresh(); globalThis.__answers = [pick("Map Options"), pick("Legend"), pick("Back"), shut]; MENU.openQuickWheel(p); await tick(30);
  const t = titles(); ok(/Legend/.test(t[2] ?? "") && /Quick Wheel/.test(t[3] ?? "") && t.length === 4 && !HUD.getHudDiag(p.id).menuOpen, `wheel, map options, legend, Back: the wheel again, and closed is closed (${t})`);
  fresh(); globalThis.__answers = [pick("Map Options"), pick("Legend"), shut, shut]; MENU.openQuickWheel(p); await tick(30);
  ok(/Legend/.test(titles()[2] ?? "") && globalThis.__shown.length === 4 && !HUD.getHudDiag(p.id).menuOpen, `legend closed with its cross: same (${titles()})`); }
