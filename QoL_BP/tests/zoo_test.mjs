// T25: the zoo shows every animal, item, block and food of the pack, boxed in glass; a stale zoo_data.js fails here.
import { readFileSync, readdirSync } from "node:fs";
import { __subs } from "@minecraft/server";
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

const p = Z.plan();
ok(p.boxes.length === ZOO.mobs.length, "one box per animal: " + p.boxes.length);
ok([-1, 1].every((s) => p.boxes.filter((b) => b.side === s).sort((a, b) => a.x0 - b.x0).every((b, i, l) => !i || b.x0 >= l[i - 1].x1)), "boxes do not overlap");
ok(p.maxX + 4 < 100 * 16 / 4, "fits in one ticking area (" + p.maxX + " long, " + Math.ceil((p.maxX + 5) / 16 + 1) * 4 + " chunks)");

const w = new World(); w.base = () => "minecraft:air"; w.id = "qol:zoo";
for (const _ of Z.build(w, p)) {}
let open = [];
for (const b of p.boxes) {
  const mz = Math.floor((b.z0 + b.z1) / 2), mx = Math.floor((b.x0 + b.x1) / 2);
  for (let y = Z.FLOOR + 1; y <= Z.FLOOR + b.high; y++) for (const [x, z] of [[b.x0, mz], [b.x1, mz], [mx, b.z0], [mx, b.z1]]) if (w.typeAt(x, y, z) !== "minecraft:glass") open.push(b.name);
  if (w.typeAt(mx, Z.FLOOR + b.high + 1, mz) !== "minecraft:glass") open.push(b.name + " roof");
  if (b.water && w.typeAt(mx, Z.FLOOR + 1, mz) !== "minecraft:water") open.push(b.name + " dry");
  if (!b.water && w.typeAt(mx, Z.FLOOR + 1, mz) !== "minecraft:air") open.push(b.name + " blocked");
}
ok(!open.length, "every box is closed, wet or dry as it should be " + [...new Set(open)]);
ok([...Array(p.hallEnd - 8).keys()].every((i) => w.typeAt(9 + i, Z.FLOOR + 1, 0) === "minecraft:air"), "the hall can be walked from the lobby to the yard");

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
const pl = mkPlayer("p", over, 10, 10); pl.addEffect = () => {};
pl.teleport = (l, o) => { pl.location = { ...l }; if (o?.dimension) pl.dimension = o.dimension; };
globalThis.__players = [pl];
Z.zooEnter(pl); system.__flush();
ok(pl.dimension === w && cmds.some((c) => c.startsWith("tickingarea add")), "Cheats > Zoo takes you in");
Z.zooLeave(pl);
ok(pl.dimension === over && pl.location.x === 10, "and back where you stood");
w.writes = 0; Z.zooEnter(pl, "yard"); system.__flush();
ok(w.writes < 40 && pl.location.x > p.hallEnd, "a second visit does not rebuild, and the yard is reachable");
Z.zooLeave(pl); Z.zooTick(200);
ok(cmds.at(-1) === "tickingarea remove qolzoo", "nobody inside: not kept loaded");
