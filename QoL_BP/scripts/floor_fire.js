// The quiet fire of the floor (floor.js): a stretch of deep litter, smoke the evening before, then a low line of embers that walks through it and leaves black ground, green points, young trees.
// No fire and no light is ever placed: the embers are particles, the ground changes once, behind them. It ends at a line of bark and goes round trunks; nothing built stands within 8 blocks, or it does not burn.
// Nobody there: only the record moves, and the land is brought up to its age when somebody is near and nobody looks.
// In the record: r.fire = [x, y, z, way, shown, day, marks]; x y z is the middle, y the first free height. way -1: no stretch yet.
//   shown: stage * 8 + litter as they lie on the ground; day: the next evening of smoke; marks: DUE, BUSY, THIN.
import { world, system, BlockVolume } from "@minecraft/server";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";
import { SQUARE, DEEP, SIGN, squareOf, recordOf, records, touch, changed, save, today, luck, overworld, around, isWood, wild, carpentry, logsIn, farFromMounds, watched, sortOf, sign, put, later, unloaded } from "./floor.js";
import { CARCASS } from "./floor_grave.js";

const X = 0, Y = 1, Z = 2, WAY = 3, SHOWN = 4, DAY = 5, MARKS = 6;
const DUE = 1, BUSY = 2, THIN = 4;                             // smoke has stood; litter was not deep in time, so trades worked; the last fire was a narrow one
const BLACK = 1, GREEN = 2, TREES = 3;
const UNTOUCHED = 7, SLABS = BLACK * 8 + 1;                    // shown: nothing of this round lies there yet; burnt, but no bark has fallen
const REST = 12, LATER = 4;                                    // days from fire to smoke at least, and up to three more, so that neighbours do not all burn in one night
const TO_GREEN = 3, TO_TREES = 6;                              // guess: days after the fire
const LONG = 24;                                               // floor.js works out no more days than these: after a longer absence the depth says nothing about the trades
const U = 8, V = 4, STEEP = 2;                                 // half its length and width; how far it may rise or fall
const BEAT = 20, BEATS = 3;                                    // ticks between two burns of whoever stands in it; beats for one block of way: 1 block in 3 seconds, a player walks 13
const EVENING = 10500, SEEN = 64, START = 40, LEFT = 64;       // smoke from this hour on; how far away it is shown, may begin, and is given up
const NEAR = 30, FAR = 60, CLOSE = 14, EDGE = 12, FULL = 110;  // where a stretch may be chosen; how near one may stand when it changes; how far from the edge of its square; how much of its 153 blocks must burn
export const BARK = "qol:bark_slab";
const AIR = "minecraft:air", LITTER = "minecraft:leaf_litter", TREE = "minecraft:spruce_sapling";
const DRY = new Set(["leaf_litter", "short_grass", "fern", "short_dry_grass", "tall_dry_grass", "deadbush", "bush", "tall_grass", "large_fern"].map((n) => `minecraft:${n}`));
const TALL = new Set(["minecraft:tall_grass", "minecraft:large_fern"]);
const EARTH = new Set(["podzol", "grass_block", "dirt", "coarse_dirt", "moss_block", "mycelium"].map((n) => `minecraft:${n}`));      // what a tree or a fern comes up on
const MOST_TREES = 5, APART = 3;                               // young trees in one clearing, each where a cone lay, with so many rows and blocks between
const allowed = () => world.gameRules.mobGriefing !== false && world.gameRules.doFireTick !== false;

