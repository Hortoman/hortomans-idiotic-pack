// Travelling herds: a herd is a record with a road, not animals. Where it is follows from the day alone, so a herd nobody sees costs nothing.
// Come near and a few of its heads become real, one at a time; go away and they are numbers again: the same animal, with its coat and its wounds. Off unless switched on; then nothing is added, removed or saved.
// The heads further off are drawn by a few things (qol:far_herd, tools/light/herd.py), seven animals each, that have no mind, no body to bump into, and are never saved.
// An animal that is somebody's (named, tamed, on a lead, ridden) leaves the herd for good and is never touched again.
import { world, system } from "@minecraft/server";
import { REGION, GROUND, chance } from "./nests.js";
import { mayEnter, walkers, CEILING } from "./ecosystem.js";
import { ceilingFor } from "./director.js";
import { getSpawnCfg, familyOfEntity, isProtectedEntity } from "./spawns.js";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";

const KEY = "qol:herds", MARK = "qol:herd_of", MAX_RECORDS = 150;
export const HERD_TAG = "qol_herd", COUNTRY = REGION * 4;      // one country, at most one herd
const EVERY = 20;                                              // ticks between looks: one player, one animal or one group at most
const IN = 48, OUT = 64, CLEAR = 24;                           // a herd wakes nearer than IN, an animal goes back further than OUT; nobody appears nearer than CLEAR
export const REAL = 5;                                         // guess: heads that are real at once
const SHARE = 0.7, RETURNS = 6;                                // guess: countries with a herd; days until a lost head is replaced
const KINDS = ["qol:look_diprotodon_adult", "qol:look_palorchestes_adult"], COATS = 5;
const DRAWN = { "qol:look_diprotodon_adult": "qol:far_herd" };  // who has a group to be drawn as; the others are only their real heads
const SIGHT = 96, APART = 44, HIDE = 36, MOST = 5;             // groups are put up nearer than SIGHT but not nearer than APART, and go when somebody is within HIDE; at most so many
const SPOTS = [[0, 0], [6, -3], [-6, 1], [3, 6], [-3, -6], [8, 2], [-8, -4]];   // where the seven stand, as in tools/light/herd.py

// ---- the record: { on, h: { "cx,cz": { s: { slot: [times real, health left or 0] }, x: { slot: day it was lost } } } }
let state, live = new Map(), groups = new Map(), cursor = 0;                       // live: "cx,cz|slot" -> entity
function load() {
  if (state) return state;
  try { state = JSON.parse(world.getDynamicProperty(KEY) ?? "{}"); } catch { state = {}; }
  state.h ??= {};
  return state;
}
function save() {
  const keys = Object.keys(state.h);
  for (let i = 0; i < keys.length - MAX_RECORDS; i++) if (![...live.keys()].some((k) => k.startsWith(keys[i] + "|"))) delete state.h[keys[i]];
  try { world.setDynamicProperty(KEY, JSON.stringify(state)); } catch (e) { warnOnce("herds-save", e); }
}
export const herdsOn = () => load().on === true;
export function setHerds(on) {
  for (const g of groups.values()) try { g.remove(); } catch { /* its land is gone, and so is it */ }
  load().on = !!on; live.clear(); groups.clear(); save(); walkers(on ? passedBy : null);
  if (on) for (const e of world.getDimension("overworld")?.getEntities({ tags: [HERD_TAG] }) ?? []) comesBack(e);   // left standing since it was switched off
}
export function forgetHerds() { state = undefined; live.clear(); groups.clear(); }
export const liveHeads = () => live;
export const drawnGroups = () => groups;
const recordOf = (key) => { const all = load().h, r = all[key] ?? { s: {}, x: {} }; delete all[key]; all[key] = r; return r; };

// ---- the road
/** The herd of a country, or null: kind, heads, and an oval road it walks in 24 to 48 days. */
export function herdOf(cx, cz) {
  const h = (n) => chance(cx, cz, 40 + n);
  if (h(0) >= SHARE) return null;
  return { key: `${cx},${cz}`, cx, cz, id: KINDS[Math.floor(h(1) * KINDS.length)], heads: 12 + Math.floor(h(2) * 29), turn: 24 + h(3) * 24, from: h(4) * Math.PI * 2,
    x: (cx + 0.5) * COUNTRY + (h(5) - 0.5) * 200, z: (cz + 0.5) * COUNTRY + (h(6) - 0.5) * 200, rx: 250 + h(7) * 250, rz: 250 + h(8) * 250 };
}
export const whereIs = (herd, day) => { const a = herd.from + (day / herd.turn) * Math.PI * 2; return { x: herd.x + Math.cos(a) * herd.rx, z: herd.z + Math.sin(a) * herd.rz }; };
export const now = () => world.getAbsoluteTime() / 24000;
/** Heads left today: a lost one is replaced after some days. */
export function headsOf(herd, day) { const x = load().h[herd.key]?.x ?? {}; return herd.heads - Object.values(x).filter((d) => day >= d && day - d < RETURNS).length; }
/** How much of a herd crossed a region that day, from 0 to 1. */
export function passedBy(rx, rz, day) {
  const herd = herdOf(Math.floor(rx / 4), Math.floor(rz / 4));
  if (!herd) return 0;
  for (const part of [0, 0.5]) { const p = whereIs(herd, day + part); if (Math.floor(p.x / REGION) === rx && Math.floor(p.z / REGION) === rz) return headsOf(herd, day) / 40; }
  return 0;
}

