// The quiet fire (floor_fire.js): when it comes, what it burns and what it leaves alone, the bark, the clearing as a calendar, a fire nobody saw, one that broke off. On the flat wood of floor_wood.mjs, with trunks.
import { world, system, BlockPermutation } from "@minecraft/server";
import { mkPlayer } from "./world_mock.mjs";
import { wood, ticks, jobs, loops, gap } from "./floor_wood.mjs";
const F = await import("./scripts/floor.js"), { FIRE } = await import("./scripts/floor_fire.js"), N = await import("./scripts/nests.js");
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };
const warned = []; console.warn = (t) => warned.push(t);
for (const [f, n] of [["log", "LOG"], ["grave", "GRAVE"], ["dung", "DUNG"], ["sap", "SAP"], ["night", "NIGHT"]]) { const t = (await import(`./scripts/floor_${f}.js`))[n]; for (const k of Object.keys(t)) if (k !== "id") delete t[k]; }

const SIGN = "qol:floor_sign", BARK = "qol:bark_slab", LITTER = "minecraft:leaf_litter", TREE = "minecraft:spruce_sapling", LOG = "minecraft:spruce_log";
const nests = {}; for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) nests[`${i},${j}`] = { s: 0 };
const MANY = Number(process.env.FIRES ?? 100);
let day = 10, w = wood(), sparks = []; const p = mkPlayer("p", w, 48, 48), q = mkPlayer("q", w, 48, 48); let here = [p];
for (const a of [p, q]) { a.hurt = 0; a.applyDamage = (n, o) => { a.hurt += n; a.cause = o?.cause; }; a.teleport = (l) => { a.location = { ...l }; }; }
const look = (x, z) => () => ({ x, y: 0, z });
world.getAllPlayers = () => here; world.getDay = () => day; world.getDimension = () => w; const clock = (t) => { globalThis.__tod = t; };
/** A flat wood with a trunk every nine blocks: one log thick, five high, under a crown. */
const TRUNK = (x, z) => ((x % 9) + 9) % 9 === 4 && ((z % 9) + 9) % 9 === 4;
const scene = (setup) => {
  F.setFloor(false); jobs.length = 0; w.ents.length = 0; w = wood(); day = 10; clock(1000); sparks = []; here = [p]; world.gameRules.mobGriefing = true; delete world.gameRules.doFireTick;
  w.spawnParticle = (id, at) => { if (w.gone.near(at.x, at.z)) throw new Error("LocationInUnloadedChunkError"); sparks.push([id, at, system.currentTick]); };
  const flat = w.base; w.base = (x, y, z) => (y >= 64 && y < 69 && TRUNK(x, z) ? LOG : y === 69 && TRUNK(x, z) ? "minecraft:spruce_leaves" : y === 63 ? "minecraft:podzol" : flat.call(w, x, y, z));
  for (const a of [p, q]) { a.dimension = w; a.location = { x: 48, y: 64, z: 48 }; a.hurt = 0; a.getViewDirection = look(1, 0); }
  world.setDynamicProperty("qol:nests", JSON.stringify(nests)); N.forgetNests(); setup?.(w); F.setFloor(true); return w;
};
const looks = (n = 1) => { for (let i = 0; i < n; i++) { F.floorStep(); ticks(100); } };
const wander = (n = 40) => { for (let i = 0; i < n; i++) { p.location = { x: 48 + 40 * Math.cos(i), y: 64, z: 48 + 40 * Math.sin(i) }; p.getViewDirection = look(Math.cos(i * 2), Math.sin(i * 2)); looks(); } };
const FARAWAY = 1e6, all = () => Object.values(F.records()).filter((r) => r.fire?.[3] >= 0 && r.fire[0] < FARAWAY), places = [];
/** No other stretch near: all other squares have theirs far away. */
const alone = (r) => { for (let i = -4; i <= 5; i++) for (let j = -4; j <= 5; j++) if (F.recordOf(i, j) !== r) F.touch(i, j).fire = [FARAWAY, 64, FARAWAY, 0, 0, 0, 0]; };
/** One stretch and its record. The player stands 25 blocks from it with his back to it. */
const back = (r) => { p.location = { x: r.fire[0] + 25, y: 64, z: r.fire[2] }; p.getViewDirection = look(1, 0); };
const stretch = (setup) => { for (let t = 0; t < 30; t++) { scene(setup); wander(20); const r = all()[0]; if (r) { alone(r); back(r); looks(3); return r; } } throw new Error("no stretch"); };
const inside = (r) => { const [x, y, z, way] = r.fire, out = []; for (let u = -8; u <= 8; u++) for (let v = -4; v <= 4; v++) { const s = way % 2 ? -u : u; out.push({ u, v, x: way < 2 ? x + s : x + v, y, z: way < 2 ? z + v : z + s }); } return out; };
const kinds = (r) => { const n = {}; for (const c of inside(r)) { const t = w.typeAt(c.x, 64, c.z), k = t === SIGN ? w.perm(c.x, 64, c.z).getState("qol:mark") : t.slice(t.indexOf(":") + 1); n[k] = (n[k] ?? 0) + 1; } return n; };
const row = (r, u) => inside(r).filter((c) => c.u === u), type = (c, y = 64) => w.typeAt(c.x, y, c.z), burnt = (c) => type(c) === SIGN;
/** Days until the evening of the smoke, his back to it. */
const wait = (r) => { let n = 0; while (!(r.fire[6] & 1) && n < 60) { day++; n++; looks(2); } return n; };
const lit = () => sparks.filter(([id]) => /ember/.test(id)).length;
const blaze = (n = 14) => { looks(n); };                        // one whole fire: 18 rows of 60 ticks
const loadedLand = gap;
const count = (re) => { let n = 0; for (const [k, t] of w.m) if (!k.includes("#") && re.test(t)) n++; return n; };

