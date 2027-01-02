// Comprehensive regression test for the 3-tier map renderer (Rei 2D Fast / 2.5D Diorama / 2.5D HD),
// visible Render selector in the Map Options wheel, Map Settings consistency, fallback handling,
// directional cast shadows without invented terrain, sticker alignment, pan parity, readout clearance, and performance bounds.
import { readFileSync } from "node:fs";
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
import { signsOn } from "./sign_reader.mjs";

const CFG = await import("./scripts/config.js");
const ME = await import("./scripts/map_engines.js");
const M = await import("./scripts/map.js");
const HUD = await import("./scripts/hud.js");
const MENU = await import("./scripts/menu.js");
const PAN = await import("./scripts/map_pan.js");
const D = await import("./scripts/map_ink_data.js");
const W = await import("./scripts/waypoints.js");
const hudJson = JSON.parse(readFileSync(`${process.env.QOL_RP}/ui/hud_screen.json`, "utf8"));

let fails = 0;
const ok = (cond, msg) => { if (!cond) fails++; console.log(`${cond ? "ok  " : "FAIL"} ${msg}`); };
const tick = async (n = 4) => { for (let i = 0; i < n; i++) { system.currentTick++; system.__flush(); await new Promise((r) => setTimeout(r, 0)); } };

// ---- 1. Saved choices & backwards compatibility (never silently force HD, preserve 0 relief / 1 Rei / stickers)
{
  const w = new World();
  const loadSaved = (id, savedObj) => {
    const p = mkPlayer(id, w, 0, 0);
    if (savedObj !== undefined) p.setDynamicProperty("qol:cfg", JSON.stringify(savedObj));
    CFG.forgetCfg(p.id);
    return CFG.getCfg(p);
  };
  const def = loadSaved("c_def", undefined);
  const s0 = loadSaved("c_s0", { mapProjection: 0, mapStickers: false, mapSharp: null });
  const s1 = loadSaved("c_s1", { mapProjection: 1, mapStickers: true, mapSharp: false });
  const s2 = loadSaved("c_s2", { mapProjection: 2, mapStickers: false });
  const legacySharp0 = loadSaved("c_ls0", { mapProjection: 0, mapSharp: true });
  const legacySharp1 = loadSaved("c_ls1", { mapProjection: 1, mapSharp: true });
  const badProj = loadSaved("c_bad", { mapProjection: 99 });

  ok(def.mapProjection === 0 && !ME.sharpFor(def), "default stays 2.5D Diorama (0), never silently forces HD");
  ok(s0.mapProjection === 0 && s0.mapStickers === false && s0.mapSharp === null, "saved 0 (2.5D) and points mode (mapStickers=false) preserved");
  ok(s1.mapProjection === 1 && s1.mapStickers === true && !ME.sharpFor(s1), "saved 1 (Rei 2D) and stickers mode preserved");
  ok(s2.mapProjection === 2 && s2.mapStickers === false && ME.sharpFor(s2), "saved 2 (2.5D HD) and points mode preserved");
  ok(legacySharp0.mapProjection === 2 && legacySharp0.mapSharp === null, "legacy mapSharp=true on 2.5D migrates cleanly to 2.5D HD (2)");
  ok(legacySharp1.mapProjection === 1 && legacySharp1.mapSharp === null && !ME.sharpFor(legacySharp1), "legacy mapSharp=true on Rei 2D stays Rei 2D with no 4th mode");
  ok(badProj.mapProjection === 0, "out-of-range saved mapProjection clamps safely to default 0");
}

