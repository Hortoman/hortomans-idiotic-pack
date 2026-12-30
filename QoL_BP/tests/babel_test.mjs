// The Tower of Babel, version 3: found by the gold under its summit, placed whole in nine pieces, resumed after walking away, the land eased to its rim, houses, mazes filled. Mock only.
import { readFileSync, existsSync } from "node:fs";
import { world, system } from "@minecraft/server";
import * as B from "./scripts/babel.js";
import { FLOORS, MARK_Y, ARENA_Y } from "./scripts/babel_rooms.js";
import { floorsTick, DONE } from "./scripts/babel_floors.js";
import { townPlan, townElement, HALF, LANE, WAY } from "./scripts/babel_town.js";

let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
/** Hills with a generated middle at `c` (gold at height `goldY`). Remembers single-column fills. */
function mk(c, ground, goldY = MARK_Y) {
  const log = [], wrote = new Map(), key = (x, y, z) => `${x},${y},${z}`;
  const nat = (x, y, z) => (y === goldY && x >= c.x - 2 && x <= c.x + 1 && z >= c.z - 2 && z <= c.z + 1 ? "minecraft:gold_block" : y < ground(x, z) ? "minecraft:dirt" : y === ground(x, z) ? "minecraft:grass_block" : "minecraft:air");
  const typeAt = (x, y, z) => wrote.get(key(x, y, z)) ?? nat(x, y, z);
  const topY = (x, z) => { let y = ground(x, z) + 6; while (typeAt(x, y, z) === "minecraft:air") y--; return y; };
  const dim = { id: "minecraft:overworld", spawned: [], getBlock: ({ x, y, z }) => { const t = typeAt(x, y, z); return { typeId: t, y, isAir: t === "minecraft:air", setType(v) { wrote.set(key(x, y, z), v); }, getComponent: () => ({ container: { size: 27, setItem() { dim.items = (dim.items ?? 0) + 1; } } }) }; },
    getTopmostBlock: ({ x, z }) => ({ typeId: typeAt(x, topY(x, z), z), y: topY(x, z) }), spawnEntity(t, l) { dim.spawned.push([t, l]); },
    runCommand(s) { log.push(s); const m = s.match(/^fill (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)$/); if (m && m[1] === m[4] && m[3] === m[6]) for (let y = +m[2]; y <= +m[5]; y++) wrote.set(key(+m[1], y, +m[3]), "minecraft:" + m[7]); return { successCount: 1 }; } };
  return { dim, log, typeAt, topY, wrote };
}
const player = (dim, x, z) => ({ id: "p1", dimension: dim, location: { x, y: 80, z }, msgs: [], fx: [], sendMessage(m) { this.msgs.push(m); }, addEffect(n) { this.fx.push(n); }, playSound() {}, onScreenDisplay: { setTitle() {}, setActionBar() {} } });
let placed = [];
const setup = (dim, p) => { globalThis.__dim = dim; globalThis.__players = [p]; world.setDynamicProperty("qol:babelSites", undefined); B.babelReset(); placed = []; world.structureManager = { place: (n, d, at) => placed.push([n, at.x, at.y, at.z]) }; };
const run = (limit = 20000) => { let n = 0; while (B.building() && n < limit) { B.towerTick(); n++; } return n; };
const find = (n = 20) => { for (let k = 0; k < n && !B.building(); k++) B.scanTick(); };
const hills = (x, z) => 68 + Math.round(6 * Math.sin(x / 19) + 5 * Math.cos(z / 23)) + (x > 1100 ? 9 : 0);

