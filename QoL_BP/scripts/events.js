import { world, system } from "@minecraft/server";
import { isZoo } from "./zoo_isles.js";
import { antEvent, WORKER, SOLDIER, LARVA } from "./ants.js";
import { chocolateEvent } from "./chocolate.js";
import { baalEvent } from "./baal.js";
import { ufoEvent } from "./ufo.js";
import { arackEvent } from "./arack.js";
import { spookyEvent } from "./spooky.js";
import { getCfg } from "./config.js";
import { warnOnce } from "./util.js";
import { flash } from "./screenfx.js";
import { timed } from "./ruler.js";

// Mob events (Beta, 2.0.0). A small event system modelled on Lycanites Mobs / vanilla raids:
//   trigger  -> a per-player timer (cooldown + chance, checked every 5 s) or the `qol:event <id>` scriptevent / Beta menu button
//   scope    -> per player: the event runs around ONE player (their "channel")
//   spawn    -> waves: every `waveEvery` ticks `perWave` mobs appear on a RING around the player (ring[0]..ring[1] blocks away),
//               only on solid ground with room for the mob, until `total` have spawned or `maxAlive` are standing
//   end      -> everything spawned is dead, or the time limit passes; leftovers are removed a while later (like Lycanites' despawn)
//   extras   -> a banner on the HUD (hud.js asks eventBanner), a chat line; the mobs' voice lives in the resource pack (entity sounds)
// Event mobs carry the tag TAG: idiot.js counts their damage on you as YOUR fault (the usual "monsters do not count" rule skips them).
// Add an event = add an entry to EVENTS (+ a banner texture in hud_gen.py and a voice in the RP if it has one).

export const TAG = "qol_event";
const BANNER_STEPS = 5, BANNER_STEP_TICKS = 20;

const rand = (a, b) => a + Math.random() * (b - a);
const randInt = (a, b) => Math.floor(rand(a, b + 1));
const pitch = () => 0.7 * Math.pow(1.5 / 0.7, Math.random()); // 0.7 deep .. 1.5 squeaky, for the start cry

// ---- Chicken jockey (2.1.4: VANILLA mobs). The custom jockey entities were dropped because the baby-zombie rider stayed invisible: a plain vanilla baby
// zombie rides a plain vanilla chicken, tagged `qol_event`. Vanilla jockeys have 20 / 4 hit points, so each is cut down to ONE hit point right after it
// spawns (`oneHit`: set the health to 1, or hit it for the difference if that is refused), and both get fire resistance for 10 minutes because a
// vanilla baby zombie burns in daylight. The old per-mob soundbyte voice is gone with the custom entities; the start cry (`playSound` below) stays.
function oneHit(m) {
  try { const h = m.getComponent("minecraft:health"); if (h) { h.setCurrentValue(1); if (h.currentValue <= 1) return; } } catch { /* fall through to damage */ }
  try { const h = m.getComponent("minecraft:health"); const d = (h?.currentValue ?? 1) - 1; if (d > 0) m.applyDamage(d, { cause: "override" }); } catch (e) { warnOnce("ev-onehit", e); }
}
function spawnJockey(dim, loc) {
  let zombie;
  try { zombie = dim.spawnEntity("minecraft:zombie<minecraft:as_baby>", loc); }
  catch { zombie = dim.spawnEntity("minecraft:zombie", loc); try { zombie.triggerEvent("minecraft:as_baby"); } catch (e) { warnOnce("ev-baby", e); } }
  const chicken = dim.spawnEntity("minecraft:chicken", loc);
  for (const m of [chicken, zombie]) {
    m.addTag(TAG); oneHit(m);
    try { m.addEffect("fire_resistance", 20 * 600, { showParticles: false }); } catch { /* optional */ }
  }
  let ridden = false;
  try { ridden = !!chicken.getComponent("minecraft:rideable")?.addRider(zombie); } catch {}
  if (!ridden) { // fallback: the /ride command
    try { chicken.addTag("qol_ride"); zombie.runCommand("ride @s start_riding @e[type=minecraft:chicken,tag=qol_ride,c=1]"); } catch (e) { warnOnce("ev-ride", e); }
    try { chicken.removeTag("qol_ride"); } catch {}
  }
  return { rider: zombie, mount: chicken };
}

