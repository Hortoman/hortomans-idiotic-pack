// The Full Map moved with a finger: what a turn of the camera does to it, the way back, and the player's own view afterwards. Only mock-tested.
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const HUD = await import("./scripts/hud.js"), CFG = await import("./scripts/config.js"), MENU = await import("./scripts/menu.js"), PAN = await import("./scripts/map_pan.js"), MA = await import("./scripts/map_atlas.js");
let fails = 0; const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };
const land = new World(); land.id = "minecraft:overworld"; land.base = (x, y) => y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air";
land.isChunkLoaded = ({ x, z }) => Math.hypot(x, z) < 64;
const plain = land.getTopmostBlock.bind(land); land.getTopmostBlock = (p) => { if (Math.hypot(p.x, p.z) >= 90) throw new Error("unloaded"); return plain(p); };
let serial = 0;
MENU.initMenu();
function player(cfg = {}) {
  const p = mkPlayer("pan" + ++serial, land, 0.5, 0.5); p.rot = { x: 10, y: 30 }; p.location = { x: 0.5, y: 65, z: 0.5 }; p.turns = []; p.sent = []; p.bars = [];
  p.getRotation = () => ({ ...p.rot }); p.teleport = (l, o) => { p.turns.push({ l: { ...l }, r: o.rotation }); p.rot = { ...o.rotation }; };
  p.bag = new Array(36).fill(undefined); p.slot = 1; p.clientSystemInfo = { platformType: "Mobile" };
  Object.defineProperty(p, "selectedSlotIndex", { get() { return p.slot; }, set(v) { p.slot = v; } });
  p.getComponent = (k) => (k === "minecraft:riding" && p.mount ? { entityRidingOn: p.mount } : k === "minecraft:inventory" ? { container: { size: 36, getItem: (i) => p.bag[i], setItem: (i, v) => { p.bag[i] = v; } } } : undefined);
  p.onScreenDisplay = { setTitle: (t, o) => p.sent.push({ t, s: o?.subtitle ?? "" }), setActionBar: (t) => p.bars.push(t) };
  Object.assign(CFG.getCfg(p), { mobHp: 0, mapView: 1, mapZoom: 1, mapEntityStyle: 0, mapSpawn: false, idiotMeter: false, giantMap: true, ...cfg });
  return p;
}
const draw = (p, n = 1) => { for (let i = 0; i < n; i++) { system.currentTick++; HUD.hudTick(p, system.currentTick, [p]); } return p.sent.at(-1); };
const drag = (p, yaw, pitch, n = 10) => { for (let i = 0; i < n; i++) { p.rot.y += yaw / n; p.rot.x = Math.max(-90, Math.min(90, p.rot.x + pitch / n)); draw(p); } return draw(p, 4); };

{ const p = player(); draw(p, 30);
  ok(PAN.panOf(p.id) === null && /§a§[0-9a-f]/.test(draw(p).s), "opened: the map lies over the player, with the arrow");
  p.rot.y += 2; draw(p, 3); ok(PAN.panOf(p.id) === null, "a shake of two degrees does not move it");
  const s = drag(p, 30, 0), at = PAN.panOf(p.id);
  ok(at && at.x < -18 && Math.abs(at.z - 0.5) < 1, `a finger to the right: the land goes right, the picture looks west (${at?.x.toFixed(0)}, ${at?.z.toFixed(0)})`);
  const { ONE } = await import("./scripts/sign_data.js"), you = (q) => (q.s.startsWith("§d§0") ? q.s.slice(4).match(/(§\d){9}/g) : []).some((n) => n.startsWith([...String(ONE.you)].map((d) => "§" + d).join("")));
  ok(you(s) && !s.t.includes(MA.RADAR.player) && s.s.includes("§a§g"), "a cross in the middle, and the player's own sticker where he stands");
  CFG.getCfg(p).mapStickers = false; HUD.setMenuOpen(p.id, true); draw(p); HUD.setMenuOpen(p.id, false); const old = draw(p);
  ok(old.t.includes(MA.RADAR.player) && !old.s.startsWith("§d§0"), "drawn as points, at once when the menu closes: his point where he stands"); CFG.getCfg(p).mapStickers = true; ok(you(draw(p, 31)), "switched at rest without a menu: drawn again within a second and a half");
  ok(/§e\\d+m W of you/.test(s.s) || /\d+m W of you/.test(s.s), `the line under the map says how far and which way (${s.s.match(/\d+m \w+ of you/)})`);
  drag(p, 0, 20); const b = PAN.panOf(p.id); ok(b.z < -12 && Math.abs(b.x - at.x) < 1, `a finger down: the land goes down, the picture looks north (${b.z.toFixed(0)})`);
  const n = p.sent.length; draw(p, 20); ok(p.sent.length - n <= 2, `at rest it is not drawn again and again (${p.sent.length - n} in 20 ticks)`);
  MENU.closeGiant(p); draw(p, 3);
  ok(p.turns.length === 1 && p.turns[0].r.y === 30 && p.turns[0].r.x === 10 && p.turns[0].l.x === 0.5, `closed: he looks where he looked when he opened it, and has not moved (${JSON.stringify(p.turns)})`);
  draw(p, 20); ok(p.turns.length === 1, "once, not again and again"); }

