// The first trade of the floor (floor.js): termites live in one log and turn it into black earth where five small trees come up.
// The floor lays the log itself and eats only what it laid: every block is known by its place, and one that is no longer what the floor put there belongs to the player.
// In the record: r.log = [stage on the ground, stage worked out, day it reached it, x, y, z, way]; x y z is the middle of its bottom row, y the first free height. r.log = 0: somebody took it.
import { world, system } from "@minecraft/server";
import { mayEnter } from "./ecosystem.js";
import { warnOnce } from "./util.js";
import { SQUARE, SIGN, TAG, squareOf, recordOf, records, touch, changed, today, luck, resting, rest, floorOn, overworld, around, isWood, wild, free, crowns, trunks, logsIn, carpentry, farFromMounds, watched, groundAt, sortOf, sign, put, strew, sprout, later, soon, save, unloaded } from "./floor.js";
import { inStretch } from "./floor_fire.js";

export const SOUND = 1, LIVED = 2, SOFTENED = 3, EARTH = 4, TREES = 5;
const NAMES = ["gone", "sound", "lived in", "soft", "black earth", "young trees"];
const STAY = 3;                                                // guess: days in each stage; the last one stays
const AWAY = 10;                                               // guess: days without termites after one was killed
const OUT = 800, CAST = ["qol:look_termite_jaws", "qol:look_termite_worker", "qol:look_termite_worker"];   // ticks they stay out; never more than these three alive
const MENDED = 4;                                             // guess: holes they close after one visit
const NEAR = 28, FAR = 72, CLOSE = 10, EDGE = 14, TURNS = 5, SPOTS = 4;       // where a log may be laid, how near one may stand when it ages, how far from the edge of its square, ticks a search lasts, spots asked in each
const WOOD = "minecraft:spruce_log", PLUG = "minecraft:packed_mud", MUD = "minecraft:mud", AIR = "minecraft:air", TREE = "minecraft:spruce_sapling", FERN = "minecraft:fern";
const PARTS = 5;                                               // ticks a change takes
const HALF = 4;                                                // the log is nine long, three wide and three high, without its upper edges, and hollow

// ---- what each stage looks like: "u,v,h" (along, across, up) to a block. The trades' side is +v.
const shapes = [];
function shape(stage) {
  if (shapes[stage]) return shapes[stage];
  const m = new Map(), set = (u, v, h, id) => m.set(`${u},${v},${h}`, id);
  const ring = (u, solid) => { for (const v of [-1, 0, 1]) set(u, v, 0, WOOD); set(u, -1, 1, WOOD); set(u, 1, 1, WOOD); set(u, 0, 2, WOOD); set(u, 0, 1, solid ? WOOD : AIR); };
  if (stage >= SOUND && stage <= SOFTENED) for (let u = -HALF; u <= HALF; u++) ring(u, Math.abs(u) === HALF);
  if (stage === LIVED || stage === SOFTENED) for (let u = 0; u <= 3; u++) { set(u, 2, 1, sign("holes", "back")); set(u, 2, 0, sign("pellets")); }
  if (stage === SOFTENED) {                                    // it caves in where they live: one looks into the hollow
    for (const u of [1, 2]) { set(u, 1, 1, AIR); set(u, 0, 2, AIR); m.delete(`${u},2,1`); set(u, 0, 0, MUD); }
    set(3, 0, 2, AIR); set(1, 1, 0, MUD); for (const u of [-3, -2, -1]) set(u, 0, 3, "minecraft:moss_carpet");
  }
  if (stage >= EARTH) {                                        // both ends still say that this was a log
    ring(-HALF, true); set(HALF, -1, 0, WOOD); set(HALF, 0, 0, WOOD); set(HALF, 1, 0, WOOD);
    for (let u = 1 - HALF; u < HALF; u++) { for (const v of [-1, 0, 1]) set(u, v, -1, MUD); set(u, 0, 0, MUD); }
    for (const u of [-2, 0, 2]) set(u, 2, 0, sign("soil"));
  }
  if (stage === TREES) { for (const u of [-3, -1, 1, 3]) set(u, 0, 1, TREE); set(0, 1, 0, TREE); for (const [u, v] of [[-2, -1], [2, 1], [1, -1]]) set(u, v, 0, FERN); }
  return (shapes[stage] = m);
}
// way: 0 and 1 lie along x with the trades' side to the south or north, 2 and 3 along z with it to the east or west
const at = ([, , , x, y, z, way], u, v, h) => { const s = way % 2 ? -v : v; return way < 2 ? { x: x + u, y: y + h, z: z + s } : { x: x + s, y: y + h, z: z + u }; };
const local = ([, , , x, y, z, way], p) => { const a = p.x - x, b = p.z - z, [u, s] = way < 2 ? [a, b] : [b, a]; return `${u},${way % 2 ? -s : s},${p.y - y}`; };
const BACK = ["north", "south", "west", "east"];               // where the wood is, seen from a plate on the trades' side
const real = (log, spec) => (spec === WOOD ? { id: WOOD, states: { pillar_axis: log[6] < 2 ? "x" : "z" } } : typeof spec === "string" ? { id: spec } : spec.states["qol:side"] === "back" ? sign("holes", BACK[log[6]]) : spec);
const idOf = (spec) => (typeof spec === "string" ? spec : spec?.id);
const cells = (m) => [...m].map(([k, spec]) => [k, ...k.split(",").map(Number), spec]);
/** Still what the floor put there? A hole that was mended counts as wood. */
const ours = (block, spec) => { const id = block?.typeId; return id === idOf(spec) || (spec === WOOD && id === PLUG); };
const span = (log, side, down, up, end = side) => { const a = at(log, -HALF - end, -1 - side, 0), b = at(log, HALF + end, 1 + side, 0), y = log[4]; return [{ x: Math.min(a.x, b.x), y: y - down, z: Math.min(a.z, b.z) }, { x: Math.max(a.x, b.x), y: y + up, z: Math.max(a.z, b.z) }]; };

