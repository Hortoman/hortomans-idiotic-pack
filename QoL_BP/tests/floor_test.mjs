// The floor of the woods (floor.js) and its first trade, the log (floor_log.js): off means nothing at all; one log for each square, on wild ground only, never while somebody looks; stages in order over 400 days;
// termites tagged, never more than three, gone in time and when their land loads again; what a player built or took is left alone.
import { world, system, BlockTypes, BlockPermutation, __subs } from "@minecraft/server";
import { mkPlayer } from "./world_mock.mjs";
import { wood, ticks, jobs, loops, gap } from "./floor_wood.mjs";
const F = await import("./scripts/floor.js"), L = await import("./scripts/floor_log.js"), N = await import("./scripts/nests.js");
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };
const warned = []; console.warn = (t) => warned.push(t);

// this test is about the log alone: the other trades have tests of their own
for (const [f, n] of [["grave", "GRAVE"], ["dung", "DUNG"], ["fire", "FIRE"], ["sap", "SAP"], ["night", "NIGHT"]]) { const t = (await import(`./scripts/floor_${f}.js`))[n]; for (const k of Object.keys(t)) if (k !== "id") delete t[k]; }
world.setDynamicProperty("qol:nest_salt", 7);
let day = 10, w = wood(); const p = mkPlayer("p", w, 40, 40), q = mkPlayer("q", w, 40, 40);
const east = () => ({ x: 1, y: 0, z: 0 }); p.getViewDirection = q.getViewDirection = east;
let here = [p]; world.getAllPlayers = () => here; world.getDay = () => day; world.getDimension = () => w;
const saved = () => world.getDynamicProperty("qol:floor");
const scene = (setup) => { F.setFloor(false); w.ents.length = 0; w = wood(); here = [p]; day = 10; p.dimension = q.dimension = w; p.location = { x: 40, y: 64, z: 40 }; p.getViewDirection = east; world.setDynamicProperty("qol:nests", JSON.stringify(mounds)); N.forgetNests(); setup?.(w); F.setFloor(true); return w; };
const mounds = {}; for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) mounds[`${i},${j}`] = { s: 0 };                   // no anthill anywhere, unless a test says so
const looks = (n) => { for (let i = 0; i < n; i++) { F.floorStep(); ticks(100); } };
const wander = (n = 40) => { for (let i = 0; i < n; i++) { p.location = { x: 48 + 40 * Math.cos(i), y: 64, z: 48 + 40 * Math.sin(i) }; const a = i * 2; p.getViewDirection = () => ({ x: Math.cos(a), y: 0, z: Math.sin(a) }); looks(1); } };
const all = () => Object.entries(F.records()).filter(([, r]) => r.log).map(([k, r]) => [k, r]);
const kinds = (v) => { const n = {}; for (const [k, t] of v.m) if (!k.includes("#")) n[t.slice(t.indexOf(":") + 1)] = (n[t.slice(t.indexOf(":") + 1)] ?? 0) + 1; return n; };
const mine = () => w.ents.filter((e) => e.isValid && e.tags.has(F.TAG));
const wooden = (log) => { const out = []; for (const [k, t] of w.m) if (!k.includes("#") && t === "minecraft:spruce_log") { const [x, y, z] = k.split(",").map(Number); if (Math.hypot(x - log[3], z - log[5]) < 7) out.push({ x, y, z }); } return out; };
const chop = (who, b) => { const was = w.typeAt(b.x, b.y, b.z); w.getBlock(b).setType("minecraft:air"); globalThis.__fire("after", "playerBreakBlock", { player: who, block: { location: b, dimension: w, typeId: "minecraft:air" }, brokenBlockPermutation: { type: { id: was } } }); };
const visit = (log) => { p.location = { x: log[3] + 20, y: 64, z: log[5] }; p.getViewDirection = east; };                     // near it, with his back to it

// ---- off
F.initFloor(); ticks(3);
ok(F.floorOn() === false && saved() === undefined, "off by default, nothing saved");
F.floorStep(); looks(5); chop(p, { x: 40, y: 63, z: 40 }); ticks(50);
ok(w.writes === 1 && !w.ents.length && !w.searches && loops() === 0 && !jobs.length && saved() === undefined, "off: no block, no animal, no search, no loop, no record");

