// Nature (qol:zoo): every animal, item, block and food of the pack is on the lists (a stale zoo_data.js fails here), the plaza, the living animals under it, and the way in and out. The museum: museum_test.mjs. The land: island_test.mjs.
import { readFileSync, readdirSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const { ZOO } = await import("./scripts/zoo_data.js");
const Z = await import("./scripts/zoo.js");
const { MOUNTS } = await import("./scripts/mounts.js");
const BP = process.env.QOL_BP;
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const read = (d) => readdirSync(`${BP}/${d}`).map((f) => JSON.parse(readFileSync(`${BP}/${d}/${f}`, "utf8")));

const spawnable = read("entities").map((e) => e["minecraft:entity"].description).filter((d) => d.is_spawnable && !["qol:hydra", "qol:black_phoenix"].includes(d.identifier)).map((d) => d.identifier);
const miss = (want, have) => want.filter((x) => !have.includes(x));
ok(!miss(spawnable, ZOO.mobs.map((m) => m.id)).length, "every animal is listed (else run make_zoo.py) " + miss(spawnable, ZOO.mobs.map((m) => m.id)));
const items = read("items").map((i) => i["minecraft:item"].description.identifier).filter((i) => i !== "qol:chainsword_out" && !i.startsWith("qol:fixed_"));
ok(!miss(items, ZOO.items).length, "every item is listed " + miss(items, ZOO.items));
const blocks = read("blocks").map((i) => i["minecraft:block"].description.identifier).filter((i) => !/pouch_(wall|exit)|lab_bush|floor_sign|floor_carcass/.test(i));
ok(!miss(blocks, ZOO.blocks).length, "every block is listed " + miss(blocks, ZOO.blocks));
const mountFood = Object.values(MOUNTS).flatMap((m) => [...m.food]);
ok(!miss(mountFood, ZOO.foods).length, "every taming food of a mount is in the chests " + miss(mountFood, ZOO.foods));

const L = await import("./scripts/zoo_land.js");
const F = Z.FLOOR, key = (x, y, z) => `${x},${y},${z}`;
const overlap = (a, b) => a.x0 < b.x1 && b.x0 < a.x1 && a.z0 < b.z1 && b.z0 < a.z1;       // shared walls are fine

ok(!ZOO.mobs.some((m) => /probe/.test(m.id)), "the old ant test models are gone");
const M = await import("./scripts/zoo_museum.js"), p = Z.plan(), ops = Z.design(p);
{ const lands = L.land(p), ts = Z.tiles(lands), size = ([x0, y0, z0, x1, y1, z1]) => (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1);
  const out = ops.filter(([x0, y0, z0, x1, y1, z1]) => !(x0 <= x1 && y0 <= y1 && z0 <= z1 && y0 >= -64 && y1 < 128 && lands.some((r) => x1 >= r.x0 && x0 <= r.x1 && z1 >= r.z0 && z0 <= r.z1))); ok(!out.length, `every fill is on the island and inside the dimension ${out.slice(0, 4).join(" | ")}`);
  const total = ops.reduce((n, o) => n + size(o), 0), cut = ops.reduce((n, op) => n + ts.reduce((m, t) => { const c = Z.clip(op, t); return m + (c ? size(c) : 0); }, 0), 0); ok(cut === total, `built in ${ts.length} tiles, nothing lost between them`); }
ok(!p.rooms.length && p.boxes.length === p.safari.flatMap((r) => r.members).length && !ops.some((o) => /quartz_pillar|_glazed/.test(o[6])), `no room stands on Nature any more: ${p.boxes.length} living animals, ${ops.length} fills`);

const w = new World(); w.base = () => "minecraft:air"; w.id = "qol:zoo";
for (const [x0, y0, z0, x1, y1, z1, t] of ops) if (y1 >= 22) w.fill(x0, y0, z0, x1, y1, z1, "minecraft:" + t.split(" ")[0]);
const LIGHT = "minecraft:light_block_15";                                       // a light block is walked, seen and swum through like air
const is = (x, y, z, t) => { const at = w.typeAt(x, y, z); return at === "minecraft:" + t || (t === "air" && at === LIGHT); };
{ const blocked = p.boxes.filter((b) => !is(Math.floor(b.spot.x), b.y, Math.floor(b.spot.z), b.water ? "water" : "air")).map((b) => b.name); ok(!blocked.length, "everyone stands free, swimmers in water " + blocked); }

// the safari: fixed slots, the herds indoors, on foot from the hub, nothing that falls with air under it
const S = await import("./scripts/zoo_safari.js");
ok([...Array(24).keys()].every((n) => [...Array(n).keys()].every((m) => S.slot(n).level !== S.slot(m).level || !overlap({ ...S.slot(n), x1: S.slot(n).x1 + 1, z1: S.slot(n).z1 + 1 }, { ...S.slot(m), x1: S.slot(m).x1 + 1, z1: S.slot(m).z1 + 1 }))), "24 safari slots, none on another");
const outback = p.safari[0];
ok(p.safari.length === 8 && outback.members.length === 32 && outback.members.some((m) => m.id === "qol:worker_ant") && p.safari.slice(1).every((r) => !r.members.length), "only the Outback lives, ants included; the other rooms keep their scenery and wait");
const kept = [], todo = [[Math.floor(outback.members[0].spot.x), outback.members[0].y, Math.floor(outback.members[0].spot.z)]], went = new Set();
while (todo.length && went.size < 80000) {
  const [x, y, z] = todo.pop(), k = key(x, y, z);
  const overGate = x === outback.x0 + 23 && y === outback.y + 2 && z === outback.front;   // a gate is 1.5 high: no jumping it
  if (went.has(k) || overGate || !(is(x, y, z, "air") || is(x, y, z, "light_block_15") || is(x, y, z, "water"))) continue;
  went.add(k);
  if (x < outback.x0 || x > outback.end.x1 || z < outback.z0 || z > outback.end.z1) kept.push(k);
  todo.push([x + 1, y, z], [x - 1, y, z], [x, y + 1, z], [x, y - 1, z], [x, y, z + 1], [x, y, z - 1]);
}
ok(!kept.length && went.size < 80000, "the outback is shut but for its closed gate " + went.size);
// the drawn rooms: closed but for the gate, everyone free and on the ground, room to walk
for (const r of p.safari.filter((q) => q.members.length && q.key !== "outback")) {
  const gate = (x, y, z) => x === r.x0 + 23 && z === r.front, wet = r.key === "sea", stuck = [], out = [], seen = new Set(), go = r.members.map((m) => [Math.floor(m.spot.x), m.y, Math.floor(m.spot.z)]);
  const soft = (x, y, z) => { const t = w.typeAt(x, y, z).replace("minecraft:", ""); return /^(air|light_block_15|water|fern|large_fern|short_grass|deadbush|kelp|seagrass|oxeye_daisy|brown_mushroom|fence_gate)$/.test(t); };
  for (const m of r.members) { const x = Math.floor(m.spot.x), z = Math.floor(m.spot.z); for (let y = m.y; y < m.y + 2; y++) if (!is(x, y, z, wet ? "water" : "air")) stuck.push(`${m.id} ${w.typeAt(x, y, z)}`); if (!wet && soft(x, m.y - 1, z) && !is(x, m.y - 1, z, "water")) stuck.push(m.id + " hangs"); }
  ok(!stuck.length, `${r.key}: its ${r.members.length} animals start free and on the ground ` + stuck.slice(0, 5));
  while (go.length) { const [x, y, z] = go.pop(), k = key(x, y, z); if (seen.has(k) || !soft(x, y, z)) continue; seen.add(k); if (gate(x, y, z)) continue; if (x < r.x0 || x > r.end.x1 || z < r.z0 || z > r.end.z1 || y > r.y + 20) { out.push(k); if (out.length > 3) break; continue; } go.push([x + 1, y, z], [x - 1, y, z], [x, y + 1, z], [x, y - 1, z], [x, y, z + 1], [x, y, z - 1]); }
  ok(!out.length, `${r.key}: shut but for its gate ` + out);
  let run = 0, at = ""; for (let x = r.x0; x <= r.end.x1; x++) for (let z = r.z0; z <= r.end.z1; z++) for (let y = r.y; y <= r.y + 19; y++) if (is(x, y, z, "water")) for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, -1, 0]]) if (is(x + a, y + b, z + c, "air")) { run++; at = key(x + a, y + b, z + c); } ok(!run, `${r.key}: its water stays where it is ` + run + " " + at);
  const feet = new Set(), way = [[r.x0 + 23, r.y + 1, r.front]]; while (way.length) { const [x, y, z] = way.pop(), k = key(x, y, z); if (feet.has(k) || !soft(x, y, z) || !soft(x, y + 1, z) || soft(x, y - 1, z) || z === r.front - r.into || is(x, y + 1, z, "water")) continue; feet.add(k); for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const d of [1, 0, -1, -2]) way.push([x + a, y + d, z + c]); }
  const cols = new Set([...feet].map((k) => k.split(",").filter((_, i) => i !== 1).join())).size; ok(cols > (wet ? 150 : 1000), `${r.key}: ${cols} of 2304 places are reached on foot from the gate`);
}
const hole = (x, y, z) => is(x, y, z, "air") || is(x, y, z, "fence_gate") || is(x, y, z, "light_block_15") || is(x, y, z, "wall_sign");
const walked = new Set(), line = [[0, F + 1, 0]];
while (line.length && walked.size < 600000) {
  const [x, y, z] = line.pop(), k = key(x, y, z);
  const under = w.typeAt(x, y - 1, z).replace("minecraft:", "");
  if (walked.has(k) || Math.abs(x) > 127 || Math.abs(z) > 127 || y < 20 || y > F + 6 || !hole(x, y, z) || !hole(x, y + 1, z) || ["air", "light_block_15", "water"].includes(under) || under.endsWith("_fence")) continue;
  walked.add(k);
  for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const d of [-1, 0, 1]) line.push([x + a, y + d, z + c]);
}
const shutOut = p.safari.filter((r) => !walked.has(key(r.x0 + 23, r.y + 1, r.front + r.into * 3))).map((r) => r.n);
ok(!shutOut.length, "every safari room can be walked into from the plaza " + shutOut);
// light by the game's own rule, one less for each block (two in water), so that nobody stands in the dark even at night
{
  const X0 = -210, Z0 = -210, W = 420, Y0 = F - 45, H = 85, at = (x, y, z) => ((y - Y0) * W + (z - Z0)) * W + (x - X0);
  const inside = (x, y, z) => x >= X0 && x < X0 + W && z >= Z0 && z < Z0 + W && y >= Y0 && y < Y0 + H;
  const drop = new Uint8Array(W * W * H).fill(1), level = new Uint8Array(W * W * H), lamps = new Set();
  const LAMP = /^(sea_lantern|light_block_15|lantern|shroomlight|pearlescent_froglight)$/, CLEAR = /^(air|light_block_15|glass|iron_bars|iron_chain|barrier|wall_sign|stone_button|fence_gate|lantern|ladder|deadbush)$|stained_glass$|_fence$|_wall$|_stairs$|_slab$/;
  for (const [x0, y0, z0, x1, y1, z1, t] of ops) {
    const name = t.split(" ")[0], cost = name === "water" || /_leaves/.test(name) ? 2 : CLEAR.test(name) ? 1 : LAMP.test(name) ? 1 : 15, lamp = LAMP.test(name);
    for (let y = Math.max(y0, Y0); y <= Math.min(y1, Y0 + H - 1); y++) for (let z = Math.max(z0, Z0); z <= Math.min(z1, Z0 + W - 1); z++) for (let x = Math.max(x0, X0); x <= Math.min(x1, X0 + W - 1); x++) {
      const i = at(x, y, z); drop[i] = cost; if (lamp) lamps.add(i); else lamps.delete(i);
    }
  }
  let front = [...lamps]; for (const i of front) level[i] = 15;
  const STEP = [1, -1, W, -W, W * W, -W * W];
  while (front.length) {
    const next = [];
    for (const i of front) for (const d of STEP) { const j = i + d; if (j < 0 || j >= level.length) continue; const v = level[i] - drop[j]; if (v > level[j]) { level[j] = v; next.push(j); } }
    front = next;
  }
  const lit = (x, y, z) => (inside(x, y, z) ? level[at(x, y, z)] : 0), dark = [];
  let least = 15;
  for (const b of p.boxes.filter((q) => !/_sea_/.test(q.tag))) { const v = lit(Math.floor(b.spot.x), Math.floor(b.y), Math.floor(b.spot.z)); least = Math.min(least, v); if (v < 8) dark.push(`${b.name} ${v}`); }
  for (const e of p.plates) { const v = lit(e.sign.x, e.sign.y, e.sign.z); if (v < 8) dark.push(`sign of ${e.title} ${v}`); }
  { const r = p.safari.find((q) => q.key === "sea"), at = []; for (let x = r.x0 + 1; x < r.end.x1; x += 2) for (let z = r.z0 + 1; z < r.end.z1; z += 2) for (let y = r.y + 7; y < r.y + 16; y += 3) at.push(lit(x, y, z)); const m = at.reduce((q, v) => q + v, 0) / at.length; ok(m > 3, "the old sea is lit all through: " + m.toFixed(1)); }
  ok(!dark.length, `nobody stands in the dark (least ${least} of 15), ${dark.length} dark: ${dark.slice(0, 6).join("; ")}`);
}
// only the animals near somebody exist
const lazy = new World(); lazy.base = () => "minecraft:stone"; lazy.id = "qol:zoo";
{ const o = p.safari[0], gate = { x: o.x0 + 23, y: o.y + 1, z: o.front + o.into * 2 }, here = () => lazy.ents.filter((e) => e.isValid !== false && e.alive !== false).length;
  Z.tend(lazy, p, [gate]); system.__flush(); ok(here() === p.boxes.length, `before the Outback its herds live (${here()})`); Z.tend(lazy, p, [{ x: 0.5, y: F + 1, z: -19 }]); system.__flush(); console.log(`     on the plaza ${here()} of them`); }
