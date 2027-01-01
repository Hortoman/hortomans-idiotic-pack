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

const spawnable = read("entities").map((e) => e["minecraft:entity"].description).filter((d) => d.is_spawnable && d.identifier !== "qol:hydra").map((d) => d.identifier);
const miss = (want, have) => want.filter((x) => !have.includes(x));
ok(!miss(spawnable, ZOO.mobs.map((m) => m.id)).length, "every animal is listed (else run make_zoo.py) " + miss(spawnable, ZOO.mobs.map((m) => m.id)));
const items = read("items").map((i) => i["minecraft:item"].description.identifier).filter((i) => i !== "qol:chainsword_out");
ok(!miss(items, ZOO.items).length, "every item is listed " + miss(items, ZOO.items));
const blocks = read("blocks").map((i) => i["minecraft:block"].description.identifier).filter((i) => !/pouch_(wall|exit)|lab_bush|floor_sign|floor_carcass/.test(i));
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
  ok(p.exhibits.every((a, i) => p.exhibits.every((b, j) => i === j || a.floor !== b.floor || !overlap(a, b))), `${name}: boxes do not overlap (${p.exhibits.length})`);
  ok(p.exhibits.filter((b) => b.wing !== "basement").every((b) => (b.wing === "east" || b.wing === "west" ? Math.max(Math.abs(b.z0), Math.abs(b.z1)) : Math.max(Math.abs(b.x0), Math.abs(b.x1))) < L.CORRIDOR), `${name}: every box stays in its corridor`);
  const lands = L.land(p);
  ok(ops.every(([x0, y0, z0, x1, y1, z1]) => x0 <= x1 && y0 <= y1 && z0 <= z1 && y0 >= -64 && y1 < 128 && lands.some((r) => x1 >= r.x0 && x0 <= r.x1 && z1 >= r.z0 && z0 <= r.z1)), `${name}: every fill is on the island and inside the dimension`);
  const ts = Z.tiles(lands), total = ops.reduce((n, [x0, y0, z0, x1, y1, z1]) => n + (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1), 0);
  const cut = ops.reduce((n, op) => n + ts.reduce((m, t) => { const c = Z.clip(op, t); return m + (c ? (c[3] - c[0] + 1) * (c[4] - c[1] + 1) * (c[5] - c[2] + 1) : 0); }, 0), 0);
  ok(cut === total, `${name}: built in ${ts.length} tiles, nothing lost between them`);
}

const p = Z.plan(), ops = Z.design(p);
const arms = Object.values(p.ends);
const DI = await import("./scripts/zoo_dioramas.js"), ST = (await import("./scripts/zoo_stills.js")).STILLS;
ok(p.rooms.flatMap((e) => e.shows).length === Z.exhibits().length && p.rooms.filter((e) => !e.still).flatMap((e) => e.members).length + p.rooms.filter((e) => e.still).flatMap((e) => e.shows).length === Z.exhibits().length && arms.length === 4, "one place per animal and size: " + p.boxes.length + " in " + p.rooms.length + " rooms / " + arms);
const of = (n) => p.rooms.find((e) => e.shows.includes("qol:" + n));
ok(of("saurophaganax").wing === "east" && of("mosasaur").wing === "north" && of("hatzegopteryx").wing === "south" && of("look_diprotodon_adult").wing === "west" && of("mantis").house === "insects" && of("chupacabra").house === "gods" && of("idiot").house === "gods" && of("alien_cat").wing === "basement" && of("alien_cat") === of("alien_gun"), "meat-eaters east, sea north, feathers south, mammals west, Mars in the basement, bugs and monsters in their own houses");
const CAT = await import("./scripts/zoo_catalog.js"); ok(p.exhibits.every((e) => e.wing === "basement" || CAT.HALLS[e.wing][e.floor].includes(e.title)) && p.house.every((e) => CAT.HALLS.insects[e.level ? 1 : 0].includes(e.title)) && p.temple.every((e) => CAT.HALLS.gods[e.level ? 1 : 0].includes(e.title)), "every room is in the hall that the one list names (HALLS in zoo_catalog.js)");
ok(of("worker_ant") === of("ant_queen") && of("mantis") === of("mantis_male") && of("therizinosaurus").shows.length > 3 && of("look_therizinosaurus_canon") === of("therizinosaurus") && of("look_baryonyx_concept") === of("baryonyx"), "ants together, both mantes together, every size and design of a species in one exhibit");
for (const wing of p.wings) { const end = (floor, side) => Math.max(0, ...p.exhibits.filter((e) => e.wing === wing && e.floor === floor && e.side === side).map((e) => e.u1)); ok(end(0, 1) === p.ends[wing] && end(0, -1) === p.ends[wing], `${wing}: rooms to both sides as far as the hall goes, no blind wall on the ground floor`); ok(end(1, 1) > p.ends[wing] * 0.5 && end(1, -1) > p.ends[wing] * 0.5, `${wing}: and upstairs rooms on both sides past its middle`); }
const lone = L.plan({ mobs: [{ ...ZOO.mobs[0], id: "qol:nobody", name: "Nobody", hall: undefined, family: undefined, place: undefined }] });
ok(lone.exhibits.length === 1 && lone.boxes.length === 1 + lone.house.flatMap((r) => r.members).length, "an animal without a row in the roster still gets an exhibit");

