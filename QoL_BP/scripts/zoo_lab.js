// The zoo's test hall (on the Tests island, zoo_isles.js) and the one menu of its post. Two kinds of tests: MECHANICS, short scenes that set themselves up before him (lab_scenes.js plays on lab_stage.js), and PERFORMANCE, all of this file.
// Performance: one button, and the test does everything by itself: put the phone down and come back.
// It stands the player on one spot and works through the rows. A row is one question in four columns: the thing as it is, changed, changed, as it is again. The board stays until he walks out. Two kinds of figures:
// - the board (qol:lab_board, made by make_zoo_lab.py) counts frames on each player's own device. Scripts never see those numbers: take a picture of it, whenever.
// - the results page has what a script can time: our loops, the world's speed and the longest tick. Animals' own minds only show in the last two, and only past 50 ms a tick.
// Old, new, new, old: a phone slows down as it warms up, and this way it weighs the same on both sides. An empty hall cannot show the heat, because a phone stops at 60 frames. How to read the picture: performance.md, or tools/phone_ruler.py --read.
import { world, system } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { ZOO } from "./zoo_data.js";
import { FLOOR, LAB } from "./zoo_land.js";
import { TESTS } from "./zoo_isles.js";
import { dimensionOf, isReady, askTests, isleEnter } from "./zoo_isle.js";
import { holdTerrain, terrainBusy } from "./zoo_terrain.js";
import { showActions, showWithRetry } from "./zoo_diag.js";
import { QR_MAX_BYTES, qrPayload, qrText } from "./diag_qr.js";
import { PACK_VERSION } from "./pack_diag.js";
import { getCfg } from "./config.js";
import { rulerStart, rulerStop, timed } from "./ruler.js";
import { warnOnce } from "./util.js";
import { SCENES, OUTSIDE } from "./lab_scenes.js";
import { TAG, WILD, WORDS, askAgain, fresh, initStage, marksOf, marksQr, playing, playScenes, secondsOf, stageForget, stopScenes, sweepPen, toSee } from "./lab_stage.js";

export const POST = "qol:lab_post", BOARD = "qol:lab_board", BUSH = "qol:lab_bush", SAMPLE = "qol:tint_sample";
const LAST = "qol:lab_last";                                   // TAG: a rebuild of the zoo clears whatever carries the tag; the board comes back by itself
// ticks: for the place to load before the first row; after things only changed their looks; after some came or went; after the first of a kind, when the device reads its model and paint; measured; between the end of a count and the next change
export const ARRIVE = 200, SETTLE = 40, CAME = 60, FIRST = 100, MEASURE = 110, HOLD = 5, MOST = 40;   // MOST: animals by hand
const PHOTO = { x: LAB.stand.x, y: LAB.stand.y, z: 93.7 }, LOW = 3.9;   // where he stands for the picture, and how far the board comes down for it: right before his eyes. High enough to clear the line of text under it, narrow enough to clear the buttons for jumping: measured on the first picture of a phone. From the spot of the test one dot of a letter is one dot of a picture sent by chat
const COOLING = 60, WAITING = 12000, STALL = 1500;            // STALL: ms without a tick, somebody was called or the screen went off
// The painted names of the board, in the order of LABELS in make_zoo_lab.py.
export const LABELS = ["NOW FPS", "MORE FACES", "MORE BOXES", "MORE BONES", "BONES STILL", "HOLES", "SOLID SKIN", "HEAVY CLIPS", "0 10 20 40", "FAR BODY", "BARE THINGS", "GROUPS", "BUSHES", "MAP ON", "ARRIVAL",
  "YOUR ANIMAL", "MS A FRAME", "THIS MANY"];
