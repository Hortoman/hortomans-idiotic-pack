// The zoo's performance hall: where it stands, the test that runs by itself, the board, and what is left of it.
import { readFileSync, readdirSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system, __subs } from "@minecraft/server";
let clock = 5000; Date.now = () => clock;
const X = await import("./scripts/zoo_lab.js"), ZD = await import("./scripts/zoo_data.js"), L = await import("./scripts/zoo_land.js"), Z = await import("./scripts/zoo.js"), C = await import("./scripts/config.js"), Q = await import("./scripts/diag_qr.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const B = L.LAB, F = L.FLOOR, RP = process.env.QOL_RP, BP = process.env.QOL_BP, json = (p) => JSON.parse(readFileSync(p, "utf8"));

// the hall
const map = new Map();
for (const [x0, y0, z0, x1, y1, z1, t] of L.grounds()) for (let x = Math.max(x0, 90); x <= Math.min(x1, 127); x++) for (let z = Math.max(z0, 78); z <= Math.min(z1, 127); z++) for (let y = Math.max(y0, F); y <= Math.min(y1, F + 20); y++) map.set(`${x},${y},${z}`, t.split(" ")[0]);
const at = (x, y, z) => map.get(`${Math.floor(x)},${Math.floor(y)},${Math.floor(z)}`) ?? "air";
ok(at(B.post.x, B.post.y, B.post.z) === X.POST && at(B.stand.x, F + 1, B.stand.z) === "air" && at(B.stand.x, F, B.stand.z) !== "air", "the post stands in the hall, and there is floor and room where the player stands");
let holes = 0;
for (let x = B.x0; x <= B.x1; x++) for (let z = B.front; z <= B.z1; z++) { if (at(x, F + B.high, z) === "air") holes++; if (x === B.x0 || x === B.x1 || z === B.z1) for (let y = F + 1; y < F + B.high; y++) if (at(x, y, z) === "air") holes++; }
for (let x = B.x0 + 2; x <= B.x1 - 2; x++) for (let y = F + 1; y < F + B.high; y++) if (at(x, y, B.front) !== "barrier") holes++;
ok(!holes, `the pen is closed on every side and above: ${holes} holes`);
ok(at(110, F + 1, B.z0) === "air" && at(110, F, B.z0 - 3) === "smooth_stone" && B.z0 - 4 > L.TRACK.z1, "a door towards the race track, clear of it");
for (const n of [5, 10, 40]) ok(X.spots(n).every((s) => s.x > B.pen.x0 && s.x < B.pen.x1 + 1 && s.z > B.front + 1 && s.z < B.z1 - 1 && at(s.x, s.y, s.z) === "air") && new Set(X.spots(n).map((s) => `${s.x},${s.z}`)).size === n, `${n} animals have a place each inside the pen`);
const eye = { y: F + 2.62, z: B.stand.z };
ok(Array.from({ length: 14 }, (_, n) => X.slot(n)).every((s) => at(s.x, s.y, B.board) === "black_concrete" && at(s.x + 2.8, s.y + 0.5, B.board) === "black_concrete" && at(s.x - 2.8, s.y + 0.5, B.board) === "black_concrete"), "every row hangs in front of the black panel");
ok(Math.atan2(X.slot(13).y + 0.56 - eye.y, B.board - eye.z) < 32 * Math.PI / 180, "the whole board is in sight from the spot");

// the board's files
const src = readFileSync(BP + "/make_zoo_lab.py", "utf8");
ok(JSON.stringify(X.LABELS) === JSON.stringify(JSON.parse(src.match(/LABELS = (\[[^\]]*\])/)[1])), "the painted names are in the script's order");
const ent = json(BP + "/entities/lab_board.json")["minecraft:entity"], cl = json(RP + "/entity/lab_board.entity.json")["minecraft:client_entity"].description;
ok(ent.description.is_spawnable === false && ent.description.properties["qol:row"].range[1] === X.LABELS.length - 1, "the board is no animal of the zoo, and has a row for each name");
// run its own sums as the client does: frames of a 40 fps device with one long frame
const js = (m) => m.replaceAll("q.property('qol:go')", "go").replaceAll("q.delta_time", "dt").replaceAll("math.mod", "M.mod").replaceAll("math.", "Math.").replaceAll("v.", "v.");
const v = {}, frame = new Function("v", "go", "dt", "M", cl.scripts.pre_animation.map(js).join("\n")), M = { mod: (a, b) => a % b };
new Function("v", cl.scripts.initialize.join("\n"))(v);
const read = (...k) => k.map((x) => (v["lab_" + x] === 10 ? " " : v["lab_" + x])).join("");
frame(v, 0, 0.025, M); ok(read("f2", "f1", "f0", "w2", "w1", "w0", "s1", "s0").trim() === "", "a row that has not run is dark");
for (let i = 0; i < 396; i++) frame(v, 1, 0.025, M); frame(v, 1, 0.1, M);
frame(v, 2, 5, M); frame(v, 2, 0.5, M);
ok(read("f2", "f1", "f0") === " 40" && read("w2", "w1", "w0") === "100" && read("s1", "s0") === "10", `397 frames in 10 s read 40 a second, worst 100 ms, 10 s, and stay after: ${read("f2", "f1", "f0")}|${read("w2", "w1", "w0")}|${read("s1", "s0")}`);
frame(v, 1, 0, M); ok(v.lab_n === 397, "a frame without time does not count");
frame(v, 0, 0.02, M); frame(v, 1, 0.02, M); ok(v.lab_n === 1, "a new test starts from nothing");
for (let i = 0; i < 300; i++) frame(v, 3, 1 / 30, M); ok(read("f2", "f1", "f0") === " 30" && read("s1", "s0").trim() === "", "live, it follows the frame rate");
const rc = json(RP + "/render_controllers/qol_lab_board.json").render_controllers["controller.render.qol_lab_board"], geo = json(RP + "/models/entity/qol_lab_board.geo.json")["minecraft:geometry"][0];
const parts = Object.assign({}, ...rc.part_visibility);
const lit = (digit) => { v.lab_f0 = digit; return "abcdefg".split("").filter((b) => new Function("v", "return " + parts["f0" + b])(v)).join(""); };
ok(["abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg", ""].every((want, d) => lit(d) === want), "each digit lights its own bars, and none when dark");
ok(geo.bones.filter((b) => b.name !== "text").every((b) => parts[b.name]) && rc.arrays.textures["Array.names"].length === X.LABELS.length && Object.keys(cl.textures).length === X.LABELS.length, "every bar has its rule and every name its picture");

