// The grave (floor_grave.js), second trade of the floor: which deaths leave a body and which none, one for a massacre, the steps in order and by their hours, what is seen and what waits, what a player built or took,
// the log kept apart, and off means nothing. The wood comes from floor_wood.mjs.
import { world, system, __subs } from "@minecraft/server";
import { mkPlayer } from "./world_mock.mjs";
import { wood, ticks, jobs, loops, gap } from "./floor_wood.mjs";
const F = await import("./scripts/floor.js"), G = await import("./scripts/floor_grave.js"), N = await import("./scripts/nests.js");
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };
const warned = []; console.warn = (t) => warned.push(t);
const { LOG } = await import("./scripts/floor_log.js"); const { FIRE } = await import("./scripts/floor_fire.js"); delete LOG.look; for (const k of ["look", "day"]) delete FIRE[k];                  // no log here, unless a test writes one

world.setDynamicProperty("qol:nest_salt", 7);
const mounds = {}; for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) mounds[`${i},${j}`] = { s: 0 };
let day = 10, w = wood(), here; const p = mkPlayer("p", w, 40, 40), q = mkPlayer("q", w, 40, 40);
world.getAllPlayers = () => here; world.getDay = () => day; world.getDimension = () => w; const clock = (h) => { globalThis.__tod = h * 1000; };
const saved = () => world.getDynamicProperty("qol:floor"), away = () => ({ x: 1, y: 0, z: 0 }), towards = () => ({ x: -1, y: 0, z: 0 });
const scene = (setup) => { F.setFloor(false); jobs.length = 0; w.ents.length = 0; w = wood(); here = [p]; day = 10; clock(6); world.gameRules.mobGriefing = true; p.dimension = q.dimension = w; p.location = { x: 60, y: 64, z: 40 }; p.getViewDirection = q.getViewDirection = away; world.setDynamicProperty("qol:nests", JSON.stringify(mounds)); N.forgetNests(); setup?.(w); F.setFloor(true); ticks(500); return w; };
const animal = (id, x, z, more = {}) => { const m = w.spawnEntity(id, { x: x + .5, y: more.y ?? 64, z: z + .5 }); m.nameTag = more.name ?? ""; m.getDynamicProperty = (k) => (k === "qol:orig" ? more.orig : undefined); for (const t of more.tags ?? []) m.addTag(t); m.getComponent = (n) => (more.has ?? []).includes(n) ? {} : undefined; return m; };
const kill = (m) => { globalThis.__fire("after", "entityDie", { deadEntity: m }); m.remove(); m.isValid = true; };          // the game still answers for it
const dies = (id = "minecraft:rabbit", x = 40, z = 40, more) => { kill(animal(id, x, z, more)); ticks(70); };
const cells = (id, x = 40, z = 40, r = 9) => [...w.m].filter(([k, t]) => { if (k.includes("#") || t !== id) return false; const [a, , b] = k.split(",").map(Number); return Math.hypot(a - x, b - z) <= r; }).map(([k]) => k.split(",").map(Number));
const bodies = () => cells(G.CARCASS, 0, 0, 1e6), graves = () => Object.values(F.records()).flatMap((r) => r.grave ?? []);
const state = (n) => { const [x, y, z] = bodies()[0]; return w.perm(x, y, z).getState(n); };
const looks = (n) => { for (let i = 0; i < n; i++) { F.floorStep(); ticks(100); } };
const at = (d, h) => { day = d; clock(h); };
const set = (x, y, z, id) => { w.getBlock({ x, y, z }).setType(id); globalThis.__fire("after", "playerPlaceBlock", { player: p, block: { location: { x, y, z }, dimension: w, typeId: id } }); };
const dig = (x, y, z) => { const was = w.typeAt(x, y, z); w.getBlock({ x, y, z }).setType("minecraft:air"); globalThis.__fire("after", "playerBreakBlock", { player: p, block: { location: { x, y, z }, dimension: w, typeId: "minecraft:air" }, brokenBlockPermutation: { type: { id: was } } }); };
const SOIL = "qol:floor_sign", FERN = "minecraft:fern", LEAF = "minecraft:leaf_litter";

