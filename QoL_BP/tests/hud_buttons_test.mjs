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

// ---- the pair of keys: K, then 9, in one press
const press = (p, codes) => { let r; for (const n of codes) r = choose(p, n); return r; };
const titles = () => globalThis.__shown.map((f) => f.title);
{ const p = player(); fresh(); p.slot = 2; draw(p, 3); system.currentTick += 40; const s0 = draw(p);
  ok(s0.includes("§r§d§1") && s0.includes("§r§d§4") && !/§d§[2367]/.test(s0), "at first: the proved main button and the map button, nothing else");
  press(p, [4, 8]); await tick(2);
  ok(titles().length === 1 && /map/i.test(titles()[0]) && p.slot === 2, `map button: the Map page opens and the hand is back on its slot (${titles()}, ${p.slot})`);
  ok(HB.pressCounts(p.id).pair === 1 && p.getDynamicProperty("qol:hud_pairs") === true, "the pair is counted and remembered");
  p.bag[8] = { typeId: "minecraft:torch" }; system.currentTick += 20; const s1 = draw(p, 3);
  ok(/§d§3/.test(s1) && /§d§4/.test(s1) && !s1.includes("§d§1"), "once proved, a torch in slot 9 no longer hides the buttons");
  fresh(); press(p, [3, 8]); await tick(2);
  ok(/Quick Wheel/.test(titles()[0]) && p.slot === 2 && p.bag[8].typeId === "minecraft:torch", "and the main button opens the wheel past the torch"); }
{ const p = player(); fresh(); p.slot = 4; draw(p, 2); ok(/§d§5/.test(draw(p)) && !/§d§4/.test(draw(p)), "the key never is the slot in the hand");
  system.currentTick += 40; press(p, [8]); await tick(2);
  ok(/Quick Wheel/.test(titles()[0]) && p.slot === 4 && HB.pressCounts(p.id).nine === 1, "only the 9 arrives: the wheel opens, counted apart"); }
const swap = (p, times) => { p.slot = 0; draw(p, 2); for (let i = 0; i < times; i++) { system.currentTick += 10; choose(p, 4 + (i % 2)); } return p.msgs.filter((m) => /map button/i.test(m)).length; };
{ const p = player(); fresh(); const told = swap(p, 4), shows = /§d§[45]/.test(draw(p, 2)), again = swap(p, 12);
  ok(CFG.getCfg(p).mapButton !== false && shows, "two blocks swapped by hand in slots 5 and 6 look like a button that sends only the K: the map button is never switched off for it");
  ok(told === 1 && again === 1 && HB.pressCounts(p.id).lone >= 4, `on a phone one line says where to switch it off, once (${told}, ${again})`);
  const pc = player({ os: "Desktop" }), none = player({ cfg: { minimap: false } }); ok(swap(pc, 8) === 0 && swap(none, 8) === 0, "and never with a keyboard, nor with no map button on the screen"); }
{ const p = player(); fresh(); system.currentTick += 40; choose(p, 4); system.currentTick += 5; choose(p, 8); await tick(2);
  ok(/Quick Wheel/.test(titles()[0]) && HB.pressCounts(p.id).pair === 0 && p.slot === 4, "slot 5 now and slot 9 later by hand is not the map button"); }
{ const p = player(); fresh(); p.setDynamicProperty("qol:hud_pairs", true); CFG.getCfg(p).giantMap = true; const s = draw(p, 2); ok(/§d§4/.test(s), "Full Map open and proved: its options button shows");
  system.currentTick += 40; press(p, [4, 8]); await tick(2); ok(/map/i.test(titles()[0] ?? "") && CFG.getCfg(p).giantMap, "it opens the Map page and leaves the Full Map as it was"); }
{ const p = player(); fresh(); p.setDynamicProperty("qol:hud_pairs", true); p.mount = { typeId: "qol:solifuge", id: "m", location: p.location, dimension: land, nameTag: "", hasTag: () => false, getProperty: () => 2, getComponent: (k) => (k === "minecraft:is_tamed" ? {} : undefined) };
  const s = draw(p, 12); ok(/§d§6/.test(s) && /§d§d/.test(s), "riding, once proved: the mount button shows");
  system.currentTick += 40; press(p, [1, 8]); await tick(2); ok(/solifuge/.test(titles()[0] ?? ""), `it opens the mount's wheel (${titles()})`);
  p.mount = undefined; ok(!/§d§[67]/.test(draw(p, 12)), "off the mount it goes"); }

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

