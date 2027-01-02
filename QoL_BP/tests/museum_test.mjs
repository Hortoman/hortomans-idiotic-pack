// The museum island as it is built (zoo_museum.js, zoo_bugs.js, zoo_gods.js, zoo_rooms.js, zoo_dioramas.js): one body a species and only the best, every scene reached on foot, lit, open, seen, filled only for whoever is near; nothing in it is alive.
// Who faces whom, feet on the ground and air round each animal are measured on the real models by tools/museum_check.py, which needs Python; here is what the plan alone can tell.
import { readFileSync, readdirSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const Z = await import("./scripts/zoo.js"), M = await import("./scripts/zoo_museum.js"), G = await import("./scripts/zoo_guide.js"), D = await import("./scripts/zoo_dioramas.js"), C = await import("./scripts/zoo_catalog.js"), { STILLS } = await import("./scripts/zoo_stills.js"), { FLOOR: F } = await import("./scripts/zoo_base.js"), { HOUSE } = await import("./scripts/zoo_bugs.js"), { PIT, TEMPLE } = await import("./scripts/zoo_gods.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); }, none = (name, l) => ok(!l.length, name + (l.length ? `: ${l.length}, ${l.slice(0, 5).join("; ")}` : ""));
const json = (f) => JSON.parse(readFileSync(f, "utf8").replace(/^\uFEFF/, "")), p = M.museumPlan(), rooms = p.rooms, ops = M.museum(), l = M.LAND;

// ---- who hangs here
const roster = json(process.env.QOL_BP + "/../tools/roster.json"), best = new Set(roster.filter((r) => r.show === "museum").map((r) => r.id)), houseOf = { hall: undefined, insects: "insects", gods: "gods" };
const seen = new Set(rooms.flatMap((e) => e.members.map((m) => m.alive.slice(4))));
none("only bodies marked \"museum\" in tools/roster.json stand here, no older design and no extra", [...seen].filter((id) => !best.has(id)));
none("each in the house the roster says", rooms.flatMap((e) => e.shows.filter((id) => roster.find((r) => "qol:" + r.id === id).house !== houseOf[e.house]).map((id) => `${id} in ${e.house}`)));
const kin = (id) => C.catalog({ id }).group ?? id, here = new Set([...seen].map((id) => kin("qol:" + id))), of = new Map(); for (const e of rooms) for (const k of new Set(e.shows.map(kin))) (of.get(k) ?? of.set(k, []).get(k)).push(e.title); none("no species has two rooms", [...of].filter(([, v]) => v.length > 1).map(([k, v]) => `${k}: ${v}`));
none("and every species marked so has one", [...best].filter((id) => !here.has(kin("qol:" + id))));
ok(rooms.length === Object.keys(D.DIORAMAS).length && new Set(rooms.map((e) => e.title)).size === rooms.length, `${rooms.length} scenes, ${rooms.flatMap((e) => e.members).length} figures, each scene once`);
none("ants and termites: every caste has a name of its own, on the figure and on a plate", ["Leafcutter ants", "Termites"].flatMap((t) => { const e = rooms.find((r) => r.title === t), names = new Map(e.members.map((m) => [m.id, m.name])), plates = e.labels.map((q) => q.title); return [...(new Set(names.values()).size === names.size ? [] : [`${t} share a name`]), ...[...names.values()].filter((n) => !plates.some((q) => n.startsWith(q) || n.endsWith(q) || n.split(" ").reverse().join(" ") === q)).map((n) => `no plate: ${n}`)]; }));

// ---- the blocks
const X0 = l.x0 - 2, Y0 = F - 40, Z0 = l.z0 - 2, W = l.x1 - l.x0 + 5, H = 80, Dz = l.z1 - l.z0 + 5, names = ["air"], no = new Map([["air", 0]]), g = new Uint16Array(W * H * Dz), idx = (x, y, z) => ((y - Y0) * Dz + (z - Z0)) * W + x - X0;
none("every block lies on the island's own land", ops.filter(([a, b, c, d, e, f]) => !(a <= d && b <= e && c <= f && a >= l.x0 && d <= l.x1 && c >= l.z0 && f <= l.z1 && b >= Y0 && e < Y0 + H)).map(String));
for (const [a, b, c, d, e, f, t] of ops) { const n = t.split(" ")[0]; if (!no.has(n)) { no.set(n, names.length); names.push(n); } for (let y = b; y <= e; y++) for (let z = c; z <= f; z++) g.fill(no.get(n), idx(a, y, z), idx(d, y, z) + 1); }
const at = (x, y, z) => { x = Math.floor(x); y = Math.floor(y); z = Math.floor(z); return x < X0 || x >= X0 + W || y < Y0 || y >= Y0 + H || z < Z0 || z >= Z0 + Dz ? "air" : names[g[idx(x, y, z)]]; }, cells = (e, f) => { const out = []; for (let x = e.x0; x <= e.x1; x++) for (let y = e.y; y <= e.y + e.high; y++) for (let z = e.z0; z <= e.z1; z++) { const r = f(at(x, y, z), x, y, z); if (r) out.push(`${e.title}: ${r} at ${x} ${y} ${z}`); } return out; };
const PLANT = /^(short_grass|fern|large_fern|tall_grass|deadbush|.*mushroom|poppy|dandelion|azure_bluet|cornflower|oxeye_daisy|short_dry_grass|tall_dry_grass|hanging_roots|waterlily)$/, FREE = new RegExp(`^(air|light_block_15|wall_sign|stone_button|iron_chain)$|${PLANT.source}`), free = (x, y, z) => FREE.test(at(x, y, z));
none("nothing planted where the game would break it, no sand over nothing", rooms.flatMap((e) => cells(e, (t, x, y, z) => { const under = at(x, y - 1, z); return /^(fern|short_grass|azure_bluet|oxeye_daisy|cornflower|dandelion|poppy)$/.test(t) && !/^(grass_block|dirt|podzol|coarse_dirt|dirt_with_roots|moss_block|mud|farmland)$/.test(under) ? `${t} on ${under}` : /^(red_)?sand$|^gravel$/.test(t) && under === "air" ? `${t} over nothing` : ""; })));
none("a cactus stands on sand with nothing solid beside it, or the game breaks it", rooms.flatMap((e) => cells(e, (t, x, y, z) => { if (t !== "cactus") return ""; const under = at(x, y - 1, z), beside = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, c]) => at(x + a, y, z + c)).find((q) => !FREE.test(q)); return beside ? `cactus beside ${beside}` : /^(cactus|(red_)?sand)$/.test(under) ? "" : `cactus on ${under}`; })));
none("no water can run out", rooms.flatMap((e) => cells(e, (t, x, y, z) => { if (t !== "water") return ""; const way = [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, -1, 0]].map(([a, b, c]) => at(x + a, y + b, z + c)).find((q) => FREE.test(q)); return way ? `water beside ${way}` : ""; })));
none("no glass before a scene", rooms.flatMap((e) => cells(e, (t) => (/glass/.test(t) ? t : ""))));
none("every sign hangs on a block, every button stands on a pedestal", rooms.flatMap((e) => { const [dx, dz] = { 2: [0, 1], 4: [1, 0], 5: [-1, 0] }[e.face]; return [...[e, ...e.labels].filter((q) => at(q.sign.x, q.sign.y, q.sign.z) !== "wall_sign" || free(q.sign.x + dx, q.sign.y, q.sign.z + dz)).map((q) => q.title), ...(at(e.button.x, e.button.y, e.button.z) !== "stone_button" || free(e.button.x, e.button.y - 1, e.button.z) ? [`${e.title}: button`] : [])]; }));
none("every figure has its pose, coat, age and place", rooms.flatMap((e) => [...D.staged(D.DIORAMAS[e.title]).cast.filter(([mob, pose, age, coat]) => { const t = STILLS[mob]; return !t?.poses.includes(pose) || coat >= t.coats || (age !== "adult" && !t.ages.includes(age)); }).map((c) => `${e.title} ${c}`), ...e.members.filter((m) => m.spot.x < e.x0 + 0.5 || m.spot.x > e.x1 + 0.5 || m.spot.z < e.z0 + 0.5 || m.spot.z > e.z1 + 0.5).map((m) => `${e.title} ${m.tag}`)]));
ok(new Set(rooms.flatMap((e) => e.members.map((m) => m.tag))).size === p.boxes.length, "every figure has a tag of its own");