// what the tests put in
const own = new Set(readdirSync(BP + "/entities").map((f) => json(BP + "/entities/" + f)["minecraft:entity"].description.identifier));
for (const k of ["all", "one", "cost"]) {
  const st = X.stepsOf(k, "qol:kangaroo");
  ok(st.length <= 11 && st.every((s) => X.LABELS.includes(s.label)) && !st[0].ids.length && !st.at(-1).ids.length, `${k}: ${st.length} rows, the empty hall first and last, about ${X.minutes(k)} min`);
  ok(st.every((s) => s.ids.every((i) => i === "minecraft:cow" || own.has(i)) && (!/^\d/.test(s.label) || (/GROUPS/.test(s.label) ? parseInt(s.label) + 4 : parseInt(s.label)) === s.ids.length)), `${k}: every animal exists, as many as the row says`);
}

const SEVEN_AT = JSON.parse(readFileSync("./scripts/herds.js", "utf8").match(/SPOTS = (\[\[.*?\]\])/)[1]), mixed = X.stepsOf("cost")[2], heads = mixed.at.flatMap((q, i) => (mixed.ids[i] === "qol:far_herd" ? SEVEN_AT.map(([a, b]) => ({ x: q.x + a, z: q.z + b })) : [q]));
ok(heads.length === 33 && heads.every((s) => at(s.x, F + 1, s.z) === "air" && at(s.x, F + 2, s.z) === "air" && at(s.x, F, s.z) !== "air" && s.x > B.pen.x0 + 1 && s.x < B.pen.x1 && s.z > B.pen.z0 && s.z < B.z1 - 1) && heads.every((a, i) => heads.every((b, j) => i === j || Math.hypot(a.x - b.x, a.z - b.z) > 2)), "herd: 5 real ones and 4 groups of seven, all inside the pen, on its floor, in free air and two blocks apart");

