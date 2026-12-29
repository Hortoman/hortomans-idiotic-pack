// 2.58.0: True-color Rei + Terraria Scanner minimap engine (glyph_E2.png 10x16 tiles),
// 4-level relief, glass-roof transparency, zoom stride + cache invalidation, Terraria cave outlines
// & Metal Detector, crouch side slice, flattened additive HUD layers (zero toggle button),
// Idiot Meter █ preservation, 94%x92% server_form menus, simplified controls & root Pack Diagnostics.
import { readFileSync, existsSync } from "node:fs";
import { inflateSync } from "node:zlib";
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";

const BP = process.env.QOL_BP;
const RP = process.env.QOL_RP;
let fails = 0;
const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };

const M = await import("./scripts/map.js");
const MA = await import("./scripts/map_atlas.js");
const MB = await import("./scripts/mobs.js");
const SN = await import("./scripts/sonar.js");
const SL = await import("./scripts/slice.js");
const CFG = await import("./scripts/config.js");
const MENU = await import("./scripts/menu.js");
const IDIOT = await import("./scripts/idiot.js");
const PD = await import("./scripts/pack_diag.js");
const { ZOO } = await import("./scripts/zoo_data.js");

// Minimal pure-Node PNG RGBA decoder to verify glyph_E2.png pixels without external deps.
function readPngRgba(filePath) {
  const buf = readFileSync(filePath);
  const w = buf.readUInt32BE(16);
  const h = buf.readUInt32BE(20);
  const bitDepth = buf[24], colorType = buf[25];
  if (bitDepth !== 8 || colorType !== 6) throw new Error(`Expected 8-bit RGBA PNG, got ${bitDepth}/${colorType}`);
  const idat = [];
  let off = 8;
  while (off < buf.length) {
    const len = buf.readUInt32BE(off);
    const type = buf.subarray(off + 4, off + 8).toString("ascii");
    if (type === "IDAT") idat.push(buf.subarray(off + 8, off + 8 + len));
    off += 12 + len;
    if (type === "IEND") break;
  }
  const raw = inflateSync(Buffer.concat(idat));
  const stride = w * 4;
  const out = new Uint8Array(w * h * 4);
  const paeth = (a, b, c) => {
    const p = a + b - c;
    const pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
    return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
  };
  let pos = 0;
  for (let y = 0; y < h; y++) {
    const filter = raw[pos++];
    for (let x = 0; x < stride; x++) {
      const val = raw[pos++];
      const a = x >= 4 ? out[y * stride + x - 4] : 0;
      const b = y > 0 ? out[(y - 1) * stride + x] : 0;
      const c = (x >= 4 && y > 0) ? out[(y - 1) * stride + x - 4] : 0;
      let rec = val;
      if (filter === 1) rec = (val + a) & 255;
      else if (filter === 2) rec = (val + b) & 255;
      else if (filter === 3) rec = (val + ((a + b) >> 1)) & 255;
      else if (filter === 4) rec = (val + paeth(a, b, c)) & 255;
      out[y * stride + x] = rec;
    }
  }
  return { w, h, data: out };
}

// 1. glyph_E2.png replaces glyph_E1.png with strictly 10x16 non-white true-color tiles
ok(existsSync(`${RP}/font/glyph_E2.png`) && !existsSync(`${RP}/font/glyph_E1.png`), "glyph_E2.png exists and glyph_E1.png removed from active RP/font");
const png = readPngRgba(`${RP}/font/glyph_E2.png`);
ok(png.w === 256 && png.h === 256, `glyph_E2.png is 256x256 (${png.w}x${png.h})`);
let leaks = 0, colored = 0;
for (let r = 0; r < 16; r++) for (let c = 0; c < 16; c++) {
  for (let y = 0; y < 16; y++) for (let x = 10; x < 16; x++) {
    const idx = ((r * 16 + y) * png.w + (c * 16 + x)) * 4;
    if (png.data[idx + 3] !== 0) leaks++;
  }
  const midIdx = ((r * 16 + 8) * png.w + (c * 16 + 4)) * 4;
  if (png.data[midIdx + 3] === 255 && (png.data[midIdx] !== 255 || png.data[midIdx + 1] !== 255 || png.data[midIdx + 2] !== 255)) colored++;
}
ok(leaks === 0, `glyph_E2.png cols 10..15 strictly alpha=0 (leaks=${leaks})`);
ok(colored >= 168, `glyph_E2.png contains >=168 non-white true-color tiles (${colored})`);
const idiotSrc = readFileSync(`${BP}/scripts/idiot.js`, "utf8");
ok(!idiotSrc.includes("\\uE100") && !idiotSrc.includes("\\uE2") && idiotSrc.includes("█"), "idiot.js meterBar stays on █ (zero PUA glyphs)");

