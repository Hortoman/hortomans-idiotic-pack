// Builds, tends and enters the islands of zoo_isles.js that have a dimension of their own (the main island: zoo.js). An island is built on the first visit, piece by piece, the piece somebody waits for first; he stays where he is until he can stand there.
// Built anew when its list of blocks has changed. What a player put on it himself is cleared then, as on the main island. Nobody there: nothing of it is held in memory.
// Its light (zoo_lamps.js) is a list apart, laid over what stands, on Nature too: when that list changes nothing is cleared, a world that exists gets the lamps piece by piece while somebody is there.
import { world, system } from "@minecraft/server";
import { ISLES, TESTS, isle, isleOf, isZoo } from "./zoo_isles.js";
import { FLOOR } from "./zoo_land.js";
import { addArea, BUILT_KEY, clip, commands, dropArea, forgetStones, HOME_KEY, misplaced, stock, tend, tiles, tripHold, whenLoaded, zooStands, ZOO_ID, isEntering, zooEnter, zooVisit } from "./zoo.js";
import { lampsOf } from "./zoo_lamps.js";
import { timed } from "./ruler.js";
import { showShelf } from "./forms.js";
import { warnOnce } from "./util.js";

const TILE = 64, OWN = ISLES.filter((i) => i.ops), AREA = "qolisle", BACK = "qol:isle_back", HIGH = FLOOR + 40, PATIENCE = 2400;
const key = (i, what) => `qol:isle_${i.key}_${what}`, say = (p, t) => { try { p.sendMessage(t); } catch {} }, bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const get = (k) => { try { return JSON.parse(world.getDynamicProperty(k)); } catch { return undefined; } }, put = (k, v) => world.setDynamicProperty(k, v === undefined ? undefined : JSON.stringify(v));
export const dimensionOf = (i) => { try { return world.getDimension(i.dim); } catch { return undefined; } };
const made = new Map();                                       // worked out once: { ops, sign, land }
const hashed = (ops) => { const text = JSON.stringify(ops); let h = 0; for (let n = 0; n < text.length; n++) h = (Math.imul(h, 31) + text.charCodeAt(n)) | 0; return String(h); };
function plan(i) {
  if (!made.has(i.key)) { const ops = i.ops(); made.set(i.key, { ops, land: i.land(), sign: hashed(ops) }); }
  return made.get(i.key);
}
/** What an island of today is known by: kept in the world once it is built. */
export const signOf = (i) => plan(i).sign;
const pending = (i) => get(key(i, "pending")) ?? [];
export const isBuilt = (i) => get(key(i, "built")) === plan(i).sign;
/** Every piece of it stands. */
export const isReady = (i) => isBuilt(i) && !pending(i).length;
const has = ([x, z], at) => at.x >= x && at.x < x + TILE && at.z >= z && at.z < z + TILE;
const stands = (i, at) => isBuilt(i) && !pending(i).some((t) => has(t, at));

// its lamps: { ops, sign, all: the pieces that have any }
const lit = new Map(), same = (a) => (b) => `${a}` === `${b}`;
function lamps(i) { if (!lit.has(i.key)) { const ops = lampsOf(i.key); lit.set(i.key, { ops, sign: hashed(ops), all: tiles(ops.map(([x0, , z0, x1, , z1]) => ({ x0, x1, z0, z1 }))) }); } return lit.get(i.key); }
/** The pieces that wait for their lamps. */
export const unlit = (i) => { const has = get(key(i, "light")), l = lamps(i); return has?.sign === l.sign ? has.left : l.all; };
const nowLit = (i, tile) => put(key(i, "light"), { sign: lamps(i).sign, left: unlit(i).filter((t) => !same(tile)(t)) });
const ground = (i, tile) => (i.ops ? isBuilt(i) && !pending(i).some(same(tile)) : zooStands(tile));
const occupiedOnly = (e) => /no blocks were filled|0 blocks filled/i.test(String(e?.message ?? e));
const layer = (dim, tile) => (op) => {
  const part = clip(op, tile); if (!part) return 0;
  let ok = true;
  for (const c of commands(part)) try { dim.runCommand(c); } catch (e) { if (!occupiedOnly(e)) { ok = false; warnOnce("isle-fill", e); } }
  return ok ? 1 : -1;
};
/** One piece of an island gets its lamps. Nothing is cleared, nobody is moved. Failed fills leave the tile unlit so it retries; legitimately occupied cells (keep/replace with 0 changes) still complete. */
function light(i, near) {
  if (work) return; const tile = unlit(i).filter((t) => ground(i, t)).sort(nearer(near))[0], dim = tile && dimensionOf(i); if (!dim) return;
  onPiece(i, dim, tile, function* () {
    const run = layer(dim, tile); let ok = true;
    for (const op of lamps(i).ops) { const r = run(op); if (r) { if (r < 0) ok = false; yield; } }
    if (ok && ground(i, tile)) nowLit(i, tile);
  });
}