// ---- 2. Three-way wheel switch, reopen persistence, Map Settings consistency, and distinct view/zoom/render
{
  const w = new World();
  w.id = "minecraft:overworld";
  w.base = (x, y) => (y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air");
  const p = mkPlayer("wheel_trio", w, 0, 0);
  p.location = { x: 0.5, y: 65, z: 0.5 };
  CFG.forgetCfg(p.id);
  const c = CFG.getCfg(p);
  Object.assign(c, { minimap: true, mapView: 0, mapProjection: 0, mapZoom: 1 });

  // Open Quick Wheel -> Map Options -> tap Render 3 times -> Back -> Close
  globalThis.__shown = [];
  globalThis.__answers = [
    (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.includes("Map Options")) }),
    () => ({ canceled: false, selection: 3 }), // 2.5D (0) -> 2.5D HD (2)
    () => ({ canceled: false, selection: 3 }), // 2.5D HD (2) -> Rei 2D (1)
    () => ({ canceled: false, selection: 3 }), // Rei 2D (1) -> 2.5D (0)
    () => ({ canceled: false, selection: 3 }), // 2.5D (0) -> 2.5D HD (2) and keep it saved
    () => ({ canceled: false, selection: 10 }), // Back hub -> Quick Wheel
    () => ({ canceled: true }),
  ];
  MENU.openQuickWheel(p);
  await tick(24);
  const m0 = globalThis.__shown[1];
  const m1 = globalThis.__shown[2];
  const m2 = globalThis.__shown[3];
  const m3 = globalThis.__shown[4];
  const m4 = globalThis.__shown[5];
  ok(
    m0.buttons[3].includes("Render: §b2.5D") && m0.buttons[3].includes("Next: 2.5D HD") &&
    m1.buttons[3].includes("Render: §b2.5D HD") && m1.buttons[3].includes("Next: Rei 2D") &&
    m2.buttons[3].includes("Render: §bRei 2D") && m2.buttons[3].includes("Next: 2.5D") &&
    m3.buttons[3].includes("Render: §b2.5D") && m4.buttons[3].includes("Render: §b2.5D HD") &&
    c.mapProjection === 2 && c.mapView === 0 && c.mapZoom === 1,
    "wheel slot 3 cycles 2.5D -> 2.5D HD -> Rei 2D -> 2.5D with clear current state and next step, leaving view & zoom untouched",
  );

  // Reopen wheel after config reload from dynamic property: choice persists
  CFG.forgetCfg(p.id);
  globalThis.__shown = [];
  globalThis.__answers = [
    (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.includes("Map Options")) }),
    () => ({ canceled: true }),
  ];
  MENU.openQuickWheel(p);
  await tick(10);
  ok(CFG.getCfg(p).mapProjection === 2 && globalThis.__shown[1]?.buttons?.[3]?.includes("Render: §b2.5D HD"),
    "reopening wheel after reload preserves saved 2.5D HD choice");

  // Map Settings form matches wheel choice (index 2 = 2.5D HD) and switching back to Rei 2D (index 0) updates wheel too
  globalThis.__shown = [];
  globalThis.__modals = [];
  globalThis.__answers = [
    (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.includes("Map Settings")) }),
    () => ({ canceled: true }),
  ];
  globalThis.__modalAnswers = [() => ({ canceled: false, formValues: [undefined, 0, undefined, undefined, 2, true, true, true, undefined, undefined, true, true] })];
  MENU.openMapMenu(p);
  await tick(12);
  const dd = globalThis.__modals[0]?.controls?.find((x) => x[0] === "dd");
  ok(dd && dd[2].length === 3 && dd[3]?.defaultValueIndex === 2 && CFG.getCfg(p).mapProjection === 1,
    "Map Settings shows 3 progressive render options, reflects wheel state (HD=2), and writes back Rei 2D (1)");

  // Repeated Surface tap NEVER mutates render mode anymore
  globalThis.__shown = [];
  globalThis.__answers = [
    (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.includes("Map Options")) }),
    () => ({ canceled: false, selection: 1 }), // Surface
    () => ({ canceled: false, selection: 1 }), // Surface again
    () => ({ canceled: true }),
  ];
  MENU.openQuickWheel(p);
  await tick(12);
  ok(CFG.getCfg(p).mapView === 1 && CFG.getCfg(p).mapProjection === 1,
    "repeated Surface taps only set View=Surface and never secretly toggle Render style");
}