// 2. Flattened HUD JSON (zero 100%sm/100%c/stack_panel/toggle), fixed [82,98,114], additive layers
const hudRaw = readFileSync(`${RP}/ui/hud_screen.json`, "utf8");
ok(!hudRaw.includes("100%sm") && !hudRaw.includes("100%c") && !hudRaw.includes('"stack_panel"') && !hudRaw.includes('"type": "toggle"'),
  "hud_screen.json has zero 100%sm, 100%c, stack_panel, or toggle buttons");
const hud = JSON.parse(hudRaw);
ok(JSON.stringify(hud.qol_map_tr_co?.size) === "[82,82]", "tr_co fixed size [82,82]");
ok(JSON.stringify(hud.qol_map_tr_mo?.size) === "[98,98]", "tr_mo fixed size [98,98]");
ok(JSON.stringify(hud.qol_map_tr_lo?.size) === "[114,114]", "tr_lo fixed size [114,114]");
ok(JSON.stringify(hud.qol_map_huge?.size) === "[216,140]", "huge map fixed size [216,140]");

const rootLayer = hud.qol_map_tr_co.layer;
const byChild = (arr, name) => arr.find((o) => o[name])?.[name];
const bg = byChild(hud.qol_map_tr_co.controls, "map_bg");
const clip = byChild(hud.qol_map_tr_co.controls, "map_clip");
const grid0 = byChild(clip.controls, "map_grid");
const grid1 = byChild(clip.controls, "map_grid_x");
const bezel = byChild(hud.qol_map_tr_co.controls, "map_bezel");
const nLab = byChild(hud.qol_map_tr_co.controls, "compass_n");
const arrow0 = byChild(hud.qol_map_tr_co.controls, "arrow_00");
const effGrid = rootLayer + clip.layer + grid0.layer;
const effBezel = rootLayer + bezel.layer;
const effCompass = rootLayer + nLab.layer;
const effArrow = rootLayer + arrow0.layer;
ok(clip.clips_children === true && grid0 && grid1 && !byChild(clip.controls, "map_grid_y"), "map_clip clips 2 horizontal seam-closing grid copies");
ok(effArrow > effCompass && effCompass > effBezel && effBezel > effGrid && effGrid > rootLayer + bg.layer,
  `additive layers ordered: arrow(${effArrow}) > compass(${effCompass}) > bezel(${effBezel}) > grid(${effGrid})`);
ok(nLab.color[0] === 1.0 && nLab.color[1] < 0.4 && nLab.color[2] < 0.4, "Rei-style compass N is red");
ok(hud.qol_bar_tr_c && hud.qol_bar_tr_c_x && hud.qol_bar_tr_c_y && hud.qol_bar_tr_c_xy, "4-copy fake-bold qol_bar_tr_c exists");
ok(["co", "mo", "lo", "cq", "mq", "lq"].every((v) => hud[`qol_map_tr_${v}`]), "hud_screen.json has all 6 minimap variants");
ok(existsSync(`${RP}/textures/ui/qol_map_frame_sq.png`) && existsSync(`${RP}/textures/ui/qol_map_frame_circ.png`), "bezel frame textures exist");
ok([...Array(16).keys()].every((i) => existsSync(`${RP}/textures/ui/qol_map_arrow_${String(i).padStart(2, "0")}.png`)), "all 16 directional arrow textures exist");

for (const size of ["c", "m", "l"]) {
  const panel = hud["qol_map_tr_" + size + "o"];
  const mask = byChild(panel.controls, "map_clip");
  const normal = byChild(mask.controls, "map_grid"), seam = byChild(mask.controls, "map_grid_x");
  ok(mask.clips_children && mask.size[0] === panel.size[0] - 8 &&
    normal.line_padding === -1 && seam.line_padding === -1 && seam.offset[0] === 0.26 &&
    normal.font_scale_factor === seam.font_scale_factor &&
    [...Array(16).keys()].every(i => byChild(panel.controls, "arrow_" + String(i).padStart(2, "0")).layer > nLab.layer),
    size + " ring clip, seam, padding and 16 arrow layers");
}

