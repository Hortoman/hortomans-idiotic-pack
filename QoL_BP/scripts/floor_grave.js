// The second trade of the floor (floor.js): a small wild animal that dies in the giant taiga leaves a body; it sinks in its first night, and two days later ferns stand in a ring of turned soil.
// In the record: r.grave = [[step on the ground, hour it died, x, y, z, way it lies], ...]; y is the first free height. A step is worked out from the hour when somebody is near: no day() is needed.
// The place for the burying beetle, once it has a body: a grave begins at the end of layAt(), gravesNear() says where one lies, and it ends in advance(), at RING.
import { world, system, BlockVolume } from "@minecraft/server";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";
import { SIGN, squareOf, recordOf, records, touch, changed, save, today, floorOn, around, isWood, wild, logsIn, carpentry, farFromMounds, watched, groundAt, sortOf, sign, put, sprout, later, soon, unloaded } from "./floor.js";
import { BARK } from "./floor_fire.js";

export const CARCASS = "qol:floor_carcass";
// Small, from the game's own files (1.26.71): no wider than .6 and no higher than 1 as it stands, at most 6 health when grown. The size alone will not do: a wolf is as big as a chicken. The young of the two hunters that size count, and no wolf.
export const SMALL = new Map([...["rabbit", "chicken", "bat", "parrot"].map((n) => [`minecraft:${n}`, "all"]), ["qol:shrew", "all"], ["minecraft:fox", "young"], ["minecraft:ocelot", "young"]]);
export const BODY = 1, SUNK = 2, HALF = 3, LEAVES = 11, LOW = 12, RING = 13, FERNS = 14;      // between HALF and LEAVES one plate of litter comes up for each step
const DUE = [[59, FERNS], [11, RING], [8, LOW], [5, LEAVES], [4, HALF], [2, SUNK]];          // guess: hours of the game after it begins to sink
const DUSK = 13, REST = 10;                                    // it begins to sink at dusk; guess: days until a finished ring is forgotten and another may lie there
const APART = 10, FROM_LOG = 12, PER_SQUARE = 2, MOST = 60;    // blocks between two, from the middle of a log; how many in a square and in the whole record
const PAUSE = 400, ASKED = 8, FALLEN = 22;                     // ticks until the same place is asked again, places at once, and ticks until the animal that fell is gone (20 on the server)
const FAR = 72, CLOSE = 10, HOUSE = 8, STRAY = 20, HOME = "qol_home", AIR = "minecraft:air", LITTER = "minecraft:leaf_litter", FERN = "minecraft:fern";
const TAKES = new Set([AIR, LITTER, "minecraft:short_grass"]), EARTH = /^minecraft:(grass_block|podzol|dirt|coarse_dirt|mycelium|moss_block)$/;
const ROUND = [[-1, -1], [0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0]], SPOTS = [...ROUND, [2, 0], [-2, 0], [0, 2], [0, -2], [2, 2], [2, -2], [-2, 2], [-2, -2], [3, 0], [-3, 0], [0, 3], [0, -3]];
const NAMES = (s) => (s <= BODY ? "a small body" : s < HALF ? "sinking" : s < LOW ? "half sunk" : s < RING ? "nearly gone" : s < FERNS ? "a ring of soil" : "ferns in the ring");

const hour = () => today() * 24 + Math.floor(world.getTimeOfDay() / 1000);
const begins = (g) => (g[1] % 24 < DUSK ? g[1] - (g[1] % 24) + DUSK : g[1]);
const due = (g, now) => DUE.find(([h]) => now - begins(g) >= h)?.[1] ?? BODY;
const deep = (step) => (step < SUNK ? 0 : step < HALF ? 1 : step < LOW ? 2 : 3);
const body = (g, step) => ({ id: CARCASS, states: { "qol:deep": deep(step), "qol:turn": g[5] } });
/** The graves nearer than `reach`, as [record, grave]. */
export const gravesNear = (x, z, reach) => around(squareOf(x), squareOf(z)).flatMap(([i, j]) => { const r = recordOf(i, j); return (r?.grave ?? []).filter((g) => Math.hypot(g[2] - x, g[4] - z) < reach).map((g) => [r, g]); });
const logNear = (x, z) => around(squareOf(x), squareOf(z)).some(([i, j]) => { const l = recordOf(i, j)?.log; return l && Math.hypot(l[3] - x, l[5] - z) < FROM_LOG; });
function forget(r, g) { r.grave = r.grave.filter((o) => o !== g); if (!r.grave.length) delete r.grave; changed(); }

