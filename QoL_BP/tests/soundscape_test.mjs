// T58: our own music in the game: the tower follows floor and enemies, the summit the ritual and the fight; the menu switch; radio; nobody hears two at once. Mock only: nothing here says how it sounds.
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
import fs from "node:fs";
const S = await import("./scripts/soundscape.js"), R = await import("./scripts/radio.js"), H = await import("./scripts/humbaba.js"), { getCfg } = await import("./scripts/config.js");
const { BABEL, HUMBABA } = await import("./scripts/score_data.js"), { FLOORS, ARENA_Y } = await import("./scripts/babel_rooms.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const props = {}; world.setDynamicProperty = (k, v) => { props[k] = v; }; world.getDynamicProperty = (k) => props[k];
const w = new World(), p = mkPlayer("a", w, 0, 0), heard = []; let near = [];
Object.defineProperty(p, "dimension", { value: { id: "minecraft:overworld", getEntities: () => near }, writable: true });
p.playMusic = (id, o) => heard.push(`bed ${id.replace("music.qol.score.", "")}${o.loop ? "" : " ONCE"}`); p.stopMusic = () => heard.push("stop"); p.playSound = (id) => heard.push(id.replace("music.qol.score.", "")); p.runCommand = (c) => heard.push(c.replace("music.qol.score.", ""));
const cfg = getCfg(p); let now = 1000, station; const run = (n) => { for (let i = 0; i < n; i++) { system.currentTick = ++now; S.scoreStep(p, station); } };
const enemy = (n, id = "minecraft:zombie") => { near = Array.from({ length: n }, () => ({ typeId: id, location: { ...p.location } })); };
props["qol:babelSites"] = JSON.stringify([{ x: 1000, z: 1000, st: "done" }]);
const go = (n, x = 1010) => { p.location = { x, y: FLOORS[n - 1][1] + 1, z: 1000 }; };

// 1. names: everything ordered exists, as a file and in the definitions
const root = `${process.env.QOL_BP}/..`, defs = JSON.parse(fs.readFileSync(`${root}/QoL_RP/sounds/sound_definitions.json`, "utf8")).sound_definitions;
for (const [t, d] of [["Babel", BABEL], ["Humbaba", HUMBABA]]) ok(Object.keys(d.sounds).length > 20 && Object.keys(d.sounds).every((n) => defs[`music.qol.score.${n}`]?.category === "music" && fs.existsSync(`${root}/QoL_RP/sounds/qol/score/${n}.ogg`)), `${t}: every sound has a name and a file`);
ok(fs.readFileSync(`${root}/QoL_BP/scripts/conductor.js`, "utf8").split("\n").slice(1).join("\n") === fs.readFileSync(`${root}/tools/sound/conductor.js`, "utf8"), "the conductor is the one the arena uses");

// 2. the tower
go(3); run(20); ok(heard.join() === "bed pit_calm", "low floor, nobody: calm, started once: " + heard);
enemy(5); run(120); ok(heard.includes("pit_open") && heard.at(-1) === "bed pit_many", "five enemies: a blow, then many");
enemy(10); run(200); ok(heard.at(-1) === "bed pit_horde", "ten: horde");
enemy(0); run(400); ok(heard.includes("pit_clear") && heard.at(-1) === "bed pit_calm", "all dead: clear, calm");
go(30); run(80); ok(heard.at(-1) === "bed sky_calm", "high floor: another music");
near = [{ typeId: "minecraft:zombie", location: { ...p.location, y: p.location.y - 10 } }]; run(80); ok(heard.at(-1) === "bed sky_calm", "an enemy one floor down does not count");
near = []; go(30, 1040); run(20); ok(heard.at(-1) === "stop" && !S.scored(p), "outside the wall of the narrow top: silence");
go(3, 1040); run(20); ok(heard.at(-1) === "bed pit_calm", "the same distance on a wide floor is inside");

// 3. radio and switch
R.radioStep(p); ok(heard.at(-1) === "bed pit_calm", "the radio keeps quiet while ours plays");
station = "horto"; run(20); ok(!S.scored(p) && heard.at(-1) === "stop", "a radio wins in the tower"); station = undefined;
cfg.bossMusic = 1; run(20); R.radioStep(p); ok(!S.scored(p) && heard.at(-1) === "bed music.qol.through_silver", "switch 1: the song, as before");
cfg.bossMusic = 2; run(20); R.radioStep(p); ok(!S.scored(p) && heard.at(-1) === "stop", "switch 2: nothing");
cfg.bossMusic = 0; heard.length = 0;

// 4. the summit: gifts, then the fight as his script reports it
const id = "1000,1000", f = { dim: p.dimension, base: { x: 1000, y: ARENA_Y, z: 1000 }, id, ph: "0", act: "hang", t: 0, stage: "hung", clock: 0, mouth: {} };
p.location = { x: 1005, y: ARENA_Y, z: 1000 }; H.fights.set(id, f); const gifts = (n) => { world.setDynamicProperty(KEY, JSON.stringify({ [id]: { o: Array.from({ length: n }, (_, i) => ({ i: i + 1 })) } })); };
const KEY = fs.readFileSync(`${root}/QoL_BP/scripts/humbaba.js`, "utf8").match(/KEY = "([^"]+)"/)[1];
run(20); ok(heard.at(-1) === "bed grove0", "no gift: the grove");
gifts(1); run(3); ok(heard.at(-1) === "gift1", "a gift is heard at once"); run(400); ok(heard.at(-1) === "bed grove1", "and the grove is louder after it");
gifts(4); run(2); ok(heard.at(-1) === "awake", "the last gift: he wakes");
const act = (ph, a, stage, n) => { f.ph = ph; f.act = a; f.stage = stage; for (f.t = 0; f.t < n; f.t++) run(1); };
run(94); act("0", "wake", "eye", 286); act("1", "break_free", "climb", 80); ok(heard.at(-1) === "awake", "the eye and the climb belong to the same sound");
act("1", "idle", "fight", 100); ok(heard.filter((h) => /^bed/.test(h)).at(-1) === "bed wild", "the first body");
f.mouth = { kind: "roar", at: 5 }; run(40); ok(heard.at(-1) === "wild_cry" && heard.filter((h) => h === "wild_cry").length === 1, "his roar gets one riff");
station = "horto"; run(20); ok(S.scored(p), "a radio does not win over the fight"); station = undefined;
act("4", "idle", "fight", 60); ok(heard.at(-1) === "bed affront", "the last body"); f.stage = "over"; props[KEY] = JSON.stringify({ [id]: { o: [], dead: 1 } }); run(400);
H.fights.delete(id); run(20); ok(heard.at(-1) === "bed after", "dead: the music of the empty grove, also when his fight is gone");
p.dimension = { id: "minecraft:nether", getEntities: () => [] }; run(20); ok(!S.scored(p) && heard.at(-1) === "stop", "another world: silence");
ok(!heard.some((h) => /ONCE|undefined/.test(h)), "every loop is a loop");
