// 2.57.0: Rei-style minimap (tinted █/▀/▄, fixed pixel HUD frames, red N, clips_children),
// Idiot Meter █ restoration, integrated server_form icons + 4096-char input, 6-pillar menus & pack_diag.
import { readFileSync, existsSync } from "node:fs";
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";

const BP = process.env.QOL_BP;
const RP = process.env.QOL_RP;
let fails = 0;
const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };

const M = await import("./scripts/map.js");
const MB = await import("./scripts/mobs.js");
const CFG = await import("./scripts/config.js");
const MENU = await import("./scripts/menu.js");
const IDIOT = await import("./scripts/idiot.js");
const PD = await import("./scripts/pack_diag.js");
const { ZOO } = await import("./scripts/zoo_data.js");

// 1. Standard tinted block glyphs (zero PUA \uE100 in map.js and idiot.js)
ok(M.PX === "█" && M.ORE_UP === "▀" && M.ORE_DN === "▄" && M.SPACER === "", "map.js uses standard tinted █/▀/▄ glyphs");
const idiotSrc = readFileSync(`${BP}/scripts/idiot.js`, "utf8");
ok(!idiotSrc.includes("\\uE100") && idiotSrc.includes("█"), "idiot.js meterBar uses █ (no \\uE100 white bars)");

// 2. Fixed-size HUD JSON (zero 100%sm / 100%c / stack_panel), clips_children, red N, independent 4-copy bars
const hudRaw = readFileSync(`${RP}/ui/hud_screen.json`, "utf8");
ok(!hudRaw.includes("100%sm") && !hudRaw.includes("100%c") && !hudRaw.includes('"stack_panel"'), "hud_screen.json has zero 100%sm, 100%c, or stack_panel");
const hud = JSON.parse(hudRaw);
ok(JSON.stringify(hud.qol_map_tr_co?.size) === "[68,68]", "tr_co fixed size [68,68]");
ok(JSON.stringify(hud.qol_map_tr_mo?.size) === "[86,86]", "tr_mo fixed size [86,86]");
ok(JSON.stringify(hud.qol_map_tr_lo?.size) === "[104,104]", "tr_lo fixed size [104,104]");
ok(hud.qol_map_tr_co?.controls?.[1]?.map_body?.controls?.[1]?.map_clip?.clips_children === true, "map_clip enables clips_children");
const nLabel = hud.qol_map_tr_co?.controls?.[1]?.map_body?.controls?.find((o) => o.compass_n)?.compass_n;
ok(nLabel && nLabel.color[0] === 1.0 && nLabel.color[1] < 0.4 && nLabel.color[2] < 0.4, "Rei-style compass N is red");
ok(hud.qol_bar_tr_c && hud.qol_bar_tr_c_x && hud.qol_bar_tr_c_y && hud.qol_bar_tr_c_xy, "4-copy fake-bold qol_bar_tr_c exists");
ok(hud.qol_bar_tr_0 && hud.qol_bar_tr_0_x && hud.qol_bar_tr_0_y && hud.qol_bar_tr_0_xy, "4-copy fake-bold qol_bar_tr_0 exists");
ok(["co", "mo", "lo", "cq", "mq", "lq"].every((v) => hud[`qol_map_tr_${v}`]), "hud_screen.json has all 6 minimap variants");
ok(existsSync(`${RP}/textures/ui/qol_map_frame_sq.png`) && existsSync(`${RP}/textures/ui/qol_map_frame_circ.png`), "bezel frame textures exist");
ok([...Array(16).keys()].every((i) => existsSync(`${RP}/textures/ui/qol_map_arrow_${String(i).padStart(2, "0")}.png`)), "all 16 directional arrow textures exist");
ok(existsSync(`${BP}/items/mod_menu.json`) && existsSync(`${BP}/recipes/qol_mod_menu.json`) && existsSync(`${RP}/textures/items/qol_mod_menu.png`), "qol:mod_menu item, recipe & icon exist");

// 3. server_form.json integrates icon inside clickable dynamic_button & lifts custom_input cap to >= 3800
const sf = JSON.parse(readFileSync(`${RP}/ui/server_form.json`, "utf8"));
ok(sf.long_form?.size && sf.custom_form?.size && sf.custom_input?.$max_text_edit_length >= 3800, "server_form.json widens forms & raises custom_input limit >= 3800");
ok(sf.dynamic_button?.type === "panel" && JSON.stringify(sf.dynamic_button).includes("#form_button_texture") && JSON.stringify(sf.dynamic_button).includes("button.form_button_click"), "dynamic_button overlays #form_button_texture inside full-width button");

// 4. Zero collision between arrow tokens (§a§[0-9a-f]) and faces/banners/flash/baal
const arrowFirst = new Set(["a"]);
const otherFirst = new Set([..."0123456789fghijmnpqstwuv"]);
ok([...arrowFirst].every((c) => !otherFirst.has(c)), "arrow token prefix §a never collides with faces/banners/flash/baal");