// ---- off
F.initFloor(); ticks(3); clock(6); here = [p]; dies(); globalThis.__fire("after", "entitySpawn", { cause: "Born", entity: animal("minecraft:rabbit", 40, 40) }); const waiting = jobs.length; set(40, 64, 41, "minecraft:stone"); dig(40, 63, 40); looks(3);
ok(w.writes === 2 && !w.searches && !waiting && !jobs.length && loops() === 0 && saved() === undefined, "off by default: a death leaves no body, search, timer or record");

// ---- which deaths
scene(); kill(animal("minecraft:rabbit", 40, 40)); ok(!bodies().length, "the body waits"); ticks(19); ok(!bodies().length, "until the animal that fell is gone"); ticks(26);
ok(bodies().length === 1 && graves().length === 1, "a rabbit dies: one body"); const [bx, by, bz] = bodies()[0];
ok(by === 64 && Math.hypot(bx - 40, bz - 40) > 0 && Math.hypot(bx - 40, bz - 40) < 4.5 && w.typeAt(bx, 63, bz) === "minecraft:grass_block", "beside where it fell, on the ground");
ok(JSON.parse(saved()).r["0,0"].grave.length === 1, "and in the record at once"); ok(!w.items.length && w.ents.length === 0, "no item, no animal of ours");
const leaves = (id, more, setup) => { scene(setup); dies(id, 40, 40, more); return bodies().length; }, young = { has: ["minecraft:is_baby"] };
for (const id of ["minecraft:chicken", "minecraft:bat", "minecraft:parrot", "qol:shrew"]) ok(leaves(id) === 1, `${id}: a body`);
for (const id of ["minecraft:fox", "minecraft:ocelot"]) ok(leaves(id, young) === 1 && leaves(id) === 0, `${id}: only a young one`);
for (const id of ["minecraft:wolf", "minecraft:pig", "minecraft:zombie", "minecraft:player", "qol:look_termite_worker", "qol:seagull", "minecraft:item"]) ok(leaves(id, young) === 0, `${id}: none`);
ok(leaves("minecraft:rabbit", { name: "Bob" }) === 0, "with a name: none"); const BAR = "§c§8██████████ §f0/3"; ok(leaves("minecraft:rabbit", { name: BAR, tags: ["qol_bar"], orig: "" }) === 1, "struck by a player, the health bar in place of its name: a body"); ok(leaves("minecraft:rabbit", { name: BAR, tags: ["qol_bar"], orig: "Bob" }) === 0, "a name under the health bar: none"); ok(leaves("minecraft:parrot", { has: ["minecraft:is_tamed"] }) === 0, "tamed: none"); ok(leaves("minecraft:rabbit", { tags: ["qolzoo_calm"] }) === 0, "of the zoo: none");
scene(); const lead = w.spawnEntity("minecraft:item", { x: 41, y: 64, z: 40 }); lead.getComponent = () => ({ itemStack: { typeId: "minecraft:lead" } }); dies(); ok(!bodies().length, "a lead lies beside it: it was on one, none");
scene(); const meat = w.spawnEntity("minecraft:item", { x: 41, y: 64, z: 40 }); meat.getComponent = () => ({ itemStack: { typeId: "minecraft:rabbit" } }); dies(); ok(bodies().length === 1 && meat.isValid, "what it drops lies there untouched");
scene((v) => v.m.set("44,64,40", "minecraft:oak_fence")); let kid = animal("minecraft:chicken", 40, 40); globalThis.__fire("after", "entitySpawn", { cause: "Born", entity: kid }); ticks(5); kid.location = { x: 20, y: 64, z: 20 }; kill(kid); ticks(70); ok(!bodies().length, "born beside a fence: none, wherever it dies");
scene(); kid = animal("minecraft:chicken", 40, 40); globalThis.__fire("after", "entitySpawn", { cause: "Born", entity: kid }); ticks(5); kill(kid); ticks(70); ok(bodies().length === 1, "born in the wild: a body");
for (const [name, setup] of [["another land", (v) => { v.biome = "minecraft:taiga"; }], ["a fence seven blocks away", (v) => v.m.set("47,64,40", "minecraft:oak_fence")], ["a log that lies near", (v) => { v.m.set("45,64,40", "minecraft:spruce_log"); v.m.set("45,64,41", "minecraft:spruce_log"); v.m.set("45,64,42", "minecraft:spruce_log"); for (const z of [40, 41, 42]) v.m.set(`45,65,${z}`, "minecraft:spruce_log"); }],
  ["bare stone", (v) => { v.base = (x, y) => (y < 64 ? "minecraft:stone" : "minecraft:air"); }], ["water", (v) => { v.base = (x, y) => (y < 60 ? "minecraft:stone" : y < 65 ? "minecraft:water" : "minecraft:air"); }], ["a cave", (v) => { v.fill(20, 68, 20, 60, 68, 60, "minecraft:dirt"); }], ["flowers all round", (v) => { v.fill(30, 64, 30, 50, 64, 50, "minecraft:poppy"); }],
  ["trunks all round", (v) => { for (let x = 30; x < 50; x += 2) for (let z = 30; z < 50; z += 2) v.fill(x, 64, z, x, 70, z, "minecraft:spruce_log"); }], ["land half loaded", (v) => { v.gone = { near: (x) => x > 46 }; }], ["mob griefing off", () => { world.gameRules.mobGriefing = false; }]]) { ok(leaves("minecraft:rabbit", {}, setup) === 0 && !graves().length, `none: ${name}`); w.gone = gap; }