const plans = new Map();
/** What differs between two stages, from below, so that a plant finds its earth: [u, v, h, what was there, what comes, lies or hangs]. Worked out once. */
function plan(from, to) {
  const k = `${from} ${to}`; if (plans.has(k)) return plans.get(k);
  const old = shape(from), now = shape(to), out = [];
  for (const [key, u, v, h] of [...cells(old), ...cells(now).filter(([q]) => !old.has(q))].sort((a, b) => a[3] - b[3])) {
    const was = old.get(key), want = now.get(key) ?? (h < 0 ? undefined : AIR);
    if (want !== undefined && JSON.stringify(was) !== JSON.stringify(want)) out.push([u, v, h, was, want, idOf(want) !== SIGN ? 0 : want.states["qol:side"] === "back" ? 2 : 1]);
  }
  plans.set(k, out); return out;
}
/** Changes the log on the ground from one stage to another: part 0 of the work to the last, a tick apart, from below. Returns how many blocks changed. */
function change(dim, log, from, to, part) {
  const all = plan(from, to), size = Math.ceil(all.length / PARTS); let n = 0;
  for (const [u, v, h, was, want, hangs] of all.slice(part * size, (part + 1) * size)) {
    const p = at(log, u, v, h), b = dim.getBlock(p); if (!b) continue;
    const s = sortOf(b.typeId), plain = h < 0 ? s.ground : s.soft;
    if (!(was === undefined ? plain : ours(b, was))) continue;
    if (want === TREE || want === FERN) { if (!b.isAir) b.setType(AIR); sprout(dim, p.x, p.y, p.z, want, MUD); }
    else if (hangs && dim.getBlock(hangs === 2 ? at(log, u, 1, h) : { ...p, y: p.y - 1 })?.isAir) { if (!b.isAir) b.setType(AIR); }      // nothing to lie on or hang from
    else if (idOf(want) !== b.typeId || typeof want !== "string") put(b, real(log, want));
    n++;
  }
  return n;
}
/** How much of its wood is still there, from 0 to 1. */
function left(dim, log) { let all = 0, there = 0; for (const [, u, v, h, spec] of cells(shape(log[0]))) if (spec === WOOD) { all++; if (ours(dim.getBlock(at(log, u, v, h)), spec)) there++; } return all ? there / all : 0; }
/** Somebody took the log: its marks go too, and this square has no log any more. */
function giveUp(dim, r) { for (const [, u, v, h, spec] of cells(shape(r.log[0]))) if (idOf(spec) === SIGN) { const b = dim.getBlock(at(r.log, u, v, h)); if (b?.typeId === SIGN) b.setType(AIR); } r.log = 0; delete r.q; changed(); }