Z.tend(lazy, p, [{ x: 900, y: F, z: 900 }]); system.__flush();
ok(!lazy.ents.filter((e) => e.isValid !== false && e.alive !== false).length, "nobody near: no animals at all");
{ const put = (tags) => { const e = lazy.spawnEntity("qol:maip", { x: 40, y: F + 1, z: 9 }); for (const t of tags) e.addTag(t); return e; }, here = (e) => e.isValid !== false && lazy.ents.includes(e);
  const gone = [["qolzoo_maip"], ["qolzoo_look_termite_king", "qolzoo_calm"], ["qolzoo_safari_valley_maip_0"], ["qolzoo_still_east0a92_1"], ["qolzoo_lab"], ["qol_lab_wild"], ["qolzoo_race"], ["qolzoo_fight", "qol_arena_red"], ["qol_wave"], ["qolzoo_mural"]].map(put), stay = [["qolzoo_tame", "qolzoo_calm"], ["qolzoo_settler_3"], ["pet"], []].map(put);
  Z.tend(lazy, p, [{ x: 900, y: F, z: 900 }]); system.__flush(); ok(!gone.some(here), `what an older zoo left standing goes: ${gone.filter(here).map((e) => [...e.tags])}`); ok(stay.every(here), "settlers and everybody's own animals stay"); for (const e of stay) e.remove(); }