// 3. server_form.json enlarges menus to 94%x92% max [900,560] + keeps icons & 4096-char input
const sf = JSON.parse(readFileSync(`${RP}/ui/server_form.json`, "utf8"));
ok(JSON.stringify(sf.long_form?.size) === '["94%","92%"]' && JSON.stringify(sf.long_form?.max_size) === "[900,560]", "server_form.json enlarges long_form to 94%x92% max [900,560]");
ok(JSON.stringify(sf.custom_form?.size) === '["94%","92%"]' && sf.custom_input?.$max_text_edit_length >= 3800, "custom_form 94%x92% & custom_input >= 3800");
ok(sf.dynamic_button?.type === "panel" && JSON.stringify(sf.dynamic_button).includes("#form_button_texture") && JSON.stringify(sf.dynamic_button).includes("button.form_button_click"), "dynamic_button overlays #form_button_texture inside clickable button");

// 4. Glass roof transparency over grass AND water + 4-level relief + zoom + cache invalidation
const w = new World();
w.base = (x, y, z) => {
  // Glass dome at y=70 over grass at (0..3,0..3) and over water aquarium at (4..6, 0..3)
  if (y === 70 && x >= 0 && x <= 6 && z >= 0 && z <= 3) return x % 2 === 0 ? "minecraft:glass" : "minecraft:light_blue_stained_glass_pane";
  if (x >= 4 && x <= 6 && z >= 0 && z <= 3) return y >= 61 && y <= 63 ? "minecraft:water" : y < 61 ? "minecraft:stone" : "minecraft:air";
  // Steep cliff drop at x=10 (y=63 -> y=58) and high ridge plateau at x=-10..-6 (y=68)
  if (x <= -6 && x >= -10) return y <= 68 ? "minecraft:grass_block" : "minecraft:air";
  if (x >= 10) return y <= 58 ? "minecraft:grass_block" : "minecraft:air";
  return y < 60 ? "minecraft:stone" : y < 63 ? "minecraft:dirt" : y === 63 ? "minecraft:grass_block" : "minecraft:air";
};
const origGetTop = w.getTopmostBlock.bind(w);
w.getTopmostBlock = ({ x, z }) => {
  if (x >= 0 && x <= 6 && z >= 0 && z <= 3) return w.getBlock({ x, y: 70, z });
  return origGetTop({ x, z });
};

const pl = mkPlayer("p1", w, 0, 0);
pl.location = { x: 0, y: 65, z: 0 };
pl.getRotation = () => ({ x: 0, y: 225 }); // NE
pl.getSpawnPoint = () => ({ dimension: w, x: 100, y: 64, z: 0 });
CFG.forgetCfg(pl.id);
M.mapClearCache();
M.initMap();
const cfg = CFG.getCfg(pl);
ok(cfg.mapCorner === 1 && cfg.mapShape === 0 && cfg.mapSize === 0 && cfg.mapZoom === 1 && cfg.mapEntityStyle === 1,
  "defaults: TR, Round, Compact 37x37, 1x zoom, Archetype Icons");

// Renderers are progressive: advance real tick boundaries to inspect the warm plane.
const Work = await import("./scripts/map_work.js");
function settle(id, draw, limit = 120) {
  system.currentTick++;
  draw();
  for (let i = 0; i < limit; i++) {
    system.currentTick++;
    if (!Work.advancePlane(id)) return draw();
  }
  throw new Error("plane failed to converge");
}
const gOver = settle(w, () => M.terrainGrid(w, 65, 37, 37, 0, 0, 1));
const grassCell = gOver[18][19][1]; // x=1, z=0 under glass -> grass
const waterCell = gOver[18][23][1]; // x=5, z=0 under stained glass pane -> water
const cliffCell = gOver[18][28][1]; // x=10, z=0 drop 63 -> 58 -> shade 3
const ridgeCell = gOver[18][8][1]; // x=-10, z=0 rise 63 -> 68 -> shade 0
ok(grassCell.charCodeAt(0) >= MA.MAT_BASE.grass && grassCell.charCodeAt(0) <= MA.MAT_BASE.grass + 3, "glass roof reveals grass underneath");
ok(MA.WATER_TILES.includes(waterCell), "stained glass pane roof preserves water underneath");
ok(cliffCell === MA.tileFor("grass", 3), "cliff drop produces shade 3 dark bevel");
ok(ridgeCell === MA.tileFor("grass", 0), "steep rise produces shade 0 sunlit bevel");
ok(M.mapCacheSize() > 100, `surface cache populated (${M.mapCacheSize()})`);

