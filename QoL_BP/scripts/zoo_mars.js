// THE TOWNS ON THE ZOO'S MARS (T44, greenlit 2026-12-30). The zoo's Mars is a copy of the map from MARS_AT (zoo_island.js) on, so every alien town stands where it stands on Mars, 64 lower.
// zoo_terrain.js lays the houses with the ground (townBoxes) and fills their stores (stock). The settlers follow the rule of the zoo: they exist only near somebody.
import { ItemStack } from "@minecraft/server";
import * as G from "./marsgeo.js";
import * as T from "./mars_towns.js";
import { MARS_AT, MARS_DY } from "./zoo_island.js";
import { warnOnce } from "./util.js";
const SX = G.X0 + MARS_AT.x, SZ = G.Z0 + MARS_AT.z, TAG = "qolzoo_settler_";
export const townBoxes = (x0, z0) => T.boxesFor(x0, z0);         // in the map's own numbers, as marsgeo asks
const here = (q) => ({ x: q.x - SX, y: q.y + MARS_DY, z: q.z - SZ });
/** Towns within r of a place in the zoo, their middle in the zoo's numbers. */
export const zooTowns = (x, z, r) => (z - r >= 0 || x + r < 0 ? [] : T.townsNear(x + SX, z + SZ, r).map((t) => ({ ...t, zx: t.x - SX, zz: t.z - SZ })));
export const hasTown = (x0, z0, size) => zooTowns(x0 + size / 2, z0 + size / 2, size / 2 + 40).length > 0;
export const zooHouses = (x, z, r) => zooTowns(x, z, r + 40).flatMap((t) => T.build(t).houses.map((h) => ({ kind: h.kind, bed: here(h.bed), spawn: here(h.spawn), door: here(h.door) }))).filter((h) => h.spawn.x >= 0 && h.spawn.z < 0);
/** What a town leaves lying about, once, when its ground is laid. */
export function stock(dim, x0, z0) {
  for (const t of zooTowns(x0 + 8, z0 + 8, 48)) for (const s of T.build(t).stocks) {
    const at = here(s.at); if (Math.floor(at.x / 16) * 16 !== x0 || Math.floor(at.z / 16) * 16 !== z0) continue;
    try { const inv = dim.getBlock(at)?.getComponent("minecraft:inventory")?.container; if (inv) for (const [slot, id, n] of s.items) inv.setItem(slot, new ItemStack(id, n)); } catch (e) { warnOnce("zoo-stock", e); }
  }
}
/** Settlers near somebody are there, the others are not. `ready(x, z)`: is that ground laid? */
export function tendSettlers(dim, places, near, far, ready) {
  let all = []; try { all = dim.getEntities({ families: ["qol_alien"] }).filter((e) => e.getTags().some((t) => t.startsWith(TAG))); } catch (e) { warnOnce("zoo-settlers", e); }
  const out = (l, r) => places.every((q) => Math.hypot(q.x - l.x, q.z - l.z, q.y - l.y) > r), have = new Set();
  for (const e of all) { if (out(e.location, far + 8)) { try { e.remove(); } catch {} } else for (const t of e.getTags()) have.add(t); }
  for (const h of places.flatMap((q) => zooHouses(q.x, q.z, near))) {
    const tag = TAG + Math.floor(h.spawn.x) + "_" + Math.floor(h.spawn.z); if (have.has(tag) || out(h.spawn, near) || !ready(h.spawn.x, h.spawn.z)) continue;
    have.add(tag);
    try { if (!dim.getBlock(h.spawn)) continue; const e = dim.spawnEntity("qol:alien_" + h.kind, h.spawn); e.addTag(tag); e.addTag("qol_colonist"); e.triggerEvent("qol:settle"); } catch (err) { warnOnce("zoo-settler", err); }
  }
}
