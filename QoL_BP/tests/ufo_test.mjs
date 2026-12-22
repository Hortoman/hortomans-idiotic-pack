// 2.8.0: War of the Worlds (mock). Run (from QoL_BP): sh tests/run_tests.sh ufo_test.mjs
import { system, world } from "@minecraft/server";
import fs from "node:fs";
const U = await import("./scripts/ufo.js"); const EV = await import("./scripts/events.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const RP = process.env.QOL_RP, BP = process.env.QOL_BP;
const ents = [], msgs = [];
const mkEnt = (type, loc) => { const e = { id: type + ents.length, typeId: type, isValid: true, location: { ...loc }, tags: [], effects: [], rot: 0, remove() { this.isValid = false; }, teleport(l) { this.location = { ...this.location, ...l }; }, setRotation(r) { this.rot = r.y; }, addTag(t) { this.tags.push(t); }, addEffect(n, d) { this.effects.push(n); } }; ents.push(e); return e; };
const dim = { id: "minecraft:overworld", spawnEntity: (id, loc) => mkEnt(id, loc), getTopmostBlock: () => ({ location: { y: 63 }, isLiquid: false, typeId: "minecraft:grass_block" }), getPlayers: ({ location, maxDistance }) => players.filter((p) => Math.hypot(p.location.x - location.x, p.location.z - location.z) <= maxDistance), getEntities: ({ type }) => ents.filter((e) => e.isValid && e.typeId === type), spawnParticle() {} };
const mkP = (id, x, y, z) => ({ id, typeId: "minecraft:player", location: { x, y, z }, dimension: dim, isValid: true, effects: [], sent: msgs, getGameMode: () => "survival", getComponent: () => ({ currentValue: 20 }), sendMessage: (m) => msgs.push(m), playSound() {}, addEffect(n) { this.effects.push(n); }, removeEffect(n) { this.effects = this.effects.filter((x) => x !== n); }, teleport(l) { this.location = { ...this.location, ...l }; this.tp = l; } });
const players = [mkP("p1", 0, 64, 0)], p = players[0];
world.getAllPlayers = () => players; world.getDimension = () => dim; world.playSound = () => {}; world.getTimeOfDay = () => 15000;
let ended = 0; system.currentTick = 1000;

// ---- files: heights match the generator, entities exist
const geo = JSON.parse(fs.readFileSync(RP + "/models/entity/qol_ufo_beam.geo.json"))["minecraft:geometry"][0];
const cubes = geo.bones[0].cubes;
ok(Math.abs(cubes[0].size[1] - (U.ALT - U.BEAM_TOP) * 16) < 0.01 && cubes[0].size[0] / 32 === U.BEAM_R, "beam geometry height and radius match ufo.js (" + cubes[0].size[1] + " px)");
ok(cubes.length === 2 && cubes[1].size[0] < cubes[0].size[0], "beam = outer glow + inner core");
for (const f of ["entity/ufo.entity.json", "entity/ufo_beam.entity.json", "models/entity/qol_ufo.geo.json", "textures/entity/qol_ufo.png", "textures/entity/qol_ufo_beam.png"]) ok(fs.existsSync(RP + "/" + f), "RP has " + f);
for (const f of ["entities/ufo.json", "entities/ufo_beam.json"]) { const j = JSON.parse(fs.readFileSync(BP + "/" + f)); ok(j["minecraft:entity"].components["minecraft:physics"].has_gravity === false && j["minecraft:entity"].components["minecraft:persistent"], f + ": no gravity, persistent"); }
ok(EV.EVENT_IDS.includes("war_of_the_worlds") && EV.eventTitle("war_of_the_worlds") === "War of the Worlds", "the event is registered");

// ---- the event
ok(U.ufoEvent.start(p, () => ended++) === true && ents.length === 2, "start spawns the saucer and the beam");
const ufo = ents[0], beam = ents[1];
const dist = Math.hypot(ufo.location.x - 0, ufo.location.z - 0);
ok(ufo.typeId === "qol:ufo" && beam.typeId === "qol:ufo_beam" && dist >= 22 && dist <= 34.8, "saucer " + dist.toFixed(1) + " blocks away");
ok(ufo.location.y === 64 + U.ALT && beam.location.y === 64 && ufo.location.x === beam.location.x, "saucer " + U.ALT + " up, beam on the ground under it");
ok(U.ufoEvent.active(p), "active");
const T0 = 1000; const run = (a, b) => { for (let t = a; t <= b; t++) { system.currentTick = t; U.ufoTick(t); } };
run(T0 + 1, T0 + 50);
ok(!ents.some((e) => e.typeId.startsWith("qol:alien")), "no aliens before the first wave delay");
ok(Math.abs(ufo.rot - (-Math.atan2(0 - ufo.location.x, 0 - ufo.location.z) * 180 / Math.PI)) < 0.001, "the saucer faces the player");
run(T0 + 51, T0 + 100 + 1);
ok(ents.filter((e) => e.isValid && e.typeId.startsWith("qol:alien")).length === 1, "aliens leave the saucer one at a time");
const first = ents.find((e) => e.typeId.startsWith("qol:alien")), y0 = first.location.y;
run(T0 + 102, T0 + 100 + U.DROP_EVERY * 3 + 2);
let al = () => ents.filter((e) => e.isValid && e.typeId.startsWith("qol:alien"));
ok(al().length === U.WAVES[0].length && al().every((e) => e.tags.includes("qol_event")), "wave 1 drops: " + al().length + " aliens, tagged");
ok(al().every((e) => e.location.x === beam.location.x && e.location.z === beam.location.z) && first.location.y < y0 && first.location.y > 64, "they ride down the middle of the beam (" + (y0 - first.location.y).toFixed(2) + " blocks so far, not landed)");
run(T0 + 100 + U.DROP_EVERY * 3 + 3, T0 + 100 + U.DROP_EVERY * 3 + 100);
ok(al().every((e) => e.location.y === 64), "all land softly on the ground under the beam");
run(T0 + 106, T0 + 400); ok(al().length === U.WAVES[0].length, "no second wave while the first still stands (until the forced gap)");
for (const e of al()) e.isValid = false; run(T0 + 401, T0 + 460);
ok(al().length === U.WAVES[1].length, "field cleared: wave 2 comes (" + al().length + ")");
// forced wave after FORCE_GAP even if nobody dies
run(T0 + 421, T0 + 421 + U.FORCE_GAP + 5); ok(al().length > U.WAVES[1].length, "wave 3 is forced after a minute");

// ---- the secret: stand in the beam
const bx = beam.location.x, bz = beam.location.z;
const q = mkP("p2", bx + 0.3, 64, bz); players.push(q);
const lift0 = system.currentTick;
run(lift0 + 1, lift0 + U.HOLD_TICKS - 3); ok(!q.effects.includes("levitation"), "standing in the beam for less than " + U.HOLD_TICKS + " ticks: nothing yet (secret)");
run(lift0 + U.HOLD_TICKS - 2, lift0 + U.HOLD_TICKS + 3); ok(q.effects.includes("levitation"), "after " + U.HOLD_TICKS + " ticks the beam lifts him (levitation)");
q.location.y = 64 + U.ALT - U.BEAM_TOP; run(lift0 + U.HOLD_TICKS + 4, lift0 + U.HOLD_TICKS + 8);
ok(q.effects.includes("blindness") && q.effects.includes("nausea") && !q.effects.includes("levitation") && q.tp, "at the top: blind, sick, set down somewhere");
const away = Math.hypot(q.tp.x - bx, q.tp.z - bz); ok(away >= 24.9 && away <= 45.5, "put down " + away.toFixed(0) + " blocks from the beam");
ok(msgs.some((m) => /wake up/.test(m)), "he is told he woke up");
// a passer-by who steps out in time is not taken
const r = mkP("p3", bx + 5, 64, bz); players.push(r); run(system.currentTick + 1, system.currentTick + 100); ok(!r.effects.includes("levitation"), "outside the beam nothing happens");

// ---- the end: all waves dead
const waveIdx = () => U.WAVES.length;
let guard = 0; while (U.ufoEvent.active(p) && guard++ < 40) { for (const e of al()) e.isValid = false; run(system.currentTick + 1, system.currentTick + 220); if (!beam.isValid) break; }
ok(!beam.isValid, "after the last wave the beam goes out");
ok(ents.filter((e) => e.typeId.startsWith("qol:alien")).length >= waveIdx() + 2, "all " + waveIdx() + " waves were dropped");
run(system.currentTick + 1, system.currentTick + 100);
ok(!ufo.isValid && !U.ufoEvent.active(p) && ended === 1, "the saucer rose away, the event ended once");
ok(msgs.some((m) => /sky is empty/.test(m)), "end line");
// orphans: a saucer nobody owns is removed by the sweep
const orphan = mkEnt("qol:ufo", { x: 0, y: 90, z: 0 }); run(Math.ceil(system.currentTick / 100) * 100 + 100, Math.ceil(system.currentTick / 100) * 100 + 100); ok(!orphan.isValid, "orphan saucer removed by the sweep");
// owner leaves mid-event: everything is cleaned
ended = 0; players.splice(1); system.currentTick = 90000; ok(U.ufoEvent.start(p, () => ended++), "second event starts"); const u2 = ents[ents.length - 2], b2 = ents[ents.length - 1];
players.length = 0; run(90001, 90003); ok(!u2.isValid && !b2.isValid && ended === 1, "owner gone: saucer and beam removed");
// 2.9.0: with a Mars dimension the abduction ends there
const mars = { id: "qol:mars", getBlock: () => ({}), runCommand() {} };
world.getDimension = (id) => (id === "qol:mars" ? mars : dim);
const dyn = {}, a = mkP("p9", 0, 64, 0); Object.assign(a, { getDynamicProperty: (k) => dyn[k], setDynamicProperty: (k, v) => { dyn[k] = v; }, runCommand() {} });
players.push(a); system.currentTick = 200000; msgs.length = 0; ok(U.ufoEvent.start(a, () => {}), "third event starts");
const b3 = ents[ents.length - 1]; a.location = { x: b3.location.x, y: 64, z: b3.location.z };
run(200001, 200000 + U.HOLD_TICKS + 5); a.location.y = 64 + U.ALT - U.BEAM_TOP; run(200000 + U.HOLD_TICKS + 6, 200000 + U.HOLD_TICKS + 10);
const home = JSON.parse(dyn["qol:mars_home"] || "{}");
ok(msgs.some((m) => /takes off with you/.test(m)) && home.y === 64 && home.d === "minecraft:overworld", "with Mars: the abductee is taken there, home is on the ground by the saucer");
process.exit(fails ? 1 : 0);