// Zoom stride 4x reaches x=-72..+72
const gZoom = settle(w, () => M.terrainGrid(w, 65, 37, 37, 0, 0, 4));
const zCliff = gZoom[18][21][1]; // c=21 -> (21-18)*4 = +12 (past x=10 cliff!)
ok(zCliff === MA.tileFor("grass", 3), "4x zoom stride samples 4 blocks per cell");

// Block-break invalidation clears (x,z) and 1-block neighbors
const beforeSz = M.mapCacheSize();
globalThis.__fire("after", "playerBreakBlock", { block: { dimension: w, location: { x: 2, y: 63, z: 2 } } });
ok(M.mapCacheSize() <= beforeSz - 9, `block break invalidates 3x3 cache columns (${beforeSz} -> ${M.mapCacheSize()})`);

// 5. Tight circular mask & zero § codes in E2 map text
const resCirc = M.renderMapHud(pl, cfg, M.MINI[1], "circle");
const lines = resCirc.gridText.split("\n");
const widths = lines.map((l) => [...l].length);
ok(lines.length === 45 && !resCirc.gridText.includes("§") && !/[\uE100-\uE1FF]/.test(resCirc.gridText),
  "circular 45x45 E2 map emits zero § codes and zero E1 glyphs");
ok(widths[0] > 0 && widths[1] > widths[0] && widths[1] < widths[22] && widths[1] === widths[43] && widths[22] === 45 && widths[44] === widths[0],
  `circular 45x45 trims tightly & symmetrically (${widths[0]},${widths[1]}..${widths[22]}..${widths[43]},${widths[44]})`);
ok(M.facing8(pl) === "NE" && M.arrowIndex(pl) === 10, "facing8/arrowIndex match yaw 225 -> NE (10)");

// 6. Mob Radar archetypes & 2x2 Boss/Megafauna emblems
const makeMob = (id, typeId, x, z, isHostile) => ({
  id, typeId, location: { x, y: 65, z },
  getComponent: (n) => (n === "minecraft:type_family" ? { hasTypeFamily: (f) => f === "monster" && isHostile } : n === "minecraft:health" ? { effectiveMax: 40 } : undefined),
});
const mobs = [
  makeMob("m1", "minecraft:creeper", 2, 2, true),
  makeMob("m2", "qol:therizinosaurus", -4, -4, false),
  makeMob("m3", "qol:diprotodon", 6, -4, false),
  makeMob("m4", "minecraft:cow", -2, 4, false),
];
const g45 = Array.from({ length: 45 }, () => Array.from({ length: 45 }, () => [null, MA.tileFor("grass", 1)]));
MB.drawMobIcons(g45, mobs, (e) => [e.location.x + 22, e.location.z + 22], { style: 1, use2x2: true, circular: true });
const txt45 = M.gridToText(g45);
ok(txt45.includes(MA.RADAR.creeper) && txt45.includes(MA.RADAR.passive) && txt45.includes(MA.RADAR.boss2_tl) && txt45.includes(MA.RADAR.mega2_tl),
  "45x45 Archetype radar draws creeper, passive, 2x2 boss & 2x2 megafauna emblems");

// 7. Terraria Underground Scanner (cave wall outlines + Spelunker ores + POIs + Metal Detector) & crouch side slice
const cw = new World();
cw.base = (x, y, z) => {
  if (x === 0 && z === 0 && y >= 63 && y <= 65) return "minecraft:air";
  if (x >= -2 && x <= 2 && z === 0 && (y === 64 || y === 65)) return "minecraft:air";
  if (x === 4 && z === 2 && y === 64) return "minecraft:diamond_ore";
  if (x === -3 && z === 2 && y === 64) return "minecraft:chest";
  if (x === 0 && z === 4 && y === 64) return "minecraft:lava";
  return "minecraft:stone";
};
const cp = mkPlayer("p2", cw, 0, 0);
cp.location = { x: 0, y: 64, z: 0 };
cp.getRotation = () => ({ x: 0, y: 0 });
const sRes = SN.renderSonarHud(cp, cfg, 100, M.MINI[0], "square");
ok(sRes.modeLabel === "§bScanner" && !sRes.gridText.includes("§"), "Scanner emits pure E2 grid with §bScanner modeLabel");
ok(sRes.gridText.includes(MA.SONAR.wall_edge) && sRes.gridText.includes(MA.SONAR.wall_deep) && sRes.gridText.includes(MA.SONAR.open_level),
  "Scanner outlines cave corridors with wall_edge vs wall_deep & open_level");
