// What the zoo looks like, as plain lists of block fills [x0, y0, z0, x1, y1, z1, block] in the order they are placed. Pure: no game, so the test can read it.
// READ .synaptic/knowledge/game/zoo-spirit.md BEFORE CHANGING ANYTHING IN THE ZOO: what is sacred and who owns which ground.
// THE PLAN THAT LETS IT GROW FOR EVER (his order, 2026-12-28):
//   - The hub (spawn, supply chests, utilities) is the exact centre, 0 0.
//   - Museum wings leave the hub along the four axes. A wing only ever gets longer, inside a corridor CORRIDOR blocks to each side of its axis.
//   - Everything else is in the four corners between the corridors, inside a central square of HALF blocks, so no wing can ever reach it.
//   - Paths leave the hub diagonally, so they never cross a wing.
// The museum (T35, his design with me): two floors like a mall, Victorian stone, iron and glass. A hallway down the middle of each wing, rooms either side,
// walkways above it, open down the middle up to an arched glass roof on ribs. Monsters and people: the basement under the hub.
// Deeper still, under the basement: the safari (zoo_safari.js).
// All four wings are open (2026-12-29). Since 2027-01-01 only real animals hang here; the bugs, the gods and the monsters have houses of their own (zoo_bugs.js, zoo_gods.js). Which animal goes where: HALLS in zoo_catalog.js. No upper limit here.
import { HALLS, exhibitGroups } from "./zoo_catalog.js";
import { safari, safariPlan } from "./zoo_safari.js";
import { DIORAMAS, cast, cell, stage, staged, backdrop } from "./zoo_dioramas.js";
import * as O from "./zoo_outdoors.js";
import { housePlan, insectHouse } from "./zoo_bugs.js";
import { gods, templePlan } from "./zoo_gods.js";
export const FLOOR = 64;
const F = FLOOR;
export const WINGS = ["east", "west", "north", "south"];
export const TRACK = { x0: 38, x1: 126, z0: 37, z1: 83, wide: 6, line: 54, hurdles: [58, 72, 86, 100, 114] };   // the race track (zoo_race.js)
export const COURT = { x0: 44, x1: 120, z0: 43, z1: 77 };   // the fighting court: all the ground inside the track (his order, 2026-12-31; zoo_arena.js)
export const POSTS = { race: [54, 35], arena: [57, 35] };    // race clock and bell side by side, at the start line: one place for both
export const LAB = { x0: 97, x1: 123, z0: 85, z1: 121, high: 10, board: 99, front: 101, stand: { x: 110.5, y: F + 1, z: 88.5 }, post: { x: 107, y: F + 1, z: 90 },
  pen: { x0: 99, x1: 121, z0: 103, z1: 118 } };   // the test hall on the Tests island (zoo_lab.js): stand at the north end and look south
export const CORE = 128;
export const HALF = 224;           // the island is -HALF .. HALF - 1 both ways (T40.7: 128 until 2.81.0); the amenities stand inside CORE. Its land: zoo_island.js
export const CORRIDOR = 28;                      // half width reserved for a wing
export const DOME = { half: 20, high: 10, cap: 6 };     // the roof: half width, rise above the walls, how far the porch reaches
export const UP = F + 10, SPRING = F + 18;               // the upper floor's slab; where the roof starts to curve
const BOX0 = 24;                                  // where a wing's first room starts; the hub roof reaches 20
/** A wing is built in its own terms (u = out from the centre, v = across) and turned into the world here. */
const TURN = { east: (u, v) => [u, v], west: (u, v) => [-u, -v], south: (u, v) => [-v, u], north: (u, v) => [v, -u] };

const noise = (a, b) => (Math.imul(a, 73856093) ^ Math.imul(b, 19349663) ^ Math.imul(a + b, 83492791)) >>> 7;
const rect = (wing, u0, u1, v0, v1) => {
  const [ax, az] = TURN[wing](u0, v0), [bx, bz] = TURN[wing](u1, v1);
  return { x0: Math.min(ax, bx), x1: Math.max(ax, bx), z0: Math.min(az, bz), z1: Math.max(az, bz) };
};
const list = () => {
  const ops = [];
  const box = (x0, y0, z0, x1, y1, z1, type) => ops.push([x0, y0, z0, x1, y1, z1, type]);
  const walls = (x0, y0, z0, x1, y1, z1, type) => {
    box(x0, y0, z0, x1, y1, z0, type); box(x0, y0, z1, x1, y1, z1, type);
    box(x0, y0, z0, x0, y1, z1, type); box(x1, y0, z0, x1, y1, z1, type);
  };
  return { ops, box, walls };
};

const LENGTH = { small: 10, medium: 12, large: 16, basement: 8 }, FRONT = [5, 7], BACK = 20;   // LENGTH: of a room whose scene names none (`long` in zoo_dioramas.js). FRONT: the glass, ground and upstairs
// Which wing, which floor, and which room after another: HALLS says it. Somebody new goes to his family, at the end of the hall. Dinosaurs and lizards east, feathers and wings south, mammals west, the sea north.
function WHERE(g, shortest) {
  for (const wing of WINGS) for (const floor of [0, 1]) { const i = HALLS[wing][floor].indexOf(g.title); if (i >= 0) return { wing, floor, order: i }; }
  const wing = { kings: "east", clawed: "east", sea: "north", megafauna: "west", sky: "south" }[g.family] ?? shortest();
  return { wing, floor: g.hall === "small" || (wing === "east" && g.hall !== "large") ? 1 : 0, order: 99 };
}
/** Where the animals of one exhibit stand, spread over its floor. */
function spread(members, x0, x1, z0, z1, y) {
  const cols = Math.ceil(Math.sqrt(members.length)), rows = Math.ceil(members.length / cols);
  return members.map((m, i) => ({ ...m, x0, x1, z0, z1, y: y + (m.water ? 1 : 0),
    spot: { x: Math.floor(x0 + ((x1 - x0) * ((i % cols) + 1)) / (cols + 1)) + 0.5, z: Math.floor(z0 + ((z1 - z0) * (Math.floor(i / cols) + 1)) / (rows + 1)) + 0.5 } }));
}
const facing = (dx, dz) => (dz < 0 ? 2 : dz > 0 ? 3 : dx < 0 ? 4 : 5);
/** The pedestal before a room: one block of quartz with the plaque on its front and the button on top, so low that one looks over it. In the glass of a sea or of the living it is two high, the button under the plaque. (x, z) = before the front, (px, pz) = in it. */
const pedestal = (title, still, y, x, z, px, pz) => (still && !DIORAMAS[title].sea ? { sign: { x, y: y + 1, z }, button: { x: px, y: y + 2, z: pz, top: true } } : { sign: { x, y: y + 2, z }, button: { x, y: y + 1, z } });
/** Who has no place in the two other houses (no scene yet, or no room free) lives in the museum, as any newcomer; a boss never, for without a scene a room holds the living animal.
 *  Where every exhibit goes: the wing by family, the floor by size, the side by whichever is shorter. */
