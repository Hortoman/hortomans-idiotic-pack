// 2.114.0: any gun for a pet gun alien; sparks off a wall; where the guns aim; the Tantalum Upgrade. Mock only.
import { system, world } from "@minecraft/server";
import fs from "node:fs";
import * as P from "./scripts/pet_guns.js";
import { PET, normal } from "./scripts/lasers.js";
import { GUNS } from "./scripts/lasergun.js";
import { scorch, chip } from "./scripts/gun_feel.js";
import { eyeOf, setLift } from "./scripts/util.js";
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const B = process.env.QOL_BP, R = `${process.env.PACK_ROOT}/QoL_RP`, json = (f) => JSON.parse(fs.readFileSync(f, "utf8"));
const due = []; system.runTimeout = (f, n = 1) => { due.push([system.currentTick + n, f]); return due.length; }; system.run = (f) => f();
const tick = (k) => { while (k--) { system.currentTick++; for (let i = 0; i < due.length; i++) if (due[i][0] <= system.currentTick) { const [[, f]] = due.splice(i--, 1); f(); } } };
let dust = [], drops = [], inRay = [], wall;
const dim = { id: "minecraft:overworld", runCommand() {}, getBlock: () => undefined, getPlayers: () => [], getEntities: () => [], spawnParticle: (id, at) => dust.push([id, at]), spawnItem: (i, at) => drops.push(i), playSound() {}, spawnEntity: () => ({ setRotation() {}, setProperty() {}, remove() {} }), getBlockFromRay: () => wall, getEntitiesFromRay: () => inRay };
const fam = (f) => ({ hasTypeFamily: (x) => f.includes(x) });
const alien = (id, tamed = true, owner = "p") => { const d = {}, e = { id, typeId: "qol:alien_gun", isValid: true, dimension: dim, location: { x: 0, y: 64, z: 0 }, props: {}, getDynamicProperty: (k) => d[k], setDynamicProperty: (k, v) => { d[k] = v; }, setProperty: (k, v) => { e.props[k] = v; }, getComponent: (c) => c === "minecraft:type_family" ? fam(tamed ? ["qol_alien", "qol_tamed"] : ["qol_alien"]) : c === "minecraft:tameable" ? { tamedToPlayerId: owner } : undefined }; return e; };
const slots = Array(9).fill(undefined), p = { id: "p", typeId: "minecraft:player", selectedSlotIndex: 0, isSneaking: false, dimension: dim, onScreenDisplay: { setActionBar() {} }, getComponent: () => ({ container: { size: 9, getItem: (i) => slots[i], setItem: (i, v) => { slots[i] = v; } } }) };
const gun = (id) => ({ typeId: id, getDynamicProperty: () => undefined }), tap = (e) => { const ev = { target: e, player: p, itemStack: slots[0], cancel: false }; globalThis.__fire("before", "playerInteractWithEntity", ev); return ev.cancel; };
P.initPetGuns(); const a = alien("a"), N = P.LIST.length;
slots[0] = gun("qol:laser_rifle_gold"); ok(tap(a) && !slots[0] && P.gunOf(a).id === "qol:laser_rifle_gold" && a.props["qol:gun"] === P.LIST.indexOf("qol:laser_rifle_gold") + 1, "he takes the rifle out of your hand and holds it");
slots[0] = gun("qol:nailgun_iron"); tap(a); ok(slots[0]?.typeId === "qol:laser_rifle_gold" && P.gunOf(a).id === "qol:nailgun_iron", "another gun: you get the first one back");
slots[0] = undefined; ok(!tap(a), "an empty hand only makes him sit"); p.isSneaking = true; ok(tap(a) && slots[0]?.typeId === "qol:nailgun_iron" && !P.gunOf(a) && a.props["qol:gun"] === 0, "crouching it takes the gun back, and he has his own again"); p.isSneaking = false;
slots[0] = gun("qol:laser_gun_iron"); ok(!tap(alien("wild", false)) && !tap(alien("other", true, "q")) && slots[0], "a wild one and somebody else's take nothing"); slots[0] = { typeId: "minecraft:bread" }; ok(!tap(a), "bread is no gun");
// he shoots
const foe = (hits = []) => { const e = { id: "z", typeId: "minecraft:zombie", isValid: true, dimension: dim, hits, location: { x: 8, y: 64, z: 0 }, getHeadLocation: () => ({ x: 8, y: 65.7, z: 0 }), addEffect() {}, getComponent: (c) => c === "minecraft:health" ? { currentValue: 500, effectiveMax: 500 } : c === "minecraft:type_family" ? fam(["monster"]) : undefined, applyDamage: (n) => { hits.push(n); return true; } }; return e; }, from = { x: 0, y: 64.4, z: 0 };
ok(PET.fire === P.fire && P.fire(a, dim, foe(), from) === false, "without a gift he shoots his own little gun");
for (const id of P.LIST) { const e = alien("s" + id); slots[0] = gun(id); tap(e); const z = foe(); inRay = [{ entity: z, distance: 8 }]; system.currentTick += 500; const r = P.fire(e, dim, z, from); tick(12); const sum = z.hits.reduce((x, y) => x + y, 0), g = GUNS[id]; if (!(r === true && z.hits.length && sum >= g.damage)) ok(false, `${id}: ${z.hits}`); } ok(true, `all ${N} guns shoot in his hand`);
{ const e = alien("m"); slots[0] = gun("qol:laser_gun_iron"); tap(e); inRay = [{ entity: p, distance: 3 }]; p.applyDamage = () => ok(false, "he shot you"); wall = { block: { location: { x: 9, y: 64, z: 0 } }, faceLocation: { x: 0, y: 0.5, z: 0 }, face: "West" }; dust = []; system.currentTick += 500; const z = foe(); P.fire(e, dim, z, from); ok(!z.hits.length && dust.some(([id]) => id === "qol:gun_chip"), "never at you; and on a wall it strikes sparks"); globalThis.__fire("after", "entityDie", { deadEntity: e }); ok(drops.at(-1)?.typeId === "qol:laser_gun_iron", "dying he lets it fall"); }
{ const { BODIES_OF_LIMBS, shoot } = await import("./scripts/lasers.js"); let felt = 0; const b = { owns: () => false, meet: () => ({ dist: 6, e: { id: "boss", struck: (n) => { felt += n; } } }) }; BODIES_OF_LIMBS.add(b); inRay = []; wall = undefined; const e = alien("limb"); slots[0] = gun("qol:laser_gun_iron"); tap(e); system.currentTick += 500; P.fire(e, dim, foe(), from); ok(felt >= 6, "a pet's shot hurts a boss made of limbs: " + felt); felt = 0; shoot(dim, from, { x: 1, y: 0, z: 0 }, { shooter: alien("w", false), damage: 1 }); ok(felt === 0, "a wild one's does not"); BODIES_OF_LIMBS.delete(b); }
// the pictures of them
{ const q = json(`${B}/entities/alien_gun.json`)["minecraft:entity"].description.properties["qol:gun"], rc = json(`${R}/render_controllers/qol_alien_gun.json`).render_controllers["controller.render.qol_pet_gun"].arrays, c = json(`${R}/entity/alien_gun.entity.json`)["minecraft:client_entity"].description, geo = new Set(json(`${R}/models/entity/qol_pet_guns.geo.json`)["minecraft:geometry"].map((g) => g.description.identifier));
  ok(q.range[1] === N && rc.geometries["Array.guns"].length === N && rc.textures["Array.skins"].length === N, "property, models and pictures know all of them");
  ok(P.LIST.every((id, i) => c.textures["pet" + (i + 1)].endsWith("/" + id.replace("qol:", "qol_")) && geo.has(c.geometry[rc.geometries["Array.guns"][i].replace("Geometry.", "")])), "and each number shows its own gun"); }
