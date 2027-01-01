// The insect house (zoo_bugs.js): on its own plot, closed, lit, walkable, filled only for whoever is near; the museum stays as it is.
import { World, mkPlayer } from "./world_mock.mjs";
import { system } from "@minecraft/server";
const Z = await import("./scripts/zoo.js"), L = await import("./scripts/zoo_land.js"), I = await import("./scripts/zoo_island.js"), B = await import("./scripts/zoo_bugs.js"), G = await import("./scripts/zoo_guide.js"), T = await import("./scripts/zoo_stills.js"), D = await import("./scripts/zoo_dioramas.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); }, F = L.FLOOR, p = Z.plan(), H = B.HOUSE;
const nothing = () => {}, kept = []; B.insectHouse({ box: (...o) => kept.push(o), stair: () => "x_stairs", slab: () => "x_slab", F });
const plot = I.PLOTS[3];
ok(kept.length > 100 && kept.every(([a, b, c, d, e, f]) => a <= d && b <= e && c <= f && b >= F && (c >= plot.z0 ? a >= plot.x0 && d <= plot.x1 && f <= plot.z1 : c >= 143 && a >= H.x - 4 && d <= H.x + 4)), `every block on plot 4 or on its path, and none under the ground: ${kept.length} fills`);
ok(plot.use && I.PLOTS.filter((q) => q.use).length === 1 && plot.x0 === 37 && plot.z0 === 152, "the plot has its use and its old place");
const bugs = ["Mantis", "Giant Scorpion", "Giant Solifuge", "Whip Spider", "Whip Scorpion", "Leafcutter ants", "Termites", "Dung beetles", "Rhinoceros beetles"], halls = p.exhibits.filter((e) => e.wing === "south").map((e) => e.title);
ok(bugs.every((t) => halls.includes(t)) && p.exhibits.every((e) => D.DIORAMAS[e.title]) && !p.exhibits.some((e) => B.SCENES[e.title]), "all of the branch still have their halls in the museum");
{ const at = new Map(), S = [[1, 0], [-1, 0], [0, 1], [0, -1]]; for (const [x0, y0, z0, x1, y1, z1, t] of Z.design(p)) { if (x1 < 38 || x0 > 75 || z1 < 143 || z0 > 191) continue; for (let x = Math.max(x0, 37); x <= Math.min(x1, 76); x++) for (let z = Math.max(z0, 142); z <= Math.min(z1, 192); z++) for (let y = Math.max(y0, F); y <= Math.min(y1, F + 8); y++) at.set(`${x},${y},${z}`, t.replace("minecraft:", "").split(" ")[0]); }
  const falls = []; for (const [k, t] of at) { const [x, y, z] = k.split(",").map(Number), under = at.get(`${x},${y - 1},${z}`);
    if (t === "cactus" && (!/^(cactus|sand|red_sand)$/.test(under) || S.some(([a, b]) => !/^(air|deadbush|light_block.*)?$/.test(at.get(`${x + a},${y},${z + b}`) ?? "")))) falls.push(k + " cactus");
    if (/^(fern|short_grass|azure_bluet|oxeye_daisy|cornflower|dandelion|poppy)$/.test(t) && !/^(grass_block|dirt|podzol|coarse_dirt|dirt_with_roots|moss_block|mud|farmland)$/.test(under)) falls.push(`${k} ${t} on ${under}`); }
  ok(!falls.length, "nothing planted where the game would break it (seen on the official server) " + falls); }
const wrong = [];
for (const e of p.house) { const s = B.SCENES[e.title]; for (const [mob, pose, age, coat] of s.cast) { const t = T.STILLS[mob]; if (!t?.poses.includes(pose) || coat >= t.coats || (age !== "adult" && !t.ages.includes(age))) wrong.push(`${e.title} ${mob} ${pose}`); } for (const m of e.members) if (m.spot.x < e.x0 + 1.4 || m.spot.x > e.x1 - .4 || m.spot.z < e.z0 + 1.4 || m.spot.z > e.z1 - .4) wrong.push(`${e.title} ${m.id} outside`); }
ok(!wrong.length && p.house.length === 9, "nine rooms, every statue with its pose, coat, age and place " + wrong);
const tags = p.boxes.map((b) => b.tag ?? b.id + (b.stage ?? "")); ok(new Set(tags).size === tags.length, "no two boxes share a tag");
const big = ["solifuge", "amblypygid", "uropygid", "scorpion", "mantis"]; ok(big.every((b) => p.house.some((e) => e.members[0].alive === "qol:" + b)), "the big five are all in it");

// the blocks: closed rooms, a way for whoever walks, light
const g = new Map(), K = (x, y, z) => x + "," + y + "," + z, near = ([a, , c, d, , f]) => d >= 34 && a <= 80 && f >= 138 && c <= 194;
for (const [a, b, c, d, e, f, t] of [...I.wholeLand(p), ...L.design(p)].filter(near)) for (let x = Math.max(a, 34); x <= Math.min(d, 80); x++) for (let z = Math.max(c, 138); z <= Math.min(f, 194); z++) for (let y = Math.max(b, F - 1); y <= Math.min(e, F + 20); y++) g.set(K(x, y, z), t.split(" ")[0]);
const at = (x, y, z) => g.get(K(x, y, z)) ?? "air", FREE = /^(air|light_block_15|wall_sign|stone_button|short_grass|fern|poppy|dandelion|azure_bluet|cornflower|oxeye_daisy)$/;
const been = new Set(), todo = [[56, F + 1, 140]]; while (todo.length) { const [x, y, z] = todo.pop(), k = K(x, y, z); if (been.has(k) || x < 34 || x > 80 || z < 138 || z > 194 || y > F + 3 || y < F || !FREE.test(at(x, y, z)) || !FREE.test(at(x, y + 1, z)) || FREE.test(at(x, y - 1, z)) || /fence|lantern/.test(at(x, y - 1, z))) continue; been.add(k); for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const d of [0, 1, -1]) todo.push([x + a, y + d, z + c]); }
ok(p.house.every((e) => been.has(K(e.sign.x, F + 1, e.sign.z)) && at(e.sign.x, e.sign.y, e.sign.z) === "wall_sign" && at(e.button.x, e.button.y, e.button.z) === "stone_button"), "from the road one walks to every sign");
ok(p.house.every((e) => { const [dx, dz] = { 2: [0, 1], 4: [1, 0], 5: [-1, 0] }[e.face]; return at(e.sign.x + dx, e.sign.y, e.sign.z + dz) === "dark_oak_log" && at(e.button.x + dx, e.button.y, e.button.z + dz) === "dark_oak_log"; }), "and every sign hangs on a post");
// the statues cannot be hurt nor pushed, so a room has a low edge instead of glass: one may step over it and out again, and never behind the walls
ok(p.house.every((e) => { let edge = 0, glass = 0; for (let x = e.x0; x <= e.x1; x++) for (let z = e.z0; z <= e.z1; z++) { if (/dark_oak_slab/.test(at(x, F + 1, z))) edge++; for (const y of [F + 1, F + 2]) if (/glass/.test(at(x, y, z))) glass++; } return edge > 3 && !glass; }), "a low edge before every room, and glass only in the house's own windows, above the knee");
ok(p.house.every((e) => e.members.some((m) => been.has(K(Math.floor(m.spot.x), F + 1, Math.floor(m.spot.z))))), "and who steps over it stands in the room, not in a trap");
const lit = new Map(), LAMP = /^(ochre_froglight|light_block_15|lantern)$/, DULL = /^(air|light_block_15|lantern|glass|wall_sign|stone_button|iron_chain|fern|short_grass)$|stained_glass$|_slab$|_stairs$/; let front = [...g].filter(([, t]) => LAMP.test(t)).map(([k]) => (lit.set(k, 15), k));
while (front.length) { const next = []; for (const k of front) { const [x, y, z] = k.split(",").map(Number); for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) { const q = K(x + a, y + b, z + c), v = lit.get(k) - (DULL.test(at(x + a, y + b, z + c)) ? 1 : 15); if (v > (lit.get(q) ?? 0)) { lit.set(q, v); next.push(q); } } } front = next; }
const dim = p.house.flatMap((e) => [...e.members.map((m) => [m.id, Math.floor(m.spot.x), Math.floor(m.y) + 1, Math.floor(m.spot.z)]), ["sign", e.sign.x, e.sign.y, e.sign.z]]).filter(([, x, y, z]) => (lit.get(K(x, y, z)) ?? 0) < 8); ok(!dim.length, "nobody stands in the dark at night " + dim.slice(0, 4));

