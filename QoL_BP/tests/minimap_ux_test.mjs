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
// The land round a player is already in the map's memory: what is counted after this is what the picture itself asks.
const knownLand = (id, dimId) => { for (let i = 0; i < 80; i++) MM.surveyLand(id, dimId, 0, 0, { left: 1e6 }, 1e6, () => ({ s: { mat: "grass", y: 63 } }), () => true); };

const M = await import("./scripts/map.js");
const MA = await import("./scripts/map_atlas.js");
const MR = await import("./scripts/map_relief.js");
const MM = await import("./scripts/map_memory.js");
const ME = await import("./scripts/map_engines.js");
const MB = await import("./scripts/mobs.js");
const SN = await import("./scripts/sonar.js");
const CL = await import("./scripts/cave_legend.js");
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
// The map shows the top 9 rows of a letter only, and the letter above covers 7 of them: a mark must end there and fill them (a clear point below is a black streak), and the three signs of a find must differ there.
const inkRows = (ch) => { const i = ch.charCodeAt(0) - 0xE200, out = [];
  for (let y = 0; y < 16; y++) { let row = ""; for (let x = 0; x < 10; x++) { const at = (((i >> 4) * 16 + y) * png.w + (i % 16) * 16 + x) * 4; row += png.data[at + 3] ? [...png.data.subarray(at, at + 3)].join() + ";" : "."; } out.push(row); } return out; };
const cut = Object.entries(MA.RADAR).filter(([, ch]) => inkRows(ch).some((row, y) => (y < 9 ? row.includes(".") : row !== ".........."))).map(([k]) => k);
ok(!cut.length, `every mark fills the rows the map shows and no more${cut.length ? `; not so: ${cut}` : ""}`);
ok(MA.SONAR.ore.every((three) => new Set(three.map((ch) => inkRows(ch).slice(0, 9).join("|"))).size === 3 && inkRows(three[2]).slice(0, 9).join("").includes("255,255,255")), "a find above, level and below are three signs in the rows the map shows");
const idiotSrc = readFileSync(`${BP}/scripts/idiot.js`, "utf8");
ok(!idiotSrc.includes("\\uE100") && !idiotSrc.includes("\\uE2") && idiotSrc.includes("█"), "idiot.js meterBar stays on █ (zero PUA glyphs)");

// 2. Unified 13-panel HUD JSON (zero 100%sm/100%c/stack_panel/toggle), calibrated [76,94,110], 16-frame compass, 9 bezels
const hudRaw = readFileSync(`${RP}/ui/hud_screen.json`, "utf8");
ok(!hudRaw.includes("100%sm") && !hudRaw.includes("100%c") && !hudRaw.includes('"stack_panel"') && !hudRaw.includes('"type": "toggle"'),
  "hud_screen.json has zero 100%sm, 100%c, stack_panel, or toggle buttons");
const hud = JSON.parse(hudRaw);
ok(Object.keys(hud).filter((k) => /^qol_map_(tl|tr|bl|br|huge)/.test(k)).length === 13,
  "hud_screen.json unified down to 13 map panels (12 corner + 1 huge)");
ok(JSON.stringify(hud.qol_map_tr_c?.size) === "[76,76]", "tr_c calibrated size [76,76]");
ok(JSON.stringify(hud.qol_map_tr_m?.size) === "[94,94]", "tr_m calibrated size [94,94]");
ok(JSON.stringify(hud.qol_map_tr_l?.size) === "[110,110]", "tr_l calibrated size [110,110]");
ok(JSON.stringify(hud.qol_map_huge?.size) === "[216,140]", "huge map fixed size [216,140]");

const rootLayer = hud.qol_map_tr_c.layer;
const byChild = (arr, name) => arr.find((o) => o[name])?.[name];
const older = (panel) => byChild(panel.controls, "map_older").controls;
const bgC = byChild(hud.qol_map_tr_c.controls, "map_bg_circ");
const bgH = byChild(hud.qol_map_tr_c.controls, "map_bg_hex");
const bgS = byChild(hud.qol_map_tr_c.controls, "map_bg_sq");
const clip = byChild(older(hud.qol_map_tr_c), "map_clip");
const grid0 = byChild(clip.controls, "map_grid");
const grid1 = byChild(clip.controls, "map_grid_x");
const bezelW = byChild(hud.qol_map_tr_c.controls, "map_bezel_circ_white");
const bezelB = byChild(hud.qol_map_tr_c.controls, "map_bezel_hex_brass");
const bezelC = byChild(hud.qol_map_tr_c.controls, "map_bezel_sq_cyan");
const nLab = byChild(hud.qol_map_tr_c.controls, "compass_n_std");
const dial0 = byChild(hud.qol_mini_signs_tr_c_circ.controls, "compass@hud.qol_compass");
const arrow0 = byChild(hud.qol_map_tr_c.controls, "arrow_00");
const effGrid = rootLayer + clip.layer + grid0.layer;
const effBezel = rootLayer + bezelW.layer;
const effCompass = rootLayer + nLab.layer;
const effDial = hud.qol_mini_signs_tr_c_circ.layer + dial0.layer;
const effArrow = rootLayer + arrow0.layer;
ok(clip.clips_children === true && grid0 && grid1 && !byChild(clip.controls, "map_grid_y"), "map_clip clips 2 horizontal seam-closing grid copies");
ok(bgC && bgH && bgS &&
  JSON.stringify(bgC.bindings).includes("§e§0") &&
  JSON.stringify(bgH.bindings).includes("§e§1") &&
  JSON.stringify(bgS.bindings).includes("§e§2"),
  "3 shape backdrops bound to §e§0..§e§2");
ok(bezelW && bezelB && bezelC &&
  JSON.stringify(bezelW.bindings).includes("§b§0") &&
  JSON.stringify(bezelB.bindings).includes("§b§4") &&
  JSON.stringify(bezelC.bindings).includes("§b§8"),
  "9 shape x style frame overlays bound to §b§0..§b§8 (style 3 = Borderless)");
ok(effDial > effArrow && effArrow > effCompass && effCompass > effBezel && effBezel > effGrid && effGrid > rootLayer + bgC.layer,
  `additive layers ordered: dial(${effDial}) > arrow(${effArrow}) > compass(${effCompass}) > bezel(${effBezel}) > grid(${effGrid})`);
ok(nLab.color[0] === 1.0 && nLab.color[1] < 0.4 && nLab.color[2] < 0.4, "Rei-style compass N is red");
ok(hud.qol_bar_tr_c && hud.qol_bar_tr_c.shadow === true && hud.qol_bar_tr_c.text_alignment === "right" &&
  hud.qol_bar_tr_c.anchor_from === "bottom_right" && hud.qol_bar_tr_c.anchor_to === "bottom_right" &&
  hud.qol_bar_tr_c.offset[0] === -24 && hud.qol_bar_tr_c.offset[1] === -2 &&
  hud.qol_bar_tr_c.font_scale_factor === 0.58 && hud.qol_bar_tr_c.line_padding === 1 &&
  !hud.qol_bar_tr_c_x && !hud.qol_bar_tr_c_y && !hud.qol_bar_tr_c_xy &&
  hud.qol_bar_plate_1 && hud.qol_bar_plate_8 &&
  JSON.stringify(hud.qol_bar_plate_1.bindings).includes("§h§1") &&
  JSON.stringify(hud.qol_bar_plate_8.bindings).includes("§h§8"),
  "TR single crisp bar sits at bottom-right [-24,-2] with BAR_SCALE=0.58, line_padding=1 & §h§1..8 plates");
ok(["circ", "hex", "sq", "huge"].every((sh) => ["white", "brass", "cyan"].every((st) => existsSync(`${RP}/textures/ui/qol_map_frame_${sh}_${st}.png`))),
  "all 12 shape x style frame textures exist");
ok([...Array(16).keys()].every((i) => existsSync(`${RP}/textures/ui/qol_map_arrow_${String(i).padStart(2, "0")}.png`)), "all 16 directional arrow textures exist");
ok([...Array(16).keys()].every((i) => existsSync(`${RP}/textures/ui/qol_compass_${String(i).padStart(2, "0")}.png`)), "all 16 animated compass dial textures exist");

// Automated arrow & compass orientation check (prevents 180-degree inversion regressions!)
const RED = (r, g, b) => r > 200 && g < 130 && b < 130, BLUE = (r, g, b) => r < 100 && g > 120 && b > 200;
function redExtent(filePath, seen = RED) {
  const im = readPngRgba(filePath);
  let minX = im.w, maxX = -1, minY = im.h, maxY = -1;
  for (let y = 0; y < im.h; y++) for (let x = 0; x < im.w; x++) {
    const i = (y * im.w + x) * 4;
    if (im.data[i + 3] > 200 && seen(im.data[i], im.data[i + 1], im.data[i + 2])) {
      if (x < minX) minX = x; if (x > maxX) maxX = x;
      if (y < minY) minY = y; if (y > maxY) maxY = y;
    }
  }
  return { minX, maxX, minY, maxY, cx: im.w / 2, cy: im.h / 2 };
}
const a0 = redExtent(`${RP}/textures/ui/qol_map_arrow_00.png`, BLUE);
const a4 = redExtent(`${RP}/textures/ui/qol_map_arrow_04.png`, BLUE);
const a8 = redExtent(`${RP}/textures/ui/qol_map_arrow_08.png`, BLUE);
const a12 = redExtent(`${RP}/textures/ui/qol_map_arrow_12.png`, BLUE);
ok((a0.maxY - a0.cy) > (a0.cy - a0.minY) && (a4.cx - a4.minX) > (a4.maxX - a4.cx) &&
   (a8.cy - a8.minY) > (a8.maxY - a8.cy) && (a12.maxX - a12.cx) > (a12.cx - a12.minX),
  `arrow sharp tip matches yaw S/W/N/E (a0.maxY=${a0.maxY}, a4.minX=${a4.minX}, a8.minY=${a8.minY}, a12.maxX=${a12.maxX})`);
// Ignore top fixed red N tick on compass (y <= 14 on 48x48) by comparing y > 16 or horizontal shift
const compassNeedle = (i) => {
  const im = readPngRgba(`${RP}/textures/ui/qol_compass_${String(i).padStart(2, "0")}.png`);
  let sx = 0, sy = 0, n = 0;
  for (let y = 16; y < im.h; y++) for (let x = 0; x < im.w; x++) {
    const k = (y * im.w + x) * 4;
    if (im.data[k + 3] > 200 && im.data[k] > 200 && im.data[k + 1] < 130 && im.data[k + 2] < 130) { sx += x; sy += y; n++; }
  }
  return n ? [sx / n, sy / n] : [0, 0];
};
const [, cy0] = compassNeedle(0);
const [cx4] = compassNeedle(4);
const [, cy8] = compassNeedle(8);
const [cx12] = compassNeedle(12);
ok(cy0 > 26 && cx4 < 24 && cy8 < 25 && cx12 > 24,
  `compass needle centroids match yaw S/W/N/E (cy0=${cy0.toFixed(1)}, cx4=${cx4.toFixed(1)}, cy8=${cy8.toFixed(1)}, cx12=${cx12.toFixed(1)})`);

for (const size of ["c", "m", "l"]) {
  const panel = hud["qol_map_tr_" + size];
  const mask = byChild(older(panel), "map_clip");
  const normal = byChild(mask.controls, "map_grid"), seam = byChild(mask.controls, "map_grid_x");
  ok(mask.clips_children && mask.size[0] === panel.size[0] - 8 &&
    normal.line_padding === -1 && seam.line_padding === -1 && seam.offset[0] === 0.19 &&
    normal.font_scale_factor === seam.font_scale_factor &&
    [...Array(16).keys()].every(i => byChild(panel.controls, "arrow_" + String(i).padStart(2, "0")).layer > nLab.layer) &&
    ["circ", "hex", "sq"].every((f) => byChild(hud[`qol_mini_signs_tr_${size}_${f}`].controls, "compass@hud.qol_compass")) && [...Array(16).keys()].every(i => byChild(hud.qol_compass.controls, "compass_" + String(i).padStart(2, "0")).bindings.some(b => String(b.source_property_name).includes("§c§"))),
    size + " ring clip, seam, padding, 16 arrows & 16 compass frames");
}

// 3. server_form.json widens root main_screen_content to 100%x100% + dark arcade 2-col grid + 4096-char input
const sf = JSON.parse(readFileSync(`${RP}/ui/server_form.json`, "utf8"));
const listDlg = sf["qol_list_dialog@common_dialogs.main_panel_no_buttons"];
const gridDlg = sf["qol_grid_dialog@common_dialogs.main_panel_no_buttons"];
ok(JSON.stringify(sf.main_screen_content?.size) === '["100%","100%"]', "main_screen_content fills 100%x100% (fixes Android 49% width cap)");
ok(JSON.stringify(listDlg?.size) === '["92%","92%"]' && JSON.stringify(listDlg?.max_size) === "[540,320]", "qol_list_dialog 92%x92% max [540,320]");
ok(JSON.stringify(sf.custom_form?.size) === '["92%","92%"]' && sf.custom_input?.$max_text_edit_length >= 3800, "custom_form 92%x92% & custom_input >= 3800");
ok(Boolean(gridDlg && sf.qol_grid_card && sf.long_form?.controls?.some((c) => Object.keys(c)[0].startsWith("qol_grid_form@"))), "server_form routes §q§2..§q§6 into 2-column arcade card grids");
ok(sf.dynamic_button?.type === "panel" && JSON.stringify(sf.dynamic_button).includes("dark_content_button") &&
  JSON.stringify(sf.qol_list_row_content).includes("#form_button_texture") && JSON.stringify(sf.dynamic_button).includes("button.form_button_click"),
  "dark_content_button list rows cleanly separate #form_button_texture from left-aligned label");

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

// 5. Tight circular & hex masks + zero § codes in E2 map text
const resCirc = M.renderMapHud(pl, cfg, M.MINI[1], "circle");
const lines = resCirc.gridText.split("\n");
const widths = lines.map((l) => [...l].length);
ok(lines.length === 45 && !resCirc.gridText.includes("§") && !/[\uE100-\uE1FF]/.test(resCirc.gridText),
  "circular 45x45 E2 map emits zero § codes and zero E1 glyphs");
ok(widths[0] === 0 && widths[1] > 0 && widths[1] < widths[22] && widths[1] === widths[43] && widths[22] >= 35 && widths[22] <= 39 && widths[22] < 43 && widths[44] === 0,
  `circular 45x45 compensates CELL_ASPECT inside rim (${widths[0]},${widths[1]}..${widths[22]}..${widths[43]},${widths[44]})`);
const hexGrid = Array.from({ length: 37 }, () => Array.from({ length: 37 }, () => [null, MA.tileFor("grass", 1)]));
M.maskShape(hexGrid, "hex");
ok(hexGrid[0][0][1] === "" && hexGrid[0][18][1] === "" && hexGrid[18][0][1] === "" && hexGrid[18][18][1] !== "" &&
  hexGrid[3][18][1] !== "" && hexGrid[3][3][1] === "",
  "flat-top hex mask clips corners cleanly while keeping center & flat edges");
ok(M.facing8(pl) === "NE" && M.arrowIndex(pl) === 10, "facing8/arrowIndex match yaw 225 -> NE (10)");