// The builds of the made-up body, in the order of BUILDS in make_cost_bodies.py.
export const BUILDS = ["base", "faces", "boxes", "bones", "still", "holes", "culled", "thin", "heavy", "bare", "full", "far"];
export const COLUMNS = 4, ANIMALS = [5, 10, 20, 40];
const DIPROTODON = "qol:look_diprotodon_adult", BARYONYX = "qol:look_baryonyx_concept", GROUP = "qol:far_herd", COST = "qol:cost_body";   // GROUP: seven Diprotodon drawn as one thing, made for herds.js
// Where five groups fit in the pen, all 35 heads at least two blocks apart: x and z from its corner.
const HERD_AT = [[10.6, 8.2], [11.4, 6.2], [12.9, 8.2], [13.5, 6.2], [9.3, 6.2]];
const some = (id, n) => [{ id, n }], bodies = (build, n) => ({ id: COST, build: BUILDS.indexOf(build), n }), beside = (id, n) => [bodies("base", PLAIN), ...some(id, n)];
const PLAIN = 40, BARE = 80, LEAFY = 200;                                   // PLAIN: bodies that stand beside the light things, or the device would not feel those at all: it stops at 60 frames. LEAFY: bushes, one a block
/** The rows of a test, in the order they run: "auto" is everything, "one" more and more of one animal. A column says what stands in the hall; map: with the map; bush: so many blocks of bush on the floor; every: they come during the count, so many ticks apart, and the longest frame is shown. */
export function stepsOf(kind, id) {
  const row = (label, cols, more) => ({ label, cols: cols.map((of) => ({ of, ...more })) }), twice = (label, a, b) => row(label, [a, b, b, a]);
  const change = (label, a, b) => row(label, [[a, 40], [b, 40], [b, 80], [a, 80]].map((c) => [bodies(...c)]));
  if (kind === "one") return [row("YOUR ANIMAL", ANIMALS.map((n) => some(id, n)))];
  const map = row("MAP ON", [20, 20, 40, 40].map((n) => some(BARYONYX, n))), come = row("ARRIVAL", Array(4).fill(some(BARYONYX, 10)));
  const leaves = row("BUSHES", Array(4).fill([bodies("base", PLAIN)]));
  [1, 2].forEach((k) => { map.cols[k].map = true; leaves.cols[k].bush = LEAFY; }); come.cols.forEach((c, k) => { c.every = k % 3 ? 20 : 0; });
  return [row("0 10 20 40", [0, 10, 20, 40].map((n) => [bodies("base", n)])), change("MORE FACES", "base", "faces"), change("MORE BOXES", "base", "boxes"), change("MORE BONES", "base", "bones"), change("BONES STILL", "base", "still"),
    change("HOLES", "base", "holes"), change("SOLID SKIN", "base", "culled"), change("HEAVY CLIPS", "thin", "heavy"), twice("BARE THINGS", [bodies("base", PLAIN)], [bodies("base", PLAIN), bodies("bare", BARE)]), change("FAR BODY", "full", "far"),
    twice("GROUPS", beside(DIPROTODON, 35), beside(GROUP, 5)), leaves, map, come];
}
const COMING = 240;                                            // ticks a column of the arrivals is counted
/** The columns one after another, each with the ticks it waits for the device to be done with the change, and the ticks it is counted. */
export function planOf(steps) {
  const met = new Set(); let last = "";
  return steps.flatMap((s, i) => s.cols.map((c, k) => {
    const kinds = c.of.filter((g) => g.n).map((g) => `${g.id} ${g.build}`).concat(c.bush ? BUSH : []), fresh = kinds.some((x) => !met.has(x)), now = c.of.map((g) => `${g.id} ${g.n}`).join() + (c.bush ?? "");
    kinds.forEach((x) => met.add(x));
    const wait = !i && !k ? ARRIVE : fresh ? FIRST : c.every === undefined && now === last ? SETTLE : CAME; last = now;
    return { ...c, i, k, label: s.label, wait, count: c.every === undefined ? MEASURE : COMING };
  }));
}
const ticks = (plan) => plan.reduce((t, c) => t + HOLD + c.wait + c.count, 0);
export const minutes = (kind) => Math.max(1, Math.round(ticks(planOf(stepsOf(kind))) / 1200));

const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const hall = () => dimensionOf(TESTS), HALL = TESTS.places()[0];
const here = (p, more = 0) => { const q = p.location; return p.isValid !== false && p.dimension.id === TESTS.dim && q.x >= LAB.x0 - more && q.x <= LAB.x1 + 1 + more && q.z >= LAB.z0 - more && q.z <= LAB.z1 + 1 + more && q.y >= FLOOR - more && q.y <= FLOOR + LAB.high + more; };
const near = (p, more) => { try { return here(p, more); } catch { return false; } };
const ready = () => isReady(TESTS);
/** Both ends of the hall are there and loaded: before that nothing can be spawned in it. */
const open = (dim) => { try { return dim.getBlock(LAB.post)?.typeId === POST && !!dim.getBlock({ x: LAB.pen.x1, y: FLOOR, z: LAB.pen.z1 }); } catch { return false; } };
const nameOf = (id) => ZOO.mobs.find((m) => m.id === id)?.name ?? id;