// ---- the land round one grave
/** Where something of ours may lie beside it: litter, short grass or air on natural ground, at most one up or down. */
function place(dim, [, , x, y, z], [a, b]) {
  const h = groundAt(dim, x + a, y, z + b); if (h === undefined || Math.abs(h - y) > 1) return undefined;
  const at = dim.getBlock({ x: x + a, y: h, z: z + b }); return TAKES.has(at.typeId) ? at : undefined;
}
const isSoil = (b) => b?.typeId === SIGN && b.permutation.getState("qol:mark") === "soil" && b.permutation.getState("qol:side") === "ground";
function soil(dim, [, , x, y, z], [a, b]) { for (const h of [y, y + 1, y - 1]) { const at = dim.getBlock({ x: x + a, y: h, z: z + b }); if (isSoil(at)) return at; } return undefined; }
const trunks = (dim, x, y, z) => logsIn(dim, { x: x - 1, y, z: z - 1 }, { x: x + 1, y: y + 2, z: z + 1 }).length > 0;
/** Is it as we left it, with nothing built beside it and nothing on it? */
function still(dim, g) {
  const [step, , x, y, z] = g, here = dim.getBlock({ x, y, z });
  if (step < RING ? here?.typeId !== CARCASS : ROUND.filter((c) => soil(dim, g, c)).length < 3) return false;
  return sortOf(dim.getBlock({ x, y: y + 1, z }).typeId).soft && wild(dim, { x: x - 2, y: y - 1, z: z - 2 }, { x: x + 2, y: y + 3, z: z + 2 }, [SIGN, CARCASS, BARK]) && !trunks(dim, x, y, z) && !logNear(x, z);
}
function giveUp(dim, r, g) {
  const b = dim.getBlock({ x: g[2], y: g[3], z: g[4] }); if (b?.typeId === CARCASS) b.setType(AIR);
  if (g[0] === RING) for (const c of ROUND) soil(dim, g, c)?.setType(AIR);
  forget(r, g);
}
/** Changes a grave on the ground from its step to another. */
function advance(dim, g, to) {
  const from = g[0], [, , x, y, z, turn] = g, here = dim.getBlock({ x, y, z }); g[0] = to; changed();
  if (to < RING && deep(from) !== deep(to)) put(here, body(g, to));
  if (to < RING) for (let k = Math.max(from, HALF); k < Math.min(to, LEAVES); k++) { const b = place(dim, g, ROUND[k - HALF]); if (b) put(b, { id: LITTER, states: { growth: 3 } }); }
  if (from < RING && to >= RING) {
    here.setType(AIR);
    for (const c of ROUND) { const b = place(dim, g, c); if (b) put(b, sign("soil")); }
  }
  if (to === FERNS) for (const c of [[0, 0], ROUND[turn], ROUND[turn + 3], ROUND[(turn + 6) % 8]]) {
    const b = c[0] || c[1] ? soil(dim, g, c) : place(dim, g, c), under = b && dim.getBlock({ ...b.location, y: b.location.y - 1 })?.typeId; if (!b || !EARTH.test(under)) continue;
    b.setType(AIR); sprout(dim, b.location.x, b.location.y, b.location.z, FERN, under);
  }
}
/** For the scene of the zoo's hall (lab_scenes.js), on any ground: brings a grave of no record to a step, the way it does in the woods. Returns what of it stands there. */
export function graveStep(dim, g, step) {
  if (step === BODY) put(dim.getBlock({ x: g[2], y: g[3], z: g[4] }), body(g, BODY)); else advance(dim, g, step);
  const ids = [[0, 0], ...ROUND].map(([a, b]) => dim.getBlock({ x: g[2] + a, y: g[3], z: g[4] + b })?.typeId), many = (id) => ids.filter((x) => x === id).length;
  return { body: ids[0] === CARCASS, litter: many(LITTER), soil: many(SIGN), ferns: many(FERN) };
}
const loaded = (dim, x, y, z, d) => [[-d, -d], [d, -d], [-d, d], [d, d]].every(([a, b]) => dim.isChunkLoaded({ x: x + a, y, z: z + b }));
/** A body near the player that no record knows, left from a floor that was switched off while its land was not loaded, or dropped from a full record: it would never sink, so it goes. */
function strays(c) {
  const { x, y, z } = c.player.location, [a, b, d] = [x, y, z].map(Math.floor); if (!loaded(c.dim, a, b, d, STRAY)) return;
  const box = new BlockVolume({ x: a - STRAY, y: b - 8, z: d - STRAY }, { x: a + STRAY, y: b + 8, z: d + STRAY }), mine = { includeTypes: [CARCASS] }; if (!c.dim.containsBlock(box, mine)) return;
  for (const p of [...c.dim.getBlocks(box, mine).getBlockLocationIterator()]) if (!gravesNear(p.x, p.z, 1).length && !watched(c.players, p.x, p.y, p.z, 4)) c.dim.getBlock(p).setType(AIR);
}
function look(c) {
  const now = hour(), a = c.player.location;
  for (const [r, g] of gravesNear(a.x, a.z, FAR)) {
    if (g[1] > now) { g[1] = now; changed(); }                 // the clock was set back
    if (g[0] === FERNS) { if (now - begins(g) > DUE[0][0] + REST * 24) forget(r, g); continue; }
    const [step, , x, y, z] = g; let to = due(g, now); if (step >= to || !loaded(c.dim, x, y, z, 3)) continue;
    if (!c.force && watched(c.players, x, y, z, CLOSE)) { if (step >= LOW) continue; to = step + 1; }      // one may see it sink, a finger or a leaf at a time; the ring and the ferns wait for his back
    if (still(c.dim, g)) { advance(c.dim, g, to); if (step < RING && to >= RING && r.l) r.l--; } else giveUp(c.dim, r, g);      // a hole in the litter: the fire of this square comes later
    if (!c.force) return true;
  }
  strays(c); return false;
}

