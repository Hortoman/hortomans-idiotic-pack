// The map inside a dungeon: which place a player is in, what of it they have walked, and the picture of it. What a dungeon has to hand over stands at the head of dungeon.js; how it is drawn in dungeon_draw.js.
// Nothing is guessed from the blocks around: a place without a plan, or whose plan no longer fits the world, keeps the cave view of sonar.js.
import { world, system } from "@minecraft/server";
import { columnKey, indexDungeon, patchAt, waysOut, firstTurn, allTurns } from "./dungeon.js";
import { paintStorey, paintSheet, paintCut, signsOf, signTiles, faceTiles, stamp, BODY } from "./dungeon_draw.js";
import { SMALL } from "./dungeon_tiles.js";
import { overlay, setCell } from "./map_relief.js";
import { arrowIndex, clampToShape, gridToText, insideShape, mapForget, maskShape, otherPlayersInDim, radarMobs, stampPlayer } from "./map.js";
import { countHostiles, drawMobIcons } from "./mobs.js";
import { isPassThrough, warnOnce } from "./util.js";

const NEAR = 24;            // blocks from a place at which its plan is made ready, so that it is there at the door
const LOOK = 10;            // ticks between two looks for a place nearby
const OUT = 20;             // ticks off the plan before the map lets go: a jump into a hole is not leaving
const DWELL = 8;            // ticks on another storey before the picture turns to it, so that nobody flickers on a slope
const PLANS = 3;            // plans kept ready at once
const PLACES = 12;          // places each player remembers
const CHANGES = 64;         // changed spots after which a plan is no longer believed
const CHECK = 6, AGAIN = 1200;   // columns looked at in one tick, and ticks before the same patch is looked at again
const SAVE = 40;
const WALKED = "qol:walked", MARKS = "qol:dungeon_marks", HINT = "qol:dungeon_hint";
const HOLE = 1, BLOCK = 2;

// ---- the places
const providers = [], used = new Set();
/** signs: which of SIGNS its rooms carry, and "air" or "shut" if it has draughts or gates; the legend explains no others. list(): [{ id, dim, box: [x0, y0, z0, x1, y1, z1], build: () => a job that returns the plan or null }]. Asked twice a second, so it must be cheap. */
export function registerDungeons(list, signs = []) { providers.push(list); for (const s of signs) used.add(s); }
export const signUsed = (name) => used.has(name);
const places = () => providers.flatMap((list) => { try { return list(); } catch (e) { warnOnce("dungeon-list", e); return []; } });
const plans = new Map();    // id -> { d, used } once made, { d: null } where there is none to be had
let building = null;

const away = (b, l) => Math.max(b[0] - l.x, l.x - b[3] - 1, b[1] - l.y, l.y - b[4] - 1, b[2] - l.z, l.z - b[5] - 1);
function* make(place) {
  try {
    const plan = yield* place.build();
    const d = plan ? yield* indexDungeon(plan) : null;
    plans.set(place.id, { d: d && Object.assign(d, { dim: place.dim, rev: 0 }), used: system.currentTick });
    const ready = [...plans].filter(([, p]) => p.d); if (ready.length > PLANS) plans.delete(ready.sort((a, b) => a[1].used - b[1].used)[0][0]);
  } catch (e) { warnOnce("dungeon-plan", e); plans.set(place.id, { d: null, used: system.currentTick }); }
  building = null;
}
// The ready plan of the place somebody is in or beside; the plan of one nearby is put to work.
function planHere(player) {
  const l = player.location, dim = player.dimension.id; let here = null;
  for (const place of places()) {
    if (place.dim !== dim) continue;
    const far = away(place.box, l); if (far > NEAR || spoilt(place.id)) continue;
    const have = plans.get(place.id);
    if (have) { have.used = system.currentTick; if (have.d && far <= 4) here = have.d; }
    else if (!building) { building = place.id; system.runJob(make(place)); }
  }
  return here;
}

