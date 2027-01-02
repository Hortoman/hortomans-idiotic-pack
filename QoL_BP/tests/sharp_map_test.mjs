// The sharp map from the world to the screen: the colours the game gives its blocks, known or not, the reads it takes, the setting, and the labels of the HUD that show it.
import { system } from "@minecraft/server";
import { mkPlayer } from "./world_mock.mjs";
import { load, bound } from "./ui_reader.mjs";
import { signsOn } from "./sign_reader.mjs";
const M = await import("./scripts/map.js"), D = await import("./scripts/map_ink_data.js"), K = await import("./scripts/map_ink.js"), E = await import("./scripts/map_engines.js"), A = await import("./scripts/map_atlas.js");
const CFG = await import("./scripts/config.js"), HUD = await import("./scripts/hud.js"), W = await import("./scripts/waypoints.js"), ui = load();
let fails = 0; const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };

const COLORS = { grass_block: "79bf5a", sand: "f7e9a3", stone: "707070", soul_sand: "664c33", white_wool: "ffffff", red_wool: "993333", bricks: "993333", gravel: "828282", oak_leaves: "305e1a", "other:slime_rock": "14b485", "other:no_colour_stone": null };
let serial = 0;
/** A flat meadow at 63. put(x, z) gives the blocks that stand on it, from below: [name, ...]; ground(x, z) another block instead of the grass. */
function land({ put = () => [], ground = () => "grass_block" } = {}) {
  const w = { id: "test:sharp" + ++serial, reads: 0, ents: [], heightRange: { min: -64, max: 320 }, isChunkLoaded: () => true, getPlayers: () => [], getEntities: () => w.ents };
  const at = (x, y, z) => (y < 63 ? "stone" : y === 63 ? ground(x, z) : put(x, z)[y - 64] ?? "air");
  const block = (x, y, z) => { w.reads++; const n = at(x, y, z), typeId = n.includes(":") ? n : "minecraft:" + n;
    return { typeId, x, y, z, location: { x, y, z }, isAir: n === "air", isLiquid: n === "water", below: (k = 1) => block(x, y - k, z), above: (k = 1) => block(x, y + k, z),
      getComponent: (c) => { if (c !== "minecraft:map_color") return undefined; const h = COLORS[n]; if (h === null) return undefined; const v = parseInt(h ?? "707070", 16), color = { red: (v >> 16) / 255, green: (v >> 8 & 255) / 255, blue: (v & 255) / 255, alpha: 1 }; return { color, tintedColor: color, tintMethod: n === "grass_block" ? "Grass" : n === "oak_leaves" ? "DefaultFoliage" : "None" }; } }; };
  w.getBlock = ({ x, y, z }) => block(Math.floor(x), Math.floor(y), Math.floor(z));
  w.getTopmostBlock = ({ x, z }) => { x = Math.floor(x); z = Math.floor(z); let y = 63 + put(x, z).length; while (/rail|wheat|air/.test(at(x, y, z))) y--; return block(x, y, z); };
  return w;
}
function person(w, cfg = {}) {
  const p = mkPlayer("s" + ++serial, w, 0.5, 0.5); p.location = { x: 0.5, y: 64, z: 0.5 }; p.isValid = true; p.sent = []; p.getRotation = () => ({ x: 0, y: 180 }); p.playSound = () => {};
  p.onScreenDisplay = { setTitle: (t, o) => p.sent.push({ t, s: o?.subtitle ?? "" }), setActionBar() {} };
  Object.assign(CFG.getCfg(p), { minimap: true, mapView: 1, mapZoom: 1, mapProjection: 2, mapPointer: 0, mapSpawn: false, mapShape: 2, idiotMeter: false, ...cfg }); return p;
}
let peak = 0;
const draw = (p, n = 40) => { let r; const c = CFG.getCfg(p); for (let i = 0; i < n; i++) { const was = p.dimension.reads; system.currentTick++; r = M.renderMapHud(p, c, M.surfaceView(c, c.giantMap ? M.FULL : undefined), c.giantMap ? "square" : M.shapeName(c.mapShape)); peak = Math.max(peak, p.dimension.reads - was); } return r; };
const rowsOf = (r) => r.gridText.split("\n"), WIDE = { c: [31, 31], m: [39, 39], l: [47, 47], h: [89, 55] };
/** What a letter is: { ink, kind } of a plain point, a hint, a front, water or a mark. */
function read(ch) {
  const n = ch?.charCodeAt(0) ?? 0;
  for (const [h, list] of Object.entries(D.HINTS)) for (let i = 0; i < 64; i++) if (list[i] >= 0 && n >= list[i] && n < list[i] + (h === "x" ? 3 : h === "l" ? 14 + D.LEAF_EDGES.length * 3 : 7)) return { ink: D.INKS[i], kind: h };
  for (const [h, list] of Object.entries(D.FRONTS)) for (let i = 0; i < 64; i++) if (list[i] >= 0 && n >= list[i] && n < list[i] + 4) return { ink: D.INKS[i], kind: "front " + h };
  if (n >= D.PLAIN && n < D.PLAIN + 64 * D.PLAIN_STEP) return { ink: D.INKS[(n - D.PLAIN) / D.PLAIN_STEP | 0], kind: "plain", step: (n - D.PLAIN) % D.PLAIN_STEP };
  if (n >= D.FRONT && n < D.FRONT + 256) return { ink: D.INKS[n - D.FRONT >> 2], kind: "front" };
  const mark = Object.entries(D.MARKS).find((e) => e[1] === ch)?.[0];
  return mark ? { kind: mark } : n >= D.WATER ? { kind: "water" } : { kind: "?" };
}
const cell = (r, x, z) => { const rows = rowsOf(r), h = rows.length >> 1, w = rows[h].length >> 1; return read(rows[h + z][w + x]); };