export function plan(data, wings = WINGS) {
  const all = exhibitGroups(data.mobs), house = housePlan(all.filter((g) => g.house === "insects"), F), temple = templePlan(all.filter((g) => g.house === "gods"), F), placed = new Set([...house, ...temple].map((r) => r.title));
  const groups = all.filter((g) => !placed.has(g.title) && !g.members.some((m) => m.figure)), has = (w) => (wings.includes(w) ? w : wings[0]);
  const long = (g) => DIORAMAS[g.title]?.long ?? LENGTH[g.hall], up = groups.filter((g) => !g.basement), length = Object.fromEntries(wings.map((w) => [w, 0])), chosen = new Map();
  for (const g of up) {
    const key = g.family + "/" + g.hall;                        // those without a place of their own take the shortest wing, together
    const at = WHERE(g, () => chosen.get(key) ?? (chosen.set(key, [...wings].sort((a, b) => length[a] - length[b])[0]), chosen.get(key)));
    g.wing = has(at.wing); g.floor = at.floor; g.order = at.order; length[g.wing] += long(g) / 4;
  }
  up.sort((a, b) => a.order - b.order);
  const ends = Object.fromEntries(wings.map((w) => [w, BOX0])), exhibits = [], boxes = [];
  for (const wing of wings) for (const floor of [0, 1]) {
    const sides = [-1, 1].map((side) => ({ side, end: BOX0 }));
    for (const g of up.filter((e) => e.wing === wing && e.floor === floor)) {
      const at = sides[1].end < sides[0].end ? sides[1] : sides[0], side = at.side, u0 = at.end, u1 = u0 + long(g), front = FRONT[floor], y = floor ? UP : F;
      at.end = u1;
      const r = rect(wing, u0, u1, side * front, side * BACK), mid = Math.floor((u0 + u1) / 2);
      const [sx, sz] = TURN[wing](mid, side * (front - 1)), [px, pz] = TURN[wing](mid, side * front), [dx, dz] = TURN[wing](0, -side);
      const inner = rect(wing, u0 + 1, u1 - 1, side * (front + 2), side * 16);
      // a diorama shows stills in place of its animals; where they live now: zoo_safari.js
      const scene = cast({ title: g.title, wing, side, floor, u0, u1, y }, front), mine = scene?.map((m) => ({ ...m, x0: r.x0, x1: r.x1 + 1, z0: r.z0, z1: r.z1 + 1 })) ?? spread(g.members, inner.x0, inner.x1 + 1, inner.z0, inner.z1 + 1, y + 1);
      exhibits.push({ ...g, shows: g.members.map((m) => m.id), still: !!scene, water: g.water && !scene, members: mine, side, u0, u1, mid, ...r, y, ...pedestal(g.title, scene, y, sx, sz, px, pz), face: facing(dx, dz) });
      boxes.push(...mine);
      ends[wing] = Math.max(ends[wing], u1);
    }
  }
  let x0 = -32;
  for (const g of groups.filter((q) => q.basement)) {
    const x1 = x0 + long(g), mid = (x0 + x1) / 2, scene = cast({ title: g.title, wing: "basement", side: 1, floor: -1, u0: x0, u1: x1, y: F - 9 }, 16);
    const mine = scene?.map((m) => ({ ...m, x0, x1: x1 + 1, z0: 16, z1: 29 })) ?? spread(g.members, x0 + 1, x1, 19, 27, F - 8);
    exhibits.push({ ...g, shows: g.members.map((m) => m.id), still: !!scene, water: g.water && !scene, side: 1, u0: x0, u1: x1, wing: "basement", floor: -1, y: F - 9, members: mine, x0, x1, z0: 16, z1: 28, mid, ...pedestal(g.title, scene, F - 9, mid, 15, mid, 16), face: 2 });
    boxes.push(...mine); x0 = x1;
  }
  const wild = safariPlan(data);
  boxes.push(...wild.flatMap((r) => r.members));
  const rooms = [...exhibits, ...house, ...temple];
  boxes.push(...[...house, ...temple].flatMap((r) => r.members));
  return { boxes, exhibits, safari: wild, house, temple, rooms, wings, ends };      // rooms: every room with a pedestal, in whichever house
}

/** The island: the central square, plus a strip under any wing that has grown out of it. */
export function land(p) {
  const out = [{ x0: -HALF, x1: HALF - 1, z0: -HALF, z1: HALF - 1 }];
  for (const wing of p.wings) {
    const far = p.ends[wing] + DOME.cap + 8;
    if (far < HALF) continue;
    const E = Math.ceil((far + 1) / 16) * 16;             // whole chunks, whichever way the arm points
    out.push({ wing, far, ...{ east: { x0: HALF, x1: E - 1, z0: -32, z1: 31 }, west: { x0: -E, x1: -HALF - 1, z0: -32, z1: 31 },
      south: { x0: -32, x1: 31, z0: HALF, z1: E - 1 }, north: { x0: -32, x1: 31, z0: -E, z1: -HALF - 1 } }[wing] });
  }
  return out;
}

/** Bare ground under a wing that has grown out of the island. The island itself: country() in zoo_island.js. */
function ground(p, box) {
  for (const r of land(p).slice(1)) {
    box(r.x0, F - 4, r.z0, r.x1, F - 4, r.z1, "stone");
    box(r.x0, F - 3, r.z0, r.x1, F - 1, r.z1, "dirt");
    box(r.x0, F, r.z0, r.x1, F, r.z1, "grass_block");
  }
}

const rise = (v) => (Math.abs(v) >= DOME.half ? 0 : Math.round(DOME.high * Math.sqrt(1 - (v / DOME.half) ** 2)));
// a column of shell reaches down to just above its lowest neighbour, so the roof has no holes
const reach = (h, a, b) => Math.min(h(a, b), Math.min(h(a - 1, b), h(a + 1, b), h(a, b - 1), h(a, b + 1)) + 1);
const DARK = "deepslate_tiles", BUFF = "smooth_sandstone", BASE = "tuff_bricks";
const HIGH = { "+x": 0, "-x": 1, "+z": 2, "-z": 3 };           // a stair's tall side (weirdo_direction)
const stair = (block, towards, upside) => `${block}_stairs ["weirdo_direction"=${HIGH[towards]},"upside_down_bit"=${upside}]`;
const slab = (block, top) => `${block}_slab ["minecraft:vertical_half"="${top ? "top" : "bottom"}"]`;
const dirOf = (wing, du, dv) => { const [x, z] = TURN[wing](du, dv); return x > 0 ? "+x" : x < 0 ? "-x" : z > 0 ? "+z" : "-z"; };

