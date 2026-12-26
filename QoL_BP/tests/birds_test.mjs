// 2.23.0: cargo birds, the seagull, biome spawns. Mock only: flying, taming and the inventory screen are the game's and are NOT tested.
import { readFileSync, existsSync } from "node:fs";
import { world, system } from "@minecraft/server";
import * as B from "./scripts/birds.js";
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, j = (p) => JSON.parse(readFileSync(`${BP}/${p}`, "utf8")), r = (p) => JSON.parse(readFileSync(`${RP}/${p}`, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const dim = { id: "minecraft:overworld", ents: [], getEntities({ type }) { return this.ents.filter((e) => e.typeId === type); } };
let n = 0;
const mob = (typeId, extra = {}) => { const e = { id: "b" + ++n, typeId, isValid: true, dimension: dim, location: { x: 0, y: 70, z: 0 }, props: {}, dyn: {}, events: [], comps: {},
  getProperty(k) { return this.props[k] ?? false; }, setProperty(k, v) { this.props[k] = v; }, getDynamicProperty(k) { return this.dyn[k]; }, setDynamicProperty(k, v) { this.dyn[k] = v; },
  getComponent(k) { return this.comps[k]; }, triggerEvent(x) { this.events.push(x); if (x === "qol:wait") this.props["qol:waiting"] = true; if (x === "qol:follow") this.props["qol:waiting"] = false; },
  tryTeleport(l) { this.location = { ...l }; return true; }, ...extra }; dim.ents.push(e); return e; };
const box = (items = []) => ({ size: 27, items, get emptySlotsCount() { return 27 - items.filter(Boolean).length; }, getItem(i) { return items[i]; }, setItem(i, v) { items[i] = v; } });
const player = (item) => ({ id: "p" + ++n, isValid: true, dimension: dim, location: { x: 5, y: 64, z: 0 }, selectedSlotIndex: 0, isSneaking: false, hurt: 0, box: box([item]), msgs: [],
  getComponent() { return { container: this.box }; }, getGameMode() { return "survival"; }, sendMessage(m) { this.msgs.push(m); }, applyDamage(d) { this.hurt += d; } });
B.initBirds();
const click = (p, t, item) => { const e = { player: p, target: t, itemStack: item && { typeId: item }, cancel: false }; __fire("before", "playerInteractWithEntity", e); system.__flush(); return e; };

const pel = mob("qol:pelican"), p = player(), q = player();
ok(!click(p, pel, "minecraft:cod").cancel && pel.dyn["qol:owner"] === p.id, "feeding a wild pelican is left to the game; the feeder is remembered");
pel.comps["minecraft:is_tamed"] = {};
ok(click(p, pel).cancel && pel.events.join() === "qol:wait", "tamed: a tap tells it to wait");
system.currentTick += 20; ok(click(p, pel).cancel && pel.events.join() === "qol:wait,qol:follow", "another tap: follow");
p.isSneaking = true; ok(!click(p, pel).cancel && pel.events.length === 2, "crouch + tap is not cancelled (the game opens the chest)");
q.isSneaking = true; ok(click(q, pel).cancel, "someone else cannot open it");
p.isSneaking = false; ok(!click(p, pel, "minecraft:lead").cancel, "a lead still works");
pel.comps["minecraft:inventory"] = { container: box([]) };
B.fillCheck(dim); ok(!pel.props["qol:full"], "nothing inside: empty sack");
pel.comps["minecraft:inventory"].container.setItem(3, { typeId: "minecraft:dirt" }); B.fillCheck(dim); ok(pel.props["qol:full"] === true, "one item: full sack");
pel.comps["minecraft:inventory"].container.setItem(3, undefined); B.fillCheck(dim); ok(pel.props["qol:full"] === false, "emptied again");

const gull = mob("qol:seagull"), eater = player({ typeId: "minecraft:bread", amount: 2 });
ok(!B.lookForFood(player({ typeId: "minecraft:stick", amount: 1 })), "no food, no interest");
const creative = player({ typeId: "minecraft:bread", amount: 1 }); creative.getGameMode = () => "creative"; ok(!B.lookForFood(creative), "creative players are left alone");
ok(B.lookForFood(eater) && gull.props["qol:swoop"] === true, "bread in hand: it swoops");
for (let i = 0; i < 60 && !eater.hurt; i++) B.diveStep();
ok(eater.hurt === 1 && eater.box.items[0].amount === 1 && !gull.props["qol:swoop"], "one bread taken, one damage (half a heart)");
for (let i = 0; i < 40; i++) B.diveStep(); ok(B.dives.size === 0 && gull.location.y > 66, "flies off upward");
ok(!B.lookForFood(eater), "not again for 30 seconds");
system.currentTick += B.COOLDOWN + 1; gull.location = { x: 0, y: 70, z: 0 }; ok(B.lookForFood(eater), "after the rest it returns");
eater.box.items[0] = undefined; B.diveStep(); ok(B.dives.size === 0 && eater.hurt === 1, "food put away in time: gives up");

// 2.24.0: the gull eats it, or drops it when killed; a waiting bird lands
const cmds = [], drops = [], g2 = mob("qol:seagull", { runCommand: (c) => cmds.push(c) }), v = player({ typeId: "minecraft:apple", amount: 1 });
B.steal(g2, v); ok(B.carrying.get(g2.id)?.item === "minecraft:apple" && cmds[0].endsWith("minecraft:apple"), "the food goes into its beak");
ok(v.msgs.some((m) => /idiot, the seagull took your food/i.test(m)), "you are told you are an idiot");
B.eatStep(); ok(B.carrying.has(g2.id), "still chewing"); system.currentTick += B.EAT_TICKS; B.eatStep(); ok(!B.carrying.has(g2.id) && cmds.at(-1).endsWith(" air"), "a couple of seconds later it is gone");
v.box.items[0] = { typeId: "minecraft:apple", amount: 1 }; B.steal(g2, v); dim.spawnItem = (it) => drops.push(it.typeId); B.onDie({ deadEntity: g2 });
ok(drops.join() === "minecraft:apple" && !B.carrying.has(g2.id), "killed first: the food drops");
const bird = mob("qol:frigatebird"); bird.props["qol:waiting"] = true; bird.location = { x: 0, y: 70, z: 0 };
dim.getBlockFromRay = () => ({ block: { location: { x: 0, y: 63, z: 0 } }, faceLocation: { x: 0, y: 1, z: 0 } });
B.fillCheck(dim); for (let i = 0; i < 40; i++) B.settleStep(); ok(Math.abs(bird.location.y - 64) < 0.1, "a waiting bird comes down to the ground: y " + bird.location.y.toFixed(2));
for (const k of ["pelican", "frigatebird"]) {
  const e = j(`entities/${k}.json`)["minecraft:entity"], inv = e.component_groups["qol:tamed"]["minecraft:inventory"];
  ok(inv.inventory_size === 27 && inv.private === false && !e.components["minecraft:inventory"], `${k}: 27 slots, drops on death, only once tamed`);
  const g = r(`models/entity/${k}.geo.json`)["minecraft:geometry"][0].bones.map((b) => b.name), vis = r(`render_controllers/qol_${k}.json`).render_controllers[`controller.render.qol_${k}`].part_visibility.flatMap(Object.keys);
  ok(["sack_empty", "sack_full", "wingR", "foldR", "legR"].every((b) => g.includes(b) && vis.includes(b)), `${k}: sack, wing and leg bones exist and are toggled`);
  const a = r(`animations/${k}.animation.json`).animations, ce = r(`entity/${k}.entity.json`)["minecraft:client_entity"].description;
  ok(Object.values(ce.animations).every((x) => a[x]), `${k}: every animation exists`);
}
ok(!j("entities/seagull.json")["minecraft:entity"].component_groups["qol:wild"], "the seagull cannot be tamed");
for (const k of ["kangaroo", "pelican", "frigatebird", "seagull", "tree_lurker", "rock_troll", "devils_horse"])
  ok(existsSync(`${BP}/spawn_rules/${k}.json`) && j(`spawn_rules/${k}.json`)["minecraft:spawn_rules"].description.identifier === "qol:" + k && j(`entities/${k}.json`)["minecraft:entity"].description.identifier === "qol:" + k, `${k}: has a spawn rule`);
