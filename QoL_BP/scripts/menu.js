import { giveChain, SWORD, HILT } from "./chainsword.js";
import { world, system } from "@minecraft/server";
import { ModalFormData, ActionFormData } from "@minecraft/server-ui";
import { startEvent, EVENT_IDS, eventTitle, TEST_MOBS, spawnTestMob, eventShelved, eventNote, eventTimerLeft, eventTimerSkip } from "./events.js";
import { DAILY, DAILY_IDS, WORLD_DAILY_IDS, FAITH_EVENTS, WEEKDAYS, dailyAllowed, setDailyAllowed, triggerDaily, todayLine } from "./days.js";
import { CONCEPT_EVENTS, CONCEPT_MOBS } from "./concepts.js";
import { giveAntItems } from "./ants.js";
import { tellNearest, nestHere } from "./nests.js";
import { getCfg, saveCfg } from "./config.js";
import { MINI, POINTER_MODES, surfaceChance } from "./map.js";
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
import { zooEnter, zooLeave } from "./zoo.js";

// The menu is a tree of pages (1.9.0). A PAGE is a list of buttons (buttons sit at the top of the screen, which is
// where the user wanted the controls); each button says what is inside it. A FORM holds the settings of one feature
// and is short enough that its Submit button is on screen. An ACTION runs at once. Submitting a form saves it and
// returns to the page it came from; the X closes everything. Look down + sneak opens the top page, look up + sneak
// opens the Map page.
const CORNER_NAMES = ["Top left", "Top right", "Bottom left", "Bottom right"];
const MAX_BLOCKS = [16, 32, 64, 128, 256];
const FILL_MAX = [64, 128, 256, 512];
const VIEWS = ["Auto (sonar when covered, overworld map in the open)", "Overworld map", "Sonar"];
const MOB_HP = ["Off", "HP bar", "HP bar + animal tags (Milk / Shear / Breed)"];
const TREE_MODES = ["Off", "Fell the tree", "Fell + replant a sapling", "Fell + replant + clear the leaves"];

