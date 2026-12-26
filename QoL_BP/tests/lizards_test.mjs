// 2.24.0: komodo dragon and spitter. Data checks only: AI, poison and animations are the game's and are NOT tested.
import { readFileSync } from "node:fs";
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, j = (p) => JSON.parse(readFileSync(`${BP}/${p}`, "utf8")), r = (p) => JSON.parse(readFileSync(`${RP}/${p}`, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const comps = (n) => j(`entities/${n}.json`)["minecraft:entity"].components;
const k = comps("komodo"), s = comps("spitter");
ok(k["minecraft:health"].max === 60 && k["minecraft:attack"].effect_name === "poison" && !!k["minecraft:behavior.melee_attack"], "komodo: 60 health, poisonous bite");
ok(!s["minecraft:shooter"] && !!s["minecraft:behavior.melee_attack"], "spitter: chases (the spit is scripts/spitter.js, see spitter_test)");
ok(r("entity/spitter.entity.json")["minecraft:client_entity"].description.scripts.animate.some((x) => x.angry === "query.property('qol:spitting')"), "frill only while spitting");
for (const n of ["komodo", "spitter"]) {
  ok(comps(n)["minecraft:behavior.nearest_attackable_target"].entity_types[0].filters.value === "player", `${n}: aggressive`);
  ok(j(`spawn_rules/${n}.json`)["minecraft:spawn_rules"].description.identifier === "qol:" + n, `${n}: spawns in biomes`);
  const g = r(`models/entity/${n}.geo.json`)["minecraft:geometry"][0].bones.map((b) => b.name), a = r(`animations/${n}.animation.json`).animations, ce = r(`entity/${n}.entity.json`)["minecraft:client_entity"].description;
  ok(Object.values(ce.animations).every((x) => a[x] && Object.keys(a[x].bones).every((b) => g.includes(b))), `${n}: animations only move bones that exist`);
  ok((n === "spitter") === g.some((b) => b.startsWith("slat")), `${n}: ${n === "spitter" ? "has" : "has no"} frill`);
}