const EVENTS = {
  chicken_jockey: {
    title: "Chicken Jockey",
    announce: "§e§lCHICKEN JOCKEY.§r §7The grass is moving. Small things are coming, and they are riding.",
    total: 30, perWave: [2, 4], waveEvery: 40, maxAlive: 20, ring: [14, 32],
    limit: 4800,      // ticks (4 min) before the event is called off
    cooldown: 12000,  // ticks (10 min) after an event before another may start by itself
    chance: 0.1,      // per 5-second check once the cooldown is over
    lingerTicks: 3000, // survivors are removed this long after the event ends
    spawn: spawnJockey,
    allowed: (p) => p.dimension.id === "minecraft:overworld",
  },
  // My ANTagonist: an ant raid, no anthill involved (his order, 2026-12-27). Logic in ants.js; the last ant always drops a pheromone.
  my_antagonist: {
    title: "My ANTagonist",
    custom: antEvent,
    testNote: "A raid of 20 ants comes for you",
    allowed: (p) => p.dimension.id === "minecraft:overworld" && world.getTimeOfDay() < 12000,
    cooldown: 36000, chance: 0.03,
  },
};
// 2.2.10 (user): two random events. Chocolate Rain (chocolate.js): brown rain, poison + slowness while you stand under open sky. Baal (baal.js): a curse
// that ticks damage until you kill a neutral mob; a believer (not atheist / satanist) is saved at the last tick.
EVENTS.chocolate_rain = {
  title: "Chocolate Rain", custom: chocolateEvent, testNote: "Starts the brown rain on you (stay under a roof to be safe)",
  allowed: (p) => p.dimension.id === "minecraft:overworld", cooldown: 24000, chance: 0.05,
};
EVENTS.baal = {
  title: "Baal", custom: baalEvent, testNote: "Baal's curse: kill a neutral mob (two goats appear nearby) or it ticks you down",
  allowed: (p) => p.dimension.id === "minecraft:overworld", cooldown: 36000, chance: 0.03,
};
// 2.8.0: War of the Worlds (ufo.js): a floating saucer with a beam, aliens in waves, a secret abduction. Random start only at night.
EVENTS.war_of_the_worlds = {
  title: "War of the Worlds", custom: ufoEvent, testNote: "A saucer hangs 24 blocks up, 22-34 blocks away, and beams down 4 waves of aliens. (There is a secret: the beam.)",
  allowed: (p) => p.dimension.id === "minecraft:overworld" && world.getTimeOfDay() >= 13000 && world.getTimeOfDay() < 23000, cooldown: 36000, chance: 0.03,
};
// Arack Attack (arack.js): the ant raid's twin, at night, when the game's own spiders are in the mood.
EVENTS.arack_attack = {
  title: "Arack Attack", custom: arackEvent, testNote: "20 arachnids in 5 waves. Best at night: by day the game's own spiders stay calm",
  allowed: (p) => p.dimension.id === "minecraft:overworld" && world.getTimeOfDay() >= 13000 && world.getTimeOfDay() < 23000, cooldown: 36000, chance: 0.03,
};
// Spooky Scary (spooky.js, his answer 2027-01-01): a night raid of Evil Fucking Skeletons in five waves.
EVENTS.spooky_scary = {
  title: "Spooky Scary", custom: spookyEvent, testNote: "5 waves of Evil Fucking Skeletons: piles that get up, a pair, heads on legs",
  allowed: (p) => p.dimension.id === "minecraft:overworld" && world.getTimeOfDay() >= 13000 && world.getTimeOfDay() < 23000, cooldown: 36000, chance: 0.03,
};
export const EVENT_IDS = Object.keys(EVENTS);
export const eventTitle = (id) => EVENTS[id]?.title ?? id;
export const eventShelved = (id) => !!EVENTS[id]?.shelved;   // never starts by itself (2.1.4), the menu can still trigger it
export const eventManual = (id) => !!EVENTS[id]?.manual;   // never starts by itself, only from the menu / scriptevent
export const eventNote = (id) => EVENTS[id]?.testNote ?? "Starts it on you to test it";

