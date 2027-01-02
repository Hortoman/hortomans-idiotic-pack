import * as Server from "@minecraft/server";
const { world, system, ItemStack } = Server;
import { ModalFormData, ActionFormData, MessageFormData } from "@minecraft/server-ui";
import { giveChain, giveEyes, SWORD, HILT } from "./chainsword.js";
import { fightHere, stopHere, toSummit, summonHere } from "./humbaba.js";
import { fightHere as hydraHere, stopHere as hydraAway } from "./hydra.js";
import { fightHere as nyarHere, stopHere as nyarAway } from "./nyarlathotep.js";
import { FORMS } from "./iron_data.js";
import { ironId } from "./iron.js";
import { fightHere as aresHere, stopHere as aresAway } from "./ares.js";
import { digHere as caveHere, seek as caveSeek } from "./cenote.js";
import { bossGear } from "./boss_gear.js";
import { startEvent, EVENT_IDS, eventTitle, spawnTestMob, spawnEntityById, eventShelved, eventNote, eventTimerLeft, eventTimerSkip } from "./events.js";
import { DAILY, DAILY_IDS, WORLD_DAILY_IDS, FAITH_EVENTS, WEEKDAYS, dailyAllowed, setDailyAllowed, triggerDaily, todayLine } from "./days.js";
import { CONCEPT_EVENTS, CONCEPT_MOBS } from "./concepts.js";
import { giveAntItems } from "./ants.js";
import { tellNearest, nestHere } from "./nests.js";
import { getCfg, saveCfg, resetCfg, getWaypoint, setWaypoint } from "./config.js";
import { openWaypoints, openMapSigns, pinOnMap, waypointsLine, signsLine } from "./map_pages.js";
import { MINI, POINTER_MODES, surfaceChance, projectionMode, pickView, surfaceView, FULL } from "./map.js";
import { SURFACE_ENGINES, ENGINE_ORDER, surfaceEngineByIndex, nextSurfaceEngineIndex, resolveSurfaceEngine, surfaceFallbackReason } from "./map_engines.js";
import { panForget, panHome } from "./map_pan.js";
import { ZOOMS, zoomOf, strideOf, nextZoom } from "./map_zoom.js";
import { renderSide, heightRange } from "./sidemap.js";
import { isMenuOpen, mapDue, setMenuOpen } from "./hud.js";
import { freeName } from "./waypoints.js";
import { showForm } from "./forms.js";
import { MENU_ITEM, MENU_SLOT, initMenuItem, readPress, ridden, setGunState, setMountTest, settleMenuItem, wantsItem, whenStill } from "./hud_buttons.js";
import { MOUNTS, tame } from "./mounts.js";
import { befriend } from "./phoenix_nest.js";
import { hurry } from "./phoenix_egg.js";
import { spotFor } from "./whistle.js";
import { sortInventory } from "./extras.js";
import { dumpMatching } from "./organize.js";
import { FAITHS, FAITH_LABEL, getFaith, getCirc, setFaith, setCirc } from "./faith.js";
import { giveKippa } from "./kippa.js";
import { placeTower, whereBabel, rebuildBabel } from "./babel.js";
import { giveMecca } from "./mecca.js";
import { fireLaser } from "./lasers.js";
import { gunInHand, pressAbility } from "./lasergun.js";
import { hatch } from "./worm.js";
import { setLevel as fillBowels } from "./bowels.js";
import { fitBayonet, bayonet } from "./gun_melee.js";
import { giveSatanItem, DEAD_BAT, DARK_PACT } from "./satanist.js";
import { warnOnce } from "./util.js";
import { marsEnter, marsLeave, marsGo, rebuildTemple, rebuildFactory } from "./mars.js";
import { reset as hangAgain, arm as armPit } from "./factory.js";
import { doorOf, hereIs, houseDoors, mayTravel, openDoor, openGuide, openSquare, wayBack } from "./zoo_mural.js";
import { doors, isle, isleOf, isZoo } from "./zoo_isles.js";
import { allAnew, isBuilt, isGoing, isleEnter, isleRebuild, isReady } from "./zoo_isle.js";
import { zooEnter, zooLeave, zooStatus, cancelZooBuild, runZooProbe } from "./zoo.js";
import { showZooDiagnostics } from "./zoo_diag.js";
import { openCaveLegend } from "./cave_legend.js";
import { inDungeon } from "./dungeon_map.js";
import { showPackDiagnostics } from "./pack_diag.js";
import { openMountWheel, openWheelStack } from "./wheel.js";
import { openCreaturepedia, TOME } from "./tome.js";
import { ZOO } from "./zoo_data.js";
import { ecoOn, setEco, tellEco } from "./ecosystem.js";
import { SPAWN_FAMILIES, SPAWN_RATES, getSpawnCfg, saveSpawnCfg, nearbyEcosystem, spawnStats, clearDisabledWild, tryAmbientSpawn } from "./spawns.js";

// 4-tab Control Center (Play, Map, Settings, World & Cheats) with Pack Menu item (qol:mod_menu),
// compass visibility toggle, optional gestures/slice, slash commands (/qol:menu, /qol:wheel,
// /qol:map, /qol:zoo, /qol:diag), fixed dock, personal-only presets & confirmed [World] toggles.
export { MENU_ITEM };

const ICON = (name) => `textures/ui/menu/${name}`;
const CORNER_NAMES = ["Top left", "Top right", "Bottom left", "Bottom right"];
const MAX_BLOCKS = [16, 32, 64, 128, 256];
const FILL_MAX = [64, 128, 256, 512];
const FRAME_SHORT = ["White", "Brass", "Cyan", "None"];
const MOB_HP = ["Off", "Bar", "Bar + tags"];
const TREE_AFTER = ["Nothing more", "Replant it", "Replant + clear its leaves"];
const RANDOM_IDS = EVENT_IDS.filter((id) => !eventShelved(id));

const badge = (on) => (on ? "§a● ON§r" : "§c○ OFF§r");
const VIEW_SHORT = ["Auto", "Surface", "Cave View"];
const VIEW_SUB = ["Surface outside, Cave View under a roof, floor plans in a dungeon", "The land from above, always", "Rooms and tunnels at your height"];
const VIEW_ICON = ["view_auto", "view_surface", "view_scanner"];
const SIZE_SHORT = MINI.map((m) => m.name.split(" ")[0]);
const SHAPE_SHORT = ["Round", "Hex", "Square"];
const SHAPE_ICON = ["shape_round", "shape_hex", "shape_square"];
const FRAME_ICON = ["frame_white", "frame_brass", "frame_cyan", "frame_none"];

function mobIcon(id) {
  const short = String(id ?? "").replace(/^qol:/, "");
  if (short === "look_therizinosaurus_canon") return "textures/ui/tome/look_therizinosaurus_canon";
  if (short === "look_baryonyx_concept") return "textures/ui/tome/look_baryonyx_concept";
  if (short === "look_baryonyx_fossil_mix") return "textures/ui/tome/look_baryonyx_fossil_mix";
  if (short.startsWith("look_therizinosaurus_")) return "textures/ui/tome/look_therizinosaurus_canon";
  if (short.startsWith("look_baryonyx_")) return "textures/ui/tome/look_baryonyx_concept";
  if (short === "mantis_male") return "textures/ui/tome/mantis";
  if (short.startsWith("alien_") || short.startsWith("astronaut_")) return ICON("mars");
  return ICON("mobs");
}

// ---- Dynamic Family / Class Grouping for ALL pack mobs (reads ZOO.mobs + chicken_jockey; the family of each comes from tools/roster.json)
export const MOB_FAMILIES = [
  {
    id: "kings",
    title: "Kings & Icons",
    sub: "Therizinosaurus, Baryonyx & look previews",
    icon: "textures/ui/tome/look_therizinosaurus_canon",
  },
  {
    id: "megafauna",
    title: "Megafauna",
    sub: "Diprotodon, Megatherium, Palorchestes & kin",
    icon: "textures/ui/tome/look_diprotodon_adult",
  },
  {
    id: "arthropods",
    title: "Ants, Termites & Arthropods",
    sub: "Ant colony, termites, mantis, scorpions & beetles",
    icon: "textures/ui/tome/mantis",
  },
  {
    id: "clawed",
    title: "Clawed Beasts & Predators",
    sub: "Dinosaurs, chupacabra, komodo, spitter & shrew",
    icon: "textures/ui/tome/deinocheirus",
  },
  {
    id: "sea",
    title: "Sea & Swamp",
    sub: "Mosasaurs, elasmosaurs & aquatic predators",
    icon: "textures/ui/tome/mosasaur",
  },
  {
    id: "sky",
    title: "Sky & Gliders",
    sub: "Pterosaurs, cargo birds & forest gliders",
    icon: "textures/ui/tome/hatzegopteryx",
  },
  {
    id: "mars",
    title: "Mars & Aliens",
    sub: "Aliens & astronauts",
    icon: ICON("mars"),
  },
  {
    id: "misc",
    title: "Lurkers, Marsupials & Misc",
    sub: "Kangaroo, lurkers, trolls, idiots & others",
    icon: "textures/ui/tome/kangaroo",
  },
];

function mobSubtitle(m, short) {
  if (m.customSub) return m.customSub;
  if (short.startsWith("look_")) return `Look preview · ${m.large ? "Large" : "Small"}`;
  const tags = [];
  if (short === "mantis" || short === "scorpion") tags.push("Star");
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
      family: m.family,
      title: m.name,
      sub: mobSubtitle(m, m.id.replace(/^qol:/, "")),
      icon: m.icon || mobIcon(m.id),
      spawn: (p) => spawnEntityById(p, m.id),
    })),
    { id: "qol:hydra", short: "hydra", family: "misc", title: "Pale Hydra", sub: "Boss · the whole fight, 13 blocks ahead", icon: "textures/ui/tome/hydra", spawn: (p) => spawnEntityById(p, "qol:hydra") },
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
    const fam = MOB_FAMILIES.find((f) => f.id === item.family) ?? MOB_FAMILIES[MOB_FAMILIES.length - 1];
    buckets.get(fam.id).push(item);
  }
  return MOB_FAMILIES.map((f) => ({ ...f, items: buckets.get(f.id) }));
}

// ---- Personal Playstyle Presets (NEVER overwrite [World] spawns or player control prefs)
const PROFILE_LABEL = {
  ecosystem: "Explorer",
  clean: "Clean QoL",
  full: "Full Pack",
  minimal: "Minimal HUD",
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
      minimap: true, mapCoords: true, mapContext: true, mapSpawn: true,
      nightVision: true, mobHp: 2, treeCap: true, leafDecay: true, replant: true, veinMiner: true,
      cropHarvest: true, stalkHarvest: true, autoTool: true, autoCrossbow: true, autoRefill: true,
      fillMode: true, deathCoords: true, deathTrail: true, durabilityWarn: true, idleHands: true, fallFace: true,
      schizo: true, creeperLeap: true, faith: true, idiotMeter: true, poopMeter: true, mobPoop: true, eventTimer: true,
      eventOff: allEventsMap(false), profile: "full",
    });
  } else if (id === "ecosystem") {
    Object.assign(cfg, {
      minimap: true, mapCoords: true, mapContext: true, mapSpawn: true,
      nightVision: true, mobHp: 2, treeCap: true, leafDecay: true, replant: true, veinMiner: true,
      cropHarvest: true, stalkHarvest: true, autoTool: true, autoCrossbow: true, autoRefill: true,
      fillMode: false, deathCoords: true, deathTrail: true, durabilityWarn: true, idleHands: false, fallFace: false,
      schizo: false, creeperLeap: false, faith: false, idiotMeter: false, poopMeter: false, mobPoop: false, eventTimer: false,
      eventOff: allEventsMap(true), profile: "ecosystem",
    });
  } else if (id === "clean") {
    Object.assign(cfg, {
      minimap: true, mapCoords: true, mapContext: true, mapSpawn: true,
      nightVision: true, mobHp: 2, treeCap: true, leafDecay: true, replant: true, veinMiner: true,
      cropHarvest: true, stalkHarvest: true, autoTool: true, autoCrossbow: true, autoRefill: true,
      fillMode: true, deathCoords: true, deathTrail: true, durabilityWarn: true, idleHands: false, fallFace: false,
      schizo: false, creeperLeap: false, faith: false, idiotMeter: false, poopMeter: false, mobPoop: false, eventTimer: false,
      eventOff: allEventsMap(true), profile: "clean",
    });
  } else {
    Object.assign(cfg, {
      minimap: false, mapTucked: false, giantMap: false, giantLayer: null, nightVision: false, mobHp: 0,
      treeCap: false, veinMiner: false, fillMode: false, autoTool: false, autoCrossbow: false,
      autoRefill: false, cropHarvest: false, stalkHarvest: false, chestSneak: false,
      deathCoords: true, deathTrail: false, durabilityWarn: false, idleHands: false, fallFace: false,
      schizo: false, creeperLeap: false, faith: false, idiotMeter: false, poopMeter: false, mobPoop: false, eventTimer: false,
      eventOff: allEventsMap(true), profile: "minimal",
    });
  }
  saveCfg(player);
  if (wasNight && !cfg.nightVision) { try { player.removeEffect?.("night_vision"); } catch {} }
  try { player.onScreenDisplay.setActionBar(`§aProfile: §f${PROFILE_LABEL[id]} §7(personal only)`); } catch {}
  return { ok: true, id, label: PROFILE_LABEL[id] };
}