scene(); kill(animal("minecraft:rabbit", 40, 40)); world.gameRules.mobGriefing = false; ticks(70); ok(!bodies().length, "mob griefing switched off in that second: none"); world.gameRules.mobGriefing = true;
scene(); w.id = "minecraft:nether"; dies(); ok(!bodies().length, "not in another dimension"); w.id = "minecraft:overworld";
scene(); mounds["0,0"] = { s: 1, x: 60, y: 64, z: 60 }; world.setDynamicProperty("qol:nests", JSON.stringify(mounds)); N.forgetNests(); dies(); ok(!bodies().length, "nor near an anthill"); mounds["0,0"] = { s: 0 };

scene((v) => v.fill(30, 64, 30, 50, 64, 50, "minecraft:poppy")); kill(animal("minecraft:rabbit", 40, 40)); let most = 0; const read0 = w.getBlock; let reads = 0; w.getBlock = (b) => { reads++; return read0(b); }; for (let i = 0; i < 70; i++) { reads = 0; ticks(1); most = Math.max(most, reads); } ok(!bodies().length && most < 60, `where no spot is good the search is spread out: ${most} blocks read in one tick at most`);
let flat = 0; for (let n = 0; n < 8; n++) { scene((v) => { v.base = (x, y) => (y < 64 + (x > 40 ? 1 : 0) ? "minecraft:podzol" : "minecraft:air"); }); dies(); const [x, y] = bodies()[0] ?? []; if (x === 39 ? y === 64 : x < 39 || x > 41) flat++; } ok(flat === 8, `beside a step it lies where the ring will be flat: ${flat} of 8`);
scene((v) => { v.base = (x, y, z) => (y < 64 + ((x * 3 + z * 5) % 7 + 7) % 2 ? "minecraft:podzol" : "minecraft:air"); }); kill(animal("minecraft:rabbit", 40, 40, { y: 65 })); ticks(36); ok(bodies().length === 1, "on rough ground the body is there within a second of the animal's going");
// ---- a massacre and a farm
scene(); let asks = 0; const ask0 = w.containsBlock; w.containsBlock = (...a) => { asks++; return ask0(...a); }; dies(); const one = asks, search = w.searches; for (let i = 0; i < 100; i++) kill(animal("minecraft:rabbit", 38 + i % 5, 38 + i % 7)); ticks(60);
ok(bodies().length === 1 && asks === one && w.searches === search, `a hundred more die there: one body, no question to the land beyond the first ${one}`);
scene(); asks = 0; w.m.set("44,64,40", "minecraft:oak_fence"); const ask1 = w.containsBlock; w.containsBlock = (...a) => { asks++; return ask1(...a); }; for (let i = 0; i < 100; i++) dies("minecraft:chicken", 40, 40 + i % 2); ok(!bodies().length && asks <= 19, `a farm beside a fence: none, and ${asks} questions for a hundred deaths`);
scene(); dies("minecraft:rabbit", 30, 30); ticks(500); dies("minecraft:rabbit", 37, 30); ok(bodies().length === 1, "another within ten blocks: none"); dies("minecraft:rabbit", 60, 30); ticks(500); dies("minecraft:rabbit", 30, 70); ok(bodies().length === 2, "never more than two in a square"); dies("minecraft:rabbit", 130, 30); ok(bodies().length === 3, "the next square has its own");
scene(); for (let i = 0; i < 70; i++) { ticks(500); dies("minecraft:rabbit", 48 + 96 * i, 48); } const kept = new Set(graves().map((g) => g[2])), lost = bodies().map(([x]) => x).filter((x) => !kept.has(x)); ok(graves().length === 60 && lost.length > 2 && Math.max(...lost) < Math.min(...kept) && saved().length < 5000, `seventy squares: ${graves().length} in the record, the oldest forgotten, ${saved().length} letters`);

