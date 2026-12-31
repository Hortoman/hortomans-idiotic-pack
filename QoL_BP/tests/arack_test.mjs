// Arack Attack: the raid from its first message to its last, what it pays, and what it must never leave behind.
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const A = await import("./scripts/arack.js"), ANTS = await import("./scripts/ants.js"), EV = await import("./scripts/events.js"), { readFileSync } = await import("node:fs");
let fails = 0; const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };
A.initArack();
const ents = (globalThis.__ents ||= []), raid = () => ents.filter((e) => e.hasTag(A.ARACK_TAG));
const kill = (e) => { e.remove(); globalThis.__fire("after", "entityDie", { deadEntity: e, damageSource: {} }); };
const mk = (id = "p", w = new World(), x = 0) => { ents.length = 0; w.items = []; return mkPlayer(id, w, x, 0); };
const run = (p, n, each) => { for (let i = 0; i < n && A.arackEvent.active(p); i++) { system.currentTick++; A.arackEvent.tick(p, system.currentTick); each?.(i); } };

ok(ANTS.TOTAL === 20 && ANTS.MAX_ALIVE === 10, "the ant raid is still 20 ants, 10 at once"); ok(A.WAVES.flat().length === ANTS.TOTAL, "as many arachnids as ants");
ok(A.WAVES.every((w, i) => !i || w.length > A.WAVES[i - 1].length), `the waves grow: ${A.WAVES.map((w) => w.length).join(", ")}`);
ok(["qol:amblypygid", "qol:uropygid", "qol:scorpion", "qol:solifuge", "minecraft:spider", "minecraft:cave_spider"].every((id) => A.WAVES.flat().includes(id)), "all four of ours, with the game's own spiders");
const lone = readFileSync(`${process.env.QOL_BP}/scripts/arack.js`, "utf8"); ok(!/TOTAL = |MAX_ALIVE = /.test(lone), "its numbers are the ant raid's, not a copy");

// ---- slowly killed: never too many, every wave, the pay once
{ const p = mk(), w = p.dimension; let ended = 0, most = 0, pay = 0;
  ok(EV.startEvent(p, "arack_attack") && A.arackEvent.active(p) && /ARACK ATTACK/.test(p.msgs[0]), "it starts from the menu, by its name"); A.raidOf("p").onEnd = () => ended++;
  ok(EV.startEvent(p, "arack_attack") === false, "not twice at once"); run(p, 79); ok(!raid().length, "four seconds of warning first");
  const seen = new Set(); let burst = 0; run(p, 9000, (i) => { burst = Math.max(burst, raid().filter((e) => !seen.has(e.id)).length); most = Math.max(most, raid().length); for (const e of raid()) seen.add(e.id); if (i % 130 === 129 && raid().length) kill(raid()[0]); if (w.items.length && !pay) pay = raid().length + 1; });
  ok(ended === 1 && !A.arackEvent.active(p) && !raid().length, "it ends by itself, once"); ok(seen.size === 20, `${seen.size} came in all`); ok(most <= 10, `at most ${most} at once`); ok(burst === 1, "never two of them in one tick");
  ok(w.items.length === A.REWARD.length && pay === 1, "the last one leaves the pay, no other leaves anything"); ok(p.msgs.filter((m) => /wave \d of 5/.test(m)).length === 4 && /is over/.test(p.msgs.at(-1)), "each wave is told, and the end"); }
// ---- nobody fights: the cap holds, and the raid gives up and sweeps
{ const p = mk(); A.arackEvent.start(p, () => {}); let most = 0; run(p, 9700, () => { most = Math.max(most, raid().length); }); ok(most === 10, `nobody killed: ${most} at once and no more`); ok(!A.arackEvent.active(p) && !raid().length && !p.dimension.items.length, "it gives up, takes its animals along and pays nothing"); }
// ---- a tamed one stays
{ const p = mk(); A.arackEvent.start(p, () => {}); run(p, 400); const e = raid()[0], get = e.getComponent.bind(e); e.getComponent = (n) => (n === "minecraft:is_tamed" ? {} : get(n)); run(p, 9700); ok(e.isValid && !e.getTags().length && ents.length === 1, "the one you tamed stays, and is an animal like any other"); }
// ---- leaving in the middle
{ const p = mk(); A.arackEvent.start(p, () => {}); run(p, 600); ok(raid().length > 1, "in the middle"); A.arackForget("p"); ok(!raid().length && !A.arackEvent.active(p), "the player leaves the world: nothing stays"); }
{ const p = mk(); let ended = 0; A.arackEvent.start(p, () => ended++); run(p, 600); p.dimension = new World(); p.dimension.id = "minecraft:nether"; run(p, 60); ok(ended === 1 && !raid().length, "another dimension: over, nothing stays"); }
// ---- the world closed in the middle: they come back with their land and belong to nobody
{ const p = mk(), e = p.dimension.spawnEntity("qol:scorpion", { x: 5, y: 64, z: 5 }), wild = p.dimension.spawnEntity("qol:scorpion", { x: 6, y: 64, z: 5 }); e.addTag(A.ARACK_TAG); for (const m of [e, wild]) globalThis.__fire("after", "entityLoad", { entity: m }); system.__flush(); ok(!e.isValid && wild.isValid, "a leftover of an old raid goes when its land loads; a wild one does not"); }
// ---- two players, and one far from where it began
{ const p = mk(), q = mkPlayer("q", p.dimension, 300, 0); A.arackEvent.start(p, () => {}); A.arackEvent.start(q, () => {}); for (let i = 0; i < 700; i++) { system.currentTick++; A.arackEvent.tick(p, system.currentTick); A.arackEvent.tick(q, system.currentTick); }
  const n = A.raidOf("q").alive.size; A.arackForget("p"); ok(n > 0 && raid().length === n, "two raids at once: one ends, the other keeps its animals"); A.arackForget("q"); }
{ const p = mk(); A.arackEvent.start(p, () => {}); run(p, 100); p.location.x = 500; for (const e of raid()) e.remove(); run(p, 800); ok(raid().length && raid().every((e) => Math.abs(e.location.x - 500) < 40), "you ran: the rest look for you where you are"); A.arackForget("p"); }
{ const p = mk(); A.arackEvent.start(p, () => {}); p.dimension.spawnEntity = () => { throw new Error("not loaded"); }; run(p, 9700); ok(!A.arackEvent.active(p), "land that is not loaded: no error, and it ends"); }
{ const p = mk(); p.dimension.getTopmostBlock = () => undefined; ok(EV.startEvent(p, "arack_attack") && /No open ground/.test(p.msgs[0]) && !A.arackEvent.active(p), "no open ground: it says so and does not begin"); }
ok(EV.EVENT_IDS.includes("arack_attack") && EV.eventTitle("arack_attack") === "Arack Attack", "it has its place in the list the menu reads: trigger and switch");
console.log(fails ? `${fails} FAILED` : "all good"); process.exit(fails ? 1 : 0);
