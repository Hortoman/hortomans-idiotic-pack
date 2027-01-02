// The zoom levels and the land the map remembers: nothing invented, nothing lost, never more reads than a tick allows.
import { strict as assert } from "node:assert";
const { system } = await import("./node_modules/@minecraft/server/index.js");
const Z = await import("./scripts/map_zoom.js");
const MM = await import("./scripts/map_memory.js");
const M = await import("./scripts/map.js");
const MW = await import("./scripts/map_work.js");
const CFG = await import("./scripts/config.js");
let fails = 0;
const ok = (c, what) => { console.log(`${c ? "ok  " : "FAIL"} ${what}`); if (!c) fails++; };

// ---- levels
ok(Z.ZOOMS.map((z) => z.stride).join() === "1,2,3,4,8", "five levels, each farther out than the last");
ok([1, 2, 3, 4].every((n) => Z.strideOf({ mapZoom: n }) === n), "a setting saved before the fifth level shows what it always showed");
ok([[undefined, 1], [null, 1], ["x", 1], [0, 1], [-3, 1], [2.4, 2], ["3", 3], [9, 5]].every(([v, n]) => Z.zoomLevel({ mapZoom: v }) === n), "a broken or foreign setting means the nearest level there is");
ok([1, 2, 3, 4, 5].map((n) => Z.nextZoom({ mapZoom: n })).join() === "2,3,4,5,1", "tapping goes through all five and round again");

// ---- a world that is loaded only three chunks round the player
function land(id, at, top) {
  const w = { id, reads: 0, refused: 0, heightRange: { min: -64, max: 320 }, getEntities: () => [], getPlayers: () => [] };
  const open = (x, z) => Math.hypot((x >> 4) - (at.x >> 4), (z >> 4) - (at.z >> 4)) <= 3;
  const block = (x, y, z) => {
    if (!open(x, z)) { w.refused++; throw new Error("unloaded"); }
    w.reads++;
    const t = top(x, z), typeId = y > t.y ? (t.leaf && y <= t.y + 8 && y >= t.y + 4 ? "minecraft:oak_leaves" : "minecraft:air") : t.id;
    return { typeId, y, x, z, location: { x, y, z }, isAir: typeId === "minecraft:air", isLiquid: typeId === "minecraft:water", below: (n = 1) => block(x, y - n, z), above: (n = 1) => block(x, y + n, z) };
  };
  w.isChunkLoaded = ({ x, z }) => open(Math.floor(x), Math.floor(z));
  w.getBlock = ({ x, y, z }) => block(Math.floor(x), Math.floor(y), Math.floor(z));
  w.getTopmostBlock = ({ x, z }) => block(Math.floor(x), top(Math.floor(x), Math.floor(z)).y, Math.floor(z));
  return w;
}
const mk = (id, dim, at) => ({ id, name: id, dimension: dim, location: at, isValid: true, getRotation: () => ({ x: 0, y: 180 }), getDynamicProperty() {}, setDynamicProperty() {} });
const at = { x: 0.5, y: 64, z: 0.5 };
const dim = land("test:memory", at, (x, z) => (x > 40 ? { id: "minecraft:sand", y: 62 } : z < -20 ? { id: "minecraft:grass_block", y: 63, leaf: true } : { id: "minecraft:grass_block", y: 63 }));
const pl = mk("walker", dim, at), cfg = CFG.getCfg(pl);
Object.assign(cfg, { minimap: true, mapView: 1, mapZoom: 5, mapProjection: 1, giantMap: true });
const view = { cols: 81, rows: 51, giant: true };
let peak = 0;
function ticks(n) { for (let i = 0; i < n; i++) { const was = dim.reads; system.currentTick++; M.renderMapHud(pl, cfg, view, "square"); M.rememberLand(pl, cfg); peak = Math.max(peak, dim.reads - was); } }
ticks(120);
ok(MM.recall(dim.id, 0, 0)?.mat.startsWith("grass"), "the land underfoot is remembered");
ok(MM.recall(dim.id, 0, -32)?.tree, "a wood is remembered as a wood, though the game's own question passes through leaves");
ok(MM.recall(dim.id, 400, 0) === null && !MM.knownIn(dim.id, 300, -50, 500, 50), "land nobody has been near is not known");
ok(!dim.refused, `land that is not loaded is asked for by its chunk, never by its blocks (${dim.refused} refused)`);
at.x = 200.5; ticks(200);
ok(MM.recall(dim.id, 0, 0)?.mat.startsWith("grass") && MM.recall(dim.id, 200, 0)?.mat.startsWith("sand"), "two hundred blocks on, both ends of the walk are known");
ok(peak <= 640, `never more than 640 reads in a tick (${peak})`);
// The far picture: everything it shows was seen, everything else is the void.
const frame = M.terrainGrid(dim, 64, 81, 51, 200, 0, 5);
const VOID = frame[0][80][1];
let shown = 0, invented = 0;
for (let r = 0; r < 51; r++) for (let c = 0; c < 81; c++) if (frame[r][c][1] !== VOID) { shown++; const x = 200 + (c - 40) * 8, z = (r - 25) * 8; if (!MM.recallFar(dim.id, x, z)) invented++; }
ok(shown > 30 && !invented, `the far picture shows what was seen (${shown} points) and invents nothing (${invented})`);

