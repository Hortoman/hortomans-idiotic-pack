// The map on the front of the museum's hall, its table, and the goal the minimap leads to.
import { readFileSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system, __subs } from "@minecraft/server";
const U = await import("./scripts/zoo_mural.js"), G = await import("./scripts/zoo_guide.js"), Z = await import("./scripts/zoo.js"), L = await import("./scripts/zoo_land.js"), S = await import("./scripts/zoo_stills.js"), M = await import("./scripts/map.js"), C = await import("./scripts/config.js"), V = await import("./scripts/zoo_museum.js"), I = await import("./scripts/zoo_isles.js"), { ZOO } = await import("./scripts/zoo_data.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const RP = process.env.QOL_RP, F = L.FLOOR, p0 = V.museumPlan(), json = (p) => JSON.parse(readFileSync(p, "utf8"));

// the wall in the plan
const map = new Map(); for (const [x0, y0, z0, x1, y1, z1, t] of V.museum()) for (let x = Math.max(x0, -26); x <= Math.min(x1, 2); x++) for (let z = Math.max(z0, 0); z <= Math.min(z1, V.WALL.z); z++) for (let y = Math.max(y0, F); y <= Math.min(y1, F + 12); y++) map.set(`${x},${y},${z}`, t.split(" ")[0]);
const at = (x, y, z) => map.get(`${Math.floor(x)},${Math.floor(y)},${Math.floor(z)}`) ?? "air", free = (t) => t === "air" || t.startsWith("light_block");
const geo = json(RP + "/models/entity/qol_zoo_mural.geo.json")["minecraft:geometry"][0], cubes = geo.bones.flatMap((b) => b.cubes), lo = [0, 1].map((i) => Math.min(...cubes.map((c) => c.origin[i])) / 16), hi = [0, 1].map((i) => Math.max(...cubes.map((c) => c.origin[i] + c.size[i])) / 16), H = V.HANG;
let holes = 0, blocked = 0;
for (let x = H.x + lo[0]; x < H.x + hi[0]; x += 0.5) for (let y = H.y + lo[1]; y < H.y + hi[1]; y += 0.5) { if (free(at(x, y, V.WALL.z))) holes++; for (let z = V.WALL.z - 1; z >= V.WALL.z - 8; z--) if (!free(at(x, y, z))) blocked++; }
ok(!holes && !blocked && H.z < V.WALL.z && H.z > V.WALL.z - 0.1, `the picture with its frame (${lo} to ${hi}) lies on the stone front, with eight free blocks before it: ${holes} ${blocked}`);
ok(free(at(V.DESK.x, V.DESK.y, V.DESK.z)) && !free(at(V.DESK.x, F, V.DESK.z)) && V.DESK.y + 1 <= H.y, "the table has floor under it and does not hide the picture");
const png = readFileSync(RP + "/textures/entity/zoo_mural.png"); ok(png.readUInt32BE(16) === geo.description.texture_width && png.readUInt32BE(20) === geo.description.texture_height, "the picture has the size the model says");
const shown = json(process.env.QOL_BP + "/../tools/zoo_mural.json"), now = { ...Object.fromEntries(V.PLACES.map((h) => [h.key, p0.rooms.filter((e) => e.house === h.key).map((e) => e.title)])), living: [...new Set(Z.plan().boxes.map((m) => m.id))] };
ok(Object.keys(now).every((w) => now[w].join() === shown[w]?.join()), "the picture shows the scenes of each house and the living animals of today (if not: python3 tools/zoo_mural.py)");

// a visitor
const w = new World(); w.id = V.MUSEUM_DIM; const nature = new World(); nature.id = "qol:zoo"; globalThis.__dim = w; world.getDimension = (id) => (id === "qol:zoo" ? nature : w); for (const [k, t] of map) { const [x, y, z] = k.split(",").map(Number); w.fill(x, y, z, x, y, z, free(t) ? "minecraft:air" : t); }
const spawn = w.spawnEntity.bind(w); w.spawnEntity = (id, l) => { const e = spawn(id, l); e.setRotation = (r) => { e.rot = r; }; return e; }; w.getEntities = ({ type } = {}) => w.ents.filter((e) => e.isValid && (!type || e.typeId === type));
const p = mkPlayer("a", w, 0, 0); p.isValid = true; p.getGameMode = () => "Survival"; p.location = { ...V.ARRIVE }; let folk = []; world.getAllPlayers = () => folk; const heard = []; p.playSound = (s) => heard.push(s); p.teleport = (l, o) => { p.location = { ...l }; if (o?.dimension) p.dimension = o.dimension; }; w.base = nature.base = (x, y) => (y <= F ? "minecraft:stone" : "minecraft:air");       // tests/visit_test.mjs has the real ground
U.initMural(); const E = await import("./scripts/zoo_isle.js"), M0 = I.isle("museum"); world.setDynamicProperty("qol:zoo_built", Z.signature()); world.setDynamicProperty("qol:zoo_pending", "[]"); world.setDynamicProperty("qol:isle_museum_built", JSON.stringify(E.signOf(M0))); world.setDynamicProperty("qol:isle_museum_pending", "[]"); if (!E.isReady(M0)) ok(false, "the mock's museum counts as built");
const murals = () => w.getEntities({ type: U.MURAL }), type = () => w.getBlock(V.DESK).typeId;
U.muralTick(); ok(!murals().length, "nobody on the island, nothing hung");
folk = [p]; U.muralTick(); U.muralTick(); ok(murals().length === 1 && murals()[0].rot.y === 180 && type() === U.TABLE, "somebody on the square: one picture, facing him, and its table");
spawn(U.MURAL, H); U.muralTick(); ok(murals().length === 1, "never two"); murals()[0].remove(); U.muralTick(); ok(murals().length === 1, "and back when it is gone");
const tap = (loc, first) => { const e = { block: { location: loc, typeId: "x" }, player: p, cancel: false, isFirstEvent: first }; for (const f of __subs["before.playerInteractWithBlock"] ?? []) f(e); system.__flush(); return e.cancel; };
const settle = async () => { for (let i = 0; i < 30; i++) { await Promise.resolve(); system.__flush(); } E.isleTick(); };
globalThis.__shown = []; const pick = (re) => (f) => ({ selection: f.buttons.findIndex((b) => re.test(b.replace(/\n/g, " "))) }), stands = () => G.placeName(p.location.x, p.location.y, p.location.z, p.dimension.id);
globalThis.__answers = [pick(/Museum/), pick(/Museum Hall/), pick(/Diprotodon/)]; ok(tap(V.DESK) && !tap({ x: 3, y: F + 1, z: 3 }), "a tap on the table asks where to, any other block is left alone"); await settle();
const forms = globalThis.__shown; ok(/You are here: §eMuseum/.test(forms[0].body) && forms.slice(0, 3).map((f) => f.buttons.length).join() === `${I.doors().length + 1},${V.PLACES.length + 2},11`, `six doors, the square and three houses, the door and nine scenes of the hall, and Back on each: ${forms.map((f) => f.buttons.length)}`);
const goals = [...G.houses().flatMap((h) => h.goals), ...G.placesOf(I.isle("zoo"))], g = goals.find((q) => q.title === "Diprotodon"); ok(!G.goalOf("a") && heard.join() === "random.orb" && stands() === "Diprotodon" && /Here you are: §fDiprotodon/.test(p.msgs.at(-1)), `and there they stand, with a sound and a word, without a star: ${p.msgs.at(-1)}`);
p.location = { ...V.ARRIVE }; globalThis.__answers = [pick(/Nature/), pick(/Lake/)]; ok(tap({ x: -10, y: F + 4, z: V.WALL.z }), "the wall behind the picture does the same"); await settle(); ok(stands() === "Lake" && p.dimension === nature, `a place on another island: ${stands()}`);
// the star, for what is still being built
world.setDynamicProperty("qol:zoo_pending", JSON.stringify([[-96, 32]])); p.location = { x: 0.5, y: F + 1, z: 0.5 }; globalThis.__answers = [pick(/Nature/), pick(/Lake/)]; U.openGuide(p); await settle();
ok(G.goalOf("a")?.title === "Lake" && stands() === "Plaza" && /still being built/.test(p.msgs.at(-1)), `not built yet: nobody is moved, the star leads: ${p.msgs.at(-1)}`);
const cfg = C.getCfg(p); ok(/★ §fLake §b\d+m [NESW]+/.test(M.contextLines(p, cfg, "", 0)), "and under the minimap: " + M.contextLines(p, cfg, "", 0).split("\n").at(-1));
const lake = G.goalOf("a"); p.location = { x: lake.x, y: lake.y, z: lake.z }; U.muralTick(); ok(!G.goalOf("a") && stands() === "Lake", "there: the star goes, and the line says Lake");
G.setGoal("a", lake); globalThis.__answers = [pick(/Leading Me/)]; U.openGuide(p); await settle(); ok(!G.goalOf("a"), "and it can be stopped"); world.setDynamicProperty("qol:zoo_pending", "[]");

// names and goals all over the zoo
ok(goals.length === p0.rooms.length + V.PLACES.length + Z.plan().safari.filter((r) => r.members.length).length + G.OUTSIDE.length, `${goals.length} goals: every scene, every door, the living ones, every place on Nature`);
const lost = goals.filter((q) => q.title !== "To Its Door" && q.title !== "Living Animals" && G.placeName(q.x, q.y, q.z, I.isle(q.isle).dim) !== q.title); ok(!lost.length, `whoever gets there reads its name: ${lost.map((q) => q.title + " > " + G.placeName(q.x, q.y, q.z, I.isle(q.isle).dim))}`);
ok(goals.every((q) => G.there(q, q)) && goals.every((q) => q.title.length < 27), "every goal can be reached, and its name fits a line"); ok(goals.every((q) => !/^New /.test(q.title)), "no name says New, there is no old one beside it");
ok(goals.every((q) => !q.ids.length || q.ids.some((i) => [...ZOO.mobs, ...ZOO.figures].find((m) => m.id === i))), "every animal's goal knows its animal");
const names = [[0, F + 1, 0], [0, F + 1, 180], [-86, F + 1, 82], [80, F + 1, -50], [-300, 70, -300], [300, 90, -300], [-300, 40, 300], [300, 60, 300], [-128, 40, 0]].map((q) => G.placeName(...q, "qol:zoo"));
ok(names.join() === "Plaza,Nature,Lake,Residence,Zoo: Overworld,Zoo: Mars,Zoo: Nether,Zoo: The End,Sewer", `names: ${names}`);
process.exit(bad ? 1 : 0);
