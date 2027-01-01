// Overworld spawn rules, despawn safety, live spawns.js controller, presets & resetCfg checks.
import { readFileSync, existsSync } from "node:fs";
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";

const BP = process.env.QOL_BP;
let fails = 0;
const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };

const ROAMING_10 = [
  "look_diprotodon_adult",
  "look_megatherium_adult",
  "look_thylacoleo_adult",
  "look_whollydooleya_adult",
  "look_palorchestes_adult",
  "look_pangolin_adult",
  "look_echidna_adult",
  "look_beetle_adult",
  "look_rhino_male",
  "look_rhino_female",
];

// 1. All 10 roaming look_* have spawn rules & minecraft:despawn (no persistent)
for (const name of ROAMING_10) {
  const srPath = `${BP}/spawn_rules/${name}.json`;
  const entPath = `${BP}/entities/${name}.json`;
  ok(existsSync(srPath), `spawn_rules/${name}.json exists`);
  const sr = JSON.parse(readFileSync(srPath, "utf8"));
  const cond = sr["minecraft:spawn_rules"]?.conditions?.[0];
  ok(
    sr["minecraft:spawn_rules"]?.description?.population_control === "animal" &&
    cond?.["minecraft:density_limit"]?.surface >= 2 &&
    cond?.["minecraft:weight"]?.default >= 10 &&
    cond?.["minecraft:brightness_filter"]?.min === 7 &&
    cond?.["minecraft:biome_filter"]?.any_of?.length >= 2,
    `spawn_rules/${name}.json valid animal rule with density_limit>=2 and weight>=10`,
  );
  const rawSr = JSON.stringify(sr);
  ok(!rawSr.includes('"birch_forest"') && !rawSr.includes('"dark_forest"'), `spawn_rules/${name}.json has no invalid birch_forest/dark_forest tags`);
  const ent = JSON.parse(readFileSync(entPath, "utf8"));
  const comps = ent["minecraft:entity"]?.components ?? {};
  ok(Boolean(comps["minecraft:despawn"]?.despawn_from_distance) && !comps["minecraft:persistent"], `entities/${name}.json uses despawn_from_distance`);
}

// Non-roaming look_* remain untouched (persistent)
for (const name of ["look_beetle_ball", "look_rhino_grub", "look_termite_worker"]) {
  ok(!existsSync(`${BP}/spawn_rules/${name}.json`), `no spawn rule for non-roaming ${name}`);
  const ent = JSON.parse(readFileSync(`${BP}/entities/${name}.json`, "utf8"));
  ok(Boolean(ent["minecraft:entity"]?.components?.["minecraft:persistent"]), `${name} remains persistent`);
}

// 2. The 4 previously uncapped existing animals now have density_limit
for (const [name, cap] of [["pelican", 3], ["seagull", 3], ["frigatebird", 2], ["kangaroo", 3]]) {
  const sr = JSON.parse(readFileSync(`${BP}/spawn_rules/${name}.json`, "utf8"));
  const got = sr["minecraft:spawn_rules"]?.conditions?.[0]?.["minecraft:density_limit"]?.surface;
  ok(got === cap, `spawn_rules/${name}.json density_limit.surface === ${cap} (got ${got})`);
}

// 3. Live spawns.js controller checks
const SP = await import("./scripts/spawns.js");
const CFG = await import("./scripts/config.js");
const MENU = await import("./scripts/menu.js");

SP.spawnsReset();
SP.initSpawns();

const def = SP.getSpawnCfg();
ok(def.enabled === true && def.rate === 2 && Object.keys(def.off).length === 0, "spawns default ON at Normal (100%)");
ok(SP.SPAWN_FAMILIES.length === 7, "7 spawn families configured");
ok(SP.familyOfEntity("qol:look_diprotodon_adult") === "megafauna", "familyOfEntity maps diprotodon -> megafauna");
ok(SP.familyOfEntity("qol:look_beetle_adult") === "arthropods", "familyOfEntity maps look_beetle_adult -> arthropods");
ok(SP.familyOfEntity("qol:kangaroo") === "lurkers", "familyOfEntity maps kangaroo -> lurkers");

