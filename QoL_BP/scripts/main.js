// FOR CLAUDE (any instance): read ../HANDOFF.md before changing anything here, run ../handoff_check.py, and update both before handing the files back.
import { world, system } from "@minecraft/server";
import { forgetCfg } from "./config.js";
import { initHarvest } from "./harvest.js";
import { initHp, hpTick } from "./hp.js";
import { initExtras, extrasTick, extrasForget } from "./extras.js";
import { initMenu } from "./menu.js";
import { initAutoTool, autoToolForget, autoToolTick } from "./autotool.js";
import { initRefill, refillTick, refillForget } from "./refill.js";
import { initOrganize } from "./organize.js";
import { initStalks } from "./stalks.js";
import { initFill, fillForget } from "./fill.js";
import { hudTick, hudForget } from "./hud.js";
import { gestureTick, gestureForget } from "./gestures.js";
import { wormTick } from "./worm.js";
import { coatTick, initCoat } from "./coat.js";
import { stinkTick, initStink, stinkForget } from "./stink.js";
import { gloomTick, initGloom, gloomForget } from "./gloom.js";
import { initBowels, bowelsTick, bowelsForget } from "./bowels.js";
import { initIdiot, idiotTick, idiotForget } from "./idiot.js";
import { trailTick, trailForget, initTrail } from "./trail.js";
import { initEvents, eventsTick, eventsForget } from "./events.js";
import { creeperTick, creeperForget } from "./creeper.js";
import { initDays, daysForget } from "./days.js";
import { schizoTick, schizoForget } from "./schizo.js";
import { initVoice } from "./voice.js";
import { flashForget } from "./screenfx.js";
import { initOverlays, overlaysTick, overlaysForget } from "./overlays.js";
import { thirdViewTick, thirdViewForget } from "./thirdview.js";
import { initAnts, antsForget } from "./ants.js";
import { initArack, arackForget } from "./arack.js";
import { initSpooky, spookyForget } from "./spooky.js";
import { initNests } from "./nests.js";
import { initGuards } from "./guards.js";
import { initMounts } from "./mounts.js";
import { initMantis } from "./mantis.js";
import { initClaws } from "./claws.js";
import { initGliders } from "./gliders.js";
import { initScorpion } from "./scorpion.js";
import { initSpitter } from "./spitter.js";
import { initEvilSkeleton } from "./evil_skeleton.js";
import { initHomes } from "./bone_homes.js";
import { initGang } from "./skeleton_gang.js";
import { sonarClear } from "./sonar.js";
import { initMap, mapForget } from "./map.js";
import { initDungeons } from "./dungeon_map.js";
import { initFaith, faithForget } from "./faith.js";
import { initShear, shearForget } from "./shear.js";
import { initCommunion } from "./communion.js";
import { kippaTick, kippaForget, initKippa } from "./kippa.js";
import { initLasers, lasersTick } from "./lasers.js";
import { initLurkers, lurkersForget } from "./lurkers.js";
import { initPaintings, paintingsTick } from "./paintings.js";
import { initLurkerSpawns, lurkerSpawnTick } from "./lurkerspawn.js";
import { ufoTick, ufoForget } from "./ufo.js";
import { initMars, marsTick, marsForget, onHouse } from "./mars.js";
import { initLaserGuns, laserGunForget, laserGunTick } from "./lasergun.js";
import { initPouch, pouchTick, pouchForget } from "./pouch.js";
import { initBirds } from "./birds.js";
import { initQueen } from "./queen.js";
import { portalTick, portalForget, initPortal } from "./portal.js";
import { initChainsword, chainswordTick, chainswordForget } from "./chainsword.js";
import { initAliens, aliensTick, aliensForget, glassesTick, moveIn } from "./aliens.js";
import { idiotsTick, initIdiots } from "./idiots.js";
import { initMecca, meccaForget } from "./mecca.js";
import { initSatanist } from "./satanist.js";
import { initDiet } from "./diet.js";
import { initDaybuff, daybuffTick, daybuffForget } from "./daybuff.js";
import { initBabel } from "./babel.js";
import { initHumbaba } from "./humbaba.js";
import { initHydra } from "./hydra.js";
import { initNyarlathotep } from "./nyarlathotep.js";
import { initAres } from "./ares.js";
import { initIron } from "./iron.js";
import { initFactory } from "./factory.js";
import { initCenote } from "./cenote.js";
import { initPlaces, placesForget } from "./places.js";
import { initBaal, baalForget } from "./baal.js";
import { chocolateForget, initChocolate } from "./chocolate.js";
import { initAstronauts } from "./astronauts.js";
import { zooTick, zooForget } from "./zoo.js";
import { growthTick } from "./growth.js";
import { initRace } from "./zoo_race.js";
import { initArena } from "./zoo_arena.js";
import { initWaves } from "./zoo_waves.js";
import { initLab, labForget } from "./zoo_lab.js";
import { initMural } from "./zoo_mural.js";
import { initPedestal } from "./zoo_pedestal.js";
import { setGoal } from "./zoo_guide.js";
import { initRadio, radioForget } from "./radio.js";
import { initWhistle } from "./whistle.js";
import { initBoogie, boogieTick } from "./boogie.js";
import { initTome, tomeForget } from "./tome.js";
import { initSpawns, spawnsTick } from "./spawns.js";
import { initEcosystem } from "./ecosystem.js";
import { initHerds } from "./herds.js";
import { initDirector } from "./director.js";
import { initRush, rushTick, rushForget } from "./rush.js";
import { laps } from "./ruler.js";
import { warnOnce } from "./util.js";

