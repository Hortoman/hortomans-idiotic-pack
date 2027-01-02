// The test hall: where it stands, the test that runs by itself, the board, and what is left of it.
import { readFileSync, readdirSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system, __subs } from "@minecraft/server";
let clock = 5000; Date.now = () => clock;
const X = await import("./scripts/zoo_lab.js"), ZD = await import("./scripts/zoo_data.js"), L = await import("./scripts/zoo_land.js"), Z = await import("./scripts/zoo.js"), C = await import("./scripts/config.js"), Q = await import("./scripts/diag_qr.js");
const I = await import("./scripts/zoo_isles.js"), E = await import("./scripts/zoo_isle.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const B = L.LAB, F = L.FLOOR, RP = process.env.QOL_RP, BP = process.env.QOL_BP, json = (p) => JSON.parse(readFileSync(p, "utf8"));

// the hall
const map = new Map();
for (const [x0, y0, z0, x1, y1, z1, t] of I.TESTS.ops()) for (let x = Math.max(x0, 90); x <= Math.min(x1, 127); x++) for (let z = Math.max(z0, 78); z <= Math.min(z1, 127); z++) for (let y = Math.max(y0, F); y <= Math.min(y1, F + 20); y++) map.set(`${x},${y},${z}`, t.split(" ")[0]);
const at = (x, y, z) => map.get(`${Math.floor(x)},${Math.floor(y)},${Math.floor(z)}`) ?? "air";
ok(at(B.post.x, B.post.y, B.post.z) === X.POST && at(B.stand.x, F + 1, B.stand.z) === "air" && at(B.stand.x, F, B.stand.z) !== "air", "the post stands in the hall, and there is floor and room where the player stands");
let holes = 0;
for (let x = B.x0; x <= B.x1; x++) for (let z = B.front; z <= B.z1; z++) { if (at(x, F + B.high, z) === "air") holes++; if (x === B.x0 || x === B.x1 || z === B.z1) for (let y = F + 1; y < F + B.high; y++) if (at(x, y, z) === "air") holes++; }
for (let x = B.x0 + 2; x <= B.x1 - 2; x++) for (let y = F + 1; y < F + B.high; y++) if (at(x, y, B.front) !== "barrier") holes++;
ok(!holes, `the pen is closed on every side and above: ${holes} holes`);
ok(at(110, F + 1, B.z0) === "air" && at(110, F, B.z0 - 1) === "smooth_stone", "a door to the north, with a path before it");
for (const n of [5, 10, 40, 80]) ok(X.spots(n).every((s) => s.x > B.pen.x0 && s.x < B.pen.x1 + 1 && s.z > B.front + 1 && s.z < B.z1 - 1 && at(s.x, s.y, s.z) === "air") && new Set(X.spots(n).map((s) => `${s.x},${s.z}`)).size === n, `${n} animals have a place each inside the pen`);
const eye = { y: F + 2.62, z: B.stand.z };
const SLOTS = 17, hung = Array.from({ length: SLOTS }, (_, n) => X.slot(n));
ok(hung.every((s) => [0, 3.15, -3.15].every((d) => at(s.x + d, s.y, B.board) === "black_concrete" && at(s.x + d, s.y + 0.41, B.board) === "black_concrete")), "every row hangs in front of the black panel");
ok(hung.every((a, i) => hung.every((b, j) => i === j || (!i && j === 8) || (i === 8 && !j) || Math.abs(a.x - b.x) > 6.35 || Math.abs(a.y - b.y) > 0.45)), "and none over another; only the live one takes a place that is another's");
ok(Math.atan2(X.slot(SLOTS - 1).y + 0.4 - eye.y, B.board - eye.z) < 32 * Math.PI / 180, "the whole board is in sight from the spot");

// the board's files
const src = readFileSync(BP + "/make_zoo_lab.py", "utf8");
ok(JSON.stringify(X.LABELS) === JSON.stringify(JSON.parse(src.match(/LABELS = (\[[^\]]*\])/)[1])) && src.includes(`"THIS MANY": ${JSON.stringify(X.ANIMALS.map(String)).replaceAll(",", ", ")}`) && src.includes('"MS A FRAME": ["OLD", "NEW", "NEW", "OLD"]'), "the painted names and numbers are in the script's order");
const ent = json(BP + "/entities/lab_board.json")["minecraft:entity"], cl = json(RP + "/entity/lab_board.entity.json")["minecraft:client_entity"].description;
ok(ent.description.is_spawnable === false && ent.description.properties["qol:row"].range[1] === X.LABELS.length - 1, "the board is no animal of the zoo, and has a row for each name");
// run its own sums as the client does
const js = (m) => m.replaceAll("q.property('qol:go')", "go").replaceAll("q.delta_time", "dt").replaceAll("math.mod", "M.mod").replaceAll("math.", "Math.");
const v = {}, frame = new Function("v", "go", "dt", "M", cl.scripts.pre_animation.map(js).join("\n")), M = { mod: (a, b) => a % b };
const rc = json(RP + "/render_controllers/qol_lab_board.json").render_controllers["controller.render.qol_lab_board"], geo = json(RP + "/models/entity/qol_lab_board.geo.json")["minecraft:geometry"][0];
const parts = Object.assign({}, ...rc.part_visibility), on = (k) => new Function("v", "return " + parts[k])(v);
const SEG = { abcdef: 0, bc: 1, abdeg: 2, abcdg: 3, bcfg: 4, acdfg: 5, acdefg: 6, abc: 7, abcdefg: 8, abcdfg: 9, "": "" };
new Function("v", cl.scripts.initialize.join("\n"))(v);
const digit = (k, d) => SEG["abcdefg".split("").filter((b) => on(`c${k}${d}${b}`)).join("")], read = (k) => `${digit(k, "h")}${digit(k, "t")}${on(`c${k}p`) ? "." : ""}${digit(k, "o")}`, all = () => [1, 2, 3, 4].map(read).join("|");
const run = (go, ms, secs = 5) => { for (let t = 0; t <= secs * 1000; t += ms) frame(v, go, ms / 1000, M); };
run(0, 25); ok(all() === "|||", "a row that has not run is dark");
run(1, 16.67); run(9, 200); run(2, 23.44); ok(all() === "16.7|23.4||", `milliseconds a frame, in tenths; what happens between two counts is in none: ${all()}`);
run(3, 142.4); frame(v, 9, 0.2, M); frame(v, 9, 0.5, M); run(4, 8.33); run(9, 300); ok(all() === "16.7|23.4|142|8.3", `from 100 on without tenths, and under 10: ${all()}`);
run(2, 50, 2); ok(read(2) === "23.4", "a count of less than three seconds is not written"); run(2, 50, 2); ok(read(2) === "50.0", "a longer one is");
const kept = v.lab_n; run(3, 30, 0.1); frame(v, 3, 0, M); ok(v.lab_n < 5 && kept > 30, "a new count starts from nothing, and a frame without time does not count");
run(0, 20, 0.1); run(2, 30); run(4, 20); run(1, 50); run(3, 10); ok(all() === "50.0|30.0|10.0|20.0", `states the device never saw do no harm: ${all()}`);
run(5, 17, 1); frame(v, 5, 0.0871, M); run(5, 17, 4); frame(v, 6, 0.4, M); run(6, 17); frame(v, 6, 0.3126, M); run(7, 1200, 9); ok(all() === "87.1|313|999|20.0", `the longest frame of a count, not of the change before it: ${all()}`);
run(0, 20, 0.1); run(10, 40, 9); ok(read(1) === "25.0", `live, it is frames a second: ${read(1)}`);
v.lab_c1t = 10; ok(["h", "t", "o"].every((d) => [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].every((n) => { v[`lab_c3${d}`] = n; return digit(3, d) === n; })), "each digit lights its own bars");
ok(geo.bones.filter((b) => b.name !== "text").every((b) => parts[b.name]) && rc.arrays.textures["Array.names"].length === X.LABELS.length && Object.keys(cl.textures).length === X.LABELS.length, "every bar has its rule and every name its picture");
ok(cl.scripts.pre_animation.concat(Object.values(parts)).every((m) => (String(m).match(/[a-z_]+(?=\()/g) ?? []).every((f) => ["property", "max", "min", "round", "floor", "mod"].includes(f))), "only sums that a phone has already shown to work");

// what the tests put in
const own = new Set(readdirSync(BP + "/entities").map((f) => json(BP + "/entities/" + f)["minecraft:entity"].description.identifier));
const auto = X.stepsOf("auto"), order = X.planOf(auto), row = (l) => auto.find((q) => q.label === l), sum = (c) => c.of.map((g) => `${g.n} ${g.id} ${g.build ?? ""}${c.map ? " map" : ""} ${c.every ?? ""}`).join(" + ") + (c.bush ? ` and ${c.bush} bushes` : "");
ok(auto.length === 14 && auto.map((s) => s.label).sort().join() === X.LABELS.slice(1, 15).sort().join() && auto.every((s) => s.cols.length === X.COLUMNS && s.cols.every((c) => c.of.every((g) => own.has(g.id)))), `fourteen rows of things that exist, about ${X.minutes("auto")} min`);
const how = (c) => c.of.reduce((n, g) => n + g.n * (g.id === "qol:far_herd" ? 7 : 1), 0);
ok(auto.slice(1).every((s) => how(s.cols[0]) === how(s.cols[1]) || s.label === "BARE THINGS") && auto.slice(1).every((s) => how(s.cols[2]) === how(s.cols[3]) || s.label === "BARE THINGS"), "old, new, new, old: as many heads on both sides of each comparison");
ok(auto.slice(1).every((s) => { const [a, b, c, d] = s.cols.map((q) => (["GROUPS", "BARE THINGS", "BUSHES"].includes(s.label) ? sum(q) : sum(q).replace(/(^|\+ )\d+ /g, ""))); return a === d && b === c && a !== b; }), "and the same change twice, in opposite order");
ok(auto.every((s) => s.cols.every((c, k) => !!c.map === (s.label === "MAP ON" && (k === 1 || k === 2)))), "the map, which marks every animal, is off but for its own row");
ok(order.length === 56 && order.every((c) => c.wait >= X.SETTLE) && order.filter((c) => c.wait === X.FIRST).length >= 10 && order.reduce((t, c) => t + c.wait + c.count + X.HOLD, 0) / 1200 < 12, "every new thing has time to load");
for (const id of ["qol:cost_body", "qol:kangaroo"]) { const q = X.places(id), n = id === "qol:kangaroo" ? 40 : 120; ok(q.length === n && new Set(q.map((s) => `${s.x},${s.z}`)).size === n && q.every((s) => s.x > B.pen.x0 && s.x < B.pen.x1 + 1 && s.z > B.front + 1 && s.z < B.z1 - 1), `${n} places of their own for ${id}`); }
const beds = X.beds(); ok(beds.length === 200 && new Set(beds.map((s) => `${s.x},${s.z}`)).size === 200 && beds.every((s) => at(s.x, s.y, s.z) === "air" && at(s.x, s.y - 1, s.z) !== "air" && s.x > B.pen.x0 && s.x < B.pen.x1 && s.z > B.front + 1 && s.z < B.z1 - 1), "200 beds for bushes, each on the floor of the pen and in free air");
ok(auto.every((s) => s.cols.every((c, k) => (c.bush ?? 0) === (s.label === "BUSHES" && (k === 1 || k === 2) ? 200 : 0))) && json(BP + "/blocks/lab_bush.json")["minecraft:block"].description.identifier === X.BUSH, "and they stand for the two columns in the middle of their row only");
const wide = (l) => Math.max(...l.map((q) => q.x)) - Math.min(...l.map((q) => q.x)); ok(wide(X.places("qol:cost_body").slice(0, 10)) > 12, "the first ten already stand all over the hall");
const one = X.stepsOf("one", "qol:kangaroo"); ok(one.length === 1 && one[0].cols.map((c) => `${c.of[0].id} ${c.of[0].n}`).join() === X.ANIMALS.map((n) => `qol:kangaroo ${n}`).join(), "one animal: a single row, more and more of it");
const SEVEN_AT = JSON.parse(readFileSync("./scripts/herds.js", "utf8").match(/SPOTS = (\[\[.*?\]\])/)[1]), heads = X.places("qol:far_herd").flatMap((q) => SEVEN_AT.map(([a, b]) => ({ x: q.x + a, z: q.z + b })));
ok(heads.length === 35 && heads.every((s) => at(s.x, F + 1, s.z) === "air" && at(s.x, F, s.z) !== "air" && s.x > B.pen.x0 + 1 && s.x < B.pen.x1 && s.z > B.pen.z0 && s.z < B.z1 - 1) && heads.every((a, i) => heads.every((b, j) => i === j || Math.hypot(a.x - b.x, a.z - b.z) > 2)), "herd: five groups of seven, all inside the pen, on its floor, in free air and two blocks apart");

// a whole run
const w = new World(); w.id = "qol:tests"; w.runCommand = () => ({}); globalThis.__dim = w; world.getDimension = () => w;
for (const [k, t] of map) { const [x, y, z] = k.split(",").map(Number); if (t !== "air") w.fill(x, y, z, x, y, z, t); else w.fill(x, y, z, x, y, z, "minecraft:air"); }
const spawn = w.spawnEntity.bind(w); let refuse = "";
w.spawnEntity = (id, l) => { if (id === refuse) throw new Error("no"); const e = spawn(id, l); e.props = {}; e.getProperty = (k) => e.props[k]; e.setProperty = (k, x) => { e.props[k] = x; }; e.setRotation = (r) => { e.rot = r; }; e.addEffect = () => {}; return e; };
w.getEntities = ({ type, tags } = {}) => w.ents.filter((e) => e.isValid && (!type || e.typeId === type) && (!tags || tags.every((t) => e.tags.has(t))));
const wp = {}; world.getDynamicProperty = (k) => wp[k]; world.setDynamicProperty = (k, x) => { wp[k] = x; };
wp["qol:isle_tests_built"] = JSON.stringify(E.signOf(I.TESTS));
const mk = (id, x, z) => { const p = mkPlayer(id, w, x, z); p.isValid = true; p.location.y = F + 1; p.rot = { x: -6, y: 0 }; p.getRotation = () => p.rot; p.teleport = (l, o) => { p.location = { x: l.x, y: l.y, z: l.z }; p.dimension = o?.dimension ?? p.dimension; if (o?.rotation) p.rot = o.rotation; }; return p; };
const p = mk("a", 0, 0); let folk = [p]; world.getAllPlayers = () => folk;
const heard = []; system.afterEvents = { scriptEventReceive: { subscribe: (f) => heard.push(f) } };
X.initLab();
const tend = globalThis.__intervals.at(-1)[0];
const boards = () => w.getEntities({ type: X.BOARD }), samples = () => w.getEntities({ type: X.SAMPLE }), herd = () => w.getEntities({ tags: ["qolzoo_lab"] }).filter((e) => e.typeId !== X.BOARD && e.typeId !== X.SAMPLE), bushes = () => beds.filter((s) => w.getBlock(s).typeId === X.BUSH).length;
tend(); ok(!boards().length, "nobody in the hall, nothing hung");
ok(!X.startTest(p) && /Zoo Map > Test Hall/.test(p.msgs.at(-1)), "it does not start from elsewhere");
p.location = { ...B.stand }; tend(); tend();
ok(boards().length === SLOTS && boards().every((e) => e.rot.y === 180 && e.tags.has("qolzoo_lab")) && boards().filter((e) => e.location.y > F).length === 16, "somebody in: seventeen things hang once, facing the spot, and the live one waits below");
ok(!/qolzoo_lab/.test(readFileSync("./scripts/zoo.js", "utf8")), "the tag is not among those the main island keeps: an old board there goes");
wp["qol:isle_tests_pending"] = "[[96,96]]"; ok(!X.startTest(p) && /still being built/.test(p.msgs.at(-1)), "not while the island is being built"); wp["qol:isle_tests_pending"] = "[]";

const cfg = C.getCfg(p); cfg.minimap = false; cfg.giantMap = true; const maps = {}, seen = {}, saved = JSON.stringify(p.props), worldWas = JSON.stringify(wp), H = await import("./scripts/herds.js"), said = [];
const tickOnce = (ms = 50) => { system.currentTick++; clock += ms; globalThis.__timeouts?.splice(0).forEach((f) => f()); const l = globalThis.__intervals.at(-1); l[0](); };
const log = console.log; console.log = (t) => (String(t).startsWith("[lab]") ? said.push(t) : log(t));
refuse = "qol:far_herd"; p.playSound = (s) => said.push(s);
globalThis.__shown = []; globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /Automatic Test/.test(b)) })]; X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve();
ok(X.labState().run?.kind === "auto" && /screen on/.test(p.msgs.at(-1)), "one button at the post starts everything, and he is told to leave the screen on");
const lines = p.msgs.length, rowOf = (label) => boards().find((e) => X.LABELS[e.props["qol:row"]] === label && e.location.y > F), counting = (e) => e.props["qol:go"] > 0 && e.props["qol:go"] < 9; let went = 0, ticks = 0, leaves = 0, early = 0, between = 0, wrong = 0, came = 0, lastRow = -1, before = new Set(), flips = 0; const counted = {}, worst = [];
for (; ticks < 30000 && X.labState().run; ticks++) {
  const r = X.labState().run, c = r.plan[r.i], got = herd();
  early += samples().length;
  if (r.measuring) {
    if (bushes() !== (c.bush ?? 0)) leaves++;
    maps[`${c.label} ${c.k}`] = cfg.minimap || cfg.giantMap;
    if (rowOf(c.label).props["qol:go"] !== c.k + 1 + (c.every === undefined ? 0 : 4) || boards().filter(counting).length !== 1) wrong++;
    if (c.every === undefined) for (const g of c.of) if (g.id !== refuse && !(c.label === "MAP ON" && c.k > 1) && got.filter((e) => e.typeId === g.id && (g.build === undefined || e.props["qol:build"] === g.build)).length !== g.n) wrong++;
    if (c.every === undefined && got.length > c.of.reduce((n, g) => n + g.n, 0)) wrong++;
    if (c.every !== undefined) (worst[c.k] ??= []).push(got.length);
    seen[c.label] ??= []; seen[c.label][c.k] = got.length; if (!counted[r.i]) { counted[r.i] = 1; const ids = new Set(got.map((e) => e.id)); if (/MORE|SKIN|HOLES|CLIPS|STILL/.test(c.label) && (c.k === 1 || c.k === 3) && [...ids].every((x) => before.has(x))) flips++; before = ids; }
  } else if (!r.set && boards().some(counting)) between++;
  if (c.label === "MORE FACES" && c.k === 2 && r.measuring && !went) { p.rot = { x: -6, y: 120 }; went = 1; }
  if (c.label === "HOLES" && c.k === 1 && r.measuring) p.rot = { x: -6, y: 120 };
  if (c.label === "SOLID SKIN" && c.k === 0 && r.measuring && went === 1) { went = 2; clock += 4000; }
  if (c.label === "MAP ON" && c.k > 1 && r.measuring) for (const e of got.slice(38)) e.remove();
  tickOnce(c.label === "FAR BODY" && c.k === 2 ? 80 : 50);
}
const res = X.lastTest(p), by = (l) => res.rows.find((r) => r.l === l), rows3 = 3 * 4 * (X.MEASURE + X.SETTLE + 20) / 1200;
ok(!X.labState().run && !herd().length && ticks / 1200 <= X.minutes("auto") + 0.6 + rows3 && ticks / 1200 > X.minutes("auto"), `it ends by itself after ${(ticks / 1200).toFixed(1)} min, three rows done twice, the hall empty`);
ok(res.rows.map((r) => r.l).join() === auto.map((s) => s.label).join() && !wrong && !between && !leaves && !bushes(), `each column counted with its things in the hall and nothing else, and closed before they change: ${wrong} wrong, ${between} open, ${leaves} with the wrong bushes`);
const hangs = samples(); ok(!early && hangs.length === X.SAMPLES && hangs.map((e) => e.props["qol:way"]).join() === "0,1,2,3,4" && hangs.every((e) => e.rot.y === 180 && e.location.y > Math.max(...boards().map((b) => b.location.y)) + 0.4 && Math.abs(e.location.x - B.stand.x) < 6), "five samples of colour hang over the board for the picture, and none before it");
ok(flips === 14, `for the seven changes of the plain body nothing comes or goes: only the looks of those who stand there (${flips} of 14)`);
ok(worst[0][0] === 0 && worst[0].at(-1) === 10 && worst[0].filter((n) => n > 0 && n < 10).length === 0 && worst[1].filter((n) => n === 5).length === 20 && worst[1].at(-1) === 10, "arrivals: the hall is empty when the count begins, then ten in one tick, or one a second");
ok(Object.entries(maps).every(([l, on]) => on === /MAP ON [12]/.test(l)) && !cfg.minimap && cfg.giantMap && JSON.stringify({ ...p.props, "qol:lab_last": undefined }) === saved && JSON.stringify(wp) === worldWas && !H.herdsOn(), "the map is on for its row only and comes back; nothing is saved in the settings nor in the world, and the herds are still off");
ok(by("MORE BOXES").tps > 19.5 && by("FAR BODY").tps > 12 && by("FAR BODY").tps < 13 && by("FAR BODY").gap === 80 && by("MORE BOXES").gap === 50, `each row has its own figures: the slow one ran at ${by("FAR BODY").tps}, longest tick ${by("FAR BODY").gap} ms`);
ok(!by("MORE FACES").mv && by("HOLES").mv && !(by("SOLID SKIN").gap > 1500) && res.rows.filter((r) => r.mv).length === 1, "a row where he looked away once, or where the game stood still, is done again; one where he keeps looking away says so");
ok(by("MAP ON").a === 38 && by("GROUPS").s === 40 && /only 40 of 45 spawned/.test(X.labLines(p).join()) && /2 gone by the end/.test(X.labLines(p).join()), "animals that did not come or did not stay are told");
ok(/slowed down with §fFAR BODY \(6\d%\)/.test(X.verdict(res.rows)) && /full speed/.test(X.verdict(res.rows.slice(0, 5))), "one sentence says which row was slow: " + X.verdict(res.rows));
ok(boards().filter((e) => e.props["qol:go"] === 9 && e.location.y > F).length === 14 && p.msgs.length === lines && said.join() === "random.levelup", "the board keeps its fourteen rows; a sound says it is over, and no line of chat lies over it");
ok(/one picture/.test(p.bar) && ["2.", "graphics", "world 6", "longest tick 80 ms", "1 moved", "2 incomplete"].every((t) => p.bar.includes(t)) && !/stopped/.test(p.bar), "under the board, in the same picture: version, device, graphics and what went wrong: " + p.bar);
ok(p.location.z > B.stand.z + 4 && p.location.z < B.board - 4 && Math.abs(p.rot.x) < 5 && boards().every((e) => e.location.y < p.location.y + 1.62 + 2.3) && boards().filter((e) => e.location.y > F).length === 16, "he stands near enough to read the names, and the board has come down before his eyes");
{ // the first picture of a phone, 1600 x 718: a block at the board was 374 / distance pixels, the line of text began at 490, the buttons at 1275
  const far = B.board - 0.1 - p.location.z, px = (d) => 374 * d / far, eyes = p.location.y + 1.62, rows = boards().filter((e) => e.location.y > F).map((e) => e.location), low = 359 + px(eyes - Math.min(...rows.map((s) => s.y)) + 0.09), side = 800 + px(Math.max(...rows.map((s) => Math.abs(s.x - p.location.x))) + 3.17);
  ok(low < 482 && side < 1268, `on that phone the last row ends at ${low.toFixed(0)}, over the text, and the last column at ${side.toFixed(0)}, before the buttons`);
}
const last = p.bar; p.bar = ""; for (let i = 0; i < 2000; i++) tend(); ok(p.bar === last && boards().filter((e) => e.props["qol:go"] === 9).length === 14, "half an hour later it is all still there");
const qr = X.labQrPayload(p, "2.70.100"); ok(qr.startsWith("QOLP v=2.70.100 k=auto") && / ok=10/.test(qr) && / 9=.*w12/.test(qr) && qr.length <= Q.QR_MAX_BYTES, `the QR holds the rows with something to tell (${qr.length} bytes): ${qr}`);
folk = []; tend(); ok(boards().filter((e) => e.location.y > F + 5).length === 16, "when he has gone it hangs in its place again"); ok(!samples().length, "and the samples are gone"); folk = [p]; tend();
const slow = { ...res, kind: "auto", device: { os: "Desktop", mem: 4, view: 96, gfx: "Deferred" }, rows: auto.map((s) => ({ l: s.label, n: 40, s: 40, a: 39, avg: 12.34, max: 100, tps: 11.1, gap: 1234, mv: true })) };
const q = mk("b", 0, 0); q.props["qol:lab_last"] = JSON.stringify(slow); const long = X.labQrPayload(q, "2.70.100"); ok(/ more=\d+$/.test(long) && long.length <= Q.QR_MAX_BYTES, `when all are bad, as many as fit and how many more (${long.length}): ${long}`); q.props["qol:lab_last"] = "{"; X.labForget("b"); ok(X.lastTest(q) === null && /none=1/.test(X.labQrPayload(q, "1")), "a broken record is no record");
refuse = ""; delete p.rot; p.rot = { x: -6, y: 0 };