// ---- every button of the HUD
{ const P = HB.PAIRS, C = HB.CODES, bad = []; let n = 0;
  for (const [name, b] of Object.entries(hud)) if (b?.type === "button") {
    const keys = b.button_mappings.map((m) => m.to_button_id), code = /_([2-7])$/.exec(name)?.[1];
    if (keys.at(-1) !== "button.slot_9" || !b.prevent_touch_input || b.consume_event !== true) bad.push(name);
    if (code) { n++; const [who, i] = Object.entries(C).filter(([, v]) => Array.isArray(v)).map(([k, v]) => [k, v.indexOf(code)]).find(([, k]) => k >= 0);
      if (keys[0] !== `button.slot_${P[who][i] + 1}` || keys.length !== 2 || b.button_mappings[0].consume_event !== undefined || !JSON.stringify(b.bindings).includes("§d§" + code)) bad.push(name); }
  }
  ok(!bad.length && n === 30, `the ${n} two-key buttons press what hud_buttons.js reads (${bad})`); 
  const art = JSON.stringify(hud).match(/textures\/ui\/qol_(btn|sign)_\w+/g), { existsSync } = await import("node:fs");
  ok(art.every((t) => existsSync(`${RP}/${t}.png`)), "every picture of theirs exists"); }

// ---- places: nothing lies over anything else (HUD units, a phone of 571 x 256)
const box = (cx, cy, [w, h]) => [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], hit = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
{ const W = 571, H = 256, bad = [], android = [W / 2 - 28.6, 1, W / 2 + 28.6, 19.5], hotbar = [W / 2 - 91, H - 40, W / 2 + 91, H];
  const top = ["qol_hud_btn", "qol_extra_btn_6"].map((n) => { const b = hud[n], x = W / 2 + b.offset[0]; return [x - 9, b.offset[1], x + 9, b.offset[1] + 18]; });
  const maps = Object.entries(hud).filter(([n]) => /^qol_map_btn_.._._4$/.test(n)).map(([n, b]) => [n, box((/right/.test(b.anchor_from) ? W : 0) + b.offset[0], (/bottom/.test(b.anchor_from) ? H : 0) + b.offset[1], b.size)]);
  for (const t of top) if (hit(t, android)) bad.push("top/android");
  for (const [n, m] of maps) { for (const o of [...top, android, hotbar]) if (hit(m, o)) bad.push(n); if (m[0] < 0 || m[1] < 0 || m[2] > W || m[3] > H) bad.push(n + " outside"); }
  ok(!bad.length && maps.length === 12, `the buttons are clear of Android's, of the hotbar and of each other in every corner and size (${bad})`); }
{ const all = {}; JSON.stringify(form, (k, v) => { const i = /^qol_wheel_mount_(\d)$/.exec(k)?.[1]; if (i) all[i] = v; return v; });
  const boxes = Object.entries(all).map(([i, m]) => [i, box(...m.offset, m.size)]), bad = [];
  for (const [i, a] of boxes) for (const [j, b] of boxes) if (i < j && hit(a, b)) bad.push(i + "/" + j);
  ok(boxes.length === WH.MAX_SLOTS && !bad.length && boxes.every(([i]) => form[`qol_wheel_item_${i}`] && form[`qol_wheel_content_${i}`]), `the wheel has a place for each of its ${WH.MAX_SLOTS} buttons, none over another (${bad})`); }

// ---- the three buttons in the middle of the wheel stay in it
{ const p = player(), cfg = CFG.getCfg(p); fresh(); cfg.minimap = true; const nv = !!cfg.nightVision;
  globalThis.__answers = [() => ({ canceled: false, selection: 6 }), () => ({ canceled: false, selection: 7 }), () => ({ canceled: true, cancelationReason: "UserClosed" })];
  MENU.openQuickWheel(p); await tick(8);
  ok(cfg.minimap === false && !!cfg.nightVision === !nv && globalThis.__shown.length === 3, "Map and Night switch from the middle, and the wheel stays open"); }

// ---- the diagnosis tells which presses the game sends
{ const p = player(); ok(/ key=0,0,0,0,0 /.test(PD.packQrPayload(p, 0) + " "), "no press yet"); fresh(); choose(p, 8); await tick(2);
  ok(/ key=0,1,0,0,0 /.test(PD.packQrPayload(p, 0) + " "), `one press of slot 9 is counted (${/key=\S+/.exec(PD.packQrPayload(p, 0))})`); }

// ---- the wheel leads to the legend and back, and nothing counts as open after it
{ const p = player(), pick = (w) => (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.includes(w)) }), shut = () => ({ canceled: true, cancelationReason: "UserClosed" });
  fresh(); globalThis.__answers = [pick("Map Options"), pick("Legend"), pick("Back"), shut]; MENU.openQuickWheel(p); await tick(30);
  const t = titles(); ok(/Legend/.test(t[2] ?? "") && /Quick Wheel/.test(t[3] ?? "") && t.length === 4 && !HUD.getHudDiag(p.id).menuOpen, `wheel, map options, legend, Back: the wheel again, and closed is closed (${t})`);
  fresh(); globalThis.__answers = [pick("Map Options"), pick("Legend"), shut, shut]; MENU.openQuickWheel(p); await tick(30);
  ok(/Legend/.test(titles()[2] ?? "") && globalThis.__shown.length === 4 && !HUD.getHudDiag(p.id).menuOpen, `legend closed with its cross: same (${titles()})`); }