// ---- 3. Auto/Cave, Zoom 3x-5x, and Nether temporary fallbacks never lose saved choice
{
  const caveW = new World();
  caveW.id = "test:trio_cave";
  caveW.base = (x, y) => (y >= 70 ? "minecraft:stone" : y <= 63 ? "minecraft:stone" : "minecraft:air");
  caveW.getTopmostBlock = () => ({ typeId: "minecraft:stone", y: 80 });
  const p = mkPlayer("fb_p", caveW, 0, 0);
  p.location = { x: 0.5, y: 65, z: 0.5 };
  const c = Object.assign(CFG.getCfg(p), { minimap: true, mapView: 0, mapProjection: 2, mapZoom: 1 });
  globalThis.__shown = [];
  globalThis.__answers = [
    (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.includes("Map Options")) }),
    () => ({ canceled: true }),
  ];
  MENU.openQuickWheel(p);
  await tick(10);
  const mw = globalThis.__shown[1];
  ok(mw.buttons[0].includes("Now: Cave View") && mw.buttons[3].includes("Render: §b2.5D HD") && mw.buttons[3].includes("For Surface") && c.mapProjection === 2,
    "Auto underground shows Cave View and labels Render as 'For Surface' without losing 2.5D HD");

  // Wide zoom fallback
  const ow = new World(); ow.id = "minecraft:overworld";
  ow.base = (x, y) => (y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air");
  p.dimension = ow; c.mapView = 1; c.mapZoom = 4;
  globalThis.__shown = [];
  globalThis.__answers = [
    (f) => ({ canceled: false, selection: f.buttons.findIndex((b) => b.includes("Map Options")) }),
    () => ({ canceled: true }),
  ];
  MENU.openQuickWheel(p);
  await tick(10);
  const mwWide = globalThis.__shown[1];
  ok(mwWide.buttons[3].includes("Zoom: HD 2D") && mwWide.body.includes("HD 2D at Wide") && c.mapProjection === 2 && ME.resolveSurfaceEngine(c, ow.id).tilted === false && ME.sharpFor(c) === true,
    "Wide zoom explains HD 2D fallback without losing saved 2.5D HD");
  c.mapZoom = 1;
  ok(ME.resolveSurfaceEngine(c, ow.id).tilted === true && ME.resolveSurfaceEngine(c, ow.id).projection === "2.5D HD",
    "returning to Close restores full tilted 2.5D HD automatically");

  // Nether fallback
  const nw = new World(); nw.id = "minecraft:nether";
  p.dimension = nw;
  ok(ME.resolveSurfaceEngine(c, nw.id).tilted === false && ME.surfaceFallbackReason(c, nw.id) === "nether" && c.mapProjection === 2,
    "Nether uses 2D HD fallback while preserving saved 2.5D HD");
}

