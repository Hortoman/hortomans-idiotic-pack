// Where the big arachnids and the mantises are born (the owner's answer, 2026-12-31): their own biome, caves, monster rooms, events, an egg; never the open land of everywhere.
import { readFileSync } from "node:fs";
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const SP = await import("./scripts/spawns.js"), G = await import("./scripts/guards.js");
const BP = process.env.QOL_BP; let fails = 0; const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };
const BIG = ["qol:solifuge", "qol:scorpion", "qol:amblypygid", "qol:uropygid", "qol:mantis", "qol:mantis_male"], DARK = BIG.slice(0, 4);

// ---- the game's own rules
const rule = (id) => JSON.parse(readFileSync(`${BP}/spawn_rules/${id.slice(4)}.json`, "utf8"))["minecraft:spawn_rules"].conditions;
const tags = (c) => { const f = c["minecraft:biome_filter"]; return (f.any_of ?? [f]).map((t) => t.value); };
const HOME = { "qol:solifuge": "desert", "qol:scorpion": "desert", "qol:mantis": "jungle", "qol:mantis_male": "jungle" };
for (const id of BIG) {
  const land = rule(id).filter((c) => c["minecraft:spawns_on_surface"]), deep = rule(id).filter((c) => c["minecraft:spawns_underground"]);
  ok(land.every((c) => !c["minecraft:spawns_underground"] && tags(c).join() === HOME[id]) && land.length === (HOME[id] ? 1 : 0), `${id}: on the surface ${HOME[id] ? "only in the " + HOME[id] : "nowhere"}`);
  ok(DARK.includes(id) ? deep.length === 1 && deep[0]["minecraft:density_limit"].underground === 1 && deep[0]["minecraft:brightness_filter"].max === 7 : !deep.length, `${id}: ${DARK.includes(id) ? "in dark caves, one at a time" : "no caves"}`);
}

// ---- the helper of the pack, thousands of tries on every ground, by day and by night
const met = (biome, ground, tod, off = []) => {
  SP.spawnsReset(); for (const f of off) SP.setFamilySpawn(f, false);
  const w = new World(), p = mkPlayer("p", w, 0, 0), got = new Set(); w.getBiome = () => ({ id: biome }); w.m.clear(); const base = w.base.bind(w); w.base = (x, y, z) => (y === 63 ? ground : base(x, y, z));
  w.getTopmostBlock = ({ x, z }) => w.getBlock({ x, y: 63, z }); globalThis.__tod = tod;
  for (let i = 0; i < 1500; i++) { globalThis.__ents.length = 0; const r = SP.tryAmbientSpawn(p, true); if (r.ok) got.add(r.id); }
  globalThis.__ents.length = 0; return got;
};
const all = (biome, ground, off) => new Set([...met(biome, ground, 6000, off), ...met(biome, ground, 18000, off)]), none = (s) => BIG.every((id) => !s.has(id));
for (const [b, g] of [["minecraft:plains", "minecraft:grass_block"], ["minecraft:jungle", "minecraft:grass_block"], ["minecraft:beach", "minecraft:sand"], ["minecraft:mesa", "minecraft:red_sand"], ["minecraft:savanna", "minecraft:grass_block"], ["minecraft:extreme_hills", "minecraft:stone"]]) { const s = all(b, g); ok(s.size > 3 && none(s), `${b}: other animals come (${s.size} kinds), none of the big ones`); }
const day = met("minecraft:desert", "minecraft:sand", 6000), night = met("minecraft:desert", "minecraft:sand", 18000);
ok(day.has("qol:solifuge") && !day.has("qol:scorpion") && night.has("qol:scorpion") && night.has("qol:solifuge") && !night.has("qol:amblypygid"), "desert: the solifuge always, the scorpion at night, nobody else of them");
const rest = SP.SPAWN_FAMILIES.map((f) => f.id).filter((f) => f !== "arthropods");
ok(none(all("minecraft:extreme_hills", "minecraft:stone", rest)), "only the arthropods switched on: the last resort of the helper does not bring them either");
ok(none(all("minecraft:desert", "minecraft:sand", ["arthropods"])), "arthropods switched off: not in the desert either");
SP.spawnsReset(); world.setDynamicProperty("qol:spawns", undefined);