// ---- the place
const at = (p, u, v) => { const s = p[WAY] % 2 ? -u : u; return p[WAY] < 2 ? { x: p[X] + s, z: p[Z] + v } : { x: p[X] + v, z: p[Z] + s }; };
const grain = (x, z, n = 0) => (Math.imul(x + n * 31, 73856093) ^ Math.imul(z - n * 17, 19349663)) >>> 7;
const span = (p, side) => { const [a, b] = p[WAY] < 2 ? [U, V] : [V, U]; return [{ x: p[X] - a - side, y: p[Y] - STEEP - side, z: p[Z] - b - side }, { x: p[X] + a + side, y: p[Y] + STEEP + side, z: p[Z] + b + side }]; };
/** Nothing built within 8 blocks? Marks of the floor, bark on the ground and a small body are no house: the embers go round them. */
const quiet = (dim, p, also = [SIGN, BARK, CARCASS]) => { const wide = span(p, 8); return wild(dim, ...wide, also) && !carpentry(dim, ...wide, p[Y] + 1); };
const loaded = (dim, p) => { const [a, b] = span(p, 8); return [[a.x, a.z], [a.x, b.z], [b.x, a.z], [b.x, b.z], [p[X], p[Z]]].every(([x, z]) => dim.isChunkLoaded({ x, y: p[Y], z })); };
/** Would a log here lie in a stretch, or so near that it could not burn? */
export const inStretch = (x, z) => around(squareOf(x), squareOf(z)).some(([i, j]) => { const p = recordOf(i, j)?.fire; return p && p[WAY] >= 0 && Math.hypot(p[X] - x, p[Z] - z) < U + 8 + 6; });
const seen = (players, p) => [-U, 0, U].some((u) => { const q = at(p, u, 0); return watched(players, q.x, p[Y], q.z, CLOSE); });
const gap = (player, p) => Math.hypot(player.location.x - p[X], player.location.z - p[Z]);
/** What lies on the ground of one column: { x, y, z, b, kind }. bare: air; mark: ash or a cone; dry: it burns; stop: leave it alone. undefined: a trunk, a roof, water, bark, a cliff. */
function column(dim, p, u, v) {
  const { x, z } = at(p, u, v), top = dim.getTopmostBlock({ x, z }); if (!top) return undefined;
  const lies = (id) => id === SIGN || sortOf(id).soft; let y = top.location.y, id = top.typeId;
  for (let n = 0; n < 3 && lies(id); n++) id = dim.getBlock({ x, y: --y, z })?.typeId;
  if (!sortOf(id).surface || Math.abs(++y - p[Y]) > STEEP) return undefined;
  const b = dim.getBlock({ x, y, z }); if (!b) return undefined;
  const kind = b.isAir ? "bare" : DRY.has(b.typeId) ? "dry" : b.typeId === SIGN && ["ash", "open_cone"].includes(b.permutation.getState("qol:mark")) ? "mark" : "stop";
  return { x, y, z, b, kind, soil: id };
}
/** The blocks of row u the embers reach from the row before: straight on, then to both sides. Never across a corner, so a slanting line of bark holds too. */
function reach(dim, p, u, before) {
  const half = p[MARKS] & THIN ? 1 : V, row = new Map(), on = new Map();
  for (let v = -half; v <= half; v++) { const c = column(dim, p, u, v); if (c && c.kind !== "stop") row.set(v, c); }
  for (const [v, c] of row) if (!before || before.has(v)) on.set(v, c);
  for (const [from, to, way] of [[-half + 1, half, 1], [half - 1, -half, -1]]) for (let v = from; v !== to + way; v += way) if (!on.has(v) && on.has(v - way) && row.has(v)) on.set(v, row.get(v));
  return on;
}
/** Leaves ash or a cone. False: something was laid there meanwhile, and the embers do not pass. */
function burnOne(dim, { x, y, z }) {
  const b = dim.getBlock({ x, y, z }); if (!b || !(b.isAir || DRY.has(b.typeId))) return b?.typeId === SIGN;        // asked again: three seconds have gone by
  if (TALL.has(b.typeId)) { const up = dim.getBlock({ x, y: y + 1, z }); if (up?.typeId === b.typeId) up.setType(AIR); }
  put(b, sign(grain(x, z) % 5 ? "ash" : "open_cone")); return true;
}

// ---- days
const waits = (sx, sz) => Math.floor(luck(sx, sz, 41) * LATER);
const ageOf = (r, day) => Math.max(0, day - r.f);
const stageOf = (r, day) => (r.f === undefined ? 0 : ageOf(r, day) < TO_GREEN ? BLACK : ageOf(r, day) < TO_TREES ? GREEN : TREES);
const wanted = (r, day) => { const s = stageOf(r, day); return s * 8 + (s === BLACK || s === GREEN ? 0 : r.l); };
const mine = (r, day, sx, sz) => (r.fire ??= [0, 0, 0, -1, UNTOUCHED, day + 3 * (DEEP - r.l) + waits(sx, sz), 0]);
/** It burns, seen or not: the record comes first, the land follows. */
function burnt(r, day, sx, sz) {
  const p = r.fire; r.f = day; r.l = 0; p[SHOWN] = UNTOUCHED; p[MARKS] = p[MARKS] & BUSY ? THIN : 0; p[DAY] = day + REST + waits(sx, sz); changed();
}
function day(r, c) {
  const p = mine(r, c.day, c.sx, c.sz), due = p[MARKS] & DUE;
  if (r.f > c.day) r.f = c.day;                                // the clock was set back
  p[DAY] = Math.min(p[DAY], c.day + (due ? 0 : REST + LATER));
  if (due) {
    if (!allowed()) p[DAY] = c.day;                            // it waits for the rule, and smokes again before it burns
    else if (c.day > p[DAY] + 1) burnt(r, c.day - 1, c.sx, c.sz);      // its day went by and nobody was near
  } else if (c.day >= p[DAY]) {
    if (r.l >= DEEP) { p[MARKS] |= DUE; p[DAY] = c.day; } else if (today() - r.d <= LONG) p[MARKS] |= BUSY;
  }
}