// ---- the setting: 3 clean tiers (0=2.5D standard default, 1=Rei 2D fast, 2=2.5D HD sharp), no 4th confusing mode
ok(E.SHARP_DEFAULT.relief === false && E.SHARP_DEFAULT.rei2d === false && E.SHARP_DEFAULT.hd === true, "who has chosen nothing stays on today's 2.5D; 2.5D HD owns the sharp ink letters");
ok(!E.sharpFor({ mapProjection: 0 }) && !E.sharpFor({ mapProjection: 1 }) && E.sharpFor({ mapProjection: 2 }) && !E.sharpFor({}), "only 2.5D HD (2) uses sharp ink letters, with zero 4th mode");
{ const p = person(land()), c = CFG.getCfg(p), codes = [1, 2, 3, 4, 5].map((mapZoom) => M.surfaceView({ ...c, mapProjection: 2, mapZoom }).sharp); ok(codes.every(Boolean), "2.5D HD keeps its crisp ink look at every zoom, also when falling back to HD 2D"); }

// ---- colours: the game's own, whoever made the block
{ const list = ["soul_sand", "white_wool", "other:slime_rock", "other:no_colour_stone", "red_wool"], p = person(land({ ground: (x, z) => (z === 4 && x >= 0 && x < 10 ? list[x >> 1] : "grass_block") })), r = draw(p), got = list.map((_, i) => cell(r, i * 2, 4).ink);
  ok(got.join() === "664c33,ffffff,14b485,707070,993333", `soul sand is brown, wool white, a block of another pack has its own colour and one without any is stone (${got})`);
  ok(cell(r, 3, -3).ink === "79bf5a", "grass has the green of its climate"); }
{ const p = person(land({ put: (x, z) => (z === 3 && x > 2 ? ["rail"] : z === -3 && x > 2 ? ["wheat"] : []), ground: (x, z) => (z === 3 ? "gravel" : "grass_block") })), r = draw(p), a = cell(r, 5, 3);
  ok(a.kind === "x", `rails are seen on the ground they lie on (${JSON.stringify(a)})`); ok(cell(r, 5, -3).ink !== "79bf5a", "and a crop is not grass"); }

// ---- the 2.5D HD diorama: a wall shows what it is made of
{ const house = (x, z) => (x >= 5 && x <= 9 && z >= -9 && z <= -5 ? [..."12345678"].map(() => (z === -5 ? "bricks" : "red_wool")) : []), p = person(land({ put: house }), { mapProjection: 2 }), r = draw(p), col = rowsOf(r).map((_, i) => cell(r, 7, i - 15)).filter((c) => /front/.test(c.kind));
  ok(r.projection === "2.5D HD" && col.length >= 1 && col.every((c) => c.ink === "993333"), `a house of eight blocks stands up in 2.5D HD and its front is brick (${JSON.stringify(col)})`); }

