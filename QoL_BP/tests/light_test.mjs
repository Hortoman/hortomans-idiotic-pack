// A LIGHT MAP OF EVERY PLACE A VISITOR GOES, worked out from the lists of blocks (light_map.mjs) with the lamps of zoo_lamps.js over them. By the lamps alone, as if there were no sky: what holds then holds by day and by night.
// WHY THESE LEVELS: a level is not a share of light. On the curves known for the game 15 is full, 12 about half, 10 a third, 8 a fifth, 4 (a moonlit night) a twentieth. The animals stood at 7 to 9 and their visitor at 12 to 15: a fifth of the light, seen from a bright place, on a small screen. So:
const FIGURE = 12;      // what one comes to see has half of the full light at least, like whoever looks at it
const WALK = 10;        // under a roof one sees the floor and the way on
const LIVING = 10;      // the living animals of Nature, in rooms as large as a wood
const MOOD = 8;         // the gods' cavern, the sewer: dark on purpose, never so dark that one cannot see where one treads
const PITCH = 9;        // track and court by night
const PATH = 7;         // the ways between the houses by night: clearly lighter than the lawn in the moon (4)
const CORNER = 6;       // the darkest corner of a scene, behind a rock or a trunk
// SHOW=1 prints the twelve darkest places of each kind, worst first. The map is held against answers of the official server near the end.
import { World } from "./world_mock.mjs";
import { lay, lightOf, takes } from "./light_map.mjs";
const Z = await import("./scripts/zoo.js"), I = await import("./scripts/zoo_isles.js"), LD = await import("./scripts/zoo_land.js"), N = await import("./scripts/zoo_island.js"), L = await import("./scripts/zoo_lamps.js"), M = await import("./scripts/zoo_museum.js"), G = await import("./scripts/zoo_games.js"), PN = await import("./scripts/pantheon.js"), { HOUSE } = await import("./scripts/zoo_bugs.js"), { TEMPLE } = await import("./scripts/zoo_gods.js"), { FLOOR: F } = await import("./scripts/zoo_base.js"), S = await import("./scripts/zoo_sewer.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); }, none = (name, l) => ok(!l.length, name + (l.length ? `: ${l.length}, ${l.slice(0, 5).join("; ")}` : ""));
/** places: [[name, level]]. */
const atLeast = (least, name, places) => { const low = places.filter((q) => q[1] < least).sort((a, b) => a[1] - b[1]), worst = Math.min(...places.map((q) => q[1])); ok(places.length && !low.length, `${name}: ${least} or more (${places.length} places, the darkest ${worst})${low.length ? `; ${low.length} too dark: ${low.slice(0, 6).map((q) => `${q[0]} ${q[1]}`).join(", ")}` : ""}`); if (process.env.SHOW) console.log("       " + [...places].sort((a, b) => a[1] - b[1]).slice(0, 12).map((q) => `${q[1]} ${q[0]}`).join(" | ")); };

const FREE = /^(air|light_block_\d+|.*_sign|.*_button|iron_chain|.*carpet|web|ladder|short_grass|tall_grass|fern|large_fern|.*mushroom|poppy|dandelion|azure_bluet|cornflower|oxeye_daisy|deadbush|hanging_roots|short_dry_grass|tall_dry_grass|vine)$/;
function island(ops, lamps) {
  const g = lay([...ops, ...lamps]), light = lightOf(g, false).lamps, free = (x, y, z) => FREE.test(g.name(x, y, z)), at = (x, y, z) => { x = Math.floor(x); y = Math.floor(y + 0.0005); z = Math.floor(z); return g.inside(x, y, z) ? light[g.at(x, y, z)] : 0; };
  /** Every place one reaches on foot. */
  const walk = (x0, y0, z0, within = () => true) => { const been = new Set(), todo = [[x0, y0, z0]]; while (todo.length) { const [x, y, z] = todo.pop(), k = `${x} ${y} ${z}`; if (been.has(k) || !g.inside(x, y - 1, z) || !within(x, y, z) || !free(x, y, z) || !free(x, y + 1, z) || free(x, y - 1, z) || /fence|lantern|lava|bars|barrier/.test(g.name(x, y - 1, z))) continue; been.add(k); for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const d of [0, 1, -1]) if (d <= 0 || free(x, y + 2, z)) todo.push([x + a, y + d, z + c]); } return [...been].map((k) => k.split(" ").map(Number)); };
  return { g, at, free, walk, lamps, spots: (l) => l.map(([x, y, z]) => [`${x} ${y} ${z}`, at(x, y, z)]) };
}
/** A lamp one sees hangs from something or stands on something, and is where the list says. */
const held = (key, u) => none(`${key}: no lamp floats, none is lost in a block`, u.lamps.filter((o) => !/^(light_block|moss_carpet|.*_slab|.*_wall)/.test(o[6])).flatMap(([x, y, z, x1, y1, z1, t]) => { const n = t.split(" ")[0], solid = (b) => !/^(air|light_block_\d+|water)$/.test(u.g.name(x, b, z)); return u.g.name(x, y, z) !== n ? [`${n} ${x} ${y} ${z} is ${u.g.name(x, y, z)}`] : (n === "lantern" && /true/.test(t) ? solid(y + 1) : / replace /.test(t) || Array.from({ length: x1 - x + 1 }, (_, k) => x + k).some((c) => !/^(air|light_block_\d+|water)$/.test(u.g.name(c, y - 1, z)))) ? [] : [`${n} ${x} ${y} ${z}`]; }));
const own = (key) => island(I.isle(key).ops(), L.lampsOf(key));