/** One arched rib across a wing: the curve is drawn in half blocks, then each block becomes a full block, a slab or a stair. */
export function ribShapes() {
  const out = [], R = DOME.high * 2;
  const curve = (s) => R * Math.sqrt(Math.max(0, 1 - (s / (DOME.half + 0.5)) ** 2));
  for (let v = -DOME.half + 1; v < DOME.half; v++) for (let y = 0; y <= DOME.high; y++) {
    const q = [];
    for (const i of [0, 1]) for (const j of [0, 1]) { const t = curve(v - 0.25 + i * 0.5), c = y * 2 + j + 0.5; if (c <= t && c > t - 2.2) q.push([i, j]); }
    if (!q.length) continue;
    const sameRow = q.every(([, j]) => j === q[0][1]), sameColumn = q.every(([i]) => i === q[0][0]);
    if (q.length === 4 || (q.length === 2 && sameColumn)) out.push({ v, y, kind: "full" });
    else if (q.length === 3) { const [mi, mj] = [[0, 0], [0, 1], [1, 0], [1, 1]].find(([i, j]) => !q.some(([a, b]) => a === i && b === j)); out.push({ v, y, kind: "stair", tall: mi ? -1 : 1, upside: mj === 0 }); }
    else if (q.length === 1 || sameRow) out.push({ v, y, kind: "slab", top: q[0][1] === 1 });
    else out.push({ v, y, kind: "slab", top: q.some(([, j]) => j === 1) });
  }
  return out;
}

export const NAMES = { east: "DINOSAURS\nAND LIZARDS", north: "THE SEA", south: "FEATHERS\nAND WINGS", west: "MAMMALS" };
/** The wing's name, on the stone front to the right of whoever walks in. */
export function nameplate(wing) {
  const u = BOX0 - 2, v = 6, [x, z] = TURN[wing](u, v), [dx, dz] = TURN[wing](-1, 0);
  return { x, y: F + 2, z, v, face: facing(dx, dz), text: NAMES[wing] };
}
const wingPart = (box, wing) => (u0, u1, v0, v1, y0, y1, type) => { const r = rect(wing, u0, u1, v0, v1); box(r.x0, y0, r.z0, r.x1, y1, r.z1, type); };

