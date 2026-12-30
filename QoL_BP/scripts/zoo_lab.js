// The zoo's performance hall (beside the platforms). One button at the post, and the test does everything by itself: put the phone down and come back.
// It stands the player on one spot and works through the rows. Each row is a ramp: the empty hall first, then more and more of one thing. The board stays until he walks out. Two kinds of figures:
// - the board (qol:lab_board, made by make_zoo_lab.py) counts frames on each player's own device. Scripts never see those numbers: take a picture of it, whenever.
// - the results page has what a script can time: our loops, the world's speed and the longest tick. Animals' own minds only show in the last two, and only past 50 ms a tick.
// Every row has its own empty hall because a phone slows down as it warms up, and a ramp because a phone stops at 60 frames: one figure of 60 says nothing. Only mock-tested.
import { world, system } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { ZOO } from "./zoo_data.js";
import { FLOOR, LAB } from "./zoo_land.js";
import { ZOO_ID, zooEnter, isZooBuilding, zooPendingCount } from "./zoo.js";
import { holdTerrain, terrainBusy } from "./zoo_terrain.js";
import { showActions, showWithRetry } from "./zoo_diag.js";
import { QR_MAX_BYTES, qrPayload, qrText } from "./diag_qr.js";
import { PACK_VERSION } from "./pack_diag.js";
import { getCfg } from "./config.js";
import { rulerStart, rulerStop, timed } from "./ruler.js";
import { warnOnce } from "./util.js";

export const POST = "qol:lab_post", BOARD = "qol:lab_board";
const TAG = "qolzoo_lab", LAST = "qol:lab_last";               // a rebuild of the zoo clears whatever carries the tag; the board comes back by itself
// ticks: for the place to load before the first row; after a new number of things; after the first of a kind, when the device reads its model and paint; measured; between the end of a count and the next change
export const ARRIVE = 200, SETTLE = 40, FIRST = 100, MEASURE = 80, HOLD = 5, MOST = 40;   // MOST: animals by hand
const COOLING = 60, WAITING = 12000;
// The painted names of the board, in the order of LABELS in make_zoo_lab.py.
export const LABELS = ["NOW", "PLAIN BODY", "MORE FACES", "MORE BOXES", "MORE BONES", "BONES STILL", "HOLES", "BACKS CUT", "MAP OFF", "PLAIN AGAIN",
  "DIPROTODON", "GROUPS 7 TO 35", "BARYONYX", "THERIZINO", "SOLIFUGE", "NEW SOLIFUGE", "YOUR ANIMAL", "BODIES", "ANIMALS"];
// How many are in the hall after the empty column: the same figures head the two halves of the board.
export const BODIES = [10, 20, 40, 80], ANIMALS = [5, 10, 20, 40], GROUPS = [1, 2, 3, 5], COLUMNS = 5;
const DIPROTODON = "qol:look_diprotodon_adult", GROUP = "qol:far_herd", COST = "qol:cost_body";   // GROUP: seven Diprotodon drawn as one thing, made for herds.js
// Where five groups fit in the pen, all 35 heads at least two blocks apart: x and z from its corner.
const HERD_AT = [[10.6, 8.2], [11.4, 6.2], [12.9, 8.2], [13.5, 6.2], [9.3, 6.2]];
/** The rows of a test, in the order they run: "auto" is everything, "one" more and more of one animal. */
export function stepsOf(kind, id) {
  const row = (label, s) => ({ label, loads: ANIMALS, map: true, ...s }), body = (label, build, s) => row(label, { id: COST, build, loads: BODIES, ...s });
  if (kind === "one") return [row("YOUR ANIMAL", { id })];
  return [...["PLAIN BODY", "MORE FACES", "MORE BOXES", "MORE BONES", "BONES STILL", "HOLES", "BACKS CUT"].map((l, i) => body(l, i)),   // one made-up body, in the order of BUILDS in make_cost_bodies.py
    body("MAP OFF", 0, { map: false }), row("DIPROTODON", { id: DIPROTODON }), row("GROUPS 7 TO 35", { id: GROUP, loads: GROUPS }),
    row("BARYONYX", { id: "qol:look_baryonyx_concept" }), row("THERIZINO", { id: "qol:look_therizinosaurus_canon" }), row("SOLIFUGE", { id: "qol:solifuge" }), row("NEW SOLIFUGE", { id: "qol:look_solifuge_redrawn" }),
    body("PLAIN AGAIN", 0)];
}
const ROW_TICKS = COLUMNS * (HOLD + MEASURE) + SETTLE * (COLUMNS - 1) + FIRST;
export const minutes = (kind) => Math.max(1, Math.round((ARRIVE + stepsOf(kind).length * ROW_TICKS) / 1200));

