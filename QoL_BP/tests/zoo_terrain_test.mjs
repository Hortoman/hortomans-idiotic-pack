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
const tops = T.marsFills(224, -144).map((b) => b[4]);
ok(Math.abs(Math.max(...tops) - L.FLOOR) < 25, "Mars ground is about level with the island: " + Math.max(...tops));

const dims = {}; const real = world.getDimension;
for (const id of ["qol:zoo", "overworld", "nether", "the_end"]) { const w = new World(); w.id = id; w.base = () => "minecraft:stone"; w.cmds = []; w.runCommand = (c) => w.cmds.push(c); w.getTopmostBlock = () => ({ location: { y: 70 } }); dims[id] = w; }
world.getDimension = (id) => dims[id] ?? real.call(world, id);
const copies = [], placed = [];
world.structureManager = { createFromWorld: (id, d, a, b) => copies.push({ d: d.id, a, b }), place: (id, d, at) => placed.push({ d: d.id, at }), delete: () => {} };
const zoo = dims["qol:zoo"];
const walk = (x, z) => {
  const pl = mkPlayer(zoo, {}, "w"); pl.location = { x, y: 65, z }; pl.onScreenDisplay = { setActionBar() {} }; pl.addEffect = () => {}; pl.moved = 0; pl.teleport = () => pl.moved++;
  T.terrainTick(zoo, [pl], p); system.__flush(); return pl;
};
for (const [x, z, src] of [[-400, -400, "overworld"], [-400, 400, "nether"], [400, 400, "the_end"]]) {
  T.terrainReset(); copies.length = placed.length = 0; walk(x, z);
  const q = Object.values(T.QUARTERS).find((v) => v.dim === src);
  ok(copies.length === 16 && placed.length === 16 && copies.every((c) => c.d === src) && placed.every((c) => c.d === "qol:zoo"), `${q.name}: a tile of 16 chunks is copied into the zoo`);
  ok(placed.every((c, i) => c.at.x === copies[i].a.x - q.dx && c.at.z === copies[i].a.z - q.dz && c.at.y >= -64 && c.at.y + copies[i].b.y - copies[i].a.y <= 319), `${q.name}: each chunk keeps its place`);
  ok(T.isDone(Math.floor(x / 64), Math.floor(z / 64)), `${q.name}: remembered as made`);
}
ok(world.getDynamicProperty("qol:zoo_over_dy") === -6, "the Overworld is moved so its ground meets the island (70 becomes 64)");
T.terrainReset(); zoo.cmds.length = 0; walk(400, -400);
ok(zoo.cmds.filter((c) => c.startsWith("fill")).length > 100 && T.isDone(6, -7), "Mars is built by fills");
ok(zoo.cmds.at(-1) === "tickingarea remove qolzooland", "no ticking area is left behind");
T.terrainReset();
const pl = mkPlayer(zoo, {}, "h"); pl.addEffect = () => {}; let back; pl.teleport = (l) => (back = l);
pl.location = { x: 100, y: 65, z: 100 }; T.terrainTick(zoo, [pl], p); pl.location = { x: 3000, y: 65, z: 3000 }; T.terrainTick(zoo, [pl], p);
ok(back?.x === 100, "walking past what is made puts you back where there is ground");
system.__flush();
T.terrainReset(); world.setDynamicProperty("qol:zoo_land_0_0", "1".repeat(256));
T.forget([{ x0: 128, x1: 255, z0: -32, z1: 31 }]);
ok(!T.isDone(2, 0) && !T.isDone(3, 0) && T.isDone(5, 5), "ground under an arm that shrank is made again");

// the Nether's brick rim (T35): just outside a new tile, only where nothing is made yet, under the island's floor
const rim = T.rim(-40, 40);
ok(rim.length === 4 && rim.every(([x0, y0, z0, x1, y1, z1]) => y1 < L.FLOOR && y0 > 0 && (x1 < -40 * T.SIZE || x0 >= -39 * T.SIZE || z1 < 40 * T.SIZE || z0 >= 41 * T.SIZE)), "a brick rim round a lone Nether tile");