// ---- the museum
{ const u = own("museum"); held("museum", u); const p = M.museumPlan(), rooms = p.rooms, inRoom = (x, y, z) => rooms.some((e) => x >= e.x0 && x <= e.x1 && z >= e.z0 && z <= e.z1 && y > e.y && y <= e.y + e.high);
  atLeast(FIGURE, "every figure, at its feet and at half its height", rooms.flatMap((e) => e.members.flatMap((m) => [m.y, m.y + (m.h ?? 1) / 2].map((y) => [`${e.title}: ${m.name}`, u.at(m.spot.x, y, m.spot.z)]))));
  none("no figure's own point lies in a block, where there is no light at all", rooms.flatMap((e) => e.members.filter((m) => takes(u.g.name(m.spot.x, m.y + 0.0005, m.spot.z)) === 15).map((m) => `${e.title}: ${m.name} in ${u.g.name(m.spot.x, m.y + 0.0005, m.spot.z)}`)));
  atLeast(WALK, "every sign", [...rooms.flatMap((e) => [e, ...e.labels]), ...p.plates].map((e) => [e.title.replace("\n", " "), u.at(e.sign.x, e.sign.y, e.sign.z)]));
  atLeast(CORNER, "the ground of every scene", rooms.flatMap((e) => { const out = []; for (let x = e.x0 + 1; x < e.x1; x++) for (let z = e.z0 + 1; z < e.z1; z++) for (let y = e.y + 5; y > e.y; y--) if (takes(u.g.name(x, y, z)) < 15 && takes(u.g.name(x, y - 1, z)) === 15) { out.push([`${e.title} ${x} ${y} ${z}`, u.at(x, y, z)]); break; } return out; }));
  const walk = u.walk(0, F + 1, 4).filter((q) => !inRoom(...q)), H = M.HALL, hall = ([x, y, z]) => y >= F && Math.abs(x) < H.half && z > H.z0 && z < H.z1, insects = ([x, , z]) => Math.abs(x - HOUSE.x) < HOUSE.half && z >= HOUSE.z0 && z <= HOUSE.z1, gods = ([x, y, z]) => Math.abs(x - TEMPLE.x) < 5 && y > F - TEMPLE.deep + 1 && (y <= F || (z > TEMPLE.z0 - 3 && z < TEMPLE.z1)), below = ([, y]) => y <= F - TEMPLE.deep + 1;
  atLeast(WALK, "the walk of the hall, the lobby and the crossing", u.spots(walk.filter(hall))); atLeast(WALK, "the walk of the insect house", u.spots(walk.filter(insects))); atLeast(WALK, "the gods' nave and the stair down", u.spots(walk.filter(gods))); atLeast(MOOD, "the cavern", u.spots(walk.filter(below)));
  atLeast(PATH, "the square and the ways between the houses by night", u.spots(walk.filter((q) => q[1] === F + 1 && ![hall, insects, gods, below].some((f) => f(q)) && /^(grass_path|polished_andesite)$/.test(u.g.name(q[0], F, q[2]))))); }

// ---- Games by night, Tests
{ const u = own("games"); held("games", u); const t = G.TRACK, all = []; for (let x = t.x0 + 3; x <= t.x1 - 3; x++) for (let z = t.z0; z <= t.z1; z++) if (u.free(x, F + 1, z)) all.push([x, F + 1, z]);
  atLeast(PITCH, "track and court", u.spots(all)); atLeast(PATH, "the ways round them, the forecourt and the plaza", u.spots(u.walk(54, F + 1, 18).filter(([x, y, z]) => y === F + 1 && /^(grass_path|smooth_sandstone|polished_andesite)$/.test(u.g.name(x, F, z)))));
  const R = G.PLACES.find((p) => /Ruins/.test(p.title)), tops = []; for (let x = R.x0; x <= R.x1; x++) for (let z = R.z0; z <= R.z1; z++) for (let y = F + 2; y < F + 28; y++) if (u.free(x, y, z) && u.free(x, y + 1, z) && /^(mossy_|cracked_|chiseled_)?(stone_bricks|cobblestone|stone|andesite)$/.test(u.g.name(x, y - 1, z))) tops.push([x, y, z]);
  atLeast(PATH, "every top one jumps to in the ruins", u.spots(tops)); }
{ const u = own("tests"); atLeast(WALK, "every walk of the Pantheon", PN.pantheon().spots.map((s) => [s.tag, u.at(s.to.x, s.to.y, s.to.z)])); atLeast(WALK, "every body of the Pantheon", PN.pantheon().spots.map((s) => [s.tag, u.at(s.x, s.y, s.z)])); atLeast(9, "the test hall, whose light is left as it was: tests are compared with older ones", I.TESTS.places().slice(0, 1).map((p) => [p.title, u.at(p.to.x, p.to.y, p.to.z)])); atLeast(PATH, "where one arrives there", [["arrival", u.at(I.TESTS.arrive.x, I.TESTS.arrive.y, I.TESTS.arrive.z)]]); }