// ---- laying
scene(); ok(loops() === 1, "on: one look every 100 ticks"); F.setFloor(true); ok(loops() === 1, "on twice: still one");
wander(); let logs = all();
ok(logs.length >= 2, `walking about for a while lays logs: ${logs.length}`);
ok(new Set(logs.map(([k]) => k)).size === logs.length && logs.every(([k, r]) => k === `${F.squareOf(r.log[3])},${F.squareOf(r.log[5])}`), "one for each square, inside it");
ok(logs.every(([k, r]) => { const [i, j] = k.split(",").map(Number); return (i + j) % 2 ? r.log[0] >= L.EARTH : r.log[0] <= L.LIVED; }), `beside a log that is lived in the next is already black earth: ${logs.map(([, r]) => r.log[0])}`);
const n1 = kinds(w); ok(n1.leaf_litter > 10 && n1.leaf_litter / logs.length < 200, `litter round them, under 200 plates each: ${n1.leaf_litter} for ${logs.length}`);
const lookOn = scene(); let seen = 0; const put0 = lookOn.getBlock; lookOn.getBlock = (b) => { const g = put0(b); for (const f of ["setType", "setPermutation"]) { const s = g?.[f]; if (s) g[f] = (t) => { const a = p.location, v = p.getViewDirection(), d = Math.hypot(b.x - a.x, b.z - a.z); if ((/log/.test(t.type?.id ?? t)) && (d < 20 || ((b.x - a.x) * v.x + (b.z - a.z) * v.z) / d > 0.45)) seen++; s(t); }; } return g; };
wander(); ok(all().length >= 2 && seen === 0, `never before anybody's eyes nor beside him: ${seen} blocks seen`);
// he turns round every three ticks: what counts is where he looks when the first block falls
let caught = 0, begun = 0; for (let n = 0; n < 5; n++) { const spun = scene(); let last = -99; const put1 = spun.getBlock; spun.getBlock = (b) => { const g = put1(b); for (const f of ["setType", "setPermutation"]) { const s = g?.[f]; if (s) g[f] = (t) => { if (system.currentTick - last > 6) { begun++; const v = p.getViewDirection(), d = Math.hypot(b.x - p.location.x, b.z - p.location.z); if ((b.x - p.location.x) * v.x / d > 0.45) caught++; } last = system.currentTick; s(t); }; } return g; };
for (let i = 0; i < 80; i++) { p.location = { x: 48 + 40 * Math.cos(i), y: 64, z: 48 + 40 * Math.sin(i) }; p.getViewDirection = () => ({ x: Math.floor(system.currentTick / 3) % 2 ? 1 : -1, y: 0, z: 0 }); looks(1); } }
ok(begun >= 10 && caught === 0, `nor when he turns round meanwhile: ${begun} begun, ${caught} seen`); p.getViewDirection = east;
let logsSeen = 0, crowned = 0; for (let n = 0; n < 6; n++) { scene((v) => { for (let x = -99; x < 200; x += 11) for (let z = -99; z < 200; z += 11) v.m.set(`${x},67,${z}`, "minecraft:spruce_leaves"); }); wander(); for (const [, r] of all()) { logsSeen++; if (wooden(r.log).some((b) => [...w.m].some(([c, t]) => { if (t !== "minecraft:spruce_leaves") return false; const [x, , z] = c.split(",").map(Number); return Math.abs(x - b.x) <= 1 && Math.abs(z - b.z) <= 1; }))) crowned++; } }
ok(logsSeen >= 4 && !crowned, `never touching a leaf, or felling the tree takes the log along: ${logsSeen} laid, ${crowned} too near`);
{ let seen = 0, near = 0; for (let n = 0; n < 6; n++) { scene((v) => { for (let x = -99; x < 200; x += 15) for (let z = -99; z < 200; z += 15) for (let y = 64; y < 74; y++) v.m.set(`${x},${y},${z}`, "minecraft:birch_log"); }); wander(); for (const [, r] of all()) { seen++; if (wooden(r.log).some((b) => [-2, -1, 0, 1, 2].some((i) => [-2, -1, 0, 1, 2].some((j) => w.typeAt(b.x + i, 70, b.z + j) === "minecraft:birch_log")))) near++; } } ok(seen >= 4 && !near, `and never within two blocks of a trunk: ${seen} laid, ${near} too near`); }
const edge = scene((v) => { v.gone = { near: (x) => x > 64 }; }); p.location = { x: 40, y: 64, z: 40 }; p.getViewDirection = () => ({ x: 0, y: 0, z: 1 }); looks(160); ok(edge.refused === 0, `land that is not loaded is not asked, for a refused question is dear: ${edge.refused} in 160 looks`);          // up to 16 blocks past the edge a log may reach over it
for (const [name, setup] of [["another land", (v) => { v.biome = "minecraft:taiga"; }], ["planks here and there", (v) => { for (let x = -100; x < 200; x += 9) for (let z = -100; z < 200; z += 9) v.m.set(`${x},64,${z}`, "minecraft:oak_planks"); }],
  ["a torch every nine blocks", (v) => { for (let x = -100; x < 200; x += 9) for (let z = -100; z < 200; z += 9) v.m.set(`${x},64,${z}`, "minecraft:torch"); }],
  ["logs that lie", (v) => { for (let x = -100; x < 200; x += 9) for (let z = -100; z < 200; z += 9) v.getBlock({ x, y: 64, z }).setPermutation(BlockPermutation.resolve("minecraft:spruce_log", { pillar_axis: "x" })); }],
  ["walls of standing logs", (v) => { for (let x = -100; x < 200; x += 9) for (let z = -100; z < 200; z += 9) for (let i = 0; i < 4; i++) v.m.set(`${x + i},64,${z}`, "minecraft:spruce_log"); for (let x = -100; x < 200; x += 9) for (let z = -100; z < 200; z += 9) for (let i = 0; i < 4; i++) v.m.set(`${x + i},65,${z}`, "minecraft:spruce_log"); }],
  ["steep land", (v) => { v.base = (x, y, z) => (y < 64 + ((x * 3 + z * 5) % 4 + 4) % 4 ? "minecraft:podzol" : "minecraft:air"); }], ["land not loaded", (v) => { v.gone = { near: () => true }; }], ["mob griefing off", () => { world.gameRules.mobGriefing = false; }]]) {
  const v = scene(setup), before = v.writes; wander(30); ok(v.writes === before && !all().length, `lays nothing: ${name}`); world.gameRules.mobGriefing = true;
}
scene(); mounds["0,0"] = { s: 1, x: 48, y: 64, z: 48 }; scene(); wander(60);
ok(all().every(([, r]) => Math.hypot(r.log[3] - 48, r.log[5] - 48) >= 48), `48 blocks from an anthill: ${all().map(([, r]) => Math.round(Math.hypot(r.log[3] - 48, r.log[5] - 48)))}`); mounds["0,0"] = { s: 0 };
world.setDynamicProperty("qol:nest_salt", 7); const wish = N.siteOf(0, 0) ?? N.siteOf(1, 0) ?? N.siteOf(0, 1), key = wish && `${Math.floor(wish.x / N.REGION)},${Math.floor(wish.z / N.REGION)}`;
scene(); const keep = mounds[key]; delete mounds[key]; scene(); ok(wish && !F.farFromMounds(wish.x + 60, wish.z) && F.farFromMounds(wish.x + 71, wish.z), "nor where an anthill may still rise"); mounds[key] = keep;

