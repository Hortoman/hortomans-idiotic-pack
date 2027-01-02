// What a player finds is written down for his map (waypoints.js): the towers, cenotes and anthills he was at, the portals he went through.
// The banner of a place, when you come to it: Mars, a finished Tower of Babel, a cenote (2.94.0, the owner's order: banners for the three). Pictures: tools/place_banners.py; kinds: hud_gen.py BANNERS.
import { world, system } from "@minecraft/server";
import { showBanner } from "./events.js";
import { babelSites } from "./babel.js";
import { cenotes } from "./cenote.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { found } from "./waypoints.js";
import { loadNests, REGION } from "./nests.js";

export const KIND = { babel: 11, mars: 12, cenote: 13 }, AGAIN = 12000;          // ten minutes: who walks in and out sees it once
const AT_NEST = 24, NEAR = { babel: 150, cenote: 34 }, seen = new Map();                        // "player|place" -> { at, inside }
export function greet(p, place, kind, inside, tick = system.currentTick) {
  const k = p.id + "|" + place, s = seen.get(k); if (!inside) { if (s) s.inside = false; return false; }
  if (s?.inside) return false; const fresh = !s || tick - s.at > AGAIN; seen.set(k, { at: fresh ? tick : s.at, inside: true }); if (fresh) showBanner(p.id, tick, kind); return fresh;
}
export function placesTick() {
  const tick = system.currentTick, B = babelSites().filter((s) => s.st === "done"), C = cenotes().filter((s) => s.st === "done");
  for (const p of world.getAllPlayers()) {
    const d = p.dimension.id, l = p.location, over = d === "minecraft:overworld"; greet(p, "mars", KIND.mars, d === "qol:mars", tick);
    for (const s of B) { const by = over && Math.max(Math.abs(s.x - l.x), Math.abs(s.z - l.z)) < NEAR.babel; greet(p, `b${s.x},${s.z}`, KIND.babel, by, tick); if (by) found(p, "tower", d, { x: s.x, y: s.y, z: s.z }); }
    for (const s of C) { const by = over && Math.hypot(s.x - l.x, s.z - l.z) < NEAR.cenote; greet(p, `c${s.key}`, KIND.cenote, by, tick); if (by) found(p, "cenote", d, { x: s.x, y: s.y, z: s.z }); }
    if (over) { const n = loadNests()[`${Math.floor(l.x / REGION)},${Math.floor(l.z / REGION)}`]; if (n?.s && Math.hypot(n.x - l.x, n.z - l.z) < AT_NEST) found(p, "nest", d, { x: n.x, y: n.y, z: n.z }); }
  }
}
const isPortal = (dim, l) => { for (const [a, b] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) { try { if (/portal$/.test(dim.getBlock({ x: l.x + a, y: l.y, z: l.z + b })?.typeId ?? "")) return true; } catch {} } return false; };
const onObsidian = (dim, l) => { try { return dim.getBlock({ x: l.x, y: l.y - 1, z: l.z })?.typeId === "minecraft:obsidian"; } catch { return false; } };
const LOOK = 5, LOOKS = 40;                       // every quarter of a second, for ten seconds
/**
 * He changed the world: if he comes out of a portal both its ends go on his map. Who was sent by a command stands in no portal, and the End's way in ends on obsidian.
 * The place the event names is where he would be without a portal; the game sets him into the real one some ticks later (official server). So he is looked at, not the event.
 */
export function throughPortal({ player, fromDimension, toDimension, fromLocation }) {
  const a = fromDimension?.id, b = toDimension?.id, ends = [a, b].sort().join() === "minecraft:nether,minecraft:overworld";
  if (!ends && !(a === "minecraft:overworld" && b === "minecraft:the_end")) return;
  const look = (left) => system.runTimeout(() => {
    try {
      if (player.isValid === false) return;
      const l = player.location, here = player.dimension.id === b;
      if (here && ends && isPortal(player.dimension, l)) { found(player, "portal", a, fromLocation); found(player, "portal", b, l); return; }
      if (here && !ends && onObsidian(player.dimension, l)) { found(player, "gate", a, fromLocation); return; }
      if (left > 1) look(left - 1);
    } catch (e) { warnOnce("portal-found", e); }
  }, LOOK);
  look(LOOKS);
}
export function placesForget(id) { for (const k of seen.keys()) if (k.startsWith(id + "|")) seen.delete(k); }
export function initPlaces() { world.afterEvents.playerDimensionChange?.subscribe?.((e) => { try { throughPortal(e); } catch (err) { warnOnce("portal-found", err); } }); system.runInterval(timed("places", () => { try { placesTick(); } catch (e) { warnOnce("places", e); } }), 20); }
