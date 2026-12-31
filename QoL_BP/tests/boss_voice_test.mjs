// The voices of the bosses: every cry that can be asked for exists, a mouth says one thing at a time, nothing comes twice running
import fs from "node:fs"; import { cry, chatter } from "./scripts/boss_voice.js"; import { CRIES } from "./scripts/voice_data.js";
let bad = 0; const ok = (c, t) => { if (!c) { bad++; console.log("FAIL " + t); } else console.log("ok   " + t); };
const RP = process.env.QOL_RP || "../QoL_RP", D = JSON.parse(fs.readFileSync(RP + "/sounds/sound_definitions.json")).sound_definitions, src = ["humbaba", "hydra", "nyarlathotep"].map((n) => fs.readFileSync(new URL(`./scripts/${n}.js`, import.meta.url), "utf8"));
const ids = Object.entries(CRIES).flatMap(([k, L]) => L.map((_, i) => `qol.boss.${k}${i + 1}`)); ok(ids.every((i) => D[i] && fs.existsSync(`${RP}/${D[i].sounds[0].name}.ogg`)), `all ${ids.length} cries are declared and there`);
ok(Object.keys(D).filter((k) => k.startsWith("qol.boss.")).every((k) => ids.includes(k)), "and none is declared that nobody can say");
const want = { h: [["1", "2", "3", "4"], ["hurt", "blow", "heavy", "roar", "breath", "grab"]], hy: ["blow", "breath", "gasp", "roar", "wail", "hurt", "inhale", "scream", "death"], ny: ["call", "sniff", "listen", "grab", "heave"] };
ok(want.h[0].every((b) => want.h[1].every((k) => CRIES[`h${b}.${k}`])) && CRIES["h4.death"] && CRIES["h2.beg"] && CRIES["h3.words"] && CRIES["h3.laugh"] && CRIES["h4.mutter"] && want.hy.every((k) => CRIES["hy." + k]) && want.ny.every((k) => CRIES["ny." + k]), "each throat has every cry its script asks for");
ok(!/mob\.(warden\.(roar|death|hurt|sniff|angry|listening|sonic_charge)|ravager\.(roar|hurt|ambient)|hoglin\.(angry|attack)|horse\.breathe|ghast\.scream|wolf\.whine|pig\.death|skeleton\.death)/.test(src.join("")), "no borrowed throat is left in the three bosses");
const said = [], f = { ph: "4", clock: 0, stage: "fight", loc: { x: 0, y: 0, z: 0 }, dim: { playSound: (id) => said.push([f.clock, id]) } };
ok(cry(f, "roar") && !cry(f, "hurt") && !cry(f, "blow"), "who roars does not moan"); f.clock = 100; ok(cry(f, "hurt") && cry(f, "heavy"), "a great cry breaks into a small one"); f.clock = 300; ok(!cry({ ...f, mouth: undefined }, "nothing"), "a cry that does not exist is not said");
said.length = 0; for (let i = 0; i < 200; i++) { f.clock += 60; cry(f, "hurt"); } ok(said.length === 200 && said.every((s, i) => !i || s[1] !== said[i - 1][1]) && new Set(said.map((s) => s[1])).size === CRIES["h4.hurt"].length, "the same one never comes twice running, and all are used");
said.length = 0; for (let i = 0; i < 2400; i++) { f.clock++; chatter(f, ["mutter", "breath"], 130); } ok(said.length >= 10 && said.length <= 30, `in two quiet minutes he mutters ${said.length} times`);
process.exit(bad ? 1 : 0);