// ---- on foot from where one arrives
const been = new Set(), key = (x, y, z) => x + "," + y + "," + z, todo = [[Math.floor(M.ARRIVE.x), M.ARRIVE.y, Math.floor(M.ARRIVE.z)]];
while (todo.length) { const [x, y, z] = todo.pop(), k = key(x, y, z); if (been.has(k) || x < l.x0 || x > l.x1 || z < l.z0 || z > l.z1 || !free(x, y, z) || !free(x, y + 1, z) || free(x, y - 1, z) || /fence|lantern/.test(at(x, y - 1, z))) continue; been.add(k); for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const d of [0, 1, -1]) if (d <= 0 || free(x, y + 2, z)) todo.push([x + a, y + d, z + c]); }
const walk = [...been].map((k) => k.split(",").map(Number)), within = (e, x, y, z) => x >= e.x0 && x <= e.x1 && z >= e.z0 && z <= e.z1 && y > e.y && y <= e.y + e.high;
none("one walks to every sign", rooms.filter((e) => !been.has(key(e.sign.x, e.y + 1, e.sign.z))).map((e) => e.title));
none("who steps over the low edge can step out again", rooms.filter((e) => !walk.some(([x, y, z]) => Math.abs(y - e.y) < 4 && x > e.x0 + 1 && x < e.x1 - 1 && z > e.z0 + 1 && z < e.z1 - 1)).map((e) => e.title));
none("nobody walks off the island", walk.filter(([x, , z]) => x <= l.x0 || x >= l.x1 || z <= l.z0 || z >= l.z1));
none("nor onto a roof or behind the painted walls", walk.filter(([, y]) => y > F + 5).map(String));
{ const LAMP = { lantern: 15, sea_lantern: 15, ochre_froglight: 15, shroomlight: 15, light_block_15: 15, soul_lantern: 10, magma: 3, glowstone: 15 }, DULL = /^(air|water|light_block_15|(soul_)?lantern|wall_sign|stone_button|iron_chain)$|glass$|_slab$|_stairs$|leaves/, light = new Uint8Array(g.length), dull = names.map((n) => DULL.test(n) || PLANT.test(n)), step = [1, -1, W, -W, W * Dz, -W * Dz]; let front = [];
  for (let i = 0; i < g.length; i++) { const v = LAMP[names[g[i]]]; if (v) { light[i] = v; front.push(i); } } while (front.length) { const next = []; for (const i of front) for (const s of step) { const q = i + s, v = light[i] - (dull[g[q]] ? 1 : 15); if (v > (light[q] ?? 0)) { light[q] = v; next.push(q); } } front = next; }
  const lit = (x, y, z) => light[idx(Math.floor(x), Math.floor(y), Math.floor(z))];
  none("no figure and no sign stands in the dark at night", rooms.flatMap((e) => [...e.members.map((m) => [m.name, m.spot.x, m.y + 1, m.spot.z]), ["sign", e.sign.x, e.sign.y, e.sign.z]].filter(([, x, y, z]) => lit(x, y, z) < 8).map((q) => `${e.title} ${q}`)));
  const house = (x, y, z) => y < F || (Math.abs(x) < M.HALL.half && z > M.HALL.z0 && z < M.HALL.z1) || (Math.abs(x - HOUSE.x) < HOUSE.half && z > HOUSE.z0 && z < HOUSE.z1) || (Math.abs(x - TEMPLE.x) < TEMPLE.half && z > TEMPLE.z0 && z < TEMPLE.z1);
  none("the whole walk under a roof is lit, stairs too", walk.filter(([x, y, z]) => house(x, y, z) && !rooms.some((e) => within(e, x, y, z)) && lit(x, y, z) < 5).map(String)); }

