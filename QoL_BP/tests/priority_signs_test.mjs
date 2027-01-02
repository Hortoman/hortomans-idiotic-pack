// Focused regressions for priority HD minimap stickers:
// - Real pack boss & king IDs get bespoke HD stickers and boss radar classification
// - Ordinary wildlife, hostiles, statues and inanimate boss props never become stickers
// - Confirmed respawn beds show the Bed sticker; generic/Nether spawns stay Home (never mislabeled)
// - Priority under crowding, overlap, pan, masks (circle/hex/square), full map, toggles and points fallback
// - Stable HUD IDs (100, 103, 104, 116), HD PNG dimensions (96x96) and complete asset coverage
import { existsSync, readFileSync } from "node:fs";
import { system, world } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
import { signsOn, cellsOf, hud } from "./sign_reader.mjs";

const S = await import("./scripts/map_signs.js");
const M = await import("./scripts/map.js");
const W = await import("./scripts/waypoints.js");
const C = await import("./scripts/config.js");
const D = await import("./scripts/sign_data.js");
const MB = await import("./scripts/mobs.js");
const P = await import("./scripts/places.js");
const HUD = await import("./scripts/hud.js");
const PAN = await import("./scripts/map_pan.js");
const A = await import("./scripts/map_atlas.js");

let bad = 0;
const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };

const NAME = new Map();
for (const [t, l] of [["", D.ONE], ["lead ", D.LEAD], ["several ", D.PILE]]) {
  for (const [k, n] of Object.entries(l)) NAME.set(n, t + k);
}
for (let i = 0; i < 16; i++) NAME.set(D.POINTER + i, "pointer " + i);
const say = (l) => l.map((s) => `${NAME.get(s.pic)} ${(s.c + 1e-9).toFixed(1).replace(/^-0\.0$/, "0.0")},${(s.r + 1e-9).toFixed(1).replace(/^-0\.0$/, "0.0")}`).join(" | ");

const flat = () => {
  const w = new World();
  w.id = "minecraft:overworld";
  w.getTopmostBlock = () => ({ typeId: "minecraft:grass_block", y: 63 });
  return w;
};
let serial = 0;
const person = (w = flat(), set = {}) => {
  const p = mkPlayer("ps" + ++serial, w, 0.5, 0.5);
  p.location = { x: 0.5, y: 64, z: 0.5 };
  p.getSpawnPoint = () => undefined;
  p.getRotation = () => ({ x: 0, y: 0 });
  Object.assign(C.getCfg(p), { mapView: 1, mapZoom: 1, mapSpawn: false, idiotMeter: false, mobHp: 0, ...set });
  return p;
};
const beast = (id, typeId, x, z, more = {}) => ({
  id, typeId,
  location: { x: x + 0.5, y: 64, z: z + 0.5 },
  isValid: true,
  hasComponent: () => true,
  hasTag: () => false,
  getComponent: (k) => (k === "minecraft:type_family" ? { hasTypeFamily: (f) => f === "monster" && /zombie|creeper|skeleton|ares|humbaba|hydra|nyarlathotep|warden|wither|dragon/.test(typeId) } : undefined),
  ...more,
});
const draw = (p, view = M.MINI[0], shape = "circle") => { system.currentTick += 5; return M.renderMapHud(p, C.getCfg(p), view, shape); };
const pngSize = (file) => {
  const buf = readFileSync(file);
  if (buf.length < 24 || buf.readUInt32BE(0) !== 0x89504e47) return null;
  return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
};

