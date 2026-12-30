// The zoo's performance hall (beside the platforms). A post starts a test that runs by itself: it stands the player on one spot, puts one group of animals
// after another behind the glassless front, and gives each ten seconds. Two kinds of figures come out:
// - the board (qol:lab_board, made by make_zoo_lab.py) counts frames on each player's own device. Scripts never see those numbers: take a picture of it.
// - the results page has what a script can time: our loops, the world's speed and the longest tick. Animals' own minds only show in the last two, and only past 50 ms a tick.
// Figures mean something against the empty hall of the same run, which is measured first and last because a phone slows down as it warms up. Only mock-tested.
import { world, system } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { ZOO } from "./zoo_data.js";
import { FLOOR, LAB } from "./zoo_land.js";
import { ZOO_ID, zooEnter, isZooBuilding, zooPendingCount } from "./zoo.js";
import { holdTerrain, terrainBusy } from "./zoo_terrain.js";
import { showActions, showWithRetry } from "./zoo_diag.js";
import { qrPayload, qrText } from "./diag_qr.js";
import { PACK_VERSION } from "./pack_diag.js";
import { getCfg } from "./config.js";
import { rulerStart, rulerStop, timed } from "./ruler.js";
import { warnOnce } from "./util.js";

export const POST = "qol:lab_post", BOARD = "qol:lab_board";
const TAG = "qolzoo_lab", LAST = "qol:lab_last";               // a rebuild of the zoo clears whatever carries the tag; the board comes back by itself
export const ARRIVE = 200, SETTLE = 60, MEASURE = 200, MOST = 40;   // ticks for the place to load before the first row, to land and calm down before the others, measured; animals by hand
const COOLING = 60, WAITING = 12000;
// The painted names of the board, in the order of LABELS in make_zoo_lab.py.
export const LABELS = ["NOW", "EMPTY HALL", "MAP OFF", "10 COWS", "10 DIPROTODON", "10 MEGAFAUNA", "10 THERIZINO", "10 SOLIFUGES", "30 MIXED", "EMPTY AGAIN", "",
  "5 OF THEM", "10 OF THEM", "20 OF THEM", "30 OF THEM", "40 OF THEM", "30 DIPROTODON", "5 AND 4 GROUPS",
  "PLAIN BODY", "MORE FACES", "MORE BOXES", "MORE BONES", "HOLES", "BIG SHEET", "BACKS CUT"];
const HEAD = LABELS.indexOf("");
const look = (n) => `qol:look_${n}_adult`, SEVEN = ["diprotodon", "thylacoleo", "megatherium", "palorchestes", "whollydooleya", "pangolin", "echidna"].map(look);
const THERIZINO = "qol:look_therizinosaurus_canon", MOUNT = "qol:solifuge", COW = "minecraft:cow";
const MIXED = [...SEVEN, THERIZINO, "qol:baryonyx", MOUNT];
const GROUP = "qol:far_herd";                                 // seven Diprotodon drawn as one thing, made for herds.js
// Where five real ones and four groups fit in the pen, all 33 at least two blocks apart: x and z from its corner.
const HERD_AT = [[20.8, 14.5], [12.7, 1.6], [3.1, 13.6], [8.2, 12.6], [9.3, 4.5], [13.7, 8.7], [12.2, 6.9], [10.9, 8.8], [9.6, 7]];
const many = (ids, n) => Array.from({ length: n }, (_, i) => ids[i % ids.length]);
// "What costs": one made-up body in builds that differ in one number each, in the order of BUILDS in make_cost_bodies.py. Enough of them to go under 60 frames on a phone.
export const CROWD = 30;
const COST = "qol:cost_body", COSTS = LABELS.slice(LABELS.indexOf("PLAIN BODY"));
/** What each kind of test puts in the hall, row by row. */
export function stepsOf(kind, id) {
  if (kind === "cost") return [["EMPTY HALL"], ["30 DIPROTODON", { ids: many([SEVEN[0]], 30) }], ["5 AND 4 GROUPS", { ids: [...many([SEVEN[0]], 5), ...many([GROUP], 4)], at: HERD_AT.map(([x, z]) => ({ x: LAB.pen.x0 + x, y: FLOOR + 1, z: LAB.pen.z0 + z })) }],
    ...COSTS.map((l, i) => [l, { ids: many([COST], CROWD), build: i }]), ["EMPTY AGAIN"]].map(([label, s]) => ({ label, ids: [], map: true, ...s }));
  const rows = kind === "one"
    ? [["EMPTY HALL", []], ...[5, 10, 20, 30, 40].map((n) => [`${n} OF THEM`, many([id], n)]), ["EMPTY AGAIN", []]]
    : [["EMPTY HALL", []], ["MAP OFF", [], false], ["10 COWS", many([COW], 10)], ["10 DIPROTODON", many([SEVEN[0]], 10)], ["10 MEGAFAUNA", many(SEVEN, 10)],
      ["10 THERIZINO", many([THERIZINO], 10)], ["10 SOLIFUGES", many([MOUNT], 10)], ["30 MIXED", many(MIXED, 30)], ["EMPTY AGAIN", []]];
  return rows.map(([label, ids, map = true, at]) => ({ label, ids, map, at }));
}
export const minutes = (kind) => Math.round((ARRIVE - SETTLE + stepsOf(kind, COW).length * (SETTLE + MEASURE)) / 120) / 10;