// ---- what was changed since the place was made, for everybody: { place id: [dx, dy, dz, what ...] from the corner of its box, or 0 when it is no longer believed }
let marks, marksDirty = false, marksSaved = 0;
function allMarks() {
  if (marks) return marks;
  marks = new Map();
  try { for (const [id, list] of Object.entries(JSON.parse(world.getDynamicProperty(MARKS) ?? "{}"))) marks.set(id, list === 0 ? 0 : new Map(chunk(list).map(([x, y, z, w]) => [`${x},${y},${z}`, w]))); } catch (e) { warnOnce("dungeon-marks", e); }
  return marks;
}
const chunk = (list) => { const out = []; for (let i = 0; i < list.length; i += 4) out.push(list.slice(i, i + 4)); return out; };
const spoilt = (id) => allMarks().get(id) === 0;
function setMark(d, x, y, z, what) {
  const all = allMarks(); let of = all.get(d.id); if (of === 0) return;
  const key = `${x - d.box[0]},${y - d.box[1]},${z - d.box[2]}`; if ((of?.get(key) ?? 0) === what) return;
  if (!of) all.set(d.id, of = new Map());
  if (what) of.set(key, what); else of.delete(key);
  if (of.size > CHANGES) all.set(d.id, 0);
  d.rev++; marksDirty = true;
}
const markList = (d) => { const of = allMarks().get(d.id); return of ? [...of].map(([k, w]) => { const [x, y, z] = k.split(",").map(Number); return [x + d.box[0], y + d.box[1], z + d.box[2], w]; }) : []; };
function saveMarks(tick) {
  if (!marksDirty || tick - marksSaved < SAVE) return;
  marksDirty = false; marksSaved = tick;
  const live = new Set(places().map((p) => p.id)), out = {};
  for (const [id, of] of allMarks()) if (live.has(id)) out[id] = of === 0 ? 0 : [...of].flatMap(([k, w]) => [...k.split(",").map(Number), w]);
  try { world.setDynamicProperty(MARKS, JSON.stringify(out)); } catch (e) { warnOnce("dungeon-marks", e); }
}
const free = (type) => !type || /air$|water|lava|mushroom$|_plant$|vine|grass$|fern$|flower|moss_carpet|snow_layer/.test(type) || type.startsWith("qol:") || isPassThrough(type);
const typeOf = (dim, x, y, z) => { try { return dim.getBlock({ x, y, z })?.typeId; } catch { return undefined; } };

/** A block was taken away or set. Only what opens or closes a way counts. */
export function blockChanged(dim, at, type, placed) {
  if (free(type)) return;
  const x = Math.floor(at.x), y = Math.floor(at.y), z = Math.floor(at.z);
  for (const { d } of plans.values()) {
    if (!d || d.dim !== dim.id || away(d.box, at) > 2) continue;
    const mine = floorAt(d, x, y, z);
    if (mine !== null) {
      if (y === mine - 1) setMark(d, x, y, z, placed || !free(typeOf(dim, x, y - 1, z)) ? 0 : HOLE);
      else if (y <= mine + 1) setMark(d, x, mine, z, placed ? BLOCK : 0);
      continue;
    }
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const beside = floorAt(d, x + a, y, z + b); if (beside !== null && (y === beside || y === beside + 1)) { setMark(d, x, beside, z, placed ? 0 : HOLE); break; } }
  }
}
// The floor of this column if (x, y, z) is that floor's own block or in the room over it, else null.
function floorAt(d, x, y, z) {
  const near = d.columns.get(columnKey(x, z)) ?? []; let best = null;
  for (let i = 0; i < near.length; i += 2) if (y >= near[i] - 1 && y < near[i] + (d.patches[near[i + 1]].high ?? 4) && (best === null || near[i] > best)) best = near[i];
  return best;
}