/** Sets every piece to be built: the land of today and whatever an older one covered. */
function start(i) {
  forgetStones(i.dim); const p = plan(i), old = get(key(i, "land")) ?? [], all = tiles([...p.land, ...old]);
  put(key(i, "clear"), old);                                          // the first time there is nothing to clear
  put(key(i, "land"), [...p.land, ...old]); put(key(i, "pending"), all); put(key(i, "built"), p.sign); put(key(i, "light"), undefined);
}
let work = null;                                              // { i, tile }: one piece at a time, over all islands
const far = ([x, z], near) => Math.hypot(Math.max(x - near.x, 0, near.x - x - TILE), Math.max(z - near.z, 0, near.z - z - TILE)), nearer = (near) => (a, b) => far(a, near) - far(b, near);
/** Loads a piece, does the job there and lets go of it. */
function onPiece(i, dim, tile, doing) {
  const [x, z] = tile, job = (work = { i, tile }), end = () => { dropArea(dim, AREA); if (work === job) work = null; };
  addArea(dim, x, z, x + TILE - 1, z + TILE - 1, AREA, "isle-ta");
  whenLoaded(dim, [[x, z], [x + TILE - 1, z], [x, z + TILE - 1], [x + TILE - 1, z + TILE - 1], [x + (TILE >> 1), z + (TILE >> 1)]], () => { system.runJob((function* () { try { yield* doing(); } catch (e) { warnOnce("isle-build", e); } end(); })()); },
    () => { warnOnce("isle-load", `${i.key} ${tile} did not load`); end(); }, { maxTries: 60 });
}
function build(i, near) {
  const dim = dimensionOf(i), left = pending(i); if (!dim || !left.length || work) return;
  const tile = left.sort(nearer(near))[0], p = plan(i);
  onPiece(i, dim, tile, function* () {
    for (const e of dim.getEntities({})) if (has(tile, e.location) && e.getTags().some((t) => t.startsWith("qolzoo_"))) e.remove();
    const run = layer(dim, tile), [floor, ...rest] = p.ops, old = get(key(i, "clear")) ?? [];
    for (const r of old) run([r.x0, FLOOR, r.z0, r.x1, FLOOR, r.z1, "air"]);
    run(floor); yield;                                    // whoever stands there falls no deeper than a step
    for (const r of old) { if (run([r.x0, 0, r.z0, r.x1, FLOOR - 1, r.z1, "air"])) yield; if (run([r.x0, FLOOR + 1, r.z0, r.x1, HIGH, r.z1, "air"])) yield; }
    let litOk = true;
    for (const op of rest) if (run(op)) yield;
    for (const op of lamps(i).ops) { const r = run(op); if (r) { if (r < 0) litOk = false; yield; } }
    if (litOk) nowLit(i, tile);
    put(key(i, "pending"), pending(i).filter((t) => !same(tile)(t)));
    if (!pending(i).length) { put(key(i, "land"), p.land); put(key(i, "clear"), undefined); }
  });
}

