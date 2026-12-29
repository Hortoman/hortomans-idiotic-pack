import * as Server from "@minecraft/server";
const { world, system, ItemStack } = Server;
import { ModalFormData, ActionFormData, MessageFormData } from "@minecraft/server-ui";
import { giveChain, SWORD, HILT } from "./chainsword.js";
import { startEvent, EVENT_IDS, eventTitle, spawnTestMob, spawnEntityById, eventShelved, eventNote, eventTimerLeft, eventTimerSkip } from "./events.js";
import { DAILY, DAILY_IDS, WORLD_DAILY_IDS, FAITH_EVENTS, WEEKDAYS, dailyAllowed, setDailyAllowed, triggerDaily, todayLine } from "./days.js";
import { CONCEPT_EVENTS, CONCEPT_MOBS } from "./concepts.js";
import { giveAntItems } from "./ants.js";
import { tellNearest, nestHere } from "./nests.js";
import { getCfg, saveCfg, resetCfg, getWaypoint, setWaypoint } from "./config.js";
import { MINI, POINTER_MODES, surfaceChance, projectionMode } from "./map.js";
import { SURFACE_ENGINES, surfaceEngineByIndex, nextSurfaceEngineIndex, resolveSurfaceEngine } from "./map_engines.js";
import { renderSide, heightRange } from "./sidemap.js";
import { setMenuOpen } from "./hud.js";
import { sortInventory } from "./extras.js";
import { dumpMatching } from "./organize.js";
import { FAITHS, FAITH_LABEL, getFaith, getCirc, setFaith, setCirc } from "./faith.js";
import { giveKippa } from "./kippa.js";
import { placeTower, whereBabel, drainBabel, redigBabel } from "./babel.js";
import { giveMecca } from "./mecca.js";
import { fireLaser } from "./lasers.js";
import { giveSatanItem, DEAD_BAT, DARK_PACT } from "./satanist.js";
import { warnOnce } from "./util.js";
import { marsEnter, marsLeave, marsGo } from "./mars.js";
import { zooEnter, zooLeave, zooStatus, cancelZooBuild, runZooProbe } from "./zoo.js";
import { showZooDiagnostics } from "./zoo_diag.js";
import { showPackDiagnostics } from "./pack_diag.js";
import { openWheelStack } from "./wheel.js";
import { ZOO } from "./zoo_data.js";
import { SPAWN_FAMILIES, SPAWN_RATES, getSpawnCfg, saveSpawnCfg, nearbyEcosystem, spawnStats, clearDisabledWild, tryAmbientSpawn } from "./spawns.js";

// 6-pillar Control Center with Pack Menu item (qol:mod_menu), compass quick-map, clock,
// toggleable gestures, slash commands (/qol:menu, /qol:map, /qol:zoo, /qol:diag),
// integrated icon buttons, clean bold typography, live world-spawn controls & pack diagnostics.
export const MENU_ITEM = "qol:mod_menu";
const GOT_MENU_KEY = "qol:got_menu";

const ICON = (name) => `textures/ui/menu/${name}`;
const CORNER_NAMES = ["Top left", "Top right", "Bottom left", "Bottom right"];
const MAX_BLOCKS = [16, 32, 64, 128, 256];
const FILL_MAX = [64, 128, 256, 512];
const VIEWS = ["Auto (Scanner underground)", "Surface map", "Terraria Scanner"];
const SHAPES = ["Round (Circle)", "Hex (Hexagon)", "Square"];
const FRAME_STYLES = ["Clean White HUD", "Iron & Brass", "Tactical Cyan", "Borderless"];
const FRAME_SHORT = ["White", "Brass", "Cyan", "None"];
const FRAME_ICON = ["frame_white", "frame_brass", "frame_cyan", "frame_none"];
const SHAPE_SHORT = ["Round", "Hex", "Square"];
const SHAPE_ICON = ["shape_round", "shape_hex", "shape_square"];
const VIEW_ICON = ["view_auto", "view_surface", "view_scanner"];
const ENTITY_STYLES = ["Off", "Archetype Icons (2x2 Bosses)", "Clean Dots"];
const MOB_HP = ["Off", "HP bar", "HP bar + tags"];
const TREE_MODES = ["Off", "Fell tree", "Fell + replant", "Fell + replant + leaves"];
const RANDOM_IDS = EVENT_IDS.filter((id) => !eventShelved(id));

const badge = (on) => (on ? "§a● ON§r" : "§c○ OFF§r");
const statusWord = (on) => (on ? "§a● ON§r" : "§c○ OFF§r");
const VIEW_SHORT = ["Auto", "Surface", "Scanner"];

// Known Tome portraits available in QoL_RP/textures/ui/tome/
const TOME_ICONS = new Set([
  "amblypygid", "anomalocaris", "ant_larva", "ant_queen", "baryonyx", "chupacabra",
  "deinocheirus", "devils_horse", "elasmosaur", "frigatebird", "gigantoraptor", "hatzegopteryx",
  "jaekelopterus", "kangaroo", "komodo", "maip", "mantis", "microraptor", "mixopterus",
  "mosasaur", "pelican", "rock_troll", "saurophaganax", "scorpion", "seagull", "sharovipteryx",
  "shrew", "soldier_ant", "solifuge", "spitter", "therizinosaurus", "tree_lurker", "trilobite",
  "uropygid", "worker_ant",
]);

function mobIcon(id) {
  const short = String(id ?? "").replace(/^qol:/, "");
  if (short.startsWith("look_therizinosaurus_")) return "textures/ui/tome/therizinosaurus";
  if (short.startsWith("look_baryonyx_")) return "textures/ui/tome/baryonyx";
  if (short === "mantis_male") return "textures/ui/tome/mantis";
  if (short.startsWith("alien_") || short.startsWith("astronaut_")) return ICON("mars");
  if (TOME_ICONS.has(short)) return `textures/ui/tome/${short}`;
  return ICON("mobs");
}

// ---- Dynamic Family / Class Grouping for ALL pack mobs (reads ZOO.mobs + chicken_jockey)
export const MOB_FAMILIES = [
  {
    id: "kings",
    title: "Kings & Icons",
    sub: "Therizinosaurus, Baryonyx & look previews",
    icon: "textures/ui/tome/therizinosaurus",
    match: (s) => /^(therizinosaurus|baryonyx|look_therizinosaurus_|look_baryonyx_)/.test(s),
  },
  {
    id: "megafauna",
    title: "Megafauna",
    sub: "Diprotodon, Megatherium, Palorchestes & kin",
    icon: ICON("mobs"),
    match: (s) => /(diprotodon|megatherium|palorchestes|thylacoleo|whollydooleya|echidna|pangolin)/.test(s),
  },
  {
    id: "arthropods",
    title: "Ants, Termites & Arthropods",
    sub: "Ant colony, termites, mantis, scorpions & beetles",
    icon: "textures/ui/tome/mantis",
    match: (s) => /^(worker_ant|soldier_ant|ant_queen|ant_larva|mantis|mantis_male|scorpion|amblypygid|uropygid|solifuge|trilobite)|_(beetle|rhino|termite)|^(look_)?(beetle|rhino|termite)/.test(s),
  },
  {
    id: "clawed",
    title: "Clawed Beasts & Predators",
    sub: "Dinosaurs, chupacabra, komodo, spitter & shrew",
    icon: "textures/ui/tome/deinocheirus",
    match: (s) => /^(deinocheirus|gigantoraptor|maip|saurophaganax|chupacabra|komodo|spitter|shrew)$/.test(s),
  },
  {
    id: "sea",
    title: "Sea & Swamp",
    sub: "Mosasaurs, elasmosaurs & aquatic predators",
    icon: "textures/ui/tome/mosasaur",
    match: (s) => /^(mosasaur|elasmosaur|anomalocaris|jaekelopterus|mixopterus|devils_horse)$/.test(s),
  },
  {
    id: "sky",
    title: "Sky & Gliders",
    sub: "Pterosaurs, cargo birds & forest gliders",
    icon: "textures/ui/tome/hatzegopteryx",
    match: (s) => /^(hatzegopteryx|pelican|frigatebird|seagull|microraptor|sharovipteryx)$/.test(s),
  },
  {
    id: "mars",
    title: "Mars & Aliens",
    sub: "Aliens & astronauts",
    icon: ICON("mars"),
    match: (s) => /^(alien_|astronaut_)/.test(s),
  },
  {
    id: "misc",
    title: "Lurkers, Marsupials & Misc",
    sub: "Kangaroo, lurkers, trolls, idiots & others",
    icon: "textures/ui/tome/kangaroo",
    match: () => true,
  },
];

function mobSubtitle(m, short) {
  if (m.customSub) return m.customSub;
  if (short.startsWith("look_")) return `Look preview · ${m.large ? "Large" : "Small"}`;
  const tags = [];
  if (short === "therizinosaurus" || short === "baryonyx") tags.push("Icon");
  else if (short === "mantis" || short === "scorpion") tags.push("Star");
  tags.push(m.large ? "Large" : "Small");
  tags.push(m.water ? "Water" : "Land");
  return tags.join(" · ");
}

export function groupedMobs(mobs = ZOO.mobs) {
  const buckets = new Map(MOB_FAMILIES.map((f) => [f.id, []]));
  const all = [
    ...mobs.map((m) => ({
      id: m.id,
      short: m.id.replace(/^qol:/, ""),
      title: m.name,
      sub: mobSubtitle(m, m.id.replace(/^qol:/, "")),
      icon: m.icon || mobIcon(m.id),
      spawn: (p) => spawnEntityById(p, m.id),
    })),
    {
      id: "chicken_jockey",
      short: "chicken_jockey",
      title: "Chicken Jockey",
      sub: "Event mob · Vanilla baby zombie + chicken",
      icon: ICON("events"),
      spawn: (p) => spawnTestMob(p, "jockey"),
    },
  ];
  for (const item of all) {
    const fam = MOB_FAMILIES.find((f) => f.match(item.short)) ?? MOB_FAMILIES[MOB_FAMILIES.length - 1];
    buckets.get(fam.id).push(item);
  }
  return MOB_FAMILIES.map((f) => ({ ...f, items: buckets.get(f.id) }));
}

// ---- Playstyle Presets (apply to Player cfg + clearly marked [World] spawn state)
const PROFILE_LABEL = {
  ecosystem: "Ecosystem Explorer",
  clean: "Clean QoL",
  full: "Full Pack",
  minimal: "Minimal",
};

function allEventsMap(off) {
  const m = {};
  if (off) { for (const id of RANDOM_IDS) m[id] = true; }
  return m;
}

