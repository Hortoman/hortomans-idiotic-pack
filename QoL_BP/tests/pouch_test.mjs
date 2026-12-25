// 2.20.0: the kangaroo's pouch. Mock only.
import { world, system } from "@minecraft/server";
import fs from "node:fs";
import * as P from "./scripts/pouch.js";
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
function mkDim(id) {
  const blocks = new Map(), drops = [], items = [], cmds = []; let isUp = true;
  const key = (p) => `${Math.floor(p.x)},${Math.floor(p.y)},${Math.floor(p.z)}`;
  const block = (p) => { const k = key(p); const get = () => blocks.get(k) ?? { id: "minecraft:air" };
    return { get typeId() { return get().id; }, setType: (t) => { if (t === "minecraft:air") blocks.delete(k); else blocks.set(k, { id: t }); },
      permutation: { getState: (s) => get().states?.[s] }, getComponent: (c) => (c === "minecraft:inventory" && get().box ? { container: get().box } : undefined) }; };
  return { id, blocks, drops, items, cmds, set up(v) { isUp = v; }, getBlock: (p) => (isUp ? block(p) : undefined), put: (p, v) => blocks.set(key(p), v),
    spawnItem: (it, at) => drops.push([it.typeId, it.amount, at]), runCommand: (c) => cmds.push(c), getEntities: (q) => (q?.volume ? items : []) };
}
const over = mkDim("minecraft:overworld"), pouch = mkDim("qol:pouch"), dims = { "minecraft:overworld": over, "qol:pouch": pouch };
world.getDimension = (id) => dims[id]; world.getDefaultSpawnLocation = () => ({ x: 0, y: 32767, z: 0 });
const ents = []; globalThis.__ents = ents;
const roo = (id, x, tamed = true) => { const props = {}; const e = { id, typeId: P.ROO, dimension: over, location: { x, y: 70, z: 5 }, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, getComponent: (c) => (c === "minecraft:is_tamed" && tamed ? {} : undefined) }; ents.push(e); return e; };
const player = (id) => { const props = {}; return { id, typeId: "minecraft:player", dimension: over, location: { x: 1, y: 70, z: 1 }, msgs: [], sendMessage(m) { this.msgs.push(m); }, addEffect() {},
  getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, teleport(l, o) { this.location = { ...l }; if (o?.dimension) this.dimension = o.dimension; } }; };
