// What T35 adds to tools/roster.json (which gives hall, family and order): who shares an exhibit, and each one's biome.
// A new mob needs nothing here to appear: its own exhibit, biome from water or land.
const GROUPS = [
  [/^(worker_ant|soldier_ant|ant_queen|ant_larva)$/, "Leafcutter ants"],
  [/^look_termite_/, "Termites"], [/^look_beetle_/, "Dung beetles"], [/^look_rhino_/, "Rhinoceros beetles"],
  [/^mantis(_male)?$/, "Mantis"],
  [/^look_humbaba_/, "Humbaba"], [/^(look_)?baryonyx/, "Baryonyx"], [/^(look_)?therizinosaurus/, "Therizinosaurus"], [/^(look_)?solifuge/, "Giant Solifuge"],   // one exhibit per species, however many designs (his word, 2026-12-30)
  [/^alien_/, "Aliens"], [/^astronaut_/, "Astronauts"],
];
const BIOMES = {
  jungle: ["baryonyx", "look_baryonyx", "komodo", "spitter", "look_pangolin", "worker_ant", "soldier_ant", "ant_queen", "ant_larva", "mantis", "mantis_male", "look_rhino", "uropygid"],
  savanna: ["maip", "saurophaganax", "hatzegopteryx", "kangaroo", "look_diprotodon", "look_thylacoleo", "look_termite"],
  desert: ["chupacabra", "gigantoraptor", "solifuge", "scorpion"],
  forest: ["microraptor", "therizinosaurus", "look_therizinosaurus", "sharovipteryx", "look_megatherium", "look_palorchestes", "look_echidna", "shrew", "tree_lurker", "devils_horse"],
  swamp: ["deinocheirus", "look_whollydooleya", "jaekelopterus", "mixopterus"],
  shore: ["pelican", "frigatebird", "seagull"],
  sea: ["mosasaur", "elasmosaur", "anomalocaris", "trilobite"],
  cave: ["look_humbaba", "amblypygid", "rock_troll"],
  mars: ["alien_", "astronaut_"],
  meadow: ["look_beetle", "idiot"],
};
const short = (id) => id.slice(id.indexOf(":") + 1);
const matches = (s, n) => s === n || ((n.endsWith("_") || n.startsWith("look_")) && s.startsWith(n));
export function catalog(mob) {
  const s = short(mob.id);
  const biome = Object.keys(BIOMES).find((b) => BIOMES[b].some((n) => matches(s, n))) ?? (mob.water ? "sea" : "meadow");
  const hall = mob.hall ?? (mob.large ? "large" : "medium");
  return { group: GROUPS.find(([re]) => re.test(s))?.[1], biome, hall, basement: hall === "basement", family: mob.family ?? "misc", place: mob.place ?? 1e6 };
}
/** One exhibit: every animal that belongs together, each size of each, in the roster's order. */
export function exhibitGroups(members) {
  const out = new Map();
  for (const m of [...members].sort((a, b) => (a.place ?? 1e6) - (b.place ?? 1e6))) {
    const c = catalog(m), key = c.group ?? m.id;
    let g = out.get(key);
    if (!g) out.set(key, (g = { title: c.group ?? m.name.replace(/ \((young|teenage)\)$/, ""), ...c, members: [], water: false }));
    g.members.push(m); g.water ||= !!m.water;
  }
  return [...out.values()];
}