// ---- a death
let asked = [];
/** Room in the record? Beyond the most there may be, a finished one is forgotten first, then the oldest: its body stays as a plain block. */
function room() {
  const all = Object.values(records()).flatMap((r) => (r.grave ?? []).map((g) => [r, g])); if (all.length < MOST) return;
  forget(...all.sort(([, p], [, q]) => (q[0] >= RING) - (p[0] >= RING) || p[1] - q[1])[0]);
}
const crowded = (x, z) => gravesNear(x, z, APART).length > 0 || (recordOf(squareOf(x), squareOf(z))?.grave?.length ?? 0) >= PER_SQUARE;
const lone = (dim, x, y, z) => { const a = { x: x - HOUSE, y: y - 4, z: z - HOUSE }, b = { x: x + HOUSE, y: y + HOUSE, z: z + HOUSE }; return wild(dim, a, b, [SIGN, CARCASS]) && !carpentry(dim, a, b, y + 1); };
/** Lays the body on this spot if it is good. level: only where the ring would lie flat, or nobody sees that it is one. */
function layAt(dim, x, y, z, level) {
  const g = [BODY, hour(), x, y, z, Math.floor(Math.random() * 4)], here = place(dim, g, [0, 0]);
  if (!here || crowded(x, z) || logNear(x, z)) return false;
  const h = (g[3] = here.location.y);
  if (!EARTH.test(dim.getBlock({ x, y: h - 1, z }).typeId) || dim.getTopmostBlock({ x, z }).location.y > h) return false;      // under the open sky, or under leaves: no cave and no roof
  if (trunks(dim, x, h, z)) return false;
  const ring = ROUND.map((q) => place(dim, g, q)).filter(Boolean); if (level ? ring.filter((b) => b.location.y === h).length < 7 : ring.length < 5) return false;
  room(); (touch(squareOf(x), squareOf(z)).grave ??= []).push(g); put(here, body(g, BODY)); save(); return true;
}
/** Looks for a spot beside where it fell, a few for each tick: half a second at most. */
export function settle(dim, x, y, z) {
  const first = Math.floor(Math.random() * 8), near = SPOTS.map((_, k) => SPOTS[k < 8 ? (k + first) % 8 : k]), spots = [...near.map((c) => [...c, true]), ...near];
  const next = () => { for (const c of spots.splice(0, 4)) if (layAt(dim, x + c[0], y, z + c[1], c[2])) return; if (spots.length) soon(next); };
  soon(() => { if (world.gameRules.mobGriefing !== false && loaded(dim, x, y, z, HOUSE) && isWood(dim, x, y, z) && lone(dim, x, y, z)) soon(() => { if (farFromMounds(x, z)) soon(next); }); });
}
/** The game tells of a death at once and keeps the animal for a second, but its lead is off by then and lies on the ground beside it (seen on the server). */
function died(e) {
  const m = e.deadEntity, kind = SMALL.get(m.typeId); if (!kind || !m.isValid || m.dimension.id !== "minecraft:overworld" || (kind === "young" && !m.getComponent("minecraft:is_baby"))) return;
  const { x, y, z } = m.location, t = system.currentTick, dim = m.dimension; asked = asked.filter((a) => a.until > t);
  if (asked.length >= ASKED || asked.some((a) => Math.hypot(a.x - x, a.z - z) < APART) || crowded(x, z)) return;
  const name = m.hasTag("qol_bar") ? m.getDynamicProperty("qol:orig") : m.nameTag;          // the health bar borrows the name tag of whatever a player hits
  if (name || m.getComponent("minecraft:is_tamed") || m.getTags().some((n) => n === HOME || n.startsWith("qolzoo"))) return;
  if (dim.getEntities({ type: "minecraft:item", location: m.location, maxDistance: 4 }).some((i) => i.getComponent("minecraft:item")?.itemStack?.typeId === "minecraft:lead")) return;
  asked.push({ x, z, until: t + PAUSE }); const at = [x, y + 0.01, z].map(Math.floor);
  system.runTimeout(() => settle(dim, ...at), FALLEN);          // switched off meanwhile, floor.js drops the job
}
/** Born beside something built: it belongs to somebody, wherever it dies. */
function born(e) {
  if (!floorOn() || e.cause !== "Born" || !SMALL.has(e.entity.typeId) || e.entity.dimension.id !== "minecraft:overworld") return;
  const m = e.entity; later(() => { if (!m.isValid) return; const [x, y, z] = [m.location.x, m.location.y, m.location.z].map(Math.floor); if (isWood(m.dimension, x, y, z) && !lone(m.dimension, x, y, z)) m.addTag(HOME); });
}
/** Somebody broke or laid a block: a grave it spoils is given up at once, and soil with nothing under it goes. */
function disturbed({ block, brokenBlockPermutation }) {
  if (block.dimension.id !== "minecraft:overworld") return;
  const p = block.location, dim = block.dimension;
  for (const [r, g] of gravesNear(p.x, p.z, 3)) if (g[0] < FERNS && Math.abs(p.y - g[3]) < 4 && !still(dim, g)) { giveUp(dim, r, g); save(); }
  if (brokenBlockPermutation && sortOf(brokenBlockPermutation.type.id).surface && !logNear(p.x, p.z)) { const over = dim.getBlock({ ...p, y: p.y + 1 }); if (isSoil(over)) over.setType(AIR); }
}
const guard = (name, f) => (e) => { try { f(e); } catch (err) { if (!unloaded(err)) warnOnce(name, err); } };

