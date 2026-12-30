// 2.25.0: natural anthills (mock only): where they rise, where they refuse, and that walking up to one starts the ant event once.
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const N = await import("./scripts/nests.js");
const { antEvent } = await import("./scripts/ants.js");
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const sites = []; for (let x = 0; x < 30; x++) for (let z = 0; z < 30; z++) { const s = N.siteOf(x, z); if (s) sites.push([x, z, s]); }
ok(sites.length > 450 && sites.length < 630, `about 60% of regions have one: ${sites.length}/900`);
ok(sites.every(([x, z, s]) => Math.floor(s.x / N.REGION) === x && Math.floor(s.z / N.REGION) === z), "each site is inside its region");
ok(JSON.stringify(N.siteOf(sites[0][0], sites[0][1])) === JSON.stringify(sites[0][2]), "the same place every time");
const dim = (top, loaded = true) => {
  const set = new Map();
  const blk = (x, y, z) => ({ x, y, z, location: { x, y, z }, get typeId() { return set.get(`${x},${y},${z}`) ?? (y < 63 ? "minecraft:dirt" : y === 63 ? top : "minecraft:air"); }, setType(t) { set.set(`${x},${y},${z}`, t); } });
  return { id: "minecraft:overworld", set, heightRange: { min: -64, max: 320 }, getBlock: (l) => blk(l.x, l.y, l.z), getTopmostBlock: ({ x, z }) => (loaded ? blk(x, 63, z) : undefined), spawnEntity: () => ({ addTag() {} }), getEntities: () => [] };
};
const [, , site] = sites[0];
let r = N.raise(dim("minecraft:grass_block"), site.x, site.z);
ok(r && r.s === 1 && r.y === 64, "rises on grass");
ok(N.raise(dim("minecraft:oak_planks"), site.x, site.z) === null, "never on something built");
ok(N.raise(dim("minecraft:water"), site.x, site.z) === null, "never on water");
ok(N.raise(dim("minecraft:grass_block", false), site.x, site.z) === "unloaded", "unloaded ground: try again later");
const d = dim("minecraft:grass_block"), msgs = [];
const p = { id: "p", typeId: "minecraft:player", dimension: d, location: { x: site.x + 60, y: 64, z: site.z }, tags: new Set(), isValid: true,
  sendMessage: (m) => msgs.push(m), hasTag: () => false, getDynamicProperty: () => undefined, setDynamicProperty() {}, getComponent: (k) => (k === "minecraft:health" ? { currentValue: 20 } : undefined) };
world.getAllPlayers = () => [p]; world.getDimension = () => d;
const k = `${sites[0][0]},${sites[0][1]}`;
N.nestStep(); ok([...d.set.values()].some((v) => /dirt/.test(v)), "a player 60 blocks away makes it rise");
ok(N.loadNests()[k]?.s === 2 && [...d.set.values()].includes("minecraft:air"), "and its nest is dug by itself");
ok(!antEvent.active(p), "no event from an anthill");
ok(N.nearestNest(p.location.x, p.location.z).raised, "the menu finds it");
const before = d.set.size; N.nestStep(); ok(d.set.size === before, "only once");
N.forgetNests(); ok(N.loadNests()[k].s === 2, "remembered in the world");
ok(antEvent.start(p, () => {}, { manual: true }) && antEvent.active(p), "the raid starts without any anthill");
ok(msgs.some((m) => m.includes("raiding column")), "and says so");

// the leaves: a living colony thins its tree and feeds a garden, a dying one lets it recover
{ const n = N.loadNests()[k]; n.t = [n.x + 20, 64, n.z]; delete n.b; const leaves = new Set(); for (let a = -4; a <= 4; a++) for (let y = 66; y < 74; y++) for (let b = -4; b <= 4; b++) d.set.set(`${n.t[0] + a},${y},${n.t[2] + b}`, "minecraft:oak_leaves"); p.location = { x: n.x + 30, y: 64, z: n.z };
  let ants = 9; d.getEntities = () => Array(ants).fill({}); const count = () => [...d.set.values()].filter((v) => v === "minecraft:oak_leaves").length, all = count(), shrooms = () => [...d.set.values()].filter((v) => /_mushroom$/.test(v)).length, s0 = shrooms();
  for (let i = 0; i < 60; i++) N.forageStep(); ok(all - count() === N.TAKEN, `the tree is thinned by ${all - count()}, no more`); ok(shrooms() > s0, "and the fungus grows: " + (shrooms() - s0));
  ants = 1; for (let i = 0; i < 60; i++) N.forageStep(); ok(count() === all, "with hardly an ant left the tree recovers"); world.gameRules = { mobGriefing: false }; ants = 9; N.forageStep(); ok(count() === all, "mob griefing off: hands off"); }