// ---- the board: what the bodies say in the left half, the rest in the right one, a heading over each
const LINE = 0.495, SIDE = 3.25, HALVES = 7, ROWS = LABELS.indexOf("YOUR ANIMAL"), SLOTS = ROWS + 2;
/** Where row n hangs. 1 to 14 are the rows, 0 the live one (it takes the place of the first on the right, so it shows only when no test does), the last two the headings. The left half is the east one: the reader looks south. */
export function slot(n) {
  const right = !n || n === SLOTS - 1 || (n > HALVES && n < ROWS), up = n >= ROWS ? HALVES : !n ? HALVES - 1 : HALVES - 1 - ((n - 1) % HALVES);
  return { x: LAB.stand.x + (right ? -SIDE : SIDE), y: FLOOR + 5.02 + up * LINE, z: LAB.board - 0.1 };
}
const placeOf = (label) => (label === "YOUR ANIMAL" ? 1 : LABELS.indexOf(label));
let board = null, wanted = Array.from({ length: SLOTS }, () => ({ row: 0, go: 0, off: true }));
function setRow(n, row, go) { wanted[n] = { ...wanted[n], row, go }; paint(n); }
// A row with nothing to say waits under the floor, so that the painted heading does not repeat.
const STAY = 9, LIVE = 10, LONGEST = 4;                        // qol:go: 0 dark, 1 to 4 counting that column, 5 to 8 its longest frame, then these two
let low = false;
const place = (n) => { const at = slot(n); return wanted[n].off ? { ...at, y: FLOOR - 3 } : low ? { ...at, y: at.y - LOW } : at; };
// Five ways to colour one sheet in zones, each beside the colour it should give (make_tint_samples.py). They come over the board for the picture only: no row pays for them.
export const SAMPLES = 5;
export const sampleAt = (n) => ({ x: LAB.stand.x + 2.5 * (2 - n), y: FLOOR + 5.22, z: LAB.board - 0.1 });
let samples = [];
function showSamples(on) {
  for (const e of samples) try { e.remove(); } catch {}
  samples = [];
  if (on) for (let n = 0; n < SAMPLES; n++) try { const e = hall().spawnEntity(SAMPLE, sampleAt(n)); samples.push(e); e.addTag(TAG); e.setRotation({ x: 0, y: 180 }); e.setProperty("qol:way", n); } catch (err) { warnOnce("lab-sample", err); }
}
function rehang(down) {
  if (low !== down) showSamples(down);
  low = down;
  board?.forEach((e, n) => { try { e.teleport(place(n), { rotation: { x: 0, y: 180 } }); } catch (err) { warnOnce("lab-row-place", err); } });
}
function paint(n) {
  const e = board?.[n];
  try { for (const [k, v] of [["qol:row", wanted[n].row], ["qol:go", wanted[n].go]]) if (e.getProperty(k) !== v) e.setProperty(k, v); } catch (err) { if (e) warnOnce("lab-row", err); }
}
function hang(dim) {
  if (board?.every((e) => e.isValid)) return;
  for (const type of [BOARD, SAMPLE]) for (const e of dim.getEntities({ type })) e.remove();
  low = false; samples = [];
  board = Array.from({ length: SLOTS }, (_, n) => {
    const e = dim.spawnEntity(BOARD, place(n));
    e.addTag(TAG); e.setRotation({ x: 0, y: 180 });
    return e;
  });
}
// Dark names of what will run; go 0 also clears the figures of the last time.
function list(steps) {
  const say = new Map(steps.map((s) => [placeOf(s.label), s.label]));
  if (steps.length < 2) say.set(0, "NOW FPS");
  if (steps.length) say.set(ROWS, steps.length === 1 ? "THIS MANY" : "MS A FRAME");
  if (steps.length > 1) say.set(ROWS + 1, "MS A FRAME");
  for (let n = 0; n < SLOTS; n++) {
    wanted[n].off = !say.has(n);
    setRow(n, LABELS.indexOf(say.get(n) ?? "NOW FPS"), n || !say.has(n) ? 0 : LIVE);
  }
  rehang(false);
}

// ---- the animals
/** An even grid in the pen for n animals. */
export function spots(n) {
  const p = LAB.pen, wide = Math.ceil(Math.sqrt(n * 1.5)), deep = Math.ceil(n / wide), at = (a, b, i, of) => a + ((b - a) * (i + 0.5)) / of;
  return Array.from({ length: n }, (_, i) => ({ x: at(p.x0, p.x1, i % wide, wide), y: FLOOR + 1, z: at(p.z0, p.z1, Math.floor(i / wide), deep) }));
}
/** The same places for every row, in one mixed order, so that few stand as spread out as many: 120 for the bodies, 40 for the animals. */
export function places(id) {
  if (id === GROUP) return HERD_AT.map(([x, z]) => ({ x: LAB.pen.x0 + x, y: FLOOR + 1, z: LAB.pen.z0 + z }));
  const all = spots(id === COST ? PLAIN + BARE : MOST), out = [];
  for (let i = 0, k = 0; out.length < all.length; i++) { k = (k * 5 + 7) % 128; if (all[k] && !out.includes(all[k])) out.push(all[k]); }
  return out;
}
const many = (ids, n) => Array.from({ length: n }, (_, i) => ids[i % ids.length]);
const herd = (dim) => [TAG, WILD].flatMap((t) => dim.getEntities({ tags: [t] })).filter((e) => e.typeId !== BOARD && e.typeId !== SAMPLE);
/** 200 blocks of the pen's floor, in one mixed order; nobody stands in the way of a bush, one walks through it. */
export function beds() {
  const p = LAB.pen, wide = p.x1 - p.x0 - 1, deep = p.z1 - p.z0 - 1, all = wide * deep;
  return Array.from({ length: LEAFY }, (_, i) => { const k = (i * 101 + 17) % all; return { x: p.x0 + 1 + (k % wide), y: FLOOR + 1, z: p.z0 + 1 + Math.floor(k / wide) }; });
}
let planted = true;                                            // until looked at: a game that closed during the test leaves them there
function plant(dim, on) {
  if (!on && !planted) return;
  let seen = true;                                             // he may have left and the hall be asleep: then they go when somebody is back
  for (const at of beds()) { let b; try { b = dim.getBlock(at); } catch {} if (!b) seen = false; else if (on ? b.isAir : b.typeId === BUSH) b.setType(on ? BUSH : "minecraft:air"); }
  planted = !!on || !seen;
}
function empty(dim) { try { for (const e of herd(dim)) e.remove(); plant(dim, 0); } catch (e) { warnOnce("lab-clear", e); } }
function put(dim, id, at, n) {
  try {
    const e = dim.spawnEntity(id, at);
    e.addTag(TAG);
    if (id === GROUP) { e.setRotation({ x: 0, y: 0 }); e.setProperty("qol:look_coat", n % 5); }
    if (id !== COST) for (const fx of ["resistance", "weakness"]) try { e.addEffect(fx, 1000000, { amplifier: 255, showParticles: false }); } catch {}   // nobody hurts anybody
    system.run(() => { try { if (e.getProperty("qol:stage") !== undefined) e.triggerEvent("qol:adult"); } catch {} });
    return e;
  } catch (err) { warnOnce("lab-spawn-" + id, err); return undefined; }
}
/** Makes the hall hold what a column wants. Whoever is there stays and only changes its build, so that nothing has to come for the change to be seen. */
function crowd(dim, r, of) {
  const want = of.flatMap((g) => Array.from({ length: g.n }, () => g));
  r.herd = r.herd.filter((e, n) => { const stays = n < want.length && e?.isValid && e.typeId === want[n].id; if (!stays) try { e?.remove(); } catch {} return stays; });
  for (let n = r.herd.length; n < want.length; n++) { const id = want[n].id, k = n - want.findIndex((g) => g.id === id); r.herd.push(put(dim, id, places(id)[k], k)); }
  want.forEach((g, n) => { const e = r.herd[n]; if (g.build !== undefined && e) try { if (e.getProperty("qol:build") !== g.build) e.setProperty("qol:build", g.build); } catch (err) { warnOnce("lab-build", err); } });
  return r.herd.filter(Boolean).length;
}

