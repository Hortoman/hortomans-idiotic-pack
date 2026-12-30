// 2.11.0: Mars game side (mock: it cannot say how the game behaves). Run (from QoL_BP): sh tests/run_tests.sh mars_test.mjs
import { system, world } from "@minecraft/server";
import fs from "node:fs";
const M = await import("./scripts/mars.js"); const G = await import("./scripts/marsgeo.js"); const C = await import("./scripts/mars_complex.js");
const spawned = [], items = [], placed = []; world.structureManager = { place: (id, d, at) => placed.push([id, d.id, at.x, at.y, at.z].join()) };
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const BP = process.env.QOL_BP, RP = process.env.QOL_RP;
const dj = JSON.parse(fs.readFileSync(BP + "/dimensions/mars.json"))["minecraft:dimension"], h = dj.components["minecraft:dimension_height"];
ok(dj.description.identifier === M.MARS_ID && h.min_y === G.MIN_Y && h.min_y + h.height_range === G.MAX_Y + 1, "dimension file matches the script's height range");
for (const f of [BP + "/biomes/mars.biome.json", RP + "/biomes/mars.client_biome.json", RP + "/fogs/qol_mars_fog.json"]) ok(!!JSON.parse(fs.readFileSync(f)), "parses: " + f.split("/").pop());

let chunkLoaded = true; const cmds = [], msgs = [], dyn = {};
const mars = { id: M.MARS_ID, getBlock: () => (chunkLoaded ? { getComponent: () => ({ container: { addItem: (i) => items.push(i), setItem: (s, i) => items.push(i) } }) } : undefined), spawnEntity: (id, at) => spawned.push([id, at]), runCommand: (c) => cmds.push(c) };
const over = { id: "minecraft:overworld", runCommand() {} };
world.getDimension = (id) => (id === M.MARS_ID ? mars : over);
world.getDefaultSpawnLocation = () => ({ x: 0, y: 32767, z: 0 });
const p = { id: "p1", typeId: "minecraft:player", location: { x: 10.2, y: 70, z: -4.7 }, dimension: over, effects: [], cmds: [], rot: { x: 0, y: 0 },
  getDynamicProperty: (k) => dyn[k], setDynamicProperty: (k, v) => { dyn[k] = v; }, sendMessage: (m) => msgs.push(m), runCommand(c) { this.cmds.push(c); }, addEffect(n) { this.effects.push(n); }, removeEffect(n) { this.effects = this.effects.filter((x) => x !== n); },
  getRotation() { return { ...this.rot }; }, onScreenDisplay: { setActionBar() {} }, teleport(l, o) { this.location = { ...l }; if (o?.dimension) this.dimension = o.dimension; if (o?.rotation) this.rot = { ...o.rotation }; } };