// ---- Settings (fields). A field with get/set is a "virtual" setting that maps onto stored keys.
const F = {
  autoTool: { k: "autoTool", t: "toggle", l: "§eAuto tool§r - the best hotbar tool when you start mining a block, the best sword / axe when you hit a mob, and back to the slot you were on when you stop (works in creative too)" },
  autoCrossbow: { k: "autoCrossbow", t: "toggle", l: "§eCrossbow swap§r - after you fire a crossbow, swap in another loaded one from your bar, then your inventory" },
  tree: { k: "_tree", t: "choice", l: "§2Tree capitator§r (axe)", opts: TREE_MODES,
    get: (c) => (!c.treeCap ? 0 : c.replant ? (c.leafDecay ? 3 : 2) : 1),
    set: (c, i) => { c.treeCap = i > 0; c.replant = i >= 2; c.leafDecay = i === 3; } },
  veinMiner: { k: "veinMiner", t: "toggle", l: "§6Vein miner§r - mine the whole ore vein with a pickaxe" },
  maxBlocks: { k: "maxBlocks", t: "choice", l: "Max blocks per tree / vein", opts: MAX_BLOCKS.map(String), get: (c) => Math.max(0, MAX_BLOCKS.indexOf(c.maxBlocks)), set: (c, i) => { c.maxBlocks = MAX_BLOCKS[i]; } },
  sneakToActivate: { k: "sneakToActivate", t: "toggle", l: "Only while sneaking" },
  dropsToPlayer: { k: "dropsToPlayer", t: "toggle", l: "Send tree, vein and stalk drops straight to me" },
  fillMode: { k: "fillMode", t: "toggle", l: "§dArea tools§r - crouch to mark a box with two corners, a third click confirms. Fill: place a block. Tunnel: break with any tool. Till: hoe. Plant: place a seed on farmland. Path: shovel. Strip: axe. Uses your blocks, seeds and tool durability; turn off for sneak-bridging" },
  fillMax: { k: "fillMax", t: "choice", l: "Max blocks per area job", opts: FILL_MAX.map(String), get: (c) => Math.max(0, FILL_MAX.indexOf(c.fillMax)), set: (c, i) => { c.fillMax = FILL_MAX[i]; } },
  cropHarvest: { k: "cropHarvest", t: "toggle", l: "§aCrops§r - right-click a ripe crop to harvest and replant it" },
  stalkHarvest: { k: "stalkHarvest", t: "toggle", l: "§aStalks§r - left-click cane / cactus / bamboo / kelp to harvest all but the base" },
  autoRefill: { k: "autoRefill", t: "toggle", l: "§eAuto refill§r - new stack when blocks, food or a tool run out, new armor piece when one breaks (food falls back to your largest good stack)" },
  chestSneak: { k: "chestSneak", t: "toggle", l: "Sneak + empty hand on a chest dumps the items it already holds into it instead of opening it" },
  mobHp: { k: "mobHp", t: "choice", l: "§cMob HP§r - bar above the mob you hit (or look at)", opts: MOB_HP },
  minimap: { k: "minimap", t: "toggle", l: "§bMinimap§r on" },
  mapView: { k: "mapView", t: "choice", l: "Map view", opts: VIEWS },
  mapSize: { k: "mapSize", t: "choice", l: "Minimap size in cells (same cell size either way). Pick the one that fits your screen", opts: MINI.map((m) => m.name) },
  mapCorner: { k: "mapCorner", t: "choice", l: "Position on screen", opts: CORNER_NAMES },
  mapSlice: { k: "mapSlice", t: "toggle", l: "Side view while you crouch (a vertical slice in front of you; uncrouch returns to your selected view)" },
  mapPointer: { k: "mapPointer", t: "choice", l: "Player indicator", opts: POINTER_MODES },
  mapCoords: { k: "mapCoords", t: "toggle", l: "Coordinates under the map" },
  mapSpawn: { k: "mapSpawn", t: "toggle", l: "Spawn point waypoint (overworld map)" },
  mapEntities: { k: "mapEntities", t: "toggle", l: "Mobs and players on the maps, drawn at their size (hostile red, animals yellow, players cyan)" },
  deathTrail: { k: "deathTrail", t: "toggle", l: "Death trail - after you respawn, particles lead along the shortest walkable path through open air (no digging) to where you died, until you reach it or one in-game day passes" },
  deathCoords: { k: "deathCoords", t: "toggle", l: "Death coordinates in chat + a death marker on the map (the marker disappears after one in-game day)" },
  sonarHazards: { k: "sonarHazards", t: "toggle", l: "Hazards - lava / water / voids in floor, body, head and ceiling" },
  oreArrows: { k: "oreArrows", t: "toggle", l: "Ore depth marks (sonar and side maps) - full block = in the 4 layers around you, upper half = above them, lower half = below them (off: every ore a full block)" },
  sonarPing: { k: "sonarPing", t: "toggle", l: "Sonar ping - uncrouching on the sonar sweeps single layers from the top down: a crouch up to 0.5 s pings the 25 layers around you, one of 0.5 to 2 s every layer to the bottom of the world (about a minute on the huge map; opening a menu stops that one), a longer crouch does not ping" },
  durabilityWarn: { k: "durabilityWarn", t: "toggle", l: "Low durability warning" },
  nightVision: { k: "nightVision", t: "toggle", l: "Night vision (fullbright)" },
  gestures: { k: "gestures", t: "toggle", l: "Look-and-sneak shortcuts (look down + sneak = this menu, look up + sneak = the Map page)" },
  idiotMeter: { k: "idiotMeter", t: "toggle", l: "Idiot meter" },
  eventTimer: { k: "eventTimer", t: "toggle", l: "Random event countdown under the idiot meter (top right)" },
  faith: { k: "faith", t: "toggle", l: "Religion system (BETA, untested: faiths, circumcision, the weekly religion days and their buffs and rules; off = everybody is a plain player)" },
  schizo: { k: "schizo", t: "toggle", l: "Schizophrenia: a monster that leaves your view for a moment may vanish, and the screen flashes white when you look back where it stood" },
  creeperLeap: { k: "creeperLeap", t: "toggle", l: "Creeper leap: a creeper that has you as its target and sees you above it jumps like a firework rocket and blows up at your height" },
};