// ---- the test that runs by itself
let run = null, loop = null, byHand = null, away = 0, finished = null;   // finished: whose board is waiting for its picture, and the line under it
const waiting = new Map();                                     // player id -> { player, until }: asked for the test from somewhere else
export const labState = () => ({ run, byHand, waiting: waiting.size });

const MAPS = ["minimap", "giantMap"];
const maps = (player) => MAPS.map((k) => getCfg(player)[k]);
function setMaps(player, on) { try { const c = getCfg(player); MAPS.forEach((k, i) => { c[k] = on[i]; }); } catch {} }   // in memory only: never saved, so a crash cannot leave the map off

function stop(why = "") {
  if (!run) return;
  const r = run; run = null;
  if (loop !== null) { system.clearRun(loop); loop = null; }
  rulerStop(); holdTerrain(false);
  if (r.player.isValid !== false) setMaps(r.player, r.maps);  // asking for the settings of somebody who has left would store fresh ones under their name
  const dim = hall(); if (dim) empty(dim);
  if (why) { say(r.player, `§ePerformance test stopped: §7${why}`); for (let i = 1; i < SLOTS; i++) if (wanted[i].go > 0 && wanted[i].go < STAY) setRow(i, wanted[i].row, STAY); }
}

/** kind "auto" (everything) or "one" (more and more of one animal). told: somebody outside is listening (tools/phone_ruler.py), so say aloud what is being measured. */
export function startTest(player, kind = "auto", id = DIPROTODON, told = false) {
  const dim = hall();
  if (!dim || !near(player, 12)) { say(player, "§7The performance test runs in the test hall. §7Zoo Map > Test Hall takes you there."); return false; }
  if (!ready()) { say(player, "§7The Tests island is still being built: try again in a moment."); return false; }
  if (!open(dim)) { say(player, "§7The hall is not loaded yet: try again in a moment."); return false; }
  if ((run && run.player.id !== player.id) || playing()) { say(player, "§7Somebody else is running a test."); return false; }
  stop(); empty(dim); byHand = null; finished = null;
  try { hang(dim); } catch (e) { warnOnce("lab-board", e); }
  const steps = stepsOf(kind, id);
  list(steps);
  run = { player, kind, id, told, steps, plan: planOf(steps), i: 0, at: system.currentTick, set: false, measuring: false, rows: [], again: new Set(), maps: maps(player), herd: [], row: null };
  begin(dim);
  holdTerrain(true);
  say(player, `§bAutomatic test: §f${steps.length === 1 ? nameOf(id) : `${steps.length} rows`}, about ${minutes(kind)} min, all by itself. §7Put the device down with the screen on and do not touch it. A sound tells when it is over: then one picture of the board is enough. If the screen goes off the board may be lost. Walk out to stop it.`);
  loop = system.runInterval(timed("zoo_lab", () => { try { step(); } catch (e) { warnOnce("lab-step", e); stop("an error, see the warnings in the diagnostics"); } }), 1);
  return true;
}
const mark = (r, t) => { if (r.told) try { console.log(`[lab] ${t}`); } catch {} };

/** Where a row begins: him on his spot, looking at everything, and nothing counted yet. */
function begin(dim) {
  const r = run;
  r.row = { avg: 0, max: 0, tps: 20, gap: 0, n: 0, s: 0, a: 0, mv: false, top: "" };   // the worst of its columns; n, s and a: things in the column that lacked most: wanted, come, left at the end
  r.player.teleport(LAB.stand, { dimension: dim, rotation: { x: -6, y: 0 } });
}
/** The map draws a mark for each animal, so it is only there for its own row: his own map, or the small one if he has none. */
const mapFor = (r, on) => setMaps(r.player, on ? (r.maps.includes(true) ? r.maps : [true, false]) : [false, false]);