// ---- Nature: what lies under a roof or under the ground
{ const p = Z.plan(), ops = [];
  for (const tile of Z.tiles(LD.land(p))) for (const o of N.country(p, tile)) { const q = o && Z.clip(o, tile); if (q) ops.push(q); } for (const o of Z.design(p)) ops.push(o);
  const u = island(ops, L.lampsOf("zoo"));
  held("zoo", u); atLeast(LIVING, "every living animal", p.safari.flatMap((r) => r.members.map((m) => [`${r.key}: ${m.name}`, u.at(m.spot.x, m.y, m.spot.z)]))); atLeast(WALK, "the sign of every room", p.safari.map((r) => [r.key ?? "empty", u.at(r.sign.x, r.sign.y, r.sign.z)]));
  const down = u.walk(-80, 25, 13, (x, y, z) => x >= -98 && x <= 96 && z >= 9 && z <= 17 && y < F); atLeast(9, "the stair from the plaza to the living animals, and their corridor", u.spots(down)); ok(down.some((q) => q[1] >= F - 4), "one comes up that stair to the plaza");
  const bank = []; for (let z = -S.LONG; z <= S.LONG; z++) for (let v = -17; v <= 17; v++) if (S.hollow(v, 40, z) && u.free(S.AXIS + v, 40, z) && u.free(S.AXIS + v, 41, z) && takes(u.g.name(S.AXIS + v, 39, z)) === 15) bank.push([S.AXIS + v, 40, z]); atLeast(MOOD, "both banks of the sewer", u.spots(bank));
  atLeast(MOOD, "the house of the residence, both floors", u.spots(u.walk(79, F + 1, -55, (x, y, z) => x > 66 && x < 92 && z > -64 && z < -50 && y < F + 9))); }

// ---- the map itself: what the official server answered by night (getLightLevel, 1.26.71.1) on the islands without these lamps, one place drawn by lot for every level and height. All but one of these 49 agree to the level: under a birch of Games the server has one less. If an island's own blocks change near one of them, take that one out.
{ const SERVER = { museum: "89 65 71 2,3 65 146 3,75 65 20 4,-30 65 31 5,31 65 87 6,2 65 10 7,1 65 31 8,3 65 118 9,-65 65 65 10,63 65 29 11,-49 65 64 12,16 65 34 13,74 65 81 14,-54 65 53 15,-24 66 -5 2,-45 66 0 3,-84 66 132 4,28 66 32 5,-7 66 4 6,-69 66 21 7,-72 66 32 8,-9 66 80 9,60 66 86 10,2 66 15 11,51 66 80 12,-26 66 18 13,-46 66 57 14,74 66 88 15",
    games: "138 65 129 1,83 65 160 2,136 65 2 3,57 65 131 4,95 65 11 5,138 65 29 6,76 65 13 7,128 65 65 8,125 65 17 9,60 65 30 10,141 65 45 11,93 65 16 12", tests: "15 65 109 4,11 65 -38 5,13 65 69 6,21 65 68 7,19 65 20 8,123 65 -68 9,117 65 94 10,97 65 42 11,101 65 99 12" };
  for (const [key, text] of Object.entries(SERVER)) { const g = lay(I.isle(key).ops()), l = lightOf(g), places = text.split(",").map((t) => t.split(" ").map(Number)); none(`${key}: the map says what the server said, to one level, ${places.length} places`, places.flatMap(([x, y, z, v]) => { const i = g.at(x, y, z), w = Math.max(l.lamps[i], l.sky[i] - 11); return Math.abs(w - v) < 2 ? [] : [`${x} ${y} ${z} map ${w}, server ${v}`]; })); } }

// ---- the lamps themselves
for (const key of ["museum", "games", "zoo"]) {
  const lamps = L.lampsOf(key); none(`${key}: every row leaves alone what is not its own`, lamps.filter((o) => !/ (keep|replace [a-z_]+)$/.test(o[6])).map(String)); ok(lamps.length < 500, `${key}: ${lamps.length} rows, ${lamps.reduce((n, [a, b, c, d, e, f]) => n + (d - a + 1) * (e - b + 1) * (f - c + 1), 0)} blocks at most`);
}
ok(L.lampsOf("museum") === L.lampsOf("museum") && !L.lampsOf("nowhere").length, "worked out once; an island without a list has none");
console.log(bad ? `${bad} FAILED` : "LIGHT OK"); process.exit(bad ? 1 : 0);