const page = (title, sub, items) => ({ kind: "page", title, sub, items });
// `opts.submit` = Submit button text, `opts.then(player, cfg)` runs after saving ("close" closes the menus).
const form = (title, sub, fields, opts = {}) => ({ kind: "form", title, sub, fields, ...opts });
const action = (title, sub, run) => ({ kind: "action", title, sub, run });
// An unreleased event or mob: shown after the real options as a grayed line that does nothing (see concepts.js).
const soon = (name) => ({ kind: "soon", title: name, sub: "coming soon" });

// ---- Actions
// Opening ANY menu closes the giant map (and a pinned layer); it only comes back through this button or a layer scan.
function closeGiant(player) {
  const cfg = getCfg(player);
  if (cfg.giantMap || cfg.giantLayer != null) { cfg.giantMap = false; cfg.giantLayer = null; saveCfg(player); }
}

function openGiant(player, cfg) {
  cfg.giantMap = true;
  cfg.giantLayer = null; // the automatic view (sonar when covered, overworld map in the open)
  saveCfg(player);
  player.onScreenDisplay.setActionBar("§bHuge map on §7(it closes when you open any menu)");
  return "close"; // close the menus so the map is visible
}

// The side map is one text label, so a row of it cannot be tapped. Instead the form has a layer slider under the map; its
// Submit button turns that layer into a pinned giant scanner map (or the surface map when the layer is mostly open sky:
// more than 70% of the 21x21 columns around you have nothing solid above that height, i.e. the auto view would show the
// overworld map there). The X just closes the map.
function showSideMap(player, back) {
  const cfg = getCfg(player);
  let side;
  try { side = renderSide(player, cfg); } catch (e) { warnOnce("sidemap", e); side = "§cThe side map failed to draw."; }
  const [minY, maxY] = heightRange(player.dimension);
  const py = Math.floor(player.location.y);
  const f = new ModalFormData().title("Full side map");
  // This form version has no text element, so the map is the label of a one-option dropdown.
  f.dropdown(side, ["Full side profile (reopen to refresh)"], { defaultValueIndex: 0 });
  f.slider(`Layer to scan as the huge map (y). You are at y${py}; the map above runs from y${maxY - 1} (top) to y${minY} (bottom). Layers that are mostly open sky open the surface map`, minY, maxY - 1, { valueStep: 1, defaultValue: Math.min(maxY - 1, Math.max(minY, py)) });
  try { f.submitButton("Open layer scan"); } catch {}
  present(player, f, (res) => {
    if (res.canceled) return;
    const y = Number(res.formValues?.[1]);
    if (!Number.isFinite(y)) return;
    let chance = 0;
    try { chance = surfaceChance(player, y, minY); } catch (e) { warnOnce("surface-chance", e); }
    cfg.giantMap = true;
    cfg.giantLayer = chance > 0.7 ? "surface" : y;
    saveCfg(player);
    player.onScreenDisplay.setActionBar(cfg.giantLayer === "surface" ? `§bHuge surface map §7(y${y} is ${Math.round(chance * 100)}% open sky)` : `§bHuge layer scan y${y} §7(open any menu to close it)`);
  });
}

// ---- The tree
const MAP_PAGE = page("Map", "Minimap, huge map, markers, sonar, side map", [
  form("Minimap", "View, size, corner, pointer, coordinates", [F.minimap, F.mapView, F.mapSize, F.mapCorner, F.mapSlice, F.mapPointer, F.mapCoords]),
  action("Huge map", "101x45 cells; closes when you open a menu", openGiant),
  action("Full side map", "Whole world height, 21 wide; scan a layer as the huge map", (player, cfg, back) => { showSideMap(player, back); return "async"; }),
  form("Markers & mobs", "Spawn point, mobs, death marker and trail", [F.mapSpawn, F.mapEntities, F.deathCoords, F.deathTrail]),
  form("Sonar", "Hazards, ore depth marks, ping", [F.sonarHazards, F.oreArrows, F.sonarPing]),
]);

