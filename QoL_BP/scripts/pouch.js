// FOR CLAUDE: read ../docs/KANGAROO.md first. THE KANGAROO'S POUCH (2.20.0). Owner 2026-12-24: "make very sure each kangaroo takes to a single room and that chorus fruits and other
// features cant make the player go from room to room ... drops everything stored inside of it and that the room associated with it is cleared. One room per kangaroo regardless of player,
// however many players can enter one single kangaroo." No riding (a player cannot be shown as a head only). NOT TESTED IN GAME.
// - ONE dimension `qol:pouch` (dimensions cannot be made while playing); room n sits at x = n * SPACING. Numbers are never reused.
// - World properties: qol:pouch_next, qol:pouch_room_<n> {k: kangaroo id, built, last: {d,x,y,z}, dead?: {d,x,y,z}}, qol:pouch_dead [n]. Entity: qol:room. Player: qol:pouch_in.
// - Containment: whoever is in the pouch dimension and not inside HIS OWN room is put back (or out, if he has none). Chorus fruit / ender pearls are refused there as well.
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const POUCH = "qol:pouch";
export const ROO = "qol:kangaroo";
export const WALL = "qol:pouch_wall";
export const EXIT = "qol:pouch_exit";
export const SPACING = 512;
export const BASE = 64;
const IN = "qol:pouch_in", ROOM = "qol:room";

export const originOf = (n) => ({ x: n * SPACING, y: BASE, z: 0 });                       // corner of the 5x5x5 shell
export const exitOf = (n) => { const o = originOf(n); return { x: o.x + 2, y: o.y + 1, z: o.z }; };
export const insideRoom = (n, l) => { const o = originOf(n), a = Math.floor(l.x) - o.x, b = Math.floor(l.y + 0.01) - o.y, c = Math.floor(l.z) - o.z; return a >= 1 && a <= 3 && b >= 1 && b <= 3 && c >= 1 && c <= 3; };

const readJson = (k) => { try { const s = world.getDynamicProperty(k); return s ? JSON.parse(s) : undefined; } catch { return undefined; } };
export const getRoom = (n) => (n ? readJson("qol:pouch_room_" + n) : undefined);
const setRoom = (n, r) => world.setDynamicProperty("qol:pouch_room_" + n, r === undefined ? undefined : JSON.stringify(r));
const deadList = () => readJson("qol:pouch_dead") ?? [];
const setDeadList = (l) => world.setDynamicProperty("qol:pouch_dead", JSON.stringify(l));
const last = () => Number(world.getDynamicProperty("qol:pouch_next") ?? 0);
const spotOf = (e) => ({ d: e.dimension.id, x: e.location.x, y: e.location.y, z: e.location.z });
const say = (p, m) => { try { p.sendMessage(m); } catch {} };
const prop = (o, k) => { try { return o.getDynamicProperty(k); } catch { return undefined; } };

/** The ONE room of this kangaroo, made on first use. A copied kangaroo (same stored number, other id) gets its own. */
export function roomFor(roo) {
  let n = prop(roo, ROOM); const r = getRoom(n);
  if (r && r.k === roo.id && !r.dead) return n;
  n = last() + 1;
  world.setDynamicProperty("qol:pouch_next", n);
  setRoom(n, { k: roo.id, built: false, last: spotOf(roo) });
  roo.setDynamicProperty(ROOM, n);
  return n;
}

// ---- the shell
function cells(n, fn) {
  const o = originOf(n), e = exitOf(n);
  for (let a = 0; a < 5; a++) for (let b = 0; b < 5; b++) for (let c = 0; c < 5; c++) {
    const at = { x: o.x + a, y: o.y + b, z: o.z + c }, shell = a % 4 === 0 || b % 4 === 0 || c % 4 === 0;
    fn(at, !shell ? undefined : at.x === e.x && at.y === e.y && at.z === e.z ? EXIT : WALL);
  }
}
/** Puts any missing wall back (pistons, a creative player). */
export function repair(dim, n) { cells(n, (at, id) => { if (!id) return; const b = dim.getBlock(at); if (b && b.typeId !== id) b.setType(id); }); }