export function applyProfile(player, id) {
  if (!PROFILE_LABEL[id]) return { ok: false, reason: "Unknown profile" };
  const cfg = getCfg(player);
  const wasNight = cfg.nightVision;
  if (id === "full") {
    Object.assign(cfg, {
      minimap: true, mapCoords: true, mapContext: true, mapSpawn: true, mapSlice: true,
      nightVision: true, mobHp: 2, treeCap: true, leafDecay: true, replant: true, veinMiner: true,
      cropHarvest: true, stalkHarvest: true, autoTool: true, autoCrossbow: true, autoRefill: true,
      fillMode: true, deathCoords: true, deathTrail: true, durabilityWarn: true, gestures: true,
      schizo: true, creeperLeap: true, faith: true, idiotMeter: true, eventTimer: true,
      eventOff: allEventsMap(false), profile: "full",
    });
    saveSpawnCfg({ enabled: true, rate: 2, off: {} });
  } else if (id === "ecosystem") {
    Object.assign(cfg, {
      minimap: true, mapCoords: true, mapContext: true, mapSpawn: true, mapSlice: true,
      nightVision: true, mobHp: 2, treeCap: true, leafDecay: true, replant: true, veinMiner: true,
      cropHarvest: true, stalkHarvest: true, autoTool: true, autoCrossbow: true, autoRefill: true,
      fillMode: false, deathCoords: true, deathTrail: true, durabilityWarn: true, gestures: true,
      schizo: false, creeperLeap: false, faith: false, idiotMeter: false, eventTimer: false,
      eventOff: allEventsMap(true), profile: "ecosystem",
    });
    saveSpawnCfg({ enabled: true, rate: 2, off: {} });
  } else if (id === "clean") {
    Object.assign(cfg, {
      minimap: true, mapCoords: true, mapContext: true, mapSpawn: true, mapSlice: true,
      nightVision: true, mobHp: 2, treeCap: true, leafDecay: true, replant: true, veinMiner: true,
      cropHarvest: true, stalkHarvest: true, autoTool: true, autoCrossbow: true, autoRefill: true,
      fillMode: true, deathCoords: true, deathTrail: true, durabilityWarn: true, gestures: true,
      schizo: false, creeperLeap: false, faith: false, idiotMeter: false, eventTimer: false,
      eventOff: allEventsMap(true), profile: "clean",
    });
    saveSpawnCfg({ enabled: false, rate: 2, off: {} });
  } else {
    Object.assign(cfg, {
      minimap: false, giantMap: false, giantLayer: null, nightVision: false, mobHp: 0,
      treeCap: false, veinMiner: false, fillMode: false, autoTool: false, autoCrossbow: false,
      autoRefill: false, cropHarvest: false, stalkHarvest: false, chestSneak: false,
      deathCoords: true, deathTrail: false, durabilityWarn: false, gestures: true,
      schizo: false, creeperLeap: false, faith: false, idiotMeter: false, eventTimer: false,
      eventOff: allEventsMap(true), profile: "minimal",
    });
    saveSpawnCfg({ enabled: false, rate: 2, off: {} });
  }
  saveCfg(player);
  if (wasNight && !cfg.nightVision) { try { player.removeEffect?.("night_vision"); } catch {} }
  try { player.onScreenDisplay.setActionBar(`§aProfile: §f${PROFILE_LABEL[id]}`); } catch {}
  return { ok: true, id, label: PROFILE_LABEL[id] };
}

function chaosIsOn(cfg) {
  const anyEventOn = RANDOM_IDS.some((id) => !cfg.eventOff?.[id]);
  return Boolean(anyEventOn || cfg.schizo || cfg.creeperLeap || cfg.idiotMeter);
}

function toggleChaosMaster(player, cfg) {
  const turnOn = !chaosIsOn(cfg);
  cfg.schizo = turnOn;
  cfg.creeperLeap = turnOn;
  cfg.idiotMeter = turnOn;
  cfg.eventTimer = turnOn;
  cfg.eventOff = allEventsMap(!turnOn);
  saveCfg(player);
  try { player.onScreenDisplay.setActionBar(turnOn ? "§aEvents & Chaos ON" : "§7Events & Chaos OFF"); } catch {}
}

// ---- Settings fields (clean bold white labels + muted grey hints on dark ModalForm background)
const hdr = (text) => ({ t: "header", l: `§f§l${text}` });
const lbl = (text) => ({ t: "label", l: text });
const div = () => ({ t: "divider" });

const F = {
  autoTool: { k: "autoTool", t: "toggle", l: "§f§lAuto tool§r §7(best hotbar tool / weapon)" },
  autoCrossbow: { k: "autoCrossbow", t: "toggle", l: "§f§lCrossbow swap§r §7(auto-swap loaded)" },
  tree: { k: "_tree", t: "choice", l: "§f§lTree capitator§r §7(axe)", opts: TREE_MODES,
    get: (c) => (!c.treeCap ? 0 : c.replant ? (c.leafDecay ? 3 : 2) : 1),
    set: (c, i) => { c.treeCap = i > 0; c.replant = i >= 2; c.leafDecay = i === 3; } },
  veinMiner: { k: "veinMiner", t: "toggle", l: "§f§lVein miner§r §7(pickaxe)" },
  maxBlocks: { k: "maxBlocks", t: "choice", l: "§f§lMax blocks per job", opts: MAX_BLOCKS.map(String), get: (c) => Math.max(0, MAX_BLOCKS.indexOf(c.maxBlocks)), set: (c, i) => { c.maxBlocks = MAX_BLOCKS[i]; } },
  sneakToActivate: { k: "sneakToActivate", t: "toggle", l: "§f§lRequire sneak for tree / vein" },
  dropsToPlayer: { k: "dropsToPlayer", t: "toggle", l: "§f§lSend drops straight to inventory" },
  fillMode: { k: "fillMode", t: "toggle", l: "§f§lArea tools§r §7(crouch-mark 2 corners)" },
  fillMax: { k: "fillMax", t: "choice", l: "§f§lMax blocks per area job", opts: FILL_MAX.map(String), get: (c) => Math.max(0, FILL_MAX.indexOf(c.fillMax)), set: (c, i) => { c.fillMax = FILL_MAX[i]; } },
  cropHarvest: { k: "cropHarvest", t: "toggle", l: "§f§lRight-click crops§r §7(harvest + replant)" },
  stalkHarvest: { k: "stalkHarvest", t: "toggle", l: "§f§lBreak stalks§r §7(cane, bamboo, kelp)" },
  autoRefill: { k: "autoRefill", t: "toggle", l: "§f§lAuto refill§r §7(blocks, food, tools, armor)" },
  chestSneak: { k: "chestSneak", t: "toggle", l: "§f§lSneak + empty hand dumps into chest" },
  mobHp: { k: "mobHp", t: "choice", l: "§f§lMob HP bar", opts: MOB_HP },
  minimap: { k: "minimap", t: "toggle", l: "§f§lMinimap enabled" },
  mapShape: { k: "mapShape", t: "choice", l: "§f§lShape", opts: SHAPES },
  mapFrameStyle: { k: "mapFrameStyle", t: "choice", l: "§f§lBorder style", opts: FRAME_STYLES },
  mapEdgeTrack: { k: "mapEdgeTrack", t: "toggle", l: "§f§lEdge tracking§r §7(off-screen players & threats)" },
  mapSize: { k: "mapSize", t: "choice", l: "§f§lSize", opts: MINI.map((m) => m.name) },
  mapProjection: { k: "mapProjection", t: "choice", l: "§f§lMap Engine", opts: SURFACE_ENGINES.map((e) => e.option), tip: "2.5D Diorama runs at 1x-2x outside Nether; Rei 2D runs everywhere." },
  mapZoom: { k: "mapZoom", t: "slider", l: "§f§lMap Zoom§r §7(1x–2x 2.5D · 3x–4x Rei 2D)", min: 1, max: 4, step: 1, tip: "Stride in blocks per map cell. Shared with Fullmap." },
  mapCorner: { k: "mapCorner", t: "choice", l: "§f§lScreen corner", opts: CORNER_NAMES, tip: "Top right clears Hunger, Night Vision and Android Jump." },
  mapView: { k: "mapView", t: "choice", l: "§f§lView mode", opts: VIEWS },
  mapEntityStyle: { k: "mapEntityStyle", t: "choice", l: "§f§lEntity markers", opts: ENTITY_STYLES },
  mapPointer: { k: "mapPointer", t: "choice", l: "§f§lPlayer pointer", opts: POINTER_MODES },
  mapCompass: { k: "mapCompass", t: "toggle", l: "§f§lAnimated pixel compass§r §7(16-dir dial beside map)", tip: "Shows the brass pocket compass dial next to corner minimaps." },
  mapCoords: { k: "mapCoords", t: "toggle", l: "§f§lCoordinates + compass direction" },
  mapContext: { k: "mapContext", t: "toggle", l: "§f§lContext line§r §7(mode, threats, distance)" },
  mapSlice: { k: "mapSlice", t: "toggle", l: "§f§lSide slice while crouching" },
  mapSpawn: { k: "mapSpawn", t: "toggle", l: "§f§lSpawn point marker" },
  deathCoords: { k: "deathCoords", t: "toggle", l: "§f§lDeath marker & chat coordinates" },
  deathTrail: { k: "deathTrail", t: "toggle", l: "§f§lDeath trail particles" },
  sonarHazards: { k: "sonarHazards", t: "toggle", l: "§f§lScan headroom, floor & drops" },
  oreArrows: { k: "oreArrows", t: "toggle", l: "§f§lOre depth marks§r §7(above / below)" },
  sonarPing: { k: "sonarPing", t: "toggle", l: "§f§lScanner sweep on release · tap for nearby layers" },
  durabilityWarn: { k: "durabilityWarn", t: "toggle", l: "§f§lLow durability warning" },
  nightVision: { k: "nightVision", t: "toggle", l: "§f§lNight vision§r §7(fullbright)" },
  gestures: { k: "gestures", t: "toggle", l: "§f§lLook + sneak gestures§r §7(down=Menu, up=Map)", tip: "Disable if you prefer the top-bar HUD button or Pack Menu item." },
  hudButton: { k: "hudButton", t: "toggle", l: "§f§lFloating HUD button§r §7(uses Slot 9 springback)", tip: "Tap top-bar icon when Pack Menu is in Slot 9 to open Quick Wheel." },
  jadeHud: { k: "jadeHud", t: "toggle", l: "§f§lTop-center Jade mob pill§r §7(keeps actionbar clean)", tip: "Moves crosshair mob HP into the top-center translucent pill." },
  petWheel: { k: "petWheel", t: "toggle", l: "§f§lCrouch + tap mount wheel§r §7(6-slot commands)", tip: "Off keeps instant Wait/Follow; Pack Menu/Reins/Whistle always open the wheel." },
  idiotMeter: { k: "idiotMeter", t: "toggle", l: "§f§lIdiot meter" },
  eventTimer: { k: "eventTimer", t: "toggle", l: "§f§lEvent countdown under meter" },
  faith: { k: "faith", t: "toggle", l: "§f§lReligion system§r §7(BETA)" },
  schizo: { k: "schizo", t: "toggle", l: "§f§lSchizophrenia§r §7(vanishing mobs + flash)" },
  creeperLeap: { k: "creeperLeap", t: "toggle", l: "§f§lJumping creepers" },
};