function chaosIsOn(cfg) {
  const anyEventOn = RANDOM_IDS.some((id) => !cfg.eventOff?.[id]);
  return Boolean(anyEventOn || cfg.schizo || cfg.creeperLeap || cfg.idiotMeter || cfg.poopMeter || cfg.mobPoop);
}

function toggleChaosMaster(player, cfg) {
  const turnOn = !chaosIsOn(cfg);
  cfg.schizo = turnOn;
  cfg.creeperLeap = turnOn;
  cfg.idiotMeter = turnOn;
  cfg.poopMeter = turnOn;
  cfg.mobPoop = turnOn;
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
  treeAfter: { k: "_tree", t: "choice", l: "§f§lAfter felling a tree", opts: TREE_AFTER,
    get: (c) => (c.replant ? (c.leafDecay ? 2 : 1) : 0),
    set: (c, i) => { c.replant = i >= 1; c.leafDecay = i === 2; } },
  maxBlocks: { k: "maxBlocks", t: "choice", l: "§f§lMax blocks per job", opts: MAX_BLOCKS.map(String), get: (c) => Math.max(0, MAX_BLOCKS.indexOf(c.maxBlocks)), set: (c, i) => { c.maxBlocks = MAX_BLOCKS[i]; } },
  sneakToActivate: { k: "sneakToActivate", t: "toggle", l: "§f§lRequire sneak for tree / vein" },
  dropsToPlayer: { k: "dropsToPlayer", t: "toggle", l: "§f§lSend drops straight to inventory" },
  fillMax: { k: "fillMax", t: "choice", l: "§f§lMax blocks per area job", opts: FILL_MAX.map(String), get: (c) => Math.max(0, FILL_MAX.indexOf(c.fillMax)), set: (c, i) => { c.fillMax = FILL_MAX[i]; } },
  cropHarvest: { k: "cropHarvest", t: "toggle", l: "§f§lRight-click crops§r §7(harvest + replant)" },
  stalkHarvest: { k: "stalkHarvest", t: "toggle", l: "§f§lBreak stalks§r §7(cane, bamboo, kelp)" },
  chestSneak: { k: "chestSneak", t: "toggle", l: "§f§lSneak + empty hand dumps into chest" },
  mapProjection: {
    k: "mapProjection", t: "choice", l: "§f§lSurface render style",
    opts: ENGINE_ORDER.map((i) => SURFACE_ENGINES[i].option),
    get: (c) => { const idx = ENGINE_ORDER.indexOf(surfaceEngineByIndex(c?.mapProjection ?? 0).index); return idx >= 0 ? idx : 1; },
    set: (c, pos) => { c.mapProjection = ENGINE_ORDER[pos] ?? 0; c.mapSharp = null; },
    tip: "Rei 2D is fastest; 2.5D Diorama is default; 2.5D HD adds cast shadows and high-detail ink glyphs.",
  },
  mapPointer: { k: "mapPointer", t: "choice", l: "§f§lPlayer pointer", opts: POINTER_MODES },
  mapCoords: { k: "mapCoords", t: "toggle", l: "§f§lCoordinates & facing" },
  mapContext: { k: "mapContext", t: "toggle", l: "§f§lSecond line§r §7(view, threats, the way to what you follow)" },
  mapDrag: { k: "mapDrag", t: "toggle", l: "§f§lDrag the Full Map with a finger§r §7(your view goes back when it closes)" },
  deathTrail: { k: "deathTrail", t: "toggle", l: "§f§lDeath trail particles" },
  gestures: { k: "gestures", t: "toggle", l: "§f§lLook + sneak gestures§r §7(down: Quick Wheel, up: Map)", tip: "ON by default. Stand still, then sneak: looking straight down opens the Quick Wheel, straight up opens the Map Menu (or closes Full Map). Turn off here if it bothers you while building." },
  hudButton: { k: "hudButton", t: "toggle", l: "§f§lMenu button§r §7(top of the screen: Quick Wheel)" },
  gunButtonAt: { k: "gunButtonAt", t: "choice", l: "§f§lPlace of the gun button", opts: ["Right, above the hotbar", "Left, above the hotbar", "Top, beside the wheel"] },
  aimLift: { k: "aimLift", t: "choice", l: "§f§lAim of the guns", opts: ["Normal", "A little lower", "Lowest (as before 2.114)", "A little higher", "Highest"] },
  gunButton: { k: "gunButton", t: "toggle", l: "§f§lGun button§r §7(the ability of the gun in your hand; keep slot 8 empty)" },
  mapButton: { k: "mapButton", t: "toggle", l: "§f§lMap button§r §7(the compass; keep slot 8 empty)" },
  mapTap: { k: "mapTap", t: "toggle", l: "§f§lTap the small map to open the Full Map§r §7(not at the lower left, where the stick is; off if your thumb opens it while you look round; keep slot 5 empty)" },
  mapQuick: { k: "mapQuick", t: "toggle", l: "§f§lZoom and hide buttons§r §7(on corners of the map; keep slots 6 and 7 empty, and 5 too if a tap opens the map)" },
  menuItem: { k: "menuItem", t: "toggle", l: "§f§lPack Menu item§r §7(in your bag: use it for the wheel)", get: (c, p) => wantsItem(p) },
  rush: { k: "rush", t: "toggle", l: "§f§lBuild land faster while I stand still§r §7(Mars, Zoo)", get: (c) => c.rush === true, tip: "The game stutters while it works; move or turn and it stops at once." },
  jadeHud: { k: "jadeHud", t: "toggle", l: "§f§lTarget at the top§r §7(name & health; off: above the hotbar)" },
  petWheel: { k: "petWheel", t: "toggle", l: "§f§lMount wheel on crouch + tap§r §7(off: wait / follow)", tip: "Off keeps instant Wait/Follow; Pack Menu/Reins/Whistle always open the wheel." },
  idiotMeter: { k: "idiotMeter", t: "toggle", l: "§f§lIdiot meter§r §7(line under the map)" },
  poopMeter: { k: "poopMeter", t: "toggle", l: "§f§lPoop meter§r §7(over 60 crouch and stand still; at 100 it is too late)" },
  mobPoop: { k: "mobPoop", t: "toggle", l: "§f§lMobs poop§r §7(near you; it rots after a day)" },
  eventTimer: { k: "eventTimer", t: "toggle", l: "§f§lEvent countdown§r §7(line under the map)" },
  faith: { k: "faith", t: "toggle", l: "§f§lReligion system§r §7(BETA)" },
  bossMusic: { k: "bossMusic", t: "choice", l: "§f§lMusic of Babel & Humbaba", opts: ["Our own (default)", "The four songs (need the private music pack)", "None"], tip: "A radio wins over the music of the tower, never over a fight. Loudness: the game's music slider." },
  thirdView: { k: "thirdView", t: "toggle", l: "§f§lSee yourself from behind§r §7(on a mount, or grabbed)" },
};

// ---- Helpers
const page = (title, sub, icon, items, body = "", grid = false, extra = {}) => ({ kind: "page", title, sub, icon, items, body, grid, ...extra });
const form = (title, sub, icon, fields, opts = {}) => ({ kind: "form", title, sub, icon, fields, ...opts });
const action = (title, sub, icon, run) => ({ kind: "action", title, sub, icon, run });
// Inside the big menu a setting has one home. What is only on or off is a card that switches on tap; a form keeps the rest.
// Same words and pictures as the quick wheel; green ON, red OFF, blue the choice you are on.
const switchCard = (title, key, sub, icon) => action(
  (cfg) => `${title} ${badge(cfg[key])}`, sub, icon,
  (player, cfg) => {
    cfg[key] = !cfg[key];
    saveCfg(player);
    try { player.onScreenDisplay.setActionBar(cfg[key] ? `§a${title} ON` : `§7${title} OFF`); } catch {}
  },
);
const choiceCard = (title, key, names, sub, icon, next = (i) => (i + 1) % names.length) => action(
  (cfg) => `${title}: §b${names[cfg[key]] ?? names[0]}`, sub, icon,
  (player, cfg) => {
    cfg[key] = next(cfg[key] ?? 0);
    saveCfg(player);
    try { player.onScreenDisplay.setActionBar(`§f${title}: §b${names[cfg[key]]}`); } catch {}
  },
);
const onlyIn = (dim, item) => ({ ...item, when: (cfg, player) => player?.dimension?.id === dim });
const text = (x, cfg, player) => (typeof x === "function" ? x(cfg, player) : x);
const current = (f, cfg, player) => (f.get ? f.get(cfg, player) : cfg[f.k]);

const MAP_PRESETS = [
  { id: "auto", label: "Auto", sub: "Surface outside · Cave View under a roof", apply: (c) => { c.minimap = true; c.mapView = 0; } },
  { id: "explore", label: "2.5D Surface", sub: "Close · 2.5D Diorama", apply: (c) => { c.minimap = true; c.mapView = 1; c.mapProjection = 0; c.mapZoom = 1; } },
  { id: "hd", label: "2.5D HD", sub: "Close · 2.5D HD shadows & detail", apply: (c) => { c.minimap = true; c.mapView = 1; c.mapProjection = 2; c.mapZoom = 1; } },
  { id: "tactical", label: "Rei 2D", sub: "Close · Rei 2D Fast", apply: (c) => { c.minimap = true; c.mapView = 1; c.mapProjection = 1; c.mapZoom = 1; } },
  { id: "scanner", label: "Cave View", sub: "Rooms and tunnels at your height", apply: (c) => { c.minimap = true; c.mapView = 2; c.mapZoom = 1; } },
];

export function mapPresetIndex(cfg) {
  if (cfg?.mapView === 0) return 0;
  if (cfg?.mapView === 2) return 4;
  if (cfg?.mapProjection === 2) return 2;
  if (cfg?.mapProjection === 1) return 3;
  return 1;
}

export function cycleMapPreset(player) {
  const cfg = getCfg(player);
  const next = MAP_PRESETS[(mapPresetIndex(cfg) + 1) % MAP_PRESETS.length];
  next.apply(cfg);
  saveCfg(player);
  try { player.onScreenDisplay.setActionBar(`§fMap preset: §b${next.label} §7(${next.sub})`); } catch {}
  return next;
}

export function cycleMapZoom(player) {
  const cfg = getCfg(player);
  cfg.mapZoom = nextZoom(cfg);
  saveCfg(player);
  try { player.onScreenDisplay.setActionBar(`§fMap zoom: §b${zoomName(cfg)} §7(${zoomSpan(cfg)} blocks across)`); } catch {}
  return cfg.mapZoom;
}

// The cave view and the map of a dungeon always draw at the closest zoom, whatever zoom is stored.
const inPlan = (cfg, player) => (cfg.mapView ?? 0) === 0 && inDungeon(player?.id);
function inCaveView(cfg, player) {
  if (cfg.mapView === 2 || inPlan(cfg, player)) return true;
  try { return pickView(player, cfg) === "sonar"; } catch (e) { warnOnce("cave-view", e); return false; }
}
const zoomCard = () => action(
  (cfg, player) => `Zoom: §b${inCaveView(cfg, player) ? ZOOMS[0].name : zoomName(cfg)}`,
  (cfg, player) => (inCaveView(cfg, player) ? `The ${inPlan(cfg, player) ? "Dungeon Map" : "Cave View"} is always ${ZOOMS[0].name}` : `${zoomSpan(cfg)} blocks across · tap for the next`),
  ICON("zoom"),
  (player, cfg) => { if (!inCaveView(cfg, player)) cycleMapZoom(player); },
);

const sortQuick = (player) => {
  try { sortInventory(player); player.sendMessage("§aInventory sorted."); } catch (e) { warnOnce("sort", e); }
};
const dumpQuick = (player) => {
  try { dumpMatching(player); } catch (e) { warnOnce("dump", e); }
};

function hubTabs(activeId) {
  const defs = [
    ["play", "Play", ICON("quick"), (p) => { open(p, buildRoot(), []); return "async"; }],
    ["map", "Map", ICON("map"), (p) => { open(p, MAP_PAGE, []); return "async"; }],
    ["settings", "Settings", ICON("options"), (p) => { open(p, buildSettingsPage(), []); return "async"; }],
    ["world", "World & Cheats", ICON("cheats"), (p) => { open(p, buildCheatsPage(), []); return "async"; }],
  ];
  return defs.map(([id, label, icon, run]) => ({ active: id === activeId, label, icon, run }));
}

