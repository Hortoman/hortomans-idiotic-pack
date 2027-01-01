// Does the photo of the automatic test lead to the right answer? Made-up phones play the whole test: the real script puts the things in, the board's own sums count the
// frames the phone would draw, its lit bars are read back as digits, and tools/phone_ruler.py says what it understands. A made-up phone is no phone: this tests the test.
import { readFileSync, readdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
let clock = 5000; Date.now = () => clock;
const X = await import("./scripts/zoo_lab.js"), L = await import("./scripts/zoo_land.js"), Z = await import("./scripts/zoo.js"), C = await import("./scripts/config.js");
const I = await import("./scripts/zoo_isles.js"), E = await import("./scripts/zoo_isle.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const RP = process.env.QOL_RP, json = (p) => JSON.parse(readFileSync(p, "utf8")), RUNS = +(process.env.RUNS ?? 3), SEED = +(process.env.SEED ?? 0), SHOW = process.env.SHOW;                    // RUNS=12 SEED=24: photos 25 to 36 of each phone

// ---- what each thing weighs, counted on the files
const SHAPES = Object.fromEntries(readdirSync(`${RP}/models/entity`).filter((f) => /cost_|diprotodon_adult|far_herd|baryonyx_concept/.test(f)).flatMap((f) => json(`${RP}/models/entity/${f}`)["minecraft:geometry"].map((g) => [g.description.identifier.replace("geometry.", ""), g.bones])));
const count = (name) => { const b = SHAPES[name], c = b.flatMap((x) => x.cubes ?? []); return { faces: c.reduce((n, q) => n + (Array.isArray(q.uv) ? 6 : Object.keys(q.uv).length), 0), boxes: c.length, bones: b.length }; };
const cl = json(RP + "/entity/cost_body.entity.json")["minecraft:client_entity"].description, arr = json(RP + "/render_controllers/cost_body.render_controllers.json").render_controllers["controller.render.qol_cost_body"].arrays, clips = json(RP + "/animations/cost_body.animation.json").animations;
const of = (s) => s.split(".")[1], BUILD = arr.geometries["Array.bodies"].map((g, i) => {
  const on = cl.scripts.animate.flatMap((a) => (typeof a === "string" ? [a] : Object.entries(a).filter(([, when]) => new Function("return " + when.replaceAll("query.property('qol:build')", i))()).map(([k]) => k)));
  const n = count(cl.geometry[of(g)].replace("geometry.", "")), tex = cl.textures[of(arr.textures["Array.sheets"][i])];
  const l = on.flatMap((k) => Object.values(clips[cl.animations[k]].bones).flatMap(Object.values)); return { ...n, moved: l.length, keys: l.reduce((q, c) => q + (Array.isArray(c) ? 1 : Object.keys(c).length), 0), holes: /holes/.test(tex), solid: cl.materials[of(arr.materials["Array.skins"][i])] === "entity", skin: n.boxes > 20 ? 1 : 0.1 };
});
const real = (name, more) => { const n = count(name); return { ...n, moved: n.bones, skin: 1, ...more }; };
const FACTS = { "qol:look_diprotodon_adult": real("qol_look_diprotodon_adult_far", { mind: 1 }), "qol:far_herd": real("qol_far_herd", { skin: 6 }), "qol:look_baryonyx_concept": real("qol_look_baryonyx_concept", { skin: 2, mind: 1 }) };
const weigh = (e) => (e.typeId === "qol:cost_body" ? BUILD[e.props["qol:build"] ?? 0] : FACTS[e.typeId]);

// ---- the phones: milliseconds per 1000 faces, 100 boxes, 100 bones there, 100 channels moved, 1000 keys, thing, skin on the screen; what holes and a solid skin do to the skin; the map; 100 bushes; comes: one animal that has just come, in the next frame
const NONE = { face: 0, box: 0, bone: 0, move: 0, key: 0, thing: 0, skin: 0, hole: 1, solid: 1, comes: 0, bush: 0, map: 0.6, base: 15.2, heat: 0.08, wander: 0.015, jump: 0 };
const PHONES = {
  faces: { ...NONE, face: 0.14, box: 0.008, move: 0.03, thing: 0.02 },
  boxes: { ...NONE, face: 0.012, box: 0.055, move: 0.03, thing: 0.02 },
  moving: { ...NONE, face: 0.02, box: 0.008, bone: 0.02, move: 0.33, thing: 0.02 },
  holes: { ...NONE, face: 0.02, box: 0.008, move: 0.03, skin: 0.16, hole: 1.6, solid: 0.35 },
  being: { ...NONE, face: 0.012, box: 0.006, move: 0.02, thing: 0.22 },
  mixed: { ...NONE, face: 0.075, box: 0.012, bone: 0.01, move: 0.05, thing: 0.03, skin: 0.02, wander: 0.03 },      // a bit of everything, and twice as restless: a Baryonyx costs what it did on the one phone we know
  screen: { ...NONE, face: 0.012, box: 0.006, move: 0.02, thing: 0.02, skin: 0.22 },          // pays for what is painted on the screen, whatever it is made of
  hot: { ...NONE, face: 0.14, box: 0.008, move: 0.03, thing: 0.02, heat: 0.45, jump: 0.12 },
  keys: { ...NONE, face: 0.05, box: 0.01, move: 0.02, key: 0.12, thing: 0.03 },      // pays for the length of the clips
  leafy: { ...NONE, face: 0.05, box: 0.012, move: 0.03, thing: 0.03, bush: 2 },
  room: { ...NONE, face: 0.02, box: 0.004, move: 0.01, thing: 0.01, base: 6 },
  wild: { ...NONE, face: 0.05, box: 0.02, move: 0.05, thing: 0.02, wander: 0.12 },
  two: { ...NONE, face: 0.14, box: 0.008, thing: 0.02, move: 0.05, base: 15.2, cpu: 8, comes: 14 },      // two halves that work at the same time: the slower one makes the frame
};
let seed = 1; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, gauss = () => Math.sqrt(-2 * Math.log(rnd())) * Math.cos(6.28318 * rnd());
function work(p, ents, map, bush = 0) {
  let gpu = p.base + (p.bush * bush) / 100, cpu = p.cpu ?? 0;
  for (const e of ents) { const w = weigh(e); if (!w) continue; const c = p.thing + (w.boxes * p.box + w.bones * p.bone + w.moved * p.move) / 100 + ((w.keys ?? 0) * p.key) / 1000;
    gpu += (w.faces * p.face) / 1000 + p.skin * w.skin * (w.solid ? p.solid : w.holes ? p.hole : 1) ; if (p.cpu) cpu += c; else gpu += c; }
  if (map) gpu += p.map * (1 + ents.length / 40);
  return Math.max(gpu, cpu);
}

// ---- the board as the client works it out
const bc = json(RP + "/entity/lab_board.entity.json")["minecraft:client_entity"].description.scripts, parts = Object.assign({}, ...json(RP + "/render_controllers/qol_lab_board.json").render_controllers["controller.render.qol_lab_board"].part_visibility);
const js = (m) => m.replaceAll("q.property('qol:go')", "go").replaceAll("q.delta_time", "dt").replaceAll("math.mod", "M.mod").replaceAll("math.", "Math.");
const frame = new Function("v", "go", "dt", "M", bc.pre_animation.map(js).join("\n")), start = new Function("v", bc.initialize.join("\n")), M = { mod: (a, b) => a % b };
const see = Object.fromEntries(Object.entries(parts).filter(([k]) => k !== "*").map(([k, r]) => [k, new Function("v", "return " + r)]));
const SEG = { abcdef: 0, bc: 1, abdeg: 2, abcdg: 3, bcfg: 4, acdfg: 5, acdefg: 6, abc: 7, abcdefg: 8, abcdfg: 9, "": "" };
const cell = (v, k) => { const d = ["h", "t", "o"].map((x) => SEG["abcdefg".split("").filter((b) => see[`c${k}${x}${b}`](v)).join("")]); return see[`c${k}p`](v) ? `${d[0]}${d[1]}.${d[2]}` : d.join("") || "-"; };

// ---- the hall
const B = L.LAB, F = L.FLOOR, w = new World(); w.id = "qol:tests"; w.runCommand = () => ({}); globalThis.__dim = w; world.getDimension = () => w;
for (const [x0, y0, z0, x1, y1, z1, t] of I.TESTS.ops()) if (x1 >= 90 && z1 >= 78 && x0 <= 127 && z0 <= 127) w.fill(Math.max(x0, 90), Math.max(y0, F), Math.max(z0, 78), Math.min(x1, 127), Math.min(y1, F + 20), Math.min(z1, 127), t.split(" ")[0]);
const spawn = w.spawnEntity.bind(w);
w.spawnEntity = (id, l) => { const e = spawn(id, l); e.props = {}; e.getProperty = (k) => e.props[k]; e.setProperty = (k, x) => { e.props[k] = x; }; e.setRotation = () => {}; e.addEffect = () => {}; return e; };
w.getEntities = ({ type, tags } = {}) => w.ents.filter((e) => e.isValid && (!type || e.typeId === type) && (!tags || tags.every((t) => e.tags.has(t))));
const wp = { "qol:isle_tests_built": JSON.stringify(E.signOf(I.TESTS)) }; world.getDynamicProperty = (k) => wp[k]; world.setDynamicProperty = (k, x) => { wp[k] = x; };
const p = mkPlayer("a", w, 0, 0); p.isValid = true; p.rot = { x: -6, y: 0 }; p.getRotation = () => p.rot; p.teleport = (l, o) => { p.location = { ...l }; if (o?.rotation) p.rot = o.rotation; }; p.location = { ...B.stand };
world.getAllPlayers = () => [p]; system.afterEvents = { scriptEventReceive: { subscribe: () => {} } }; X.initLab(); const cfg = C.getCfg(p);

const beds = X.beds(), leaves = () => beds.reduce((n, s) => n + (w.typeAt(s.x, s.y, s.z) === X.BUSH ? 1 : 0), 0);
/** One photo: the text of the board as somebody would copy it. */
function photo(phone, s) {
  seed = s * 7919 + 13; let at = 0, temper = 0, wander = 0, had = 0, jolt = 0; const late = [], vars = new Map(), began = system.currentTick;
  for (const e of w.ents.slice()) if (e.typeId === X.BOARD) e.remove();
  if (!X.startTest(p)) throw new Error(p.msgs.at(-1));
  const whole = X.minutes("auto") * 1200, start0 = clock, step = phone.jump ? 0.3 + 0.4 * rnd() : 2; at = clock;
  while (X.labState().run) {
    system.currentTick++; clock += 50; globalThis.__timeouts?.splice(0).forEach((f) => f()); globalThis.__intervals.at(-1)[0]();
    const all = w.getEntities({ type: X.BOARD }); late.push(all.map((e) => [e.id, e.props["qol:go"] ?? 0])); if (late.length > 3) late.shift();       // the device hears two ticks later
    const ents = w.ents.filter((e) => e.isValid && e.typeId !== X.BOARD), busy = work(phone, ents, cfg.minimap || cfg.giantMap, leaves()), gone = (clock - start0) / 50 / whole;
    const live = ents.filter((e) => e.typeId !== "qol:cost_body").length; jolt += Math.max(0, live - had) * phone.comes; had = live; const heat = 1 + phone.heat * temper + (gone > step ? phone.jump : 0);
    while (at < clock) {
      wander = wander * 0.997 + gauss() * phone.wander * Math.sqrt(1 - 0.997 ** 2); temper += (1 - temper) * 0.0001;
      let ms = Math.max(16.67, busy * heat * (1 + wander) * Math.exp(gauss() * 0.08)); if (rnd() < 0.002) ms += 15 + 30 * rnd(); ms += jolt; jolt = 0;
      at += ms;
      for (const [id, go] of late[0]) { let v = vars.get(id); if (!v) { start(v = {}); vars.set(id, v); } if (go !== 9 || v.lab_was !== 9) frame(v, go, ms / 1000, M); }
    }
  }
  const out = w.getEntities({ type: X.BOARD }).filter((e) => e.location.y > F).map((e) => [X.LABELS[e.props["qol:row"]], vars.get(e.id)]).filter(([l]) => X.stepsOf("auto").some((q) => q.label === l));
  return { min: (system.currentTick - began) / 1200, text: out.map(([l, v]) => `${l}: ${[1, 2, 3, 4].map((k) => cell(v, k)).join(" ")}`).join("\n") };
}
const read = (text) => JSON.parse(execFileSync("python3", [`${process.env.QOL_BP}/../tools/phone_ruler.py`, "--read", "-", "--json"], { input: text, encoding: "utf8", maxBuffer: 1e9 }));

const shots = Object.entries(PHONES).flatMap(([name, ph]) => Array.from({ length: RUNS }, (_, i) => ({ name, i, ...photo(ph, SEED + i + 1) })));
const back = read(shots.map((s) => `== ${s.name} ${s.i}\n${s.text}`).join("\n")); shots.forEach((s, i) => { s.say = back[i]; });
if (SHOW) for (const s of shots.filter((q) => q.name.match(SHOW))) console.log(`\n== ${s.name} ${s.i}\n${s.text}\n${s.say.text}`);
const t = shots[0].min; ok(t < 12, `the whole test takes ${t.toFixed(1)} min`);
ok(shots[0].text.split("\n").length === X.stepsOf("auto").length && !/-/.test(shots[0].text.replace(/[A-Z]+-/g, "")), `every cell of the board is written:\n${shots[0].text}`);
// What is true of a phone: how much of its cost the change is, cool and with every thing in the hall. Then no line of the reader may say the opposite.
const steps = X.stepsOf("auto"), stand = (c) => c.of.flatMap((g) => Array.from({ length: g.n }, () => ({ typeId: g.id, props: { "qol:build": g.build } })));
const truth = (ph, l) => { const [a, b] = [3, 2].map((k) => { const c = steps.find((q) => q.label === l).cols[k]; return work(ph, stand(c), !!c.map, c.bush); }), empty = work(ph, [], false); return (b - a) / (l === "BARE THINGS" ? 2 * (a - empty) : ["MAP ON", "BUSHES"].includes(l) ? 10 : l === "GROUPS" ? a - work(ph, stand(steps[1].cols[0]), false) : a - empty); };
// "same" means: by less than a quarter
const lie = (say, true_) => (say === "more" ? true_ < 0.03 : say === "less" ? true_ > -0.03 : say === "same" ? Math.abs(true_) > 0.3 : false);
let said = 0; const lies = [];
for (const s of shots) for (const [l, d] of Object.entries(s.say.rows)) if (l !== "ARRIVAL") { if (d.say !== "cannot tell") said++; const t = truth(PHONES[s.name], l); if (lie(d.say, t)) lies.push(`${s.name} ${s.i} ${l}: ${d.say}, in truth ${(t * 100).toFixed(0)} %`); }
ok(said > shots.length * 6 && lies.length <= said * 0.01, `${said} verdicts over ${shots.length} photos, ${lies.length} false: ${lies.slice(0, 12).join("; ")}`);
const FIRST = { faces: "faces", mixed: "faces", boxes: "boxes", moving: "moving bones", holes: "skin", being: "being there", screen: "the rest", hot: "faces", two: "faces", room: null, wild: null };
for (const [name, want] of Object.entries(FIRST)) {
  const got = shots.filter((s) => s.name === name).map((s) => s.say.first), right = got.filter((g) => g === want).length, wrong = got.filter((g) => g !== want && g !== null);
  ok(wrong.length <= got.length * 0.03 && right >= got.length * (name === "mixed" ? 0.6 : 0.9), `${name}: ${right} of ${got.length} photos say what comes first (${want ?? "nothing, and rightly"}), ${wrong.length} wrong ${[...new Set(wrong)]}`);
}
const every = (name, f) => { const l = shots.filter((s) => s.name === name); return l.filter((s) => f(s.say.rows)).length >= l.length * 0.9; };
ok(every("holes", (r) => r["SOLID SKIN"].say === "less" && r.HOLES.say === "more") && every("faces", (r) => r["SOLID SKIN"].say !== "less"), "paint with holes: seen where it costs, not where it does not");
ok(every("room", (r) => Object.entries(r).every(([l, d]) => l === "ARRIVAL" || d.say === "cannot tell")), "a phone with room to spare gets no verdict at all");
ok(every("keys", (r) => r["HEAVY CLIPS"].say === "more") && every("faces", (r) => r["HEAVY CLIPS"].say !== "more"), "long clips: seen where they cost, not where they do not");
ok(every("leafy", (r) => r.BUSHES.say === "more") && every("mixed", (r) => r.BUSHES.say !== "more"), "bushes: seen where they cost, not where they do not");
const was = read("== before\n0 10 20 40: 16.9 17.4 18.9 22.5\nMORE FACES: 23.7 29.0 41.7 32.7\nMORE BOXES: 23.9 26.3 37.8 31.9\nBIG SHEET: 23.6 25.0 34.7 34.7\nFIGURES: 20.1 20.0 20.5 21.7")[0].rows; ok("BIG SHEET" in was && "FIGURES" in was && was["MORE FACES"].say === "more", "a picture of the build before is still read");
ok(every("two", (r) => r.ARRIVAL.say === "at once is worse"), "animals that come at once: seen where it costs"); { const n = shots.filter((s) => s.name !== "two" && s.say.rows.ARRIVAL.say === "at once is worse").length; ok(n <= shots.length * 0.03, `and where it does not, ${n} of ${shots.length} photos say so`); }
ok(every("being", (r) => r.GROUPS.say === "less" && r["BARE THINGS"].say === "more" && r["FAR BODY"].say !== "less"), "where being there costs, groups pay and a plainer body does not");
process.exit(bad ? 1 : 0);