// ---- what one sees, from five places along the front
const SEE = /^(air|glass|water|light_block.*|wall_sign|stone_button|iron_chain)$/, way = (a, b) => { const d = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z); for (let t = 0.3; t < d; t += 0.1) { const k = t / d, x = a.x + (b.x - a.x) * k, y = a.y + (b.y - a.y) * k, z = a.z + (b.z - a.z) * k, n = at(x, y, z); if (!SEE.test(n) && !(/_slab$/.test(n) && y - Math.floor(y) > 0.5)) return n; } return ""; };
none("every figure is seen from at least three of five places before its room", rooms.flatMap((e) => e.members.map((m) => { const along = e.end ? [1, 0] : [0, 1], why = [-4, -2, 0, 2, 4].map((u) => way({ x: e.view.x + along[0] * u, y: e.y + 2.62, z: e.view.z + along[1] * u }, { x: m.spot.x, y: m.y + Math.max(0.25, (m.h ?? 1) * 0.7), z: m.spot.z })); return why.filter((w) => !w).length < 3 && `${e.title}, ${m.name}: ${why}`; }).filter(Boolean)));
none("Zoo Map sets a visitor on free firm ground before it", rooms.filter((e) => !been.has(key(Math.floor(e.view.x), e.y + 1, Math.floor(e.view.z)))).map((e) => e.title));