/** Litter round the log as deep as the record says, and none on the black earth: jobs of one row each. */
function litterRound(dim, r) {
  const log = [...r.log], deep = r.l, bare = log[0] >= EARTH, laid = shape(log[0]);
  return [-4, -3, -2, -1, 0, 1, 2, 3, 4].map((v) => () => {
    for (let u = -HALF - 3; u <= HALF + 3; u++) {
      if (Math.abs(u) <= HALF && (Math.abs(v) <= 1 || (v === 2 && laid.has(`${u},2,0`)))) continue;
      const p = at(log, u, v, 0); strew(dim, p.x, p.y, p.z, deep, bare && Math.abs(u) <= HALF && Math.abs(v) <= 2);
    }
  });
}
const after = (f) => Array.from({ length: PARTS - 1 }, (_, k) => () => f(k + 1));

// ---- laying one
/** Neighbours are never alike: beside an inhabited log there is always one that is black earth already. */
const firstStage = (sx, sz) => { const rare = luck(sx, sz, 11) < 0.25; return (sx + sz) % 2 ? (rare ? EARTH : TREES) : rare ? SOUND : LIVED; };
const heightOf = (dim, x, z) => { const b = dim.getTopmostBlock({ x, z }), s = sortOf(b.typeId); return s.soft ? b.location.y : s.ground ? b.location.y + 1 : undefined; };
/** The height of the ground, if there is some with no crown right over it. */
function clearing(dim, x, z) { const y = heightOf(dim, x, z); return y === undefined || crowns(dim, { x: x - 2, y, z: z - 2 }, { x: x + 2, y: y + 3, z: z + 2 }) ? undefined : y; }
/** The ways a log could lie at this spot, as records: along x for turn 0 and 1, along z for 2 and 3. None on a slope. Throws where land is not loaded, like all that follows. */
export function ways(dim, x, y, z, turn, stage, day) {
  if (!isWood(dim, x, y, z)) return [];
  const heights = new Map(), top = (p) => { const k = p.x * 4096 + p.z; if (!heights.has(k)) heights.set(k, heightOf(dim, p.x, p.z)); return heights.get(k); };
  return [0, 1].map((k) => [stage, stage, day, x, y, z, turn & 2 | ((turn + k) & 1)]).filter((log) => {
    let uneven = 0, hidden = 0;                                // it may sink in by one or lie on up to two of earth; two of its four heaps must show
    for (let u = -HALF; u <= HALF; u++) for (let v = -1; v <= 2; v++) {
      const h = top(at(log, u, v, 0));
      if (v === 2) { if (u >= 0 && u < 4 && h !== y && ++hidden > 2) return false; }
      else if (h === undefined || h < y - 2 || h > y + 1 || (h !== y && ++uneven > 12)) return false;
    }
    return true;
  });
}
/** Is there room? No trunk within two blocks and no leaf that touches it, not even by a corner: whoever fells trees with one stroke must never take the log along. In a dense wood more room than that is hardly ever found (tests/floor_find.mjs). */
export const roomy = (dim, log) => free(dim, ...span(log, 0, -1, 4)) && !crowns(dim, ...span(log, 1, 0, 4)) && !trunks(dim, ...span(log, 2, 0, 5));
/** Nothing built within 8 blocks? */
export const lonely = (dim, log) => { const wide = span(log, 8, 4, 12); return wild(dim, ...wide) && !carpentry(dim, ...wide, log[4] + 1); };
/** Lays a log that fits, part by part: first the earth under it. */
export function lay(dim, log, part) {
  if (!part) for (let u = -HALF; u <= HALF; u++) for (const v of [-1, 0, 1]) for (const h of [-2, -1]) { const b = dim.getBlock(at(log, u, v, h)); if (b && sortOf(b.typeId).soft) b.setType("minecraft:podzol"); }
  return change(dim, log, 0, log[0], part);
}
shapes[0] = new Map();
/** For the scene of the zoo's hall (lab_scenes.js), on any ground: brings a log of no record to a stage, the way it ages in the woods. Returns how much of it stands there, from 0 to 1. */
export function logStage(dim, log, stage) {
  for (let k = 0; k < PARTS; k++) if (log[0]) change(dim, log, log[0], stage, k); else lay(dim, [stage, ...log.slice(1)], k);
  log[0] = stage; const all = cells(shape(stage)); return all.filter(([, u, v, h, spec]) => ours(dim.getBlock(at(log, u, v, h)), spec)).length / all.length;
}
const inner = (v) => { const a = v - squareOf(v) * SQUARE; return a >= EDGE && a < SQUARE - EDGE; };
/** Many spots at random, cheap questions first: most land here is slope or trees. Only a few questions for each tick. */
function layNear(c) { for (let n = 0; n < TURNS; n++) later(() => seek(c)); }
function seek(c) {
  const { x, y: eye, z } = c.player.location, taken = (i, j) => recordOf(i, j)?.log !== undefined;
  for (let n = 0; n < SPOTS; n++) {
    const turn = Math.random() * Math.PI * 2, d = NEAR + Math.random() * (FAR - NEAR), a = Math.floor(x + Math.cos(turn) * d), b = Math.floor(z + Math.sin(turn) * d), i = squareOf(a), j = squareOf(b);
    if (!inner(a) || !inner(b) || taken(i, j) || inStretch(a, b) || watched(c.players, a, eye, b, NEAR)) continue;
    if (!c.dim.isChunkLoaded({ x: a, y: eye, z: b })) continue;                                    // a refused question costs seventy times a good one
    const y = clearing(c.dim, a, b); if (y === undefined) continue;
    let log; const side = Math.floor(Math.random() * 4);
    // along x, then along z, then what stands near, then the log: a tick for each
    const lie = (q) => { if (log || taken(i, j)) return; log = ways(c.dim, a, y, b, q, firstStage(i, j), c.day).find((l) => roomy(c.dim, l)); if (log) soon(settle); };
    const settle = () => { if (lonely(c.dim, log) && farFromMounds(a, b)) soon(begin); };
    const begin = () => {
      if (taken(i, j) || watched(overworld(), a, y, b, NEAR)) return;
      const r = touch(i, j); lay(c.dim, log, 0); r.log = log; save(); soon(...after((k) => lay(c.dim, log, k)), ...litterRound(c.dim, r));
    };
    later(() => lie(side)); later(() => lie((side + 2) % 4));
    return;
  }
}
/** The ring of spots round a player, the nearest first and those before his eyes before the others. */
function* spotsRound(player, from, to) { const { x, z } = player.location, v = player.getViewDirection(), ahead = Math.atan2(v.z, v.x); for (let d = from; d <= to; d += 2) for (let n = 0; n < 16; n++) { const a = ahead + Math.ceil(n / 2) * (n % 2 ? 1 : -1) * Math.PI / 8; yield [Math.floor(x + Math.cos(a) * d), Math.floor(z + Math.sin(a) * d)]; } }
/** For whoever tests: a log at this stage near the player, at once and before his eyes. One that lies near is brought to it; else the first place that is good. All that asks for wild land still holds. */
function logNow(player, stage) {
  const dim = player.dimension, a = player.location; if (dim.id !== "minecraft:overworld") return "§7Logs lie in the giant taiga of the overworld.";
  const close = Object.entries(records()).filter(([k, r]) => r.log && !open.has(k)).map(([, r]) => [Math.hypot(r.log[3] - a.x, r.log[5] - a.z), r]).filter(([d]) => d < SQUARE / 2).sort((p, q) => p[0] - q[0])[0]?.[1];
  const say = (log) => `§6A log§f: ${NAMES[stage]}, ${Math.round(Math.hypot(log[3] - a.x, log[5] - a.z))} blocks away, at ${log[3]} ${log[4]} ${log[5]}.`;
  if (close) { const was = close.log[0]; for (let k = 0; k < PARTS; k++) change(dim, close.log, was, stage, k); close.log.splice(0, 3, stage, stage, today()); save(); soon(...litterRound(dim, close)); return say(close.log); }
  let wood = false;
  for (const [x, z] of spotsRound(player, 7, 40)) try {
    const i = squareOf(x), j = squareOf(z); if (!inner(x) || !inner(z) || recordOf(i, j)?.log || !dim.isChunkLoaded({ x, y: a.y, z }) || inStretch(x, z)) continue;
    const y = clearing(dim, x, z); if (y === undefined) { wood ||= isWood(dim, x, a.y, z); continue; }
    wood ||= isWood(dim, x, y, z);
    const log = [0, 2].flatMap((q) => ways(dim, x, y, z, q, stage, today())).find((l) => roomy(dim, l)); if (!log || !lonely(dim, log) || !farFromMounds(x, z)) continue;
    const r = touch(i, j); for (let k = 0; k < PARTS; k++) lay(dim, log, k); r.log = log; save(); soon(...litterRound(dim, r)); return say(log);
  } catch (e) { if (!unloaded(e)) throw e; }
  return wood ? "§7No room here: too many trees, too steep, or something built. Go on for a few steps and ask again." : "§7Logs lie in the giant taiga only: §f/locate biome minecraft:mega_taiga";
}

