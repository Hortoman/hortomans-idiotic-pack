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

const gOver = M.terrainGrid(w, 65, 37, 37, 0, 0, 1);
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
const gZoom = M.terrainGrid(w, 65, 37, 37, 0, 0, 4);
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
ok(widths[0] === 0 && widths[1] > 0 && widths[1] < widths[22] && widths[1] === widths[43] && widths[22] === 43 && widths[44] === 0,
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

const slTxt = SL.renderSlice(cp, cfg, M.MINI[0]);
ok(!slTxt.includes("§") && slTxt.includes(MA.SONAR.player_head) && slTxt.includes(MA.SONAR.player_body) && slTxt.includes(MA.SONAR.wall_edge),
  "Terraria side slice renders pure E2 tiles with player head/body & cyan cave rims");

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
globalThis.__answers = [(form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Map & Scanner Settings")) })];
globalThis.__modalAnswers = [() => ({ canceled: true })];
MENU.openMapMenu(pl);
for (let i = 0; i < 6; i++) await new Promise((r) => setTimeout(r, 5));
const msForm = globalThis.__modals.find((m) => m.title === "Map & Scanner Settings");
const zoomSlider = msForm?.controls.find((c) => c[0] === "sl" && String(c[1]).includes("Map Zoom"));
ok(Boolean(msForm && zoomSlider), "unified Map & Scanner Settings form includes Map Zoom slider");

const diagJson = JSON.parse(PD.formatPackDiagJson(pl));
ok(diagJson.pack === "2.58.0" && diagJson.hud.zoom === 1 && typeof diagJson.hud.cache === "number" && diagJson.spawns && diagJson.zoo,
  "pack_diag JSON reports v2.58.0, hud.zoom & hud.cache");

console.log(fails ? `\n${fails} FAILED` : "\nall passed");
process.exit(fails ? 1 : 0);
