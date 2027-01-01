// T31: the zoo race track: the post, four lanes, countdown, each at its own speed, waiting at the line, and your own lap.
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const R = await import("./scripts/zoo_race.js");
const L = await import("./scripts/zoo_base.js"); const N = await import("./scripts/zoo_games.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const T = N.TRACK, F = L.FLOOR;

const w = new World(); w.id = "qol:games"; const cmds = []; w.runCommand = (c) => cmds.push(c); w.spawnParticle = () => {};
globalThis.__dim = w;
const p = mkPlayer("a", w, 50, 36); globalThis.__players = [p];
const props = {}; world.setDynamicProperty = (k, v) => { props[k] = v; }; world.getDynamicProperty = (k) => props[k];

ok(N.games().some((o) => o[6] === "qol:race_post" && o[2] < T.z0 && o[0] === T.line), "the race post stands beside the start line");

const list = R.runners(), id = (n) => "qol:" + n;
ok(list.length > 40 && !list.some((m) => m.id.startsWith("qol:look_")), "animals that can race: " + list.length);
ok(["mosasaur", "trilobite", "kangaroo"].every((n) => list.some((m) => m.id === id(n))), "swimmers may race too");
for (let lane = 0; lane < 4; lane++) {
  let off = 0;
  for (let u = 0; u <= 1; u += 0.001) { const q = R.lanePoint(lane, u); const inOuter = q.x >= T.x0 && q.x <= T.x1 + 1 && q.z >= T.z0 && q.z <= T.z1 + 1; const inInner = q.x > T.x0 + T.wide && q.x < T.x1 + 1 - T.wide && q.z > T.z0 + T.wide && q.z < T.z1 + 1 - T.wide; if (!inOuter || inInner) off++; }
  const a = R.lanePoint(lane, 0), b = R.lanePoint(lane, 1);
  ok(!off && Math.abs(a.x - b.x) < 1e-6 && Math.abs(a.z - b.z) < 1e-6, `lane ${lane + 1} stays on the track and ends at the line`);
}

R.choose([id("kangaroo"), id("trilobite"), id("mosasaur"), id("shrew"), id("komodo")]);
ok(R.picked().length === 4, "no more than four");
ok(R.startRace(p) && w.ents.length === 4 && w.ents.every((e) => /lane \d/.test(e.nameTag)), "four spawned at the start, named by lane");
ok(cmds.some((c) => c.startsWith("tickingarea add")), "the far end of the track stays loaded");
const run = () => globalThis.__intervals.at(-1)[0]();
const start = () => w.ents.map((e) => ({ ...e.location }));
const at0 = start(); system.currentTick = 40; run();
ok(w.ents.every((e, i) => e.location.x === at0[i].x) && /1/.test(p.bar), "they hold during the countdown");
const done = [];
for (let t = 41; t < 8000 && done.length < 4; t++) { system.currentTick = t; run(); for (const r of R.raceState().racers) if (r.done && !done.includes(r.mob.id)) done.push(r.mob.id); }
ok(done.join() === [id("shrew"), id("kangaroo"), id("mosasaur"), id("trilobite")].join(), "they finish in the order of their speeds: " + done);
ok(p.msgs.filter((m) => /Winner/.test(m)).length === 1 && p.msgs.some((m) => /4\. Trilobite/.test(m)), "places are announced once each");
system.currentTick += 100; run();
ok(w.ents.length === 4 && w.ents.every((e) => Math.abs(e.location.x - (T.line + 0.5)) < 0.01 && e.location.z < T.z0 + T.wide), "and wait at the line");
ok(R.startRace(p) && w.ents.length === 4, "run again: the same four, not doubled");
system.currentTick += 80; w.ents[0].remove(); for (let k = 0; k < 20; k++) { system.currentTick++; run(); }
ok(w.ents.length === 4, "a racer that vanishes is put back");
R.choose([id("seagull")]);
ok(w.ents.length === 0, "new racers chosen: the old ones leave");
R.startRace(p); globalThis.__players = []; globalThis.__intervals.at(-1)[0]();
ok(w.ents.length === 0, "nobody in the zoo: the track is cleared");
globalThis.__players = [p];

// your own lap
let tick = 1000;
const go = (x, z) => { p.location = { x, y: F + 1, z }; R.lapTick(p, tick++); };
const walk = (x0, z0, x1, z1) => { const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0)); for (let i = 0; i <= n; i++) go(x0 + ((x1 - x0) * i) / n, z0 + ((z1 - z0) * i) / n); };
p.msgs.length = 0;
walk(49, 40, 59, 40); walk(59, 40, 49, 40); walk(49, 40, 59, 40);
ok(!p.msgs.length, "stepping back and forth over the line is no lap");
walk(59, 40, 123, 40); walk(123, 40, 123, 80); walk(123, 80, 41, 80); walk(41, 80, 41, 40); walk(41, 40, 57, 40);
ok(p.msgs.length === 1 && /Lap: \d+\.\d\d s .*best/.test(p.msgs[0]), "a full lap is timed: " + p.msgs[0]);
walk(57, 40, 104, 40); go(0, 0); walk(49, 40, 59, 40);
ok(p.msgs.length === 1, "leaving the track drops the lap");

// the post
globalThis.__answers = [() => ({ selection: 1 }), () => ({ selection: 1 }), () => ({ selection: 2 }), () => ({ selection: 0 })];
R.choose([]);
await R.openPost(p); await new Promise((r) => setTimeout(r, 10));
ok(R.picked().join() === [list[0].id, list[0].id].join(), "the list picks, the same animal twice too");