const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const hall = () => { try { return world.getDimension(ZOO_ID); } catch { return undefined; } };
const here = (p, more = 0) => { const q = p.location; return p.isValid !== false && p.dimension.id === ZOO_ID && q.x >= LAB.x0 - more && q.x <= LAB.x1 + 1 + more && q.z >= LAB.z0 - more && q.z <= LAB.z1 + 1 + more && q.y >= FLOOR - more && q.y <= FLOOR + LAB.high + more; };
const near = (p, more) => { try { return here(p, more); } catch { return false; } };
const ready = () => !isZooBuilding() && !zooPendingCount();
/** Both ends of the hall are there and loaded: before that nothing can be spawned in it. */
const open = (dim) => { try { return dim.getBlock(LAB.post)?.typeId === POST && !!dim.getBlock({ x: LAB.pen.x1, y: FLOOR, z: LAB.pen.z1 }); } catch { return false; } };
const nameOf = (id) => ZOO.mobs.find((m) => m.id === id)?.name ?? id;

// ---- the board: the live row and eleven more in two columns, a heading over each
const ROWS = 11, SLOTS = ROWS + 3, LINE = 0.5625, SIDE = 3.1;
/** Where row n hangs; the last two are the headings. The left column is the east one: the reader looks south. */
export function slot(n) {
  const right = n === SLOTS - 1 || (n >= 6 && n <= ROWS), up = n > ROWS ? 6 : 5 - (n % 6);
  return { x: LAB.stand.x + (right ? -SIDE : SIDE), y: FLOOR + 5.1 + up * LINE, z: LAB.board - 0.1 };
}
let board = null, wanted = Array.from({ length: SLOTS }, () => ({ row: HEAD, go: 0, off: false }));
function setRow(n, row, go) { wanted[n] = { ...wanted[n], row, go }; paint(n); }
// A row with nothing to say waits under the floor, so that the painted heading does not repeat.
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
function list(steps) {
  setRow(0, 0, 3); setRow(ROWS + 1, HEAD, 0); setRow(ROWS + 2, HEAD, 0);
  for (let i = 1; i <= ROWS; i++) {
    setRow(i, steps[i - 1] ? LABELS.indexOf(steps[i - 1].label) : HEAD, 0);
    wanted[i].off = !steps[i - 1];
    try { board[i].teleport(place(i), { rotation: { x: 0, y: 180 } }); } catch (e) { warnOnce("lab-row-place", e); }
  }
}