/** Walls, floors, walkways and roof of the wings and the hub. */
function shell(p, box) {
  const ribs = ribShapes(), bridges = (end) => Array.from({ length: 40 }, (_, i) => 32 + i * 16).filter((b) => b < end - 8);
  for (const wing of p.wings) {
    const end = p.ends[wing], part = wingPart(box, wing);
    part(17, end, -4, 4, F, F, "polished_andesite");
    // the hall's floor: dark borders, and a star of pale stone every twelve steps round a lamp
    for (const v of [-4, 4]) part(17, end, v, v, F, F, DARK);
    for (let u = BOX0; u <= end; u += 12) for (let q = -3; q <= 3; q++) { const e = 3 - Math.abs(q); part(Math.max(17, u - e), Math.min(end, u + e), q, q, F, F, Math.abs(q) === 3 || e === 0 ? "smooth_quartz" : "polished_diorite"); part(Math.max(17, u - e), Math.max(17, u - e), q, q, F, F, "smooth_quartz"); part(Math.min(end, u + e), Math.min(end, u + e), q, q, F, F, "smooth_quartz"); }
    for (let u = BOX0; u <= end; u += 6) part(u, u, 0, 0, F, F, "sea_lantern");
    for (const s of [-1, 1]) {
      const at = (u0, u1, v0, v1, y0, y1, type) => part(u0, u1, s * v0, s * v1, y0, y1, type);
      // the outer wall: dark base, buff stone, a cornice, pilasters outside
      at(21, end, BACK, BACK, F, F + 2, BASE); at(21, end, BACK, BACK, F + 3, SPRING - 1, BUFF); at(21, end, BACK, BACK, SPRING, SPRING, DARK);
      for (let u = BOX0; u <= end; u += 8) { at(u, u, BACK + 1, BACK + 1, F + 1, SPRING, BASE); at(u, u, BACK + 1, BACK + 1, SPRING + 1, SPRING + 1, slab("deepslate_tile", false)); }
      // tall round-headed windows between the pilasters, so the outside is not a blank wall
      for (let u = BOX0 + 4; u + 3 <= end; u += 8) {
        for (const [y0, y1] of [[F + 3, F + 8], [UP + 2, UP + 6]]) {
          at(u - 1, u + 1, BACK, BACK, y0, y1, "light_blue_stained_glass"); at(u, u, BACK, BACK, y0, y1, DARK);
          at(u - 1, u - 1, BACK, BACK, y1, y1, stair(BUFF, dirOf(wing, -1, 0), true)); at(u + 1, u + 1, BACK, BACK, y1, y1, stair(BUFF, dirOf(wing, 1, 0), true));
          at(u - 1, u + 1, BACK + 1, BACK + 1, y0 - 1, y0 - 1, slab("deepslate_tile", true));
        }
      }
      // settled into the land: beds along the foot of the walls, a clipped hedge before them with gaps, flowers between the pilasters
      at(22, end, BACK + 1, BACK + 1, F, F, "podzol"); at(22, end, BACK + 2, BACK + 2, F, F, "podzol");
      for (let u = BOX0; u + 7 <= end; u += 8) { at(u + 1, u + 7, BACK + 1, BACK + 1, F + 1, F + 1, ["azalea", "flowering_azalea", "fern", "azalea"][(u >> 3) & 3]); at(u + 2, u + 6, BACK + 2, BACK + 2, F + 1, F + 1, ["oxeye_daisy", "cornflower", "poppy", "azure_bluet"][((u >> 3) + (s > 0 ? 2 : 0)) & 3]); at(u + 1, u + 6, BACK + 4, BACK + 4, F + 1, F + 1, 'azalea_leaves ["persistent_bit"=true]'); }
      for (const v of [4, 9]) { at(end + 3, end + 3, v, v, F + 1, F + 1, "polished_deepslate"); at(end + 3, end + 3, v, v, F + 2, F + 2, v === 4 ? "lantern" : 'azalea_leaves_flowered ["persistent_bit"=true]'); }      // urns and lamps before the far door
      // the upper floor: the walkway, and the deck that roofs the ground rooms
      at(17, end, 3, 6, UP, UP, "dark_oak_planks");
      at(BOX0, end, 7, BACK - 1, UP, UP, "polished_andesite");
      at(17, BOX0 - 1, 7, 7, UP + 1, UP + 1, "iron_bars");
      at(17, end, 3, 3, UP + 1, UP + 1, "iron_bars");
      for (const b of bridges(end)) at(b - 1, b + 1, 3, 3, UP + 1, UP + 1, "air");
      at(end - 2, end, 3, 3, UP + 1, UP + 1, "air");
      // lanterns under the walkway, benches and plants where a wing has room left over
      for (let u = BOX0 + 4; u <= end - 2; u += 8) at(u, u, 4, 4, UP - 1, UP - 1, 'lantern ["hanging"=true]');
      for (const floor of [0, 1]) {
        const last = Math.max(BOX0, ...p.exhibits.filter((e) => e.wing === wing && e.floor === floor && e.side === s).map((e) => e.u1));
        for (let u = last + 3; u <= end - 3; u += 6) { const y = floor ? UP : F; at(u, u + 1, 9, 9, y + 1, y + 1, "dark_oak_planks"); at(u + 3, u + 3, 9, 9, y + 1, y + 1, 'azalea_leaves_flowered ["persistent_bit"=true]'); }
      }
    }
    for (const b of bridges(end)) { part(b - 2, b + 2, -2, 2, UP, UP, "dark_oak_planks"); for (const u of [b - 2, b + 2]) part(u, u, -2, 2, UP + 1, UP + 1, "iron_bars"); }
    // where the rooms begin, their sides are hidden behind a stone front with dark cases, and the wing's name
    for (const s of [-1, 1]) for (const [front, y, top] of [[FRONT[0], F, UP - 1], [FRONT[1], UP, SPRING - 1]]) {
      const face = (v0, v1, y0, y1, type) => part(BOX0 - 1, BOX0 - 1, s * v0, s * v1, y0, y1, type);
      face(front, BACK - 1, y + 1, top, BUFF); face(front, BACK - 1, y + 1, y + 1, BASE); face(front, BACK - 1, top, top, DARK);
      for (let v = front + 3; v <= BACK - 4; v += 4) { face(v, v + 1, y + 2, top - 2, "dark_oak_planks"); face(v, v + 1, top - 1, top - 1, slab("deepslate_tile", false)); }
    }
    const plate = nameplate(wing);
    part(BOX0 - 2, BOX0 - 2, plate.v, plate.v, plate.y, plate.y, `wall_sign ["facing_direction"=${plate.face}]`);
    part(end - 3, end, -2, 2, UP, UP, "dark_oak_planks"); part(end - 3, end - 3, -2, 2, UP + 1, UP + 1, "iron_bars");
    // the roof: glass one block above the ribs, a rib every eight blocks
    const h = (u, v) => SPRING + rise(v);
    for (let v = -DOME.half; v <= DOME.half; v++) {
      part(21, end, v, v, reach(h, BOX0, v), h(BOX0, v), "glass");
    }
    for (let u = BOX0; u <= end; u += 8) {
      for (const r of ribs) part(u, u, r.v, r.v, SPRING + r.y, SPRING + r.y, r.kind === "full" ? DARK : r.kind === "slab" ? slab("deepslate_tile", r.top) : stair("deepslate_tile", dirOf(wing, 0, r.tall), r.upside));
      if (u + 4 > end) continue;
      part(u, u, 0, 0, SPRING + DOME.high - 4, SPRING + DOME.high - 2, "iron_chain");
      part(u, u, 0, 0, SPRING + DOME.high - 5, SPRING + DOME.high - 5, 'lantern ["hanging"=true]');
    }
    // the far end: a great window between stone piers, and the door
    const last = end + 1;
    for (let v = -DOME.half; v <= DOME.half; v++) {
      const pier = Math.abs(v) === DOME.half || Math.abs(v) === 12 || Math.abs(v) === 3;
      part(last, last, v, v, F + 1, h(last, v), pier ? BUFF : "glass");
    }
    part(last, last, -DOME.half, DOME.half, F, F, BASE); part(last, last, -DOME.half + 1, DOME.half - 1, UP, UP, DARK);
    part(last, last, -2, 2, F + 1, F + 5, "air");
    for (const s of [-1, 1]) part(last, last, s * 2, s * 2, F + 5, F + 5, stair(BUFF, dirOf(wing, 0, s), true));
  }
}