const TIMER_MIN = 12000, TIMER_MAX = 24000;   // 10 to 20 minutes between random events
const WARN_MARKS = [200, 170, 140, 110, 80, 60, 40, 30, 20, 10, 5];
const nextAt = new Map(), warnMark = new Map();   // playerId -> tick of the next random event / last warning mark
const active = new Map();   // playerId -> { id, def, start, spawned, nextWave, mobs: [{rider, mount, next}] }
const lastEnd = new Map();  // playerId -> tick the last event ended (or when the player was first seen)
const lingering = [];       // { at, ents: [entity] }
const banner = new Map();   // playerId -> tick the banner started

// ---- Test spawns (Beta > Mobs & events > Mobs): one entry per playable custom mob, spawned ~3 blocks in front of you.
// Test mobs carry the event tag (their hits count for the idiot meter, killing them is free) and are removed after 5 minutes.
const mobOf = (id) => (dim, loc) => { const m = dim.spawnEntity(id, loc); m.addTag(TAG); return [m]; };
// 2.5.0: the new creatures (Cheats > Spawn mobs): no event, `group: "creature"`.
const CREATURES = [
  { id: "alien_gun", group: "creature", title: "Alien (gun)", sub: "Fires red lasers; 1% of the shots the gun jams: red, beeping, boom", make: mobOf("qol:alien_gun") },
  { id: "alien_dome", group: "creature", title: "Alien (dome)", sub: "Slow tough melee brute", make: mobOf("qol:alien_dome") },
  { id: "alien_cat", group: "creature", title: "Alien (cat)", sub: "Fast frail melee biter", make: mobOf("qol:alien_cat") },
  { id: "tree_lurker", group: "creature", title: "Tree lurker", sub: "5 blocks tall; its hit launches you like a golem's. Also ambushes tree choppers", make: mobOf("qol:tree_lurker") },
  { id: "rock_troll", group: "creature", title: "Rock troll", sub: "Stone-faced lurker; ambushes miners", make: mobOf("qol:rock_troll") },
  { id: "devils_horse", group: "creature", title: "Devil's horse", sub: "Flying lurker; comes for swimmers", make: mobOf("qol:devils_horse") },
  { id: "kangaroo", group: "creature", title: "Kangaroo", sub: "Tame with a carrot; crouch and tap it to climb into its pouch", make: mobOf("qol:kangaroo") },
  { id: "pelican", group: "creature", title: "Pelican", sub: "Tame with fish; a flying chest (crouch + tap opens)", make: mobOf("qol:pelican") },
  { id: "frigatebird", group: "creature", title: "Frigatebird", sub: "Tame with fish; a flying chest (crouch + tap opens)", make: mobOf("qol:frigatebird") },
  { id: "seagull", group: "creature", title: "Seagull", sub: "Wild thief: hold food near one in Survival", make: mobOf("qol:seagull") },
  { id: "solifuge", group: "creature", title: "Giant solifuge", sub: "Fast, bites; tame with thrown raw meat (3, stand still), then ride it", make: mobOf("qol:solifuge") },
  { id: "scorpion", group: "creature", title: "Giant scorpion", sub: "Tank: grabs and stings; tame at night (soul lantern, 3 spider eyes)", make: mobOf("qol:scorpion") },
  { id: "amblypygid", group: "creature", title: "Whip spider", sub: "Grabs and climbs walls; tame with thrown glow berries (3, stand still)", make: mobOf("qol:amblypygid") },
  { id: "uropygid", group: "creature", title: "Whip scorpion", sub: "Heavy pincers and poison spray; tame with thrown fermented spider eyes (3, stand still)", make: mobOf("qol:uropygid") },
  { id: "trilobite", group: "creature", title: "Trilobite", sub: "Harmless slab of armour; sea floor and beaches", make: mobOf("qol:trilobite") },
  { id: "astronaut_husk", group: "creature", title: "Dead astronaut", sub: "A husk in a broken space suit; wanders Mars", make: mobOf("qol:astronaut_husk") },
  { id: "astronaut_parched", group: "creature", title: "Old astronaut", sub: "A parched (bow) in a red-stained wreck of a suit", make: mobOf("qol:astronaut_parched") },
  { id: "komodo", group: "creature", title: "Komodo dragon", sub: "Hostile, 30 hearts, poisonous bite", make: mobOf("qol:komodo") },
  { id: "spitter", group: "creature", title: "Spitter", sub: "Hostile frilled lizard; spits poison and blinds", make: mobOf("qol:spitter") },
  { id: "idiot", group: "creature", title: "Idiot", sub: "The logo sprite; one appears for every idiot level you gain", make: mobOf("qol:idiot") },
];
export const TEST_MOBS = [
  { id: "jockey", event: "chicken_jockey", title: "Chicken jockey", sub: "A vanilla baby zombie on a vanilla chicken, one hit point each", make: (dim, loc) => { const j = spawnJockey(dim, loc); return [j.rider, j.mount]; } },
  { id: "worker", event: "my_antagonist", title: "Worker ant", sub: "Carries larvae to larval cells", make: mobOf(WORKER) },
  { id: "soldier", event: "my_antagonist", title: "Soldier ant", sub: "The big one", make: mobOf(SOLDIER) },
  { id: "larva", event: "my_antagonist", title: "Ant larva", sub: "Harmless; drops one larva item", make: mobOf(LARVA) },
  { id: "queen", event: "my_antagonist", title: "Ant queen", sub: "Lays eggs, eats food you throw, fights back, gets hangry", make: mobOf("qol:ant_queen") },
];
TEST_MOBS.push(...CREATURES);   // the creatures are test mobs too (spawnTestMob), grouped by menu.js
export function spawnEntityById(player, entityId) {
  const l = player.location, v = player.getViewDirection(), dim = player.dimension;
  const x = Math.floor(l.x + v.x * 3), z = Math.floor(l.z + v.z * 3);
  let y = l.y;
  try {
    for (let yy = Math.floor(l.y) + 3; yy >= Math.floor(l.y) - 4; yy--) {
      const below = dim.getBlock({ x, y: yy - 1, z }), at = dim.getBlock({ x, y: yy, z }), up = dim.getBlock({ x, y: yy + 1, z });
      if (below && at && up && !below.isAir && !below.isLiquid && at.isAir && up.isAir) { y = yy; break; }
    }
  } catch { /* unloaded: spawn at player height */ }
  try {
    const e = dim.spawnEntity(entityId, { x: x + 0.5, y, z: z + 0.5 });
    try { e.addTag?.("qol_manual"); } catch {}
    try { if (e.getProperty("qol:stage") !== undefined) e.triggerEvent("qol:adult"); } catch { /* has no stages */ }
    lingering.push({ at: system.currentTick + 6000, ents: [e] });
    return true;
  } catch (err) {
    warnOnce("spawn-id-" + entityId, err);
    return false;
  }
}