const w = new World(); w.base = () => "minecraft:air"; w.id = "qol:zoo";
for (const [x0, y0, z0, x1, y1, z1, t] of ops) if (y1 >= 22) w.fill(x0, y0, z0, x1, y1, z1, "minecraft:" + t.split(" ")[0]);
const LIGHT = "minecraft:light_block_15";                                       // a light block is walked, seen and swum through like air
const is = (x, y, z, t) => { const at = w.typeAt(x, y, z); return at === "minecraft:" + t || (t === "air" && at === LIGHT); };
// the dioramas: the east wing, every pose and coat known, every age of the animal there, and it lives on in the safari
{ const D = p.rooms.filter((e) => e.still), living = new Set(p.safari.flatMap((r) => r.members.map((m) => m.id))), bad = [];
  ok(D.length === Object.keys(DI.DIORAMAS).length && p.rooms.every((e) => e.still), "every wing, the basement and both houses show dioramas: " + D.length);
  for (const e of D) { const S = DI.staged(DI.DIORAMAS[e.title]); for (const [mob, pose, age, coat, x, v] of S.cast) { const T = ST[mob]; if (!T || !T.poses.includes(pose) || coat >= T.coats || (age !== "adult" && !T.ages.includes(age)) || x < 0.8 || v < 0.3 || x > e.u1 - e.u0 - 1.8) bad.push(`${e.title}: ${mob} ${pose} ${age} ${coat}`); } for (const m of e.members) if (m.spot.x < e.x0 + 1 || m.spot.x > e.x1 || m.spot.z < e.z0 + 1 || m.spot.z > e.z1) bad.push(`${e.title}: ${m.id} stands outside`); const ages = ST[S.cast[0][0]].ages; if (ages.length && !ages.every((a) => S.cast.some((c) => c[2] === a))) bad.push(e.title + ": an age is missing"); }
  ok(!bad.length, "every figure has its pose, coat, age and place " + bad.slice(0, 5)); const lost = D.flatMap((e) => e.shows).filter((i) => !living.has(i) && !/look_/.test(i)); ok(lost.length > 0 && D.every((e) => e.members[0].alive && e.members[0].alive !== "qol:undefined"), "the button of each still gives a living one"); }