const pose = (p) => { const a = p.location, b = p.getRotation?.() ?? { x: 0, y: 0 }; return [a.x, a.y, a.z, b.x, b.y]; };
const turned = (a, b) => Math.abs((((a - b) % 360) + 540) % 360 - 180);
const moved = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) > 1.5 || turned(a[3], b[3]) > 15 || turned(a[4], b[4]) > 20;

function step() {
  const r = run;
  if (!r) return;
  if (!near(r.player, 12)) { stop("you left the hall."); return; }
  const c = r.plan[r.i], t = system.currentTick - r.at, n = c.of.reduce((q, g) => q + g.n, 0), row = placeOf(c.label);
  if (system.currentTick % 20 === 0) bar(r.player, terrainBusy() ? "§7Finishing the land outside first..." : `§b${c.i + 1}/${r.steps.length} §f${c.label}: ${n} §7about ${Math.max(1, Math.ceil(ticks(r.plan.slice(r.i)) / 1200))} min left, no need to touch anything`);
  if (!r.measuring) {
    if (terrainBusy()) { r.at = system.currentTick - Math.min(t, HOLD); return; }
    if (!r.set && t >= HOLD) {                                  // the count of the column before is over on every device by now
      r.set = true; mapFor(r, c.map);
      r.came = crowd(hall(), r, c.every === undefined ? c.of : []); plant(hall(), c.bush);
    }
    if (t < HOLD + c.wait) return;
    r.at = system.currentTick; r.measuring = true; r.pose = pose(r.player); r.last = Date.now();
    rulerStart(); setRow(row, LABELS.indexOf(c.label), c.k + 1 + (c.every === undefined ? 0 : LONGEST)); mark(r, `${c.label} ${c.k + 1}`);
    return;
  }
  const now = Date.now(); r.row.gap = Math.max(r.row.gap, now - r.last); r.last = now;
  if (t % 20 === 0) r.row.mv ||= moved(pose(r.player), r.pose);
  if (c.every !== undefined && t >= 20 && r.herd.length < n && (t - 20) >= r.herd.length * c.every) {
    crowd(hall(), r, [{ ...c.of[0], n: c.every ? r.herd.length + 1 : n }]);
    r.came = r.herd.filter(Boolean).length;
  }
  if (t < c.count) return;
  const f = rulerStop(), q = r.row; setRow(row, LABELS.indexOf(c.label), STAY); mark(r, "-");
  const left = r.herd.filter((e) => e?.isValid).length;
  if (!c.k || n - left > q.n - q.a || (n - left === q.n - q.a && n > q.n)) { q.n = n; q.s = r.came; q.a = left; }
  if (f.avgMs >= q.avg) { q.avg = f.avgMs; q.top = f.top[0]?.[0] ?? ""; }
  q.max = Math.max(q.max, f.maxMs); q.tps = Math.min(q.tps, f.tps);
  r.at = system.currentTick; r.measuring = r.set = false; r.i++;
  if (c.k + 1 < COLUMNS) return;
  if ((q.mv || q.gap > STALL) && !r.again.has(c.label)) { r.again.add(c.label); r.i -= COLUMNS; begin(hall()); return; }   // he looked away, or the game stood still: once more
  r.rows.push({ l: c.label, ...q });
  if (r.i === r.plan.length) { mark(r, "done"); finish(); } else begin(hall());
}

function finish() {
  const r = run, p = r.player;
  const out = { kind: r.kind, id: r.id, rows: r.rows, device: device(p) };
  stop(); finished = { id: p.id, line: photoLine(out) };
  rehang(true);
  try { p.teleport(PHOTO, { dimension: hall(), rotation: { x: 0, y: 0 } }); } catch (e) { warnOnce("lab-look", e); }
  results.set(p.id, out);
  try { p.setDynamicProperty(LAST, JSON.stringify(out)); } catch (e) { warnOnce("lab-save", e); }
  bar(p, finished.line); try { p.playSound("random.levelup"); } catch {}                     // nothing in the chat: it would lie over the board
}

