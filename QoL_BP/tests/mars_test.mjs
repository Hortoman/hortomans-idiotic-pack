// 2.9.0: Mars game side (mock: it cannot say whether the game loads the dimension). Run (from QoL_BP): sh tests/run_tests.sh mars_test.mjs
import { system, world } from "@minecraft/server";
import fs from "node:fs";
const M = await import("./scripts/mars.js"); const G = await import("./scripts/marsgeo.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const BP = process.env.QOL_BP, RP = process.env.QOL_RP;
// ---- data files agree with the script
const dj = JSON.parse(fs.readFileSync(BP + "/dimensions/mars.json"))["minecraft:dimension"];
ok(dj.description.identifier === M.MARS_ID && dj.components["minecraft:generation"].generator_type === "void", "dimension file: id + void generator");
const h = dj.components["minecraft:dimension_height"]; ok(h.min_y <= G.FLOOR_Y && h.min_y + h.height_range > 150, "dimension is tall enough (" + h.min_y + ".." + (h.min_y + h.height_range) + ")");
for (const f of [BP + "/biomes/mars.biome.json", RP + "/biomes/mars.client_biome.json", RP + "/fogs/qol_mars_fog.json"]) ok(!!JSON.parse(fs.readFileSync(f)), "parses: " + f.split("/").pop());
ok(JSON.parse(fs.readFileSync(RP + "/fogs/qol_mars_fog.json"))["minecraft:fog_settings"].description.identifier === M.FOG_ID, "fog id matches");

// ---- fill commands reproduce marsgeo.column exactly
function replay(cmds) {
  const b = new Map();
  for (const c of cmds) { const [, x1, y1, z1, x2, y2, z2, id] = c.split(" "); for (let x = +x1; x <= +x2; x++) for (let z = +z1; z <= +z2; z++) for (let y = +y1; y <= +y2; y++) b.set(x + "," + y + "," + z, id); }
  return b;
}
let bad = 0, checked = 0, maxCmds = 0, maxVol = 0;
for (const f of G.FACES) for (const [du, dv] of [[-G.M, -G.M], [-G.M, 100], [0, 0], [96, 160], [G.S, 64]]) {
  const cx = (f.ox + du) >> 4, cz = (f.oz + dv) >> 4, cmds = M.chunkCommands(f, cx, cz), b = replay(cmds); maxCmds = Math.max(maxCmds, cmds.length);
  for (const c of cmds) { const a = c.split(" ").slice(1, 7).map(Number); maxVol = Math.max(maxVol, (a[3] - a[0] + 1) * (a[4] - a[1] + 1) * (a[5] - a[2] + 1)); if (a[4] < a[1]) bad++; }
  for (let x = cx * 16; x < cx * 16 + 16; x++) for (let z = cz * 16; z < cz * 16 + 16; z++) {
    const col = G.column(f, x + 0.5 - f.ox, z + 0.5 - f.oz), pad = f.i === 0 && Math.abs(x - M.LANDING.x) <= 2 && Math.abs(z - M.LANDING.z) <= 2;
    checked++;
    if (b.get(`${x},${G.FLOOR_Y},${z}`) !== "bedrock" || b.has(`${x},${col.top + 1},${z}`)) bad++;
    for (let y = G.FLOOR_Y; y <= col.top; y++) if (!b.has(`${x},${y},${z}`)) { bad++; break; }
    if (!pad && b.get(`${x},${col.top},${z}`) !== col.surf.replace("minecraft:", "")) bad++;
  }
}
ok(!bad, checked + " columns: bedrock below, no holes, right surface, nothing above (" + bad + " wrong)");
ok(maxVol <= 32768, "no fill over the game's 32768 block limit (largest " + maxVol + ")"); console.log("      most commands in one sampled chunk:", maxCmds);
const pc = replay(M.chunkCommands(G.FACES[0], M.LANDING.x >> 4, M.LANDING.z >> 4));
ok(pc.get(`${M.LANDING.x},${G.BASE_Y},${M.LANDING.z}`) === "gold_block" && pc.get(`${M.LANDING.x + 2},${G.BASE_Y},${M.LANDING.z}`) === "quartz_block", "pad: gold middle, quartz ring, level with the field");

// ---- the trip
const cmds = [], msgs = [];
const mars = { id: M.MARS_ID, getBlock: () => ({}), runCommand: (c) => cmds.push(c) };
const over = { id: "minecraft:overworld", runCommand() {} };
world.getDimension = (id) => (id === M.MARS_ID ? mars : over);
world.getDefaultSpawnLocation = () => ({ x: 0, y: 32767, z: 0 });
const dyn = {};
const p = { id: "p1", typeId: "minecraft:player", location: { x: 10.2, y: 70, z: -4.7 }, dimension: over, effects: [], cmds: [], rot: { x: 0, y: 0 },
  getDynamicProperty: (k) => dyn[k], setDynamicProperty: (k, v) => { dyn[k] = v; }, sendMessage: (m) => msgs.push(m), runCommand(c) { this.cmds.push(c); }, addEffect(n) { this.effects.push(n); }, removeEffect(n) { this.effects = this.effects.filter((x) => x !== n); },
  getRotation() { return { ...this.rot }; }, onScreenDisplay: { setActionBar() {} }, teleport(l, o) { this.location = { ...l }; if (o?.dimension) this.dimension = o.dimension; if (o?.rotation) this.rot = o.rotation; } };
world.getAllPlayers = () => [p];
let t = 0; const run = (n) => { for (let i = 0; i < n; i++) { system.currentTick = ++t; M.marsTick(t); } };
ok(M.marsEnter(p) === true && p.dimension === over, "going: not teleported before the field exists");
ok(cmds.some((c) => c.startsWith("tickingarea add circle")), "ticking area holds the landing field");
run(600);
ok(p.dimension === mars && Math.abs(p.location.x - M.LANDING.x - 0.5) < 0.01 && p.location.y === M.LANDING.y, "arrives on the pad");
ok(M.builtCount() >= 25 && p.cmds.some((c) => c.startsWith("fog @s push")), "25+ chunks built (" + M.builtCount() + "), fog on");
ok(cmds.some((c) => c === "tickingarea remove qolmars"), "ticking area removed after arrival");
run(200); ok(p.dimension === mars, "standing on the pad after arriving does not bounce him home");
ok(p.effects.includes("jump_boost"), "jump boost");
run(3000); M.saveBuilt(); const n = M.builtCount();
ok(n === 121 && M.pendingJobs() === 0, "everything within " + M.RADIUS + " chunks gets built (" + n + ")");
const before = cmds.length; M.marsReset(); ok(M.builtCount() === n, "built chunks survive a restart"); run(100); ok(cmds.length === before, "nothing is rebuilt (what he digs stays dug)");
p.location = { x: M.LANDING.x + 10, y: 65, z: M.LANDING.z }; run(10);
p.location = { x: M.LANDING.x + 0.5, y: M.LANDING.y, z: M.LANDING.z + 0.5 }; run(M.PAD_TICKS + 10);
ok(p.dimension === over && p.location.x === 10.5 && p.location.y === 70 && p.location.z === -4.5, "3 s on the pad: back where he left");
ok(p.cmds.includes("fog @s remove qol_mars") && !p.effects.includes("jump_boost") && dyn[M.ON_KEY] === false, "fog and jump boost removed");
// edge crossing
p.dimension = mars; const f0 = G.FACES[0]; p.location = { x: f0.ox + G.S + 2, y: 80, z: f0.oz + 100 }; p.rot = { x: 5, y: -90 }; run(4);
const at = G.faceAt(p.location.x, p.location.z); ok(at.f.i !== 0 && at.u >= 0 && at.u <= G.S && at.v >= 0 && at.v <= G.S && p.rot.x === 5, "walking over an edge: now on the " + at.f.name + " face, pitch kept");
const spot = { ...p.location }; run(8); ok(p.location.x === spot.x && p.location.z === spot.z, "no ping-pong");
p.location = { x: 5, y: 10, z: 5 }; run(1); ok(p.location.y === M.LANDING.y + 1, "fallen into the void: back to the pad");
// died / left by command: cleanup happens anyway
dyn[M.ON_KEY] = true; p.dimension = over; p.cmds.length = 0; run(40); ok(p.cmds.includes("fog @s remove qol_mars") && dyn[M.ON_KEY] === false, "left another way: cleaned up");
// no dimension in this game
world.getDimension = (id) => { if (id === M.MARS_ID) throw new Error("unknown"); return over; };
msgs.length = 0; ok(M.marsEnter(p) === false && msgs.some((m) => /26\.50/.test(m)), "no Mars dimension: says so, nothing else happens");
process.exit(fails ? 1 : 0);