// ---- Helpers
const page = (title, sub, icon, items, body = "", grid = false, extra = {}) => ({ kind: "page", title, sub, icon, items, body, grid, ...extra });
const form = (title, sub, icon, fields, opts = {}) => ({ kind: "form", title, sub, icon, fields, ...opts });
const action = (title, sub, icon, run) => ({ kind: "action", title, sub, icon, run });
const text = (x, cfg, player) => (typeof x === "function" ? x(cfg, player) : x);
const current = (f, cfg) => (f.get ? f.get(cfg) : cfg[f.k]);

const MAP_PRESETS = [
  { id: "explore", label: "Explore 2.5D", sub: "1x · 2.5D Diorama", apply: (c) => { c.minimap = true; c.mapView = 1; c.mapProjection = 0; c.mapZoom = 1; } },
  { id: "tactical", label: "Tactical 2D", sub: "1x · Rei 2D Satellite", apply: (c) => { c.minimap = true; c.mapView = 1; c.mapProjection = 1; c.mapZoom = 1; } },
  { id: "scanner", label: "Cave Scanner", sub: "1x · Underground sonar", apply: (c) => { c.minimap = true; c.mapView = 2; c.mapZoom = 1; } },
];

export function mapPresetIndex(cfg) {
  if (cfg?.mapView === 2) return 2;
  if (cfg?.mapProjection === 1) return 1;
  return 0;
}

export function cycleMapPreset(player) {
  const cfg = getCfg(player);
  const next = MAP_PRESETS[(mapPresetIndex(cfg) + 1) % MAP_PRESETS.length];
  next.apply(cfg);
  saveCfg(player);
  try { player.onScreenDisplay.setActionBar(`§fMap preset: §b${next.label} §7(${next.sub})`); } catch {}
  return next;
}

const sortQuick = (player) => {
  try { sortInventory(player); player.sendMessage("§aInventory sorted."); } catch (e) { warnOnce("sort", e); }
};
const dumpQuick = (player) => {
  try { dumpMatching(player); } catch (e) { warnOnce("dump", e); }
};

function hubTabs(activeId) {
  const defs = [
    ["hub", "Hub", (p) => { open(p, buildRoot(), []); return "async"; }],
    ["map", "Map", (p) => { open(p, MAP_PAGE, [buildRoot()]); return "async"; }],
    ["settings", "Settings", (p) => { open(p, buildSettingsPage(), [buildRoot()]); return "async"; }],
    ["cheats", "Cheats", (p) => { open(p, buildCheatsPage(), [buildRoot()]); return "async"; }],
  ];
  return defs.map(([id, label, run]) => ({ active: id === activeId, label, run }));
}

function subDock() {
  return [
    { label: "Sort", icon: ICON("sort_inv"), run: sortQuick },
    { label: "Chests", icon: ICON("dump_chests"), run: dumpQuick },
    { label: "Fullmap", icon: ICON("map"), run: (p, c) => openGiant(p, c) },
    { label: "Back", icon: ICON("back"), isBack: true },
  ];
}

function rootDock() {
  return [
    { label: "Wheel", icon: ICON("quick"), run: (p) => { openQuickWheel(p); return "async"; } },
    { label: "Fullmap", icon: ICON("map"), run: (p, c) => openGiant(p, c) },
    { label: "Zoo", icon: ICON("zoo"), run: (p) => { open(p, buildZooPage(), [buildRoot()]); return "async"; } },
    { label: "Diag", icon: ICON("diag"), run: (p, c, back) => openPackDiagAction(p, back) },
  ];
}

// Keep menuOpen continuously true across sub-page transitions (zero HUD flicker)
const activeMenus = new Set();
function enterMenuMode(id) {
  if (!activeMenus.has(id)) {
    activeMenus.add(id);
    setMenuOpen(id, true);
  }
}
function leaveMenuMode(id) {
  if (activeMenus.delete(id)) setMenuOpen(id, false);
}

function closeGiant(player) {
  const cfg = getCfg(player);
  if (cfg.giantMap || cfg.giantLayer != null) {
    cfg.giantMap = false;
    cfg.giantLayer = null;
    saveCfg(player);
  }
}

function openGiant(player, cfg) {
  cfg.giantMap = true;
  cfg.giantLayer = null;
  saveCfg(player);
  try { player.onScreenDisplay.setActionBar("§fHuge map ON §7(closes on next menu)"); } catch {}
  return "close";
}

function showSideMap(player, back) {
  const cfg = getCfg(player);
  let side;
  try { side = renderSide(player, cfg); } catch (e) { warnOnce("sidemap", e); side = "§cSide map failed to draw."; }
  const [minY, maxY] = heightRange(player.dimension);
  const py = Math.floor(player.location.y);
  const f = new ModalFormData().title("Full side map");
  if (typeof f.label === "function") f.label(side);
  else f.dropdown(side, ["Full side profile (reopen to refresh)"], { defaultValueIndex: 0 });
  const sliderLabel = `§f§lLayer y to scan§r §7(${minY}..${maxY - 1}, you y${py})`;
  f.slider(sliderLabel, minY, maxY - 1, { valueStep: 1, defaultValue: Math.min(maxY - 1, Math.max(minY, py)) });
  try { f.submitButton("Open layer scan"); } catch {}
  present(player, f, (res) => {
    if (res.canceled) { system.runTimeout(back, 1); return; }
    const valIdx = typeof f.label === "function" ? 0 : 1;
    const y = Number(res.formValues?.[valIdx] ?? res.formValues?.[1]);
    if (!Number.isFinite(y)) { system.runTimeout(back, 1); return; }
    let chance = 0;
    try { chance = surfaceChance(player, y, minY); } catch (e) { warnOnce("surface-chance", e); }
    cfg.giantMap = true;
    cfg.giantLayer = chance > 0.7 ? "surface" : y;
    saveCfg(player);
    try { player.onScreenDisplay.setActionBar(cfg.giantLayer === "surface" ? `§fHuge surface map §7(y${y})` : `§fHuge layer scan y${y}`); } catch {}
    leaveMenuMode(player.id);
  }, 0, true);
}

function mapStatusText(cfg, player) {
  if (!cfg.minimap) return "§c○ OFF§r";
  const shape = SHAPE_SHORT[cfg.mapShape ?? 0] ?? "Round";
  const frame = FRAME_SHORT[cfg.mapFrameStyle ?? 0] ?? "White";
  const sz = MINI[cfg.mapSize]?.name?.split(" ")[1] ?? "37x37";
  const z = Math.max(1, Math.min(4, Math.round(Number(cfg.mapZoom) || 1)));
  const view = VIEW_SHORT[cfg.mapView ?? 0] ?? "Auto";
  const scale = cfg.mapView === 2 ? "1x" : z + "x · " + resolveSurfaceEngine(cfg, player?.dimension?.id).badge;
  return `§a● ON§r §7· ${view} · ${shape} (${frame}) · ${sz} · ${scale}`;
}

function engineStatusLabel(cfg, player) {
  const chosen = surfaceEngineByIndex(cfg.mapProjection);
  const z = Math.max(1, Math.min(4, Math.round(Number(cfg.mapZoom) || 1)));
  if (cfg.mapView === 2) return `${chosen.label} (Scanner active)`;
  if (chosen.id === "relief" && player?.dimension?.id === "minecraft:nether") return `${chosen.label} (Rei 2D in Nether)`;
  if (chosen.id === "relief" && z > 2) return `${chosen.label} (Rei 2D at ${z}x)`;
  return chosen.label;
}

function spawnStatusText() {
  const sc = getSpawnCfg();
  if (!sc.enabled) return "§cOFF§r";
  const active = SPAWN_FAMILIES.filter((f) => !sc.off[f.id]).length;
  return `§aON§r §7· ${active}/${SPAWN_FAMILIES.length} fam · ${SPAWN_RATES[sc.rate]}`;
}

function zooStatusText() {
  const s = zooStatus();
  if (s.building) return "§7Building...";
  if (s.built && s.pending > 0) return `§7Streaming (${s.pending} left)`;
  if (s.built) return "§aReady§r";
  if (s.lastDiag?.ok === false && s.lastDiag.stage !== "none") return `§cFAIL§r §7(${s.lastDiag.stage})`;
  return "§7Needs build";
}

function toggleMinimap(player, cfg) {
  cfg.minimap = !cfg.minimap;
  saveCfg(player);
  try { player.onScreenDisplay.setActionBar(cfg.minimap ? "§aMinimap ON" : "§7Minimap OFF"); } catch {}
}

function giveMenuItem(player) {
  try {
    const c = player.getComponent("minecraft:inventory")?.container;
    if (!c) return false;
    c.addItem(new ItemStack(MENU_ITEM, 1));
    player.sendMessage("§aYou got the Pack Menu item.");
    return true;
  } catch (e) { warnOnce("give-menu-item", e); return false; }
}

function toggleWaypoint(player) {
  const wp = getWaypoint(player);
  if (wp) { setWaypoint(player, null); try { player.sendMessage("§7Waypoint cleared."); } catch {} }
  else {
    const saved = setWaypoint(player, { name: "Pin", dim: player.dimension?.id, x: player.location.x, y: player.location.y, z: player.location.z });
    try { player.sendMessage(saved ? `§aWaypoint set at ${saved.x}, ${saved.y}, ${saved.z}.` : "§cCould not save waypoint."); } catch {}
  }
}

function confirmResetDialog(player, back) {
  const m = new MessageFormData()
    .title("Reset My Settings to Defaults")
    .body("§f§lReset personal settings?§r\n§7Restores your minimap, toggles, and profile back to Full Pack defaults.\n\nWorld Overworld spawns are unchanged.")
    .button1("Reset now")
    .button2("Cancel");
  enterMenuMode(player.id);
  m.show(player).then((res) => {
    if (!res.canceled && res.selection === 0) {
      resetCfg(player);
      try { player.sendMessage("§aSettings reset to defaults."); } catch {}
    }
    system.runTimeout(back, 1);
  }).catch((e) => {
    warnOnce("reset-dialog", e);
    system.runTimeout(back, 1);
  });
}

function openPackDiagAction(player, back) {
  showPackDiagnostics(player, () => system.runTimeout(back, 1), (p, done) => runZooProbe(p, done));
  return "async";
}