// 1. Real pack bosses & kings get signKind("boss"), bespoke sticker IDs, and boss radar class
{
  const p = person();
  const expected = [
    ["qol:ares_1", "ares"],
    ["qol:ares_3", "ares"],
    ["qol:humbaba_1", "humbaba"],
    ["qol:humbaba_2", "humbaba"],
    ["qol:humbaba_3", "humbaba"],
    ["qol:humbaba_4", "humbaba"],
    ["qol:humbaba_4abcd", "humbaba"],
    ["qol:hydra_1", "hydra"],
    ["qol:hydra_4", "hydra"],
    ["qol:nyarlathotep_1", "nyarlathotep"],
    ["qol:nyarlathotep_6", "nyarlathotep"],
    ["qol:ant_queen", "ant_queen"],
    ["qol:look_therizinosaurus_canon", "therizinosaurus"],
    ["qol:look_therizinosaurus_cassowary", "therizinosaurus"],
    ["qol:look_therizinosaurus_condor", "therizinosaurus"],
    ["qol:look_therizinosaurus_crane", "therizinosaurus"],
    ["qol:therizinosaurus", "therizinosaurus"],
    ["qol:look_baryonyx_concept", "baryonyx"],
    ["qol:look_baryonyx_fossil_mix", "baryonyx"],
    ["qol:baryonyx", "baryonyx"],
    ["minecraft:warden", "warden"],
    ["minecraft:wither", "wither"],
    ["minecraft:ender_dragon", "dragon"],
  ];
  const badKind = [], badPic = [], badRadar = [];
  for (const [id, pic] of expected) {
    const e = beast("b_" + id, id, 6, 0);
    if (MB.signKind(e, p) !== "boss") badKind.push(id);
    if (D.CREATURES[id] !== pic || !D.ONE[pic] || !D.PILE[pic]) badPic.push(`${id}->${D.CREATURES[id]}`);
    if (MB.radarClassOf(id, true).kind !== "boss") badRadar.push(id);
  }
  ok(!badKind.length, `all ${expected.length} real boss & king IDs return signKind "boss" (${badKind.join(", ")})`);
  ok(!badPic.length, `all ${expected.length} real boss & king IDs have bespoke ONE & PILE stickers (${badPic.join(", ")})`);
  ok(!badRadar.length, `all ${expected.length} real boss & king IDs classify as boss in points fallback (${badRadar.join(", ")})`);

  // Fallback boss
  const eg = beast("eg", "minecraft:elder_guardian", 8, 0);
  ok(MB.signKind(eg, p) === "boss" && !D.CREATURES[eg.typeId] && !!D.ONE.boss && !!D.PILE.boss, "unmapped boss (elder_guardian) uses legible boss fallback");
}

// 2. Ordinary mobs, hostiles, statues, inanimate boss props, and tiny termite kings NEVER get stickers
{
  const p = person();
  const excluded = [
    "minecraft:cow", "minecraft:sheep", "minecraft:zombie", "minecraft:creeper", "minecraft:skeleton",
    "minecraft:wither_skeleton", "minecraft:ravager", "minecraft:iron_golem",
    "qol:deinocheirus", "qol:saurophaganax", "qol:maip", "qol:komodo", "qol:mantis", "qol:scorpion",
    "qol:soldier_ant", "qol:alien_gun", "qol:evil_skeleton", "qol:marrow_skeleton", "qol:tree_lurker",
    "qol:look_termite_king", "qol:look_termite_queen", "qol:study_bar",
    "qol:ares_4", "qol:ares_5", "qol:humbaba_0", "qol:humbaba_dying", "qol:humbaba_remains",
    "qol:hydra", "qol:hydra_5", "qol:hydra_l", "qol:hydra_r",
    "qol:nyarlathotep_7", "qol:nyar_worm",
    "qol:still_look_therizinosaurus_canon", "qol:still_ares_1", "qol:still_babel_guard",
  ];
  const leaked = excluded.filter((id) => MB.signKind(beast("x_" + id, id, 6, 0), p) !== undefined);
  ok(!leaked.length, `${excluded.length} ordinary/statue/inanimate IDs never get stickers (${leaked.join(", ")})`);

  // Verify ordinary mobs stay simple indicators and are not duplicated with stickers
  const w = flat(), q = person(w);
  w.ents.push(
    Object.assign(beast("a1", "qol:ares_1", 9, 0), { dimension: w }),
    Object.assign(beast("z1", "minecraft:zombie", -9, 0), { dimension: w }),
    Object.assign(beast("c1", "minecraft:cow", 0, 9), { dimension: w }),
  );
  const res = draw(q);
  const signs = cellsOf(res.signs);
  const names = signs.map((s) => NAME.get(s.pic));
  ok(names.length === 1 && names[0] === "ares", `only Ares gets a sticker, not zombie or cow (${say(signs)})`);
  ok(res.gridText.includes(A.RADAR.hostile) && res.gridText.includes(A.RADAR.passive) && !res.gridText.includes(A.RADAR.boss),
    "zombie & cow remain simple radar indicators while Ares is not duplicated as a radar dot");
}