{ const p = player(); draw(p, 30); drag(p, 40, 0); const s = p.sent.at(-1).s; p.slot = 7; MENU.handleHotbarSlotSelect({ player: p, newSlotSelected: 7, previousSlotSelected: 1, itemStack: undefined }); draw(p, 4);
  ok(/§d§2/.test(s) && !/§d§[34]/.test(s) && PAN.panOf(p.id) === null && CFG.getCfg(p).giantMap && /§a§[0-9a-f]/.test(p.sent.at(-1).s) && /§d§4/.test(p.sent.at(-1).s), "the target stands where the options were: one tap, and the map lies over the player again");
  p.bag[7] = { typeId: "minecraft:torch" }; drag(p, 40, 0); const q = p.sent.at(-1).s; MENU.handleHotbarSlotSelect({ player: p, newSlotSelected: 8, previousSlotSelected: 1, itemStack: undefined }); draw(p, 4);
  ok(/§d§3/.test(q) && PAN.panOf(p.id) === null && CFG.getCfg(p).giantMap, "slot 8 in use: the target stands in place of the ×, and does not close the map"); p.bag[7] = undefined;
  drag(p, 40, 0); p.location.x += 0.5; draw(p, 3); ok(PAN.panOf(p.id) === null, "one step and the map is over the player again");
  for (let i = 0; i < 30; i++) { p.location.x += 0.2; p.rot.y += 4; draw(p); } ok(PAN.panOf(p.id) === null, "who walks and looks round does not move the map");
  MENU.closeGiant(p); draw(p, 3); ok(!p.turns.length, "and after a walk his view is left alone"); }

{ const p = player(); p.rot.x = 40; draw(p, 30); drag(p, 0, 45); const was = PAN.panOf(p.id).z; draw(p, 12);
  ok(p.turns.length === 1 && p.turns[0].r.x === 0 && Math.abs(PAN.panOf(p.id).z - was) < 0.01, "looking at the ground at the end of a drag: the view is put level, the map does not jump");
  drag(p, 0, 45); ok(PAN.panOf(p.id).z < was - 25, "so the next drag goes on");
  MENU.closeGiant(p); draw(p, 2); ok(p.turns.at(-1).r.x === 40, "and closing still gives back the first view"); }

{ const p = player({ mapZoom: 5 }); draw(p, 80); for (let i = 0; i < 12; i++) drag(p, 90, 0); const at = PAN.panOf(p.id);
  ok(at.x < -60 && at.x > -500, `it ends where the known land ends (${at.x.toFixed(0)})`); }

{ const p = player(); draw(p, 30); drag(p, 60, 0); globalThis.__fire("after", "entityHurt", { hurtEntity: Object.assign(p, { typeId: "minecraft:player" }) }); draw(p, 3); ok(!CFG.getCfg(p).giantMap && !p.turns.length, "a hit closes the map and does not turn him"); }

{ const p = player({ mapDrag: false }); draw(p, 30); drag(p, 60, 0); ok(PAN.panOf(p.id) === null, "switched off in the settings: turning only turns the arrow"); MENU.closeGiant(p); draw(p, 2); ok(!p.turns.length, "and nobody is turned"); }
{ const p = player(); p.mount = {}; draw(p, 30); drag(p, 60, 0); ok(PAN.panOf(p.id) === null, "on a mount it stays over the player"); }
{ const p = player({ giantMap: false, minimap: true }); draw(p, 30); drag(p, 60, 0); ok(PAN.panOf(p.id) === null && !p.turns.length, "the minimap does not move"); }
console.log(fails ? `${fails} FAILED` : "ALL PASS"); if (fails) process.exit(1);
