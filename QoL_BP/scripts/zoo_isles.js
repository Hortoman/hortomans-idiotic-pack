// THE ZOO IN ISLANDS: what an island is, in one list. Everything that has to know them reads it here: who may build and enter (zoo_isle.js), Zoo Map, the line under the minimap, the wheel and the big menu, and every rule that holds "in the zoo".
// A new island is a row here. short: a few words under its name. icon: its picture in every menu. ask: what is said before the first step onto it, for one that lies apart. key: its name in the world's memory. dim: the dimension it lies in. land: what is cleared and built. ops: its blocks. places: what Zoo Map offers there. plan: its rooms and figures, if it has any (zoo.js tends them). chests: where its supplies stand. low: below this height nobody has ground under him (without it 24 under the floor). Nature, the oldest, keeps the key "zoo": it has a builder of its own (zoo.js) and its places in zoo_guide.js.
// arrive, look: where one comes to stand, and what one has before one.
// WHY AN ISLAND HAS A DIMENSION OF ITS OWN: far out in qol:zoo the four endless lands (zoo_terrain.js) would lay ground round and through them and hold people back while they do; here nothing has to step aside, hall, track and court keep their old coordinates, and a world that exists gets the empty dimension the next time it is opened.
import { FLOOR as F, LAB, hall } from "./zoo_land.js";
import { GROUND, PATH, pantheon } from "./pantheon.js";
import { ARRIVE, GAMES_DIM, games, LAND, LOOK, PLACES } from "./zoo_games.js";
import * as M from "./zoo_museum.js";

const plaza = () => ({ x0: 96, x1: LAB.x1, z0: pantheon().z0, z1: LAB.z0 - 1 });
const land = () => { const p = pantheon(); return [{ x0: p.x0 - 2, x1: LAB.x1 + 2, z0: p.z0 - 2, z1: Math.max(LAB.z1, p.z1) + 2 }]; };
function tests() {
  const [l] = land(), a = plaza(), half = (LAB.x0 + LAB.x1) / 2, ops = [[l.x0, F, l.z0, l.x1, F, l.z1, GROUND]];
  for (const [x0, z0, x1, z1] of [[l.x0, l.z0, l.x1, l.z0], [l.x0, l.z1, l.x1, l.z1], [l.x0, l.z0, l.x0, l.z1], [l.x1, l.z0, l.x1, l.z1]]) ops.push([x0, F + 1, z0, x1, F + 4, z1, "barrier"]);   // round it there is nothing at all
  ops.push([96, F, a.z0, 100, F, a.z1, PATH], [half - 1, F, a.z1 - 10, half + 1, F, a.z1, PATH], [100, F, a.z1 - 10, half + 1, F, a.z1 - 6, PATH], [96, F + 5, a.z0, l.x1 - 1, F + 5, a.z1, "light_block_15"]);
  ops.push(...pantheon().ops); hall((x0, y0, z0, x1, y1, z1, type) => ops.push([x0, y0, z0, x1, y1, z1, type]));
  return ops;
}
const HALL = { title: "Test Hall", note: "scenes to judge, and the performance test", icon: "zoo_tests", x0: LAB.x0, x1: LAB.x1, z0: LAB.z0, z1: LAB.z1, y: F + 1, to: LAB.stand, look: { x: LAB.stand.x, y: F + 4, z: LAB.board } };
export const ISLES = [
  { key: "museum", title: "Museum", short: "the best, by scene", icon: "zoo_museum", dim: M.MUSEUM_DIM, land: () => [M.LAND], ops: M.museum, arrive: M.ARRIVE, look: M.LOOK, low: M.LOW, places: () => M.PLACES, plan: M.museumPlan, chests: M.CHESTS },
  { key: "zoo", title: "Nature", short: "animals, land, gates", icon: "zoo_nature", dim: "qol:zoo" },
  { key: "games", title: "Games", short: "race, fight, jump", icon: "zoo_games", ask: "The Games island lies apart from the zoo, in a place of its own.", dim: GAMES_DIM, land: () => [LAND], ops: games, arrive: ARRIVE, look: LOOK, places: () => PLACES },
  { key: "tests", title: "Tests", short: "hall, Pantheon", icon: "zoo_tests", ask: "The Tests island lies apart from the zoo, in a place of its own.", dim: "qol:tests", land, ops: tests, arrive: { x: 101, y: F + 1, z: 80.5 }, look: { x: 80, y: F + 2, z: 80.5 },
    places: () => [HALL, ...pantheon().halls.map((h) => ({ title: `Pantheon: ${h.title}`, note: `${h.count} bodies, all standing still`, icon: `zoo_${h.key}`, x0: h.x0, x1: h.x1, z0: h.z0, z1: h.z1, y: F + 1, to: h.to, look: h.look }))] },
];
export const isle = (key) => ISLES.find((i) => i.key === key);
export const TESTS = isle("tests");
export const isleOf = (dimId) => ISLES.find((i) => i.dim === dimId);
/** WHERE ONE CAN GO, as a visitor thinks of it, in the order every menu shows: the first page of Zoo Map, and the keys of its wheel (menu.js). Name, line and picture of a destination stand here and nowhere else.
 *  An island, or a place that deserves a door of its own: the two halls of the Pantheon lie on Tests, and nobody looks for the creatures under that name. place: where the door leads at once; without it the island's own page opens. Pictures: make_zoo_icons.py. */
export function doors() {
  const own = ({ key, title, short, icon }) => ({ key, isle: key, title, short, icon }), [hall, active, archive] = TESTS.places(), at = (key, title, short, place) => ({ key, isle: "tests", title, short, icon: place.icon, place });
  return [own(isle("museum")), at("active", "Pantheon", "active creatures", active), at("archive", "Archive", "old creatures", archive), own(isle("zoo")), own(isle("games")), at("hall", hall.title, "try, measure", hall)];
}
/** Anywhere in the zoo, whichever island: nothing of the wild, of events or of his own book counts there. */
export const isZoo = (dimId) => ISLES.some((i) => i.dim === dimId);
