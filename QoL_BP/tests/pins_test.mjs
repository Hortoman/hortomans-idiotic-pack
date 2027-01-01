// The pins of the minimap: his own waypoint, the star the zoo's map sets, the spawn. In every view, shape, zoom and size, near and past the edge, in the Overworld and in the zoo; and the line under the map.
import { system, world } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const M = await import("./scripts/map.js"), S = await import("./scripts/sonar.js"), C = await import("./scripts/config.js"), A = await import("./scripts/map_atlas.js"), G = await import("./scripts/zoo_guide.js");
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };
const cave = (w) => { w.typeAt = (x, y, z) => (y === 60 || y >= 64 ? "minecraft:stone" : y < 60 ? "minecraft:stone" : "minecraft:air"); return w; };
const person = (id, dimId, under) => { const w = new World(); w.id = dimId; if (under) cave(w); const p = mkPlayer(id, w, 0.5, 0.5); p.location = { x: 0.5, y: under ? 61 : 64, z: 0.5 }; p.getRotation = () => ({ x: 0, y: 0 }); p.getSpawnPoint = () => undefined; return p; };
const STAR = A.RADAR.wp, views = { "surface": M.renderMapHud, "cave view": (p, cfg, v, s) => S.renderSonarHud(p, cfg, system.currentTick, v, s) };
/** Where the star is, seen from the middle: cells east and south. */
const star = (text) => { const rows = text.split("\n").map((r) => [...r].filter((g) => g !== "§")); for (const [r, row] of rows.entries()) { const c = row.indexOf(STAR); if (c >= 0) return [c - (row.length - 1) / 2, r - (rows.length - 1) / 2]; } };
const WAYS = [["east", 1, 0], ["west", -1, 0], ["south", 0, 1], ["north", 0, -1], ["south-east", 1, 1], ["north-west", -1, -1]];
let n = 0;
for (const [name, draw] of Object.entries(views)) for (const dimId of ["minecraft:overworld", "qol:zoo"]) {
  const lost = [], p = person(`${name}${dimId}`, dimId, name !== "surface");
  for (const size of [0, 2]) for (const shape of ["circle", "squircle", "square"]) for (const zoom of name === "surface" ? [1, 2, 3, 4] : [1]) {
    const cfg = { ...C.getCfg(p), mapZoom: zoom, mapSize: size, mapEntityStyle: 0, mapSpawn: false }, view = M.MINI[size];
    for (const [way, dx, dz] of WAYS) for (const far of [8, 14, 60, 900]) {
      const at = { x: dx * far * (far < 20 ? zoom : 1), z: dz * far * (far < 20 ? zoom : 1) };
      if (dimId === "qol:zoo") G.setGoal(p.id, { title: "Maip", ...at, y: 64, ids: ["qol:maip"], at: { x0: 1e6, x1: 1e6, z0: 1e6, z1: 1e6 } }); else C.setWaypoint(p, { name: "Pin", dim: dimId, ...at, y: 64 });
      let text = ""; for (let i = 0; i < 12 && !star(text); i++) { system.currentTick += 5; text = draw(p, cfg, view, shape).gridText; }
      const s = star(text); n++;
      if (!s || Math.sign(Math.round(s[0] / 3)) !== dx || Math.sign(Math.round(s[1] / 3)) !== dz) lost.push(`${shape} ${zoom}x ${way} ${far}: ${s ?? "none"}`);
    }
  }
  ok(!lost.length, `${name}, ${dimId === "qol:zoo" ? "the zoo's star" : "his waypoint"}: on the map, on its side, near and past the edge${lost.length ? `; ${lost.length} not: ${lost.slice(0, 3).join(" | ")}` : ""}`);
}
// the line under the map
{ const p = person("line", "qol:zoo", true), cfg = { ...C.getCfg(p), mapContext: true }, found = { name: "Gold", color: "§6", icon: "●", dist: 9, dir: "N", vArrow: "", dy: 0 };
  G.setGoal(p.id, { title: "Maip", x: 30, y: 64, z: 0, ids: ["qol:maip"], at: { x0: 29, x1: 31, z0: -1, z1: 1 } });
  ok(/★ §fMaip §b30m E/.test(M.contextLines(p, cfg, "Zoo", 0, null)), "the line names the star, how far and which way");
  ok(/Maip/.test(M.contextLines(p, cfg, "§bCave View", 0, found)), "also where the cave view has found gold: he asked for the star just now"); }
{ const p = person("own", "minecraft:overworld", true), cfg = { ...C.getCfg(p), mapContext: true }; C.setWaypoint(p, { name: "Pin", dim: "minecraft:overworld", x: 0, y: 64, z: 40 });
  ok(/★ 40m S/.test(M.contextLines(p, cfg, "Surface", 0, null)), "and his own pin"); p.dimension.id = "minecraft:nether"; ok(!/★/.test(M.contextLines(p, cfg, "Surface", 0, null)), "in another dimension it is not shown"); }
console.log(bad ? `\n${bad} FAILED` : `\nall passed (${n} maps)`); if (bad) process.exitCode = 1;
