// The world that remembers (ecosystem.js): off by default and then nothing changes; records that drift and never reach zero; what happened far away is worked out on arrival; traces near the player only; the budget the spawn helper asks.
import { world } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const E = await import("./scripts/ecosystem.js"), S = await import("./scripts/spawns.js"), { REGION } = await import("./scripts/nests.js");
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const w = new World(), p = mkPlayer("p", w, 100, 100), q = mkPlayer("q", w, 5000, 5000);
let day = 10, calls = 0; const search = w.getEntities.bind(w); w.getEntities = (o) => { calls++; return search(o); };
world.getAllPlayers = () => [p]; world.getDay = () => day; world.getTimeOfDay = () => 6000;
const clear = () => { while (w.ents.length) w.ents.pop(); };
const luck = Math.random, fixed = (v, f) => { Math.random = () => v; try { return f(); } finally { Math.random = luck; } };
const walk = (n = 3) => { for (let i = 0; i < n; i++) E.ecoStep(); };

ok(E.ecoOn() === false, "off by default");
walk(); ok(w.writes === 0 && !world.getDynamicProperty("qol:eco"), "off: no block changed, nothing saved");
for (let i = 0; i < 5; i++) w.spawnEntity("qol:look_pangolin_adult", { x: 100, y: 64, z: 100 });
ok(S.tryAmbientSpawn(p, true).ok, "off: a sixth wild one may come, as before");
ok(/wild cap reached \(6\/6\)/.test(S.tryAmbientSpawn(p, true).reason), "off: the old ceiling of six, with its old words");
clear();
ok(fixed(0.999, () => E.ecoPick(["a", "b", "c"], p)) === "c" && fixed(0, () => E.ecoPick(["a", "b", "c"], p)) === "a", "off: every animal has the same chance");

E.setEco(true);
let r = { v: [5, 5, 5], d: 0 }; const low = [9, 9, 9], high = [0, 0, 0];
for (const bias of [0, 0.5, 0.999]) { r = { v: [1, 10, 1], d: 0 }; for (let i = 0; i < 400; i++) { E.dayPasses(r, () => bias); r.v.forEach((n, k) => { low[k] = Math.min(low[k], n); high[k] = Math.max(high[k], n); }); } }
ok(low.every((n) => n >= 1) && high.every((n) => n <= 10), `400 bad, usual and good days: never under 1 nor over 10 (${low} to ${high})`);
r = { v: [1, 1, 1], d: 0 }; for (let i = 0; i < 60; i++) E.dayPasses(r, () => 0.5);
ok(r.v.every((n) => n > 3 && n < 7), `an empty land recovers by itself in 60 days: ${r.v}`);
const lush = E.dayPasses({ v: [5, 9, 5] }, () => 0.5).v, bare = E.dayPasses({ v: [5, 2, 5] }, () => 0.5).v;
ok(lush[0] > bare[0], "more plants, more prey the day after");

calls = 0; fixed(0, () => walk(40));
const rec = E.recordAt(p.location.x, p.location.z);
ok(rec && rec.d === 10 && Object.keys(E.records()).length === 1, "only the region a player stands in is written down");
ok(calls === 0, "the loop never searches for animals");
const changed = [...w.m.keys()].filter((k) => !k.includes("#")).map((k) => k.split(",").map(Number));
ok(changed.length > 0 && changed.length <= 12, `on arrival a trace waits: ${changed.length} blocks`);
ok(changed.every(([x, , z]) => Math.hypot(x - 100, z - 100) >= 20 && Math.hypot(x - 100, z - 100) <= 56), "between 20 and 56 blocks away");
let before = w.writes; day = 11; fixed(0, () => walk(10));
ok(w.writes === before && E.recordAt(100, 100).d === 11, "a new day while he is there: the numbers move, no trace appears");
p.location = { x: 100 + REGION * 3, y: 64, z: 100 }; fixed(0, () => walk()); day = 31; before = w.writes;
p.location = { x: 200, y: 64, z: 200 }; fixed(0, () => walk());
ok(w.writes > before && E.recordAt(100, 100).d === 31, "twenty days later the trace of what happened is there");
E.forgetEco(); ok(E.ecoOn() && E.recordAt(100, 100)?.d === 31, "saved in the world");
day = 5; walk(); ok(E.recordAt(100, 100).d === 5, "the clock set back does no harm");

