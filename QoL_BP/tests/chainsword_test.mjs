// 2.15.0: the chainsword. Throw, hit, lunge, hit the ground, call back; never two, never zero. Mock only.
import { world, system } from "@minecraft/server";
import fs from "node:fs";
import * as C from "./scripts/chainsword.js";
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };

let wall = 1e9, mobs = [], tick = 0;
const particles = [];
const dim = { id: "minecraft:overworld", spawnEntity: (id, at) => ({ id: "s" + Math.random(), typeId: id, isValid: true, removed: false, remove() { this.removed = true; this.isValid = false; }, teleport(l, o) { this.location = l; this.rot = o.rotation; } }),
  getBlock: ({ x, y }) => ({ isAir: x < wall && y >= 62, isLiquid: false }), spawnParticle: (n, at) => particles.push(at), runCommand() {},
  getEntities: (q) => mobs.filter((m) => !q.location || Math.hypot(m.location.x - q.location.x, m.location.y - q.location.y, m.location.z - q.location.z) <= q.maxDistance) };
const slots = Array(9).fill(undefined);
const p = { id: "p", dimension: dim, location: { x: 0, y: 64, z: 0 }, selectedSlotIndex: 2, fx: [], getViewDirection: () => ({ x: 1, y: 0, z: 0 }), getHeadLocation: () => ({ x: 0, y: 65.6, z: 0 }),
  getComponent: () => ({ container: { size: 9, getItem: (i) => slots[i], setItem: (i, s) => { slots[i] = s; }, addItem: (s) => { slots[slots.findIndex((q) => !q)] = s; } } }),
  moves: 0, teleport(l) { this.moves++; this.location = l; }, addEffect(n) { this.fx.push(n); } };
const ids = () => slots.filter(Boolean).map((s) => s.typeId);
const run = (n, stop) => { for (let i = 0; i < n && !(stop && stop()); i++) { const s = C.flying.get(p.id); if (!s) break; C.step(p, s, ++tick); system.currentTick = tick; } };
const reset = () => { C.flying.clear(); slots.fill(undefined); slots[2] = { typeId: C.SWORD }; wall = 1e9; mobs = []; p.location = { x: 0, y: 64, z: 0 }; p.moves = 0; p.fx = []; };
const st = () => C.flying.get(p.id);

reset(); ok(C.use(p, C.SWORD) === "thrown" && ids().join() === C.OUT, "use: thrown, the hand holds the chain");
ok(C.use(p, C.SWORD) === "no", "it cannot be thrown twice");
run(3); ok(st().pos.x > 4 && particles.length > 3, "it flies, with a chain of links behind it");
ok(C.use(p, C.OUT) === "back" && p.moves === 0, "use in the air: it comes back, no lunge");
run(30); ok(!st() && ids().join() === C.SWORD, "and the sword is back in the hand");

reset(); wall = 8; C.use(p, C.SWORD); run(20); ok(st().mode === "ground", "hits a wall: stays there");
const goal = st().pos.x; ok(C.use(p, C.OUT) === "lunge", "use then: lunge");
run(60); ok(!st() && ids().join() === C.SWORD && Math.abs(p.location.x - goal) < 0.5 && !p.fx.length, "carried right to the blade, no slow falling (" + p.location.x.toFixed(1) + " of " + goal.toFixed(1) + ")");

reset(); let hurt = 0; const cow = { id: "cow", typeId: "minecraft:cow", isValid: true, location: { x: 6, y: 64.3, z: 0 }, getComponent: () => undefined, applyDamage: (d) => { hurt += d; } };
mobs = [cow]; C.use(p, C.SWORD); run(10); ok(st().mode === "mob" && hurt === C.DAMAGE, "hits a mob: " + C.DAMAGE + " damage, once, and stays in it");
cow.location = { x: 9, y: 64, z: 3 }; run(1); ok(Math.abs(st().pos.z - 3) < 0.01, "it follows the mob");
ok(C.use(p, C.OUT) === "lunge", "stuck in a mob: lunge"); run(3); ok(p.location.x > 3 && p.location.z > 0.5, "toward where the mob is now");
reset(); hurt = 0; cow.location = { x: 6, y: 64.3, z: 0 }; mobs = [cow]; C.use(p, C.SWORD); run(10);
cow.isValid = false; mobs = []; run(60, () => st().mode === "ground"); ok(st().mode === "ground", "the mob dies: the blade falls to the ground");
ok(st().pos.y < 64.5, "down where the floor is, or at the end of the fall");

