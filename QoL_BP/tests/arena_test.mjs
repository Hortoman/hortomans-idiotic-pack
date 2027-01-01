// T32: the zoo's fighting court: the post, two teams, any temper, nobody else hurt, a winner, a rematch.
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const A = await import("./scripts/zoo_arena.js");
const L = await import("./scripts/zoo_base.js"); const N = await import("./scripts/zoo_games.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const C = N.COURT, T = N.TRACK;

const w = new World(); w.id = "qol:games"; w.spawnParticle = () => {}; w.runCommand = () => {};
globalThis.__dim = w;
const p = mkPlayer("a", w, 78, 45); globalThis.__players = [p];
const props = {}; world.setDynamicProperty = (k, v) => { props[k] = v; }; world.getDynamicProperty = (k) => props[k];
const make = w.spawnEntity.bind(w);
w.spawnEntity = (id, at) => { const e = make(id, at); e.addEffect = () => {}; e.getProperty = () => undefined; e.hp = 20; e.getComponent = () => ({ currentValue: e.hp, resetToMaxValue: () => { e.hp = 20; } }); return e; };
ok(C.x0 === T.x0 + T.wide && C.x1 === T.x1 - T.wide && C.z0 === T.z0 + T.wide && C.z1 === T.z1 - T.wide, "the court fills all of the race track's infield"); { const P = N.games().filter((o) => /(race|arena)_post/.test(o[6])); ok(P.length === 2 && Math.hypot(P[0][0] - P[1][0], P[0][2] - P[1][2]) < 5 && P.every((o) => o[2] < T.z0), "bell and race clock stand side by side, outside the track"); }
ok(N.games().some((o) => o[6] === "qol:arena_post"), "the arena post is built");
const id = (n) => "qol:" + n, whole = A.fighters(), list = whole.filter((m) => !m.boss && !m.guest);
ok(["qol:humbaba", "minecraft:iron_golem", "minecraft:wither", "minecraft:warden"].every((n) => whole.some((m) => m.id === n)), "Humbaba, the golem and the game's bosses are on the list");
ok(["kangaroo", "seagull", "trilobite", "mosasaur"].every((n) => list.some((m) => m.id === id(n))), "the peaceful and the swimmers can fight: " + list.length);
ok(!list.some((m) => m.id === id("ant_queen")) && list.every((m) => A.damageOf(m) > 0), "everyone on the list can hurt");

import { readFileSync } from "node:fs";
const missing = list.filter((m) => !JSON.parse(readFileSync(`${process.env.QOL_BP}/entities/${m.id.slice(4)}.json`, "utf8"))["minecraft:entity"].events?.["qol:arena_red"]);
ok(!missing.length, "every fighter can fight for real (else run make_arena.py) " + missing.map((m) => m.id));
A.choose([id("alien_gun"), id("alien_gun")]);
ok(A.startBout(p) && w.ents.length === 2 && w.ents.filter((e) => /Blue/.test(e.nameTag)).length === 1, "two gun aliens, one a side");
const run = () => globalThis.__intervals.at(-1)[0]();
system.__flush(); system.currentTick = 20; run();
ok(w.ents[0].events.join() === "qol:arena_red" && w.ents[1].events.join() === "qol:arena_blue", "each is set on the other at once");
system.currentTick = 100; run();
ok(A.boutState().winner === null && w.ents.every((e) => e.hp === 20), "the script itself takes nobody's health");
w.ents[1].hp = 0; system.currentTick = 105; run();
ok(A.boutState().winner === 0 && p.msgs.some((m) => /wins/.test(m)), "the winner is announced");
p.location = { x: C.x1 - 1, y: L.FLOOR + 1, z: (C.z0 + C.z1) / 2 };
A.choose([id("therizinosaurus")]); A.startBout(p); system.__flush();
system.currentTick = 300; run();
ok(!A.boutState().foe, "one fighter waits while you stay on its side");
p.location = { x: C.x0 + 2, y: L.FLOOR + 1, z: (C.z0 + C.z1) / 2 }; system.currentTick = 305; run();
ok(A.boutState().foe === p && w.ents[0].events.at(-1) === "qol:arena_solo", "enter the other half and it goes for you");
w.ents[0].hp = 0; system.currentTick = 310; run();
ok(A.boutState().winner === 1, "and you can beat it");
A.choose([]);
ok(w.ents.length === 0 && !A.startBout(p), "nobody picked cannot start");
A.choose([]);
globalThis.__answers = [() => ({ selection: 1 }), () => ({ selection: 1 }), () => ({ selection: 3 }), () => ({ selection: 0 })];
await A.openPost(p); await new Promise((r) => setTimeout(r, 10));
ok(A.picked().join() === [whole[0].id, whole[1].id].join(), "the post's list picks in order");