// ---- what is left of it
/** Under the board, so that one picture has everything: what the frames cannot be compared without. */
export function photoLine(r) {
  const d = r.device ?? {}, not = (f, t) => { const n = r.rows.filter(f).length; return n ? ` §c${n} ${t}` : ""; };
  return `§aFinished: one picture of this is all we need\n§f${PACK_VERSION} · ${d.os ?? "?"} · ${TIERS[d.mem] ?? "?"} · graphics ${d.gfx ?? "?"} · world ${pct(Math.min(...r.rows.map((x) => x.tps)))}% · longest tick ${Math.max(...r.rows.map((x) => x.gap))} ms${not((x) => x.mv, "moved")}${not((x) => x.gap > STALL, "stopped")}${not((x) => x.a < x.n, "incomplete")}`;
}
const results = new Map();
export function lastTest(player) {
  let r = results.get(player.id);
  if (!r) { try { r = JSON.parse(player.getDynamicProperty(LAST)); } catch {} if (r?.rows) results.set(player.id, r); else r = null; }
  return r;
}
/** What the game says about the device; every part may be missing. */
export function device(player) {
  const out = {}, get = (k, f) => { try { const v = f(); if (v !== undefined) out[k] = v; } catch {} };
  get("os", () => player.clientSystemInfo.platformType); get("mem", () => player.clientSystemInfo.memoryTier); get("view", () => player.clientSystemInfo.maxRenderDistance);
  get("gfx", () => player.graphicsMode);
  return out;
}
const TIERS = ["up to 1.5 GB", "up to 2 GB", "up to 4 GB", "up to 8 GB", "over 8 GB"];
export const deviceLine = (d) => `§fDevice: §e${d.os ?? "?"} §fmemory=§e${TIERS[d.mem] ?? d.mem ?? "?"} §flongest view=§e${d.view ?? "?"} §fgraphics=§e${d.gfx ?? "?"}`;
const pct = (tps) => Math.min(100, Math.round(tps * 5));
/** The test in one sentence. */
export function verdict(rows) {
  const slow = rows.filter((x) => pct(x.tps) < 97).sort((a, b) => a.tps - b.tps), jerk = rows.filter((x) => x.gap > 150).sort((a, b) => b.gap - a.gap);
  return (slow.length ? `§6The world slowed down with §f${slow.slice(0, 3).map((x) => `${x.l} (${pct(x.tps)}%)`).join(", ")}§6.` : "§aThe world kept its full speed in every step.")
    + (jerk.length ? ` §6Longest jerk: §f${jerk[0].gap} ms, ${jerk[0].l}§6.` : "");
}
export function labLines(player) {
  const r = lastTest(player);
  if (!r) return ["§fNo performance test yet."];
  return [`§b${r.kind === "one" ? `More and more: ${nameOf(r.id)}` : "Automatic test"}`, verdict(r.rows), "§7the worst of each row: world speed · longest tick (50 is perfect) · our scripts",
    ...r.rows.map((x) => { const p = pct(x.tps); return `§f${x.l}: ${p >= 97 ? "§a" : p >= 80 ? "§e" : "§c"}${p}% §7· ${x.gap > 150 ? "§6" : "§f"}${x.gap} ms §7· §f${x.avg} ms${x.s < x.n ? ` §conly ${x.s} of ${x.n} spawned` : ""}${x.a < x.s ? ` §c${x.s - x.a} gone by the end` : ""}${x.mv ? " §6you moved" : ""}`; })];
}
export function labQrPayload(player, pack) {
  const r = lastTest(player);
  if (!r) return qrPayload("QOLP", [["v", pack], ["none", 1]]);
  const d = r.device ?? {}, odd = (x) => x.tps < 19.5 || x.gap > 150 || x.a < x.n || x.mv, fields = [["v", pack], ["k", r.kind === "one" ? r.id.replace("qol:", "") : r.kind, 24], ["d", [d.os ?? "", d.mem ?? "", d.view ?? "", d.gfx ?? ""].join(","), 24],
    ["loops", Math.max(...r.rows.map((x) => x.avg))], ["ok", r.rows.filter((x) => !odd(x)).length]];
  let out = qrPayload("QOLP", fields), left = 0;                // only the rows with something to tell, the slowest first, as many as fit whole
  for (const x of r.rows.filter(odd).sort((a, b) => a.tps - b.tps || b.gap - a.gap)) {
    const field = [String(LABELS.indexOf(x.l)), `${x.avg}/${x.gap}${x.tps < 19.5 ? `w${x.tps}` : ""}${x.a < x.n ? `a${x.a}` : ""}${x.mv ? "m" : ""}`];   // row=loops/longest tick, w world when slow, a animals left when some are missing, m moved
    if (out.length + field[0].length + field[1].length + 9 > QR_MAX_BYTES) { left++; continue; }
    fields.push(field); out = qrPayload("QOLP", fields);
  }
  return left ? `${out} more=${left}` : out;
}

// ---- the post, and the way here from the diagnostics
/** One button from anywhere: goes to the hall, waits for it to be built if need be, and starts. */
export function testFromAnywhere(player, told = false) {
  if (near(player, 4) && ready()) return startTest(player, "auto", undefined, told);
  const go = () => {
    if (!isleEnter(player, TESTS, HALL)) return false;
    waiting.set(player.id, { player, told, until: system.currentTick + WAITING });
    say(player, "§bThe performance test starts by itself when you get to the hall.");
    return true;
  };
  return told ? go() : askTests(player, HALL, go);             // nobody is there to answer a computer that listens
}
function arrivals() {
  for (const [id, w] of waiting) {
    let zoo = false; try { zoo = w.player.isValid !== false && w.player.dimension.id === TESTS.dim; } catch { waiting.delete(id); continue; }
    if (zoo && !ready()) { w.until = system.currentTick + WAITING; continue; }   // an island being built can take long: that time does not count
    if (system.currentTick > w.until) { waiting.delete(id); say(w.player, "§7The performance test was not started: you did not get to the hall."); continue; }
    if (!zoo) continue;
    if (near(w.player, 0)) { if (open(hall())) { waiting.delete(id); startTest(w.player, "auto", undefined, w.told); } } else isleEnter(w.player, TESTS, HALL);
  }
}

