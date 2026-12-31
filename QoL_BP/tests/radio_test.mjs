// T34: the radio block and the portable radio: who hears what. Mock only; no real songs yet.
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const R = await import("./scripts/radio.js");
const { STATIONS } = await import("./scripts/radio_data.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const props = {}; world.setDynamicProperty = (k, v) => { props[k] = v; }; world.getDynamicProperty = (k) => props[k];
const w = new World(), p = mkPlayer("a", w, 0, 0), heard = [];
p.playMusic = (id) => heard.push(id); p.stopMusic = () => heard.push("stop");
(await import("./scripts/config.js")).getCfg(p).bossMusic = 1;   // the switch in the menu: the four songs (0 is our own music, soundscape_test.mjs)
let bag = []; p.getComponent = (n) => n === "minecraft:inventory" ? { container: { size: bag.length, getItem: (i) => bag[i] } } : undefined;
const block = { dimension: w, location: { x: 2, y: 64, z: 0 } };
w.getBlock(block.location).setType("qol:radio");
ok(R.songAt("horto", 0)?.song.id === "music.qol.raining_blood" && R.songAt("alfaro", 0) === undefined, "horto has its songs, alfaro none yet");
STATIONS[0].songs.length = 0;
STATIONS[0].songs.push({ id: "h1", seconds: 10 }, { id: "h2", seconds: 10 }); STATIONS[1].songs.push({ id: "a1", seconds: 10 });
system.currentTick = 0; R.setBlock(block, "horto"); R.radioStep(p); R.radioStep(p);
ok(heard.join() === "h1", "near the block: its station, started once");
system.currentTick = 200; R.radioStep(p);
ok(heard.join() === "h1,stop,h2", "the next song follows");
p.location.x = 100; R.radioStep(p);
ok(heard.at(-1) === "stop", "walk away: it stops");
p.setDynamicProperty("qol:radio_station", "alfaro"); bag = [{ typeId: "qol:portable_radio" }]; R.radioStep(p);
ok(heard.at(-1) === "a1", "the portable one plays anywhere");
bag = []; R.radioStep(p);
ok(heard.at(-1) === "stop", "without it: silence");
p.location.x = 0; w.getBlock(block.location).setType("minecraft:air"); R.radioStep(p);
ok(R.radios().length === 0, "a broken block is forgotten");
// the tower's theme
world.setDynamicProperty("qol:babelSites", JSON.stringify([{ x: 1000, z: 1000 }]));
p.dimension = { id: "minecraft:overworld" }; p.location.x = 1010; p.location.z = 990; p.setDynamicProperty("qol:radio_station", undefined);
R.radioStep(p); ok(R.atBabel(p) && heard.at(-1) === "music.qol.through_silver", "at Babel: its theme");
p.location.x = 1200; R.radioStep(p); ok(heard.at(-1) === "stop", "leaving Babel: it stops");
