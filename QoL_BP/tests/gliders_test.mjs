// 2.34.0 (mock only): the two small gliders pick a perch, glide to it, cling, climb; nothing to glide to means they stay put.
import { readFileSync } from "node:fs";
import { world, system } from "@minecraft/server";
const G = await import("./scripts/gliders.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
let cells = () => false;
const dim = { getBlock: ({ x, y, z }) => (cells(x, y, z) ? { typeId: "minecraft:oak_log", isAir: false, isLiquid: false } : { typeId: "minecraft:air", isAir: true, isLiquid: false }) };
const mk = (x, y, z) => ({ id: "m" + Math.random(), typeId: "qol:sharovipteryx", isValid: true, dimension: dim, location: { x, y, z }, isOnGround: true, props: {},
  setProperty(k, v) { this.props[k] = v; }, teleport(l) { this.location = { ...l }; } });
const run = (n) => { for (let i = 0; i < n; i++) { system.currentTick++; G.moveStep(); } };
// a tower it stands on (x 0, up to y 69) and a wall 8 blocks east
cells = (x, y, z) => y < 64 || (x === 0 && z === 0 && y < 70) || (x === 8 && y < 80);
const m = mk(0.5, 70, 0.5);
ok(G.decide(m, () => 0) === "glide" && m.props["qol:glide"] === true, "a wall below and ahead: it glides");
run(60); ok(Math.abs(m.location.x - 7.7) < 0.01 && m.location.y < 70 && m.props["qol:cling"] === true && m.props["qol:glide"] === false, "and clings to its side");
const y = m.location.y; run(5); ok(m.location.y === y, "it holds on");
cells = () => false; run(1); ok(m.props["qol:cling"] === false, "block gone: it lets go");
// flat ground beside a tree trunk: nothing to glide to, so it climbs
cells = (x, y, z) => y < 64 || (x === 1 && z === 0 && y < 67);
const c = mk(0.5, 64, 0.5);
ok(G.decide(c, () => 0.5) === "climb", "nothing lower: it climbs the wall beside it");
run(30); ok(c.location.y === 67 && c.location.x === 1.5 && c.props["qol:cling"] === false, "up onto the top");
cells = (x, y, z) => y < 64;
ok(G.decide(mk(0.5, 64, 0.5), () => 0.3) === undefined, "open flat ground: it just walks");
for (const id of ["sharovipteryx", "microraptor"]) {
  const e = rd(`${BP}/entities/${id}.json`)["minecraft:entity"], a = rd(`${RP}/animations/${id}.animation.json`).animations;
  ok(!e.components["minecraft:navigation.fly"] && !e.components["minecraft:can_fly"] && !!e.description.properties["qol:cling"] && !!a[`animation.qol_${id}.cling`], `${id}: no powered flight, has a cling pose`);
}