const shut = [], blocked = [], unsigned = [];
for (const b of p.boxes.filter((q) => !q.still)) {
  const x = Math.floor(b.spot.x), z = Math.floor(b.spot.z);
  if (!is(x, b.y, z, b.water ? "water" : "air")) blocked.push(b.name);
}
for (const e of p.exhibits) {
  if (!is(e.sign.x, e.sign.y, e.sign.z, "wall_sign") || !is(e.button.x, e.button.y, e.button.z, "stone_button")) unsigned.push(e.title);
  if (e.still) continue;                                       // a scene is open to the front; tests/scenes_test.mjs closes the rooms of the living
  // flood from an animal: it must never reach the hallway, the sky or another exhibit
  const m = e.members[0], seen = new Set(), todo = [[Math.floor(m.spot.x), Math.floor(m.y) + (e.still ? 2 : 0), Math.floor(m.spot.z)]];
  while (todo.length && seen.size < 20000) {
    const [x, y, z] = todo.pop(), k = key(x, y, z);
    if (seen.has(k) || !(is(x, y, z, "air") || is(x, y, z, "water"))) continue;
    seen.add(k);
    todo.push([x + 1, y, z], [x - 1, y, z], [x, y + 1, z], [x, y - 1, z], [x, y, z + 1], [x, y, z - 1]);
  }
  if (seen.size >= 20000 || [...seen].some((k) => { const [x, , z] = k.split(",").map(Number); return x < e.x0 || x > e.x1 || z < e.z0 || z > e.z1; })) shut.push(e.title);
}
ok(!blocked.length, "everyone stands free, swimmers in water " + blocked);
ok(!shut.length, "every exhibit with living animals is closed " + shut);
ok(!unsigned.length, "every exhibit has its sign and button " + unsigned);
ok([...Array(9).keys()].every((i) => is(14, F - i, 3 + i, "air") && is(14, F - i - 1, 3 + i, "smooth_quartz")), "stairs lead down to the basement");
// on foot from the spawn, one step up or down at a time, never onto a railing: every sign on both floors, and the gallery
const free = (x, y, z) => ["air", "wall_sign", "stone_button"].some((t) => is(x, y, z, t));
const floorUnder = (x, y, z) => { const t = w.typeAt(x, y - 1, z).replace("minecraft:", ""); return !["air", "light_block_15", "water", "iron_bars", "iron_chain", "deepslate_tile_wall", "lantern"].includes(t); };
const reached = new Set(), queue = [[0, F + 1, 0]];
while (queue.length && reached.size < 400000) {
  const [x, y, z] = queue.pop(), k = key(x, y, z);
  if (reached.has(k) || Math.abs(x) > 127 || Math.abs(z) > 127 || y < F - 9 || y > F + 20 || !free(x, y, z) || !free(x, y + 1, z) || !floorUnder(x, y, z)) continue;
  reached.add(k);
  for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const d of [-1, 0, 1]) queue.push([x + a, y + d, z + c]);
}
const beside = (s) => [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, c]) => [-1, -2, 0].some((d) => reached.has(key(s.x + a, s.y + d, s.z + c))));
const lost = p.exhibits.filter((e) => !beside(e.sign)).map((e) => e.title);
ok(!lost.length, "every sign can be walked to, upstairs too " + lost);
ok(p.exhibits.some((e) => e.floor === 1) && reached.has(key(13, L.UP + 1, 0)) && reached.has(key(-13, L.UP + 1, 0)), "the stairs reach the gallery round the hub");
for (const wing of p.wings) { const end = p.ends[wing], [dx, dz] = { east: [1, 0], west: [-1, 0], south: [0, 1], north: [0, -1] }[wing]; const u = end - 1; ok([4, -4].every((v) => reached.has(key(dx * u - dz * v, L.UP + 1, dz * u + dx * v))), wing + ": both walkways can be walked to their end"); }
const known = new Set(ops.map((o) => o[6].split(" ")[0]));
ok(L.ribShapes().some((r) => r.kind === "stair") && L.ribShapes().some((r) => r.kind === "slab") && [...known].every((t) => !/_slab_slab|_stairs_stairs|undefined/.test(t)), "the ribs are built of full blocks, slabs and stairs");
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
ok(!shutOut.length, "every safari room can be walked into from the hub " + shutOut);
const loose = [];
for (const e of p.exhibits.filter((x) => x.floor === 1)) for (let x = e.x0; x <= e.x1; x++) for (let z = e.z0; z <= e.z1; z++)
  if (["sand", "red_sand", "gravel"].some((t) => is(x, e.y, z, t)) && is(x, e.y - 1, z, "air")) loose.push(e.title);