// ---- Pillar 1: Quick Control & Profiles
function buildQuickPage() {
  const profileBtn = (id, sub) => action(
    (cfg) => `${cfg.profile === id ? "§a✓ §r" : ""}${PROFILE_LABEL[id]}`,
    sub,
    ICON("quick"),
    (player) => { applyProfile(player, id); },
  );
  const presetsPage = page(
    "Playstyle Presets",
    (cfg) => `Active: ${PROFILE_LABEL[cfg.profile] ?? "Custom"}`,
    ICON("quick"),
    [
      profileBtn("ecosystem", "QoL + Minimap + [World] Spawns · Chaos OFF"),
      profileBtn("clean", "Pure QoL + Minimap · Spawns & Chaos OFF"),
      profileBtn("full", "Everything ON including [World] Spawns & Chaos"),
      profileBtn("minimal", "Minimal HUD, manual tools · Spawns & Chaos OFF"),
    ],
    "§7Presets marked [World] also update Overworld Spawns for everyone.",
  );
  return page(
    "Quick Control & Profiles",
    (cfg) => `Preset: ${PROFILE_LABEL[cfg.profile] ?? "Custom"}`,
    ICON("quick"),
    [
      presetsPage,
      action((cfg) => `Minimap ${badge(cfg.minimap)}`, (cfg) => (cfg.minimap ? `Shown (${CORNER_NAMES[cfg.mapCorner ?? 1]}) · tap to hide` : "Hidden · tap to show"), (cfg) => ICON(cfg.minimap ? "toggle_on" : "toggle_off"), toggleMinimap),
      action((cfg) => `Night Vision ${badge(cfg.nightVision)}`, (cfg) => (cfg.nightVision ? "Fullbright active · tap to turn off" : "Off · tap to enable fullbright"), (cfg) => ICON(cfg.nightVision ? "toggle_on" : "toggle_off"), (player, cfg) => {
        cfg.nightVision = !cfg.nightVision;
        saveCfg(player);
        if (!cfg.nightVision) { try { player.removeEffect?.("night_vision"); } catch {} }
        try { player.onScreenDisplay.setActionBar(cfg.nightVision ? "§aNight vision ON" : "§7Night vision OFF"); } catch {}
      }),
      action((cfg) => `Area Tools ${badge(cfg.fillMode)}`, (cfg) => (cfg.fillMode ? "Box fill active · tap to disable" : "Off · tap to enable box fill"), (cfg) => ICON(cfg.fillMode ? "toggle_on" : "toggle_off"), (player, cfg) => {
        cfg.fillMode = !cfg.fillMode;
        saveCfg(player);
        try { player.onScreenDisplay.setActionBar(cfg.fillMode ? "§aArea tools ON" : "§7Area tools OFF"); } catch {}
      }),
      action(() => `Overworld Spawns [World] ${badge(getSpawnCfg().enabled)}`, () => (getSpawnCfg().enabled ? "All players · tap to disable" : "Paused · tap to enable"), () => ICON(getSpawnCfg().enabled ? "toggle_on" : "toggle_off"), (player) => {
        const sc = getSpawnCfg();
        sc.enabled = !sc.enabled;
        saveSpawnCfg(sc);
        try { player.onScreenDisplay.setActionBar(sc.enabled ? "§aWorld Overworld spawns ON" : "§7World Overworld spawns OFF"); } catch {}
      }),
      action((cfg) => `Events & Chaos ${badge(chaosIsOn(cfg))}`, (cfg) => (chaosIsOn(cfg) ? "Active · tap to silence chaos & events" : "Off · tap to turn chaos & events back on"), (cfg) => ICON(chaosIsOn(cfg) ? "toggle_on" : "toggle_off"), toggleChaosMaster),
      action("Sort Inventory", "Organize items now", ICON("inventory"), (player) => {
        try { sortInventory(player); player.sendMessage("§aInventory sorted."); } catch (e) { warnOnce("sort", e); }
      }),
      action("Dump to Nearby Chests", "Move matching items", ICON("inventory"), (player) => {
        try { dumpMatching(player); } catch (e) { warnOnce("dump", e); }
      }),
    ],
    (cfg, player) => `§f§lPreset:§r §7${PROFILE_LABEL[cfg.profile] ?? "Custom"}  ·  §f§lMinimap:§r ${mapStatusText(cfg, player)}`,
  );
}

// ---- Minimap & Fullmap Arcade Hub (2-column grid with live state-swapping icons)
const MAP_PAGE = page(
  "Minimap & Fullmap",
  (cfg) => (cfg.minimap ? `${VIEW_SHORT[cfg.mapView ?? 0] ?? "Auto"} · ${SHAPE_SHORT[cfg.mapShape ?? 0] ?? "Round"} · ${FRAME_SHORT[cfg.mapFrameStyle ?? 0] ?? "White"}` : "Hidden"),
  (cfg) => ICON(SHAPE_ICON[cfg.mapShape ?? 0] ?? "shape_round"),
  [
    action((cfg) => `Minimap ${badge(cfg.minimap)}`, (cfg) => (cfg.minimap ? `${CORNER_NAMES[cfg.mapCorner ?? 1]} · tap to hide` : "Hidden · tap to show"), (cfg) => ICON(cfg.minimap ? "toggle_on" : "toggle_off"), toggleMinimap),
    action("Open Fullmap", (cfg, player) => {
      const z = Math.max(1, Math.min(4, Math.round(Number(cfg.mapZoom) || 1)));
      return `${81 * z}×${61 * z} · ${z}x ${projectionMode(cfg, true, player?.dimension?.id)}`;
    }, ICON("map"), openGiant),
    action((cfg) => `View: ${VIEW_SHORT[cfg.mapView ?? 0] ?? "Auto"}`, "Auto / Surface / Scanner", (cfg) => ICON(VIEW_ICON[cfg.mapView ?? 0] ?? "view_auto"), (player, cfg) => {
      cfg.mapView = ((cfg.mapView ?? 0) + 1) % 3;
      saveCfg(player);
      try { player.onScreenDisplay.setActionBar(`§fMap view: ${VIEW_SHORT[cfg.mapView]}`); } catch {}
    }),
    action((cfg) => `Engine: ${surfaceEngineByIndex(cfg.mapProjection).short}`,
      (cfg, player) => engineStatusLabel(cfg, player),
      (cfg) => ICON(surfaceEngineByIndex(cfg.mapProjection).icon),
      (player, cfg) => {
        cfg.mapProjection = nextSurfaceEngineIndex(cfg.mapProjection);
        saveCfg(player);
        try { player.onScreenDisplay.setActionBar(`§fMap engine: ${engineStatusLabel(cfg, player)}`); } catch {}
      }),
    action((cfg) => `Shape: ${SHAPE_SHORT[cfg.mapShape ?? 0] ?? "Round"}`, "Round / Hex / Square", (cfg) => ICON(SHAPE_ICON[cfg.mapShape ?? 0] ?? "shape_round"), (player, cfg) => {
      cfg.mapShape = ((cfg.mapShape ?? 0) + 1) % 3;
      saveCfg(player);
      try { player.onScreenDisplay.setActionBar(`§fMap shape: ${SHAPE_SHORT[cfg.mapShape]}`); } catch {}
    }),
    action((cfg) => `Border: ${FRAME_SHORT[cfg.mapFrameStyle ?? 0] ?? "White"}`, "White / Brass / Cyan / None", (cfg) => ICON(FRAME_ICON[cfg.mapFrameStyle ?? 0] ?? "frame_white"), (player, cfg) => {
      cfg.mapFrameStyle = ((cfg.mapFrameStyle ?? 0) + 1) % 4;
      saveCfg(player);
      try { player.onScreenDisplay.setActionBar(`§fMap border: ${FRAME_STYLES[cfg.mapFrameStyle]}`); } catch {}
    }),
    action((cfg) => `Zoom: ${cfg.mapZoom ?? 1}x`, (cfg) => (surfaceEngineByIndex(cfg.mapProjection).id === "rei2d" ? "Rei 2D at all zooms" : "1x–2x 2.5D · 3x–4x Rei 2D"), ICON("map"), (player, cfg) => {
      cfg.mapZoom = ((Math.max(1, Math.min(4, Math.round(Number(cfg.mapZoom) || 1)))) % 4) + 1;
      saveCfg(player);
      try { player.onScreenDisplay.setActionBar(`§fMinimap zoom: ${cfg.mapZoom}x`); } catch {}
    }),
    action((cfg) => `Preset: ${MAP_PRESETS[mapPresetIndex(cfg)].label}`, (cfg) => MAP_PRESETS[mapPresetIndex(cfg)].sub, ICON("quick"), (player) => {
      cycleMapPreset(player);
    }),
    form("Layout & Projection", "Engine, zoom, border, shape, size & compass", ICON("options"), [
      F.mapZoom, F.mapProjection, F.mapShape, F.mapFrameStyle, F.mapSize, F.mapCorner,
      div(),
      F.mapEntityStyle, F.mapEdgeTrack, F.mapPointer, F.mapCompass, F.mapCoords, F.mapContext,
    ]),
    form("Scanner & Markers", "Slice, hazards, ores, ping & deaths", ICON("probe"), [
      F.mapSlice, F.sonarHazards, F.oreArrows, F.sonarPing,
      div(),
      F.mapSpawn, F.deathCoords, F.deathTrail,
    ]),
    action("Full Side Map", "Cross-section & layer scan", ICON("probe"), (player, cfg, back) => { showSideMap(player, back); return "async"; }),
    action((cfg, player) => (getWaypoint(player) ? "Clear Waypoint" : "Set Waypoint"), (cfg, player) => {
      const wp = getWaypoint(player);
      return wp ? `${wp.x}, ${wp.y}, ${wp.z}` : "Pin current spot";
    }, ICON("waypoint"), toggleWaypoint),
  ],
  (cfg, player) => `§f§lMinimap:§r ${mapStatusText(cfg, player)}\n§7Tap Engine, Shape or Border to cycle · crouch for side slice.`,
  true,
  { tabs: hubTabs("map"), dock: subDock() },
);

// ---- Pillar 3: Ecosystem & Spawns [World]
function showSpawnFamiliesForm(player, back) {
  const sc = getSpawnCfg();
  const f = new ModalFormData().title("Configure Families [World]");
  if (typeof f.header === "function") f.header("§f§lToggle Overworld spawning per family");
  for (const fam of SPAWN_FAMILIES) {
    f.toggle(`§f§l${fam.title}§r §7(${fam.entities.length} mobs)`, { defaultValue: !sc.off[fam.id] });
  }
  try { f.submitButton("Save [World]"); } catch {}
  present(player, f, (res) => {
    if (res.canceled) { system.runTimeout(back, 1); return; }
    const vals = res.formValues ?? [];
    const nextOff = {};
    SPAWN_FAMILIES.forEach((fam, idx) => {
      if (vals[idx] === false) nextOff[fam.id] = true;
    });
    saveSpawnCfg({ enabled: sc.enabled, rate: sc.rate, off: nextOff });
    try { player.onScreenDisplay.setActionBar("§aSaved world spawn families."); } catch {}
    system.runTimeout(back, 1);
  }, 0, true);
}