// 3. Confirmed Bed vs Generic Home/Spawn: never invent beds or mislabel generic spawns
{
  const w = flat();
  let bedPresent = false;
  w.getBlock = ({ x, y, z }) => ({ typeId: bedPresent && x === -8 && y === 64 && z === 0 ? "minecraft:red_bed" : "minecraft:air" });
  const p = person(w, { mapSpawn: true });
  p.location = { x: -6.5, y: 64, z: 0.5 };

  // No spawn point -> no marker at all
  ok(S.homeOf(p, C.getCfg(p)) === null, "no spawn point: homeOf is null (never invents a bed or world spawn)");

  // Generic Overworld spawn on grass (no bed block) -> Home, NOT Bed
  p.getSpawnPoint = () => ({ dimension: w, x: -8, y: 64, z: 0 });
  world.getAllPlayers = () => [p];
  P.placesTick();
  const genericHome = S.homeOf(p, C.getCfg(p));
  ok(genericHome?.pic === "home" && genericHome?.name === "Home", `generic spawn without bed stays Home (${JSON.stringify(genericHome)})`);

  // Nether respawn point -> Home, NEVER Bed
  const nether = Object.assign(flat(), { id: "minecraft:nether" });
  p.getSpawnPoint = () => ({ dimension: nether, x: -8, y: 64, z: 0 });
  const netherHome = S.homeOf(p, C.getCfg(p), "minecraft:nether");
  ok(netherHome?.pic === "home" && netherHome?.name === "Home", `Nether respawn point stays Home, never Bed (${JSON.stringify(netherHome)})`);

  // Confirmed bed in Overworld (bed block exists at spawn when player interacts / stands nearby)
  p.getSpawnPoint = () => ({ dimension: w, x: -8, y: 64, z: 0 });
  bedPresent = true;
  if (typeof P.syncBed === "function") P.syncBed(p);
  else P.placesTick();
  const confirmedBed = S.homeOf(p, C.getCfg(p));
  ok(confirmedBed?.pic === "bed" && confirmedBed?.name === "Bed" && !!D.ONE.bed && !!D.LEAD.bed && !!D.PILE.bed,
    `confirmed Overworld bed shows dedicated Bed sticker (${JSON.stringify(confirmedBed)})`);
  const bedSigns = cellsOf(draw(p).signs);
  ok(say(bedSigns).includes("lead bed"), `confirmed bed renders as lead bed when nothing else leads (${say(bedSigns)})`);

  // Breaking the bed clears bed confirmation immediately
  bedPresent = false;
  if (typeof P.onBedBreak === "function") P.onBedBreak({ player: p, block: { dimension: w, location: { x: -8, y: 64, z: 0 } }, brokenBlockPermutation: { type: { id: "minecraft:red_bed" } } });
  const afterBreak = S.homeOf(p, C.getCfg(p));
  ok(afterBreak?.pic === "home", `after bed is broken, marker reverts from Bed to Home (${JSON.stringify(afterBreak)})`);

  // Moving spawnpoint to a new coordinate invalidates old bed confirmation
  bedPresent = true;
  if (typeof P.syncBed === "function") P.syncBed(p);
  p.getSpawnPoint = () => ({ dimension: w, x: 40, y: 64, z: 40 });
  const movedSpawn = S.homeOf(p, C.getCfg(p));
  ok(movedSpawn?.pic === "home", `moving spawnpoint away from bed stops showing Bed (${JSON.stringify(movedSpawn)})`);
}