// ---- 4. Real-world flat meadow + pond + trees + paths: HD visibly adds canopies, directional cast shadows, and never invents unknown terrain
{
  const COLORS = { grass_block: "79bf5a", grass_path: "b8965a", dirt: "976d4d", oak_leaves: "305e1a", oak_log: "8f7748", water: "4040ff", stone: "707070" };
  const loadedRadius = 22;
  const w = {
    id: "test:flat_zoo", reads: 0, ents: [], heightRange: { min: -64, max: 320 },
    isChunkLoaded: ({ x, z }) => Math.abs(x) <= loadedRadius && Math.abs(z) <= loadedRadius,
    getPlayers: () => [], getEntities: () => w.ents,
  };
  const at = (x, y, z) => {
    // Pond centered at (-8, 2) radius 4, depth 3
    const pondD = Math.hypot(x + 8, z - 2);
    if (pondD < 4.2) {
      const floor = 63 - Math.max(1, Math.round((4.2 - pondD) * 0.9));
      if (y <= floor) return "stone";
      if (y <= 63) return "water";
      return "air";
    }
    // Dirt path around meadow
    const path = (Math.abs(x - 4) <= 1 && z >= -10 && z <= 10) || (Math.abs(z + 6) <= 1 && x >= -4 && x <= 10);
    // Oak tree at (-2, -4): trunk y=64..68, canopy y=67..70
    if (x === -2 && z === -4 && y >= 64 && y <= 68) return "oak_log";
    if (Math.abs(x + 2) <= 2 && Math.abs(z + 4) <= 2 && y >= 67 && y <= 68) return "oak_leaves";
    if (Math.abs(x + 2) <= 1 && Math.abs(z + 4) <= 1 && y >= 69 && y <= 70) return "oak_leaves";
    if (y < 63) return "stone";
    if (y === 63) return path ? "grass_path" : "grass_block";
    return "air";
  };
  const block = (x, y, z) => {
    w.reads++;
    const n = at(x, y, z), typeId = "minecraft:" + n;
    const h = COLORS[n] ?? "707070", v = parseInt(h, 16);
    const col = { red: (v >> 16) / 255, green: (v >> 8 & 255) / 255, blue: (v & 255) / 255, alpha: 1 };
    return {
      typeId, x, y, z, location: { x, y, z }, isAir: n === "air", isLiquid: n === "water",
      getComponent: (k) => (k === "minecraft:map_color" ? { color: col, tintedColor: col, tintMethod: n === "grass_block" ? "Grass" : n === "oak_leaves" ? "DefaultFoliage" : "None" } : undefined),
    };
  };
  w.getBlock = ({ x, y, z }) => { if (Math.abs(x) > loadedRadius || Math.abs(z) > loadedRadius) throw new Error("unloaded"); return block(Math.floor(x), Math.floor(y), Math.floor(z)); };
  w.getTopmostBlock = ({ x, z }, from) => {
    if (Math.abs(x) > loadedRadius || Math.abs(z) > loadedRadius) throw new Error("unloaded");
    x = Math.floor(x); z = Math.floor(z);
    for (let y = Math.min(from ?? 80, 80); y >= 50; y--) {
      const n = at(x, y, z);
      if (n !== "air" && n !== "water" && n !== "oak_leaves") return block(x, y, z);
    }
    return undefined;
  };

  const makeP = (id, proj, giant = false) => {
    const p = mkPlayer(id, w, 0.5, 0.5);
    p.location = { x: 0.5, y: 64, z: 0.5 }; p.isValid = true; p.sent = [];
    p.getRotation = () => ({ x: 0, y: 180 });
    p.onScreenDisplay = { setTitle: (t, o) => p.sent.push({ t, s: o?.subtitle ?? "" }), setActionBar() {} };
    Object.assign(CFG.getCfg(p), { minimap: true, giantMap: giant, mapView: 1, mapZoom: 1, mapProjection: proj, mapPointer: 0, mapSpawn: false, mapShape: 2, idiotMeter: false, poopMeter: false, mobHp: 0 });
    return p;
  };

  const settleHud = (p, ticks = 45) => {
    const c = CFG.getCfg(p);
    let r;
    for (let i = 0; i < ticks; i++) { system.currentTick++; r = M.renderMapHud(p, c, M.surfaceView(c, c.giantMap ? M.FULL : undefined), "square"); }
    return r;
  };

  const pRei = makeP("t_rei", 1, true);
  const pStd = makeP("t_std", 0, true);
  const pHd = makeP("t_hd", 2, true);
  M.mapClearCache();
  const rRei = settleHud(pRei, 80);
  const rStd = settleHud(pStd, 80);
  const rHd = settleHud(pHd, 80);

  // Verify HD detects full canopy (multiple leaf cells) AND casts directional SE shadow (umbra (3,3) or penumbra (6,0)) on grass SE of tree (-2,-4)
  const hdRows = rHd.gridText.split("\n"), hr = hdRows.length >> 1, hc = hdRows[0].length >> 1;
  const edgeOf = (ch) => {
    const n = ch.charCodeAt(0);
    if (n >= D.PLAIN && n < D.PLAIN + 64 * D.PLAIN_STEP) {
      const rem = (n - D.PLAIN) % D.PLAIN_STEP;
      return rem >= 8 ? D.EDGES[1 + Math.floor((rem - 8) / 3)] : [0, 0];
    }
    return null;
  };
  const isLeafGlyph = (ch) => {
    const n = ch.charCodeAt(0);
    return D.HINTS.l.some((b) => b >= 0 && n >= b && n < b + 14 + D.LEAF_EDGES.length * 3) ||
      D.FRONTS.l.some((b) => b >= 0 && n >= b && n < b + 4);
  };
  let leafCount = 0, castShadows = 0;
  for (let dz = -8; dz <= 0; dz++) for (let dx = -6; dx <= 3; dx++) {
    const ch = hdRows[hr + dz][hc + dx];
    if (isLeafGlyph(ch)) leafCount++;
    const e = edgeOf(ch);
    if (e && ((e[0] === 3 && e[1] === 3) || (e[0] === 6 && e[1] === 0))) castShadows++;
  }
  // Check unknown unloaded boundary cells remain UNKNOWN (zero invented terrain)
  const unknownOutside = hdRows[0][0] === D.MARKS.unknown && hdRows[0][hdRows[0].length - 1] === D.MARKS.unknown &&
    hdRows[hdRows.length - 1][0] === D.MARKS.unknown;
  ok(rRei.engine === "rei2d" && rStd.engine === "relief" && rHd.engine === "hd" && rHd.sharp === true,
    "all three engines run cleanly on identical world data");
  ok(leafCount >= 12 && castShadows >= 3,
    `2.5D HD resolves full 3D tree canopy (${leafCount} leaf/facade cells) and directional SE cast shadows (${castShadows} umbra/penumbra cells) on flat meadow`);
  ok(unknownOutside, "unloaded outer cells stay unknown with zero invented terrain or shadows");

  // Sticker alignment in all 3 modes (same world waypoint lands within 0.3 UI units of target cell)
  W.setWaypoint(pRei, { name: "Oak", pic: "star", dim: w.id, x: 4, y: 64, z: 4 });
  W.setWaypoint(pStd, { name: "Oak", pic: "star", dim: w.id, x: 4, y: 64, z: 4 });
  W.setWaypoint(pHd, { name: "Oak", pic: "star", dim: w.id, x: 4, y: 64, z: 4 });
  const sRei = signsOn("qolmapHRh", settleHud(pRei, 4).signs + "qolbarHRh")[0];
  const sStd = signsOn("qolmapHRh", settleHud(pStd, 4).signs + "qolbarHRh")[0];
  const sHd = signsOn("qolmapHRh~", settleHud(pHd, 4).signs + "qolbarHRh")[0];
  const cwOld = 9.295 * 0.224 * 1.195, chOld = 9.295 * 0.224;
  ok(
    sRei && Math.hypot(sRei.x - 4 * cwOld, sRei.y - 4 * chOld) < 0.3 &&
    sStd && Math.hypot(sStd.x - 4 * cwOld, sStd.y - 4 * chOld) < 0.3 &&
    sHd && Math.hypot(sHd.x - 4 * 2.25, sHd.y - 4 * 2.25) < 0.3,
    "waypoint sticker aligns accurately across Rei 2D, 2.5D Diorama, and 2.5D HD",
  );

  // Full Map readout clearance check: single line at y=170, ending at 176.4 < 179 (vanilla bottom actionbar)
  const pBar = makeP("t_bar", 2, true);
  Object.assign(CFG.getCfg(pBar), { idiotMeter: true, poopMeter: true, mapCoords: true, mapContext: true });
  pBar.getGameMode = () => "creative";
  for (let i = 0; i < 40; i++) { system.currentTick++; HUD.hudTick(pBar, system.currentTick, [pBar]); }
  const sub = pBar.sent.at(-1)?.s ?? "";
  const barBody = sub.slice(sub.indexOf("qolbarHRh") + 9).split("§r§")[0];
  const barLines = barBody.split("\n").length;
  const barY = hudJson.qol_bar_hr_h.offset[1];
  const barBottom = barY + barLines * 6.38;
  ok(barLines === 1 && barY === 170 && barBottom < 178 && !barBody.includes("Idiot") && !barBody.includes("Poop"),
    `Full Map readout is 1 clean line at y=${barY}..${barBottom.toFixed(1)}, clearing vanilla actionbar (~y=179)`);

  // Fast mode (Rei 2D) never triggers HD tint/canopy/wall overhead
  M.mapClearCache();
  const pFast = makeP("t_fast", 1, false), pQual = makeP("t_qual", 2, false);
  w.reads = 0; settleHud(pFast, 40); const fastReads = w.reads;
  M.mapClearCache();
  w.reads = 0; settleHud(pQual, 40); const hdReads = w.reads;
  ok(fastReads > 0 && fastReads < hdReads, `Rei 2D fast mode skips HD canopy/tint/wall reads (${fastReads} vs HD ${hdReads})`);
}