// sparks off a wall
dust = []; scorch(dim, { x: 5, y: 65, z: 0 }, normal("West"), "blue"); ok(dust.some(([id, at]) => id === "qol:gun_chip" && at.x < 5) && dust.some(([id]) => id === "qol:gun_scorch"), "a shot at a wall: a mark on it, and bits that fly off in front of it");
dust = []; chip(dim, { x: 5, y: 65, z: 0 }, undefined, "blue"); ok(dust.length >= 2, "even if the game does not say which face");
// the aim
const head = { getHeadLocation: () => ({ x: 1, y: 65.52, z: 2 }) }; ok(Math.abs(eyeOf(head).y - 65.62) < 1e-9 && eyeOf(head).x === 1, "the guns shoot from the camera, 1.62 above the feet"); setLift(() => 2); ok(eyeOf(head).y === 65.52, "and the setting moves it");
for (const f of ["lasergun", "lasers", "nailgun", "chainsword"]) ok(!/player\.getHeadLocation\(\), (v|dir)\b/.test(fs.readFileSync(`${B}/scripts/${f}.js`, "utf8")), f + " aims from there");
// the Tantalum Upgrade: as plain an item as the tantalum itself
ok(!json(`${B}/items/tantalum_upgrade.json`)["minecraft:item"].components["minecraft:tags"], "no tag of the game's own on the upgrade");
for (const [k, n] of [["helmet", 3], ["chestplate", 8], ["leggings", 6], ["boots", 3]]) ok(json(`${B}/items/martian_exo_${k}.json`)["minecraft:item"].components["minecraft:wearable"].protection === n, `exo ${k}: ${n} points, as diamond`);
// the suit has volume: models on the man's own bones, inside their sheet
for (const k of ["helmet", "chestplate", "leggings", "boots"]) { const a = json(`${R}/attachables/qol_martian_exo_${k}.json`)["minecraft:attachable"].description, g = json(`${R}/models/entity/qol_martian_exo_${k}.geo.json`)["minecraft:geometry"][0], W = g.description.texture_width, H = g.description.texture_height; ok(a.geometry.default === g.description.identifier && g.bones.every((b) => ["head", "body", "rightArm", "leftArm", "rightLeg", "leftLeg"].includes(b.name) && b.cubes.every((c) => Object.values(c.uv).every(({ uv: [x, y], uv_size: [w, h] }) => Math.min(x, x + w) >= 0 && Math.max(x, x + w) <= W && y >= 0 && y + h <= H))), `exo ${k}: raised plates, ${g.bones.flatMap((b) => b.cubes).length} boxes`); }
console.log(fails ? `${fails} FAIL` : "ALL OK"); process.exit(fails ? 1 : 0);