const scene = (setup) => { const v = new World(); setup?.(v); p.dimension = v; E.setEco(false); world.setDynamicProperty("qol:eco", undefined); E.forgetEco(); E.setEco(true); p.location = { x: 100, y: 64, z: 100 }; day = 50; fixed(0, () => walk(12)); return v; };
ok(scene().writes > 0, "a new world: a trace");
ok(scene((v) => v.fill(40, 64, 40, 160, 64, 160, "minecraft:oak_planks")).writes === 0, "never on or beside something built");
world.gameRules.mobGriefing = false; ok(scene().writes === 0, "never with mob griefing off"); world.gameRules.mobGriefing = true;
const far = scene((v) => { v.getTopmostBlock = () => { throw new Error("LocationInUnloadedChunkError"); }; }); ok(far.writes === 0, "never on land that is not loaded");
delete far.getTopmostBlock; walk(4); ok(far.writes > 0, "and it comes when the land has loaded");
const nether = new World(); nether.id = "minecraft:nether"; p.dimension = nether; walk(); ok(nether.writes === 0, "overworld only");

p.dimension = w; clear();
ok(E.classOf("qol:look_diprotodon_adult") === "star" && E.classOf("qol:worker_ant") === "swarm" && E.classOf("minecraft:cow") === null, "classes: star, swarm, and vanilla ones apart");
ok(["queen", "king", "jaws", "glue", "worker"].every((k) => E.classOf("qol:look_termite_" + k) === "swarm") && E.classOf("qol:look_rhino_grub") === "swarm" && E.classOf("qol:look_beetle_ball") === "herd", "termites and grub are a swarm, the beetle with its ball a herd");
for (let i = 0; i < 5; i++) w.spawnEntity("qol:look_pangolin_adult", { x: 100, y: 64, z: 100 });
ok(E.mayEnter("qol:look_megatherium_adult", p).ok, "five stars: a sixth fits");
w.spawnEntity("qol:look_pangolin_adult", { x: 100, y: 64, z: 100 });
ok(!E.mayEnter("qol:look_megatherium_adult", p).ok && !S.tryAmbientSpawn(p, true).ok, "six stars: full, and the spawn helper obeys");
clear(); for (let i = 0; i < 12; i++) w.spawnEntity("qol:worker_ant", { x: 100, y: 64, z: 100 });
ok(E.mayEnter("qol:look_megatherium_adult", p).ok, "twelve ants leave room for a star");
world.getAllPlayers = () => [p, q]; clear(); for (let i = 0; i < 6; i++) w.spawnEntity("qol:look_pangolin_adult", { x: 5000, y: 64, z: 5000 });
ok(E.mayEnter("qol:look_megatherium_adult", p).ok, "each player has a budget of his own");
E.recordAt(100, 100); E.records()["0,0"].v = [1, 1, 10];
let pang = 0; for (let i = 0; i < 4000; i++) if (E.ecoPick(["qol:look_pangolin_adult", "qol:look_diprotodon_adult"], p) === "qol:look_pangolin_adult") pang++;
ok(pang > 2600 && pang < 3150, `much ant, little grass: the pangolin turns up more often, never always: ${pang}/4000`);
world.getAllPlayers = () => [p]; day = 60; E.feedLand(() => [9, 2, 1]); p.location = { x: 4000, y: 64, z: 4000 }; walk(); for (let i = 0; i < 40; i++) { day++; walk(1); }
r = E.recordAt(4000, 4000).v; ok(r[0] > 6 && r[1] < 4.5 && r[2] < 4, `a biome gives its own numbers: ${r}`); E.feedLand();
E.setEco(false); before = w.writes; day = 90; walk(5); ok(w.writes === before, "switched off again: still");

// With herds walking through (walkers), a region's days no longer depend on when somebody looks.
const daily = (visits, id) => { world.setDynamicProperty("qol:eco", undefined); E.forgetEco(); E.setEco(true); const v = new World(); v.id = "minecraft:overworld"; p.dimension = v; v.getTopmostBlock = () => { throw new Error("not loaded"); }; p.location = { x: id * REGION + 9, y: 64, z: 9 }; for (const d of visits) { day = d; walk(1); } return JSON.stringify(E.recordAt(p.location.x, 9).v); };
let equal = 0, moved = 0; E.walkers((rx, rz, d) => (d % 24 === 3 ? 0.8 : 0));
for (let id = 1; id <= 20; id++) if (daily(Array.from({ length: 19 }, (_, i) => 201 + i), id) === daily([201, 219], id)) equal++;
ok(equal === 20, `the same numbers whether looked at every day or only at the end: ${equal} of 20 regions`);
E.walkers((rx, rz, d) => 0); const without = Array.from({ length: 20 }, (_, i) => JSON.parse(daily([240, 243], i + 1))[0]); E.walkers((rx, rz, d) => (d === 243 ? 1 : 0));
Array.from({ length: 20 }, (_, i) => JSON.parse(daily([240, 243], i + 1))[0]).forEach((v, i) => { if (v > without[i]) moved++; });
ok(moved === 20, `a herd that crossed today is felt: more prey in ${moved} of 20 regions`); E.walkers(null);