/** The hub: two roofs crossing, a gallery round the upper floor with two staircases, a skylight and a hanging skeleton. */
function atrium(p, box) {
  const h = (x, z) => SPRING + Math.max(rise(Math.min(20, Math.abs(x))), rise(Math.min(20, Math.abs(z))));
  const colours = ["yellow_stained_glass", "orange_stained_glass", "blue_stained_glass", "light_blue_stained_glass"];
  for (let x = -20; x <= 20; x++) for (let z = -20; z <= 20; z++) {
    const r = Math.max(Math.abs(x), Math.abs(z)), rib = Math.abs(x) === Math.abs(z) || r === 20 || r === 8;
    box(x, reach(h, x, z), z, x, h(x, z), z, rib ? DARK : r < 8 ? colours[(Math.floor(r / 2) + (x * z > 0 ? 1 : 0)) % 4] : "glass");
  }
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(sx * 20, F + 1, sz * 20, sx * 20, SPRING, sz * 20, BUFF);
  // the gallery: a square ring at the upper floor, open in the middle
  const ring = (r, y, type) => { box(-r, y, -r, r, y, -r, type); box(-r, y, r, r, y, r, type); box(-r, y, -r, -r, y, r, type); box(r, y, -r, r, y, r, type); };
  for (let r = 11; r <= 16; r++) ring(r, UP, r === 11 || r === 16 ? DARK : "dark_oak_planks");
  ring(11, UP + 1, "iron_bars"); ring(16, UP + 1, "iron_bars");
  for (const s of [-1, 1]) for (const [a, b] of [[3, 6]]) {                 // where the wings' walkways join
    const [lo, hi] = [s * a, s * b].sort((m, n) => m - n);
    box(16, UP + 1, lo, 16, UP + 1, hi, "air"); box(-16, UP + 1, lo, -16, UP + 1, hi, "air");
    box(lo, UP + 1, 16, hi, UP + 1, 16, "air"); box(lo, UP + 1, -16, hi, UP + 1, -16, "air");
  }
  // two staircases, one climbing north and one south, each arriving at the gallery
  for (const [x0, dz] of [[-8, -1], [6, 1]]) {
    for (let i = 0; i < 10; i++) {
      const z = dz * (i + 1);
      box(x0, F + i, z, x0 + 2, F + i, z, i ? DARK : "quartz_block");
      box(x0, F + 1 + i, z, x0 + 2, F + 1 + i, z, stair("dark_oak", dz > 0 ? "+z" : "-z", false));
    }
    box(x0, UP + 1, dz * 11, x0 + 2, UP + 1, dz * 11, "air");
  }
  // the skeleton, on chains under the skylight
  const bone = (x0, y0, z0, x1 = x0, y1 = y0, z1 = z0) => box(x0, y0, Math.min(z0, z1), x1, y1, Math.max(z0, z1), "bone_block");
  const Y = F + 22;
  bone(-9, Y, 0, 9, Y, 0);
  for (let x = -6; x <= 6; x += 3) for (const s of [-1, 1]) { bone(x, Y, s, x, Y, 2 * s); bone(x, Y - 2, 3 * s, x, Y - 1, 3 * s); bone(x, Y - 3, 2 * s); }
  bone(10, Y - 1, -1, 12, Y + 1, 1); bone(13, Y - 1, 0, 14, Y - 1, 0); box(11, Y + 1, -1, 11, Y + 1, -1, "black_concrete"); box(11, Y + 1, 1, 11, Y + 1, 1, "black_concrete");
  bone(-12, Y - 1, 0, -10, Y - 1, 0); bone(-15, Y - 2, 0, -13, Y - 2, 0);
  for (const x of [-7, 7]) box(x, Y + 1, 0, x, h(x, 0) - 1, 0, "iron_chain");
}