// a whole run
const w = new World(); w.id = "qol:zoo"; w.runCommand = () => ({}); globalThis.__dim = w; world.getDimension = () => w;
for (const [k, t] of map) { const [x, y, z] = k.split(",").map(Number); if (t !== "air") w.fill(x, y, z, x, y, z, t); else w.fill(x, y, z, x, y, z, "minecraft:air"); }
const spawn = w.spawnEntity.bind(w); let refuse = "";
w.spawnEntity = (id, l) => { if (id === refuse) throw new Error("no"); const e = spawn(id, l); e.props = {}; e.getProperty = (k) => e.props[k]; e.setProperty = (k, x) => { e.props[k] = x; }; e.setRotation = (r) => { e.rot = r; }; e.addEffect = () => {}; return e; };
w.getEntities = ({ type, tags } = {}) => w.ents.filter((e) => e.isValid && (!type || e.typeId === type) && (!tags || tags.every((t) => e.tags.has(t))));
const wp = {}; world.getDynamicProperty = (k) => wp[k]; world.setDynamicProperty = (k, x) => { wp[k] = x; };
wp["qol:zoo_built"] = Z.signature();
const mk = (id, x, z) => { const p = mkPlayer(id, w, x, z); p.isValid = true; p.location.y = F + 1; p.rot = { x: -6, y: 0 }; p.getRotation = () => p.rot; p.teleport = (l, o) => { p.location = { x: l.x, y: l.y, z: l.z }; p.dimension = o?.dimension ?? p.dimension; if (o?.rotation) p.rot = o.rotation; }; return p; };
const p = mk("a", 0, 0); let folk = [p]; world.getAllPlayers = () => folk;
X.initLab();
const tend = globalThis.__intervals.at(-1)[0];
const boards = () => w.getEntities({ type: X.BOARD }), herd = () => w.getEntities({ tags: ["qolzoo_lab"] }).filter((e) => e.typeId !== X.BOARD);
tend(); ok(!boards().length, "nobody in the hall, nothing hung");
ok(!X.startTest(p) && /beside the platforms/.test(p.msgs.at(-1)), "it does not start from elsewhere");
p.location = { ...B.stand }; tend(); tend();
ok(boards().length === 14 && boards().every((e) => e.rot.y === 180 && e.tags.has("qolzoo_lab")) && boards()[0].props["qol:go"] === 3, "somebody in: fourteen rows hang once, facing the spot, the first one live");
ok(!/qolzoo_lab/.test(readFileSync("./scripts/zoo.js", "utf8")), "a rebuild of the zoo clears them like any exhibit");
wp["qol:zoo_pending"] = "[[96,96]]"; ok(!X.startTest(p) && /still being built/.test(p.msgs.at(-1)), "not while the zoo is being built"); wp["qol:zoo_pending"] = "[]";

const cfg = C.getCfg(p); cfg.minimap = false; cfg.giantMap = true; const maps = [], most = [], saved = JSON.stringify(p.props);
const tickOnce = (ms = 50) => { system.currentTick++; clock += ms; globalThis.__timeouts?.splice(0).forEach((f) => f()); const l = globalThis.__intervals.at(-1); l[0](); };
refuse = "qol:solifuge";
ok(X.startTest(p), "it starts on the spot");
let seen = -1, went = false;
for (let t = 0; t < 9 * 260 + 150 && X.labState().run; t++) {
  const r = X.labState().run;
  if (r.i !== seen) { seen = r.i; maps.push(cfg.minimap || cfg.giantMap); most.push(herd().length); p.location = { ...p.location }; }
  if (seen === 3 && r.measuring && !went) { p.rot = { x: -6, y: 120 }; went = true; }
  if (seen === 5 && r.measuring) for (const e of herd().slice(8)) e.remove();
  tickOnce(seen === 7 ? 80 : 50);
}
const res = X.lastTest(p);
ok(!X.labState().run && res.rows.length === 9 && most.join() === "0,0,10,10,10,10,0,27,0", `nine steps, the right animals in each, then an empty hall: ${most}`);
ok(maps.join() === "true,false,true,true,true,true,true,true,true" && !cfg.minimap && cfg.giantMap && JSON.stringify({ ...p.props, "qol:lab_last": undefined }) === saved, "the map goes off for its row only, comes back, and nothing is saved in the settings");
ok(res.rows[0].tps > 19.5 && res.rows[7].tps > 12 && res.rows[7].tps < 13 && res.rows[7].gap === 80 && res.rows[0].gap === 50, `each row has its own figures: the slow one ran at ${res.rows[7].tps}, longest tick ${res.rows[7].gap} ms`);
ok(res.rows[3].mv && res.rows.filter((r) => r.mv).length === 1, "a row where the player looked away says so");
ok(res.rows[5].a === 8 && res.rows[6].s === 0 && /only 0 of 10 spawned/.test(X.labLines(p).join()) && /2 gone by the end/.test(X.labLines(p).join()), "animals that did not come or did not stay are told");
ok(/slowed down with §f30 MIXED \(6\d%\)/.test(X.verdict(res.rows)) && /full speed/.test(X.verdict(res.rows.slice(0, 5))), "one sentence says which step was slow: " + X.verdict(res.rows));
ok(p.msgs.length < 12, `the chat stays short: ${p.msgs.length} lines`);
ok(boards().filter((e) => e.props["qol:go"] === 2).length === 9 && p.msgs.some((m) => /picture of the board/.test(m)), "the board keeps its nine answers, and he is told to take the picture");
const qr = X.labQrPayload(p, "2.70.100"); ok(qr.startsWith("QOLP v=2.70.100 k=all") && / 9=/.test(qr) && qr.length <= Q.QR_MAX_BYTES, `the QR holds every row (${qr.length} bytes): ${qr}`);
const slow = { ...res, kind: "one", id: "qol:look_therizinosaurus_canon", device: { os: "Desktop", mem: 4, view: 96, gfx: "Deferred" }, rows: X.stepsOf("one", "x").map((s) => ({ l: s.label, n: 40, s: 40, a: 39, avg: 12.34, max: 100, tps: 11.1, gap: 1234, mv: true })) };
const q = mk("b", 0, 0); q.props["qol:lab_last"] = JSON.stringify(slow); ok(/ 9=/.test(X.labQrPayload(q, "2.70.100")), "even a long one"); q.props["qol:lab_last"] = "{"; X.labForget("b"); ok(X.lastTest(q) === null && /none=1/.test(X.labQrPayload(q, "1")), "a broken record is no record");

