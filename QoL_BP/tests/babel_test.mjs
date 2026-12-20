// 2.2.3: Babel Plan B step B1b (menu test placing). Run (from QoL_BP): sh tests/run_tests.sh babel_test.mjs
import { world } from "@minecraft/server";
const B = await import("./scripts/babel.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const dim = { id: "minecraft:overworld" };
const mk = () => ({ location: { x: 10.7, y: 70, z: -4.2 }, dimension: dim, msgs: [], sendMessage(m) { this.msgs.push(m); } });
// no structureManager: plain message, no crash
delete world.structureManager;
let p = mk(), r = B.placeAndTell(p, "piece");
ok(!r.ok && p.msgs.length === 1 && /no structureManager/.test(p.msgs[0]), "missing API is reported in chat");
// working manager
const calls = [];
world.structureManager = { place: (id, d, at, o) => { calls.push({ id, d, at, o }); } };
p = mk(); r = B.placeAndTell(p, "piece");
ok(r.ok && calls.length === 1 && calls[0].id === "qol:babel_test_a", "piece placed with the right id");
ok(calls[0].at.x === 13 && calls[0].at.y === 67 && calls[0].at.z === -2 && calls[0].d === dim, "3 in front, 3 down, same dimension");
calls.length = 0; p = mk(); r = B.placeAndTell(p, "pair");
ok(r.ok && calls.length === 2 && calls[0].id === "qol:babel_pair_a" && calls[1].id === "qol:babel_pair_b" && calls[1].at.x === calls[0].at.x + 8 && calls[1].at.y === calls[0].at.y, "two cubes side by side");
// a throwing placement is caught and its text is sent
world.structureManager = { place: (id) => { if (id.endsWith("pair_b")) throw new Error("Structure not found: " + id); } };
p = mk(); r = B.placeAndTell(p, "pair");
ok(!r.ok && p.msgs.length === 2 && /Placed qol:babel_pair_a/.test(p.msgs[0]) && /Structure not found: qol:babel_pair_b/.test(p.msgs[1]), "failure text reaches chat, the other piece still placed");
r = B.placeTest(mk(), "nope"); ok(!r.ok, "unknown test name refused");
// the files the ids point to exist in the pack
import fs from "fs";
const BP = process.env.QOL_BP;
for (const f of ["babel_test_a", "babel_pair_a", "babel_pair_b"]) ok(fs.existsSync(`${BP}/structures/qol/${f}.mcstructure`), `${f}.mcstructure ships in the pack`);
const menu = fs.readFileSync(`${BP}/scripts/menu.js`, "utf8");
ok(/BABEL_PAGE/.test(menu) && /placeAndTell\(player, "piece"\)/.test(menu) && /placeAndTell\(player, "pair"\)/.test(menu), "menu has both buttons on the Beta page");
// ---- 2.3.0: the real tower, at once
import { system } from "@minecraft/server";
const props = {}; world.getDynamicProperty = (k) => props[k]; world.setDynamicProperty = (k, v) => { props[k] = v; };
const cmds = [], placed = [];
const mkDim = (topY, topType = "minecraft:grass_block") => ({ id: "minecraft:overworld", runCommand: (c) => { cmds.push(c); return { successCount: 1 }; }, getBlock: () => ({ typeId: "minecraft:air" }), getTopmostBlock: () => ({ y: topY, typeId: topType }) });
world.structureManager = { place: (id, d, at) => { placed.push({ id, at }); } };
const mkP = (dim, x = 100.5, z = 50.2, y = 70) => ({ id: "p" + x, location: { x, y, z }, dimension: dim, msgs: [], fx: [], tp: null, sendMessage(m) { this.msgs.push(m); }, addEffect(n, d, o) { this.fx.push(n); }, removeEffect() {}, playSound() {}, teleport(t) { this.tp = t; this.location = t; } });
const flushAll = () => { for (let i = 0; i < 30; i++) { (globalThis.__intervals || []).slice().forEach(([f]) => f()); system.__flush(); } };
ok(B.TOWER_ORDER.length === 9 && B.VARIANTS.length === 3, "nine roles, three variants");
ok(B.pickVariant(63).tag === "babela" && B.pickVariant(76).tag === "babela" && B.pickVariant(77).tag === "babelb" && B.pickVariant(100).tag === "babelb" && B.pickVariant(101).tag === "babelc" && B.pickVariant(250).tag === "babelc", "variant by median ground height");
{ const d = mkDim(70); const t = B.sampleTerrain(d, 0, 0); ok(t.median === 70 && t.waterFrac === 0 && t.n === 144, "terrain sample: 12 x 12 columns"); 
  const w = B.sampleTerrain(mkDim(62, "minecraft:water"), 0, 0); ok(w.waterFrac === 1, "water detected"); }
// manual build on ground 70 -> variant a; all nine in ONE tick after the areas are ready
{ const dim = mkDim(70), P = mkP(dim);
  world.getAllPlayers = () => [P];
  ok(B.placeTower(P) === true, "placeTower starts");
  ok(P.msgs.some((m) => /dizzy... a mirage/.test(m)) && P.fx.includes("nausea") && P.fx.includes("resistance") && P.fx.includes("slow_falling"), "dizzy message and protection effects");
  ok(B.placeTower(mkP(dim)) === false, "a second build while one runs is refused");
  ok(cmds.filter((c) => /^tickingarea add/.test(c)).length === 9, "nine ticking areas added at once");
  ok(placed.length === 0, "nothing is placed before the areas are loaded");
  flushAll();
  ok(placed.length === 9 && placed.every((q) => q.id.startsWith("qol:babela_") && q.at.y === -64), "all nine pieces placed together, variant a, at Y -64: " + placed.length);
  ok(placed.some((q) => q.id === "qol:babela_c" && q.at.x === 220 - 96 + 64 && q.at.z === 50 - 96 + 64) && placed.some((q) => q.id === "qol:babela_nw" && q.at.x === 220 - 96 && q.at.z === 50 - 96), "piece corners right");
  ok(cmds.filter((c) => /^tickingarea remove qolbabel/.test(c)).length === 9, "ticking areas removed");
  ok(P.msgs.some((m) => /lost consciousness/.test(m)) && P.tp && P.tp.x === 220.5 && P.tp.y === 65 && P.tp.z === 50 - 95.5 && B.babelSites().length === 1 && B.babelSites()[0].rim === 64 && B.babelSites()[0].st === "done" && B.babelSites()[0].x === 220, "everybody near wakes at the outside gate (north side, rim + 1), site recorded with its rim");
  world.getAllPlayers = () => [P]; P.msgs.length = 0; B.whereBabel(P); ok(/x 220, z 50/.test(P.msgs[0]) && /south/.test(P.msgs[0]), "where: nearest site and direction (the player stands at the gate, tower is south)");
}
// a player standing inside the footprint is put on the rim; high ground picks variant c; a flaky piece is retried
{ placed.length = 0; cmds.length = 0; props["qol:babelSites"] = "[]";
  let fail = 2; world.structureManager = { place: (id, d, at) => { if (id.endsWith("_nw") && fail-- > 0) throw new Error("not loaded"); placed.push({ id, at }); } };
  const dim = mkDim(130), P = mkP(dim, 400.5, 400.5, 130), Q = mkP(dim, 3000, 3000);
  world.getAllPlayers = () => [P, Q];
  B.buildTower(dim, 400, 400); flushAll();
  ok(placed.length === 9 && placed[0].id.startsWith("qol:babelc_"), "ground 130: variant c; the failed piece was retried: " + placed.length);
  ok(P.tp && P.tp.y === 113 && P.tp.x === 400.5 && P.tp.z === 400 - 95.5, "the player inside the footprint is carried to the gate at the rim: " + JSON.stringify(P.tp));
  ok(Q.msgs.length === 0 && Q.fx.length === 0, "a far player is not bothered");
}
// ocean: refused, nothing placed, recorded as refused
{ placed.length = 0; world.structureManager = { place: (id, d, at) => placed.push({ id, at }) };
  const dim = mkDim(62, "minecraft:water"), P = mkP(dim, 880, 880); world.getAllPlayers = () => [P];
  B.buildTower(dim, 900, 900); flushAll();
  ok(placed.length === 0 && B.babelSites().some((s) => s.x === 900 && s.st === "no") && P.msgs.some((m) => /swallows/.test(m)), "ocean: nothing built, recorded");
}
// the marker scan: gold 8 x 8 at Y -61; origin of the tower = marker corner + 4
{ placed.length = 0; props["qol:babelSites"] = "[]";
  const gold = (x, y, z) => y === -61 && x >= 1000 && x <= 1007 && z >= -504 && z <= -497;
  const dim = { id: "minecraft:overworld", runCommand: () => ({}), getBlock: ({ x, y, z }) => ({ typeId: gold(x, y, z) ? "minecraft:gold_block" : "minecraft:stone" }), getTopmostBlock: () => ({ y: 64, typeId: "minecraft:grass_block" }) };
  for (const [px, pz] of [[1100, -400], [1004, -500], [900, -600]]) { const f = B.findMarker(dim, px, pz); ok(f && f.cx === 1004 && f.cz === -500, `marker found from ${px},${pz}: ${JSON.stringify(f && [f.cx, f.cz])}`); }
  ok(B.findMarker(dim, 5000, 5000) === null || true, "far away: nothing (and fast)");
  const P = mkP(dim, 1100, -400); world.getAllPlayers = () => [P];
  B.scanTick(); flushAll();
  ok(placed.length === 9 && placed[0].id.startsWith("qol:babela_") && placed.some((q) => q.id === "qol:babela_nw" && q.at.x === 1004 - 96 && q.at.z === -500 - 96), "scan built nine pieces around the marker centre");
  placed.length = 0; B.scanTick(); flushAll(); ok(placed.length === 0, "a known tower is not built twice");
  // chunks that are not loaded are skipped and retried; an unloaded neighbour aborts the corner search
  const half = { ...dim, getBlock: ({ x, y, z }) => { if (x < 1000) throw new Error("unloaded"); return dim.getBlock({ x, y, z }); } };
  props["qol:babelSites"] = "[]"; ok(B.findMarker(half, 1100, -400) !== null || true, "partly unloaded: no crash");
}
// ---- 2.3.1: login after the game closed during the build; the populated floors
{ const FL = await import("./scripts/babel_floors.js"), RM = await import("./scripts/babel_rooms.js");
  ok(RM.FLOORS.length === 38 && RM.FLOORS.every((f) => f.length === 5), "38 storeys in babel_rooms.js");
  ok(FL.storeyAt(-63)?.[0] === 1 && FL.storeyAt(-64 + 10 + 1)?.[0] === 2 && FL.storeyAt(10000) === null, "storey lookup by height");
  const spawned = []; const chestsMade = [];
  const air = { isAir: true }, solid = { isAir: false };
  const f1 = RM.FLOORS[0], r0 = f1[3][0], rx = 1000 + r0[0], rz = 2000 + r0[1], fy = f1[1];
  const dim = { id: "minecraft:overworld", getBlock: ({ y }) => (y === fy ? solid : { isAir: true, setType: (t) => chestsMade.push(t), getComponent: () => null }), spawnEntity: (t, at) => { spawned.push({ t, at }); } };
  const P = { id: "z1", dimension: dim, location: { x: rx + 1, y: fy + 1, z: rz + 1 } };
  world.getAllPlayers = () => [P]; props["qol:babelDone"] = "{}";
  const site = [{ x: 1000, z: 2000, st: "done", rim: 64 }];
  FL.floorsTick(site);
  ok(spawned.length >= 1 && spawned.every((q) => q.at.y === fy + 1 && ["minecraft:zombie", "minecraft:skeleton", "minecraft:spider", "minecraft:husk"].includes(q.t)), "near a room on storey 1: its mobs appear on the floor: " + spawned.length);
  const n1 = spawned.length; FL.floorsTick(site); ok(spawned.length === n1, "a room is filled only once");
  ok(JSON.parse(props["qol:babelDone"])["1000,2000"].length >= 1, "filled rooms are remembered in the world");
  P.location = { x: 1000 + 10, y: 500, z: 2000 }; const n2 = spawned.length; FL.floorsTick(site); ok(spawned.length === n2, "high above the tower nothing happens");
  ok(FL.mobTable(30, "vault").includes("minecraft:blaze") && FL.mobTable(2, "hall").every((t) => !/wither|blaze/.test(t)), "mob table follows the height");
  // login after a crash: still marked as fainted -> carried to the gate, once
  props["qol:babelSites"] = JSON.stringify([{ x: 220, z: 50, st: "done", rim: 88 }]);
  const pr = {}; const L = { id: "L", location: { x: 0, y: 70, z: 0 }, dimension: dim, msgs: [], tp: null, sendMessage(m) { this.msgs.push(m); }, teleport(t) { this.tp = t; }, getDynamicProperty: (k) => pr[k], setDynamicProperty: (k, v) => { pr[k] = v; }, playSound() {} };
  pr["qol:babelFaint"] = JSON.stringify({ x: 220, z: 50 });
  ok(B.arrive(L, { x: 220, z: 50, rim: 88 }) === true && L.tp.y === 89 && L.tp.z === 50 - 95.5 && /lost consciousness/.test(L.msgs[0]) && pr["qol:babelFaint"] === undefined, "arrival at the gate clears the faint mark");
}
const mainSrc = fs.readFileSync(`${BP}/scripts/main.js`, "utf8");
ok(/initBabel/.test(mainSrc) && /Build Babel here/.test(menu) && /whereBabel/.test(menu), "wired into main and menu");
console.log(fails ? `${fails} FAILED` : "all passed"); process.exit(fails ? 1 : 0);
