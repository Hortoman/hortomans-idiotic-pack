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
ok(at(110, F + 1, B.z0) === "air" && at(110, F, B.z0 - 1) === "smooth_stone" && B.z0 - 1 > L.TRACK.z1, "a door towards the race track, clear of it");
for (const n of [5, 10, 40, 80]) ok(X.spots(n).every((s) => s.x > B.pen.x0 && s.x < B.pen.x1 + 1 && s.z > B.front + 1 && s.z < B.z1 - 1 && at(s.x, s.y, s.z) === "air") && new Set(X.spots(n).map((s) => `${s.x},${s.z}`)).size === n, `${n} animals have a place each inside the pen`);
const eye = { y: F + 2.62, z: B.stand.z };
const SLOTS = 18, hung = Array.from({ length: SLOTS }, (_, n) => X.slot(n));
ok(hung.every((s) => [0, 2.8, -2.8].every((d) => at(s.x + d, s.y, B.board) === "black_concrete" && at(s.x + d, s.y + 0.36, B.board) === "black_concrete")), "every row hangs in front of the black panel");
ok(hung.every((a, i) => hung.every((b, j) => i === j || Math.abs(a.x - b.x) > 5.7 || Math.abs(a.y - b.y) > 0.38)), "and none over another");
ok(Math.atan2(X.slot(SLOTS - 1).y + 0.4 - eye.y, B.board - eye.z) < 32 * Math.PI / 180, "the whole board is in sight from the spot");

// the board's files
const src = readFileSync(BP + "/make_zoo_lab.py", "utf8");
ok(JSON.stringify(X.LABELS) === JSON.stringify(JSON.parse(src.match(/LABELS = (\[[^\]]*\])/)[1])) && src.includes(`HEADS = {"BODIES": [0, ${X.BODIES.join(", ")}], "ANIMALS": [0, ${X.ANIMALS.join(", ")}]}`), "the painted names and numbers are in the script's order");
const ent = json(BP + "/entities/lab_board.json")["minecraft:entity"], cl = json(RP + "/entity/lab_board.entity.json")["minecraft:client_entity"].description;
ok(ent.description.is_spawnable === false && ent.description.properties["qol:row"].range[1] === X.LABELS.length - 1, "the board is no animal of the zoo, and has a row for each name");
// run its own sums as the client does: frames of a 40 fps device with one long frame
const js = (m) => m.replaceAll("q.property('qol:go')", "go").replaceAll("q.delta_time", "dt").replaceAll("math.mod", "M.mod").replaceAll("math.", "Math.").replaceAll("v.", "v.");
const v = {}, frame = new Function("v", "go", "dt", "M", cl.scripts.pre_animation.map(js).join("\n")), M = { mod: (a, b) => a % b };
new Function("v", cl.scripts.initialize.join("\n"))(v);
const read = (k) => ["t", "o"].map((x) => v[`lab_c${k}${x}`]).map((x) => (x === 10 ? " " : x)).join(""), all = () => [1, 2, 3, 4, 5].map(read).join("|"), run = (go, fps, n = 100) => { for (let i = 0; i <= n; i++) frame(v, go, 1 / fps, M); };
run(0, 40); ok(all() === "  |  |  |  |  ", "a row that has not run is dark");
run(1, 60); run(6, 5); run(2, 40); ok(all() === "60|40|  |  |  ", `the empty hall, then the first group; what happens between two counts is in none: ${all()}`);
run(3, 7); frame(v, 6, 5, M); frame(v, 6, 0.5, M); run(4, 144); run(5, 21); run(6, 3); ok(all() === "60|40| 7|99|21", `five columns that stay, 99 at most: ${all()}`);
const kept = v.lab_n; run(5, 30, 3); frame(v, 5, 0, M); ok(v.lab_n === 3 && kept > 90, "a new count starts from nothing, and a frame without time does not count");
run(0, 50, 2); run(2, 30); run(4, 20); run(1, 50); run(3, 10); ok(all() === "50|30|10|20|  ", `states the device never saw do no harm: from 2 to 4, from 4 to 1: ${all()}`);
run(5, 40); run(1, 25); ok(read(1) === "25" && read(5) === "40", "nor a new test whose dark moment was missed");
run(7, 30, 300); ok(read(1) === "30", "live, it follows the frame rate");
const rc = json(RP + "/render_controllers/qol_lab_board.json").render_controllers["controller.render.qol_lab_board"], geo = json(RP + "/models/entity/qol_lab_board.geo.json")["minecraft:geometry"][0];
const parts = Object.assign({}, ...rc.part_visibility);
const lit = (digit) => { v.lab_c1o = digit; return "abcdefg".split("").filter((b) => new Function("v", "return " + parts["c1o" + b])(v)).join(""); };
ok(["abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg", ""].every((want, d) => lit(d) === want), "each digit lights its own bars, and none when dark");
ok(geo.bones.filter((b) => b.name !== "text").every((b) => parts[b.name]) && rc.arrays.textures["Array.names"].length === X.LABELS.length && Object.keys(cl.textures).length === X.LABELS.length, "every bar has its rule and every name its picture");