// ---- 400 days
const lived = (many = 1) => { for (let t = 0; t < 40; t++) { scene(); world.setDynamicProperty("qol:nest_salt", 1000 + t); F.setFloor(false); F.setFloor(true); wander(); const f = all().filter(([, r]) => r.log[0] === L.LIVED); if (f.length >= many) return f[0]; } };
let [k, r] = lived(); const first = [...r.log]; let order = [r.log[0]], took = [], lastDay = day, plates = 0;
for (let i = 0; i < 400; i++) { day++; visit(r.log); looks(3); if (r.log[0] !== order.at(-1)) { order.push(r.log[0]); took.push(day - lastDay); lastDay = day; } plates = Math.max(plates, Object.entries(F.records()).length); }
ok(order.join() === "2,3,4,5", `400 days: ${order.join(" > ")}, after ${took.join(", ")} days, and then it stays`);
const near = (id) => [...w.m].filter(([c, t]) => !c.includes("#") && t === id && Math.hypot(+c.split(",")[0] - first[3], +c.split(",")[2] - first[5]) < 7).length;
ok(near("minecraft:spruce_sapling") === 5 && near("minecraft:mud") >= 20, `at the end: ${near("minecraft:spruce_sapling")} small trees in ${near("minecraft:mud")} blocks of black earth`);
ok([...w.m].filter(([c, t]) => t === "minecraft:spruce_sapling").every(([c]) => { const [x, y, z] = c.split(",").map(Number); return w.typeAt(x, y - 1, z) === "minecraft:mud"; }), "each of them stands on earth");
const once = JSON.stringify(r); F.forgetFloor(); ok(F.floorOn() && JSON.stringify(F.recordOf(...k.split(",").map(Number))) === once, "the record survives a reload"); F.setFloor(true);
[k, r] = lived(); p.location = { x: 5000, y: 64, z: 5000 }; w.biome = "x"; day += 200; looks(3); w.biome = "minecraft:mega_taiga"; visit(r.log); let before = w.writes; looks(4);
ok(r.log[0] === L.TREES && r.d === day && r.l === 4 && w.writes > before, "200 days away: worked out on arrival, in one go");
[k, r] = lived(); day += 3; p.location = { x: r.log[3] + 20, y: 64, z: r.log[5] }; p.getViewDirection = () => ({ x: -1, y: 0, z: 0 }); before = r.log[0]; looks(5);
ok(r.log[0] === before && r.log[1] === before + 1, "a log somebody looks at waits"); p.getViewDirection = east; looks(4); ok(r.log[0] === before + 1, "and changes behind his back");
[k, r] = lived(); day = 2; visit(r.log); looks(3); ok(r.log[0] === L.LIVED && r.d === 2, "the clock set back does no harm");
[k, r] = lived(); visit(r.log); F.floorCommand("day 3", p); ticks(15); ok(r.log[0] === L.SOFTENED, "day 3: one stage further at once"); ok(/soft/.test(F.tellFloor(Object.assign(p, { location: { x: r.log[3], y: 64, z: r.log[5] } }))), F.tellFloor(p));
ok(/A log/.test(L.LOG.goTo(Object.assign(p, { teleport(l) { this.location = l; } }))) && Math.hypot(p.location.x - r.log[3], p.location.z - r.log[5]) < 8, "log: takes you to the nearest");
// the command that lays one at once, for whoever tests
{ const ask = (t) => { p.msgs = []; F.floorCommand(t, p); return p.msgs.join(); }, have = () => all().map(([, r]) => r.log[0]);
  scene(); p.sendMessage = (m) => p.msgs.push(m); const first = ask("log 3"); ticks(60);
  ok(/soft, \d+ blocks away/.test(first) && have().join() === "3", `log 3: a soft one near him at once, before his eyes: ${first}`);
  const [, lies] = all()[0], far = Math.hypot(lies.log[3] - p.location.x, lies.log[5] - p.location.z); ok(far >= 6 && far <= 41 && lies.log[3] > p.location.x, `before him and not on him: ${far.toFixed(0)} blocks`);
  for (const n of [1, 2, 3, 4, 5, 1]) { ask(`log ${n}`); ticks(60); const want = wooden(all()[0][1].log).length; ok(have().join() === String(n) && (n < 4 ? want > 30 : want < 20), `log ${n}: the same log at that stage, ${want} blocks of wood`); }
  scene((v) => { v.biome = "minecraft:taiga"; }); ok(/giant taiga only/.test(ask("log 2")) && !all().length, "elsewhere it says where they lie, and lays nothing");
  scene((v) => { for (let x = -100; x < 200; x += 3) for (let z = -100; z < 200; z += 3) for (let y = 64; y < 70; y++) v.m.set(`${x},${y},${z}`, "minecraft:spruce_log"); }); const before = w.writes; ok(/No room here/.test(ask("log 2")) && w.writes === before, "no room: it says so and changes nothing");
  scene(); ok(/log yet|A log/.test(ask("log 9")) && !all().length, "a stage that does not exist lays nothing"); }

