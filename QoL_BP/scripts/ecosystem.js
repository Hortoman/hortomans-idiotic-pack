// The world that remembers: the animals are a few actors near the players, the ecosystem is a small record for each region (the regions of the anthills).
// Prey, plants and ants go from 1 to 10. They move a little once a day, worked out when somebody arrives: nothing runs for land where nobody is.
// What happened meanwhile is never acted: the player finds its trace, on loaded wild ground near him. Off unless switched on. Only mock-tested; the numbers marked "guess" wait for the game.
import { world, system } from "@minecraft/server";
import { REGION, GROUND, WILD, siteOf, chance } from "./nests.js";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";

const KEY = "qol:eco", MAX_RECORDS = 600, EVERY = 100;       // ticks between looks, one player each time
const LOW = 1, HIGH = 10, MOST_DAYS = 20, PAST = 3;          // guess: days worked out at most; days a land nobody has seen has behind it
const LUCK = 0.25;                                           // guess: chance of an event for each day away
const NEAR = 28, FAR = 44, BUILT = 8;                        // guess: where a trace may lie; this far from anything built
const PREY = 0, PLANTS = 1, ANTS = 2;

// ---- the record
let state, last = new Map(), waiting = new Map(), cursor = 0;
function load() {
  if (state) return state;
  try { state = JSON.parse(world.getDynamicProperty(KEY) ?? "{}"); } catch { state = {}; }
  state.r ??= {};
  return state;
}
function save() {
  const keys = Object.keys(state.r);
  for (let i = 0; i < keys.length - MAX_RECORDS; i++) delete state.r[keys[i]];
  try { world.setDynamicProperty(KEY, JSON.stringify(state)); } catch (e) { warnOnce("eco-save", e); }
}
export const ecoOn = () => load().on === true;
export function setEco(on) { load().on = !!on; last.clear(); waiting.clear(); save(); }
export function forgetEco() { state = undefined; last.clear(); waiting.clear(); }
export const records = () => load().r;
const regionOf = (x, z) => `${Math.floor(x / REGION)},${Math.floor(z / REGION)}`;
export const recordAt = (x, z) => load().r[regionOf(x, z)];

const held = (v) => Math.round(Math.min(HIGH, Math.max(LOW, v)) * 10) / 10;
// Where a land's numbers rest: [prey, plants, ants]. A biome gives its own with feedLand((x, z, nest) => [..]), x and z in blocks, the middle of the region.
const usual = (x, z, nest) => [5, 5, nest ? 5 : 2];
let restOf = usual;
export const feedLand = (fn) => { restOf = fn ?? usual; };
// What walks through: walkers((rx, rz, day) => 0 to 1, how much of a herd crossed that region) or nothing. With it the days of a region also stop depending on when somebody comes to look.
let passing = null;
export const walkers = (fn) => { passing = fn ?? null; };
const lotOf = (rx, rz, day) => { let n = 0; return () => chance(rx + day * 7919, rz - day * 104729, 100 + n++); };   // the luck of one region on one day, always the same
const WAVE = 60, SWING = 1.5;                                 // guess: days of a dry and a green season, and how far they move the plants
const seasonOf = (rx, day) => SWING * Math.sin((day / WAVE + rx / 16) * Math.PI * 2);
/** One day: each number goes back towards its rest, pushed by the other two and by luck. The weights are guesses. */
export function dayPasses(r, luck = Math.random, rest = [5, 5, 5]) {
  const [prey, plants, ants] = r.v, chance = () => (luck() - 0.5) * 1.2;
  r.v = [
    held(prey + (rest[PREY] - prey) * 0.12 + (plants - rest[PLANTS]) * 0.12 + chance()),
    held(plants + (rest[PLANTS] - plants) * 0.15 - (prey - rest[PREY]) * 0.1 - (ants - rest[ANTS]) * 0.08 + chance()),
    held(ants + (rest[ANTS] - ants) * 0.15 + (plants - rest[PLANTS]) * 0.05 + chance()),
  ];
  return r;
}