// ---- going there, and back
const going = new Map();                                      // player id -> { player, i, to, look, done, until, letGo }
const here = (p) => { const l = p.location, r = p.getRotation?.() ?? { x: 0, y: 0 }; return { d: p.dimension.id, x: l.x, y: l.y, z: l.z, rx: r.x, ry: r.y }; };
/** Before he leaves for another island: his place outside (once, for Leave the Zoo) and the place he stands at now (for Back to Where You Were). */
function remember(p) {
  const at = here(p);
  if (!isZoo(at.d)) p.setDynamicProperty(HOME_KEY, JSON.stringify(at));
  p.setDynamicProperty(BACK, JSON.stringify(at));
}
/** Where Back leads from here, or nothing: only from one island to another. Who came from outside goes home by Leave the Zoo. */
export function backOf(p) { try { const b = JSON.parse(p.getDynamicProperty(BACK)); return b && isZoo(b.d) && p.dimension.id !== b.d && isleOf(p.dimension.id)?.ops ? b : undefined; } catch { return undefined; } }
export const facing = (from, look) => { const dx = look.x - from.x, dz = look.z - from.z; return { x: (-Math.atan2(look.y - from.y - 1.62, Math.hypot(dx, dz)) * 180) / Math.PI, y: (Math.atan2(-dx, dz) * 180) / Math.PI }; };
/** To a place of an island with a dimension of its own, from anywhere. goal: { to, look, title }. done(why): undefined when he stands there, else "busy" or "lost". false: it cannot be. */
export function isleEnter(player, i, goal = {}, done = () => {}) {
  const dim = dimensionOf(i);
  if (!dim) { say(player, `§cThe island ${i.title} is not in this world yet. §7Close the world and open it once more; it needs Minecraft 26.50 or newer.`); return false; }
  if (going.has(player.id)) { done("busy"); return false; }
  const to = goal.to ?? i.arrive, look = goal.look ?? (goal.to ? undefined : i.look), fresh = !isBuilt(i);
  if (fresh) start(i);
  if (!stands(i, to)) say(player, `§bBuilding ${i.title}... §7You stay where you are until you can stand there.`);
  const g = { player, i, to, look, done, until: system.currentTick + PATIENCE }; hold(dim, g); going.set(player.id, g);
  return true;
}
/** Before the first step onto an island that lies apart (ask in zoo_isles.js): says where it goes and how one comes back. Whoever is there already is not asked. */
export function askFirst(p, i, goal, go, back) {
  if (!i.ask || p.dimension.id === i.dim) return go();
  const first = isBuilt(i) ? "" : "\n§eThis is the first visit: it is built first, which takes a minute or two. You stay here until you can stand there.";
  showShelf(p, `Go to ${i.title}?`, `§f${goal.title ?? i.title}§r\n§7${i.ask}\nYour way back: §f${isZoo(p.dimension.id) ? "Zoo Map > Back to Where You Were" : "Leave Zoo, in the wheel or the menu"}§7.${first}`, [[`§a§lGo There`, goal.icon ?? i.icon, go]], back, (e) => warnOnce("isle-ask", e));
  return true;
}
export const askTests = (p, goal, go, back) => askFirst(p, TESTS, goal, go, back);
/** Builds an island anew, from its menu. */
export function isleRebuild(player) { const i = isleOf(player.dimension.id); if (!i?.ops) return false; if (work) return say(player, "§7It is being built already."), true; start(i); say(player, `§bBuilding ${i.title} anew. §7Blocks you put on it are cleared.`); return true; }
/** Every island is built as new when somebody next comes there. */
export function allAnew() { for (const i of OWN) put(key(i, "built"), undefined); world.setDynamicProperty(BUILT_KEY, undefined); }
const loaded = (dim, at) => { try { return !!dim.getBlock({ x: Math.floor(at.x), y: FLOOR, z: Math.floor(at.z) }); } catch { return false; } };
const hold = (dim, g) => { if (!g.letGo && !loaded(dim, g.to)) { const x = Math.floor(g.to.x), z = Math.floor(g.to.z); g.letGo = tripHold(dim, x - 8, z - 8, x + 8, z + 8); } };   // none free: he waits his turn
function arrive() {
  for (const [id, g] of going) {
    const p = g.player, end = (why) => { isleForget(id); g.done(why); };
    try {
      if (!p.isValid) { end("lost"); continue; }
      const dim = dimensionOf(g.i);
      if (!stands(g.i, g.to) || !loaded(dim, g.to)) { if (system.currentTick > g.until) { say(p, `§c${g.i.title} could not be loaded. §7Try again in a moment.`); end("lost"); } else hold(dim, g); continue; }
      if (p.dimension.id !== g.i.dim) remember(p);
      wants.add(g.i.key); p.teleport(g.to, { dimension: dim, ...(g.look ? { rotation: facing(g.to, g.look) } : {}) }); end();
    } catch (e) { warnOnce("isle-go", e); end("lost"); }
  }
}
/** To the main island from another one: in by its own door, then on to the place. */
function toMain(p, goal, done) {
  if (!zooEnter(p, "hall")) return done("busy");
  const wait = () => system.runTimeout(() => { if (!p.isValid) return done("lost"); if (isEntering(p.id)) return wait(); if (p.dimension.id !== ZOO_ID) return done("lost"); if (goal?.to) zooVisit(p, goal, done); else done(); }, 20);
  wait();
}
/** To a goal of any island: goal.isle says which, without it the main one. */
export function travel(p, goal, done) {
  const i = isle(goal.isle ?? "zoo");
  if (i.ops) { isleEnter(p, i, goal, done); return; }
  if (p.dimension.id === ZOO_ID) zooVisit(p, goal, done); else toMain(p, goal, done);
}
/** Back to where he was before he came to this island. */
export function goBack(p, done = () => {}) {
  const b = backOf(p); if (!b) return false;
  const a = ((b.ry ?? 0) * Math.PI) / 180, look = { x: b.x - Math.sin(a) * 5, y: b.y + 1.62, z: b.z + Math.cos(a) * 5 };
  travel(p, { isle: isleOf(b.d).key, title: "", to: { x: b.x, y: b.y, z: b.z }, look }, done);
  return true;
}
export const isGoing = (id) => going.has(id);
export function isleForget(id) { going.get(id)?.letGo?.(); going.delete(id); }

