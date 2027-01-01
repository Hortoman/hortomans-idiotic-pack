// What T35 adds to tools/roster.json (which gives hall, family and order): who shares an exhibit, and each one's biome.
// A new mob needs nothing here to appear: its own exhibit, biome from water or land.
// THREE HOUSES (layout 24, waits for his yes): real animals in the museum, every bug in the insect house, gods and monsters in a house of their own. "house" in tools/roster.json says which; none = the museum.
// HALLS says which hall, [ground floor, other floor], in the order in which the rooms are given out. Who stands nowhere here goes by its family (zoo_land.js) or, in the two other houses, takes the first free room.
export const HALLS = {
  east: [["Saurophaganax", "Baryonyx", "Maip", "Deinocheirus"], ["Komodo Dragon", "Spitter"]],
  south: [["Hatzegopteryx", "Therizinosaurus", "Gigantoraptor", "Pelican"], ["Microraptor", "Sharovipteryx", "Frigatebird", "Seagull"]],
  west: [["New Diprotodon", "New Megatherium", "New Thylacoleo", "New Palorchestes", "Kangaroo", "New Whollydooleya"], ["New Pangolin", "New Echidna", "Shrew"]],
  north: [["Mosasaur", "Elasmosaur", "Anomalocaris", "Jaekelopterus"], ["Mixopterus", "Trilobite"]],
  insects: [["Mantis", "Gigatitan", "Giant Scorpion", "Giant Solifuge", "Whip Scorpion", "Devils Horse"], ["Leafcutter ants", "Termites", "Dung beetles", "Whip Spider", "Rhinoceros beetles"]],
  gods: [["Idiot", "Rock Troll", "Tree Lurker", "Chupacabra", "Evil Fucking Skeletons", "Marrow Skeletons"], ["Nyarlathotep", "Pale Hydra", "Humbaba"]],
};
const GROUPS = [
  [/^(worker_ant|soldier_ant|ant_queen|ant_larva)$/, "Leafcutter ants"],
  [/^look_termite_/, "Termites"], [/^look_beetle_/, "Dung beetles"], [/^look_rhino_/, "Rhinoceros beetles"],
  [/^mantis(_male)?$/, "Mantis"],
  [/^look_humbaba_/, "Humbaba"], [/^nyarlathotep_/, "Nyarlathotep"], [/^hydra_/, "Pale Hydra"], [/^evil_skeleton$/, "Evil Fucking Skeletons"], [/^marrow_skeleton$/, "Marrow Skeletons"], [/^(look_)?baryonyx/, "Baryonyx"], [/^(look_)?therizinosaurus/, "Therizinosaurus"], [/^(look_)?solifuge/, "Giant Solifuge"],   // one exhibit per species, however many designs (his word, 2026-12-30)
  [/^alien_/, "Aliens"], [/^astronaut_/, "Astronauts"],
];
const BIOMES = {
  jungle: ["baryonyx", "look_baryonyx", "komodo", "spitter", "look_pangolin", "worker_ant", "soldier_ant", "ant_queen", "ant_larva", "mantis", "mantis_male", "gigatitan", "look_rhino", "uropygid"],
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
  return { group: GROUPS.find(([re]) => re.test(s))?.[1], biome, hall, basement: hall === "basement", house: mob.house ?? "museum", family: mob.family ?? "misc", place: mob.place ?? 1e6 };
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
/** "New" in a name told a repainted animal from the one it replaced. Where the old one is gone the word only confuses. */
export const plain = (title) => title.replace(/^New /, "");
// How the zoo's map sorts the animals: by what they are, which anybody can guess. The first line that fits wins; the last takes the rest.
const KINDS = [
  ["Insects & Spiders", "scorpion", (s, e) => e.house === "insects"],
  ["Gods & Monsters", "look_humbaba_phase4", (s, e) => e.house === "gods"],
  ["Dinosaurs & Lizards", "therizinosaurus", (s, e) => e.family === "kings" || /^(deinocheirus|gigantoraptor|saurophaganax|maip|komodo|spitter)$/.test(s)],
  ["Mammals", "look_diprotodon_adult", (s, e) => e.family === "megafauna" || /^(kangaroo|shrew)$/.test(s)],
  ["Fliers", "microraptor", (s, e) => e.family === "sky"],
  ["Sea", "mosasaur", (s, e) => e.family === "sea" || s === "trilobite"],
  ["Aliens & Astronauts", "alien_dome", () => true],
], ORDER = [2, 3, 4, 5, 0, 1, 6];
/** [{ title, face, list }]: every exhibit once, each kind in the order of the alphabet. */
export const byKind = (exhibits) => {
  const of = (e) => KINDS.find(([, , fits]) => fits(short(e.shows[0]), e));
  return ORDER.map((i) => KINDS[i]).map((k) => ({ title: k[0], face: "qol:" + k[1], list: exhibits.filter((e) => of(e) === k).sort((a, b) => (plain(a.title) < plain(b.title) ? -1 : 1)) })).filter((k) => k.list.length);
};