// ---- off
F.initFloor(); ticks(3); looks(3);
ok(w.writes === 0 && !sparks.length && !jobs.length && loops() === 0 && world.getDynamicProperty("qol:floor") === undefined, "off by default: no block, no particle, no timer, no record");

// ---- the stretch
let r = stretch(), k = kinds(r);
ok(k.leaf_litter > 25 && !w.refused, `a stretch of litter lies in the wood: ${JSON.stringify(k)}, litter ${r.l}`);
{ const g = inside(r).filter((c) => type(c) === LITTER).map((c) => w.perm(c.x, 64, c.z).getState("growth")), low = r.l, few = k.leaf_litter; day += 3 * (4 - r.l); while (r.l < 4) { looks(1); if (r.l < 4) day++; } looks(4); const g2 = inside(r).filter((c) => type(c) === LITTER).map((c) => w.perm(c.x, 64, c.z).getState("growth"));
  ok(r.l === 4 && Math.max(...g2) === 3 && Math.max(...g) === low - 1 && g2.length > few, `it shows the depth of the record: at ${low} up to ${Math.max(...g) + 1} leaves, at 4 up to ${Math.max(...g2) + 1}`); }
let caught = 0, laid = 0; for (let n = 0; n < 4 || (laid <= 200 && n < 20); n++) { const v = scene(), g0 = v.getBlock; v.getBlock = (b) => { const g = g0(b); for (const f of ["setType", "setPermutation"]) { const s = g?.[f]; if (s) g[f] = (t) => { laid++; const a = p.location, e = p.getViewDirection(), d = Math.hypot(b.x - a.x, b.z - a.z); if (d < 9 || ((b.x - a.x) * e.x + (b.z - a.z) * e.z) / d > 0.75) caught++; s(t); }; } return g; };
  for (let i = 0; i < 30; i++) { p.location = { x: 48 + 40 * Math.cos(i), y: 64, z: 48 + 40 * Math.sin(i) }; const s0 = system.currentTick; p.getViewDirection = () => { const a = Math.floor((system.currentTick - s0) / 7) * 2 + i; return { x: Math.cos(a), y: 0, z: Math.sin(a) }; }; looks(); } }