export function spawnTestMob(player, id) {
  const def = TEST_MOBS.find((m) => m.id === id);
  if (!def) return false;
  const l = player.location, v = player.getViewDirection(), dim = player.dimension;
  const x = Math.floor(l.x + v.x * 3), z = Math.floor(l.z + v.z * 3);
  let y = l.y;
  try { // ground under the spot: solid below, two free blocks above
    for (let yy = Math.floor(l.y) + 3; yy >= Math.floor(l.y) - 4; yy--) {
      const below = dim.getBlock({ x, y: yy - 1, z }), at = dim.getBlock({ x, y: yy, z }), up = dim.getBlock({ x, y: yy + 1, z });
      if (below && at && up && !below.isAir && !below.isLiquid && at.isAir && up.isAir) { y = yy; break; }
    }
  } catch { /* unloaded: spawn at your height */ }
  const ents = def.make(dim, { x: x + 0.5, y, z: z + 0.5 });
  for (const e of ents) { try { e.addTag?.("qol_manual"); } catch {} try { if (e.getProperty("qol:stage") !== undefined) e.triggerEvent("qol:adult"); } catch { /* has no stages */ } }   // test spawns are grown
  lingering.push({ at: system.currentTick + 6000, ents });
  return true;
}

const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const alive = (p) => { try { const h = p.getComponent("minecraft:health")?.currentValue; return h === undefined || h > 0; } catch { return true; } };
const playable = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g === "survival" || g === "adventure"; } catch { return false; } };