const w = new World();
const pl = mkPlayer("p1", w, 0, 0);

// Disable megafauna and fire entitySpawn events
SP.setFamilySpawn("megafauna", false);
const wild = w.spawnEntity("qol:look_diprotodon_adult", { x: 10, y: 64, z: 10 });
const manual = w.spawnEntity("qol:look_diprotodon_adult", { x: 11, y: 64, z: 10 });
manual.addTag("qol_manual");
const zooTag = w.spawnEntity("qol:look_diprotodon_adult", { x: 12, y: 64, z: 10 });
zooTag.addTag("qolzoo_hub");
const eventTag = w.spawnEntity("qol:look_diprotodon_adult", { x: 13, y: 64, z: 10 });
eventTag.addTag("qol_event");
const named = w.spawnEntity("qol:look_diprotodon_adult", { x: 14, y: 64, z: 10 });
named.nameTag = "Buddy";
const tamed = w.spawnEntity("qol:look_diprotodon_adult", { x: 15, y: 64, z: 10 });
const origGetComp = tamed.getComponent.bind(tamed);
tamed.getComponent = (n) => (n === "minecraft:is_tamed" ? {} : origGetComp(n));

// Egg grace near (30, 64, 30)
system.currentTick = 100;
globalThis.__fire("after", "itemUseOn", {
  source: pl,
  itemStack: { typeId: "qol:look_diprotodon_adult_spawn_egg" },
  block: { location: { x: 30, y: 64, z: 30 } },
});
const egged = w.spawnEntity("qol:look_diprotodon_adult", { x: 31, y: 64, z: 31 });

// Non-overworld entity should never be removed
const zooDim = { id: "qol:zoo" };
const inZooDim = w.spawnEntity("qol:look_diprotodon_adult", { x: 0, y: 64, z: 0 });
inZooDim.dimension = zooDim;

// Other family (arthropods) still allowed
const beetle = w.spawnEntity("qol:look_beetle_adult", { x: 20, y: 64, z: 20 });

// Non-Spawned cause (e.g. SpawnEgg / Command) ignored
const loaded = w.spawnEntity("qol:look_diprotodon_adult", { x: 16, y: 64, z: 10 });

for (const [ent, cause] of [
  [wild, "Spawned"],
  [manual, "Spawned"],
  [zooTag, "Spawned"],
  [eventTag, "Spawned"],
  [named, "Spawned"],
  [tamed, "Spawned"],
  [egged, "Spawned"],
  [inZooDim, "Spawned"],
  [beetle, "Spawned"],
  [loaded, "Loaded"],
]) {
  globalThis.__fire("after", "entitySpawn", { entity: ent, cause });
}
system.__flush();

ok(wild.isValid === false, "disabled wild megafauna (cause: Spawned) is removed");
ok(manual.isValid === true, "qol_manual megafauna preserved");
ok(zooTag.isValid === true, "qolzoo_* megafauna preserved");
ok(eventTag.isValid === true, "qol_event megafauna preserved");
ok(named.isValid === true, "named megafauna preserved");
ok(tamed.isValid === true, "tamed megafauna preserved");
ok(egged.isValid === true, "eggGrace megafauna preserved");
ok(inZooDim.isValid === true, "qol:zoo dimension entity preserved");
ok(beetle.isValid === true, "enabled family (arthropods) allowed");
ok(loaded.isValid === true, "non-Spawned cause preserved");
ok(SP.spawnStats.blocked === 1 && SP.spawnStats.allowed >= 1, `spawnStats recorded blocked=1 allowed=${SP.spawnStats.allowed}`);