reset(); C.use(p, C.SWORD); run(200, () => st().mode === "ground"); ok(st().mode === "ground" && st().pos.x <= C.CHAIN + 3, "the chain ends: it drops to the ground (" + st().pos.x.toFixed(1) + " blocks)");
reset(); C.use(p, C.SWORD); p.location = { x: 500, y: 64, z: 0 }; run(1); ok(!st() && ids().join() === C.SWORD, "far away (teleport, portal): it comes back by itself");
reset(); slots[2] = { typeId: C.OUT }; ok(C.use(p, C.OUT) === "restored" && ids().join() === C.SWORD, "after a reload the chain turns back into the sword");
reset(); C.use(p, C.SWORD); slots.fill(undefined); C.retrieve(p); ok(ids().length === 0, "chain dropped on the ground: no free copy appears");

// rope swing (T12): a beam overhead at y 74
reset(); const roof = dim.getBlock; dim.getBlock = ({ x, y }) => ({ isAir: !(y >= 74 || y < 40), isLiquid: false });
let kick; p.getVelocity = () => ({ x: 0, y: -0.2, z: 0 }); p.applyKnockback = (h, v) => { kick = { h, v }; }; p.inputInfo = { getMovementVector: () => ({ x: 0, y: 0 }) };
p.getViewDirection = () => ({ x: 0.6, y: 0.8, z: 0 }); C.use(p, C.SWORD); run(30, () => st().mode === "ground"); const hook = { ...st().pos };
p.isOnGround = true; run(2); ok(st().mode === "ground", "standing under it: nothing happens");
p.isOnGround = false; p.isSneaking = true; run(2); ok(st().mode === "ground", "crouching in the air: nothing happens");
p.isSneaking = false; run(1); ok(st().mode === "swing", "falling below a stuck blade: you swing");
const rope = st().rope; let far = 0, low = 1e9, maxX = 0;
for (let i = 0; i < 60; i++) { run(1); far = Math.max(far, Math.hypot(p.location.x - hook.x, p.location.y + 1.1 - hook.y)); low = Math.min(low, p.location.y); maxX = Math.max(maxX, p.location.x); }
ok(st().mode === "swing" && far <= rope + 0.01 && maxX > hook.x + 1, "pendulum: never past the chain, swings through to the far side (" + maxX.toFixed(1) + " past " + hook.x.toFixed(1) + ")");
p.inputInfo = { getMovementVector: () => ({ x: 0, y: 1 }) }; run(10); ok(st().mode === "swing", "walk keys push");
p.isSneaking = true; run(1); ok(!st() && ids().join() === C.SWORD && kick && kick.v > 0, "crouch: let go with your speed, the sword is back");
p.isSneaking = false; p.location = { x: 0, y: 64, z: 0 }; C.use(p, C.SWORD); run(30, () => st().mode === "ground"); run(1); ok(st().mode === "swing" && C.use(p, C.OUT) === "lunge", "use while swinging: pulled to the blade");
dim.getBlock = roof; delete p.isOnGround; p.getViewDirection = () => ({ x: 1, y: 0, z: 0 });
const json = (f) => JSON.parse(fs.readFileSync(`${process.env.QOL_BP}/${f}`, "utf8"));
ok(json("recipes/qol_chainsword.json")["minecraft:recipe_shapeless"].ingredients.map((i) => i.item).join() === "qol:broken_hilt,minecraft:iron_chain,minecraft:netherite_ingot", "hilt + chain + netherite ingot");
ok(json("items/gilgamesh_chainsword.json")["minecraft:item"].components["minecraft:damage"] === 10, "swung: a heavy sword");
console.log(fails ? `${fails} FAILED` : "ALL PASSED"); process.exit(fails ? 1 : 0);
