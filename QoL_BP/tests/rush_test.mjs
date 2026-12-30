// T43 (mock only): the land is made in bursts while everybody stands still and has agreed; the order of `rank`.
import { system, world } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const R = await import("./scripts/rush.js"), CFG = await import("./scripts/config.js"), M = await import("./scripts/mars.js"), T = await import("./scripts/zoo_terrain.js"), Z = await import("./scripts/zoo.js"), G = await import("./scripts/marsgeo.js");
const ok = (c, n) => console.log((c ? "ok   " : "FAIL ") + n), later = () => new Promise((r) => setTimeout(r, 0));
const S = { x: 30, z: 30, yaw: 0 };      // yaw 0 looks south (+z)
ok(R.rank(0, 0, 64, S) < R.rank(0, 64, 64, S) && R.rank(0, 64, 64, S) < R.rank(64, 0, 64, S) && R.rank(64, 0, 64, S) < R.rank(0, -64, 64, S), "under the feet, then ahead, then beside, then behind");
ok(R.rank(0, 64, 64, { x: 30, z: 62 }) < R.rank(-64, 0, 64, { x: 30, z: 62 }), "without a view: the nearest edge first");
{ const [n, e] = [R.rank(-64, 0, 64, { ...S, yaw: 90 }), R.rank(64, 0, 64, { ...S, yaw: 90 })]; ok(n < e, "yaw 90 looks west"); }

const bars = [], mk = (id, dim) => { const p = mkPlayer(id, dim, 100, 100); p.rot = { x: 0, y: 0 }; p.getRotation = () => ({ ...p.rot }); p.onScreenDisplay = { setActionBar: (t) => bars.push(t) }; return p; };
const zooDim = new World(); zooDim.id = "qol:zoo";
const a = mk("a", zooDim), b = mk("b", zooDim); let left = 50;
const go = (n, who = [a]) => { for (let i = 0; i < n; i++) { system.currentTick++; R.rushTick(who); if (left) R.rushNeed(left, "Mars"); } };
R.rushReset(); CFG.getCfg(a).rush = null; CFG.getCfg(b).rush = true;
globalThis.__messageAnswers = [() => ({ canceled: true, cancelationReason: "UserClosed" })];
go(20); ok(!globalThis.__messages?.length, "nobody is asked while he may still be walking");
go(20); await later(); ok(globalThis.__messages.length === 1 && !R.rushing(), "standing still with land to make: asked, and nothing happens without a yes");
go(3000); await later(); ok(globalThis.__messages.length === 1, "closed without an answer: not asked again this time");
R.rushForget("a"); globalThis.__messageAnswers = [() => ({ selection: 0 })]; go(40); await later(); go(3); ok(globalThis.__messages.length === 2 && CFG.getCfg(a).rush === true && R.rushing(), "yes is kept and it starts");
let n = 0; const spin = () => { const t = Date.now(); while (Date.now() - t < 5); n++; };
{ const t0 = Date.now(); system.currentTick++; R.rushRun(spin); const ms = Date.now() - t0; ok(n > 10 && ms >= R.BUDGET - 10 && ms < R.BUDGET + 60, `a burst fills its time and no more (${ms} ms, the game's limit is 3000)`); n = 0; ok(R.rushRun(spin) === false && n === 0, "one burst in a tick, whoever comes first"); }
a.location.x += 0.1; go(1); ok(!R.rushing(), "one step ends it in the next tick"); ok(R.rushRun(spin) === false, "and no burst then"); go(29); ok(!R.rushing(), "not again at once"); go(3); ok(R.rushing(), "again after a second and a half");
a.rot.y = 5; go(1); ok(!R.rushing(), "turning ends it too");
go(40); b.location.x += 1; go(1, [a, b]); ok(!R.rushing(), "someone else moves: nobody's game stutters"); go(40, [a, b]); ok(R.rushing(), "both still: on");
CFG.getCfg(b).rush = false; go(2, [a, b]); ok(!R.rushing(), "one of them said no: off"); CFG.getCfg(b).rush = true;
go(40); left = 0; bars.length = 0; go(30); ok(!R.rushing() && R.rushReady() && bars.some((t) => /ready/.test(t)), "no land left: it ends and says so");