function buildEcosystemReportPage() {
  return page(
    "Nearby Ecosystem Report",
    "Counts within 64 blocks",
    ICON("probe"),
    [
      action("Test Overworld Spawn Roll", "Forces one habitat-matched ambient spawn check", ICON("mobs"), (player) => {
        const r = tryAmbientSpawn(player, true);
        try {
          player.sendMessage(r.ok
            ? `§aSpawned: §f${r.id} §7at (${r.x}, ${r.y}, ${r.z})`
            : `§7Spawn skipped: ${r.reason}`);
        } catch {}
      }),
      action("Clear Disabled Wild Mobs (96b)", "Protects zoo, named, tamed, manual & eggs", ICON("events"), (player) => {
        const n = clearDisabledWild(player, 96);
        try { player.sendMessage(n ? `§aRemoved ${n} wild mob(s) from disabled families.` : "§7No disabled wild mobs found within 96 blocks."); } catch {}
      }),
    ],
    (cfg, player) => {
      const rep = nearbyEcosystem(player, 64);
      const sc = getSpawnCfg();
      const lines = [
        `§f§lTotal nearby (64b):§r §7${rep.total} (${rep.wild} wild · ${rep.protected} protected)`,
        `§7Session: +${spawnStats.allowed} allow · -${spawnStats.blocked} block · +${spawnStats.assisted} ambient · ${spawnStats.cleared} cleared`,
        "",
        ...SPAWN_FAMILIES.map((fam) => {
          const on = sc.enabled && !sc.off[fam.id];
          return `${statusWord(on)} §f${fam.title}: §7${rep.byFamily[fam.id] ?? 0}`;
        }),
      ];
      return lines.join("\n");
    },
  );
}

function buildEcosystemPage() {
  return page(
    "Ecosystem & Spawns [World]",
    () => (getSpawnCfg().enabled ? `ON · ${SPAWN_RATES[getSpawnCfg().rate]}` : "OFF"),
    ICON("mobs"),
    [
      action(
        () => `Master Spawns [World] ${badge(getSpawnCfg().enabled)}`,
        "Persisted for the whole world (Overworld only)",
        () => ICON(getSpawnCfg().enabled ? "toggle_on" : "toggle_off"),
        (player) => {
          const sc = getSpawnCfg();
          sc.enabled = !sc.enabled;
          saveSpawnCfg(sc);
          try { player.onScreenDisplay.setActionBar(sc.enabled ? "§aWorld Overworld spawns ON" : "§7World Overworld spawns OFF"); } catch {}
        },
      ),
      action(
        () => `Density: ${SPAWN_RATES[getSpawnCfg().rate]}`,
        "Tap to cycle Rare (35%) / Light (65%) / Normal (100%)",
        ICON("quick"),
        (player) => {
          const sc = getSpawnCfg();
          sc.rate = (sc.rate + 1) % SPAWN_RATES.length;
          saveSpawnCfg(sc);
          try { player.onScreenDisplay.setActionBar(`§fSpawn density: ${SPAWN_RATES[sc.rate]}`); } catch {}
        },
      ),
      action(
        "Configure Families [World]",
        "7 toggles (Megafauna, Kings, Clawed, Arthropods, Sea, Sky, Lurkers)",
        ICON("options"),
        (player, cfg, back) => { showSpawnFamiliesForm(player, back); return "async"; },
      ),
      action("Test Overworld Spawn Roll", "Forces one ambient spawn check near you", ICON("probe"), (player) => {
        const r = tryAmbientSpawn(player, true);
        try {
          player.sendMessage(r.ok
            ? `§aSpawned: §f${r.id} §7at (${r.x}, ${r.y}, ${r.z})`
            : `§7Spawn skipped: ${r.reason}`);
        } catch {}
      }),
      buildEcosystemReportPage(),
      action("Pack Diagnostics", "Inspect HUD, spawns, vanilla cap & warnings", ICON("diag"), (player, cfg, back) => openPackDiagAction(player, back)),
      buildSpawnPage(),
    ],
    (cfg, player) => {
      const rep = nearbyEcosystem(player, 64);
      return `§f§lWorld Spawns [World]:§r ${spawnStatusText()}\n§f§lFamilies:§r §7${rep.activeFamilies}/${rep.totalFamilies} active · Nearby (64b): ${rep.total}\n§7Session: +${spawnStats.allowed} allow · -${spawnStats.blocked} block · +${spawnStats.assisted} ambient`;
    },
  );
}

// ---- Pillar 4: Gameplay & Controls (Player settings)
const allowField = (id) => ({ k: "_ev_" + id, t: "toggle", l: `§f§l${eventTitle(id)}§r §7(auto-starts)`, get: (c) => !c.eventOff?.[id], set: (c, on) => { c.eventOff = { ...c.eventOff, [id]: !on }; } });
const dayField = (id) => ({ k: "_day_" + id, t: "toggle", l: `§f§l${DAILY[id].title}§r §7(${WEEKDAYS[DAILY[id].weekday]})`, get: () => dailyAllowed(id), set: (c, on) => { setDailyAllowed(id, on); } });

const FAITH_DAY_NOTES = {
  holy_sunday: "Regen I; attacking players/villagers loses it",
  science_day: "Haste I",
  jumuah: "Speed I + Saturation; eating punished",
  sabbath: "Resistance I + Saturation; work costs idiot pt",
  black_sabbath: "Night Vision + Strength I; no beds",
};

const RELIGION_FORM = form("Religion System", "Master toggle (BETA) & holy day notes", ICON("religion"), [
  F.faith,
  div(),
  lbl(FAITH_EVENTS.map((r) => `§f§l${r.title}§r §7(${FAITH_LABEL[r.faith]}, ${WEEKDAYS[r.weekday]}): ${FAITH_DAY_NOTES[r.id]}`).join("\n")),
]);

const CHAOS_PAGE = page(
  "Events & Chaos",
  (cfg) => `Chaos: ${chaosIsOn(cfg) ? "ON" : "OFF"} · Timer: ${cfg.eventTimer !== false ? "ON" : "OFF"}`,
  ICON("crazyst"),
  [
    action((cfg) => `Events & Chaos ${badge(chaosIsOn(cfg))}`, "Events, schizo, creepers & meter", (cfg) => ICON(chaosIsOn(cfg) ? "toggle_on" : "toggle_off"), toggleChaosMaster),
    form("Random Events", "Enable / disable each event", ICON("events"), [hdr("Automatic Events"), ...RANDOM_IDS.map(allowField)]),
    form("Daily Events [World]", "Monday, Tuesday & Thursday", ICON("events"), [hdr("Weekly Calendar"), ...WORLD_DAILY_IDS.map(dayField)]),
    form("Chaos Settings", "Schizo, creepers, idiot meter & timer", ICON("crazyst"), [hdr("Chaos"), F.schizo, F.creeperLeap, F.idiotMeter, F.eventTimer]),
  ],
  (cfg, player) => {
    const t = eventTimerLeft(player?.id);
    const nextLine = t < 0 ? "§f§lNext random event:§r §7counting starts soon" : `§f§lNext random event:§r §7${Math.floor(t / 1200)}m ${Math.floor((t % 1200) / 20)}s`;
    return `${nextLine}\n§f§lToday:§r §7${todayLine()}`;
  },
  true,
  { tabs: hubTabs("settings"), dock: subDock() },
);

const SHORTCUTS_PAGE = page(
  "Shortcuts Guide",
  "Items, commands & gestures",
  ICON("map"),
  [],
  "§f§lPack Menu item:§r §7Use = Menu · Sneak + use = Map\n§f§lCompass:§r §7Use = Map · Sneak + use = Cycle shape/size\n§f§lClock:§r §7Use = Menu\n§f§lSlash commands:§r §7/qol:menu · /qol:map · /qol:zoo · /qol:diag\n§f§lGestures (toggleable):§r §7Look down + sneak = Menu · Look up + sneak = Map\n§f§lSide slice:§r §7Crouch while playing for the Terraria cross-section",
);

const CONTROLS_PAGE = page(
  "Controls & Presets",
  (cfg) => `Preset: ${PROFILE_LABEL[cfg.profile] ?? "Custom"} · Gestures: ${cfg.gestures ? "ON" : "OFF"}`,
  ICON("options"),
  [
    buildQuickPage(),
    action((cfg) => `Gestures ${badge(cfg.gestures)}`, "Look down=Menu · up=Map", (cfg) => ICON(cfg.gestures ? "toggle_on" : "toggle_off"), (player, cfg) => {
      cfg.gestures = !cfg.gestures;
      saveCfg(player);
      try { player.onScreenDisplay.setActionBar(cfg.gestures ? "§aGestures ON" : "§7Gestures OFF"); } catch {}
    }),
    form("Controls & Extras", "HUD button, Jade pill, mount wheel & gestures", ICON("options"), [
      hdr("Shortcuts & HUD"), F.hudButton, F.jadeHud, F.petWheel, F.gestures,
      lbl("§7Pack Menu item & /qol:menu / /qol:wheel always work too."),
      div(), hdr("Extras"), F.durabilityWarn, F.nightVision,
    ]),
    SHORTCUTS_PAGE,
    action("Reset Settings", "Defaults (keeps [World] spawns)", ICON("events"), (player, cfg, back) => {
      confirmResetDialog(player, back);
      return "async";
    }),
  ],
  "§7Per-player shortcuts, presets, and defaults.",
  true,
  { tabs: hubTabs("settings"), dock: subDock() },
);