// 4. nearbyEcosystem & clearDisabledWild
const extraWild = w.spawnEntity("qol:look_megatherium_adult", { x: 5, y: 64, z: 5 });
const rep = SP.nearbyEcosystem(pl, 64);
ok(rep.byFamily.megafauna >= 6 && rep.byFamily.arthropods === 1 && rep.wild >= 2 && rep.protected >= 5,
  `nearbyEcosystem counts match (mega=${rep.byFamily.megafauna}, wild=${rep.wild}, prot=${rep.protected})`);

const cleared = SP.clearDisabledWild(pl, 96);
ok(cleared === 2 && extraWild.isValid === false && loaded.isValid === false && manual.isValid === true && named.isValid === true && beetle.isValid === true,
  `clearDisabledWild removed 2 disabled wild mobs and spared protected/enabled (cleared=${cleared})`);

// 5. applyProfile (personal only, never alters [World] spawns or player control prefs) & resetCfg
SP.saveSpawnCfg({ enabled: true, rate: 1, off: { megafauna: true } });
CFG.forgetCfg(pl.id);
CFG.getCfg(pl).gestures = true;
const pEco = MENU.applyProfile(pl, "ecosystem");
ok(pEco.ok && CFG.getCfg(pl).profile === "ecosystem" && CFG.getCfg(pl).schizo === false && CFG.getCfg(pl).gestures === true &&
  SP.getSpawnCfg().enabled === true && SP.getSpawnCfg().rate === 1 && SP.getSpawnCfg().off.megafauna === true,
  "applyProfile(ecosystem) updates personal cfg, keeps gestures & leaves [World] spawns untouched");

const pClean = MENU.applyProfile(pl, "clean");
ok(pClean.ok && CFG.getCfg(pl).profile === "clean" && CFG.getCfg(pl).fillMode === true &&
  SP.getSpawnCfg().enabled === true && SP.getSpawnCfg().off.megafauna === true,
  "applyProfile(clean) sets QoL ON & leaves [World] spawns untouched");

const pMin = MENU.applyProfile(pl, "minimal");
ok(pMin.ok && CFG.getCfg(pl).minimap === false && CFG.getCfg(pl).nightVision === false && CFG.getCfg(pl).gestures === true &&
  SP.getSpawnCfg().enabled === true && SP.getSpawnCfg().off.megafauna === true,
  "applyProfile(minimal) strips HUD while keeping gestures & [World] spawns");

const pFull = MENU.applyProfile(pl, "full");
ok(pFull.ok && CFG.getCfg(pl).schizo === true && SP.getSpawnCfg().enabled === true && SP.getSpawnCfg().off.megafauna === true,
  "applyProfile(full) restores personal features & leaves [World] spawns untouched");

SP.saveSpawnCfg({ enabled: true, rate: 2, off: {} });

CFG.getCfg(pl).minimap = false;
CFG.getCfg(pl).mapSize = 2;
CFG.getCfg(pl).profile = "minimal";
CFG.saveCfg(pl);
const afterReset = CFG.resetCfg(pl);
ok(afterReset.minimap === true && afterReset.mapSize === 0 && afterReset.profile === "full" && afterReset.nightVision === true, "resetCfg restores player defaults");

// 6. Valid birch/roofed biome tags present & ambient Overworld spawner respects enabled/off/cap
const megaSr = readFileSync(`${BP}/spawn_rules/look_megatherium_adult.json`, "utf8");
ok(megaSr.includes('"birch"') && megaSr.includes('"roofed"'), "look_megatherium_adult uses valid birch & roofed tags");

SP.spawnsReset();
const aw = new World();
const ap = mkPlayer("a1", aw, 0, 0);
globalThis.__players = [ap];
const ambRes = SP.tryAmbientSpawn(ap, true);
ok(ambRes.ok && ambRes.id.startsWith("qol:") && SP.spawnStats.assisted === 1, `tryAmbientSpawn spawns habitat mob in Overworld (${ambRes.id})`);

