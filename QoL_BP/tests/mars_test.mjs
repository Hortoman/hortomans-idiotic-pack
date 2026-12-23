// 2.10.0: Mars game side (mock: it cannot say how the game behaves). Run (from QoL_BP): sh tests/run_tests.sh mars_test.mjs
import { system, world } from "@minecraft/server";
import fs from "node:fs";
const M = await import("./scripts/mars.js"); const G = await import("./scripts/marsgeo.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const BP = process.env.QOL_BP, RP = process.env.QOL_RP;
const dj = JSON.parse(fs.readFileSync(BP + "/dimensions/mars.json"))["minecraft:dimension"], h = dj.components["minecraft:dimension_height"];
ok(dj.description.identifier === M.MARS_ID && h.min_y === G.MIN_Y && h.min_y + h.height_range === G.MAX_Y + 1, "dimension file matches the script's height range");
for (const f of [BP + "/biomes/mars.biome.json", RP + "/biomes/mars.client_biome.json", RP + "/fogs/qol_mars_fog.json"]) ok(!!JSON.parse(fs.readFileSync(f)), "parses: " + f.split("/").pop());

let chunkLoaded = true; const cmds = [], msgs = [], dyn = {};
const mars = { id: M.MARS_ID, getBlock: () => (chunkLoaded ? {} : undefined), runCommand: (c) => cmds.push(c) };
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
ok(cmds.length > 100 && cmds.every((c) => /^fill( -?\d+){6} [a-z_]+$/.test(c)), "only plain fill commands");
ok(cmds.some((c) => c.endsWith("gold_block")), "gold pad built");
run(100); ok(p.dimension === mars, "standing on the pad after arriving does not send him home");
run(4000); M.saveBuilt(); ok(M.ready(pad.x, pad.z, M.RADIUS).done && M.pendingJobs() === 0, "everything " + M.RADIUS + " chunks around gets built");
const before = cmds.length; M.marsReset(); run(50); ok(cmds.length === before && M.isBuilt(pad.x >> 4, pad.z >> 4), "built chunks are remembered after a restart, nothing rebuilt");
// pad home
p.location = { x: pad.x + 8, y: M.topAt(pad.x + 8, pad.z) + 1, z: pad.z }; run(10);
p.location = { x: pad.x + 0.5, y: M.topAt(pad.x, pad.z) + 1, z: pad.z + 0.5 }; run(M.PAD_TICKS + 10);
ok(p.dimension === over && p.location.x === 10.5 && p.location.y === 70, "3 s on the pad: back where he left");
ok(p.cmds.includes("fog @s remove qol_mars") && dyn[M.ON_KEY] === false, "cleaned up");
// going over an edge
M.marsEnter(p); run(200);
M.marsGo(p, "edge"); run(600); const f0 = G.FACES[0];
ok(Math.abs(p.location.x - (f0.ox + G.S - 12.5)) < 0.01 && p.rot.y === -90, "edge shortcut: facing the edge");
const lip = M.topAt(f0.ox + G.S, p.location.z);
p.location = { x: f0.ox + G.S + 1.5, y: lip + 1, z: p.location.z }; p.effects.length = 0; run(4);
ok(G.faceAt(p.location.x, p.location.z).f === f0 && p.effects.includes("slow_falling"), "just past the edge: still falling, softly");
p.location.y = lip - M.LIP - 1; run(2);
const at = G.faceAt(p.location.x, p.location.z); ok(at.f !== f0 && at.u >= 0 && at.u <= G.S && at.v >= 0 && at.v <= G.S, "a few blocks down: on the " + at.f.name + " face");
run(600); ok(Math.abs(p.location.y - (M.topAt(p.location.x, p.location.z) + 1.2)) < 1, "standing on its ground");
const spot = { ...p.location }; run(20); ok(p.location.x === spot.x && p.location.z === spot.z, "no ping-pong");
// every sight can be reached
for (const k of Object.keys(M.SPOTS)) { M.marsGo(p, k); run(800); const y = M.topAt(p.location.x, p.location.z); ok(Math.abs(p.location.y - y - 1.2) < 1 && M.isBuilt(Math.floor(p.location.x / 16), Math.floor(p.location.z / 16)), "shortcut " + k + " lands on built ground (y " + y + ")"); }
M.marsGo(p, "corner"); run(800); ok(G.faceAt(p.location.x, p.location.z).f === f0, "corner shortcut");
p.location = { x: 5, y: 100, z: 5 }; msgs.length = 0; run(20); ok(msgs.some((m) => /gives you back/.test(m)) && G.faceAt(p.location.x, p.location.z), "lost in the void: brought back");
ok(p.dimension === mars, "rescued onto the pad: stays on Mars");
// never built: sent home with numbers
run(600); chunkLoaded = false; M.marsGo(p, "pole"); M.marsReset(); for (const k of Object.keys(wd)) delete wd[k];
M.marsGo(p, "pole"); msgs.length = 0; run(M.HOVER_LIMIT + 40); ok(p.dimension === over && msgs.some((m) => /did not get built/.test(m)), "if the ground never appears he is sent home and told");
world.getDimension = (id) => { if (id === M.MARS_ID) throw new Error("unknown"); return over; };
msgs.length = 0; ok(M.marsEnter(p) === false && msgs.some((m) => /26\.50/.test(m)), "no Mars dimension: says so");
process.exit(fails ? 1 : 0);
