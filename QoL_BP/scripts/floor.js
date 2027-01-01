// The floor of the woods: litter falls, trades open holes in it, something green comes up there. One small record for each square of 96 blocks of giant taiga.
// Days are worked out when somebody arrives, as in ecosystem.js: nothing runs for land where nobody is. Off unless switched on (/scriptevent qol:floor on); off, there is no record and no look.
// A TRADE lives in its own file, floor_<name>.js, and exports one object. All of it is optional but the id:
//   day(r, c)       one day went by: change the record only. c = { sx, sz, day }
//   look(c)         one look near a player: at most one piece of work on loaded land, true if something was done. c = { dim, player, players, sx, sz, day, force }
//   start(), stop() the floor goes on or off
//   init()          subscribe to events; every handler asks floorOn() first
//   tell(r, day)    a few words for /scriptevent qol:floor info
// The record: d last day worked out, l litter 0 to 4, f day of the last fire (none: no field), q { trade: day it works again }, and one field named after each trade that needs one.
// Numbers marked "guess" wait for the game.
import { world, system, BlockPermutation, BlockTypes, BlockVolume } from "@minecraft/server";
import { REGION, GROUND, siteOf, loadNests, chance } from "./nests.js";
import { nestRecords } from "./anthill.js";
import { SOFT, SURFACE, short } from "./mound.js";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";
import { LOG } from "./floor_log.js";
import { GRAVE } from "./floor_grave.js";
import { DUNG } from "./floor_dung.js";
import { FIRE } from "./floor_fire.js";
import { SAP } from "./floor_sap.js";
import { NIGHT } from "./floor_night.js";

const TRADES = () => [LOG, GRAVE, DUNG, FIRE, SAP, NIGHT];     // a function: these files and this one import each other
const KEY = "qol:floor", EVERY = 100, BYTES = 30000;           // ticks between looks; a saved text holds 32767
const MOST_DAYS = 24, FALL = 3;                                // guess: days worked out at most; days for one step of litter
const FROM_MOUND = 53, MAY_MOVE = 17;                          // 48 and half a log; a mound not raised yet may stand this far from the spot it wants
export const SQUARE = 96, DEEP = 4, SIGN = "qol:floor_sign", TAG = "qol_floor";
export const squareOf = (v) => Math.floor(v / SQUARE);

// ---- the record
let state, timer, cursor = 0, dirty = false;
function load() {
  if (state) return state;
  try { state = JSON.parse(world.getDynamicProperty(KEY) ?? "{}"); } catch { state = {}; }
  state.r ??= {};
  return state;
}
export function save() {
  dirty = false;
  let text = JSON.stringify(state);
  const keys = Object.keys(state.r);
  while (text.length > BYTES && keys.length) { for (const k of keys.splice(0, 20)) delete state.r[k]; text = JSON.stringify(state); }   // the oldest first: their logs stay as plain blocks
  try { world.setDynamicProperty(KEY, text); } catch (e) { warnOnce("floor-save", e); }
}
export const floorOn = () => load().on === true;
export const records = () => load().r;
export const recordOf = (sx, sz) => load().r[`${sx},${sz}`];
export const today = () => world.getDay() + (load().shift ?? 0);
export const changed = () => { dirty = true; };
export const forgetFloor = () => { state = undefined; };
/** The record of a square, made if there is none: only for giant taiga. */
export function touch(sx, sz) {
  const all = load().r, k = `${sx},${sz}`;
  if (!all[k]) { all[k] = { d: today(), l: 1 + Math.floor(luck(sx, sz, 0) * 3) }; dirty = true; }
  return all[k];
}
/** The luck of a square, always the same for the same n. */
export const luck = (sx, sz, n) => chance(sx + 40009, sz - 40009, 300 + n);
function catchUp(sx, sz, r, day) {
  if (r.d === day) return;
  if (r.d > day) r.d = day;                                    // the clock was set back
  for (let d = Math.max(r.d + 1, day - MOST_DAYS + 1); d <= day; d++) {
    if (d % FALL === 0 && r.l < DEEP) r.l++;
    for (const t of TRADES()) t.day?.(r, { sx, sz, day: d });
  }
  r.d = day; dirty = true;
  const all = load().r, k = `${sx},${sz}`; delete all[k]; all[k] = r;    // the newest last
}
export const resting = (r, trade, day) => (r.q?.[trade] ?? -Infinity) > day;
export function rest(r, trade, until) { (r.q ??= {})[trade] = until; dirty = true; }