const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const hall = () => { try { return world.getDimension(ZOO_ID); } catch { return undefined; } };
const here = (p, more = 0) => { const q = p.location; return p.isValid !== false && p.dimension.id === ZOO_ID && q.x >= LAB.x0 - more && q.x <= LAB.x1 + 1 + more && q.z >= LAB.z0 - more && q.z <= LAB.z1 + 1 + more && q.y >= FLOOR - more && q.y <= FLOOR + LAB.high + more; };
const near = (p, more) => { try { return here(p, more); } catch { return false; } };
const ready = () => !isZooBuilding() && !zooPendingCount();
/** Both ends of the hall are there and loaded: before that nothing can be spawned in it. */
const open = (dim) => { try { return dim.getBlock(LAB.post)?.typeId === POST && !!dim.getBlock({ x: LAB.pen.x1, y: FLOOR, z: LAB.pen.z1 }); } catch { return false; } };
const nameOf = (id) => ZOO.mobs.find((m) => m.id === id)?.name ?? id;

// ---- the board: the bodies in the left half, the animals and the live row in the right one, a heading over each
const LINE = 0.395, SIDE = 3.05, SLOTS = LABELS.indexOf("YOUR ANIMAL") + 2, LEFT = LABELS.indexOf("PLAIN AGAIN"), HEADINGS = ["BODIES", "ANIMALS"];
/** Where row n hangs, 0 the live one and the last two the headings; a row hangs in the place of its name. The left half is the east one: the reader looks south. */
export function slot(n) {
  const right = !n || n === SLOTS - 1 || (n > LEFT && n < SLOTS - 2), up = n >= SLOTS - 2 ? LEFT : !n ? 0 : right ? LEFT * 2 - n : LEFT - n;
  return { x: LAB.stand.x + (right ? -SIDE : SIDE), y: FLOOR + 5.02 + up * LINE, z: LAB.board - 0.1 };
}
const placeOf = (label) => (label === "YOUR ANIMAL" ? LEFT + 1 : LABELS.indexOf(label));
let board = null, wanted = Array.from({ length: SLOTS }, () => ({ row: 0, go: 0, off: true }));
function setRow(n, row, go) { wanted[n] = { ...wanted[n], row, go }; paint(n); }
// A row with nothing to say waits under the floor, so that the painted heading does not repeat.
const STAY = 6, LIVE = 7;                                      // qol:go: 0 dark, 1 to 5 counting that column, then these two
const place = (n) => (wanted[n].off ? { ...slot(n), y: FLOOR - 3 } : slot(n));
function paint(n) {
  const e = board?.[n];
  try { for (const [k, v] of [["qol:row", wanted[n].row], ["qol:go", wanted[n].go]]) if (e.getProperty(k) !== v) e.setProperty(k, v); } catch (err) { if (e) warnOnce("lab-row", err); }
}
function hang(dim) {
  if (board?.every((e) => e.isValid)) return;
  for (const e of dim.getEntities({ type: BOARD })) e.remove();
  board = Array.from({ length: SLOTS }, (_, n) => {
    const e = dim.spawnEntity(BOARD, place(n));
    e.addTag(TAG); e.setRotation({ x: 0, y: 180 });
    return e;
  });
}
// Dark names of what will run; go 0 also clears the figures of the last time.
function list(steps) {
  const say = new Map([[0, "NOW"], ...HEADINGS.map((h, i) => [SLOTS - 2 + i, h]), ...steps.map((s) => [placeOf(s.label), s.label])]);
  if (steps.length === 1) say.delete(SLOTS - 2);
  for (let n = 0; n < SLOTS; n++) {
    wanted[n].off = !say.has(n);
    setRow(n, LABELS.indexOf(say.get(n) ?? "NOW"), n || !say.has(n) ? 0 : LIVE);
    try { board[n].teleport(place(n), { rotation: { x: 0, y: 180 } }); } catch (e) { warnOnce("lab-row-place", e); }
  }
}

