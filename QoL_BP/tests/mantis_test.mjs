// 2.31.0 (mock only): the mantis watches, freezes, pounces; the head and meat tame her; scythes, lunge, second jump; the new mounts' leap; files agree.
import { readFileSync, existsSync } from "node:fs";
import { world, system, ItemStack } from "@minecraft/server";
const M = await import("./scripts/mounts.js"), W = await import("./scripts/mantis.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const ents = [], events = [];
const dim = { id: "overworld", getEntities: (o) => ents.filter((e) => !e.gone && (!o.type || e.typeId === o.type) && Math.hypot(e.location.x - o.location.x, e.location.z - o.location.z) <= o.maxDistance), spawnItem: () => {} };
const beast = (typeId, x) => ({ id: typeId + x, typeId, isValid: true, dimension: dim, location: { x, y: 64, z: 0 }, tame: false, props: {}, fx: [], isOnGround: true, isInWater: true,
  getComponent(k) { if (k === "minecraft:is_tamed") return this.tame ? {} : undefined; if (k === "minecraft:tameable") return { tame: () => true }; return k === "minecraft:health" ? {} : undefined; },
  triggerEvent(e) { events.push(e); if (e === "qol:tamed") this.tame = true; }, setProperty(k, v) { this.props[k] = v; }, getProperty(k) { return this.props[k]; },
  setRotation(r) { this.yaw = r.y; }, applyImpulse(v) { this.shove = v; }, addEffect(n) { this.fx.push(n); }, applyDamage(d) { this.hurt = (this.hurt ?? 0) + d; } });
let head;
const p = { id: "p", typeId: "minecraft:player", dimension: dim, location: { x: 0, y: 64, z: 0 }, sendMessage() {}, getGameMode: () => "survival", getViewDirection: () => ({ x: 1, y: 0, z: 0 }),
  getComponent(k) { if (k === "minecraft:equippable") return { getEquipment: () => head }; if (k === "minecraft:riding" && this.mount) return { entityRidingOn: this.mount }; } };
world.getAllPlayers = () => [p];
const m = beast("qol:mantis", 25); ents.push(m);
W.mantisStep(); ok(events.at(-1) === "qol:watch" && Math.abs(m.yaw - 90) < 1e-6, "far off: she freezes and stares at you");
m.location.x = 7; system.currentTick += 10; W.mantisStep(); ok(events.at(-1) === "qol:pounce" && m.shove.x < -2, "in range: she lunges at you and hunts");
head = new ItemStack(M.HEAD, 1); system.currentTick += 10; W.mantisStep(); ok(events.at(-1) === "qol:roam", "with her kind's head on, she leaves you alone");
const male = beast("qol:mantis_male", 7); ents.push(male); W.mantisStep(); ok(male.shove && events.at(-1) === "qol:pounce", "the male does not care what you wear");
male.gone = true;
for (let i = 0; i < 3; i++) { ents.push({ id: "i" + i, typeId: "minecraft:item", location: { x: 7, y: 64, z: 1 }, getComponent: () => ({ itemStack: new ItemStack("minecraft:beef", 1) }), remove() { this.gone = true; } }); system.currentTick += M.FEED_GAP + 1; M.feedStep(); }
ok(m.tame, "meat while wearing the head tames her");
const cow = beast("minecraft:cow", 10); ents.push(cow); p.mount = m;
M.onSwing({ player: p, swingSource: "Attack" }); ok(cow.hurt === 14, "attack button: the scythes");
M.useReins(p); ok(m.shove.x === 2.6 && m.fx.includes("levitation"), "reins: long lunge with a little lift");
const press = () => M.onJump({ player: p, button: "Jump", newButtonState: "Pressed" });
m.fx = []; press(); ok(m.fx.length === 0, "jump on the ground is the game's own");
m.isOnGround = false; press(); ok(m.fx.includes("levitation"), "a second jump in the air");
m.fx = []; press(); ok(m.fx.length === 0, "only once per flight");
m.isOnGround = true; M.landStep(); m.isOnGround = false; press(); ok(m.fx.length > 0, "again after landing");
const mosa = beast("qol:mosasaur", 2); mosa.tame = true; p.mount = mosa; system.currentTick += 200;
M.useReins(p); ok(mosa.fx.includes("levitation"), "mosasaur leaps from the water");
mosa.fx = []; mosa.isInWater = false; system.currentTick += 200; M.useReins(p); ok(mosa.fx.length === 0, "but not on land");
for (const id of ["mantis", "mantis_male", "mosasaur", "elasmosaur", "hatzegopteryx"]) {
  const e = rd(`${BP}/entities/${id}.json`)["minecraft:entity"], c = rd(`${RP}/entity/${id}.entity.json`)["minecraft:client_entity"].description;
  const bad = Object.values(e.events).flatMap((v) => [v, ...(v.sequence ?? [])]).flatMap((v) => [...(v.add?.component_groups ?? []), ...(v.randomize ?? []).flatMap((r) => r.add.component_groups)]).filter((g) => !e.component_groups[g]);
  ok(!bad.length, `${id}: every group an event adds exists`);
  ok(Object.values(c.textures).every((t) => existsSync(`${RP}/${t}.png`)), `${id}: textures`);
  if (id !== "mantis_male") ok(!!e.component_groups["qol:tamed"]["minecraft:rideable"] && !!M.MOUNTS["qol:" + id], `${id}: rideable, has controls`);
}
ok(existsSync(`${BP}/items/mantis_head.json`) && existsSync(`${RP}/attachables/qol_mantis_head.json`), "the head is an item you can wear");
