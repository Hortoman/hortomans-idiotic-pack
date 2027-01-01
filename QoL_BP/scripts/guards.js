// The guards of the game's own monster rooms (the owner's answer, 2026-12-31: the big bugs live in "their biome, caves, dungeons and events"). One or two big arachnids turn up in a room the first time
// somebody comes near, where nobody can see it happen, and never again in that room. Only rooms of the game: our own nests are not asked. Untested in game.
// A monster room is a spawner standing on cobblestone: the spawners of mineshafts, strongholds and woodland mansions stand on something else.
import { world, system, BlockVolume } from "@minecraft/server";
import { getSpawnCfg, familyOfEntity, rateOf } from "./spawns.js";
import { mayEnter, CEILING } from "./ecosystem.js";
import { ceilingFor } from "./director.js";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";

const KEY = "qol:guards", MOST = 400;                          // rooms remembered; the oldest go first
const EVERY = 20, AGAIN = 600;                                 // ticks between looks, one player each; ticks until a player who stands still is asked again
const WIDE = 20, TALL = 10, CLOSE = 5, STEP = 6;               // blocks looked through round the player; nobody appears nearer than CLOSE; a new look after STEP blocks
export const GUARD_TAG = "qol_guard";
const DARK = ["qol:amblypygid", "qol:uropygid"], DRY = ["qol:solifuge", "qol:scorpion"], ROOM_FLOOR = /^minecraft:(mossy_)?cobblestone$/, SPAWNER = { includeTypes: ["minecraft:mob_spawner"] };

let done, cursor = 0;
const looked = new Map();                                      // player id -> { x, y, z, tick, room } of the last look
const load = () => { if (!done) { try { done = new Set(JSON.parse(world.getDynamicProperty(KEY) ?? "[]")); } catch { done = new Set(); } } return done; };
const nameOf = (r) => `${r.x},${r.y},${r.z}`;
function remember(r) {
  load().add(nameOf(r));
  while (done.size > MOST) done.delete(done.values().next().value);
  try { world.setDynamicProperty(KEY, JSON.stringify([...done])); } catch (e) { warnOnce("guards-save", e); }
}
export const guarded = () => load();
export function guardsReset() { done = undefined; looked.clear(); cursor = 0; }

/** The nearest monster room round a place that has had no guards yet. */
export function roomNear(dim, at, known = (p) => load().has(nameOf(p))) {
  const a = { x: Math.floor(at.x), y: Math.floor(at.y), z: Math.floor(at.z) }, { min, max } = dim.heightRange;
  const box = new BlockVolume({ x: a.x - WIDE, y: Math.max(min, a.y - TALL), z: a.z - WIDE }, { x: a.x + WIDE, y: Math.min(max - 1, a.y + TALL), z: a.z + WIDE });
  if (!dim.containsBlock(box, SPAWNER, true)) return null;
  let best = null, near = Infinity;
  for (const p of dim.getBlocks(box, SPAWNER, true).getBlockLocationIterator()) {
    const d = Math.hypot(p.x - a.x, p.y - a.y, p.z - a.z);
    if (d < near && !known(p) && ROOM_FLOOR.test(dim.getBlock({ x: p.x, y: p.y - 1, z: p.z })?.typeId ?? "")) { best = { x: p.x, y: p.y, z: p.z }; near = d; }
  }
  return best;
}
/** True when this player has the place before the eyes, with nothing in between: the feet or the back of who would stand there. */
export const sees = (p, at) => [0.4, 1.6].some((up) => before(p, { x: at.x, y: at.y + up, z: at.z }));
function before(p, at) {
  const h = p.getHeadLocation(), v = p.getViewDirection(), d = { x: at.x - h.x, y: at.y - h.y, z: at.z - h.z }, n = Math.hypot(d.x, d.y, d.z) || 1;
  if ((v.x * d.x + v.y * d.y + v.z * d.z) / n < 0.2) return false;            // well outside a wide screen
  const hit = p.dimension.getBlockFromRay(h, { x: d.x / n, y: d.y / n, z: d.z / n }, { maxDistance: Math.max(1, n - 1), includePassableBlocks: false });
  return !hit;
}
function freeSpot(dim, room, players) {
  const spots = [];
  for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) if (Math.max(Math.abs(dx), Math.abs(dz)) === 2) spots.push([dx, dz]);
  for (let n = 0; n < 6; n++) {
    const [dx, dz] = spots.splice(Math.floor(Math.random() * spots.length), 1)[0], x = room.x + dx, z = room.z + dz;
    if (!dim.getBlock({ x, y: room.y, z })?.isAir || !dim.getBlock({ x, y: room.y + 1, z })?.isAir || !ROOM_FLOOR.test(dim.getBlock({ x, y: room.y - 1, z })?.typeId ?? "")) continue;
    const at = { x: x + 0.5, y: room.y, z: z + 0.5 };
    if (players.every((p) => Math.hypot(p.location.x - at.x, p.location.y - at.y, p.location.z - at.z) >= CLOSE && !sees(p, at))) return at;
  }
  return null;
}
const mayGuard = (cfg) => cfg.enabled && DARK.some((id) => !cfg.off[familyOfEntity(id)]);

