// 2.28.0: the giant scorpion (mock only): grab the small, only hurt the big, poison; tame by soul lantern + spider eyes at night; files agree.
import { readFileSync, existsSync } from "node:fs";
import { world, system, ItemStack } from "@minecraft/server";
const S = await import("./scripts/scorpion.js");
const M = await import("./scripts/mounts.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const rd0 = rd(`${BP}/entities/scorpion.json`)["minecraft:entity"];
const mob = (id, type, hp, x = 3) => ({ id, typeId: type, isValid: true, location: { x, y: 64, z: 0 }, hurt: 0, fx: [], at: null, props: {},
  getComponent: (k) => (k === "minecraft:health" ? { effectiveMax: hp } : undefined), applyDamage(d) { this.hurt += d; }, addEffect(n) { this.fx.push(n); }, teleport(p) { this.at = p; },
  setProperty(k, v) { this.props[k] = v; }, getRotation: () => ({ x: 0, y: 0 }) });
const s = mob("s", S.SCORPION, 80, 0), pig = mob("pig", "minecraft:pig", 10), golem = mob("g", "minecraft:iron_golem", 100);
system.currentTick = 1000;
ok(S.grabbable(pig) && !S.grabbable(golem) && !S.grabbable(mob("o", S.SCORPION, 80)), "grabs the weak, not the big, not its own kind");
S.attack(s, pig); ok(S.held.has("pig") && s.props["qol:strike"] === true, "a pig is grabbed");
system.currentTick += 2; S.holdStep(); ok(pig.at && Math.abs(pig.at.z - 2.6) < 0.01, "held in front of it");
system.currentTick += 20; S.holdStep(); system.currentTick += S.STRIKE_AT; S.holdStep(); ok(pig.hurt === S.SQUEEZE + S.STING && pig.fx.includes("poison"), "squeezed and stung");
system.currentTick += S.HOLD; S.holdStep(); ok(!S.held.has("pig"), "let go");
system.currentTick += 200; S.holdStep(); S.attack(s, golem); system.currentTick += S.STRIKE_AT; S.holdStep(); ok(!S.held.has("g") && golem.hurt === S.STING && golem.fx.includes("poison"), "a golem is only hurt and poisoned");
S.attack(s, golem); ok(golem.hurt === S.STING, "its own damage does not echo");
ok(S.STING < 6 && S.CRUSH_BIG === 6, "the sting is weaker than the pinch");
golem.hurt = 0; system.currentTick += 200; S.attack(s, golem, true, false); ok(golem.hurt === S.CRUSH_BIG, "ridden pincers alone on something too big");
ok(!!rd0.component_groups["qol:follow"]["minecraft:movement"], "follow restores movement");
// taming
const ents = [], events = [], msgs = [];
const dim = { getEntities: (o) => ents.filter((e) => !e.gone && (!o.type || e.typeId === o.type)), spawnItem() {} };
const wild = { ...mob("w", S.SCORPION, 80, 3), dimension: dim, tame: false,
  getComponent(k) { if (k === "minecraft:is_tamed") return this.tame ? {} : undefined; if (k === "minecraft:tameable") return { tame: () => true }; }, triggerEvent(e) { events.push(e); if (e === "qol:tamed") this.tame = true; } };
let held = "minecraft:air";
const p = { id: "p", typeId: "minecraft:player", location: { x: 0, y: 64, z: 0 }, selectedSlotIndex: 0, sendMessage: (m) => msgs.push(m), dimension: dim,
  getComponent: (k) => (k === "minecraft:inventory" ? { container: { getItem: () => ({ typeId: held }) } } : undefined) };
world.getAllPlayers = () => [p]; let tod = 1000; world.getTimeOfDay = () => tod;
ents.push(wild, { id: "i", typeId: "minecraft:item", location: { x: 3, y: 64, z: 1 }, gone: false, getComponent: () => ({ itemStack: { typeId: "minecraft:spider_eye", amount: 1 } }), remove() { this.gone = true; } });
M.feedStep(); ok(events.length === 0 && msgs.length === 0, "spider eyes alone do nothing");
held = "minecraft:soul_lantern"; M.feedStep(); ok(events.length === 0, "nor the lantern by day");
tod = 15000; for (let i = 0; i < 3; i++) { if (i) ents.push({ ...ents[1], id: "i" + i, gone: false, remove() { this.gone = true; } }); system.currentTick += M.FEED_GAP + 1; M.feedStep(); }
ok(events.includes("qol:calm") && wild.tame, "lantern at night + three spider eyes tame it");
const e = rd(`${BP}/entities/scorpion.json`)["minecraft:entity"], c = rd(`${RP}/entity/scorpion.entity.json`)["minecraft:client_entity"].description;
ok(e.components["minecraft:health"].value === 80 && !!e.component_groups["qol:tamed"]["minecraft:rideable"], "tanky and rideable");
ok(Object.values(c.textures).every((t) => existsSync(`${RP}/${t}.png`)) && Object.keys(c.textures).length === 3, "three textures");
const anim = rd(`${RP}/animations/scorpion.animation.json`).animations; ok(Object.values(c.animations).every((a) => anim[a]), "animations exist");