// Fill wild cap (6 total) and confirm spawnsTick skips cleanly
for (let i = 0; i < 6; i++) aw.spawnEntity("qol:look_diprotodon_adult", { x: 4 + i, y: 64, z: 4 });
const capRes = SP.tryAmbientSpawn(ap, true);
ok(!capRes.ok && /cap reached/.test(capRes.reason), `tryAmbientSpawn respects 6-mob wild cap (${capRes.reason})`);

// Disabled world spawns skip cleanly
SP.saveSpawnCfg({ enabled: false, rate: 2, off: {} });
const offRes = SP.tryAmbientSpawn(ap, true);
ok(!offRes.ok && /OFF/.test(offRes.reason), `tryAmbientSpawn respects world spawns OFF (${offRes.reason})`);

// spawnsTick only runs every 200 ticks
SP.spawnsReset();
SP.saveSpawnCfg({ enabled: true, rate: 2, off: {} });
const tw = new World();
const tp = mkPlayer("t1", tw, 0, 0);
globalThis.__players = [tp];
SP.spawnsTick(50);
ok(SP.spawnStats.assisted === 0, "spawnsTick skips non-200 tick");
SP.spawnsTick(200);
ok(SP.spawnStats.assisted === 1, "spawnsTick spawns on tick 200 when under cap");

