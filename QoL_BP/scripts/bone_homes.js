// Where the skeletons live (his order, 2027-01-01: "only spawn in abandoned camps and abandoned villages in specific positions, dungeons, babel, etc. but not as regular cave and night spawns").
// There is no spawn rule any more. This looks for a place, one small box a second, and sets them down on fixed spots of it: round the fire of a camp, beside its beds and chests, at the bell of a dead village and in its houses,
// in the corners of a monster room, before the portal of a stronghold, by the spawners of a Nether fortress and the gold of a bastion, in the corners of the hell under Mars. Each place once, never before somebody's eyes. Babel: babel_floors.js; the raid: spooky.js; the waves: zoo_waves.js.
// Lists and choices are pure and tried in tests/bone_homes_test.mjs. Mock only.
import { world, system, BlockTypes, BlockVolume } from "@minecraft/server";
import { MARROW, SKELETON } from "./evil_skeleton.js";
import { stands } from "./skeleton_gang.js";
import { GUARD_TAG, roomNear, sees } from "./guards.js";
import { getSpawnCfg, familyOfEntity } from "./spawns.js";
import { isBelow } from "./mars_complex.js";
import { MARS_ID, PAD } from "./mars.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";

const KEY = "qol:bone_homes", MOST = 500, WIDE = 20, TALL = 10, AHEAD = 34, EVERY = 20;          // places remembered; half a box, blocks; how far ahead the next box lies
export const LAVA = 10, CLOSE = 7, AFAR = 30, APART = { camp: 40, village: 30, room: 6, portal: 40, fort: 26, hell: 34 };          // nobody appears nearer than CLOSE, nor in sight nearer than AFAR: further away a pile of bones is a dot; nearer than APART to one of the same sort it is the same place
// ---- what each place is known by. The lists come from the game itself, so a new colour of wool or a new wood needs nothing here
let sets; const all = () => { try { return BlockTypes.getAll().map((t) => t.id); } catch { return []; } };
export function setsOf(ids = all()) {
  const by = (re, not) => ids.filter((i) => re.test(i) && !not?.test(i));
  return { tent: by(/_wool_(stairs|slab)$/), fire: by(/^minecraft:(soul_)?campfire$/), bed: by(/(^|:)(\w+_)?bed$|straw_bed/), box: by(/^minecraft:(chest|barrel)$/), web: by(/^minecraft:(web|cobweb)$/), bell: by(/^minecraft:bell$/), lived: by(/_door$|torch$|lantern$/, /iron|trap|redstone|copper_door/),
    work: by(/^minecraft:(lectern|loom|composter|cartography_table|fletching_table|smithing_table|stonecutter_block|blast_furnace|smoker|grindstone|brewing_stand)$/), frame: by(/^minecraft:end_portal_frame$/), cage: by(/^minecraft:mob_spawner$/), gold: by(/^minecraft:gilded_blackstone$/) };
}
const S = () => sets ??= setsOf();
const fl = Math.floor, flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), rnd = (a, b) => a + fl(Math.random() * (b - a + 1)), pick = (a) => a[fl(Math.random() * a.length)];
const shuffled = (a) => [...a].map((v) => [Math.random(), v]).sort((x, y) => x[0] - y[0]).map((q) => q[1]);
let known; const load = () => { if (!known) { try { known = JSON.parse(world.getDynamicProperty(KEY) ?? "[]"); } catch { known = []; } } return known; };          // [sort, x, z, dimension's letter]
const letter = (dim) => dim.id.replace(/^\w+:/, "").slice(0, 3);
export const been = (sort, at, dim) => load().some((k) => k[0] === sort && k[3] === letter(dim) && Math.hypot(k[1] - at.x, k[2] - at.z) < APART[sort]);
function remember(sort, at, dim) { load().push([sort, fl(at.x), fl(at.z), letter(dim)]); while (known.length > MOST) known.shift(); try { world.setDynamicProperty(KEY, JSON.stringify(known)); } catch (e) { warnOnce("homes-save", e); } }
export function homesReset() { known = sets = undefined; waiting.length = 0; turn.clear(); }

