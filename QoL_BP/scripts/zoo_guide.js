// Where things are in the zoo, in words: the name of the place somebody stands in (the line under the minimap), and one goal per player that the minimap leads to.
// Chosen at the map on the hub's wall (zoo_mural.js). In memory only. No game calls here; the plan is handed in, so that map.js can use this without knowing the zoo.
import { FLOOR, HALF, TRACK, COURT, UP } from "./zoo_land.js";
import { HOUSE } from "./zoo_bugs.js";
import { PIT, TEMPLE } from "./zoo_gods.js";
import { byKind, plain } from "./zoo_catalog.js";
import { isleOf } from "./zoo_isles.js";
import { spotFor, titleOf } from "./pantheon.js";

let planOf = () => null;
export const usePlan = (f) => { planOf = f; };
const WING = { east: "East wing", west: "West wing", north: "North wing", south: "South wing" };
const rect = (x0, x1, z0, z1) => ({ x0, x1, z0, z1 });
const F = FLOOR;
/** What stands on the main island, the small before the large that holds it. `part`: its shelf in Zoo Map (PARTS); `to`: where a visitor arrives, `look`: what they then have before them. */
export const OUTSIDE = [
  { part: "houses", title: "Museum Hub", ...rect(-22, 21, -22, 21), to: [0, F + 1, 0], look: [-12, F + 5, -23] }, { part: "nature", title: "Open Grounds", ...rect(25, 33, 25, 33), to: [29, F + 1, 29], look: [60, F + 3, 50] },
  { part: "games", title: "Arena", ...COURT, to: [82, F + 1, 75], look: [82, F + 2, 60] }, { part: "games", title: "Race Track", ...TRACK, to: [47, F + 1, 40], look: [72, F + 1, 40] },
  { part: "games", title: "Ruins to Jump", ...rect(38, 96, 83, 124), to: [40, F + 1, 103], look: [66, F + 5, 103] },
  { part: "houses", title: "Residence", ...rect(40, 122, -68, -31), to: [81, F + 1, -32], look: [81, F + 5, -50] }, { part: "nature", title: "Cliffs and Falls", ...rect(33, 121, -124, -69), to: [62, F + 1, -71], look: [84, F + 12, -98] }, { part: "nature", title: "Mountain", ...rect(56, 124, -196, -125), to: [78, F + 6, -128], look: [90, F + 44, -161] },
  { part: "nature", title: "Woods and Trail", ...rect(-112, -29, -114, -29), to: [-31, F + 1, -30], look: [-60, F + 3, -42] }, { part: "nature", title: "Lake", ...rect(-130, -38, 30, 132), to: [-39, F + 2, 75], look: [-86, F + 1, 82] },
  { part: "houses", title: "Insect House", ...rect(HOUSE.x - HOUSE.half, HOUSE.x + HOUSE.half, HOUSE.z0 - 8, HOUSE.z1), to: [HOUSE.x, F + 1, HOUSE.z0 - 7], look: [HOUSE.x, F + 6, HOUSE.z0] },
  { part: "houses", title: "Gods and Monsters", ...rect(TEMPLE.x - TEMPLE.half, TEMPLE.x + TEMPLE.half, TEMPLE.z0 - 8, TEMPLE.z1), to: [TEMPLE.x, F + 1, TEMPLE.z0 - 8], look: [TEMPLE.x, F + 7, TEMPLE.z0] },
  ...[["the Overworld", -1, -1], ["Mars", 1, -1], ["the Nether", -1, 1], ["the End", 1, 1]].map(([name, sx, sz]) => ({ part: "gates", title: `Gate to ${name}`, ...rect(Math.min(sx * 184, sx * 204), Math.max(sx * 184, sx * 204), Math.min(sz * 184, sz * 204), Math.max(sz * 184, sz * 204)), to: [sx * 193, F + 1, sz * 185], look: [sx * 194, F + 4, sz * 194] })),
].map(({ part, title, x0, x1, z0, z1, to, look }) => ({ part, title, x0, x1, z0, z1, y: F + 1, to: { x: to[0] + 0.5, y: to[1], z: to[2] + 0.5 }, look: { x: look[0] + 0.5, y: look[1], z: look[2] + 0.5 } }));
const inside = (r, x, z, more = 0) => x >= r.x0 - more && x <= r.x1 + 1 + more && z >= r.z0 - more && z <= r.z1 + 1 + more;
const wingAt = (p, x, z) => { const a = Math.abs(x), b = Math.abs(z), w = a >= b ? (x > 0 ? "east" : "west") : z > 0 ? "south" : "north"; return Math.min(a, b) <= 22 && Math.max(a, b) <= (p.ends[w] ?? 0) + 4 ? w : null; };
const cleaned = (title) => plain(title).split("\n")[0].split("\u00a7")[0].trim();

