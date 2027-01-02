// The page of the waypoints, the page Map Signs, and the pin button of the Full Map. Only mock-tested.
import { existsSync } from "node:fs";
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };
const MENU = await import("./scripts/menu.js"), C = await import("./scripts/config.js"), W = await import("./scripts/waypoints.js"), HUD = await import("./scripts/hud.js"), HB = await import("./scripts/hud_buttons.js"), PAN = await import("./scripts/map_pan.js"), S = await import("./scripts/map_signs.js"), DG = await import("./scripts/pack_diag.js"), D = await import("./scripts/sign_data.js");
const land = new World(); land.base = (x, y) => (y < 64 ? "minecraft:stone" : "minecraft:air"); land.id = "minecraft:overworld";
const plain = (t) => String(t).replace(/^§c\d§r/, "").replace(/§[wc]§./g, "").replace(/§./g, ""), name = (b) => plain(b).split("\n")[0], sub = (b) => plain(b).split("\n")[1], shut = () => ({ canceled: true, cancelationReason: "UserClosed" });
const pick = (t) => Object.assign((f) => ({ canceled: false, selection: f.buttons.findIndex((b) => name(b) === t) }), { t });
let serial = 0;
const someone = (x = 0.5, z = 0.5) => { const p = mkPlayer("g" + ++serial, land, x, z); p.location = { x, y: 64, z }; p.bars = []; p.onScreenDisplay = { setTitle: (t, o) => (p.sub = o?.subtitle ?? ""), setActionBar: (t) => p.bars.push(plain(t)) }; p.said = []; p.sendMessage = (t) => p.said.push(plain(t)); p.getSpawnPoint = () => undefined; let yaw = 0; p.getRotation = () => ({ x: 0, y: yaw }); p.setYaw = (v) => (yaw = v); p.teleport = (_, o) => { yaw = o.rotation.y; }; return p; };
/** Taps through the pages; gives all the pages shown. */
async function walk(p, path, typed) {
  globalThis.__shown = []; globalThis.__modals = []; globalThis.__answers = [...path.map(pick), shut, shut, shut, shut]; globalThis.__modalAnswers = [() => (typed === undefined ? { canceled: true } : { canceled: false, formValues: [typed] })];
  MENU.openMenu(p); for (let i = 0; i < path.length * 2 + 6; i++) { system.currentTick++; system.__flush(); await new Promise((r) => setTimeout(r, 0)); }
  return globalThis.__shown;
}
const cards = (page) => page.buttons.filter((b) => !/^§[tTd]/.test(b));

{ const p = someone(); let s = await walk(p, ["Waypoints"]);
  ok(s[1].title.endsWith("Waypoints") && cards(s[1]).length === 1 && name(cards(s[1])[0]) === "Set One Here", "no waypoints: one card, set one");
  s = await walk(p, ["Waypoints", "Set One Here", "House"]);
  ok(W.waypoints(p).length === 1 && W.getWaypoint(p)?.name === "House" && W.getWaypoint(p).pic === "house" && cards(s[2]).length === 12, `three taps: set, its picture, and the name of the picture (${W.getWaypoint(p)?.name})`);
  p.location = { x: 40.5, y: 64, z: 0.5 }; await walk(p, ["Waypoints", "Set One Here", "House"]); ok(W.waypoints(p).map((w) => w.name).join() === "House,House 2" && W.getWaypoint(p).name === "House 2", "a second house: House 2, and it is the one he follows");
  s = await walk(p, ["Waypoints"]); ok(cards(s[1]).map(name).join() === "Set One Here,House 2,House" && sub(cards(s[1])[2]) === "40m W" && sub(cards(s[1])[1]) === "Here", `the followed one first, then the nearest, each with its distance (${cards(s[1]).map(plain).join(" / ").replace(/\n/g, ": ")})`);
  await walk(p, ["Waypoints", "House", "Follow"]); ok(W.getWaypoint(p).name === "House" && !HUD.isMenuOpen(p.id) && /Following House: 40m W/.test(p.bars.at(-1)), `Follow: the menu closes and the map leads there (${p.bars.at(-1)})`);
  await walk(p, ["Waypoints", "House", "Name"], "§cMy §lvery long name of a house"); ok(W.getWaypoint(p).name === "My very long nam" && W.waypoints(p).length === 2, `a name: no colours, 16 letters (${W.getWaypoint(p).name})`);
  await walk(p, ["Waypoints", "House 2", "Name"], ""); ok(W.waypoints(p).some((w) => w.name === "House 2"), "an empty name changes nothing");
  await walk(p, ["Waypoints", "My very long nam", "Stop"]); ok(!W.getWaypoint(p) && W.waypoints(p).length === 2, "Stop: nothing followed, nothing lost");
  await walk(p, ["Waypoints", "House 2", "Delete"]); ok(W.waypoints(p).length === 1, "Delete: one less");
  s = await walk(p, []); ok(/^1 kept, none followed$/.test(sub(s[0].buttons.find((b) => name(b) === "Waypoints"))), "the card in the menu says how it stands");
  W.setWaypoint(p, { name: "Far", auto: false, dim: "minecraft:nether", x: 1, z: 1 }); s = await walk(p, ["Waypoints"]); ok(sub(cards(s[1])[1]) === "Nether", "one in another world says which"); }

