// 2.15.0: the chainsword. Throw, hit, lunge, hit the ground, call back; never two, never zero. Mock only.
import { world, system, ItemStack } from "@minecraft/server";
import fs from "node:fs";
import * as C from "./scripts/chainsword.js";
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };

let wall = 1e9, mobs = [], tick = 0;
const particles = [];
const dim = { id: "minecraft:overworld", spawnEntity: (id, at) => ({ id: "s" + Math.random(), typeId: id, isValid: true, removed: false, setProperty() {}, remove() { this.removed = true; this.isValid = false; }, teleport(l, o) { this.location = l; this.rot = o.rotation; } }),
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

{ // T52: the pull to an enemy ends with a kick
  const go = (wallish) => { reset(); let hp = 40; const pushed = [], fx = [], hops = [], due = [], keep = system.runTimeout; system.runTimeout = (f) => { due.push(f); return 1; };
    const m = { id: "foe", typeId: "minecraft:zombie", isValid: true, location: { x: 12, y: 64.5, z: 0 }, hits: [], getComponent: (c) => (c === "minecraft:health" ? { get currentValue() { return hp; } } : undefined), applyDamage(n) { this.hits.push(n); hp -= n; }, addEffect: (n) => fx.push(n), applyKnockback(h, v) { pushed.push([h.x, v]); if (!wallish) this.location = { ...this.location, x: this.location.x + 1.5 }; } };
    mobs = [m]; p.applyKnockback = (h, v) => hops.push([h.x, v]); p.playAnimation = (n) => { p.clip = n; }; p.runCommand = () => {}; C.use(p, C.SWORD); run(20, () => st().mode === "mob"); C.use(p, C.OUT); let near = 99; for (let i = 0; i < 40 && st(); i++) { run(1); near = Math.min(near, Math.hypot(m.location.x - p.location.x, 0)); } due.forEach((f) => f()); system.runTimeout = keep; return { m, pushed, fx, hops, near }; };
  const a = go(false); ok(a.m.hits.join() === "10,4" && a.pushed.length === 1 && a.pushed[0][0] > 1.5, "one kick at the end of the pull: 4 more, and it flies back"); ok(a.near > 1.2, "you stop before it, not inside it: " + a.near.toFixed(1)); ok(a.fx.join() === "slowness,weakness" && a.hops.length === 1 && a.hops[0][0] < 0, "it is dazed and you hop away"); ok(ids().join() === C.SWORD && !st() && p.clip === "animation.qol.kick", "the sword is back in the hand, and the leg goes up");
  const b = go(true); ok(b.hops.length === 2 && b.hops[1][0] < -1, "what does not move throws you back instead"); delete p.applyKnockback; }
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
{ // T52: with something else in the hand
  const kept = p.selectedSlotIndex; p.isSneaking = false; p.location = { x: 0, y: 64, z: 0 }; C.use(p, C.SWORD); slots[5] = { typeId: "qol:laser_rifle_copper" }; p.selectedSlotIndex = 5; let told = 0; C.onGrab.push(() => told++); run(30, () => st().mode === "ground"); run(1);
  ok(st().mode === "swing" && told === 1, "another item in the hand: the chain catches all the same, and the guns are told"); run(10); ok(st()?.mode === "swing" && slots[5].typeId === "qol:laser_rifle_copper", "and goes on swinging");
  p.isSneaking = true; run(1); ok(!st() && slots[kept].typeId === C.SWORD && p.selectedSlotIndex === 5, "crouch: let go, the sword is back in its own slot, the gun stays in the hand"); ok(C.crouchSpent(p), "that crouch sets off no ability"); p.isSneaking = false; ok(!C.crouchSpent(p), "the next one does"); C.onGrab.pop(); slots[5] = undefined; p.selectedSlotIndex = kept; }
p.isSneaking = false; p.location = { x: 0, y: 64, z: 0 }; C.use(p, C.SWORD); run(30, () => st().mode === "ground"); run(1); ok(st().mode === "swing" && C.use(p, C.OUT) === "lunge", "use while swinging: pulled to the blade");
dim.getBlock = roof; delete p.isOnGround; p.getViewDirection = () => ({ x: 1, y: 0, z: 0 });
const json = (f) => JSON.parse(fs.readFileSync(`${process.env.QOL_BP}/${f}`, "utf8"));
ok(json("recipes/qol_chainsword.json")["minecraft:recipe_shapeless"].ingredients.map((i) => i.item).join() === "qol:broken_hilt,minecraft:iron_chain,minecraft:netherite_ingot", "hilt + chain + netherite ingot");
ok(json("items/gilgamesh_chainsword.json")["minecraft:item"].components["minecraft:damage"] === 10, "swung: a heavy sword");
{ // T47: Humbaba's eye in the sword
  const N = C.BREAKS, clock = []; system.runTimeout = (f) => { clock.push(f); return 1; };
  const made = (id, props = {}, damage = 0) => { const dur = C.FEEDS.includes(id) ? { damage, maxDurability: 2060 } : undefined; return { typeId: id, props, amount: 1, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, getComponent: (c) => (c === "minecraft:durability" ? dur : undefined) }; };
  Object.assign(ItemStack.prototype, { getDynamicProperty(k) { return this.props?.[k]; }, setDynamicProperty(k, v) { (this.props ||= {})[k] = v; }, getComponent(c) { return c === "minecraft:durability" && C.FEEDS.includes(this.typeId) ? (this.dur ||= { damage: 0, maxDurability: 2060 }) : undefined; } });
  const bars = [], shown = []; p.onScreenDisplay = { setActionBar: (x) => bars.push(x) }; const spawn = dim.spawnEntity; dim.spawnEntity = (a, b) => { const e = spawn(a, b); e.setProperty = (k, v) => shown.push([k, v]); return e; };
  const hold = (id, n) => { reset(); slots[2] = made(id, n ? { "qol:used": n } : {}, n); }, n = () => slots[2].getDynamicProperty("qol:used");
  hold(C.EYED); C.fed(p); ok(n() === 1 && slots[2].typeId === C.EYED && slots[2].getComponent("minecraft:durability").damage === 1, "a blow: one off the bar, the same sword");
  hold(C.EYED, C.OPENS - 1); ok(C.fed(p) === "opens" && slots[2].typeId === C.GLIMMER && n() === C.OPENS, "after a third the eye opens; the count goes along");
  hold(C.GLIMMER, C.FALLS - 1); ok(C.fed(p) === "falls" && slots[2].typeId === C.BREAKING, "after two thirds the blade comes apart");
  hold(C.BREAKING, N - 1); ok(C.fed(p) === "breaks" && slots[2].typeId === C.AWAKE, "after 2031 it does not break: it is Humbaba's now"); clock.forEach((f) => f()); ok(bars.at(-1).includes("should have broken"), "and says so");
  hold(C.AWAKE); ok(C.fed(p) === undefined && slots[2].typeId === C.AWAKE, "for good");
  hold(C.SWORD); ok(C.fed(p) === undefined, "Gilgamesh's own sword never wears");
  hold(C.GLIMMER, 700); slots[2].getComponent("minecraft:durability").damage = 702; C.minded(p); ok(n() === 700, "what the game takes off by itself for a blow is not counted twice"); slots[2].getComponent("minecraft:durability").damage = 760; C.minded(p); ok(n() === 760, "digging wears it as well");
  hold(C.BREAKING, 1900); slots[2].getComponent("minecraft:durability").damage = 2040; C.minded(p); ok(slots[2].typeId === C.AWAKE, "nor can digging break it before its time");
  const far = (id) => { hold(id); C.use(p, id); let m = 0; run(60, () => { m = Math.max(m, st().pos.x); return false; }); C.retrieve(p); return m; }; p.getHeadLocation = () => ({ x: 0, y: 90, z: 0 }); p.location = { x: 0, y: 88, z: 0 };
  const speed = (id) => { hold(id); C.use(p, id); const a = st().pos.x; run(1); const v = st().pos.x - a; C.retrieve(p); return v; }; ok(Math.abs(speed(C.AWAKE) / speed(C.SWORD) - 2) < 0.02 && Math.abs(speed(C.EYED) - speed(C.SWORD)) < 1e-9, "Humbaba's flies twice as fast, the one with the eye like the plain one"); ok(C.force(C.AWAKE).chain === 48 && C.force(C.AWAKE).damage === 15 && C.force(C.BREAKING).chain === 24 && C.force(C.BREAKING).damage === 10, "48 blocks and 15 damage, and not before");
  p.getHeadLocation = () => ({ x: 0, y: 65.6, z: 0 }); hold(C.BREAKING, N - 1); const foe = { id: "z", typeId: "minecraft:zombie", isValid: true, location: { x: 6, y: 64.6, z: 0 }, applyDamage() {}, getComponent: () => undefined }; mobs = [foe]; shown.length = 0; C.use(p, C.BREAKING); ok(slots[2].typeId === C.OUT && shown.at(-1)[1] === 3, "thrown: the blade in the air shows its stage"); run(20, () => st().mode === "mob"); ok(st().blade === C.AWAKE && shown.at(-1)[1] === 4, "it can turn in the air"); C.retrieve(p); ok(slots[2].typeId === C.AWAKE, "and comes back as Humbaba's");
  reset(); wall = 40; slots[2] = made(C.AWAKE); C.use(p, C.AWAKE); run(40, () => st().mode === "ground"); wall = 1e9; const was = dim.getBlock; dim.getBlock = (b) => (b.x === 20 ? { isAir: false, isLiquid: false } : was(b)); C.use(p, C.OUT); run(60); ok(p.location.x < 20, "pulled at that speed he still stops at a wall one block thick: " + p.location.x.toFixed(1)); dim.getBlock = was;
  hold(C.EYED, 5); C.use(p, C.EYED); slots[4] = made(C.EYED, { "qol:used": 50 }, 50); p.selectedSlotIndex = 4; C.fed(p, undefined, true); ok(slots[4].getDynamicProperty("qol:used") === 50 && slots[2].getDynamicProperty("qol:used") === 6, "two of them: the thrown one wears, not the one in the hand"); p.selectedSlotIndex = 2; C.retrieve(p);
  { let all = true; for (let x = 8; x < 13; x += 0.4) { hold(C.AWAKE); C.use(p, C.AWAKE); run(9); let got = 0; mobs = [{ id: "m" + x, typeId: "minecraft:zombie", isValid: true, location: { x, y: 64.6, z: 0 }, applyDamage() { got++; }, getComponent: () => undefined }]; C.use(p, C.OUT); run(40); if (got !== 1) all = false; } ok(all, "coming home at full speed it skips nobody on its way"); }
  reset(); slots.fill(undefined); C.giveEyes(p); ok(slots.filter(Boolean).length === 4, "all stages to try from the menu");
}
for (const [k, d] of [["eyed", 10], ["glimmer", 10], ["breaking", 10], ["awake", 15]]) { const c = json(`items/chainsword_${k}.json`)["minecraft:item"].components, dur = c["minecraft:durability"]; ok(c["minecraft:damage"] === d && (k === "awake" ? !dur : dur.max_durability > C.BREAKS), `${k}: ${d} damage, ${dur ? "a bar" : "no bar, it cannot break"}`); }
ok(json("recipes/chainsword_eyed.json")["minecraft:recipe_shapeless"].ingredients.map((i) => i.item).join() === "qol:gilgamesh_chainsword,qol:humbaba_eye", "chainsword + Eye of Humbaba");
console.log(fails ? `${fails} FAILED` : "ALL PASSED"); process.exit(fails ? 1 : 0);