// ---- names
G.usePlan(Z.planIn); const houses = G.houses(), goals = houses.flatMap((h) => h.goals);
none("every scene is on the map, and the line under the minimap says its name there", rooms.filter((e) => { const q = goals.find((h) => h.title === e.title); return !q || G.placeName(q.to.x, q.to.y, q.to.z, M.MUSEUM_DIM) !== e.title; }).map((e) => e.title));
none("every house has its door, and its name there", houses.filter((h) => { const t = h.goals[0].to; return !been.has(key(Math.floor(t.x), t.y, Math.floor(t.z))); }).map((h) => h.title));

// ---- only for whoever is near, and never more than one house
const w = new World(); w.id = M.MUSEUM_DIM; w.base = () => "minecraft:stone"; const raw = w.getBlock.bind(w); w.getBlock = (q) => { const b = raw(q); if (b) b.getComponent ??= () => undefined; return b; };
const figures = () => w.getEntities({}).filter((e) => e.getTags().some((t) => t.startsWith("qolzoo_still"))); let most = 0, missing = [];
for (const e of rooms) { Z.tend(w, p, []); Z.tend(w, p, [{ x: e.sign.x + 0.5, y: e.y + 1, z: e.sign.z + 0.5 }]); most = Math.max(most, figures().length); for (const m of e.members) if (w.getEntities({ tags: [m.tag] }).length !== 1) missing.push(`${e.title} ${m.tag}`); }
none("before every room its figures stand, once each", missing); console.log(`     at most ${most} figures at a time, of ${p.boxes.length}`);
Z.tend(w, p, [M.ARRIVE]); ok(figures().length < 25, `on the square before the doors: ${figures().length} figures`); Z.tend(w, p, []); ok(!figures().length, "nobody there: none");

// ---- nothing wakes, whatever is pressed
const files = readdirSync(process.env.QOL_BP + "/entities"); ok(files.filter((f) => f.startsWith("still_")).length === seen.size, "a figure has a file only if it stands here");
none("no figure has a mind, a boss bar or drops", [...new Set(p.boxes.map((m) => m.id))].flatMap((id) => { const e = json(`${process.env.QOL_BP}/entities/${id.slice(4)}.json`)["minecraft:entity"], all = JSON.stringify(e); return [...["boss", "behavior", "attack", "loot", "spawn_entity", "timer", "navigation", "movement", "experience_reward", "ambient_sound_interval", "transformation", "explode"].filter((k) => all.includes(`"minecraft:${k}`)).map((k) => `${id} ${k}`), ...(e.description.is_spawnable === false ? [] : [`${id} has an egg`])]; }));
globalThis.__dim = w; world.getDimension = () => w; const born = [], noise = [], spawn = w.spawnEntity.bind(w); w.spawnEntity = (id, q) => { born.push(id); const m = spawn(id, q); m.getProperty = () => 0; m.setProperty = () => {}; return m; }; w.playSound = (s) => noise.push(s); w.runCommand = (c) => { noise.push(c); return { successCount: 1 }; };
const who = mkPlayer("a", w, 0, 0); globalThis.__players = [who]; world.getAllPlayers = () => [who]; Object.assign(who, { isValid: true, typeId: "minecraft:player", getGameMode: () => "Survival", sendMessage() {}, getViewDirection: () => ({ x: 0, y: 0, z: 1 }) }); who.playSound = (s) => noise.push(s); who.runCommand = (c) => noise.push(c);
const P = await import("./scripts/zoo_pedestal.js"); let taps = 0;
for (const e of rooms.filter((q) => q.house === "gods")) { ok(!Z.tameAt(who, w, e.button), `${e.title}: nobody is called to life there`); for (let n = 0; n < 12; n++) {
  globalThis.__shown = []; globalThis.__answers = [(f) => (n < f.buttons.length ? { selection: n } : { canceled: true })]; P.openPedestal(who, e); for (let i = 0; i < 12; i++) { await Promise.resolve(); system.__flush(); }
  const f = globalThis.__shown[0]; if (!f) { ok(false, `${e.title}: the pedestal opens nothing`); break; } if (n === 0) ok(!f.buttons.some((b) => /Tame One/.test(b)) && f.buttons.some((b) => /See It Move/.test(b)), `${e.title}: See It Move, and no Tame One: ${f.buttons.length} rows`); if (n >= f.buttons.length) break; taps++; } }
const alive = born.filter((id) => !id.startsWith("qol:still_")), loud = noise.filter((s) => /boss|music|summon|event|qol:(hydra|nyar|humbaba)/i.test(s)); ok(taps > 20 && !alive.length && !loud.length, `every row of every pedestal of the gods pressed (${taps}): no creature, no boss music, no event: ${[...new Set([...alive, ...loud])]}`);
process.exit(bad ? 1 : 0);
