// Per-player settings, stored as a JSON string in a player dynamic property.
import { SURFACE_ENGINES } from "./map_engines.js";
import { zoomLevel } from "./map_zoom.js";

const DEFAULTS = {
  // Harvesting
  treeCap: true,
  leafDecay: true,
  replant: true,
  veinMiner: true,
  sneakToActivate: false, // safety gate: tree capitator / vein miner only while crouching (off by default since 1.8.0)
  dropsToPlayer: true,
  maxBlocks: 128,
  // Combat info
  mobHp: 2,           // 0 off, 1 HP bar, 2 HP bar + animal tags (Milk / Shear / Breed). Replaces hpHud / hpOverhead / hpAnimalInfo (1.8.10)
  // Minimap
  minimap: true,
  mapCorner: 1, // 0 top-left, 1 top-right (open corner on Android), 2 bottom-left, 3 bottom-right
  mapView: 0,   // 0 auto (sonar underground, overworld map outside), 1 overworld map, 2 sonar
  mapShape: 0,  // 0 circle (Round), 1 hex (Hexagon), 2 square (Square)
  mapFrameStyle: 0, // 0 Clean White HUD, 1 Iron & Brass, 2 Tactical Cyan, 3 Borderless
  mapStickers: true,  // places, players and bosses as stickers over the land (map_signs.js); false = as points of the map, as before
  mapSignsOff: {},    // kinds of sign he does not want, kind -> true; home and death have their own settings below
  mapEdgeTrack: true, // clamp off-screen players & nearby threats/bosses onto the rim
  mapCompass: true,   // animated 16-dir pixel-art brass pocket compass beside minimap
  mapSize: 0,   // minimap size: 0 Compact 37x37, 1 Medium 45x45, 2 Large 55x55 (index into MINI in map.js)
  mapProjection: 0, // 0 2.5D Diorama (default baseline), 1 Rei 2D Fast, 2 2.5D HD (cast shadows & crisp detail)
  mapSharp: null, // legacy sharp-land flag; normalized into mapProjection (2 = 2.5D HD) so no 4th confusing mode exists
  mapZoom: 1,   // 1 Close .. 5 Far, see map_zoom.js
  mapPointer: 2,      // player indicator: 0 none, 1 crosshair, 2 arrow, 3 arrow + edge aim
  mapEntityStyle: 1,  // 0 off, 1 archetype icons (2x2 bosses/megafauna on >=45x45), 2 clean dots
  mapContext: true,   // show mode badge, threat count, and closest marker distance under coords
  giantMap: false,    // the Huge HUD map (81x51) replaces the minimap until switched off
  giantLayer: null,   // giant map: null = automatic, a y number = that layer pinned, "surface" = overworld map pinned
  sonarPing: false,   // leaving the crouch view sends a sonar ping (layer-by-layer sweep)
  mapSlice: false,    // crouching switches the map to a side view (sagittal slice)
  mapTucked: false,   // he hid the map himself: a button stays to bring it back. Not for a screen kept bare by a preset
  mapQuick: true,     // zoom and hide as buttons on corners of the map, see hud_buttons.js
  mapTap: true,       // a tap on the minimap opens the Full Map, see hud_buttons.js
  mapDrag: true,      // dragging moves the Full Map, see map_pan.js
  mapCoords: true,    // coordinates line under the map
  mapSpawn: true,     // your current spawn point as a waypoint on the overworld map
  mapEntities: true,
  sonarHazards: true, // sonar slice covers floor/body/head/ceiling and flags lava, water and voids
  oreArrows: true,    // sonar ores are lighter above / darker below you
  // Misc
  cropHarvest: true,
  stalkHarvest: true, // left-click a cane / cactus / bamboo / kelp segment: harvest all but the base
  autoTool: true,     // switch to the best hotbar tool when you start mining a block
  schizo: true,       // 2.1.5 (crazyst): monsters that leave your view may vanish, flashbang when you look back, see schizo.js
  creeperLeap: true,  // Beta (2.1.4): creepers leap at a player above them, see creeper.js
  faith: true,        // Beta: religion system switch (2.1.8; stays on the Beta page until the user has tested it, then M11 moves it to crazyst), see faith.js and docs/RELIGION.md
  eventTimer: true, // 2.5.0: the "Next event m:ss" line under the idiot meter
  poopMeter: true,    // the line under it: over 60 a crouch lets go, at 100 it goes by itself (bowels.js)
  mobPoop: true,      // mobs near this player leave turds
  idiotMeter: true,   // the line under the map, see idiot.js
  eventOff: {},       // Beta: events switched off, id -> true (an off event never starts by itself; the menu can still trigger it)
  autoCrossbow: true, // after firing a crossbow, swap in another one from the bar / inventory
  autoRefill: true,   // refill the hotbar slot when a block stack, food or a tool runs out
  fillMode: true,     // crouch-place twice to mark a box, a third time to fill it gradually from the inventory
  fillMax: 256,       // most blocks one fill may place
  chestSneak: false,  // sneak + empty hand on a chest: organize it and dump the inventory into it
  deathCoords: true,
  deathTrail: true,   // after respawning, particles lead along the shortest walkable open path to the death spot (trail.js)
  durabilityWarn: true,
  idleHands: true,    // standing still for 8 s: gloved hands drink or smoke, see overlays.js
  thirdView: true,    // on a mount or in somebody's grip you see yourself from behind, see thirdview.js
  bossMusic: 0,       // Babel and Humbaba: 0 our own music (soundscape.js), 1 the four songs of the private music pack (radio.js), 2 none
  fallFace: true,     // a fall that should have hurt or killed and did not: a face for a moment
  nightVision: true,
  // Shortcuts
  gestures: true,
  hudButton: true,    // the menu button at the top of the screen, see hud_buttons.js
  rush: null,         // land is made in bursts while everybody stands still, see rush.js: null = not asked yet
  gunButtonAt: 0,     // where it stands: 0 right of the crosshair, 1 left of it, 2 at the top (hud_buttons.js)
  aimLift: 0,         // how far the guns shoot above the head the game tells us: util.js LIFT
  gunButton: true,    // the ability button while a gun is in the hand (T52)
  mapButton: true,    // the compass on a corner of the minimap opens the Map page
  menuItem: null,     // the Pack Menu item in the bag: null = not chosen (off on phones, on elsewhere)
  jadeHud: true,      // top-center Jade-style entity inspector pill (avoids actionbar clashes)
  petWheel: false,    // crouch + tap tamed mount opens 6-slot wheel (also opens with Pack Menu/Reins/Whistle)
  profile: "full",
};

