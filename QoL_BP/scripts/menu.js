import { world, system } from "@minecraft/server";
import { ModalFormData, ActionFormData } from "@minecraft/server-ui";
import { startEvent, EVENT_IDS, eventTitle, TEST_MOBS, spawnTestMob, eventManual, eventShelved, eventNote, eventTimerLeft, eventTimerSkip } from "./events.js";
import { giveEntrance } from "./anthill.js";
import { DAILY, WORLD_DAILY_IDS, FAITH_EVENTS, WEEKDAYS, dailyAllowed, setDailyAllowed, triggerDaily, todayLine } from "./days.js";
import { CONCEPT_EVENTS, CONCEPT_MOBS } from "./concepts.js";
import { giveAntItems } from "./ants.js";
import { getCfg, saveCfg } from "./config.js";
import { MINI, POINTER_MODES, surfaceChance } from "./map.js";
import { renderSide, heightRange } from "./sidemap.js";
import { setMenuOpen } from "./hud.js";
import { sortInventory } from "./extras.js";
import { dumpMatching } from "./organize.js";
import { FAITHS, FAITH_LABEL, getFaith, getCirc, setFaith, setCirc } from "./faith.js";
import { giveKippa } from "./kippa.js";
import { placeAndTell, placeTower, whereBabel } from "./babel.js";
import { RECIPES, craft } from "./craft.js";
import { giveMecca } from "./mecca.js";
import { fireLaser } from "./lasers.js";
import { giveSatanItem, DEAD_BAT, DARK_PACT } from "./satanist.js";
import { warnOnce } from "./util.js";
import { marsEnter, marsLeave, marsGo } from "./mars.js";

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
  f.dropdown(side, ["Full side profile (reopen to refresh)"], 0);
  f.slider(`Layer to scan as the huge map (y). You are at y${py}; the map above runs from y${maxY - 1} (top) to y${minY} (bottom). Layers that are mostly open sky open the surface map`, minY, maxY - 1, 1, Math.min(maxY - 1, Math.max(minY, py)));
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