const walk = (dx, dz, n) => [...Array(n).keys()].every((i) => is(i * dx, F + 1, i * dz, "air"));
ok([[1, 0], [-1, 0], [0, 1], [0, -1]].every(([x, z]) => walk(x, z, L.AVENUE + 8)), "from spawn one walks off the plaza on all four sides"); ok([[1, 1], [1, -1], [-1, 1], [-1, -1]].every(([x, z]) => walk(x, z, L.PLAZA)), "and diagonally to its corners");
ok(is(-77, F - 8, 66, "water"), "the pond is large and deep");
ok(!is(37, F, -128, "water") && !is(-77, F, 127, "water") && !is(127, F, -73, "water") && !is(-128, F, -60, "water"), "no water reaches an edge");

const cmds1 = ops.flatMap(Z.commands), vol = (c) => { const n = c.split(" ").slice(1, 7).map(Number); return (n[3] - n[0] + 1) * (n[4] - n[1] + 1) * (n[5] - n[2] + 1); };
ok(cmds1.every((c) => vol(c) <= 32768), `fills are cut to the game's limit (${cmds1.length} commands)`);

const chests = new Map(), get = w.getBlock.bind(w);
w.getBlock = (l) => { const b = get(l); if (b) { const k = `${l.x},${l.y},${l.z}`; const inv = chests.get(k) ?? []; b.getComponent = () => (chests.set(k, inv), { container: { setItem: (i, it) => { inv[i] = it.typeId; }, clearAll: () => { inv.length = 0; } } }); } return b; };
Z.stock(w, M.CHESTS); Z.stock(w, M.CHESTS);
const inChests = [...chests.values()].flat();
ok(!miss(Object.values(Z.supplies()).flat(), inChests).length, `everything is in the ${chests.size} chests`);