// Spawning or triggering closes the menus so you can see it.
const spawnAction = (m) => action(m.title, m.sub, (player) => { try { spawnTestMob(player, m.id); } catch (e) { warnOnce("mob-spawn", e); } return "close"; });

// 2.12.0 (owner 2026-12-23: the main menu is split "between options (with all feature toggles listed by our current menu types) and cheats (where all our debug
// switches are that trigger events, religion changed and mob spawns)"). OPTIONS holds switches and settings, CHEATS holds everything that only exists to try things.
const RANDOM_IDS = EVENT_IDS.filter((id) => !eventShelved(id));
const allowField = (id) => ({ k: "_ev_" + id, t: "toggle", l: `§e${eventTitle(id)}§r may start by itself`, get: (c) => !c.eventOff?.[id], set: (c, on) => { c.eventOff = { ...c.eventOff, [id]: !on }; } });
const dayField = (id) => ({ k: "_day_" + id, t: "toggle", l: `§e${DAILY[id].title}§r (${WEEKDAYS[DAILY[id].weekday]}s, for the whole world): ${DAILY[id].note}`, get: () => dailyAllowed(id), set: (c, on) => { setDailyAllowed(id, on); } });
const info = (title, sub) => action(title, sub, () => {});   // a line to read; tapping it changes nothing

const FAITH_DAY_NOTES = {
  holy_sunday: "Regeneration I; striking a player or villager loses it. Communion = bonus",
  science_day: "Haste I",
  jumuah: "Speed I + Saturation; eating is punished. Mecca = bonus",
  sabbath: "Resistance I + Saturation; work costs an idiot point. Kippa = bonus",
  black_sabbath: "Night Vision + Strength I; no beds",
};
const EVENTS_OPTIONS = page("Events", "Which events may happen", [
  form("Random events", "Switch each one on or off", RANDOM_IDS.map(allowField)),
  form("Daily events", "Monday, Tuesday and Thursday", WORLD_DAILY_IDS.map(dayField)),
  info((cfg, player) => { const t = eventTimerLeft(player?.id); return t < 0 ? "Next random event: counting starts soon" : `Next random event in ${Math.floor(t / 1200)}m ${Math.floor((t % 1200) / 20)}s`; }, "One timer, 10-20 minutes, flashes a warning"),
  info(() => `Today: ${todayLine()}`, `The week: ${WORLD_DAILY_IDS.map((x) => `${WEEKDAYS[DAILY[x].weekday]} ${DAILY[x].title}`).join(", ")}`),
]);
const RELIGION_OPTIONS = page("Religion", "The religion system and its days", [
  form("Religion system", "The master switch", [F.faith]),
  ...FAITH_EVENTS.map((r) => info(`${r.title} (${FAITH_LABEL[r.faith]}, ${WEEKDAYS[r.weekday]} ${r.window === "night" ? "night" : "day"})`, FAITH_DAY_NOTES[r.id])),
]);
const OPTIONS_PAGE = page("Options", "Every switch and setting, by system", [
  page("QoL", "Harvesting, fill, auto switch, inventory, mob HP, map, extras", [
    page("Harvesting", "Trees, ore veins, crops, stalks, drops", [
      form("Trees & ore veins", "Tree capitator, vein miner, limits, drops", [F.tree, F.veinMiner, F.maxBlocks, F.sneakToActivate, F.dropsToPlayer]),
      form("Crops & stalks", "Right-click crops, cane, cactus, bamboo, kelp", [F.cropHarvest, F.stalkHarvest]),
    ]),
    form("Fill & drill", "Fill, tunnel, till, plant, path, strip", [F.fillMode, F.fillMax]),
    form("Auto switch & refill", "Best tool, crossbow swap, new stack when one runs out", [F.autoTool, F.autoCrossbow, F.autoRefill]),
    form("Inventory", "Sneak-dump into a chest", [F.chestSneak]),
    form("Mob HP", "Bar above the mob, animal tags", [F.mobHp]),
    MAP_PAGE,
    form("Extras", "Durability warning, night vision, shortcuts", [F.durabilityWarn, F.nightVision, F.gestures]),
  ]),
  EVENTS_OPTIONS,
  form("crazyst", "Schizophrenia, jumping creepers, idiot meter, event countdown", [F.schizo, F.creeperLeap, F.idiotMeter, F.eventTimer]),
  RELIGION_OPTIONS,
]);

