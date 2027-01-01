// The scenes of the zoo's test hall (lab_scenes.js on lab_stage.js): they run the game's own code, judge what a script can, and leave nothing behind however they end.
import { readFileSync, existsSync } from "node:fs";
import { World } from "./world_mock.mjs";
import { world, system, BlockTypes, __subs } from "@minecraft/server";
BlockTypes.get = (id) => ({ id });
const X = await import("./scripts/zoo_lab.js"), S = await import("./scripts/lab_stage.js"), T = await import("./scripts/lab_scenes.js"), C = await import("./scripts/claws.js"), L = await import("./scripts/zoo_land.js"), Z = await import("./scripts/zoo.js"), Q = await import("./scripts/diag_qr.js"), D = await import("./scripts/pack_diag.js");
const I = await import("./scripts/zoo_isles.js"), E = await import("./scripts/zoo_isle.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const B = L.LAB, F = L.FLOOR, BP = process.env.QOL_BP, RP = process.env.QOL_RP, G = JSON.parse(readFileSync(`${BP}/entities/look_therizinosaurus_canon.json`, "utf8"))["minecraft:entity"];

// ---- the hall, with the pace, the blows and the pushes of the game (the same sums as in king_fight_test)
const w = new World(); w.id = "qol:tests"; globalThis.__dim = w; world.getDimension = () => w; w.playSound = () => {}; w.ents = [];
for (const [x0, y0, z0, x1, y1, z1, t] of I.TESTS.ops()) if (x1 >= 90 && x0 <= 127 && z1 >= 78 && z0 <= 127) w.fill(Math.max(x0, 90), Math.max(y0, F), Math.max(z0, 78), Math.min(x1, 127), Math.min(y1, F + 20), Math.min(z1, 127), t.split(" ")[0].replace(/^(?!.*:)/, "minecraft:"));
for (let x = 90; x <= 127; x++) for (let z = 78; z <= 127; z++) for (let y = F; y <= F + 20; y++) if (!w.m.has(`${x},${y},${z}`)) w.fill(x, y, z, x, y, z, "minecraft:air");
const commands = []; w.runCommand = (c) => { commands.push(c); const a = c.split(" "); if (a[0] !== "fill") return {}; w.fill(...a.slice(1, 7).map(Number), `minecraft:${a[7]}`); for (const k of w.m.keys()) if (k.endsWith("#p")) { const [x, y, z] = k.split("#")[0].split(",").map(Number); if (x >= +a[1] && x <= +a[4] && y >= +a[2] && y <= +a[5] && z >= +a[3] && z <= +a[6]) w.m.delete(k); } return { successCount: 1 }; };
const plain = (t) => t.replace("minecraft:", ""), pen = () => { let out = ""; for (let x = B.x0; x <= B.x1; x++) for (let z = B.z0; z <= B.z1; z++) for (let y = F; y <= F + B.high; y++) out += plain(w.typeAt(x, y, z)) + ","; return out; }, CLEAN = pen();
const solid = (x, y, z) => !/air$|light_block|sapling|fern|litter|sign/.test(w.typeAt(Math.floor(x), y, Math.floor(z)));
const stands = (e) => { const { x, z } = e.location; let y = Math.floor(e.location.y) + 1; while (y > F && !solid(x, y - 1, z)) y--; return y; };
const PACE = (m) => 4.95 * (m / 0.34) ** 1.903, due = [], props = {}; let level = "Normal", frozen = false, folk = [];
system.runTimeout = (f, n = 1) => { due.push([system.currentTick + n, f]); }; system.run = (f) => system.runTimeout(f, 1);
world.getDifficulty = () => level; world.setDifficulty = (l) => { if (frozen) throw new Error("hardcore"); level = l; };
world.getDynamicProperty = (k) => props[k]; world.setDynamicProperty = (k, v) => { if (v === undefined) delete props[k]; else props[k] = v; }; world.getAllPlayers = () => folk; props["qol:isle_tests_built"] = JSON.stringify(E.signOf(I.TESTS));
const raw = w.spawnEntity.bind(w);
w.spawnEntity = (id, l) => { const e = raw(id, l); Object.assign(e, { props: { "qol:look_move": 0 }, yaw: 0, groups: new Set(["qol:roam"]), getProperty(k) { return this.props[k]; }, setProperty(k, v) { this.props[k] = v; }, setRotation(r) { this.yaw = r.y; }, getRotation() { return { x: 0, y: this.yaw }; }, addEffect() {}, applyImpulse() {} });
  e.teleport = (l, o) => { e.location = { ...l }; if (o?.rotation) e.yaw = o.rotation.y; };
  e.triggerEvent = (n) => { const a = G.events[n]; if (!a?.remove) return; for (const g of a.remove.component_groups) e.groups.delete(g); for (const g of a.add.component_groups) e.groups.add(g); Object.assign(e.props, a.set_property); }; return e; };
w.getEntities = ({ type, tags, families, location, maxDistance } = {}) => w.ents.filter((e) => e.isValid && !families && (!type || e.typeId === type) && (!tags || tags.every((t) => e.tags.has(t))) && (!location || Math.hypot(e.location.x - location.x, e.location.z - location.z) <= maxDistance));
const attr = (v, max) => ({ currentValue: v, effectiveMax: max, setCurrentValue(n) { this.currentValue = Math.max(0, Math.min(max, n)); return true; } });
function person(id, more = {}) {
  const parts = { "minecraft:health": attr(13, 20), "minecraft:player.hunger": attr(11, 20), "minecraft:player.saturation": attr(3, 20), "minecraft:player.exhaustion": attr(1.5, 4) }, worn = { Head: null, Chest: null, Legs: null, Feet: null };
  const p = { id, typeId: "minecraft:player", isValid: true, dimension: w, location: { x: B.stand.x, y: F + 1, z: B.stand.z }, yaw: 0, tags: new Set(), dyn: {}, msgs: [], sounds: [], took: [], low: 20, mode: "Survival", parts, worn, ...more,
    getTags: () => [], hasTag: () => false, addTag() {}, sendMessage(m) { p.msgs.push(m); }, onScreenDisplay: { setActionBar(t) { p.bar = t; } }, playSound(s) { p.sounds.push(s); }, getGameMode: () => p.mode, setGameMode(m) { p.mode = m; }, getRotation: () => ({ x: 0, y: p.yaw }), getViewDirection: () => ({ x: -Math.sin(p.yaw * Math.PI / 180), y: 0, z: Math.cos(p.yaw * Math.PI / 180) }),
    getDynamicProperty: (k) => p.dyn[k], setDynamicProperty(k, v) { if (p.full) throw new Error("full"); if (v === undefined) delete p.dyn[k]; else p.dyn[k] = v; },
    teleport(l, o) { p.location = { ...l }; p.dimension = o?.dimension ?? p.dimension; if (o?.rotation) p.yaw = o.rotation.y; p.air = undefined; },
    getComponent: (n) => (n === "minecraft:equippable" ? { getEquipmentSlot: (s) => ({ getItem: () => (worn[s] ? { typeId: worn[s].id, getComponent: () => ({ get damage() { return p.wornNow[s]; }, set damage(v) { p.wornNow[s] = v; } }) } : undefined), setItem(it) { worn[s].damage = p.wornNow[s]; } }) } : parts[n]),
    applyDamage(n) { const t = level === "Easy" ? Math.min(n / 2 + 1, n) : level === "Hard" ? n * 1.5 : n, cut = Object.values(worn).some(Boolean) ? 0.6 : 1, h = parts["minecraft:health"]; for (const s in worn) if (worn[s]) { worn[s].damage += 2; p.wornNow[s] = worn[s].damage; } h.currentValue = Math.max(0, h.currentValue - t * cut); p.low = Math.min(p.low, h.currentValue); p.took.push(t * cut); parts["minecraft:player.exhaustion"].currentValue += 0.1; },
    applyKnockback(v, up) { p.air = { x: v.x * 0.4, z: v.z * 0.4, up, y: 0, drag: 0.546 }; } };
  p.wornNow = {}; return p;
}
const live = () => (globalThis.__intervals ?? []).filter(([f]) => f).length;
system.clearRun = (id) => { const a = globalThis.__intervals; if (a[id - 1]) a[id - 1] = [null, 0]; }; const tickers = [];
system.runInterval = (f, n) => { const a = (globalThis.__intervals ||= []); a.push([f, n]); return a.length; };
// the Evil Fucking Skeletons: their own code and file, on the same floor
const J = await import("./scripts/evil_skeleton.js"), BONES = { [J.SKELETON]: 0, [J.MARROW]: 0 }; for (const id in BONES) BONES[id] = JSON.parse(readFileSync(`${BP}/entities/${id.slice(4)}.json`, "utf8"))["minecraft:entity"].events;
let seed = 7; Math.random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
w.getBlockFromRay = (a, d, o) => { for (let t = 0; t < (o?.maxDistance ?? 1); t += 0.1) { const q = { x: a.x + d.x * t, y: a.y + d.y * t, z: a.z + d.z * t }; if (solid(q.x, Math.floor(q.y), q.z)) return { block: { location: { x: Math.floor(q.x), y: Math.floor(q.y), z: Math.floor(q.z) } }, faceLocation: { x: 0.5, y: 0.5, z: 0.5 } }; } };
const other = w.spawnEntity; w.spawnEntity = (id, l, o) => { const e = other(id, l), ev = BONES[id]; if (!ev) { e.yaw ??= 0; return e; }
  Object.assign(e, { isOnGround: true, v: { x: 0, z: 0 }, hp: attr(36, 36), groups: new Set(), props: { "qol:act": 0, "qol:kind": 0, "qol:arms": 0, "qol:pair": false }, getRotation: () => ({ x: 0, y: e.yaw }), getHeadLocation: () => ({ ...e.location, y: e.location.y + 1.8 }), applyImpulse(i) { e.v.x += i.x; e.v.z += i.z; }, getComponent: (n) => (n === "minecraft:health" ? e.hp : undefined),
    triggerEvent(n) { const a = ev[n]; for (const g of a.remove?.component_groups ?? []) e.groups.delete(g); for (const g of a.add?.component_groups ?? []) e.groups.add(g); Object.assign(e.props, a.set_property); } });
  if (o?.spawnEvent) e.triggerEvent(o.spawnEvent); return e; };
const plainly = w.getEntities; w.getEntities = (q = {}) => (/evil_skeleton|monster/.test(q.families) ? w.ents.filter((e) => e.isValid && e.typeId in BONES && Math.hypot(e.location.x - q.location.x, e.location.z - q.location.z) <= q.maxDistance) : plainly(q));
const walk = (m) => { const a = m.location, go = (x, z) => { if (!solid(x, Math.floor(a.y + 0.2), z) && !solid(x, Math.floor(a.y + 1.2), z)) { a.x = x; a.z = z; } }, foe = J.mindOf(m)?.foe; if (foe && (m.groups.has("qol:chase") || m.groups.has("qol:crawl"))) { const x = foe.location.x - a.x, z = foe.location.z - a.z, d = Math.hypot(x, z); if (d > 1) go(a.x + (x / d) * 0.2, a.z + (z / d) * 0.2); } go(a.x + m.v.x, a.z + m.v.z); m.v.x *= 0.546; m.v.z *= 0.546; };
J.initEvilSkeleton(); X.initLab(); const idle = live(); C.initClaws();
function tick() {
  system.currentTick++; for (const m of w.ents) if (m.v && m.isValid) walk(m);
  for (const p of folk) {
    if (p.air) { const { location: a, air } = p, x = a.x + air.x, z = a.z + air.z; if (!solid(x, Math.floor(a.y + 0.5), z)) { a.x = x; a.z = z; } air.y += air.up; air.up = (air.up - 0.08) * 0.98; air.x *= air.drag; air.z *= air.drag; air.drag = 0.91; a.y = stands(p) + Math.max(0, air.y); if (air.y <= 0) p.air = undefined; } else p.location.y = stands(p); }
  for (const m of w.ents) if (!m.v && m.groups?.has("qol:chase")) { const a = m.location, t = folk[0]?.location, dx = t.x - a.x, dz = t.z - a.z, d = Math.hypot(dx, dz); const g = [...m.groups].map((q) => G.component_groups[q]["minecraft:movement"]?.value).find((v) => v); if (d > 1.5) { a.x += (dx / d) * PACE(g) / 20; a.z += (dz / d) * PACE(g) / 20; } m.yaw = Math.atan2(-dx, dz) * 180 / Math.PI; a.y = stands(m); }
  for (const d of due.splice(0)) if (d[0] <= system.currentTick) d[1](); else due.push(d);
  for (const [f, n] of [...globalThis.__intervals]) if (f && system.currentTick % n === 0) f();
}
const settle = async () => { for (let i = 0; i < 12; i++) await Promise.resolve(); };
const play = async (f, most = 6000) => { let n = 0; while (!f() && n++ < most) { tick(); if (S.playing()?.ask) await settle(); } return n; };
const state = (p) => JSON.stringify([p.mode, ...Object.values(p.parts).map((x) => +x.currentValue.toFixed(4)), Object.values(p.worn).map((x) => x?.damage), p.dyn[S.KEPT] ?? null, level, props[S.WORLD] ?? null]);
const things = () => w.ents.filter((e) => e.isValid && ![X.BOARD, X.SAMPLE].includes(e.typeId)).length, clean = () => !things() && pen() === CLEAN;
const press = (re) => (f) => { const n = f.buttons.findIndex((b) => re.test(b.replace(/§./g, ""))); if (n < 0) throw new Error(`no ${re} on "${f.t}": ${f.buttons}`); return { selection: n }; }, ids = T.SCENES.map((s) => s.id);
const marks = (p) => JSON.parse(p.dyn[S.MARKS] ?? "{}");

// ---- the rows
ok(new Set(ids).size === ids.length && T.SCENES.every((s) => /^[a-z]{3,6}$/.test(s.id) && s.name.length <= 18 && s.look.length <= 130 && existsSync(`${RP}/textures/ui/menu/${s.icon}.png`)), `${ids.length} scenes, each with a key, a short name, a line and a picture that exists`);
ok(ids.slice(0, 5).join() === "blow,shove,race,moves,log" && T.OUTSIDE.length === 3, "the five that matter come first, and what the hall cannot show is named");

// ---- everything, from the post
let p = person("a"); folk = [p]; tick(); for (let i = 0; i < 45; i++) tick();
const was = state(p), quiet = live(); globalThis.__shown = []; globalThis.__answers = [press(/Play Every Scene/)]; X.openPost(p); await settle();
ok(S.playing()?.player === p && live() === quiet + 1, "one tap at the post, and one loop while it plays");
const took = {}, verdicts = {}, left = [];
for (const s of T.SCENES) {
  const from = system.currentTick; globalThis.__answers = [(f) => { verdicts[s.id] = f.b; left.push([s.id, clean(), state(p) === was, live() === quiet, p.location.z < B.front]); return press(/^Good/)(f); }];
  await play(() => S.playing()?.scene !== s); took[s.id] = (system.currentTick - from) / 20;
}
await settle();
ok(left.length === ids.length && left.every((l) => l.slice(1).every(Boolean)), `when the question comes the hall is as it was, and so are health, hunger, armour, game mode and difficulty: ${left.filter((l) => !l.slice(1).every(Boolean)).join(" | ")}`);
ok(Object.entries(took).every(([id, n]) => n >= 10 && n <= 22 && Math.abs(n - T.SCENES.find((s) => s.id === id).secs) < 1), `each takes what its row says: ${Object.entries(took).map((x) => x.join(" ")).join(", ")}`);
const all = marks(p); ok(ids.every((id) => all[id]?.m === "good" && all[id].v === D.PACK_VERSION) && ids.filter((id) => !/moves|kinds/.test(id)).every((id) => all[id].ok === true) && all.moves.ok === null && all.kinds.ok === null, `what a script can judge it judged: ${ids.map((id) => `${id} ${all[id]?.ok} ${all[id]?.text}`).join(" | ")}`);
ok(all.blow.qr === "6/10/14" && p.low >= 5, `hearts counted on each difficulty (${all.blow.qr}), and he never went under two and a half hearts: ${p.low}`);
const pages = globalThis.__shown, board = pages.at(-1); ok(!S.playing() && /Mechanics Report/.test(board.title) && p.sounds.at(-1) === "random.levelup" && T.SCENES.every((s) => board.buttons.some((b) => b.includes(s.name))) && board.buttons.length <= 7 && board.buttons[0].includes(D.PACK_VERSION) && board.body.includes(Q.QR_DARK), `at the end the board: QR, version, and every scene with its mark on ${board.buttons.length} rows`);
const qr = S.marksQr(p, { os: "Android", mem: 4, view: 96, gfx: "Deferred" }, D.PACK_VERSION); ok(qr.length <= Q.QR_MAX_BYTES && ids.every((id) => qr.includes(` ${id}=g`)) && / blow=g\+6\/10\/14/.test(qr), `and the QR has it all in ${qr.length} bytes: ${qr}`);

for (let i = 0; i < 5; i++) tick(); await settle();
// ---- one alone, seen twice, marked odd, and another day
globalThis.__shown = []; globalThis.__answers = [press(/^A Log Grows Old/), press(/See It Again/), press(/^Odd/)]; X.openPost(p); await settle(); const first = system.currentTick; await play(() => !S.playing()); await settle();
ok(marks(p).log.m === "odd" && (system.currentTick - first) / 20 > 30 && marks(p).blow.m === "good" && clean(), "one scene alone, seen again before it is marked; the other marks stay");
p.dyn[S.MARKS] = JSON.stringify(Object.fromEntries(Object.entries(marks(p)).map(([k, m]) => [k, k === "blow" || k === "race" ? { ...m, v: "2.0.0" } : m])));
globalThis.__shown = []; globalThis.__answers = [press(/Go On: 2 Left/), () => ({ canceled: true, cancelationReason: "UserClosed" })]; X.openPost(p); await settle(); await play(() => !S.playing()); await settle();
{ const post = globalThis.__shown[0]; ok(post.buttons.some((b) => /The Heavy Blow[^]*15 s.*Good.*in 2\.0\.0/.test(b.replace(/§./g, ""))) && post.buttons.some((b) => /A Log.*[^]*Odd/.test(b)) && marks(p).blow.v === "2.0.0" && state(p) === was && clean(), "the next day it goes on with what this version has not seen; the cross stops and marks nothing");
  ok(post.buttons.length <= 16 && post.buttons.slice(1, 11).every((b) => /Mechanics/.test(b)) && post.buttons.slice(11, 14).every((b) => /Performance/.test(b)) && post.buttons.every((b) => b.split("\n").length === 2 && b.replace(/§./g, "").split("\n")[1].length <= 62) && post.icons.every((i) => existsSync(`${RP}/${i}.png`)), `one list for both kinds, a name and a line each: ${post.buttons.length} rows, longest line ${Math.max(...post.buttons.map((b) => b.replace(/§./g, "").split("\n")[1].length))}`); }

// ---- every way out, in every scene and at many moments
const ends = { "walks off": (q) => { q.location = { x: 0.5, y: F + 1, z: 0.5 }; }, "goes to another world": (q) => { q.dimension = { id: "minecraft:overworld", getEntities: () => [] }; }, "the island is rebuilt": () => { props["qol:isle_tests_pending"] = "[[96,96]]"; } };
for (const [how, act] of Object.entries(ends)) { let n = 0; const wrong = [];
  for (const id of ids) for (const at of [3, 60, 97, 131, 178, 233, 301]) {
    const q = person("q", { mode: n % 2 ? "Creative" : "Survival" }); folk = [q]; const before = state(q); X.openPost(q); S.stopScenes(); if (!S.playScenes(q, w, {}, [id], () => {})) { wrong.push(`${id} no start`); continue; }
    for (let i = 0; i < at && !S.playing()?.ask; i++) tick(); if (S.playing()?.ask) { S.stopScenes(); continue; } act(q); const to = how === "the island is rebuilt" ? B.stand : q.location, where = q.dimension; for (let i = 0; i < 25; i++) tick(); if (q.dimension !== where || Math.hypot(q.location.x - to.x, q.location.z - to.z) > 0.1) wrong.push(`${id} ${at} moved`); q.dimension = w; n++;
    if (S.playing() || state(q) !== before || !clean() || live() !== quiet) wrong.push(`${id} ${at}: ${S.playing() ? "plays" : ""} ${state(q)} ${clean()}`); delete props["qol:isle_tests_pending"];
  }
  ok(n > 30 && !wrong.length, `${how} half way (${n} times): nothing left, he is as before ${wrong.slice(0, 3)}`); }
{ let n = 0; const wrong = [];                                 // he quits: he is gone in that very tick, and gets his things back when he comes again
  for (const id of ids) for (const at of [3, 97, 178, 233]) {
    const q = person("q"); folk = [q]; const before = state(q); S.playScenes(q, w, {}, [id], () => {}); for (let i = 0; i < at && !S.playing()?.ask; i++) tick(); if (S.playing()?.ask) { S.stopScenes(); continue; }
    q.isValid = false; folk = []; X.labForget("q"); n++; if (S.playing() || !clean() || level !== "Normal" || live() !== quiet) wrong.push(`${id} ${at} left`);
    q.isValid = true; folk = [q]; for (const f of __subs["after.playerSpawn"]) try { f({ player: q, initialSpawn: true }); } catch { /* other scripts */ } if (state(q) !== before || q.location.z >= B.front) wrong.push(`${id} ${at} ${state(q)}`);
  }
  ok(n > 15 && !wrong.length, `quits half way (${n} times): hall and difficulty at once, the rest when he is back ${wrong.slice(0, 3)}`); }
{ let n = 0; const wrong = [];                                 // the game closes: no script runs any more. What lay in the world stays as it was, and a fresh script finds it
  for (const id of ids) for (const at of [60, 131, 233]) {
    const q = person("q"); folk = [q]; const before = state(q); S.playScenes(q, w, {}, [id], () => {}); for (let i = 0; i < at; i++) tick(); if (S.playing()?.ask) { S.stopScenes(); continue; }
    const then = { m: new Map(w.m), props: { ...props }, dyn: { ...q.dyn }, level, mode: q.mode, vals: Object.values(q.parts).map((x) => x.currentValue), at: { ...q.location } }; S.stopScenes(); due.length = 0;
    w.m = then.m; for (const k in props) delete props[k]; Object.assign(props, then.props); q.dyn = then.dyn; level = then.level; q.mode = then.mode; Object.values(q.parts).forEach((x, i) => { x.currentValue = then.vals[i]; }); q.location = then.at; raw(C.KING, { x: 110, y: F + 1, z: 110 }).addTag(S.TAG);
    const N = await import(`./scripts/lab_stage.js?${id}${at}`), subs = __subs["after.playerSpawn"].length; N.initStage(); for (let i = 0; i < 3; i++) tick(); __subs["after.playerSpawn"][subs]({ player: q, initialSpawn: true }); N.sweepPen(w); n++;
    for (const e of [...w.ents]) if (e.tags.has(S.TAG) && e.typeId === C.KING) e.remove();       // zoo_lab.js does this for whoever comes in first: lab_test
    if (state(q) !== before || pen() !== CLEAN || q.location.z >= B.front) wrong.push(`${id} ${at}: ${state(q)} ${pen() === CLEAN}`);
  }
  ok(n > 10 && !wrong.length, `the game closes half way (${n} times): all is given back at the next start ${wrong.slice(0, 3)}`); }
{ const q = person("q"); folk = [q]; const before = state(q); S.playScenes(q, w, {}, ["blow"], () => {}); for (let i = 0; i < 90; i++) tick(); q.parts["minecraft:health"].currentValue = 0; tick(); const dead = !S.playing() && q.parts["minecraft:health"].currentValue === 0 && clean() && level === "Normal";
  q.parts["minecraft:health"].currentValue = 20; for (const f of __subs["after.playerSpawn"]) try { f({ player: q, initialSpawn: false }); } catch { /* other scripts */ } ok(dead && state(q) === before, "he dies of something else: nobody touches the dead, and after it he has his mode and hunger again"); }

// ---- two in the hall
{ const a = person("a1"), b = person("b1"); b.location = { x: 115.5, y: F + 1, z: 111.5 }; folk = [a, b]; const before = state(b); S.playScenes(a, w, {}, ["blow"], () => {}); ok(!S.playScenes(b, w, {}, ["log"], () => {}) && !X.startTest(b) && /Somebody else/.test(b.msgs.at(-1)), "two in the hall: one plays at a time, and no performance test meanwhile");
  globalThis.__answers = [press(/^Skip/)]; await play(() => !S.playing()); ok(!b.took.length && state(b) === before && a.took.length === 3 && marks(a).blow.m === "skip" && !Object.keys(marks(b)).length, "the other one, even beside him in the pen, is never hit and gets no mark"); }

// ---- the game says no, and what he wears
{ const q = person("h"); folk = [q]; frozen = true; level = "Hard"; S.playScenes(q, w, {}, ["blow"], () => {}); globalThis.__answers = [press(/^Good/)]; await play(() => !S.playing()); ok(q.took.length === 1 && marks(q).blow.qr === "14" && marks(q).blow.ok === true && level === "Hard", "where the difficulty cannot be set it judges the present one and says so: " + marks(q).blow.text); frozen = false; level = "Normal"; }
{ const q = person("h"); q.worn.Chest = { id: "minecraft:iron_chestplate", damage: 7 }; q.wornNow.Chest = 7; folk = [q]; const before = state(q); S.playScenes(q, w, {}, ["blow"], () => {}); globalThis.__answers = [press(/^Good/)]; await play(() => !S.playing()); ok(marks(q).blow.ok === null && /you wear some/.test(marks(q).blow.text) && state(q) === before, "in armour it does not pretend to judge, and the armour is as whole as before "); }
{ const q = person("f", { full: true }); folk = [q]; S.playScenes(q, w, {}, ["blow"], () => {}); ok(!S.playing() && /could not begin/.test(q.msgs.at(-1)) && q.mode === "Survival" && clean(), "if it cannot write down what it borrows, it does not begin"); }

// ---- the skeletons: with other luck too, never a death, and nothing of theirs stays
{ const got = {}, bad = []; for (let n = 0; n < 12; n++) for (const id of ["jaw", "throw", "pack"]) { seed = 1000 + n * 77; const q = person("s"); folk = [q]; const before = state(q); globalThis.__answers = [press(/^Good/)]; S.playScenes(q, w, {}, [id], () => {}); await play(() => !S.playing()); const f = marks(q)[id]; (got[id] ??= []).push(f?.ok); if (!f || q.low < 4 || !clean() || state(q) !== before) bad.push(`${id} ${n}: ${f?.text} low ${q.low} ${clean()} ${state(q) === before}`); S.stopScenes(); }
  ok(!bad.length && Object.values(got).every((l) => l.filter((x) => x === true).length >= 11), `twelve times each: ${Object.entries(got).map(([k, l]) => `${k} ${l.filter((x) => x === true).length}`).join(", ")} as planned; nobody died ${bad.slice(0, 3)}`); }
// what a blow took is to be seen: health stays down for about a second, and the line says who gives it back. Shorter only where the next blow could kill (four at once), and the figures are the same
{ const wrong = [], seen = {}, qrs = []; for (let n = 0; n < 12; n++) for (const id of ["jaw", "throw", "pack"]) { seed = 1000 + n * 77; const q = person("s"); folk = [q]; globalThis.__answers = [press(/^Good/)]; S.playScenes(q, w, {}, [id], () => {});
    let down = 0, hits = 0, said = true; const h = q.parts["minecraft:health"]; for (let i = 0; i < 900 && S.playing() && !S.playing().ask; i++) { tick(); if (S.playing()?.ask) break; if (q.took.length > hits) { hits = q.took.length; if (i > 50 && h.currentValue < 20) down = 1; } else if (down) { if (h.currentValue < 20) { down++; if (down === 10 && !/the hall heals you/.test(q.bar)) said = false; } else { (seen[id] ??= []).push(down); down = 0; } } }
    if (!said) wrong.push(`${id} ${n} says nothing`); if (q.low < 4) wrong.push(`${id} ${n} down to ${q.low}`); await play(() => !S.playing()); qrs.push(marks(q)[id].qr); }
  ok(!wrong.length && ["jaw", "throw", "pack"].every((id) => seen[id]?.length > 11 && seen[id].every((x) => x <= 21)) && seen.jaw.every((x) => x > 18) && seen.throw.every((x) => x > 18) && seen.pack.filter((x) => x > 18).length > seen.pack.length / 2, `a blow is seen for about a second: ${Object.entries(seen).map(([k, l]) => `${k} ${Math.min(...l)} to ${Math.max(...l)} ticks`).join(", ")} ${wrong.slice(0, 3)}`);
  if (process.env.SHOW) console.log(qrs.join(" ")); ok(qrs.filter((x, i) => i % 3 === 0).every((x) => x === "5/12") && qrs.filter((x, i) => i % 3 === 1).every((x) => x.startsWith("7/3/")), `and what is measured stays: ${qrs.slice(0, 3)}`); }
{ const q = person("s"); folk = [q]; S.playScenes(q, w, {}, ["throw"], () => {}); let flew = false; for (let i = 0; i < 300 && !flew; i++) { tick(); flew = J.flying.length > 0; } const thrown = w.ents.some((e) => e.isValid && e.typeId === J.THROWN); S.stopScenes(); ok(flew && thrown && clean(), "stopped while the jaw is in the air: it is taken away too"); tick(); tick(); ok(!J.flying.length, "and their own list forgets it"); }
{ const q = person("h"); folk = [q]; frozen = true; level = "Hard"; const r = []; for (const id of ["jaw", "throw", "pack"]) { globalThis.__answers = [press(/^Skip/)]; S.playScenes(q, w, {}, [id], () => {}); await play(() => !S.playing()); r.push(marks(q)[id].ok === null && !q.took.length && clean()); S.stopScenes(); } frozen = false; level = "Normal"; ok(r.every(Boolean), "where the difficulty cannot be changed they say so and nobody is hit"); }

// ---- idle it costs nothing
{ folk = [person("z")]; for (let i = 0; i < 60; i++) tick(); const n = commands.length, writes = w.writes, people = w.ents.length, kept = JSON.stringify(props); for (let i = 0; i < 1200; i++) tick(); ok(live() === quiet && quiet === idle + 1 && commands.length === n && w.writes === writes && w.ents.length === people && JSON.stringify(props) === kept, `a minute in the idle hall: no loop, command, block, animal or saved word more (${idle} loops of the hall, as before)`); }
{ const e = w.spawnEntity(J.SKELETON, { x: 110, y: F + 1, z: 110 }); e.addTag(S.WILD); const N = await import("./scripts/zoo_lab.js?again"); N.initLab(); const q = person("n"); folk = [q]; for (let i = 0; i < 60; i++) tick(); ok(!e.isValid, "one left behind by a game that closed is gone as soon as somebody comes in"); }
process.exit(bad ? 1 : 0);