// ---- the animals
/** An even grid in the pen for n animals. */
export function spots(n) {
  const p = LAB.pen, wide = Math.ceil(Math.sqrt(n * 1.5)), deep = Math.ceil(n / wide), at = (a, b, i, of) => a + ((b - a) * (i + 0.5)) / of;
  return Array.from({ length: n }, (_, i) => ({ x: at(p.x0, p.x1, i % wide, wide), y: FLOOR + 1, z: at(p.z0, p.z1, Math.floor(i / wide), deep) }));
}
/** The same places for every row, in one mixed order, so that few stand as spread out as many. */
export function places(s) {
  if (s.id === GROUP) return HERD_AT.map(([x, z]) => ({ x: LAB.pen.x0 + x, y: FLOOR + 1, z: LAB.pen.z0 + z }));
  const all = spots(s.loads.at(-1)), out = [];
  for (let i = 0, k = 0; out.length < all.length; i++) { k = (k * 5 + 7) % 128; if (all[k] && !out.includes(all[k])) out.push(all[k]); }
  return out;
}
const many = (ids, n) => Array.from({ length: n }, (_, i) => ids[i % ids.length]);
const herd = (dim) => dim.getEntities({ tags: [TAG] }).filter((e) => e.typeId !== BOARD);
function empty(dim) { try { for (const e of herd(dim)) e.remove(); } catch (e) { warnOnce("lab-clear", e); } }
function fill(dim, { ids, at = spots(ids.length), build, from = 0 }) {
  let done = 0;
  at.forEach((at, i) => {
    try {
      const e = dim.spawnEntity(ids[i], at);
      e.addTag(TAG); done++;
      if (ids[i] === GROUP) { e.setRotation({ x: 0, y: 0 }); e.setProperty("qol:look_coat", (from + i) % 5); }
      if (build !== undefined) e.setProperty("qol:build", build);
      for (const fx of ["resistance", "weakness"]) try { e.addEffect(fx, 1000000, { amplifier: 255, showParticles: false }); } catch {}   // nobody hurts anybody
      system.run(() => { try { if (e.getProperty("qol:stage") !== undefined) e.triggerEvent("qol:adult"); } catch {} });
    } catch (err) { warnOnce("lab-spawn-" + ids[i], err); }
  });
  return done;
}

// ---- the test that runs by itself
let run = null, loop = null, byHand = null, away = 0, finished = null;   // finished: whose board is waiting for its picture
const DONE = "§aFinished. §fOne picture of this board is all we need";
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
  if (!dim || !near(player, 12)) { say(player, "§7The performance test runs in the zoo's hall, beside the platforms."); return false; }
  if (!ready()) { say(player, "§7The zoo is still being built: try again when it says it is complete."); return false; }
  if (!open(dim)) { say(player, "§7The hall is not loaded yet: try again in a moment."); return false; }
  if (run && run.player.id !== player.id) { say(player, "§7Somebody else is running a test."); return false; }
  stop(); empty(dim); byHand = null; finished = null;
  try { hang(dim); } catch (e) { warnOnce("lab-board", e); }
  const steps = stepsOf(kind, id);
  list(steps);
  run = { player, kind, id, told, steps, i: 0, k: 0, at: system.currentTick, set: false, measuring: false, rows: [], maps: maps(player), spawned: 0, moved: false };
  clearFor(dim);
  holdTerrain(true);
  say(player, `§bAutomatic test: §f${steps.length === 1 ? nameOf(id) : `${steps.length} rows`}, about ${minutes(kind)} min, all by itself. §7Put the device down with the screen on (charger, long screen timeout) and come back when you like: the board stays, one picture is enough. Walk out to stop it.`);
  loop = system.runInterval(timed("zoo_lab", () => { try { step(); } catch (e) { warnOnce("lab-step", e); stop("an error, see the warnings in the diagnostics"); } }), 1);
  return true;
}
const mark = (r, t) => { if (r.told) try { console.log(`[lab] ${t}`); } catch {} };

/** The empty hall a row begins with. */
function clearFor(dim) {
  const r = run, s = r.steps[r.i];
  empty(dim); r.places = places(s); r.spawned = 0; r.moved = false;
  r.player.teleport(LAB.stand, { dimension: dim, rotation: { x: -6, y: 0 } });
  setMaps(r.player, s.map ? (r.maps.includes(true) ? r.maps : [true, false]) : [false, false]);   // his own map, or the small one if he has none
}