ok(laid > 200 && caught === 0, `never laid before anybody's eyes, though he turns round all the time: ${laid} blocks, ${caught} seen`);
for (const [name, setup] of [["another land", (v) => { v.biome = "minecraft:taiga"; }], ["planks here and there", (v) => { for (let x = -99; x < 200; x += 18) for (let z = -99; z < 200; z += 18) v.m.set(`${x},64,${z}`, "minecraft:oak_planks"); }], ["fields", (v) => { for (let x = -99; x < 200; x += 18) for (let z = -99; z < 200; z += 18) v.m.set(`${x},63,${z}`, "minecraft:farmland"); }],
  ["marks of another trade", (v) => { for (let x = -99; x < 200; x += 18) for (let z = -99; z < 200; z += 18) v.getBlock({ x, y: 64, z }).setPermutation(BlockPermutation.resolve(SIGN, { "qol:mark": "soil", "qol:side": "ground" })); }],
  ["a land in steps", (v) => { const b = v.base; v.base = (x, y, z) => b(x, y - (((x >> 2) % 3) + 3) % 3 * 5, z); }], ["land not loaded", (v) => { v.gone = { near: () => true }; }], ["mob griefing off", () => { world.gameRules.mobGriefing = false; }], ["fire spread off", () => { world.gameRules.doFireTick = false; }]]) {
  scene(setup); const n = w.writes; wander(25); ok(w.writes === n && !all().length, `no stretch: ${name}`);
}
nests["0,0"] = { s: 1, x: 48, y: 64, z: 48 }; for (let t = 0; t < 3; t++) { scene(); wander(30); places.push(...all().map((o) => Math.hypot(o.fire[0] - 48, o.fire[2] - 48))); } nests["0,0"] = { s: 0 };
ok(places.every((d) => d >= 48), `48 blocks from an anthill: ${places.map(Math.round)}`);

// ---- when, and the evening before
r = stretch(); let start = day; wait(r); const due = day; ok(r.l === 4 && r.f === undefined, `litter is deep after ${due - start} days, and only then it is due`);
sparks = []; clock(5000); looks(2); ok(!sparks.length, "by day there is nothing to see yet"); clock(12000); looks(1);
ok(sparks.map(([id]) => id).join() === "qol:floor_smoke,qol:floor_flecks" && r.f === undefined, "that evening: one thread of smoke, one cloud of flecks, no fire"); clock(1000);
day++; sparks = []; let before = w.writes; looks(1); ok(r.f === day && r.l === 0 && lit() > 0, "the next day it begins, and the record says so at once: litter 0, f the day");
ok(sparks.filter(([id]) => /ember/.test(id)).every(([, at]) => inside(r).some((c) => c.x + 0.5 === at.x && c.z + 0.5 === at.z)), "embers only in the stretch"); blaze(); k = kinds(r);
ok(k.ash > 90 && k.open_cone > 5 && !k.leaf_litter, `black behind it, with open cones: ${JSON.stringify(k)}`);
{ const times = [...new Set(sparks.filter(([id]) => /ember/.test(id)).map(([, , t]) => t))]; ok(times.length === 17 && times.every((t, i) => !i || t - times[i - 1] === 60), `one row every three seconds, ${times.length} rows: slower than anybody walks`); ok(Math.max(...times.map((t) => sparks.filter(([id, , s]) => /ember/.test(id) && s === t).length)) <= 9, "never more than nine embers at once"); }
ok(!count(/fire$|lava|light_block|torch/), "no block of fire or light was ever placed"); { const n = jobs.length; sparks = []; looks(3); ok(!sparks.length && n === 0, "then nothing runs any more"); }
const gaps = []; let last = r.f; for (let i = 0; i < 400 && gaps.length < 8; i++) { day++; back(r); looks(2); if (r.f !== last) { gaps.push(r.f - last); last = r.f; blaze(); } }
ok(gaps.length === 8 && gaps.every((g) => g >= 12 && g <= 20), `the next ones after ${gaps} days: never before 12`);
for (const [name, early] of [["litter 3", (o) => { o.l = 3; }], ["11 days since the last", (o) => { o.f = day - 10; o.fire[5] = day + 5; o.fire[6] = 0; }]]) { r = stretch(); r.l = 4; r.fire[5] = name === "litter 3" ? day : 0; early(r); const f = r.f; F.changed(); if (name === "litter 3") { while ((day + 1) % 3 === 0) day++; r.d = day; } day++; looks(1); ok(!(r.fire[6] & 1) && r.f === f, `not due: ${name}`); }