// ---- Cheats
const trigger = (id) => action(`Trigger ${eventTitle(id)}`, eventNote(id), (player) => {
  let ok = false;
  try { ok = startEvent(player, id); } catch (e) { warnOnce("event-start", e); }
  if (!ok) { try { player.sendMessage("§cCould not start it: an event is already running."); } catch {} }
  return "close";
});
const TRIGGERS_PAGE = page("Trigger events", "Start anything now", [
  action("Test the warning: next event in 12 s", "Flashes the screen, then a random allowed event starts", (player) => { eventTimerSkip(player.id); return "close"; }),
  ...EVENT_IDS.map(trigger),
  action("Where is the nearest anthill?", "Coordinates of the closest natural anthill", (player) => { try { tellNearest(player); } catch (e) { warnOnce("nest-find", e); } return "close"; }),
  action("Raise an anthill here", "A mound and its nest 20 blocks south of you", (player) => { try { nestHere(player); } catch (e) { warnOnce("nest-here", e); } return "close"; }),
  ...DAILY_IDS.map((id) => action(`Trigger ${DAILY[id].title}`, `Runs for 12000 ticks. ${DAILY[id].note}`, (player) => { triggerDaily(id); try { player.sendMessage(`§7${DAILY[id].title}: running.`); } catch {} return "close"; })),
  action("Stop the rain song / clear the fog", "If Chocolate Rain left something behind", (player) => { try { player.stopMusic(); } catch {} try { player.runCommand("stopsound @s qol.chocolate_rain"); } catch {} try { player.runCommand("fog @s remove qol_choc"); } catch {} return "close"; }),
]);
// T24 testing: young -> teenage -> adult -> young, on the animal you are looking at (medium ones have no teenage stage)
const changeAge = (player) => {
  const m = player.getEntitiesFromViewDirection({ maxDistance: 12 })?.[0]?.entity, now = m?.getProperty?.("qol:stage");
  if (now === undefined) { player.sendMessage("§7Look at a medium or large animal."); return; }
  if (now === 2) m.triggerEvent("qol:young");
  else { m.triggerEvent("qol:grow_adult"); }
  player.sendMessage(now === 2 ? "§7Now it is a young one." : "§7Now it is grown.");
};
const SPAWN_PAGE = page("Spawn mobs", "Spawned about 3 blocks in front of you", [
  action("Young / grown: the one you look at", "Swaps a medium or large animal between young and adult", (player) => { try { changeAge(player); } catch (e) { warnOnce("age", e); } return "close"; }),
  ...TEST_MOBS.map(spawnAction),
  ...["red", "green", "blue"].map((c) => action(`Fire a ${c} laser`, "Shoots one from your eyes along your view", (player) => { try { fireLaser(player, c); } catch (e) { warnOnce("laser-fire", e); } return "close"; })),
]);
// Faith test actions (2.1.8): nothing can be tested in game any other way. Each one tells you what happened in chat.
const faithLine = (p) => `${FAITH_LABEL[getFaith(p)]}, ${getCirc(p) ? "circumcised" : "uncircumcised"}`;
const faithReply = (player, r, done) => { try { player.sendMessage(r.ok ? (r.changed ? `§a${done}` : `§7${r.reason}`) : `§c${r.reason}`); } catch {} return "close"; };
const FAITH_PAGE = page("Change religion", "Set your faith and circumcision", [
  action("Show my faith", "Faith and circumcision", (player) => { try { player.sendMessage(`§eYou are: ${faithLine(player)}`); } catch {} return "close"; }),
  ...FAITHS.map((f) => action(`Become ${FAITH_LABEL[f]}`, f === "jewish" || f === "muslim" ? "Needs circumcision" : "Any time", (player) => faithReply(player, setFaith(player, f, "menu"), `You are now ${FAITH_LABEL[f]}.`))),
  action("Circumcise me", "Sets circumcised", (player) => faithReply(player, setCirc(player, 1, "menu"), "You are circumcised.")),
  action("Restore my foreskin", "A Jew or Muslim becomes atheist", (player) => faithReply(player, setCirc(player, 0, "menu"), "Your foreskin is restored.")),
]);
const give = (title, sub, fn) => action(`Give me ${title}`, sub, (player) => { let ok = false; try { ok = fn(player) !== false; } catch (e) { warnOnce("give", e); } try { player.sendMessage(ok ? `§aYou got ${title}.` : "§cCould not give the item."); } catch {} return "close"; });
const ITEMS_PAGE = page("Give items", "Test items", [
  give("Gilgamesh's chainsword", "Use to throw; use again to lunge, or to call it back", (p) => giveChain(p, SWORD)),
  give("a Broken Hilt", "With a chain and a netherite ingot it makes the chainsword", (p) => giveChain(p, HILT)),
  give("the splash Foreskin potion", "Regrows everyone it hits", (p) => giveChain(p, "qol:splash_regen_potion", 8)),
  give("the laser handguns", "Iron (green, 1 heart), copper (blue, 2), gold (red, 1.5). 1 nugget a shot", (p) => ["iron", "copper", "gold"].map((m) => giveChain(p, "qol:laser_gun_" + m))[0]),
  give("the laser shotguns", "Scattered pellets, deadly up close. 4 nuggets a shot", (p) => ["iron", "copper", "gold"].map((m) => giveChain(p, "qol:laser_shotgun_" + m))[0]),
  give("64 tantalum nuggets", "Laser ammunition", (p) => giveChain(p, "qol:tantalum_nugget", 64)),
  give("the Mars ore blocks", "Coltan, red iron, cream gold and brown redstone ore", (p) => ["coltan_ore", "red_terracotta_iron_ore", "white_terracotta_gold_ore", "brown_terracotta_redstone_ore"].map((b) => giveChain(p, "qol:" + b, 4))[0]),
  give("coltan and tantalum", "8 raw coltan, 8 tantalum, 1 redstone", (p) => { giveChain(p, "qol:raw_coltan", 8); giveChain(p, "qol:tantalum", 8); return giveChain(p, "minecraft:redstone"); }),
  give("a Kippa", "Wear it on the head", giveKippa),
  give("Glasses", "The atheist's kippa; tames a gun alien", (p) => giveSatanItem(p, "qol:glasses")),
  give("a Mecca block", "Only counts within 10 blocks of Mecca (about x 40, z -21, overworld)", giveMecca),
  give("a Dead Bat", "Craft with a Foreskin into a Dark Pact", (p) => giveSatanItem(p, DEAD_BAT)),
  give("a Dark Pact", "Eat it to become Satanist", (p) => giveSatanItem(p, DARK_PACT)),
  give("the ant items", "Pheromone, larvae and larval cells", (p) => { giveAntItems(p); }),
]);
const MARS_PAGE = page("Mars", "Needs Minecraft 26.50 or newer. A Martian Beacon or this page brings you back", [
  action("Go to Mars", "Builds the landing field first (a few seconds), then takes you there", (player) => { try { marsEnter(player); } catch (e) { warnOnce("mars-go", e); } return "close"; }),
  ...[["stairs", "Jump to the way down"], ["hall", "Jump to the great hall"], ["cell", "Jump to the cells"], ["pharaoh", "Jump to the Pharaoh's room"], ["mines", "Jump to the mines"], ["olympus", "Jump to Olympus Mons"], ["canyon", "Jump to the canyon floor"], ["hellas", "Jump to Hellas basin"], ["pole", "Jump to the north pole"], ["seam", "Jump to the wrap line"]].map(([k, t]) => action(t, "On Mars only", (player) => { try { marsGo(player, k); } catch (e) { warnOnce("mars-jump", e); } return "close"; })),
  ...["plain", "cliff", "polar", "mountain"].map((k) => action(`Jump to a ${k} alien town`, "Nearest one; on Mars only", (player) => { try { marsGo(player, k); } catch (e) { warnOnce("mars-town", e); } return "close"; })),
  action("Come home", "Back to where you left from", (player) => { try { marsLeave(player); } catch (e) { warnOnce("mars-home", e); } return "close"; }),
]);
const BABEL_PAGE = page("Babel", "The Tower of Babel", [
  action("Build Babel here", "The whole tower and stepwell, centred 120 blocks east of you (the game freezes briefly)", (player) => { placeTower(player); return "close"; }),
  action("Dig the nearest tower again", "Repairs a pit left half dug", (player) => { redigBabel(player); return "close"; }),
  action("Drain the water", "Stand at a dug tower: removes stray water and seals the pit walls (not the built waterfall and moat)", (player) => { drainBabel(player); return "close"; }),
  action("Where is Babel?", "Nearest tower this pack has found or built", (player) => { whereBabel(player); return "close"; }),
]);
const zooGo = (title, sub, ...args) => action(title, sub, (player) => { try { zooEnter(player, ...args); } catch (e) { warnOnce("zoo-go", e); } return "close"; });
const ZOO_PAGE = page("Zoo", "Every animal and item in one museum. Needs Minecraft 26.50 or newer", [
  zooGo("Go to the zoo", "The hub with supplies and utilities; the animals are in the east wing", "hall"),
  zooGo("Go to the grounds", "Villas, cliffs, forest, pond and track; walk on into the four lands", "yard"),
  zooGo("Rebuild the zoo", "If something got broken or an animal is gone", "hall", true),
  action("Leave the zoo", "Back to where you left from", (player) => { try { zooLeave(player); } catch (e) { warnOnce("zoo-leave", e); } return "close"; }),
]);
const CHEATS_PAGE = page("Cheats", "Triggers, religion, mobs, items and test trips", [TRIGGERS_PAGE, FAITH_PAGE, SPAWN_PAGE, ITEMS_PAGE, MARS_PAGE, BABEL_PAGE, ZOO_PAGE]);

