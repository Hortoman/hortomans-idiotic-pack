// T25: the zoo shows every animal, item, block and food of the pack, boxed in glass; a stale zoo_data.js fails here.
import { readFileSync, readdirSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const { ZOO } = await import("./scripts/zoo_data.js");
const Z = await import("./scripts/zoo.js");
const { MOUNTS } = await import("./scripts/mounts.js");
const BP = process.env.QOL_BP;
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const read = (d) => readdirSync(`${BP}/${d}`).map((f) => JSON.parse(readFileSync(`${BP}/${d}/${f}`, "utf8")));

const spawnable = read("entities").map((e) => e["minecraft:entity"].description).filter((d) => d.is_spawnable).map((d) => d.identifier);
const miss = (want, have) => want.filter((x) => !have.includes(x));
ok(!miss(spawnable, ZOO.mobs.map((m) => m.id)).length, "every animal is listed (else run make_zoo.py) " + miss(spawnable, ZOO.mobs.map((m) => m.id)));
const items = read("items").map((i) => i["minecraft:item"].description.identifier).filter((i) => i !== "qol:chainsword_out");
ok(!miss(items, ZOO.items).length, "every item is listed " + miss(items, ZOO.items));
const blocks = read("blocks").map((i) => i["minecraft:block"].description.identifier).filter((i) => !/pouch_(wall|exit)/.test(i));
ok(!miss(blocks, ZOO.blocks).length, "every block is listed " + miss(blocks, ZOO.blocks));
const mountFood = Object.values(MOUNTS).flatMap((m) => [...m.food]);
ok(!miss(mountFood, ZOO.foods).length, "every taming food of a mount is in the chests " + miss(mountFood, ZOO.foods));

const p = Z.plan(), F = Z.FLOOR, ops = Z.design(p);
ok(p.boxes.length === ZOO.mobs.length, "one box per animal: " + p.boxes.length);
ok(!ZOO.mobs.some((m) => /probe/.test(m.id)), "the old ant test models are gone");
ok([-1, 1].every((s) => p.boxes.filter((b) => b.side === s).sort((a, b) => a.x0 - b.x0).every((b, i, l) => !i || b.x0 >= l[i - 1].x1)), "boxes do not overlap");

const w = new World(); w.base = () => "minecraft:air"; w.id = "qol:zoo";
for (const [x0, y0, z0, x1, y1, z1, t] of ops) w.fill(x0, y0, z0, x1, y1, z1, "minecraft:" + t.split(" ")[0]);
const is = (x, y, z, t) => w.typeAt(x, y, z) === "minecraft:" + t;
let open = [];
for (const b of p.boxes) {
  const mz = Math.floor((b.z0 + b.z1) / 2), mx = Math.floor((b.x0 + b.x1) / 2);
  for (let y = F + 1; y <= F + b.high; y++) for (const [x, z] of [[b.x0, mz], [b.x1, mz], [mx, b.z0], [mx, b.z1]]) if (!is(x, y, z, "glass")) open.push(b.name);
  if (!is(mx, F + b.high + 1, mz, "glass")) open.push(b.name + " roof");
  if (!is(mx, F + 1, mz, b.water ? "water" : "air")) open.push(b.name + (b.water ? " dry" : " blocked"));
}
ok(!open.length, "every box is closed, wet or dry as it should be " + [...new Set(open)]);
ok([...Array(p.hallEnd - 8).keys()].every((i) => is(9 + i, F + 1, 0, "air")), "the hall can be walked");
ok(ops.every(([x0, y0, z0, x1, y1, z1]) => x0 <= x1 && y0 <= y1 && z0 <= z1 && x0 >= -32 && x1 <= p.maxX && z0 >= -96 && z1 <= 95 && y0 >= 0 && y1 < 128), "everything stays on the island and inside the dimension");
ok(p.boxes.every((b) => { for (let y = F + b.high + 2; y <= F + 19; y++) if (is(b.x0 + 2, y, b.z0 + 2, "glass") || is(b.x0 + 2, y, b.z0 + 2, "quartz_block")) return true; return false; }), "the dome covers every box");
ok([-1, 1].every((s) => [...Array(30).keys()].slice(1).every((i) => is(4, F + 1, s * i, "air"))), "from the lobby you can walk out on both sides");
ok([...Array(p.yard.x - p.hallEnd).keys()].every((i) => is(p.hallEnd + 1 + i, F + 1, 0, "air")), "and out of the far end to the grounds");
ok(is(70, F - 8, 50, "water") && is(70, F, 50, "water"), "the pond is large and deep");
ok(is(31, F, -96, "water") && is(75, F, 95, "water") && is(-32, F, 41, "water") && is(p.maxX, F, -45, "water"), "water runs off all four edges");
ok(is(100, F + 24, -80, "grass_block") && is(100, F + 20, -74, "stone") && is(112, F + 24, -80, "water"), "cliffs with a waterfall");
ok(is(150, F, 33, "brown_terracotta") && is(150, F, 58, "grass_block") && is(150, F + 1, 83, "hay_block") && is(151, F, 83, "brown_terracotta"), "the track is a loop with hurdles");
const cmds1 = ops.flatMap(Z.commands), vol = (c) => { const n = c.split(" ").slice(1, 7).map(Number); return (n[3] - n[0] + 1) * (n[4] - n[1] + 1) * (n[5] - n[2] + 1); };
ok(cmds1.every((c) => vol(c) <= 32768) && cmds1.reduce((a, c) => a + vol(c), 0) === ops.reduce((a, [x0, y0, z0, x1, y1, z1]) => a + (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1), 0), `fills are cut to the game's limit (${cmds1.length} commands)`);
const chunks = ([a, b]) => (Math.floor(b / 16) - Math.floor(a / 16) + 1) * (Math.floor(99 / 16) - Math.floor(-100 / 16) + 1);
ok(Z.strips(p.maxX).length <= 5 && Z.strips(p.maxX).every((s) => chunks(s) <= 100), "ticking areas within the game's limits");

const chests = new Map(), get = w.getBlock.bind(w);
w.getBlock = (l) => { const b = get(l); if (b) { const k = `${l.x},${l.z}`; const inv = chests.get(k) ?? []; b.getComponent = () => (chests.set(k, inv), { container: { setItem: (i, it) => { inv[i] = it.typeId; }, clearAll: () => { inv.length = 0; } } }); } return b; };
Z.stock(w); Z.stock(w);
const inChests = [...chests.values()].flat();
ok(!miss(Object.values(Z.supplies()).flat(), inChests).length, `everything is in the ${chests.size} chests`);

Z.populate(w, p); system.__flush();
ok(w.ents.length === ZOO.mobs.length && w.ents.every((e) => e.nameTag), "every animal spawned and named");
ok(!Z.report(mkPlayer("r", w, 1, 1), w, p).length, "nothing reported empty when all are there");
ok(["qol:mosasaur", "qol:elasmosaur", "qol:anomalocaris", "qol:jaekelopterus"].every((i) => ZOO.mobs.find((m) => m.id === i).water), "the swimmers get water boxes");
w.ents[0].remove(); ok(Z.report(mkPlayer("r2", w, 1, 1), w, p).length === 1, "an empty box is reported"); Z.populate(w, p);
ok(w.ents.length === ZOO.mobs.length, "a missing one is replaced, the rest are not doubled");

// the whole way in and out
const over = new World(), dims = { "qol:zoo": w, overworld: over };
world.getDimension = (id) => dims[id.replace("minecraft:", "")];
const cmds = []; w.runCommand = (c) => cmds.push(c);
const built = () => cmds.filter((c) => c.startsWith("fill")).length;
const pl = mkPlayer("p", over, 10, 10); pl.addEffect = () => {};
pl.teleport = (l, o) => { pl.location = { ...l }; if (o?.dimension) pl.dimension = o.dimension; };
globalThis.__players = [pl];
Z.zooEnter(pl); system.__flush();
ok(pl.dimension === w && cmds.some((c) => c.startsWith("tickingarea add")), "Cheats > Zoo takes you in");
Z.zooLeave(pl);
ok(pl.dimension === over && pl.location.x === 10, "and back where you stood");
const before = built(); w.writes = 0; Z.zooEnter(pl, "yard"); system.__flush();
ok(before > 100 && built() === before && pl.location.x > p.hallEnd, "a second visit does not rebuild, and the grounds are reachable");
Z.zooLeave(pl); Z.zooTick(200);
ok(cmds.at(-1) === "tickingarea remove qolzoo" && !cmds.slice(-7).some((c) => c.startsWith("tickingarea add")), "nobody inside: not kept loaded");