// ---- what a player built or took
let spotted = [0, 0]; const near2 = (id) => [...w.m].filter(([c, t]) => t === id && Math.hypot(+c.split(",")[0] - spotted[0], +c.split(",")[2] - spotted[1]) < 8).length;
[k, r] = lived(); visit(r.log); w.getBlock({ x: r.log[3] + (r.log[6] < 2 ? 0 : 3), y: 64, z: r.log[5] + (r.log[6] < 2 ? 3 : 0) }).setType("minecraft:oak_planks"); before = wooden(r.log).length; day += 30; looks(6);
ok(r.log[0] === L.LIVED && wooden(r.log).length === before, "planks beside the log: it is left alone");
[k, r] = lived(); visit(r.log); const mate = wooden(r.log)[0]; w.getBlock({ x: r.log[3], y: 64 + 3, z: r.log[5] }).setType("minecraft:spruce_log"); day += 30; looks(6); ok(r.log[0] === L.LIVED, "a log a player put on it: left alone too");
[k, r] = lived(); visit(r.log); for (let y = 64; y < 70; y++) w.getBlock({ x: r.log[3] + (r.log[6] < 2 ? 0 : 4), y, z: r.log[5] + (r.log[6] < 2 ? 4 : 0) }).setType("minecraft:spruce_log"); day += 30; looks(6); ok(r.log[0] === L.TREES, "a trunk three blocks from it does not stop it");
[k, r] = lived(); visit(r.log); const swapped = wooden(r.log).filter((b) => b.y === 66).slice(0, 2); for (const b of swapped) w.getBlock(b).setType("minecraft:stone"); day += 30; looks(6); ok(swapped.every((b) => w.typeAt(b.x, b.y, b.z) === "minecraft:stone") && r.log[0] === L.TREES, "a block somebody changed in it stays his");
[k, r] = lived(); spotted = [r.log[3], r.log[5]]; visit(r.log); for (const b of wooden(r.log)) w.getBlock(b).setType("minecraft:air"); day += 30; looks(6); ok(r.log === 0 && !near2("qol:floor_sign") && !near2("minecraft:mud") && !near2("minecraft:spruce_sapling"), "a log mined away: its marks go, nothing comes up, nothing is laid again");
[k, r] = lived(); spotted = [r.log[3], r.log[5]]; visit(r.log); for (const b of wooden(r.log)) chop(p, b); ticks(900); ok(r.log === 0 && near2("qol:floor_sign") === 0 && mine().length === 0, "chopped away block by block: no mark, no animal left"); looks(20); ok(r.log === 0, "and no new one in its place");