// A spot on a ring around the player: solid ground, two free blocks above, nothing wet.
function pickSpot(player, def) {
  const dim = player.dimension, l = player.location;
  for (let t = 0; t < 14; t++) {
    const a = rand(0, Math.PI * 2), d = rand(def.ring[0], def.ring[1]);
    const x = Math.floor(l.x + Math.cos(a) * d), z = Math.floor(l.z + Math.sin(a) * d);
    try {
      for (let y = Math.floor(l.y) + 8; y >= Math.floor(l.y) - 10; y--) {
        const below = dim.getBlock({ x, y: y - 1, z }), at = dim.getBlock({ x, y, z }), up = dim.getBlock({ x, y: y + 1, z });
        if (!below || !at || !up) break; // not loaded
        if (!below.isAir && !below.isLiquid && at.isAir && up.isAir) return { x: x + 0.5, y, z: z + 0.5 };
        if (below.isLiquid) break;
      }
    } catch { /* unloaded chunk: try another spot */ }
  }
  return undefined;
}

export function startEvent(player, id, opts = {}) {
  const def = EVENTS[id];
  nextAt.delete(player.id);
  if (def?.custom) {   // the event runs itself (ants.js)
    if (!alive(player)) return false;
    return def.custom.start(player, () => lastEnd.set(player.id, system.currentTick), { manual: !opts.auto, spot: opts.spot, banner: (kind) => showBanner(player.id, system.currentTick, kind) }) !== false;
  }
  if (def?.manual) {   // no waves: just do the opening move
    if (!alive(player)) return false;
    let spot = null;
    try { spot = def.begin(player); } catch (e) { warnOnce("ev-begin", e); }
    try { player.sendMessage(spot ? `${def.announce} §8(${spot.x} ${spot.y} ${spot.z})` : "§cNo good spot for an anthill was found nearby: try again on open grass or dirt."); } catch {}
    return true;
  }
  if (!def || active.has(player.id) || !alive(player)) return false;
  const tick = system.currentTick;
  active.set(player.id, { id, def, start: tick, spawned: 0, nextWave: tick + 40, mobs: [] });
  showBanner(player.id, tick, 0);
  try { player.sendMessage(def.announce); } catch {}
  try { player.playSound("qol.chicken_jockey", { volume: 1, pitch: pitch() }); } catch {}
  return true;
}

function endEvent(player, a, tick, why) {
  active.delete(player.id);
  lastEnd.set(player.id, tick);
  const left = a.mobs.flatMap((m) => [m.rider, m.mount]).filter(valid);
  if (left.length) lingering.push({ at: tick + a.def.lingerTicks, ents: left });
  try { player.sendMessage(why === "done" ? `§a${a.def.title}. §7The riding is over. The chickens will not speak of it.` : `§7${a.def.title}. §8The jockeys rode back to wherever they ride from.`); } catch {}
}

// Banner step for hud.js: 0..4 (fading) or -1 when no banner is showing.
// 2.1.5: `banner` holds the start tick; `bannerKind` says which picture (0 chicken jockey, 1-4 the daily events, hud_gen.py BANNERS).
const bannerKind = new Map();
export const eventBannerKind = (id) => bannerKind.get(id) ?? 0;
export function showBanner(id, tick, kind = 0) { banner.set(id, tick); bannerKind.set(id, kind); }
export function eventBanner(id, tick) {
  const s = banner.get(id);
  if (s === undefined) return -1;
  const k = Math.floor((tick - s) / BANNER_STEP_TICKS);
  if (k >= BANNER_STEPS) { banner.delete(id); return -1; }
  return k < 0 ? -1 : k;
}
export const BANNER_STEPS_COUNT = BANNER_STEPS;

export function eventsForget(id) { nextAt.delete(id); warnMark.delete(id); active.delete(id); lastEnd.delete(id); banner.delete(id); }