const box = (c, w = WIDE, t = TALL) => new BlockVolume({ x: fl(c.x) - w, y: fl(c.y) - t, z: fl(c.z) - w }, { x: fl(c.x) + w, y: fl(c.y) + t, z: fl(c.z) + w });
const has = (dim, v, ids) => ids.length > 0 && dim.containsBlock(v, { includeTypes: ids }, true);
const list = (dim, v, ids) => ids.length ? [...dim.getBlocks(v, { includeTypes: ids }, true).getBlockLocationIterator()].map((p) => ({ x: p.x, y: p.y, z: p.z })) : [];
const middle = (L) => ({ x: L.reduce((s, p) => s + p.x, 0) / L.length, y: Math.min(...L.map((p) => p.y)), z: L.reduce((s, p) => s + p.z, 0) / L.length });
/** Free spots beside a block: [dx, dz] round it, nearest first, on its own height or one lower. */
export function beside(dim, p, far = 1) {
  const out = []; for (let x = -far; x <= far; x++) for (let z = -far; z <= far; z++) if (x || z) for (const y of [0, -1, 1]) { const at = { x: p.x + x + 0.5, y: p.y + y, z: p.z + z + 0.5 }; if (stands(dim, at)) { out.push(at); break; } }
  return out.sort((a, b) => flat(a, { x: p.x + 0.5, z: p.z + 0.5 }) - flat(b, { x: p.x + 0.5, z: p.z + 0.5 }));
}
const corner = (dim, at) => [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([x, z]) => { const b = dim.getBlock({ x: fl(at.x) + x, y: fl(at.y), z: fl(at.z) + z }); return b && !b.isAir && !b.isLiquid; }).length >= 2;
/** `n` of them round a spot, all looking at it: a gang that stands about. */
function ring(dim, c, n, r, kinds) { const out = [], a0 = Math.random() * 2 * Math.PI; for (let i = 0; i < 8 && out.length < n; i++) { const a = a0 + (i * 2 * Math.PI) / (i < n ? n : 8) + (i >= n ? 0.4 : 0); for (const y of [0, -1, 1]) { const at = { x: c.x + Math.cos(a) * r, y: c.y + y, z: c.z + Math.sin(a) * r }; if (stands(dim, at) && out.every((o) => flat(o, at) > 0.9)) { out.push({ ...at, what: pick(kinds), to: c }); break; } } } return out; }
const WHOLE = ["kind_0", "kind_0", "kind_1", "kind_1", "kind_2", "kind_3"], HEAPS = ["heap_0", "heap_1", "heap_2", "heap_3"];
/** At most `n` piles, each beside one of these blocks, none within `gap` of another. */
function piles(dim, blocks, n, gap, taken) { const out = []; for (const b of shuffled(blocks)) { if (out.length >= n) break; const at = beside(dim, b).find((q) => [...taken, ...out].every((o) => flat(o, q) >= gap)); if (at) out.push({ ...at, what: pick(HEAPS) }); } return out; }