export const GRAVE = {
  id: "grave", look,
  /** Off in the middle of it: a body that would never sink goes, where the land is loaded. A ring stays, as a finished log does. */
  stop() {
    asked = []; const dim = world.getDimension("overworld");
    for (const r of Object.values(records())) for (const [step, , x, y, z] of r.grave ?? []) if (step < RING) try { const b = dim.isChunkLoaded({ x, y, z }) && dim.getBlock({ x, y, z }); if (b?.typeId === CARCASS) b.setType(AIR); } catch (e) { if (!unloaded(e)) warnOnce("floor-grave-stop", e); }
  },
  init() {
    const clocked = (name, f) => { const g = guard(name, f); return (e) => { if (floorOn()) timed("floor", () => g(e))(); }; };
    world.afterEvents.entityDie.subscribe(clocked("floor-died", died));
    world.afterEvents.entitySpawn.subscribe(guard("floor-born", born));
    world.afterEvents.playerBreakBlock.subscribe(clocked("floor-disturbed", disturbed));
    world.afterEvents.playerPlaceBlock.subscribe(clocked("floor-disturbed", disturbed));
  },
  tell(r) {
    const now = hour(); return (r.grave ?? []).map((g) => `Grave at ${g[2]} ${g[3]} ${g[4]}: ${NAMES(g[0])}, ${now - g[1]} hours${due(g, now) > g[0] ? `, will be ${NAMES(due(g, now))}` : ""}.`).join(" ") || "No grave.";
  },
};
