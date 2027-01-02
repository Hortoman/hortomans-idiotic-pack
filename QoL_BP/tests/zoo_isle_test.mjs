// The Tests island (zoo_isle.js, zoo_isles.js) is built by itself on the first visit, piece by piece, and again when its list of blocks changes; who waits is not moved before he can stand there, and everybody gets back.
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const I = await import("./scripts/zoo_isles.js"), E = await import("./scripts/zoo_isle.js"), Z = await import("./scripts/zoo.js"), L = await import("./scripts/zoo_land.js"), P = await import("./scripts/pantheon.js"), G = await import("./scripts/zoo_guide.js"), { lampsOf } = await import("./scripts/zoo_lamps.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const F = L.FLOOR, T = I.TESTS, [land] = T.land(), ops = T.ops();

// ---- the list itself
ok(new Set(I.ISLES.map((i) => i.key)).size === I.ISLES.length && new Set(I.ISLES.map((i) => i.dim)).size === I.ISLES.length && I.ISLES.every((i) => i.title && i.short && i.icon), "every island has its own name, dimension, words and picture");
const out = ops.filter((o) => o[0] < land.x0 || o[3] > land.x1 || o[2] < land.z0 || o[5] > land.z1); ok(!out.length && ops[0].slice(0, 6).join() === [land.x0, F, land.z0, land.x1, F, land.z1].join(), `its blocks stay on its land, and the floor of all of it comes first: ${out.length}`);
const places = T.places(), over = places.flatMap((a, i) => places.slice(i + 1).filter((b) => a.x0 <= b.x1 && b.x0 <= a.x1 && a.z0 <= b.z1 && b.z0 <= a.z1).map((b) => `${a.title} and ${b.title}`)); ok(!over.length, `no two places lie in each other ${over}`);
ok(!L.grounds().some((o) => /^qol:lab_/.test(o[6])) && !Z.design(Z.plan()).some((o) => /^qol:lab_/.test(o[6])), "nothing of the hall is left in the plan of the main island");

// ---- a world that keeps what is filled, a clock, and land that comes late
const W = 192, LOW = 0, H = 128, X0 = -32, Z0 = -96, names = ["air", "his"], no = new Map([["air", 0], ["his", 1]]), code = (t) => { if (!no.has(t)) { no.set(t, names.length); names.push(t); } return no.get(t); };
const idx = (x, y, z) => ((y - LOW) * 256 + (z - Z0)) * W + (x - X0), lay = (g, [x0, y0, z0, x1, y1, z1], n) => { for (let y = Math.max(y0, LOW); y <= Math.min(y1, LOW + H - 1); y++) for (let z = z0; z <= z1; z++) g.fill(n, idx(x0, y, z), idx(x1, y, z) + 1); };
const want = new Uint16Array(W * 256 * H); const put = (g, o) => { const [, t, keep, was] = /^(.+?)( keep| replace (\S+))?$/.exec(o[6]), n = code(t); if (!keep) return lay(g, o, n); for (let y = o[1]; y <= o[4]; y++) for (let z = o[2]; z <= o[5]; z++) for (let x = o[0]; x <= o[3]; x++) { const i = idx(x, y, z); if (was ? names[g[i]].split(" ")[0] === was : !g[i]) g[i] = n; } };
const bare = new Uint16Array(W * 256 * H); for (const o of ops) put(bare, o); want.set(bare); for (const o of lampsOf("tests")) put(want, o);
let now = 0, queue = [], jobs = [], commands = 0; system.runTimeout = (f, n = 1) => { queue.push([now + Math.max(1, n), f]); }; system.run = (f) => system.runTimeout(f, 1); system.runJob = (g) => { jobs.push(g); };
const STEPS = 4;                                              // parts of a job in one tick: the game gives it what is left of the tick
const areas = new Map(), LATE = 30; let most = 0;
function make(id, g) { const w = new World(); w.id = id; w.ents = []; w.g = g;
  w.runCommand = (c) => { const q = c.split(" "); commands++; if (q[0] === "fill") { const m = /^fill (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (.+)$/.exec(c), b = m.slice(1, 7).map(Number); if (g) { if (!w.up(b[0], b[2]) || !w.up(b[3], b[5])) throw new Error(`not loaded: ${c}`); put(g, [...b, m[7]]); } } else if (q[1] === "add") { if (areas.has(q[8])) throw new Error("that name is taken"); areas.set(q[8], { w, x0: +q[2], z0: +q[4], x1: +q[5], z1: +q[7], from: now }); most = Math.max(most, areas.size); } else if (q[1] === "remove") { if (!areas.delete(q[2])) throw new Error("no such area"); } return { successCount: 1 }; };
  w.up = (x, z) => world.getAllPlayers().some((p) => p.dimension === w && Math.hypot(p.location.x - x, p.location.z - z) < 48) || [...areas.values()].some((a) => a.w === w && now - a.from >= LATE && x >> 4 >= a.x0 >> 4 && x >> 4 <= a.x1 >> 4 && z >> 4 >= a.z0 >> 4 && z >> 4 <= a.z1 >> 4);
  w.getBlock = ({ x, y, z }) => { x = Math.floor(x); z = Math.floor(z); if (!w.up(x, z)) return undefined; const t = g ? names[g[idx(x, Math.floor(y), z)]].split(" ")[0] : y <= F ? "stone" : "air"; return { typeId: "minecraft:" + t, isAir: t === "air", isLiquid: false, getComponent: () => undefined, setType() {}, setPermutation() {} }; };
  w.getEntities = ({ tags } = {}) => w.ents.filter((e) => e.isValid && (!tags || tags.every((t) => e.tags.has(t)))); return w; }
const grid = new Uint16Array(W * 256 * H), isle = make("qol:tests", grid), main = make("qol:zoo"), home = make("minecraft:overworld"); let there = false;
world.getDimension = (id) => { const d = { "qol:tests": there ? isle : undefined, "qol:zoo": main, overworld: home, "minecraft:overworld": home }[id]; if (!d) throw new Error("no such dimension"); return d; };
const props = { "qol:zoo_built": Z.signature(), "qol:zoo_pending": "[]" }; world.getDynamicProperty = (k) => props[k]; world.setDynamicProperty = (k, v) => { if (v === undefined) delete props[k]; else props[k] = v; };
let folk = []; world.getAllPlayers = () => folk;
const who = (w, l) => { const p = mkPlayer("p" + Math.random(), w, 0, 0); p.isValid = true; p.location = { ...l }; p.rot = { x: 0, y: 90 }; p.getRotation = () => p.rot; p.moves = []; p.teleport = (to, o = {}) => { p.location = { x: to.x, y: to.y, z: to.z }; if (o.dimension) p.dimension = o.dimension; if (o.rotation) p.rot = o.rotation; p.moves.push([now, p.dimension.id]); }; p.addEffect = () => {}; return p; };
E.initIsles(); const [tick, pace] = globalThis.__intervals.at(-1); G.usePlan(() => Z.plan()); let fell = 0;
const pass = (n, until = () => false) => { for (const end = now + n; now < end && !until();) { now++; system.currentTick = now; const due = queue.filter(([t]) => t <= now); queue = queue.filter(([t]) => t > now); for (const [, f] of due) f(); for (const g of [...jobs]) for (let i = 0; i < STEPS; i++) if (g.next().done) { jobs = jobs.filter((x) => x !== g); break; } if (now % pace === 0) tick(); Z.zooTick(now); for (const p of folk) if (p.dimension === isle && isle.getBlock({ ...p.location, y: F })?.isAir !== false) fell++; } };
const wrong = () => { let n = 0, first = ""; for (let i = 0; i < grid.length; i++) if (grid[i] !== want[i]) { n++; first ||= `${names[grid[i]]} should be ${names[want[i]]} at ${(i % W) + X0} ${Math.floor(i / W / 256) + LOW} ${(Math.floor(i / W) % 256) + Z0}`; } return n ? `${n} ${first}` : ""; };

// ---- the first visit
const p = who(home, { x: 300.5, y: 70, z: -40.5 }); folk = [p];
ok(E.isleEnter(p, T) === false && /open it once more/.test(p.msgs.at(-1)) && !p.moves.length, "a world that has not read the new dimension yet: said so, nobody moved"); there = true;
const done = []; E.isleEnter(p, T, places[0], (why) => done.push(why ?? "there")); pass(20); ok(!p.moves.length && /stay where you are/.test(p.msgs.at(-1)), "he stays at home while the first piece is built"); ok(E.isleEnter(p, T, places[1], (why) => done.push(why)) === false && done.join() === "busy", "a second tap meanwhile starts nothing");
pass(3000, () => p.moves.length); const first = now; ok(p.dimension === isle && Math.hypot(p.location.x - L.LAB.stand.x, p.location.z - L.LAB.stand.z) < 0.1 && done.at(-1) === "there" && !isle.getBlock({ ...p.location, y: F }).isAir && isle.getBlock(p.location).isAir, `then he stands in the hall, on its floor (${(first / 20).toFixed(0)} s on this clock)`);
pass(6000, () => E.isReady(T)); const all = now; ok(E.isReady(T) && !wrong(), `and the rest is built round him: every block is the one of the plan ${wrong()}`);
pass(200); ok(!areas.size && most <= 3, `no land is kept loaded afterwards (at most ${most} areas at a time)`);
const fills = commands; console.log(`     ${ops.length} fills in the plan, ${commands} commands, first step after ${(first / 20).toFixed(0)} s and all of it after ${(all / 20).toFixed(0)} s if land takes ${LATE / 20} s to load and a tick does ${STEPS} parts`);
ok(JSON.parse(p.props["qol:zoo_home"]).x === 300.5, "his place outside is kept"); ok(!E.backOf(p), "from outside there is no other island to go back to: Leave the Zoo is his way");

// ---- an older list: what stood there goes, and what he built
props["qol:lab_marks"] = "x"; p.props["qol:lab_marks"] = '{"blow":{"m":"good"}}'; lay(grid, [land.x0 + 3, F + 1, land.z0 + 3, land.x0 + 9, F + 20, land.z0 + 9], code("his")); lay(grid, [105, F + 3, 70, 106, F + 30, 71], code("his"));
const old = isle.spawnEntity("qol:lab_board", { x: 110, y: F + 1, z: 88 }); old.addTag("qolzoo_lab"); const pet = isle.spawnEntity("minecraft:wolf", { x: 105, y: F + 1, z: 88 });
props["qol:isle_tests_built"] = '"older"'; fell = 0; pass(20); pass(6000, () => E.isReady(T)); ok(E.isReady(T) && !wrong(), `built anew with somebody inside: every block is the one of the plan, what he had built himself is cleared ${wrong()}`);
ok(!old.isValid && pet.isValid && !fell, `the old figures are gone, his wolf is not, and the floor was never away under his feet (${fell})`); ok(p.props["qol:lab_marks"] === '{"blow":{"m":"good"}}', "his marks of the test hall are still there");
{ const now2 = commands; E.isleRebuild(p); pass(20); pass(6000, () => E.isReady(T)); ok(commands > now2 && !wrong(), "Rebuild This Island does the same by hand"); }

// ---- the lamps are a list of their own: a world whose island already stands gets them, and nothing else in it changes
{ const mine = lampsOf("tests"), his = [[110, F + 2, 90], [110, F + 3, 90]]; ok(mine.length && !wrong(), `${mine.length} rows of lamps, laid with the first build`);
  grid.set(bare); delete props["qol:isle_tests_light"]; for (const [x, y, z] of his) lay(grid, [x, y, z, x, y, z], code("his")); const [lx, ly, lz] = mine[0]; lay(grid, [lx, ly, lz, lx, ly, lz], code("his")); his.push([lx, ly, lz]);
  const sent = [], run = isle.runCommand; isle.runCommand = (c) => { sent.push(c); return run(c); }; const before = now; pass(3000, () => !E.unlit(T).length); const took = now - before; pass(100);
  const left = his.filter(([x, y, z]) => names[grid[idx(x, y, z)]] === "his"); for (const [x, y, z] of his) grid[idx(x, y, z)] = want[idx(x, y, z)];
  ok(!E.unlit(T).length && !wrong() && left.length === his.length, `an island built by an older version gets its lamps (${(took / 20).toFixed(0)} s on this clock), what he put there stays, a block of his in a lamp's own place too ${wrong()}`);
  const fills = sent.filter((c) => c.startsWith("fill")); ok(fills.length <= mine.length * 2 && fills.every((c) => / (keep|replace \S+)$/.test(c)), `only the lamps are laid, nothing is cleared: ${fills.length} fills`);
  sent.length = 0; pass(400); ok(!sent.length && !areas.size, "after that it costs nothing any more, and no land stays loaded"); isle.runCommand = run; }

// ---- whoever comes back to ground that is another one now, or falls beside it
{ const home2 = T.arrive, back = (l, o = {}) => { const q = who(isle, l); Object.assign(q, o); folk = [q]; pass(200); return q; }, at2 = (q) => Math.hypot(q.location.x - home2.x, q.location.y - home2.y, q.location.z - home2.z) < 0.1, k = P.pantheon().spots[3].to;
  ok(!back({ ...k }).moves.length, "who stands well stays where he is"); lay(grid, [Math.floor(k.x), F + 1, Math.floor(k.z), Math.floor(k.x), F + 3, Math.floor(k.z)], code("stone")); ok(at2(back({ ...k })), "whose place is solid now is set down at the arrival"); lay(grid, [Math.floor(k.x), F + 1, Math.floor(k.z), Math.floor(k.x), F + 3, Math.floor(k.z)], code("air")); for (let y = F + 1; y < F + 4; y++) grid[idx(Math.floor(k.x), y, Math.floor(k.z))] = want[idx(Math.floor(k.x), y, Math.floor(k.z))];
  ok(at2(back({ ...k, y: F + 30 })), "who stood on a roof that is gone, too"); ok(!back({ ...k, y: F + 30 }, { isFlying: true }).moves.length, "who flies is left alone"); ok(at2(back({ x: 400, y: F - 60, z: 400 })), "who falls beside the island comes up again");
  props["qol:humbaba_undo"] = JSON.stringify({ "qol:tests": [[1, 64, 1, "stone"]], "minecraft:overworld": [[1, 64, 1, "stone"]] }); folk = [p]; E.isleRebuild(p); pass(20); pass(6000, () => E.isReady(T)); ok(props["qol:humbaba_undo"] === '{"minecraft:overworld":[[1,64,1,"stone"]]}', "what a broken-off fight had written down is not put back into new ground"); delete props["qol:humbaba_undo"]; }

// ---- between the islands
main.up = () => true; home.up = () => true; p.moves = []; const went = []; E.travel(p, { title: "x", to: { x: 82.5, y: F + 1, z: 75.5 }, look: { x: 82.5, y: F + 2, z: 60 } }, (why) => went.push(why ?? "there")); pass(600, () => went.length); ok(p.dimension === main && went.join() === "there" && Math.abs(p.location.z - 75.5) < 2, `from Tests to a place of the main island: ${went}`);
ok(JSON.parse(p.props["qol:zoo_home"]).x === 300.5, "the place outside is not overwritten on the way");
p.location = { x: 82.5, y: F + 1, z: 75.5 }; p.rot = { x: 0, y: 180 }; E.travel(p, { isle: "tests", ...places[1] }, (why) => went.push(why ?? "there")); pass(600, () => went.length > 1); ok(p.dimension === isle && went.at(-1) === "there", "and back to the Pantheon"); pass(200);
ok(E.backOf(p)?.z === 75.5, "now there is a way back"); E.goBack(p, (why) => went.push(why ?? "there")); pass(600, () => went.length > 2); ok(p.dimension === main && Math.hypot(p.location.x - 82.5, p.location.z - 75.5) < 0.1 && Math.abs(Math.abs(p.rot.y) - 180) < 1, `Back to Where You Were: the same spot, looking the same way (${p.location.x}, ${p.location.z}, ${p.rot.y})`);
E.travel(p, { isle: "tests", ...places[1] }, () => went.push("there")); pass(600, () => went.length > 3); ok(Z.zooLeave(p) && p.dimension === home && p.location.x === 300.5, "Leave the Zoo leads home from Tests too");
folk = []; pass(300); ok(!areas.size, "nobody there: nothing of it is held");

// ---- one trip right after another, and two people at once: each trip loads the land at its own end
{ const far = T.places().sort((a, b) => b.to.z - a.to.z), ends = [far[0], far.at(-1)], w = []; const q = who(home, { x: 1.5, y: 70, z: 1.5 }), r = who(home, { x: 2.5, y: 70, z: 1.5 }); ok(Math.hypot(ends[0].to.x - ends[1].to.x, ends[0].to.z - ends[1].to.z) > 64, "two places so far apart that one does not load the other");
  const there = (o, g) => o.dimension === isle && Math.hypot(o.location.x - g.to.x, o.location.z - g.to.z) < 0.1, go = (o, g, t) => E.travel(o, { isle: "tests", ...g }, (why) => w.push(t + (why ?? "there")));
  folk = [q]; for (let i = 0; i < 6; i++) { const g = ends[i % 2], n = w.length; go(q, g, ""); pass(200, () => w.length > n); if (!there(q, g)) w.push("not at " + g.title); pass(5); } ok(w.join() === Array(6).fill("there").join(), `six trips to and fro, the next one right after the one before: ${w}`);
  pass(200); ok(!areas.size, "and no land stays loaded"); folk = [q, r]; w.length = 0; q.dimension = r.dimension = home; pass(200); go(q, ends[0], "q "); go(r, ends[1], "r "); pass(200, () => w.length > 1); ok(there(q, ends[0]) && there(r, ends[1]) && w.length === 2, `two people to two places at once: ${w}`);
  const crowd = Array.from({ length: 5 }, () => who(home, { x: 1.5, y: 70, z: 1.5 })); folk = crowd; w.length = 0; pass(200); crowd.forEach((o, n) => go(o, ends[n % 2], "")); pass(900, () => w.length > 4); ok(crowd.every((o, n) => there(o, ends[n % 2])) && w.every((t) => t === "there"), `five at once: nobody is turned away (${w})`);
  folk = [q]; q.dimension = home; pass(200); go(q, ends[0], ""); E.isleForget(q.id); folk = []; pass(200); ok(!areas.size && most <= 4, `who leaves the game on the way leaves no land loaded (at most ${most} areas at a time)`); }

// ---- arriving: each place can be stood on
const at = (x, y, z) => names[want[idx(Math.floor(x), Math.floor(y), Math.floor(z))]].split(" ")[0], feet = [...places, ...P.pantheon().spots.map((s) => ({ title: s.body.id, to: s.to })), { title: "arrival", to: T.arrive }].filter((g) => at(g.to.x, F, g.to.z) === "air" || [F + 1, F + 2].some((y) => !/^(air|light_block)/.test(at(g.to.x, y, g.to.z)))).map((g) => g.title); ok(!feet.length, `firm ground and free air at every place one is taken to ${feet.slice(0, 5)}`);
process.exit(bad ? 1 : 0);