function fixedDock(isRootTab) {
  return [
    { label: "Sort", icon: ICON("sort_inv"), run: sortQuick },
    { label: "Chests", icon: ICON("dump_chests"), run: dumpQuick },
    { label: (cfg) => (cfg.giantMap ? "Close Map" : "Full Map"), icon: ICON("map"), run: (p, c) => toggleGiant(p, c) },
    isRootTab
      ? { label: "Close", icon: ICON("toggle_off"), run: () => "close" }
      : { label: "Back", icon: ICON("back"), isBack: true },
  ];
}

// Keep menuOpen continuously true across sub-page transitions (zero HUD flicker)
const enterMenuMode = (id) => setMenuOpen(id, true);
const leaveMenuMode = (id) => { if (isMenuOpen(id)) setMenuOpen(id, false); };

// The Full Map × taps Slot 9, and the game sends no change event if that slot is already selected.
function freeMenuSlot(player) {
  try { if (player.selectedSlotIndex === MENU_SLOT) player.selectedSlotIndex = 0; } catch {}
}

export function closeGiant(player) {
  const cfg = getCfg(player);
  if (cfg.giantMap || cfg.giantLayer != null) {
    cfg.giantMap = false;
    cfg.giantLayer = null;
    saveCfg(player);
  }
}

function toggleGiant(player, cfg) {
  if (cfg.giantMap || cfg.giantLayer != null) {
    closeGiant(player);
    try { player.onScreenDisplay.setActionBar("§7Full Map closed"); } catch {}
    return "close";
  }
  cfg.giantMap = true;
  cfg.giantLayer = null;
  saveCfg(player);
  freeMenuSlot(player);
  try { player.onScreenDisplay.setActionBar("§aFull Map ON §7(drag to look round; the × or a hit closes it)"); } catch {}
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
    const vals = (res.formValues ?? []).filter((v) => v !== undefined);
    const y = Number(vals.at(-1));
    if (!Number.isFinite(y)) { system.runTimeout(back, 1); return; }
    let chance = 0;
    try { chance = surfaceChance(player, y, minY); } catch (e) { warnOnce("surface-chance", e); }
    cfg.giantMap = true;
    cfg.giantLayer = chance > 0.7 ? "surface" : y;
    saveCfg(player);
    freeMenuSlot(player);
    try { player.onScreenDisplay.setActionBar(cfg.giantLayer === "surface" ? `§fHuge surface map §7(y${y})` : `§fHuge layer scan y${y}`); } catch {}
    leaveMenuMode(player.id);
  }, true);
}

function activeMapSummary(cfg, player) {
  if (cfg.mapView === 0) return `Auto · ${engineName(cfg, player)} · ${zoomName(cfg)}`;
  if (cfg.mapView === 2) return "Cave View";
  return `${engineName(cfg, player)} · ${zoomName(cfg)}`;
}

/** Points of the minimap, across and down. */
const sizeName = (cfg) => surfaceView(cfg).name.split(" ").at(-1);
const zoomName = (cfg) => zoomOf(cfg).name;
/** How many blocks the map shows from one side to the other: the one on the screen now. */
const zoomSpan = (cfg) => strideOf(cfg) * surfaceView(cfg, cfg.giantMap ? FULL : undefined).cols;
const engineName = (cfg, player) => resolveSurfaceEngine(cfg, player?.dimension?.id).badge;
const liveMapLine = (cfg, player) =>
  `${inPlan(cfg, player) ? "Dungeon Map" : inCaveView(cfg, player) ? "Cave View" : `${engineName(cfg, player)} · ${zoomName(cfg)}`}`;
const mapModeLine = (cfg) => (cfg.minimap ? `§f${cfg.mapView === 2 ? "Always on" : VIEW_SHORT[cfg.mapView ?? 0] ?? "Auto"}` : "§cMap OFF");
// Corners are stored as TL, TR, BL, BR; this walks them clockwise on the screen.
const NEXT_CORNER = [1, 3, 0, 2], CORNER_ICON = ["corner_tl", "corner_tr", "corner_bl", "corner_br"];

function fallbackNote(cfg, player) {
  const reason = surfaceFallbackReason(cfg, player?.dimension?.id);
  if (!reason) return "";
  const live = resolveSurfaceEngine(cfg, player?.dimension?.id).short;
  return reason === "nether" ? `${live} in Nether` : `${live} at ${zoomName(cfg)}`;
}

function mapStatusText(cfg, player) {
  if (!cfg.minimap) return "§c○ OFF§r";
  const shape = SHAPE_SHORT[cfg.mapShape ?? 0] ?? "Round";
  const frame = FRAME_SHORT[cfg.mapFrameStyle ?? 0] ?? "White";
  const sz = sizeName(cfg);
  const chosen = surfaceEngineByIndex(cfg.mapProjection);
  const fb = cfg.mapView !== 2 && !inCaveView(cfg, player) ? fallbackNote(cfg, player) : "";
  const summary = cfg.mapView === 2 ? `Cave View (saved: ${chosen.short})` :
    cfg.mapView === 0 ? `Auto · ${chosen.short} · ${zoomName(cfg)}` : `${chosen.short} · ${zoomName(cfg)}`;
  const fallback = fb ? ` (${fb})` : "";
  return `§a● ON§r §7· ${summary}${fallback} · ${shape} (${frame}) · ${sz}`;
}

function spawnStatusText() {
  const sc = getSpawnCfg();
  if (!sc.enabled) return "§cOFF§r";
  const active = SPAWN_FAMILIES.filter((f) => !sc.off[f.id]).length;
  return `§aON§r §7· ${active}/${SPAWN_FAMILIES.length} fam · ${SPAWN_RATES[sc.rate]}`;
}

/** The island one stands on, outside the zoo the museum, where one arrives. */
function zooStatusText(player) {
  const s = zooStatus(), i = isleOf(player?.dimension?.id) ?? isle("museum");
  if (i.ops) return isReady(i) ? "§aReady§r" : isBuilt(i) || isGoing(player?.id) ? "§7Building..." : "§7Is built on the first visit";
  if (s.building) return "§7Building...";
  if (s.built && s.pending > 0) return `§7Streaming (${s.pending} left)`;
  if (s.built) return "§aReady§r";
  if (s.lastDiag?.ok === false && s.lastDiag.stage !== "none") return `§cFAIL§r §7(${s.lastDiag.stage})`;
  return "§7Needs build";
}

function toggleMinimap(player, cfg) {
  cfg.minimap = !cfg.minimap;
  cfg.mapTucked = !cfg.minimap;
  saveCfg(player);
  try { player.onScreenDisplay.setActionBar(cfg.minimap ? "§aMinimap ON" : "§7Minimap OFF"); } catch {}
}

function toggleNightVision(player, cfg) {
  cfg.nightVision = !cfg.nightVision;
  saveCfg(player);
  if (!cfg.nightVision) { try { player.removeEffect?.("night_vision"); } catch {} }
  try { player.onScreenDisplay.setActionBar(cfg.nightVision ? "§aNight vision ON" : "§7Night vision OFF"); } catch {}
}

function giveMenuItem(player) {
  try {
    const c = player.getComponent("minecraft:inventory")?.container;
    if (!c) return false;
    const item = new ItemStack(MENU_ITEM, 1);
    if (typeof c.getItem === "function" && typeof c.setItem === "function" && !c.getItem(8)) {
      c.setItem(8, item);
      player.sendMessage("§aYou got the Pack Menu item (Slot 9).");
    } else {
      c.addItem(item);
      player.sendMessage("§aYou got the Pack Menu item.");
    }
    return true;
  } catch (e) { warnOnce("give-menu-item", e); return false; }
}

// Swaps instead of overwriting, so whatever Slot 9 held is never lost; reuses a carried Pack Menu before giving a new one.
function pinMenuItem(player) {
  try {
    const c = player.getComponent("minecraft:inventory")?.container;
    if (!c) return;
    const held = c.getItem(MENU_SLOT);
    if (held?.typeId === MENU_ITEM) { player.sendMessage("§7Pack Menu is already in Slot 9."); return; }
    let from = -1, empty = -1;
    for (let i = 0; i < c.size; i++) {
      const it = c.getItem(i);
      if (it?.typeId === MENU_ITEM) { from = i; break; }
      if (!it && empty < 0) empty = i;
    }
    if (from < 0 && !held) { giveMenuItem(player); return; }
    if (from < 0 && empty < 0) { player.sendMessage("§cInventory full: free one slot to pin the Pack Menu."); return; }
    if (from >= 0) c.swapItems(from, MENU_SLOT, c);
    else { c.moveItem(MENU_SLOT, empty, c); c.setItem(MENU_SLOT, new ItemStack(MENU_ITEM, 1)); }
    player.sendMessage(held ? "§aPack Menu pinned to Slot 9. §7Your other item moved to another slot." : "§aPack Menu pinned to Slot 9.");
  } catch (e) { warnOnce("pin-menu-item", e); }
}

function toggleWaypoint(player) {
  const wp = getWaypoint(player);
  if (wp) { setWaypoint(player, null); try { player.sendMessage(wp.auto ?? wp.name === "Pin" ? "§7Waypoint cleared." : `§7No longer following ${wp.name}. It stays in Play > Waypoints.`); } catch {} }
  else {
    const saved = setWaypoint(player, { name: freeName(player), auto: true, dim: player.dimension?.id, x: player.location.x, y: player.location.y, z: player.location.z });
    try { player.sendMessage(saved ? `§aWaypoint set at ${saved.x}, ${saved.y}, ${saved.z}.` : "§cNo room for another waypoint. §7Delete one: Play > Waypoints."); } catch {}
  }
}

function confirmActionDialog(player, { title, body, confirmLabel = "Apply", onConfirm, onCancel }) {
  const m = new MessageFormData()
    .title(title)
    .body(body)
    .button1(confirmLabel)
    .button2("Cancel");
  enterMenuMode(player.id);
  showForm(player, m, (res) => {
    if (!res.canceled && res.selection === 0) onConfirm?.();
    system.runTimeout(() => onCancel?.(), 1);
  }, (e) => {
    warnOnce("confirm-dialog", e);
    system.runTimeout(() => onCancel?.(), 1);
  });
}

function confirmResetDialog(player, back) {
  confirmActionDialog(player, {
    title: "Reset My Settings to Defaults",
    body: "§f§lReset personal settings?§r\n§7Restores your minimap, toggles, and profile back to Full Pack defaults.\n\nWorld Overworld spawns are unchanged.",
    confirmLabel: "Reset now",
    onConfirm: () => {
      resetCfg(player);
      try { player.sendMessage("§aSettings reset to defaults."); } catch {}
    },
    onCancel: back,
  });
}

function openPackDiagAction(player, back) {
  showPackDiagnostics(player, () => system.runTimeout(back, 1), (p, done) => runZooProbe(p, done), () => leaveMenuMode(player.id));
  return "async";
}

function fullmapSub(cfg, player) {
  if (cfg.giantMap) return "Tap to close Full Map";
  const z = strideOf(cfg);
  const full = surfaceView(cfg, FULL);
  return `${full.cols * z}×${full.rows * z} blocks · ${zoomName(cfg)}`;
}

const CAVE_PAGE = page("Cave View", "What it shows, and what its colours mean", ICON("legend"), [
  action("Cave View Legend", "Its colours, and the signs of a dungeon", ICON("legend"), (player, cfg, back) => { openCaveLegend(player, back); return "async"; }),
  switchCard("Drops & Steps", "sonarHazards", "And low ceilings", ICON("density")),
  switchCard("Ore Depth", "oreArrows", "Marks: above or below you", ICON("items")),
  switchCard("Sweep", "sonarPing", "When you stop crouching; short: only near you", ICON("view_scanner")),
  switchCard("Side Slice", "mapSlice", "While you crouch", ICON("map_side")),
], "", true);