// ---- the animals
/** An even grid in the pen for n animals. */
export function spots(n) {
  const p = LAB.pen, wide = Math.ceil(Math.sqrt(n * 1.5)), deep = Math.ceil(n / wide), at = (a, b, i, of) => a + ((b - a) * (i + 0.5)) / of;
  return Array.from({ length: n }, (_, i) => ({ x: at(p.x0, p.x1, i % wide, wide), y: FLOOR + 1, z: at(p.z0, p.z1, Math.floor(i / wide), deep) }));
}
const herd = (dim) => dim.getEntities({ tags: [TAG] }).filter((e) => e.typeId !== BOARD);
function empty(dim) { try { for (const e of herd(dim)) e.remove(); } catch (e) { warnOnce("lab-clear", e); } }
function fill(dim, { ids, at: places = spots(ids.length), build }) {
  let done = 0;
  places.forEach((at, i) => {
    try {
      const e = dim.spawnEntity(ids[i], at);
      e.addTag(TAG); done++;
      if (ids[i] === GROUP) { e.setRotation({ x: 0, y: 0 }); e.setProperty("qol:look_coat", i % 5); }
      if (build !== undefined) e.setProperty("qol:build", build);
      for (const fx of ["resistance", "weakness"]) try { e.addEffect(fx, 1000000, { amplifier: 255, showParticles: false }); } catch {}   // nobody hurts anybody
      system.run(() => { try { if (e.getProperty("qol:stage") !== undefined) e.triggerEvent("qol:adult"); } catch {} });
    } catch (err) { warnOnce("lab-spawn-" + ids[i], err); }
  });
  return done;
}

// ---- the test that runs by itself
let run = null, loop = null, byHand = null, away = 0;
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
  if (why) { say(r.player, `§ePerformance test stopped: §7${why}`); for (let i = 1; i <= ROWS; i++) if (wanted[i].go === 1) setRow(i, wanted[i].row, 0); }
}

/** kind "all" (every group), "one" (more and more of one animal) or "cost" (what costs: a herd real or drawn in groups, then faces, boxes, bones, holes, sheet). */
export function startTest(player, kind = "all", id = COW) {
  const dim = hall();
  if (!dim || !near(player, 12)) { say(player, "§7The performance test runs in the zoo's hall, beside the platforms."); return false; }
  if (!ready()) { say(player, "§7The zoo is still being built: try again when it says it is complete."); return false; }
  if (!open(dim)) { say(player, "§7The hall is not loaded yet: try again in a moment."); return false; }
  if (run && run.player.id !== player.id) { say(player, "§7Somebody else is running a test."); return false; }
  stop(); empty(dim); byHand = null;
  try { hang(dim); } catch (e) { warnOnce("lab-board", e); }
  const steps = stepsOf(kind, id);
  list(steps);
  run = { player, kind, id, steps, at: 0, i: -1, rows: [], maps: maps(player) };
  holdTerrain(true);
  say(player, `§bPerformance test: §f${steps.length} steps, about ${minutes(kind)} minutes. §7Stand still and look at the board; you are put back on the spot at every step. Walk out to stop it.`);
  next();
  loop = system.runInterval(timed("zoo_lab", () => { try { step(); } catch (e) { warnOnce("lab-step", e); stop("an error, see the warnings in the diagnostics"); } }), 1);
  return true;
}

function next() {
  const r = run, dim = hall(), s = r.steps[++r.i];
  empty(dim);
  if (!s) { finish(); return; }
  r.player.teleport(LAB.stand, { dimension: dim, rotation: { x: -6, y: 0 } });
  setMaps(r.player, s.map ? (r.maps.includes(true) ? r.maps : [true, false]) : [false, false]);   // his own map, or the small one if he has none
  r.spawned = fill(dim, s);
  r.at = system.currentTick; r.measuring = false;
}

const pose = (p) => { const a = p.location, b = p.getRotation?.() ?? { x: 0, y: 0 }; return [a.x, a.y, a.z, b.x, b.y]; };
const turned = (a, b) => Math.abs((((a - b) % 360) + 540) % 360 - 180);
const moved = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) > 1.5 || turned(a[3], b[3]) > 15 || turned(a[4], b[4]) > 20;

