// The compass and the small buttons round the minimap, read off the real hud_screen.json with the text the script really sends (ui_reader.mjs,
// a model of the engine). Seen on a phone with 2.113.0: grey plates as large as the compass hid that it was there at all.
import { existsSync, readFileSync } from "node:fs";
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
import { SCREEN, load, screen } from "./ui_reader.mjs";
const HUD = await import("./scripts/hud.js"), CFG = await import("./scripts/config.js"), MENU = await import("./scripts/menu.js"), ui = load();
let fails = 0; const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };
const land = new World(); land.id = "minecraft:overworld"; land.base = (x, y) => y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air"; land.isChunkLoaded = () => true;
MENU.initMenu(); let serial = 0;
function player(cfg = {}, used = [], os = "Mobile") {
  const p = mkPlayer("b" + ++serial, land, 0.5, 0.5); p.rot = { x: 10, y: 30 }; p.location = { x: 0.5, y: 65, z: 0.5 }; p.sent = []; p.getRotation = () => ({ ...p.rot }); p.teleport = () => {};
  p.bag = new Array(36).fill(undefined); for (const k of used) p.bag[k] = { typeId: "minecraft:stone" }; p.slot = 1; p.clientSystemInfo = { platformType: os };
  Object.defineProperty(p, "selectedSlotIndex", { get() { return p.slot; }, set(v) { p.slot = v; } });
  p.getComponent = (k) => (k === "minecraft:inventory" ? { container: { size: 36, getItem: (i) => p.bag[i], setItem: (i, v) => { p.bag[i] = v; } } } : undefined);
  p.onScreenDisplay = { setTitle: (t, o) => p.sent.push({ t, s: o?.subtitle ?? "" }), setActionBar() {} };
  Object.assign(CFG.getCfg(p), { minimap: true, mapView: 1, mapEntityStyle: 0, mapSpawn: false, idiotMeter: false, ...cfg }); return p;
}
const draw = (p, n = 20) => { for (let i = 0; i < n; i++) { system.currentTick++; HUD.hudTick(p, system.currentTick, [p]); } return p.sent.at(-1); };
const see = (p, n, pressed) => { const s = draw(p, n); return screen(ui, s.t, s.s, pressed); };
const over = (a, b) => a.x < b.x + b.w - 0.01 && b.x < a.x + a.w - 0.01 && a.y < b.y + b.h - 0.01 && b.y < a.y + a.h - 0.01, name = (q) => q.texture.split("/").pop();
const dials = (v) => v.pictures.filter((q) => /qol_compass_/.test(q.texture)), rim = (v) => v.pictures.filter((q) => /qol_rim_/.test(q.texture));
/** What is wrong with the compass: not one, or something of ours lies over it. */
const fault = (v, size = 22) => { const d = dials(v); if (d.length !== 1) return `${d.length} compasses`; if (d[0].w !== size) return `size ${d[0].w}`; const on = v.pictures.slice(v.pictures.indexOf(d[0]) + 1).filter((q) => over(q, d[0])); return on.length ? "under " + on.map(name) : ""; };

// ---- the map shows, the compass shows
const bad = []; let n = 0;
for (const mapCorner of [0, 1, 2, 3]) for (const mapSize of [0, 1, 2]) for (const mapShape of [0, 1, 2]) for (const [what, cfg, used, os] of [
  ["surface", {}], ["2.5D HD", { mapProjection: 2 }], ["far", { mapZoom: 5 }], ["middle", { mapZoom: 3 }], ["cave view", { mapView: 2 }], ["auto", { mapView: 0 }], ["slot 8 used", {}, [7]], ["slot 9 used", {}, [8]], ["6 to 9 used", {}, [5, 6, 7, 8]],
  ["buttons off", { hudButton: false }], ["map's own off", { mapQuick: false }], ["keyboard", {}, [], "Win10"], ["no border", { mapFrameStyle: 3 }]]) { const f = fault(see(player({ mapCorner, mapSize, mapShape, ...cfg }, used, os))); n++; if (f) bad.push(`${what} ${mapCorner}${mapSize}${mapShape}: ${f}`); }
