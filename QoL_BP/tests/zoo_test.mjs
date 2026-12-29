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

const L = await import("./scripts/zoo_land.js");
const F = Z.FLOOR, key = (x, y, z) => `${x},${y},${z}`;
const many = (n) => ({ ...ZOO, mobs: Array.from({ length: n }, (_, i) => ({ ...ZOO.mobs[i % ZOO.mobs.length], id: "qol:x" + i, name: "x" + i })) });
const overlap = (a, b) => a.x0 < b.x1 && b.x0 < a.x1 && a.z0 < b.z1 && b.z0 < a.z1;       // shared walls are fine
const clear = (ops) => ops.every(([x0, , z0, x1, , z1]) => [x0 > 0 ? x0 : -x1, z0 > 0 ? z0 : -z1].every((d) => d > L.CORRIDOR));

ok(!ZOO.mobs.some((m) => /probe/.test(m.id)), "the old ant test models are gone");
ok(clear(L.grounds()), "no amenity is in a corridor any wing could ever use");
for (const [name, p] of [["today", Z.plan()], ["four wings", Z.plan(ZOO, ["east", "west", "north", "south"])], ["ten times the animals, four wings", Z.plan(many(420), ["east", "west", "north", "south"])], ["ten times, one wing", Z.plan(many(420))]]) {
  const ops = Z.design(p);
  ok(p.boxes.every((a, i) => p.boxes.every((b, j) => i === j || !overlap(a, b))), `${name}: boxes do not overlap (${p.boxes.length})`);
  ok(p.boxes.every((b) => (b.wing === "east" || b.wing === "west" ? Math.max(Math.abs(b.z0), Math.abs(b.z1)) : Math.max(Math.abs(b.x0), Math.abs(b.x1))) < L.CORRIDOR), `${name}: every box stays in its corridor`);
  const lands = L.land(p);
  ok(ops.every(([x0, y0, z0, x1, y1, z1]) => x0 <= x1 && y0 <= y1 && z0 <= z1 && y0 >= 0 && y1 < 128 && lands.some((r) => x1 >= r.x0 && x0 <= r.x1 && z1 >= r.z0 && z0 <= r.z1)), `${name}: every fill is on the island and inside the dimension`);
  const ts = Z.tiles(lands), total = ops.reduce((n, [x0, y0, z0, x1, y1, z1]) => n + (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1), 0);
  const cut = ops.reduce((n, op) => n + ts.reduce((m, t) => { const c = Z.clip(op, t); return m + (c ? (c[3] - c[0] + 1) * (c[4] - c[1] + 1) * (c[5] - c[2] + 1) : 0); }, 0), 0);
  ok(cut === total, `${name}: built in ${ts.length} tiles, nothing lost between them`);
}

const p = Z.plan(), ops = Z.design(p);
ok(p.boxes.length === Z.exhibits().length, "one box per animal and size: " + p.boxes.length + " / " + Object.values(p.ends));
const wingsOf = (list) => [...new Set(list.map((b) => b.wing))], hall = (h) => wingsOf(p.boxes.filter((b) => b.hall === h)).sort().join();
ok(hall("large") === "east" && hall("medium") === "north,south" && hall("small") === "west", "one wing for the large, two for the medium, one for the small");
const split = (key) => [...Map.groupBy(p.boxes, key)].filter(([, l]) => wingsOf(l).length > 1 || l.some((b) => Math.abs(p.boxes.indexOf(b) - p.boxes.indexOf(l[0])) >= l.length)).map(([k]) => k);
ok(!split((b) => b.id).length, "all the ages of an animal stand together " + split((b) => b.id));
ok(!split((b) => b.hall + " " + b.family).length, "a family is never split " + split((b) => b.hall + " " + b.family));
ok(p.boxes.filter((b) => b.hall === "basement").every((b) => p.boxes.every((o) => o.hall === "basement" || o.wing !== b.wing || o.u0 <= b.u0)), "the ones waiting for the basement come last in their wing");
const lone = L.plan({ mobs: [{ ...ZOO.mobs[0], hall: undefined, family: undefined, place: undefined }] });
ok(lone.boxes.length === 1, "an animal without a row in the roster still gets a box");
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
const walk = (dx, dz, n) => [...Array(n).keys()].every((i) => ["air"].some((t) => is(i * dx, F + 1, i * dz, t)));
ok([["east", 1, 0], ["west", -1, 0], ["south", 0, 1], ["north", 0, -1]].every(([n, x, z]) => walk(x, z, p.ends[n] + L.DOME.cap - 1)), "from spawn you can walk all four wings and out of their far ends");
ok([[1, 1], [1, -1], [-1, 1], [-1, -1]].every(([x, z]) => walk(x, z, 29)), "and diagonally to all four corners");
ok(L.CHESTS.every((c) => is(c.x, c.y, c.z, "air") || w.typeAt(c.x, c.y, c.z) === "minecraft:air"), "the chest places are free: " + L.CHESTS.length);
ok(["crafting_table", "furnace", "anvil", "enchanting_table", "ender_chest"].every((t) => ops.some((o) => o[6] === t && Math.abs(o[0]) <= 11 && Math.abs(o[2]) <= 11)), "utilities stand round the spawn");
ok(is(-77, F - 8, 66, "water"), "the pond is large and deep");
ok(is(37, F, -128, "water") && is(-77, F, 127, "water") && is(127, F, -73, "water") && is(-128, F, -60, "water"), "water runs off all four edges");