// Beta (2.1.4): ONE page per event inside Mobs & events. Each event page holds, in this order: the allow / forbid switch (or a note when the event is
// shelved), Trigger now, the test mobs that belong to that event (`TEST_MOBS[].event`) and the event's own tools (`EVENT_EXTRAS`). Triggering or
// spawning closes the menus so you can see it. Mobs without an event would go to an "Other mobs" page (none today).
const spawnAction = (m) => action(m.title, m.sub, (player) => { try { spawnTestMob(player, m.id); } catch (e) { warnOnce("mob-spawn", e); } return "close"; });
const EVENT_EXTRAS = {
  chocolate_rain: [
    action("Play the rain song once", "Test only the sound: it should follow you when you walk", (player) => { try { try { player.playMusic("music.qol.chocolate_rain", { loop: false, fade: 0.5, volume: 1 }); } catch { player.playSound("qol.chocolate_rain", { volume: 4 }); } player.sendMessage("§7Song started (music track: it should follow you). If you hear nothing, the music volume slider may be at 0."); } catch (e) { warnOnce("choc-test", e); } return "close"; }),
    action("Stop the song / clear the fog", "Cleans up if something got stuck", (player) => { try { player.stopMusic(); } catch {} try { player.runCommand("stopsound @s qol.chocolate_rain"); } catch {} try { player.runCommand("fog @s remove qol_choc"); } catch {} return "close"; }),
  ],
  my_antagonist: [
    action("Anthill entrance", "Get one: place it to dig an anthill under it", (player) => { giveEntrance(player); return "close"; }),
    action("Ant items", "Pheromone, larvae and larval cells to test with", (player) => { giveAntItems(player); return "close"; }),
  ],
};
const eventPage = (id) => page(eventTitle(id), eventShelved(id) ? "Shelved: it does not start by itself" : eventNote(id), [
  ...(eventManual(id) ? [] : eventShelved(id) ? [{ kind: "soon", title: "Starting by itself", sub: "shelved for now" }]
    : [action((cfg) => `Starting by itself: ${cfg.eventOff?.[id] ? "§cforbidden" : "§aallowed"}`, "Tap to switch: may it start by itself?", (player, cfg) => { cfg.eventOff = { ...cfg.eventOff, [id]: !cfg.eventOff?.[id] }; saveCfg(player); })]),
  action(`Trigger ${eventTitle(id)} now`, eventNote(id), (player) => {
    let ok = false;
    try { ok = startEvent(player, id); } catch (e) { warnOnce("event-start", e); }
    if (!ok) { try { player.sendMessage("§cCould not start it: an event is already running."); } catch {} }
    return "close";
  }),
  ...TEST_MOBS.filter((m) => m.event === id).map(spawnAction),
  ...(EVENT_EXTRAS[id] ?? []),
]);
// Daily events (2.1.5): a weekly calendar (days.js). Each has its own page: what today is, the world-wide allow switch, Trigger now (it runs for the next 12000 ticks).
const dailyPage = (id) => page(DAILY[id].title, `${WEEKDAYS[DAILY[id].weekday]}: ${DAILY[id].note}`, [
  action(() => `Today: ${todayLine()}`, `The week: ${WORLD_DAILY_IDS.map((x) => `${WEEKDAYS[DAILY[x].weekday]} ${DAILY[x].title}`).join(", ")}`, () => {}),
  action(() => `Runs on ${WEEKDAYS[DAILY[id].weekday]}s: ${dailyAllowed(id) ? "§aallowed" : "§cforbidden"}`, "Tap to switch (for the whole world)", () => { setDailyAllowed(id, !dailyAllowed(id)); }),
  action(`Trigger ${DAILY[id].title} now`, "It runs for the next 12000 ticks, whatever the weekday", (player) => { triggerDaily(id); try { player.sendMessage(`§7${DAILY[id].title}: running.`); } catch {} return "close"; }),
]);
const LOOSE_MOBS = TEST_MOBS.filter((m) => !m.event && m.group !== "creature");
// 2.4.0 (user: "move all events out of beta except ants and other not fleshed out ones"): the finished events live on the top-level Events page; the ants stay in Beta.
const UNFINISHED_EVENTS = ["my_antagonist"];
const EVENTS_PAGE = page("Events", "Daily events (the weekly calendar) and random events", [
  page("Daily events", "For everybody: Monday Fuck You Day, Tuesday Dimensional Shift, Thursday Double Monster", WORLD_DAILY_IDS.map(dailyPage)),
  // 2.1.10: the faith days live here and only run while the Religion system (Beta page) is on.
  page("Religion days", "One day per faith. Needs the Religion system switch (Beta page)", FAITH_EVENTS.map((r) => r.id === "sabbath" ? dailyPage("sabbath") : action(r.title, `${WEEKDAYS[r.weekday]} ${r.window === "night" ? "night" : "daytime"}, ${FAITH_LABEL[r.faith]} only. Nothing happens yet.`, () => {}))),
  page("Random events", "ONE timer picks one event at random (10-20 min), with a flashing warning in the last 10 s", [
    action((cfg, player) => { const t = eventTimerLeft(player?.id); return t < 0 ? "Next random event: counting starts soon" : `Next random event in ${Math.floor(t / 1200)}m ${Math.floor((t % 1200) / 20)}s`; }, "Informational", () => {}),
    action("Test the warning: next event in 12 s", "Flashes the screen, then a random allowed event starts", (player) => { eventTimerSkip(player.id); return "close"; }),
    ...EVENT_IDS.filter((id) => !UNFINISHED_EVENTS.includes(id)).map(eventPage),
    ...(LOOSE_MOBS.length ? [page("Other mobs", "Mobs that belong to no event", LOOSE_MOBS.map(spawnAction))] : []),
  ]),
  page("Coming soon", "Event and mob ideas that are not built yet", [...CONCEPT_EVENTS.map((c) => soon(c.name)), ...CONCEPT_MOBS.map((c) => soon(c.name))]),
]);
// Faith test actions (2.1.8): nothing can be tested in game any other way. Each one tells you what happened in chat.
const faithLine = (p) => `${FAITH_LABEL[getFaith(p)]}, ${getCirc(p) ? "circumcised" : "uncircumcised"}`;
const faithReply = (player, r, done) => { try { player.sendMessage(r.ok ? (r.changed ? `§a${done}` : `§7${r.reason}`) : `§c${r.reason}`); } catch {} return "close"; };
const FAITH_PAGE = page("Faith (test)", "Set your faith and circumcision to try things", [
  action("Show my faith", "Faith and circumcision", (player) => { try { player.sendMessage(`§eYou are: ${faithLine(player)}`); } catch {} return "close"; }),
  ...FAITHS.map((f) => action(`Become ${FAITH_LABEL[f]}`, f === "jewish" || f === "muslim" ? "Needs circumcision" : "Any time", (player) => faithReply(player, setFaith(player, f, "menu"), `You are now ${FAITH_LABEL[f]}.`))),
  action("Circumcise me", "Sets circumcised", (player) => faithReply(player, setCirc(player, 1, "menu"), "You are circumcised.")),
  action("Restore my foreskin", "A Jew or Muslim becomes atheist", (player) => faithReply(player, setCirc(player, 0, "menu"), "Your foreskin is restored.")),
  action("Give me a Kippa", "Test item (it is also crafted now), wear it on the head", (player) => { try { player.sendMessage(giveKippa(player) ? "§aYou got a Kippa." : "§cCould not give the item."); } catch {} return "close"; }),
  action("Give me a Mecca block", "Test item: only counts within 10 blocks of Mecca (about x 40, z -21, overworld)", (player) => { try { player.sendMessage(giveMecca(player) ? "§aYou got a Mecca block." : "§cCould not give the item."); } catch {} return "close"; }),
  action("Give me a Dead Bat", "Test item (kill a bat to get one); craft with a Foreskin into a Dark Pact", (player) => { try { player.sendMessage(giveSatanItem(player, DEAD_BAT) ? "§aYou got a Dead Bat." : "§cCould not give the item."); } catch {} return "close"; }),
  action("Give me a Dark Pact", "Test item: eat it to become Satanist", (player) => { try { player.sendMessage(giveSatanItem(player, DARK_PACT) ? "§aYou got a Dark Pact." : "§cCould not give the item."); } catch {} return "close"; }),
]);
// Babel test (2.2.3, docs/BABEL.md Plan B): places the pack's test structures where you stand.
const BABEL_PAGE = page("Babel (test)", "Tower of Babel project. A generated tower is built as soon as its chunks load (the game freezes for a moment). Test pieces land next to you (corner 3 blocks east and 3 south of your feet, 3 blocks down)", [
  action("Build Babel here (real tower)", "The whole tower and stepwell, centred 120 blocks east of you, all at once after a few seconds of loading (the game freezes briefly). Picks the variant by the ground height", (player) => { placeTower(player); return "close"; }),
  action("Where is Babel?", "Nearest tower this pack has found or built", (player) => { whereBabel(player); return "close"; }),
  action("Place the test piece here", "16 x 24 x 16: gold floor, lapis pillar, an air room cut west, untouched east", (player) => { placeAndTell(player, "piece"); return "close"; }),
  action("Place the two cubes here", "Two 8 x 8 x 8 cubes side by side (gold and lapis)", (player) => { placeAndTell(player, "pair"); return "close"; }),
]);
// Script crafting (2.2.10): the recipe JSON files did not work in the user's game, so the same recipes work from this page.
const CRAFT_PAGE = page("Crafting", "The pack's recipes, done by the menu (the crafting table recipes did not work). Ingredients come out of your inventory", RECIPES.map((r) => action(r.title, r.sub, (player) => { craft(player, r.key); return "close"; })));
// 2.5.0: the new creatures and the lasers
const CREATURES_PAGE = page("Creatures (test)", "Aliens, tree lurker, idiots and the laser arrows. Spawned about 3 blocks in front of you", [
  ...TEST_MOBS.filter((m) => m.group === "creature").map(spawnAction),
  ...["red", "green", "blue"].map((c) => action(`Fire a ${c} laser`, "Shoots one from your eyes along your view", (player) => { try { fireLaser(player, c); } catch (e) { warnOnce("laser-fire", e); } return "close"; })),
]);
// 2.9.0: Mars (docs/MARS.md). The saucer's abduction leads there too.
const MARS_PAGE = page("Mars (test)", "One continuous Mars with real terrain and an alien complex in the canyon. Needs Minecraft 26.50 or newer. The gold pad or this page brings you back", [
  action("Go to Mars", "Builds the landing field first (a few seconds), then takes you there", (player) => { try { marsEnter(player); } catch (e) { warnOnce("mars-go", e); } return "close"; }),
  ...[["stairs", "Jump to the way down"], ["hall", "Jump to the great hall"], ["cell", "Jump to the cells"], ["pharaoh", "Jump to the Pharaoh's room"], ["mines", "Jump to the mines"], ["olympus", "Jump to Olympus Mons"], ["canyon", "Jump to the canyon floor"], ["hellas", "Jump to Hellas basin"], ["pole", "Jump to the north pole"], ["seam", "Jump to the wrap line"]].map(([k, t]) => action(t, "Test shortcut (on Mars only)", (player) => { try { marsGo(player, k); } catch (e) { warnOnce("mars-jump", e); } return "close"; })),
  action("Come home", "Back to where you left from", (player) => { try { marsLeave(player); } catch (e) { warnOnce("mars-home", e); } return "close"; }),
]);
const BETA_PAGE = page("Beta", "Experimental features", [MARS_PAGE, CREATURES_PAGE, ...UNFINISHED_EVENTS.map(eventPage), CRAFT_PAGE, form("Religion system", "Switch for the faith features (Beta until tested)", [F.faith]), FAITH_PAGE, BABEL_PAGE]);