ok(sRes.gridText.includes(MA.SONAR.ore[0][0]) && sRes.gridText.includes(MA.SONAR.poi_chest) && sRes.gridText.includes(MA.SONAR.lava),
  "Scanner draws Spelunker diamond, chest POI & lava");
ok(sRes.detector && sRes.detector.name === "Chest", `Metal Detector picks highest-value POI (${JSON.stringify(sRes.detector)})`);
const ctxDet = M.contextLines(cp, cfg, sRes.modeLabel, 1, sRes.detector);
ok(ctxDet.includes("Chest") && ctxDet.includes("!1"), "contextLines displays Metal Detector & threat badge: " + ctxDet);

const slTxt = settle(cp.id, () => SL.renderSlice(cp, cfg, M.MINI[0]));
ok(!slTxt.includes("§") && slTxt.includes(MA.SONAR.player_head) && slTxt.includes(MA.SONAR.player_body) && slTxt.includes(MA.SONAR.wall_edge),
  "Terraria side slice renders pure E2 tiles with player head/body & cyan cave rims");

// A cold HUD pass must never walk a whole 55² frame, even under water.
const cold = new World();
let reads = 0;
cold.getTopmostBlock = ({ x, z }) => {
  reads++;
  return { typeId: "minecraft:water", isLiquid: true, location: { x, y: 68, z } };
};
cold.getBlock = () => { reads++; return { typeId: "minecraft:water", isLiquid: true }; };
const probe = mkPlayer("budget", cold, 0, 0);
M.mapClearCache();
for (const [label, draw] of [
  ["surface", () => M.renderMapHud(probe, cfg, M.MINI[2], "square").gridText],
  ["scanner", () => SN.renderSonarHud(probe, cfg, system.currentTick, M.MINI[2], "square").gridText],
  ["slice", () => SL.renderSlice(probe, cfg, M.MINI[2])],
  ["layer", () => SN.renderLayer(probe, cfg, 50, M.MINI[2])],
]) {
  system.currentTick++;
  reads = 0;
  const text = draw();
  ok(reads > 0 && reads <= 700 && /^[\uE200-\uE2FF\n]+$/.test(text), label + " cold read budget: " + reads);
}
ok(M.materialOf("minecraft:bedrock") === "obsidian" && M.materialOf("minecraft:stone_bricks") === "cobble", "bedrock and masonry are not beds or red bricks");
ok(MB.radarClassOf("minecraft:wither_skeleton", true).kind === "skeleton", "wither skeleton is not a boss");
const rim = Array.from({length:45}, () => Array.from({length:45}, () => [null, MA.tileFor("grass")]));
MB.drawMobIcons(rim, mobs.slice(1,3), e => e.id === "m2" ? [44,22] : [22,22], {style:1, use2x2:true, circular:true, pointer:2});
ok(rim[22][44][1] === MA.RADAR.boss && rim[22][22][1] === MA.tileFor("grass"), "rim fallback and arrow exclusion");
ok(cfg.mapProjection === 0 && resCirc.modeLabel.includes("2.5D"), "default surface badge is 2.5D");
ok(SN.pickDetector([{x:0,y:72,z:0,cls:0}],0,64,0)?.dir === "", "vertical detector does not invent a south bearing");