// what the tests put in
const own = new Set(readdirSync(BP + "/entities").map((f) => json(BP + "/entities/" + f)["minecraft:entity"].description.identifier));
const auto = X.stepsOf("auto"), herdRow = auto.find((s) => s.id === "qol:far_herd");
ok(auto.length === 15 && new Set(auto.map((s) => s.label)).size === 15 && auto.every((s) => X.LABELS.includes(s.label) && own.has(s.id)) && auto[0].label === "PLAIN BODY" && auto.at(-1).label === "PLAIN AGAIN", `fifteen rows of things that exist, the plain body first and last, about ${X.minutes("auto")} min`);
ok(auto.every((s, i) => (s === herdRow ? s.loads.join() === X.GROUPS.join() : s.loads === (X.LABELS.indexOf(s.label) <= 9 ? X.BODIES : X.ANIMALS)) && s.loads.length === X.COLUMNS - 1 && (s.map || s.label === "MAP OFF")), "each half of the board has the numbers its heading says");
ok(auto.every((s) => { const p = X.places(s); return p.length === s.loads.at(-1) && new Set(p.map((q) => `${q.x},${q.z}`)).size === p.length; }) && JSON.stringify(X.places(auto[0])) === JSON.stringify(X.places(auto[1])), "a place each, the same for every body");
const wide = (l) => Math.max(...l.map((q) => q.x)) - Math.min(...l.map((q) => q.x)); ok(wide(X.places(auto[0]).slice(0, 10)) > 12, "the first ten already stand all over the hall");
const one = X.stepsOf("one", "qol:kangaroo"); ok(one.length === 1 && one[0].id === "qol:kangaroo" && one[0].loads === X.ANIMALS, "one animal: a single row");
const SEVEN_AT = JSON.parse(readFileSync("./scripts/herds.js", "utf8").match(/SPOTS = (\[\[.*?\]\])/)[1]), heads = X.places(herdRow).flatMap((q) => SEVEN_AT.map(([a, b]) => ({ x: q.x + a, z: q.z + b })));
ok(heads.length === 35 && heads.every((s) => at(s.x, F + 1, s.z) === "air" && at(s.x, F, s.z) !== "air" && s.x > B.pen.x0 + 1 && s.x < B.pen.x1 && s.z > B.pen.z0 && s.z < B.z1 - 1) && heads.every((a, i) => heads.every((b, j) => i === j || Math.hypot(a.x - b.x, a.z - b.z) > 2)), "herd: five groups of seven, all inside the pen, on its floor, in free air and two blocks apart");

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
const heard = []; system.afterEvents = { scriptEventReceive: { subscribe: (f) => heard.push(f) } };
X.initLab();
const tend = globalThis.__intervals.at(-1)[0];
const boards = () => w.getEntities({ type: X.BOARD }), herd = () => w.getEntities({ tags: ["qolzoo_lab"] }).filter((e) => e.typeId !== X.BOARD);
tend(); ok(!boards().length, "nobody in the hall, nothing hung");
ok(!X.startTest(p) && /beside the platforms/.test(p.msgs.at(-1)), "it does not start from elsewhere");
p.location = { ...B.stand }; tend(); tend();
ok(boards().length === SLOTS && boards().every((e) => e.rot.y === 180 && e.tags.has("qolzoo_lab")) && boards()[0].props["qol:go"] === 7, "somebody in: eighteen rows hang once, facing the spot, the first one live");
ok(!/qolzoo_lab/.test(readFileSync("./scripts/zoo.js", "utf8")), "a rebuild of the zoo clears them like any exhibit");
wp["qol:zoo_pending"] = "[[96,96]]"; ok(!X.startTest(p) && /still being built/.test(p.msgs.at(-1)), "not while the zoo is being built"); wp["qol:zoo_pending"] = "[]";

