// THE GAMES ISLAND: race track with stands, the fighting court in its infield, the ruins to jump. Pure: no game. The games themselves: zoo_race.js, zoo_arena.js, zoo_waves.js; how the things are dressed: zoo_outdoors.js.
// Track, court and posts keep the coordinates they had on the main island, so lanes, gaps and heights are the ones everybody knows. The ruins moved away from the track: RUINS is how far.
import { FLOOR as F, slab, stair } from "./zoo_base.js";
import * as O from "./zoo_outdoors.js";

export const GAMES_DIM = "qol:games";
export const TRACK = { x0: 38, x1: 126, z0: 37, z1: 83, wide: 6, line: 54, hurdles: [58, 72, 86, 100, 114] };
export const COURT = { x0: 44, x1: 120, z0: 43, z1: 77 };           // all the ground inside the track (his order, 2026-12-31)
export const POSTS = { race: [54, 35], arena: [57, 35] };            // race clock and bell side by side, at the start line: one place for both
export const RUINS = { x: 14, z: 33 };
export const LAND = { x0: 10, x1: 148, z0: 2, z1: 166 };
export const PLAZA = { x0: 42, x1: 66, z0: 10, z1: 26 }, WEST = 21, EAST = 138, SOUTH = 101;       // the walk goes right round the track, clear of the stands