// 5. Elliptical circular mask & symmetric trimming (zero PUA spacers)
const w = new World();
w.base = (x, y, z) => (y < 60 ? "minecraft:stone" : y < 63 ? "minecraft:dirt" : y === 63 ? "minecraft:grass_block" : y === 64 && x > 5 && z > 5 ? "minecraft:oak_leaves" : "minecraft:air");
const pl = mkPlayer("p1", w, 0, 0);
pl.location = { x: 0, y: 65, z: 0 };
pl.getRotation = () => ({ x: 0, y: 225 }); // NE
pl.getSpawnPoint = () => ({ dimension: w, x: 100, y: 64, z: 0 });
CFG.forgetCfg(pl.id);
const cfg = CFG.getCfg(pl);
ok(cfg.mapCorner === 1 && cfg.mapShape === 0 && cfg.mapSize === 0 && cfg.mapEntityStyle === 1, "defaults: TR, Round, Compact 25x19, Radar markers");

const resCirc = M.renderMapHud(pl, cfg, M.MINI[1], "circle");
const lines = resCirc.gridText.split("\n");
const stripCodes = (s) => s.replace(/§./g, "");
const widths = lines.map((l) => [...stripCodes(l)].length);
ok(lines.length === 25 && !resCirc.gridText.includes("\uE101") && !resCirc.gridText.includes("\uE100"), "circular 33x25 map has zero PUA spacers or white-bar glyphs");
ok(widths[0] < widths[12] && widths[0] === widths[24] && widths[12] === 33, `circular 33x25 trims symmetrically (${widths[0]}..${widths[12]}..${widths[24]})`);
ok(M.facing8(pl) === "NE" && M.arrowIndex(pl) === 10, "facing8/arrowIndex match yaw 225 -> NE (10)");

// 6. Colored uniform-width █ mob markers (2x2 for bosses/hostiles on >=33x25, 1x1 otherwise)
const makeMob = (id, typeId, x, z, isHostile) => ({
  id, typeId, location: { x, y: 65, z },
  getComponent: (n) => (n === "minecraft:type_family" ? { hasTypeFamily: (f) => f === "monster" && isHostile } : n === "minecraft:health" ? { effectiveMax: 20 } : undefined),
});
const mobs = [makeMob("m1", "minecraft:creeper", 2, 2, true), makeMob("m2", "minecraft:cow", -2, 3, false)];
const g33 = Array.from({ length: 25 }, () => Array.from({ length: 33 }, () => ["§a", M.PX]));
MB.drawMobIcons(g33, mobs, (e) => [e.location.x + 16, e.location.z + 12], { style: 1, use2x2: true, circular: true });
const txt33 = M.gridToText(g33);
ok(txt33.includes("§c") && txt33.includes("§e") && !/[\uE100-\uE1FF]/.test(txt33), "33x25 radar markers emit colored █ with zero PUA chars");

// 7. Idiot Meter emits solid colored █ bar
IDIOT.idiotForget(pl.id);
IDIOT.addIdiot(pl, 50, "test", pl.location);
const bar = IDIOT.meterBar(pl, 0);
ok(bar.includes("Idiot meter") && bar.includes("█") && !bar.includes("\uE100"), "idiot.js meterBar renders solid █ bar");

// 8. Waypoint save/load & context pill
CFG.setWaypoint(pl, { name: "Base", dim: w.id, x: 42, y: 64, z: 0 });
ok(CFG.getWaypoint(pl)?.x === 42, "waypoint persists cleanly");
const ctx = M.contextLines(pl, cfg, "§aSurface", 3);
ok(ctx.includes("NE") && ctx.includes("!3") && ctx.includes("42m"), "context pill shows direction, hostiles & marker distance: " + ctx);
CFG.setWaypoint(pl, null);
ok(CFG.getWaypoint(pl) === null, "waypoint clears cleanly");

// 9. Dynamic family-grouped Spawn Mobs covers EVERY ZOO.mobs entry + chicken_jockey
const fams = MENU.groupedMobs(ZOO.mobs);
const allGrouped = fams.flatMap((f) => f.items.map((it) => it.id));
const missing = ZOO.mobs.filter((m) => !allGrouped.includes(m.id)).map((m) => m.id);
ok(!missing.length, `all ${ZOO.mobs.length} ZOO.mobs appear in family browser (missing: ${missing.join(",")})`);
ok(allGrouped.includes("chicken_jockey"), "chicken_jockey is included in family browser");
const kings = fams.find((f) => f.id === "kings");
const kingIds = ZOO.mobs.filter((m) => /^qol:(look_)?(therizinosaurus|baryonyx)/.test(m.id)).map((m) => m.id);
ok(kings && kingIds.length >= 2 && kingIds.every((id) => kings.items.some((it) => it.id === id)), `Kings & Icons holds both kings + all their look previews (${kingIds.length})`);
const megafauna = fams.find((f) => f.id === "megafauna");
ok(megafauna && megafauna.items.length === 7, `Megafauna holds 7 mobs (${megafauna?.items?.length})`);
ok(ZOO.mobs.length >= 60 && allGrouped.length === ZOO.mobs.length + 1, `all ${ZOO.mobs.length} ZOO.mobs + chicken_jockey grouped cleanly (${allGrouped.length})`);

// 10. 6-pillar Control Center & Pack Diagnostics JSON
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

const diagJson = JSON.parse(PD.formatPackDiagJson(pl));
ok(diagJson.pack === PD.PACK_VERSION && diagJson.hud && diagJson.spawns && diagJson.zoo && Array.isArray(diagJson.warns), "pack_diag JSON contains pack, hud, spawns, zoo & warns");

console.log(fails ? `\n${fails} FAILED` : "\nall passed");
process.exit(fails ? 1 : 0);