const QOL_HARVEST_PAGE = page(
  "QoL & Harvest",
  (cfg) => `Tree/Vein: ${cfg.treeCap || cfg.veinMiner ? "ON" : "OFF"} · Area: ${cfg.fillMode ? "ON" : "OFF"}`,
  ICON("harvest"),
  [
    form("Gathering & Building", (cfg) => `Tree: ${cfg.treeCap ? "ON" : "OFF"} · Vein: ${cfg.veinMiner ? "ON" : "OFF"} · Area: ${cfg.fillMode ? "ON" : "OFF"}`, ICON("harvest"), [
      hdr("Trees & Veins"), F.tree, F.veinMiner, F.maxBlocks, F.sneakToActivate, F.dropsToPlayer,
      div(), hdr("Crops & Stalks"), F.cropHarvest, F.stalkHarvest,
      div(), hdr("Area Tools"), F.fillMode, F.fillMax,
    ]),
    form("Combat, Gear & Inventory", (cfg) => `HP: ${MOB_HP[cfg.mobHp] ?? "Off"} · Auto: ${cfg.autoTool ? "ON" : "OFF"}`, ICON("tools"), [
      hdr("Combat & Info"), F.mobHp, F.autoCrossbow,
      div(), hdr("Automation & Chests"), F.autoTool, F.autoRefill, F.chestSneak,
    ]),
    action((cfg) => `Night Vision ${badge(cfg.nightVision)}`, (cfg) => (cfg.nightVision ? "Fullbright ON" : "Fullbright OFF"), (cfg) => ICON(cfg.nightVision ? "toggle_on" : "toggle_off"), (player, cfg) => {
      cfg.nightVision = !cfg.nightVision;
      saveCfg(player);
      if (!cfg.nightVision) { try { player.removeEffect?.("night_vision"); } catch {} }
      try { player.onScreenDisplay.setActionBar(cfg.nightVision ? "§aNight vision ON" : "§7Night vision OFF"); } catch {}
    }),
    action((cfg) => `Area Tools ${badge(cfg.fillMode)}`, (cfg) => (cfg.fillMode ? "Box fill ON" : "Box fill OFF"), (cfg) => ICON(cfg.fillMode ? "toggle_on" : "toggle_off"), (player, cfg) => {
      cfg.fillMode = !cfg.fillMode;
      saveCfg(player);
      try { player.onScreenDisplay.setActionBar(cfg.fillMode ? "§aArea tools ON" : "§7Area tools OFF"); } catch {}
    }),
  ],
  "§7Per-player gathering, combat, and inventory automation.",
  true,
  { tabs: hubTabs("settings"), dock: subDock() },
);

function buildSettingsPage() {
  return page(
    "Settings",
    "All toggles organized by mod system",
    ICON("options"),
    [
      MAP_PAGE,
      QOL_HARVEST_PAGE,
      buildEcosystemPage(),
      CHAOS_PAGE,
      RELIGION_FORM,
      CONTROLS_PAGE,
    ],
    (cfg, player) => `§f§lPreset:§r §7${PROFILE_LABEL[cfg.profile] ?? "Custom"}  ·  §f§lMinimap:§r ${mapStatusText(cfg, player)}\n§7Player settings affect you only; [World] affects everyone.`,
    true,
    { tabs: hubTabs("settings"), dock: subDock() },
  );
}

// ---- Pillar 5: Zoo & Worlds
const zooGo = (title, sub, icon, ...args) => action(title, sub, icon, (player) => {
  try { zooEnter(player, ...args); } catch (e) { warnOnce("zoo-go", e); }
  return "close";
});

function buildZooPage() {
  const s = zooStatus();
  const items = [
    zooGo("Go to the Zoo (Hub)", "Fast Hub-first load; outer tiles stream", ICON("zoo"), "hall"),
    zooGo("Go to the Grounds", "Test villas, cliffs, pond & track", ICON("zoo"), "yard"),
    zooGo("Rebuild the Zoo", "Rebuilds Hub first, streams island", ICON("probe"), "hall", true),
    action("Leave the Zoo", "Return to your previous spot", ICON("back"), (player) => {
      try { zooLeave(player); } catch (e) { warnOnce("zoo-leave", e); }
      return "close";
    }),
    action("Diagnostics & Copy JSON", "View summary, copy JSON or send to chat", ICON("diag"), (player, cfg, back) => {
      showZooDiagnostics(player, () => system.runTimeout(back, 1), (p, done) => runZooProbe(p, done));
      return "async";
    }),
    action("Run 5s Zoo Probe", "Tests dimension, tickingarea & chunk load", ICON("probe"), (player, cfg, back) => {
      runZooProbe(player, () => showZooDiagnostics(player, () => system.runTimeout(back, 1), (p, done) => runZooProbe(p, done)));
      return "async";
    }),
  ];
  if (s.building || s.busyCount > 0 || s.streaming) {
    items.push(action("Cancel Stuck Build", "Reset build state and return home", ICON("events"), (player) => {
      cancelZooBuild(player);
      return "close";
    }));
  }
  return page("Zoo & Diagnostics", () => (zooStatus().built ? "Ready" : "Needs build"), ICON("zoo"), items,
    `§f§lStatus:§r ${zooStatusText()}\n§7If the Zoo fails to load, open Diagnostics to copy JSON.`);
}

const MARS_PAGE = page("Mars", "Needs Minecraft 26.50+", ICON("mars"), [
  action("Go to Mars", "Builds landing field first", ICON("mars"), (player) => { try { marsEnter(player); } catch (e) { warnOnce("mars-go", e); } return "close"; }),
  ...[["stairs", "Way down"], ["hall", "Great hall"], ["cell", "Cells"], ["pharaoh", "Pharaoh's room"], ["mines", "Mines"], ["olympus", "Olympus Mons"], ["canyon", "Canyon floor"], ["hellas", "Hellas basin"], ["pole", "North pole"], ["seam", "Wrap line"]].map(([k, t]) => action(`Jump: ${t}`, "On Mars only", ICON("mars"), (player) => { try { marsGo(player, k); } catch (e) { warnOnce("mars-jump", e); } return "close"; })),
  ...["plain", "cliff", "polar", "mountain"].map((k) => action(`Town: ${k}`, "Nearest alien town", ICON("mars"), (player) => { try { marsGo(player, k); } catch (e) { warnOnce("mars-town", e); } return "close"; })),
  action("Come home", "Back where you left", ICON("back"), (player) => { try { marsLeave(player); } catch (e) { warnOnce("mars-home", e); } return "close"; }),
]);

const BABEL_PAGE = page("Tower of Babel", "Build, repair, drain & locate", ICON("babel"), [
  action("Build Babel here", "120 blocks east (brief freeze)", ICON("babel"), (player) => { placeTower(player); return "close"; }),
  action("Dig nearest tower again", "Repairs half-dug pit", ICON("babel"), (player) => { redigBabel(player); return "close"; }),
  action("Drain the water", "Seals pit walls", ICON("babel"), (player) => { drainBabel(player); return "close"; }),
  action("Where is Babel?", "Nearest tower coordinates", ICON("waypoint"), (player) => { whereBabel(player); return "close"; }),
]);

const ANTHILLS_PAGE = page("Anthills", "Locate or raise a nest", ICON("mobs"), [
  action("Nearest anthill?", "Coordinates of closest natural nest", ICON("waypoint"), (player) => { try { tellNearest(player); } catch (e) { warnOnce("nest-find", e); } return "close"; }),
  action("Raise an anthill here", "20 blocks south of you", ICON("mobs"), (player) => { try { nestHere(player); } catch (e) { warnOnce("nest-here", e); } return "close"; }),
]);

function buildWorldsPage() {
  return page("Zoo & Worlds", () => (zooStatus().built ? "Zoo Ready · Mars · Babel" : "Zoo · Mars · Babel"), ICON("zoo"), [
    buildZooPage(),
    MARS_PAGE,
    BABEL_PAGE,
    ANTHILLS_PAGE,
  ], "§7Jump to, rebuild, or repair pack worlds & structures.", true, { tabs: hubTabs("cheats"), dock: subDock() });
}

// ---- Pillar 6: Testing Lab (4-column Visual Tome Portrait Codex for mob families)
function buildSpawnFamilyPage(fam) {
  const items = fam.items.length
    ? fam.items.map((m) => action(m.title, fam.items.length <= 32 ? "" : m.sub, m.icon, (player) => {
        const ok = m.spawn(player);
        try { player.sendMessage(ok ? `§aSpawned ${m.title}.` : `§cCould not spawn ${m.title}.`); } catch {}
        return "close";
      }))
    : [];
  const body = fam.items.length
    ? `§7${fam.items.length} mob(s) in ${fam.title}. Tap a portrait to spawn 3 blocks ahead (tagged qol_manual).`
    : "§7No mobs from this family in this build.";
  const useCodex = fam.items.length >= 1 && fam.items.length <= 32;
  const dock = [
    { label: "Age", icon: ICON("tools"), run: (p) => { try { changeAge(p); } catch (e) { warnOnce("age", e); } return "close"; } },
    { label: "Families", icon: ICON("mobs"), run: (p) => { open(p, buildSpawnPage(), [buildCheatsPage(), buildRoot()]); return "async"; } },
    { label: "Sort", icon: ICON("sort_inv"), run: sortQuick },
    { label: "Back", icon: ICON("back"), isBack: true },
  ];
  return page(fam.title, `${fam.items.length} mobs`, fam.icon, items, body, false, useCodex ? { codex: true, dock } : {});
}

const changeAge = (player) => {
  const m = player.getEntitiesFromViewDirection({ maxDistance: 12 })?.[0]?.entity;
  const now = m?.getProperty?.("qol:stage");
  if (now === undefined) { player.sendMessage("§7Look at a medium or large animal."); return; }
  if (now === 2) m.triggerEvent("qol:young");
  else m.triggerEvent("qol:grow_adult");
  player.sendMessage(now === 2 ? "§7Now it is young." : "§7Now it is grown.");
};

function buildSpawnPage() {
  const fams = groupedMobs(ZOO.mobs);
  const total = fams.reduce((n, f) => n + f.items.length, 0);
  const items = [
    action("Young / grown", "Toggle age on mob you look at", ICON("tools"), (player) => {
      try { changeAge(player); } catch (e) { warnOnce("age", e); }
      return "close";
    }),
    ...fams.map((f) => buildSpawnFamilyPage({ ...f, sub: `${f.items.length} mobs · ${f.sub}` })),
    page("Test Lasers", "Fire coloured laser beams", ICON("cheats"),
      ["red", "green", "blue"].map((c) => action(`Fire ${c} laser`, "From eyes along your view", ICON("cheats"), (player) => {
        try { fireLaser(player, c); } catch (e) { warnOnce("laser-fire", e); }
        return "close";
      })),
    ),
  ];
  return page("Spawn Mobs (by Family)", `${total} mobs · ${fams.length} families`, ICON("mobs"), items,
    `§7Browse all ${total} mobs grouped by family & class.`);
}

const trigger = (id) => action(`Trigger ${eventTitle(id)}`, eventNote(id), ICON("events"), (player) => {
  let ok = false;
  try { ok = startEvent(player, id); } catch (e) { warnOnce("event-start", e); }
  if (!ok) { try { player.sendMessage("§cCould not start: an event is already running."); } catch {} }
  return "close";
});

const TRIGGERS_PAGE = page("Trigger Events", "Start any event now", ICON("events"), [
  action("Test warning (12s)", "Flashes screen, starts random event", ICON("events"), (player) => { eventTimerSkip(player.id); return "close"; }),
  ...EVENT_IDS.map(trigger),
  ...DAILY_IDS.map((id) => action(`Trigger ${DAILY[id].title}`, DAILY[id].note, ICON("events"), (player) => { triggerDaily(id); try { player.sendMessage(`§7${DAILY[id].title}: running.`); } catch {} return "close"; })),
  action("Stop rain song / clear fog", "Clears leftover Chocolate Rain FX", ICON("quick"), (player) => {
    try { player.stopMusic(); } catch {}
    try { player.runCommand("stopsound @s qol.chocolate_rain"); } catch {}
    try { player.runCommand("fog @s remove qol_choc"); } catch {}
    return "close";
  }),
]);

