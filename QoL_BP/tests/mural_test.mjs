// The map on the hub's wall, its table, and the goal the minimap leads to.
import { readFileSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system, __subs } from "@minecraft/server";
const U = await import("./scripts/zoo_mural.js"), G = await import("./scripts/zoo_guide.js"), Z = await import("./scripts/zoo.js"), L = await import("./scripts/zoo_land.js"), S = await import("./scripts/zoo_stills.js"), M = await import("./scripts/map.js"), C = await import("./scripts/config.js"), K = await import("./scripts/zoo_catalog.js"), { ZOO } = await import("./scripts/zoo_data.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const RP = process.env.QOL_RP, F = L.FLOOR, p0 = Z.plan(), json = (p) => JSON.parse(readFileSync(p, "utf8"));

// the wall in the plan
const map = new Map(); for (const [x0, y0, z0, x1, y1, z1, t] of Z.design(p0)) for (let x = Math.max(x0, -24); x <= Math.min(x1, 0); x++) for (let z = Math.max(z0, -25); z <= Math.min(z1, -8); z++) for (let y = Math.max(y0, F); y <= Math.min(y1, F + 12); y++) map.set(`${x},${y},${z}`, t.split(" ")[0]);
const at = (x, y, z) => map.get(`${Math.floor(x)},${Math.floor(y)},${Math.floor(z)}`) ?? "air", free = (t) => t === "air" || t.startsWith("light_block");
const geo = json(RP + "/models/entity/qol_zoo_mural.geo.json")["minecraft:geometry"][0], cubes = geo.bones.flatMap((b) => b.cubes), lo = [0, 1].map((i) => Math.min(...cubes.map((c) => c.origin[i])) / 16), hi = [0, 1].map((i) => Math.max(...cubes.map((c) => c.origin[i] + c.size[i])) / 16), H = U.HANG;
let holes = 0, blocked = 0;
for (let x = H.x + lo[0]; x < H.x + hi[0]; x += 0.5) for (let y = H.y + lo[1]; y < H.y + hi[1]; y += 0.5) { if (free(at(x, y, U.WALL.z))) holes++; for (let z = U.WALL.z + 1; z <= U.WALL.z + 8; z++) if (!free(at(x, y, z))) blocked++; }
ok(!holes && !blocked && H.z > U.WALL.z + 1 && H.z < U.WALL.z + 1.1, `the picture with its frame (${lo} to ${hi}) lies on the stone front, with eight free blocks before it: ${holes} ${blocked}`);
ok(free(at(U.DESK.x, U.DESK.y, U.DESK.z)) && !free(at(U.DESK.x, F, U.DESK.z)) && U.DESK.y + 1 <= H.y, "the table has floor under it and does not hide the picture");
const png = readFileSync(RP + "/textures/entity/zoo_mural.png"); ok(png.readUInt32BE(16) === geo.description.texture_width && png.readUInt32BE(20) === geo.description.texture_height, "the picture has the size the model says");
const shown = json(process.env.QOL_BP + "/../tools/zoo_mural.json"), now = Object.fromEntries(K.byKind(p0.rooms).map((k) => [k.title, k.list.map((e) => e.title)]));
ok(Object.keys(now).every((w) => now[w].join() === shown[w]?.join()), "the picture has the menu's own shelves, in its order, with the animals the zoo has today (if not: python3 tools/zoo_mural.py)");

// a visitor
const w = new World(); w.id = "qol:zoo"; globalThis.__dim = w; world.getDimension = () => w; for (const [k, t] of map) { const [x, y, z] = k.split(",").map(Number); w.fill(x, y, z, x, y, z, free(t) ? "minecraft:air" : t); }
const spawn = w.spawnEntity.bind(w); w.spawnEntity = (id, l) => { const e = spawn(id, l); e.setRotation = (r) => { e.rot = r; }; return e; }; w.getEntities = ({ type } = {}) => w.ents.filter((e) => e.isValid && (!type || e.typeId === type));
const p = mkPlayer("a", w, 0, 0); p.isValid = true; p.location = { x: 0.5, y: F + 1, z: 0.5 }; let folk = []; world.getAllPlayers = () => folk; const heard = []; p.playSound = (s) => heard.push(s); p.teleport = (l) => { p.location = { ...l }; }; w.base = (x, y) => (y <= F || y === L.UP ? "minecraft:stone" : "minecraft:air");       // tests/visit_test.mjs has the real ground
U.initMural(); const murals = () => w.getEntities({ type: U.MURAL }), type = () => w.getBlock(U.DESK).typeId;
U.muralTick(); ok(!murals().length, "nobody in the zoo, nothing hung");
folk = [p]; U.muralTick(); U.muralTick(); ok(murals().length === 1 && murals()[0].rot.y === 0 && type() === U.TABLE, "somebody in the hub: one picture, facing south, and its table");
spawn(U.MURAL, H); U.muralTick(); ok(murals().length === 1, "never two"); murals()[0].remove(); U.muralTick(); ok(murals().length === 1, "and back when it is gone");
const tap = (loc, first) => { const e = { block: { location: loc, typeId: "x" }, player: p, cancel: false, isFirstEvent: first }; for (const f of __subs["before.playerInteractWithBlock"] ?? []) f(e); system.__flush(); return e.cancel; };
const settle = async () => { for (let i = 0; i < 20; i++) { await Promise.resolve(); system.__flush(); } };
globalThis.__shown = []; const pick = (re) => (f) => ({ selection: f.buttons.findIndex((b) => re.test(b)) });
globalThis.__answers = [pick(/Zoo Island/), pick(/Animals/), pick(/Mammals/), pick(/Kangaroo/)]; ok(tap(U.DESK) && !tap({ x: 3, y: F + 1, z: 3 }), "a tap on the table asks where to, any other block is left alone"); await settle();
const forms = globalThis.__shown; ok(forms[0].buttons.length === 3 && /You are here: §eMuseum Hub/.test(forms[0].body) && forms.slice(1).map((f) => f.buttons.length).join() === "7,8,10", `two islands, six shelves, seven kinds, nine mammals, and Back on each: ${forms.map((f) => f.buttons.length)}`);
const g = G.guide().flatMap((q) => q.goals).find((q) => q.title === "Kangaroo"), stands = () => G.placeName(p.location.x, p.location.y, p.location.z); ok(!G.goalOf("a") && heard.join() === "random.orb" && stands() === "Kangaroo" && /Here you are: §fKangaroo/.test(p.msgs.at(-1)), `and there they stand, with a sound and a word, without a star: ${p.msgs.at(-1)}`);
p.location = { x: -12, y: F + 1, z: -16 }; globalThis.__answers = [pick(/Zoo Island/), pick(/Games/), pick(/Race Track/)]; ok(tap({ x: -10, y: F + 4, z: U.WALL.z }), "the wall behind the picture does the same"); await settle(); ok(stands() === "Race Track", "a place outside");
// the star, for what is still being built
world.setDynamicProperty("qol:zoo_pending", JSON.stringify([[-96, -32]])); p.location = { x: 0.5, y: F + 1, z: 0.5 }; globalThis.__answers = [pick(/Zoo Island/), pick(/Animals/), pick(/Mammals/), pick(/Kangaroo/)]; tap(U.DESK); await settle();
ok(G.goalOf("a")?.title === "Kangaroo" && stands() === "Museum Hub" && /still being built/.test(p.msgs.at(-1)), `not built yet: nobody is moved, the star leads: ${p.msgs.at(-1)}`);
const cfg = C.getCfg(p); ok(/★ §fKangaroo §b\d+m W/.test(M.contextLines(p, cfg, "", 0)), "and under the minimap: " + M.contextLines(p, cfg, "", 0).split("\n").at(-1));
p.location = { x: g.x, y: g.y + 10, z: g.z }; U.muralTick(); ok(G.goalOf("a"), "a floor above is not there yet"); p.location = { x: g.x + 1, y: g.y, z: g.z }; U.muralTick(); ok(!G.goalOf("a") && stands() === "Kangaroo", "there: the star goes, and the line says Kangaroo");
G.setGoal("a", g); globalThis.__answers = [pick(/Leading Me/)]; tap(U.DESK); await settle(); ok(!G.goalOf("a"), "and it can be stopped"); world.setDynamicProperty("qol:zoo_pending", "[]");

// names and goals all over the zoo
const parts = G.guide(), goals = parts.flatMap((q) => q.goals); ok(goals.length === p0.rooms.length + p0.safari.filter((r) => r.members.length).length + G.OUTSIDE.length, `${goals.length} goals: every exhibit, every land of the safari that lives, every place outside`);
const lost = goals.filter((q) => G.placeName(q.x, q.y, q.z) !== q.title && !(q.title === "The Outback") && !/^(Insect House|Gods and Monsters)$/.test(q.title) && !(q.title === "Race Track" && G.placeName(q.x, q.y, q.z) === "Arena")); ok(!lost.length, `whoever gets there reads its name: ${lost.map((q) => q.title + " > " + G.placeName(q.x, q.y, q.z))}`);
ok(goals.every((q) => G.there(q, q)) && goals.every((q) => q.title.length < 27), "every goal can be reached, and its name fits a line");
ok(goals.every((q) => !q.ids.length || q.ids.some((i) => [...ZOO.mobs, ...ZOO.figures].find((m) => m.id === i))), "every animal's goal knows its animal");
// the kinds: what anybody can guess, whatever the wing
const animals = parts.filter((q) => q.key === "animals"), named = (t) => animals.find((q) => q.goals.some((g) => g.title === t))?.title;
ok(animals.length === 7 && animals.flatMap((q) => q.goals).length === p0.rooms.length, `every exhibit stands in one kind: ${animals.map((q) => `${q.title} ${q.goals.length}`)}`);
ok(animals.every((q) => q.goals.every((g, i) => !i || q.goals[i - 1].title < g.title)), "each kind in the order of the alphabet"); ok(goals.every((q) => !/^New /.test(q.title)), "no name says New any more, there is no old one beside it");
ok(named("Trilobite") === "Sea" && named("Shrew") === "Mammals" && named("Diprotodon") === "Mammals" && named("Hatzegopteryx") === "Fliers" && named("Humbaba") === "Gods & Monsters" && named("Aliens") === "Aliens & Astronauts" && named("Devils Horse") === "Insects & Spiders" && named("Komodo Dragon") === "Dinosaurs & Lizards" && named("Termites") === "Insects & Spiders", "the ones that stood apart are where one looks for them");
const names = [[0, F + 1, 0], [0, F + 1, 180], [80, F + 1, 56], [40, F + 1, 60], [-300, 70, -300], [300, 90, -300], [-300, 40, 300], [300, 60, 300], [0, F - 9, 14], [-128, 40, 0]].map((q) => G.placeName(...q));
ok(names.join() === "Museum Hub,Zoo Island,Arena,Race Track,Zoo: Overworld,Zoo: Mars,Zoo: Nether,Zoo: The End,Astronauts,Sewer", `names: ${names}`);
process.exit(bad ? 1 : 0);
