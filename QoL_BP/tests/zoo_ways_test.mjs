// Every way into the zoo and its islands, pressed for real: the big menu, the quick wheel, /qol:zoo, the wall in the hub, the diagnostics, a page of the book. Each button must lead somewhere, no two of one menu to the same place, and no place may be left out.
// WAYS=1 prints the whole list, one line a button: compare it before and after a change of the menus.
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const Z = await import("./scripts/zoo.js"), G = await import("./scripts/zoo_guide.js"), M = await import("./scripts/menu.js"), U = await import("./scripts/zoo_mural.js"), D = await import("./scripts/pack_diag.js"), T = await import("./scripts/tome.js"), P = await import("./scripts/zoo_pedestal.js"), L = await import("./scripts/zoo_lab.js");
const I = await import("./scripts/zoo_isles.js").catch(() => null), B = await import("./scripts/zoo_isle.js").catch(() => null);
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const plan = Z.plan(); G.usePlan(Z.planIn);

// the ground of each dimension, out of the blocks the builders lay
const ground = (ops) => { const grid = new Map(); for (const o of ops) for (let a = o[0] >> 4; a <= o[3] >> 4; a++) for (let b = o[2] >> 4; b <= o[5] >> 4; b++) { const k = a + "," + b; (grid.get(k) ?? grid.set(k, []).get(k)).push(o); }
  return (x, y, z) => { const l = grid.get((x >> 4) + "," + (z >> 4)) ?? []; for (let i = l.length - 1; i >= 0; i--) { const o = l[i]; if (x >= o[0] && x <= o[3] && y >= o[1] && y <= o[4] && z >= o[2] && z <= o[5]) return "minecraft:" + o[6].split(" ")[0].replace("minecraft:", ""); } return "minecraft:air"; }; };
const dims = {}; const dim = (id, base) => { const w = new World(); w.id = id; w.base = base; w.m = { has: () => false, set() {}, delete() {}, get() {} }; w.runCommand = () => ({ successCount: 1 }); w.getEntities = () => []; w.spawnEntity = () => ({ addTag() {}, setRotation() {}, setProperty() {}, triggerEvent() {}, remove() {}, isValid: true, getComponent() {}, getProperty() {} }); const block = w.getBlock.bind(w); w.getBlock = (l) => { const b = block(l); if (b) b.getComponent = () => undefined; return b; }; return (dims[id] = w); };
dim("minecraft:overworld", (x, y) => (y <= 64 ? "minecraft:stone" : "minecraft:air")); dim("minecraft:nether", () => "minecraft:air"); dim("minecraft:the_end", () => "minecraft:air"); dim("qol:zoo", ground(Z.design(plan)));
for (const i of I?.ISLES ?? []) if (i.ops) dim(i.dim, ground(i.ops()));
world.getDimension = (id) => dims[id.includes(":") ? id : "minecraft:" + id] ?? (() => { throw new Error("no such dimension: " + id); })();
world.setDynamicProperty("qol:zoo_built", Z.signature()); world.setDynamicProperty("qol:zoo_pending", "[]");

// time, in steps
let now = 0, queue = []; system.runTimeout = (f, n = 1) => { queue.push([now + Math.max(1, n), f]); return queue.length; }; system.run = (f) => system.runTimeout(f, 1);
const every = (globalThis.__intervals ||= []); let p; world.getAllPlayers = () => (p ? [p] : []);
P.initPedestal(); B?.initIsles(); L.initLab();
const pass = async (n) => { for (const end = now + n; now < end;) { now++; system.currentTick = now; const due = queue.filter(([t]) => t <= now); queue = queue.filter(([t]) => t > now); for (const [, f] of due) f(); for (const [f, n] of [...every]) if (n && now % n === 0) f(); Z.zooTick(now); for (let i = 0; i < 6; i++) await Promise.resolve(); } };