const pose = (p) => { const a = p.location, b = p.getRotation?.() ?? { x: 0, y: 0 }; return [a.x, a.y, a.z, b.x, b.y]; };
const turned = (a, b) => Math.abs((((a - b) % 360) + 540) % 360 - 180);
const moved = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) > 1.5 || turned(a[3], b[3]) > 15 || turned(a[4], b[4]) > 20;

function step() {
  const r = run;
  if (!r) return;
  if (!near(r.player, 12)) { stop("you left the hall."); return; }
  const t = system.currentTick - r.at, s = r.steps[r.i], n = r.k ? s.loads[r.k - 1] : 0, place = placeOf(s.label);
  if (system.currentTick % 20 === 0) bar(r.player, terrainBusy() ? "§7Finishing the land outside first..." : `§b${r.i + 1}/${r.steps.length} §f${s.label}: ${n} §7about ${Math.max(1, Math.ceil(((r.steps.length - r.i) * ROW_TICKS - r.k * (ROW_TICKS / COLUMNS)) / 1200))} min left, no need to touch anything`);
  if (!r.measuring) {
    if (terrainBusy()) { r.at = system.currentTick - Math.min(t, HOLD); return; }
    if (!r.set && t >= HOLD) {                                  // the count of the column before is over on every device by now
      r.set = true;
      if (r.k) { const had = s.loads[r.k - 2] ?? 0; r.spawned += fill(hall(), { ids: many([s.id], n - had), at: r.places.slice(had, n), build: s.build, from: had }); }
      else if (r.i) clearFor(hall());
    }
    if (t < HOLD + (r.k === 1 ? FIRST : r.k || r.i ? SETTLE : ARRIVE)) return;
    r.at = system.currentTick; r.measuring = true; r.pose = pose(r.player); r.gap = 0; r.last = Date.now();
    rulerStart(); setRow(place, LABELS.indexOf(s.label), r.k + 1); mark(r, `${s.label} ${n}`);
    return;
  }
  const now = Date.now(); r.gap = Math.max(r.gap, now - r.last); r.last = now;
  if (t % 20 === 0) r.moved ||= moved(pose(r.player), r.pose);
  if (t < MEASURE) return;
  const f = rulerStop(); setRow(place, LABELS.indexOf(s.label), STAY); mark(r, "-");
  r.at = system.currentTick; r.measuring = r.set = false;
  if (++r.k < COLUMNS) return;
  r.rows.push({ l: s.label, n: s.loads.at(-1), s: r.spawned, a: herd(hall()).filter((e) => e.isValid).length, avg: f.avgMs, max: f.maxMs, tps: f.tps, gap: r.gap, mv: r.moved, top: f.top[0]?.[0] ?? "" });   // of the fullest hall
  r.k = 0;
  if (++r.i === r.steps.length) { mark(r, "done"); finish(); }
}

function finish() {
  const r = run, p = r.player;
  const out = { kind: r.kind, id: r.id, rows: r.rows, device: device(p) };
  stop(); finished = p.id;
  try { p.teleport(LAB.stand, { dimension: hall(), rotation: { x: -20, y: 0 } }); } catch (e) { warnOnce("lab-look", e); }   // the board in the middle of the picture, clear of the map
  results.set(p.id, out);
  try { p.setDynamicProperty(LAST, JSON.stringify(out)); } catch (e) { warnOnce("lab-save", e); }
  bar(p, DONE); try { p.playSound("random.levelup"); } catch {}
  say(p, "§aAutomatic test done. §fTake one picture of the board: its figures are your device's, and they stay until you walk out or start another test.");
  say(p, verdict(out.rows));
  say(p, "§7Step by step, and the QR code: tap the post, or Diagnostics > Performance.");
}