function step() {
  const r = run;
  if (!r) return;
  if (!near(r.player, 12)) { stop("you left the hall."); return; }
  const t = system.currentTick - r.at, s = r.steps[r.i];
  if (!r.measuring) {
    if (terrainBusy()) { r.at = system.currentTick; if (r.at % 10 === 0) bar(r.player, "§7Finishing the land outside first..."); return; }
    if (t % 10 === 0) bar(r.player, `§b${r.i + 1}/${r.steps.length} §f${s.label} §7get ready`);
    if (t < (r.i ? SETTLE : ARRIVE)) return;
    r.at = system.currentTick - SETTLE;
    r.measuring = true; r.pose = pose(r.player); r.gap = 0; r.moved = false; r.last = Date.now();
    rulerStart(); setRow(r.i + 1, LABELS.indexOf(s.label), 1);
    return;
  }
  const now = Date.now(); r.gap = Math.max(r.gap, now - r.last); r.last = now;
  if (t % 20 === 0) { r.moved ||= moved(pose(r.player), r.pose); bar(r.player, `§b${r.i + 1}/${r.steps.length} §f${s.label} §e${Math.ceil((SETTLE + MEASURE - t) / 20)} s §7stand still`); }
  if (t < SETTLE + MEASURE) return;
  const f = rulerStop(); setRow(r.i + 1, LABELS.indexOf(s.label), 2);
  r.rows.push({ l: s.label, n: s.ids.length, s: r.spawned, a: herd(hall()).filter((e) => e.isValid).length, avg: f.avgMs, max: f.maxMs, tps: f.tps, gap: r.gap, mv: r.moved, top: f.top[0]?.[0] ?? "" });
  next();
}

function finish() {
  const r = run, p = r.player;
  const out = { kind: r.kind, id: r.id, rows: r.rows, device: device(p) };
  stop();
  try { p.teleport(LAB.stand, { dimension: hall(), rotation: { x: -20, y: 0 } }); } catch (e) { warnOnce("lab-look", e); }   // the board in the middle of the picture, clear of the map
  results.set(p.id, out);
  try { p.setDynamicProperty(LAST, JSON.stringify(out)); } catch (e) { warnOnce("lab-save", e); }
  bar(p, "§aDone! §fTake a picture of the board now");
  say(p, "§aPerformance test done. §fTake a picture of the board §lnow§r§f: its figures are your device's and go when you walk away.");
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
  return [`§b${r.kind === "one" ? `More and more: ${nameOf(r.id)}` : r.kind === "cost" ? "What costs" : "Full test"}`, verdict(r.rows), "§7world speed · longest tick (50 is perfect) · our scripts",
    ...r.rows.map((x) => { const p = pct(x.tps); return `§f${x.l}: ${p >= 97 ? "§a" : p >= 80 ? "§e" : "§c"}${p}% §7· ${x.gap > 150 ? "§6" : "§f"}${x.gap} ms §7· §f${x.avg} ms${x.s < x.n ? ` §conly ${x.s} of ${x.n} spawned` : ""}${x.a < x.s ? ` §c${x.s - x.a} gone by the end` : ""}${x.mv ? " §6you moved" : ""}`; })];
}
export function labQrPayload(player, pack) {
  const r = lastTest(player);
  if (!r) return qrPayload("QOLP", [["v", pack], ["none", 1]]);
  const d = r.device ?? {};
  return qrPayload("QOLP", [["v", pack], ["k", r.kind === "one" ? r.id.replace("qol:", "") : r.kind, 24], ["d", [d.os ?? "", d.mem ?? "", d.view ?? "", d.gfx ?? ""].join(","), 24],
    ...r.rows.map((x) => [String(LABELS.indexOf(x.l)), `${x.avg}/${x.gap}${x.tps < 19.5 ? `w${x.tps}` : ""}${x.a < x.n ? `a${x.a}` : ""}${x.mv ? "m" : ""}`])]);   // row=loops/longest tick, w world when slow, a animals left when some are missing, m moved
}