// ---- what each player has walked: { place id: [minute of the last visit, how the plan was then, one bit for each patch] }
const SIX = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_";
const shapeOf = (d) => `${d.patches.length}.${d.patches.reduce((n, p) => n + p.cells.length / 3, 0)}`;
const pack = (known) => { let s = ""; for (let i = 0; i < known.length; i += 6) { let v = 0; for (let k = 0; k < 6; k++) if (known[i + k]) v |= 1 << k; s += SIX[v]; } return s; };
const unpack = (s, n) => Uint8Array.from({ length: n }, (_, i) => SIX.indexOf(s[i / 6 | 0] ?? "0") >> i % 6 & 1);
function memory(player) { try { const m = JSON.parse(player.getDynamicProperty(WALKED) ?? "{}"); return m && typeof m === "object" ? m : {}; } catch { return {}; } }
function recall(player, d) { const was = memory(player)[d.id]; return was && was[1] === shapeOf(d) ? unpack(was[2], d.patches.length) : new Uint8Array(d.patches.length); }
function remember(player, st, tick) {
  if (!st.unsaved || tick - st.saved < SAVE) return;
  st.unsaved = false; st.saved = tick;
  const m = memory(player); m[st.d.id] = [Math.floor(Date.now() / 60000), shapeOf(st.d), pack(st.known)];
  const kept = Object.entries(m).sort((a, b) => b[1][0] - a[1][0] || (a[0] === st.d.id ? -1 : 0)).slice(0, PLACES);
  try { player.setDynamicProperty(WALKED, JSON.stringify(Object.fromEntries(kept))); } catch (e) { warnOnce("dungeon-walked", e); }
}

// ---- where a player is, once a tick
const states = new Map();
const blankState = () => ({ d: null, on: false, door: false, patch: -1, storey: 0, want: 0, since: 0, off: 0, looked: -LOOK, known: null, rev: 0, saved: -SAVE, unsaved: false, checked: null, at: 0 });
export function dungeonForget(id) { states.delete(id); }
export const inDungeon = (id) => !!states.get(id)?.on;

/** { on: the dungeon map has this player, door: on the doorstep from outside, stale: something changed since the last picture } */
export function stepDungeon(player, tick) {
  let st = states.get(player.id); if (!st) states.set(player.id, st = blankState());
  const l = player.location;
  if (tick - st.looked >= LOOK || tick < st.looked) {
    st.looked = tick; saveMarks(tick);
    const d = planHere(player);
    if (d !== st.d) { if (st.on) mapForget(player.id); Object.assign(st, blankState(), { looked: tick, d, known: d && recall(player, d), checked: d && new Float64Array(d.patches.length).fill(-AGAIN) }); }
    if (st.d) remember(player, st, tick);
  }
  const { d } = st; if (!d) return st;
  const p = d.dim === player.dimension.id ? patchAt(d, l.x, l.y, l.z) : -1;
  if (p < 0) {
    st.door = false;
    if (st.on && (++st.off >= OUT || d.dim !== player.dimension.id || away(d.box, l) > 4)) { st.on = false; mapForget(player.id); }
    return st;
  }
  st.off = 0; st.patch = p;
  if (!st.known[p]) { st.known[p] = 1; st.unsaved = true; st.rev++; }
  const { storey, mouth } = d.patches[p];
  if (!st.on) { st.door = !!mouth; if (!mouth) { st.on = true; st.storey = st.want = storey; mapForget(player.id); } }
  else { st.door = false; if (storey !== st.want) { st.want = storey; st.since = tick; } if (st.want !== st.storey && tick - st.since >= DWELL) { st.storey = st.want; st.rev++; } }
  look(player.dimension, st, tick);
  return st;
}
// The floor one stands on is compared with the world, a few columns a tick: what flowed, fell or was cleared by no hand is found so.
function look(dim, st, tick) {
  const { d, patch: p } = st; if (tick - st.checked[p] < AGAIN) return;
  if (st.looking !== p) { st.looking = p; st.at = 0; }
  const c = d.patches[p].cells;
  for (let n = 0; n < CHECK && st.at < c.length; n++, st.at += 3) {
    const x = c[st.at], y = c[st.at + 1], z = c[st.at + 2], feet = typeOf(dim, x, y, z); if (feet === undefined) continue;
    setMark(d, x, y, z, free(feet) && free(typeOf(dim, x, y + 1, z)) ? 0 : BLOCK);
    setMark(d, x, y - 1, z, free(typeOf(dim, x, y - 1, z)) && free(typeOf(dim, x, y - 2, z)) ? HOLE : 0);
  }
  if (st.at >= c.length) { st.checked[p] = tick; st.looking = -1; }
}
const told = new Set();
function hint(player) {
  if (told.has(player.id)) return; told.add(player.id);
  try {
    if (player.getDynamicProperty(HINT)) return; player.setDynamicProperty(HINT, true);
    player.sendMessage(`§6Dungeon map: §fone storey at a time, and only where you have been. ${SMALL.up}§r§f goes up, ${SMALL.down}§r§f goes down, ${SMALL.up_out}§r§f and ${SMALL.out}§r§f lead to the way out you know. §7Full map: all storeys. All the signs: Map > Cave View Legend.`);
  } catch (e) { warnOnce("dungeon-hint", e); }
}