function byHandNow(player, ids) {
  const dim = hall();
  if (run) stop("animals put in by hand.");
  empty(dim); list([]); finished = null;
  byHand = { n: ids.length, id: ids[0] };
  const got = spots(ids.length).filter((at, n) => put(dim, ids[n], at, n)).length;
  say(player, `§a${got} × ${nameOf(ids[0])}. §7The NOW row counts live; they stay until you clear them or leave.`);
}
const animals = () => ZOO.mobs.filter((m) => !m.water).sort((a, b) => a.name.localeCompare(b.name));
const FAMILY = { kings: "The Two Kings", clawed: "Hunters", sky: "Sky", misc: "Others" };
export const familyName = (k) => FAMILY[k] ?? k.replace(/^./, (c) => c.toUpperCase()).replace(/_/g, " ");
const chosen = new Map();                                      // player id -> the last animal picked: the next test is usually about the same one
function pickAnimal(player, title, then) {
  const all = animals(), last = all.find((m) => m.id === chosen.get(player.id)), families = [...new Set(all.map((m) => m.family))].sort((a, b) => familyName(a).localeCompare(familyName(b)));
  const go = (m) => { chosen.set(player.id, m.id); then(m.id); return true; }, back = () => pickAnimal(player, title, then);
  showList(player, title, "Which animal?", [
    ...(last ? [[`§f§l${last.name}§r\n§7The same as before`, last.icon, () => go(last)]] : []),
    ...families.map((k) => { const of = all.filter((m) => m.family === k); return [`§f§l${familyName(k)}§r\n§7${of.length} animals`, of[0].icon, () => showList(player, familyName(k), "Which animal?", of.map((m) => [m.name, m.icon, () => go(m)]), back)]; }),
  ], () => openPost(player));
}
function showList(player, title, body, rows, back) {
  const f = new ActionFormData().title(title).body(body);
  for (const [label, icon] of rows) f.button(label, icon);
  showWithRetry(player, f, (a) => { if (a.canceled) back(); else rows[a.selection][2](); }, (e) => warnOnce("lab-pick", e));
}
function howMany(player, id) {
  const f = new ModalFormData().title(nameOf(id)).slider("How many", 1, MOST, { defaultValue: 10, valueStep: 1 });
  showWithRetry(player, f, (a) => { if (!a.canceled) byHandNow(player, many([id], Math.round(a.formValues[0]))); }, (e) => warnOnce("lab-many", e));
}
const count = (marks, m) => Object.values(marks).filter((x) => x.m === m).length;
const tally = (marks) => ["good", "odd", "skip"].map((m) => [count(marks, m), WORDS[m].toLowerCase()]).filter(([n]) => n).map(([n, w]) => `${w.slice(0, 2)}${n} ${w.slice(2)}`).join("§7, ");
const markOf = (m) => (m ? `${WORDS[m.m]}${m.ok === false ? " §6(measured: no)" : ""}${fresh(m) ? "" : ` §8in ${m.v}`}` : "§eNot seen yet");
/** Everything both kinds have found, in words, and the way to their two pictures. */
export function openResults(player, back) {
  const again = () => openResults(player, back), r = lastTest(player), marks = marksOf(player);
  showActions(player, "lab-last", "Test Results", ["§b§lMechanics§r", ...SCENES.map((s) => `§f${s.name}: ${markOf(marks[s.id])}${marks[s.id] ? `\n  §7${marks[s.id].text}` : ""}`), "§7Outside the hall, to be seen where they live:", ...OUTSIDE.map(([name, why]) => `§7${name}: ${why}.`), "", "§b§lPerformance§r", ...labLines(player), deviceLine(r?.device ?? device(player)), "§7Frames per second are only on the board: your device counts them, and scripts cannot read them."].join("\n"), [
    ...(Object.keys(marks).length ? [["§f§lMechanics Report§r\n§7One picture with every mark", "diag", () => { openReport(player, again); return true; }]] : []),
    ...(r ? [["§f§lPerformance QR§r\n§7One picture with every figure", "diag", () => { showActions(player, "lab-qr", "§q§x§rPerformance Test QR", qrText(labQrPayload(player, PACK_VERSION)), [["§f§lBack", "back"]], again); return true; }]] : []),
    ["§f§lBack", "back"]], back);
}
/** The final board: the QR, and beside it every scene with its mark, the version and the device. One picture is the whole report. A tap on the scenes opens them in words. */
export function openReport(player, back = () => openPost(player)) {
  const marks = marksOf(player), d = device(player), rows = [], words = () => { openResults(player, back); return true; };
  rows.push([`§f${tally(marks) || "§7Nothing yet"}\n§7${PACK_VERSION} · ${d.os ?? "?"}`, "diag", words]);
  for (let i = 0; i < SCENES.length; i += 2) rows.push([SCENES.slice(i, i + 2).map((s) => `§f${s.name}: ${marks[s.id] ? WORDS[marks[s.id].m] : "§8-"}`).join("\n"), SCENES[i].icon, words]);
  showActions(player, "lab-report", "§q§x§rMechanics Report", qrText(marksQr(player, d, PACK_VERSION)), [...rows, ["§f§lBack", "back"]], back);
}
const longer = (secs) => (secs < 90 ? `${Math.round(secs / 5) * 5} s` : `${Math.round(secs / 60)} min`);
/** One list for both kinds: each row with its length and its last mark. */
export function openPost(player) {
  if (askAgain(player)) return;
  const again = () => openPost(player), last = lastTest(player), marks = marksOf(player), left = toSee(player), rows = [], lastOf = (kind) => (last?.kind === kind ? `§7last: world ${pct(Math.min(...last.rows.map((x) => x.tps)))}%, longest tick ${Math.max(...last.rows.map((x) => x.gap))} ms` : "§eNot run yet");
  if (run) rows.push([`§f§lStop the Test§r\n§7Row ${run.plan[run.i].i + 1} of ${run.steps.length}`, "back", () => stop("stopped at the post.")]);
  else {
    const all = left.length ? left : SCENES;
    rows.push([`§f§l${left.length === SCENES.length ? "Play Every Scene" : left.length ? `Go On: ${left.length} Left` : "Play Them All Again"}§r\n§bMechanics §7· ${longer(secondsOf(all))} · you only watch`, "quick", () => startScenes(player, all.map((s) => s.id))],
      ...SCENES.map((s) => [`§f§l${s.name}§r\n§bMechanics §7· ${longer(s.secs)} · ${markOf(marks[s.id])}`, s.icon, () => startScenes(player, [s.id])]),
      [`§f§lAutomatic Test§r\n§dPerformance §7· ${minutes("auto")} min · ${lastOf("auto")}`, "probe", () => startTest(player)],
      [`§f§lOne Animal, More and More§r\n§dPerformance §7· ${minutes("one")} min · ${lastOf("one")}`, "probe", () => pickAnimal(player, "One Animal, More and More", (id) => startTest(player, "one", id))],
      ["§f§lBy Hand§r\n§dPerformance §7· any animal, any number, live figures", "mobs", () => pickAnimal(player, "By Hand", (id) => howMany(player, id))]);
  }
  if (byHand) rows.push([`§f§lEmpty the Hall§r\n§7${byHand.n} × ${nameOf(byHand.id)} in it now`, "clear_wild", () => { const d = hall(); if (d) empty(d); byHand = null; }]);
  if (last || Object.keys(marks).length) rows.push(["§f§lLast Results§r\n§7Both kinds in words, and their QR codes", "diag", () => openResults(player, again)]);
  const f = new ActionFormData().title("Test Hall")
    .body(run ? "§fA performance test is running. §7Put the device down with the screen on." : `§bMechanics: §7short scenes, and after each one you press Good, Odd or Skip. They cost you nothing. ${tally(marks)}\n§dPerformance: §7put the device down; the board counts how long it takes for a frame. Less is better, 16.7 is 60 a second.`);
  for (const [label, icon] of rows) f.button(label, `textures/ui/menu/${icon}`);
  showWithRetry(player, f, (a) => { if (!a.canceled) rows[a.selection]?.[2](); }, (e) => warnOnce("lab-post", e));
}