/** What is here? { sort, at, spots: [{ x, y, z, what, to? }], hot } or undefined. Everything a player has never been near is as the game made it. */
export function find(dim, c) {
  const s = S(), v = box(c);
  if (dim.id === "minecraft:overworld") {
    if (has(dim, v, s.tent)) {
      const tent = list(dim, v, s.tent), at = middle(tent); if (tent.length >= 6 && !been("camp", at, dim)) {
        const w = box(at, 12, 6), fire = list(dim, w, s.fire)[0], beds = list(dim, w, s.bed), boxes = list(dim, w, s.box); if (!fire && !beds.length && !boxes.length) return undefined;          // somebody's sofa
        const seat = fire ? { x: fire.x + 0.5, y: fire.y, z: fire.z + 0.5 } : (beside(dim, (boxes[0] ?? beds[0]), 2).at(-1) ?? { ...at }), out = ring(dim, seat, rnd(2, 3), fire ? 2.0 : 1.3, WHOLE); out.push(...piles(dim, beds, 1, 1.5, out)); out.push(...piles(dim, boxes, 1, 1.5, out)); if (Math.random() < 0.4) out.push(...beside(dim, seat, 3).slice(-1).map((q) => ({ ...q, what: "kind_4" })));
        return { sort: "camp", at, spots: out };
      }
    }
    if (has(dim, v, s.web)) {
      const web = list(dim, v, s.web), at = middle(web); if (web.length >= 2 && !has(dim, v, s.lived) && !been("village", at, dim)) {          // no door, no light, cobwebs: nobody has lived here for long. Under the ground that is a mine: it has no bed, no bell, no workshop
        const bells = list(dim, v, s.bell), beds = list(dim, v, s.bed), work = list(dim, v, s.work); if (!bells.length && !beds.length && !work.length) return undefined;
        const out = []; if (bells.length) { const b = bells[0], g = beside(dim, b, 2).at(-1); if (g) out.push(...ring(dim, { x: b.x + 0.5, y: g.y, z: b.z + 0.5 }, rnd(3, 4), 2.1, WHOLE)); }          // on the village square
        out.push(...piles(dim, [...beds, ...work], 3, 7, out)); if (!bells.length && Math.random() < 0.5) { const q = work[0] && beside(dim, work[0], 2).at(-1); if (q) out.push({ ...q, what: Math.random() < 0.4 ? "pair" : pick(WHOLE) }); }
        return { sort: "village", at: bells[0] ?? beds[0] ?? work[0], spots: out };
      }
    }
    const room = roomNear(dim, c, (p) => been("room", p, dim));
    if (room) { const free = beside(dim, room, 3).filter((q) => flat(q, { x: room.x + 0.5, z: room.z + 0.5 }) > 1.5), out = free.filter((q) => corner(dim, q)).slice(0, 2).map((q) => ({ ...q, what: pick(HEAPS) })); for (const q of shuffled(free)) { if (out.length >= 3) break; if (out.every((o) => flat(o, q) > 2)) out.push({ ...q, what: pick(WHOLE) }); } return { sort: "room", at: room, spots: out, hot: room.y < 0 && byLava(dim, room) }; }
    if (has(dim, v, s.frame)) { const f = list(dim, v, s.frame), at = middle(f); if (f.length >= 6 && !been("portal", at, dim)) { const all_ = beside(dim, { x: fl(at.x), y: at.y, z: fl(at.z) }, 6).filter((q) => q.y <= at.y + 1), steps = all_.filter((q) => flat(q, at) > 3); return { sort: "portal", at, spots: shuffled(steps).slice(0, 3).map((q, i) => ({ ...q, what: i ? pick(WHOLE) : "pair", to: at })) }; } }
  }
  if (dim.id === "minecraft:nether") {
    const cage = list(dim, v, s.cage)[0], gold = cage ? [] : list(dim, v, s.gold), at = cage ?? gold[0]; if (!at || been("fort", at, dim)) return undefined;
    const out = ring(dim, { x: at.x + 0.5, y: at.y, z: at.z + 0.5 }, rnd(2, 3), 2.3, WHOLE); out.push(...piles(dim, [at, ...gold], 1, 2, out)); return { sort: "fort", at, spots: out, hot: true };
  }
  return undefined;
}
/** Lava within LAVA blocks? */
export function byLava(dim, l) { try { return dim.containsBlock(new BlockVolume({ x: fl(l.x) - LAVA, y: Math.max(dim.heightRange?.min ?? -64, fl(l.y) - 6), z: fl(l.z) - LAVA }, { x: fl(l.x) + LAVA, y: fl(l.y) + 6, z: fl(l.z) + LAVA }), { includeTypes: ["minecraft:lava", "minecraft:flowing_lava"] }, true); } catch { return false; } }
/** The hell under Mars is one big hall: one corner of every 34 blocks. */
export function corners(dim, l) {
  if (been("hell", l, dim)) return undefined; const out = []; for (let i = 0; i < 60 && out.length < 3; i++) { const a = Math.random() * 2 * Math.PI, d = rnd(12, 24), at = { x: fl(l.x + Math.cos(a) * d) + 0.5, y: fl(l.y) + 5, z: fl(l.z + Math.sin(a) * d) + 0.5 }; if (!isBelow(at, PAD)) continue; while (at.y > l.y - 9 && !stands(dim, at)) at.y--; if (stands(dim, at) && corner(dim, at) && out.every((o) => flat(o, at) > 5)) out.push({ ...at, what: out.length ? pick(HEAPS) : pick(WHOLE) }); }
  return out.length ? { sort: "hell", at: l, spots: out, hot: true } : undefined;
}
// ---- setting them down: nobody sees it happen
export const waiting = [];                                                      // { place, dim, until }
const mine = (cfg, hot) => cfg.enabled && !cfg.off[familyOfEntity(hot ? MARROW : SKELETON)] && String(world.getDifficulty?.() ?? "") !== "Peaceful";
export function put(dim, s, hot) {
  const e = dim.spawnEntity(hot ? MARROW : SKELETON, { x: s.x, y: s.y, z: s.z }, { spawnEvent: `qol:${s.what}` }); e.addTag(GUARD_TAG); e.triggerEvent("qol:stay"); if (!s.what.startsWith("heap")) e.triggerEvent(s.what === "kind_4" ? "qol:calm" : "qol:lie");          // they stand where they were put until somebody comes
  const to = s.to ?? { x: s.x + Math.random() - 0.5, z: s.z + Math.random() - 0.5 }; try { e.setRotation({ x: 0, y: Math.atan2(-(to.x - s.x), to.z - s.z) * 180 / Math.PI }); } catch { /* */ } return e;
}
export function settle() {
  const now = system.currentTick, players = world.getAllPlayers();
  for (const w of [...waiting]) {
    const near = players.filter((p) => p.dimension.id === w.dim.id); if (!w.place.spots.length || now > w.until || !near.some((p) => flat(p.location, w.place.at) < 80)) { waiting.splice(waiting.indexOf(w), 1); if (!w.put) forget(w); continue; }
    for (const s of [...w.place.spots]) try { if (!w.dim.isChunkLoaded?.(s) && w.dim.isChunkLoaded) continue; if (near.some((p) => Math.hypot(p.location.x - s.x, p.location.y - s.y, p.location.z - s.z) < CLOSE || (Math.hypot(p.location.x - s.x, p.location.z - s.z) < AFAR && sees(p, s)))) continue; w.place.spots.splice(w.place.spots.indexOf(s), 1); if (stands(w.dim, s)) { put(w.dim, s, w.place.hot); w.put = true; } } catch (e) { warnOnce("homes-put", e); }
  }
}
function forget(w) { const i = load().findIndex((k) => k[0] === w.place.sort && k[1] === fl(w.place.at.x) && k[2] === fl(w.place.at.z)); if (i >= 0) known.splice(i, 1); }          // he went away again before any of them stood there: next time
const turn = new Map(); let cursor = 0;                                          // player id -> which box is next
/** One box a second and player: where he goes, a little to both sides, and where he is. */
export function homesStep() {
  settle(); const players = world.getAllPlayers(), p = players[cursor++ % (players.length || 1)]; if (!p) return; const cfg = getSpawnCfg(), dim = p.dimension, l = p.location;
  if (dim.id === MARS_ID) { if (mine(cfg, true) && isBelow(l, PAD)) take(dim, corners(dim, l)); return; }
  if (!["minecraft:overworld", "minecraft:nether"].includes(dim.id) || !mine(cfg, dim.id !== "minecraft:overworld")) return;
  const i = (turn.get(p.id) ?? 0) % 4; turn.set(p.id, i + 1); const w = p.getViewDirection(), a = Math.atan2(w.z, w.x) + [0, 0.9, 0, -0.9][i], c = i === 2 ? { ...l } : { x: l.x + Math.cos(a) * AHEAD, y: l.y, z: l.z + Math.sin(a) * AHEAD };
  const { min, max } = dim.heightRange; if (i !== 2 && dim.id === "minecraft:overworld" && l.y > 50) { const t = dim.getTopmostBlock({ x: fl(c.x), z: fl(c.z) }); if (!t) return; c.y = t.location.y; }          // above ground the land rises and falls
  c.y = Math.max(min + TALL, Math.min(max - TALL - 1, c.y)); if (dim.isChunkLoaded && ![[-1, -1], [-1, 1], [1, -1], [1, 1]].every(([x, z]) => dim.isChunkLoaded({ x: c.x + x * WIDE, y: c.y, z: c.z + z * WIDE }))) return;
  take(dim, find(dim, c));
}
function take(dim, place) { if (!place?.spots.length) return; remember(place.sort, place.at, dim); waiting.push({ place, dim, until: system.currentTick + 2400 }); }
export function initHomes() {
  system.runInterval(timed("bone_homes", () => { try { homesStep(); } catch (e) { warnOnce("homes-step", e); } }), EVERY);
  world.afterEvents.playerLeave.subscribe((e) => turn.delete(e.playerId));
}