// ---- opening it
[k, r] = lived(); visit(r.log); const cut = wooden(r.log).find((b) => b.y === 66); chop(p, cut); ticks(12);
ok(mine().length === 3 && mine().filter((e) => /jaws/.test(e.typeId)).length === 1 && w.sounds >= 3, `opened: ${mine().map((e) => e.typeId.slice(17))}, and it drums`);
ok(mine().find((e) => /jaws/.test(e.typeId)).events.join() === "qol:look_move,qol:look_move", "the big head beats on the wood");
ok(mine().every((e) => w.typeAt(Math.floor(e.location.x), 65, Math.floor(e.location.z)) === "minecraft:air"), "they stand in the hollow, not in the wood");
const cut2 = wooden(r.log).find((b) => b.y === 65); chop(q, cut2); ticks(50); ok(mine().length === 3, "two players at one log: still three");
ticks(760); ok(mine().length === 0 && [cut, cut2].every((b) => w.typeAt(b.x, b.y, b.z) === "minecraft:packed_mud"), "in under a minute they are in again and the holes are mended");
const quiet = w.sounds; ticks(400); ok(w.sounds === quiet && !jobs.length, "then nothing runs any more");
const other = w.spawnEntity("qol:look_termite_jaws", { x: r.log[3], y: 64, z: r.log[5] }); chop(p, cut); ticks(12); globalThis.__fire("after", "entityHurt", { hurtEntity: mine()[1] }); ticks(40); ok(mine().length === 0 && other.isValid, "hit one and the rest go in; other termites are not touched");
chop(p, cut); ticks(12); const dead = mine()[0]; dead.remove(); globalThis.__fire("after", "entityDie", { deadEntity: dead }); ticks(40); chop(p, wooden(r.log)[3]); ticks(12); ok(mine().length === 0, "one killed: for some days nobody comes out");
visit(r.log); let s0 = r.log[0]; for (let i = 0; i < 9; i++) { day++; looks(2); } ok(r.log[0] === s0, "and the log stays as it is"); for (let i = 0; i < 4; i++) { day++; looks(2); } ok(r.log[0] === s0 + 1, "then they are back at work");
[k, r] = lived(); visit(r.log); const [far] = all().filter(([c]) => c !== k), c3 = wooden(r.log).find((b) => b.y === 66); chop(p, c3); ticks(12); r.log && ok(mine().length === 3, "open again");
const land = w.gone; w.gone = { near: () => true }; here = []; const lost = mine(); for (const e of lost) e.isValid = false; ticks(900); ok(!jobs.length, "the player leaves in the middle and the land is unloaded: no loop goes on"); w.gone = land; here = [p];
for (const e of lost) { e.isValid = true; if (!w.ents.includes(e)) w.ents.push(e); globalThis.__fire("after", "entityLoad", { entity: e }); } ok(mine().length === 0, "when the land loads again they go");
const guest = w.spawnEntity("qol:look_termite_worker", { x: 0, y: 64, z: 0 }); globalThis.__fire("after", "entityLoad", { entity: guest }); ok(guest.isValid, "a termite of the zoo that loads is not touched");
[k, r] = lived(2); const [z1, z2] = [all().filter(([, a]) => a.log[0] === L.LIVED)].flat(); visit(r.log); chop(p, wooden(r.log)[9]); ticks(12); if (z2) { q.location = { x: z2[1].log[3], y: 64, z: z2[1].log[5] }; chop(q, wooden(z2[1].log)[9]); ticks(12); } ok(z2 && mine().length === 3, "two logs open at once: three animals in all");

