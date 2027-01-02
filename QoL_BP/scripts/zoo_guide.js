// Where things are in the zoo, in words: the name of the place somebody stands in (the line under the minimap), and one goal per player that the minimap leads to.
// Chosen at the map on the hub's wall (zoo_mural.js). In memory only. No game calls here; the plan is handed in, so that map.js can use this without knowing the zoo.
import { FLOOR, HALF, PAVILION, PLAZA } from "./zoo_land.js";
import { PIT, TEMPLE } from "./zoo_gods.js";
import { PLACES } from "./zoo_museum.js";
import { plain } from "./zoo_catalog.js";
import { doors, isle, isleOf } from "./zoo_isles.js";
import { spotFor, titleOf } from "./pantheon.js";

let planOf = () => null;                       // dimension -> what stands there (planIn in zoo.js)
export const usePlan = (f) => { planOf = f; };
const MUSEUM = isle("museum").dim, NATURE = isle("zoo").dim;
const rect = (x0, x1, z0, z1) => ({ x0, x1, z0, z1 });
const F = FLOOR;
/** What stands on Nature, the small before the large that holds it. `to`: where a visitor arrives, `look`: what they then have before them. */
export const OUTSIDE = [
  ["Plaza", "where one arrives", "zoo_grounds", [-PLAZA, PLAZA, -PLAZA, PLAZA], [0, F + 1, 0], [PAVILION.x1, F + 4, 13]], ["Residence", "a house, guests and a pool", "zoo", [40, 122, -68, -31], [81, F + 1, -32], [81, F + 5, -50]],
  ["Cliffs and Falls", "to climb and to glide from", "zoo_grounds", [33, 121, -124, -69], [62, F + 1, -71], [84, F + 12, -98]], ["Mountain", "the highest place", "zoo_grounds", [56, 124, -196, -125], [78, F + 6, -128], [90, F + 44, -161]],
  ["Woods and Trail", "a walk under trees", "zoo_grounds", [-112, -29, -114, -29], [-31, F + 1, -30], [-60, F + 3, -42]], ["Lake", "water, an islet, the sewer's mouth", "zoo_grounds", [-130, -38, 30, 132], [-39, F + 2, 75], [-86, F + 1, 82]],
  ...[["the Overworld", -1, -1], ["Mars", 1, -1], ["the Nether", -1, 1], ["the End", 1, 1]].map(([name, sx, sz]) => [`Gate to ${name}`, "endless land behind it", "view_surface", [Math.min(sx * 184, sx * 204), Math.max(sx * 184, sx * 204), Math.min(sz * 184, sz * 204), Math.max(sz * 184, sz * 204)], [sx * 193, F + 1, sz * 185], [sx * 194, F + 4, sz * 194]]),
].map(([title, note, icon, r, to, look]) => ({ title, note, icon, ...rect(...r), y: F + 1, to: { x: to[0] + 0.5, y: to[1], z: to[2] + 0.5 }, look: { x: look[0] + 0.5, y: look[1], z: look[2] + 0.5 } }));
const inside = (r, x, z, more = 0) => x >= r.x0 - more && x <= r.x1 + 1 + more && z >= r.z0 - more && z <= r.z1 + 1 + more;
const cleaned = (title) => plain(title).split("\n")[0].split("\u00a7")[0].trim();

/** On the museum island: the room one stands before, else the house one is in. */
function museumName(x, y, z) {
  const deep = y < F - 2, h = PLACES.find((r) => (r.key === "gods" ? (deep ? inside(rect(TEMPLE.x - PIT.half, TEMPLE.x + PIT.half, TEMPLE.z0, PIT.z1), x, z) : inside(rect(TEMPLE.x - TEMPLE.half, TEMPLE.x + TEMPLE.half, TEMPLE.z0, TEMPLE.z1), x, z)) : !deep && inside({ ...r, z0: r.key === "insects" ? r.z0 + 7 : r.z0 }, x, z)));
  if (!h) return PLACES.find((r) => !deep && Math.hypot(r.to.x - x, r.to.z - z) < 4)?.title ?? isle("museum").title;      // before its door
  const far = (e) => Math.hypot(Math.max(e.x0 - x, 0, x - e.x1 - 1), Math.max(e.z0 - z, 0, z - e.z1 - 1)), sign = (e) => Math.hypot(e.sign.x + 0.5 - x, e.sign.z + 0.5 - z);
  const e = (planOf(MUSEUM)?.rooms ?? []).filter((r) => r.house === h.key && y >= r.y - 1 && y < r.y + r.high).sort((a, b) => sign(a) - sign(b))[0];
  return e && far(e) < 7 ? plain(e.title) : h.title;
}
/** The name of the place at x, y, z of an island: short, for one line. */
export function placeName(x, y, z, dimId) {
  if (dimId === MUSEUM) return museumName(x, y, z);
  const own = dimId && isleOf(dimId); if (own?.ops) return own.places().find((r) => inside(r, x, z))?.title ?? own.title;
  const p = planOf(NATURE);
  if (!p || Math.abs(x) > HALF || Math.abs(z) > HALF) return x < 0 ? (z < 0 ? "Zoo: Overworld" : "Zoo: Nether") : z < 0 ? "Zoo: Mars" : "Zoo: The End";
  if (y < F - 2) { const room = p.safari.find((r) => inside(r, x, z) && y >= r.y - 1 && y <= r.y + 22); return room ? cleaned(room.title) : x < -104 && x > -148 ? "Sewer" : "Safari"; }
  return OUTSIDE.find((r) => inside(r, x, z))?.title ?? "Nature";
}