// floor, patches, partition and painted sky of each biome; decorate() stands things along the back and the sides, out of the way of the view
const BIOMES = {
  meadow: { floor: "grass_block", patch: "moss_block", wall: "stripped_oak_log", sky: "light_blue_concrete", bush: "azalea_leaves_flowered", trunk: "oak_log", leaves: "oak_leaves" },
  forest: { floor: "grass_block", patch: "podzol", wall: "spruce_planks", sky: "light_blue_concrete", bush: "mossy_cobblestone", trunk: "spruce_log", leaves: "spruce_leaves" },
  jungle: { floor: "moss_block", patch: "dirt_with_roots", wall: "mossy_stone_bricks", sky: "lime_concrete", bush: "jungle_leaves", trunk: "jungle_log", leaves: "jungle_leaves" },
  savanna: { floor: "grass_block", patch: "coarse_dirt", wall: "packed_mud", sky: "yellow_concrete", bush: "hay_block", trunk: "acacia_log", leaves: "acacia_leaves" },
  desert: { floor: "sand", patch: "red_sand", wall: "sandstone", sky: "orange_concrete", bush: "cactus", trunk: "stripped_acacia_log" },
  swamp: { floor: "mud", patch: "moss_block", wall: "mud_bricks", sky: "green_concrete", bush: "brown_mushroom_block", trunk: "mangrove_log", leaves: "mangrove_leaves", pool: true },
  shore: { floor: "sand", patch: "gravel", wall: "cobblestone", sky: "light_blue_concrete", bush: "stripped_oak_log", pool: true },
  sea: { floor: "sand", patch: "gravel", wall: "prismarine", sky: "blue_concrete", bush: "brain_coral_block" },
  cave: { floor: "stone", patch: "tuff", wall: "deepslate_bricks", sky: "gray_concrete", bush: "dripstone_block", trunk: "cobbled_deepslate" },
  mars: { floor: "red_sandstone", patch: "red_sand", wall: "smooth_red_sandstone", sky: "brown_concrete", bush: "netherrack", trunk: "red_nether_brick" },
};
// what is painted behind each biome: sky and far country (backdrop in zoo_dioramas.js)
const VIEW = { meadow: ["day", "hills"], forest: ["day", "forest"], jungle: ["dawn", "jungle"], savanna: ["evening", "mesa"], desert: ["day", "dunes"], swamp: ["storm", "jungle"], shore: ["day", "sea"], sea: ["night", "sea"], cave: ["storm", "hills"], mars: ["evening", "mesa"] };
const sign = (box, e) => {
  box(e.sign.x, e.sign.y, e.sign.z, e.sign.x, e.sign.y, e.sign.z, `wall_sign ["facing_direction"=${e.face}]`);
  box(e.button.x, e.button.y, e.button.z, e.button.x, e.button.y, e.button.z, `stone_button ["facing_direction"=${e.button.top ? 1 : e.face}]`);
};
const DAYLESS = /^(night|cavern)$/;                                                             // the scenes without a day
const EDGE = slab("deepslate_tile", false);                                                   // half a block: one sees over it, and can step over it
function museum(p, box) {
  const leaf = (t) => `${t} ["persistent_bit"=true]`;
  for (const e of p.exhibits.filter((x) => x.wing !== "basement")) {
    const part = wingPart(box, e.wing), b = BIOMES[e.biome], s = e.side, { u0, u1, mid, floor } = e, y = e.y;
    const front = FRONT[floor], top = floor ? SPRING - 2 : UP - 1, at = (u, v, y0, y1, type) => part(u, u, s * v, s * v, y0, y1, type);
    const firm = (t) => (floor ? { sand: "sandstone", red_sand: "red_sandstone", gravel: "andesite" }[t] ?? t : t);   // loose blocks upstairs would fall through
    part(u0, u1, s * front, s * (BACK - 1), y, y, firm(b.floor));
    for (let u = u0 + 1; u < u1; u++) for (let v = front + 1; v <= BACK - 2; v++) if (noise(u * s, v + floor) % 6 === 0) at(u, v, y, y, firm(b.patch));
    const V = VIEW[e.biome], back = wingPart(box, e.wing);                              // the painted distance on the back wall
    backdrop((i, y0, y1, t) => back(u0 + i, u0 + i, s * (BACK - 1), s * (BACK - 1), y + y0, y + y1, t), u1 - u0 + 1, top - y, ...(e.still ? [DIORAMAS[e.title].sky, DIORAMAS[e.title].far] : V), u0 + floor, e.still && staged(DIORAMAS[e.title]).pale);
    if (e.water) for (let v = front + 1; v < BACK - 1; v++) part(u0 + 1, u1 - 1, s * v, s * v, y + 1, y + (floor ? 3 : 6), "water");
    else if (b.pool && !floor) part(u0 + 2, u1 - 2, s * 12, s * 15, y, y, "water");
    for (const u of [u0, u1]) {                                                            // two rooms share a wall. Between scenes it is painted as well: pale mist over low hills, calm, lighter than any coat; between two dark ones moonlight
      const next = p.exhibits.find((x) => x !== e && x.wing === e.wing && x.side === s && x.floor === floor && (x.u0 === u || x.u1 === u)), airy = [e, next].filter((x) => x?.still && !DIORAMAS[x.title].sea);
      if (!airy.length) { part(u, u, s * front, s * (BACK - 2), y + 1, top, b.wall); continue; }
      const dark = airy.every((x) => DAYLESS.test(DIORAMAS[x.title].sky)); part(u, u, s * front, s * (BACK - 2), y + 1, top, dark ? "light_blue_terracotta" : "clay");
      for (const [from, to, high] of [[BACK - 4, BACK - 2, 3], [front + 3, BACK - 5, 2], [front, front + 2, 1]]) part(u, u, s * from, s * to, y + 1, y + high, dark ? "cyan_terracotta" : "andesite");
    }
    // glass only where it holds something in: the living (and a lid over them upstairs, for the fliers), and the water of a sea. A still scene is open, with a low edge
    const sea = e.still && DIORAMAS[e.title].sea;
    if (floor && !e.still) part(u0, u1, s * front, s * (BACK - 1), top + 1, top + 1, "glass");
    if (e.still && !sea) part(u0 + 1, u1 - 1, s * front, s * front, y + 1, y + 1, EDGE);
    else part(u0 + 1, u1 - 1, s * front, s * front, y + 1, sea ? y + Math.min(sea, top - y - 1) : top - 1, "glass");
    part(u0, u1, s * front, s * front, top, top, BUFF);                                   // the lintel, its corners rounded
    for (const [u, towards] of [[u0 + 1, -1], [u1 - 1, 1]]) at(u, front, top - 1, top - 1, stair(BUFF, dirOf(e.wing, towards, 0), true));
    for (const u of [u0, u1]) at(u, front, y + 1, top, BUFF);
    at(mid, front, y + 1, e.button.top ? y + 1 : y + 2, "smooth_quartz");                // the pedestal
    if (e.still) {
      const at = cell(e, front), turned = (t) => (e.wing === "east" || e.wing === "west" ? t : t.replace('"pillar_axis"="x"', '"pillar_axis"="z"'));
      stage(e.title, (x, v, x2, v2, y0, y1, t) => { const [ax, az] = at(x, v), [bx, bz] = at(x2, v2); box(Math.min(ax, bx), y + y0, Math.min(az, bz), Math.max(ax, bx), y + y1, Math.max(az, bz), firm(turned(t))); }, u1 - u0 - 1, BACK - 2 - front, top - y);
      if (DIORAMAS[e.title].sea) for (let u = u0 + 2; u < u1; u += 3) for (let v = front + 2; v < BACK - 1; v += 3) { part(u, u, s * v, s * v, top - 1, top - 1, "sea_lantern"); const g = y + Math.max(0, staged(DIORAMAS[e.title]).ground(0, v - front - 1)); part(u, u, s * v, s * v, g, g, "sea_lantern"); }   // light from above, as from the surface, and between the sand
    } else if (!e.water) {
      const tree = (u, v, high) => { at(u, v, y + 1, y + high, b.trunk); if (b.leaves) { part(u - 1, u + 1, s * (v - 1), s * (v + 1), y + high, y + high, leaf(b.leaves)); at(u, v, y + high + 1, y + high + 1, leaf(b.leaves)); } };
      if (b.trunk) { tree(u0 + 2, 16, floor ? 3 : 5); if (e.size !== "small") tree(u1 - 2, 17, floor ? 2 : 4); }
      for (const [u, v] of [[u1 - 1, front + 3], [u0 + 1, 12], [mid, 17]]) at(u, v, y + 1, y + 1, b.bush.endsWith("leaves") || b.bush.endsWith("flowered") ? leaf(b.bush) : b.bush);
    } else for (const [u, v] of [[u0 + 2, 15], [u1 - 2, front + 4], [mid, 17]]) at(u, v, y + 1, y + 1 + (noise(u, v) % (floor ? 2 : 3)), b.bush);
    if (!e.water && !e.still) for (let v = front + 3; v <= 15; v += 6) at(mid, v, y, y, "sea_lantern");
    else if (e.water) for (let u = u0 + 2; u < u1; u += 3) for (let v = front + 2; v < BACK - 1; v += 3) at(u, v, y, y, "sea_lantern");   // water eats light: a lamp every three blocks
    sign(box, e);
  }
  // iron columns under the walkways, never in front of a sign
  for (const wing of p.wings) for (const s of [-1, 1]) for (let u = BOX0; u <= p.ends[wing]; u += 8) {
    if (p.exhibits.some((e) => e.wing === wing && e.floor === 0 && e.side === s && Math.abs(e.mid - u) <= 2)) continue;
    const part = wingPart(box, wing);
    part(u, u, s * 3, s * 3, F + 1, UP - 1, "deepslate_tile_wall");
    part(u, u, s * 2, s * 2, UP - 1, UP - 1, stair("deepslate_tile", dirOf(wing, 0, s), true));
    if (u + 4 < p.ends[wing] - 2 && !p.exhibits.some((e) => e.wing === wing && e.floor === 0 && e.side === s && Math.abs(e.mid - u - 4) <= 2)) { part(u + 4, u + 4, s * 3, s * 3, F + 1, F + 1, "polished_deepslate"); part(u + 4, u + 4, s * 3, s * 3, F + 2, F + 2, 'azalea_leaves_flowered ["persistent_bit"=true]'); }      // a tub between two columns
  }
}
// The basement under the hub, for those who are not animals: stairs down beside the east chests, a passage, a room each behind glass.
function basement(p, box) {
  const rooms = p.exhibits.filter((e) => e.wing === "basement");
  if (!rooms.length) return;
  const x1 = Math.max(17, ...rooms.map((e) => e.x1 + 1));
  box(-33, F - 9, 10, x1, F - 1, 29, "stone_bricks");
  box(-32, F - 8, 11, x1 - 1, F - 2, 15, "air");
  for (let x = -28; x < x1; x += 8) box(x, F - 9, 13, x, F - 9, 13, "sea_lantern");
  box(-32, F - 4, 13, x1 - 1, F - 4, 13, "light_block_15");
  let i0 = 7;
  for (const e of rooms) {
    const b = BIOMES[e.biome];
    box(e.x0 + 1, F - 9, 17, e.x1 - 1, F - 9, 28, b.floor);
    box(e.x0 + 1, F - 8, 17, e.x1 - 1, F - 2, 28, "air");
    box(e.x0 + 1, F - 4, 22, e.x1 - 1, F - 4, 22, "light_block_15");
    if (e.still) { box(e.x0 + 1, F - 8, 16, e.x1 - 1, F - 2, 16, "air"); box(e.x0 + 1, F - 8, 16, e.x1 - 1, F - 8, 16, slab("stone_brick", false)); } else box(e.x0 + 1, F - 8, 16, e.x1 - 1, F - 2, 16, "glass");
    if (e.still) {
      const D = DIORAMAS[e.title], y = F - 9, at = cell(e, 16);
      backdrop((i, y0, y1, t) => box(e.x0 + 1 + i, y + y0, 28, e.x0 + 1 + i, y + y1, 28, t), e.u1 - e.u0 - 1, 7, D.sky, D.far, i0++, staged(D).pale);
      stage(e.title, (x, v, x2, v2, y0, y1, t) => { const [ax, az] = at(x, v), [bx, bz] = at(x2, v2); box(Math.min(ax, bx), y + y0, Math.min(az, bz), Math.max(ax, bx), y + y1, Math.max(az, bz), t); }, e.u1 - e.u0 - 1, 11, 8);
      for (const x of [e.x0 + 2, e.x1 - 2]) box(x, F - 2, 18, x, F - 2, 18, "sea_lantern");
    } else box(e.x0 + 1, F - 8, 28, e.x1 - 1, F - 2, 28, b.sky);
    box(e.mid, F - 8, 16, e.mid, e.button.top ? F - 8 : F - 7, 16, "smooth_quartz");
    if (!e.still) for (const x of [e.x0 + 2, e.x1 - 2]) box(x, F - 9, 24, x, F - 9, 24, "sea_lantern");
    sign(box, e);
  }
  for (let i = 0; i <= 8; i++) {                                              // the stairs
    box(13, F - 9, 3 + i, 15, F - 1 - i, 3 + i, "smooth_quartz");
    box(13, F - i, 3 + i, 15, F - i + 3, 3 + i, "air");
  }
}