DEFAULTS.allOn = true;
DEFAULTS.gesturesV2 = true;
const KEY = "qol:cfg";
const cache = new Map();

export function getCfg(player) {
  let c = cache.get(player.id);
  if (c) return c;
  c = { ...DEFAULTS };
  try {
    const raw = player.getDynamicProperty(KEY);
    if (typeof raw === "string") {
      const saved = JSON.parse(raw);
      // 1.8.10: the three mob-HP settings became one.
      if (saved.mobHp === undefined && ("hpHud" in saved || "hpOverhead" in saved)) {
        saved.mobHp = saved.hpHud === false && saved.hpOverhead === false ? 0 : saved.hpAnimalInfo === false ? 1 : 2;
      }
      if (saved.mapEntityStyle === undefined && saved.mapEntities === false) saved.mapEntityStyle = 0;
      Object.assign(c, saved);
      if (!saved.allOn) { c.faith = true; c.schizo = true; c.fillMode = true; c.eventOff = {}; }   // 2.20.0 (owner: "make everything on by default"), once; later choices are kept
      if (!saved.mapSignsOff && c.mapEntityStyle === 0) c.mapSignsOff = { player: true, boss: true, pet: true };   // he wanted no creatures on the map
      if (!saved.gesturesV2) c.gestures = true; // one-time migration from 2.66.0 gestures=false default
      // Legacy Sharp land opt-in from earlier prototype migrates once to 2.5D HD (2) only when user had explicitly enabled mapSharp on 2.5D (0).
      // Saved 0 (with mapSharp null/false) and saved 1 (Rei 2D) stay untouched; HD is never silently forced.
      if (saved.mapSharp === true && (saved.mapProjection === undefined || saved.mapProjection === 0)) c.mapProjection = 2;
    }
  } catch {}
  // 2.0.3: the single `events` switch became one switch per event (`eventOff`); an old `events: false` switches the jockeys off.
  if (c.events === false) c.eventOff = { ...c.eventOff, chicken_jockey: true };
  delete c.events;
  c.mapSignsOff = { ...c.mapSignsOff };
  c.eventOff = { ...c.eventOff }; // own copy: DEFAULTS.eventOff is shared by the shallow copy above
  for (const k of ["hpHud", "hpOverhead", "hpAnimalInfo", "autoToolReturn", "autoCombat", "autoAim"]) delete c[k]; // merged / removed in 1.8.10
  for (const k of ["climbAssist", "longJump", "dive"]) delete c[k]; // movement system was removed in 1.3.0
  delete c.zoom; // the 1:1 / 3:1 scale levels were replaced by the detail setting in 1.8.0 (which 1.9.9 replaced by mapSize)
  for (const k of ["detail", "giantSize"]) delete c[k]; // the 15/21/27 detail levels and the giant size choice were removed in 1.9.9 (minimap = Normal / Large, giant = Huge only)
  if (!(c.mapSize >= 0 && c.mapSize <= 2)) c.mapSize = 0;
  if (!(Number.isInteger(c.mapProjection) && c.mapProjection >= 0 && c.mapProjection < SURFACE_ENGINES.length)) c.mapProjection = 0;
  c.mapZoom = zoomLevel(c);
  if (!(c.mapShape >= 0 && c.mapShape <= 2)) c.mapShape = 0;
  if (!(c.mapFrameStyle >= 0 && c.mapFrameStyle <= 3)) c.mapFrameStyle = 0;
  if (typeof c.mapStickers !== "boolean") c.mapStickers = true;
  c.mapSharp = null;
  if (typeof c.mapEdgeTrack !== "boolean") c.mapEdgeTrack = true;
  if (typeof c.mapCompass !== "boolean") c.mapCompass = true;
  if (typeof c.mapTap !== "boolean") c.mapTap = true;
  if (typeof c.hudButton !== "boolean") c.hudButton = true;
  if (typeof c.mapButton !== "boolean") c.mapButton = true;
  if (!(c.gunButtonAt >= 0 && c.gunButtonAt <= 2)) c.gunButtonAt = 0;
  if (!(c.aimLift >= 0 && c.aimLift <= 4)) c.aimLift = 0;
  if (typeof c.poopMeter !== "boolean") c.poopMeter = true;
  if (typeof c.mobPoop !== "boolean") c.mobPoop = true;
  if (typeof c.gunButton !== "boolean") c.gunButton = true;
  if (typeof c.menuItem !== "boolean") c.menuItem = null;
  if (typeof c.rush !== "boolean") c.rush = null;
  if (typeof c.jadeHud !== "boolean") c.jadeHud = true;
  if (![0, 1, 2].includes(c.bossMusic)) c.bossMusic = 0;
  if (typeof c.petWheel !== "boolean") c.petWheel = false;
  if (!(c.mapEntityStyle >= 0 && c.mapEntityStyle <= 2)) c.mapEntityStyle = 1;
  c.mapEntities = c.mapEntityStyle !== 0;
  delete c.fsView; // the fullscreen map and its view slider were removed in 1.8.6
  cache.set(player.id, c);
  return c;
}

export function saveCfg(player) {
  const c = cache.get(player.id);
  if (!c) return;
  try { player.setDynamicProperty(KEY, JSON.stringify(c)); } catch {}
}

export function forgetCfg(id) { cache.delete(id); }

export function resetCfg(player) {
  const c = { ...DEFAULTS, eventOff: {}, mapSignsOff: {} };
  cache.set(player.id, c);
  try { player.setDynamicProperty(KEY, JSON.stringify(c)); } catch {}
  try { player.removeEffect?.("night_vision"); } catch {}
  return c;
}

export { getWaypoint, setWaypoint } from "./waypoints.js";