// ---- the steps
const fresh = (setup) => { scene(setup); dies(); return graves()[0]; };
let g = fresh(); const [, , gx, gy, gz] = g; const total = () => [...w.m].filter(([k, t]) => !k.includes("#") && +k.split(",")[1] < 64).length; const under = total();
looks(4); ok(g[0] === G.BODY && state("qol:deep") === 0, "by day it lies there"); at(10, 14); looks(2); ok(g[0] === G.BODY, "till dusk is an hour past");
at(10, 15); looks(2); ok(g[0] === G.SUNK && state("qol:deep") === 1, "two hours into the night: a finger lower"); at(10, 18); looks(2); ok(g[0] === G.LEAVES && state("qol:deep") === 2 && cells(LEAF).length === 8, "midnight: half sunk, the litter lifted round it in a ring");
at(10, 21); looks(2); ok(g[0] === G.LOW && state("qol:deep") === 3, "then hardly to be seen"); at(10, 23); looks(2); ok(g[0] === G.LOW, "to the end of the night"); at(11, 0); looks(2); ok(g[0] === G.RING && !bodies().length && cells(SOIL).length === 8 && !cells(LEAF).length, "at dawn: no body, a ring of soil");
ok(w.typeAt(gx, gy, gz) === "minecraft:air", "with nothing in the middle, where it lay"); at(12, 12); looks(2); ok(g[0] === G.RING, "a day later: still soil"); at(13, 1); looks(2); ok(g[0] === G.FERNS && cells(FERN).length === 4 && cells(SOIL).length === 5, "after two days: four ferns in the ring");
ok(cells(FERN).every(([x, y, z]) => w.typeAt(x, y - 1, z) === "minecraft:grass_block") && total() === under, "they stand on earth, and no block under it was turned");
day = 60; const w0 = w.writes; looks(5); ok(!graves().length && cells(FERN).length === 4 && w.writes === w0, "then the record forgets it and it belongs to the wood"); dies(); ok(bodies().length === 1 || graves().length <= 1, "and another may come");
g = fresh(); at(200, 6); looks(1); ok(g[0] === G.FERNS && !bodies().length && cells(FERN).length === 4, "months away: found as it would be, in one go");
g = fresh(); F.floorCommand("day 1", p); ok(g[0] === G.RING && cells(SOIL).length === 8, "day 1: a ring at once"); F.floorCommand("day 2", p); ok(g[0] === G.FERNS, "day 2 more: ferns"); 
g = fresh(); p.getViewDirection = towards; F.floorCommand("day 3", p); ok(g[0] === G.FERNS, "even before his eyes, when he asks for it");
g = fresh(); ok(/Grave at .*a small body, 0 hours/.test(F.tellFloor(p)), F.tellFloor(p)); scene(); looks(1); ok(/No grave/.test(F.tellFloor(Object.assign(p, { location: { x: 40, y: 64, z: 40 } }))), "info says so when there is none");
scene(); clock(20); dies(); g = graves()[0]; looks(1); ok(g[0] === G.BODY, "killed at night: a body first"); at(11, 1); looks(1); ok(g[0] === G.LEAVES, "it sinks at the same pace"); at(11, 8); looks(1); ok(g[0] === G.RING, "and is gone in the morning");
g = fresh(); at(9, 3); looks(3); ok(g[0] === G.BODY && g[1] === 9 * 24 + 3, "the clock set back: it counts from there, no harm");