// from a computer that listens
said.length = 0; const ask = (id, message, sourceEntity) => { for (const f of heard) f({ id, message, sourceEntity }); };
ask("qol:lab", "nonsense"); ok(!X.labState().run, "a word it does not know starts nothing"); ask("qol:lab", "auto"); ok(X.labState().run?.told === true, "a command with nobody behind it starts the test with whoever is in the hall");
for (let i = 0; i < 1200; i++) tickOnce(); ok(said.slice(0, 5).join() === "[lab] 0 10 20 40 1,[lab] -,[lab] 0 10 20 40 2,[lab] -,[lab] 0 10 20 40 3", `and it says aloud what is being measured: ${said.slice(0, 5)}`);

// stopping
X.startTest(p, "one", "qol:kangaroo"); while (X.labState().run.i < 1 || !X.labState().run.measuring) tickOnce();
ok(herd().length === 10 && herd().every((e) => e.typeId === "qol:kangaroo"), "more and more of one: ten in the second column");
ok(boards().filter((e) => e.location.y > F).map((e) => X.LABELS[e.props["qol:row"]]).join() === "NOW FPS,YOUR ANIMAL,THIS MANY", "only the rows with something to say hang in sight");
folk = [p, q]; q.location = { ...B.stand }; ok(!X.startTest(q) && /Somebody else/.test(q.msgs.at(-1)), "one test at a time"); folk = [p];
X.startTest(p, "one", "qol:kangaroo"); tickOnce();
p.location = { x: 0, y: F + 1, z: 0 }; tickOnce(); ok(!X.labState().run && !herd().length && !cfg.minimap && cfg.giantMap && /you left/.test(p.msgs.at(-1)), "walking out stops it, clears the hall and gives the map back");
p.location = { ...B.stand }; X.startTest(p); { const r = X.labState().run; r.i = r.plan.findIndex((c) => c.bush); r.at = system.currentTick; } for (let i = 0; i < 30; i++) tickOnce(); const stood = bushes(), sleep = w.getBlock; w.getBlock = () => undefined; p.location = { x: 0, y: F + 1, z: 0 }; tickOnce(); w.getBlock = sleep; const asleep = bushes();
p.location = { ...B.stand }; tend(); ok(stood === 200 && asleep === 200 && !X.labState().run && !bushes(), "bushes left in a hall that fell asleep go when somebody is back");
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
globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /Last Results/.test(b)) }), (f) => ({ selection: f.buttons.findIndex((b) => /Performance QR/.test(b)) })]; globalThis.__shown = [];
X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve();
const pages = globalThis.__shown; ok(pages[0].buttons.some((b) => /Empty the Hall§r\n§725 × Kangaroo/.test(b)) && pages[0].buttons.some((b) => /Automatic Test.*\n.*last: world \d+%, longest tick 80 ms/.test(b)) && /MORE FACES/.test(pages[1].body) && /Device/.test(pages[1].body) && /QR/.test(pages[2].title), `the post says what is in the hall and how the last test went, then the page, then its QR: ${pages.map((f) => f.title)}`);
globalThis.__answers = [(f) => ({ selection: f.buttons.findIndex((b) => /By Hand/.test(b)) }), (f) => ({ selection: f.buttons.findIndex((b) => /The same as before/.test(b)) })]; globalThis.__modalAnswers = [() => ({ formValues: [3] })];
X.openPost(p); for (let i = 0; i < 12; i++) await Promise.resolve(); ok(herd().length === 3 && herd()[0].typeId === "qol:kangaroo", "the animal of the last time is one tap away");
folk = []; for (let i = 0; i < 5; i++) tend(); ok(!herd().length && !X.labState().byHand, "and go when nobody is left in the hall");
folk = [p]; p.location = { x: 0.5, y: F + 1, z: 0.5 }; wp["qol:isle_tests_pending"] = "[[96,96]]"; X.testFromAnywhere(p); E.initIsles(); const isles = globalThis.__intervals.at(-1)[0];
for (let i = 0; i < 30; i++) { system.currentTick += 10; tend(); } ok(X.labState().waiting === 1 && !X.labState().run && p.location.x < 1, "while the island is built it waits");
wp["qol:isle_tests_pending"] = "[]"; ok(X.labState().waiting === 1 && !X.labState().run, "from elsewhere on the island it is only asked for");
tend(); isles(); system.__flush(); tend(); tend(); ok(X.labState().run?.player === p && X.labState().run.kind === "auto" && Math.abs(p.location.x - B.stand.x) < 1, "then it goes to the hall and starts by itself");
let use = 0; const ev = { block: { typeId: X.POST }, player: p, cancel: false }; for (const f of __subs["before.playerInteractWithBlock"] ?? []) { f(ev); use++; } ok(use && ev.cancel, "a tap on the post opens it");
process.exit(bad ? 1 : 0);