// ---- standing still costs nothing once the land is known
const was = dim.reads; ticks(60);
ok((dim.reads - was) / 60 < 2, `standing still in known land is almost free (${((dim.reads - was) / 60).toFixed(1)} a tick)`);

// ---- a block that changes is looked at again
const rev = MM.memoryRevision();
MM.touchLand(dim.id, 200, 0); dim.getTopmostBlock = ((old) => (p) => (Math.abs(p.x - 200) < 4 && Math.abs(p.z) < 4 ? { typeId: "minecraft:oak_planks", y: 63, location: { x: p.x, y: 63, z: p.z } } : old(p)))(dim.getTopmostBlock);
const old = dim.getBlock; dim.getBlock = (p) => (Math.abs(p.x - 200) < 4 && Math.abs(p.z) < 4 && p.y === 63 ? { typeId: "minecraft:oak_planks", y: 63, location: p, isAir: false, isLiquid: false } : old(p));
M.mapForget(pl.id); ticks(40);
ok(MM.memoryRevision() > rev && /wood/.test(MM.recall(dim.id, 200, 0)?.mat), `a house built since is on the map (${MM.recall(dim.id, 200, 0)?.mat})`);

// ---- it cannot grow without end
const dry = { left: 1e9 };
for (let n = 0; n < 1700; n++) MM.surveyLand("giant" , "test:big", n * 64, 0, dry, 64, () => ({ s: { mat: "stone", y: 70 } }), () => true);
ok(MM.memorySize() <= 1500, `the memory has an end (${MM.memorySize()} regions)`);
ok(MM.recall("test:big", 1699 * 64, 0) && !MM.recall("test:big", 0, 0), "the land seen longest ago goes first");
M.mapClearCache();
ok(MM.memorySize() === 0 && MM.recall("test:big", 1699 * 64, 0) === null, "clearing the map clears the memory");

// ---- the picture: what one can read from it
const ME = await import("./scripts/map_engines.js"), MA = await import("./scripts/map_atlas.js"), MR = await import("./scripts/map_relief.js");
const shade = (ch, mat) => ch.charCodeAt(0) - MA.MAT_BASE[mat];
const slope = (rise) => Array.from({ length: 9 }, (_, r) => Array.from({ length: 9 }, () => ({ y: 64 + Math.floor((8 - r) * rise), mat: "stone", look: MR.lookOf("stone"), depth: 1, water: false })));
ok(shade(ME.paintRei2D(slope(2), 1).grid[4][4][1], "stone") === 3, "close by, two blocks down in one is a cliff");
ok(shade(ME.paintRei2D(slope(3), 8).grid[4][4][1], "stone") !== 3, "far out, three blocks down in eight is a field, not a cliff");
ok(shade(ME.paintRei2D(slope(16), 8).grid[4][4][1], "stone") === 3, "far out, a mountain side is still dark");

const hell = land("minecraft:nether", at, (x) => ({ id: x > 210 ? "minecraft:soul_sand" : "minecraft:netherrack", y: 63 }));
const hp = mk("hell", hell, at), hc = Object.assign(CFG.getCfg(hp), { minimap: true, mapView: 1, mapPointer: 0, mapEntities: false, mapEntityStyle: 0 });
const nether = (mapZoom) => { hc.mapZoom = mapZoom; let r; for (let i = 0; i < 60; i++) { system.currentTick++; r = M.renderMapHud(hp, hc, M.MINI[0], "square"); } return r.gridText; };
ok(new Set([1, 2, 4, 5].map(nether)).size === 4, "each zoom of the Nether shows its own picture, also one after the other");

const SNOW = MA.tileFor("snow", 0);
hp.getSpawnPoint = () => ({ dimension: hell, x: 204, y: 64, z: 5 }); hc.mapSpawn = true; hc.mapStickers = false;
const rows = nether(1).split("\n"), r0 = rows.findIndex((r) => r.includes(MA.RADAR.spawn)), c0 = rows[r0]?.indexOf(MA.RADAR.spawn);
ok(r0 > 0 && rows[r0][c0 - 1] === SNOW && rows[r0][c0 + 1] === SNOW && rows[r0 - 1][c0] === SNOW && rows[r0 + 1][c0] === SNOW, "drawn as points, a pin stands in a white cross");
pl.getSpawnPoint = () => undefined;
for (const [mapProjection, wide] of [[0, 648], [2, 712]]) ok(M.contextLines(pl, { ...cfg, mapProjection, giantMap: true, mapZoom: 5 }, "Overworld", 0).includes(`Far \u00a77${wide} blocks wide`), `the full map says how much land it shows, ${mapProjection === 2 ? "2.5D HD" : "older"} points`);

console.log(fails ? `${fails} FAILED` : "ALL PASS");
if (fails) process.exit(1);