// ---- the hub: spawn at 0 0, utilities round it, ways out
const UTILITIES = ["crafting_table", "furnace", "blast_furnace", "smoker", "anvil", "grindstone", "smithing_table", "enchanting_table", "brewing_stand", "cartography_table", "loom", "ender_chest"];
/** Where the supply chests stand: two floors, the lower ones open under the upper. */
export const CHESTS = [F + 1, F + 3].flatMap((y) => [-11, 11].flatMap((x) => [-9, -7, -5, -3, 3, 5, 7, 9].map((z) => ({ x, y, z }))));
function hubFittings(p, box) {
  box(-20, F, -20, 20, F, 20, "quartz_block");
  box(-3, F, -3, 3, F, 3, "water"); box(-3, F, -1, 3, F, 1, "smooth_stone"); box(-1, F, -3, 1, F, 3, "smooth_stone");   // a fountain, four ways across it
  // a compass rose round the fountain: long points along the wings, short ones between
  for (let x = -9; x <= 9; x++) for (let z = -9; z <= 9; z++) { const a = Math.abs(x), b = Math.abs(z), r = Math.hypot(x, z); if (r < 4.6) continue; const long = Math.min(a, b) <= (9.5 - Math.max(a, b)) * 0.45, short = Math.abs(a - b) <= 1 && r < 8.2, ring = r > 8.8 && r < 9.8; if (long || short || ring) box(x, F, z, x, F, z, long ? ((x > 0) === (z > 0) || !x || !z ? "blue_terracotta" : DARK) : short ? "polished_deepslate" : "yellow_terracotta"); }
  box(0, F, 0, 0, F, 0, "sea_lantern");
  const spots = [-11, 11].flatMap((z) => [-7, -5, -3, 3, 5, 7].map((x) => [x, z]));
  UTILITIES.forEach((type, i) => { const [x, z] = spots[i]; box(x, F + 1, z, x, F + 1, z, type); });
  for (const [x, z] of [[-14, -6], [-14, 6], [14, -6], [14, 6], [-6, -14], [6, -14], [-6, 14], [6, 14]]) box(x, F, z, x, F, z, "sea_lantern");
  // diagonal ways out to the four corners: they never cross a wing
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) for (let i = 12; i <= 34; i++) {
    const x = [sx * i, sx * (i + 2)].sort((a, b) => a - b), z = [sz * i, sz * (i + 2)].sort((a, b) => a - b);
    if (i <= 24) box(x[0], F + 1, z[0], x[1], F + 4, z[1], "air");
    box(x[0], F, z[0], x[1], F, z[1], "grass_path");
  }
  // a side whose wing is not open yet keeps a path
  for (const wing of Object.keys(TURN).filter((w) => !p.wings.includes(w))) {
    const path = rect(wing, 17, 60, -1, 1);
    box(path.x0, F, path.z0, path.x1, F, path.z1, "grass_path");
  }
}

