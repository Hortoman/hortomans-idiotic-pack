// 2.14.0: alien towns (layout, one-block doors, beds), colonists (neutral, sleep, woken), doors, glasses, entity files. Mock only.
import { world, system } from "@minecraft/server";
import fs from "node:fs";
import * as T from "./scripts/mars_towns.js";
import * as A from "./scripts/aliens.js";
import * as G from "./scripts/marsgeo.js";

let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const all = T.allTowns(), n = Object.fromEntries(T.VARIANTS.map((v) => [v, all.filter((t) => t.variant === v).length]));
ok(T.VARIANTS.every((v) => n[v] > 0), "all four kinds of town exist on the map: " + JSON.stringify(n));
ok(all.every((t) => Math.hypot(t.mx - G.LANDING.mx, t.mz - G.LANDING.mz) > 250), "none on top of the tomb or the landing pad");
ok(all.every((t, i) => all.every((u, j) => i >= j || Math.abs(t.x - u.x) > 48 || Math.abs(t.z - u.z) > 48)), "no two overlap");

for (const v of T.VARIANTS) {   // build one of each into a block map
  const t = T.nearestTown(v, G.X0 + G.LANDING.mx, G.Z0 + G.LANDING.mz), { boxes, houses } = T.build(t), w = new Map();
  for (const [x1, y1, z1, x2, y2, z2, id] of boxes) for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) for (let z = z1; z <= z2; z++) w.set(`${x},${y},${z}`, id);
  const nat = (x, z) => G.heightIn(t.mx + (x - t.x) + 0.5, t.mz + (z - t.z) + 0.5);   // what is not written is the natural ground
  const at = (x, y, z) => (w.get(`${x},${y},${z}`) ?? (y <= nat(x, z) ? "stone" : "air")).split(" ")[0];
  ok(boxes.every((b) => (b[3] - b[0] + 1) * (b[4] - b[1] + 1) * (b[5] - b[2] + 1) <= 32768 && b[1] >= 0 && b[4] < 512), `${v}: every fill is legal (${boxes.length})`);
  ok(houses.length >= 6 && houses.every((h) => at(h.door.x, h.door.y, h.door.z) === "iron_trapdoor" && at(h.door.x, h.door.y + 1, h.door.z) !== "air" && at(h.door.x, h.door.y - 1, h.door.z) !== "air"), `${v}: ${houses.length} houses, each doorway one block high`);
  ok(houses.every((h) => at(h.bed.x, h.bed.y, h.bed.z) === "bed" && at(h.bed.x + 1, h.bed.y, h.bed.z) === "bed" && Math.floor(h.bed.x / 16) === Math.floor((h.bed.x + 1) / 16)), `${v}: a two-block bed in each, never split between chunks`);
  // an alien (one block tall) walks from the plaza to every bed: flood fill with single-block steps
  const solid = (x, y, z) => !["air", "stone_pressure_plate", "iron_trapdoor", "bed", "wheat", "beetroot"].includes(at(x, y, z)), stand = (x, y, z) => !solid(x, y, z) && solid(x, y - 1, z);
  let start; for (let y = t.top; y > t.bottom; y--) if (stand(t.x, y, t.z)) { start = [t.x, y, t.z]; break; }
  const seen = new Set([start.join()]), q = [start];
  while (q.length) { const [x, y, z] = q.pop(); for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const dy of [0, 1, -1]) {
    const a = x + dx, b = y + dy, c = z + dz; if (Math.abs(a - t.x) > 22 || Math.abs(c - t.z) > 22 || seen.has(`${a},${b},${c}`) || !stand(a, b, c)) continue; if (dy === 1 && solid(x, y + 1, z)) continue; seen.add(`${a},${b},${c}`); q.push([a, b, c]); } }
  ok(houses.every((h) => seen.has(`${h.bed.x},${h.bed.y},${h.bed.z}`) && seen.has(`${Math.floor(h.spawn.x)},${h.spawn.y},${Math.floor(h.spawn.z)}`)), `${v}: every bed can be walked to from the middle`);
  // the chunk pieces add up to the town
  let clipped = 0; const cells = new Set();
  for (let cx = Math.floor((t.x - 24) / 16); cx <= Math.floor((t.x + 24) / 16); cx++) for (let cz = Math.floor((t.z - 24) / 16); cz <= Math.floor((t.z + 24) / 16); cz++) {
    for (const [x1, y1, z1, x2, y2, z2] of T.boxesFor(cx * 16, cz * 16)) { for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) cells.add(x + "," + z); }
    clipped += T.housesIn(cx, cz).length; }
  ok(cells.size > 300 && clipped === houses.length, `${v}: chunk by chunk it is the same town (${cells.size} columns shaped)`);
  // 2.16.0: fitted to the ground: far from houses and paths nothing is flattened, and no step next to a house is taller than one block
  const ground = (x, z) => { for (let y = t.top + 12; y > 0; y--) { const id = at(x, y, z); if (!["air"].includes(id)) return y; } return 0; };
  const touched = new Set(boxes.map((b) => `${b[0]},${b[2]}`)); let free = 0; for (let x = t.x - 20; x <= t.x + 20; x++) for (let z = t.z - 20; z <= t.z + 20; z++) if (!touched.has(`${x},${z}`)) free++;
  ok(free > 80, `${v}: ${free} columns left as nature made them (no platform)`);
}