// ---- Tab 2: Map (12 cards, everything one tap away; the form keeps the look of the Surface, the pointer and the readout)
const MAP_PAGE = page(
  "Minimap & Full Map",
  (cfg, player) => (cfg.minimap ? activeMapSummary(cfg, player) : "Hidden"),
  (cfg) => ICON(SHAPE_ICON[cfg.mapShape ?? 0] ?? "shape_round"),
  [
    action((cfg) => `Minimap ${badge(cfg.minimap)}`, "Show or hide it", ICON("preset_minimal"), toggleMinimap),
    choiceCard("View", "mapView", VIEW_SHORT, (cfg) => VIEW_SUB[cfg.mapView ?? 0] ?? VIEW_SUB[0], (cfg) => ICON(VIEW_ICON[cfg.mapView ?? 0] ?? "view_auto")),
    zoomCard(),
    choiceCard("Size", "mapSize", SIZE_SHORT, (cfg) => sizeName(cfg), ICON("density")),
    choiceCard("Shape", "mapShape", SHAPE_SHORT, "Round / Hex / Square", (cfg) => ICON(SHAPE_ICON[cfg.mapShape ?? 0] ?? "shape_round")),
    choiceCard("Border", "mapFrameStyle", FRAME_SHORT, "White / Brass / Cyan / None", (cfg) => ICON(FRAME_ICON[cfg.mapFrameStyle ?? 0] ?? "frame_white")),
    choiceCard("Corner", "mapCorner", CORNER_NAMES, "Top right clears Hunger & Night Vision", (cfg) => ICON(CORNER_ICON[cfg.mapCorner] ?? CORNER_ICON[1]), (i) => NEXT_CORNER[i] ?? 1),
    switchCard("Compass", "mapCompass", "The needle on the map's corner", ICON("preset_explorer")),
    form("Map Settings", "Render style, pointer & readout", ICON("options"), [
      hdr("The Surface"), F.mapProjection,
      div(),
      hdr("You on the Map"), F.mapPointer, F.mapTap, F.mapDrag, F.deathTrail,
      div(),
      hdr("Under the Map"), F.mapCoords, F.mapContext,
    ]),
    action("Map Signs", signsLine, ICON("map_markers"), (player, cfg, back) => { openMapSigns(player, back); return "async"; }),
    CAVE_PAGE,
    action("Full Side Map", "Cross-section & layer scan", ICON("map_side"), (player, cfg, back) => { showSideMap(player, back); return "async"; }),
  ],
  (cfg, player) => `§f§lMinimap:§r ${mapStatusText(cfg, player)}\n§7Close and Near fit the land a phone loads; farther out the map shows what you have passed.`,
  true,
  { tabs: hubTabs("map"), dock: fixedDock(true) },
);

// ---- Ecosystem & Spawns [World] (lives under World & Cheats)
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
    const vals = (res.formValues ?? []).filter((v) => v !== undefined);
    const nextOff = {};
    SPAWN_FAMILIES.forEach((fam, idx) => {
      if (vals[idx] === false) nextOff[fam.id] = true;
    });
    saveSpawnCfg({ enabled: sc.enabled, rate: sc.rate, off: nextOff });
    try { player.onScreenDisplay.setActionBar("§aSaved world spawn families."); } catch {}
    system.runTimeout(back, 1);
  }, true);
}

function buildEcosystemReportPage() {
  return page(
    "Nearby Ecosystem Report",
    "Counts within 64 blocks",
    ICON("probe"),
    [],
    (cfg, player) => {
      const rep = nearbyEcosystem(player, 64);
      const sc = getSpawnCfg();
      const lines = [
        `§f§lTotal nearby (64b):§r §7${rep.total} (${rep.wild} wild · ${rep.protected} protected)`,
        `§7Session: +${spawnStats.allowed} allow · -${spawnStats.blocked} block · +${spawnStats.assisted} ambient · ${spawnStats.cleared} cleared`,
        "",
        ...SPAWN_FAMILIES.map((fam) => {
          const on = sc.enabled && !sc.off[fam.id];
          return `${badge(on)} §f${fam.title}: §7${rep.byFamily[fam.id] ?? 0}`;
        }),
      ];
      return lines.join("\n");
    },
  );
}