// ---- before somebody's eyes
g = fresh(); p.location = { x: gx + 20, y: 64, z: gz }; p.getViewDirection = towards; at(10, 23); const steps = [], put0 = w.writes; for (let i = 0; i < 20; i++) { const n = w.writes; looks(1); steps.push(g[0]); if (w.writes - n > 2) steps.push(-1); }
ok(steps.join() === "2,3,4,5,6,7,8,9,10,11,12,12,12,12,12,12,12,12,12,12", `watched it sinks one step for each look, a finger or a leaf: ${steps.slice(0, 12)}`);
at(11, 5); looks(5); ok(g[0] === G.LOW && !cells(SOIL).length, "the ring waits while somebody looks"); here = [p, q]; p.getViewDirection = away; q.location = { x: gx + 5, y: 64, z: gz }; looks(6); ok(g[0] === G.LOW, "or stands beside it"); q.location = { x: gx + 30, y: 64, z: gz }; q.getViewDirection = towards; looks(6); ok(g[0] === G.LOW, "or a second player looks");
q.getViewDirection = away; looks(3); ok(g[0] === G.RING, "and comes behind their backs"); at(14, 1); p.getViewDirection = towards; looks(6); ok(g[0] === G.RING && !cells(FERN).length, "so do the ferns"); here = [p]; p.getViewDirection = away; looks(2); ok(g[0] === G.FERNS, "in their turn");

// ---- what somebody built, took or changed
const gone = (f, h = 18, step = G.LEAVES) => { const o = fresh(); if (h !== 6) { at(h > 23 ? 11 : 10, h % 24); looks(1); } if (o[0] !== (h === 6 ? G.BODY : step)) return `wrong step ${o[0]}`; const [, , x, y, z] = o; f(x, y, z); return !graves().length && !bodies().length && !cells(SOIL).length; };
ok(gone((x, y, z) => dig(x, y, z)) === true && !w.items.length, "the body broken: given up, nothing gained"); looks(5); at(20, 1); looks(3); ok(!cells(SOIL).length && !cells(FERN).length, "and nothing comes up there");
ok(gone((x, y, z) => set(x, y + 1, z, "minecraft:dirt")) === true, "a block of earth put on it: given up at once"); ok(gone((x, y, z) => set(x + 2, y, z, "minecraft:oak_planks"), 6) === true, "planks two blocks away: given up"); ok(w.typeAt(...[graves()[0]?.[2] ?? 0, 64, 0]) !== G.CARCASS, "no body left");
ok(gone((x, y, z) => set(x, y, z, "minecraft:torch")) === true && cells("minecraft:torch").length === 1, "a torch in its place: the torch stays"); ok(gone((x, y, z) => set(x + 1, y, z, "minecraft:cobblestone"), 24, G.RING) === true && cells("minecraft:cobblestone").length === 1, "somebody builds in the ring of soil: the soil goes, his block stays");
ok(gone((x, y, z) => { set(x + 1, y, z, "minecraft:spruce_log"); }) === true, "a trunk put beside it: given up");
g = fresh(); w.m.set(`${g[2] + 2},64,${g[4]}`, "minecraft:oak_planks"); at(11, 1); looks(1); ok(!graves().length && !bodies().length && !cells(SOIL).length, "what no event told is seen before the next step");
g = fresh(); at(11, 1); looks(1); for (const [x, y, z] of cells(SOIL).slice(0, 7)) w.m.set(`${x},${y},${z}`, "minecraft:air"); at(14, 1); looks(2); ok(!cells(FERN).length && !cells(SOIL).length && !graves().length, "soil mostly taken away: no ferns");
g = fresh(); at(11, 1); looks(1); const [sx, sy, sz] = cells(SOIL)[0]; dig(sx, sy - 1, sz); ok(w.typeAt(sx, sy, sz) === "minecraft:air", "the ground dug from under a plate of soil: the plate goes too");
g = fresh((v) => { for (let x = 30; x < 50; x++) for (let z = 30; z < 50; z++) if ((x + z) % 4 === 0) v.m.set(`${x},64,${z}`, "minecraft:poppy"); }); const poppies = cells("minecraft:poppy").length; at(200, 1); looks(2); ok(g?.[0] === G.FERNS && cells("minecraft:poppy").length === poppies, "flowers in the ring stay");
g = fresh((v) => { v.base = (x, y, z) => (y < 64 + (x > gx ? 1 : 0) ? "minecraft:podzol" : "minecraft:air"); }); if (g) { at(11, 1); looks(1); } ok(g && cells(SOIL).length >= 6 && cells(SOIL).every(([x, y, z]) => w.typeAt(x, y - 1, z) === "minecraft:podzol"), "on a step of the land every plate lies on ground"); at(14, 1); looks(1); ok(cells(FERN).length && cells(FERN).every(([x, y, z]) => w.typeAt(x, y - 1, z) === "minecraft:podzol"), "and every fern stands on it");