{ const p = someone(); for (let i = 0; i < 29; i++) W.setWaypoint(p, { name: "P" + i, auto: false, dim: land.id, x: i * 50 + 100, z: 0 }); await walk(p, ["Waypoints", "Set One Here", "Pin"]); let s = await walk(p, ["Waypoints"]);
  ok(W.waypoints(p).length === 30 && cards(s[1]).length === 31, "thirty of them fit on the page"); await walk(p, ["Waypoints", "Set One Here"]); ok(globalThis.__shown.some((f) => f.buttons.some((b) => name(b) === "Delete")), "where one is already, its own page opens: none is lost");
  p.location = { x: 9.5, y: 64, z: 40.5 }; await walk(p, ["Waypoints", "Set One Here"]); ok(W.waypoints(p).length === 30 && /are the most/.test(p.said.at(-1)), `one more: he is told (${p.said.at(-1)})`); }

{ const p = someone(), cfg = C.getCfg(p); let s = await walk(p, ["Map", "Map Signs"]); const page = s[2], list = cards(page);
  ok(list.length === 12 && page.title.endsWith("Map Signs") && list.every((b) => /● ON|○ OFF|Icons|Stickers/.test(b)), `${list.length} cards, each with its state (${list.map(plain).map((t) => t.replace("\n", " ")).join(", ")})`);
  const wrong = [], icons = new Set();
  for (const k of S.KINDS) { const before = S.wanted(cfg, k.key); s = await walk(p, ["Map", "Map Signs", k.name]); const after = S.wanted(cfg, k.key), b = cards(s[3]).find((x) => name(x) === k.name); await walk(p, ["Map", "Map Signs", k.name]); if (before === after || !b.includes(after ? "● ON" : "○ OFF") || S.wanted(cfg, k.key) !== before) wrong.push(k.key); icons.add(s[3].icons?.[cards(s[3]).indexOf(b)]); icons.add(s[2].icons?.[cards(s[2]).indexOf(b)]); }
  ok(!wrong.length, `one tap each, and the page comes again with the new state (${wrong})`);
  const all = [...D.PICTURES.map((n) => "s" + D.ONE[n]), ...S.KINDS.flatMap((k) => ["s" + D.ONE[k.pic], k.pic + "_off"]), "marks", "marks_off", "rim", "rim_off", "points"].filter((n) => !existsSync(`${process.env.QOL_RP}/textures/ui/signs/${n}.png`)); ok(!all.length, `every picture of the two pages exists (${all})`);
  const got = []; for (let i = 0; i < 3; i++) { await walk(p, ["Map", "Map Signs", "Mob Marks"]); got.push(cfg.mapEntityStyle); } ok(got.join() === "2,0,1", `the marks of animals: dots, off, icons (${got})`);
  await walk(p, ["Map", "Map Signs", "Drawn as"]); ok(cfg.mapStickers === false, "and back to the points of the map in one tap"); }