// A raised roof has a real, contiguous south face, not just darker ground.
const hill = new World();
hill.id = "test:ridge";
hill.getTopmostBlock = ({ x, z }) => {
  const high = x >= 4 && x <= 8 && z >= -6 && z <= -2;
  return { typeId: high ? "minecraft:red_wool" : "minecraft:grass_block", y: high ? 69 : 63 };
};
const walker = mkPlayer("ridge", hill, 0, 0);
const hillCfg = { ...cfg, mapView: 1, mapPointer: 2, mapSpawn: false };
const drawHill = () => M.renderMapHud(walker, hillCfg, M.MINI[0], "square");
const raised = settle(walker.id, drawHill);
const top = raised.gridText.split("\n");
ok(top[13][24] === MA.tileFor("roof_red") && top[14][24] === MA.FACES.timber[0] &&
   top[16][24] === MA.FACES.timber[1] && top[18][18] === MA.tileFor("grass"),
   "1x projects a six-block roof three rows, fills its facade and locks center");
CFG.setWaypoint(walker, {x: 6, z: -2});
ok(drawHill().gridText.split("\n")[13][24] === MA.RADAR.wp, "pin follows projected roof");
CFG.setWaypoint(walker, null);
hill.ents.push({...makeMob("icon", "minecraft:creeper", 6.8, -1.6, true), dimension: hill, isValid: true});
ok(drawHill().gridText.split("\n")[13][24] === MA.RADAR.creeper, "mob uses the same block and projected row as its waypoint");
hillCfg.mapProjection = 1;
const flat = drawHill().gridText.split("\n");
ok(flat[16][24] === MA.RADAR.creeper && flat[18][28] === MA.tileFor("grass",2), "forced 2D keeps marker ground position and a two-tile SE shadow");
hillCfg.mapProjection = 0;
for (const zoom of [2, 3, 4]) {
  hillCfg.mapZoom = zoom;
  const frame = settle(walker.id, drawHill);
  ok(frame.projection === (zoom === 2 ? "2.5D" : "2D") &&
    frame.gridText.includes(MA.FACES.timber[1]) === (zoom === 2), "zoom gate " + zoom);
}
const nw = new World();
nw.id = "minecraft:nether";
nw.base = (x,y,z) => y === 65 ? "minecraft:bedrock" : y === 60 ? "minecraft:lava" : "minecraft:air";
ok(M.terrainGrid(nw,64,5,5,0,0)[2][2][1] === MA.tileFor("lava",1), "Nether floor ignores overhead blocks");
ok(SN.wallTile((r,c) => r === 2 && c === 2,1,1) === MA.SONAR.wall_corner, "diagonal rim is quieter than the corridor outline");
system.currentTick++;
let ping = SN.renderLayer(probe, cfg, 33, M.MINI[2], "Ping");
ok(ping === null, "ping withholds unfinished layer");
for (let i = 0; i < 10 && !ping; i++) {
  reads = 0;
  system.currentTick++;
  ping = SN.renderLayer(probe, cfg, 33, M.MINI[2], "Ping");
  if (reads > 640) throw new Error("ping budget exceeded");
}
ok(ping && !ping.includes(MA.SONAR.unknown) && ping.split("\n").length === 55, "ping advances only with complete layers");
let bounds = 0;
for (let i=0;i<251;i++) for (const [x,y] of [[0,0],[9,15]]) {
  if (png.data[4 * (((i >> 4) * 16 + y) * 256 + (i % 16) * 16 + x) + 3] !== 255) bounds++;
}
ok(!bounds && MA.SONAR.wall_corner.charCodeAt(0) === 0xE2FA, "all 251 assigned tiles have opaque 10x16 bounds");