// ---- a square whose trades worked
const width = () => new Set(inside(r).filter(burnt).map((c) => c.v)).size;
r = stretch(); wait(r); day++; looks(1); blaze(); ok(width() === 9, `nobody worked: ${width()} blocks wide`);
for (let i = 0; i < 40 && !(r.fire[6] & 1); i++) { day++; if (i > 2 && i < 14 && i % 3 === 0) r.l = Math.max(0, r.l - 1); looks(3); } const late = day - r.f; day++; looks(1); blaze();
ok(width() === 3 && late > 15, `trades took litter meanwhile: it comes after ${late + 1} days and is ${width()} wide`);
r = stretch(); wait(r); day++; looks(1); blaze(); p.location = { x: 9000, y: 64, z: 9000 }; day += 300; back(r); looks(8); ok(!(r.fire[6] & 6), "a long absence is not taken for work");

// ---- 100 fires: no trunk, nothing built, no sapling, no block of another trade; bark holds each time
{ let trunks = 0, built = 0, held = 0, crossed = 0, fires = 0, unburnt = 0, saps = 0, other = 0, open = 0;
  for (let n = 0; n < MANY; n++) {
    r = stretch(); wait(r); const u0 = -4 + (n % 9), slant = n % 3 === 0; const line = inside(r).filter((c) => !TRUNK(c.x, c.z) && (slant ? c.u === Math.max(-8, Math.min(8, u0 + c.v)) : c.u === u0)); for (const c of line) w.getBlock({ ...c, y: 64 }).setType(BARK);
    const spots = inside(r).filter((c) => c.u < u0 - 5 && !TRUNK(c.x, c.z)), sap = spots[0], mark = spots[4]; if (sap) w.getBlock(sap).setType(TREE); if (mark) w.getBlock(mark).setPermutation(BlockPermutation.resolve(SIGN, { "qol:mark": "pellets", "qol:side": "ground" }));
    const house = { x: r.fire[0] + 60, y: 64, z: r.fire[2] }; if (TRUNK(house.x, house.z)) house.x++; w.getBlock(house).setType("minecraft:oak_planks");
    const was = new Map([...w.m].filter(([c, t]) => !c.includes("#") && !/leaf_litter|air/.test(t))); day++; looks(1); blaze(10); fires += r.f === day ? 1 : 0;
    trunks += [...w.m].filter(([c, t]) => { const [x, y, z] = c.split(",").map(Number); return !c.includes("#") && y >= 64 && y <= 69 && TRUNK(x, z) && !/log|leaves/.test(t); }).length;
    for (const [c, t] of was) if (w.m.get(c) !== t) built++; if (sap && type(sap) !== TREE) saps++; if (mark && w.perm(mark.x, 64, mark.z)?.getState("qol:mark") !== "pellets") other++;
    const past = inside(r).filter((c) => c.u > (slant ? u0 + c.v : u0) && burnt(c)), front = inside(r).filter((c) => c.u < (slant ? u0 + c.v : u0) && burnt(c)); if (past.length) crossed++; if (line.every((c) => type(c) === BARK)) held++; if (front.length < 5) unburnt++;
    looks(4); if (inside(r).some((c) => c.u > (slant ? u0 + c.v : u0) && burnt(c))) open++;
  }
  ok(fires === MANY && !unburnt, `${MANY} fires, each one burnt up to the bark`); ok(!trunks && !built, `no trunk and nothing built touched: ${trunks}, ${built}`); ok(held === MANY && !crossed && !open, `the bark holds each time, straight or slanting, then and afterwards: ${crossed} and ${open} crossed`);
  ok(!saps && !other, `no sapling and no mark of another trade: ${saps}, ${other}`); }
r = stretch(); wait(r); day++; looks(1); { const c = row(r, -7).filter((o) => !TRUNK(o.x, o.z)); ticks(60 * 1); const now = inside(r).filter((o) => sparks.slice(-9).some(([id, at]) => /ember/.test(id) && at.x === o.x + 0.5 && at.z === o.z + 0.5)); for (const o of now) w.getBlock({ ...o, y: 64 }).setType(BARK); blaze(); const u = now[0].u; ok(now.every((o) => type(o) === BARK) && !inside(r).some((o) => o.u > u && burnt(o)), "bark laid on the embers themselves stops them too"); }
r = stretch(); wait(r); for (const c of inside(r)) if ((Math.abs(c.u) === 8 || Math.abs(c.v) === 4) && !TRUNK(c.x, c.z)) w.getBlock({ ...c, y: 64 }).setType(BARK); day++; looks(1); blaze(); ok(r.f === day && r.l === 0 && !jobs.length && !kinds(r).ash, "a line of bark round the whole stretch: it ends at once, the record is right");

