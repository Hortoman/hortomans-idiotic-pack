// T32: the zoo's fighting court: the post, two teams, any temper, nobody else hurt, a winner, a rematch.
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const A = await import("./scripts/zoo_arena.js");
const L = await import("./scripts/zoo_land.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const C = L.COURT, T = L.TRACK;

const w = new World(); w.id = "qol:zoo"; w.spawnParticle = () => {}; w.runCommand = () => {};
globalThis.__dim = w;
const p = mkPlayer("a", w, 78, 45); globalThis.__players = [p];
const props = {}; world.setDynamicProperty = (k, v) => { props[k] = v; }; world.getDynamicProperty = (k) => props[k];
const make = w.spawnEntity.bind(w); const dead = [];
w.spawnEntity = (id, at) => { const e = make(id, at); e.addEffect = () => {}; e.removeEffect = () => {}; e.setProperty = () => {}; e.getProperty = () => undefined; e.kill = () => { dead.push(e.typeId); e.isValid = false; w.ents.splice(w.ents.indexOf(e), 1); }; return e; };

ok(C.x0 > T.x0 + T.wide && C.x1 < T.x1 - T.wide && C.z0 - 2 > T.z0 + T.wide && C.z1 < T.z1 - T.wide, "the court and its post sit inside the race track's infield");
ok(L.grounds().some((o) => o[6] === "qol:arena_post"), "the arena post is built");
const id = (n) => "qol:" + n, list = A.fighters();
ok(["kangaroo", "seagull", "trilobite", "mosasaur"].every((n) => list.some((m) => m.id === id(n))), "the peaceful and the swimmers can fight: " + list.length);
ok(!list.some((m) => m.id === id("ant_queen")) && list.every((m) => A.damageOf(m) > 0), "everyone on the list can hurt");

A.choose([id("therizinosaurus"), null, id("kangaroo"), id("seagull")]);
ok(A.startBout(p) && w.ents.length === 3 && w.ents.filter((e) => /Red/.test(e.nameTag)).length === 1, "one against two, named by side");
const run = () => globalThis.__intervals.at(-1)[0]();
system.currentTick = 20; run();
ok(A.boutState().list.every((f) => f.hp === f.mob.hp), "nothing happens in the countdown");
const inCourt = () => w.ents.every((e) => e.location.x >= C.x0 && e.location.x <= C.x1 + 1 && e.location.z >= C.z0 && e.location.z <= C.z1 + 1);
let stayed = true;
for (let t = 61; t < 4000 && A.boutState().winner === null; t++) { system.currentTick = t; run(); stayed &&= inCourt(); }
ok(A.boutState().winner === 0 && dead.length === 2 && !dead.includes(id("therizinosaurus")), "a fight to the end, the other side falls: " + dead);
ok(stayed, "they stay on the court");
ok(p.msgs.some((m) => /wins/.test(m)), "the winner is announced");
ok(A.startBout(p) && w.ents.length === 3, "rematch: the same three, fresh");
A.choose([id("shrew"), null, null, null]);
ok(w.ents.length === 0 && !A.startBout(p), "new fighters clear the court; one side alone cannot start");

globalThis.__answers = [() => ({ selection: 1 })];
globalThis.__modalAnswers = [() => ({ formValues: [1, 0, 2, 0] })];
await A.openPost(p); await new Promise((r) => setTimeout(r, 10));
ok(A.picked()[0] === list[0].id && A.picked()[1] === null && A.picked()[2] === list[1].id, "the post's form picks both sides");