// ---- real and back
const flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const nearest = (at, players) => Math.min(Infinity, ...players.map((p) => flat(p.location, at)));
function owned(e) {
  if (isProtectedEntity(e)) return true;
  const has = (n) => { try { return e.getComponent(n); } catch { return undefined; } };
  return !!(has("minecraft:leashable")?.isLeashed || has("minecraft:riding") || has("minecraft:rideable")?.getRiders?.().length);
}
const markOf = (e) => { try { const [key, slot, times] = String(e.getDynamicProperty(MARK) ?? "").split("|"); return times ? { key, slot: Number(slot), times: Number(times) } : null; } catch { return null; } };
function letGo(e) { e.removeTag(HERD_TAG); e.setDynamicProperty(MARK, undefined); }
const healthOf = (e) => { const h = e.getComponent("minecraft:health"); return h && h.currentValue < h.effectiveMax ? Math.max(1, Math.round(h.currentValue * 10) / 10) : 0; };
const lost = (key, slot) => { recordOf(key).x[slot] = Math.floor(now()); delete recordOf(key).s[slot]; live.delete(`${key}|${slot}`); };

function ground(dim, x, z) {
  try {
    const top = dim.getTopmostBlock({ x: Math.floor(x), z: Math.floor(z) });
    if (!top || !GROUND.test(top.typeId)) return null;
    for (const up of [1, 2]) if (!dim.getBlock({ x: top.location.x, y: top.location.y + up, z: top.location.z })?.isAir) return null;
    return { x: top.location.x + 0.5, y: top.location.y + 1, z: top.location.z + 0.5 };
  } catch { return null; }                                     // reading a column that is not loaded throws
}
function wake(herd, player, players) {
  const cfg = getSpawnCfg(), day = now(), r = load().h[herd.key], heads = [...live].filter(([k]) => k.startsWith(herd.key + "|"));
  if (!cfg.enabled || cfg.off[familyOfEntity(herd.id)] || heads.length >= REAL) return false;
  let slot = 0;
  while (slot < herd.heads && (live.has(`${herd.key}|${slot}`) || (r?.x[slot] !== undefined && day >= r.x[slot] && day - r.x[slot] < RETURNS))) slot++;
  if (slot >= herd.heads || !mayEnter(herd.id, player, ceilingFor(player, CEILING)).ok) return false;
  const c = whereIs(herd, day), turn = Math.random() * Math.PI * 2, far = 2 + Math.random() * 10, at = ground(player.dimension, c.x + Math.cos(turn) * far, c.z + Math.sin(turn) * far);
  if (!at || nearest(at, players) < CLEAR) return false;
  const rec = recordOf(herd.key), was = rec.s[slot] ?? [0, 0], times = was[0] + 1;
  delete rec.x[slot]; rec.s[slot] = [times, was[1]]; save();     // written before it exists: a copy left behind by a crash has an older number
  const e = player.dimension.spawnEntity(herd.id, at);
  e.addTag(HERD_TAG); e.setDynamicProperty(MARK, `${herd.key}|${slot}|${times}`);
  try { e.setProperty("qol:look_coat", Math.floor(chance(herd.cx, herd.cz, 60 + slot) * COATS)); } catch { /* a kind with one coat */ }
  if (was[1]) e.getComponent("minecraft:health")?.setCurrentValue(was[1]);
  live.set(`${herd.key}|${slot}`, e);
  return true;
}
/** The heads that are not real, seven to a group, round the middle of the herd. One more, or false. */
function draw(herd, player, players) {
  if (!DRAWN[herd.id]) return false;
  const day = now(), c = whereIs(herd, day), most = Math.min(MOST, Math.floor((headsOf(herd, day) - REAL) / SPOTS.length)), dim = player.dimension;
  for (let n = 0; n < most; n++) {
    const k = `${herd.key}|${n}`, turn = herd.from + n * 2.4, far = 8 + n * 5, x = c.x + Math.cos(turn) * far, z = c.z + Math.sin(turn) * far, near = nearest({ x, z }, players);
    if (groups.has(k) || near < APART || near > SIGHT) continue;
    const feet = SPOTS.map(([a, b]) => ground(dim, x + a, z + b));   // on a slope each stands at its own height
    if (!feet[0] || feet.some((f) => !f || Math.abs(f.y - feet[0].y) > 6)) continue;
    const g = dim.spawnEntity(DRAWN[herd.id], feet[0]); groups.set(k, g); g.setRotation({ x: 0, y: 0 });
    feet.forEach((f, i) => g.setProperty(`qol:h${i}`, f.y - feet[0].y)); g.setProperty("qol:look_coat", n % COATS);
    return true;
  }
  return false;
}
function lookGroup(k, g, players) {
  if (!g.isValid) { groups.delete(k); return; }
  const near = nearest(g.location, players);
  if (near < HIDE || near > SIGHT + 16) { groups.delete(k); g.remove(); }
}
/** One animal of a herd: somebody's now, still here, or a number again. */
function look(k, e, players) {
  const [key, slot] = k.split("|");
  if (!e.isValid) { live.delete(k); return; }                  // its land was unloaded: should it come back later, comesBack() decides
  if (owned(e)) { letGo(e); lost(key, slot); save(); return; }
  const hp = healthOf(e), rec = recordOf(key);
  if (rec.s[slot]) rec.s[slot][1] = hp;
  if (nearest(e.location, players) <= OUT || e.getEffects?.().length) return;
  live.delete(k); save(); e.remove();
}
/** Land loads with one of ours on it. */
export function comesBack(e) {
  const m = herdsOn() && e.isValid && e.hasTag(HERD_TAG) ? markOf(e) : null;
  if (!m) return;
  const k = `${m.key}|${m.slot}`, times = load().h[m.key]?.s[m.slot]?.[0] ?? 0;
  if (live.get(k) === e) return;
  if (owned(e)) { letGo(e); if (m.times >= times && !live.has(k)) { lost(m.key, m.slot); save(); } return; }
  if (m.times < times || live.get(k)?.isValid) { e.remove(); return; }   // it has been seen elsewhere since: this is the old copy
  recordOf(m.key).s[m.slot] = [m.times, healthOf(e)]; live.set(k, e);
}