/** One room, one try, one animal at most (the first of its kind costs the game several ms). "done": it has had its guards; "more": half the rooms get a second one at the next look; "wait": not now. */
export function guardRoom(player, room, second = false) {
  const dim = player.dimension, cfg = getSpawnCfg();
  if (!mayGuard(cfg) || String(world.getDifficulty?.() ?? "") === "Peaceful") return "wait";
  if (!dim.isChunkLoaded(room) || dim.getBlock(room)?.typeId !== "minecraft:mob_spawner") return "wait";
  const players = world.getAllPlayers().filter((p) => p.dimension.id === dim.id);
  let biome = ""; try { biome = dim.getBiome(room)?.id ?? ""; } catch { /* an older game */ }
  const kinds = /desert|badlands|mesa|savanna/.test(biome) ? [...DARK, ...DRY, ...DRY] : DARK;
  if (Math.random() < rateOf(cfg)) {                           // a world with fewer animals has fewer guards: the room had its chance
    const id = kinds[Math.floor(Math.random() * kinds.length)], at = freeSpot(dim, room, players);
    if (!at || !mayEnter(id, player, ceilingFor(player, CEILING)).ok) return "wait";
    const e = dim.spawnEntity(id, at); e.addTag(GUARD_TAG);
    for (const v of ["qol:adult", "qol:hunt"]) e.triggerEvent(v);   // a guard is grown, and in the mood
  }
  if (second) return "done";
  remember(room);
  return Math.random() < 0.5 ? "done" : "more";
}
export function guardsStep() {
  const players = world.getAllPlayers(), p = players[cursor++ % (players.length || 1)];
  if (!p || p.dimension.id !== "minecraft:overworld" || !mayGuard(getSpawnCfg())) return;
  const l = p.location, was = looked.get(p.id), tick = system.currentTick;
  if (was && !was.room && Math.hypot(l.x - was.x, l.y - was.y, l.z - was.z) < STEP && tick - was.tick < AGAIN) return;
  if (was?.room && Math.hypot(l.x - was.room.x, l.y - was.room.y, l.z - was.room.z) < WIDE) { const now = guardRoom(p, was.room, was.second); if (now === "more") was.second = true; else if (now === "done" || was.second) looked.delete(p.id); return; }
  looked.set(p.id, { x: l.x, y: l.y, z: l.z, tick, room: roomNear(p.dimension, l) });
}
export function initGuards() {
  system.runInterval(timed("guards", () => { try { guardsStep(); } catch (e) { warnOnce("guards", e); } }), EVERY);
  world.afterEvents.playerLeave.subscribe((e) => looked.delete(e.playerId));
}