const A = roo("A", 10), B = roo("B", 40), wild = roo("W", 90, false);
const p = player("p"), q = player("q"), r = player("r"); globalThis.__players = [p, q, r];
const room = (pl) => pl.getDynamicProperty("qol:pouch_in");
ok(!P.enter(p, wild) && p.dimension === over, "a wild kangaroo lets nobody in");
P.enter(p, A); P.keep(p); ok(p.dimension === pouch && room(p) === 1 && P.insideRoom(1, p.location), "first entry makes room 1 and puts him inside");
const o = P.originOf(1); let walls = 0; for (const v of pouch.blocks.values()) if (v.id === P.WALL) walls++;
ok(walls === 97 && pouch.getBlock(P.exitOf(1)).typeId === P.EXIT, "5x5x5 shell: 97 walls and one opening around 3x3x3");
P.enter(q, A); P.keep(q); ok(room(q) === 1 && P.roomFor(A) === 1, "a second player in the same kangaroo shares its one room");
P.enter(r, B); P.keep(r); ok(room(r) === 2 && P.originOf(2).x - o.x === 512 && P.roomFor(A) === 1, "another kangaroo, another room 512 blocks away");
ok(!P.enter(p, B), "no entering a second kangaroo from inside a pouch");
p.location = { ...r.location }; P.keep(p); ok(P.insideRoom(1, p.location), "thrown into another room (chorus, anything): straight back to his own");
p.location = { x: o.x + 2, y: o.y + 30, z: 2 }; P.keep(p); ok(P.insideRoom(1, p.location), "out of the walls: back inside");
pouch.getBlock({ x: o.x, y: o.y + 1, z: 1 }).setType("minecraft:air"); P.repair(pouch, 1); ok(pouch.getBlock({ x: o.x, y: o.y + 1, z: 1 }).typeId === P.WALL, "a missing wall is put back");
const stray = player("s"); stray.dimension = pouch; stray.location = { x: 0, y: 80, z: 0 }; P.keep(stray); ok(stray.dimension === over && stray.location.y === 120, "in the pouch world with no room of his own: thrown out to safety");
A.location = { x: 200, y: 64, z: 7 }; P.leave(q); ok(q.dimension === over && q.location.x === 200 && room(q) === undefined, "leaving puts you where the kangaroo is NOW");
const copy = roo("A-copy", 60); copy.setDynamicProperty("qol:room", 1); ok(P.roomFor(copy) === 3, "a copied kangaroo gets its own room, never a shared one");
// a home: a double chest (one shared container seen from two cells), a bed, a door, a furnace
const slots = [{ typeId: "minecraft:diamond", amount: 5 }, { typeId: "minecraft:bread", amount: 3 }, undefined];
const shared = { size: 3, getItem: (i) => slots[i], setItem: (i, v) => { slots[i] = v; } };
pouch.put({ x: o.x + 1, y: o.y + 1, z: 3 }, { id: "minecraft:chest", box: shared }); pouch.put({ x: o.x + 2, y: o.y + 1, z: 3 }, { id: "minecraft:chest", box: shared });
pouch.put({ x: o.x + 3, y: o.y + 1, z: 1 }, { id: "minecraft:bed", states: { head_piece_bit: true } }); pouch.put({ x: o.x + 3, y: o.y + 1, z: 2 }, { id: "minecraft:bed", states: { head_piece_bit: false } });
pouch.put({ x: o.x + 1, y: o.y + 1, z: 1 }, { id: "minecraft:lit_furnace", box: { size: 1, getItem: () => undefined, setItem() {} } });
let movedTo; pouch.items.push({ typeId: "minecraft:item", teleport: (at, x) => { movedTo = x.dimension; } });
ok(P.died(A) === 1 && p.dimension === over && room(p) === undefined && room(r) === 2, "kangaroo dies: whoever is in ITS room is thrown out, the others stay");
pouch.up = false; P.emptyTick(10); ok(over.drops.length === 0 && pouch.cmds.some((c) => c.startsWith("tickingarea add")), "room not loaded: it waits and asks for it");
pouch.up = true; P.emptyTick(20);
const n = (id) => over.drops.filter((d) => d[0] === id).reduce((a, d) => a + d[1], 0);
ok(n("minecraft:diamond") === 5 && n("minecraft:bread") === 3, "chest contents drop once, not twice from the double chest");
ok(n("minecraft:chest") === 2 && n("minecraft:bed") === 1 && n("minecraft:furnace") === 1, "and the blocks: 2 chests, 1 bed, 1 furnace");
ok(movedTo === over, "loose items in the room come out too");
pouch.items.length = 0; P.emptyTick(50);
const left = [...pouch.blocks.keys()].filter((k) => Number(k.split(",")[0]) < 1000); ok(left.length === 0 && P.getRoom(1) === undefined, "the room is cleared, walls and all");
const C2 = roo("C", 3); ok(P.roomFor(C2) === 4, "a cleared room number is never used again");
P.enter(p, B); P.keep(p); ok(room(p) === 2, "rooms of living kangaroos are untouched");
// events
P.initPouch(); const use = { source: p, itemStack: { typeId: "minecraft:chorus_fruit" }, cancel: false }; globalThis.__fire("before", "itemUse", use); ok(use.cancel, "chorus fruit is refused in a pouch");
const egg = { player: p, block: { typeId: P.WALL }, itemStack: { typeId: "minecraft:pig_spawn_egg" }, cancel: false }; system.currentTick = 500; globalThis.__fire("before", "playerInteractWithBlock", egg); ok(egg.cancel, "no spawn eggs inside");
const door = { player: p, block: { typeId: P.EXIT }, cancel: false }; system.currentTick = 600; globalThis.__fire("before", "playerInteractWithBlock", door); system.__flush(); ok(door.cancel && p.dimension === over, "tapping the opening lets you out");
const tap = { player: p, target: B, cancel: false }; p.isSneaking = false; globalThis.__fire("before", "playerInteractWithEntity", tap); ok(!tap.cancel, "a plain tap is left to sit / stand");
p.isSneaking = true; system.currentTick = 700; globalThis.__fire("before", "playerInteractWithEntity", tap); system.__flush(); ok(tap.cancel && p.dimension === pouch, "crouch and tap: in");
const j = (f) => JSON.parse(fs.readFileSync(`${process.env.QOL_BP}/${f}`));
ok(j("blocks/pouch_wall.json")["minecraft:block"].components["minecraft:destructible_by_mining"] === false && j("entities/kangaroo.json")["minecraft:entity"].component_groups["qol:wild"]["minecraft:tameable"].tame_items[0] === "minecraft:carrot", "walls unbreakable; tamed with a carrot");
console.log(fails ? `${fails} FAILED` : "ALL PASSED"); process.exit(fails ? 1 : 0);