/** The two houses beside the museum: everything between their outer walls, both floors, and the gods' cavern behind theirs. */
const HOUSES = { insects: { title: "Insect House", halls: [rect(HOUSE.x - HOUSE.half, HOUSE.x + HOUSE.half, HOUSE.z0 - 1, HOUSE.z1 + 1)], deep: HOUSE.deep }, gods: { title: "Gods and Monsters", halls: [rect(TEMPLE.x - TEMPLE.half, TEMPLE.x + TEMPLE.half, TEMPLE.z0, TEMPLE.z1), rect(TEMPLE.x - PIT.half, TEMPLE.x + PIT.half, TEMPLE.z1, PIT.z1)], deep: TEMPLE.deep } };
/** Which of them one is in, and there the room one stands before. */
function houseAt(p, x, y, z) {
  const key = Object.keys(HOUSES).find((k) => y >= F - HOUSES[k].deep - 1 && y < F + 10 && HOUSES[k].halls.some((r, i) => (i === 0 || y < F - 2) && inside(r, x, z)));
  if (!key) return undefined;
  const far = (e) => Math.hypot(Math.max(e.x0 - x, 0, x - e.x1 - 1), Math.max(e.z0 - z, 0, z - e.z1 - 1));
  const sign = (e) => Math.hypot(e.sign.x + 0.5 - x, e.sign.z + 0.5 - z);
  const e = p.rooms.filter((r) => r.house === key && y >= r.y - 1 && y < r.y + r.high).sort((a, b) => sign(a) - sign(b))[0];
  return e && far(e) < 5 ? plain(e.title) : HOUSES[key].title;
}
/** The name of the place at x, y, z of an island: short, for one line. */
export function placeName(x, y, z, dimId) {
  const own = dimId && isleOf(dimId); if (own?.places) return own.places().find((r) => inside(r, x, z))?.title ?? own.title;
  const p = planOf();
  if (!p || Math.abs(x) > HALF || Math.abs(z) > HALF) return x < 0 ? (z < 0 ? "Zoo: Overworld" : "Zoo: Nether") : z < 0 ? "Zoo: Mars" : "Zoo: The End";
  const house = houseAt(p, x, y, z); if (house) return house;
  if (y < FLOOR - 2) {
    const room = p.safari.find((r) => inside(r, x, z) && y >= r.y - 1 && y <= r.y + 22);
    if (room) return cleaned(room.title);
    const cell = p.exhibits.find((e) => e.wing === "basement" && x >= e.x0 && x < e.x1 && z >= e.z0 - 6 && z <= e.z1 && Math.abs(y - e.y) < 9);
    return cell ? plain(cell.title) : x < -104 && x > -148 ? "Sewer" : y > FLOOR - 16 ? "Basement" : "Safari";
  }
  if (Math.max(Math.abs(x), Math.abs(z)) <= 22) return "Museum Hub";
  const wing = y < FLOOR + 40 ? wingAt(p, x, z) : null;
  if (wing) {
    const floor = y >= UP ? 1 : 0, along = wing === "east" || wing === "west" ? ["x0", "x1", x] : ["z0", "z1", z], over = wing === "east" || wing === "west" ? "z0" : "x0", across = over === "z0" ? z : x;
    const near = p.exhibits.filter((e) => e.wing === wing && e.floor === floor && along[2] >= e[along[0]] && along[2] < e[along[1]]).sort((a, b) => Math.abs(a[over] - across) - Math.abs(b[over] - across));
    const mine = near.find((e) => (e[over] >= 0) === (across >= 0));
    return mine ? plain(mine.title) : WING[wing];
  }
  return OUTSIDE.find((r) => inside(r, x, z))?.title ?? "Zoo Island";
}

