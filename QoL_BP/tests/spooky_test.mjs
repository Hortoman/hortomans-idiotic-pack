// Spooky Scary: the raid of the skeletons from its first message to its last, what it pays, and what it must never leave behind (mock only).
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const A = await import("./scripts/spooky.js"), EV = await import("./scripts/events.js");
let fails = 0; const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };
A.initSpooky();
const ents = (globalThis.__ents ||= []), raid = () => ents.filter((e) => e.hasTag(A.SPOOKY_TAG)), serious = () => raid().filter((e) => A.raidOf("p")?.alive.has(e.id));
const kill = (e) => { e.remove(); globalThis.__fire("after", "entityDie", { deadEntity: e, damageSource: {} }); };
const mk = (id = "p", w = new World(), x = 0) => { ents.length = 0; w.items = []; return mkPlayer(id, w, x, 0); };
const run = (p, n, each) => { for (let i = 0; i < n && A.spookyEvent.active(p); i++) { system.currentTick++; A.spookyEvent.tick(p, system.currentTick); each?.(i); } };
ok(A.WAVES.length === 5 && A.LINES.length === 5 && A.WAVES.flat().some((x) => x.startsWith("heap")) && A.WAVES.flat().includes("pair"), "five waves, with piles and pairs");
{ const p = mk(), w = p.dimension; let ended = 0, most = 0;
  ok(EV.startEvent(p, "spooky_scary") && A.spookyEvent.active(p) && /SPOOKY SCARY/.test(p.msgs[0]), "it starts from the menu, by its name"); A.raidOf("p").onEnd = () => ended++; ok(EV.startEvent(p, "spooky_scary") === false, "not twice at once"); run(p, 79); ok(!raid().length, "four seconds of warning first");
  const seen = new Set(); run(p, 9000, (i) => { most = Math.max(most, serious().length); for (const e of raid()) seen.add(e.id); if (i % 90 === 89) { const e = serious()[0]; if (e) kill(e); } });
  ok(ended === 1 && !A.spookyEvent.active(p) && !raid().length, "it ends by itself, once, and the fools go with it"); ok(seen.size === A.WAVES.flat().length, `${seen.size} came in all`); ok(most <= A.MOST, `at most ${most} at once`); ok(w.items.length === A.REWARD.length, "the last one leaves the pay"); ok(p.msgs.filter((m) => /wave \d of 5/.test(m)).length === 4 && /is over/.test(p.msgs.at(-1)), "each wave is announced"); }
{ const p = mk(); A.spookyEvent.start(p, () => {}); run(p, A.LIMIT + 100); ok(!A.spookyEvent.active(p) && !raid().length, "nobody fights: they give up, nothing stays"); }
{ const p = mk(); A.spookyEvent.start(p, () => {}); run(p, 600); ok(raid().length > 1, "in the middle"); A.spookyForget("p"); ok(!raid().length, "the player leaves the world: nothing stays"); }
{ const p = mk(); let ended = 0; A.spookyEvent.start(p, () => ended++); run(p, 600); p.dimension = new World(); p.dimension.id = "minecraft:nether"; run(p, 60); ok(ended === 1 && !raid().length, "another dimension: over"); }
{ const p = mk(); A.spookyEvent.start(p, () => {}); p.dimension.spawnEntity = () => { throw new Error("not loaded"); }; run(p, A.LIMIT + 100); ok(!A.spookyEvent.active(p), "land that is not loaded: no error, and it ends"); }
{ const p = mk(); p.dimension.getTopmostBlock = () => undefined; ok(EV.startEvent(p, "spooky_scary") && /No open ground/.test(p.msgs[0]) && !A.spookyEvent.active(p), "no open ground: it says so"); }
ok(EV.EVENT_IDS.includes("spooky_scary") && EV.eventTitle("spooky_scary") === "Spooky Scary", "it has its place in the list the menu reads");
console.log(fails ? `${fails} FAILED` : "all good"); process.exit(fails ? 1 : 0);