let linked = false;
export function herdStep(players) {
  if (!herdsOn()) return;
  if (!linked) { linked = true; walkers(passedBy); }           // switched on in an earlier session
  const all = (players ?? world.getAllPlayers()).filter((p) => p.dimension.id === "minecraft:overworld");
  if (!all.length) return;
  for (const [k, e] of [...live]) try { look(k, e, all); } catch (err) { live.delete(k); warnOnce("herds-look", err); }
  for (const [k, g] of [...groups]) try { lookGroup(k, g, all); } catch (err) { groups.delete(k); warnOnce("herds-group", err); }
  const p = all[cursor++ % all.length], cx = Math.floor(p.location.x / COUNTRY), cz = Math.floor(p.location.z / COUNTRY), herd = herdOf(cx, cz);   // a road never leaves its country
  if (!herd) return;
  const far = flat(whereIs(herd, now()), p.location);
  if (far < SIGHT + 28 && draw(herd, p, all)) return;
  if (far < IN) wake(herd, p, all);
}
export function tellHerd(player) {
  const cx = Math.floor(player.location.x / COUNTRY), cz = Math.floor(player.location.z / COUNTRY), herd = herdOf(cx, cz);
  if (!herdsOn() || !herd) { player.sendMessage(herdsOn() ? "§7No herd walks this country." : "§7Travelling herds are switched off."); return; }
  const at = whereIs(herd, now());
  player.sendMessage(`§6A herd of ${headsOf(herd, now())}§f (${herd.id.replace(/^qol:look_|_adult$/g, "")}) is at ${Math.round(at.x)}, ${Math.round(at.z)}; ${[...live.keys()].filter((k) => k.startsWith(herd.key + "|")).length} are real.`);
}
export function initHerds() {
  system.runInterval(timed("herds", () => { try { herdStep(); } catch (e) { warnOnce("herds", e); } }), EVERY);
  world.afterEvents.entityLoad.subscribe((ev) => { try { comesBack(ev.entity); } catch (e) { warnOnce("herds-load", e); } });
  world.afterEvents.entityDie.subscribe((ev) => { try { if (!herdsOn()) return; const m = markOf(ev.deadEntity); if (m) { lost(m.key, m.slot); save(); } } catch (e) { warnOnce("herds-die", e); } });
  system.afterEvents.scriptEventReceive.subscribe((e) => {
    if (e.id !== "qol:herds") return;
    try { if (/^(on|off)$/.test(e.message)) setHerds(e.message === "on"); if (e.sourceEntity?.typeId === "minecraft:player") tellHerd(e.sourceEntity); } catch (err) { warnOnce("herds-script", err); }
  });
}
