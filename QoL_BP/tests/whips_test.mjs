// 2.29.0 (mock only): the sting lands late and is seen; whip spider / whip scorpion grab, spray, lunge and climb; trilobite and astronaut files; Mars spawner.
import { readFileSync, existsSync } from "node:fs";
import { world, system } from "@minecraft/server";
const S = await import("./scripts/scorpion.js");
const M = await import("./scripts/mounts.js");
const W = await import("./scripts/whips.js");
const A = await import("./scripts/astronauts.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const ents = [], particles = [], sounds = [], bar = [];
const dim = { id: "minecraft:overworld", getEntities: (o) => ents.filter((e) => !o.type || e.typeId === o.type), getBlockFromRay: () => undefined,
  spawnParticle: (id) => particles.push(id), playSound: (id) => sounds.push(id), spawnEntity(t, at) { const e = mob("sp" + ents.length, t, 20, at.x, at.z); ents.push(e); return e; } };
function mob(id, type, hp, x = 3, z = 0) {
  return { id, typeId: type, isValid: true, location: { x, y: 64, z }, hurt: 0, fx: [], props: {}, dimension: dim, tamed: false, immune: 0,
    getComponent(k) { if (k === "minecraft:health") return { effectiveMax: hp }; if (k === "minecraft:is_tamed") return this.tamed ? {} : undefined; },
    applyDamage(d) { if (this.immune > 0) { this.immune--; return false; } this.hurt += d; return true; }, addEffect(n) { this.fx.push(n); }, teleport(p) { this.at = p; },
    setProperty(k, v) { this.props[k] = v; }, getRotation: () => ({ x: 0, y: 0 }) };
}
const sc = mob("s", S.SCORPION, 80, 0), golem = mob("g", "minecraft:iron_golem", 100);
system.currentTick = 1000;
ok(S.sting(sc, golem) && golem.hurt === 0 && sc.props["qol:sting"] === true, "the tail goes over first");
system.currentTick += S.STRIKE_AT; S.holdStep(); ok(golem.hurt === S.STING && golem.fx.includes("poison") && particles.includes("minecraft:critical_hit_emitter") && sounds.includes("random.bowhit"), "then it hits, with sparks and a sound");
ok(!S.sting(sc, golem), "recharging is reported");
system.currentTick += 200; golem.hurt = 0; golem.immune = 1; S.sting(sc, golem); for (let i = 0; i < 10; i++) { system.currentTick += 2; S.holdStep(); }
ok(golem.hurt === S.STING, "a sting swallowed by hurt immunity is tried again");
system.currentTick += 200; ok(S.sting(sc, undefined) && sc.props["qol:sting"] === true, "a stab at the air still animates");
const uro = mob("u", S.URO, 60, 0), pig = mob("pig", "minecraft:pig", 10);
system.currentTick += 200; S.attack(uro, pig); ok(S.held.has("pig"), "a whip scorpion grabs a pig");
system.currentTick += 2; S.holdStep(); ok(pig.at && Math.abs(pig.at.z - S.GRAB[S.URO].fwd) < 0.01, "held closer than the scorpion holds");
system.currentTick += 20; S.holdStep(); ok(pig.hurt === S.GRAB[S.URO].squeeze && !pig.fx.includes("poison"), "squeezed, no sting (it has none)");
ok(S.GRAB[S.URO].squeeze > S.SQUEEZE && S.SQUEEZE > S.GRAB[S.AMBLY].squeeze, "whip scorpion > scorpion > whip spider");
ok(!S.grabbable(mob("a", S.AMBLY, 36)) && !S.grabbable(uro), "grabbers do not grab each other");
system.currentTick += 500; S.holdStep(); golem.hurt = 0; golem.location = { x: 0, y: 64, z: 3 }; golem.immune = 0;
const rider = mob("p", "minecraft:player", 20, 0); ents.length = 0; ents.push(golem, rider);
ok(W.spray(uro, { x: 0, y: 0, z: 1 }, (v) => v !== rider), "the spray goes");
ok(uro.props["qol:sting"] === true && !W.spray(uro, { x: 0, y: 0, z: 1 }, () => true), "and recharges");
for (let i = 0; i < 20; i++) { system.currentTick++; W.sprayStep(); }
ok(golem.hurt === W.SPRAY_DAMAGE && golem.fx.includes("poison") && particles.includes("qol:venom") && rider.hurt === 0 && uro.props["qol:sting"] === false, "poisons what is ahead once, not the rider");
// climbing under a rider
const amb = mob("am", S.AMBLY, 36, 0); amb.tamed = true; amb.isOnGround = true;
const p = { id: "p", typeId: "minecraft:player", location: { x: 0, y: 64, z: 0 }, dimension: dim, getViewDirection: () => ({ x: 0, y: 0, z: 1 }), sendMessage() {},
  inputInfo: { getMovementVector: () => ({ x: 0, y: push }) }, getComponent: (k) => (k === "minecraft:riding" ? { entityRidingOn: amb } : undefined) };
let push = 1, wall = true; world.getAllPlayers = () => [p]; dim.getBlockFromRay = () => (wall ? {} : undefined);
M.climbStep(); ok(amb.fx.includes("levitation"), "pushing into a wall climbs it");
amb.fx = []; push = 0; M.climbStep(); ok(amb.fx.join() === "slow_falling", "letting go of the stick hangs on");
amb.fx = []; wall = false; push = 1; M.climbStep(); ok(!amb.fx.length, "open ground: nothing");
ok(M.MOUNTS[S.AMBLY].lunge < M.LUNGE, "its lunge is weaker than the solifuge's");
// Mars
ents.length = 0; const mars = { ...dim, id: "qol:mars" }; const m = { dimension: mars, location: { x: 100000, y: 70, z: 100000 } }; world.getAllPlayers = () => [m];
for (let i = 0; i < 30; i++) A.astronautStep(() => 0.2, () => true);
ok(ents.length === A.CAP && ents.every((e) => e.typeId.startsWith("qol:astronaut_")), "a few astronauts, never a crowd");
m.dimension = dim; ents.length = 0; A.astronautStep(() => 0.2, () => true); ok(ents.length === 0, "none off Mars");
// files
for (const id of ["amblypygid", "uropygid", "trilobite", "astronaut_husk", "astronaut_parched"]) {
  const e = rd(`${BP}/entities/${id}.json`)["minecraft:entity"], c = rd(`${RP}/entity/${id}.entity.json`)["minecraft:client_entity"].description;
  ok(e.description.identifier === `qol:${id}` && c.identifier === `qol:${id}`, `${id}: both halves`);
  const own = Object.values(c.textures).filter((t) => t.includes("/qol_")); ok(own.length && own.every((t) => existsSync(`${RP}/${t}.png`)), `${id}: textures`);
  const bones = rd(`${RP}/models/entity/${id}.geo.json`)["minecraft:geometry"][0].bones; ok(bones.every((b) => !b.parent || bones.some((x) => x.name === b.parent)), `${id}: bones joined`);
}
for (const id of ["amblypygid", "uropygid"]) {
  const e = rd(`${BP}/entities/${id}.json`)["minecraft:entity"], c = rd(`${RP}/entity/${id}.entity.json`)["minecraft:client_entity"].description, an = rd(`${RP}/animations/${id}.animation.json`).animations;
  ok(Object.values(c.textures).length === 3 && !!e.component_groups["qol:tamed"]["minecraft:rideable"] && e.components["minecraft:type_family"] === undefined && e.component_groups["qol:wild"]["minecraft:type_family"].family.includes("arthropod"), `${id}: three colours, rideable, arthropod`);
  ok(Object.values(c.animations).every((a) => an[a]), `${id}: animations exist`);
}
ok(rd(`${BP}/entities/trilobite.json`)["minecraft:entity"].components["minecraft:rideable"] === undefined, "the trilobite is nobody's mount");
for (const k of ["husk", "parched"]) {
  const c = rd(`${RP}/entity/astronaut_${k}.entity.json`)["minecraft:client_entity"].description;
  ok(c.geometry.default.startsWith(k === "husk" ? "geometry.zombie.husk" : "geometry.parched") && c.render_controllers.includes("controller.render.qol_suit"), `${k}: the vanilla mob inside, the suit on top`);
}