// ---- the land follows the record, one row for each tick, and stops as soon as somebody looks
const drawing = new Set();
function lie(c, deep, thinner) {                               // litter as floor.js strews it; a deeper rest behind a line of bark stays, unless thinner
  const n = deep - (grain(c.x, c.z) & 3), here = c.b.typeId === LITTER;
  if (!here && c.kind !== "bare" && c.kind !== "mark") return;
  const g = here ? c.b.permutation.getState("growth") + 1 : 0;
  if (n > g || (here && thinner && n < g)) put(c.b, n > 0 ? { id: LITTER, states: { growth: n - 1 } } : { id: AIR }); else if (c.kind === "mark") c.b.setType(AIR);
}
/** Room for a young tree: no sapling within three blocks, no trunk within two. */
const roomy = (dim, { x, y, z }) => { const near = (n) => [{ x: x - n, y: y - 1, z: z - n }, { x: x + n, y: y + 2, z: z + n }]; return !logsIn(dim, ...near(APART - 1)).length && !has(dim, ...near(APART), TREE); };
const has = (dim, a, b, id) => dim.containsBlock(new BlockVolume(a, b), { includeTypes: [id] });
/** Bark that came off lies at the foot of a trunk: three slabs at most, well apart. */
function shed(dim, p, u, fallen) {
  for (let v = -V - 1; v <= V + 1 && fallen.length < 3; v++) {
    const c = column(dim, p, u, v); if (!c || (c.kind !== "mark" && c.kind !== "bare")) continue;
    if (![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => /_log$/.test(dim.getBlock({ x: c.x + a, y: c.y, z: c.z + b })?.typeId ?? ""))) continue;
    if (fallen.some((q) => Math.hypot(q.x - c.x, q.z - c.z) < 4) || has(dim, { x: c.x - 2, y: c.y - 1, z: c.z - 2 }, { x: c.x + 2, y: c.y + 1, z: c.z + 2 }, BARK)) continue;
    c.b.setType(BARK); fallen.push(c);
  }
}
function rowsOf(dim, r, p, to) {
  const from = p[SHOWN], had = from === UNTOUCHED ? 0 : from >> 3, stage = to >> 3, deep = to & 7, fallen = [], out = []; let before, trees = 0, last = -Infinity;
  const all = (f) => { for (let u = -U; u <= U; u++) out.push(() => f(u)); };
  const isCone = (c) => c.kind === "mark" && c.b.permutation.getState("qol:mark") === "open_cone";
  const each = (f) => all((u) => { for (let v = -V; v <= V; v++) { const c = column(dim, p, u, v); if (c) f(c, u); } });
  if (stage && !had) all((u) => { before = reach(dim, p, u, u === -U ? undefined : before); for (const [v, c] of before) if (!burnOne(dim, c)) before.delete(v); });
  if (stage && (!had || from === SLABS)) all((u) => shed(dim, p, u, fallen));
  if (stage >= GREEN && had < GREEN) each((c) => { if (c.kind === "mark" && !isCone(c) && EARTH.has(c.soil) && grain(c.x, c.z, 5) % 5 < 2) c.b.setType(grain(c.x, c.z, 9) % 3 ? "minecraft:fern" : "minecraft:short_grass"); });
  if (stage === TREES) each((c, u) => {
    if (had < TREES && trees < MOST_TREES && u - last > APART - 1 && isCone(c) && EARTH.has(c.soil) && roomy(dim, c)) { c.b.setType(TREE); trees++; last = u; }
    else lie(c, deep, had === TREES && deep < (from & 7));
  });
  if (!stage) each((c) => lie(c, deep, true));
  return out;
}
/** Brings one stretch up to date: true if it began. */
function follow(c, k, r) {
  const p = r.fire, to = wanted(r, c.day);
  if (p[WAY] < 0 || p[SHOWN] === to || drawing.has(k) || drawing.size && !c.force || !c.players.some((q) => gap(q, p) < FAR + 12)) return false;
  if (!c.force && seen(c.players, p) || !loaded(c.dim, p)) return false;
  if (!quiet(c.dim, p)) { lose(r); return true; }
  const rows = rowsOf(c.dim, r, [...p], to); drawing.add(k);
  let open = true; const shut = () => { open = false; drawing.delete(k); };
  for (const f of rows) later(() => {
    if (!open) return;
    if (r.fire !== p || p[WAY] < 0 || !allowed() || (!c.force && seen(overworld(), p))) return shut();
    try { f(); } catch (e) { shut(); throw e; }
  });
  later(() => { if (open) { p[SHOWN] = to; changed(); shut(); } });
  return true;
}
/** Somebody built here: the stretch is his, another one is looked for. */
function lose(r) { r.fire[WAY] = -1; r.fire[SHOWN] = UNTOUCHED; changed(); }