// ---- the pin button of the Full Map
const draw = (p, n = 2) => { for (let i = 0; i < n; i++) HUD.hudTick(p, ++system.currentTick, [p]); return p.sub; };
const tap = (p, slot) => { system.currentTick += 40; const was = p.selectedSlotIndex; p.selectedSlotIndex = slot; MENU.handleHotbarSlotSelect({ player: p, previousSlotSelected: was, newSlotSelected: slot, itemStack: undefined }); draw(p, 4); };
{ const p = someone(); p.clientSystemInfo = { platformType: "Mobile" }; p.selectedSlotIndex = 1; p.getComponent = (k) => (k === "minecraft:inventory" ? { container: { size: 36, getItem: () => undefined } } : undefined); Object.assign(C.getCfg(p), { giantMap: true, mapView: 1, mapZoom: 2, mobHp: 0 });
  const pin = HB.codeToken(HB.PIN_KEY[5]), zoom = HB.codeToken(HB.ZOOM_KEY[6]); let s = draw(p, 20); ok(s.includes(pin) && s.includes(zoom), "slots 6 and 7 empty: the Full Map has its zoom and its pin");
  tap(p, 5); ok(W.getWaypoint(p)?.x === 0 && W.getWaypoint(p).y === 64 && p.selectedSlotIndex === 1 && C.getCfg(p).giantMap, `not moved: a pin where he stands, the hand is back, the map stays open (${p.bars.at(-1)})`);
  let yaw = 0; for (let i = 0; i < 25; i++) { p.setYaw(yaw -= 1.5); draw(p, 1); } draw(p, 10); const at = PAN.panOf(p.id);
  tap(p, 5); const w = W.getWaypoint(p); ok(at && w.name === "Pin 2" && w.x === Math.floor(at.x) && w.z === Math.floor(at.z), `moved: a second pin where the cross points (${w.x}, ${w.z}; ${w.y})`);
  const { signsOn } = await import("./sign_reader.mjs"), led = () => signsOn("qolmapHRh", p.sub).find((q) => q.pic === D.LEAD.pin); ok(led() && Math.hypot(led().x, led().y) < 4, "and the next picture shows it there");
  tap(p, 5); ok(W.waypoints(p).length === 1 && /taken away/.test(p.bars.at(-1)), "the same button again takes it away"); tap(p, 5);
  const named = W.editWaypoint(p, W.getWaypoint(p), { name: "Mine", pic: "mine" }); tap(p, 5); ok(!W.getWaypoint(p) && W.waypoints(p).some((q) => q.name === "Mine"), "one with a name is only let go"); tap(p, 5); ok(W.getWaypoint(p)?.name === named.name, "and followed again");
  C.getCfg(p).mapSignsOff = { pin: true }; tap(p, 5); ok(!C.getCfg(p).mapSignsOff.pin, "hidden waypoints come back when he asks for one");
  PAN.panHome(p.id); C.getCfg(p).giantLayer = 30; ok(!draw(p, 40).includes(pin), "no pin on a layer scan"); C.getCfg(p).giantLayer = null; C.getCfg(p).giantMap = false; C.getCfg(p).minimap = true; ok(!draw(p, 40).includes(pin), "nor beside the minimap"); }

// ---- the check for a phone
{ const p = someone(), { signsOn } = await import("./sign_reader.mjs"); globalThis.__shown = []; globalThis.__answers = [(f) => ({ canceled: false, selection: f.buttons.findIndex((b) => /Map Signs Check/.test(b)) })]; let closed = false;
  DG.showPackDiagnostics(p, () => {}, null, () => { closed = true; }); for (let i = 0; i < 6; i++) { system.currentTick++; system.__flush(); await new Promise((r) => setTimeout(r, 0)); } draw(p, 20);
  ok(closed && C.getCfg(p).giantMap && signsOn("qolmapHRh", p.sub).length === 5 && p.sub.includes(S.CHECK) && /one minute/.test(p.said.join()), "it opens the Full Map with five signs and the three single steps"); system.currentTick += S.CHECK_TICKS; ok(!draw(p, 40).includes(S.CHECK), "and ends by itself after a minute"); }
console.log(bad ? `\n${bad} FAILED` : "\nall passed"); if (bad) process.exitCode = 1;