Z.populate(w, p); system.__flush();
ok(w.ents.length === p.boxes.length && w.ents.every((e) => e.nameTag), "the herds of the safari, all spawned and named: " + w.ents.length);
ok(read("entities").every((e) => e.format_version !== "1.26.70" || !e["minecraft:entity"].components["minecraft:pushable"]), "no entity of format 1.26.70 has minecraft:pushable: the game would not load it");
ok(!Z.report(mkPlayer("r", w, 1, 1), w, p).length, "nothing reported empty when all are there");
ok(["qol:mosasaur", "qol:elasmosaur", "qol:anomalocaris", "qol:jaekelopterus"].every((i) => ZOO.mobs.find((m) => m.id === i).water), "the swimmers get water boxes");
w.ents[0].remove(); ok(Z.report(mkPlayer("r2", w, 1, 1), w, p).length === 1, "an empty box is reported"); Z.populate(w, p);
ok(w.ents.length === p.boxes.length, "a missing one is replaced, the rest are not doubled");

// the button under a sign
system.afterEvents ??= {};
const visitor = mkPlayer("v", w, 0, 0), halls = new World(), room = (n) => M.museumPlan().rooms.find((e) => e.shows.includes("qol:" + n)); halls.id = M.MUSEUM_DIM; halls.base = (x, y) => (y < 64 ? "minecraft:stone" : "minecraft:air"); visitor.dimension = halls;
ok(Z.tameAt(visitor, halls, room("look_diprotodon_adult").button), "the button answers"); system.__flush(); const tame1 = halls.ents.find((e) => /Diprotodon \(yours\)/.test(e.nameTag));
Z.tameAt(visitor, halls, room("look_echidna_adult").button); system.__flush();
ok(halls.ents.filter((e) => e.isValid !== false && /\(yours\)/.test(e.nameTag)).length === 1 && halls.ents.some((e) => e.isValid !== false && /Echidna \(yours\)/.test(e.nameTag)) && tame1 && !halls.ents.includes(tame1), "one tame at a time, the new press replaces the old");
ok(!Z.tameAt(visitor, halls, { x: 0, y: 0, z: 0 }), "any other button is ignored");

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
const full = new Set(M.CHESTS.map((c) => `${c.x},${c.y},${c.z}`));
ok(full.size === M.CHESTS.length && Object.values(Z.supplies()).reduce((n, ids) => n + Math.ceil(ids.length / 27), 0) * 2 <= full.size, `chests enough for twice as much: ${full.size}`);