// ---- the evening before
/** Smoke over every stretch that is due and near somebody: from the evening on, until it burns. */
function smoke(c) {
  const late = world.getTimeOfDay() >= EVENING, done = new Set();
  for (const q of c.players) for (const [i, j] of around(squareOf(q.location.x), squareOf(q.location.z))) {
    const p = recordOf(i, j)?.fire, k = `${i},${j}`; if (!p || p[WAY] < 0 || !(p[MARKS] & DUE) || done.has(k) || gap(q, p) > SEEN || !(late || c.day > p[DAY])) continue;
    done.add(k); const over = { x: p[X] + 0.5, y: p[Y], z: p[Z] + 0.5 };
    if (c.dim.isChunkLoaded(over)) for (const name of ["smoke", "flecks"]) c.dim.spawnParticle(`qol:floor_${name}`, over);
  }
}

// ---- the line of embers, one at a time in the world
let line;
function light(c) {
  for (const [i, j] of around(c.sx, c.sz)) {
    const r = recordOf(i, j), p = r?.fire;
    if (!p || p[WAY] < 0 || !(p[MARKS] & DUE) || c.day <= p[DAY] || p[SHOWN] === UNTOUCHED || drawing.has(`${i},${j}`) || gap(c.player, p) > START || !loaded(c.dim, p)) continue;
    if (!quiet(c.dim, p)) { lose(r); return true; }
    burnt(r, c.day, i, j); save();
    const o = (line = { dim: c.dim, p, row: -U - 1, beat: 0, on: undefined }), go = timed("floor", () => { if (line !== o) return; try { if (step(o)) { system.runTimeout(go, BEAT); return; } } catch (e) { if (!unloaded(e)) warnOnce("floor-fire", e); } if (line === o) line = undefined; });
    system.runTimeout(go, 1); return true;
  }
  return false;
}
/** One beat. False: it is over. If it broke off, the record says burnt and the land follows when nobody looks. */
function step(o) {
  const { dim, p } = o; if (!allowed() || p[WAY] < 0) return false;
  const players = overworld(); if (!players.some((q) => gap(q, p) < LEFT)) return false;
  if (o.beat++ % BEATS === 0) {
    if (!quiet(dim, p)) return false;                          // something was built meanwhile: it ends where it is
    for (const [v, c] of o.on ?? []) if (!burnOne(dim, c)) o.on.delete(v);
    if (++o.row <= U) o.on = reach(dim, p, o.row, o.on); else o.on.clear();
    if (!o.on.size) { p[SHOWN] = SLABS; changed(); save(); return false; }
    for (const c of o.on.values()) dim.spawnParticle("qol:floor_embers", { x: c.x + 0.5, y: c.y, z: c.z + 0.5 });
    const [c] = o.on.values(); dim.playSound("block.campfire.crackle", { x: c.x, y: c.y, z: c.z }, { volume: 0.8, pitch: 0.8 });
  }
  for (const q of players) { const a = q.location; for (const c of o.on.values()) if (Math.floor(a.x) === c.x && Math.floor(a.z) === c.z && a.y > c.y - 0.5 && a.y < c.y + 0.9) { q.applyDamage(2, { cause: "fire" }); break; } }
  return true;
}

