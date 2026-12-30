// S9 (mock only): four lands round the island, made tile by tile as you walk.
import { system, world } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const T = await import("./scripts/zoo_terrain.js"), Z = await import("./scripts/zoo.js"), L = await import("./scripts/zoo_land.js");
const ok = (c, n) => console.log((c ? "ok   " : "FAIL ") + n);
const { ZOO: all } = await import("./scripts/zoo_data.js");
const p = Z.plan({ ...all, mobs: all.mobs.filter((m) => !m.large).slice(0, 24).map((m) => ({ ...m, stages: [] })) });   // a museum that fits the island
ok(["overworld", "nether", "mars", "end"].join() === [[-1, -1], [-1, 1], [1, -1], [1, 1]].map(([x, z]) => T.quarterAt(x * 500, z * 500)).join(), "north-west Overworld, south-west Nether, north-east Mars, south-east End");
ok([-3, -2, -1, 0, 1, 2].every((x) => [-3, -2, -1, 0, 1, 2].every((z) => !T.openChunks(x, z, p).length)), "nothing is copied over the central island");
const { ZOO } = await import("./scripts/zoo_data.js");
const big = Z.plan({ ...ZOO, mobs: Array.from({ length: 600 }, (_, i) => ({ ...ZOO.mobs[i % ZOO.mobs.length], id: "qol:x" + i, name: "x" + i })) });
ok([[4, -1], [-5, 0], [0, 4], [-1, -5]].every(([x, z]) => T.openChunks(x, z, big).length === 8 && T.openChunks(x, z, p).length === 16), "a long arm is left alone, the ground beside it is made");
for (const q of Object.values(T.QUARTERS)) if (q.dim) ok(q.dx % 64 === 0 && q.dz % 64 === 0 && q.y0 < q.y1, `${q.name} is taken in whole tiles`);
const m = T.marsFills(400, -400);
ok(m.length > 0 && m.every((b) => b[0] >= 400 && b[3] <= 415 && b[2] >= -400 && b[5] <= -385 && b[1] >= -64 && b[4] <= 319), "a Mars chunk lands in its place and inside the dimension: " + m.length);
// one bedrock, one height
const I = await import("./scripts/zoo_island.js"), edge = []; for (let i = 0; i <= 224; i += 4) edge.push(I.marsAt(i, -225), I.marsAt(224, -i));
ok(Math.min(...edge) >= 57 && Math.max(...edge) <= 70, `Mars meets the island all along its edge at ${Math.min(...edge)} to ${Math.max(...edge)}`);
ok([[240, -240], [224, -16], [0, -240], [4080, -640], [8192 + 240, -240]].every(([x, z]) => { const c = T.marsFills(x, z); return c.some((b) => b[1] === -64 && b[6] === "bedrock") && c.every((b) => b[0] >= x && b[3] <= x + 15); }), "its bedrock is the island's, everywhere, and the map goes round");
ok(JSON.stringify(T.marsFills(240, -240).map((b) => [b[1], b[4], b[6]])) === JSON.stringify(T.marsFills(8192 + 240, -240).map((b) => [b[1], b[4], b[6]])), "one map width on, the same Mars");
ok(T.QUARTERS.overworld.dy === 0 && T.QUARTERS.overworld.y0 === -64 && T.QUARTERS.nether.y0 + T.QUARTERS.nether.dy === -64, "Overworld and Nether bedrock at -64 too");
ok(256 + T.QUARTERS.end.dx === 0 && 256 + T.QUARTERS.end.dz === 0 && L.HALF - 256 === -32, "the End's portal and pillars stand just outside the corner");
{ const at = (x, z) => T.apron(x, z); ok([[-225, 100], [-300, 0], [-1, 300], [-225, 225]].every(([x, z]) => at(x, z)?.h >= 62) && !at(-500, 500), "the scree begins level with the island and its neighbours, and runs out");
  let steep = 0, y = 64; for (let i = 0; i < 118; i++) { const a = at(-225 - i, 224 + i); if (!a) break; steep = Math.max(steep, Math.abs(a.h - y)); y = a.h; } ok(steep <= 1 && y < -20, "from the gate a way leads down to the Nether lowlands on foot, to y " + y);
  const n = T.netherFills(-512, 512), low = []; for (let x = -900; x < -400; x += 10) for (let z = 400; z < 900; z += 10) low.push(T.netherTop(x, z)); low.sort((a, b) => a - b);
  ok(n.every((f) => f[0] >= -512 && f[3] <= -497 && f[1] <= f[4]) && low.at(-1) <= 55 && low[low.length >> 1] < 25, `the Nether's roof is gone: open down to ${low[0]}, ${low[low.length >> 1]} in the middle, ${low.at(-1)} at most`); }