ok(!bad.length, `${n} states of the minimap: one compass in each, whole, with nothing of ours over it (${bad.slice(0, 4)})`);
{ const p = player({ mapSlice: true }); p.isSneaking = true; const a = dials(see(p, 20)).map(name)[0]; p.rot.y += 90; const b = dials(see(p, 3)).map(name)[0]; ok(!fault(see(p, 3)) && a !== b, `in the side view too, and it turns (${a}, ${b})`); }
{ const p = player({ mapCompass: false }), c = CFG.getCfg(p); ok(!fault(see(p)) && c.mapCompass, "switched off in an older version: it is back, once"); c.mapCompass = false; const v = see(p); ok(!dials(v).length && v.pictures.some((q) => name(q) === "qol_sign_map"), "switched off again it stays off, and the map button has its sign"); const q = player(); see(q); CFG.getCfg(q).mapCompass = false; ok(!dials(see(q)).length, "who switches it off now is not overruled"); }

// ---- the map is hidden: a small compass brings it back
{ const p = player({ minimap: false, mapTucked: true }), v = see(p), a = dials(v).map(name)[0]; ok(!fault(v, 16) && !rim(v).length && v.buttons.some((b) => /back/.test(b.path) && over(b, dials(v)[0])) && !v.pictures.some((q) => name(q) === "qol_sign_map"), `hidden: one small compass on its button (${fault(v, 16)})`);
  p.rot.y += 90; const b = dials(see(p, 3)).map(name)[0]; ok(a !== b, `and it turns with him (${a}, ${b})`); const k = p.sent.length; draw(p, 20); ok(p.sent.length - k <= 1, `standing still it sends nothing new (${p.sent.length - k} in 20 ticks)`);
  ok(!dials(see(player({ minimap: false }))).length, "hidden by a preset: the screen stays bare"); }