const faithLine = (p) => `${FAITH_LABEL[getFaith(p)]}, ${getCirc(p) ? "circumcised" : "uncircumcised"}`;
const faithReply = (player, r, done) => { try { player.sendMessage(r.ok ? (r.changed ? `§a${done}` : `§7${r.reason}`) : `§c${r.reason}`); } catch {} return "close"; };
const FAITH_PAGE = page("Change Religion", "Set faith & circumcision", ICON("religion"), [
  ...FAITHS.map((f) => action(`Become ${FAITH_LABEL[f]}`, f === "jewish" || f === "muslim" ? "Needs circumcision" : "Any time", ICON("religion"), (player) => faithReply(player, setFaith(player, f, "menu"), `You are now ${FAITH_LABEL[f]}.`))),
  action("Circumcise me", "Sets circumcised", ICON("religion"), (player) => faithReply(player, setCirc(player, 1, "menu"), "You are circumcised.")),
  action("Restore foreskin", "Jew/Muslim becomes atheist", ICON("religion"), (player) => faithReply(player, setCirc(player, 0, "menu"), "Your foreskin is restored.")),
], (cfg, player) => `§f§lCurrent:§r §7${faithLine(player)}`);

const give = (title, sub, fn) => action(`Give ${title}`, sub, ICON("items"), (player) => {
  let ok = false;
  try { ok = fn(player) !== false; } catch (e) { warnOnce("give", e); }
  try { player.sendMessage(ok ? `§aYou got ${title}.` : "§cCould not give item."); } catch {}
  return "close";
});

const ITEMS_PAGE = page("Give Mod Items", "Split into 3 groups", ICON("items"), [
  page("Pack & Weapons", "Menu item, chainsword & potions", ICON("items"), [
    action("Give Pack Menu", "Opens this menu anytime", ICON("map"), (p) => { giveMenuItem(p); return "close"; }),
    give("Chainsword", "Throw, lunge or recall", (p) => giveChain(p, SWORD)),
    give("Broken Hilt", "Crafts chainsword", (p) => giveChain(p, HILT)),
    give("Splash Foreskin Potion", "Regrows everyone it hits", (p) => giveChain(p, "qol:splash_regen_potion", 8)),
  ]),
  page("Mars & Lasers", "Guns, ammo, ores & alien gear", ICON("mars"), [
    give("Laser Handguns", "Iron, copper & gold", (p) => ["iron", "copper", "gold"].map((m) => giveChain(p, "qol:laser_gun_" + m))[0]),
    give("Laser Shotguns", "Iron, copper & gold", (p) => ["iron", "copper", "gold"].map((m) => giveChain(p, "qol:laser_shotgun_" + m))[0]),
    give("64 Tantalum Nuggets", "Laser ammo", (p) => giveChain(p, "qol:tantalum_nugget", 64)),
    give("Mars Ore Blocks", "Coltan, iron, gold & redstone ores", (p) => ["coltan_ore", "red_terracotta_iron_ore", "white_terracotta_gold_ore", "brown_terracotta_redstone_ore"].map((b) => giveChain(p, "qol:" + b, 4))[0]),
    give("Coltan & Tantalum", "8 coltan, 8 tantalum, 1 redstone", (p) => { giveChain(p, "qol:raw_coltan", 8); giveChain(p, "qol:tantalum", 8); return giveChain(p, "minecraft:redstone"); }),
    give("Glasses", "Tames a gun alien", (p) => giveSatanItem(p, "qol:glasses")),
  ]),
  page("Religion & Ants", "Faith items, ritual items & ant colony", ICON("religion"), [
    give("Kippa", "Wear on head", giveKippa),
    give("Mecca Block", "For Hajj", giveMecca),
    give("Dead Bat", "Crafts Dark Pact", (p) => giveSatanItem(p, DEAD_BAT)),
    give("Dark Pact", "Become Satanist", (p) => giveSatanItem(p, DARK_PACT)),
    give("Ant Items", "Pheromone, larvae & cells", (p) => { giveAntItems(p); }),
  ]),
]);

const SOON_PAGE = page(
  "Coming Soon",
  "Unbuilt ideas",
  ICON("soon"),
  [],
  () => {
    const ev = CONCEPT_EVENTS.map((c) => `§7- ${c.name}`).join("\n");
    const mb = CONCEPT_MOBS.map((c) => `§7- ${c.name}`).join("\n");
    return `§f§lEvents:§r\n${ev}\n\n§f§lMobs:§r\n${mb}`;
  },
);

function buildCheatsPage() {
  return page("Cheats & Testing", "Worlds, spawns, items, events & faith", ICON("cheats"), [
    buildWorldsPage(),
    buildSpawnPage(),
    ITEMS_PAGE,
    TRIGGERS_PAGE,
    FAITH_PAGE,
    SOON_PAGE,
  ], "§7All testing & sandbox tools grouped by mod system.", true, { tabs: hubTabs("cheats"), dock: subDock() });
}

// ---- 8-Card Arcade Root Control Center (Quick Actions + Map + Zoo & Worlds + Settings + Cheats + Wheel + Diagnostics)
function buildRoot() {
  const fams = groupedMobs(ZOO.mobs);
  const totalMobs = fams.reduce((n, f) => n + f.items.length, 0);
  return page(
    "Hortomans Idiotic Pack",
    "",
    ICON("map"),
    [
      action("Sort Inventory", "Organize items now", ICON("sort_inv"), (player) => {
        try { sortInventory(player); player.sendMessage("§aInventory sorted."); } catch (e) { warnOnce("sort", e); }
      }),
      action("Dump to Chests", "Move matching nearby", ICON("dump_chests"), (player) => {
        try { dumpMatching(player); } catch (e) { warnOnce("dump", e); }
      }),
      MAP_PAGE,
      buildWorldsPage(),
      buildSettingsPage(),
      buildCheatsPage(),
      action("Quick Wheel", "Radial actions & Map Modes", ICON("quick"), (player) => {
        openQuickWheel(player);
        return "async";
      }),
      action("Pack Diagnostics", "Card, Log, HUD, Spawns & Zoo", ICON("diag"), (player, cfg, back) => openPackDiagAction(player, back)),
    ],
    (cfg, player) =>
      `§f§lMinimap:§r ${mapStatusText(cfg, player)}  §7·  §f§lZoo:§r ${zooStatusText()}\n` +
      `§f§lSpawns [World]:§r ${spawnStatusText()}  §7·  ${totalMobs} mobs (${fams.length} fam)  ·  /qol:menu`,
    true,
    { tabs: hubTabs("hub"), dock: rootDock() },
  );
}

// ---- Engine
function buildForm(title, fields, cfg, submit = "Save") {
  const f = new ModalFormData().title(title);
  const activeFields = [];
  for (const fd of fields) {
    if (fd.t === "header") { if (typeof f.header === "function") f.header(fd.l); continue; }
    if (fd.t === "label") { if (typeof f.label === "function") f.label(fd.l); continue; }
    if (fd.t === "divider") { if (typeof f.divider === "function") f.divider(); continue; }
    if (fd.t === "toggle") f.toggle(fd.l, { defaultValue: !!current(fd, cfg), ...(fd.tip ? { tooltip: fd.tip } : {}) });
    else if (fd.t === "choice") f.dropdown(fd.l, fd.opts, { defaultValueIndex: Math.min(fd.opts.length - 1, Math.max(0, Number(current(fd, cfg)) || 0)), ...(fd.tip ? { tooltip: fd.tip } : {}) });
    else f.slider(fd.l, fd.min, fd.max, { valueStep: fd.step, defaultValue: current(fd, cfg), ...(fd.tip ? { tooltip: fd.tip } : {}) });
    activeFields.push(fd);
  }
  try { f.submitButton(submit); } catch {}
  return { form: f, activeFields };
}

function applyValues(fields, cfg, values) {
  let idx = 0;
  for (const fd of fields) {
    if (values[idx] === undefined) { idx++; continue; }
    const v = values[idx++];
    if (fd.set) {
      if (fd.get && fd.get(cfg) === v) continue;
      fd.set(cfg, v);
    } else {
      cfg[fd.k] = v;
    }
  }
}

function present(player, f, onResult, attempt = 0, keepOpenOnClose = false) {
  if (attempt === 0) {
    closeGiant(player);
    enterMenuMode(player.id);
  }
  f.show(player).then((res) => {
    if (res.canceled && res.cancelationReason === "UserBusy" && attempt < 20) {
      system.runTimeout(() => present(player, f, onResult, attempt + 1, keepOpenOnClose), 10);
      return;
    }
    if (!keepOpenOnClose && res.canceled) leaveMenuMode(player.id);
    onResult(res);
  }).catch((e) => {
    leaveMenuMode(player.id);
    warnOnce("menu", e);
  });
}