// ---- off again
before = w.writes; const lying = [...w.m].filter(([, t]) => t === "minecraft:spruce_log").length; const stay = w.spawnEntity("qol:look_termite_jaws", { x: 1, y: 64, z: 1 }); F.floorCommand("off", p);
ok(mine().length === 0 && stay.isValid && loops() === 0 && saved() === undefined, "off: our animals go, others stay, no loop, no record");
day += 50; ticks(900); looks(10); chop(p, wooden(r.log)[4]); ticks(60); ok(w.writes === before + 1 && [...w.m].filter(([, t]) => t === "minecraft:spruce_log").length === lying - 1 && !mine().length && !jobs.length, "what was laid stays as plain blocks: nothing changes it, nobody lives in it");

// ---- the trades to come, and the size of the record
scene((v) => { v.base = (x, y, z) => (y < 64 + ((x * 3 + z * 5) % 4 + 4) % 4 ? "minecraft:podzol" : "minecraft:air"); }); const G = (await import("./scripts/floor_grave.js")).GRAVE, seenDays = []; let asked = 0; G.day = (a, c) => seenDays.push(c.day); G.look = (c) => { asked++; F.rest(F.recordOf(c.sx, c.sz), "grave", c.day + 2); return true; };
p.location = { x: 48, y: 64, z: 48 }; w.biome = "minecraft:redwood_taiga_mutated"; world.setDynamicProperty("qol:nests", JSON.stringify(Object.fromEntries(Object.keys(mounds).map((m) => [m, { s: 1, x: 48, y: 64, z: 48 }])))); N.forgetNests(); looks(1); day += 2; looks(1);
ok(seenDays.join() === "11,12" && asked === 2 && F.resting(F.recordOf(0, 0), "grave", day), "another trade plugs in from its own file: its days, its look, its rest"); delete G.day; delete G.look;
scene(); for (let i = 0; i < 1500; i++) { const t = F.touch(i, -1234); t.log = [2, 2, 1234, -118000, 64, -118000, 3]; } F.changed(); looks(1); ok(saved().length <= 32767 && F.recordOf(1499, -1234) && !F.recordOf(0, -1234), `1500 squares: the oldest are dropped, ${Object.keys(F.records()).length} fit in ${saved().length} letters`);
F.setFloor(false); ok(!warned.length, `no warning in all this: ${warned.slice(0, 3)}`);
console.log(bad ? `${bad} wrong` : "all right");