/** From the post: the scenes, if the hall is free. Whatever a test by hand left goes first. */
function startScenes(player, ids) {
  const dim = hall();
  if (!dim || !ready() || !open(dim)) { say(player, "§7The hall is not ready yet: try again in a moment."); return; }
  if (run) { say(player, "§7Somebody else is running a test."); return; }
  if (!playing()) { empty(dim); byHand = null; finished = null; }
  playScenes(player, dim, device(player), ids, (p) => openReport(p));
}

function tend() {
  if (waiting.size) arrivals();
  const scene = playing(); if (scene && (!ready() || (scene.ask && !near(scene.player, 12)))) stopScenes(ready() ? "" : "the island is being built.");
  const inside = world.getAllPlayers().filter((p) => near(p, 0));
  if (!inside.length) { finished = null; if (low) rehang(false); if (byHand && ++away > COOLING / 20) { const d = hall(); if (d) empty(d); byHand = null; } return; }
  away = 0;
  if (!ready()) { board = null; return; }
  const dim = hall();
  if (!open(dim)) return;
  if (!run) { plant(dim, 0); sweepPen(dim); }
  if (!board) { if (!run && !byHand && !playing()) empty(dim); hang(dim); if (!run) list(stepsOf("auto")); }
  else if (board.some((e) => !e.isValid)) hang(dim);
  for (let n = 0; n < SLOTS; n++) paint(n);
  const him = !run && finished && inside.find((p) => p.id === finished.id);
  if (him) bar(him, finished.line);
}
export function labForget(id) {
  if (run?.player.id === id) stop(); stageForget(id); results.delete(id); waiting.delete(id); chosen.delete(id);
}
export function initLab() {
  initStage();
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      if (e.block.typeId !== POST) return;
      e.cancel = true;
      if (e.isFirstEvent === false) return;
      const player = e.player;
      system.run(() => openPost(player));
    } catch (err) { warnOnce("lab-use", err); }
  });
  // From a computer that listens (tools/phone_ruler.py) there is no player behind the command: whoever is in the hall, or the first one.
  system.afterEvents.scriptEventReceive.subscribe((e) => {
    if (e.id !== "qol:lab" || e.message !== "auto") return;
    try { const all = world.getAllPlayers(), who = e.sourceEntity?.typeId === "minecraft:player" ? e.sourceEntity : all.find((p) => near(p, 0)) ?? all[0]; if (who) testFromAnywhere(who, !e.sourceEntity); } catch (err) { warnOnce("lab-script", err); }
  });
  system.runInterval(timed("zoo_lab", () => { try { tend(); } catch (e) { warnOnce("lab", e); } }), 20);
}