// A diagonal refinement probe discovers a one-block stream between stride samples.
const stream = new World();
stream.id = "test:stream";
let streamReads = 0;
stream.getTopmostBlock = ({ x, z }) => {
  streamReads++;
  return { typeId: x === 9 ? "minecraft:water" : "minecraft:grass_block", y: 63, isLiquid: x === 9 };
};
const hiker = mkPlayer("hiker", stream, 0, 0);
const survey = () => M.renderMapHud(hiker, { ...cfg, mapZoom: 2 }, M.MINI[0], "square");
const sampled = settle(hiker.id, survey);
ok(MA.WATER_TILES.includes(sampled.gridText.split("\n")[18][22]), "2x refinement sees a stream missed by center-only sampling");
hiker.location.x++;
streamReads = 0;
system.currentTick++;
ok(survey().gridText === sampled.gridText && streamReads === 0, "sub-stride movement keeps the world lattice warm");
const deep = new World();
deep.id = "test:deep";
deep.base = (x,y,z) => (x === 3 && z === 0 && y === 69 ? "minecraft:diamond_ore" : "minecraft:stone");
const miner = mkPlayer("miner",deep,0,0);
const scan = () => SN.renderSonarHud(miner,cfg,system.currentTick,M.MINI[0],"square");
const scanned = settle(miner.id, scan);
ok(scanned.detector?.dy === 5 && scanned.gridText.includes(MA.SONAR.ore[0][1]), "second pass finds above-level ore");
deep.base = () => "minecraft:stone";
globalThis.__fire("after", "playerBreakBlock", {block:{dimension:deep,location:{x:3,y:69,z:0}}});
system.currentTick++;
ok(!scan().detector, "block edits invalidate deep hits without waiting for rescan");
const HUD = await import("./scripts/hud.js");
const titles = [];
probe.onScreenDisplay.setTitle = (title, opts) => titles.push({ title, opts });
probe.getRotation = () => ({ y: 225 });
Object.assign(CFG.getCfg(probe), { mapSize:2, mapView:1, mobHp:0, mapZoom:4, mapCoords:false, mapContext:false });
let peak = 0;
for (let t=0;t<12;t++) {
  reads = 0;
  HUD.hudTick(probe, ++system.currentTick);
  peak = Math.max(peak, reads);
}
ok(peak <= 640 && titles.length >= 2 && titles.length < 12 && titles[0].title.startsWith("qolmapTRlo") &&
  titles[0].opts.subtitle.includes("§a§a") && PD.collectPackDiag(probe).hud.projection === "2D",
  "HUD pumps bounded work without sending a title every tick, even with text hidden");
probe.isSneaking = true;
HUD.hudTick(probe, ++system.currentTick);
ok(!titles.at(-1).opts.subtitle.includes("§a§a") && PD.collectPackDiag(probe).hud.projection === "Slice", "slice removes arrow token and reports live mode");

// 8. Idiot Meter █ preservation
IDIOT.idiotForget(pl.id);
IDIOT.addIdiot(pl, 50, "test", pl.location);
const bar = IDIOT.meterBar(pl, 0);
ok(bar.includes("Idiot meter") && bar.includes("█") && !/[\uE100-\uE2FF]/.test(bar), "idiot.js meterBar renders solid █ bar");

// 9. All 72 ZOO.mobs + chicken_jockey grouped cleanly
const fams = MENU.groupedMobs(ZOO.mobs);
const allGrouped = fams.flatMap((f) => f.items.map((it) => it.id));
const missing = ZOO.mobs.filter((m) => !allGrouped.includes(m.id)).map((m) => m.id);
ok(!missing.length && allGrouped.includes("chicken_jockey") && ZOO.mobs.length === 72 && allGrouped.length === 73,
  `72 ZOO.mobs + chicken_jockey = 73 grouped (${allGrouped.length})`);

// 10. Root menu has 7 buttons including Pack Diagnostics; unified Map & Scanner form has Map Zoom slider
globalThis.__shown = [];
globalThis.__answers = [];
MENU.openMenu(pl);
await Promise.resolve();
system.__flush();
const root = globalThis.__shown[0];
ok(root && root.buttons.length === 7 && root.buttons[6].replace(/§./g, "").startsWith("Pack Diagnostics"),
  "root menu exposes 7 buttons including Pack Diagnostics at top level");
ok(root.icons.every((ic) => typeof ic === "string" && ic.length > 0), "every root button carries an icon");

