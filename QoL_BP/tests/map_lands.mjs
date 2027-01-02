// Not a test: lands to look at the map with. Draws the same place at every zoom with both engines, as a player who walked there sees it,
// and writes the map's own signs to a file that tools/map_look.py turns into a picture.
//   OUT=/somewhere/lands.json sh tests/run_tests.sh map_lands.mjs
// MARKS=1: with signs on it: home, a pin out of sight, three more waypoints, a death, two players, a boss, a tame horse, a herd and some monsters.
// SHARP=1: each picture twice, in the older letters and in the sharp ones.  ZOOM=1,2: only these zooms.
// LOADED: how many chunks round the player the game keeps (4 is the shortest simulation distance of a phone).
import { writeFileSync } from "node:fs";
import { system } from "@minecraft/server";
import { mkPlayer } from "./world_mock.mjs";
const M = await import("./scripts/map.js"), HUD = await import("./scripts/hud.js"), CFG = await import("./scripts/config.js"), G = await import("./scripts/marsgeo.js");
const SIGNS = await import("./sign_reader.mjs"), UNKNOWN = (await import("./scripts/map_ink_data.js")).MARKS.unknown.charCodeAt(0);
const LAND = await import("./scripts/zoo_land.js"), TER = await import("./scripts/zoo_terrain.js"), { ZOO } = await import("./scripts/zoo_data.js");
const LOADED = Number(process.env.LOADED ?? 4);