// ---- the picture
const FACE = (player) => Math.round(arrowIndex(player) / 2) % 8;
/** Does the picture on the screen need another? face: it carries the player's own arrow, so it turns with them. */
export function dungeonStale(player, face) { const st = states.get(player.id); return !!st?.d && (st.drawn !== st.d.rev * 65536 + st.rev || !!face && st.face !== FACE(player)); }

// The ways out over what is known, and how the place itself has changed: worked out again only when something did.
function routes(st) {
  const { d } = st, live = d.live?.() ?? null, key = `${st.rev}/${d.rev}/${live ? JSON.stringify(live) : ""}`;
  if (st.routes?.key === key) return st.routes;
  const list = markList(d), closed = new Map();
  for (const [x, y, z, what] of list) if (what === BLOCK) { const p = patchAt(d, x, y, z); if (p >= 0) closed.set(p, (closed.get(p) ?? 0) + 1); }
  const shut = [...closed].filter(([p, n]) => n >= Math.max(3, d.patches[p].cells.length / 36)).map(([p]) => p);
  const seen = (i) => st.known[i] === 1;
  return st.routes = { key, live, marks: list, seen, ways: waysOut(d, seen, [...shut, ...(live?.shut ?? [])], live?.air) };
}

/** kind: "storey" the small map, "sheet" the big one with every storey, "cut" from the side. */
export function renderDungeon(player, cfg, view, shape, others, needCount, kind) {
  const st = states.get(player.id), { d } = st, l = player.location, px = Math.floor(l.x), py = Math.floor(l.y), pz = Math.floor(l.z);
  const { cols, rows } = view, hc = (cols - 1) / 2, hr = (rows - 1) / 2, r = routes(st), turn = firstTurn(d, r.ways, st.patch), face = FACE(player);
  hint(player);
  st.drawn = d.rev * 65536 + st.rev; st.face = face;
  const quarter = Math.round(arrowIndex(player) / 4) % 4, key = [kind, cols, rows, shape, st.storey, r.key, turn?.patch, kind === "sheet" ? "" : `${px},${pz}`, py, kind === "cut" ? quarter : ""].join("|");
  let pic = st.pic;
  if (pic?.key !== key) {
    const look = { seen: r.seen, focus: py, turn, live: r.live, marks: r.marks };
    if (kind === "sheet") pic = paintSheet(d, { ...look, turns: allTurns(d, r.ways, st.patch) }, cols, rows, st.storey);
    else if (kind === "cut") { const [ux, uz] = [[-1, 0], [0, -1], [1, 0], [0, 1]][quarter]; pic = paintCut(d, r.seen, ux, uz, cols, rows, [px, py, pz]); }
    else {
      // No sign is cut by the rim, and none lies under the player's own arrow: there it steps aside.
      const whole = (rr, cc) => [-1, 1].every((a) => [-1, 1].every((b) => insideShape(cc + b - hc, rr + a - hr, hc, hr, shape)));
      const fits = (a, b) => whole(a - 1, b - 1) && (Math.abs(a - 1 - hr) > 3 || Math.abs(b - 1 - hc) > 3);
      const p = paintStorey(d, st.storey, { ...look, window: [px - hc, pz - hr, px + hc, pz + hr], fits }), reserved = [];
      const grid = p.rows.slice(1, rows + 1).map((row) => row.slice(1, cols + 1));
      const lie = (rr, cc) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (rr + a >= 0 && rr + a < rows && cc + b >= 0 && cc + b < cols) reserved.push((rr + a) * cols + cc + b); };
      for (const s of p.signs) lie(s.r - 1, s.c - 1);
      // The way out lies off the picture: its sign waits at the rim, on the side it lies.
      if (turn) {
        const on = d.patches[turn.patch].storey;   // for a moment on a slope not the storey that is shown
        const mine = signsOf(d, on, r.seen, turn, r.live).find((s) => (turn.to < 0 ? s.sign === "out" && s.patch === turn.patch : s.sign.endsWith("_out")));
        const drawn = mine && on === st.storey && p.signs.find((s) => s.sign === mine.sign && s.patch === mine.patch);
        const goal = mine ?? { sign: turn.to < 0 ? "out" : d.patches[turn.to].storey < on ? "up_out" : "down_out", x: d.centres[turn.patch][0], z: d.centres[turn.patch][1] };
        if (!drawn) {
          // Under one's feet the direction is that of the next piece of the way. Close by, it stands on the rock beside the player's arrow.
          let ax = goal.x - px, az = goal.z - pz; const next = d.centres[turn.to];
          if (Math.max(Math.abs(ax), Math.abs(az)) < 2 && next && (next[0] !== px || next[1] !== pz)) { ax = next[0] - px; az = next[1] - pz; }
          const long = Math.max(Math.abs(ax), Math.abs(az)), k = long === 0 ? 0 : long < 4 ? 4 / long : 1;
          const [dx, dz] = clampToShape(ax * k, long ? az * k : -4, hc, hr, shape, 2.4), rr = Math.round(hr + dz), cc = Math.round(hc + dx);
          stamp(grid, rr, cc, signTiles(goal.sign)); lie(rr, cc);
        }
      }
      pic = { rows: maskShape(grid, shape), reserved, steps: p.steps };
    }
    st.pic = Object.assign(pic, { key });
  }
  const grid = overlay(pic.rows, []), style = cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1);
  const mobs = kind !== "cut" && (style > 0 || needCount) ? radarMobs(player, Math.max(Math.max(hc, hr) * 1.45, 64), others ?? otherPlayersInDim(player)) : null;
  // Who stands where the player has not been, or on a storey that is not shown, is not shown either.
  const spot = (e) => { const at = e.location, q = patchAt(d, at.x, at.y, at.z); if (q < 0 || !r.seen(q)) return null; const s = d.patches[q].storey; if (kind === "sheet") { const c = pic.at(s, Math.floor(at.x), Math.floor(at.z)); return c && [c[1], c[0]]; } return s === st.storey || pic.steps?.has(q) ? [Math.floor(at.x) - px + hc, Math.floor(at.z) - pz + hr] : null; };
  if (kind === "storey") stampPlayer(grid, hc, player, cfg.mapPointer ?? 2, hr, shape);
  if (mobs && style > 0) drawMobIcons(grid, mobs, spot, { style, use2x2: kind === "storey" && cols >= 45, shape, edgeTrack: kind === "storey" && cfg.mapEdgeTrack !== false, pointer: kind === "storey" ? cfg.mapPointer ?? 2 : 0, reserved: pic.reserved });
  const mine = kind === "sheet" ? pic.at(st.storey, px, pz) : kind === "cut" ? pic.me : null;
  if (mine) stamp(grid, mine[0], mine[1], kind === "cut" ? BODY : faceTiles(face * 2), setCell);
  maskShape(grid, shape);
  const up = turn && turn.to >= 0 ? Math.sign(st.storey - d.patches[turn.to].storey) : 0;
  return {
    gridText: gridToText(grid), hostiles: needCount && mobs ? countHostiles(mobs) : 0, projection: "Dungeon",
    modeLabel: `§6${d.title} §fStorey ${st.storey + 1}/${d.storeys}`,
    note: turn ? `§aWay out${up > 0 ? " ▲" : up < 0 ? " ▼" : ""} §f${turn.steps} steps` : "§7Way out: none known",
  };
}

export function initDungeons() {
  const on = (event, placed, type) => { try { world.afterEvents[event]?.subscribe((e) => { try { blockChanged(e.dimension ?? e.block.dimension, e.block.location ?? e.block, type(e), placed); } catch (err) { warnOnce("dungeon-change", err); } }); } catch (e) { warnOnce("dungeon-events", e); } };
  on("playerBreakBlock", false, (e) => e.brokenBlockPermutation.type.id);
  on("playerPlaceBlock", true, (e) => e.block.typeId);
  on("blockExplode", false, (e) => e.explodedBlockPermutation.type.id);
}