// ---- days
function day(r, c) {
  if (!r.log) return;
  if (r.log[2] > c.day) r.log[2] = c.day;                      // the clock was set back
  if (resting(r, "log", c.day)) { r.log[2]++; return; }        // without termites a log stays as it is
  if (r.log[1] < TREES && c.day - r.log[2] >= STAY) { r.log[1]++; r.log[2] = c.day; }
}
/** Brings one log near the player up to its stage. */
function ageNear(c) {
  for (const [i, j] of around(c.sx, c.sz)) {
    const r = recordOf(i, j), log = r?.log; if (!log || log[0] >= log[1] || open.has(`${i},${j}`)) continue;
    if (Math.hypot(log[3] - c.player.location.x, log[5] - c.player.location.z) > FAR || watched(c.players, log[3], log[4], log[5], CLOSE) && !c.force) continue;
    try {
      const near = span(log, 3, 1, 4);
      if (!wild(c.dim, ...near, [SIGN, PLUG])) continue;       // something stands beside it: it may be part of a house by now
      const own = shape(log[0]); if (logsIn(c.dim, ...span(log, 2, 0, 4)).some((p) => own.get(local(log, p)) !== WOOD)) continue;      // no trunk stood this near when it was laid
      if (left(c.dim, log) < 0.5) { giveUp(c.dim, r); return true; }
      const from = log[0], to = log[1]; change(c.dim, log, from, to, 0); log[0] = to; changed(); soon(...after((k) => change(c.dim, log, from, to, k)), ...litterRound(c.dim, r));
      if (!c.force) return true;
    } catch (e) { if (!unloaded(e)) throw e; }
  }
  return false;
}

