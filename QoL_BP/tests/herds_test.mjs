// Travelling herds (herds.js): off by default and then nothing happens; a road worked out from the day; real near a player, a number again further off, the same animal when it comes back; never two of one; what is somebody's is never taken.
import { world } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const H = await import("./scripts/herds.js"), E = await import("./scripts/ecosystem.js");
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const w = new World(), p = mkPlayer("p", w, 0, 0); globalThis.__dim = w;
let day = 10, saves = 0; const write = world.setDynamicProperty; world.setDynamicProperty = (k, v) => { if (k === "qol:herds") saves++; write(k, v); };
world.getAllPlayers = () => [p]; world.getAbsoluteTime = () => day * 24000;
// what the mock's animals lack: health, properties, marks
const make = w.spawnEntity.bind(w);
w.spawnEntity = (id, at) => { const e = make(id, at), hp = { currentValue: 40, effectiveMax: 40, setCurrentValue(v) { this.currentValue = v; } }, own = {}, get = e.getComponent.bind(e); e.props = {}; e.has = {};
  return Object.assign(e, { getDynamicProperty: (k) => own[k], setDynamicProperty: (k, v) => { own[k] = v; }, setProperty: (k, v) => { e.props[k] = v; }, getEffects: () => e.effects ?? [], setRotation() {}, getComponent: (n) => (n === "minecraft:health" ? hp : e.has[n] ?? get(n)) }); };
const step = (n = 12) => { for (let i = 0; i < n; i++) H.herdStep(); }, beasts = () => w.ents.filter((e) => e.typeId.startsWith("qol:look_"));
const go = (x, z) => { p.location = { x, y: 64, z }; };
let c = 0; while (!H.herdOf(c, 0)) c++;
while (H.herdOf(c, 0)?.id !== "qol:look_diprotodon_adult" || H.herdOf(c, 0).heads < 30) c++;                  // one that has groups to draw
const herd = H.herdOf(c, 0), at = () => H.whereIs(herd, day), near = (d = 36) => { const q = at(); go(q.x + d, q.z); }, away = () => { let n = c + 4; while (H.herdOf(n, 0)) n++; go((n + 0.5) * H.COUNTRY, H.COUNTRY / 2); };   // a country without a herd of its own

near(); step(); ok(beasts().length === 0 && saves === 0, "off by default: no animal, nothing saved");
H.setHerds(true);
let inside = 0; for (let d = 0; d < 96; d++) { const q = H.whereIs(herd, d); if (Math.floor(q.x / H.COUNTRY) === c && Math.floor(q.z / H.COUNTRY) === 0) inside++; }
ok(inside === 96, "the road stays inside its country"); const a = H.whereIs(herd, 5), b = H.whereIs(herd, 5 + herd.turn);
ok(Math.hypot(a.x - b.x, a.z - b.z) < 0.01 && Math.hypot(a.x - H.whereIs(herd, 6).x, a.z - H.whereIs(herd, 6).z) > 20, `and comes round after ${Math.round(herd.turn)} days`);
let found = 0; for (let i = 0; i < 400; i++) if (H.herdOf(i % 20, Math.floor(i / 20))) found++;
ok(found > 220 && found < 340, `${found} of 400 countries have a herd`);

away(); saves = 0; step(50); ok(beasts().length === 0 && saves === 0, "far from everybody: no animal and no saving");
near(); step(1); ok(w.ents.length === 1, "one animal or one group at most for each look"); step(5);
step(40); ok(beasts().length === H.REAL, `${H.REAL} of ${herd.heads} are real`);
ok(beasts().every((e) => Math.hypot(e.location.x - p.location.x, e.location.z - p.location.z) >= 24), "none appears within 24 blocks");
const first = H.liveHeads().get(`${herd.key}|0`), coat = first.props["qol:look_coat"]; first.getComponent("minecraft:health").setCurrentValue(13);
away(); step(); ok(beasts().length === 0, "everybody gone: numbers again");
near(); step(40); let again = H.liveHeads().get(`${herd.key}|0`);
ok(again !== first && again.getComponent("minecraft:health").currentValue === 13 && again.props["qol:look_coat"] === coat, "the first one is back with its wound and its coat");
again.effects = [{}]; away(); step(); ok(again.isValid && beasts().length === 1, "one under an effect waits until it has passed"); again.effects = []; step(); ok(!again.isValid, "and then goes");