// ---- small, light, clear of each other, and large enough for a thumb
const wrong = [], W = SCREEN[0], H = SCREEN[1], hotbar = { x: W / 2 - 91, y: H - 40, w: 182, h: 40 }, slots = { x: W / 2 - 91, y: H - 23, w: 182, h: 23 }, game = { x: W - 135, y: 130, w: 135, h: H - 130 };   // the game's own touch buttons at the right; the uppermost, its action button, begins at about 145
const where = (c) => { const [a, [ox, oy]] = [c.anchor_from, c.offset], [w, h] = c.size ?? [0, 0]; return { x: (/right/.test(a) ? W - w : 0) + ox, y: (/bottom/.test(a) ? H - h : 0) + oy, w, h }; };
const ground = (corner, size) => where(ui["qol_map_" + ["tl", "tr", "bl", "br"][corner] + "_" + "cml"[size]]);
/** The lines under (or over) the map, or beside the hotbar: as wide as the idiot meter, the widest, and five lines high. */
const words = (corner, size) => { const c = ui["qol_bar_" + ["tl", "tr", "bl", "br"][corner] + "_" + "cml"[size]], p = where(c), [w, h] = [106, 5 * 6.4]; return { x: p.x - (/middle/.test(c.anchor_to) ? w / 2 : w), y: p.y - (/bottom/.test(c.anchor_to) ? h : 0), w, h }; };
// One button in each corner of the map (its fourth stays free), over its drawn edge and hardly outside its square. How far the edge lies from the middle: RIM, in parts of the size.
const SIGNS = await import("./scripts/map_signs.js"), KEYS = ["tl", "tr", "bl", "br"], FORMS = ["circle", "hex", "square"], RIM = [0.461, 0.414, 0.461], room = {}, cover = {}, hull = (l) => { const x = Math.min(...l.map((q) => q.x)), y = Math.min(...l.map((q) => q.y)); return { x, y, w: Math.max(...l.map((q) => q.x + q.w)) - x, h: Math.max(...l.map((q) => q.y + q.h)) - y }; };
const seen = (q) => (/compass/.test(q.texture) ? { ...q, x: q.x + 1.4, y: q.y + 0.45, w: q.w - 2.75, h: q.h - 0.9 } : q);        // the picture of the compass is 42 x 46 of 48 points
for (const mapShape of [0, 1, 2]) for (const mapCorner of [0, 1, 2, 3]) for (const mapSize of [0, 1, 2]) { const p = player({ mapShape, mapCorner, mapSize, mapZoom: 2 }), v = see(p), at = `${mapShape}${mapCorner}${mapSize}`, fields = v.buttons.filter((b) => /mini|map_btn/.test(b.path)), taps = fields.filter((b) => /qol_tap_/.test(b.path)), own = fields.filter((b) => !taps.includes(b)), r = rim(v), dial = dials(v)[0], all = [dial, ...r], say = (t) => wrong.push(`${at} ${t}`);
  if (own.length !== 3 || r.map(name).sort().join() !== "qol_rim_hide,qol_rim_zoom_2") say(`shows ${own.length} ${r.map(name)}`);
  if (own.some((b) => b.w < 26 || b.h < 26)) say("too small for a thumb"); if (r.some((q) => q.w > 16 || q.h > 14 || q.w >= dial.w || q.h >= dial.h)) say("too large for the eye, or not smaller than the compass");
  if (v.pictures.some((q) => /map_btn|qol_mini/.test(q.path) && !/rim_|btn_soft|compass/.test(q.texture))) say("a plate");
  for (const b of own) { for (const o of own) if (o !== b && over(o, b)) say(`${b.path} over ${o.path}`); if (over(b, slots) || mapCorner === 1 && over(b, game)) say(`${b.path} over the game's`); if (b.x < 0 || b.y < 0 || b.x + b.w > W || b.y + b.h > H) say(`${b.path} begins outside the screen`); }
  const m = ground(mapCorner, mapSize), mx = m.x + m.w / 2, my = m.y + m.h / 2, t = words(mapCorner, mapSize), places = SIGNS.buttonPlaces(KEYS[mapCorner].toUpperCase(), m.w, FORMS[mapShape]), corners = new Set();
  for (const q of all) { const cx = q.x + q.w / 2 - mx, cy = q.y + q.h / 2 - my, b = own.find((k) => Math.hypot(k.x + k.w / 2 - mx - cx, k.y + k.h / 2 - my - cy) < 0.1), s = seen(q), put = places[all.indexOf(q)] ?? {};
    corners.add(`${Math.sign(cx)}${Math.sign(cy)}`); if (!b) say(name(q) + " is not in the middle of its button"); if (s.x < 0 || s.y < 0 || s.x + s.w > W || s.y + s.h > H) say(name(q) + " outside");
    if (!places.some((o) => Math.hypot(o.x - cx, o.y - cy) < 0.05)) say(`${name(q)} stands where the stickers do not know it (${cx.toFixed(2)},${cy.toFixed(2)})`);
    if (over(s, hotbar)) say(name(q) + " on hearts or hotbar"); if (over(s, t)) say(name(q) + " on the lines under the map");
    if (Math.min(Math.abs(cx) - s.w / 2, Math.abs(cy) - s.h / 2) < 6) say(name(q) + " on a letter of the wind");           // N, E, S and W stand in the middle of each side, about 7 units wide
    const near = [Math.abs(cx) - s.w / 2, Math.abs(cy) - s.h / 2], R = RIM[mapShape] * m.w, gap = mapShape === 2 ? Math.max(...near) - R : (/compass/.test(q.texture) ? Math.hypot(cx, cy) - 9.6 : Math.hypot(...near)) - R;
    if (gap > -0.5 || mapShape !== 2 && gap < -5) say(`${name(q)} ${gap.toFixed(1)} from the edge of the map`); }
  if (corners.size !== 3) say("two in one corner");
  // a tap on the map itself: its fields lie inside the drawn shape, clear of the three buttons and of each other, and leave little of the land out
  const R = RIM[mapShape] * m.w, inside = (x, y) => (x = Math.abs(x - mx), y = Math.abs(y - my), mapShape === 0 ? Math.hypot(x, y) < R + 0.1 : mapShape === 2 ? Math.max(x, y) < R + 0.1 : y < 0.4 * m.w && x + y / Math.sqrt(3) < 0.461 * m.w + 0.1);
  for (const b of taps) { if (b.key !== "button.slot_5") say("a tap on the map presses " + b.key); for (const o of fields) if (o !== b && over(o, b)) say(`${b.path} over ${o.path}`); for (const x of [b.x, b.x + b.w]) for (const y of [b.y, b.y + b.h]) if (!inside(x, y)) say(b.path + " outside the map"); }
  const whole = hull([m, ...all.map(seen)]), k = `${FORMS[mapShape]} ${"cml"[mapSize]}`; room[k] = [Math.max(room[k]?.[0] ?? 0, whole.w - m.w), Math.max(room[k]?.[1] ?? 0, whole.h - m.h)];
  if (mapCorner === 2) { if (taps.length) say("a tap on the map where the game has its stick"); continue; }
  { let free = 0, hit = 0; for (let x = m.x + 0.5; x < m.x + m.w; x++) for (let y = m.y + 0.5; y < m.y + m.h; y++) { const on = (b) => x > b.x && x < b.x + b.w && y > b.y && y < b.y + b.h; if (inside(x, y) && !own.some(on)) { free++; if (taps.some(on)) hit++; } } cover[FORMS[mapShape]] = Math.min(cover[FORMS[mapShape]] ?? 1, hit / free); } }
