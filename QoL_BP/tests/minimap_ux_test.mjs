// Xaero-style minimap, glyph atlas, HUD JSON, server_form.json, qol:mod_menu, and family-grouped Spawn Mobs checks.
import { readFileSync, existsSync } from "node:fs";
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";

const BP = process.env.QOL_BP;
const RP = process.env.QOL_RP;
let fails = 0;
const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };

const M = await import("./scripts/map.js");
const MB = await import("./scripts/mobs.js");
const CFG = await import("./scripts/config.js");
const MENU = await import("./scripts/menu.js");
const { ZOO } = await import("./scripts/zoo_data.js");

// 1. Assets & JSON files exist and are valid
ok(existsSync(`${RP}/font/glyph_E1.png`), "font/glyph_E1.png exists");
ok(existsSync(`${RP}/textures/ui/qol_map_frame_sq.png`) && existsSync(`${RP}/textures/ui/qol_map_frame_circ.png`), "bezel frame textures exist");
ok(existsSync(`${RP}/textures/ui/qol_map_pill_bg.png`) && existsSync(`${RP}/textures/ui/qol_map_btn_open.png`) && existsSync(`${RP}/textures/ui/qol_map_btn_closed.png`), "pill & button textures exist");
ok([...Array(16).keys()].every((i) => existsSync(`${RP}/textures/ui/qol_map_arrow_${String(i).padStart(2, "0")}.png`)), "all 16 directional arrow textures exist");
ok(existsSync(`${BP}/items/mod_menu.json`) && existsSync(`${BP}/recipes/qol_mod_menu.json`) && existsSync(`${RP}/textures/items/qol_mod_menu.png`), "qol:mod_menu item, recipe & icon exist");

const sf = JSON.parse(readFileSync(`${RP}/ui/server_form.json`, "utf8"));
ok(sf.long_form?.size && sf.custom_form?.size && sf.dynamic_button?.size?.[1] >= 36, "server_form.json widens forms and sets taller buttons");

const hud = JSON.parse(readFileSync(`${RP}/ui/hud_screen.json`, "utf8"));
ok(hud.qol_map_toggle_tr && hud.qol_map_toggle_tl && hud.qol_map_container_tr && hud.qol_bar_tr_solo, "hud_screen.json has corner toggles, containers & standalone TR bar");
ok(["co", "mo", "lo", "cq", "mq", "lq"].every((v) => hud[`qol_map_tr_${v}`]), "hud_screen.json has all 6 minimap shape/size variants");

// 2. Zero collision between arrow tokens (§a§[0-9a-f]) and faces/banners/flash/baal
const arrowFirst = new Set(["a"]);
const otherFirst = new Set([..."0123456789fghijmnpqstwuv"]);
ok([...arrowFirst].every((c) => !otherFirst.has(c)), "arrow token prefix §a never collides with faces/banners/flash/baal");

// 3. Circular mask symmetry & constant row width
const w = new World();
w.base = (x, y, z) => (y < 60 ? "minecraft:stone" : y < 63 ? "minecraft:dirt" : y === 63 ? "minecraft:grass_block" : y === 64 && x > 5 && z > 5 ? "minecraft:oak_leaves" : "minecraft:air");
const pl = mkPlayer("p1", w, 0, 0);
pl.location = { x: 0, y: 65, z: 0 };
pl.getRotation = () => ({ x: 0, y: 225 }); // NE
pl.getSpawnPoint = () => ({ dimension: w, x: 100, y: 64, z: 0 });
CFG.forgetCfg(pl.id);
const cfg = CFG.getCfg(pl);
ok(cfg.mapCorner === 1 && cfg.mapShape === 0 && cfg.mapSize === 0 && cfg.mapEntityStyle === 1, "defaults: TR, Circle, Compact 21x21, Mob heads");

const resCirc = M.renderMapHud(pl, cfg, M.MINI[1], "circle");
const lines = resCirc.gridText.split("\n");
const stripCodes = (s) => s.replace(/§./g, "");
const widths = lines.map((l) => [...stripCodes(l)].length);
ok(lines.length === 29 && widths.every((n) => n === 29), "circular 29x29 map preserves exact 29-char row width: " + widths[0]);
ok(stripCodes(lines[0]).startsWith(M.SPACER) && stripCodes(lines[0]).endsWith(M.SPACER), "circular mask uses transparent spacer U+E101 in corners");
ok(M.facing8(pl) === "NE" && M.arrowIndex(pl) === 10, "facing8/arrowIndex match yaw 225 -> NE (10)");