// ---- opening one
const open = new Map();                                        // square -> { dim, log, until, holes, ids }
const alive = (id) => { try { const e = world.getEntity(id); return e?.isValid ? e : undefined; } catch { return undefined; } };
const drop = (id) => { try { alive(id)?.remove(); } catch { /* unloaded: it goes when its land loads again */ } };
const tagged = (dim) => dim.getEntities({ tags: [TAG] });
const middle = (p) => ({ x: p.x + 0.5, y: p.y + 0.05, z: p.z + 0.5 });
/** The log whose wood is, or was, at p: [square, record], or undefined. */
function logAt(p) {
  const i = squareOf(p.x), j = squareOf(p.z), r = recordOf(i, j);
  return r?.log && shape(r.log[0]).get(local(r.log, p)) === WOOD ? [`${i},${j}`, r] : undefined;
}
function knock(o) { const p = middle(o.home); for (const t of [1, 4, 7]) system.runTimeout(() => { try { o.dim.playSound("hit.wood", p, { pitch: 1.7, volume: 0.9 }); } catch { /* */ } }, t); }
export function openLog(player, p) {
  const found = logAt(p); if (!found) return false;
  const [k, r] = found, dim = player.dimension, log = r.log, was = open.get(k);
  if (left(dim, log) < 0.5) { shut(k, false); giveUp(dim, r); return false; }
  if (was) { if (was.holes.length < MENDED) was.holes.push(p); return true; }
  if ((log[0] !== LIVED && log[0] !== SOFTENED) || resting(r, "log", today())) return false;
  const [u] = local(log, p).split(",").map(Number), near = Math.max(1 - HALF, Math.min(HALF - 1, u)), home = at(log, near, 0, 1);
  const o = { dim, log, home, until: system.currentTick + OUT, holes: [p], ids: [], beat: 0 }; open.set(k, o);
  if (!tagged(dim).length && mayEnter(CAST[0], player).ok) CAST.forEach((id, n) => system.runTimeout(() => {      // somebody else has them out: here one only hears them. One for each tick
    if (open.get(k) !== o) return;
    try { const m = dim.spawnEntity(id, middle(at(log, Math.max(1 - HALF, Math.min(HALF - 1, near + [0, 1, -1][n])), 0, 1))); m.addTag(TAG); o.ids.push(m.id); } catch (e) { if (!unloaded(e)) warnOnce("floor-cast", e); }
  }, n + 1));
  for (const t of [6, 10]) system.runTimeout(() => { try { alive(o.ids[0])?.triggerEvent("qol:look_move"); } catch { /* */ } }, t);      // twice: jaws, then the drumming
  const step = () => {
    if (open.get(k) !== o) return;
    if (system.currentTick >= o.until) return shut(k);
    if (o.beat++ % 4 === 0) knock(o);
    system.runTimeout(step, 10);
  };
  step(); return true;
}
/** They are in again: the animals go, and the holes made meanwhile are closed with their own paste. */
function shut(k, mend = true) {
  const o = open.get(k); if (!o) return; open.delete(k); o.ids.forEach(drop);
  if (mend) for (const p of o.holes) try {
    const b = o.dim.getBlock(p); if (b?.isAir && !overworld().some((q) => Math.hypot(q.location.x - p.x - 0.5, q.location.y + 0.9 - p.y - 0.5, q.location.z - p.z - 0.5) < 1.7)) b.setType(PLUG);
  } catch { /* unloaded: the hole stays, as any other a player made */ }
}
function hurt(id, dead) {
  for (const [k, o] of open) if (o.ids.includes(id)) { o.until = Math.min(o.until, system.currentTick + 20); if (dead) { const r = records()[k]; if (r) rest(r, "log", today() + AWAY); } }
}
const sweep = () => { const kept = new Set([...open.values()].flatMap((o) => o.ids)); try { for (const e of tagged(world.getDimension("overworld"))) if (!kept.has(e.id)) e.remove(); } catch (e) { warnOnce("floor-sweep", e); } };
const guard = (name, f) => (e) => { try { f(e); } catch (err) { warnOnce(name, err); } };