// Mars, for real: faster, farther, and the ticking areas go away
CFG.getCfg(a).rush = null; R.rushReset(); const cmds = [], held = new Map(); let sight = 4;
const md = { id: M.MARS_ID, runCommand(c) { cmds.push(c); const m = /^tickingarea (add|remove) (?:(-?\d+) 0 (-?\d+) (-?\d+) 0 (-?\d+) )?(\S+)/.exec(c); if (m?.[1] === "remove") held.delete(m[6]); else if (m) held.set(m[6], m.slice(2, 6).map(Number)); },
  getBlock: ({ x, z }) => (Math.max(Math.abs((x >> 4) - (a.location.x >> 4)), Math.abs((z >> 4) - (a.location.z >> 4))) <= sight || [...held.values()].some(([q, w, e, r]) => x >= q && x <= e && z >= w && z <= r) ? { getComponent() {} } : undefined), spawnEntity: () => ({}) };
const real = world.getDimension; world.getDimension = (id) => (id === M.MARS_ID ? md : real.call(world, id)); world.getAllPlayers = () => [a]; a.dimension = md;
world.structureManager = { place() {}, delete() {}, createFromWorld() {} };
const x0 = Math.floor(G.LANDING.x) + 900, z0 = Math.floor(G.LANDING.z) + 900; a.location = { x: x0, y: M.topAt(x0, z0) + 1.2, z: z0 };
const mars = (k) => { for (let i = 0; i < k; i++) { system.currentTick++; R.rushTick([a]); M.marsTick(system.currentTick); } };
globalThis.__messageAnswers = []; CFG.getCfg(a).rush = false;
M.marsReset(); mars(60); const slow = M.ready(x0, z0, 10).ok;
CFG.getCfg(a).rush = true; mars(60); const quick = M.ready(x0, z0, 10).ok; ok(quick > slow * 1.8, `sixty ticks: ${slow} chunks gently, ${quick - slow} more standing still`);
for (let i = 0; i < 40 && !M.ready(x0, z0, 10).done; i++) mars(20);
ok(M.ready(x0, z0, 10).done, "it goes on past the reach of the game itself: ten chunks each way"); mars(20);
ok(![...held.keys()].some((k) => k.startsWith(M.RUSH_AREA)), "and holds nothing loaded when done");
a.location.x += 200; a.location.y = 200; mars(50); a.location.x += 1; mars(11); ok(![...held.keys()].some((k) => k.startsWith(M.RUSH_AREA)), "walks on in the middle of it: let go at once");

// the zoo's lands: two tiles overlap, one loads while the other is laid
{ R.rushReset(); T.terrainReset(); const w = new World(); w.id = "qol:zoo"; w.cmds = []; w.base = () => "minecraft:stone"; w.runCommand = (c) => w.cmds.push(c); a.dimension = w; a.location = { x: 500, y: 65, z: -500 };
  const plan = Z.plan(); const tick = (k) => { for (let i = 0; i < k; i++) { system.currentTick++; R.rushTick([a]); T.terrainTick(w, [a], plan); } };
  tick(40); ok(R.rushing() && T.terrainBusy(), "land to make, he stands: on"); const areas = w.cmds.filter((c) => c.startsWith("tickingarea add")); ok(areas.length === 2 && areas[1].endsWith("2nd"), "the second tile loads while the first is made");
  for (let i = 0; i < 40; i++) { system.__flush(); tick(1); } system.__flush(); ok(T.wanted([{ x: 500, z: -500 }], plan, 64).length === 0, "all of them are finished in turn");
  const add = w.cmds.filter((c) => c.startsWith("tickingarea add")).length; R.rushReset(); system.__flush(); const open = new Map(); for (const c of w.cmds) { const nm = c.split(" ").at(-1); if (c.startsWith("tickingarea add")) open.set(nm, 1); if (c.startsWith("tickingarea remove")) open.delete(nm); } ok(add > 10 && !open.size, `no ticking area is left behind (${add} tiles)`); }
// his condition: animals and dioramas know nothing of all this
{ const src = (await import("node:fs")).readFileSync("./scripts/zoo.js", "utf8"), tend = src.slice(src.indexOf("export const NEAR_IN"), src.indexOf("// ---- going in and out")); ok(Z.NEAR_IN === 26 && Z.NEAR_OUT === 40 && !/rush/.test(tend), "animals and dioramas still appear by distance alone (26 in, 40 out)"); }