globalThis.__shown = [];
globalThis.__modals = [];
globalThis.__answers = [(form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Layout & Projection")) })];
globalThis.__modalAnswers = [() => ({ canceled: true })];
MENU.openMapMenu(pl);
for (let i = 0; i < 6; i++) await new Promise((r) => setTimeout(r, 5));
const msForm = globalThis.__modals.find((m) => m.title === "Layout & Projection");
const zoomSlider = msForm?.controls.find((c) => c[0] === "sl" && String(c[1]).includes("Map Zoom"));
ok(Boolean(msForm && zoomSlider), "compact Layout & Projection form includes Map Zoom slider");
ok(msForm?.controls.some((c) => String(c[1]).includes("Projection")), "projection control in Layout & Projection form");

// 11. Quick Control simplification (<= 9 buttons + Playstyle Presets subpage)
globalThis.__shown = [];
globalThis.__answers = [(form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Quick Control")) })];
MENU.openMenu(pl);
for (let i = 0; i < 6; i++) await new Promise((r) => setTimeout(r, 5));
const quick = globalThis.__shown.find((s) => s.title === "Quick Control & Profiles");
ok(Boolean(quick && quick.buttons.length <= 9 && quick.buttons.some((b) => b.includes("Playstyle Presets"))),
  `Quick Control simplified to ${quick?.buttons?.length} buttons with Playstyle Presets subpage`);

// 12. Fullmap dedicated 3:2 frame, centered qol_bar_hr_h, zoom-aware 2.5D/2D, 2x step=3 relief & null layer guard
const hudJson = JSON.parse(readFileSync(`${RP}/ui/hud_screen.json`, "utf8"));
ok(existsSync(`${RP}/textures/ui/qol_map_frame_huge.png`) && existsSync(`${RP}/textures/ui/qol_map_bg_huge.png`),
  "dedicated Fullmap 3:2 frame and bg textures exist");
ok(JSON.stringify(hudJson.qol_map_huge).includes("qol_map_frame_huge") && hudJson.qol_bar_hr_h && hudJson.qol_bar_hr_h_xy,
  "qol_map_huge uses qol_map_frame_huge and centered 4-copy qol_bar_hr_h bar");
ok(M.projectionMode({ mapZoom: 1, mapProjection: 0 }, true, "minecraft:overworld") === "2.5D" &&
   M.projectionMode({ mapZoom: 2, mapProjection: 0 }, true, "minecraft:overworld") === "2.5D" &&
   M.projectionMode({ mapZoom: 3, mapProjection: 0 }, true, "minecraft:overworld") === "2D" &&
   M.projectionMode({ mapZoom: 4, mapProjection: 0 }, true, "minecraft:overworld") === "2D",
  "Fullmap honors 2.5D at 1x-2x and falls back to 2D at 3x-4x");
const fullCfg = { ...cfg, giantMap: true, giantLayer: null, mapView: 1, mapZoom: 4, mapCoords: true, mapContext: true };
const fullRes = settle(walker.id, () => M.renderMapHud(walker, fullCfg, { cols: 81, rows: 51, giant: true }, "square"));
ok(fullRes.projection === "2D" && M.contextLines(walker, fullCfg, fullRes.modeLabel, 0).includes("4x"),
  "Fullmap surface view renders at active 4x zoom and shows 4x in context line");
// 2x relief step=3 lifts a 3-block ridge cleanly by 1 row
const step3World = new World();
step3World.id = "test:step3";
step3World.getTopmostBlock = ({ x, z }) => ({ typeId: z <= -4 && Math.abs(x) <= 6 ? "minecraft:red_wool" : "minecraft:grass_block", y: z <= -4 && Math.abs(x) <= 6 ? 66 : 63 });
const p3 = mkPlayer("step3", step3World, 0, 0);
const r2x = settle(p3.id, () => M.renderMapHud(p3, { ...cfg, mapZoom: 2, mapView: 1, mapProjection: 0 }, M.MINI[0], "square"));
ok(r2x.projection === "2.5D" && r2x.gridText.includes(MA.FACES.timber[1]), "2x step=3 lifts a 3-block step into a visible facade");
// Pinned giantLayer returning null must never send "qolmapHRhnull"
const pinTitles = [];
const pPin = mkPlayer("pinnull", cold, 0, 0);
pPin.isSneaking = false;
pPin.onScreenDisplay.setTitle = (t, o) => pinTitles.push({ t, o });
Object.assign(CFG.getCfg(pPin), { giantMap: true, giantLayer: 40, minimap: false, mobHp: 0 });
HUD.hudTick(pPin, ++system.currentTick);
ok(!pinTitles.some((x) => String(x.t).includes("null")), "hudTick ignores null incomplete pinned layer instead of sending qolmapHRhnull");

const diagJson = JSON.parse(PD.formatPackDiagJson(pl));
ok(diagJson.hud.projection === "2.5D", "projection diagnostics");
ok(diagJson.pack === "2.58.0" && diagJson.hud.zoom === 1 && typeof diagJson.hud.cache === "number" && diagJson.spawns && diagJson.zoo,
  "pack_diag JSON reports v2.58.0, hud.zoom & hud.cache");

console.log(fails ? `\n${fails} FAILED` : "\nall passed");
process.exit(fails ? 1 : 0);