// ---- the log
scene(); F.touch(0, 0).log = [2, 2, 10, 46, 64, 40, 0]; dies(); ok(!bodies().length, "within twelve blocks of a log: none"); F.touch(0, 0).log = [2, 2, 10, 70, 64, 40, 0]; ticks(500); dies(); ok(bodies().length === 1, "further off: a body");
g = graves()[0]; F.touch(0, 0).log = [2, 2, 10, g[2] + 8, 64, g[4], 0]; at(11, 1); looks(1); ok(!graves().length && !bodies().length && !cells(SOIL).length, "a log laid there meanwhile: the grave gives way");
scene(); F.touch(0, 0).log = [2, 2, 10, 50, 64, 40, 0]; w.getBlock({ x: 50, y: 64, z: 42 }).setPermutation({ type: { id: SOIL }, states: { "qol:mark": "soil", "qol:side": "ground" }, getState(k) { return this.states[k]; } }); dig(50, 63, 42); ok(w.typeAt(50, 64, 42) === SOIL, "a mark of the log is not ours to take");

// ---- land that goes, a reload, off in the middle
scene((v) => { v.gone = { near: (x) => x > 84 }; }); dies("minecraft:rabbit", 78, 40); ok(!bodies().length && w.refused === 0, "a death at the edge of the land: none, and the land that is not there is not asked"); w.gone = gap; ticks(500); dies("minecraft:rabbit", 78, 40);
w.gone = { near: (x) => x > graves()[0][2] + 2 }; w.refused = 0; at(11, 1); looks(3); ok(graves()[0][0] === G.BODY && w.refused === 0, "nor at a step"); w.gone = gap;
g = fresh(); w.gone = { near: (x) => x < gx + 1 }; at(11, 1); let n0 = w.writes; looks(4); ok(w.writes === n0 && g[0] === G.BODY, "half of the land unloaded: it waits whole"); w.gone = gap; looks(1); ok(g[0] === G.RING, "and goes on when it is back");
g = fresh(); kill(animal("minecraft:rabbit", 60, 60)); w.gone = { near: () => true }; here = []; ticks(60); looks(3); ok(bodies().length === 1 && !jobs.length, "the player leaves in that second: no body, no error, no timer"); w.gone = gap; here = [p];
g = fresh(); at(10, 18); looks(1); F.forgetFloor(); at(11, 1); ok(graves()[0] !== g && graves()[0][0] === G.LEAVES, "a reload in the middle: the record knows its step"); looks(1); ok(graves()[0][0] === G.RING && cells(SOIL).length === 8, "and it ends as it should");
g = fresh(); at(10, 18); looks(1); F.floorCommand("off", p); ok(!bodies().length && saved() === undefined && loops() === 0, "off in the middle: the body goes, no record, no loop"); n0 = w.writes; at(20, 1); looks(3); dies(); ok(w.writes === n0 && !jobs.length, "and nothing more happens");
scene(); kill(animal("minecraft:rabbit", 40, 40)); F.setFloor(false); ticks(60); ok(!bodies().length && saved() === undefined, "off in that very second: none");
g = fresh(); F.touch(5, 5).grave = [[1, 240, 500, 64, 500, 0]]; w.gone = { near: (x) => x > 300 }; w.refused = 0; F.setFloor(false); ok(!bodies().length && w.refused === 0, "off with a grave in land that is not loaded: it is not asked"); w.gone = gap;
g = fresh(); w.gone = { near: () => true }; F.setFloor(false); w.gone = gap; ok(bodies().length === 1, "switched off while its land is away: the body stays"); F.setFloor(true); p.location = { x: 40, y: 64, z: 56 }; p.getViewDirection = () => ({ x: 0, y: 0, z: -1 }); looks(2); ok(bodies().length === 1, "the next floor waits while he looks at it");
p.getViewDirection = away; looks(1); ok(!bodies().length, "and clears it behind his back"); dies(); looks(3); ok(bodies().length === 1, "but never one that is in the record");
ok(!warned.length, `no warning in all this: ${warned.slice(0, 3)}`);
console.log(bad ? `${bad} wrong` : "all right");