const SOON_PAGE = page("Coming soon", "Ideas that are not built yet", [...CONCEPT_EVENTS.map((c) => soon(c.name)), ...CONCEPT_MOBS.map((c) => soon(c.name))]);

const ROOT = page("Hortomans Idiotic Pack", "", [
  OPTIONS_PAGE,
  CHEATS_PAGE,
  action("Sort my inventory now", "One tap", (player) => { try { sortInventory(player); player.sendMessage("§aInventory sorted."); } catch (e) { warnOnce("sort", e); } }),
  action("Dump matching items now", "Into nearby chests that already hold them", (player) => { try { dumpMatching(player); } catch (e) { warnOnce("dump", e); } }),
  SOON_PAGE,
]);

// ---- Engine
const text = (x, cfg, player) => (typeof x === "function" ? x(cfg, player) : x);
const current = (f, cfg) => (f.get ? f.get(cfg) : cfg[f.k]);

function buildForm(title, fields, cfg, submit = "Save") {
  const f = new ModalFormData().title(title);
  for (const fd of fields) {
    if (fd.t === "toggle") f.toggle(fd.l, { defaultValue: !!current(fd, cfg) });
    else if (fd.t === "choice") f.dropdown(fd.l, fd.opts, { defaultValueIndex: Math.min(fd.opts.length - 1, Math.max(0, Number(current(fd, cfg)) || 0)) });
    else f.slider(fd.l, fd.min, fd.max, { valueStep: fd.step, defaultValue: current(fd, cfg) });
  }
  try { f.submitButton(submit); } catch {}
  return f;
}