// ---- choosing a stretch: one spot for each look, one question for each tick
function seek(c) {
  const { x, y: eye, z } = c.player.location, turn = Math.random() * Math.PI * 2, d = NEAR + Math.random() * (FAR - NEAR), a = Math.floor(x + Math.cos(turn) * d), b = Math.floor(z + Math.sin(turn) * d), i = squareOf(a), j = squareOf(b);
  const inner = (v) => { const w = v - squareOf(v) * SQUARE; return w >= EDGE && w < SQUARE - EDGE; }, taken = () => (recordOf(i, j)?.fire?.[WAY] ?? -1) >= 0;
  if (!inner(a) || !inner(b) || taken() || !c.dim.isChunkLoaded({ x: a, y: eye, z: b })) return;
  const top = c.dim.getTopmostBlock({ x: a, z: b }), s = top && sortOf(top.typeId); if (!s?.soft && !s?.ground) return;
  const p = [a, s.soft ? top.location.y : top.location.y + 1, b, Math.floor(Math.random() * 4), UNTOUCHED, 0, 0]; let good = true, before, sum = 0;
  const ask = (f) => later(() => { if (good) { good = false; good = f(); } });        // a question that throws is a no
  ask(() => isWood(c.dim, a, p[Y], b) && loaded(c.dim, p) && farFromMounds(a, b));
  ask(() => quiet(c.dim, p, []));                              // no mark of another trade near either
  ask(() => { const [q, w] = span(p, 0); return logsIn(c.dim, { ...q, y: p[Y] }, { ...w, y: p[Y] + 2 }).length > 0; });      // a trunk stands in it: the one that does not care
  for (let u = -U; u <= U; u += 3) ask(() => { for (let k = u; k < u + 3 && k <= U; k++) { before = reach(c.dim, p, k, before); sum += before.size; } return before.size > 0; });
  ask(() => {
    if (sum < FULL || taken()) return false;
    const r = touch(i, j), q = mine(r, today(), i, j); q.splice(0, 4, a, p[Y], b, p[WAY]); q[SHOWN] = UNTOUCHED; changed(); return true;
  });
}

export const FIRE = {
  id: "fire", day,
  look(c) {
    if (!allowed() || line) return false;
    smoke(c); if (light(c)) return true;
    for (const [i, j] of around(c.sx, c.sz)) { const r = recordOf(i, j); if (r?.fire && follow(c, `${i},${j}`, r) && !c.force) return true; }
    if (!c.force) seek(c);
    return false;
  },
  start() {                                                    // the first question of each kind is dear: now, and not in a look
    for (const { location: a, dimension } of overworld().slice(0, 1)) try { const b = { x: Math.floor(a.x), y: Math.floor(a.y), z: Math.floor(a.z) }; wild(dimension, b, b, [SIGN, BARK, CARCASS]); has(dimension, b, b, TREE); has(dimension, b, b, BARK); } catch { /* not loaded */ }
  },
  stop() { line = undefined; drawing.clear(); },
  tell(r, now) {
    const p = r.fire; if (!p || p[WAY] < 0) return "No deep litter yet: walk on, a stretch is chosen where nobody built.";
    const where = `Deep litter at ${p[X]} ${p[Y]} ${p[Z]}`, left = Math.max(p[DAY] - now, 3 * (DEEP - r.l)) + 1;
    if (p[MARKS] & DUE) return `${where}: ${now > p[DAY] ? "the quiet fire comes today" : "smoke this evening, the quiet fire tomorrow"}.`;
    return `${where}: ${["never burnt", "black", "green points", "young trees"][stageOf(r, now)]}, quiet fire in about ${left} days.`;
  },
  /** For whoever tests: takes you to the nearest stretch, and it burns within ten seconds. */
  goTo(player) {
    const all = player.dimension.id === "minecraft:overworld" ? Object.values(records()).filter((o) => o.fire?.[WAY] >= 0) : [], r = all.sort((a, b) => gap(player, a.fire) - gap(player, b.fire))[0];
    if (!r) return "§7No deep litter yet. Walk through a giant taiga for a minute: §f/locate biome minecraft:mega_taiga";
    if (!allowed()) return "§7No fire while mob griefing or fire spread is off.";
    if (line) return "§7One burns already.";
    const p = r.fire, q = at(p, -U - 7, 0); r.l = DEEP; delete r.f; p[MARKS] |= DUE; p[DAY] = today() - 1; if (p[SHOWN] === UNTOUCHED) p[SHOWN] = 0; changed(); save();
    player.teleport({ x: q.x + 0.5, y: p[Y] + 4, z: q.z + 0.5 }, { facingLocation: { x: p[X], y: p[Y], z: p[Z] } });
    try { follow({ dim: player.dimension, players: [player], day: today(), force: true }, `${squareOf(p[X])},${squareOf(p[Z])}`, r); } catch (e) { if (!unloaded(e)) throw e; }      // deep litter first
    return "§6The quiet fire§f: smoke first, then the embers.";
  },
};