// The residence, north-east: a terrace, the main house with a porch, two guest cottages, a pool and a garden shelter. My own design.
// ---- the four corners. Everything here keeps CORRIDOR blocks away from both axes, whatever the wings do.
export function grounds(p = { house: [], temple: [] }) {
  const { ops, box } = list();
  const water = (x0, x1, y, z0, z1) => box(x0, y, z0, x1, y, z1, "water");

  // north-east: the cliffs' tiers are land (zoo_island.js); here the walls to climb, the stair to the first tier and the waterfall
  const tools = { box, stair, slab, F };
  O.crags(tools);
  for (let i = 1; i <= 8; i++) { if (i > 1) box(35 + i, F + 1, -100, 35 + i, F + i - 1, -96, "stone_bricks"); box(35 + i, F + i, -100, 35 + i, F + i, -96, stair("stone_brick", "+x", false)); }
  water(83, 85, F + 24, -112, -102); water(82, 86, F + 16, -101, -94); water(82, 86, F + 8, -93, -84);
  water(80, 88, F, -83, -72);
  water(34, 40, F, -112, -106); 
  O.residence(tools);

  water(-124, -117, F, -64, -56);                          // the woods' pond, north-west; woods, trail and the lake in the south-west are land

  // south-east: the race track (hay hurdles, a chequered start) ...
  const t = TRACK, w = t.wide;
  box(t.x0, F, t.z0, t.x1, F, t.z1, "brown_terracotta");
  box(t.x0 + w, F, t.z0 + w, t.x1 - w, F, t.z1 - w, "grass_block");
  for (const [px, sx] of [[t.x0, 1], [t.x1, -1]]) for (const [pz, sz] of [[t.z0, 1], [t.z1, -1]])
    for (let i = 0; i < 3; i++) box(Math.min(px, px + sx * (2 - i)), F, pz + sz * i, Math.max(px, px + sx * (2 - i)), F, pz + sz * i, "grass_block");
  for (const x of t.hurdles) box(x, F + 1, t.z1 - w + 1, x, F + 1, t.z1 - 1, "hay_block");
  for (let z = t.z0; z < t.z0 + w; z++) for (let x = t.x0 + 16; x <= t.x0 + 17; x++) box(x, F, z, x, F, z, (x + z) % 2 ? "black_concrete" : "white_concrete");
  box(POSTS.race[0], F + 1, POSTS.race[1], POSTS.race[0], F + 1, POSTS.race[1], "qol:race_post");      // beside the start line

  // ... the fighting court, all of its infield: planks, white lines, a centre circle, a red and a blue end ...
  const c = COURT, mx = (c.x0 + c.x1) / 2, mz = (c.z0 + c.z1) / 2, line = (x0, z0, x1, z1, type = "white_concrete") => box(x0, F, z0, x1, F, z1, type);
  line(c.x0, c.z0, c.x1, c.z1, "oak_planks");
  line(c.x0 + 1, c.z0 + 1, c.x0 + 20, c.z1 - 1, "blue_terracotta"); line(c.x1 - 20, c.z0 + 1, c.x1 - 1, c.z1 - 1, "red_terracotta");          // blue is the half with the bell: who comes from there faces red
  line(c.x0, c.z0, c.x1, c.z0); line(c.x0, c.z1, c.x1, c.z1); line(c.x0, c.z0, c.x0, c.z1); line(c.x1, c.z0, c.x1, c.z1); line(mx, c.z0, mx, c.z1);
  for (let x = mx - 7; x <= mx + 7; x++) for (let z = mz - 7; z <= mz + 7; z++) if (Math.round(Math.hypot(x - mx, z - mz)) === 7) line(x, z, x, z);

  O.track(tools, t); O.stands(tools, t); box(POSTS.arena[0], F + 1, POSTS.arena[1], POSTS.arena[0], F + 1, POSTS.arena[1], "qol:arena_post");

  // ... and platforms: widening gaps, rising steps, high pads to glide from, a tower with a ladder
  O.ruins(tools);

  // south, beyond the road, on plot 4: the insect house
  insectHouse(tools, p.house);

  // south-west, on plot 5 and under the hills behind it: the house of gods and monsters
  gods(tools, p.temple);
  return ops;
}

/** The test hall of the Tests island (zoo_isles.js): closed and plain, so that only what the test puts in it costs anything. box(x0, y0, z0, x1, y1, z1, block) */
export function hall(box) {
  const l = LAB, roof = F + l.high, half = (l.x0 + l.x1) / 2;
  box(l.x0, F, l.z0, l.x1, roof, l.z1, "stone_bricks"); box(l.x0 + 1, F + 1, l.z0 + 1, l.x1 - 1, roof - 1, l.z1 - 1, "white_concrete");
  box(l.x0 + 2, F + 1, l.z0 + 2, l.x1 - 2, roof - 1, l.z1 - 2, "air"); box(l.x0 + 2, F, l.z0 + 2, l.x1 - 2, F, l.z1 - 2, "light_gray_concrete");
  for (let z = l.front; z < l.z1 - 1; z += 5) box(l.x0 + 2, F, z, l.x1 - 2, F, z, "white_concrete");   // a line every five blocks, to judge sizes by
  for (let x = half - 10; x <= half + 10; x += 5) box(x, F, l.front, x, F, l.z1 - 2, "white_concrete");
  for (let z = l.z0 + 5; z < l.z1 - 2; z += 5) for (const x of [half - 7, half, half + 7]) box(x, roof - 1, z, x, roof - 1, z, "sea_lantern");
  for (const y of [F + 4, F + 7]) for (const x of [half - 9, half - 3, half + 3, half + 9]) box(x, y, l.z0 + 2, x, y, l.z1 - 2, "light_block_15");
  for (const [x, z] of [[l.x0, l.z0], [l.x1, l.z0], [l.x0, l.z1], [l.x1, l.z1], [half - 3, l.z0], [half + 3, l.z0]]) box(x, F + 1, z, x, roof, z, "polished_andesite");
  box(half - 1, F + 1, l.z0, half + 1, F + 3, l.z0 + 1, "air"); box(half - 1, F, l.z0, half + 1, F, l.z0 + 1, "smooth_stone");
  ["lime_concrete", "yellow_concrete", "red_concrete"].forEach((c, i) => box(half + 2 - i * 3, F + 5, l.z0, half + 4 - i * 3, F + 5, l.z0, c));   // a gauge over the door
  box(half - 6, F + 5, l.board, half + 6, F + 8, l.board, "black_concrete");                                    // the board hangs from the roof
  for (const x of [half - 5, half + 5]) box(x, F + 9, l.board, x, F + 9, l.board, "iron_chain");
  box(l.x0 + 2, F + 1, l.front, l.x1 - 2, roof - 1, l.front, "barrier");                                         // nobody walks out of the test
  box(l.post.x, l.post.y, l.post.z, l.post.x, l.post.y, l.post.z, "qol:lab_post");
}

/** Light nobody sees: lines of light blocks along every wing and across the hub. It goes in first, so that walls, water and plants take its place. */
const GLOW = "light_block_15", GLOW_ACROSS = [-14, -9, -4, 0, 4, 9, 14], GLOW_UP = [F + 5, UP + 4, SPRING + 3];
function glow(p, box) {
  for (const y of GLOW_UP) {
    for (const wing of p.wings) for (const v of GLOW_ACROSS) wingPart(box, wing)(BOX0 - 2, p.ends[wing], v, v, y, y, GLOW);
    for (const v of GLOW_ACROSS) box(-19, y, v, 19, y, v, GLOW);
  }
}

export function design(p) {
  const { ops, box } = list();
  ground(p, box);
  ops.push(...grounds(p));
  glow(p, box);
  shell(p, box);
  atrium(p, box);
  hubFittings(p, box);
  basement(p, box);
  safari(p, box, { stair, noise, top: F - 9 });
  museum(p, box);
  return ops;
}