// ---- 5. Full Map pan parity in 2.5D HD
{
  const w = new World(); w.id = "minecraft:overworld";
  w.base = (x, y, z) => (y < 64 + ((x + z) & 3) ? "minecraft:stone" : y === 64 + ((x + z) & 3) ? "minecraft:grass_block" : "minecraft:air");
  w.isChunkLoaded = () => true;
  const p = mkPlayer("pan_hd", w, 0.5, 0.5);
  p.rot = { x: 10, y: 30 }; p.location = { x: 0.5, y: 65, z: 0.5 }; p.sent = [];
  p.getRotation = () => ({ ...p.rot }); p.teleport = (_, o) => { p.rot = { ...o.rotation }; };
  p.onScreenDisplay = { setTitle: (t, o) => p.sent.push({ t, s: o?.subtitle ?? "" }), setActionBar() {} };
  Object.assign(CFG.getCfg(p), { mobHp: 0, mapView: 1, mapZoom: 1, mapProjection: 2, mapEntityStyle: 0, mapSpawn: false, idiotMeter: false, giantMap: true });
  for (let i = 0; i < 40; i++) { system.currentTick++; HUD.hudTick(p, system.currentTick, [p]); }
  for (let i = 0; i < 12; i++) { p.rot.y += 2.5; system.currentTick++; HUD.hudTick(p, system.currentTick, [p]); }
  for (let i = 0; i < 30; i++) { system.currentTick++; HUD.hudTick(p, system.currentTick, [p]); }
  const at = PAN.panOf(p.id), sent = p.sent.at(-1);
  const pFresh = mkPlayer("pan_hd_fresh", w, at.x, at.z);
  pFresh.location = { x: at.x, y: 65, z: at.z }; pFresh.getRotation = () => ({ x: 0, y: 0 });
  const cf = Object.assign(CFG.getCfg(pFresh), { mobHp: 0, mapView: 1, mapZoom: 1, mapProjection: 2, mapEntityStyle: 0, mapSpawn: false, mapPointer: 1, idiotMeter: false, giantMap: true });
  let fresh;
  for (let i = 0; i < 40; i++) { system.currentTick++; fresh = M.renderMapHud(pFresh, cf, M.surfaceView(cf, M.FULL), "square"); }
  ok(at && sent.t.startsWith("qolmapHRh~") && sent.s.includes("of you") && sent.t.slice(10).split("\n").length === fresh.gridText.split("\n").length,
    `Full Map pan works in 2.5D HD (${at?.x.toFixed(1)}, ${at?.z.toFixed(1)}) with matching 89x55 frame geometry`);
}

console.log(fails ? `${fails} FAILED` : "ALL OK");
process.exit(fails ? 1 : 0);