// ---- every size in 2.5D HD (both Close tilted & Middle top-down): full picture, sharp pages only, <= 640 reads/tick, 0 at rest
for (const mapZoom of [1, 3]) for (const [size, code] of [..."cmlh"].entries()) for (const mapShape of code === "h" ? [2] : [0, 1, 2]) {
  const hill = (x, z) => new Array(Math.max(0, Math.round(Math.sin(x / 5) * 4 + Math.cos(z / 4) * 4))).fill("stone"), w = land({ put: hill }), p = person(w, { mapProjection: 2, mapZoom, mapShape, mapSize: size % 3, giantMap: code === "h" }); peak = 0;
  const r = draw(p, 60), rows = rowsOf(r), [cols, n] = WIDE[code], letters = [...r.gridText.replace(/[\n ]/g, "")], odd = letters.filter((c) => { const v = c.charCodeAt(0); return v < 0xE400 || v > 0xF8FF; });
  const was = w.reads, text = r.gridText; let same = true; for (let i = 0; i < 20; i++) same &&= draw(p, 1).gridText === text;
  const o = person(w, { mapProjection: 0, mapZoom, mapShape, mapSize: size % 3, giantMap: code === "h" }), sharpRest = w.reads - was; draw(o, 60); const b = w.reads; draw(o, 20); const oldRest = w.reads - b;
  if (rows.length !== n || mapShape === 2 && rows.some((q) => q.length !== cols) || odd.length || peak > 640 || !same || sharpRest > oldRest * 1.1 + 20) ok(false, `${code} shape ${mapShape} zoom ${mapZoom}: ${rows.length} rows, ${odd.length} odd letters, ${peak} reads, same ${same}, at rest ${sharpRest} against ${oldRest}`);
  else if (mapShape === 2) ok(true, `${code}, 2.5D HD zoom ${mapZoom}: ${cols} x ${n} points, at most ${peak} reads a tick; in 20 ticks at rest ${sharpRest}, standard 2.5D ${oldRest}`);
}

// ---- marks and stickers lie on their land in 2.5D HD across zooms and sizes
{ const off = [];
  for (const mapZoom of [1, 2, 4]) for (const mapSize of [0, 1, 2]) for (const [x, z] of [[4, 3], [-6, 5], [7, -8]]) { const w = land(), p = person(w, { mapProjection: 2, mapZoom, mapSize, mapEntityStyle: 2 }), at = { x: x * mapZoom, z: z * mapZoom };
    w.ents.push({ id: "cow", typeId: "minecraft:cow", isValid: true, dimension: w, location: { x: at.x + 0.5, y: 64, z: at.z + 0.5 }, hasComponent: () => true, getComponent: () => undefined });
    const r = draw(p); if (cell(r, x, z).kind !== "passive") off.push(`cow z${mapZoom}s${mapSize} ${x},${z}: ${JSON.stringify(cell(r, x, z))}`);
    w.ents.length = 0; W.setWaypoint(p, { name: "A", pic: "star", ...at, y: 64 }); const s = signsOn("qolmapTR" + "cml"[mapSize] + "~", draw(p).signs + "qolbarTR" + "cml"[mapSize])[0];
    if (!s || Math.hypot(s.x - x * 2.25, s.y - z * 2.25) > 0.3) off.push(`star z${mapZoom}s${mapSize} ${x},${z}: ${s?.x},${s?.y}`); }
  ok(!off.length, `a cow's mark and a waypoint's sticker lie on the point of their block in 2.5D HD at every size and zoom (${off.slice(0, 3)})`); }

// ---- far out the map's memory has the colours too
{ const p = person(land({ ground: () => "other:slime_rock" }), { mapZoom: 1 }), c = CFG.getCfg(p); for (let i = 0; i < 200; i++) { system.currentTick++; M.renderMapHud(p, c, M.surfaceView(c), "square"); M.rememberLand(p, c); } c.mapZoom = 5; const r = draw(p, 60); ok(cell(r, 1, 1).ink === "14b485", `eight blocks a point, from memory: still its own colour (${JSON.stringify(cell(r, 1, 1))})`); }

