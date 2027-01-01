// Which bodies are one species, and of what kind they are: for the museum's rule of one room a species (tests/museum_test.mjs) and for the order of the Pantheon.
const short = (id) => id.slice(id.indexOf(":") + 1);
const GROUPS = [
  [/^(worker_ant|soldier_ant|ant_queen|ant_larva)$/, "Leafcutter ants"],
  [/^look_termite_/, "Termites"], [/^look_beetle_/, "Dung beetles"], [/^look_rhino_/, "Rhinoceros beetles"],
  [/^mantis(_male)?$/, "Mantis"],
  [/^look_humbaba_/, "Humbaba"], [/^nyarlathotep_/, "Nyarlathotep"], [/^hydra_/, "Pale Hydra"], [/^evil_skeleton$/, "Evil Fucking Skeletons"], [/^marrow_skeleton$/, "Marrow Skeletons"], [/^(look_)?baryonyx/, "Baryonyx"], [/^(look_)?therizinosaurus/, "Therizinosaurus"], [/^(look_)?solifuge/, "Giant Solifuge"],
  [/^alien_/, "Aliens"], [/^astronaut_/, "Astronauts"],
];
/** The name that several bodies or members share, if they do. */
export const catalog = (mob) => ({ group: GROUPS.find(([re]) => re.test(short(mob.id)))?.[1] });
/** "New" in a name told a repainted animal from the one it replaced. Where the old one is gone the word only confuses. */
export const plain = (title) => title.replace(/^New /, "");
// How the Pantheon sorts the animals: by what they are, which anybody can guess. The first line that fits wins; the last takes the rest.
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