ok(!loose.length, "nothing loose hangs upstairs " + [...new Set(loose)]);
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
  /* the gods lie outside this box of blocks: tests/gods_house_test.mjs */ for (const b of p.boxes.filter((q) => !/_sea_/.test(q.tag) && !p.temple.some((e) => e.members.includes(q)))) { const v = lit(Math.floor(b.spot.x), Math.floor(b.y) + (b.still ? 1 : 0), Math.floor(b.spot.z)); least = Math.min(least, v); if (v < (b.still && DI.DIORAMAS[p.exhibits.find((e) => e.members.includes(b))?.title]?.sea ? 5 : 8)) dark.push(`${b.name} ${v}`); }   // water swallows light: 5 is dim, not dark
  for (const e of p.exhibits.filter((x) => !x.water)) { const v = lit(e.sign.x, e.sign.y, e.sign.z); if (v < 8) dark.push(`sign of ${e.title} ${v}`); }
  for (let x = L.LAB.x0 + 3; x < L.LAB.x1 - 2; x += 2) for (let z = L.LAB.z0 + 3; z < L.LAB.z1 - 2; z += 2) { const v = lit(x, F + 1, z); if (v < 8) dark.push(`hall ${x},${z} ${v}`); }
  { const r = p.safari.find((q) => q.key === "sea"), at = []; for (let x = r.x0 + 1; x < r.end.x1; x += 2) for (let z = r.z0 + 1; z < r.end.z1; z += 2) for (let y = r.y + 7; y < r.y + 16; y += 3) at.push(lit(x, y, z)); const m = at.reduce((q, v) => q + v, 0) / at.length; ok(m > 3, "the old sea is lit all through: " + m.toFixed(1)); }
  ok(!dark.length, `nobody stands in the dark (least ${least} of 15), ${dark.length} dark: ${dark.slice(0, 6).join("; ")}`);
}
// only the animals near somebody exist
const lazy = new World(); lazy.base = () => "minecraft:stone"; lazy.id = "qol:zoo";
Z.tend(lazy, p, [{ x: 0.5, y: F + 1, z: 0.5 }]); system.__flush();
const some = lazy.ents.length;
ok(some < p.boxes.length, `standing in the middle only the near ones exist (${some} of ${p.boxes.length})`);
const far = { x: p.ends.west * -1 + 3, y: F + 1, z: 0 };
Z.tend(lazy, p, [far]); system.__flush();
const near = Z.nearBoxes(p, [far], Z.NEAR_OUT);
ok(lazy.ents.filter((e) => e.isValid !== false && e.alive !== false).length <= near.length, "walking to the end of a wing empties the ones left behind");
Z.tend(lazy, p, [{ x: 900, y: F, z: 900 }]); system.__flush();
ok(!lazy.ents.filter((e) => e.isValid !== false && e.alive !== false).length, "nobody near: no animals at all");
{ const put = (tags) => { const e = lazy.spawnEntity("qol:maip", { x: 40, y: F + 1, z: 9 }); for (const t of tags) e.addTag(t); return e; }, here = (e) => e.isValid !== false && lazy.ents.includes(e);
  const gone = [["qolzoo_maip"], ["qolzoo_look_termite_king", "qolzoo_calm"], ["qolzoo_safari_valley_maip_0"], ["qolzoo_still_east0a92_1"]].map(put), stay = [["qolzoo_race"], ["qolzoo_fight", "qol_arena_red"], ["qolzoo_lab"], ["qolzoo_mural"], ["qolzoo_tame", "qolzoo_calm"], ["qolzoo_settler_3"], ["pet"], []].map(put);
  Z.tend(lazy, p, [{ x: 900, y: F, z: 900 }]); system.__flush(); ok(!gone.some(here), `what an older zoo left standing goes: ${gone.filter(here).map((e) => [...e.tags])}`); ok(stay.every(here), "racers, fighters, the lab's, the map, settlers, and everybody's own animals stay"); for (const e of stay) e.remove(); }
const walk = (dx, dz, n) => [...Array(n).keys()].every((i) => ["air"].some((t) => is(i * dx, F + 1, i * dz, t)));
ok([["east", 1, 0], ["west", -1, 0], ["south", 0, 1], ["north", 0, -1]].every(([n, x, z]) => walk(x, z, p.ends[n] + L.DOME.cap - 1)), "from spawn you can walk all four wings and out of their far ends");
ok([[1, 1], [1, -1], [-1, 1], [-1, -1]].every(([x, z]) => walk(x, z, 29)), "and diagonally to all four corners");
ok(L.CHESTS.every((c) => is(c.x, c.y, c.z, "air") || w.typeAt(c.x, c.y, c.z) === "minecraft:air"), "the chest places are free: " + L.CHESTS.length);
ok(["crafting_table", "furnace", "anvil", "enchanting_table", "ender_chest"].every((t) => ops.some((o) => o[6] === t && Math.abs(o[0]) <= 11 && Math.abs(o[2]) <= 11)), "utilities stand round the spawn");
ok(is(-77, F - 8, 66, "water"), "the pond is large and deep");
ok(!is(37, F, -128, "water") && !is(-77, F, 127, "water") && !is(127, F, -73, "water") && !is(-128, F, -60, "water"), "no water reaches an edge");