export function eventsTick(player, tick) {
  const cfg = getCfg(player);
  const a = active.get(player.id);
  if (a) { runEvent(player, a, tick); return; }
  for (const id of EVENT_IDS) { const c = EVENTS[id].custom; if (c && c.active(player)) { c.tick(player, tick); return; } }
  // 2.3.1 (user): ONE timer for all random events. It counts down while no event runs; in the last 10 s the screen flashes with a warning, then ONE event is picked at random
  // and its banner replaces the warning. cooldown / chance of the single events are no longer used (the timer replaces them).
  if (!playable(player) || !alive(player) || isZoo(player.dimension.id)) return;   // in the zoo events start only from the menu
  if (!lastEnd.has(player.id)) lastEnd.set(player.id, tick);
  let n = nextAt.get(player.id);
  if (n === undefined) { n = tick + randInt(TIMER_MIN, TIMER_MAX); nextAt.set(player.id, n); warnMark.set(player.id, WARN_MARKS[0] + 1); }
  const left = n - tick;
  if (left > 0) {
    const last = warnMark.get(player.id) ?? WARN_MARKS[0] + 1;
    const mark = WARN_MARKS.find((m) => left <= m && m < last);
    if (mark !== undefined) {
      warnMark.set(player.id, mark);
      flash(player.id, tick, 5, 3);   // 2.4.0 (user: "the countdown flashes are too bright"): start at the dim steps (0.45, then 0.2) instead of full white
      try { player.playSound("note.bell", { volume: 0.7, pitch: 0.6 + (WARN_MARKS[0] - mark) / 400 }); } catch {}
      try { player.onScreenDisplay.setActionBar(`§8§o...something is coming... §r§7${Math.ceil(left / 20)}`); } catch {}
    }
    return;
  }
  nextAt.delete(player.id);
  const ids = EVENT_IDS.filter((id) => !EVENTS[id].manual && !EVENTS[id].shelved && !cfg.eventOff?.[id] && EVENTS[id].allowed(player));
  if (!ids.length) { nextAt.set(player.id, tick + 2400); warnMark.set(player.id, WARN_MARKS[0] + 1); return; }
  startEvent(player, ids[randInt(0, ids.length - 1)], { auto: true });
}
export const eventTimerLeft = (id) => { const n = nextAt.get(id); return n === undefined ? -1 : Math.max(0, n - system.currentTick); };
export function eventTimerSkip(id) { nextAt.set(id, system.currentTick + 240); warnMark.set(id, WARN_MARKS[0] + 1); }   // test: the countdown ends in 12 s (warning flashes in the last 10)

function runEvent(player, a, tick) {
  const def = a.def;
  if (!alive(player) || (player.dimension.id !== "minecraft:overworld" && !isZoo(player.dimension.id))) { endEvent(player, a, tick, "left"); return; }
  a.mobs = a.mobs.filter((m) => valid(m.rider) || valid(m.mount));
  // waves
  if (a.spawned < def.total && tick >= a.nextWave && a.mobs.length < def.maxAlive) {
    a.nextWave = tick + def.waveEvery;
    const n = Math.min(randInt(def.perWave[0], def.perWave[1]), def.total - a.spawned, def.maxAlive - a.mobs.length);
    for (let i = 0; i < n; i++) {
      const spot = pickSpot(player, def);
      if (!spot) continue;
      try { a.mobs.push(def.spawn(player.dimension, spot)); a.spawned++; } catch (e) { warnOnce("ev-spawn", e); }
    }
  }
  // end
  if (a.spawned >= def.total && a.mobs.length === 0) endEvent(player, a, tick, "done");
  else if (tick - a.start > def.limit) endEvent(player, a, tick, "timeout");
}

export function initEvents() {
  // `/scriptevent qol:event chicken_jockey` starts an event on you (testing).
  system.afterEvents.scriptEventReceive.subscribe((e) => {
    try {
      if (e.id !== "qol:event" || e.sourceEntity?.typeId !== "minecraft:player") return;
      const id = (e.message || "").trim() || "chicken_jockey";
      if (!startEvent(e.sourceEntity, id)) e.sourceEntity.sendMessage(`§cCould not start event "${id}" (known: ${EVENT_IDS.join(", ")}; maybe one is already running).`);
    } catch (err) { warnOnce("ev-script", err); }
  });
  // Remove leftovers.
  system.runInterval(timed("events", () => {
    const t = system.currentTick;
    for (let i = lingering.length - 1; i >= 0; i--) {
      if (t < lingering[i].at) continue;
      for (const e of lingering[i].ents) { try { if (valid(e) && !e.getComponent("minecraft:is_tamed")) e.remove(); } catch {} }   // never delete a tamed pet (it may be carrying things)
      lingering.splice(i, 1);
    }
  }), 100);
}