const cmds1 = ops.flatMap(Z.commands), vol = (c) => { const n = c.split(" ").slice(1, 7).map(Number); return (n[3] - n[0] + 1) * (n[4] - n[1] + 1) * (n[5] - n[2] + 1); };
ok(cmds1.every((c) => vol(c) <= 32768), `fills are cut to the game's limit (${cmds1.length} commands)`);

const chests = new Map(), get = w.getBlock.bind(w);
w.getBlock = (l) => { const b = get(l); if (b) { const k = `${l.x},${l.y},${l.z}`; const inv = chests.get(k) ?? []; b.getComponent = () => (chests.set(k, inv), { container: { setItem: (i, it) => { inv[i] = it.typeId; }, clearAll: () => { inv.length = 0; } } }); } return b; };
Z.stock(w); Z.stock(w);
const inChests = [...chests.values()].flat();
ok(!miss(Object.values(Z.supplies()).flat(), inChests).length, `everything is in the ${chests.size} chests`);

Z.populate(w, p); system.__flush();
ok(w.ents.length === Z.exhibits().length && w.ents.every((e) => e.nameTag), "every size of every animal spawned and named: " + Z.exhibits().length);
ok(w.ents.filter((e) => e.typeId === "qol:trilobite").length === 2 && w.ents.some((e) => e.nameTag === "Trilobite (young)"), "the trilobite is shown young and grown");
ok(!Z.report(mkPlayer("r", w, 1, 1), w, p).length, "nothing reported empty when all are there");
ok(["qol:mosasaur", "qol:elasmosaur", "qol:anomalocaris", "qol:jaekelopterus"].every((i) => ZOO.mobs.find((m) => m.id === i).water), "the swimmers get water boxes");
w.ents[0].remove(); ok(Z.report(mkPlayer("r2", w, 1, 1), w, p).length === 1, "an empty box is reported"); Z.populate(w, p);
ok(w.ents.length === Z.exhibits().length, "a missing one is replaced, the rest are not doubled");

// the whole way in and out
const over = new World(), dims = { "qol:zoo": w, overworld: over };
world.getDimension = (id) => dims[id.replace("minecraft:", "")];
const cmds = []; w.runCommand = (c) => cmds.push(c);
const built = () => cmds.filter((c) => c.startsWith("fill")).length;
const pl = mkPlayer("p", over, 10, 10); pl.addEffect = () => {};
pl.teleport = (l, o) => { pl.location = { ...l }; if (o?.dimension) pl.dimension = o.dimension; };
globalThis.__players = [pl];
pl.onScreenDisplay = { setActionBar() {} };
Z.zooEnter(pl); system.__flush();
ok(pl.dimension === w && cmds.some((c) => c.startsWith("tickingarea add")), "Cheats > Zoo takes you in");
Z.zooLeave(pl);
ok(pl.dimension === over && pl.location.x === 10, "and back where you stood");
const before = built(); w.writes = 0; Z.zooEnter(pl, "yard"); system.__flush();
ok(before > 100 && built() === before && pl.location.x > 20 && pl.location.z > 20, "a second visit does not rebuild, and the grounds are reachable");
Z.zooLeave(pl); Z.zooTick(200);
ok(cmds.slice(-7).every((c) => c.startsWith("tickingarea remove qolzoo")), "nobody inside: not kept loaded");
const full = new Set(L.CHESTS.map((c) => `${c.x},${c.y},${c.z}`));
ok(full.size === 32 && Object.values(Z.supplies(many(420))).reduce((n, ids) => n + Math.ceil(ids.length / 27), 0) <= full.size, "there are chests enough for ten times the animals");

for (const n of [200, 600, 2000]) {
  const g = Z.plan(many(n)), lands = L.land(g), ops = Z.design(g);
  const chunked = lands.slice(1).every((r) => [r.x0, r.z0, r.x1 + 1, r.z1 + 1].every((v) => v % 16 === 0));
  ok(lands.length === 5 && chunked && ops.every(([x0, , z0, x1, , z1]) => lands.some((r) => x1 >= r.x0 && x0 <= r.x1 && z1 >= r.z0 && z0 <= r.z1)), `${n} animals: all four arms grow past the island, on whole chunks (longest ${Math.max(...Object.values(g.ends))})`);
}