SP.initSpawns();
// ---- the guards of a monster room
const lab = () => {
  const w = new World(); w.fill(-4, 19, -4, 4, 25, 4, "minecraft:cobblestone"); w.fill(-3, 20, -3, 3, 24, 3, "minecraft:air"); w.m.set("0,20,0", "minecraft:mob_spawner");
  w.isChunkLoaded = () => w.loaded !== false; w.getBiome = () => ({ id: "minecraft:plains" });
  const inside = function* (v) { for (const [k, t] of w.m) { if (t !== "minecraft:mob_spawner") continue; const [x, y, z] = k.split(",").map(Number); if (x >= v.from.x && x <= v.to.x && y >= v.from.y && y <= v.to.y && z >= v.from.z && z <= v.to.z) yield { x, y, z }; } };
  w.containsBlock = (v) => { w.queries = (w.queries ?? 0) + 1; return !inside(v).next().done; }; w.getBlocks = (v) => ({ getBlockLocationIterator: () => inside(v) });
  w.getBlockFromRay = (h, d, o) => { for (let t = 0; t < o.maxDistance; t += 0.1) { const b = w.getBlock({ x: h.x + d.x * t, y: h.y + d.y * t, z: h.z + d.z * t }); if (b.isSolid) return { block: b }; } };
  return w;
};
const mk = (id, w, x, y, z, look) => { const p = mkPlayer(id, w, x, z); p.location.y = y; p.look = look; p.getHeadLocation = () => ({ x: p.location.x, y: p.location.y + 1.6, z: p.location.z }); p.getViewDirection = () => p.look; return p; };
const reset = (...ps) => { G.guardsReset(); SP.spawnsReset(); world.setDynamicProperty("qol:guards", undefined); world.setDynamicProperty("qol:spawns", undefined); globalThis.__ents.length = 0; globalThis.__players = ps; system.currentTick = 1000; };
const run = (n) => { for (let i = 0; i < n; i++) { system.currentTick += 20; G.guardsStep(); } }, guards = () => globalThis.__ents.filter((e) => e.tags.has("qol_guard"));
const E = { x: 1, y: 0, z: 0 }, Wst = { x: -1, y: 0, z: 0 };
{ const w = lab(), p = mk("a", w, 12, 20, 0.5, Wst); reset(p); run(4); const n = guards().length;
  ok(n >= 1 && n <= 2 && guards().every((e) => DARK.includes(e.typeId) && Math.abs(e.location.x) < 4 && e.location.y === 20), `behind the wall: ${n} guard(s) in the room, on its floor`);
  SP.saveSpawnCfg({ enabled: true, rate: 0 }); for (let i = 0; i < 20; i++) for (const e of guards()) globalThis.__fire("after", "entitySpawn", { entity: e, cause: "Spawned" }); system.__flush(); ok(guards().length === n, "the listener of the spawn menu leaves them, at the rarest rate too");
  globalThis.__ents.length = 0; run(200); p.location.x = 60; run(3); p.location.x = 12; run(50); ok(!guards().length, "killed: the room never gets others, not after coming back either");
  G.guardsReset(); run(20); ok(!guards().length, "nor after the world was closed and opened"); }
{ let burst = 0; const sizes = new Set(); for (let r = 0; r < 60; r++) { const w = lab(), p = mk("a", w, 12, 20, 0.5, Wst); reset(p); let n = 0; for (let i = 0; i < 12; i++) { run(1); burst = Math.max(burst, guards().length - n); n = guards().length; } sizes.add(n); }
  ok(burst === 1 && [...sizes].sort().join() === "1,2", `60 rooms: ${[...sizes].sort().join(" or ")} guards, never two in one tick`); }
{ const w = lab(); w.fill(4, 20, -3, 4, 24, 3, "minecraft:air"); w.fill(5, 20, -3, 14, 24, 3, "minecraft:air"); const p = mk("a", w, 12, 20, 0.5, Wst); reset(p); run(60); ok(!guards().length && !G.guarded().size, "looking into the open room: nobody appears, and the room keeps its chance");
  p.look = E; run(2); ok(guards().length >= 1, "turned round: they are there"); }
{ const w = lab(); w.fill(4, 20, -3, 14, 24, 3, "minecraft:air"); const p = mk("a", w, 12, 20, 0.5, E), q = mk("b", w, 13, 20, 0.5, Wst); reset(p, q); run(60); ok(!guards().length, "two players, one of them looking: nobody appears"); }
{ const w = lab(), p = mk("a", w, 12, 20, 0.5, Wst); reset(p); SP.setFamilySpawn("arthropods", false); run(60); ok(!guards().length && !G.guarded().size, "arthropods switched off: no guards, nothing remembered");
  SP.setFamilySpawn("arthropods", true); for (let i = 0; i < 24; i++) w.spawnEntity("qol:scorpion", { x: 12, y: 20, z: 1 }); run(60); ok(!guards().length && !G.guarded().size, "budget of animals full: they wait");
  globalThis.__ents.length = 0; run(5); ok(guards().length >= 1, "room again: they come"); }
{ const w = lab(), p = mk("a", w, 12, 20, 0.5, Wst); w.m.set("0,19,0", "minecraft:oak_planks"); reset(p); run(20); ok(!guards().length, "a spawner of a mineshaft or a stronghold (not on cobblestone) is not a monster room"); }
{ const w = lab(), p = mk("a", w, 12, 20, 0.5, Wst); w.loaded = false; reset(p); run(20); ok(!guards().length, "land that is not loaded: nothing, no error"); globalThis.__players = []; run(5); ok(true, "nobody in the world: no error"); }
{ const w = lab(), p = mk("a", w, 200, 20, 0.5, Wst); reset(p); w.queries = 0; run(29); ok(w.queries === 1, `standing still far away: one look in ${29 * 20} ticks`); }
{ reset(); world.setDynamicProperty("qol:guards", "broken{"); G.guardsReset(); ok(G.guarded().size === 0, "a broken record counts as none"); }
console.log(fails ? `${fails} FAILED` : "all good"); process.exit(fails ? 1 : 0);