const cfg = C.getCfg(p); cfg.minimap = false; cfg.giantMap = true; const maps = {}, seen = {}, saved = JSON.stringify(p.props), worldWas = JSON.stringify(wp), H = await import("./scripts/herds.js"), said = [];
const tickOnce = (ms = 50) => { system.currentTick++; clock += ms; globalThis.__timeouts?.splice(0).forEach((f) => f()); const l = globalThis.__intervals.at(-1); l[0](); };
const log = console.log; console.log = (t) => (String(t).startsWith("[lab]") ? said.push(t) : log(t));
refuse = "qol:solifuge"; p.playSound = (s) => said.push(s);
globalThis.__shown = []; globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /Automatic Test/.test(b)) })]; X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve();
ok(X.labState().run?.kind === "auto" && /screen on/.test(p.msgs.at(-1)), "one button at the post starts everything, and he is told to leave the screen on");
const rowOf = (label) => boards().find((e) => X.LABELS[e.props["qol:row"]] === label && e.location.y > F); let went = false, ticks = 0, between = 0, wrong = 0;
for (; ticks < 20000 && X.labState().run; ticks++) {
  const r = X.labState().run, s = r.steps[r.i], want = r.k ? s.loads[r.k - 1] : 0;
  if (r.measuring) {
    (seen[s.label] ??= [])[r.k] = herd().length; maps[s.label] = cfg.minimap || cfg.giantMap;
    if (rowOf(s.label).props["qol:go"] !== r.k + 1 || boards().filter((e) => e.props["qol:go"] > 0 && e.props["qol:go"] < 6).length !== 1) wrong++;
    if (s.id !== "qol:solifuge" && !(s.label === "BARYONYX" && r.k === 4) && herd().filter((e) => e.typeId === s.id && (s.build === undefined || e.props["qol:build"] === s.build)).length !== want) wrong++;
  } else if (!r.set && boards().some((e) => e.props["qol:go"] > 0 && e.props["qol:go"] < 6)) between++;
  if (s.label === "MORE FACES" && r.k === 2 && r.measuring && !went) { p.rot = { x: -6, y: 120 }; went = true; }
  if (s.label === "BARYONYX" && r.k === 4 && r.measuring) for (const e of herd().slice(38)) e.remove();
  tickOnce(s.label === "THERIZINO" && r.k === 4 ? 80 : 50);
}
const res = X.lastTest(p), by = (l) => res.rows.find((r) => r.l === l);
ok(!X.labState().run && !herd().length && ticks / 1200 <= X.minutes("auto") + 0.5 && ticks / 1200 > X.minutes("auto") - 1, `it ends by itself after ${(ticks / 1200).toFixed(1)} min, the hall empty`);
ok(res.rows.map((r) => r.l).join() === auto.map((s) => s.label).join() && !wrong && !between, `each column counted once with its number of things in the hall, and closed before they change: ${wrong} wrong, ${between} open`);
ok(seen["PLAIN BODY"].join() === "0,10,20,40,80" && seen.DIPROTODON.join() === "0,5,10,20,40" && seen["GROUPS 7 TO 35"].join() === "0,1,2,3,5" && seen["PLAIN AGAIN"].join() === "0,10,20,40,80" && seen.SOLIFUGE.join() === "0,0,0,0,0", `every row starts from the empty hall: ${JSON.stringify(seen)}`);
ok(Object.entries(maps).every(([l, on]) => on === (l !== "MAP OFF")) && !cfg.minimap && cfg.giantMap && JSON.stringify({ ...p.props, "qol:lab_last": undefined }) === saved && JSON.stringify(wp) === worldWas && !H.herdsOn(), "the map goes off for its row only and comes back; nothing is saved in the settings nor in the world, and the herds are still off");
ok(by("PLAIN BODY").tps > 19.5 && by("THERIZINO").tps > 12 && by("THERIZINO").tps < 13 && by("THERIZINO").gap === 80 && by("PLAIN BODY").gap === 50, `each row has its own figures: the slow one ran at ${by("THERIZINO").tps}, longest tick ${by("THERIZINO").gap} ms`);
ok(by("MORE FACES").mv && res.rows.filter((r) => r.mv).length === 1, "a row where the player looked away says so");
ok(by("BARYONYX").a === 38 && by("SOLIFUGE").s === 0 && /only 0 of 40 spawned/.test(X.labLines(p).join()) && /2 gone by the end/.test(X.labLines(p).join()), "animals that did not come or did not stay are told");
ok(/slowed down with §fTHERIZINO \(6\d%\)/.test(X.verdict(res.rows)) && /full speed/.test(X.verdict(res.rows.slice(0, 5))), "one sentence says which row was slow: " + X.verdict(res.rows));
ok(p.msgs.length < 12, `the chat stays short: ${p.msgs.length} lines`);
ok(boards().filter((e) => e.props["qol:go"] === 6 && e.location.y > F).length === 15 && boards().filter((e) => e.location.y < F).length === 0 && said.join() === "random.levelup", "the board keeps its fifteen rows; a sound says it is over, and nothing is said to a computer nobody asked for");
p.bar = ""; for (let i = 0; i < 2000; i++) tend(); ok(/One picture of this board/.test(p.bar) && boards().filter((e) => e.props["qol:go"] === 6).length === 15, "half an hour later it is all still there, and says what to do");
const qr = X.labQrPayload(p, "2.70.100"); ok(qr.startsWith("QOLP v=2.70.100 k=auto") && / ok=11/.test(qr) && / 13=.*w12/.test(qr) && qr.length <= Q.QR_MAX_BYTES, `the QR holds the rows with something to tell (${qr.length} bytes): ${qr}`);
const slow = { ...res, kind: "auto", device: { os: "Desktop", mem: 4, view: 96, gfx: "Deferred" }, rows: auto.map((s) => ({ l: s.label, n: 40, s: 40, a: 39, avg: 12.34, max: 100, tps: 11.1, gap: 1234, mv: true })) };
const q = mk("b", 0, 0); q.props["qol:lab_last"] = JSON.stringify(slow); const long = X.labQrPayload(q, "2.70.100"); ok(/ more=\d+$/.test(long) && long.length <= Q.QR_MAX_BYTES, `when all are bad, as many as fit and how many more (${long.length}): ${long}`); q.props["qol:lab_last"] = "{"; X.labForget("b"); ok(X.lastTest(q) === null && /none=1/.test(X.labQrPayload(q, "1")), "a broken record is no record");
refuse = ""; delete p.rot; p.rot = { x: -6, y: 0 };