// ---- something is built, a rule goes off
for (const [name, id, off] of [["planks", "minecraft:oak_planks", 12], ["a field", "minecraft:farmland", 11], ["a block of the grave's own", "qol:grave", 9]]) {
  r = stretch(); wait(r); const c = { x: r.fire[0] + (r.fire[3] < 2 ? 0 : off), y: 64, z: r.fire[2] + (r.fire[3] < 2 ? off : 0) }; w.getBlock(c).setType(id); day++; before = count(/floor_sign/); looks(2); ok(count(/floor_sign/) === before && r.f !== day && w.typeAt(c.x, 64, c.z) === id, `${name} within 8 blocks: it does not burn there`);
}
r = stretch(); wait(r); day++; looks(1); ticks(200); { const n = count(/floor_sign/), a = r.fire.slice(0, 4); w.getBlock({ x: a[0] + (a[3] < 2 ? 0 : 10), y: 64, z: a[2] + (a[3] < 2 ? 10 : 0) }).setType("minecraft:oak_planks"); ticks(70); const m = count(/floor_sign/); ticks(600); ok(n > 5 && m === n && count(/floor_sign/) === n, "built beside it while it burns: it ends where it is"); }
for (const rule of ["mobGriefing", "doFireTick"]) { r = stretch(); wait(r); const f = r.f; world.gameRules[rule] = false; sparks = []; clock(12000); day++; looks(3); const quietNow = !sparks.length; day += 3; looks(2); ok(quietNow && r.f === f && !count(/floor_sign/), `${rule} off: no smoke, no fire, not even in the record`);
  if (rule === "doFireTick") { world.gameRules[rule] = true; looks(1); ok(r.f === f && sparks.length === 2, "on again: smoke first, then a day"); } r = stretch(); wait(r); { day++; looks(1); ok(r.f === day, "and it burns"); ticks(150); world.gameRules[rule] = false; ticks(70); const n = count(/floor_sign/); ticks(400); looks(3); ok(count(/floor_sign/) === n && !jobs.length, `${rule} off in the middle: it ends at once`); } }

// ---- people
r = stretch(); wait(r); day++; { const mid = inside(r).find((c) => c.u === -4 && Math.abs(c.v) < 3 && !TRUNK(c.x, c.z)); p.location = { x: mid.x + 0.5, y: 64, z: mid.z + 0.5 }; const cow = w.spawnEntity("minecraft:cow", { x: mid.x + 0.5, y: 64, z: mid.z + 0.5 }); cow.applyDamage = () => { cow.hurt = true; }; F.floorStep(); let when = []; for (let i = 0; i < 500; i++) { const h = p.hurt; ticks(1); if (p.hurt > h) when.push(i); }
  ok(p.hurt === 6 && p.cause === "fire" && when.every((t, i) => !i || t - when[i - 1] === 20), `he stays in it: one heart a second while it passes, ${p.hurt / 2} hearts in all`); ok(!cow.hurt, "animals are not hurt"); }