const size = (m) => (m.w ?? 1) ** 2 * (m.h ?? 1) * (m.still?.age === "young" ? 0.1 : m.still?.age === "teen" ? 0.4 : 1);
/** Where one stands before a room: at the middle of it, looking at the animal that fills it. */
function before(e) {
  const main = [...e.members].sort((a, b) => size(b) - size(a))[0];
  const look = { x: main.spot.x, y: (main.y ?? e.y + 1) + Math.min((main.h ?? 1) / 2, 2), z: main.spot.z };
  return { to: { x: e.view.x, y: e.y + 1, z: e.view.z }, look };
}
/** Where an animal without a room stands: its figure in the Pantheon (the design in use first). */
export function pantheonOf(is) {
  const s = spotFor(is); if (!s) return undefined;
  return { isle: "tests", title: titleOf(s.body), note: "in the Pantheon", button: "See It in the Pantheon", x: s.to.x, y: s.to.y, z: s.to.z, ids: [], at: rect(s.slot[0], s.slot[1], s.to.z - 3, s.to.z + 3), to: s.to, look: s.look };
}
/** The goal that a room is. */
const of = (e) => { const v = before(e); return { isle: "museum", title: plain(e.title), note: `${PLACES.find((h) => h.key === e.house).title.toLowerCase()}${e.level < 0 ? ", downstairs" : ""}`, ...v.to, ...v, ids: e.members.map((m) => m.alive ?? m.id) }; };
const near = (g) => ({ ...g, at: rect(g.x - 6, g.x + 5, g.z - 6, g.z + 5) });
/** The room of an animal: where `is` says yes to the star, else where it is shown with others. */
export function roomOf(is) {
  const all = planOf(MUSEUM)?.rooms ?? [], e = all.find((x) => is(x.members[0].alive)) ?? all.find((x) => x.members.some((m) => is(m.alive)));
  return e && near(of(e));
}
const goal = (i, r) => ({ isle: i.key, title: r.title, note: r.note, icon: r.icon, x: (r.x0 + r.x1 + 1) / 2, y: r.y, z: (r.z0 + r.z1 + 1) / 2, ids: [], at: r, to: r.to, look: r.look });
const landing = (r) => { const to = { x: r.sign.x + 1.5, y: r.y + 1, z: r.sign.z + 0.5 - r.into * 3 }; return { ...to, to, look: { x: r.sign.x + 8, y: r.y + 3, z: r.front + r.into * 20 } }; };      // right of the sign: left of it stands the lookout
/** What an island offers, as goals. Nature: first the living ones, deep under its plaza, then what lies on it. A goal: { isle, title, note, x, y, z, ids, at, to, look }; `to` is where the visitor arrives and `look` what they look at; x, y, z and `at` are the place and the ground the star of the minimap leads to. */
export const placesOf = (i) => (i.ops ? i.places().map((r) => goal(i, r)) : [...(planOf(NATURE)?.safari ?? []).filter((r) => r.members.length).map((r) => near({ isle: i.key, title: "Living Animals", note: `${cleaned(r.title)}, deep under the plaza`, ...landing(r), ids: r.members.map((m) => m.id) })), ...OUTSIDE.map((r) => goal(i, r))]);
/** The houses of the museum, each with its door and its rooms: [{ title, icon, goals }]. */
export const houses = () => PLACES.map((h) => ({ title: h.title, icon: h.icon, goals: [{ ...goal(isle("museum"), h), title: "To Its Door" }, ...(planOf(MUSEUM)?.rooms ?? []).filter((e) => e.house === h.key).map((e) => near(of(e)))] }));

/** The square of the museum, where one arrives: from it every house is in sight. */
export const square = () => { const { arrive, look, icon } = isle("museum"); return near({ isle: "museum", title: "Museum Square", note: "every house in sight", icon, ids: [], ...arrive, to: arrive, look }); };
/** Where a door of Zoo Map leads at once, if it does (doors in zoo_isles.js). */
export const doorGoal = (d) => d.place && goal(isle(d.isle), d.place);
/** The door somebody stands behind, if any: on Tests the hall he is in. */
export const doorAt = (x, y, z, dimId) => { const i = isleOf(dimId); return i && doors().find((d) => d.isle === i.key && (!d.place || inside(d.place, x, z))); };

// ---- one goal a player
const goals = new Map();
export const goalOf = (id) => goals.get(id);
/** The goal the minimap can lead to from this dimension. */
export const goalIn = (id, dimId) => { const g = goals.get(id); return g && isleOf(dimId)?.key === (g.isle ?? "zoo") ? g : null; };
export function setGoal(id, goal) { if (goal) goals.set(id, goal); else goals.delete(id); }
export const there = (g, l) => inside(g.at, l.x, l.z, 2) && Math.abs(l.y - g.y) < (g.ids.length ? 5 : 60);