export const LOG = {
  id: "log", day,
  look(c) { if (ageNear(c)) return true; if (!c.force) layNear(c); return false; },
  start() { for (const [a, b] of [[0, SOUND], [0, LIVED], [0, EARTH], [0, TREES], [SOUND, LIVED], [LIVED, SOFTENED], [SOFTENED, EARTH], [EARTH, TREES]]) plan(a, b); sweep(); },      // now, and not in a look
  stop() { for (const k of [...open.keys()]) shut(k, false); sweep(); },
  init() {
    world.afterEvents.playerBreakBlock.subscribe(guard("floor-open", (e) => { if (floorOn() && e.block.dimension.id === "minecraft:overworld" && [WOOD, PLUG].includes(e.brokenBlockPermutation.type.id)) openLog(e.player, e.block.location); }));
    world.afterEvents.entityHurt.subscribe(guard("floor-hurt", (e) => { if (open.size) hurt(e.hurtEntity.id, false); }));
    world.afterEvents.entityDie.subscribe(guard("floor-die", (e) => { if (open.size) hurt(e.deadEntity.id, true); }));
    // Also while the floor is off: nothing of ours stays in land that was not loaded when it was switched off.
    world.afterEvents.entityLoad.subscribe(guard("floor-load", (e) => { if (e.entity.hasTag(TAG) && ![...open.values()].some((o) => o.ids.includes(e.entity.id))) e.entity.remove(); }));
  },
  tell(r, now) {
    if (!r.log) return r.log === 0 ? "No log: somebody took it." : "No log yet: walk on, one is laid where nobody looks and the ground is good.";
    const [s, w, t, x, y, z] = r.log;
    return `Log at ${x} ${y} ${z}: ${NAMES[s]}, ${now - t} days${w > s ? `, will be ${NAMES[w]} when nobody looks` : ""}${resting(r, "log", now) ? `, no termites until day ${r.q.log}` : ""}.`;
  },
  now: logNow,
  goTo(player) {
    const a = player.location, all = player.dimension.id === "minecraft:overworld" ? Object.values(records()).filter((r) => r.log).map((r) => r.log) : [];
    const log = all.sort((p, q) => Math.hypot(p[3] - a.x, p[5] - a.z) - Math.hypot(q[3] - a.x, q[5] - a.z))[0];
    if (!log) return "§7No log yet. Walk through a giant taiga for a minute: §f/locate biome minecraft:mega_taiga";
    const p = at(log, 1, 6, 0); let y = log[4]; try { y = groundAt(player.dimension, p.x, y, p.z) ?? y + 1; } catch { y++; }
    player.teleport({ x: p.x + 0.5, y, z: p.z + 0.5 }, { facingLocation: { x: log[3] + 0.5, y: log[4] + 1, z: log[5] + 0.5 } });
    return `§6A log§f: ${NAMES[log[0]]}.`;
  },
};
