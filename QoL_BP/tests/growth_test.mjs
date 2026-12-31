// T24 (mock only): every sized animal has its stages and breeding, young ones cannot be ridden, the non-animals are left alone.
import fs from "fs";
const BP = process.env.QOL_BP ?? ".";
const ok = (c, m) => { if (!c) { console.log("FAIL", m); process.exitCode = 1; } };
const ent = (n) => JSON.parse(fs.readFileSync(`${BP}/entities/${n}.json`, "utf8"))["minecraft:entity"];
const SIZES = {
  small: ["shrew", "sharovipteryx", "microraptor"],
  medium: ["trilobite", "seagull", "pelican", "frigatebird", "mixopterus", "komodo", "spitter", "kangaroo"],
  large: ["mantis", "mantis_male", "gigatitan", "solifuge", "scorpion", "amblypygid", "uropygid", "anomalocaris", "mosasaur", "elasmosaur", "jaekelopterus", "hatzegopteryx",
    "gigantoraptor", "therizinosaurus", "deinocheirus", "maip", "baryonyx", "saurophaganax"],
};
const stages = { small: [], medium: ["young"], large: ["young", "teen"] };
for (const [size, list] of Object.entries(SIZES)) for (const n of list) {
  const e = ent(n), g = e.component_groups ?? {}, ev = e.events ?? {};
  if (size === "small") { ok(e.components["minecraft:breedable"] && !g["qol:young"], n + ": breeds, no young (run make_growth.py)"); continue; }
  ok(g["qol:adult"]?.["minecraft:breedable"], n + ": adults breed (run make_growth.py)");
  if (!g["qol:adult"]) continue;
  const hp = e.components["minecraft:health"].value;
  let last = 0;
  for (const s of stages[size]) {
    const c = g["qol:" + s];
    ok(c && !c["minecraft:breedable"] && c["minecraft:ageable"].duration === 1200, `${n} ${s}: grows in 20 minutes, does not breed`);
    ok(c["minecraft:health"].value < hp && c["minecraft:health"].value > last, `${n} ${s}: weaker than grown`); last = c["minecraft:health"].value;
    const to = ev[c["minecraft:ageable"].grow_up.event];
    ok(to && to.sequence[0].remove.component_groups.includes("qol:" + s), `${n} ${s}: has somewhere to grow`);
  }
  ok(!!g["qol:young"]["minecraft:is_baby"] && ev["minecraft:entity_born"].sequence.at(-1).add.component_groups.includes("qol:young"), n + ": born young");
  ok(ev["minecraft:entity_spawned"].sequence.at(-1).randomize.reduce((a, x) => a + x.weight, 0) === 100, n + ": mostly grown in the wild");
  if (g["qol:tamed"]?.["minecraft:rideable"]) {
    ok(g["qol:tamed_young"] && !g["qol:tamed_young"]["minecraft:rideable"] && g["qol:tamed_young"]["minecraft:is_tamed"], n + ": a tamed young one carries nobody");
    ok(ev["qol:grow_adult"].sequence.some((x) => x.add?.component_groups.includes("qol:tamed") && x.filters), n + ": and can once grown");
  }
}
for (const n of ["worker_ant", "ant_queen", "chupacabra", "rock_troll", "tree_lurker", "devils_horse", "idiot", "alien_gun", "astronaut_husk"]) {
  const e = ent(n); ok(!e.component_groups?.["qol:young"] && !e.components["minecraft:breedable"], n + ": no growth, no breeding");
}
console.log(process.exitCode ? "FAILED" : "all passed");

// idle wandering may never tie with or beat breeding (two trilobites ignored each other)
for (const n of Object.values(SIZES).flat()) {
  const c = ent(n).components;
  for (const k of ["minecraft:behavior.random_stroll", "minecraft:behavior.random_swim", "minecraft:behavior.random_fly"]) ok(!c[k] || c[k].priority > 3, n + ": " + k + " blocks breeding");
}