// Organized by system (1.9.6): the one-tap actions first, then one entry per system, Beta last.
const ROOT = page("Hortomans Idiotic Pack", "", [
  action("Sort my inventory now", "One tap", (player) => { try { sortInventory(player); player.sendMessage("§aInventory sorted."); } catch (e) { warnOnce("sort", e); } }),
  action("Dump matching items now", "Into nearby chests that already hold them", (player) => { try { dumpMatching(player); } catch (e) { warnOnce("dump", e); } }),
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
  EVENTS_PAGE,
  form("crazyst", "Schizophrenia, jumping creepers, idiot meter", [F.schizo, F.creeperLeap, F.idiotMeter, F.eventTimer]),
  BETA_PAGE,
]);

// ---- Engine
const text = (x, cfg, player) => (typeof x === "function" ? x(cfg, player) : x);
const current = (f, cfg) => (f.get ? f.get(cfg) : cfg[f.k]);

function buildForm(title, fields, cfg, submit = "Save") {
  const f = new ModalFormData().title(title);
  for (const fd of fields) {
    if (fd.t === "toggle") f.toggle(fd.l, !!current(fd, cfg));
    else if (fd.t === "choice") f.dropdown(fd.l, fd.opts, Math.min(fd.opts.length - 1, Math.max(0, Number(current(fd, cfg)) || 0)));
    else f.slider(fd.l, fd.min, fd.max, fd.step, current(fd, cfg));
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