export const unloaded = (e) => /Unloaded/i.test(String(e));
// ---- what a trade may ask of the land. All of these throw on land that is not loaded: look() is caught as a whole, so ask before the first change.
export const isWood = (dim, x, y, z) => /mega_taiga|redwood_taiga/.test(dim.getBiome({ x, y, z })?.id ?? "");
const known = (names) => names.split(" ").map((n) => `minecraft:${n}`).filter((id) => BlockTypes.get(id));   // one unknown name and the game refuses the whole question
const WILDWOOD = "air water flowing_water seagrass grass_block podzol coarse_dirt dirt dirt_with_roots mycelium moss_block moss_carpet mud sand gravel clay stone andesite diorite granite tuff deepslate coal_ore iron_ore copper_ore snow snow_layer ice leaf_litter short_grass tall_grass fern large_fern bush firefly_bush short_dry_grass tall_dry_grass deadbush brown_mushroom red_mushroom sweet_berry_bush pumpkin vine glow_lichen poppy dandelion blue_orchid allium azure_bluet oxeye_daisy cornflower lily_of_the_valley spruce_log oak_log birch_log spruce_leaves oak_leaves birch_leaves spruce_sapling bee_nest reeds waterlily wildflowers pink_petals lapis_ore gold_ore redstone_ore emerald_ore pointed_dripstone dripstone_block mossy_cobblestone";
// Boulders of mossy cobblestone belong to this land: a house of that stone and of nothing else would pass for one. Even then only free ground beside it changes.
const PLANTS = "air leaf_litter short_grass tall_grass fern large_fern bush firefly_bush short_dry_grass tall_dry_grass deadbush brown_mushroom red_mushroom sweet_berry_bush poppy dandelion wildflowers snow_layer moss_carpet spruce_sapling";
const WOODS = "spruce oak birch jungle acacia dark_oak mangrove cherry pale_oak";
const logs = () => known(WOODS.split(" ").map((w) => `${w}_log`).join(" ")), leaves = () => known(WOODS.split(" ").map((w) => `${w}_leaves`).join(" "));
let lists;
const ids = () => (lists ??= { wild: known(WILDWOOD), plants: known(PLANTS), logs: logs(), crown: [...logs(), ...leaves()],
  lying: logs().flatMap((id) => ["x", "z"].map((a) => BlockPermutation.resolve(id, { pillar_axis: a }))) });