{ // the whole life of one tower
  const c = { x: 1008, z: -512 }, w = mk(c, hills), p = player(w.dim, c.x + 60, c.z); setup(w.dim, p);
  find(); ok(B.building()?.s.x === c.x && B.building().s.z === c.z, "found by its hidden gold, the middle right");
  const ticks = run(), s = B.babelSites()[0];
  ok(s.st === "done" && s.v === 3 && s.rot === 0, `the whole tower is up in ${ticks} ticks, about ${Math.round(ticks / 20)} s`);
  ok(placed.length === 9 && new Set(placed.map((q) => q.join())).size === 9 && placed.every((q) => q[2] === -64 && Math.abs(q[1] - c.x + 32) <= 64 && Math.abs(q[3] - c.z + 32) <= 64) && placed[0][0] === "qol:babel_c", "nine pieces, once each, side by side from the bottom of the world");
  const vol = (s) => { const m = s.match(/^fill (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) /); return m ? (m[4] - m[1] + 1) * (m[5] - m[2] + 1) * (m[6] - m[3] + 1) : 0; };
  ok(w.log.every((s) => vol(s) <= 32768), "every fill within the game's limit");
  const area = w.log.filter((s) => s.startsWith("tickingarea add") && /qolbabel[01]/.test(s)).map((s) => s.split(" ").slice(2, 8).map(Number));
  ok(area.length === 2 && area.every((a) => ((Math.floor(a[3] / 16) - Math.floor(a[0] / 16) + 1) * (Math.floor(a[5] / 16) - Math.floor(a[2] / 16) + 1)) <= 100), "two ticking areas of at most 100 chunks");
  ok(w.log.filter((s) => /tickingarea remove qolbabel[01]/.test(s)).length >= 2, "and given back");
  // the land round it
  const edge = [], steep = [];
  for (let x = c.x - 111; x <= c.x + 110; x += 3) for (const [z, out] of [[c.z - 97, 1], [c.z + 96, 1]]) if (x >= c.x - 96 && x <= c.x + 95) edge.push(Math.abs(w.topY(x, z) - 63));
  ok(Math.max(...edge) <= 1, `at the rim the ground is level with it (${Math.max(...edge)})`);
  for (let r = 1; r < 15; r++) for (let a = c.x - 90; a < c.x + 90; a++) steep.push(Math.abs(w.topY(a, c.z + 95 + r) - w.topY(a, c.z + 96 + r)));
  ok(Math.max(...steep) <= 3, `outward it never steps more than ${Math.max(...steep)}`);
  ok([...w.wrote.keys()].every((k) => { const [x, , z] = k.split(",").map(Number); return Math.max(x - c.x - 95, c.x - 96 - x, z - c.z - 95, c.z - 96 - z) >= 1; }), "nothing inside the pit is touched by it");
  let grass = 0, all = 0; for (let a = -110; a < 110; a++) { all++; if (w.typeAt(c.x + a, w.topY(c.x + a, c.z + 101), c.z + 101) === "minecraft:grass_block") grass++; } ok(grass === all, "the slope wears the land's own grass");
  // the town
  const plan = townPlan(s); ok(plan.list.filter((q) => q.t === "house").length > 150 && plan.list.every((q) => q.t === "ground" || Math.max(-q.x2 - 1, q.x1, -q.z2 - 1, q.z1) >= 97), `a town of ${plan.list.filter((q) => q.t === "house").length} houses, all outside the pit`);
  const solid = plan.list.filter((q) => q.t !== "ground"); ok(solid.every((q, i) => solid.every((r, j) => i >= j || q.x2 < r.x1 || r.x2 < q.x1 || q.z2 < r.z1 || r.z2 < q.z1)), "nothing stands in anything else");
  ok(solid.every((q) => { for (let x = q.x1; x <= q.x2; x++) for (let z = q.z1; z <= q.z2; z++) if ([LANE, WAY].includes(plan.ground[(x + HALF) * HALF * 2 + z + HALF])) return false; return true; }), "and nothing on a lane");
  const before = w.log.length; for (let k = 0; k < 4000; k++) B.townTick(); const near1 = B.babelSites()[0].t, n1 = [...near1].filter((c) => c === "1").length;
  ok(n1 > 40 && n1 < plan.list.length, `only what is near him is built (${n1} of ${plan.list.length})`);
  const done1 = w.log.length; for (let k = 0; k < 200; k++) B.townTick(); ok(w.log.length === done1, "and nothing twice");
  const at0 = { ...p.location }; for (const [a, b] of [[110, -130], [110, 0], [110, 130], [0, 130], [-110, 130], [-130, 0], [-110, -130], [0, -150], [190, -190], [190, 0], [190, 190], [0, 190], [-190, 190], [-190, 0], [-190, -190], [0, -200], [100, -200], [-100, -200], [100, 200], [-100, 200], [200, 100], [200, -100], [-200, 100], [-200, -100]]) { p.location = { x: c.x + a, y: 80, z: c.z + b }; for (let k = 0; k < 9000; k++) B.townTick(); }
  ok([...B.babelSites()[0].t].every((c) => c === "1"), "walking round it builds all of it");
  const mine = w.log.slice(before); ok(mine.every((s) => vol(s) <= 32768) && !mine.some((s) => /undefined|NaN/.test(s)), `${mine.length} commands, all well formed`);
  const D = JSON.parse(readFileSync(`${process.env.QOL_BP}/../tools/blocks.json`, "utf8")), ids = new Set(mine.map((s) => s.match(/^(?:fill(?: \S+){6}|setblock(?: \S+){3}) ([a-z_0-9]+)/)[1])); ok([...ids].every((i) => D.blocks[i]), "of blocks the game knows " + [...ids].filter((i) => !D.blocks[i]));
  const pit = (m) => m && [[m[0], m[2]], [m[3] ?? m[0], m[5] ?? m[2]]].every(([x, z]) => Math.max(Math.abs(+x + 0.5 - c.x), Math.abs(+z + 0.5 - c.z)) < 96); ok(!mine.some((s) => pit(s.split(" ").slice(1, 7))), "never in the pit"); p.location = at0;
  B.whereBabel(p); ok(/x 1008, z -512/.test(p.msgs.at(-1)), "Where is Babel names it");
  B.babelReset(); find(3); ok(!B.building(), "a known tower is not built twice");
}
{ // walking away and back
  const c = { x: 0, z: 0 }, w = mk(c, () => 66), p = player(w.dim, 60, 0); setup(w.dim, p); find(); while (placed.length < 4) B.towerTick();
  p.location.x = 5000; B.scanTick(); ok(!B.building(), "walking away stops it"); p.location.x = 60; B.scanTick(); ok(!!B.building(), "coming back goes on");
  run(); ok(new Set(placed.map((q) => q[0])).size === 9 && placed.length <= 10 && B.babelSites()[0].st === "done", `from the piece where it stopped (${placed.length} placed)`);
}
{ // seen from afar, only near chunks loaded
  const c = { x: 1008, z: -512 }, w = mk(c, () => 66), p = player(w.dim, c.x + 98, c.z); setup(w.dim, p); let open = false, full = false;
  const get = w.dim.getBlock, topm = w.dim.getTopmostBlock, cmd = w.dim.runCommand, near = (x, z) => full || Math.hypot(x - p.location.x, z - p.location.z) < 80 || (open && Math.abs(x - c.x) < 64 && Math.abs(z - c.z) < 64);
  w.dim.getBlock = (q) => (near(q.x, q.z) ? get(q) : { get typeId() { throw new Error("LocationInUnloadedChunkError"); } });
  w.dim.getTopmostBlock = (q) => (!near(q.x, q.z) ? undefined : Math.abs(q.x - c.x) < 32 && Math.abs(q.z - c.z) < 32 ? { typeId: "minecraft:lapis_block", y: 240 } : topm(q));
  w.dim.runCommand = (s) => { if (/add .* qolbabelp/.test(s)) open = true; if (/add .* qolbabel0/.test(s)) full = true; return cmd(s); };
  find(40); ok(open && B.building()?.s.x === c.x, "from 98 blocks away: its height is seen, its middle loaded, the tower found"); run(); ok(B.babelSites()[0].st === "done", "and built");
}
{ // the town keeps off water, off what a player built, and off cliffs
  const s = { x: 0, z: 0 }, plan = townPlan(s), q = plan.list.find((e) => e.t === "house"), flat = (id, over = "minecraft:air") => () => ({ y: 70, id, roof: 70, over });
  ok(townElement(s, plan, q, flat("minecraft:grass_block")).length > 30 && !townElement(s, plan, q, flat("minecraft:sand", "minecraft:water")).length && !townElement(s, plan, q, flat("minecraft:oak_planks")).length && !townElement(s, plan, q, flat("minecraft:stone_bricks")).length, "a house on grass, none in a lake, none on somebody's floor");
  ok(!townElement(s, plan, q, (x) => ({ y: 70 + (x - q.x1) * 3, id: "minecraft:dirt", roof: 90 })).length && townElement(s, plan, q, () => undefined) === undefined, "none on a cliff; and it waits for land that is not loaded");
}
{ const c = { x: 0, z: 0 }, w = mk(c, () => 66), p = player(w.dim, 100, 0); setup(w.dim, p); world.setDynamicProperty("qol:babelSites", JSON.stringify([{ ...c, rot: 0, v: 3, st: "done", rim: 64, h: "111" }])); for (let k = 0; k < 50; k++) B.townTick(); ok(!w.log.length, "where the houses of 2.72.0 stand, no town is laid over them"); }
{ // ground that does not come, and a game that refuses
  const c = { x: 0, z: 0 }, w = mk(c, () => 66), p = player(w.dim, 60, 0); setup(w.dim, p); const get = w.dim.getBlock, cmd = w.dim.runCommand; let gone = true;
  w.dim.getBlock = (q) => (gone && q.x < -64 ? undefined : get(q)); w.dim.runCommand = (s) => { if (s.startsWith("tickingarea add")) throw new Error("The maximum number of ticking areas has been reached"); return cmd(s); };
  B.startTower(c); for (let n = 0; n < 1500; n++) B.towerTick();
  ok(!placed.length && p.msgs.filter((m) => /maximum number of ticking areas/.test(m)).length === 1, "it waits, and says why once a minute"); gone = false; run(); ok(placed.length === 9, "the ground comes: it builds");
}
{ // older towers
  const c = { x: 0, z: 0 }, w = mk(c, () => 66, 317), p = player(w.dim, 60, 0); setup(w.dim, p); find(); ok(!!B.building(), "the middle of an older version is replaced by today's tower"); run();
  world.setDynamicProperty("qol:babelSites", JSON.stringify([{ ...c, rot: 2, st: "done", rim: 64 }])); B.babelReset(); placed = []; find(5); ok(!B.building(), "a finished old tower is left alone");
  w.dim.spawned.length = 0; p.location = { x: 20, y: FLOORS[0][1] + 1, z: 20 }; floorsTick(B.babelSites()); ok(!w.dim.spawned.length, "and its rooms are not filled by the new plan"); p.location = { x: 60, y: 80, z: 0 };
  ok(B.rebuildBabel(p) === true, "Rebuild the nearest tower takes it down for the new one"); run(); ok(B.babelSites()[0].v === 3 && B.babelSites()[0].rot === 0, "and it is a new one now");
}
{ const w = mk({ x: 9999, z: 0 }, () => 66), p = player(w.dim, 100, 3); setup(w.dim, p); ok(B.placeTower(p) && !B.placeTower(p) && B.building().s.x === 224, "Build Babel here: once, 120 blocks east, on the chunk grid"); }
{ // the mazes
  ok(FLOORS.length === 35 && FLOORS.every((f, i) => f[0] === i + 1 && f[1] === -63 + 10 * i) && ARENA_Y === FLOORS.at(-1)[1] + 10, `35 floors, the summit at ${ARENA_Y}`);
  ok(FLOORS.every((f) => f[3].length && f[5].length), "every floor has rooms with mobs and a hidden chest");
  const c = { x: 0, z: 0 }, w = mk(c, () => 66), p = player(w.dim, 0, 0); setup(w.dim, p); const [n, fy, , rooms, chests, hidden] = FLOORS[2], [hx, hz] = hidden[0];
  w.dim.getBlock = ((get) => (q) => (q.y === fy ? { typeId: "minecraft:mud_bricks", isAir: false } : { ...get(q), isAir: true }))(w.dim.getBlock); p.location = { x: hx, y: fy + 1, z: hz };
  const site = [{ x: 0, z: 0, rot: 0, v: 3, st: "done" }]; floorsTick(site); const once = w.dim.spawned.length, got = JSON.parse(world.getDynamicProperty(`${DONE}:0,0`));
  ok(got.includes(`c${n}.${chests.length}`), "standing by a hidden cell puts its chest there"); floorsTick(site); ok(w.dim.spawned.length === once, "and nothing is filled twice");
  ok(JSON.stringify(FLOORS.flatMap((f) => [...f[3].map((_, i) => `${f[0]}.${i}`), ...f[4].map((_, i) => `c${f[0]}.${i}`), ...f[5].map((_, i) => `c${f[0]}.${i + 99}`)])).length < 32000, "a whole tower's record fits in one world property");
}
const lay = JSON.parse(readFileSync(`${process.env.QOL_BP}/worldgen/structures/babel.json`, "utf8"));
ok(lay["minecraft:jigsaw"].liquid_settings === "ignore_waterlogging" && lay["minecraft:jigsaw"].start_pool === "qol:babel_c" && !existsSync(`${process.env.QOL_BP}/worldgen/template_pools/babel_n.json`), "the world makes the middle, the script the rest");
console.log(fails ? `${fails} FAILED` : "ALL PASSED"); process.exit(fails ? 1 : 0);