function open(player, node, parents) {
  const cfg = getCfg(player);
  const back = () => {
    if (parents.length) open(player, parents[parents.length - 1], parents.slice(0, -1));
    else leaveMenuMode(player.id);
  };
  if (node.kind === "page") {
    const hasDock = Array.isArray(node.dock) && node.dock.length > 0;
    const hasTabs = Array.isArray(node.tabs) && node.tabs.length > 0;
    const addGridBack = parents.length > 0 && !hasDock;
    const primaryCount = node.items.length + (addGridBack ? 1 : 0);
    const useCodex = !!node.codex && node.items.length >= 1 && node.items.length <= 32;
    const useGrid = !useCodex && !!node.grid && primaryCount >= 2 && primaryCount <= 12;
    const codexRows = useCodex ? Math.max(2, Math.min(8, Math.ceil(primaryCount / 4))) : 0;
    const gridRows = useGrid ? Math.max(2, Math.min(6, Math.ceil(primaryCount / 2))) : 0;
    const formTitle = useCodex ? `§q§m${codexRows}§r${node.title}` : useGrid ? `§q§${gridRows}§r${node.title}` : node.title;
    const f = new ActionFormData().title(formTitle);
    const bodyText = text(node.body, cfg, player);
    if (bodyText && typeof f.body === "function") f.body(bodyText);
    const handlers = [];
    for (const it of node.items) {
      const t = text(it.title, cfg, player);
      const s = text(it.sub, cfg, player);
      const ic = text(it.icon, cfg, player);
      const label = useCodex ? `§f§l${t}` : (s ? `§f§l${t}§r\n§7${s}` : `§f§l${t}`);
      if (ic) f.button(label, ic);
      else f.button(label);
      handlers.push({ kind: "item", item: it });
    }
    if (addGridBack) {
      f.button("§f§lBack", ICON("back"));
      handlers.push({ kind: "back" });
    }
    if ((useGrid || useCodex) && hasTabs) {
      for (const tb of node.tabs) {
        f.button(`${tb.active ? "§T" : "§t"}${tb.label}`);
        handlers.push({ kind: "run", run: tb.run });
      }
    }
    if ((useGrid || useCodex) && hasDock) {
      for (const dk of node.dock) {
        if (dk.icon) f.button(`§d${dk.label}`, dk.icon);
        else f.button(`§d${dk.label}`);
        handlers.push(dk.isBack ? { kind: "back" } : { kind: "run", run: dk.run });
      }
    }
    present(player, f, (res) => {
      if (res.canceled) { leaveMenuMode(player.id); return; }
      const h = handlers[res.selection];
      if (!h || h.kind === "back") { back(); return; }
      if (h.kind === "item") { open(player, h.item, [...parents, node]); return; }
      let r;
      try { r = h.run(player, cfg, back); } catch (e) { warnOnce("menu-dock", e); }
      if (r === "close") { leaveMenuMode(player.id); return; }
      if (r === "async") return;
      system.runTimeout(back, 1);
    });
  } else if (node.kind === "form") {
    const { form: f, activeFields } = buildForm(node.title, node.fields, cfg, node.submit);
    present(player, f, (res) => {
      if (res.canceled) { system.runTimeout(back, 1); return; }
      const wasNight = cfg.nightVision;
      applyValues(activeFields, cfg, res.formValues ?? []);
      saveCfg(player);
      if (wasNight && !cfg.nightVision) { try { player.removeEffect("night_vision"); } catch {} }
      if (node.then) {
        let r;
        try { r = node.then(player, cfg); } catch (e) { warnOnce("menu-then", e); }
        if (r === "close") { leaveMenuMode(player.id); return; }
      } else {
        try { player.onScreenDisplay.setActionBar(`§aSaved: ${node.title}`); } catch {}
      }
      system.runTimeout(back, 1);
    }, 0, true);
  } else {
    let r;
    try { r = node.run(player, cfg, back); } catch (e) { warnOnce("menu-action", e); }
    if (r === "close") { leaveMenuMode(player.id); return; }
    if (r === "async") return;
    system.runTimeout(back, 1);
  }
}

export function openMenu(player) { open(player, buildRoot(), []); }
export function openMapMenu(player) { open(player, MAP_PAGE, [buildRoot()]); }
export function openZooMenu(player) { open(player, buildZooPage(), [buildRoot()]); }
export function openDiagMenu(player) {
  enterMenuMode(player.id);
  showPackDiagnostics(player, () => leaveMenuMode(player.id), (p, done) => runZooProbe(p, done));
}

export function openQuickWheel(player) {
  const mapWheelSpec = (p) => {
    const c = getCfg(p);
    const shape = SHAPE_SHORT[c.mapShape ?? 0] ?? "Round";
    const frame = FRAME_SHORT[c.mapFrameStyle ?? 0] ?? "White";
    return {
      title: "Map Modes",
      center: `§7${VIEW_SHORT[c.mapView ?? 0] ?? "Auto"} · ${shape}\n§b${frame}`,
      slots: [
        {
          label: "Explore 2.5D",
          icon: ICON("view_surface"),
          run: (pl) => { MAP_PRESETS[0].apply(getCfg(pl)); saveCfg(pl); try { pl.onScreenDisplay.setActionBar("§fMap: §bExplore 2.5D (1x)"); } catch {} return "back"; },
        },
        {
          label: "Rei 2D",
          icon: ICON("map"),
          run: (pl) => { MAP_PRESETS[1].apply(getCfg(pl)); saveCfg(pl); try { pl.onScreenDisplay.setActionBar("§fMap: §bRei 2D Satellite (1x)"); } catch {} return "back"; },
        },
        {
          label: "Scanner",
          icon: ICON("view_scanner"),
          run: (pl) => { MAP_PRESETS[2].apply(getCfg(pl)); saveCfg(pl); try { pl.onScreenDisplay.setActionBar("§fMap: §bCave Scanner"); } catch {} return "back"; },
        },
        {
          label: `Shape: ${shape}`,
          icon: ICON(SHAPE_ICON[c.mapShape ?? 0] ?? "shape_round"),
          run: (pl) => { const mc = getCfg(pl); mc.mapShape = ((mc.mapShape ?? 0) + 1) % 3; saveCfg(pl); try { pl.onScreenDisplay.setActionBar(`§fMap shape: ${SHAPE_SHORT[mc.mapShape]}`); } catch {} return "back"; },
        },
        {
          label: `Border: ${frame}`,
          icon: ICON(FRAME_ICON[c.mapFrameStyle ?? 0] ?? "frame_white"),
          run: (pl) => { const mc = getCfg(pl); mc.mapFrameStyle = ((mc.mapFrameStyle ?? 0) + 1) % 4; saveCfg(pl); try { pl.onScreenDisplay.setActionBar(`§fMap border: ${FRAME_STYLES[mc.mapFrameStyle]}`); } catch {} return "back"; },
        },
      ],
    };
  };

  const rootWheelSpec = (p) => {
    const cfg = getCfg(p);
    const loc = p.location ?? { x: 0, y: 64, z: 0 };
    const pr = MAP_PRESETS[mapPresetIndex(cfg)];
    return {
      title: "Quick Wheel",
      center: `§7${Math.floor(loc.x)}, ${Math.floor(loc.y)}, ${Math.floor(loc.z)}\n§b${pr.label}`,
      slots: [
        { label: "Fullmap", icon: ICON("map"), run: (pl) => openGiant(pl, getCfg(pl)) },
        { label: "Map Modes", icon: ICON("view_surface"), subWheel: mapWheelSpec },
        { label: "Full Menu", icon: ICON("options"), run: (pl) => { openMenu(pl); return "async"; } },
        { label: "Zoo", icon: ICON("zoo"), run: (pl) => { openZooMenu(pl); return "async"; } },
        { label: "Chests", icon: ICON("dump_chests"), run: dumpQuick },
        { label: "Sort Inv", icon: ICON("sort_inv"), run: sortQuick },
      ],
    };
  };

  openWheelStack(player, rootWheelSpec, {
    onOpen: () => enterMenuMode(player.id),
    onClose: () => leaveMenuMode(player.id),
  });
}

// Floating top-bar HUD button bridge: Slot 9 carrying qol:mod_menu springs back & opens Quick Wheel.
const lastHudBtn = new Map();
export function handleHotbarSlotSelect(ev) {
  try {
    const player = ev?.player;
    if (!player || ev.newSlotSelected !== 8) return false;
    if (ev.itemStack?.typeId !== MENU_ITEM) return false;
    if (getCfg(player).hudButton === false) return false;
    const now = system.currentTick ?? 0;
    if (now - (lastHudBtn.get(player.id) ?? -20) < 10) return false;
    lastHudBtn.set(player.id, now);
    const prev = ev.previousSlotSelected;
    if (Number.isInteger(prev) && prev >= 0 && prev <= 7) {
      try { player.selectedSlotIndex = prev; } catch {}
    }
    openQuickWheel(player);
    return true;
  } catch (e) {
    warnOnce("hud-slot9-btn", e);
    return false;
  }
}

function cycleCompassPreset(player) {
  const cfg = getCfg(player);
  if (!cfg.minimap) { cfg.minimap = true; cfg.mapShape = 0; cfg.mapSize = 0; }
  else if (cfg.mapShape === 0 && cfg.mapSize === 0) { cfg.mapShape = 1; cfg.mapSize = 0; }
  else if (cfg.mapShape === 1 && cfg.mapSize === 0) { cfg.mapShape = 2; cfg.mapSize = 1; }
  else { cfg.minimap = false; }
  saveCfg(player);
  try { player.onScreenDisplay.setActionBar(`§fMinimap: ${mapStatusText(cfg, player)}`); } catch {}
}

function registerSlashCommands() {
  try {
    system.beforeEvents?.startup?.subscribe?.((ev) => {
      try {
        const reg = ev?.customCommandRegistry;
        if (!reg || typeof reg.registerCommand !== "function") return;
        const perm = Server.CommandPermissionLevel?.Any ?? 0;
        const defs = [
          ["qol:menu", "Open Hortoman Pack Menu", openMenu],
          ["qol:wheel", "Open 6-Slot Quick Wheel", openQuickWheel],
          ["qol:map", "Open Minimap Quick-Menu", openMapMenu],
          ["qol:zoo", "Open Zoo & Diagnostics", openZooMenu],
          ["qol:diag", "Open Pack Diagnostics JSON", openDiagMenu],
        ];
        for (const [name, description, fn] of defs) {
          reg.registerCommand({ name, description, permissionLevel: perm }, (origin) => {
            const p = origin?.sourceEntity ?? origin?.entity;
            if (p?.typeId === "minecraft:player") system.run(() => fn(p));
            return { status: 0 };
          });
        }
      } catch (e) { warnOnce("custom-commands", e); }
    });
  } catch {}
}

registerSlashCommands();

export function initMenu() {
  world.afterEvents.playerSpawn?.subscribe?.((e) => {
    try {
      const p = e.player;
      if (!p || !e.initialSpawn) return;
      if (p.getDynamicProperty(GOT_MENU_KEY)) return;
      const c = p.getComponent("minecraft:inventory")?.container;
      if (!c) return;
      let has = false;
      for (let i = 0; i < (c.size ?? 0); i++) {
        if (c.getItem(i)?.typeId === MENU_ITEM) { has = true; break; }
      }
      if (!has) c.addItem(new ItemStack(MENU_ITEM, 1));
      p.setDynamicProperty(GOT_MENU_KEY, true);
    } catch (err) { warnOnce("menu-auto-give", err); }
  });

  world.afterEvents.itemUse.subscribe((e) => {
    try {
      const id = e.itemStack?.typeId;
      const player = e.source;
      if (!player) return;
      if (id === MENU_ITEM) {
        if (player.isSneaking) openMapMenu(player);
        else openMenu(player);
      } else if (id === "minecraft:clock") {
        openMenu(player);
      } else if (id === "minecraft:compass") {
        if (player.isSneaking) cycleCompassPreset(player);
        else openMapMenu(player);
      }
    } catch (err) { warnOnce("use", err); }
  });

  world.afterEvents.playerHotbarSelectedSlotChange?.subscribe?.((e) => {
    handleHotbarSlotSelect(e);
  });

  system.afterEvents.scriptEventReceive.subscribe((e) => {
    if (e.sourceEntity?.typeId !== "minecraft:player") return;
    if (e.id === "qol:menu") openMenu(e.sourceEntity);
    else if (e.id === "qol:wheel") openQuickWheel(e.sourceEntity);
    else if (e.id === "qol:map") openMapMenu(e.sourceEntity);
    else if (e.id === "qol:zoo") openZooMenu(e.sourceEntity);
    else if (e.id === "qol:diag") openDiagMenu(e.sourceEntity);
  });
}