world.getAllPlayers = () => [p];
const wd = {}; world.getDynamicProperty = (k) => wd[k]; world.setDynamicProperty = (k, v) => { wd[k] = v; };
let t = 0; const run = (n) => { for (let i = 0; i < n; i++) { system.currentTick = ++t; M.marsTick(t); } };
const pad = { x: Math.floor(G.LANDING.x), z: Math.floor(G.LANDING.z) };
ok(M.marsEnter(p) === true && p.dimension === mars, "taken to Mars at once");
const hoverY = p.location.y; ok(hoverY === M.topAt(pad.x, pad.z) + 2 && p.effects.includes("slow_falling") && p.cmds.some((c) => c.startsWith("fog @s push")), "hovering above the pad while it is built; fog/sky on");
p.location.y -= 3; run(2); ok(p.location.y === hoverY, "held in place");
run(200); ok(M.ready(pad.x, pad.z, 1).done && p.location.y === M.topAt(pad.x, pad.z) + 1.2, "set down on the pad when the ground exists");
ok(cmds.length > 100 && cmds.every((c) => /^fill( -?\d+){6} [a-z_:]+$/.test(c) || c === "tickingarea remove " + M.SEAM_AREA || c.endsWith(M.VISTA_AREA) || c.startsWith("tickingarea remove " + M.RUSH_AREA)), "only plain fill commands");
ok(!cmds.some((c) => c.endsWith("quartz_block")) && G.chunkBoxes(pad.x >> 4, pad.z >> 4).boxes.every((b) => !["gold_block", "quartz_block"].includes(b[6])), "no golden platform any more");
run(4000); M.saveBuilt(); ok(M.ready(pad.x, pad.z, M.RADIUS).done && M.pendingJobs() === 0, "everything " + M.RADIUS + " chunks around gets built");
const fills = () => cmds.filter((c) => c.startsWith("fill")).length, before = fills(); M.marsReset(); run(50); ok(fills() === before && M.isBuilt(pad.x >> 4, pad.z >> 4), "built chunks are remembered after a restart, nothing rebuilt");
// home (the return pad has its own test)
run(10); M.marsLeave(p); run(20);
ok(p.dimension === over && p.location.x === 10.5 && p.location.y === 70, "back where he left");
ok(p.cmds.includes("fog @s remove qol_mars") && dyn[M.ON_KEY] === false, "cleaned up");
// the wrap
M.marsEnter(p); run(200);
M.marsGo(p, "seam"); run(900);
ok(Math.abs(p.location.x - (G.X0 + G.W - 12.5)) < 0.01 && p.rot.y === -90, "wrap shortcut: facing the line");
ok(cmds.some((c) => c.startsWith("tickingarea add circle") && c.endsWith("4 " + M.SEAM_AREA)), "the other side is kept loaded");
const z = p.location.z, y = p.location.y; p.location = { x: G.X0 + G.W + G.SEAM_PAST + 1, y, z }; run(2);
ok(p.location.x === G.X0 + G.SEAM_PAST + 1 && p.location.y === y && p.location.z === z, "over the line: moved one width, same height (already built)");
const spot = { ...p.location }; run(20); ok(p.location.x === spot.x, "no ping-pong");
// every sight and room can be reached
for (const k of Object.keys(M.SPOTS)) { M.marsGo(p, k); run(900); const t = M.topAt(p.location.x, p.location.z); ok(Math.abs(p.location.y - t - 1.2) < 1 && M.isBuilt(Math.floor(p.location.x / 16), Math.floor(p.location.z / 16)), "shortcut " + k + " lands on built ground (y " + t + ")"); }
for (const k of Object.keys(M.SITES)) { M.marsGo(p, k); run(900); ok(Math.abs(p.location.y - (C.PLACES[M.SITES[k][1]][1] + 0.2)) < 0.01, "jump " + k + " puts him in the room"); }
p.location = { x: 5, y: 100, z: 5 }; msgs.length = 0; run(30); ok(msgs.some((m) => /gives you back/.test(m)) && G.inMap(p.location.x, p.location.z), "lost in the void: brought back");
ok(p.dimension === mars, "stays on Mars");
// the complex is furnished once, when its chunks are built
M.marsLeave(p); M.marsReset(); for (const k of Object.keys(wd)) delete wd[k]; spawned.length = 0; items.length = 0; placed.length = 0;
M.marsEnter(p, undefined, true); run(6000);
ok(Math.abs(p.location.y - (C.CELL.y + 0.2)) < 0.01 && msgs.some((m) => /wake up in a cell/.test(m)), "abduction: wakes up in the cell");
M.marsGo(p, "mines"); run(6000);
const upper = (c) => !C.isBelow({ x: pad.x + c.dx, y: c.y, z: pad.z + c.dz }, pad);
ok(spawned.length === C.spawns.filter(upper).length, "every alien of the complex spawned once (" + spawned.length + ")");
ok(items.length === C.chests.filter(upper).reduce((n, c) => n + C.LOOT[c.loot].length, 0), "chests filled once");
M.marsGo(p, "hall"); run(300);
const all = C.chunksOf(pad); ok(placed.filter((q) => q.includes("tomb_")).length === all.length && new Set(placed).size === placed.length && placed.every((q) => q.includes(M.MARS_ID)), `every piece of the temple placed once (${all.length})`);
{ const n = placed.length, e = spawned.length; ok(M.rebuildTemple(p) === true, "Rebuild the temple"); run(6000); M.marsGo(p, "mines"); run(6000); ok(placed.length > n && spawned.length === 2 * e, "lays ground and temple again, once"); }
// 2.76.0: the far side of the canyon is held and built while one stands at the landing; the old temple's chunks are wiped first
{ M.marsReset(); for (const k of Object.keys(wd)) delete wd[k]; cmds.length = 0; M.marsLeave(p); M.marsEnter(p); run(9000);
  const v = cmds.filter((c) => c.endsWith(M.VISTA_AREA)); ok(v.some((c) => c.startsWith("tickingarea add")) && v.at(-1).startsWith("tickingarea remove"), "the view across the canyon: held, then let go");
  ok(M.isBuilt((pad.x >> 4), (pad.z + 190) >> 4), "the great pyramid stands though nobody has been near");
  ok(cmds.some((c) => c === `fill ${(pad.x >> 4) * 16} 1 ${(pad.z >> 4) * 16} ${(pad.x >> 4) * 16 + 15} 100 ${(pad.z >> 4) * 16 + 15} air`), "what stood there is wiped before the ground is laid"); }