ok(!wrong.length, `compass, zoom and hide in three corners of every shape, corner and size: no plate, the compass the largest, each over the edge of the map, fields of 26 and 30 clear of each other, of the hotbar and of the edge of the screen, no letter and no line of text covered (${wrong.slice(0, 5)})`);
ok(Object.values(cover).every((c) => c > 0.75), `a tap on the map: its fields lie inside the drawn shape, over no button, and take ${Object.entries(cover).map(([k, c]) => `${(100 * c).toFixed(0)} % of the ${k}`).join(", ")} that the buttons leave`);
ok(Object.values(room).every(([w, h]) => w <= 2.5 && h <= 2.5), `the map with its buttons is at most 2.5 units larger than its square (${Object.entries(room).map(([k, [w, h]]) => `${k} +${w.toFixed(1)} x +${h.toFixed(1)}`).join(", ")})`);
{ const v = see(player(), 20, true); ok(v.pictures.filter((q) => name(q) === "qol_btn_glow").length === 6, "a pale ring under the finger on each of the three, and on each part of the map itself"); }
{ const all = new Set(readFileSync(process.env.QOL_RP + "/ui/hud_screen.json", "utf8").match(/textures\/ui\/qol_[\w]+/g)), none = [...all].filter((t) => !existsSync(`${process.env.QOL_RP}/${t}.png`)); ok(!none.length, `every picture is in the pack (${none})`); }

// ---- the stickers of the map and the small buttons: what one sees of a sticker (its edge is clear) is hardly touched by a button
{ const WAY = await import("./scripts/waypoints.js"), worst = {}; let seen = 0;
  const met = (q, r) => Math.max(0, Math.min(q.x + q.w - 2, r.x + r.w) - Math.max(q.x + 2, r.x)) * Math.max(0, Math.min(q.y + q.h - 2, r.y + r.h) - Math.max(q.y + 2, r.y)) / ((q.w - 4) * (q.h - 4));
  const dialMet = (q, r) => { let n = 0; for (let i = 0; i < 12; i++) for (let j = 0; j < 12; j++) if (Math.hypot(q.x + 2.5 + i - r.x - r.w / 2, q.y + 2.5 + j - r.y - r.h / 2) < 9.6) n++; return n / 144; };      // the compass is round
  for (const mapProjection of [0, 2]) for (const far of [900, 26, 20]) for (const mapShape of [0, 1, 2]) for (const mapCorner of [0, 1, 2, 3]) for (const mapSize of [0, 1, 2]) for (let a = 0; a < 16; a++) {
    const p = player({ mapShape, mapCorner, mapSize, mapProjection }), t = a * Math.PI / 8, way = { x: Math.round(Math.sin(t) * far), z: Math.round(-Math.cos(t) * far), y: 65, dim: "minecraft:overworld", pic: "star", name: "Far" }; WAY.setWaypoint(p, way);
    const v = see(p), on = v.pictures.filter((q) => /signs\/s(?!100$)\d+$/.test(q.texture)); seen += on.length;
    for (const q of on) for (const r of [...rim(v), ...dials(v)]) { const m = (/compass/.test(r.texture) ? dialMet : met)(q, r), k = `shape ${mapShape}${mapProjection === 2 ? " hd" : ""}`; if (m > (worst[k]?.[0] ?? 0)) worst[k] = [m, `corner ${mapCorner} size ${mapSize} far ${far} turn ${a} ${name(q)} ${name(r)}`]; } }
  ok(seen > 3400 && Object.values(worst).every(([m]) => m <= 0.15), `${seen} stickers at the rim and near it: at most ${(100 * Math.max(0, ...Object.values(worst).map(([m]) => m))).toFixed(0)} % of one under a button (${JSON.stringify(worst)})`); }
console.log(fails ? `${fails} FAILED` : "ALL OK"); process.exit(fails ? 1 : 0);