// ---- the post, and the way here from the diagnostics
/** One button from anywhere: goes to the hall, waits for it to be built if need be, and starts. */
export function testFromAnywhere(player) {
  if (near(player, 4) && ready()) return startTest(player, "cost");
  if (player.dimension.id !== ZOO_ID && !zooEnter(player, "lab")) return false;
  waiting.set(player.id, { player, until: system.currentTick + WAITING });
  say(player, "§bThe performance test starts by itself when you get to the hall.");
  return true;
}
function arrivals() {
  for (const [id, w] of waiting) {
    let zoo = false; try { zoo = w.player.isValid !== false && w.player.dimension.id === ZOO_ID; } catch { waiting.delete(id); continue; }
    if (zoo && !ready()) { w.until = system.currentTick + WAITING; continue; }   // a zoo being built can take long: that time does not count
    if (system.currentTick > w.until) { waiting.delete(id); say(w.player, "§7The performance test was not started: you did not get to the hall."); continue; }
    if (!zoo) continue;
    if (near(w.player, 0)) { if (open(hall())) { waiting.delete(id); startTest(w.player, "cost"); } } else zooEnter(w.player, "lab");
  }
}

function byHandNow(player, ids) {
  const dim = hall();
  if (run) stop("animals put in by hand.");
  empty(dim); list([]);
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
  if (run) rows.push([`§f§lStop the Test§r\n§7Step ${run.i + 1} of ${run.steps.length}`, "back", () => stop("stopped at the post.")]);
  else rows.push([`§f§lWhat Costs§r
§7One go, one photo, ${minutes("cost")} min`, "probe", () => startTest(player, "cost")],
    [`§f§lFull Test§r\n§7Nine steps by itself, ${minutes("all")} min`, "probe", () => startTest(player)],
    [`§f§lOne Animal, More and More§r\n§75, 10, 20, 30 and 40 of it, ${minutes("one")} min`, "probe", () => pickAnimal(player, "One Animal, More and More", (id) => startTest(player, "one", id))],
    ["§f§lBy Hand§r\n§7Any animal, any number, live figures", "mobs", () => pickAnimal(player, "By Hand", (id) => howMany(player, id))]);
  if (byHand) rows.push([`§f§lEmpty the Hall§r\n§7${byHand.n} × ${nameOf(byHand.id)} in it now`, "clear_wild", () => { const d = hall(); if (d) empty(d); byHand = null; }]);
  if (last) rows.push(["§f§lLast Results§r\n§7Step by step, and the QR code", "diag", () => openResults(player, again)]);
  const f = new ActionFormData().title("Performance Post")
    .body(`${last ? `§fLast test: ${verdict(last.rows)}\n\n` : ""}§fThe board shows §lyour§r§f device: §eFPS§f, the §eWORST§f frame (17 is smooth, 50 is a jerk) and the §eSECS§f counted.\n§7Compare each row with EMPTY HALL, and take a picture of the board before you walk away.`);
  for (const [label, icon] of rows) f.button(label, `textures/ui/menu/${icon}`);
  showWithRetry(player, f, (a) => { if (!a.canceled) rows[a.selection]?.[2](); }, (e) => warnOnce("lab-post", e));
}

function tend() {
  if (waiting.size) arrivals();
  const inside = world.getAllPlayers().filter((p) => near(p, 0));
  if (!inside.length) { if (byHand && ++away > COOLING / 20) { const d = hall(); if (d) empty(d); byHand = null; } return; }
  away = 0;
  if (!ready()) { board = null; return; }
  const dim = hall();
  if (!open(dim)) return;
  if (!board) { if (!run && !byHand) empty(dim); hang(dim); if (!run) list(stepsOf("all")); }
  else if (board.some((e) => !e.isValid)) hang(dim);
  for (let n = 0; n < SLOTS; n++) paint(n);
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
  system.runInterval(timed("zoo_lab", () => { try { tend(); } catch (e) { warnOnce("lab", e); } }), 20);
}
