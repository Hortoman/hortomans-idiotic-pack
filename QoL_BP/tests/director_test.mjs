// The director (director.js): off by default and the spawn helper is as before; a deck with no repeats, a pause after a few arrivals, a lower ceiling for a device with little memory.
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const D = await import("./scripts/director.js"), S = await import("./scripts/spawns.js"), E = await import("./scripts/ecosystem.js");
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const w = new World(), p = mkPlayer("p", w, 100, 100); world.getAllPlayers = () => [p]; world.getTimeOfDay = () => 6000;
const clear = () => { while (w.ents.length) w.ents.pop(); }, ids = ["qol:look_diprotodon_adult", "qol:look_pangolin_adult", "qol:shrew", "qol:kangaroo"];
const six = () => { clear(); for (let i = 0; i < 6; i++) w.spawnEntity("qol:shrew", { x: 100, y: 64, z: 100 }); };

ok(!D.directorOn() && D.ceilingFor(p, 24) === 24 && !D.resting(p), "off by default");
six(); ok(/wild cap reached \(6\/6\)/.test(S.tryAmbientSpawn(p, true).reason), "off: the old ceiling of six");
for (let i = 0; i < 9; i++) D.arrived("qol:shrew", p); ok(!D.resting(p), "off: no pause");
D.setDirector(true); ok(S.tryAmbientSpawn(p, true).ok, "on: six small ones leave room, and nothing needs the land to remember");
D.setDirector(true); const seen = []; for (let i = 0; i < 12; i++) { const id = D.deal(ids, p); seen.push(id); D.arrived(id, p); }
ok([0, 4, 8].every((n) => new Set(seen.slice(n, n + 4)).size === 4), "each kind comes once before any comes twice");
ok(seen.every((id, i) => !i || id !== seen[i - 1]), "never the same twice running");
let after = 0; for (let i = 0; i < 200; i++) { D.setDirector(true); D.arrived(ids[0], p); if (E.classOf(D.deal(ids, p)) !== "star") after++; } ok(after === 200, "a small one after a big one");
ok(D.deal(["qol:shrew"], p) === "qol:shrew", "a place with one kind keeps it");
D.setDirector(true); D.deal(ids, p); D.deal(ids, p); let fresh = new Set(); for (let i = 0; i < 100; i++) fresh.add(D.deal(ids, p)); ok(fresh.size === 4, "a card that did not come stays in the deck");

D.setDirector(true); system.currentTick = 1000; clear(); for (let i = 0; i < 9; i++) D.arrived(ids[i % 4], p, 4); ok(!D.resting(p), "a land with little on it does not rest");
D.setDirector(true); for (let i = 0; i < 3; i++) D.arrived(ids[i], p, 12);
ok(S.tryAmbientSpawn(p, false).reason === "the land rests", "three arrivals where there is enough to see, and the land rests"); system.currentTick += 1200; ok(!D.resting(p), "a minute later it goes on");
p.clientSystemInfo = { memoryTier: 0 }; ok(D.ceilingFor(p, 24) === 8, "a device with little memory: a ceiling of 8"); p.clientSystemInfo = { memoryTier: 4 }; ok(D.ceilingFor(p, 24) === 24, "a strong one: the usual");
p.clientSystemInfo = undefined; ok(D.ceilingFor(p, 24) === 24, "one that does not say: the usual");
D.forgetDirector(); ok(D.directorOn(), "kept in the world"); D.setDirector(false); six(); ok(/6\/6/.test(S.tryAmbientSpawn(p, true).reason), "switched off again: as before");