// ---- nobody is left in the air, in a wall, or falling for ever beside an island
const sound = new Map();                                      // player id -> the island of today on which he was found to stand well
/** He came back to ground that is another one now: into the arrival, unless he stands well where he is. */
function settle(i, p) {
  const l = p.location, mark = i.key + plan(i).sign, home = () => p.teleport(i.arrive, { dimension: p.dimension, rotation: facing(i.arrive, i.look) });
  if (l.y < (i.low ?? FLOOR - 24)) { if (stands(i, i.arrive)) home(); return; }
  if (sound.get(p.id) === mark || !stands(i, l) || !stands(i, i.arrive) || !loaded(p.dimension, l)) return;
  sound.set(p.id, mark); if (misplaced(p)) home();
}
// ---- its figures and its supply chests
const wants = new Set();                                      // islands whose chests are to be filled: somebody has come
function keep(i, inside) {
  const dim = dimensionOf(i), p = i.plan(); tend(dim, p, inside.map((q) => q.location), (e) => stands(i, e.spot));
  if (i.chests && wants.has(i.key) && i.chests.every((c) => stands(i, c) && loaded(dim, c))) { wants.delete(i.key); stock(dim, i.chests); }
}
let beat = 0;
export function isleTick() {
  beat++;
  for (const id of sound.keys()) if (!world.getAllPlayers().some((p) => p.id === id && isleOf(p.dimension.id)?.ops)) sound.delete(id);
  for (const i of OWN) {
    const inside = world.getAllPlayers().filter((p) => { try { return p.dimension.id === i.dim; } catch { return false; } }), waits = [...going.values()].filter((g) => g.i === i);
    if (!inside.length && !waits.length) continue;
    if (!isBuilt(i)) start(i);                                // he was there when a new version came: under his feet the floor is only swapped
    for (const p of inside) try { settle(i, p); } catch (e) { warnOnce("isle-settle", e); }
    if (i.plan && inside.length && beat % 4 === 0) try { keep(i, inside); } catch (e) { warnOnce("isle-keep", e); }
    const left = pending(i); if (!left.length) continue;
    const all = tiles(plan(i).land).length, near = waits[0]?.to ?? inside[0].location;
    for (const p of [...inside, ...waits.map((g) => g.player)]) bar(p, `§b${i.title} §7building ${Math.max(0, all - left.length) + 1}/${all}`);
    build(i, near);
  }
  if (!work) for (const i of ISLES) { const at = world.getAllPlayers().find((p) => p.dimension.id === i.dim)?.location; if (at && unlit(i).length) light(i, at); }
  arrive();
}
export function initIsles() { system.runInterval(timed("zoo_isle", () => { try { isleTick(); } catch (e) { warnOnce("isle", e); } }), 10); }