const sm = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
const n = (x, z, size, s) => G.fbm([x, s * 7, z], 1 / size, 3, s), lot = (x, z, s) => { let h = Math.imul(x, 374761393) ^ Math.imul(z, 668265263) ^ Math.imul(s, 2147483647); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
const SEA = 62;
// The Overworld: sea in the west, a river to it, a wood in the north-east, mountains in the north, a desert in the south-east, a village in the middle, roads between them.
const HOUSES = [[10, 8, 9, 7], [26, 4, 7, 9], [12, 26, 7, 7], [-14, 10, 9, 9], [-12, 28, 7, 9], [30, 24, 11, 7], [-32, 20, 7, 7], [46, 12, 7, 9]], ROOF = ["spruce_planks", "oak_planks", "red_wool", "cobblestone"];
const near = (px, pz, ax, az, bx, bz) => { const t = Math.max(0, Math.min(1, ((px - ax) * (bx - ax) + (pz - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2))); return Math.hypot(px - ax - t * (bx - ax), pz - az - t * (bz - az)); };
const ROADS = [[-44, 20, 60, 20], [20, 20, 24, -150], [-44, 20, -150, 44], [60, 20, 190, 120], [4, 2, 4, 40]];
const columns = new Map();
function column(x, z) {
  const k = x * 1e5 + z; let c = columns.get(k); if (c) return c;
  const river = Math.abs(z - 70 - 26 * Math.sin(x / 46) - (n(x, z, 60, 3) - 0.5) * 40), coast = x + 150 + (n(x, z, 90, 1) - 0.5) * 130;
  let g = 66 + (n(x, z, 70, 2) - 0.5) * 18 + 105 * sm((-z - 110 + (n(x, z, 80, 4) - 0.5) * 90) / 170) * (0.35 + n(x, z, 34, 5)) ;
  g = SEA - 14 + (g - SEA + 14) * sm(coast / 46 + 0.1);
  const road = Math.min(...ROADS.map((r) => near(x, z, ...r))), town = Math.hypot(x - 8, z - 18) < 62;
  if (town) { const t = sm((62 - Math.hypot(x - 8, z - 18)) / 20); g = g * (1 - t) + 67 * t; }
  if (x > -170 && river < 9) g = Math.min(g, SEA - 5 + river * 0.75);
  g = Math.round(g);
  const dry = x * 0.8 + z + (n(x, z, 70, 6) - 0.5) * 120 > 190, wood = !dry && !town && n(x, z, 80, 7) + (x - z) / 900 > 0.56 && g < 112;
  const top = g < SEA + 2 && !dry ? "sand" : dry ? "sand" : g > 128 ? "snow_block" : g > 104 ? "stone" : "grass_block";
  c = { g, top: road < 1.6 && g >= SEA ? "grass_path" : top, soil: dry ? "sandstone" : g > 104 ? "stone" : "dirt", wood, dry, bridge: road < 1.6 && g < SEA };
  for (const [hx, hz, w, d] of HOUSES) if (x >= hx && x < hx + w && z >= hz && z < hz + d) { const in_ = Math.min(x - hx, hx + w - 1 - x, z - hz, hz + d - 1 - z); c.roof = { y: 72 + Math.min(2, in_), t: ROOF[Math.abs(hx) % 4] }; }
  if (town && x > 34 && x < 62 && z > 32 && z < 52) c.top = (x % 9 ? "farmland" : "water");
  columns.set(k, c); return c;
}
const treeAt = (i, j) => { const x = i * 5 + Math.floor(lot(i, j, 1) * 4), z = j * 5 + Math.floor(lot(i, j, 2) * 4), c = column(x, z); return c.top === "grass_block" && !c.roof && lot(i, j, 3) < (c.wood ? 0.85 : 0.04) ? { x, z, g: c.g, h: 4 + Math.floor(lot(i, j, 4) * 3), t: lot(i >> 3, j >> 3, 5) < 0.4 ? "birch" : lot(i >> 3, j >> 3, 5) > 0.75 ? "spruce" : "oak" } : undefined; };
function overworld(x, y, z) {
  const c = column(x, z);
  if (y < c.g - 3) return "stone"; if (y < c.g) return c.soil; if (y === c.g) return c.top;
  if (c.bridge && y === SEA + 1) return "oak_planks";
  if (y <= SEA) return "water";
  if (c.roof) return y === c.roof.y ? c.roof.t : "air";
  if (y > c.g + 14 || y > 130) return "air";
  for (let i = Math.floor((x - 5) / 5); i <= Math.floor((x + 2) / 5); i++) for (let j = Math.floor((z - 5) / 5); j <= Math.floor((z + 2) / 5); j++) {
    const t = treeAt(i, j); if (!t) continue;
    const a = Math.abs(x - t.x), b = Math.abs(z - t.z), up = y - t.g;
    if (!a && !b && up <= t.h) return `${t.t}_log`;
    const r = up === t.h - 2 || up === t.h - 1 ? 2 : up === t.h || up === t.h + 1 ? 1 : 0;
    if (r && Math.max(a, b) <= r && !(a === r && b === r && lot(x, z, 9) < 0.5)) return `${t.t}_leaves`;
  }
  return "air";
}
// The pack's own Nether valleys, its Mars and the museum's island.
const nether = (x, y, z) => { const h = TER.netherTop(x - 400, z + 400) + 64; return y > 127 ? "bedrock" : y > h && y > 100 ? "netherrack" : y < h ? "netherrack" : y === h ? (n(x, z, 15, 705) > 0.55 ? "crimson_nylium" : n(x, z, 40, 9) < 0.42 ? "soul_sand" : "netherrack") : y <= 31 ? "lava" : "air"; };
const marsTop = new Map(), mars = (x, y, z) => { const k = x * 1e5 + z; let c = marsTop.get(k); if (!c) { const mx = G.LANDING.mx + x, mz = G.LANDING.mz + z, h = Math.round(G.heightIn(mx, mz)); marsTop.set(k, c = { h, t: G.ground(Math.floor(mx), Math.floor(mz), 0)?.[0] ?? "red_sand" }); } return y < c.h ? "red_sandstone" : y === c.h ? String(c.t).replace(/ .*/, "") : "air"; };
const isle = new Map(); let zooTop = 0;
function zoo(x, y, z) { const s = isle.get(x * 1e5 + z); return s?.[y] ?? (y <= LAND.FLOOR ? (Math.abs(x) < 224 && Math.abs(z) < 224 ? "grass_block" : y < LAND.FLOOR - 4 ? "water" : "air") : "air"); }
for (const [ax, ay, az, bx, by, bz, raw] of [...LAND.design(LAND.plan(ZOO)), ...LAND.grounds()]) { const t = String(raw).split(" ")[0]; for (let x = Math.min(ax, bx); x <= Math.max(ax, bx); x++) for (let z = Math.min(az, bz); z <= Math.max(az, bz); z++) { const k = x * 1e5 + z; let s = isle.get(k); if (!s) isle.set(k, s = {}); for (let y = Math.min(ay, by); y <= Math.max(ay, by); y++) { s[y] = t; zooTop = Math.max(zooTop, y); } } }

// What the game's own map paints these blocks with (minecraft:map_color, read off a server of 1.26.30), grass and leaves as a mild climate tints them.
const COLORS = {
  "007c00": "azalea_leaves",
  "305e1a": "oak_leaves",
  "345334": "spruce_leaves",
  "392923": "tuff",
  "4040ff": "water",
  "455a2e": "birch_leaves",
  "4c3e5c": "blue_terracotta",
  "646464": "deepslate_tile_slab deepslate_tile_stairs deepslate_tile_wall deepslate_tiles polished_deepslate",
  "664c33": "dark_oak_log dark_oak_planks soul_sand stripped_dark_oak_log",
  "6b4a2e": "farmland spruce_log spruce_planks",
  "700200": "netherrack",
  "707070": "mossy_cobblestone polished_andesite smooth_stone stone stone_brick_stairs stone_brick_wall",
  "79bf5a": "grass_block",
  "8f7748": "oak_log oak_planks",
  "976d4d": "dirt",
  "993333": "crimson_nylium red_wool",
  "b8965a": "grass_path yellow_terracotta",
  "d87f33": "red_sand red_sandstone",
  "f7e9a3": "birch_log sand smooth_sandstone",
  "ffffff": "snow_block",
};
const PAINT = new Map(Object.entries(COLORS).flatMap(([hex, names]) => names.split(" ").map((name) => [name, parseInt(hex, 16)]))), unpainted = new Set();
function colorOf(t) {
  const k = t.replace(/^minecraft:/, ""); if (!PAINT.has(k)) unpainted.add(k);
  const v = PAINT.get(k) ?? 0x707070, color = { red: (v >> 16) / 255, green: (v >> 8 & 255) / 255, blue: (v & 255) / 255, alpha: 1 };
  return { color, tintedColor: color, tintMethod: /leaves/.test(k) ? "DefaultFoliage" : k === "grass_block" ? "Grass" : "None" };
}

const SKIP = /^(air|water|lava|.*_leaves|short_grass|snow_layer|.*carpet|web)$/;
function land(id, at, high, height = { min: -64, max: 320 }) {
  const w = { id, heightRange: height, reads: 0, refused: 0, player: null, getEntities: () => [] };
  const open = (x, z) => { const l = w.player.location; return Math.hypot((Math.floor(x) >> 4) - (Math.floor(l.x) >> 4), (Math.floor(z) >> 4) - (Math.floor(l.z) >> 4)) <= LOADED + 0.5; };
  const block = (x, y, z) => { const t = at(x, y, z); return { typeId: t.includes(":") ? t : "minecraft:" + t, y, location: { x, y, z }, isAir: t === "air", isLiquid: /water|lava/.test(t), getComponent: (c) => (c === "minecraft:map_color" ? colorOf(t) : undefined) }; };
  w.isChunkLoaded = ({ x, z }) => open(x, z);
  w.getBlock = ({ x, y, z }) => { w.reads++; if (!open(x, z)) { w.refused++; throw new Error("unloaded"); } return block(Math.floor(x), Math.floor(y), Math.floor(z)); };
  w.getTopmostBlock = ({ x, z }, from) => { w.reads++; if (!open(x, z)) { w.refused++; throw new Error("unloaded"); } x = Math.floor(x); z = Math.floor(z); for (let y = Math.min(from ?? 999, high(x, z)); y > height.min; y--) if (!SKIP.test(at(x, y, z))) return block(x, y, z); return undefined; };
  return w;
}
const PLACES = [
  { name: "Overworld", at: overworld, id: "minecraft:overworld", high: (x, z) => Math.max(column(x, z).g + 14, 78), path: [[24, -150], [20, 20], [-44, 20], [-130, 40], [-44, 20], [60, 20], [170, 104], [60, 20], [14, 20]], y: 68 },
  { name: "Zoo", at: zoo, id: "qol:zoo", high: () => zooTop, path: [[0, -100], [0, 0], [100, 0], [0, 12]], y: LAND.FLOOR + 1 },
  { name: "Mars", at: mars, id: "qol:mars", high: () => 500, path: [[-200, -40], [0, 0]], y: 0, height: { min: 0, max: 512 } },
  { name: "Nether", at: nether, id: "minecraft:nether", high: () => 127, path: [[-60, 0], [0, 0]], y: 70, height: { min: 0, max: 128 } },
];
// Signs round the place where the walk ends. What a picture needs of a creature, and no more.
function marks(w, p, place, roster) {
  const [x0, z0] = place.path.at(-1), at = (dx, dz) => ({ x: x0 + dx, y: p.location.y, z: z0 + dz });
  const one = (id, typeId, dx, dz, more = {}) => ({ id, typeId, location: at(dx, dz), dimension: w, isValid: true, nameTag: "", hasComponent: (c) => c === "minecraft:health", hasTag: () => false, getDynamicProperty: () => undefined, ...more,
    getComponent: (c) => (c === "minecraft:type_family" ? { hasTypeFamily: (f) => f === "monster" && /zombie|creeper/.test(typeId) } : c === "minecraft:is_tamed" && more.tame ? {} : undefined) });
  const friends = [one("sam", "minecraft:player", 10, -9, { name: "Sam" }), one("kim", "minecraft:player", 58, 60, { name: "Kim" })];
  const beasts = [one("boss", "minecraft:warden", 48, 34), one("horse", "minecraft:horse", -9, 7, { tame: true }), ...[[4, 11], [6, 12], [5, 14], [8, 13], [3, 13], [7, 15], [9, 11]].map(([a, b], i) => one("cow" + i, "minecraft:cow", a, b)),
    ...[[-14, -5], [-26, 14], [20, -24]].map(([a, b], i) => one("z" + i, "minecraft:zombie", a, b)), one("creeper", "minecraft:creeper", 13, 3)];
  const all = [...friends, ...beasts];
  w.getEntities = (q = {}) => all.filter((e) => !q.location || Math.hypot(e.location.x - q.location.x, e.location.z - q.location.z) <= (q.maxDistance ?? 1e9));
  roster.push(...friends);
  p.getSpawnPoint = () => ({ dimension: w, ...at(-11, -8) });
  for (const [name, pic, dx, dz] of [["Farm", "farm", 30, 18], ["Boat", "boat", -46, 24], ["Mine", "mine", 12, -52]]) CFG.setWaypoint(p, { name, pic, dim: place.id, ...at(dx, dz) });
  CFG.setWaypoint(p, { name: "Base", pic: "house", dim: place.id, ...at(46, -30) });
  p.setDynamicProperty("qol:death", JSON.stringify({ dim: place.id, ...at(-4, -13), at: 0 }));
}
// Where the HUD file puts each picture, in units from the middle of the map.
const laid = (r, giant) => (r.signs ? SIGNS.cellsOf(r.signs, giant ? "h" : "c").map((s) => [s.pic, s.x, s.y, s.layer]) : []);
const only = process.env.PLACE, out = [];
for (const place of PLACES) {
  if (only && !only.split(",").includes(place.name)) continue;
  const w = land(place.id, place.at, place.high, place.height), p = mkPlayer("look" + place.name, w, ...place.path[0]); w.player = p; p.getRotation = () => ({ x: 20, y: 200 }); p.onScreenDisplay = { setTitle() {}, setActionBar() {} };
  p.getSpawnPoint = () => ({ dimension: w, x: place.path[0][0], y: 64, z: place.path[0][1] });
  const cfg = Object.assign(CFG.getCfg(p), { minimap: true, mapView: 1, mapZoom: 1, mobHp: 0, idiotMeter: false, mapSharp: !!process.env.SHARP }); p.location.y = place.y || Math.round(G.heightIn(G.LANDING.mx, G.LANDING.mz)) + 1;
  const roster = [p];
  if (process.env.MARKS) marks(w, p, place, roster);
  const tick = () => { system.currentTick++; w.reads = 0; HUD.hudTick(p, system.currentTick, roster); return w.reads; };
  let sum = 0, peak = 0, t = 0;
  for (let i = 1; i < place.path.length; i++) { const [a, b] = place.path[i - 1], [c, d] = place.path[i], far = Math.hypot(c - a, d - b); for (let s = 0; s <= far; s += 0.28) { p.location.x = a + (c - a) * s / far; p.location.z = b + (d - b) * s / far; const r = tick(); sum += r; peak = Math.max(peak, r); t++; } }
  console.log(`${place.name}: walked ${t} ticks at Close, ${(sum / t).toFixed(1)} reads a tick, ${peak} at most`);
  const ZOOMS = (await import("./scripts/map_zoom.js").catch(() => ({}))).ZOOMS ?? [1, 2, 3, 4].map((stride) => ({ stride, name: stride + "x" }));
  for (const giant of [false, true]) for (let z = 1; z <= ZOOMS.length; z++) for (const engine of [0, 1]) for (const sharp of process.env.SHARP ? [false, true] : [false]) {
    if (process.env.ZOOM && !process.env.ZOOM.split(",").includes(String(z))) continue;
    if (engine === 0 && (ZOOMS[z - 1].stride > 2 || place.id === "minecraft:nether")) continue;
    Object.assign(cfg, { mapZoom: z, mapProjection: engine, giantMap: giant, mapSharp: sharp }); sum = peak = 0;
    for (let i = 0; i < 260; i++) { const r = tick(); sum += r; peak = Math.max(peak, r); }
    const view = M.surfaceView(cfg, giant ? M.FULL : M.MINI[0]), began = performance.now(), r = M.renderMapHud(p, cfg, view, giant ? "square" : "circle"), ms = performance.now() - began;
    const rows = r.gridText.split("\n").map((s) => [...s].map((c) => c.charCodeAt(0))), cells = rows.flat(), dark = cells.filter((c) => c === 0xE2CD || c === UNKNOWN).length;
    out.push({ place: place.name, giant, zoom: z, name: ZOOMS[z - 1].name, stride: ZOOMS[z - 1].stride, engine: r.engine, sharp, cols: view.cols, known: 1 - dark / cells.length, rows, signs: laid(r, giant), readout: M.contextLines(p, cfg, r.modeLabel, 0) });
    console.log(`  ${giant ? "full" : "mini"} ${ZOOMS[z - 1].name.padEnd(7)} ${(r.engine + (sharp ? "~" : "")).padEnd(8)} known ${(100 - 100 * dark / cells.length).toFixed(0).padStart(3)} %  reads/tick ${(sum / 260).toFixed(0)} peak ${peak}  ${ms.toFixed(2)} ms`);
  }
  // the full map, dragged to look elsewhere
  let yaw = 200; p.getRotation = () => ({ x: 20, y: yaw }); Object.assign(cfg, { mapSharp: false, mapZoom: 3, mapProjection: 1, giantMap: true, giantLayer: "surface" });
  for (let i = 0; i < 40; i++) tick(); for (let i = 0; i < 20; i++) { yaw -= 1.5; tick(); } for (let i = 0; i < 60; i++) tick();
  const r = M.renderMapHud(p, cfg, { cols: 81, rows: 61, giant: true }, "square");
  out.push({ place: place.name + ", dragged", giant: true, zoom: 3, name: "Middle", stride: 3, engine: r.engine, known: 0, rows: r.gridText.split("\n").map((s) => [...s].map((c) => c.charCodeAt(0))), signs: laid(r, true), readout: M.contextLines(p, cfg, r.modeLabel, 0) });
}
if (process.env.OUT) writeFileSync(process.env.OUT, JSON.stringify(out));
if (unpainted.size) console.log("no colour known for: " + [...unpainted].join(" "));