// Each module is set up on its own so one unsupported API can't take the rest down.
<<<<<<< HEAD
for (const [name, init] of [["rush", initRush], ["overlays", initOverlays], ["harvest", initHarvest], ["hp", initHp], ["extras", initExtras], ["menu", initMenu], ["map", initMap], ["dungeons", initDungeons], ["spawns", initSpawns], ["autotool", initAutoTool], ["refill", initRefill], ["lasers", initLasers], ["organize", initOrganize], ["stalks", initStalks], ["fill", initFill], ["days", initDays], ["voice", initVoice], ["idiot", initIdiot], ["bowels", initBowels], ["coat", initCoat], ["stink", initStink], ["gloom", initGloom], ["trail", initTrail], ["events", initEvents], ["ants", initAnts], ["arack", initArack], ["nests", initNests], ["guards", initGuards], ["mounts", initMounts], ["mantis", initMantis], ["claws", initClaws], ["gliders", initGliders], ["scorpion", initScorpion], ["spitter", initSpitter], ["astronauts", initAstronauts], ["whistle", initWhistle], ["tome", initTome], ["zoo", initZoo], ["race", initRace], ["arena", initArena], ["lab", initLab], ["radio", initRadio], ["faith", initFaith], ["shear", initShear], ["communion", initCommunion], ["boogie", initBoogie], ["mecca", initMecca], ["satanist", initSatanist], ["daybuff", initDaybuff], ["diet", initDiet], ["babel", initBabel], ["baal", initBaal], ["kippa", initKippa], ["chocolate", initChocolate], ["idiots", initIdiots], ["lurkers", initLurkers], ["paintings", initPaintings], ["lurkerspawn", initLurkerSpawns], ["chainsword", initChainsword], ["lasergun", initLaserGuns], ["portal", initPortal], ["pouch", initPouch], ["birds", initBirds], ["queen", initQueen], ["mars", initMars], ["aliens", () => { onHouse(moveIn); initAliens(); }], ["humbaba", initHumbaba], ["hydra", initHydra], ["nyarlathotep", initNyarlathotep], ["ares", initAres], ["iron", initIron], ["factory", initFactory], ["cenote", initCenote], ["places", initPlaces], ["mural", initMural]]) {
=======
for (const [name, init] of [["rush", initRush], ["overlays", initOverlays], ["harvest", initHarvest], ["hp", initHp], ["extras", initExtras], ["menu", initMenu], ["map", initMap], ["dungeons", initDungeons], ["spawns", initSpawns], ["autotool", initAutoTool], ["refill", initRefill], ["lasers", initLasers], ["organize", initOrganize], ["stalks", initStalks], ["fill", initFill], ["days", initDays], ["voice", initVoice], ["idiot", initIdiot], ["bowels", initBowels], ["coat", initCoat], ["stink", initStink], ["gloom", initGloom], ["trail", initTrail], ["events", initEvents], ["ants", initAnts], ["arack", initArack], ["spooky", initSpooky], ["nests", initNests], ["guards", initGuards], ["mounts", initMounts], ["mantis", initMantis], ["claws", initClaws], ["gliders", initGliders], ["scorpion", initScorpion], ["spitter", initSpitter], ["evil_skeleton", initEvilSkeleton], ["bone_homes", initHomes], ["skeleton_gang", initGang], ["astronauts", initAstronauts], ["whistle", initWhistle], ["tome", initTome], ["pedestal", initPedestal], ["race", initRace], ["arena", initArena], ["zoo_waves", initWaves], ["lab", initLab], ["radio", initRadio], ["faith", initFaith], ["shear", initShear], ["communion", initCommunion], ["boogie", initBoogie], ["mecca", initMecca], ["satanist", initSatanist], ["daybuff", initDaybuff], ["diet", initDiet], ["babel", initBabel], ["baal", initBaal], ["kippa", initKippa], ["chocolate", initChocolate], ["idiots", initIdiots], ["lurkers", initLurkers], ["paintings", initPaintings], ["lurkerspawn", initLurkerSpawns], ["chainsword", initChainsword], ["lasergun", initLaserGuns], ["portal", initPortal], ["pouch", initPouch], ["birds", initBirds], ["queen", initQueen], ["mars", initMars], ["aliens", () => { onHouse(moveIn); initAliens(); }], ["humbaba", initHumbaba], ["hydra", initHydra], ["nyarlathotep", initNyarlathotep], ["cenote", initCenote], ["places", initPlaces], ["mural", initMural]]) {
>>>>>>> origin/main
  try { init(); } catch (e) { warnOnce(`init-${name}`, e); }
}
try { initEcosystem(); } catch (e) { warnOnce("init-ecosystem", e); }
try { initHerds(); } catch (e) { warnOnce("init-herds", e); }
try { initDirector(); } catch (e) { warnOnce("init-director", e); }
import { initFloor } from "./floor.js"; try { initFloor(); } catch (e) { warnOnce("init-floor", e); }     // every trade of the floor hangs from this one line

world.afterEvents.playerLeave.subscribe((e) => { forgetCfg(e.playerId); rushForget(e.playerId); overlaysForget(e.playerId); thirdViewForget(e.playerId); placesForget(e.playerId); creeperForget(e.playerId); daysForget(e.playerId); schizoForget(e.playerId); flashForget(e.playerId); sonarClear(e.playerId); mapForget(e.playerId); gestureForget(e.playerId); autoToolForget(e.playerId); refillForget(e.playerId); fillForget(e.playerId); hudForget(e.playerId); extrasForget(e.playerId); idiotForget(e.playerId); bowelsForget(e.playerId); stinkForget(e.playerId); gloomForget(e.playerId); trailForget(e.playerId); eventsForget(e.playerId); antsForget(e.playerId); arackForget(e.playerId); spookyForget(e.playerId); faithForget(e.playerId); kippaForget(e.playerId); aliensForget(e.playerId); chainswordForget(e.playerId); laserGunForget(e.playerId); portalForget(e.playerId); pouchForget(e.playerId); shearForget(e.playerId); meccaForget(e.playerId); daybuffForget(e.playerId); baalForget(e.playerId); chocolateForget(e.playerId); lurkersForget(e.playerId); ufoForget(e.playerId); marsForget(e.playerId); zooForget(e.playerId); labForget(e.playerId); tomeForget(e.playerId); radioForget(e.playerId); setGoal(e.playerId); });

system.runInterval(() => {
  const tick = system.currentTick, lap = laps();
  try { rushTick(); } catch (e) { warnOnce("rushTick", e); } lap("rush");
  try { hpTick(tick); } catch (e) { warnOnce("hpTick", e); } lap("hp");
  try { paintingsTick(tick); } catch (e) { warnOnce("paintingsTick", e); } lap("paintings");
  try { lurkerSpawnTick(tick); } catch (e) { warnOnce("lurkerSpawnTick", e); } lap("lurkerSpawn");
  try { lasersTick(tick); } catch (e) { warnOnce("lasersTick", e); } lap("lasers");
  try { laserGunTick(); } catch (e) { warnOnce("laserGunTick", e); } lap("laserGun");
  try { pouchTick(tick); } catch (e) { warnOnce("pouchTick", e); } lap("pouch");
  try { portalTick(tick); } catch (e) { warnOnce("portalTick", e); } lap("portal");
  try { chainswordTick(tick); } catch (e) { warnOnce("chainswordTick", e); } lap("chainsword");
  try { aliensTick(tick); } catch (e) { warnOnce("aliensTick", e); } lap("aliens");
  try { marsTick(tick); } catch (e) { warnOnce("marsTick", e); } lap("mars");
  try { ufoTick(tick); } catch (e) { warnOnce("ufoTick", e); } lap("ufo");
  try { idiotsTick(tick); } catch (e) { warnOnce("idiotsTick", e); } lap("idiots");
  try { growthTick(tick); } catch (e) { warnOnce("growthTick", e); } lap("growth");
  try { zooTick(tick); } catch (e) { warnOnce("zooTick", e); } lap("zoo");
  try { boogieTick(tick); } catch (e) { warnOnce("boogieTick", e); } lap("boogie");
  try { spawnsTick(tick); } catch (e) { warnOnce("spawnsTick", e); } lap("spawns");
  const players = world.getAllPlayers();
  try { bowelsTick(tick, players); } catch (e) { warnOnce("bowelsTick", e); } lap("bowels");
  try { stinkTick(); gloomTick(); coatTick(); } catch (e) { warnOnce("coatTick", e); } lap("coat");
  try { wormTick(tick); } catch (e) { warnOnce("wormTick", e); } lap("worm");
  for (const p of players) {
    try { thirdViewTick(p, tick); } catch (e) { warnOnce("thirdView", e); } lap("thirdView");
    try { overlaysTick(p, tick); } catch (e) { warnOnce("overlays", e); } lap("overlays");
    try { hudTick(p, tick, players); } catch (e) { warnOnce("hud", e); } lap("hud");
    try { extrasTick(p, tick); } catch (e) { warnOnce("extras", e); } lap("extras");
    try { gestureTick(p, tick); } catch (e) { warnOnce("gestures", e); } lap("gestures");
    try { autoToolTick(p, tick); } catch (e) { warnOnce("autoToolTick", e); } lap("autoTool");
    try { trailTick(p, tick); } catch (e) { warnOnce("trailTick", e); } lap("trail");
    try { idiotTick(p, tick); } catch (e) { warnOnce("idiotTick", e); } lap("idiot");
    try { eventsTick(p, tick); } catch (e) { warnOnce("eventsTick", e); } lap("events");
    try { creeperTick(p, tick); } catch (e) { warnOnce("creeperTick", e); } lap("creeper");
    try { schizoTick(p, tick); } catch (e) { warnOnce("schizoTick", e); } lap("schizo");
    try { refillTick(p); } catch (e) { warnOnce("refillTick", e); } lap("refill");
    try { glassesTick(p, tick); } catch (e) { warnOnce("glassesTick", e); } lap("glasses");
    try { kippaTick(p, tick); } catch (e) { warnOnce("kippaTick", e); } lap("kippa");
    try { daybuffTick(p, tick); } catch (e) { warnOnce("daybuffTick", e); } lap("daybuff");
  }
}, 1);