// from a computer that listens
said.length = 0; const ask = (id, message, sourceEntity) => { for (const f of heard) f({ id, message, sourceEntity }); };
ask("qol:lab", "nonsense"); ok(!X.labState().run, "a word it does not know starts nothing"); ask("qol:lab", "auto"); ok(X.labState().run?.told === true, "a command with nobody behind it starts the test with whoever is in the hall");
for (let i = 0; i < 1200; i++) tickOnce(); ok(said.slice(0, 5).join() === "[lab] PLAIN BODY 0,[lab] -,[lab] PLAIN BODY 10,[lab] -,[lab] PLAIN BODY 20", `and it says aloud what is being measured: ${said.slice(0, 5)}`);

// stopping
X.startTest(p, "one", "qol:kangaroo"); while (X.labState().run.k < 2 || !X.labState().run.measuring) tickOnce();
ok(herd().length === 10 && herd().every((e) => e.typeId === "qol:kangaroo"), "more and more of one: ten in the third column");
ok(boards().filter((e) => e.location.y > F).map((e) => X.LABELS[e.props["qol:row"]]).join() === "NOW,YOUR ANIMAL,ANIMALS", "only the rows with something to say hang in sight");
folk = [p, q]; q.location = { ...B.stand }; ok(!X.startTest(q) && /Somebody else/.test(q.msgs.at(-1)), "one test at a time"); folk = [p];
X.startTest(p, "one", "qol:kangaroo"); tickOnce();
p.location = { x: 0, y: F + 1, z: 0 }; tickOnce(); ok(!X.labState().run && !herd().length && !cfg.minimap && cfg.giantMap && /you left/.test(p.msgs.at(-1)), "walking out stops it, clears the hall and gives the map back");
p.location = { ...B.stand }; X.startTest(p); p.isValid = false; X.labForget("a"); ok(!X.labState().run && !herd().length, "so does leaving the game"); p.isValid = true;