const box = (a, b) => new BlockVolume(a, b);
/** Nothing but wild land from a to b? `also`: more names that count as wild. */
export const wild = (dim, a, b, also = []) => !dim.containsBlock(box(a, b), { excludeTypes: [...ids().wild, ...also] });
/** Only air and small plants? */
export const free = (dim, a, b) => !dim.containsBlock(box(a, b), { excludeTypes: ids().plants });
export const crowns = (dim, a, b) => dim.containsBlock(box(a, b), { includeTypes: ids().crown });
export const trunks = (dim, a, b) => dim.containsBlock(box(a, b), { includeTypes: ids().logs });
export const logsIn = (dim, a, b) => (trunks(dim, a, b) ? [...dim.getBlocks(box(a, b), { includeTypes: ids().logs }).getBlockLocationIterator()] : []);
/** A log that lies, or three trunks in a row at this height: somebody built it. Trees here stand on one log or on two by two. */
export function carpentry(dim, a, b, y) {
  if (dim.containsBlock(box(a, b), { includePermutations: ids().lying })) return true;
  const at = new Set(logsIn(dim, { ...a, y }, { ...b, y }).map((p) => `${p.x},${p.z}`)), has = (x, z) => at.has(`${x},${z}`);
  return [...at].some((k) => { const [x, z] = k.split(",").map(Number); return (has(x + 1, z) && has(x + 2, z)) || (has(x, z + 1) && has(x, z + 2)); });
}
/** At least 48 blocks from every anthill, raised or still to come. */
export function farFromMounds(x, z) {
  const near = (a, b, d) => Math.hypot(a - x, b - z) < d, nests = loadNests(), rx = Math.floor(x / REGION), rz = Math.floor(z / REGION);
  for (let i = rx - 1; i <= rx + 1; i++) for (let j = rz - 1; j <= rz + 1; j++) {
    const n = nests[`${i},${j}`], s = n ? null : siteOf(i, j);
    if (n?.s ? near(n.x, n.z, FROM_MOUND) : s && near(s.x, s.z, FROM_MOUND + MAY_MOVE)) return false;
  }
  return !nestRecords().some((n) => near(n.x, n.z, FROM_MOUND));
}
/** Would somebody see it change? Nearer than `close`, or in front of anybody's eyes. */
export function watched(players, x, y, z, close) {
  return players.some((p) => {
    const a = p.location, dx = x - a.x, dy = y - a.y, dz = z - a.z, d = Math.hypot(dx, dy, dz) || 1;
    if (d < close) return true;
    if (d > 128) return false;
    const v = p.getViewDirection(); return (v.x * dx + v.y * dy + v.z * dz) / d > 0.3;       // 72 degrees to each side: wider than any screen
  });
}
const sorts = new Map();
/** What a block is to the floor, from its name, worked out once for each name: soft (air and small plants), ground (earth something grows on), surface (any natural ground). */
export function sortOf(id) { let s = sorts.get(id); if (!s) { const n = short(id); sorts.set(id, (s = { soft: SOFT.test(n), ground: GROUND.test(n), surface: SURFACE.test(n) })); } return s; }
/** The first free height over natural ground, from two above y to two below; undefined: no wild ground there. */
export function groundAt(dim, x, y, z) {
  for (let h = y + 2; h >= y - 2; h--) { const id = dim.getBlock({ x, y: h, z })?.typeId; if (!id || id === SIGN) return undefined; const s = sortOf(id); if (!s.soft) return s.surface ? h + 1 : undefined; }
  return undefined;
}
export const sign = (mark, side = "ground") => ({ id: SIGN, states: { "qol:mark": mark, "qol:side": side } });
const kept = new Map();
const permutation = (spec) => { const k = `${spec.id} ${Object.values(spec.states)}`; if (!kept.has(k)) kept.set(k, BlockPermutation.resolve(spec.id, spec.states)); return kept.get(k); };
export function put(block, spec) { if (spec.states) block.setPermutation(permutation(spec)); else block.setType(spec.id); }
const LITTER = "minecraft:leaf_litter";
/** The litter of one column as deep as the record says: 0 to 4 leaves. bare: a hole in it. Only air, small plants and litter ever change. */
export function strew(dim, x, y, z, deep, bare = false) {
  const h = groundAt(dim, x, y, z); if (h === undefined) return;
  const b = dim.getBlock({ x, y: h, z }), here = b.typeId === LITTER, n = bare ? 0 : deep - (((Math.imul(x, 73856093) ^ Math.imul(z, 19349663)) >>> 7) & 3);
  if (n > 0 && (b.isAir || here)) { if (!here || b.permutation.getState("growth") !== n - 1) put(b, { id: LITTER, states: { growth: n - 1 } }); }
  else if (here && n <= 0) b.setType("minecraft:air");
}
/** A plant on bare earth: needs the soil it was meant for, and air. */
export function sprout(dim, x, y, z, plant, soil) {
  const b = dim.getBlock({ x, y, z }), under = dim.getBlock({ x, y: y - 1, z });
  if (b?.isAir && under?.typeId === soil) b.setType(plant);
}
// Small jobs that can wait, one for each tick, so that no tick carries it all. What they touch may have been unloaded meanwhile: then the job is dropped.
const jobs = []; let working = false;
function work() { const f = jobs.shift(); if (!f || !floorOn()) { jobs.length = 0; working = false; return; } try { f(); } catch (e) { if (!unloaded(e)) warnOnce("floor-job", e); } system.runTimeout(timed("floor", work), 1); }
/** soon: before all that waits already, in this order. */
export function soon(...f) { jobs.unshift(...f); later(); }
export function later(f) { if (f) jobs.push(f); if (!working) { working = true; system.runTimeout(timed("floor", work), 1); } }