function applyValues(fields, cfg, values) {
  values.forEach((v, i) => {
    const fd = fields[i];
    if (!fd) return;
    if (fd.set) { if (fd.get && fd.get(cfg) === v) return; fd.set(cfg, v); } // untouched virtual settings keep their exact state
    else cfg[fd.k] = v;
  });
}

// Shows any form; retries while the game cannot open it (chat or another screen is up). The map is hidden meanwhile.
function present(player, f, onResult, attempt = 0) {
  if (attempt === 0) closeGiant(player);
  setMenuOpen(player.id, true);
  f.show(player).then((res) => {
    if (res.canceled && res.cancelationReason === "UserBusy" && attempt < 20) { system.runTimeout(() => present(player, f, onResult, attempt + 1), 10); return; }
    setMenuOpen(player.id, false);
    onResult(res);
  }).catch((e) => { setMenuOpen(player.id, false); warnOnce("menu", e); });
}

function open(player, node, parents) {
  const cfg = getCfg(player);
  const back = () => open(player, parents[parents.length - 1], parents.slice(0, -1));
  if (node.kind === "page") {
    const f = new ActionFormData().title(node.title);
    for (const it of node.items) f.button(it.kind === "soon" ? `§8${it.title}\n§8${it.sub}` : `${text(it.title, cfg, player)}\n§8${it.sub}`);
    if (parents.length) f.button("Back");
    present(player, f, (res) => {
      if (res.canceled) return;
      const it = node.items[res.selection];
      if (!it) { if (parents.length) back(); return; }
      if (it.kind === "soon") { open(player, node, parents); return; } // not playable yet: nothing happens
      open(player, it, [...parents, node]);
    });
  } else if (node.kind === "form") {
    const f = buildForm(node.title, node.fields, cfg, node.submit);
    present(player, f, (res) => {
      if (res.canceled) return;
      const wasNight = cfg.nightVision;
      applyValues(node.fields, cfg, res.formValues);
      saveCfg(player);
      if (wasNight && !cfg.nightVision) { try { player.removeEffect("night_vision"); } catch {} }
      if (node.then) {
        let r;
        try { r = node.then(player, cfg); } catch (e) { warnOnce("menu-then", e); }
        if (r === "close") return;
      } else { try { player.onScreenDisplay.setActionBar(`§aSaved: ${node.title}`); } catch {} }
      system.runTimeout(back, 1);
    });
  } else {
    let r;
    try { r = node.run(player, cfg, back); } catch (e) { warnOnce("menu-action", e); }
    if (r === "close" || r === "async") return;
    system.runTimeout(back, 1); // an action returns to the page it was on
  }
}

export function openMenu(player) { open(player, ROOT, []); }
export function openMapMenu(player) { open(player, MAP_PAGE, [ROOT]); }

export function initMenu() {
  world.afterEvents.itemUse.subscribe((e) => {
    try {
      const id = e.itemStack?.typeId;
      const player = e.source;
      if (id === "minecraft:clock") {
        openMenu(player);
      } else if (id === "minecraft:compass") {
        const cfg = getCfg(player);
        const n = MINI.length;
        cfg.mapSize = ((cfg.mapSize ?? 0) + (player.isSneaking ? -1 : 1) + n) % n;
        saveCfg(player);
        player.onScreenDisplay.setActionBar(`§7Minimap size: §f${MINI[cfg.mapSize].name}`);
      }
    } catch (err) { warnOnce("use", err); }
  });
  system.afterEvents.scriptEventReceive.subscribe((e) => {
    if (e.sourceEntity?.typeId !== "minecraft:player") return;
    if (e.id === "qol:menu") openMenu(e.sourceEntity);
    else if (e.id === "qol:map") openMapMenu(e.sourceEntity);
  });
}
