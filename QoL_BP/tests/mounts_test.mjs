// 2.27.0: the solifuge (mock only): thrown meat tames it, crouch-tap waits, it bites while ridden; files agree with each other.
import { readFileSync, existsSync } from "node:fs";
import { world, system, ItemStack } from "@minecraft/server";
const M = await import("./scripts/mounts.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const ents = [], msgs = [], events = [];
const dim = { getEntities: (o) => ents.filter((e) => !e.gone && (!o.type || e.typeId === o.type) && (!o.families || e.family === "monster") && Math.hypot(e.location.x - o.location.x, e.location.z - o.location.z) <= o.maxDistance), spawnItem: (s, l) => ents.push(item(s, l)) };
const item = (stack, location) => ({ id: "i" + Math.random(), typeId: "minecraft:item", location, getComponent: () => ({ itemStack: stack }), remove() { this.gone = true; } });
let owner;
const soli = { id: "s", typeId: "qol:solifuge", isValid: true, dimension: dim, location: { x: 3, y: 64, z: 0 }, tame: false, props: {},
  getComponent(k) { if (k === "minecraft:is_tamed") return this.tame ? {} : undefined; if (k === "minecraft:tameable") return { tame: (p) => { owner = p.id; return true; } }; },
  triggerEvent(e) { events.push(e); if (e === "qol:tamed") this.tame = true; }, setProperty(k, v) { this.props[k] = v; }, getProperty(k) { return this.props[k]; } };
const p = { id: "p", typeId: "minecraft:player", location: { x: 0, y: 64, z: 0 }, dimension: dim, sendMessage: (m) => msgs.push(m), mount: undefined, getViewDirection: () => ({ x: 1, y: 0, z: 0 }),
  getComponent(k) { return k === "minecraft:riding" && this.mount ? { entityRidingOn: this.mount } : undefined; } };
world.getAllPlayers = () => [p]; ents.push(soli);
ents.push(item(new ItemStack("minecraft:beef", 3), { x: 3, y: 64, z: 1 }));
M.feedStep(); ok(events.includes("qol:calm") && !soli.tame && msgs.length === 0, "meat calms it; nothing is eaten until you have been still");
p.location = { x: 2, y: 64, z: 0 }; system.currentTick += 80; M.feedStep(); ok(msgs.length === 0, "moving: it does not eat");
for (let i = 0; i < 3; i++) { system.currentTick += M.FEED_GAP + 1; M.feedStep(); }
ok(soli.tame && owner === "p" && events.includes("qol:tamed"), "three pieces of meat while still tame it");
ok(ents.filter((e) => e.typeId === "minecraft:item" && !e.gone).length === 0, "the three pieces are gone");
M.initMounts();
const before = { target: soli, player: p, cancel: false }; p.isSneaking = true; globalThis.__fire("before", "playerInteractWithEntity", before); system.__flush();
ok(before.cancel && soli.props["qol:waiting"] === true && events.at(-1) === "qol:wait", "crouch + tap: it waits");
const zombie = { id: "z", typeId: "minecraft:zombie", family: "monster", isValid: true, location: { x: 5, y: 64, z: 0 }, hurt: 0, getComponent: () => undefined, applyDamage(d) { this.hurt += d; } };
ents.push(zombie); M.rideStep(); ok(zombie.hurt === 0, "no rider, no script bite");
p.mount = soli; system.currentTick += 20; M.rideStep(); ok(zombie.hurt === 4 && soli.props["qol:strike"] === true, "ridden: it bites the monster in front");
M.rideStep(); ok(zombie.hurt === 4, "not faster than its jaws");
p.getViewDirection = () => ({ x: -1, y: 0, z: 0 }); system.currentTick += 20; M.rideStep(); ok(zombie.hurt === 4, "not the one behind you");
const e = rd(`${BP}/entities/solifuge.json`)["minecraft:entity"], c = rd(`${RP}/entity/solifuge.entity.json`)["minecraft:client_entity"].description;
ok(e.components["minecraft:movement"].value >= 0.33 && !!e.component_groups["qol:tamed"]["minecraft:rideable"], "fast and rideable");
ok([0, 1, 2].every((i) => e.component_groups[`qol:v${i}`]), "three random variants");
for (const [k, g] of Object.entries(c.geometry)) {
  const geo = rd(`${RP}/models/entity/solifuge_${k}.geo.json`)["minecraft:geometry"][0];
  ok(geo.description.identifier === g && existsSync(`${RP}/textures/entity/qol_solifuge_${k}.png`), `variant ${k}: model and texture`);
}
const anim = rd(`${RP}/animations/solifuge.animation.json`).animations; ok(Object.values(c.animations).every((a) => anim[a]), "animations exist");
const q = rd(`${RP}/models/entity/ant_queen.geo.json`)["minecraft:geometry"][0].bones.map((b) => b.name);
ok(q.includes("leg0") && q.includes("jaw") && q.includes("mandR"), "queen 2: legs, jaw, mandibles");