// 6. Mob Radar archetypes & 2x2 Boss/Megafauna emblems
const makeMob = (id, typeId, x, z, isHostile) => ({
  id, typeId, location: { x, y: 65, z },
  getComponent: (n) => (n === "minecraft:type_family" ? { hasTypeFamily: (f) => f === "monster" && isHostile } : n === "minecraft:health" ? { effectiveMax: 40 } : undefined),
});
const mobs = [
  makeMob("m1", "minecraft:creeper", 2, 2, true),
  makeMob("m2", "qol:look_therizinosaurus_canon", -4, -4, false),
  makeMob("m3", "qol:look_diprotodon_adult", 6, -4, false),
  makeMob("m4", "minecraft:cow", -2, 4, false),
];
const g45 = Array.from({ length: 45 }, () => Array.from({ length: 45 }, () => [null, MA.tileFor("grass", 1)]));
MB.drawMobIcons(g45, mobs, (e) => [e.location.x + 22, e.location.z + 22], { style: 1, use2x2: true, circular: true });
const txt45 = M.gridToText(g45);
ok(txt45.includes(MA.RADAR.creeper) && txt45.includes(MA.RADAR.passive) && txt45.includes(MA.RADAR.boss2_tl) && txt45.includes(MA.RADAR.mega2_tl),
  "45x45 Archetype radar draws creeper, passive, 2x2 boss & 2x2 megafauna emblems");

// Edge-clamped rim tracking for off-screen players & threats
const gEdge = Array.from({ length: 37 }, () => Array.from({ length: 37 }, () => [null, MA.tileFor("grass", 1)]));
const farEntities = [
  makeMob("op1", "minecraft:player", 80, 0, false),
  makeMob("th1", "minecraft:creeper", -80, 0, true),
];
MB.drawMobIcons(gEdge, farEntities, (e) => [e.location.x + 18, e.location.z + 18], { style: 1, shape: "hex", edgeTrack: true });
const txtEdge = M.gridToText(gEdge);
ok(txtEdge.includes(MA.RADAR.player_edge) && txtEdge.includes(MA.RADAR.threat_edge),
  "hex rim edge tracking draws player_edge & threat_edge beacons");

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
ok(sRes.modeLabel === "§bCave View" && !sRes.gridText.includes("§"), "Scanner emits pure E2 grid with §bCave View modeLabel");
ok(sRes.gridText.includes(MA.SONAR.wall_edge) && sRes.gridText.includes(MA.SONAR.wall_deep) && sRes.gridText.includes(MA.SONAR.open_level),
  "Scanner outlines cave corridors with wall_edge vs wall_deep & open_level");
const lum = (ch) => { const i = ch.charCodeAt(0) - 0xE200; let t = 0; for (let y = 0; y < 16; y++) for (let x = 0; x < 10; x++) { const o = (((i >> 4) * 16 + y) * 256 + (i & 15) * 16 + x) * 4; t += png.data[o] * 0.3 + png.data[o + 1] * 0.59 + png.data[o + 2] * 0.11; } return t / 160; };
ok(lum(MA.SONAR.open_step) > lum(MA.SONAR.wall_edge) + 25 && lum(MA.SONAR.open_level) > lum(MA.SONAR.open_step) && lum(MA.SONAR.wall_edge) > lum(MA.SONAR.wall_deep) + 25 && lum(MA.SONAR.void_drop) < 45,
  "Cave view reads like a map: floor is light, rock is dark, its rim in between");
ok(cp.msgs.filter((m) => /Cave View/.test(m)).length === 1, "the signs are explained once, the first time it comes up");
const legend = CL.legendText(); ok([...["open_level", "open_step", "void_drop", "wall_edge", "wall_deep", "unknown", "lava", "poi_chest", "poi_spawner", "poi_portal"].map((k) => MA.SONAR[k]), ...MA.SONAR.ore.map((o) => o[0]), ...MA.SONAR.ore[0]].every((g) => legend.includes(g)), "the legend shows every sign of the cave view");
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
ok(rim[22].some((cell) => cell[1] === MA.RADAR.boss) && rim[22][22][1] === MA.tileFor("grass"), "rim fallback and arrow exclusion");
ok(cfg.mapProjection === 0 && resCirc.projection === "2.5D" && resCirc.modeLabel === "§aSurface", "the surface is drawn in relief, and the line says only Surface");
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
ok(top[13][24] === MA.tileFor("roof_red", 0) && top[14][24] === MA.FACES.timber[0] &&
   top[16][24] === MA.FACES.timber[1] && top[18][18] === MA.tileFor("grass"),
   "1x projects a six-block roof three rows with sunlit crest rim, fills its facade and locks center");
CFG.setWaypoint(walker, {x: 6, z: -2});
{ const s = (await import("./sign_reader.mjs")).cellsOf(drawHill().signs)[0]; ok(Math.abs(s.c - 6) < 0.1 && Math.abs(s.r + 5) < 0.1, "pin follows projected roof"); }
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
for (let i = 0; i < 256; i++) for (const x of [0, 9]) {   // the width of a letter comes from its columns alone: a point anywhere in the first and the last one keeps it at ten
  let full = false; for (let y = 0; y < 16; y++) if (png.data[4 * (((i >> 4) * 16 + y) * 256 + (i % 16) * 16 + x) + 3] === 255) full = true;
  if (!full) bounds++;
}
ok(!bounds && MA.SONAR.wall_corner.charCodeAt(0) === 0xE2FA && MA.RADAR.player_edge.charCodeAt(0) === 0xE2FB && MA.RADAR.threat_edge.charCodeAt(0) === 0xE2FC,
  "all 256 tiles are ten points wide, the marks at the rim too");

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
ok(peak <= 640 && titles.length >= 2 && titles.length < 12 && titles[0].title.startsWith("qolmapTRl") &&
  titles[0].opts.subtitle.includes("§a§a") && titles[0].opts.subtitle.includes("§c§a") &&
  PD.collectPackDiag(probe).hud.projection === "2D",
  "HUD pumps bounded work without sending a title every tick, even with text hidden");
// Dual-speed responsiveness check: turning updates arrow + compass with 0 block reads within 2 ticks; walking triggers full refresh within 2 ticks!
const liveProbe = mkPlayer("livepos", cold, 0, 0);
const liveTitles = [];
liveProbe.onScreenDisplay.setTitle = (title, opts) => liveTitles.push({ title, opts });
liveProbe.getRotation = () => ({ y: 0 });
Object.assign(CFG.getCfg(liveProbe), { mapSize: 0, mapShape: 1, mapView: 1, mapZoom: 1, mapCompass: true, mapCoords: true, mobHp: 0 });
HUD.hudForget(liveProbe.id);
reads = 0;
HUD.hudTick(liveProbe, ++system.currentTick);
const hexReads = reads;
const sqProbe = mkPlayer("sqpos", cold, 0, 0);
sqProbe.onScreenDisplay.setTitle = () => {};
Object.assign(CFG.getCfg(sqProbe), { mapSize: 0, mapShape: 2, mapView: 1, mapZoom: 1, mobHp: 0 });
reads = 0;
HUD.hudTick(sqProbe, ++system.currentTick);
const sqReads = reads;
ok(hexReads <= sqReads && hexReads <= 640, `hex shape skips wasted corner reads (hex=${hexReads}, sq=${sqReads})`);
liveProbe.getRotation = () => ({ y: 90 });
knownLand(liveProbe.id, cold.id);
reads = 0;
system.currentTick += 2;
HUD.hudTick(liveProbe, system.currentTick);
ok(reads === 0 && liveTitles.at(-1).opts.subtitle.includes("§a§4") && liveTitles.at(-1).opts.subtitle.includes("§c§4"),
  "turning yaw 0->90 updates arrow & compass in 2 ticks with 0 block reads");
liveProbe.location.x += 2;
system.currentTick += 2;
HUD.hudTick(liveProbe, system.currentTick);
ok(liveTitles.at(-1).opts.subtitle.includes("2, "), "walking 2 blocks updates live HUD coordinates within 2 ticks");
probe.isSneaking = true;
HUD.hudTick(probe, ++system.currentTick);
ok(titles.at(-1).opts.subtitle.includes("§a§a") && PD.collectPackDiag(probe).hud.projection !== "Slice",
  "default mapSlice=false keeps arrow and map intact while crouching");
CFG.getCfg(probe).mapSlice = true;
HUD.hudTick(probe, ++system.currentTick);
ok(!titles.at(-1).opts.subtitle.includes("§a§a") && PD.collectPackDiag(probe).hud.projection === "Slice", "slice removes arrow token and reports live mode");
CFG.getCfg(probe).mapSlice = false;

// 8. Idiot Meter █ preservation
IDIOT.idiotForget(pl.id);
IDIOT.addIdiot(pl, 50, "test", pl.location);
const bar = IDIOT.meterBar(pl, 0);
ok(bar.includes("Idiot ") && bar.includes("█") && !/[\uE100-\uE2FF]/.test(bar), "idiot.js meterBar renders solid █ bar");

// 9. All 72 ZOO.mobs + chicken_jockey grouped cleanly
const fams = MENU.groupedMobs(ZOO.mobs);
const allGrouped = fams.flatMap((f) => f.items.map((it) => it.id));
const missing = ZOO.mobs.filter((m) => !allGrouped.includes(m.id)).map((m) => m.id);
ok(!missing.length && allGrouped.includes("chicken_jockey") && ZOO.mobs.length >= 60 && allGrouped.length === ZOO.mobs.length + 2 && allGrouped.includes("qol:hydra"),
  `all ${ZOO.mobs.length} ZOO.mobs + chicken_jockey and the hydra grouped cleanly (${allGrouped.length})`);

// 10. Play tab is a grid of 12 with the state on each card; Map Settings holds only what has no card
globalThis.__shown = [];
globalThis.__answers = [];
MENU.openMenu(pl);
await Promise.resolve();
system.__flush();
const root = globalThis.__shown[0];
const rootCards = (root?.buttons ?? []).map((b, i) => ({ b, ic: root.icons[i] }))
  .filter(({ b }) => !b.startsWith("§t") && !b.startsWith("§T") && !b.startsWith("§d"));
const rootDockIcons = (root?.buttons ?? []).map((b, i) => ({ b, ic: root.icons[i] }))
  .filter(({ b }) => b.startsWith("§d"));
ok(root && root.title.startsWith("§q§6§r") && rootCards.length === 12 &&
  rootCards.filter(({ b }) => /● ON|○ OFF/.test(b)).length === 9 && new Set(rootCards.map(({ ic }) => ic)).size === 12,
  "Play root exposes 12 cards, 9 of them switches with their state, each with its own picture");
ok(rootCards.every(({ ic }) => typeof ic === "string" && ic.length > 0) &&
  rootDockIcons.length === 4 && new Set(rootDockIcons.map(({ ic }) => ic)).size === 4 &&
  rootDockIcons.every(({ ic }) => typeof ic === "string" && ic.length > 0), "every Play card has an icon and all 4 dock buttons have distinct icons");