// ---- what is left of it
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
  return [`§b${r.kind === "one" ? `More and more: ${nameOf(r.id)}` : "Automatic test"}`, verdict(r.rows), "§7with the hall at its fullest: world speed · longest tick (50 is perfect) · our scripts",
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
  if (player.dimension.id !== ZOO_ID && !zooEnter(player, "lab")) return false;
  waiting.set(player.id, { player, told, until: system.currentTick + WAITING });
  say(player, "§bThe performance test starts by itself when you get to the hall.");
  return true;
}
function arrivals() {
  for (const [id, w] of waiting) {
    let zoo = false; try { zoo = w.player.isValid !== false && w.player.dimension.id === ZOO_ID; } catch { waiting.delete(id); continue; }
    if (zoo && !ready()) { w.until = system.currentTick + WAITING; continue; }   // a zoo being built can take long: that time does not count
    if (system.currentTick > w.until) { waiting.delete(id); say(w.player, "§7The performance test was not started: you did not get to the hall."); continue; }
    if (!zoo) continue;
    if (near(w.player, 0)) { if (open(hall())) { waiting.delete(id); startTest(w.player, "auto", undefined, w.told); } } else zooEnter(w.player, "lab");
  }
}

function byHandNow(player, ids) {
  const dim = hall();
  if (run) stop("animals put in by hand.");
  empty(dim); list([]); finished = null;
  byHand = { n: ids.length, id: ids[0] };
  const got = fill(dim, { ids });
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
export function openResults(player, back) {
  const again = () => openResults(player, back), r = lastTest(player);
  showActions(player, "lab-last", "Performance Results", [...labLines(player), "", deviceLine(r?.device ?? device(player)), "§7Frames per second are only on the board: your device counts them, and scripts cannot read them."].join("\n"), [
    ...(r ? [["§f§lQR Code§r\n§7One picture with every figure", "diag", () => { showActions(player, "lab-qr", "§q§x§rPerformance Test QR", qrText(labQrPayload(player, PACK_VERSION)), [["§f§lBack", "back"]], again); return true; }]] : []),
    ["§f§lBack", "back"]], back);
}
export function openPost(player) {
  const again = () => openPost(player), last = lastTest(player), rows = [];
  if (run) rows.push([`§f§lStop the Test§r\n§7Row ${run.i + 1} of ${run.steps.length}`, "back", () => stop("stopped at the post.")]);
  else rows.push([`§f§lAutomatic Test§r\n§7Everything by itself, ${minutes("auto")} min, one picture`, "probe", () => startTest(player)],
    [`§f§lOne Animal, More and More§r\n§75, 10, 20 and 40 of it, ${minutes("one")} min`, "probe", () => pickAnimal(player, "One Animal, More and More", (id) => startTest(player, "one", id))],
    ["§f§lBy Hand§r\n§7Any animal, any number, live figures", "mobs", () => pickAnimal(player, "By Hand", (id) => howMany(player, id))]);
  if (byHand) rows.push([`§f§lEmpty the Hall§r\n§7${byHand.n} × ${nameOf(byHand.id)} in it now`, "clear_wild", () => { const d = hall(); if (d) empty(d); byHand = null; }]);
  if (last) rows.push(["§f§lLast Results§r\n§7Step by step, and the QR code", "diag", () => openResults(player, again)]);
  const f = new ActionFormData().title("Performance Post")
    .body(`${last ? `§fLast test: ${verdict(last.rows)}\n\n` : ""}§fThe board counts the frames a second of §lyour§r§f device: each row begins with the empty hall and goes on with more and more of one thing.\n§7Put the device down with the screen on. The board waits for you: one picture, whenever you are back.`);
  for (const [label, icon] of rows) f.button(label, `textures/ui/menu/${icon}`);
  showWithRetry(player, f, (a) => { if (!a.canceled) rows[a.selection]?.[2](); }, (e) => warnOnce("lab-post", e));
}

function tend() {
  if (waiting.size) arrivals();
  const inside = world.getAllPlayers().filter((p) => near(p, 0));
  if (!inside.length) { finished = null; if (byHand && ++away > COOLING / 20) { const d = hall(); if (d) empty(d); byHand = null; } return; }
  away = 0;
  if (!ready()) { board = null; return; }
  const dim = hall();
  if (!open(dim)) return;
  if (!board) { if (!run && !byHand) empty(dim); hang(dim); if (!run) list(stepsOf("auto")); }
  else if (board.some((e) => !e.isValid)) hang(dim);
  for (let n = 0; n < SLOTS; n++) paint(n);
  const him = !run && finished && inside.find((p) => p.id === finished);
  if (him) bar(him, DONE);
}
export function labForget(id) {
  if (run?.player.id === id) stop(); results.delete(id); waiting.delete(id); chosen.delete(id);
}
export function initLab() {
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
