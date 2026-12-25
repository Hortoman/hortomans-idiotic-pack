// Per-player settings, stored as a JSON string in a player dynamic property.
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
  mapCorner: 0, // 0 top-left, 1 top-right, 2 bottom-left, 3 bottom-right
  mapView: 0,   // 0 auto (sonar underground, overworld map outside), 1 overworld map, 2 sonar
  mapSize: 0,   // minimap size: 0 Normal 41x23, 1 Large 61x33 cells (index into MINI in map.js)
  mapPointer: 2,      // player indicator: 0 none, 1 simple dot, 2 close (two dots), 3 far (edge pointer)
  giantMap: false,    // the Huge HUD map (101x45) replaces the minimap until switched off (button in the map menu)
  giantLayer: null,   // giant map: null = automatic, a y number = that layer pinned, "surface" = overworld map pinned
  sonarPing: true,    // leaving the crouch view sends a sonar ping (layer-by-layer sweep)
  mapSlice: true,     // crouching switches the map to a side view (sagittal slice)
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
  idiotMeter: true,   // hidden Beta feature (no menu entry): stupidity meter, see idiot.js
  eventOff: {},       // Beta: events switched off, id -> true (an off event never starts by itself; the menu can still trigger it)
  autoCrossbow: true, // after firing a crossbow, swap in another one from the bar / inventory
  autoRefill: true,   // refill the hotbar slot when a block stack, food or a tool runs out
  fillMode: true,     // crouch-place twice to mark a box, a third time to fill it gradually from the inventory
  fillMax: 256,       // most blocks one fill may place
  chestSneak: false,  // sneak + empty hand on a chest: organize it and dump the inventory into it
  deathCoords: true,
  deathTrail: true,   // after respawning, particles lead along the shortest walkable open path to the death spot (trail.js)
  durabilityWarn: true,
  nightVision: true,
  // Shortcuts
  gestures: true,
};

DEFAULTS.allOn = true;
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
      Object.assign(c, saved);
      if (!saved.allOn) { c.faith = true; c.schizo = true; c.fillMode = true; c.eventOff = {}; }   // 2.20.0 (owner: "make everything on by default"), once; later choices are kept
    }
  } catch {}
  // 2.0.3: the single `events` switch became one switch per event (`eventOff`); an old `events: false` switches the jockeys off.
  if (c.events === false) c.eventOff = { ...c.eventOff, chicken_jockey: true };
  delete c.events;
  c.eventOff = { ...c.eventOff }; // own copy: DEFAULTS.eventOff is shared by the shallow copy above
  for (const k of ["hpHud", "hpOverhead", "hpAnimalInfo", "autoToolReturn", "autoCombat", "autoAim"]) delete c[k]; // merged / removed in 1.8.10
  for (const k of ["climbAssist", "longJump", "dive"]) delete c[k]; // movement system was removed in 1.3.0
  delete c.zoom; // the 1:1 / 3:1 scale levels were replaced by the detail setting in 1.8.0 (which 1.9.9 replaced by mapSize)
  for (const k of ["detail", "giantSize"]) delete c[k]; // the 15/21/27 detail levels and the giant size choice were removed in 1.9.9 (minimap = Normal / Large, giant = Huge only)
  if (!(c.mapSize >= 0 && c.mapSize <= 1)) c.mapSize = 0;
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