const cmds1 = ops.flatMap(Z.commands), vol = (c) => { const n = c.split(" ").slice(1, 7).map(Number); return (n[3] - n[0] + 1) * (n[4] - n[1] + 1) * (n[5] - n[2] + 1); };
ok(cmds1.every((c) => vol(c) <= 32768), `fills are cut to the game's limit (${cmds1.length} commands)`);

const chests = new Map(), get = w.getBlock.bind(w);
w.getBlock = (l) => { const b = get(l); if (b) { const k = `${l.x},${l.y},${l.z}`; const inv = chests.get(k) ?? []; b.getComponent = () => (chests.set(k, inv), { container: { setItem: (i, it) => { inv[i] = it.typeId; }, clearAll: () => { inv.length = 0; } } }); } return b; };
Z.stock(w); Z.stock(w);
const inChests = [...chests.values()].flat();
ok(!miss(Object.values(Z.supplies()).flat(), inChests).length, `everything is in the ${chests.size} chests`);

Z.populate(w, p); system.__flush();
ok(w.ents.length === p.boxes.length && w.ents.every((e) => e.nameTag), "every size of every animal spawned and named, and the safari herds: " + w.ents.length);
ok(w.ents.filter((e) => e.typeId === "qol:still_trilobite").length >= 7 && DI.DIORAMAS.Trilobite.cast.some((c) => c[2] === "young"), "the trilobite is shown young and grown");
ok(read("entities").every((e) => e.format_version !== "1.26.70" || !e["minecraft:entity"].components["minecraft:pushable"]), "no entity of format 1.26.70 has minecraft:pushable: the game would not load it");
ok(!Z.report(mkPlayer("r", w, 1, 1), w, p).length, "nothing reported empty when all are there");
ok(["qol:mosasaur", "qol:elasmosaur", "qol:anomalocaris", "qol:jaekelopterus"].every((i) => ZOO.mobs.find((m) => m.id === i).water), "the swimmers get water boxes");
w.ents[0].remove(); ok(Z.report(mkPlayer("r2", w, 1, 1), w, p).length === 1, "an empty box is reported"); Z.populate(w, p);
ok(w.ents.length === p.boxes.length, "a missing one is replaced, the rest are not doubled");

// the button under a sign
system.afterEvents ??= {};
const visitor = mkPlayer("v", w, 0, 0); const shown = of("therizinosaurus");
const before2 = w.ents.length;
ok(Z.tameAt(visitor, w, shown.button), "the button answers"); system.__flush();
Z.tameAt(visitor, w, of("kangaroo").button); system.__flush();
ok(w.ents.length === before2 + 1 && w.ents.some((e) => e.nameTag === "Kangaroo (yours)") && !w.ents.some((e) => e.nameTag === "Therizinosaurus (yours)"), "one tame at a time, the new press replaces the old");
ok(!Z.tameAt(visitor, w, { x: 0, y: 0, z: 0 }), "any other button is ignored");
w.ents.find((e) => e.nameTag === "Kangaroo (yours)").remove();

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

for (const n of [420, 600, 2000]) {
  const g = Z.plan(many(n)), lands = L.land(g), ops = Z.design(g);
  const chunked = lands.slice(1).every((r) => [r.x0, r.z0, r.x1 + 1, r.z1 + 1].every((v) => v % 16 === 0));
  ok(lands.length === 5 && chunked && ops.every(([x0, , z0, x1, , z1]) => lands.some((r) => x1 >= r.x0 && x0 <= r.x1 && z1 >= r.z0 && z0 <= r.z1)), `${n} animals: all four arms grow past the island, on whole chunks (longest ${Math.max(...Object.values(g.ends))})`);
}