r = stretch(); wait(r); day++; looks(1); p.location = { x: r.fire[0] + 25, y: 64, z: r.fire[2] }; p.hurt = 0; blaze(); ok(!p.hurt, "nobody else is");
r = stretch(); wait(r); day++; looks(1); ticks(200); { const half = count(/floor_sign/); p.location = { x: 5000, y: 64, z: 5000 }; ticks(200); ok(!jobs.length, "he leaves halfway: the line is over"); const f = r.f; back(r); looks(6); k = kinds(r); ok(half < 80 && k.ash > 90 && r.f === f && r.l === 0, `and when he is back the rest is black too: ${half}, then ${k.ash + k.open_cone}`); }
r = stretch(); wait(r); day++; looks(1); ticks(200); { const key = [F.squareOf(r.fire[0]), F.squareOf(r.fire[2])], f = r.f; jobs.length = 0; FIRE.stop(); F.forgetFloor(); r = F.recordOf(...key); ok(r.f === f && r.l === 0, "a reload halfway: the record knows of the fire"); back(r); sparks = []; looks(6); k = kinds(r); ok(k.ash > 90 && !k.leaf_litter && !lit(), `the rest burns out unseen: ${JSON.stringify(k)}`); }
r = stretch(); wait(r); day++; looks(1); ticks(200); { const v = w.gone, f = r.f; w.gone = { near: () => true }; ticks(300); ok(!jobs.length && r.f === f, "the land unloads halfway: no loop, no error"); w.gone = v; looks(6); ok(kinds(r).ash > 90, "and it is black later"); }
r = stretch(); wait(r); day++; here = [p, q]; q.location = { x: r.fire[0] - 25, y: 64, z: r.fire[2] }; q.getViewDirection = look(-1, 0); sparks = []; looks(2); { const at = sparks.filter(([id]) => /ember/.test(id)).map(([, a, t]) => `${a.x} ${a.z} ${t}`); ok(at.length && new Set(at).size === at.length, "two players: one line"); }
r = stretch(); wait(r); { const f = r.fire, mate = F.recordOf(F.squareOf(f[0]) + 1, F.squareOf(f[2])) ?? F.touch(F.squareOf(f[0]) + 1, F.squareOf(f[2])); mate.fire = [...f]; mate.fire[f[3] < 2 ? 2 : 0] += 18; mate.l = 4; day++; sparks = []; looks(1); ticks(400); const own = new Set(inside(r).map((c) => `${c.x} ${c.z}`)), lines = new Set(sparks.filter(([id]) => /ember/.test(id)).map(([, a]) => own.has(`${a.x - 0.5} ${a.z - 0.5}`))); ok(lines.size === 1, "two stretches due on one day: one burns after the other"); }
r = stretch(); wait(r); day++; looks(1); ticks(200); { before = w.writes; const n = count(/floor_sign/); F.floorCommand("off", p); ticks(400); looks(3); ok(w.writes === before && !jobs.length && loops() === 0 && world.getDynamicProperty("qol:floor") === undefined, `off in the middle: it ends at once, ${n} marks stay as plain blocks`); }

// ---- nobody there, and the clearing as a calendar
for (const [away, stage, want] of [[2, "black", (o) => o.ash > 90 && !o.fern && !o.spruce_sapling], [5, "green points", (o) => o.ash > 30 && o.fern + o.short_grass > 20 && !o.spruce_sapling], [9, "young trees", (o) => !o.ash && !o.open_cone && o.spruce_sapling >= 2 && o.spruce_sapling <= 5 && o.fern > 5]]) {
  r = stretch(); wait(r); const f = day + 1; p.location = { x: 9000, y: 64, z: 9000 }; day += 1 + away; looks(1); sparks = []; back(r); looks(8); k = kinds(r); ok(r.f === f && want(k) && !lit(), `it burnt unseen, he comes ${away} days later: ${stage} ${JSON.stringify(k)}`);
}
r = stretch(); wait(r); for (const c of row(r, 0)) if (!TRUNK(c.x, c.z)) w.getBlock({ ...c, y: 64 }).setType(BARK); p.location = { x: 9000, y: 64, z: 9000 }; day += 3; looks(1); back(r); looks(6); ok(!inside(r).some((c) => c.u > 0 && burnt(c)) && inside(r).filter((c) => c.u < 0 && burnt(c)).length > 40, "the bark held unseen, too");
{ const deep = inside(r).filter((c) => c.u > 0 && type(c) === LITTER).length; day += 5; looks(6); ok(deep > 50 && inside(r).filter((c) => c.u > 0 && type(c) === LITTER).length >= deep, "behind it the old litter stays deep"); }
r = stretch(); wait(r); day++; looks(1); blaze(); { const seq = []; let max = 0, close = 0, onEarth = true, slabs = 0; for (let i = 0; i < 12; i++) { looks(4); k = kinds(r); const s = k.spruce_sapling ? "trees" : k.fern ? "green" : k.ash ? "black" : "?"; if (seq.at(-1) !== s) seq.push(s); const t = inside(r).filter((c) => type(c) === TREE); max = Math.max(max, t.length); close += t.filter((a) => t.some((b) => a !== b && Math.hypot(a.x - b.x, a.z - b.z) < 3.5)).length; onEarth &&= t.every((c) => w.typeAt(c.x, 63, c.z) === "minecraft:podzol"); if (!i) slabs = count(/bark_slab/); day++; }
  ok(seq.join() === "black,green,trees" && max >= 2 && max <= 5 && !close && onEarth, `the clearing tells the days: ${seq.join(" > ")}, ${max} young trees, well apart`); ok(slabs >= 1 && slabs <= 3 && [...w.m].filter(([, t]) => t === BARK).every(([c]) => { const [x, , z] = c.split(",").map(Number); return [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => TRUNK(x + a, z + b)); }), `${slabs} slabs of bark at the foot of a trunk`);
  k = kinds(r); ok(r.l >= 3 && k.leaf_litter > 50, `then litter again: ${JSON.stringify(k)}`); for (let i = 0; i < 120; i++) { day++; looks(2); if (r.f === day) blaze(); } ok(count(/spruce_sapling/) <= 15 && count(/bark_slab/) <= 9, `after ten fires still few: ${count(/spruce_sapling/)} saplings, ${count(/bark_slab/)} slabs`); }