const OUT = { 2: [0, -1], 3: [0, 1], 4: [-1, 0], 5: [1, 0] };                                  // the way a sign looks: towards the visitor
const size = (m) => (m.w ?? 1) ** 2 * (m.h ?? 1) * (m.still?.age === "young" ? 0.1 : m.still?.age === "teen" ? 0.4 : 1);
/** Where one stands before a room: `back` steps from its sign, a little to the side of the animal that fills the room (right beside a high post), and looking at it. */
function before(e, back) {
  const [ox, oz] = OUT[e.face], sx = e.sign.x + 0.5, sz = e.sign.z + 0.5, main = [...e.members].sort((a, b) => size(b) - size(a))[0];
  const look = { x: main.spot.x, y: (main.y ?? e.y + 1) + Math.min((main.h ?? 1) / 2, 2), z: main.spot.z }, side = ((ox ? look.z - sz : look.x - sx) < 0 ? -1 : 1) * (e.button.top ? 1 : 2);
  return { to: { x: sx + ox * back + (ox ? 0 : side), y: e.y + 1, z: sz + oz * back + (ox ? side : 0) }, look };
}
/** Where an animal without a room stands: its figure in the Pantheon (the design in use first). */
export function pantheonOf(is) {
  const s = spotFor(is); if (!s) return undefined;
  return { isle: "tests", title: titleOf(s.body), note: "in the Pantheon", button: "See It in the Pantheon", x: s.to.x, y: s.to.y, z: s.to.z, ids: [], at: rect(s.slot[0], s.slot[1], s.to.z - 3, s.to.z + 3), to: s.to, look: s.look };
}
/** The goal that a room is. */
const of = (e) => {
  const house = HOUSES[e.house], below = e.level < 0 ? ", downstairs" : "", down = e.wing === "basement" && !house, v = before(e, house ? e.stand : down ? 3 : e.floor > 0 ? 2 : 3);
  return { title: plain(e.title), note: house ? `${e.house === "gods" ? "gods and monsters" : "insect house"}${below}` : down ? "in the basement" : `${WING[e.wing].toLowerCase()}, ${e.floor > 0 ? "upstairs" : "ground floor"}`, ...v.to, ...v, ids: e.members.map((m) => m.alive ?? m.id) };
};
const near = (g) => ({ ...g, at: rect(g.x - 6, g.x + 5, g.z - 6, g.z + 5) });
/** The room of an animal: where `is` says yes to the star, else where it is shown with others. */
export function roomOf(is) {
  const p = planOf(); if (!p) return undefined;
  const all = p.rooms, e = all.find((x) => is(x.members[0]?.alive ?? x.members[0]?.id)) ?? all.find((x) => x.members.some((m) => is(m.alive ?? m.id)));
  return e && near(of(e));
}
/** The places of the main island, by shelf. Games and nature will have islands of their own: their rows then move to zoo_isles.js. */
const PARTS = [["houses", "Houses", "zoo"], ["games", "Games", "quick"], ["nature", "Nature", "zoo_grounds"], ["gates", "Gates", "view_surface"]];
/** What another island offers, as goals. */
export const placesOf = (i) => i.places().map((r) => ({ isle: i.key, title: r.title, note: r.note, icon: r.icon, x: (r.x0 + r.x1 + 1) / 2, y: r.y, z: (r.z0 + r.z1 + 1) / 2, ids: [], at: r, to: r.to, look: r.look }));
/** Everything one can go to on the main island, by kind of animal (zoo_catalog.js), then the living ones and the places outside: [{ title, face, goals: [{ title, note, x, y, z, ids, at, to, look }] }]. `to` is where the visitor arrives and `look` what they look at; x, y, z and `at` are the place and the ground the star of the minimap leads to. */
export function guide() {
  const p = planOf(); if (!p) return [];
  const landing = (r) => { const to = { x: r.sign.x + 1.5, y: r.y + 1, z: r.sign.z + 0.5 - r.into * 3 }; return { ...to, to, look: { x: r.sign.x + 8, y: r.y + 3, z: r.front + r.into * 20 } }; };      // right of the sign: left of it stands the lookout
  return [...byKind(p.rooms).map((k) => ({ key: "animals", title: k.title, face: k.face, goals: k.list.map((e) => near(of(e))) })),
    { key: "safari", title: "Living Animals", goals: p.safari.filter((r) => r.members.length).map((r) => near({ title: cleaned(r.title), note: "deep under the basement", ...landing(r), ids: r.members.map((m) => m.id) })) },
    ...PARTS.map(([key, title, icon]) => ({ key, title, icon, goals: OUTSIDE.filter((r) => r.part === key).map((r) => ({ title: r.title, note: "on the island", x: (r.x0 + r.x1 + 1) / 2, y: r.y, z: (r.z0 + r.z1 + 1) / 2, ids: [], at: r, to: r.to, look: r.look })) }))];
}

// ---- one goal a player
const goals = new Map();
export const goalOf = (id) => goals.get(id);
/** The goal the minimap can lead to from this dimension. */
export const goalIn = (id, dimId) => { const g = goals.get(id); return g && isleOf(dimId)?.key === (g.isle ?? "zoo") ? g : null; };
export function setGoal(id, goal) { if (goal) goals.set(id, goal); else goals.delete(id); }
export const there = (g, l) => inside(g.at, l.x, l.z, 2) && Math.abs(l.y - g.y) < (g.ids.length ? 5 : 60);