near(); step(40); const named = H.liveHeads().get(`${herd.key}|1`), led = H.liveHeads().get(`${herd.key}|2`), ridden = H.liveHeads().get(`${herd.key}|3`), tame = H.liveHeads().get(`${herd.key}|4`);
named.nameTag = "Rita"; led.has["minecraft:leashable"] = { isLeashed: true }; ridden.has["minecraft:rideable"] = { getRiders: () => [p] }; tame.has["minecraft:is_tamed"] = {};
away(); step(); ok([named, led, ridden, tame].every((e) => e.isValid && !e.hasTag(H.HERD_TAG)), "named, on a lead, ridden, tamed: they stay, and are no longer the herd's");
ok(beasts().length === 4 && H.headsOf(herd, day) === herd.heads - 4, "the herd counts four fewer");
H.comesBack(named); step(); ok(named.isValid, "and never touched again");
near(); step(40); ok(H.liveHeads().size >= 1 && H.liveHeads().size <= 2, "beside those four there is little room in the budget");
[named, led, ridden, tame].forEach((e) => e.remove()); step(40); ok(H.liveHeads().size === H.REAL && ![1, 2, 3, 4].some((s) => H.liveHeads().has(`${herd.key}|${s}`)), "when they are gone others take their places");

const victim = H.liveHeads().get(`${herd.key}|0`); victim.remove(); globalThis.__fire("after", "entityDie", { deadEntity: victim }); H.initHerds(); victim.isValid = false;
globalThis.__fire("after", "entityDie", { deadEntity: victim }); ok(H.headsOf(herd, day) === herd.heads - 5, "a dead one is one head fewer"); day += 6; ok(H.headsOf(herd, day) === herd.heads, "six days later the herd is whole");

// land unloads with an animal on it, and it is met again elsewhere: the old copy must go
near(); step(40); const k = [...H.liveHeads().keys()][0], old = H.liveHeads().get(k); old.isValid = false; step(40); const fresh = H.liveHeads().get(k);
ok(fresh && fresh !== old, "one whose land was unloaded is made again"); old.isValid = true; H.comesBack(old); ok(!old.isValid && fresh.isValid, "its old copy goes when that land comes back");
const twin = w.spawnEntity(herd.id, fresh.location); twin.addTag(H.HERD_TAG); twin.setDynamicProperty("qol:herd_of", fresh.getDynamicProperty("qol:herd_of")); H.comesBack(twin); ok(!twin.isValid && fresh.isValid, "never two of one");
fresh.getComponent("minecraft:health").setCurrentValue(7); const number = beasts().length; H.forgetHerds(); for (const e of beasts()) H.comesBack(e); step(40);
ok(beasts().length === number && H.liveHeads().get(k) === fresh, "after a restart they are taken up again, none is doubled");

H.setHerds(false); saves = 0; away(); step(); H.comesBack(fresh); ok(beasts().length === number && saves === 0, "switched off: those standing there are left alone");
near(); H.setHerds(true); step(40); ok(beasts().length === H.REAL, "switched on again: taken up, not doubled");
away(); step(); const v = new World(); v.spawnEntity = w.spawnEntity; v.fill(-3000, 63, -3000, -2999, 63, -2999, "minecraft:stone"); ok(beasts().length === 0, "and numbers again");
near(); const q = at(); w.fill(Math.floor(q.x) - 14, 64, Math.floor(q.z) - 14, Math.floor(q.x) + 14, 64, Math.floor(q.z) + 14, "minecraft:oak_planks"); step(40); ok(beasts().length === 0, "never on something built");
ok(E.mayEnter(herd.id, p).ok, "the budget had room, so it was the ground");

// the heads that are only drawn
H.setHerds(false); H.setHerds(true); while (w.ents.length) w.ents.pop(); w.m.clear(); const far = (d) => { const q = at(); go(q.x + d, q.z); }, drawn = () => w.ents.filter((e) => e.typeId === "qol:far_herd"), dist = (e) => Math.hypot(e.location.x - p.location.x, e.location.z - p.location.z);
far(70); step(40); const many = drawn().length; ok(many >= 3 && many <= 5 && beasts().length === 0, `from 70 blocks: ${many} groups of seven and no real one`);
ok(drawn().every((e) => dist(e) >= 44), "none is put up nearer than 44 blocks"); go(drawn()[0].location.x, drawn()[0].location.z); ok(E.mayEnter(herd.id, p).used === 0, "a group takes no room in the budget of animals"); far(70); saves = 0; step(20); ok(saves === 0 && drawn().length === many, "they are not saved, and no more come");
far(30); step(40); ok(drawn().every((e) => dist(e) >= 36) && beasts().length > 0, `close by: ${beasts().length} real ones, ${drawn().length} groups behind them`);
away(); step(40); ok(w.ents.length === 0, "far away: nothing"); const q2 = at(); for (let x = Math.floor(q2.x) - 60; x < q2.x + 60; x += 8) w.fill(x, 64, Math.floor(q2.z) - 60, x + 3, 65, Math.floor(q2.z) + 60, "minecraft:dirt"); far(70); step(40);
ok(drawn().some((e) => Object.entries(e.props).some(([k, v]) => /^qol:h/.test(k) && v !== 0)), "on a step in the ground each stands at its own height"); H.setHerds(false); ok(drawn().length === 0, "switched off: the groups go, they were never animals");