// 2.77.0: the land below: laid with new ground, and into ground from before
{ const all = [], pc = [pad.x >> 4, pad.z >> 4]; for (let i = -9; i < 9; i++) for (let j = 12; j < 34; j++) if (C.belowAt(pc[0] + i, pc[1] + j, pad)) all.push([pc[0] + i, pc[1] + j]);
  const want = all.reduce((n, [a, b]) => n + C.belowAt(a, b, pad).pieces.length, 0), hell = () => placed.filter((q) => q.startsWith("qol:hell_"));
  M.marsReset(); for (const k of Object.keys(wd)) delete wd[k]; placed.length = 0; items.length = 0; spawned.length = 0; p.cmds.length = 0; M.marsLeave(p); M.marsEnter(p); run(200);
  for (const [dx, dz] of [[0, 240], [-90, 290], [90, 290], [0, 330], [-90, 400], [90, 400], [-90, 480], [90, 480], [0, 480]]) { p.location = { x: pad.x + dx, y: 62, z: pad.z + dz }; run(3000); }
  ok(all.length > 200 && hell().length === want && new Set(hell()).size === want, `every piece of the land below once (${hell().length}/${want}, ${all.length} chunks)`);
  ok(p.cmds.some((c) => c === "fog @s push qol:hell_fog qol_hell") && C.isBelow(p.location, pad) && !C.isBelow({ x: pad.x, y: 86, z: pad.z + 180 }, pad), "red air below, not in the temple");
  ok(spawned.some(([id]) => id === "minecraft:armor_stand"), "the stand waits");
  M.saveBuilt(); for (const k of Object.keys(wd)) if (k.startsWith(M.BUILT_KEY)) wd[k] = wd[k].replaceAll("2", "1"); M.marsReset(); const n = placed.length, c = cmds.length; run(3000);
  ok(placed.length > n && !cmds.slice(c).some((q) => q.startsWith("fill") && !q.endsWith("air")), "ground from before gets it without being laid again");
  p.location = { x: pad.x, y: 62, z: pad.z + 208 }; run(3000); ok(cmds.slice(c).some((q) => q.includes(` 62 ${pad.z + 212} `) && q.endsWith(`67 ${pad.z + 213} air`)), "and its gate is opened"); }
// 2.79.0: jumps to a lava tube, the underworld and a hollow, and the green air
{ const before = p.location; for (const k of Object.keys(M.WONDERS)) { M.marsReset(); p.location = { x: pad.x, y: 150, z: pad.z }; const w = M.wonder(k, pad.x, pad.z); M.marsGo(p, k); run(900); ok(w && Math.hypot(p.location.x - w.x, p.location.z - w.z) < 2 && Math.abs(p.location.y - w.y) < 1, `jump ${k}: ${Math.round(Math.hypot(w?.x - pad.x, w?.z - pad.z))} from the landing`); if (k === "deep") { p.cmds.length = 0; M.marsForget(p.id); run(40); ok(p.cmds.includes("fog @s push qol:deep_fog qol_hell"), "green air below"); } } p.location = before; run(5); }
// never built: sent home with numbers
run(600); chunkLoaded = false; M.marsGo(p, "pole"); M.marsReset(); for (const k of Object.keys(wd)) delete wd[k];
M.marsGo(p, "pole"); msgs.length = 0; run(M.HOVER_LIMIT + 40); ok(p.dimension === over && msgs.some((m) => /did not get built/.test(m)), "if the ground never appears he is sent home and told");
world.getDimension = (id) => { if (id === M.MARS_ID) throw new Error("unknown"); return over; };
msgs.length = 0; ok(M.marsEnter(p) === false && msgs.some((m) => /26\.50/.test(m)), "no Mars dimension: says so");
process.exit(fails ? 1 : 0);