// a free standing place in the room (feet and head in air), the one by the opening first
export function freeSpot(dim, n) {
  const o = originOf(n);
  for (const dz of [1, 2, 3]) for (const dx of [2, 1, 3]) {
    const at = { x: o.x + dx, y: o.y + 1, z: o.z + dz };
    if (dim.getBlock(at)?.typeId === "minecraft:air" && dim.getBlock({ x: at.x, y: at.y + 1, z: at.z })?.typeId === "minecraft:air") return { x: at.x + 0.5, y: at.y, z: at.z + 0.5 };
  }
  return undefined;
}

// ---- going in and out
const pending = new Set();   // player ids waiting for their room to load
const lastTap = new Map();
function send(player, spot) {
  let x = spot?.x, y = spot?.y, z = spot?.z, d = spot?.d;
  if (x === undefined) { const s = world.getDefaultSpawnLocation(); d = "minecraft:overworld"; x = s.x + 0.5; y = s.y; z = s.z + 0.5; }
  if (y > 320 || y < -60) { y = 120; try { player.addEffect("slow_falling", 600, { showParticles: false }); } catch {} }   // the world spawn has no height
  try { player.teleport({ x, y, z }, { dimension: world.getDimension(d) }); return true; } catch (e) { warnOnce("pouch-out", e); return false; }
}
function putOut(player, spot) { pending.delete(player.id); if (send(player, spot)) player.setDynamicProperty(IN, undefined); }

export function enter(player, roo) {
  if (player.dimension.id === POUCH) return false;
  if (!roo.getComponent("minecraft:is_tamed")) { say(player, "§7It will not have you in there. §8Tame it with a carrot first."); return false; }
  const n = roomFor(roo), r = getRoom(n);
  r.last = spotOf(roo); setRoom(n, r);
  player.setDynamicProperty(IN, n); pending.add(player.id);
  const o = originOf(n);
  try { player.teleport({ x: o.x + 2.5, y: o.y + 1, z: o.z + 1.5 }, { dimension: world.getDimension(POUCH), rotation: { x: 0, y: 180 } }); } catch (e) { warnOnce("pouch-in", e); pending.delete(player.id); player.setDynamicProperty(IN, undefined); return false; }
  say(player, "§6§oYou climb into the pouch. §r§7Tap the opening to get out.");
  return true;
}
export function leave(player) {
  const r = getRoom(prop(player, IN));
  let roo; try { roo = r && world.getEntity(r.k); } catch {}
  putOut(player, roo && roo.isValid !== false ? spotOf(roo) : r?.last);
}

/** One player who is in the pouch dimension: hold him while his room loads, build it, keep him in it. */
export function keep(player) {
  const n = prop(player, IN), r = getRoom(n);
  if (!r || r.dead) { putOut(player, r?.dead ?? r?.last); return; }
  const dim = player.dimension, o = originOf(n);
  const loaded = () => { try { return !!dim.getBlock(o) && !!dim.getBlock({ x: o.x + 4, y: o.y, z: o.z + 4 }); } catch { return false; } };
  const hold = () => { try { player.teleport({ x: o.x + 2.5, y: o.y + 1, z: o.z + 1.5 }); } catch {} };
  if (!r.built || pending.has(player.id)) {
    if (!loaded()) { pending.add(player.id); hold(); return; }
    if (!r.built) { try { repair(dim, n); r.built = true; setRoom(n, r); } catch (e) { warnOnce("pouch-build", e); hold(); return; } }
    const spot = freeSpot(dim, n);
    pending.delete(player.id);
    if (!spot) { say(player, "§7The pouch is packed full. There is no room to stand."); putOut(player, r.last); return; }
    try { player.teleport(spot); } catch {}
    return;
  }
  if (!insideRoom(n, player.location)) { const spot = freeSpot(dim, n) ?? { x: o.x + 2.5, y: o.y + 1, z: o.z + 1.5 }; try { player.teleport(spot); } catch {} }
}

// ---- death: everything comes out, the room goes
const HALF = (b) => { try { return b.permutation.getState("head_piece_bit") === false || b.permutation.getState("upper_block_bit") === true; } catch { return false; } };
const ITEM_OF = { "minecraft:lit_furnace": "minecraft:furnace", "minecraft:lit_blast_furnace": "minecraft:blast_furnace", "minecraft:lit_smoker": "minecraft:smoker", "minecraft:redstone_wire": "minecraft:redstone",
  "minecraft:unlit_redstone_torch": "minecraft:redstone_torch", "minecraft:powered_repeater": "minecraft:repeater", "minecraft:unpowered_repeater": "minecraft:repeater", "minecraft:powered_comparator": "minecraft:comparator",
  "minecraft:unpowered_comparator": "minecraft:comparator", "minecraft:standing_sign": "minecraft:oak_sign", "minecraft:wall_sign": "minecraft:oak_sign", "minecraft:standing_banner": "minecraft:banner", "minecraft:wall_banner": "minecraft:banner" };