function buildEcosystemPage() {
  return page(
    "Ecosystem & Spawns [World]",
    spawnStatusText,
    ICON("ecosystem"),
    [
      action(
        () => `Master Spawns [World] ${badge(getSpawnCfg().enabled)}`,
        "Affects all players (Overworld only)",
        () => ICON(getSpawnCfg().enabled ? "toggle_on" : "toggle_off"),
        (player, cfg, back) => {
          const sc = getSpawnCfg();
          const turnOn = !sc.enabled;
          confirmActionDialog(player, {
            title: "Overworld Spawns [World]",
            body: `§f§lChange Overworld Spawns for ALL players?§r\n§7Turns custom wild Overworld spawning ${turnOn ? "§aON" : "§cOFF"}§7 for everyone in this world.`,
            confirmLabel: turnOn ? "Turn ON" : "Turn OFF",
            onConfirm: () => {
              const cur = getSpawnCfg();
              cur.enabled = turnOn;
              saveSpawnCfg(cur);
              try { player.onScreenDisplay.setActionBar(turnOn ? "§aWorld Overworld spawns ON" : "§7World Overworld spawns OFF"); } catch {}
            },
            onCancel: back,
          });
          return "async";
        },
      ),
      action(
        () => `Density: §b${SPAWN_RATES[getSpawnCfg().rate]}`,
        "Rare (35%) / Light (65%) / Normal (100%)",
        ICON("density"),
        (player) => {
          const sc = getSpawnCfg();
          sc.rate = (sc.rate + 1) % SPAWN_RATES.length;
          saveSpawnCfg(sc);
          try { player.onScreenDisplay.setActionBar(`§fSpawn density: ${SPAWN_RATES[sc.rate]}`); } catch {}
        },
      ),
      action(
        "Configure Families [World]",
        "7 Overworld spawn toggles",
        ICON("options"),
        (player, cfg, back) => { showSpawnFamiliesForm(player, back); return "async"; },
      ),
      action("Test Overworld Spawn Roll", "Forces one ambient spawn check near you", ICON("spawn_roll"), (player) => {
        const r = tryAmbientSpawn(player, true);
        try {
          player.sendMessage(r.ok
            ? `§aSpawned: §f${r.id} §7at (${r.x}, ${r.y}, ${r.z})`
            : `§7Spawn skipped: ${r.reason}`);
        } catch {}
      }),
      buildEcosystemReportPage(),
      action(() => `Living Land [World, test] ${badge(ecoOn())}`, "Bones, paths, bare earth while you are away", () => ICON(ecoOn() ? "toggle_on" : "toggle_off"), (player, cfg, back) => {
        const on = !ecoOn();
        confirmActionDialog(player, {
          title: "Living Land [World]",
          body: `§f§lTurn the living land ${on ? "§aON" : "§cOFF"}§f for ALL players?§r\n§7Each region keeps how much prey, plants and ants it has. When you come back after days, you may find bones, a beaten path or bare earth. Still a test.`,
          confirmLabel: on ? "Turn ON" : "Turn OFF",
          onConfirm: () => { setEco(on); if (on) tellEco(player); },
          onCancel: back,
        });
        return "async";
      }),
      action("What This Land Remembers", "Prey, plants and ants here, in the chat", ICON("ecosystem"), (player) => tellEco(player)),
      action("Clear Disabled Wild (96b)", "Protects zoo, named, tamed & manual", ICON("clear_wild"), (player) => {
        const n = clearDisabledWild(player, 96);
        try { player.sendMessage(n ? `§aRemoved ${n} wild mob(s) from disabled families.` : "§7No disabled wild mobs found within 96 blocks."); } catch {}
      }),
    ],
    (cfg, player) => {
      const rep = nearbyEcosystem(player, 64);
      return `§f§lWorld Spawns [World]:§r ${spawnStatusText()}\n§f§lFamilies:§r §7${rep.activeFamilies}/${rep.totalFamilies} active · Nearby (64b): ${rep.total}\n§7Session: +${spawnStats.allowed} allow · -${spawnStats.blocked} block · +${spawnStats.assisted} ambient`;
    },
    true,
    { tabs: hubTabs("world"), dock: fixedDock(false) },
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
  (cfg) => `${chaosIsOn(cfg) ? "§aON" : "§cOFF"}§7 · for you only`,
  ICON("crazyst"),
  [
    action(
      (cfg) => `Events & Chaos ${badge(chaosIsOn(cfg))}`,
      "Overwrites events, schizo, creepers & meter",
      (cfg) => ICON(chaosIsOn(cfg) ? "toggle_on" : "toggle_off"),
      (player, cfg, back) => {
        const turnOn = !chaosIsOn(cfg);
        confirmActionDialog(player, {
          title: "Events & Chaos Master",
          body: `§f§lOverwrite your Events & Chaos switches?§r\n§7Turns all random events, schizophrenia, jumping creepers, idiot meter & timer ${turnOn ? "§aON" : "§cOFF"}§7 for you only.`,
          confirmLabel: turnOn ? "Turn all ON" : "Turn all OFF",
          onConfirm: () => toggleChaosMaster(player, cfg),
          onCancel: back,
        });
        return "async";
      },
    ),
    form("Random Events", "Enable / disable each event", ICON("events"), [hdr("Automatic Events"), ...RANDOM_IDS.map(allowField)]),
    switchCard("Schizophrenia", "schizo", "Vanishing mobs + flash", ICON("crazyst")),
    switchCard("Jumping Creepers", "creeperLeap", "They leap at you", ICON("quick")),
    switchCard("Idle Hands", "idleHands", "Drink & smoke after 8 s standing", ICON("potion")),
    switchCard("Fall Face", "fallFace", "After a fall you survive", ICON("drain")),
  ],
  (cfg, player) => {
    const t = eventTimerLeft(player?.id);
    const nextLine = t < 0 ? "§f§lNext random event:§r §7counting starts soon" : `§f§lNext random event:§r §7${Math.floor(t / 1200)}m ${Math.floor((t % 1200) / 20)}s`;
    return `${nextLine}\n§f§lToday:§r §7${todayLine()}`;
  },
  true,
  { tabs: hubTabs("settings"), dock: fixedDock(false) },
);

const DAILY_FORM = form("Daily Events [World]", "Monday, Tuesday & Thursday", ICON("calendar"), [hdr("Weekly Calendar"), ...WORLD_DAILY_IDS.map(dayField)]);

const SHORTCUTS_PAGE = page(
  "Shortcuts Guide",
  "Buttons, items, commands & gestures",
  ICON("shortcuts"),
  [],
  "§f§lMenu button:§r §7top of the screen = Quick Wheel. Needs slot 9 empty or holding the Pack Menu\n" +
  "§f§lMap button:§r §7the compass beside the minimap = Map page\n" +
  "§f§lPack Menu item:§r §7Use = Quick Wheel · Crouch + use = Full Menu. On phones it is off: Controls & HUD brings it back\n" +
  "§f§lCompass item:§r §7Use = show / hide the minimap, or close the Full Map\n" +
  "§f§lMounts:§r §7Pack Menu on a tamed mount, or crouch + Reins / Whistle = its wheel\n" +
  "§f§lSlash commands:§r §7/qol:menu · /qol:wheel · /qol:map · /qol:zoo · /qol:diag · /qol:tome\n" +
  "§f§lGestures:§r §7ON by default · stand still, look down + sneak = Quick Wheel, look up + sneak = Map Menu / close Full Map\n" +
  "§f§lSide slice while crouching:§r §7off by default (Map > Cave View Settings)",
);

function buildPresetsPage() {
  const profileBtn = (id, sub, icon) => action(
    (cfg) => `${cfg.profile === id ? "§a✓ §r" : ""}${PROFILE_LABEL[id]}`,
    sub,
    icon,
    (player) => { applyProfile(player, id); },
  );
  return page(
    "Playstyle Presets",
    "Personal HUD, tools & chaos (keeps world spawns)",
    ICON("presets"),
    [
      profileBtn("full", "Everything ON for you · keeps controls & world", ICON("preset_full")),
      profileBtn("ecosystem", "QoL + Minimap · Chaos OFF · keeps world", ICON("preset_explorer")),
      profileBtn("clean", "Pure QoL + Minimap · Chaos OFF · keeps world", ICON("preset_clean")),
      profileBtn("minimal", "Minimal HUD, manual tools · keeps world", ICON("preset_minimal")),
    ],
    (cfg) => `§f§lActive:§r §7${PROFILE_LABEL[cfg.profile] ?? "Custom"}\n§7Changes your own HUD, tools & chaos only; world Overworld spawns are never altered.`,
    true,
    { tabs: hubTabs("settings"), dock: fixedDock(false) },
  );
}

const TOOL_DETAILS_FORM = form("Tool Details", "Limits, replant, crops, drops & chests", ICON("options"), [
  hdr("Trees & Veins"), F.treeAfter, F.maxBlocks, F.sneakToActivate, F.dropsToPlayer,
  div(), hdr("Crops & Stalks"), F.cropHarvest, F.stalkHarvest,
  div(), hdr("Area Tools & Chests"), F.fillMax, F.chestSneak,
]);

const CONTROLS_FORM = form("Controls & HUD", "Buttons, meter, countdown & gestures", ICON("controls"), [
  hdr("Buttons & Item"), F.hudButton, F.mapButton, F.mapQuick, F.gunButton, F.gunButtonAt, F.aimLift, F.menuItem,
  lbl("§7The buttons need slot 9 empty or holding the Pack Menu. /qol:menu always works."),
  div(), hdr("On the Screen"), F.jadeHud, F.idiotMeter, F.poopMeter, F.mobPoop, F.eventTimer,
  div(), hdr("Gestures & Mounts"), F.gestures, F.petWheel, F.thirdView,
  div(), hdr("Sound"), F.bossMusic,
  div(), hdr("Mars & Zoo"), F.rush,
], { then: (player) => {
  settleMenuItem(player, true);
  try { player.onScreenDisplay.setActionBar("§aSaved: Controls & HUD"); } catch {}
} });

function buildSettingsPage() {
  return page(
    "Settings",
    "Personal preferences (one home per setting)",
    ICON("options"),
    [
      buildPresetsPage(),
      CHAOS_PAGE,
      RELIGION_FORM,
      CONTROLS_FORM,
      SHORTCUTS_PAGE,
      action("Reset My Settings", "Personal defaults (keeps world spawns)", ICON("reset"), (player, cfg, back) => {
        confirmResetDialog(player, back);
        return "async";
      }),
    ],
    (cfg) => `§f§lPreset:§r §7${PROFILE_LABEL[cfg.profile] ?? "Custom"}  ·  §7Personal settings only (world spawns live in World & Cheats).`,
    true,
    { tabs: hubTabs("settings"), dock: fixedDock(true) },
  );
}

// ---- Pillar 5: Zoo & Worlds
/** Into the zoo: the square of the museum island, from where Zoo Map leads to all the others. anew: everything is built as new when somebody next comes there. */
function goZoo(player, anew) {
  try { if (anew) allAnew(); isleEnter(player, isle("museum")); } catch (e) { warnOnce("zoo-go", e); }
  return "close";
}
function leaveZoo(player) {
  try { zooLeave(player); } catch (e) { warnOnce("zoo-leave", e); }
  return "close";
}
const zooGo = (title, sub, icon, anew) => action(title, sub, icon, (player) => goZoo(player, anew));

function buildZooPage() {
  const items = [
    { ...zooGo("Go to the Zoo", "To the museum. Zoo Map leads on from there", ICON("zoo")), when: (cfg, player) => !isZoo(player?.dimension?.id) },
    { ...action("Zoo Map", "Museum, Pantheon, Nature, Games, Test Hall", ICON("zoo_map"), (player, cfg, back) => {
      system.runTimeout(() => openGuide(player, back), 1);
      return "async";
    }), when: (cfg, player) => mayTravel(player) },
    { ...action("Leave the Zoo", "Return to your previous spot outside", ICON("back"), leaveZoo), when: (cfg, player) => isZoo(player?.dimension?.id) },
    buildZooRepairPage(),
  ];
  return page("Zoo", "Museum, Pantheon", ICON("zoo"), items, (cfg, player) => `§f§lStatus:§r ${zooStatusText(player)}`);
}
/** What changes or examines the islands, away from the ways to them. */
function buildZooRepairPage() {
  const s = zooStatus();
  const items = [
    { ...action("Rebuild This Island", "As new. Blocks you put on it are cleared", ICON("zoo_rebuild"), (player) => { try { if (!isleRebuild(player)) zooEnter(player, "hall", true); } catch (e) { warnOnce("zoo-anew", e); } return "close"; }), when: (cfg, player) => isZoo(player?.dimension?.id) },
    { ...zooGo("Go and Rebuild the Zoo", "The same way in, and every island is built as new", ICON("zoo_rebuild"), true), when: (cfg, player) => !isZoo(player?.dimension?.id) },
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
    items.push(action("Cancel Stuck Build", "Reset build state and return home", ICON("reset"), (player) => {
      cancelZooBuild(player);
      return "close";
    }));
  }
  return page("Repair & Diagnostics", "Rebuild an island, or see why it does not load", ICON("zoo_rebuild"), items,
    (cfg, player) => `§f§lStatus:§r ${zooStatusText(player)}\n§7If the Zoo fails to load, open Diagnostics to copy JSON.`);
}

const MARS_PAGE = page("Mars", "Needs Minecraft 26.50+", ICON("mars"), [
  { ...action("Go to Mars", "Builds landing field first", ICON("mars"), (player) => { try { marsEnter(player); } catch (e) { warnOnce("mars-go", e); } return "close"; }), when: (cfg, player) => player?.dimension?.id !== "qol:mars" },
  ...[
    action("Come home", "Back where you left", ICON("back"), (player) => { try { marsLeave(player); } catch (e) { warnOnce("mars-home", e); } return "close"; }),
    page("The factory", "Where Ares hangs, on the south wall of Argyre", "textures/blocks/qol_rusted_riveted_iron", [
      ...[["factory", "The gate"], ["factory_hall", "The hall"], ["factory_bridge", "The bridge over the pit"], ["factory_gallery", "The gallery round the arena"], ["factory_quarry", "The quarry under the cliff"]].map(([k, name]) => action(name, "Jump there", ICON("mars"), (player) => { marsGo(player, k); return "close"; })),
      action("Hang him up again", "Chains, lid, lever and Ares as they were", ICON("back"), (player) => { hangAgain(player.dimension); return "close"; }),
      action("Last phase: wake the lever", "Then move it again on the console", ICON("tools"), () => { armPit(); return "close"; }),
      action("Build the factory again", "Laid anew as you come near", ICON("tools"), () => { rebuildFactory(); return "close"; }),
    ]),
    action("Rebuild temple & town", "Wipes what stands there", ICON("tools"), (player) => { try { rebuildTemple(player); } catch (e) { warnOnce("mars-temple", e); } return "close"; }),
    ...[["stairs", "Balcony"], ["court", "Temple court"], ["hall", "Great hall"], ["cell", "Cells"], ["pharaoh", "The coffin"], ["gate", "Gate below"], ["below", "Hell, balcony"], ["stand", "Hell, summoning place"], ["skull", "Hell, the skull"], ["mines", "Mines"], ["tube", "Nearest lava tube"], ["deep", "Green underworld"], ["hollow", "Nearest hollow"], ["bad", "Badlands"], ["broken", "Broken land"], ["dune", "Dunes"], ["lake", "Dry lake"], ["olympus", "Olympus Mons"], ["canyon", "Canyon floor"], ["hellas", "Hellas basin"], ["pole", "North pole"], ["seam", "Wrap line"]].map(([k, t]) => action(`Jump: ${t}`, "Straight there", ICON("mars"), (player) => { try { marsGo(player, k); } catch (e) { warnOnce("mars-jump", e); } return "close"; })),
    ...["plain", "cliff", "polar", "mountain"].map((k) => action(`Town: ${k}`, "Nearest alien town", ICON("mars"), (player) => { try { marsGo(player, k); } catch (e) { warnOnce("mars-town", e); } return "close"; })),
  ].map((item) => onlyIn("qol:mars", item)),
]);

const BOSS_KIT = action("Boss kit", "Armour worn, every gun, potions, apples", "textures/items/netherite_chestplate", (player) => { try { bossGear(player); player.sendMessage("§aYou are ready. §7What found no room lies at your feet."); } catch (e) { warnOnce("boss-kit", e); } return "close"; });
const HUMBABA_PAGE = page("Humbaba", "The boss on top of Babel", "textures/items/qol_humbaba_eye", [
  action("To his post", "On top of the nearest finished tower", ICON("babel"), (player) => { if (!toSummit(player)) try { player.sendMessage("§cNo finished tower is known yet."); } catch {} return "close"; }),
  BOSS_KIT,
  action("The whole summoning, here", "Star, post, four bolts, the eye. Flat ground, 25 blocks wide", ICON("babel"), (player) => { summonHere(player); return "close"; }),
  ...[["1", "The Starved"], ["2", "The Flayed"], ["3", "The Held"], ["4", "Whole again"]].map(([n, name]) => action(`Body ${n}: ${name}`, "Fight from here on, 12 blocks ahead", ICON("tools"), (player) => { fightHere(player, n); return "close"; })),
  action("Take him away", "Ends a fight started from here", ICON("back"), (player) => { stopHere(player); return "close"; }),
]);
const BABEL_PAGE = page("Tower of Babel", "Build, rebuild & locate", ICON("babel"), [
  HUMBABA_PAGE,
  action("Build Babel here", "120 blocks east (brief freeze)", ICON("babel"), (player) => { placeTower(player); return "close"; }),
  action("Rebuild nearest tower", "Puts today's tower in its place", ICON("tools"), (player) => { rebuildBabel(player); return "close"; }),
  action("Where is Babel?", "Nearest tower coordinates", ICON("waypoint"), (player) => { whereBabel(player); return "close"; }),
]);

const HYDRA_PAGE = page("The Pale Hydra", "A boss you climb. Flat open ground, 50 wide", "textures/ui/tome/hydra", [
  BOSS_KIT,
  action("Lay it here, asleep", "The whole fight. Go near and it wakes. Dripstones to bait it into", ICON("tools"), (player) => { hydraHere(player, "sleep", { stones: true }); return "close"; }),
  ...[["1", "whole", "Hit the head until it cracks"], ["2", "four ways", "Bring it down, tear out the stakes on its neck"], ["3", "two heads", "Stun both, then the stakes on its ribs"], ["4", "laid open", "They feed you to the chest. Stakes at the hips"]].map(([n, name, sub]) => action(`Phase ${n}: ${name}`, sub, ICON("tools"), (player) => { hydraHere(player, n, { stones: true }); return "close"; })),
  action("The twins", "Nothing to hit. Let them bite each other", ICON("tools"), (player) => { hydraHere(player, "twins"); return "close"; }),
  action("Take it away", "Ends the fight and clears its dripstones", ICON("back"), (player) => { hydraAway(player); return "close"; }),
]);

const NYAR_PAGE = page("Nyarlathotep §7(BETA)", "Boss without a home yet. Flat open ground, 50 wide", ICON("mars"), [
  BOSS_KIT,
  ...[[1, "the mummy", "The whole fight, first body to last"], [2, "the worm wears the skull", "Its cold side does not see you"], [3, "carried by ropes", "Kill the fat worms before they are home"], [4, "the tower", "Kill the small skull, or towers keep coming"]].map(([n, name, sub]) => action(`Body ${n}: ${name}`, sub, ICON("tools"), (player) => { try { nyarHere(player, n); } catch (e) { warnOnce("nyar-here", e); } return "close"; })),
  action("Take him away", "Him, his towers and all worms", ICON("back"), (player) => { nyarAway(player); return "close"; }),
]);

const ARES_PAGE = page("Ares §7(BETA)", "Boss without a home yet. Flat open ground, 50 wide", ICON("mars"), [
  BOSS_KIT,
  ...[[1, "War Engine Ares", "The whole fight, first body to last"], [2, "his mouth open", "The same Ares from half his health. Let him run into walls"], [3, "Forgotten Abomination", "Naked, and nothing stops him"]].map(([n, name, sub]) => action(`Phase ${n}: ${name}`, sub, ICON("tools"), (player) => { try { aresHere(player, n); } catch (e) { warnOnce("ares-here", e); } return "close"; })),
  action("Take him away", "Ends the fight", ICON("back"), (player) => { aresAway(player); return "close"; }),
]);

/** every boss, each body of his, right where you stand */
const BOSSES_PAGE = page("Boss Tests §7(BETA)", "Humbaba, the Pale Hydra, Nyarlathotep, Ares", "textures/items/qol_humbaba_eye", [HUMBABA_PAGE, HYDRA_PAGE, NYAR_PAGE, ARES_PAGE, BOSS_KIT]);

const cave = (what) => (player) => { try { caveSeek(player, what); } catch (e) { warnOnce("cenote-" + what, e); } return "close"; };
const CENOTE_PAGE = page("The Hydra's Cave", "Find one, go there, or dig one", ICON("cenote"), [
  action("Find the nearest cave", "Looks at the land itself and digs it if need be, up to 3 minutes", ICON("waypoint"), cave("tell")),
  action("Take me to its edge", "The same, and puts you beside the hole", ICON("cenote"), cave("rim")),
  action("Take me to the bottom", "Into the hall, 27 blocks from the hydra", "textures/ui/tome/hydra", cave("hall")),
  action("Dig a cave here", "40 blocks ahead, half a minute. It stays", ICON("tools"), (player) => { try { caveHere(player); } catch (e) { warnOnce("cenote-here", e); } return "close"; }),
]);

const ANTHILLS_PAGE = page("Anthills", "Locate or raise a nest", "textures/ui/tome/worker_ant", [
  action("Nearest anthill?", "Coordinates of closest natural nest", ICON("waypoint"), (player) => { try { tellNearest(player); } catch (e) { warnOnce("nest-find", e); } return "close"; }),
  action("Raise an anthill here", "20 blocks south of you", "textures/ui/tome/ant_queen", (player) => { try { nestHere(player); } catch (e) { warnOnce("nest-here", e); } return "close"; }),
]);

function buildWorldsPage() {
  return page("Zoo & Worlds", () => (isReady(isle("museum")) ? "Zoo Ready · Mars · Babel" : "Zoo · Mars · Babel"), ICON("zoo"), [
    buildZooPage(),
    MARS_PAGE,
    BABEL_PAGE,
    BOSSES_PAGE,
    CENOTE_PAGE,
    ANTHILLS_PAGE,
  ], "§7Jump to, rebuild, or repair pack worlds & structures.", true, { tabs: hubTabs("world"), dock: fixedDock(false) });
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
    { label: "Families", icon: ICON("mobs"), run: (p) => { open(p, buildSpawnPage(), [buildCheatsPage()]); return "async"; } },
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
    page("Test Lasers", "Fire coloured laser beams", ICON("lasers"),
      ["red", "green", "blue"].map((c) => action(`Fire ${c} laser`, "From eyes along your view", `textures/blocks/wool_colored_${c}`, (player) => {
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
const FAITH_ICON = {
  atheist: "textures/items/book_normal",
  christian: "textures/items/qol_communion",
  jewish: "textures/items/qol_kippa",
  muslim: "textures/blocks/qol_mecca_body",
  satanist: "textures/items/qol_dark_pact",
};
const FAITH_PAGE = page("Change Religion", "Set faith & circumcision", ICON("religion"), [
  ...FAITHS.map((f) => action(`Become ${FAITH_LABEL[f]}`, f === "jewish" || f === "muslim" ? "Needs circumcision" : "Any time", FAITH_ICON[f], (player) => faithReply(player, setFaith(player, f, "menu"), `You are now ${FAITH_LABEL[f]}.`))),
  action("Circumcise me", "Sets circumcised", "textures/items/shears", (player) => faithReply(player, setCirc(player, 1, "menu"), "You are circumcised.")),
  action("Restore foreskin", "Jew/Muslim becomes atheist", "textures/items/qol_regen_potion", (player) => faithReply(player, setCirc(player, 0, "menu"), "Your foreskin is restored.")),
], (cfg, player) => `§f§lCurrent:§r §7${faithLine(player)}`);

const give = (title, sub, icon, fn) => action(`Give ${title}`, sub, icon, (player) => {
  let ok = false;
  try { ok = fn(player) !== false; } catch (e) { warnOnce("give", e); }
  try { player.sendMessage(ok ? `§aYou got ${title}.` : "§cCould not give item."); } catch {}
  return "close";
});

const ITEMS_PAGE = page("Give Mod Items", "Split into 3 groups", ICON("items"), [
  page("Pack & Weapons", "Menu item, chainsword & potions", ICON("weapons"), [
    action("Give Pack Menu", "Opens this menu anytime", "textures/items/qol_mod_menu", (p) => { getCfg(p).menuItem = true; saveCfg(p); giveMenuItem(p); return "close"; }),
    give("Creaturepedia (Tome)", "Field guide & King dossiers", "textures/items/qol_tome", (p) => giveChain(p, TOME)),
    give("Chainsword", "Throw, lunge or recall", "textures/items/qol_chainsword", (p) => giveChain(p, SWORD)),
    give("Eye of Humbaba", "Goes into the chainsword", "textures/items/qol_humbaba_eye", (p) => giveChain(p, "qol:humbaba_eye")),
    give("Chainsword with the eye", "All stages; the third breaks after 10 hits", "textures/items/qol_chainsword_awake", giveEyes),
    give("Broken Hilt", "Crafts chainsword", "textures/items/qol_broken_hilt", (p) => giveChain(p, HILT)),
    give("Boogie Bomb", "Throw it: everyone near it dances", "textures/items/qol_boogie_bomb", (p) => giveChain(p, "qol:boogie_bomb", 16)),
    give("Splash Foreskin Potion", "Regrows everyone it hits", ICON("potion"), (p) => giveChain(p, "qol:splash_regen_potion", 8)),
  ]),
  page("Mars & Lasers", "Guns, ammo, ores & alien gear", ICON("mars"), [
    give("Laser Handguns", "Iron, copper & gold", "textures/items/qol_laser_gun_iron", (p) => ["iron", "copper", "gold"].map((m) => giveChain(p, "qol:laser_gun_" + m))[0]),
    give("Laser Shotguns", "Iron, copper & gold", "textures/items/qol_laser_shotgun_copper", (p) => ["iron", "copper", "gold"].map((m) => giveChain(p, "qol:laser_shotgun_" + m))[0]),
    give("Laser Assault Rifles", "Iron, copper & gold", "textures/items/qol_laser_rifle_copper", (p) => ["iron", "copper", "gold"].map((m) => giveChain(p, "qol:laser_rifle_" + m))[0]),
    give("Nailguns", "Iron, copper & gold", "textures/items/qol_nailgun_copper", (p) => ["iron", "copper", "gold"].map((m) => giveChain(p, "qol:nailgun_" + m))[0]),
    give("Chocolate Hoses", "With 64 poop to load them", "textures/items/qol_chocolate_hose_copper", (p) => { ["iron", "copper", "gold"].forEach((m) => giveChain(p, "qol:chocolate_hose_" + m)); return giveChain(p, "qol:poop", 64); }),
    give("Turds", "4 small, 4 medium, 4 giant", "textures/items/qol_poop", (p) => ["small", "medium", "giant"].map((k) => giveChain(p, "qol:poop_" + k, 4))[0]),
    action("Call a Poop Worm", "It comes out of the ground four blocks ahead", "textures/items/qol_poop", (p) => { const l = p.location, v = p.getViewDirection(), n = Math.hypot(v.x, v.z) || 1; hatch(p.dimension, { x: l.x + v.x / n * 4, y: l.y, z: l.z + v.z / n * 4 }); return "close"; }),
    action("Fill my poop meter", "To 95: crouch, or wait for it", "textures/items/qol_poop", (p) => { fillBowels(p, 95); return "close"; }),
    give("Poop Bombs", "16; slows and poisons an area", "textures/items/qol_poop_bomb", (p) => giveChain(p, "qol:poop_bomb", 16)),
    give("64 Tantalum Nuggets", "Laser ammo", "textures/items/qol_tantalum_nugget", (p) => giveChain(p, "qol:tantalum_nugget", 64)),
    give("Mars Ore Blocks", "Coltan, iron, gold & redstone ores", "textures/blocks/qol_coltan_ore", (p) => ["coltan_ore", "red_terracotta_iron_ore", "white_terracotta_gold_ore", "brown_terracotta_redstone_ore"].map((b) => giveChain(p, "qol:" + b, 4))[0]),
    give("Rusting Iron", "4 cubes, 4 ages, honeycomb & an axe", "textures/blocks/qol_rusted_riveted_iron", (p) => { for (const form of FORMS) for (let age = 0; age < 4; age++) giveChain(p, ironId(form, age, false), 16); giveChain(p, "minecraft:honeycomb", 16); return giveChain(p, "minecraft:iron_axe"); }),
    give("Tantalum Upgrades", "4, with ingots; tap a smithing table", "textures/items/qol_tantalum_upgrade", (p) => { for (let i = 0; i < 4; i++) giveChain(p, "qol:tantalum_upgrade"); giveChain(p, "minecraft:smithing_table"); return giveChain(p, "qol:tantalum", 8); }),
    action("Nest of the phoenix", "Pavonis Mons, as the one who saved it", "textures/items/qol_phoenix_down", (p) => { if (marsGo(p, "pavonis")) befriend(p); return "close"; }),
    give("Phoenix Egg", "Needs fire, lava, magma or a campfire", "textures/items/qol_phoenix_egg", (p) => giveChain(p, "qol:phoenix_egg")),
    action("Hurry my phoenix", "Egg +50 %, chick +30 %, near you", "textures/items/qol_phoenix_egg", (p) => { const n = hurry(p); p.sendMessage(n ? "§7Done." : "§7Nothing of yours to hurry here."); return "close"; }),
    action("Black Phoenix", "Grown and yours: ride it", "textures/items/qol_phoenix_down", (p) => { const l = p.location, v = p.getViewDirection(), n = Math.hypot(v.x, v.z) || 1; try { tame(p.dimension.spawnEntity("qol:black_phoenix", { x: l.x + v.x / n * 7, y: l.y + 0.2, z: l.z + v.z / n * 7 }), p); } catch (e) { p.sendMessage("§cIt does not fit here."); } return "close"; }),
    give("Martian Exo Armour", "The suit, sword & axe of tantalum", "textures/items/qol_martian_exo_chestplate", (p) => ["martian_exo_helmet", "martian_exo_chestplate", "martian_exo_leggings", "martian_exo_boots", "tantalum_sword", "tantalum_axe"].map((k) => giveChain(p, "qol:" + k))[0]),
    give("Coltan & Tantalum", "8 coltan, 8 tantalum, 1 redstone", "textures/items/qol_raw_coltan", (p) => { giveChain(p, "qol:raw_coltan", 8); giveChain(p, "qol:tantalum", 8); return giveChain(p, "minecraft:redstone"); }),
    give("Glasses", "Tames a gun alien", "textures/items/qol_glasses", (p) => giveSatanItem(p, "qol:glasses")),
  ]),
  page("Religion & Ants", "Faith items, ritual items & ant colony", ICON("religion"), [
    give("Kippa", "Wear on head", "textures/items/qol_kippa", giveKippa),
    give("Mecca Block", "For Hajj", "textures/blocks/qol_mecca_body", giveMecca),
    give("Dead Bat", "Crafts Dark Pact", "textures/items/qol_dead_bat", (p) => giveSatanItem(p, DEAD_BAT)),
    give("Dark Pact", "Become Satanist", "textures/items/qol_dark_pact", (p) => giveSatanItem(p, DARK_PACT)),
    give("Ant Items", "Pheromone, larvae & cells", "textures/items/qol_pheromone", (p) => { giveAntItems(p); }),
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
  return page("World & Cheats", "Worlds, spawns, items, events, faith & diag", ICON("cheats"), [
    buildWorldsPage(),
    buildEcosystemPage(),
    buildSpawnPage(),
    ITEMS_PAGE,
    BOSS_KIT,
    TRIGGERS_PAGE,
    DAILY_FORM,
    FAITH_PAGE,
    action("Pack Diagnostics", "Card, Log, HUD, Spawns & Zoo", ICON("diag"), (player, cfg, stay) => openPackDiagAction(player, stay)),
    SOON_PAGE,
  ], "§7World rules, sandbox tools & diagnostics.", true, { tabs: hubTabs("world"), dock: fixedDock(true) });
}

// ---- Tab 1: Play (what you switch while playing, each with its state on the card)
function buildRoot() {
  const fams = groupedMobs(ZOO.mobs);
  const totalMobs = fams.reduce((n, f) => n + f.items.length, 0);
  return page(
    "Hortomans Idiotic Pack",
    "",
    ICON("map"),
    [
      action((cfg) => `Night Vision ${badge(cfg.nightVision)}`, "See in the dark", ICON("night_vision"), toggleNightVision),
      action((cfg) => `Health Bars ${badge(cfg.mobHp)}`, (cfg) => (cfg.mobHp ? `§b${MOB_HP[cfg.mobHp]}` : "Of the mob you look at"), ICON("hp"), (player, cfg) => { cfg.mobHp = ((cfg.mobHp ?? 0) + 1) % 3; saveCfg(player); }),
      switchCard("Auto Tool", "autoTool", "The best one of your hotbar", ICON("tools")),
      switchCard("Refill", "autoRefill", "Blocks, food, tools, armor", ICON("inventory")),
      switchCard("Trees", "treeCap", "One cut fells it whole (axe)", ICON("harvest")),
      switchCard("Veins", "veinMiner", "One block takes the vein (pickaxe)", ICON("items")),
      switchCard("Area Tools", "fillMode", "Crouch-mark 2 corners", ICON("fill")),
      switchCard("Crossbow Swap", "autoCrossbow", "To a loaded one", ICON("weapons")),
      switchCard("Low Gear Warning", "durabilityWarn", "Before something breaks", ICON("durability")),
      action("Waypoints", (cfg, player) => waypointsLine(player), ICON("waypoint"), (player, cfg, back) => { openWaypoints(player, back, () => leaveMenuMode(player.id)); return "async"; }),
      action("Creaturepedia", "Kings & Field Guide", "textures/items/qol_tome", (player) => {
        let wentBack = false;
        openCreaturepedia(player, {
          onBack: () => { wentBack = true; open(player, buildRoot(), []); },
        }).catch((e) => warnOnce("tome-root", e)).finally(() => { if (!wentBack) leaveMenuMode(player.id); });
        return "async";
      }),
      TOOL_DETAILS_FORM,
    ],
    (cfg, player) =>
      `§f§lMinimap:§r ${mapStatusText(cfg, player)}  §7·  §f§lZoo:§r ${zooStatusText(player)}\n` +
      `§f§lSpawns [World]:§r ${spawnStatusText()}  §7·  ${totalMobs} mobs (${fams.length} fam)  ·  /qol:menu`,
    true,
    { tabs: hubTabs("play"), dock: fixedDock(true) },
  );
}

// ---- Engine
function buildForm(title, fields, cfg, submit = "Save", player) {
  const f = new ModalFormData().title(title);
  const activeFields = [];
  for (const fd of fields) {
    if (fd.t === "header") { if (typeof f.header === "function") f.header(fd.l); continue; }
    if (fd.t === "label") { if (typeof f.label === "function") f.label(fd.l); continue; }
    if (fd.t === "divider") { if (typeof f.divider === "function") f.divider(); continue; }
    if (fd.t === "toggle") f.toggle(fd.l, { defaultValue: !!current(fd, cfg, player) });
    else if (fd.t === "choice") f.dropdown(fd.l, fd.opts, { defaultValueIndex: Math.min(fd.opts.length - 1, Math.max(0, Number(current(fd, cfg, player)) || 0)) });
    else f.slider(fd.l, fd.min, fd.max, { valueStep: fd.step, defaultValue: current(fd, cfg, player) });
    activeFields.push(fd);
  }
  try { f.submitButton(submit); } catch {}
  return { form: f, activeFields };
}

function applyValues(fields, cfg, values, player) {
  const vals = (values ?? []).filter((v) => v !== undefined);
  for (let i = 0; i < fields.length && i < vals.length; i++) {
    const fd = fields[i];
    const v = vals[i];
    if (fd.get && fd.get(cfg, player) === v) continue;
    if (fd.set) fd.set(cfg, v);
    else {
      cfg[fd.k] = v;
    }
  }
}

function present(player, f, onResult, keepOpenOnClose = false) {
  enterMenuMode(player.id);
  showForm(player, f, (res) => {
    if (!keepOpenOnClose && res.canceled) leaveMenuMode(player.id);
    onResult(res);
  }, (e) => {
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
  const stay = () => open(player, node, parents);
  if (node.kind === "page") {
    const hasDock = Array.isArray(node.dock) && node.dock.length > 0;
    const hasTabs = Array.isArray(node.tabs) && node.tabs.length > 0;
    const addGridBack = parents.length > 0 && !hasDock;
    const items = node.items.filter((it) => !it.when || it.when(cfg, player));
    const primaryCount = items.length + (addGridBack ? 1 : 0);
    const useCodex = !!node.codex && items.length >= 1 && items.length <= 32;
    const useGrid = !useCodex && !!node.grid && primaryCount >= 2 && primaryCount <= 12;
    const codexRows = useCodex ? Math.max(2, Math.min(8, Math.ceil(primaryCount / 4))) : 0;
    const gridRows = useGrid ? Math.max(2, Math.min(6, Math.ceil(primaryCount / 2))) : 0;
    const formTitle = useCodex ? `§q§m${codexRows}§r${node.title}` : useGrid ? `§q§${gridRows}§r${node.title}` : node.title;
    const f = new ActionFormData().title(formTitle);
    const bodyText = text(node.body, cfg, player);
    if (bodyText && typeof f.body === "function") f.body(bodyText);
    const handlers = [];
    // server_form.json keeps only the cards whose prefix matches a column: §w§8§r/§w§9§r in the 2-column grid, §c0..§c3 in the Codex.
    const column = () => {
      const i = handlers.length;
      if (useCodex) return `§c${i % 4}§r`;
      if (useGrid) return i % 2 ? "§w§9§r" : "§w§8§r";
      return "";
    };
    for (const it of items) {
      const t = text(it.title, cfg, player);
      const s = text(it.sub, cfg, player);
      const ic = text(it.icon, cfg, player);
      const label = column() + (useCodex ? `§f§l${t}` : (s ? `§f§l${t}§r\n§7${s}` : `§f§l${t}`));
      if (ic) f.button(label, ic);
      else f.button(label);
      handlers.push({ kind: "item", item: it });
    }
    if (addGridBack) {
      f.button(`${column()}§f§lBack`, ICON("back"));
      handlers.push({ kind: "back" });
    }
    if ((useGrid || useCodex) && hasTabs) {
      for (const tb of node.tabs) {
        const label = `${tb.active ? "§T" : "§t"}${tb.label}`;
        if (tb.icon) f.button(label, tb.icon);
        else f.button(label);
        handlers.push({ kind: "run", run: tb.run });
      }
    }
    if ((useGrid || useCodex) && hasDock) {
      for (const dk of node.dock) {
        const dkLabel = text(dk.label, cfg, player);
        if (dk.icon) f.button(`§d${dkLabel}`, dk.icon);
        else f.button(`§d${dkLabel}`);
        handlers.push(dk.isBack ? { kind: "back" } : { kind: "run", run: dk.run });
      }
    }
    present(player, f, (res) => {
      if (res.canceled) { leaveMenuMode(player.id); return; }
      const h = handlers[res.selection];
      if (!h || h.kind === "back") { back(); return; }
      if (h.kind === "item") { open(player, h.item, [...parents, node]); return; }
      let r;
      try { r = h.run(player, cfg, stay); } catch (e) { warnOnce("menu-dock", e); }
      if (r === "close") { leaveMenuMode(player.id); return; }
      if (r === "async") return;
      system.runTimeout(stay, 1);
    });
  } else if (node.kind === "form") {
    const { form: f, activeFields } = buildForm(node.title, node.fields, cfg, node.submit, player);
    present(player, f, (res) => {
      if (res.canceled) { system.runTimeout(back, 1); return; }
      const wasNight = cfg.nightVision;
      applyValues(activeFields, cfg, res.formValues ?? [], player);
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
    }, true);
  } else {
    let r;
    try { r = node.run(player, cfg, back); } catch (e) { warnOnce("menu-action", e); }
    if (r === "close") { leaveMenuMode(player.id); return; }
    if (r === "async") return;
    system.runTimeout(back, 1);
  }
}

export function openMenu(player) { open(player, buildRoot(), []); }
export function openMapMenu(player) { open(player, MAP_PAGE, []); }
export function openZooMenu(player, alone = false) { open(player, buildZooPage(), alone ? [] : [buildCheatsPage()]); }
export function openDiagMenu(player) {
  enterMenuMode(player.id);
  showPackDiagnostics(player, () => leaveMenuMode(player.id), (p, done) => runZooProbe(p, done), () => leaveMenuMode(player.id));
}
export function openTomeMenu(player) {
  enterMenuMode(player.id);
  openCreaturepedia(player).catch((e) => {
    warnOnce("tome-menu", e);
  }).finally(() => leaveMenuMode(player.id));
}

// Four wheels with the same order in all of them: NW is always the whole page of the subject, the hub always one step out,
// the grid in the middle the quick things, and no place is ever empty. The second line tells the state, in the same colours as the pages:
// green ON (and the key lit), red OFF, blue the choice you are on, grey only a word of help.
export function openQuickWheel(player) {
  const lit = (word, on, off = "OFF") => `${word}\n${on ? "§aON" : `§c${off}`}`, pick = (word, value) => `${word}\n§b${value}`;
  const flip = (slot, word, key, icon) => (p) => ({ slot, label: lit(word, getCfg(p)[key]), icon, run: (pl) => { const c = getCfg(pl); c[key] = !c[key]; saveCfg(pl); return "stay"; } });
  const mapSwitch = (p) => ({ slot: 6, label: lit("Minimap", getCfg(p).minimap), icon: ICON("preset_minimal"), run: (pl) => { toggleMinimap(pl, getCfg(pl)); return "stay"; } });
  const toPage = (page, parents = () => []) => (pl) => { open(pl, page(), parents()); return "async"; };
  const fullMap = (slot) => (p) => ({ slot, label: getCfg(p).giantMap || getCfg(p).giantLayer != null ? "Close Map" : "Full Map", icon: ICON("map"), run: (pl) => toggleGiant(pl, getCfg(pl)) });
  const whole = (page, parents) => ({ slot: 5, label: "More\n§7Whole page", icon: ICON("options"), run: toPage(page, parents) });

  const mapWheelSpec = (p) => {
    const c = getCfg(p);
    const dimId = p.dimension?.id ?? "", cave = inCaveView(c, p), plan = inPlan(c, p);
    const chosen = surfaceEngineByIndex(c.mapProjection);
    const live = resolveSurfaceEngine(c, dimId);
    const nextEng = surfaceEngineByIndex(nextSurfaceEngineIndex(c.mapProjection));
    const reason = surfaceFallbackReason(c, dimId);
    const fb = fallbackNote(c, p);
    const view = c.minimap ? c.mapView ?? 0 : -1, corner = c.mapCorner ?? 1;
    const card = (name, on, line) => `${name}${on ? " §aON" : ""}\n§7${line}`;
    const now = plan ? "Dungeon Map" : cave ? "Cave View" : "Surface";
    const renderSub = !c.minimap ? `§7Next: ${nextEng.short}`
      : view === 2 || (view === 0 && (cave || plan)) ? "§7For Surface"
      : reason === "nether" ? `§eNether: ${live.short}`
      : reason === "zoom" ? `§eZoom: ${live.short}`
      : `§7Next: ${nextEng.short}`;
    const center = view === -1 ? `§cMinimap OFF §7· Render: §b${chosen.short}`
      : view === 2 ? `§7Cave View · Surface render: §b${chosen.short}`
      : view === 0 && (cave || plan) ? `§7Auto (${now}) · Surface: §b${chosen.short}`
      : fb ? `§7${view === 0 ? "Auto" : "Surface"} · §b${chosen.short} §e(${fb}) §7· ${zoomName(c)}`
      : `§7${view === 0 ? "Auto" : "Surface"} · §b${chosen.short} §7· ${zoomName(c)}`;
    return {
      title: "Map Options",
      center,
      slots: [
        {
          slot: 0,
          label: card("Auto", view === 0, view === 0 ? `Now: ${now}` : "Picks by itself"),
          icon: ICON("view_auto"),
          run: (pl) => { MAP_PRESETS[0].apply(getCfg(pl)); saveCfg(pl); return "stay"; },
        },
        {
          slot: 1,
          label: card("Surface", view === 1, view === 1 ? "Always top view" : "Always"),
          icon: ICON("view_surface"),
          run: (pl) => {
            const mc = getCfg(pl);
            mc.minimap = true;
            mc.mapView = 1;
            saveCfg(pl);
            return "stay";
          },
        },
        {
          slot: 2,
          label: card("Cave View", view === 2, view === 2 ? "At your height" : "Always"),
          icon: ICON("view_scanner"),
          run: (pl) => {
            const mc = getCfg(pl);
            mc.minimap = true; mc.mapView = 2;
            saveCfg(pl);
            return "stay";
          },
        },
        {
          slot: 3,
          label: `Render: §b${chosen.short}\n${renderSub}`,
          icon: ICON("map"),
          run: (pl) => {
            const mc = getCfg(pl);
            mc.mapProjection = nextSurfaceEngineIndex(mc.mapProjection);
            mc.mapSharp = null;
            saveCfg(pl);
            return "stay";
          },
        },
        { slot: 4, label: "Legend\n§7Colours & signs", icon: ICON("legend"), run: (pl) => { openCaveLegend(pl, () => openQuickWheel(pl)); return "async"; } },
        whole(() => MAP_PAGE),
        mapSwitch(p),
        cave   // the Cave View has one zoom: the key does something else there
          ? { slot: 7, label: pick("Size", SIZE_SHORT[c.mapSize ?? 0] ?? SIZE_SHORT[0]), icon: ICON("density"), run: (pl) => { const mc = getCfg(pl); mc.mapSize = ((mc.mapSize ?? 0) + 1) % MINI.length; saveCfg(pl); return "stay"; } }
          : { slot: 7, label: pick("Zoom", zoomName(c)), icon: ICON("zoom"), run: (pl) => { cycleMapZoom(pl); return "stay"; } },
        { slot: 8, label: pick("Shape", SHAPE_SHORT[c.mapShape ?? 0] ?? "Round"), icon: ICON(SHAPE_ICON[c.mapShape ?? 0] ?? "shape_round"), run: (pl) => { const mc = getCfg(pl); mc.mapShape = ((mc.mapShape ?? 0) + 1) % 3; saveCfg(pl); return "stay"; } },
        {
          slot: 9,
          label: pick("Corner", CORNER_NAMES[corner] ?? CORNER_NAMES[1]),
          icon: ICON(CORNER_ICON[corner] ?? CORNER_ICON[1]),
          run: (pl) => {
            const mc = getCfg(pl);
            mc.minimap = true;
            mc.mapCorner = NEXT_CORNER[mc.mapCorner ?? 1] ?? 1;
            saveCfg(pl);
            return "stay";
          },
        },
      ],
    };
  };

  const gearWheelSpec = (p) => {
    const c = getCfg(p), wp = getWaypoint(p);
    return {
      title: "Gear & Tools",
      center: wp ? `§7To §e${wp.name}§7: §b${wp.x}, ${wp.z}` : "§7Lit = it works for you now. Tap to switch",
      slots: [
        { slot: 0, label: "Dump Chests\n§7Into those near", icon: ICON("dump_chests"), run: dumpQuick },
        { slot: 1, label: c.mobHp ? pick("Health bars", c.mobHp === 2 ? "Bar + tags" : "Bar") : lit("Health bars", false), icon: ICON("hp"), run: (pl) => { const mc = getCfg(pl); mc.mobHp = ((mc.mobHp ?? 0) + 1) % 3; saveCfg(pl); return "stay"; } },
        flip(2, "Area tools", "fillMode", ICON("fill"))(p),
        wantsItem(p)
          ? { slot: 3, label: "Pin Menu\n§7To slot 9", icon: ICON("shortcuts"), run: (pl) => { pinMenuItem(pl); return "stay"; } }
          : { slot: 3, label: "Controls\n§7& HUD", icon: ICON("controls"), run: toPage(() => CONTROLS_FORM, () => [buildSettingsPage()]) },
        { slot: 4, label: pick("Presets", PROFILE_LABEL[c.profile] ?? "Custom"), icon: ICON("presets"), run: toPage(buildPresetsPage, () => [buildSettingsPage()]) },
        { ...whole(() => TOOL_DETAILS_FORM, () => [buildRoot()]), label: "More\n§7Limits, crops" },
        flip(6, "Auto tool", "autoTool", ICON("tools"))(p),
        flip(7, "Refill", "autoRefill", ICON("inventory"))(p),
        flip(8, "Trees", "treeCap", ICON("harvest"))(p),
        flip(9, "Veins", "veinMiner", ICON("items"))(p),
      ],
    };
  };

  // A page out of the wheel whose Back comes back to this wheel.
  const outTo = (show) => (pl, again) => { system.runTimeout(() => show(pl, () => { enterMenuMode(pl.id); again(); }), 1); return "close"; };
  const ZOO_KEYS = { museum: 0, active: 1, archive: 2, zoo: 3, games: 4, hall: 6 };
  // The doors of Zoo Map (zoo_isles.js), and in the middle the houses of the museum, one page nearer. Every key stays in its place; only the Test Hall gives way to the way back while there is one, and is then on the whole page.
  const zooWheelSpec = (p) => {
    const here = doorOf(p), back = wayBack(p);
    return {
      title: "Zoo Map",
      center: `§7You are here: §b${hereIs(p)}`,
      slots: [
        ...doors().filter((d) => !(back && d.key === "hall")).map((d) => ({ slot: ZOO_KEYS[d.key], label: d.key === here ? `§a${d.title}\nyou are here` : `${d.title}\n§7${d.short}`, icon: ICON(d.icon), run: outTo((pl, again) => (d.key === "museum" ? openSquare(pl, again) : openDoor(pl, d, again))) })),
        { slot: 5, label: "More\n§7All places", icon: ICON("zoo_map"), run: outTo(openGuide) },
        ...(back ? [{ slot: 6, label: "Way Back\n§7Last place", icon: ICON("waypoint"), run: () => { back(); return "close"; } }] : []),
        ...houseDoors().map((h, i) => ({ slot: 7 + i, label: h.title.includes(" and ") ? h.title.replace(" and ", "\n§7& ") : `${h.title}\n§7${h.scenes} scenes`, icon: h.icon.includes("/") ? h.icon : ICON(h.icon), run: outTo(h.open) })),
      ],
    };
  };
  const zooMap = (slot) => ({ slot, label: "Zoo Map\n§7Museum, Pantheon", icon: ICON("zoo_map"), subWheel: zooWheelSpec });
  const mapUpFront = (p) => isZoo(p.dimension?.id) && !ridden(p) && !gunInHand(p);      // then the zoo's map is a key of the first wheel, else of World & Cheats
  const worldsWheelSpec = (p) => {
    const inZoo = isZoo(p.dimension?.id), onMars = p.dimension?.id === "qol:mars";
    const world = () => [buildCheatsPage(), buildWorldsPage()], cheats = () => [buildCheatsPage()];
    const mars = (run) => (pl) => { try { run(pl); } catch (e) { warnOnce("mars-wheel", e); } return "close"; };
    return {
      title: "World & Cheats",
      center: `§7Zoo: ${zooStatusText(p)}`,
      slots: [
        inZoo ? { slot: 0, label: "Leave Zoo", icon: ICON("back"), run: leaveZoo } : { slot: 0, label: "Go to Zoo", icon: ICON("zoo"), run: (pl) => goZoo(pl) },
        mayTravel(p) && !mapUpFront(p) ? zooMap(1) : { slot: 1, label: "Bosses\n§7Tests", icon: "textures/items/qol_humbaba_eye", run: toPage(() => BOSSES_PAGE, world) },
        onMars ? { slot: 2, label: "Come Home\n§7From Mars", icon: ICON("back"), run: mars(marsLeave) } : { slot: 2, label: "Go to Mars", icon: ICON("mars"), run: mars(marsEnter) },
        { slot: 3, label: "Babel Menu", icon: ICON("babel"), run: toPage(() => BABEL_PAGE, world) },
        { slot: 4, label: "Anthills", icon: "textures/items/qol_pheromone", run: toPage(() => ANTHILLS_PAGE, world) },
        whole(buildCheatsPage),
        { slot: 6, label: "Spawn\n§7Mobs", icon: ICON("mobs"), run: toPage(buildSpawnPage, cheats) },
        { slot: 7, label: "Events\n§7Start one", icon: ICON("events"), run: toPage(() => TRIGGERS_PAGE, cheats) },
        { slot: 8, label: "Items\n§7Give", icon: ICON("items"), run: toPage(() => ITEMS_PAGE, cheats) },
        { slot: 9, label: "Religion\n§7Change", icon: ICON("religion"), run: toPage(() => FAITH_PAGE, cheats) },
      ],
    };
  };

  const rootWheelSpec = (p) => {
    const cfg = getCfg(p);
    const loc = p.location ?? { x: 0, y: 64, z: 0 };
    return {
      title: "Quick Wheel",
      center: `§7${Math.floor(loc.x)}, ${Math.floor(loc.y)}, ${Math.floor(loc.z)}  ${cfg.minimap ? `§b${liveMapLine(cfg, p)}` : mapModeLine(cfg)}`,
      slots: [
        { slot: 0, label: "World & Cheats", icon: ICON("zoo"), subWheel: worldsWheelSpec },
        { slot: 1, label: "Map Options", icon: ICON("view_surface"), subWheel: mapWheelSpec },
        fullMap(2)(p),
        ridden(p)
          ? { slot: 3, label: "Your Mount", icon: "textures/ui/qol_sign_mount", run: (pl) => { openRiddenWheel(pl, true); return "async"; } }
          : gunInHand(p) ? { slot: 3, label: lit("Bayonet", !!bayonet(p)), icon: ICON("tools"), run: (pl) => { fitBayonet(pl); return "async"; } }
          : mapUpFront(p) ? zooMap(3)
          : { slot: 3, label: "Creaturepedia", icon: "textures/items/qol_tome", run: (pl) => { openTomeMenu(pl); return "async"; } },
        { slot: 4, label: "Gear & Tools", icon: ICON("tools"), subWheel: gearWheelSpec },
        { slot: 5, label: "Full Menu", icon: ICON("options"), run: (pl) => { openMenu(pl); return "async"; } },
        mapSwitch(p),
        { slot: 7, label: lit("Night", cfg.nightVision), icon: ICON("night_vision"), run: (pl) => { toggleNightVision(pl, getCfg(pl)); return "stay"; } },
        { slot: 8, label: lit("Waypoint", !!getWaypoint(p), "Not set"), icon: ICON("waypoint"), run: (pl) => { toggleWaypoint(pl); return "stay"; } },
        { slot: 9, label: "Sort\n§7Bag", icon: ICON("sort_inv"), run: sortQuick },
      ],
    };
  };

  openWheelStack(player, rootWheelSpec, {
    onOpen: () => enterMenuMode(player.id),
    onClose: () => leaveMenuMode(player.id),
  });
}

// Every HUD button presses one hotbar key (see hud_buttons.js); the hand goes back to the slot it came from.
// Full Map open: slot 9 closes it. Closed: the plain button needs slot 9 empty or with the Pack Menu in it.
const lastPress = new Map();
const lastCompassClose = new Map();
setGunState(gunInHand);
setMountTest((m) => !!MOUNTS[m.typeId] && !!m.getComponent("minecraft:is_tamed"));

export function openRiddenWheel(player, fromWheel = false) {
  const m = ridden(player);
  if (!m) { openQuickWheel(player); return; }
  openMountWheel(player, m, { MOUNTS, spotFor, setWaypoint, onOpen: () => enterMenuMode(player.id), onClose: () => leaveMenuMode(player.id), ...(fromWheel ? { path: ["Quick Wheel"], onBack: () => openQuickWheel(player) } : {}) });
}

export function handleHotbarSlotSelect(ev) {
  try {
    const player = ev?.player;
    if (!player) return false;
    const now = system.currentTick ?? 0;
    // Nobody can choose a slot behind a form: a menu that still counts as open long after the last press was lost.
    if (isMenuOpen(player.id) && now - (lastPress.get(player.id) ?? -999) >= 40) leaveMenuMode(player.id);
    const press = readPress(player, ev.previousSlotSelected, ev.newSlotSelected, ev.itemStack);
    if (!press) return false;
    const cfg = getCfg(player);
    const giantOpen = cfg.giantMap || cfg.giantLayer != null;
    if (press.button === "nine" && !giantOpen) {
      if (cfg.hudButton === false) return false;
      if (ev.itemStack && ev.itemStack.typeId !== MENU_ITEM) return false;
    }
    try { player.selectedSlotIndex = Number.isInteger(press.from) && press.from >= 0 && press.from < MENU_SLOT ? press.from : 0; } catch {}
    if (["me", "zoom", "hide", "show", "pin", "open"].includes(press.button)) {
      if (now - (lastPress.get(player.id) ?? -20) < 3) return true;
      lastPress.set(player.id, now);
      if (press.button === "me") panHome(player.id);
      else if (press.button === "zoom") cycleMapZoom(player);
      else if (press.button === "open") whenStill(player, () => { const c = getCfg(player); if (c.minimap && !isMenuOpen(player.id) && !c.giantMap && c.giantLayer == null) toggleGiant(player, c); });
      else if (press.button === "pin") { pinOnMap(player); mapDue(player.id); }
      else toggleMinimap(player, cfg);
      return true;
    }
    if (giantOpen && press.button !== "map") {
      lastPress.set(player.id, now);
      closeGiant(player);
      try { player.onScreenDisplay.setActionBar("§7Full Map closed"); } catch {}
      return true;
    }
    if (now - (lastPress.get(player.id) ?? -20) < 3) return false;
    lastPress.set(player.id, now);
    if (press.button === "gun") pressAbility(player);
    else if (press.button === "map") openMapMenu(player);
    else openQuickWheel(player);
    return true;
  } catch (e) {
    warnOnce("hud-slot9-btn", e);
    return false;
  }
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
          ["qol:wheel", "Open the Quick Wheel", openQuickWheel],
          ["qol:map", "Open Minimap Quick-Menu", openMapMenu],
          ["qol:zoo", "Open the zoo's page", openZooMenu],
          ["qol:diag", "Open Pack Diagnostics JSON", openDiagMenu],
          ["qol:tome", "Open Creaturepedia & King Fichas", openTomeMenu],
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
  initMenuItem();

  world.afterEvents.itemUse.subscribe((e) => {
    try {
      const id = e.itemStack?.typeId;
      const player = e.source;
      if (!player) return;
      if (id === MENU_ITEM) {
        if (player.isSneaking) openMenu(player);
        else openQuickWheel(player);
      } else if (id === "minecraft:compass") {
        const cfg = getCfg(player);
        const now = system.currentTick ?? 0;
        if (cfg.giantMap || cfg.giantLayer != null) {
          closeGiant(player);
          lastCompassClose.set(player.id, now);
          try { player.onScreenDisplay.setActionBar("§7Full Map closed"); } catch {}
        } else if (now - (lastCompassClose.get(player.id) ?? -20) >= 10) {
          toggleMinimap(player, cfg);
        }
      }
    } catch (err) { warnOnce("use", err); }
  });

  world.afterEvents.entityHurt?.subscribe?.((e) => {
    try {
      const hurt = e?.hurtEntity;
      if (hurt?.typeId !== "minecraft:player") return;
      if (getCfg(hurt).giantMap) {
        panForget(hurt.id);                                // under attack the view stays where it is: no turn of ours
        closeGiant(hurt);
        try { hurt.onScreenDisplay.setActionBar("§7Full Map closed (combat)"); } catch {}
      }
    } catch (err) { warnOnce("giant-hurt-close", err); }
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
    else if (e.id === "qol:tome") openTomeMenu(e.sourceEntity);
  });
}