function ground(box) {
  const l = LAND; box(l.x0, F, l.z0, l.x1, F, l.z1, "grass_block");
  box(l.x0, F - 3, l.z0, l.x1, F - 1, l.z1, "dirt");
  for (const [i, k] of [[2, 4], [9, 7], [20, 10], [34, 14]]) box(l.x0 + i, F - k - 2, l.z0 + i, l.x1 - i, F - k, l.z1 - i, k > 9 ? "andesite" : "stone");      // it hangs in the air: seen from its edge it has a root
  for (const [x0, z0, x1, z1] of [[l.x0, l.z0, l.x1, l.z0], [l.x0, l.z1, l.x1, l.z1], [l.x0, l.z0, l.x0, l.z1], [l.x1, l.z0, l.x1, l.z1]]) { box(x0, F + 1, z0, x1, F + 1, z1, 'oak_leaves ["persistent_bit"=true]'); box(x0, F + 2, z0, x1, F + 5, z1, "barrier"); }
  const way = (x0, z0, x1, z1) => box(x0, F, z0, x1, F, z1, "grass_path");
  way(WEST, 17, WEST + 2, SOUTH + 2); way(EAST, 17, EAST + 2, SOUTH + 2); way(WEST, 17, EAST + 2, 19); way(WEST, SOUTH, EAST + 2, SOUTH + 2); way(50, SOUTH, 52, 140); way(53, 26, 55, 31);
  const p = PLAZA; box(p.x0, F, p.z0, p.x1, F, p.z1, "smooth_sandstone"); box(p.x0 + 1, F, p.z0 + 1, p.x1 - 1, F, p.z1 - 1, "polished_andesite"); box(p.x0 + 3, F, p.z0 + 3, p.x1 - 3, F, p.z1 - 3, "smooth_sandstone");
  for (const x of [p.x0 + 1, p.x1 - 1]) for (const z of [p.z0 + 1, p.z1 - 1]) O.lampPost(box, F, x, z);
  for (const x of [p.x0 - 1, p.x1 + 1]) for (const z of [p.z0 + 4, p.z1 - 4]) if (z !== 18) O.tree(box, F, x + (x < 54 ? -3 : 3), z + (z < 18 ? -2 : 5), 5, "oak");
  for (let z = 32; z < SOUTH; z += 14) for (const x of [WEST - 1, EAST + 3]) O.lampPost(box, F, x, z);
  for (let x = 33; x < EAST; x += 15) for (const z of [16, SOUTH + 3]) if (!(z === 16 && x > p.x0 - 3 && x < p.x1 + 3) && !(z > 90 && x > 47 && x < 55)) O.lampPost(box, F, x, z);
  for (const [x, z, h, wood] of [[14, 10, 6, "birch"], [30, 8, 5, "oak"], [84, 9, 6, "oak"], [104, 12, 5, "birch"], [126, 8, 6, "oak"], [143, 30, 5, "birch"], [14, 44, 5, "oak"], [14, 72, 6, "birch"], [143, 64, 6, "oak"], [143, 90, 5, "birch"], [27, 94, 5, "oak"], [108, 94, 6, "birch"], [128, 95, 5, "oak"],
    [16, 112, 6, "oak"], [30, 122, 5, "birch"], [20, 140, 5, "oak"], [36, 158, 6, "birch"], [128, 114, 6, "oak"], [138, 130, 5, "birch"], [126, 146, 6, "oak"], [140, 158, 5, "oak"], [84, 160, 5, "birch"], [110, 160, 6, "oak"]]) O.tree(box, F, x, z, h, wood);
}
function field(tools) {
  const { box } = tools, t = TRACK, w = t.wide;
  box(t.x0, F, t.z0, t.x1, F, t.z1, "brown_terracotta");
  box(t.x0 + w, F, t.z0 + w, t.x1 - w, F, t.z1 - w, "grass_block");
  for (const [px, sx] of [[t.x0, 1], [t.x1, -1]]) for (const [pz, sz] of [[t.z0, 1], [t.z1, -1]])
    for (let i = 0; i < 3; i++) box(Math.min(px, px + sx * (2 - i)), F, pz + sz * i, Math.max(px, px + sx * (2 - i)), F, pz + sz * i, "grass_block");
  for (const x of t.hurdles) box(x, F + 1, t.z1 - w + 1, x, F + 1, t.z1 - 1, "hay_block");
  for (let z = t.z0; z < t.z0 + w; z++) for (let x = t.x0 + 16; x <= t.x0 + 17; x++) box(x, F, z, x, F, z, (x + z) % 2 ? "black_concrete" : "white_concrete");
  box(POSTS.race[0], F + 1, POSTS.race[1], POSTS.race[0], F + 1, POSTS.race[1], "qol:race_post");      // beside the start line
  // the court: planks, white lines, a centre circle, a red and a blue end
  const c = COURT, mx = (c.x0 + c.x1) / 2, mz = (c.z0 + c.z1) / 2, line = (x0, z0, x1, z1, type = "white_concrete") => box(x0, F, z0, x1, F, z1, type);
  line(c.x0, c.z0, c.x1, c.z1, "oak_planks");
  line(c.x0 + 1, c.z0 + 1, c.x0 + 20, c.z1 - 1, "blue_terracotta"); line(c.x1 - 20, c.z0 + 1, c.x1 - 1, c.z1 - 1, "red_terracotta");          // blue is the half with the bell: who comes from there faces red
  line(c.x0, c.z0, c.x1, c.z0); line(c.x0, c.z1, c.x1, c.z1); line(c.x0, c.z0, c.x0, c.z1); line(c.x1, c.z0, c.x1, c.z1); line(mx, c.z0, mx, c.z1);
  for (let x = mx - 7; x <= mx + 7; x++) for (let z = mz - 7; z <= mz + 7; z++) if (Math.round(Math.hypot(x - mx, z - mz)) === 7) line(x, z, x, z);
  O.track(tools, t); O.stands(tools, t);
  box(POSTS.arena[0], F + 1, POSTS.arena[1], POSTS.arena[0], F + 1, POSTS.arena[1], "qol:arena_post");
}
export function games() {
  const ops = [], box = (...o) => { ops.push(o); }, { x, z } = RUINS; ground(box); field({ box, stair, slab, F });
  O.ruins({ stair, F, box: (a, b, c, d, e, f, t) => box(a + x, b, c + z, d + x, e, f + z, t) });
  return ops;
}
const at = (x, y, z) => ({ x: x + 0.5, y, z: z + 0.5 });
/** The small before the large that holds it. */
export const PLACES = [
  { title: "Arena", note: "fights, bosses, endless waves", icon: "quick", x0: COURT.x0, x1: COURT.x1, z0: COURT.z0, z1: COURT.z1, to: at(82, F + 1, 75), look: at(82, F + 2, 60) },
  { title: "Race Track", note: "choose racers, or run a lap", icon: "quick", x0: TRACK.x0, x1: TRACK.x1, z0: TRACK.z0 - 8, z1: TRACK.z1 + 7, to: at(47, F + 1, 40), look: at(72, F + 1, 40) },
  { key: "ruins", title: "Ruins to Jump", note: "gaps, steps, a tower to glide from", icon: "zoo_grounds", x0: 38 + RUINS.x, x1: 96 + RUINS.x, z0: 88 + RUINS.z, z1: 124 + RUINS.z, to: at(40 + RUINS.x, F + 1, 103 + RUINS.z), look: at(66 + RUINS.x, F + 5, 103 + RUINS.z) },
].map((p) => ({ ...p, y: F + 1 }));
export const ARRIVE = at(54, F + 1, 18), LOOK = at(54, F + 7, 40);