const plain = (t) => String(t).replace(/^§(c\d|w[\dh])§r/, "").replace(/§./g, ""), name = (b) => plain(b).replace(/^● /, "").split("\n").join(" ").trim();
let serial = 0;
function someone({ at, mode, from }) {
  p = mkPlayer("w" + ++serial, dims[at], 0.5, 0.5); p.isValid = true; p.location = at === "qol:tests" ? { x: 101, y: 65, z: 80.5 } : { x: 0.5, y: 65, z: 0.5 }; p.getGameMode = () => mode; p.getRotation = () => ({ x: 0, y: 0 }); p.moves = 0; p.playSound = () => {}; p.addEffect = () => {};
  const me = p; p.teleport = (l, o = {}) => { me.moves++; me.location = { x: l.x, y: l.y, z: l.z }; if (o.dimension) me.dimension = o.dimension; };      // me: one still under way from the walk before must not move this one
  p.props["qol:zoo_home"] = JSON.stringify({ d: "minecraft:overworld", x: 500, y: 70, z: 500 }); if (from) p.props["qol:isle_back"] = JSON.stringify(from);
  return p;
}
/** Where one stands. Before a door the name is that of the house. */
const where = () => { const l = p.location; if (p.dimension.id === "minecraft:overworld") return l.x === 500 ? "home" : "Overworld"; return `${I.isleOf(p.dimension.id)?.title ?? "nowhere"}: ${G.placeName(l.x, l.y, l.z, p.dimension.id)}${L.labState().run || L.labState().waiting ? " (the performance test starts)" : ""}`; };
const START = { menu: (q) => M.openMenu(q), wheel: (q) => M.openQuickWheel(q), command: (q) => M.openZooMenu(q, true), wall: (q) => U.openGuide(q), diagnostics: (q) => D.showPackDiagnostics(q, () => {}, () => {}, () => {}) };
/** Opens a menu, presses what the path says, and waits. wait: whether somebody is under way after the last one. */
async function walk(who, start, path, wait) {
  L.labForget(p?.id); queue = []; someone(who); globalThis.__shown = []; globalThis.__answers = path.map((i) => () => ({ canceled: false, selection: i }));
  START[start] ? START[start](p) : start(p); await pass(path.length * 3 + 3);
  const shown = globalThis.__shown; if (wait && shown.length <= path.length) for (let i = 0; i < 60 && (!p.moves || Z.isEntering(p.id) || /Hub|Overworld/.test(where())); i++) await pass(10);
  return { form: shown[path.length] };
}
const DOOR = /^(World & Cheats|Zoo & Worlds|Zoo\b|Zoo:|Go to (the )?Zoo|Leave (the )?Zoo|Go to the Grounds|Map of the Zoo|Performance|Run the Performance|Go to Its Room|See It in)/, PLACES = /Zoo Map|Map of the Zoo/, NOT = /^(Back$|Close|Stop)|Diagnostics & Copy|5s|JSON|Rebuild|Cancel Stuck|QR|Count From|Live HUD/;
async function ways(who, start, inMap = false) {
  const out = [], seen = new Set();
  const go = async (path, names) => {
    const { form } = await walk(who, start, path); if (!form) return false;
    const all = inMap || names.some((n) => PLACES.test(n)) || /Go to (Tests|Games)/.test(plain(form.title));
    for (const [i, b] of form.buttons.entries()) {
      const n = name(b); if (/^§[Td]/.test(b) || (/^§t/.test(b) && n !== "World & Cheats") || NOT.test(n) || names.includes(n) || !(all || DOOR.test(n))) continue;
      const deeper = await go([...path, i], [...names, n]); if (deeper) continue;
      await walk(who, start, [...path, i], true); out.push({ way: [...names, n].join(" > "), end: p.moves ? where() : "nowhere" });
    }
    return true;
  };
  await go([], []); return out;
}
const HOME = { d: "qol:games", x: 82.5, y: 65, z: 75.5, rx: 0, ry: 180 };
const PEOPLE = { "outside, survival": { at: "minecraft:overworld", mode: "Survival" }, "outside, creative": { at: "minecraft:overworld", mode: "Creative" }, "in the museum": { at: "qol:museum", mode: "Survival" }, "on Nature": { at: "qol:zoo", mode: "Survival" }, ...(I ? { "on Tests, from the arena": { at: "qol:tests", mode: "Survival", from: HOME } } : {}) };
if (B) for (const i of I.ISLES.filter((i) => i.ops)) { someone({ at: i.dim, mode: "Survival" }); p.location = { ...i.arrive }; for (let n = 0; n < 20 && !B.isReady(i); n++) await pass(100); ok(B.isReady(i), `the island ${i.title} stands`); }
const list = {}, KEY = / > Zoo Map [^>]*> (?!More)|^Zoo Map [^>]*> (?!More)/; let broken = [], twice = [], astray = [];      // KEY: a key of the wheel of Zoo Map, a shortcut to what its whole page (More) offers too
for (const [who, as] of Object.entries(PEOPLE)) for (const start of Object.keys(START)) {
  if (start === "wall" && as.at !== "qol:museum") continue;
  const l = (list[`${who} | ${start}`] = await ways(as, start, start === "wall")), ends = new Map();
  for (const w of l) { if (w.end === "nowhere" || (w.end === "Overworld" && !/Leave/.test(w.way))) broken.push(`${who}, ${start}: ${w.way}`); ends.set(w.end, [...(ends.get(w.end) ?? []), w.way]); }
  for (const [e, all] of ends) for (const keys of start === "wheel" ? [true, false] : [undefined]) { const v = all.filter((n) => !/Back to Where|Way Back/.test(n) && (keys === undefined || (keys ? !/ > More/.test(n) && !/Go to Zoo/.test(n) : / > More/.test(n)))); if (v.length > 1) twice.push(`${who}, ${start}: ${e} by ${v.join(" and ")}`); }
  if (start === "wheel") for (const w of l.filter((w) => KEY.test(w.way) && !/> Way Back/.test(w.way))) if (!l.some((o) => / > More/.test(o.way) && o.end === w.end) && !(w.end === "Museum: Museum" && /outside/.test(who))) astray.push(`${who}: ${w.way} -> ${w.end}`);
}
if (process.env.WAYS) { for (const [k, l] of Object.entries(list)) { console.log(`\n## ${k}: ${l.length}`); for (const w of l) console.log(`${w.way}  ->  ${w.end}`); } if (!I) process.exit(0); }
const count = Object.values(list).flat().length;
ok(count > 300 && !broken.length, `${count} ways in ${Object.keys(list).length} menus, every one leads somewhere: ${broken.slice(0, 5).join("; ")}`);
ok(!astray.length && Object.entries(list).filter(([k, l]) => / wheel$/.test(k) && l.some((w) => KEY.test(w.way))).length === 4, `a key of the wheel leads only where the whole page leads too: ${astray.slice(0, 5).join("; ")}`);
ok(!twice.length, `no menu has two ways to one place: ${twice.slice(0, 5).join("; ")}`);
const wall = list["in the museum | wall"] ?? [], goals = [{ ...G.square(), name: "Museum Square" }, ...G.houses().flatMap((h) => h.goals.map((g) => ({ ...g, name: g.title === "To Its Door" ? `${h.title} > To Its Door` : g.title }))), ...I.ISLES.filter((i) => !i.plan && i !== I.TESTS).flatMap((i) => G.placesOf(i)), ...I.doors().filter((d) => d.place).map((d) => ({ ...G.doorGoal(d), name: `${d.title} ${d.short}` }))].map((g) => ({ name: g.title, ...g })), lost = goals.filter((g) => !wall.some((w) => ` > ${w.way} > `.replace(/ \d+ scenes/, "").includes(` > ${g.name} > `)));
ok(wall.length === goals.length && !lost.length, `Zoo Map leads to all ${goals.length} places, each once (${wall.length}): ${lost.map((g) => g.title)}`);
{ const names = G.placesOf(I.TESTS).map((g) => g.title).join(); ok(names === "Test Hall,Pantheon: Active,Pantheon: Archive", `the Tests island offers all it holds: ${names}`); }
const wrong = wall.filter((w) => { const g = goals.find((g) => w.way.endsWith(`> ${g.title}`) || w.way.endsWith(`> ${g.title} > Go There`)); return g && !["Living Animals", "To Its Door", "Museum Square"].includes(g.title) && !w.end.endsWith(g.title); }); ok(!wrong.length, `and where one comes out has the name that was pressed: ${wrong.map((w) => `${w.way}: ${w.end}`).slice(0, 4)}`);
{ const f = async (who, path = []) => (await walk(who, "wall", path)).form, label = (x) => x.buttons.map(name);
  const a = await f(PEOPLE["in the museum"]), b = await f(PEOPLE["on Tests, from the arena"]);
  const D = I.doors(); ok(D.map((d) => d.title).join() === "Museum,Pantheon,Archive,Nature,Games,Test Hall" && I.ISLES.every((i) => D.some((d) => d.isle === i.key)) && D.every((d, n) => label(a)[n].startsWith(d.title)) && a.buttons.filter((x) => /you are here/.test(x)).length === 1 && /Museum/.test(a.buttons.find((x) => /you are here/.test(x))), `Zoo Map opens with its doors, the one he is behind marked: ${label(a)}`);
  ok(/You are here: §eTests/.test(b.body) && label(b).includes("Back to Where You Were") && /You came from: §eArena/.test(b.body), `on Tests the way back stands beside them: ${label(b)}`);
  const nth = D.findIndex((d) => d.key === "hall"), ask = await f(PEOPLE["in the museum"], [nth]); ok(/Go to Tests\?/.test(ask.title) && /Way back|way back/.test(ask.body) && label(ask).join() === "Go There,Close" || label(ask).join() === "Go There,Back", `before it takes him to Tests it says so: ${plain(ask.title)} ${label(ask)}`);
  await walk(PEOPLE["in the museum"], "wall", [nth], false); ok(p.dimension.id === "qol:museum" && !p.moves, "and nobody is moved before he says yes");
  const back = (await ways(PEOPLE["on Tests, from the arena"], "wall", true)).find((w) => /Back to Where/.test(w.way)); ok(back?.end === "Games: Arena", `Back to Where You Were: ${back?.end}`);
  const all = [a, b, await f(PEOPLE["in the museum"], [0]), await f(PEOPLE["in the museum"], [nth])]; ok(all.every((x) => /^§d(Back|Close)$/.test(x.buttons.at(-1)) && /^§q§m\d§r/.test(x.title)), "the small Back is the last, in the fixed row"); }