const dims = {}; const real = world.getDimension;
for (const id of ["qol:zoo", "overworld", "nether", "the_end"]) { const w = new World(); w.id = id; w.base = () => "minecraft:stone"; w.cmds = []; w.runCommand = (c) => w.cmds.push(c); w.getTopmostBlock = ({ x, z }) => ({ typeId: id === "the_end" ? "minecraft:end_stone" : "minecraft:grass_block", location: { x, y: id === "the_end" ? 58 : id === "overworld" && x > -50000 ? 90 : 66, z } }); dims[id] = w; }
world.getDimension = (id) => dims[id] ?? real.call(world, id);
const copies = [], placed = [];
world.structureManager = { createFromWorld: (id, d, a, b) => copies.push({ d: d.id, a, b }), place: (id, d, at) => placed.push({ d: d.id, at }), delete: () => {} };
const zoo = dims["qol:zoo"];
const walk = (x, z) => {
  const pl = mkPlayer(zoo, {}, "w"); pl.location = { x, y: 65, z }; pl.onScreenDisplay = { setActionBar() {} }; pl.addEffect = () => {}; pl.moved = 0; pl.teleport = () => pl.moved++;
  T.terrainTick(zoo, [pl], p); system.__flush(); return pl;
};
for (const [x, z, src] of [[-400, -400, "overworld"], [-400, 400, "nether"], [400, 400, "the_end"]]) {
  T.terrainReset(); copies.length = placed.length = 0; walk(x, z); if (src === "overworld") { ok(!copies.length && T.overworldSource()?.score < 4 && T.overworldSource().dx < -50000, "first it looks for ground as high as the island, and keeps the place: " + JSON.stringify(T.overworldSource())); walk(x, z); }
  const q = { ...Object.values(T.QUARTERS).find((v) => v.dim === src), ...(src === "overworld" ? T.overworldSource() : {}) };
  ok(copies.length === 16 && placed.length === 16 && copies.every((c) => c.d === src) && placed.every((c) => c.d === "qol:zoo"), `${q.name}: a tile of 16 chunks is copied into the zoo`);
  ok(placed.every((c, i) => c.at.x === copies[i].a.x - q.dx && c.at.z === copies[i].a.z - q.dz && c.at.y >= -64 && c.at.y + copies[i].b.y - copies[i].a.y <= 319), `${q.name}: each chunk keeps its place`);
  if (src !== "the_end") ok(placed.every((c) => c.at.y === -64), `${q.name}: from the common bedrock up`);
  ok(T.isDone(Math.floor(x / 64), Math.floor(z / 64)), `${q.name}: remembered as made`);
}
ok(world.getDynamicProperty("qol:zoo_end_dy") === 6, "the End is moved so its ground meets the island (58 becomes 64)");
{ zoo.cmds.length = 0; zoo.getTopmostBlock = ({ x, z }) => ({ typeId: "minecraft:grass_block", location: { x, y: 80, z } }); for (const _ of T.seam(zoo, -240, -100)); const set = zoo.cmds.filter((c) => c.startsWith("setblock")).map((c) => c.split(" ").slice(1, 4).map(Number)); ok(set.filter((c) => c[0] === -225).every((c) => c[1] <= 65) && set.some((c) => c[1] > 74), "beside the island a hill slopes down to it"); }
T.terrainReset(); zoo.cmds.length = 0; world.setDynamicProperty("qol:zoo_land_0_-1", "1".repeat(256)); walk(400, -400); ok(zoo.cmds.filter((c) => c.startsWith("fill") && c.endsWith(" air")).length >= 48, "ground of an older version is cleared first"); world.setDynamicProperty("qol:zoo_land_0_-1", undefined);
T.terrainReset(); zoo.cmds.length = 0; walk(400, -400);
ok(zoo.cmds.filter((c) => c.startsWith("fill")).length > 100 && T.isDone(6, -7), "Mars is built by fills");
ok(zoo.cmds.at(-1) === "tickingarea remove qolzooland", "no ticking area is left behind");
T.terrainReset();
const pl = mkPlayer(zoo, {}, "h"); pl.addEffect = () => {}; let back; pl.teleport = (l) => (back = l);
pl.location = { x: 100, y: 65, z: 100 }; T.terrainTick(zoo, [pl], p); pl.location = { x: 3000, y: 65, z: 3000 }; T.terrainTick(zoo, [pl], p);
ok(back?.x === 100, "walking past what is made puts you back where there is ground");
system.__flush();
T.terrainReset(); world.setDynamicProperty("qol:zoo_land2_0_0", "1".repeat(256));
T.forget([{ x0: 128, x1: 255, z0: -32, z1: 31 }]);
ok(!T.isDone(2, 0) && !T.isDone(3, 0) && T.isDone(5, 5), "ground under an arm that shrank is made again");

// the Nether's brick rim (T35): just outside a new tile, only where nothing is made yet, under the island's floor
const rim = T.rim(-40, 40);
ok(rim.length === 4 && rim.every(([x0, y0, z0, x1, y1, z1]) => y1 < 0 && y0 === -64 && (x1 < -40 * T.SIZE || x0 >= -39 * T.SIZE || z1 < 40 * T.SIZE || z0 >= 41 * T.SIZE)), "a brick rim round a lone Nether tile");