globalThis.__shown = [];
globalThis.__modals = [];
globalThis.__answers = [(form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Map Settings")) })];
globalThis.__modalAnswers = [() => ({ canceled: true })];
MENU.openMapMenu(pl);
for (let i = 0; i < 6; i++) await new Promise((r) => setTimeout(r, 5));
const msForm = globalThis.__modals.find((m) => m.title === "Map Settings");
const hasTooltip = msForm?.controls.some((c) => c.some((v) => v && typeof v === "object" && "tooltip" in v));
ok(Boolean(msForm && !hasTooltip) && !msForm.controls.some((c) => /Zoom|Shape|Border|Size|corner|Compass|§lView/.test(String(c[1]))), "Map Settings repeats no card of its page and has zero auto-opening tooltips");
ok(!msForm?.controls.some((c) => /Edge|marker|Death marker|Sharp land/.test(String(c[1]))) &&
  msForm?.controls.some((c) => String(c[1]).includes("Surface render style")),
  "Map Settings has the 3-tier Surface render style without a duplicate Sharp land toggle; Map Signs owns what the map shows");

// 11. Settings (personal only) & World & Cheats arcade grids
globalThis.__shown = [];
globalThis.__answers = [(form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Settings")) })];
MENU.openMenu(pl);
for (let i = 0; i < 6; i++) await new Promise((r) => setTimeout(r, 5));
const settingsPage = globalThis.__shown.find((s) => s.title.replace(/^§q§\d(?:§r)?/, "") === "Settings");
ok(Boolean(settingsPage && settingsPage.title.startsWith("§q§3§r") &&
  settingsPage.buttons.some((b) => b.includes("Playstyle Presets")) &&
  !settingsPage.buttons.some((b) => b.includes("Ecosystem"))),
  "Settings renders as 6-card personal arcade grid without world spawns");

// 12. Fullmap dedicated 3:2 frame, centered qol_bar_hr_h, zoom-aware 2.5D/2D, 2x step=3 relief & null layer guard
const hudJson = JSON.parse(readFileSync(`${RP}/ui/hud_screen.json`, "utf8"));
ok(existsSync(`${RP}/textures/ui/qol_map_frame_huge.png`) && existsSync(`${RP}/textures/ui/qol_map_bg_huge.png`),
  "dedicated Fullmap 3:2 frame and bg textures exist");
ok(JSON.stringify(hudJson.qol_map_huge).includes("qol_map_frame_huge") && hudJson.qol_bar_hr_h && !hudJson.qol_bar_hr_h_xy,
  "qol_map_huge uses qol_map_frame_huge and centered single crisp qol_bar_hr_h bar");
ok(M.projectionMode({ mapZoom: 1, mapProjection: 0 }, true, "minecraft:overworld") === "2.5D" &&
   M.projectionMode({ mapZoom: 2, mapProjection: 0 }, true, "minecraft:overworld") === "2.5D" &&
   M.projectionMode({ mapZoom: 3, mapProjection: 0 }, true, "minecraft:overworld") === "2D" &&
   M.projectionMode({ mapZoom: 4, mapProjection: 0 }, true, "minecraft:overworld") === "2D",
  "Fullmap honors 2.5D at 1x-2x and falls back to 2D at 3x-4x");
const fullCfg = { ...cfg, giantMap: true, giantLayer: null, mapView: 1, mapZoom: 4, mapCoords: true, mapContext: true };
const fullRes = settle(walker.id, () => M.renderMapHud(walker, fullCfg, { cols: 81, rows: 51, giant: true }, "square"));
ok(fullRes.projection === "2D" && M.contextLines(walker, fullCfg, fullRes.modeLabel, 0).includes("Wide"),
  "Fullmap surface view renders at the chosen zoom and names it in the context line");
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

// A stable HUD needs a keepalive, not a duplicate every redraw. Hidden radar
// and hidden context together have no consumer for a Zoo entity scan.
const quiet = new World();
quiet.id = "test:quiet";
let queries = 0, blocks = 0;
quiet.getEntities = () => { queries++; return []; };
quiet.getTopmostBlock = () => { blocks++; return { typeId: "minecraft:grass_block", y: 63 }; };
quiet.getBlock = () => { blocks++; return { typeId: "minecraft:air", isAir: true }; };
const still = mkPlayer("quiet", quiet, 0, 0);
knownLand("quiet", quiet.id);
const quietCfg = CFG.getCfg(still);
Object.assign(quietCfg, { minimap: true, mapView: 1, mapSize: 0, mapZoom: 1, mapCoords: true,
  mapEntityStyle: 0, mapSignsOff: { player: true, boss: true, pet: true }, mapContext: false, mobHp: 0, idiotMeter: false });
const sends = [];
still.onScreenDisplay.setTitle = (text, opts) => sends.push({ text, opts, tick: system.currentTick });
still.getRotation = () => ({ y: 0 });
for (let i = 0; i < 100; i++) HUD.hudTick(still, ++system.currentTick, [still]);
const gaps = sends.slice(1).map((s, i) => s.tick - sends[i].tick).slice(1);
ok(gaps.length >= 2 && gaps.every(g => g >= 30 && g < 45), "unchanged HUD renews before expiry without duplicate redraws");
ok(queries === 0, "hidden radar and context skip entity queries");
quietCfg.mapContext = true;
still.location.x++;
HUD.hudTick(still, ++system.currentTick, [still]);
ok(queries === 1 && sends.at(-1).opts.subtitle.includes("1, 64, 0"), "context re-enables live threat counts and movement updates");
still.getRotation = () => ({ y: 90 });
system.currentTick += 15;
quietCfg.mapView = 0;
blocks = 0;
HUD.hudTick(still, system.currentTick, [still]);
ok(!blocks && sends.at(-1).opts.subtitle.includes("§c§4"), "turn coinciding with auto-view refresh remains read-free");
ok(hud.qol_bar_tr_0 && !hud.qol_bar_tl_0 && !hud.qol_bar_bl_0 && !hud.qol_bar_br_0,
  "map-off meter uses its sole emitted corner prefix");

// Zoo cross-rib 2.5D origin stability & pale quartz facade
const zooRibs = new World();
zooRibs.id = "test:zoo_ribs";
zooRibs.getTopmostBlock = ({ x, z }) => ({
  typeId: x === 0 || z === 0 ? "minecraft:quartz_block" : "minecraft:grass_block",
  y: x === 0 || z === 0 ? 80 : 64,
});
const zooPlayer = mkPlayer("zooribs", zooRibs, 0, 0);
const zooCfg = { ...cfg, mapView: 1, mapZoom: 1, mapProjection: 0, mapPointer: 2, mapSpawn: false };
const ribSamples = Array.from({ length: 37 }, (_, r) => Array.from({ length: 37 }, (_, c) => {
  const rib = c === 18 || r === 18;
  return { mat: rib ? "white_terracotta" : "grass", y: rib ? 80 : 64, water: false };
}));
const ribRelief = MR.paintRelief(ribSamples, 1, true);
ok(ribRelief.lifts instanceof Int8Array &&
   MR.liftAt(ribRelief.lifts, 10, 10, 37) === 0 &&
   MR.liftAt(ribRelief.lifts, 18, 18, 37) === 0 &&
   MR.liftAt(ribRelief.lifts, 18, 10, 37) <= 1,
  "5x5 median anchor uses Int8Array lifts, keeps Zoo floor unlifted and caps 1-block thin rib lift to <=1");
const taperCells = [32, 33, 34, 35, 36].map((r) => ribRelief.grid[r][18][1]);
ok(taperCells.every((ch) => ch !== MA.FACES.pale[0] && ch !== MA.FACES.pale[1]),
  "southern viewport taper on vertical quartz rib paints continuous top tiles without zebra facades");
const isGrassTile = (ch) => {
  const code = ch.charCodeAt(0);
  return code >= MA.MAT_BASE.grass && code <= MA.MAT_BASE.grass + 3;
};
const zooFrame = settle(zooPlayer.id, () => M.renderMapHud(zooPlayer, zooCfg, M.MINI[0], "square"));
const zooRows = zooFrame.gridText.split("\n");
ok(zooRows[10][10] === MA.tileFor("grass") && isGrassTile(zooRows[16][10]) && isGrassTile(zooRows[19][10]) &&
   (zooFrame.gridText.includes(MA.FACES.pale[0]) || zooFrame.gridText.includes(MA.FACES.pale[1])) &&
   !zooFrame.gridText.includes(MA.FACES.brick[0]) && !zooFrame.gridText.includes(MA.FACES.brick[1]),
  "Zoo quartz ribs render pale stone facades (1-row thin arch, floor open) without brick");

// Swappable surface engine registry (3 tiers: 1 Rei 2D Fast, 0 2.5D Diorama, 2 2.5D HD)
ok(ME.SURFACE_ENGINES.length === 3 && ME.SURFACE_ENGINES[0].id === "relief" && ME.SURFACE_ENGINES[1].id === "rei2d" && ME.SURFACE_ENGINES[2].id === "hd" &&
   ME.resolveSurfaceEngine({ mapProjection: 0, mapZoom: 1 }, "minecraft:overworld").id === "relief" &&
   ME.resolveSurfaceEngine({ mapProjection: 1, mapZoom: 1 }, "minecraft:overworld").id === "rei2d" &&
   ME.resolveSurfaceEngine({ mapProjection: 2, mapZoom: 1 }, "minecraft:overworld").id === "hd" &&
   ME.resolveSurfaceEngine({ mapProjection: 2, mapZoom: 1 }, "minecraft:overworld").tilted === true &&
   ME.resolveSurfaceEngine({ mapProjection: 0, mapZoom: 3 }, "minecraft:overworld").id === "rei2d" &&
   ME.resolveSurfaceEngine({ mapProjection: 0, mapZoom: 1 }, "minecraft:nether").id === "rei2d" &&
   ME.resolveSurfaceEngine({ mapProjection: 2, mapZoom: 3 }, "minecraft:overworld").tilted === false &&
   ME.resolveSurfaceEngine({ mapProjection: 2, mapZoom: 1 }, "minecraft:nether").tilted === false,
  "engine registry switches relief/rei2d/hd and falls back to 2D at 3x+ and Nether while keeping HD ink in HD mode");
const reiSamples = Array.from({ length: 7 }, () => Array.from({ length: 7 }, () => ({ mat: "grass", y: 64, water: false })));
reiSamples[1][2] = { mat: "grass", y: 65, water: false }; // 1-block rise vs N/W
reiSamples[0][4] = { mat: "grass", y: 65, water: false }; // 1-block terrace step above [1][4]
reiSamples[1][4] = { mat: "grass", y: 64, water: false }; // 1-block drop from N only (slope -1 -> shade 2)
reiSamples[2][2] = { mat: "grass", y: 63, water: false }; // recessed pit (dn=-1, dw=-1 -> shade 3)
reiSamples[4][4] = { mat: "roof_red", y: 68, water: false }; // steep roof rim (drop-off S/E)
reiSamples[5][4] = { mat: "grass", y: 64, water: false };
reiSamples[4][5] = { mat: "grass", y: 64, water: false };
// Equal-depth water: open vs next to +2 NW bank
reiSamples[1][5] = { mat: "stone", y: 64, water: true, depth: 2 };
reiSamples[5][1] = { mat: "grass", y: 67, water: false };
reiSamples[5][2] = { mat: "stone", y: 64, water: true, depth: 2 };
const reiRes = ME.paintRei2D(reiSamples, 1);
ok(reiRes.lifts.length === 0 &&
   reiRes.grid[1][2][1] === MA.tileFor("grass", 0) &&
   reiRes.grid[1][4][1] === MA.tileFor("grass", 2) &&
   reiRes.grid[2][2][1] === MA.tileFor("grass", 3) &&
   reiRes.grid[4][4][1] === MA.tileFor("roof_red", 0) &&
   reiRes.grid[5][2][1] === MA.WATER_TILES[2] &&
   reiRes.grid[1][5][1] === MA.WATER_TILES[1],
  "Rei 2D gives 1-block terrace hillshade, sunlit drop-off rims, bank water shadows & zero lifts");

// 256/256 E2 atlas Diorama tiles (waterfall, lavafall, canopy trunk), Contact AO & Rei 2D Pro contours
ok(MA.DIORAMA?.waterfall === "\uE2FD" && MA.DIORAMA?.lavafall === "\uE2FE" && MA.DIORAMA?.trunk === "\uE2FF" && colored >= 171,
  `glyph_E2.png fills 256/256 slots with DIORAMA waterfall/lavafall/trunk tiles (colored=${colored})`);
const dioSamples = Array.from({ length: 13 }, () => Array.from({ length: 13 }, () => ({ mat: "grass", y: 64, water: false })));
// Waterfall drop (y=72 -> 64)
dioSamples[3][2] = { mat: "sand", y: 72, water: true, depth: 2 };
dioSamples[4][2] = { mat: "sand", y: 72, water: true, depth: 2 };
dioSamples[5][2] = { mat: "sand", y: 64, water: true, depth: 3 };
// Lavafall drop (y=72 -> 64)
dioSamples[3][5] = { mat: "lava", y: 72, water: false };
dioSamples[4][5] = { mat: "lava", y: 72, water: false };
dioSamples[5][5] = { mat: "lava", y: 64, water: false };
// Tall tree canopy drop (y=71 -> 64)
dioSamples[3][8] = { mat: "leaves_oak", y: 71, water: false };
dioSamples[4][8] = { mat: "leaves_oak", y: 71, water: false };
// Wide stone cliff casting Contact AO onto flat grass directly south
for (let c = 9; c <= 11; c++) {
  dioSamples[3][c] = { mat: "stone", y: 74, water: false };
  dioSamples[4][c] = { mat: "stone", y: 74, water: false };
}
const dioRes = MR.paintRelief(dioSamples, 1, true);
const dioFlat = dioRes.grid.map((r) => r.map((cell) => cell[1]).join("")).join("");
const aoCellCode = dioRes.grid[5][10][1].charCodeAt(0) - MA.MAT_BASE.grass;
ok(dioFlat.includes(MA.DIORAMA.waterfall) && dioFlat.includes(MA.DIORAMA.lavafall) && dioFlat.includes(MA.DIORAMA.trunk) &&
   aoCellCode >= 2 && aoCellCode <= 3,
  `2.5D Diorama renders waterfall, lavafall, canopy trunk & south Contact AO (shade=${aoCellCode})`);

// Rei 2D Pro: 8-block elevation contour, direct-south overhang shadow & NW bridge/cliff shadow on water
const proSamples = Array.from({ length: 7 }, () => Array.from({ length: 7 }, () => ({ mat: "grass", y: 71, water: false })));
proSamples[1][1] = { mat: "grass", y: 72, water: false }; // band 9 (> north/west band 8) -> contour shade 0
proSamples[2][3] = { mat: "stone", y: 74, water: false };
proSamples[3][3] = { mat: "grass", y: 70, water: false }; // direct-south overhang dn=-4 -> shade >= 2
proSamples[2][4] = { mat: "wood_oak", y: 75, water: false };
proSamples[3][5] = { mat: "sand", y: 71, water: true, depth: 2 }; // NW bridge c1 is +4 -> darkened water idx 3
const proRes = ME.paintRei2D(proSamples, 1);
ok(proRes.grid[1][1][1] === MA.tileFor("grass", 0) &&
   proRes.grid[3][3][1].charCodeAt(0) - MA.MAT_BASE.grass >= 2 &&
   proRes.grid[3][5][1] === MA.WATER_TILES[3],
  "Rei 2D Pro renders 8-block topographic contours, direct-south overhang shadow & NW cast shadow on water");

// 0-read live engine swap in hudTick (Surface mode avoids auto-view overhead probe)
quietCfg.mapView = 1;
quietCfg.mapProjection = 1;
blocks = 0;
HUD.hudTick(still, ++system.currentTick, [still]);
ok(!blocks && M.renderMapHud(still, quietCfg, M.MINI[0], "circle").engine === "rei2d", "engine swap to Rei 2D is instant and read-free");
quietCfg.mapProjection = 0;
blocks = 0;
HUD.hudTick(still, ++system.currentTick, [still]);
ok(!blocks && M.renderMapHud(still, quietCfg, M.MINI[0], "circle").engine === "relief", "engine swap back to 2.5D is instant and read-free");

// Zoo 2-step glass-dome descent (even/odd drop parity + 1-block short grass)
const dome = new World();
dome.id = "test:zoo_dome";
let domeReads = 0;
dome.base = (x, y, z) => {
  if (x === 0 && z === 0) return y === 82 ? "minecraft:glass" : y > 64 ? "minecraft:air" : y === 64 ? "minecraft:grass_block" : "minecraft:stone";
  if (x === 1 && z === 0) return y === 82 ? "minecraft:glass" : y > 65 ? "minecraft:air" : y === 65 ? "minecraft:grass_block" : "minecraft:stone";
  if (x === 2 && z === 0) return y === 65 ? "minecraft:short_grass" : y === 64 ? "minecraft:grass_block" : y < 64 ? "minecraft:stone" : "minecraft:air";
  return y < 64 ? "minecraft:stone" : "minecraft:air";
};
const domeGetBlock = dome.getBlock.bind(dome);
dome.getBlock = (pos) => { domeReads++; return domeGetBlock(pos); };
dome.getTopmostBlock = ({ x, z }) => {
  const ty = x === 2 ? 65 : 82;
  return domeGetBlock({ x, y: ty, z });
};
const domeCounts = [];
for (const colX of [0, 1, 2]) {
  domeReads = 0;
  const g = settle(dome, () => M.terrainGrid(dome, 65, 1, 1, colX, 0, 1));
  domeCounts.push({ colX, reads: domeReads, grass: isGrassTile(g[0][0][1]) });
}
ok(domeCounts.every((d) => d.grass) && domeCounts[0].reads <= 13 && domeCounts[1].reads <= 13 && domeCounts[2].reads <= 2,
  `2-step glass descent resolves exact grass (reads: ${domeCounts.map((d) => `${d.colX}=${d.reads}`).join(", ")})`);

const diagJson = JSON.parse(PD.formatPackDiagJson(pl));
const prevProj = cfg.mapProjection;
cfg.mapProjection = 1;
const diagRei = JSON.parse(PD.formatPackDiagJson(pl));
cfg.mapProjection = prevProj;
ok(diagJson.hud.engine === "relief" && diagRei.hud.engine === "rei2d" &&
  diagJson.hud.projection === "2.5D" && diagJson.hud.shape === "Round" && diagJson.hud.frameStyle === "White HUD" &&
  diagJson.hud.edgeTrack === true && diagJson.hud.compass === true,
  "engine, projection, shape, frameStyle, edgeTrack & compass diagnostics");
ok(diagJson.pack === PD.PACK_VERSION && diagJson.hud.zoom === 1 && typeof diagJson.hud.cache === "number" && diagJson.spawns && diagJson.zoo,
  "pack_diag JSON reports the version, hud.zoom & hud.cache");

// Menu dimension/zoom fallback hints & unified 2.5D Diorama label
const netherWorld = new World();
netherWorld.id = "minecraft:nether";
const netherPlayer = mkPlayer("nether_menu", netherWorld, 0, 0);
Object.assign(CFG.getCfg(netherPlayer), { minimap: true, mapView: 1, mapZoom: 1, mapProjection: 0 });
globalThis.__shown = [];
globalThis.__answers = [];
MENU.openMapMenu(netherPlayer);
await Promise.resolve();
system.__flush();
const nMenu = globalThis.__shown[0];
ok(ME.SURFACE_ENGINES[0].label === "2.5D Diorama" &&
   nMenu?.title === "§q§6§rMinimap & Full Map" && nMenu.buttons.some((b) => b.includes("Map Signs")) &&
   nMenu?.body?.includes("Rei 2D in Nether") && nMenu?.body?.includes("2.5D") &&
   nMenu?.buttons?.some((b) => b.includes("Zoom: §bClose") && b.includes("37 blocks across")) &&
   nMenu?.buttons?.some((b) => b.includes("Shape:")) &&
   nMenu?.buttons?.some((b) => b.includes("Border:")),
  "Nether 12-card MAP_PAGE body, Zoom, Shape & Border cards accurately report saved 2.5D with Rei 2D in Nether fallback");

const owWorld = new World();
owWorld.id = "minecraft:overworld";
const z3Player = mkPlayer("z3_menu", owWorld, 0, 0);
Object.assign(CFG.getCfg(z3Player), { minimap: true, mapView: 1, mapZoom: 3, mapProjection: 0 });
globalThis.__shown = [];
globalThis.__answers = [];
MENU.openMapMenu(z3Player);
await Promise.resolve();
system.__flush();
const z3Menu = globalThis.__shown[0];
ok(z3Menu?.body?.includes("Rei 2D at Middle"),
  "Middle zoom: Overworld MAP_PAGE body accurately reports Rei 2D fallback");

// ---------------------------------------------------------------- accuracy against an engine-like getTopmostBlock
// Measured on Bedrock 1.26.71: skips liquids, leaves, snow layers and carpet, and starts at the second argument.
{
  const MW = await import("./scripts/map_work.js");
  const HUD = await import("./scripts/hud.js");
  const FX = await import("./scripts/screenfx.js");
  const SKIPPED = /air$|water|lava|leaves|snow_layer|carpet/;
  const engineWorld = (id, typeAt) => {
    const edits = new Map();
    const block = (x, y, z) => {
      const typeId = "minecraft:" + (edits.get(`${x},${y},${z}`) ?? typeAt(x, y, z));
      return { typeId, x, y, z, isAir: typeId === "minecraft:air", isLiquid: /water|lava/.test(typeId), isSolid: !SKIPPED.test(typeId) };
    };
    return {
      id, ents: [], reads: 0, heightRange: { min: -64, max: 320 },
      getBlock({ x, y, z }) { this.reads++; return block(x, y, z); },
      getTopmostBlock({ x, z }, from = 130) {
        this.reads++;
        for (let y = Math.min(130, from); y >= 40; y--) { const b = block(x, y, z); if (!SKIPPED.test(b.typeId)) return b; }
        return undefined;
      },
      getEntities() { return this.ents; },
      edit(x, y, z, type) {
        edits.set(`${x},${y},${z}`, type);
        globalThis.__fire("after", "playerPlaceBlock", { block: { dimension: this, location: { x, y, z } } });
      },
    };
  };
  const flat = (x, y) => y < 64 ? "stone" : y === 64 ? "grass_block" : "air";
  const matOf = (glyph) => Object.keys(MA.MAT_BASE).find((k) => glyph.codePointAt(0) - MA.MAT_BASE[k] >= 0 && glyph.codePointAt(0) - MA.MAT_BASE[k] < 4)
    ?? (MA.WATER_TILES.includes(glyph) ? "water" : "?");
  const settle = (id, draw) => {
    draw();
    for (let i = 0; i < 100; i++) { system.currentTick++; if (!MW.advancePlane(id)) break; }
    system.currentTick += 3;
    return draw();
  };
  const topOf = (id, typeAt) => {
    const world = engineWorld(id, typeAt);
    return matOf(settle(world, () => M.terrainGrid(world, 65, 1, 1, 0, 0, 1))[0][0][1]);
  };

  const missed = [];
  for (let roof = 78; roof <= 85; roof++) for (let floor = 66; floor < roof - 1; floor++) {
    const got = topOf(`t:floor_${roof}_${floor}`, (x, y) => y === roof ? "glass" : y === floor ? "oak_planks" : flat(x, y));
    if (got !== "wood_oak") missed.push(roof - floor);
  }
  ok(!missed.length, "A one-block floor under glass is found at every distance (missed: " + missed.length + ")");
  ok(topOf("t:snow", (x, y) => y === 65 ? "snow_layer" : y === 64 ? "dirt" : flat(x, y)) === "snow" &&
     topOf("t:leaves", (x, y) => y === 65 ? "oak_leaves" : flat(x, y)).startsWith("leaves"),
    "Snow layers and leaves lying on the ground keep their own colour");
  ok(topOf("t:sea", (x, y) => y === 60 ? "glass" : y > 60 && y <= 70 ? "water" : y <= 50 ? "stone" : "air") === "water" &&
     topOf("t:tall", (x, y) => y === 110 ? "glass" : flat(x, y)) === "grass",
    "Glass on the sea bed stays under water, and a glass roof 46 blocks up still shows the ground");

  const base = { ...CFG.getCfg(mkPlayer("acc_cfg", new World(), 0, 0)), mapView: 1, mapShape: 2, mapPointer: 0, mapSpawn: false, mapEntityStyle: 0, mapContext: false, mapProjection: 1, minimap: true };
  const cellOf = (text, glyph) => text.split("\n").flatMap((row, r) => [...row].flatMap((g, c) => g === glyph ? [`${r},${c}`] : [])).join(" ");
  const { cellsOf: signCells } = await import("./sign_reader.mjs");
  const aligned = [[2, 1], [2, 5], [3, 1], [4, 2]].every(([zoom, at]) => {
    const world = engineWorld(`t:mark_${zoom}_${at}`, flat);
    const p = mkPlayer(`mark_${zoom}_${at}`, world, 0.5, 0.5);
    const cfg = { ...base, mapZoom: zoom };
    const draw = () => M.renderMapHud(p, cfg, M.MINI[0], "square").gridText;
    settle(p.id, draw);
    CFG.setWaypoint(p, { x: at, y: 64, z: at });
    const pin = signCells(M.renderMapHud(p, cfg, M.MINI[0], "square").signs)[0], half = (M.MINI[0].cols - 1) / 2;
    const mark = `${Math.round(pin.r) + half},${Math.round(pin.c) + half}`;
    CFG.setWaypoint(p, null);
    world.ents.push({ id: "cow", typeId: "minecraft:cow", isValid: true, dimension: world, location: { x: at + 0.5, y: 65, z: at + 0.5 }, hasComponent: () => true, getComponent: () => undefined });
    cfg.mapEntityStyle = 2;
    system.currentTick += 5;
    const mob = cellOf(draw(), MA.RADAR.passive);
    return mark !== "" && mark === mob;
  });
  ok(aligned, "A waypoint and a mob on the same block share one cell at 2x, 3x and 4x");

  const plateau = engineWorld("t:rim", (x, y, z) => y <= (z > 5 ? 74 : 64) ? "stone" : "air");
  const rimPlayer = mkPlayer("rim", plateau, 0.5, 0.5);
  const rim = settle("rim", () => M.renderMapHud(rimPlayer, { ...base, mapProjection: 0, mapZoom: 1 }, M.MINI[0], "circle").gridText);
  ok(!Object.values(MA.FACES).flat().some((face) => rim.split("\n").slice(25).join("").includes(face)),
    "The round southern rim of flat ground draws no wall");

  const cave = engineWorld("t:cave", (x, y, z) => (x + 2 * z) % 7 === 0 && y > 8 ? "air" : (x * 7 + y * 5 + z * 3) % 41 === 0 ? "iron_ore" : "stone");
  const climber = mkPlayer("climber", cave, 0.5, 0.5);
  const scan = () => SN.renderSonarHud(climber, base, system.currentTick, M.MINI[0], "circle", [], false).gridText;
  climber.location = { x: 0.5, y: 24, z: 0.5 };
  settle("climber", scan);
  for (let i = 0; i < 12; i++) {
    system.currentTick++;
    climber.location = { x: 0.5 + (i % 3), y: 24 + [2, 5, 3, 9, 4, 1][i % 6], z: 0.5 + (i >> 2) };
    cave.edit(2 + (i % 4), 25 + (i % 5), i % 3, i % 2 ? "diamond_ore" : "air");
    scan();
  }
  const warm = settle("climber", scan);
  MW.resetPlanes();
  ok(warm === settle("climber", scan), "The Scanner after climbing and digging equals a fresh scan");

  const farm = engineWorld("t:farm", flat);
  for (let i = 0; i < 150; i++) farm.ents.push({ id: "drop" + i, typeId: "minecraft:item", location: { x: 1 + i * 0.01, y: 65, z: 1 }, hasComponent: () => false });
  farm.ents.push({ id: "creeper", typeId: "minecraft:creeper", location: { x: 9, y: 65, z: 9 }, hasComponent: () => true });
  farm.getEntities = (q) => q.closest ? farm.ents.slice(0, q.closest) : farm.ents;
  ok(MB.nearbyMobs(mkPlayer("farmer", farm, 0.5, 0.5), 64).some((e) => e.id === "creeper"), "A pile of 150 drops does not hide a creeper from the radar");

  const crowd = [0, 1, 2, 3].map((i) => mkPlayer("crowd_" + i, engineWorld("t:crowd_" + i, (x, y) => y < 64 ? "stone" : "air"), 0.5, 0.5));
  let worst = 0;
  for (let i = 0; i < 6; i++) {
    system.currentTick++;
    for (const p of crowd) { p.dimension.reads = 0; M.renderMapHud(p, { ...base, mapZoom: 1 }, M.MINI[2], "square"); }
    worst = Math.max(worst, crowd.reduce((n, p) => n + p.dimension.reads, 0));
  }
  ok(worst > 0 && worst <= 1280, "Four players arriving together share one read budget (" + worst + ")");

  const fxWorld = engineWorld("t:fx", flat), fxPlayer = mkPlayer("fx_titles", fxWorld, 0.5, 0.5);
  Object.assign(CFG.getCfg(fxPlayer), base, { mobHp: 0 });
  let titles = 0, most = 0;
  fxPlayer.onScreenDisplay = { ...fxPlayer.onScreenDisplay, setTitle() { titles++; }, setActionBar() {} };
  for (let i = 0; i < 40; i++) {
    system.currentTick++;
    if (i === 20) FX.flash(fxPlayer.id, system.currentTick);
    fxPlayer.location = { x: 0.5 + i * 0.6, y: 65, z: 0.5 };
    titles = 0;
    HUD.hudTick(fxPlayer, system.currentTick, [fxPlayer]);
    most = Math.max(most, titles);
  }
  ok(most === 1, "At most one title per tick, so no HUD frame is swallowed (" + most + ")");
}

// ---------------------------------------------------------------- UI Lab v1 assertions
{
  const WH = await import("./scripts/wheel.js");
  const DP = await import("./scripts/ddui_probe.js");
  const HUD = await import("./scripts/hud.js");

  // Chrome assets & 9-slice JSON descriptors
  const uiAssets = ["qol_dialog_bg", "qol_pill_bg", "qol_card_on", "qol_card_world", "qol_card_danger", "qol_tab_active", "qol_dock_btn"];
  const rawAssets = ["qol_wheel_bg", "qol_hud_btn", "qol_hud_btn_pressed"];
  ok(uiAssets.every((n) => existsSync(`${RP}/textures/ui/${n}.png`) && existsSync(`${RP}/textures/ui/${n}.json`)) &&
     rawAssets.every((n) => existsSync(`${RP}/textures/ui/${n}.png`)),
    "UI Lab: all 10 chrome PNGs and 7 nine-slice JSONs exist");

  // HUD floating Slot-9 button + Fullmap close X button + Jade pill + actionbar guard
  const hb = hud.qol_hud_btn;
  const hbMap = hb?.button_mappings?.find?.((m) => m.to_button_id === "button.slot_9");
  const fc = hud.qol_fullmap_close_btn;
  const fcMap = fc?.button_mappings?.find?.((m) => m.to_button_id === "button.slot_9");
  ok(hb?.type === "button" && hb.focus_enabled === false &&
     hb.default_focus_precedence === 10 && hb.always_handle_pointer === true &&
     hb.consume_event === true && hb.prevent_touch_input === true &&
     !hb.collection_name && hb.collection_index === undefined &&
     hbMap?.from_button_id === "button.menu_select" && hbMap.mapping_type === "pressed" &&
     hbMap.consume_event === true && hbMap.button_up_right_of_first_refusal === undefined &&
     JSON.stringify(hb.bindings).includes("§d§1") && JSON.stringify(hb.bindings).includes("qolmapHRh") &&
     fc?.type === "button" && fc.layer === 58 && fc.prevent_touch_input === true &&
     fc.always_handle_pointer === true && fc.consume_event === true &&
     fc.default_focus_precedence === 10 && fc.focus_enabled === false &&
     JSON.stringify(fc.size) === "[24,24]" && JSON.stringify(fc.offset) === "[124,28]" &&
     !fc.collection_name && fcMap?.from_button_id === "button.menu_select" &&
     fcMap.consume_event === true && fcMap.button_up_right_of_first_refusal === undefined &&
     JSON.stringify(fc.bindings).includes("qolmapHRh"),
    "UI Lab: qol_hud_btn & qol_fullmap_close_btn set prevent_touch_input=true and map to button.slot_9");
  ok(!hud.qol_jade_pill &&
     hud["qol_jade_pill@hud.hud_actionbar_text"]?.visible?.includes("§q§j§r") &&
     JSON.stringify(hud.qol_jade_area?.bindings).includes("qolmapHRh") &&
     hud.hud_actionbar_text?.visible === "(($atext - '§q§j') = $atext)" && hud.hud_actionbar_text.$atext === "$actionbar_text" && !("$ahead" in hud.hud_actionbar_text),
    "UI Lab: qol_jade_area factory host & hud_actionbar_text §q§j guard: no format and no 'not' in the line above the hotbar, which failed on a phone");

  // server_form.json multi-zone tabs, dock, semantic overlays, anims, wheel & codex
  const hasVarInArray = (node) => {
    if (Array.isArray(node)) return node.some((item) => (typeof item === "string" && item.startsWith("$")) || hasVarInArray(item));
    if (node && typeof node === "object") return Object.values(node).some(hasVarInArray);
    return false;
  };
  const noVarInArrays = !hasVarInArray(sf);
  const noFillScroll = JSON.stringify(sf.qol_grid_panel).includes('["100%","100%"]') &&
    !JSON.stringify(sf.qol_grid_panel).includes('"fill"') &&
    !JSON.stringify(sf.qol_codex_panel).includes('"fill"');
  const fixedBars = JSON.stringify(sf.qol_tab_item?.size) === '["25%",28]' &&
    JSON.stringify(sf.qol_dock_item?.size) === '["25%",28]';
  const cellSizes = JSON.stringify(sf.qol_grid_card?.size) === '["100%",48]' &&
    JSON.stringify(sf.qol_codex_card?.size) === '["100%",60]';
  const customTitles = sf["qol_grid_dialog@common_dialogs.main_panel_no_buttons"]?.$use_custom_title_control === true &&
    sf["qol_grid_dialog@common_dialogs.main_panel_no_buttons"]?.$custom_title_label === "server_form.qol_grid_title_label" &&
    sf["qol_codex_dialog@common_dialogs.main_panel_no_buttons"]?.$use_custom_title_control === true &&
    sf["qol_codex_dialog@common_dialogs.main_panel_no_buttons"]?.$custom_title_label === "server_form.qol_codex_title_label";
  const formTextBound = JSON.stringify(sf.qol_grid_scrolling_content).includes('"#form_text"') &&
    JSON.stringify(sf.qol_codex_scrolling_content).includes('"#form_text"') &&
    sf["qol_list_dialog@common_dialogs.main_panel_no_buttons"]?.$child_control === "server_form.qol_list_panel" &&
    JSON.stringify(sf.qol_list_panel).includes("qol_dialog_bg");
  const wheelMountsOk = JSON.stringify(sf.qol_wheel_dialog?.size) === "[334,226]" &&
    [...Array(6).keys()].every((i) => {
      const m = sf.qol_wheel_dialog?.controls?.find((c) => c[`qol_wheel_mount_${i}`])?.[`qol_wheel_mount_${i}`];
      const it = sf[`qol_wheel_item_${i}`];
      const ct = sf[`qol_wheel_content_${i}`];
      const sbg = ct?.controls?.find((c) => c.slot_bg)?.slot_bg;
      return m?.type === "stack_panel" && m.factory?.control_name === `server_form.qol_wheel_item_${i}` &&
        JSON.stringify(it?.size) === (i % 3 ? "[88,48]" : "[138,34]") && JSON.stringify(it).includes(`§w${i}`) &&
        sbg?.texture === "textures/ui/qol_wheel_key" && sbg?.layer === 9;
    }) && !JSON.stringify(sf.qol_wheel_dialog).includes("wheel_slots_panel");
  ok(sf.qol_anim_slide?.anim_type === "offset" && sf.qol_anim_fade?.anim_type === "alpha" &&
     noVarInArrays && noFillScroll && fixedBars && cellSizes && customTitles && formTextBound && wheelMountsOk &&
     sf.qol_tab_item && sf.qol_dock_item && sf.qol_semantic_overlays &&
     sf["qol_codex_dialog@common_dialogs.main_panel_no_buttons"] && sf.long_form?.controls?.some((c) => Object.keys(c)[0].startsWith("qol_codex_form@")) &&
     sf.long_form?.controls?.some((c) => Object.keys(c)[0].startsWith("qol_wheel_form")),
    "UI Lab v2: server_form fixes arrays, fill collapse, 25% bars, cell sizes, custom titles, list chrome & 6 factory wheel mounts");

  // Every menu ICON() reference resolves to an actual PNG in RP/textures/ui/menu/
  const menuSrc = readFileSync(`${BP}/scripts/menu.js`, "utf8");
  const missingIcons = [...menuSrc.matchAll(/ICON\("([^"]+)"\)/g)].map((m) => m[1]).filter((n) => !existsSync(`${RP}/textures/ui/menu/${n}.png`));
  ok(missingIcons.length === 0, `UI Lab: all menu.js ICON() assets exist (missing=${missingIcons.join(",")})`);

  // Quick Wheel & nested Map Modes sub-wheel with safe Slot 5, "stay" mode switching & Back button
  const ww = new World();
  const wpPlayer = mkPlayer("wheel_p", ww, 10, 20);
  wpPlayer.location = { x: 10, y: 70, z: 20 };
  globalThis.__shown = [];
  globalThis.__answers = [
    () => ({ canceled: false, selection: 1 }), // Map Modes -> opens sub-wheel
    () => ({ canceled: false, selection: 0 }), // Auto -> stays in Map Modes sub-wheel!
    () => ({ canceled: false, selection: 10 }), // Back (the hub) -> returns to Quick Wheel
    () => ({ canceled: true }),
  ];
  MENU.openQuickWheel(wpPlayer);
  for (let i = 0; i < 8; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const qw0 = globalThis.__shown[0];
  const mw1 = globalThis.__shown[1];
  const mwStay = globalThis.__shown[2];
  const qw2 = globalThis.__shown[3];
  ok(qw0?.title === "§q§w§rQuick Wheel" && qw0.buttons?.length === 11 &&
     qw0.buttons.every((b, i) => b.startsWith(`§w${i > 9 ? "h" : i}`)) &&
     qw0.buttons[5] === "§w5§rFull Menu" &&
     new Set(qw0.icons).size === 11 &&
     mw1?.title === "§q§w§r§7Quick Wheel > §fMap Options" && /^§w0§rAuto §aON\n§7Now: (Surface|Cave View)$/.test(mw1.buttons?.[0]) &&
     mw1.buttons?.[7] === "§w7§rZoom\n§bClose" && mw1.buttons?.[1] === "§w1§rSurface\n§7Always" &&
     mw1.buttons?.[10] === "§wh§rBack" && mw1.buttons?.[9]?.startsWith("§w9§rCorner\n§b") &&
     mwStay?.title === "§q§w§r§7Quick Wheel > §fMap Options" &&
     qw2?.title === "§q§w§rQuick Wheel",
    "UI Lab v2.2: Quick Wheel slot 5 is safe Full Menu, Map Modes uses fixed slots, View toggle, Corner & Back in the hub");

  const fakeMount = {
    id: "m_wheel_1", typeId: "qol:solifuge", location: { x: 12, y: 70, z: 20 }, dimension: ww,
    props: { "qol:waiting": false, "qol:stage": 2 }, events: [],
    hasTag: () => false, getDynamicProperty: () => undefined,
    getProperty(k) { return this.props[k]; },
    setProperty(k, v) { this.props[k] = v; },
    triggerEvent(ev) { this.events.push(ev); },
    getComponent: (k) => (k === "minecraft:health" ? { currentValue: 18, effectiveMax: 24 } : undefined),
  };
  globalThis.__shown = [];
  globalThis.__answers = [() => ({ canceled: false, selection: 0 })]; // Stay
  WH.openMountWheel(wpPlayer, fakeMount, { MOUNTS: { "qol:solifuge": { name: "solifuge", food: new Set(["minecraft:beef"]), hint: "Test hint" } }, spotFor: () => ({ x: 11, y: 70, z: 20 }), setWaypoint: CFG.setWaypoint });
  await Promise.resolve(); system.__flush();
  const mwFollowing = globalThis.__shown[0];
  globalThis.__shown = [];
  globalThis.__answers = [() => ({ canceled: true })];
  WH.openMountWheel(wpPlayer, fakeMount, { MOUNTS: { "qol:solifuge": { name: "solifuge", food: new Set(["minecraft:beef"]), hint: "Test hint" } }, spotFor: () => ({ x: 11, y: 70, z: 20 }), setWaypoint: CFG.setWaypoint });
  await Promise.resolve(); system.__flush();
  const mwWaiting = globalThis.__shown[0];
  ok(mwFollowing?.title === "§q§w§rsolifuge" && mwFollowing.buttons[0].includes("Following") &&
     !mwFollowing.buttons.some((b) => b.includes("Ability")) &&
     mwFollowing.buttons.length === 5 && mwWaiting?.buttons[0].includes("Waiting") &&
     fakeMount.props["qol:waiting"] === true && fakeMount.events.includes("qol:wait"),
    "UI Lab v2.2: openMountWheel shows honest Following/Waiting labels and leaves out an Ability it has not");

  // Map Preset cycling (5 modes: Auto -> 2.5D Surface -> 2.5D HD -> Rei 2D -> Cave Scanner -> Auto)
  Object.assign(CFG.getCfg(wpPlayer), { minimap: true, mapView: 0, mapProjection: 0, mapZoom: 1 });
  const pr1 = MENU.cycleMapPreset(wpPlayer);
  const pr2 = MENU.cycleMapPreset(wpPlayer);
  const pr3 = MENU.cycleMapPreset(wpPlayer);
  const zTactical = CFG.getCfg(wpPlayer).mapZoom;
  const pr4 = MENU.cycleMapPreset(wpPlayer);
  const pr5 = MENU.cycleMapPreset(wpPlayer);
  ok(pr1.id === "explore" && pr2.id === "hd" && pr3.id === "tactical" && zTactical === 1 && pr4.id === "scanner" && pr5.id === "auto",
    "UI Lab v2.2: cycleMapPreset cycles Auto -> 2.5D Surface -> 2.5D HD -> Rei 2D (1x) -> Cave Scanner -> Auto");

  // Slot-9 springback bridge + springback even when debounced + non-menu item ignored
  wpPlayer.selectedSlotIndex = 2;
  system.currentTick += 20;
  globalThis.__shown = [];
  const ignored = MENU.handleHotbarSlotSelect({ player: wpPlayer, newSlotSelected: 8, previousSlotSelected: 2, itemStack: { typeId: "minecraft:dirt" } });
  const fired = MENU.handleHotbarSlotSelect({ player: wpPlayer, newSlotSelected: 8, previousSlotSelected: 2, itemStack: { typeId: MENU.MENU_ITEM } });
  wpPlayer.selectedSlotIndex = 8;
  const debounced = MENU.handleHotbarSlotSelect({ player: wpPlayer, newSlotSelected: 8, previousSlotSelected: 2, itemStack: { typeId: MENU.MENU_ITEM } });
  ok(!ignored && fired && !debounced && wpPlayer.selectedSlotIndex === 2 && globalThis.__shown[0]?.title === "§q§w§rQuick Wheel",
    "UI Lab v2.2: Slot-9 springback opens wheel, springs back even during debounce & ignores non-menu items");

  // Xaero ▲/▼ elevation deltas in contextLines
  CFG.setWaypoint(wpPlayer, { name: "High", dim: ww.id, x: 10, y: 86, z: 30 });
  const ctxUp = M.contextLines(wpPlayer, CFG.getCfg(wpPlayer), "Surface", 0);
  CFG.setWaypoint(wpPlayer, { name: "Low", dim: ww.id, x: 10, y: 54, z: 30 });
  const ctxDn = M.contextLines(wpPlayer, CFG.getCfg(wpPlayer), "Surface", 0);
  CFG.setWaypoint(wpPlayer, null);
  ok(ctxUp.includes("▲+16") && ctxDn.includes("▼-16"), `UI Lab: contextLines shows ▲/▼ Y-delta (${ctxUp} | ${ctxDn})`);

  // Jade actionbar wrap & Pack Diagnostics perf/uiCaps
  const jw = new World();
  jw.base = (x, y) => y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air";
  const jp = mkPlayer("jade_p", jw, 0.5, 0.5);
  jp.location = { x: 0.5, y: 65, z: 0.5 };
  jp.getEntitiesFromViewDirection = () => [{ entity: { id: "cow1", typeId: "minecraft:cow", nameTag: "", hasTag: () => false, hasComponent: () => false, getComponent: (k) => (k === "minecraft:health" ? { currentValue: 10, effectiveMax: 10 } : undefined) } }];
  let lastActionBar = "";
  jp.onScreenDisplay = { ...jp.onScreenDisplay, setTitle() {}, setActionBar(t) { lastActionBar = String(t); } };
  Object.assign(CFG.getCfg(jp), { minimap: true, mobHp: 2, jadeHud: true, giantMap: false });
  system.currentTick += 2;
  if ((system.currentTick & 1) !== 0) system.currentTick++;
  HUD.hudTick(jp, system.currentTick, [jp]);
  const pdJson = JSON.parse(PD.formatPackDiagJson(jp));
  const caps = DP.probeUiCaps();
  ok(lastActionBar.startsWith("§q§j§r"), `UI Lab: Jade wraps mob HP actionbar (${lastActionBar})`);
  ok(pdJson.hud?.perf && typeof pdJson.hud.perf.p95Ms === "number" && typeof pdJson.hud.perf.pace === "number" &&
     pdJson.uiCaps && typeof caps.customForm === "boolean" && typeof caps.multiButtonRow === "boolean",
    "UI Lab: Pack Diagnostics includes hud.perf ms metrics & uiCaps DDUI probe");

  // Multi-zone tabs & dock present on ALL 2-column grid pages + fixed 4-tab layout
  const gridPagesOk = [];
  for (const label of ["Map", "Settings", "World & Cheats"]) {
    globalThis.__shown = [];
    globalThis.__answers = [(form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.replace(/§./g, "") === label) })];
    MENU.openMenu(wpPlayer);
    for (let i = 0; i < 6; i++) await new Promise((r) => setTimeout(r, 5));
    const wantTitle = label === "Map" ? "Minimap & Full Map" : label;
    const pg = globalThis.__shown.find((s) => s.title.replace(/^§q§\d§r/, "") === wantTitle);
    const tabs = (pg?.buttons ?? []).filter((b) => b.startsWith("§T") || b.startsWith("§t"));
    const dock = (pg?.buttons ?? []).filter((b) => b.startsWith("§d"));
    gridPagesOk.push(Boolean(pg && tabs.length === 4 && dock.length === 4));
  }
  for (const [tabLabel, childLabel] of [
    ["Settings", "Playstyle Presets"],
    ["Settings", "Events & Chaos"],
    ["World & Cheats", "Zoo & Worlds"],
    ["World & Cheats", "Ecosystem & Spawns [World]"],
  ]) {
    globalThis.__shown = [];
    globalThis.__answers = [
      (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.replace(/§./g, "") === tabLabel) }),
      (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes(childLabel)) }),
    ];
    MENU.openMenu(wpPlayer);
    for (let i = 0; i < 8; i++) await new Promise((r) => setTimeout(r, 5));
    const pg = globalThis.__shown.find((s) => s.title.replace(/^§q§\d§r/, "") === childLabel);
    const tabs = (pg?.buttons ?? []).filter((b) => b.startsWith("§T") || b.startsWith("§t"));
    const dock = (pg?.buttons ?? []).filter((b) => b.startsWith("§d"));
    gridPagesOk.push(Boolean(pg && tabs.length === 4 && dock.length === 4));
  }
  ok(gridPagesOk.every(Boolean), `UI Lab v2.2: all 7 tab/sub-grid pages emit 4 tabs & 4 dock buttons (${gridPagesOk.join(",")})`);

  // Fullmap renders 81x61 and suppresses idiot-meter face tokens while normal minimap keeps them
  const fxBigWorld = new World();
  fxBigWorld.base = (x, y) => y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air";
  const fxBigP = mkPlayer("fullmap_fx", fxBigWorld, 0.5, 0.5);
  fxBigP.location = { x: 0.5, y: 65, z: 0.5 };
  const fxSent = [];
  fxBigP.onScreenDisplay = { ...fxBigP.onScreenDisplay, setTitle(t, o) { fxSent.push({ t, s: o?.subtitle ?? "" }); }, setActionBar() {} };
  IDIOT.idiotForget(fxBigP.id);
  IDIOT.addIdiot(fxBigP, 80, "test", fxBigP.location);
  Object.assign(CFG.getCfg(fxBigP), { minimap: true, giantMap: true, mapView: 1, mapZoom: 1, mobHp: 0, idiotMeter: true });
  HUD.hudForget(fxBigP.id);
  HUD.hudTick(fxBigP, ++system.currentTick, [fxBigP]);
  const hugeMsg = fxSent.at(-1);
  const hugeGridRows = hugeMsg ? hugeMsg.t.slice(9).split("\n").length : 0;
  const faceRe = /§[0-9]§[a-e]/;
  ok(hugeMsg?.t.startsWith("qolmapHRh") && hugeGridRows === 61 && !faceRe.test(hugeMsg.s),
    `UI Lab v2: Fullmap renders 81x61 (${hugeGridRows} rows) & suppresses idiot face tokens`);

  // Android Screenshot Telemetry Card & Content Log JSON export
  const card = PD.formatPackDiagCard(jp);
  let loggedDiag = "";
  const origWarn = console.warn;
  console.warn = (m) => { loggedDiag = String(m); };
  try { PD.logPackDiagJson(jp); } finally { console.warn = origWarn; }
  ok(card.includes("Perf:") && card.includes("UI Caps:") && card.includes("Spawns:") && card.includes("Zoo:") &&
     loggedDiag.startsWith("[QOL_DIAG_JSON] ") && JSON.parse(loggedDiag.slice(16)).v === 2,
    "UI Lab v2: formatPackDiagCard & logPackDiagJson export Android telemetry cleanly");

  // Stack-panel columns & wheel close/backdrop controls (zero type: "grid" or nonexistent close_button)
  const sfRaw = readFileSync(`${RP}/ui/server_form.json`, "utf8");
  const stackColumnsAndWheelOk =
    !sfRaw.includes('"type": "grid"') && !sfRaw.includes("common_buttons.close_button") &&
    JSON.stringify(sf["qol_grid_card_left@server_form.qol_grid_card"]).includes("§w§8") &&
    JSON.stringify(sf["qol_grid_card_right@server_form.qol_grid_card"]).includes("§w§9") &&
    [0, 1, 2, 3].every((i) => Boolean(sf[`qol_codex_card_${i}@server_form.qol_codex_card`])) &&
    JSON.stringify(sf.qol_grid_scrolling_content).includes('"bottom_pad"') &&
    JSON.stringify(sf.qol_codex_scrolling_content).includes('"bottom_pad"') &&
    !JSON.stringify(sf.qol_wheel_dialog).includes('"wheel_backdrop') &&
    !JSON.stringify(sf.qol_wheel_dialog).includes('"wheel_absorber') &&
    JSON.stringify(sf.qol_wheel_dialog).includes('"wheel_close@common_buttons.dark_content_button"') &&
    JSON.stringify(sf.qol_wheel_dialog).includes('"button.menu_exit"') &&
    JSON.stringify(sf.dynamic_button).includes("$pressed_button_texture") &&
    JSON.stringify(sf.qol_semantic_overlays).includes("[World]");
  ok(stackColumnsAndWheelOk, "Round 3: server_form.json uses §w§8/§w§9 columns, translucent wheel (no backdrop/absorber) & pressed overrides");

  // Merge-readiness: groupedMobs honors custom m.icon from zoo_data.js (v2.64.0+ / fossil Baryonyx portraits)
  const customMobGroup = MENU.groupedMobs([{ id: "qol:alien_cat", name: "Alien Cat", icon: "textures/ui/tome/alien_cat" }]);
  const customMob = customMobGroup.flatMap((f) => f.items).find((it) => it.id === "qol:alien_cat");
  ok(customMob?.icon === "textures/ui/tome/alien_cat", "UI Lab v2.1: groupedMobs honors custom m.icon portrait path");

  // Scanner stair-step deep-ore pass uses calm read budget (<=220 reads/tick) and matches a fresh scan
  const MW2 = await import("./scripts/map_work.js");
  let stReads = 0;
  const stWorld = {
    id: "test:stairs_calm",
    heightRange: { min: 0, max: 128 },
    getBlock({ x, y, z }) {
      stReads++;
      if ((x + 2 * z) % 7 === 0 && y > 8) return { typeId: "minecraft:air", isAir: true };
      if ((x * 7 + y * 5 + z * 3) % 41 === 0) return { typeId: "minecraft:iron_ore" };
      return { typeId: "minecraft:stone" };
    },
    getTopmostBlock() { stReads++; return { typeId: "minecraft:stone", y: 64 }; },
    getEntities() { return []; },
  };
  const stP = mkPlayer("st_calm", stWorld, 0.5, 0.5);
  const stCfg = { ...CFG.getCfg(stP), mapView: 2, mapShape: 0, mapPointer: 0, mapEntityStyle: 0, mapContext: false };
  stP.location = { x: 0.5, y: 24, z: 0.5 };
  const stScan = () => SN.renderSonarHud(stP, stCfg, system.currentTick, M.MINI[0], "circle", [], false).gridText;
  stScan();
  for (let i = 0; i < 60; i++) { system.currentTick++; if (!MW2.advancePlane("st_calm")) break; }
  // Step up one stair block: pass 0 outlines quickly, then pass 1 deep-ore scan paces calmly!
  stP.location = { x: 1.5, y: 25, z: 0.5 };
  system.currentTick++;
  stReads = 0;
  stScan();
  const detailTicks = [];
  for (let i = 0; i < 40; i++) {
    system.currentTick++;
    stReads = 0;
    const busy = MW2.advancePlane("st_calm");
    if (!busy) break;
    if (stReads > 0) detailTicks.push(stReads);
  }
  const stWarm = stScan();
  MW2.resetPlanes();
  stScan();
  for (let i = 0; i < 60; i++) { system.currentTick++; if (!MW2.advancePlane("st_calm")) break; }
  const stFresh = stScan();
  const calmTail = detailTicks.slice(2);
  ok(stWarm === stFresh && calmTail.length >= 4 && calmTail.every((r) => r <= 220),
    `UI Lab v2.1: Scanner stair detail pass stays calm (ticks=${detailTicks.join(",")}) & matches fresh scan`);

  // ---------------------------------------------------------------- UI Lab v2.2 regression suite
  const EV = await import("./scripts/events.js");
  const SP = await import("./scripts/spawns.js");

  // 1. Safe gameplay defaults
  const freshDef = mkPlayer("safe_def", ww, 0, 0);
  CFG.forgetCfg(freshDef.id);
  const dc = CFG.getCfg(freshDef);
  ok(dc.gestures === true && dc.mapSlice === false && dc.sonarPing === false,
    "Round 1: defaults set gestures=true, mapSlice=false, sonarPing=false");

  // 2. qol_hud_btn (§d§1) gated strictly on Slot 9 holding qol:mod_menu
  let slot9Item = null;
  const s9World = new World();
  s9World.base = (x, y) => y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air";
  const s9P = mkPlayer("slot9_gate", s9World, 0.5, 0.5);
  s9P.getComponent = (k) => (k === "minecraft:inventory" ? { container: { getItem: (i) => (i === 8 ? slot9Item : null) } } : undefined);
  const s9Sent = [];
  s9P.onScreenDisplay = { ...s9P.onScreenDisplay, setTitle(t, o) { s9Sent.push({ t, s: o?.subtitle ?? "" }); }, setActionBar() {} };
  Object.assign(CFG.getCfg(s9P), { minimap: true, hudButton: true, mobHp: 0 });
  HUD.hudForget(s9P.id);
  HUD.hudTick(s9P, ++system.currentTick, [s9P]);
  const emptyHasBtn = s9Sent.at(-1)?.s.includes("§d§1");
  slot9Item = { typeId: "minecraft:dirt" };
  HUD.hudTick(s9P, ++system.currentTick, [s9P]);
  const dirtHasBtn = s9Sent.at(-1)?.s.includes("§d§1");
  slot9Item = { typeId: MENU.MENU_ITEM };
  HUD.hudTick(s9P, ++system.currentTick, [s9P]);
  const menuHasBtn = s9Sent.at(-1)?.s.includes("§d§1");
  slot9Item = null;
  HUD.hudTick(s9P, ++system.currentTick, [s9P]);
  const removedHasBtn = s9Sent.at(-1)?.s.includes("§d§1");
  ok(emptyHasBtn && !dirtHasBtn && menuHasBtn && removedHasBtn,
    `UI Lab v2.2: §d§1 emitted when Slot 9 holds qol:mod_menu or is empty (${emptyHasBtn},${dirtHasBtn},${menuHasBtn},${removedHasBtn})`);

  // 3. Event banner clears active Jade pill with §q§j§j & suppresses it; losing target sends §q§j§j once; gesturesV2 migration
  const bnActions = [];
  jp.onScreenDisplay = { ...jp.onScreenDisplay, setTitle() {}, setActionBar(t) { bnActions.push(String(t)); } };
  system.currentTick += 2;
  if ((system.currentTick & 1) !== 0) system.currentTick++;
  EV.showBanner(jp.id, system.currentTick, 0);
  HUD.hudTick(jp, system.currentTick, [jp]);
  ok(bnActions.includes("§q§j§j") && !bnActions.some((t) => t.startsWith("§q§j§r")),
    `Round 2: active event banner clears active Jade pill with §q§j§j & suppresses it (${JSON.stringify(bnActions)})`);

  // Losing target (e.g. hit adds qol_bar) clears active Jade pill once with §q§j§j
  let mobVisible = true;
  const jvP = mkPlayer("jade_vanish", jw, 0.5, 0.5);
  jvP.location = { x: 0.5, y: 65, z: 0.5 };
  jvP.getEntitiesFromViewDirection = () => (mobVisible
    ? [{ entity: { id: "cow2", typeId: "minecraft:cow", nameTag: "", hasTag: () => false, hasComponent: () => false, getComponent: (k) => (k === "minecraft:health" ? { currentValue: 10, effectiveMax: 10 } : undefined) } }]
    : []);
  const jvActions = [];
  jvP.onScreenDisplay = { ...jvP.onScreenDisplay, setTitle() {}, setActionBar(t) { jvActions.push(String(t)); } };
  Object.assign(CFG.getCfg(jvP), { minimap: true, mobHp: 2, jadeHud: true, giantMap: false });
  HUD.hudForget(jvP.id);
  system.currentTick += 2;
  if ((system.currentTick & 1) !== 0) system.currentTick++;
  HUD.hudTick(jvP, system.currentTick, [jvP]);
  HUD.hudTick(jvP, system.currentTick + 2, [jvP]); // unchanged inside 20t -> throttled
  mobVisible = false;
  HUD.hudTick(jvP, system.currentTick + 4, [jvP]); // target vanished -> sends §q§j§j once
  HUD.hudTick(jvP, system.currentTick + 6, [jvP]); // already cleared -> silent
  ok(jvActions.length === 2 && jvActions[0].startsWith("§q§j§r") && jvActions[1] === "§q§j§j",
    `Round 2: Jade throttles unchanged text & clears vanished target once with §q§j§j (${JSON.stringify(jvActions)})`);

  // One-time gesturesV2 migration flips saved 2.66.0 gestures:false -> true, keeps explicit post-V2 false
  const migOld = mkPlayer("mig_old", ww, 0, 0);
  migOld.setDynamicProperty("qol:cfg", JSON.stringify({ gestures: false, allOn: true }));
  CFG.forgetCfg(migOld.id);
  const migNew = mkPlayer("mig_new", ww, 0, 0);
  migNew.setDynamicProperty("qol:cfg", JSON.stringify({ gestures: false, allOn: true, gesturesV2: true }));
  CFG.forgetCfg(migNew.id);
  ok(CFG.getCfg(migOld).gestures === true && CFG.getCfg(migNew).gestures === false,
    "Round 2: gesturesV2 migrates old saved false -> true once while keeping post-V2 false");

  // 4. Fullmap toggles ON <-> OFF across Play, Map, Dock, Quick Wheel & auto-closes on player damage
  MENU.initMenu();
  const fmP = mkPlayer("fm_toggle", ww, 0, 0);
  CFG.forgetCfg(fmP.id);
  globalThis.__answers = [(form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Full Map")) })];
  MENU.openMenu(fmP);
  for (let i = 0; i < 4; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const fmOn = CFG.getCfg(fmP).giantMap === true;
  globalThis.__shown = [];
  globalThis.__answers = [(form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Close Map")) })];
  MENU.openMenu(fmP);
  for (let i = 0; i < 4; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const fmOffDock = CFG.getCfg(fmP).giantMap === false;
  globalThis.__answers = [(form) => ({ canceled: false, selection: 2 })];
  MENU.openQuickWheel(fmP);
  for (let i = 0; i < 4; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const fmWheelOn = CFG.getCfg(fmP).giantMap === true;
  globalThis.__answers = [(form) => ({ canceled: false, selection: 2 })];
  MENU.openQuickWheel(fmP);
  for (let i = 0; i < 4; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const fmWheelOff = CFG.getCfg(fmP).giantMap === false;
  CFG.getCfg(fmP).giantMap = true;
  globalThis.__fire("after", "entityHurt", { hurtEntity: fmP });
  const fmHurtOff = CFG.getCfg(fmP).giantMap === false;
  ok(fmOn && fmOffDock && fmWheelOn && fmWheelOff && fmHurtOff,
    `UI Lab v2.2: Fullmap toggles ON/OFF cleanly & closes on damage (${fmOn},${fmOffDock},${fmWheelOn},${fmWheelOff},${fmHurtOff})`);

  // 5. Dock Sort stays on current sub-page & Codex Families Back returns to World & Cheats
  globalThis.__shown = [];
  globalThis.__answers = [
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("World & Cheats")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Zoo & Worlds")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b === "§dSort") }),
    () => ({ canceled: true }),
  ];
  MENU.openMenu(wpPlayer);
  for (let i = 0; i < 8; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const stayedTitle = globalThis.__shown.at(-1)?.title?.replace(/^§q§\d§r/, "");
  globalThis.__shown = [];
  globalThis.__answers = [
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("World & Cheats")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Spawn Mobs")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Kings")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b === "§dFamilies") }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Back")) }),
    () => ({ canceled: true }),
  ];
  MENU.openMenu(wpPlayer);
  for (let i = 0; i < 12; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const famBackTitle = globalThis.__shown.at(-1)?.title?.replace(/^§q§\d§r/, "");
  ok(stayedTitle === "Zoo & Worlds" && famBackTitle === "World & Cheats",
    `UI Lab v2.2: dock Sort stays (${stayedTitle}) & Codex Families Back returns to World & Cheats (${famBackTitle})`);

  // 6. Master Spawns [World] & Events & Chaos require MessageFormData confirmation
  SP.saveSpawnCfg({ enabled: true, rate: 2, off: {} });
  globalThis.__messages = [];
  globalThis.__messageAnswers = [() => ({ canceled: false, selection: 1 })]; // Cancel
  globalThis.__answers = [
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("World & Cheats")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Ecosystem")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Master Spawns")) }),
    () => ({ canceled: true }),
  ];
  MENU.openMenu(wpPlayer);
  for (let i = 0; i < 10; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const cancelKept = SP.getSpawnCfg().enabled === true && globalThis.__messages.length === 1;
  globalThis.__messageAnswers = [() => ({ canceled: false, selection: 0 })]; // Confirm
  globalThis.__answers = [
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("World & Cheats")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Ecosystem")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Master Spawns")) }),
    () => ({ canceled: true }),
  ];
  MENU.openMenu(wpPlayer);
  for (let i = 0; i < 10; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const confirmFlipped = SP.getSpawnCfg().enabled === false;
  SP.saveSpawnCfg({ enabled: true, rate: 2, off: {} });
  CFG.getCfg(wpPlayer).schizo = true;
  globalThis.__messages = [];
  globalThis.__messageAnswers = [() => ({ canceled: false, selection: 1 })]; // Cancel chaos
  globalThis.__answers = [
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Settings")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Events & Chaos")) }),
    (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Events & Chaos")) }),
    () => ({ canceled: true }),
  ];
  MENU.openMenu(wpPlayer);
  for (let i = 0; i < 10; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const chaosCancelKept = CFG.getCfg(wpPlayer).schizo === true && globalThis.__messages.length === 1;
  ok(cancelKept && confirmFlipped && chaosCancelKept,
    `UI Lab v2.2: [World] Spawns & Chaos master require confirmation (${cancelKept},${confirmFlipped},${chaosCancelKept})`);

  // 7. Clock is vanilla & Compass only toggles minimap visibility preserving shape/size
  const itemP = mkPlayer("item_rules", ww, 0, 0);
  Object.assign(CFG.getCfg(itemP), { minimap: true, mapShape: 1, mapSize: 2 });
  globalThis.__shown = [];
  globalThis.__fire("after", "itemUse", { source: itemP, itemStack: { typeId: "minecraft:clock" } });
  await Promise.resolve(); system.__flush();
  const clockSilent = globalThis.__shown.length === 0;
  itemP.isSneaking = true;
  globalThis.__fire("after", "itemUse", { source: itemP, itemStack: { typeId: "minecraft:compass" } });
  const compOff = CFG.getCfg(itemP).minimap === false && CFG.getCfg(itemP).mapShape === 1 && CFG.getCfg(itemP).mapSize === 2;
  globalThis.__fire("after", "itemUse", { source: itemP, itemStack: { typeId: "minecraft:compass" } });
  const compOn = CFG.getCfg(itemP).minimap === true && CFG.getCfg(itemP).mapShape === 1 && CFG.getCfg(itemP).mapSize === 2;
  ok(clockSilent && compOff && compOn,
    `UI Lab v2.2: clock stays vanilla & compass toggles visibility preserving layout (${clockSilent},${compOff},${compOn})`);

  // 8. showPackDiagnostics retries on UserBusy
  globalThis.__shown = [];
  let diagCalls = 0;
  globalThis.__answers = [
    () => { diagCalls++; return { canceled: true, cancelationReason: "UserBusy" }; },
    () => { diagCalls++; return { canceled: true, cancelationReason: "UserClosed" }; },
  ];
  let diagBacked = false;
  PD.showPackDiagnostics(wpPlayer, () => { diagBacked = true; });
  for (let i = 0; i < 6; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  ok(diagCalls === 2 && diagBacked,
    `UI Lab v2.2: showPackDiagnostics retries on UserBusy (${diagCalls},${diagBacked})`);

  // 9. Creaturepedia §q§f specimen ficha template + 10 rendered King portraits
  const fichaKeys = [
    "qol_ficha_title_label",
    "qol_ficha_dialog@common_dialogs.main_panel_no_buttons",
    "qol_ficha_panel",
    "qol_ficha_hero_item",
    "qol_ficha_hero_content",
    "qol_ficha_body_content",
  ];
  const hasFichaRoute = sf.long_form?.controls?.some((c) => Object.keys(c)[0].startsWith("qol_ficha_form@"));
  const hasAllFichaKeys = fichaKeys.every((k) => Boolean(sf[k]));
  const fichaNoFill = !JSON.stringify(sf.qol_ficha_panel).includes('"fill"') &&
    !JSON.stringify(sf.qol_ficha_hero_item).includes('"fill"') &&
    !JSON.stringify(sf.qol_ficha_hero_content).includes('"fill"') &&
    !JSON.stringify(sf.qol_ficha_body_content).includes('"fill"');
  const kingPortraits = [
    "look_therizinosaurus_canon",
    "look_therizinosaurus_canon_tragopan",
    "look_therizinosaurus_condor",
    "look_therizinosaurus_cassowary",
    "look_therizinosaurus_crane",
    "look_baryonyx_concept",
    "look_baryonyx_concept_river",
    "look_baryonyx_concept_mud",
    "look_baryonyx_fossil_mix",
  ];
  const missingPortraits = kingPortraits.filter((n) => !existsSync(`${RP}/textures/ui/tome/${n}.png`));
  ok(hasFichaRoute && hasAllFichaKeys && fichaNoFill && missingPortraits.length === 0,
    `Creaturepedia: §q§f ficha template valid & 9 King portraits present (missing=${missingPortraits.join(",") || "none"})`);

  // ---------------------------------------------------------------- Round 3 regression suite
  // 1. ModalFormData undefined slots from header/divider/label must never shift fields (e.g. mapPointer -> boolean)
  const shiftP = mkPlayer("modal_shift", ww, 0, 0);
  CFG.forgetCfg(shiftP.id);
  globalThis.__modals = [];
  globalThis.__answers = [(form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes("Map Settings")) })];
  // Matches: hdr, mapProjection (dropdown index 0=Rei 2D, 1=2.5D, 2=2.5D HD), div, hdr, mapPointer, mapTap, mapDrag, deathTrail, div, hdr, mapCoords, mapContext
  globalThis.__modalAnswers = [() => ({
    canceled: false,
    formValues: [undefined, 0, undefined, undefined, 1, false, true, true, undefined, undefined, false, true],
  })];
  MENU.openMapMenu(shiftP);
  for (let i = 0; i < 6; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const scfg = CFG.getCfg(shiftP);
  ok(scfg.mapSharp === null && scfg.mapProjection === 1 && scfg.mapTap === false && scfg.mapDrag === true && scfg.mapPointer === 1 && scfg.mapCoords === false && scfg.mapContext === true,
    `Round 3: ModalFormData undefined slots do not shift Map Settings fields (proj=${scfg.mapProjection}, ptr=${scfg.mapPointer})`);

  // 2. Crosshair texture, §a§g token, menu/zoom.png & Fullmap top clearance
  const chWorld = new World();
  chWorld.base = (x, y) => y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air";
  const chP = mkPlayer("crosshair_p", chWorld, 0.5, 0.5);
  chP.location = { x: 0.5, y: 65, z: 0.5 };
  const chSent = [];
  chP.onScreenDisplay = { ...chP.onScreenDisplay, setTitle(t, o) { chSent.push({ t, s: o?.subtitle ?? "" }); }, setActionBar() {} };
  Object.assign(CFG.getCfg(chP), { minimap: true, giantMap: false, mapPointer: 1, mapView: 1, mapZoom: 1, mobHp: 0 });
  HUD.hudForget(chP.id);
  HUD.hudTick(chP, ++system.currentTick, [chP]);
  const chControl = byChild(hud.qol_map_tr_c?.controls, "crosshair");
  ok(chSent.at(-1)?.s.includes("§a§g") && chControl?.texture === "textures/ui/qol_map_crosshair" &&
     JSON.stringify(chControl?.bindings).includes("§a§g") &&
     existsSync(`${RP}/textures/ui/qol_map_crosshair.png`) &&
     existsSync(`${RP}/textures/ui/menu/zoom.png`) &&
     hud.qol_map_huge?.offset?.[1] === 28 && hud.qol_bar_hr_h?.offset?.[1] === 170,
    `Round 3: crosshair emits §a§g, textures exist & Fullmap clears HUD button (y=${hud.qol_map_huge?.offset?.[1]}, bar=${hud.qol_bar_hr_h?.offset?.[1]})`);

  // 3. Zoo (0,0) quartz cross-rib surrounded by glass dome stays "over"; solid cave (including y=0 roof) stays "sonar"
  const ribWorld = new World();
  ribWorld.id = "test:zoo_rib_auto";
  ribWorld.base = (x, y, z) => {
    if (y === 85 && (x === 0 || z === 0)) return "minecraft:quartz_block"; // X-rib intersection at (0,0)
    if (y === 85) return "minecraft:glass";
    return y < 65 ? "minecraft:stone" : "minecraft:air";
  };
  ribWorld.getTopmostBlock = ({ x, z }) => ({ typeId: (x === 0 || z === 0) ? "minecraft:quartz_block" : "minecraft:glass", y: 85 });
  const ribP = mkPlayer("rib_p", ribWorld, 0, 0);
  const ribSpots = [[0, 0], [3, 0], [-3, 0], [0, 3], [0, -3]];
  const ribViews = ribSpots.map(([rx, rz]) => {
    M.mapForget(ribP.id);
    ribP.location = { x: rx + 0.5, y: 65, z: rz + 0.5 };
    return M.pickView(ribP, { mapView: 0 });
  });
  const caveWorld = new World();
  caveWorld.id = "test:real_cave_y0";
  caveWorld.heightRange = { min: -64, max: 128 };
  caveWorld.base = (x, y) => (y >= 0 ? "minecraft:stone" : y <= -5 ? "minecraft:stone" : "minecraft:air");
  caveWorld.getTopmostBlock = () => ({ typeId: "minecraft:stone", y: 40 });
  const caveP = mkPlayer("cave_y0_p", caveWorld, 0, 0);
  caveP.location = { x: 0.5, y: -2, z: 0.5 };
  const caveView = M.pickView(caveP, { mapView: 0 });
  ok(ribViews.every((v) => v === "over") && caveView === "sonar",
    `Round 3: Zoo X-rib stays over across 5 hub spots (${ribViews.join(",")}) & y=0 solid cave switches to sonar (${caveView})`);

  // 4. Instant 1-action Fullmap close via Slot-9 HUD button, Compass (with debounce) & look-up+sneak gesture
  const G = await import("./scripts/gestures.js");
  const exP = mkPlayer("exit_fullmap", ww, 0, 0);
  Object.assign(CFG.getCfg(exP), { minimap: true, giantMap: true, hudButton: true, gestures: true });
  exP.selectedSlotIndex = 1;
  system.currentTick += 20;
  globalThis.__shown = [];
  MENU.handleHotbarSlotSelect({ player: exP, newSlotSelected: 8, previousSlotSelected: 1, itemStack: { typeId: MENU.MENU_ITEM } });
  const slot9Closed = CFG.getCfg(exP).giantMap === false && exP.selectedSlotIndex === 1 && globalThis.__shown.length === 0;
  CFG.getCfg(exP).giantMap = true;
  globalThis.__fire("after", "itemUse", { source: exP, itemStack: { typeId: "minecraft:compass" } });
  const compClosed = CFG.getCfg(exP).giantMap === false && CFG.getCfg(exP).minimap === true;
  globalThis.__fire("after", "itemUse", { source: exP, itemStack: { typeId: "minecraft:compass" } });
  const compDebounced = CFG.getCfg(exP).minimap === true;
  system.currentTick += 12;
  globalThis.__fire("after", "itemUse", { source: exP, itemStack: { typeId: "minecraft:compass" } });
  const compAfterDelay = CFG.getCfg(exP).minimap === false;
  CFG.getCfg(exP).minimap = true;
  CFG.getCfg(exP).giantMap = true;
  exP.isSneaking = false;
  exP.isOnGround = true;
  exP.getVelocity = () => ({ x: 0, y: 0, z: 0 });
  exP.getRotation = () => ({ x: -85, y: 0 });
  G.gestureTick(exP, ++system.currentTick);
  exP.isSneaking = true;
  globalThis.__shown = [];
  G.gestureTick(exP, ++system.currentTick);
  const gestClosed = CFG.getCfg(exP).giantMap === false && globalThis.__shown.length === 0;
  const overlayLayersOk = sf.qol_semantic_overlays?.controls?.every((c) => Object.values(c)[0]?.layer === 0);
  const hudNoCircular = !/from\s+["']\.\/pack_diag\.js["']/.test(readFileSync(`${BP}/scripts/hud.js`, "utf8"));
  ok(slot9Closed && compClosed && compDebounced && compAfterDelay && gestClosed && overlayLayersOk && hudNoCircular,
    `Round 3: Fullmap close (${slot9Closed},${compClosed},${compDebounced},${compAfterDelay},${gestClosed}), overlays layer=0 (${overlayLayersOk}) & acyclic hud.js (${hudNoCircular})`);
}

// ---------------------------------------------------------------- Round 4 regressions (Android v2.68.0 QR + Video 4)
{
  const { world } = await import("@minecraft/server");
  const G = await import("./scripts/gestures.js");
  const SP = await import("./scripts/spawns.js");
  const NS = await import("./scripts/nests.js");
  const TR = await import("./scripts/trail.js");
  const U = await import("./scripts/util.js");

  // 1. Quick Wheel 6-slot hub, Slot-9 empty/other/Fullmap-off behavior, Fullmap moves off Slot 9 & look-down gesture
  const r4w = new World();
  r4w.id = "minecraft:overworld";
  r4w.base = (x, y) => (y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air");
  const r4P = mkPlayer("r4_wheel", r4w, 0, 0);
  Object.assign(CFG.getCfg(r4P), { minimap: true, giantMap: false, hudButton: true, gestures: true });
  r4P.selectedSlotIndex = 2;
  system.currentTick += 20;
  globalThis.__shown = [];
  globalThis.__answers = [
    (form) => ({ canceled: false, selection: 4 }), // Gear & Tools
    () => ({ canceled: true }),
  ];
  const emptyOpened = MENU.handleHotbarSlotSelect({ player: r4P, newSlotSelected: 8, previousSlotSelected: 2, itemStack: undefined });
  for (let i = 0; i < 4; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const rootForm = globalThis.__shown[0];
  const gearForm = globalThis.__shown[1];
  const emptyOk = emptyOpened === true && r4P.selectedSlotIndex === 2 &&
    rootForm?.title?.startsWith("§q§w§r") && rootForm?.buttons?.length === 11 &&
    rootForm.buttons.some((b) => b.includes("Gear & Tools")) &&
    rootForm.buttons.some((b) => b.includes("World & Cheats")) &&
    rootForm.buttons.some((b) => b.includes("Creaturepedia")) &&
    gearForm?.buttons?.length === 11 && gearForm.buttons[10].includes("Back");

  globalThis.__shown = [];
  globalThis.__answers = [
    (form) => ({ canceled: false, selection: 0 }), // World & Cheats
    () => ({ canceled: true }),
  ];
  system.currentTick += 20;
  r4P.isSneaking = false;
  r4P.isOnGround = true;
  r4P.getVelocity = () => ({ x: 0, y: 0, z: 0 });
  r4P.getRotation = () => ({ x: 85, y: 0 });
  G.gestureTick(r4P, ++system.currentTick);
  r4P.isSneaking = true;
  G.gestureTick(r4P, ++system.currentTick);
  for (let i = 0; i < 4; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const gestRoot = globalThis.__shown[0];
  const worldsForm = globalThis.__shown[1];
  const gestWheelOk = gestRoot?.title?.startsWith("§q§w§r") && gestRoot?.buttons?.length === 11 &&
    worldsForm?.buttons?.length === 11 && worldsForm.buttons[10].includes("Back");

  globalThis.__shown = [];
  r4P.selectedSlotIndex = 3;
  system.currentTick += 20;
  const swordIgnored = MENU.handleHotbarSlotSelect({ player: r4P, newSlotSelected: 8, previousSlotSelected: 3, itemStack: { typeId: "minecraft:diamond_sword" } }) === false &&
    globalThis.__shown.length === 0;

  // Fullmap closes even with hudButton=false and a non-menu item in Slot 9
  Object.assign(CFG.getCfg(r4P), { giantMap: true, hudButton: false });
  r4P.selectedSlotIndex = 4;
  system.currentTick += 20;
  const closedAny = MENU.handleHotbarSlotSelect({ player: r4P, newSlotSelected: 8, previousSlotSelected: 4, itemStack: { typeId: "minecraft:diamond_sword" } }) === true &&
    CFG.getCfg(r4P).giantMap === false && r4P.selectedSlotIndex === 4;

  // Opening Fullmap while Slot 9 is selected bumps selectedSlotIndex off Slot 9
  Object.assign(CFG.getCfg(r4P), { giantMap: false, hudButton: true });
  r4P.selectedSlotIndex = 8;
  globalThis.__answers = [(form) => ({ canceled: false, selection: 2 })];
  MENU.openQuickWheel(r4P);
  for (let i = 0; i < 4; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const bumpedOff9 = CFG.getCfg(r4P).giantMap === true && r4P.selectedSlotIndex === 0;
  ok(emptyOk && gestWheelOk && swordIgnored && closedAny && bumpedOff9,
    `Round 4: Quick Wheel hubs, empty Slot-9, ignore sword, unconditional Fullmap close, bump off Slot 9 & look-down (${emptyOk},${gestWheelOk},${swordIgnored},${closedAny},${bumpedOff9})`);

  // 2. Tower of Babel moss-on-masonry shows masonry while natural moss-on-dirt stays moss
  M.mapClearCache();
  const bWorld = new World();
  bWorld.id = "test:babel_moss";
  bWorld.heightRange = { min: -64, max: 320 };
  bWorld.base = (x, y) => {
    if (y < 69) return "minecraft:stone";
    if (y === 69) return x === 0 ? "minecraft:orange_terracotta" : "minecraft:dirt";
    if (y === 70) return (x === 0 || x === 2) ? "minecraft:moss_block" : "minecraft:air";
    return "minecraft:air";
  };
  bWorld.getTopmostBlock = (p) => (p.x === 0 || p.x === 2)
    ? { typeId: "minecraft:moss_block", y: 70 }
    : { typeId: "minecraft:dirt", y: 69 };
  const bGrid = settle(bWorld, () => M.terrainGrid(bWorld, 71, 5, 1, 1, 0, 1));
  const cTerracotta = bGrid[0][1][1].charCodeAt(0);
  const cMoss = bGrid[0][3][1].charCodeAt(0);
  const babelMossOk = cTerracotta >= MA.MAT_BASE.orange_terracotta && cTerracotta < MA.MAT_BASE.orange_terracotta + 4 &&
    cMoss >= MA.MAT_BASE.moss && cMoss < MA.MAT_BASE.moss + 4;
  ok(babelMossOk,
    `Round 4: moss on terracotta shows masonry & moss on dirt stays moss (terra=${cTerracotta.toString(16)}, moss=${cMoss.toString(16)})`);

  // 3. paintRelief northern arc crescent (0 SONAR.unknown inside circle) & 1x single-block rise sunlit shade 0
  const slopeSamples = Array.from({ length: 37 }, (_, r) =>
    Array.from({ length: 37 }, (_, c) =>
      M.insideShape(c - 18, r - 18, 18, 18, "circle")
        ? { mat: "grass", y: 50 + r, water: false }
        : null
    )
  );
  const unkCount = (zoom) => {
    const res = MR.paintRelief(slopeSamples, zoom, true);
    let n = 0;
    for (let r = 0; r < 37; r++) for (let c = 0; c < 37; c++) {
      if (M.insideShape(c - 18, r - 18, 18, 18, "circle") && res.grid[r][c][1] === MA.SONAR.unknown) n++;
    }
    return n;
  };
  const unk1 = unkCount(1), unk2 = unkCount(2);
  const stepSamples = Array.from({ length: 5 }, () =>
    Array.from({ length: 5 }, () => ({ mat: "grass", y: 64, water: false }))
  );
  stepSamples[1][2] = { mat: "grass", y: 65, water: false };
  stepSamples[2][2] = { mat: "grass", y: 65, water: false };
  const step1x = MR.paintRelief(stepSamples, 1, true);
  const stepLit = step1x.grid[2][2][1] === MA.tileFor("grass", 0);
  ok(unk1 === 0 && unk2 === 0 && stepLit,
    `Round 4: paintRelief northern arc has 0 unknown cells (z1=${unk1}, z2=${unk2}) & 1-block rise is sunlit at 1x (${stepLit})`);

  // 4. Three live Android warning guards: spawns-ev, nests, trail-particle
  SP.initSpawns();
  globalThis.__fire("after", "entitySpawn", {
    entity: { typeId: "qol:test_mob", isValid: false, get dimension() { throw new Error("invalid entity"); } },
    cause: "Spawned",
  });
  const noSpawnWarn = !U.getRecentWarnings().some(([t]) => t === "spawns-ev");
  const badDim = {
    getTopmostBlock: () => ({ get typeId() { throw new Error("unloaded"); }, y: 65 }),
    getBlock: () => undefined,
  };
  const nestRes = NS.raise(badDim, 0, 0);
  const trailWorld = new World();
  trailWorld.id = "test:trail_unloaded";
  trailWorld.heightRange = { min: -64, max: 320 };
  trailWorld.isChunkLoaded = () => false;
  const tp = mkPlayer("r4_trail", trailWorld, 0.5, 0.5);
  tp.location = { x: 0.5, y: 65, z: 0.5 };
  let puffs = 0;
  tp.spawnParticle = () => { puffs++; };
  tp.getComponent = () => undefined;
  U.setDeath(tp, { x: 50, y: 400, z: 0, dim: trailWorld.id, at: world.getAbsoluteTime() });
  CFG.getCfg(tp).deathTrail = true;
  TR.trailForget(tp.id);
  TR.trailTick(tp, 1);
  for (let i = 0; i < 6; i++) system.__flush();
  TR.trailTick(tp, 5);
  const noTrailWarn = puffs === 0 && !U.getRecentWarnings().some(([t]) => t === "trail-particle");
  ok(noSpawnWarn && nestRes === "unloaded" && noTrailWarn,
    `Round 4: warning guards clean (spawns=${noSpawnWarn}, nests=${nestRes}, trailPuffs=${puffs}, noTrailWarn=${noTrailWarn})`);
}

// ---------------------------------------------------------------- Round 5 regressions (Video 5 HUD/wheel/tabs)
{
  const WH5 = await import("./scripts/wheel.js");
  const HUD5 = await import("./scripts/hud.js");
  const w5 = new World();
  w5.id = "minecraft:overworld";
  w5.base = (x, y) => (y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air");
  const p5 = mkPlayer("r5_map_modes", w5, 0, 0);
  Object.assign(CFG.getCfg(p5), { minimap: false, mapView: 2, mapProjection: 1, mapZoom: 3, mapCorner: 0 });

  // 1. Map Options: Surface switches view only; dedicated Render slot (3) cycles Rei 2D -> 2.5D -> 2.5D HD -> Rei 2D keeping zoom; Corner cycles clockwise TL->TR->BR->BL->TL
  globalThis.__shown = [];
  globalThis.__answers = [
    () => ({ canceled: false, selection: 1 }), // Map Options
    () => ({ canceled: false, selection: 1 }), // Surface view only (keeps saved Rei 2D, zoom 3)
    () => ({ canceled: false, selection: 3 }), // Render: Rei 2D -> 2.5D (zoom stays 3 with fallback note)
    () => ({ canceled: false, selection: 3 }), // Render: 2.5D -> 2.5D HD (zoom stays 3 with HD 2D fallback note)
    () => ({ canceled: false, selection: 3 }), // Render: 2.5D HD -> Rei 2D
    () => ({ canceled: false, selection: 9 }), // Corner: 0 -> 1
    () => ({ canceled: false, selection: 9 }), // Corner: 1 -> 3
    () => ({ canceled: false, selection: 9 }), // Corner: 3 -> 2
    () => ({ canceled: false, selection: 9 }), // Corner: 2 -> 0
    () => ({ canceled: true }),
  ];
  MENU.openQuickWheel(p5);
  for (let i = 0; i < 20; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const afterModeForms = globalThis.__shown.slice(1);
  const cAfter = CFG.getCfg(p5);
  const caveBackOk = afterModeForms[1]?.buttons?.[3]?.includes("Render: §bRei 2D") &&
    afterModeForms[2]?.buttons?.[3]?.includes("Render: §b2.5D") && afterModeForms[2]?.buttons?.[3]?.includes("Zoom: Rei 2D") &&
    afterModeForms[3]?.buttons?.[3]?.includes("Render: §b2.5D HD") && afterModeForms[3]?.buttons?.[3]?.includes("Zoom: HD 2D");
  const cornerCycle = [5, 6, 7, 8].map((idx) => afterModeForms[idx]?.buttons?.[9]?.split("Corner\n§b")[1]);
  const cornerIcons = [5, 6, 7, 8].map((idx) => afterModeForms[idx]?.icons?.[9]?.split("/").at(-1));
  const viewToggleOk = caveBackOk && cAfter.minimap === true && cAfter.mapView === 1 && cAfter.mapProjection === 1 && cAfter.mapZoom === 3;
  const cornerOk = cAfter.mapCorner === 0 && cornerCycle.join(",") === "Top right,Bottom right,Bottom left,Top left" && cornerIcons.join(",") === "corner_tr,corner_br,corner_bl,corner_tl";

  // Nether explains temporary fallback on Render slot without losing saved choice, and still allows changing saved choice
  const nw5 = new World();
  nw5.id = "minecraft:nether";
  const np5 = mkPlayer("r5_nether", nw5, 0, 0);
  Object.assign(CFG.getCfg(np5), { minimap: true, mapView: 1, mapProjection: 0, mapZoom: 1 });
  globalThis.__shown = [];
  globalThis.__answers = [
    () => ({ canceled: false, selection: 1 }), // Map Options
    () => ({ canceled: false, selection: 1 }), // Surface stays Surface (never mutates render)
    () => ({ canceled: false, selection: 3 }), // Render cycles 2.5D -> 2.5D HD (shows Nether: HD 2D)
    () => ({ canceled: true }),
  ];
  MENU.openQuickWheel(np5);
  for (let i = 0; i < 10; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const netherRenderBefore = globalThis.__shown[1]?.buttons?.[3] ?? "";
  const netherRenderAfter = globalThis.__shown[3]?.buttons?.[3] ?? "";
  const netherNoop = netherRenderBefore.includes("Nether: Rei 2D") && netherRenderAfter.includes("Render: §b2.5D HD") && netherRenderAfter.includes("Nether: HD 2D") && CFG.getCfg(np5).mapProjection === 2;
  ok(viewToggleOk && cornerOk && netherNoop,
    `Round 5: Map Options Render slot (${viewToggleOk}), clockwise Corner (${cornerCycle.join(",")}), Nether fallback (${netherNoop})`);

  // 2. Mount wheel: the four orders in the grid, the ability on top
  const mkMount = (id) => ({
    id, typeId: "qol:solifuge", location: { x: 2, y: 65, z: 0 }, dimension: w5,
    props: { "qol:waiting": false, "qol:stage": 2 }, events: [],
    hasTag: () => false, getDynamicProperty: () => undefined,
    getProperty(k) { return this.props[k]; }, setProperty(k, v) { this.props[k] = v; },
    triggerEvent(ev) { this.events.push(ev); },
    getComponent: (k) => (k === "minecraft:health" ? { currentValue: 18, effectiveMax: 24 } : undefined),
  });
  globalThis.__shown = [];
  globalThis.__answers = [() => ({ canceled: true })];
  WH5.openMountWheel(p5, mkMount("m_no_ab"), { MOUNTS: { "qol:solifuge": { name: "solifuge", food: new Set(["minecraft:beef"]), hint: "h" } }, spotFor: () => ({ x: 1, y: 65, z: 0 }), setWaypoint: CFG.setWaypoint });
  for (let i = 0; i < 4; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const pNoAb = (globalThis.__shown[0]?.buttons ?? []).map((b) => b.slice(0, 3)).join(",");
  globalThis.__shown = [];
  globalThis.__answers = [() => ({ canceled: true })];
  WH5.openMountWheel(p5, mkMount("m_with_ab"), { MOUNTS: { "qol:solifuge": { name: "solifuge", food: new Set(["minecraft:beef"]), hint: "h", ability: () => {} } }, spotFor: () => ({ x: 1, y: 65, z: 0 }), setWaypoint: CFG.setWaypoint });
  for (let i = 0; i < 4; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const pWithAb = (globalThis.__shown[0]?.buttons ?? []).map((b) => b.slice(0, 3)).join(",");
  ok(pNoAb === "§w6,§w7,§w8,§w9,§wh" && pWithAb === "§w0,§w6,§w7,§w8,§w9,§wh",
    `Round 5: Mount wheel keeps fixed positions (${pNoAb} | ${pWithAb})`);

  // 3. the cross of the wheels inside another, in the title bar, 4 distinct tab icons, round/hex map vertical centering & §h§ plate token
  const sf5 = JSON.parse(readFileSync(`${RP}/ui/server_form.json`, "utf8"));
  const headClose = JSON.stringify(sf5.qol_wheel_dialog.controls.find((c) => c.wheel_head).wheel_head.controls.find((c) => c.head_close).head_close);
  const wcOk = headClose.includes('"size":[34,24]') && headClose.includes('"anchor_from":"right_middle"') && headClose.includes("button.menu_exit") && headClose.includes("(not ((#title_text - ' > ') = #title_text))");
  const tabContentOk = JSON.stringify(sf5.qol_tab_content).includes("#form_button_texture") &&
    JSON.stringify(sf5.qol_tab_content).includes("tab_icon_wrap");
  globalThis.__shown = [];
  globalThis.__answers = [() => ({ canceled: true })];
  MENU.openMenu(p5);
  for (let i = 0; i < 4; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 5)); }
  const playShown = globalThis.__shown[0];
  const tabIdxs = (playShown?.buttons ?? []).map((b, i) => (/^§[tT]/.test(b) ? i : -1)).filter((i) => i >= 0);
  const tabIcons = tabIdxs.map((i) => playShown?.icons?.[i]);
  const tabsIconOk = tabIcons.length === 4 && new Set(tabIcons).size === 4 &&
    tabIcons.every((ic) => ic && existsSync(`${RP}/${ic}.png`));
  const h5 = JSON.parse(readFileSync(`${RP}/ui/hud_screen.json`, "utf8"));
  const clipOff = (panel, clipKey) => {
    const entry = byChild(older(h5[panel]), clipKey);
    return entry?.controls?.[0]?.map_grid?.offset?.[1];
  };
  const centerOk = clipOff("qol_map_tr_c", "map_clip") === -1.081 &&
    clipOff("qol_map_tr_c", "map_clip_sq") === 0 &&
    clipOff("qol_map_huge", "map_clip") === 0;
  const hSent = [];
  p5.onScreenDisplay = { ...p5.onScreenDisplay, setTitle(t, o) { hSent.push(o?.subtitle ?? ""); }, setActionBar() {} };
  Object.assign(CFG.getCfg(p5), { minimap: true, mapCoords: true, mapCorner: 1, giantMap: false });
  HUD5.hudForget(p5.id);
  HUD5.hudTick(p5, ++system.currentTick, [p5]);
  const plateTokOk = hSent.some((s) => /§h§[1-8]/.test(s));
  ok(wcOk && tabContentOk && tabsIconOk && centerOk && plateTokOk,
    `Round 5: the cross in the title bar (${wcOk}), tab icons (${tabsIconOk},${tabContentOk}), centering (${centerOk}) & §h§ plate (${plateTokOk})`);
}

console.log(fails ? `\n${fails} FAILED` : "\nall passed");
process.exit(fails ? 1 : 0);