// what costs, from the post
refuse = ""; const before = { world: JSON.stringify(wp), pack: JSON.stringify({ ...p.props, "qol:lab_last": undefined }), maps: [cfg.minimap, cfg.giantMap] }, H = await import("./scripts/herds.js"), kinds = [];
globalThis.__shown = []; globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /What Costs/.test(b)) })]; X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve();
ok(X.labState().run?.kind === "cost", "one button at the post starts it"); seen = -1; let ticks = 0;
for (; ticks < 4000 && X.labState().run; ticks++) { const r = X.labState().run; if (r.i !== seen) { seen = r.i; kinds.push([herd().filter((e) => /diprotodon/.test(e.typeId)).length, herd().filter((e) => e.typeId === "qol:far_herd").length, herd().filter((e) => e.typeId === "qol:cost_body").length].join("+")); } tickOnce(); }
ok(kinds.join() === "0+0+0,30+0+0,5+4+0," + "0+0+30,".repeat(7) + "0+0+0" && ticks < 3200, `empty, thirty real, five and four groups, seven builds, empty, in ${ticks / 20} s: ${kinds}`);
ok(!herd().length && !H.herdsOn() && JSON.stringify(wp) === before.world && JSON.stringify({ ...p.props, "qol:lab_last": undefined }) === before.pack && cfg.minimap === before.maps[0] && cfg.giantMap === before.maps[1], "afterwards the hall is empty, the map is his own again, the herds are still off and nothing is saved in the world");
ok(boards().filter((e) => e.props["qol:go"] === 2).map((e) => X.LABELS[e.props["qol:row"]]).join() === "EMPTY HALL,30 DIPROTODON,5 AND 4 GROUPS,PLAIN BODY,MORE FACES,MORE BOXES,MORE BONES,HOLES,BIG SHEET,BACKS CUT,EMPTY AGAIN", "its eleven answers hang together on the board"); ok(/k=cost/.test(X.labQrPayload(p, "1")) && X.labQrPayload(p, "1").length <= Q.QR_MAX_BYTES && /What costs/.test(X.labLines(p)[0]), "and the results page and the QR say which test it was");

// stopping
refuse = ""; X.startTest(p, "one", "qol:kangaroo"); for (let i = 0; i < 140 + 270 * 2; i++) tickOnce();
ok(herd().length === 10 && herd().every((e) => e.typeId === "qol:kangaroo"), "more and more of one: ten in the third step");
ok(boards().filter((e) => e.location.y < F).length === 4, "rows with nothing to say wait under the floor");
folk = [p, q]; q.location = { ...B.stand }; ok(!X.startTest(q) && /Somebody else/.test(q.msgs.at(-1)), "one test at a time");
X.startTest(p, "cost"); for (let i = 0; i < 140 + 270 * 5; i++) tickOnce();
ok(herd().length === X.CROWD && herd().every((e) => e.typeId === "qol:cost_body" && e.props["qol:build"] === 2), "what costs: the sixth row holds the third build of the test body");
X.startTest(p, "one", "qol:kangaroo"); tickOnce();
p.location = { x: 0, y: F + 1, z: 0 }; tickOnce(); ok(!X.labState().run && !herd().length && !cfg.minimap && cfg.giantMap && /you left/.test(p.msgs.at(-1)), "walking out stops it, clears the hall and gives the map back");
p.location = { ...B.stand }; X.startTest(p); p.isValid = false; X.labForget("a"); ok(!X.labState().run && !herd().length, "so does leaving the game"); p.isValid = true;