const NO_ITEM = /^minecraft:(air|water|flowing_water|lava|flowing_lava|fire|soul_fire)$/;
export function itemOf(block) {
  if (NO_ITEM.test(block.typeId) || HALF(block)) return undefined;
  try { const s = block.getItemStack?.(1); if (s) return s; } catch {}
  try { return new ItemStack(ITEM_OF[block.typeId] ?? block.typeId, 1); } catch { return undefined; }
}
/** Drops the contents of every container and then every block of room n at `at` in `out`. Each slot and block is cleared as it is dropped, so nothing comes out twice. */
export function empty(dim, n, out, at) {
  cells(n, (p, shellId) => {
    if (shellId) return;
    const b = dim.getBlock(p); if (!b || b.typeId === "minecraft:air") return;
    try {
      const box = b.getComponent("minecraft:inventory")?.container;
      if (box) for (let i = 0; i < box.size; i++) { const it = box.getItem(i); if (it) { out.spawnItem(it, at); box.setItem(i, undefined); } }
    } catch (e) { warnOnce("pouch-box", e); return; }   // could not read it: keep the block (and the room) rather than lose what is in it
    const item = itemOf(b);
    try { if (item) out.spawnItem(item, at); b.setType("minecraft:air"); } catch (e) { warnOnce("pouch-drop", e); }
  });
}
// dropped items, armour stands, minecarts ... anything loose in the room goes to the same spot
export function sweep(dim, n, out, at) {
  const o = originOf(n);
  for (const e of dim.getEntities({ location: o, volume: { x: 5, y: 5, z: 5 } })) if (e.typeId !== "minecraft:player") { try { e.teleport(at, { dimension: out }); } catch (err) { warnOnce("pouch-sweep", err); } }
}
export function died(roo) {
  for (let n = last(); n >= 1; n--) {
    const r = getRoom(n); if (!r || r.k !== roo.id || r.dead) continue;
    let spot; try { spot = spotOf(roo); } catch {}
    r.dead = spot && spot.y > -60 && spot.d !== POUCH ? spot : r.last;
    setRoom(n, r); setDeadList([...deadList(), n]);
    for (const p of world.getAllPlayers()) if (p.dimension.id === POUCH && prop(p, IN) === n) { say(p, "§c§lThe pouch heaves. §r§7Your kangaroo is dead."); putOut(p, r.dead); }
    return n;
  }
  return 0;
}
const emptied = new Map();   // room number -> tick its contents were dropped
/** Works off one dead kangaroo's room at a time. Waits (with a ticking area) until both the room and the spot are loaded. */
export function emptyTick(tick) {
  const list = deadList(); if (!list.length) return;
  const n = list[0], r = getRoom(n), done = () => { setRoom(n, undefined); setDeadList(deadList().filter((x) => x !== n)); emptied.delete(n); };
  if (!r) { done(); return; }
  if (!r.built) { done(); return; }
  const dim = world.getDimension(POUCH), o = originOf(n), out = world.getDimension(r.dead.d), at = { x: r.dead.x, y: r.dead.y + 0.3, z: r.dead.z };
  const cmd = (d, c) => { try { d.runCommand(c); } catch {} };
  const isLoaded = (d, p) => { try { return !!d.getBlock({ x: Math.floor(p.x), y: Math.floor(p.y), z: Math.floor(p.z) }); } catch { return false; } };
  if (!isLoaded(dim, o) || !isLoaded(dim, { x: o.x + 4, y: o.y, z: o.z + 4 })) { cmd(dim, `tickingarea add ${o.x} 0 ${o.z} ${o.x + 4} 0 ${o.z + 4} qolpouch`); return; }
  if (!isLoaded(out, at)) { cmd(out, `tickingarea add circle ${Math.floor(at.x)} ${Math.floor(at.y)} ${Math.floor(at.z)} 1 qolpouchdrop`); return; }
  if (!emptied.has(n)) { empty(dim, n, out, at); sweep(dim, n, out, at); emptied.set(n, tick); return; }
  if (tick - emptied.get(n) < 20) return;
  sweep(dim, n, out, at);
  let left = false; cells(n, (p, shellId) => { if (!shellId && dim.getBlock(p)?.typeId !== "minecraft:air") left = true; });
  if (left) { empty(dim, n, out, at); emptied.set(n, tick); return; }   // something is still in there: again, the walls stay until it is out
  cells(n, (p, shellId) => { if (shellId) { try { dim.getBlock(p)?.setType("minecraft:air"); } catch {} } });
  done(); cmd(dim, "tickingarea remove qolpouch"); cmd(out, "tickingarea remove qolpouchdrop");
}