r = stretch(); wait(r); for (const u of [-7, -2, 3, 7]) for (let y = 64; y < 69; y++) { const c = row(r, u).find((o) => o.v === (u % 2 ? 1 : -2)); w.m.set(`${c.x},${y},${c.z}`, LOG); } day++; looks(1); blaze(20); ok(count(/bark_slab/) === 3, `among many trunks still three slabs: ${count(/bark_slab/)}`);
r = stretch(); wait(r); p.location = { x: 9000, y: 64, z: 9000 }; day += 3; looks(1); p.location = { x: r.fire[0] + 25, y: 64, z: r.fire[2] }; p.getViewDirection = look(-1, 0); before = JSON.stringify(kinds(r)); looks(5); ok(JSON.stringify(kinds(r)) === before && !kinds(r).ash, "a clearing found later waits while somebody looks"); p.getViewDirection = look(1, 0); looks(5); ok(kinds(r).ash > 80, "and lies there when he turns round");
r = stretch(); wait(r); day = 3; looks(3); day = 4; looks(3); ok(r.fire[5] <= 4 && r.d === 4 && !jobs.length, "the clock set back does no harm"); r = stretch(); Object.assign(r, { f: 50, l: 0 }); r.fire[6] = 0; r.fire[5] = 60; day++; looks(2); ok(r.f <= day, "nor does a fire of days to come");

// ---- words and commands
r = stretch(); p.location = { x: r.fire[0], y: 64, z: r.fire[2] }; { const m = /in about (\d+) days/.exec(F.tellFloor(p)); back(r); let n = 0; while (r.f === undefined && n < 40) { day++; n++; looks(2); } ok(m && Math.abs(Number(m[1]) - n) <= 1, `info says ${m?.[1]} days, it came after ${n}`); }
r = stretch(); sparks = []; F.floorCommand("day 1", p); wait(r); F.floorCommand("day 1", p); looks(1); ok(r.f === F.today() && lit(), "day N: the days go by and it burns before him");
r = stretch(); sparks = []; ok(/smoke first/.test(FIRE.goTo(p)) && Math.hypot(p.location.x - r.fire[0], p.location.z - r.fire[2]) < 18, "fire: takes one there"); ticks(40); k = kinds(r); looks(2); ok(k.leaf_litter > 100 && sparks.some(([id]) => /smoke/.test(id)) && lit() > 0, "deep litter, smoke, embers"); blaze(); looks(4); sparks = []; const again = kinds(r).ash; FIRE.goTo(p); ticks(40); ok(again > 90 && !kinds(r).ash && kinds(r).leaf_litter > 90, "asked again on the black: deep litter lies there first");
r = stretch(); wait(r); const size = JSON.stringify(r).length; ok(size < 80, `the record of a square: ${JSON.stringify(r)}`);
F.setFloor(false); ok(!warned.length, `no warning in all this: ${warned.slice(0, 3)}`);
console.log(bad ? `${bad} wrong` : "all right");
