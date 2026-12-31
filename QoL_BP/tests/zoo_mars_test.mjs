// T44 (mock only): alien towns on the zoo's Mars, their settlers near somebody only; the dressed amenities leave race, fight and jumps as they were.
import { World } from "./world_mock.mjs";
const T = await import("./scripts/zoo_terrain.js"), M = await import("./scripts/zoo_mars.js"), I = await import("./scripts/zoo_island.js"), L = await import("./scripts/zoo_land.js"), O = await import("./scripts/zoo_outdoors.js");
const { world } = await import("@minecraft/server");
const ok = (c, n) => console.log((c ? "ok   " : "FAIL ") + n), F = L.FLOOR;
const [t] = M.zooTowns(544, -16, 60); ok(t && t.zx > L.HALF && t.zz < 0, `the nearest town stands at ${t?.zx} ${t?.zz}`);
const homes = M.zooHouses(t.zx, t.zz, 40).filter((h) => Math.abs(h.spawn.x - t.zx) < 45); ok(homes.length >= 4, "it has houses: " + homes.length);
const fills = []; for (let x = Math.floor((t.zx - 48) / 16) * 16; x < t.zx + 48; x += 16) for (let z = Math.floor((t.zz - 48) / 16) * 16; z < 0 && z < t.zz + 48; z += 16) fills.push(...T.marsFills(x, z));
ok(fills.some((f) => /iron_trapdoor/.test(f[6])) && fills.some((f) => /bed /.test(f[6])) && fills.every((f) => f[1] >= -64 && f[4] <= 191), "its doors and beds are laid, inside the dimension");
const last = (x, y, z) => { let id; for (const f of fills) if (x >= f[0] && x <= f[3] && y >= f[1] && y <= f[4] && z >= f[2] && z <= f[5]) id = f[6]; return id; };
ok(homes.every((h) => h.spawn.z >= -1 || last(Math.floor(h.spawn.x), h.spawn.y, Math.floor(h.spawn.z)) === "air"), "every settler wakes up in air, not in rock");
ok(!T.marsFills(300, -200).some((f) => /trapdoor|bed /.test(f[6])), "no house beside the island's gate");
// a tile made before 2.84.0 is made again only where a town stands
{ T.terrainReset?.(); const tx = Math.floor(t.zx / 64), tz = Math.floor(t.zz / 64), key = (a, b) => [a >> 4, b >> 4].join("_"), store = new Map(), g = world.getDynamicProperty, s = world.setDynamicProperty; world.getDynamicProperty = (k) => (/zoo_ter|zoo_land|zoo_/.test(k) && k.endsWith(key(tx, tz)) ? "1".repeat(256) : undefined);
  ok(!T.isDone(tx, tz) && T.isDone(tx, tz - 4), "old ground under a town is made again, the rest stays"); world.getDynamicProperty = g; world.setDynamicProperty = s; }
// settlers
{ const ents = [], dim = { getBlock: () => ({}), getEntities: () => ents.filter((e) => !e.gone), spawnEntity(id, at) { const e = { id, location: { ...at }, tags: new Set(), addTag(x) { this.tags.add(x); }, getTags() { return [...this.tags]; }, triggerEvent() {}, remove() { this.gone = true; } }; ents.push(e); return e; } }, h = homes[0].spawn;
  M.tendSettlers(dim, [{ x: h.x + 200, y: h.y, z: h.z }], 26, 40, () => true); const none = ents.length; M.tendSettlers(dim, [h], 26, 40, () => false); const early = ents.length; M.tendSettlers(dim, [h], 26, 40, () => true); const n = ents.length; M.tendSettlers(dim, [h], 26, 40, () => true);
  ok(!none && !early && n > 0 && ents.length === n, "settlers come when somebody is near and the ground is there, once each: " + n); M.tendSettlers(dim, [{ x: h.x + 300, y: h.y, z: h.z }], 26, 40, () => true); ok(ents.every((e) => e.gone), "and go when he does"); }
// the amenities
const w = new World(); w.base = () => "minecraft:air"; for (const [a, b, c, d, e, f, id] of L.grounds()) w.fill(a, b, c, d, e, f, "minecraft:" + id.split(" ")[0]);
const is = (x, y, z) => w.typeAt(x, y, z).replace("minecraft:", ""), R = L.TRACK, C = L.COURT; let bad = 0;
for (let x = R.x0; x <= R.x1; x++) for (let z = R.z0; z <= R.z1; z++) { const d = Math.min(x - R.x0, R.x1 - x, z - R.z0, R.z1 - z); if (d < R.wide) for (let y = 1; y <= 9; y++) if (!/^(air|hay_block)$/.test(is(x, F + y, z))) bad++; } ok(!bad, "every lane is free, nine high " + bad);
bad = 0; for (let x = C.x0; x <= C.x1; x++) for (let z = C.z0; z <= C.z1; z++) for (let y = 1; y <= 12; y++) if (!/^(air|arena_post|qol:arena_post)$/.test(is(x, F + y, z)) && !/arena_post/.test(is(x, F + y, z))) bad++; ok(!bad, "the court is free to the sky " + bad);
{ const seen = new Set(), q = [[56, F + 1, 34]], solid = (x, y, z) => !/^(air|lantern|poppy|dandelion|oxeye_daisy|cornflower)$/.test(is(x, y, z)); let court = false, top = false; while (q.length && seen.size < 60000) { const [x, y, z] = q.pop(), k = [x, y, z] + ""; if (seen.has(k) || x < 28 || x > R.x1 + 6 || z < 28 || z > R.z1 + 6 || y > F + 8 || solid(x, y, z) || solid(x, y + 1, z) || !solid(x, y - 1, z) || /iron_bars/.test(is(x, y - 1, z))) continue; seen.add(k); if (x === 82 && z === 60) court = true; if (is(x, y - 1, z) === "dark_oak_stairs" && y === F + 5) top = true; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const e of [-1, 0, 1]) q.push([x + a, y + e, z + b]); } ok(court && top, "on foot from the bell over the track to the court, and up to the highest row of the stands"); }
let X = 44; bad = 0; for (let gap = 1; gap <= 6; gap++) { if (is(X, F + 3, 92) === "air" || is(X + 3, F + 3, 92) === "air") bad++; for (let k = 4; k < 4 + (gap < 6 ? gap : 0); k++) if (is(X + k, F + 3, 92) !== "air") bad++; X += 4 + gap; } ok(!bad, "the gaps are one to five wide as before");
for (const [x, h] of [[50, 5], [66, 7], [100, 4], [114, 6]]) if (![0, 1, 2, 3, 4].every((k) => is(x + k, F + h, -79) !== "air" && is(x + k, F + h + 1, -79) === "air" && is(x + k, F + 1, -78) === "air")) bad++; ok(!bad, "the crags are as high and as sheer as the old walls");
