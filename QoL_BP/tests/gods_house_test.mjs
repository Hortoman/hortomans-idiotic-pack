// The house of gods and monsters (zoo_gods.js), on plot 5 and under the hills behind it. That nothing in it can wake: three_houses_test.mjs.
import { checkHouse } from "./house_check.mjs";
const Z = await import("./scripts/zoo.js"), T = await import("./scripts/zoo_gods.js"), I = await import("./scripts/zoo_island.js"), L = await import("./scripts/zoo_land.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); }, F = L.FLOOR, p = Z.plan(), H = T.TEMPLE, C = T.PIT, plot = I.PLOTS[4], kept = [];
T.gods({ box: (...o) => kept.push(o), stair: () => "x_stairs", slab: () => "x_slab", F }, p.temple);
const out = kept.filter(([a, b, c, d, e, f]) => !(a <= d && b <= e && c <= f && (f <= plot.z1 && c >= plot.z0 ? a >= plot.x0 && d <= plot.x1 : c < plot.z0 ? c >= 143 && a >= H.x - 6 && d <= H.x + 6 : a >= H.x - C.half && d <= H.x + C.half && f <= C.z1)));
ok(!out.length, `every block on plot 5, on its path or in the cavern behind it: ${kept.length} fills ${JSON.stringify(out.slice(0, 3))}`);
// the roof of the cavern and of the stair lies under the land, which nobody sees changed
const top = new Map(); for (const [a, b, c, d, e, f, t] of I.wholeLand(p)) { if (d < H.x - C.half || a > H.x + C.half || f <= plot.z1 || c > C.z1 || t === "air") continue; if (/leaves|log|stem|wart|grass$|fern|fungus|roots|shroomlight|flower|dandelion|poppy/.test(t)) continue; for (let x = Math.max(a, H.x - C.half); x <= Math.min(d, H.x + C.half); x++) for (let z = Math.max(c, plot.z1 + 1); z <= Math.min(f, C.z1); z++) top.set(x + "," + z, Math.max(top.get(x + "," + z) ?? -99, e)); }
const bare = []; for (const [a, , c, d, e, f] of kept) if (c > plot.z1) for (let x = a; x <= d; x++) for (let z = c; z <= f; z++) if (e >= (top.get(x + "," + z) ?? -99)) bare.push([x, e, z, top.get(x + "," + z)]);
ok(!bare.length, `behind the plot nothing comes out of the ground: ${JSON.stringify(bare.slice(0, 4))}`);
const { at } = checkHouse(ok, { p, rooms: p.temple, name: "Gods and Monsters", plot: 5, X: H.x, half: C.half, z0: 138, z1: 224, down: H.deep, codes: [7, 6] });
ok(p.temple.slice(-3).map((e) => e.title).join() === "Nyarlathotep,Pale Hydra,Humbaba" && p.temple.slice(-3).every((e) => e.level < 0) && p.temple.slice(0, 6).every((e) => e.level === 0), "the gods at the end, below the monsters");
process.exit(bad ? 1 : 0);