// only for whoever is near
const w = new World(); w.base = () => "minecraft:stone"; w.id = "qol:zoo"; const all = p.house.flatMap((e) => e.members).length, inHouse = () => w.getEntities({}).filter((e) => e.getTags().some((t) => /^qolzoo_still_(south|basement)9/.test(t))).length;
Z.tend(w, p, [{ x: H.x, y: F + 1, z: 170 }]); ok(inHouse() === all && w.getEntities({}).length === all, `inside: all ${all} statues, and nobody of the museum`);
Z.tend(w, p, [{ x: H.x, y: F + 1, z: 170 }]); ok(inHouse() === all, "never two of one");
Z.tend(w, p, [{ x: 0, y: F + 1, z: 40 }]); ok(inHouse() === 0 && w.getEntities({}).length > 0, "in the south wing: the house is empty and the wing is full");
Z.tend(w, p, [{ x: 0, y: F + 1, z: 40 }, { x: H.x, y: F + 1, z: 170 }]); ok(inHouse() === all && w.getEntities({}).length > all, "two visitors, one in each: both filled");
Z.tend(w, p, []); ok(!w.getEntities({}).length, "nobody: nothing left");
// the button and the names
G.usePlan(Z.plan);
const said = [], me = { id: "a", sendMessage: (t) => said.push(t) }, e0 = p.house.find((e) => e.title === "Giant Scorpions"); ok(Z.tameAt(me, w, e0.button) && w.getEntities({}).some((e) => e.typeId === "qol:scorpion"), "the button under a sign gives a living one"); 
ok(G.placeName(H.x, F + 1, 170) === "Insect House" && G.guide().flatMap((q) => q.goals).some((q) => q.title === "Insect House" && been.has(K(Math.floor(q.x), F + 1, Math.floor(q.z)))), "the guide leads into it, and the minimap says its name");
process.exit(bad ? 1 : 0);