// the land outside
const T = await import("./scripts/zoo_terrain.js"); let asked = 0; const areas = w.runCommand; w.runCommand = (c) => { if (c.startsWith("tickingarea add")) asked++; return areas(c); };
const plan = Z.plan(); T.terrainReset(); T.terrainTick(w, [p], plan); ok(asked > 0 && T.terrainBusy(), "a piece of land is being made as he arrives");
X.startTest(p); for (let i = 0; i < 400; i++) { system.currentTick++; clock += 50; globalThis.__intervals.at(-1)[0](); } ok(!X.labState().run.measuring && X.labState().run.i === 0 && /land outside/.test(p.bar), "the first row waits for it");
T.terrainReset(); T.holdTerrain(true); asked = 0; T.terrainTick(w, [p], plan); ok(!asked, "no new land during a test");
for (let i = 0; i < 260; i++) tickOnce(); ok(X.labState().run.measuring, "then it measures");
p.location = { x: 0, y: F + 1, z: 0 }; tickOnce(); p.location = { ...B.stand }; T.terrainTick(w, [p], plan); ok(!X.labState().run && asked > 0, "and the land goes on afterwards"); T.terrainReset(); w.runCommand = areas; p.location = { ...B.stand };

// by hand, and the way here
const KANGAROO = X.familyName(ZD.ZOO.mobs.find((m) => m.id === "qol:kangaroo").family), FAMILY_OF = new RegExp("^§f§l" + KANGAROO);
globalThis.__shown = [];
globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /By Hand/.test(b)) }), (f) => ({ selection: f.buttons.findIndex((b) => FAMILY_OF.test(b)) }), (f) => ({ selection: f.buttons.indexOf("Kangaroo") })]; globalThis.__modalAnswers = [() => ({ formValues: [25] })];
X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve();
ok(herd().length === 25 && X.labState().byHand.n === 25, "by hand: 25 kangaroos stay");
globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /Last Results/.test(b)) }), (f) => ({ selection: f.buttons.findIndex((b) => /QR Code/.test(b)) })]; globalThis.__shown = [];
X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve();
const pages = globalThis.__shown; ok(pages[0].buttons.some((b) => /Empty the Hall§r\n§725 × Kangaroo/.test(b)) && /Last test/.test(pages[0].body) && /EMPTY HALL/.test(pages[1].body) && /Device/.test(pages[1].body) && /QR/.test(pages[2].title), `the post says what is in the hall and how the last test went, then the page, then its QR: ${pages.map((f) => f.title)}`);
globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /By Hand/.test(b)) }), (f) => ({ selection: f.buttons.findIndex((b) => /The same as before/.test(b)) })]; globalThis.__modalAnswers = [() => ({ formValues: [3] })];
X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve(); ok(herd().length === 3 && herd()[0].typeId === "qol:kangaroo", "the animal of the last time is one tap away");
folk = []; for (let i = 0; i < 5; i++) tend(); ok(!herd().length && !X.labState().byHand, "and go when nobody is left in the hall");
folk = [p]; p.location = { x: 0.5, y: F + 1, z: 0.5 }; wp["qol:zoo_pending"] = "[[96,96]]"; X.testFromAnywhere(p);
for (let i = 0; i < 30; i++) { system.currentTick += 1000; tend(); } ok(X.labState().waiting === 1 && !X.labState().run && p.location.x < 1, "while the zoo is built it waits, however long");
wp["qol:zoo_pending"] = "[]"; ok(X.labState().waiting === 1 && !X.labState().run, "from the hub it is only asked for");
tend(); tend(); ok(X.labState().run?.player === p && X.labState().run.kind === "cost" && Math.abs(p.location.x - B.stand.x) < 1, "then it goes to the hall and starts by itself");
let use = 0; const ev = { block: { typeId: X.POST }, player: p, cancel: false }; for (const f of __subs["before.playerInteractWithBlock"] ?? []) { f(ev); use++; } ok(use && ev.cancel, "a tap on the post opens it");
process.exit(bad ? 1 : 0);
