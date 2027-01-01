// The insect house (zoo_bugs.js): every bug of the pack, and nobody else, on plot 4.
import { checkHouse } from "./house_check.mjs";
const Z = await import("./scripts/zoo.js"), B = await import("./scripts/zoo_bugs.js"), I = await import("./scripts/zoo_island.js"), { FLOOR: F } = await import("./scripts/zoo_land.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); }, p = Z.plan(), H = B.HOUSE, plot = I.PLOTS[3], kept = [];
B.insectHouse({ box: (...o) => kept.push(o), stair: () => "x_stairs", slab: () => "x_slab", F }, p.house);
ok(plot.x0 === 37 && plot.z0 === 152 && kept.length > 100 && kept.every(([a, b, c, d, e, f]) => a <= d && b <= e && c <= f && b >= F - H.deep - 2 && (c >= plot.z0 ? a >= plot.x0 && d <= plot.x1 && f <= plot.z1 : c >= 143 && a >= H.x - 6 && d <= H.x + 6)), `every block on plot 4 or on its path: ${kept.length} fills`);
const bugs = ["Mantis", "Gigatitan", "Giant Scorpion", "Giant Solifuge", "Whip Scorpion", "Devils Horse", "Leafcutter ants", "Termites", "Dung beetles", "Whip Spider", "Rhinoceros beetles"];
ok(p.house.map((e) => e.title).sort().join() === [...bugs].sort().join() && !p.exhibits.some((e) => bugs.includes(e.title)), "every bug has its room here, and none in the museum any more");
checkHouse(ok, { p, rooms: p.house, name: "Insect House", plot: 4, X: H.x, half: H.half, z0: 138, z1: 194, down: H.deep, codes: [9, 8] });
process.exit(bad ? 1 : 0);