// ---- what may have happened: who needs what, what it leaves in the numbers and on the ground
const EVENTS = [
  { id: "kill", may: (v) => v[PREY] >= 3, does: [-1, 0, 0] },
  { id: "herd", may: (v) => v[PLANTS] >= 3, does: [0.5, -1, 0] },
  { id: "ants", may: (v, nest) => nest && v[ANTS] >= 4, does: [0, -1, 0.5] },
];
function catchUp(r, today, away, nest, rest, rx, rz) {
  let found = null;
  if (r.d > today) r.d = today;                              // the clock was set back
  for (let i = Math.min(MOST_DAYS, today - r.d); i > 0; i--) {
    const day = today - i + 1, luck = passing ? lotOf(rx, rz, day) : Math.random, herd = passing?.(rx, rz, day) ?? 0;
    dayPasses(r, luck, passing ? [rest[PREY], held(rest[PLANTS] + seasonOf(rx, day)), rest[ANTS]] : rest);
    if (herd) { r.v = r.v.map((n, k) => held(n + [3, -1.5, 0.5][k] * herd)); found = "herd"; }
    if ((!away && !passing) || luck() >= LUCK) continue;
    const can = EVENTS.filter((e) => e.may(r.v, nest)), e = can[Math.floor(luck() * can.length)];
    if (e) { r.v = r.v.map((n, k) => held(n + e.does[k])); found = e.id; }
  }
  r.d = today;
  return away ? found : null;                                // only the newest leaves a trace
}

// ---- traces
const column = (dim, x, z) => { const top = dim.getTopmostBlock({ x, z }); return top?.typeId ? top : null; };
const above = (dim, b) => dim.getBlock({ x: b.location.x, y: b.location.y + 1, z: b.location.z });
const around = (n, reach) => Array.from({ length: n }, () => [Math.round((Math.random() - 0.5) * 2 * reach), Math.round((Math.random() - 0.5) * 2 * reach)]);
const TRACES = {
  kill: { at: () => [[0, 0], ...around(3, 3)], put: (b, up) => up.setType("minecraft:bone_block") },
  herd: { at: () => Array.from({ length: 9 }, (_, i) => [i - 4, Math.round(Math.sin(i / 2))]), put: (b) => b.typeId === "minecraft:grass_block" && b.setType("minecraft:grass_path") },
  ants: { at: () => [[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1], ...around(4, 3)], put: (b) => b.typeId === "minecraft:grass_block" && b.setType("minecraft:coarse_dirt") },
};
/** true: done, or not to be tried again; false: the land there is not loaded yet */
function leave(player, id) {
  if (world.gameRules.mobGriefing === false) return true;
  const dim = player.dimension, turn = Math.random() * Math.PI * 2, far = NEAR + Math.random() * (FAR - NEAR);
  const x = Math.floor(player.location.x + Math.cos(turn) * far), z = Math.floor(player.location.z + Math.sin(turn) * far);
  try {
    for (let dx = -BUILT; dx <= BUILT; dx += 4) for (let dz = -BUILT; dz <= BUILT; dz += 4) {
      const top = column(dim, x + dx, z + dz);
      if (!top) return false;
      if (!WILD.test(top.typeId)) return true;
    }
    for (const [dx, dz] of TRACES[id].at()) {
      const b = column(dim, x + dx, z + dz), up = b && above(dim, b);
      if (up?.isAir && GROUND.test(b.typeId)) TRACES[id].put(b, up);
    }
    return true;
  } catch { return false; }                                  // reading a column that is not loaded throws
}

// ---- the loop: one player each time, no search for animals
export function ecoStep() {
  if (!ecoOn()) return;
  const players = world.getAllPlayers(), p = players[cursor++ % (players.length || 1)];
  if (p?.dimension.id !== "minecraft:overworld") return;
  const k = regionOf(p.location.x, p.location.z), today = world.getDay(), all = records();
  let r = all[k];
  if (!r || r.d !== today) {
    const away = last.get(p.id) !== k && !players.some((o) => o !== p && last.get(o.id) === k);
    const [rx, rz] = k.split(",").map(Number), nest = !!siteOf(rx, rz), rest = restOf((rx + 0.5) * REGION, (rz + 0.5) * REGION, nest);
    r ??= passing ? { v: rest.map(held), d: today - MOST_DAYS } : { v: rest.map((n) => held(n - 2 + Math.random() * 4)), d: today - PAST };
    delete all[k]; all[k] = r;                               // the newest last: the oldest are dropped first
    const found = catchUp(r, today, away, nest, rest, rx, rz);
    if (found) waiting.set(k, found);
    save();
  }
  last.set(p.id, k);
  if (waiting.has(k) && leave(p, waiting.get(k))) waiting.delete(k);
}