export function pouchTick(tick) {
  if (tick % 2 === 0) for (const p of world.getAllPlayers()) if (p.dimension.id === POUCH) keep(p);
  if (tick % 10 === 0) emptyTick(tick);
  if (tick % 40 !== 0) return;
  const seen = new Set(), dims = new Map();
  for (const p of world.getAllPlayers()) {
    dims.set(p.dimension.id, p.dimension);
    const n = p.dimension.id === POUCH ? prop(p, IN) : 0;
    if (n && !seen.has(n) && getRoom(n)?.built && !pending.has(p.id)) { seen.add(n); try { repair(p.dimension, n); } catch (e) { warnOnce("pouch-repair", e); } }
  }
  for (const [id, dim] of dims) if (id !== POUCH) for (const e of dim.getEntities({ type: ROO })) {   // where each walking home is right now, for the way out
    const n = prop(e, ROOM), r = getRoom(n); if (r && r.k === e.id && !r.dead) { r.last = spotOf(e); setRoom(n, r); }
  }
}
export function pouchForget(id) { pending.delete(id); lastTap.delete(id); }

const NOT_IN_POUCH = /(_spawn_egg|:frame|:glow_frame)$/;
const tooSoon = (p) => { const t = system.currentTick; if (t - (lastTap.get(p.id) ?? -20) < 10) return true; lastTap.set(p.id, t); return false; };
export function initPouch() {
  world.beforeEvents.playerInteractWithEntity.subscribe((e) => {   // crouch + tap: in. A plain tap still makes it sit.
    try {
      const p = e.player, t = e.target;
      if (t.typeId !== ROO || !p.isSneaking || !t.getComponent("minecraft:is_tamed")) return;
      e.cancel = true;
      if (!tooSoon(p)) system.run(() => { try { enter(p, t); } catch (err) { warnOnce("pouch-enter", err); } });
    } catch (err) { warnOnce("pouch-tap", err); }
  });
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      const p = e.player; if (p.dimension.id !== POUCH) return;
      if (e.block.typeId === EXIT) { e.cancel = true; if (!tooSoon(p)) system.run(() => { try { leave(p); } catch (err) { warnOnce("pouch-leave", err); } }); return; }
      if (e.itemStack && NOT_IN_POUCH.test(e.itemStack.typeId)) { e.cancel = true; system.run(() => say(p, "§7Not in the pouch.")); }
    } catch (err) { warnOnce("pouch-block", err); }
  });
  world.beforeEvents.itemUse.subscribe((e) => {
    try { if (e.source.dimension.id === POUCH && /:(chorus_fruit|ender_pearl)$/.test(e.itemStack?.typeId ?? "")) { e.cancel = true; system.run(() => say(e.source, "§7That would take you nowhere good. Not in the pouch.")); } } catch (err) { warnOnce("pouch-use", err); }
  });
  world.afterEvents.entityDie.subscribe((e) => { try { if (e.deadEntity.typeId === ROO) died(e.deadEntity); } catch (err) { warnOnce("pouch-death", err); } });
  world.afterEvents.playerSpawn.subscribe((e) => {   // woke up in a bed inside a pouch: that pouch is now his
    try { const p = e.player; if (p.dimension.id !== POUCH) return; const n = Math.round(p.location.x / SPACING); const r = getRoom(n); if (r && !r.dead && insideRoom(n, p.location)) p.setDynamicProperty(IN, n); } catch (err) { warnOnce("pouch-spawn", err); }
  });
}
