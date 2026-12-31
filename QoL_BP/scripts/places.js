// The banner of a place, when you come to it: Mars, a finished Tower of Babel, a cenote (2.94.0, the owner's order: banners for the three). Pictures: tools/place_banners.py; kinds: hud_gen.py BANNERS.
import { world, system } from "@minecraft/server";
import { showBanner } from "./events.js";
import { babelSites } from "./babel.js";
import { cenotes } from "./cenote.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";

export const KIND = { babel: 11, mars: 12, cenote: 13 }, AGAIN = 12000;          // ten minutes: who walks in and out sees it once
const NEAR = { babel: 150, cenote: 34 }, seen = new Map();                        // "player|place" -> { at, inside }
export function greet(p, place, kind, inside, tick = system.currentTick) {
  const k = p.id + "|" + place, s = seen.get(k); if (!inside) { if (s) s.inside = false; return false; }
  if (s?.inside) return false; const fresh = !s || tick - s.at > AGAIN; seen.set(k, { at: fresh ? tick : s.at, inside: true }); if (fresh) showBanner(p.id, tick, kind); return fresh;
}
export function placesTick() {
  const tick = system.currentTick, B = babelSites().filter((s) => s.st === "done"), C = cenotes().filter((s) => s.st === "done");
  for (const p of world.getAllPlayers()) {
    const d = p.dimension.id, l = p.location, over = d === "minecraft:overworld"; greet(p, "mars", KIND.mars, d === "qol:mars", tick);
    for (const s of B) greet(p, `b${s.x},${s.z}`, KIND.babel, over && Math.max(Math.abs(s.x - l.x), Math.abs(s.z - l.z)) < NEAR.babel, tick);
    for (const s of C) greet(p, `c${s.key}`, KIND.cenote, over && Math.hypot(s.x - l.x, s.z - l.z) < NEAR.cenote, tick);
  }
}
export function placesForget(id) { for (const k of seen.keys()) if (k.startsWith(id + "|")) seen.delete(k); }
export function initPlaces() { system.runInterval(timed("places", () => { try { placesTick(); } catch (e) { warnOnce("places", e); } }), 20); }