// ---- the budget of actors: what each class costs a phone, and how much fits round one player
// Measured on one phone (2.71.0): 5 stars cost nothing that shows, 10 cost 8 frames a second. The rest is a guess.
const COST = { star: 4, herd: 2, swarm: 0.5 }, REACH = 64;
export const CEILING = 24;
const SWARM = /^qol:(worker_ant|soldier_ant|ant_larva|trilobite|sharovipteryx|microraptor|seagull|shrew)$/;
const HERD = /^qol:(kangaroo|pelican|frigatebird|komodo|spitter|scorpion|amblypygid|uropygid|devils_horse|mantis_male|tree_lurker|rock_troll|look_beetle_adult|look_rhino_(fe)?male|far_herd)$/;
/** star, herd or swarm; null for what is not of the pack */
export const classOf = (id) => (!String(id).startsWith("qol:") ? null : SWARM.test(id) ? "swarm" : HERD.test(id) ? "herd" : "star");
const things = /^qol:(ant_queen|lab_board|zoo_mural|far_herd|beam|cat_shot|laser_|ufo|alien_dome|chainsword|splash|boogie|foreskin)/;
/** Asked before an animal is added near a player: { ok, used }. One search, only when asked. */
export function mayEnter(id, player, ceiling = CEILING) {
  let used = 0;
  for (const e of player.dimension.getEntities({ location: player.location, maxDistance: REACH })) if (!things.test(e.typeId)) used += COST[classOf(e.typeId)] ?? 0;
  return { ok: used + (COST[classOf(id)] ?? 0) <= ceiling, used, ceiling };
}

// ---- who turns up: a little more often where there is what it lives on
const NEEDS = [[/pangolin/, ANTS], [/diprotodon|megatherium|palorchestes|therizinosaurus|kangaroo/, PLANTS], [/thylacoleo|whollydooleya|baryonyx|komodo|maip|saurophaganax|chupacabra/, PREY]];
export function ecoPick(ids, player) {
  const r = ecoOn() ? recordAt(player.location.x, player.location.z) : null;
  if (!r) return ids[Math.floor(Math.random() * ids.length)];
  const weight = ids.map((id) => { const need = NEEDS.find(([re]) => re.test(id)); return need ? 0.5 + r.v[need[1]] / 10 : 1; });
  let at = Math.random() * weight.reduce((a, b) => a + b, 0);
  return ids[weight.findIndex((v) => (at -= v) < 0)] ?? ids[ids.length - 1];
}

export function tellEco(player) {
  const r = recordAt(player.location.x, player.location.z);
  player.sendMessage(!ecoOn() ? "§7The land does not remember: this is switched off." : r ? `§6This land§f, from 1 to 10: prey ${r.v[PREY]}, plants ${r.v[PLANTS]}, ants ${r.v[ANTS]}.` : "§7Nothing is known of this land yet.");
}
export function initEcosystem() {
  system.runInterval(timed("ecosystem", () => { try { ecoStep(); } catch (e) { warnOnce("eco", e); } }), EVERY);
  world.afterEvents.playerLeave.subscribe((e) => last.delete(e.playerId));
  system.afterEvents.scriptEventReceive.subscribe((e) => {
    if (e.id !== "qol:eco") return;
    try { if (/^(on|off)$/.test(e.message)) setEco(e.message === "on"); if (e.sourceEntity?.typeId === "minecraft:player") tellEco(e.sourceEntity); } catch (err) { warnOnce("eco-script", err); }
  });
}