// ---- the look: one player each time
export const overworld = () => world.getAllPlayers().filter((p) => p.dimension.id === "minecraft:overworld");
export const around = (sx, sz) => [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) => [sx + a, sz + b]);
function look(player, players, force = false) {
  const sx = squareOf(player.location.x), sz = squareOf(player.location.z), day = today(), a = player.location;
  try { if (isWood(player.dimension, a.x, a.y, a.z)) touch(sx, sz); } catch { /* above or below the world */ }
  for (const [i, j] of around(sx, sz)) { const r = recordOf(i, j); if (r) catchUp(i, j, r, day); }
  const c = { dim: player.dimension, player, players, sx, sz, day, force };
  for (const t of TRADES()) try { if (t.look?.(c)) break; } catch (e) { if (!unloaded(e)) warnOnce(`floor-${t.id}`, e); }
  if (dirty) save();
}
export function floorStep() {
  if (!floorOn() || world.gameRules.mobGriefing === false) return;
  const players = overworld(), p = players[cursor++ % (players.length || 1)];
  if (p) look(p, players);
}

// ---- on and off
function begin() {
  if (timer !== undefined) return;
  ids();                                                       // the first questions are dear (9 and 14 ms on the server): ask them now, not in a look
  for (const p of overworld().slice(0, 1)) try { const { x, y, z } = p.location, a = { x: x - 12, y, z: z - 12 }, b = { x: x + 12, y: y + 16, z: z + 12 }; wild(p.dimension, a, b); free(p.dimension, a, b); crowns(p.dimension, a, b); carpentry(p.dimension, a, b, y); farFromMounds(x, z); } catch { /* not loaded */ }
  timer = system.runInterval(timed("floor", () => { try { floorStep(); } catch (e) { warnOnce("floor", e); } }), EVERY);
  for (const t of TRADES()) t.start?.();
}
export function setFloor(on) {
  load();
  if (on) { state.on = true; save(); begin(); return; }
  if (timer !== undefined) system.clearRun(timer);
  timer = undefined; jobs.length = 0;
  for (const t of TRADES()) t.stop?.();
  state = undefined; world.setDynamicProperty(KEY, undefined);
}
/** For whoever tests: as if n days had gone by with nobody there. */
export function skipDays(n) {
  load(); state.shift = (state.shift ?? 0) + n; save();
  if (world.gameRules.mobGriefing === false) return;
  const players = overworld(); for (const p of players) look(p, players, true);
}
export function tellFloor(player) {
  if (!floorOn()) return "§7The floor of the woods is switched off.";
  const r = recordOf(squareOf(player.location.x), squareOf(player.location.z)), day = today();
  if (!r) return "§7No floor here: it lives in the giant taiga of the overworld.";
  const words = TRADES().map((t) => t.tell?.(r, day)).filter(Boolean);
  return `§6The floor here§f, day ${day}: litter ${r.l} of ${DEEP}, ${r.f === undefined ? "never burnt" : `burnt on day ${r.f}`}. ${words.join(" ")}`;
}
export function floorCommand(text, player) {
  const say = (t) => { if (player) player.sendMessage(t); else console.warn(`[Idiotic] floor: ${t}`); }, [word, n] = text.trim().split(/\s+/);
  if (word === "on" || word === "off") { setFloor(word === "on"); return say(word === "on" ? "§6The floor of the woods is awake§f. Walk through a giant taiga." : "§7The floor of the woods is switched off. What lies there stays."); }
  if (!floorOn()) return say("§7The floor of the woods is switched off: §f/scriptevent qol:floor on");
  if (word === "day" && /^\d{1,3}$/.test(n ?? "")) { skipDays(Number(n)); return say(`§6${n} days later§f: day ${today()}.`); }
  if (!player) return say(`${Object.keys(records()).length} squares known, day ${today()}`);
  if (word === "log" && /^[1-5]$/.test(n ?? "")) return say(LOG.now(player, Number(n)));
  if (word === "log") return say(LOG.goTo(player));
  if (word === "fire") return say(FIRE.goTo(player));
  say(tellFloor(player));
}
export function initFloor() {
  for (const t of TRADES()) t.init?.();
  system.run(() => { try { if (floorOn()) begin(); } catch (e) { warnOnce("floor-start", e); } });
  system.afterEvents.scriptEventReceive.subscribe((e) => {
    if (e.id !== "qol:floor") return;
    try { floorCommand(e.message, e.sourceEntity?.typeId === "minecraft:player" ? e.sourceEntity : undefined); } catch (err) { warnOnce("floor-script", err); }
  });
}