// ---- the HUD: one look at a time
{ const maps = Object.keys(ui).filter((n) => /^qol_map_(tl|tr|bl|br)_[cml]$|^qol_map_huge$/.test(n)), bad = [], on = (c, t) => bound(c, t, "")["#visible"] !== false; let n = 0;
  const child = (c, k) => c.controls.find((e) => e[k])?.[k];
  for (const name of maps) { const prefix = JSON.stringify(ui[name].bindings).match(/qolmap\w+/)[0], old = child(ui[name], "map_older"), sharp = child(ui[name], "map_sharp"); n++;
    if (!on(old, prefix + "abc") || on(sharp, prefix + "abc") || on(old, prefix + "~abc") || !on(sharp, prefix + "~abc")) bad.push(name);
    if (sharp.controls.some((e) => Object.values(e)[0].font_scale_factor !== 0.25) || sharp.clips_children !== true) bad.push(name + " label"); }
  ok(n === 13 && !bad.length, `${n} maps of the HUD show the older letters or the sharp ones, never both (${bad})`);
  const p = person(land(), { hudButton: false }), c = CFG.getCfg(p), last = () => { for (let i = 0; i < 20; i++) { system.currentTick++; HUD.hudTick(p, system.currentTick, [p]); } return p.sent.at(-1).t; };
  const a = last(); c.mapProjection = 0; const b = last(); c.mapProjection = 1; const b2 = last(); c.mapProjection = 2; const d = last();
  ok(/^qolmapTRc~/.test(a) && /^qolmapTRc[^~]/.test(b) && /^qolmapTRc[^~]/.test(b2) && /^qolmapTRc~/.test(d), `switching between 2.5D HD, 2.5D and Rei 2D acts at once (${[a, b, b2, d].map((t) => JSON.stringify(t.slice(0, 11)))})`);
  const k = p.sent.length; for (let i = 0; i < 20; i++) { system.currentTick++; HUD.hudTick(p, system.currentTick, [p]); } ok(p.sent.length - k <= 1, `at rest the HUD is sent nothing new (${p.sent.length - k} in 20 ticks)`); }

// ---- the card for a phone: every page, every ink, both engines; then the land again. OUT=/somewhere/card.json draws it with tools/map_look.py
{ const CARD = await import("./scripts/map_card.js"), p = person(land(), { giantMap: true, giantLayer: "surface", mapProjection: 0 }), last = () => { for (let i = 0; i < 40; i++) { system.currentTick++; HUD.hudTick(p, system.currentTick, [p]); } return p.sent.at(-1); };
  const before = last(); CARD.startCard(p.id, system.currentTick); const q = last(), rows = q.t.slice(q.t.indexOf("~") + 1).split("\n"), pages = new Set([...rows.join("")].map((c) => c.charCodeAt(0) >> 8)), signs = signsOn(q.t, q.s);
  ok(/^qolmapHRh~/.test(q.t) && rows.length === 55 && rows.every((r) => r.length === 89) && pages.size === D.PAGES, `the card shows letters of all ${pages.size} pages in 89 x 55 points`);
  ok(signs.length === 5 && signs.every((s) => { const c = s.x / 2.25 + 44, r = s.y / 2.25 + 27; return Math.abs(c - Math.round(c)) < 0.08 && read(rows[Math.round(r)][Math.round(c)]).kind === "cross"; }), "five stickers, each on its cross");
  ok(/Sharp Map Check/.test(q.s) && /2\.5D HD .*ms/.test(q.s), "and what a picture costs, in a line of text"); ok(CFG.getCfg(p).mapProjection === 0, "his setting stays");
  if (process.env.OUT) (await import("node:fs")).writeFileSync(process.env.OUT, JSON.stringify([{ place: "Card", giant: true, zoom: 1, name: "card", stride: 1, engine: "rei2d", sharp: true, cols: 89, rows: rows.map((r) => [...r].map((c) => c.charCodeAt(0))), signs: signs.map((s) => [s.pic, s.x, s.y, s.layer]) }]));
  system.currentTick += 1300; const after = last(); ok(/^qolmapHRh[^~]/.test(after.t) && /^qolmapHRh[^~]/.test(before.t), "after a minute his own map is back"); }
console.log(fails ? `${fails} FAILED` : "ALL OK"); process.exit(fails ? 1 : 0);