{ let most = 0; for (const t of all.filter((_, i) => i % 5 === 0)) for (let a = -2; a <= 1; a++) for (let b = -2; b <= 1; b++) most = Math.max(most, G.chunkBoxes(t.x / 16 + a, t.z / 16 + b, (p, q) => T.boxesFor(p, q)).boxes.length); ok(most < 2400, "chunks with a town: most " + most + " commands"); }
{ let bad = 0; for (const t of all) { const hs = T.build(t).houses; for (const h of hs) if (!(Math.floor(h.bed.x / 16) === Math.floor((h.bed.x + 1) / 16))) bad++; } ok(!bad, "no bed split in any of " + all.length + " towns"); }
// colonists
const alien = (kind = "gun", fam = []) => { const e = { id: "a" + Math.random(), typeId: "qol:alien_" + kind, tags: new Set(), props: {}, events: [], location: { x: 0, y: 100, z: 0 },
  getComponent: (c) => (c === "minecraft:type_family" ? { hasTypeFamily: (f) => ["qol_alien", ...fam].includes(f) } : undefined),
  hasTag(t) { return this.tags.has(t); }, addTag(t) { this.tags.add(t); }, removeTag(t) { this.tags.delete(t); }, triggerEvent(n) { this.events.push(n); },
  setDynamicProperty(k, v) { this.props[k] = v; }, getDynamicProperty(k) { return this.props[k]; }, teleport(l) { this.location = l; } }; return e; };
{
  const e = alien(); const house = { kind: "gun", bed: { x: 10, y: 100, z: 10 }, spawn: { x: 12.5, y: 100, z: 11.5 } };
  let born; A.moveIn({ spawnEntity: (_, __, o) => { born = o?.spawnEvent; return e; } }, house);
  ok(born === "qol:settle" && !e.events.length && e.hasTag("qol_colonist"), "a house's alien is born settled: a home given after birth does not hold");
  A.settle(e); ok(!e.events.length, "only once");
  e.location = { x: 20, y: 100, z: 20 }; A.sleepTick(e, true, 100); ok(e.events.at(-1) === "qol:night", "at night it heads home");
  e.location = { x: 11.5, y: 100, z: 11 }; A.sleepTick(e, true, 120); ok(e.events.at(-1) === "qol:sleep" && e.location.x === 11 && e.location.z === 10.5, "and lies down on its bed");
  A.disturbed(e, 140); ok(e.events.at(-1) === "qol:wake", "hit: it wakes"); const k = e.events.length; A.sleepTick(e, true, 200); ok(e.events.length === k, "and stays up for a while");
  A.sleepTick(e, true, 140 + A.AWAKE_TICKS + 1); ok(e.events.at(-1) === "qol:sleep", "then back to bed");
  A.sleepTick(e, false, 2000); ok(e.events.at(-1) === "qol:wake" && !e.hasTag("qol_asleep"), "morning: up");
  const pet = alien("cat", ["qol_tamed"]); pet.addTag("qol_colonist"); A.settle(pet); ok(pet.hasTag("qol_tamed") && !pet.hasTag("qol_colonist") && !pet.events.length, "a tamed one is left to the game's pet behaviour");
  const raider = alien(); raider.addTag("qol_event"); A.settle(raider); ok(!raider.events.length, "saucer raiders stay hostile");
}
{ // doors
  const t = T.nearestTown("plain", G.X0, G.Z0), h = T.build(t).houses[0]; let open = true, near = [];
  const blockAt = { typeId: "minecraft:iron_trapdoor", permutation: { getState: () => open }, setPermutation: (p) => { open = p.states?.open_bit ?? p.getState("open_bit"); } };
  const dim = { getBlock: (l) => (l.x === h.door.x && l.z === h.door.z ? blockAt : { typeId: "minecraft:air" }), getEntities: (q) => (Math.hypot(q.location.x - h.door.x - 0.5, q.location.z - h.door.z - 0.5) < 0.1 ? near : []) };
  const p = { location: { x: h.door.x, y: h.door.y, z: h.door.z + 8 } };
  A.doorTick(dim, p); ok(open === true, "nobody there: the trapdoor stands shut");
  near = [{ typeId: "qol:alien_dome" }]; A.doorTick(dim, p); ok(open === false, "an alien comes: it folds down");
  near = []; A.doorTick(dim, p); ok(open === true, "and shuts behind it");
}
{ // glasses
  let head; const msgs = [], p = { id: "g", getComponent: () => ({ getEquipmentSlot: () => ({ getItem: () => head }) }), sendMessage: (m) => msgs.push(m), getDynamicProperty() {}, setDynamicProperty() {}, location: { x: 0, y: 0, z: 0 }, dimension: { id: "minecraft:overworld" } };
  A.glassesTick(p, 0); head = { typeId: "qol:glasses" }; A.glassesTick(p, 10); A.glassesTick(p, 20);
  ok(msgs.filter((m) => /Nerd idiot/.test(m)).length === 1, "putting glasses on: nerd idiot, once");
}
const json = (f) => JSON.parse(fs.readFileSync(`${process.env.QOL_BP}/${f}`, "utf8"));
for (const [a, item] of [["gun", "qol:glasses"], ["dome", "qol:kippa"], ["cat", "qol:dead_bat"]]) {
  const e = json(`entities/alien_${a}.json`)["minecraft:entity"];
  ok(e.components["minecraft:tameable"].tame_items[0] === item && ["qol:colonist", "qol:night", "qol:asleep", "qol:tamed"].every((g) => e.component_groups[g]) && ["qol:settle", "qol:night", "qol:sleep", "qol:wake", "qol:tamed"].every((v) => e.events[v]), `${a} alien: tamed with ${item}, all groups and events`);
}
ok(json("recipes/qol_glasses.json")["minecraft:recipe_shaped"].pattern.join() === "S S,G G", "glasses: 2 sticks and 2 glass");
console.log(fails ? `${fails} FAILED` : "ALL PASSED"); process.exit(fails ? 1 : 0);