// the land outside
const T = await import("./scripts/zoo_terrain.js"); let asked = 0; const areas = w.runCommand; w.runCommand = (c) => { if (c.startsWith("tickingarea add")) asked++; return areas(c); };
const plan = Z.plan(); T.terrainReset(); T.terrainTick(w, [p], plan); ok(asked > 0 && T.terrainBusy(), "a piece of land is being made as he arrives");
X.startTest(p); for (let i = 0; i < 400; i++) { system.currentTick++; clock += 50; globalThis.__intervals.at(-1)[0](); } ok(!X.labState().run.measuring && X.labState().run.i === 0 && /land outside/.test(p.bar), "the first row waits for it");
T.terrainReset(); T.holdTerrain(true); asked = 0; T.terrainTick(w, [p], plan); ok(!asked, "no new land during a test");
for (let i = 0; i < 230; i++) tickOnce(); ok(X.labState().run.measuring, "then it measures");
p.location = { x: 0, y: F + 1, z: 0 }; tickOnce(); p.location = { ...B.stand }; T.terrainTick(w, [p], plan); ok(!X.labState().run && asked > 0, "and the land goes on afterwards"); T.terrainReset(); w.runCommand = areas; p.location = { ...B.stand };

// by hand, and the way here
const KANGAROO = X.familyName(ZD.ZOO.mobs.find((m) => m.id === "qol:kangaroo").family), FAMILY_OF = new RegExp("^§f§l" + KANGAROO);
globalThis.__shown = [];
globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /By Hand/.test(b)) }), (f) => ({ selection: f.buttons.findIndex((b) => FAMILY_OF.test(b)) }), (f) => ({ selection: f.buttons.indexOf("Kangaroo") })]; globalThis.__modalAnswers = [() => ({ formValues: [25] })];
X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve();
ok(herd().length === 25 && X.labState().byHand.n === 25, "by hand: 25 kangaroos stay");
globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /Last Results/.test(b)) }), (f) => ({ selection: f.buttons.findIndex((b) => /QR Code/.test(b)) })]; globalThis.__shown = [];
X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve();
const pages = globalThis.__shown; ok(pages[0].buttons.some((b) => /Empty the Hall§r\n§725 × Kangaroo/.test(b)) && /Last test/.test(pages[0].body) && /PLAIN BODY/.test(pages[1].body) && /Device/.test(pages[1].body) && /QR/.test(pages[2].title), `the post says what is in the hall and how the last test went, then the page, then its QR: ${pages.map((f) => f.title)}`);
globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /By Hand/.test(b)) }), (f) => ({ selection: f.buttons.findIndex((b) => /The same as before/.test(b)) })]; globalThis.__modalAnswers = [() => ({ formValues: [3] })];
X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve(); ok(herd().length === 3 && herd()[0].typeId === "qol:kangaroo", "the animal of the last time is one tap away");
folk = []; for (let i = 0; i < 5; i++) tend(); ok(!herd().length && !X.labState().byHand, "and go when nobody is left in the hall");
folk = [p]; p.location = { x: 0.5, y: F + 1, z: 0.5 }; wp["qol:zoo_pending"] = "[[96,96]]"; X.testFromAnywhere(p);
for (let i = 0; i < 30; i++) { system.currentTick += 1000; tend(); } ok(X.labState().waiting === 1 && !X.labState().run && p.location.x < 1, "while the zoo is built it waits, however long");
wp["qol:zoo_pending"] = "[]"; ok(X.labState().waiting === 1 && !X.labState().run, "from the hub it is only asked for");
tend(); tend(); ok(X.labState().run?.player === p && X.labState().run.kind === "auto" && Math.abs(p.location.x - B.stand.x) < 1, "then it goes to the hall and starts by itself");
let use = 0; const ev = { block: { typeId: X.POST }, player: p, cancel: false }; for (const f of __subs["before.playerInteractWithBlock"] ?? []) { f(ev); use++; } ok(use && ev.cancel, "a tap on the post opens it");
process.exit(bad ? 1 : 0);