// 6b. Latest Kings replace legacy blocky Kings in Overworld (zero duplicates, despawn, coat randomize, legacy guard)
ok(!existsSync(`${BP}/spawn_rules/therizinosaurus.json`) && !existsSync(`${BP}/spawn_rules/baryonyx.json`), "legacy therizinosaurus & baryonyx spawn rules removed");
for (const [name, wantBiomes, minWeight, checkCoat, maxWeight = Infinity, onlyThese = false] of [
  ["look_therizinosaurus_canon", ["forest", "taiga", "birch", "roofed"], 2, true, 2],
  ["look_baryonyx_concept", ["river", "swamp", "mangrove_swamp"], 6, true, 6, true],
  ["look_baryonyx_fossil_mix", ["river", "swamp", "mangrove_swamp"], 4, false, 4, true],
]) {
  const srPath = `${BP}/spawn_rules/${name}.json`;
  ok(existsSync(srPath), `spawn_rules/${name}.json exists`);
  const sr = JSON.parse(readFileSync(srPath, "utf8"));
  const desc = sr["minecraft:spawn_rules"]?.description;
  const cond = sr["minecraft:spawn_rules"]?.conditions?.[0];
  const gotBiomes = (cond?.["minecraft:biome_filter"]?.any_of ?? []).map((x) => x.value ?? x.all_of[0].value);
  ok(
    desc?.population_control === "animal" &&
    cond?.["minecraft:density_limit"]?.surface === 1 &&
    cond?.["minecraft:weight"]?.default >= minWeight && cond["minecraft:weight"].default <= maxWeight &&
    wantBiomes.every((b) => gotBiomes.includes(b)) && (!onlyThese || gotBiomes.length === wantBiomes.length),
    `spawn_rules/${name}.json valid animal rule (density=1, weight ${cond?.["minecraft:weight"]?.default}, at least ${minWeight}${maxWeight < Infinity ? ` and at most ${maxWeight}` : ""}, biomes=${gotBiomes.join(",")})`,
  );
  if (onlyThese) ok(JSON.stringify(cond["minecraft:biome_filter"].any_of[0]) === JSON.stringify({ all_of: [{ test: "has_biome_tag", operator: "==", value: "river" }, { test: "has_biome_tag", operator: "!=", value: "frozen" }] }), `spawn_rules/${name}.json leaves the frozen rivers out`);
  const ent = JSON.parse(readFileSync(`${BP}/entities/${name}.json`, "utf8"));
  const comps = ent["minecraft:entity"]?.components ?? {};
  const spawned = JSON.stringify(ent["minecraft:entity"]?.events?.["minecraft:entity_spawned"] ?? {});
  ok(
    Boolean(comps["minecraft:despawn"]?.despawn_from_distance) && !comps["minecraft:persistent"] &&
    (!checkCoat || spawned.includes("qol:look_coat")),
    `entities/${name}.json uses despawn_from_distance${checkCoat ? " and randomizes qol:look_coat on spawn" : ""}`,
  );
}
for (const name of ["look_therizinosaurus_condor", "look_therizinosaurus_cassowary", "look_therizinosaurus_crane"]) {
  ok(!existsSync(`${BP}/spawn_rules/${name}.json`), `no Overworld spawn rule for Zoo showcase ${name}`);
  const ent = JSON.parse(readFileSync(`${BP}/entities/${name}.json`, "utf8"));
  ok(Boolean(ent["minecraft:entity"]?.components?.["minecraft:persistent"]), `${name} remains persistent (Zoo-only)`);
}
// The helper brings the Therizinosaurus only to the woods, and there a third as often as its neighbours; the two Baryonyx only to rivers, their banks, swamps and mangroves, as often as any other. The dice are fixed: the counts below never change by luck.
{
  const KING = "qol:look_therizinosaurus_canon", FISHERS = ["qol:look_baryonyx_concept", "qol:look_baryonyx_fossil_mix"], GRASS = "minecraft:grass_block", TRIES = 6000, dice = Math.random;
  let reads = 0, tries = 0; // `beside`: what the land is called from 9 blocks east of each spot, and the biome of the spot itself everywhere else
  const picks = (biome, ground, tod, off = [], beside = null, from = 9) => {
    let s = 7; Math.random = () => (s = (s * 48271) % 2147483647) / 2147483647;
    SP.spawnsReset(); SP.saveSpawnCfg({ enabled: true, rate: 2, off: Object.fromEntries(off.map((f) => [f, true])) });
    const w = new World(), p = mkPlayer("k1", w, 0, 0), got = {}; w.m.clear();
    const base = w.base.bind(w); w.base = (x, y, z) => (y === 63 ? ground : base(x, y, z));
    w.getTopmostBlock = ({ x, z }) => w.getBlock({ x, y: 63, z });
    let spot = null; reads = 0; tries = TRIES;
    w.getBiome = ({ x }) => { reads++; spot ??= x; const at = beside !== null && x - spot >= from ? beside : biome; if (at === null) throw new Error("land not loaded"); return { id: `minecraft:${at}` }; };
    globalThis.__tod = tod;
    for (let i = 0; i < TRIES; i++) { spot = null; globalThis.__ents.length = 0; const r = SP.tryAmbientSpawn(p, true); if (r.ok) got[r.id] = (got[r.id] ?? 0) + 1; }
    return got;
  };
  for (const biome of ["plains", "savanna", "swampland", "jungle", "meadow", "flower_forest", "mangrove_swamp", "cherry_grove", null]) {
    const day = picks(biome, GRASS, 6000), night = picks(biome, GRASS, 18000);
    ok(!day[KING] && !night[KING] && Object.keys(day).filter((id) => !FISHERS.includes(id)).length === 12, `${biome ?? "biome that cannot be read"}: no Therizinosaurus by the helper, the 12 others of the green land come`);
  }
  for (const biome of ["plains", "savanna", "meadow", "forest", "taiga", "jungle", "bamboo_jungle", "beach", "ocean", "lush_caves", "frozen_river", null]) {
    const day = picks(biome, GRASS, 6000), night = picks(biome, GRASS, 18000);
    ok(FISHERS.every((id) => !day[id] && !night[id]), `${biome ?? "biome that cannot be read"}: no Baryonyx by the helper, day or night`);
  }
  for (const biome of ["river", "swampland", "swampland_mutated", "mangrove_swamp"]) for (const tod of [6000, 18000]) {
    const got = picks(biome, biome === "mangrove_swamp" ? "minecraft:mud" : GRASS, tod), others = Object.entries(got).filter(([id]) => !FISHERS.includes(id)).map(([, n]) => n), mean = others.reduce((a, b) => a + b, 0) / others.length, part = FISHERS.map((id) => (got[id] ?? 0) / mean);
    ok(others.length === (tod === 6000 ? 12 : 16) && part.every((n) => n > 0.8 && n < 1.25), `${biome}, ${tod === 6000 ? "day" : "night"}: the two Baryonyx come ${part.map((n) => n.toFixed(2)).join(" and ")} times as often as another animal (wanted: as often)`);
  }
  ok(FISHERS.every((id) => !picks("river", "minecraft:sand", 6000)[id] && !picks("river", "minecraft:gravel", 6000)[id]), "at the river only on green ground, as before");
  // The bank: the land beside a river mostly bears the name of its neighbour.
  const ratio = (got) => { const others = Object.entries(got).filter(([id]) => !FISHERS.includes(id) && id !== KING).map(([, n]) => n), mean = others.reduce((a, b) => a + b, 0) / others.length; return FISHERS.map((id) => (got[id] ?? 0) / mean); };
  for (const biome of ["plains", "savanna", "meadow", "forest", "flower_forest", "roofed_forest"]) for (const tod of [6000, 18000]) {
    const part = ratio(picks(biome, GRASS, tod, [], "river"));
    ok(part.every((n) => n > 0.8 && n < 1.25), `${biome} beside a river, ${tod === 6000 ? "day" : "night"}: the two Baryonyx come ${part.map((n) => n.toFixed(2)).join(" and ")} times as often as another animal (wanted: as often)`);
  }
  for (const biome of ["jungle", "jungle_edge", "bamboo_jungle", "taiga", "mega_taiga", "redwood_taiga_mutated", "cold_taiga", "ice_plains", "ice_plains_spikes", "ice_mountains", "cold_beach", "grove", "snowy_slopes", "jagged_peaks", "frozen_peaks", "frozen_ocean", "frozen_river", null]) {
    const day = picks(biome, GRASS, 6000, [], "river"), night = picks(biome, GRASS, 18000, [], "river");
    ok(FISHERS.every((id) => !day[id] && !night[id]), `${biome ?? "biome that cannot be read"}: no Baryonyx even beside a river`);
  }
  for (const other of ["frozen_river", "ocean", "beach", "swampland"]) ok(FISHERS.every((id) => !picks("plains", GRASS, 6000, [], other)[id]), `plains beside ${other}: no Baryonyx, only a river has banks`);
  ok(FISHERS.every((id) => !picks("plains", GRASS, 6000, [], "river", 14)[id]), "plains 14 blocks from the river: no Baryonyx, that is no longer the bank");
  ok(FISHERS.every((id) => !picks("plains", "minecraft:sand", 6000, [], "river")[id]), "sand beside a river: no Baryonyx, as before");
  picks("plains", GRASS, 6000); ok(reads > tries && reads <= tries * 5, `away from a river the bank costs at most 4 more biome reads an attempt (${(reads / tries - 1).toFixed(2)})`);
  picks("plains", GRASS, 6000, ["kings"]); ok(reads === tries, "the kings switched off: not one extra read");
  for (const [b, g] of [["jungle", GRASS], ["swampland", GRASS], ["plains", "minecraft:sand"], ["plains", "minecraft:stone"]]) { picks(b, g, 6000, [], "river"); ok(reads === tries, `${b}, ${g.slice(10)}: already decided, not one extra read`); }
  for (const biome of ["forest", "birch_forest", "roofed_forest", "dappled_forest", "taiga", "cold_taiga", "mega_taiga", "redwood_taiga_mutated", "extreme_hills_plus_trees"]) {
    const got = picks(biome, GRASS, 6000), others = Object.entries(got).filter(([id]) => id !== KING && !FISHERS.includes(id)).map(([, n]) => n), mean = others.reduce((a, b) => a + b, 0) / others.length, part = (got[KING] ?? 0) / mean;
    ok(others.length === 12 && part > 0.2 && part < 0.5, `${biome}: the Therizinosaurus comes ${part.toFixed(2)} times as often as another animal (wanted: a third)`);
  }
  ok(!picks("forest", "minecraft:sand", 6000)[KING] && !picks("taiga", "minecraft:stone", 6000)[KING], "in the woods only on green ground, as before");
  const only = SP.SPAWN_FAMILIES.map((f) => f.id).filter((f) => f !== "kings");
  const resort = { ...picks("desert", "minecraft:sand", 6000, only), ...picks("extreme_hills", "minecraft:stone", 6000, only), ...picks("plains", GRASS, 6000, only) };
  ok(!Object.keys(resort).length, "only the kings switched on: the last resort of the helper brings none of the three out of its home");
  Math.random = dice; globalThis.__tod = undefined; globalThis.__ents.length = 0; SP.spawnsReset(); SP.saveSpawnCfg({ enabled: true, rate: 2, off: {} });
}
const kingsFam = SP.SPAWN_FAMILIES.find((f) => f.id === "kings");
ok(
  JSON.stringify(kingsFam?.entities) === JSON.stringify(["qol:look_therizinosaurus_canon", "qol:look_baryonyx_concept", "qol:look_baryonyx_fossil_mix"]),
  "SPAWN_FAMILIES kings lists latest Canon Therizinosaurus & Concept + Fossil Baryonyx",
);
ok(
  SP.LEGACY_REPLACED_WILD?.has("qol:therizinosaurus") && SP.LEGACY_REPLACED_WILD?.has("qol:baryonyx"),
  "LEGACY_REPLACED_WILD exports legacy therizinosaurus & baryonyx",
);
SP.spawnsReset();
const lw = new World();
const lp = mkPlayer("lp1", lw, 0, 0);
const legWild = lw.spawnEntity("qol:therizinosaurus", { x: 10, y: 64, z: 10 });
const legBary = lw.spawnEntity("qol:baryonyx", { x: 11, y: 64, z: 10 });
const legManual = lw.spawnEntity("qol:therizinosaurus", { x: 12, y: 64, z: 10 });
legManual.addTag("qol_manual");
const legZoo = lw.spawnEntity("qol:baryonyx", { x: 13, y: 64, z: 10 });
legZoo.addTag("qolzoo_hub");
const legNamed = lw.spawnEntity("qol:therizinosaurus", { x: 14, y: 64, z: 10 });
legNamed.nameTag = "OldKing";
const legTamed = lw.spawnEntity("qol:baryonyx", { x: 15, y: 64, z: 10 });
const origLegComp = legTamed.getComponent.bind(legTamed);
legTamed.getComponent = (n) => (n === "minecraft:is_tamed" ? {} : origLegComp(n));
system.currentTick = 300;
globalThis.__fire("after", "itemUseOn", {
  source: lp,
  itemStack: { typeId: "qol:therizinosaurus_spawn_egg" },
  block: { location: { x: 40, y: 64, z: 40 } },
});
const legEgg = lw.spawnEntity("qol:therizinosaurus", { x: 41, y: 64, z: 40 });
for (const ent of [legWild, legBary, legManual, legZoo, legNamed, legTamed, legEgg]) {
  globalThis.__fire("after", "entitySpawn", { entity: ent, cause: "Spawned" });
}
system.__flush();
ok(
  legWild.isValid === false && legBary.isValid === false &&
  legManual.isValid === true && legZoo.isValid === true && legNamed.isValid === true &&
  legTamed.isValid === true && legEgg.isValid === true,
  "LEGACY_REPLACED_WILD blocks wild old Kings while sparing manual/zoo/named/tamed/egg",
);

console.log(fails ? `\n${fails} FAILED` : "\nall passed");
process.exit(fails ? 1 : 0);