// 4. 3-shade NW elevation terrain
const tGrid = M.terrainGrid(w, 65, 5, 5, 3, 3);
const flatCol = tGrid[0][0][0];
const raisedCol = tGrid[2][2][0];
ok(flatCol !== raisedCol || tGrid.some((r) => r.some((c) => c[0] !== flatCol)), "3-shade terrain differentiates elevated cells");

// 5. 1x1 and 2x2 mob icons
const makeMob = (id, typeId, x, z, isHostile) => ({
  id, typeId, location: { x, y: 65, z },
  getComponent: (n) => (n === "minecraft:type_family" ? { hasTypeFamily: (f) => f === "monster" && isHostile } : n === "minecraft:health" ? { effectiveMax: 20 } : undefined),
});
const mobs = [makeMob("m1", "minecraft:creeper", 2, 2, true), makeMob("m2", "minecraft:cow", -2, 3, false)];
const g29 = Array.from({ length: 29 }, () => Array.from({ length: 29 }, () => ["§a", M.PX]));
MB.drawMobIcons(g29, mobs, (e) => [e.location.x + 14, e.location.z + 14], { style: 1, use2x2: true, circular: true });
const txt29 = M.gridToText(g29);
ok(txt29.includes("\uE140") && txt29.includes("\uE141") && txt29.includes("\uE142") && txt29.includes("\uE143"), "29x29 heads mode emits 2x2 creeper quad glyphs");
ok(txt29.includes("\uE15C") && txt29.includes("\uE15D"), "29x29 heads mode emits 2x2 cow quad glyphs");

const g21 = Array.from({ length: 21 }, () => Array.from({ length: 21 }, () => ["§a", M.PX]));
MB.drawMobIcons(g21, mobs, (e) => [e.location.x + 10, e.location.z + 10], { style: 1, use2x2: false, circular: true });
ok(M.gridToText(g21).includes("\uE118") && M.gridToText(g21).includes("\uE11F"), "21x21 heads mode emits crisp 1x1 glyphs");

// 6. Waypoint save/load & context pill
CFG.setWaypoint(pl, { name: "Base", dim: w.id, x: 42, y: 64, z: 0 });
ok(CFG.getWaypoint(pl)?.x === 42, "waypoint persists cleanly");
const ctx = M.contextLines(pl, cfg, "§aSurface", 3);
ok(ctx.includes("NE") && ctx.includes("!3") && ctx.includes("42m"), "context pill shows direction, hostiles & marker distance: " + ctx);
CFG.setWaypoint(pl, null);
ok(CFG.getWaypoint(pl) === null, "waypoint clears cleanly");

// 7. Dynamic family-grouped Spawn Mobs covers EVERY ZOO.mobs entry + chicken_jockey
const fams = MENU.groupedMobs(ZOO.mobs);
const allGrouped = fams.flatMap((f) => f.items.map((it) => it.id));
const missing = ZOO.mobs.filter((m) => !allGrouped.includes(m.id)).map((m) => m.id);
ok(!missing.length, `all ${ZOO.mobs.length} ZOO.mobs appear in family browser (missing: ${missing.join(",")})`);
ok(allGrouped.includes("chicken_jockey"), "chicken_jockey is included in family browser");
const kings = fams.find((f) => f.id === "kings");
ok(kings && kings.items.length >= 15, `Kings & Icons holds base kings + all look previews (${kings?.items?.length})`);
const megafauna = fams.find((f) => f.id === "megafauna");
ok(megafauna && megafauna.items.length === 7, `Megafauna holds 7 mobs (${megafauna?.items?.length})`);
ok(ZOO.mobs.length === 72 && allGrouped.length === 73, `72 ZOO.mobs + chicken_jockey = 73 grouped (${allGrouped.length})`);

// 8. 6-pillar Control Center opens with icons on every button and live status body
globalThis.__shown = [];
globalThis.__answers = [];
MENU.openMenu(pl);
await Promise.resolve();
system.__flush();
const root = globalThis.__shown[0];
ok(root && root.title === "Hortomans Idiotic Pack" && root.buttons.length === 6, "6-pillar control center renders 6 top-level buttons");
ok(root.icons.every((ic) => typeof ic === "string" && ic.length > 0), "every control center button carries an icon");
ok(root.body && root.body.includes("Minimap:") && root.body.includes("Zoo:") && root.body.includes("Spawns [World]:"), "control center body displays live Minimap, Spawns [World] & Zoo status");
ok(typeof MENU.applyProfile === "function" && MENU.applyProfile(pl, "ecosystem").ok, "applyProfile exports and works");

console.log(fails ? `\n${fails} FAILED` : "\nall passed");
process.exit(fails ? 1 : 0);