// the book: an animal with a room goes to its room, one without to its figure
{ const page = (id) => (q) => T.openPage(q, T.pageOf(id)), press = async (id, who) => { const { form } = await walk(who, page(id), []); const i = form.buttons.findIndex((b) => /Go to Its Room|See It in the Pantheon/.test(b)); if (i < 0) return "no button"; const t = name(form.buttons[i]); let r = await walk(who, page(id), [i], true); if (r.form) await walk(who, page(id), [i, 0], true); return `${t}: ${where()}`; };
  const room = await press("qol:mantis", PEOPLE["in the museum"]), from = await press("qol:mantis", PEOPLE["outside, creative"]), none = await press("qol:mantis", PEOPLE["outside, survival"]), tests = await press("qol:mantis", PEOPLE["on Tests, from the arena"]);
  ok(room === "Go to Its Room: Museum: Mantis" && from === room && tests === room && none === "no button", `the page of an animal with a room leads before it: ${[room, from, tests, none].join("; ")}`);
  const { ANIMALS } = await import("./scripts/tome_data.js"), homeless = ANIMALS.map((a) => a.id).filter((id) => !G.roomOf((x) => T.alias(x) === id)), ends = []; for (const id of homeless) ends.push([id, await press(id, PEOPLE["in the museum"])]);
  ok(ends.every(([, e]) => /^See It in the Pantheon: Tests: Pantheon/.test(e)), `a page whose animal has no room leads to its figure: ${ends.map((e) => e.join(" ")).join("; ") || "none today, each has a room"}`);
  const was = B && G.pantheonOf((id) => id === "qol:deinocheirus"); ok(was?.isle === "tests" && /Deinocheirus/.test(was.title), `and the way there is ready: ${was?.title} at ${was?.x}, ${was?.z}`); }
process.exit(bad ? 1 : 0);