// 4. Priority under crowding, overlap, pan, shapes, full map, and fallback
{
  const w = flat();
  w.getBlock = ({ x, y, z }) => ({ typeId: x === -10 && y === 64 && z === -10 ? "minecraft:blue_bed" : "minecraft:air" });
  const p = person(w, { mapSpawn: true });
  p.getSpawnPoint = () => ({ dimension: w, x: -10, y: 64, z: -10 });
  p.location = { x: -9.5, y: 64, z: -9.5 };
  if (typeof P.syncBed === "function") P.syncBed(p);
  p.location = { x: 0.5, y: 64, z: 0.5 };

  // Add 15 waypoints, 6 anthills, 1 portal, 1 major boss (Ares) overlapping 1 king (Therizinosaurus), 1 Baryonyx
  for (let i = 0; i < 15; i++) {
    W.setWaypoint(p, { name: "WP" + i, pic: "star", auto: false, x: ((i % 5) - 2) * 7, z: (Math.floor(i / 5) - 1) * 7 + (i === 7 ? 3 : 0) });
  }
  W.setWaypoint(p, { name: "FarGoal", pic: "pin", auto: false, x: 300, z: 0 });
  for (let i = 0; i < 6; i++) W.found(p, "nest", w.id, { x: -14 + i * 5, y: 64, z: 12 });
  W.found(p, "portal", w.id, { x: 22, y: 64, z: 4 });
  w.ents.push(
    Object.assign(beast("king_overlap", "qol:look_therizinosaurus_canon", 8, -8), { dimension: w }),
    Object.assign(beast("boss_overlap", "qol:ares_1", 8, -8), { dimension: w }),
    Object.assign(beast("king_bary", "qol:look_baryonyx_concept", -10, 6), { dimension: w }),
  );
  const mini = cellsOf(draw(p, M.MINI[0], "circle").signs, "c");
  const textMini = say(mini);
  ok(mini.length === S.SLOTS, `crowded minimap fills all ${S.SLOTS} slots (${mini.length})`);
  ok(textMini.includes("lead pin") && textMini.includes("several ares") && textMini.includes("baryonyx") && textMini.includes("bed"),
    `under heavy waypoint crowding, lead, Ares (outranking overlapping king with + badge), Baryonyx, and confirmed Bed survive (${textMini})`);

  // Full Map shows all major bosses, kings, bed, portal, waypoints up to SLOTS_HUGE
  w.ents.push(
    Object.assign(beast("humb", "qol:humbaba_4", -25, -15), { dimension: w }),
    Object.assign(beast("hydr", "qol:hydra_2", 25, -15), { dimension: w }),
    Object.assign(beast("nyar", "qol:nyarlathotep_3", -25, 15), { dimension: w }),
    Object.assign(beast("antq", "qol:ant_queen", 25, 15), { dimension: w }),
  );
  const full = cellsOf(draw(p, M.FULL, "square").signs, "h");
  const textFull = say(full);
  ok(full.length === S.SLOTS_HUGE && ["ares", "humbaba", "hydra", "nyarlathotep", "ant_queen", "baryonyx", "bed", "portal"].every((k) => textFull.includes(k)),
    `Full Map displays all distinct pack bosses, king, confirmed bed, and portal (${textFull})`);

  // Hex & square masks clamp rim bosses and lead cleanly
  for (const shape of ["circle", "hex", "square"]) {
    const r = draw(p, M.MINI[1], shape);
    const l = cellsOf(r.signs, "m");
    ok(l.some((s) => s.pic === D.LEAD.pin) && l.some((s) => s.pic >= D.POINTER), `${shape} mask keeps followed lead and pointer visible`);
  }

  // Boss toggle off hides all bosses & kings cleanly without leaving boss radar dots
  C.getCfg(p).mapSignsOff = { boss: true };
  const bossOff = draw(p, M.MINI[0], "circle");
  const bossOffText = say(cellsOf(bossOff.signs, "c"));
  ok(!/ares|humbaba|hydra|nyarlathotep|ant_queen|baryonyx|therizinosaurus|boss/.test(bossOffText) && !bossOff.gridText.includes(A.RADAR.boss),
    `Bosses toggle OFF hides all boss/king stickers and radar marks (${bossOffText})`);
  C.getCfg(p).mapSignsOff = {};

  // Points fallback restores map points cleanly
  C.getCfg(p).mapStickers = false;
  const pts = draw(p, M.MINI[1], "circle");
  ok(!pts.signs && pts.gridText.includes(A.RADAR.spawn) && pts.gridText.includes(A.RADAR.boss),
    "points fallback (mapStickers: false) emits no sticker payload and draws map points/boss radar");

  // Portal outranks anthills under crowding & overlap
  const pw = flat(), pp = person(pw);
  for (let i = 0; i < 12; i++) W.found(pp, "nest", pw.id, { x: ((i % 4) - 1.5) * 6, y: 64, z: (Math.floor(i / 4) - 1) * 6 });
  W.found(pp, "portal", pw.id, { x: -9, y: 64, z: -6 });
  const pText = say(cellsOf(draw(pp, M.MINI[0], "circle").signs, "c"));
  ok(pText.includes("portal"), `portal survives anthill crowding & overlap (${pText})`);
}

// 5. Hardcoded HUD IDs stable + true HD 96x96 PNG assets across all signs
{
  ok(D.NONE === 100 && D.PILE.pin === 103 && D.ONE.house === 104 && D.ONE.star === 116,
    `HUD hardcoded sign IDs preserved (NONE=${D.NONE}, PILE.pin=${D.PILE.pin}, ONE.house=${D.ONE.house}, ONE.star=${D.ONE.star})`);
  const allNums = [D.NONE, ...NAME.keys()];
  const missing = [], badDims = [];
  for (const n of allNums) {
    const f = `${process.env.QOL_RP}/textures/ui/signs/s${n}.png`;
    if (!existsSync(f)) { missing.push(n); continue; }
    const sz = pngSize(f);
    if (!sz || sz[0] < 96 || sz[1] < 96) badDims.push(`s${n}:${sz}`);
  }
  ok(!missing.length && allNums.every((n) => n >= 100 && n <= 999), `all ${allNums.length} sign PNGs exist in [100..999] (${missing})`);
  ok(!badDims.length, `all ${allNums.length} sign PNGs are HD >= 96x96 (not 48x48 upscaled 16px) (${badDims.slice(0, 5)})`);
}

console.log(bad ? `\n${bad} FAILED` : "\nall passed");
if (bad) process.exitCode = 1;
