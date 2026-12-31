// Where things are in the zoo, in words: the name of the place somebody stands in (the line under the minimap), and one goal per player that the minimap leads to.
// Chosen at the map on the hub's wall (zoo_mural.js). In memory only. No game calls here; the plan is handed in, so that map.js can use this without knowing the zoo.
import { FLOOR, HALF, TRACK, COURT, LAB, UP } from "./zoo_land.js";
import { HOUSE } from "./zoo_bugs.js";

let planOf = () => null;
export const usePlan = (f) => { planOf = f; };
const WING = { east: "East wing", west: "West wing", north: "North wing", south: "South wing" };
const rect = (x0, x1, z0, z1) => ({ x0, x1, z0, z1 });
/** What stands outside, the small before the large that holds it. `y`: where to stand. */
export const OUTSIDE = [
  { title: "Arena", ...COURT }, { title: "Race Track", ...TRACK }, { title: "Performance Hall", ...LAB }, { title: "Ruins to Jump", ...rect(38, 96, 83, 124) },
  { title: "Residence", ...rect(40, 122, -68, -31) }, { title: "Cliffs and Falls", ...rect(33, 121, -124, -69) }, { title: "Mountain", ...rect(56, 124, -196, -125) },
  { title: "Woods and Trail", ...rect(-112, -29, -114, -29) }, { title: "Lake", ...rect(-130, -38, 30, 132) },
  { title: "Insect House", ...rect(HOUSE.x - HOUSE.half, HOUSE.x + HOUSE.half, HOUSE.z0, HOUSE.z1) },
  { title: "Gate to the Overworld", ...rect(-204, -184, -204, -184) }, { title: "Gate to Mars", ...rect(184, 204, -204, -184) }, { title: "Gate to the Nether", ...rect(-204, -184, 184, 204) }, { title: "Gate to the End", ...rect(184, 204, 184, 204) },
].map(({ title, x0, x1, z0, z1 }) => ({ title, x0, x1, z0, z1, y: FLOOR + 1 }));
const inside = (r, x, z, more = 0) => x >= r.x0 - more && x <= r.x1 + 1 + more && z >= r.z0 - more && z <= r.z1 + 1 + more;
const wingAt = (p, x, z) => { const a = Math.abs(x), b = Math.abs(z), w = a >= b ? (x > 0 ? "east" : "west") : z > 0 ? "south" : "north"; return Math.min(a, b) <= 22 && Math.max(a, b) <= (p.ends[w] ?? 0) + 4 ? w : null; };
const cleaned = (title) => title.split("\n")[0].split("\u00a7")[0].trim();

/** The name of the place at x, y, z of the zoo dimension: short, for one line. */
export function placeName(x, y, z) {
  const p = planOf();
  if (!p || Math.abs(x) > HALF || Math.abs(z) > HALF) return x < 0 ? (z < 0 ? "Zoo: Overworld" : "Zoo: Nether") : z < 0 ? "Zoo: Mars" : "Zoo: The End";
  if (y < FLOOR - 2) {
    const room = p.safari.find((r) => inside(r, x, z) && y >= r.y - 1 && y <= r.y + 22);
    if (room) return cleaned(room.title);
    const cell = p.exhibits.find((e) => e.wing === "basement" && x >= e.x0 && x < e.x1 && z >= e.z0 - 6 && z <= e.z1 && Math.abs(y - e.y) < 9);
    return cell ? cell.title : x < -104 && x > -148 ? "Sewer" : y > FLOOR - 16 ? "Basement" : "Safari";
  }
  if (Math.max(Math.abs(x), Math.abs(z)) <= 22) return "Museum Hub";
  const wing = y < FLOOR + 40 ? wingAt(p, x, z) : null;
  if (wing) {
    const floor = y >= UP ? 1 : 0, along = wing === "east" || wing === "west" ? ["x0", "x1", x] : ["z0", "z1", z], over = wing === "east" || wing === "west" ? "z0" : "x0", across = over === "z0" ? z : x;
    const near = p.exhibits.filter((e) => e.wing === wing && e.floor === floor && along[2] >= e[along[0]] && along[2] < e[along[1]]).sort((a, b) => Math.abs(a[over] - across) - Math.abs(b[over] - across));
    const mine = near.find((e) => (e[over] >= 0) === (across >= 0));
    return mine?.title ?? WING[wing];
  }
  return OUTSIDE.find((r) => inside(r, x, z))?.title ?? "Zoo Island";
}

/** Everything one can be led to, by part of the zoo: [{ title, goals: [{ title, note, x, y, z, ids, at }] }]. x and z are where the visitor stands, `at` the ground that counts as there. */
export function guide() {
  const p = planOf(); if (!p) return [];
  const of = (e) => {
    const down = e.wing === "basement", flat = e.wing === "east" || e.wing === "west", mx = (e.x0 + e.x1) / 2, mz = (e.z0 + e.z1) / 2, off = e.floor > 0 ? 5 : 3;
    return { title: e.title, note: down ? "the stairs beside the east chests" : e.floor > 0 ? "upstairs" : "ground floor", x: flat || down ? mx : mx > 0 ? off : -off, y: e.y + 1, z: down ? e.z0 - 2 : flat ? (mz > 0 ? off : -off) : mz, ids: e.members.map((m) => m.alive ?? m.id) };
  };
  const near = (g) => ({ ...g, at: rect(g.x - 6, g.x + 5, g.z - 6, g.z + 5) });
  const order = (e) => e.floor * 1000 + Math.max(Math.abs(e.x0 + e.x1), Math.abs(e.z0 + e.z1));
  const wing = (key, title) => ({ key, title, goals: p.exhibits.filter((e) => e.wing === key).sort((a, b) => order(a) - order(b)).map((e) => near(of(e))) });
  return [...Object.entries(WING).map(([k, t]) => wing(k, t)), wing("basement", "Basement"),
    { key: "safari", title: "Safari", goals: p.safari.filter((r) => r.members.length).map((r) => near({ title: cleaned(r.title), note: "through the basement, down its long stairs", x: r.sign.x, y: r.sign.y, z: r.sign.z, ids: r.members.map((m) => m.id) })) },
    { key: "outside", title: "Outside", goals: OUTSIDE.map((r) => ({ title: r.title, note: "on the island", x: (r.x0 + r.x1 + 1) / 2, y: r.y, z: (r.z0 + r.z1 + 1) / 2, ids: [], at: r })) }];
}

// ---- one goal a player
const goals = new Map();
export const goalOf = (id) => goals.get(id);
export function setGoal(id, goal) { if (goal) goals.set(id, goal); else goals.delete(id); }
export const there = (g, l) => inside(g.at, l.x, l.z, 2) && Math.abs(l.y - g.y) < (g.ids.length ? 5 : 60);
