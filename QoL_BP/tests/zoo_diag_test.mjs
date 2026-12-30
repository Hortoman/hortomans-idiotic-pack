// Zoo Hub-first sequential streaming, chunk-load failure JSON diagnostics, rollback, probe & cancel tests.
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";

let fails = 0;
const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };

const Z = await import("./scripts/zoo.js");
const D = await import("./scripts/zoo_diag.js");
const L = await import("./scripts/zoo_land.js");

const over = new World();
const zoo = new World();
zoo.id = "qol:zoo";
zoo.base = () => "minecraft:air";
const chests = new Map(), rawGet = zoo.getBlock.bind(zoo);
zoo.getBlock = (l) => {
  const b = rawGet(l);
  if (b) {
    const k = `${l.x},${l.y},${l.z}`;
    const inv = chests.get(k) ?? [];
    b.getComponent = () => (chests.set(k, inv), { container: { setItem: (i, it) => { inv[i] = it.typeId; }, clearAll: () => { inv.length = 0; } } });
  }
  return b;
};
const cmds = [];
zoo.runCommand = (c) => {
  cmds.push(c);
  if (c.includes("tickingarea list")) return { successCount: 1, statusMessage: "0 ticking areas" };
  return { successCount: 1 };
};
const dims = { overworld: over, "qol:zoo": zoo };
world.getDimension = (id) => dims[id.replace("minecraft:", "")];

const pl = mkPlayer("z1", over, 15, 25);
pl.addEffect = () => {};
pl.getGameMode = () => "creative";
pl.teleport = (loc, opt) => {
  pl.location = { ...loc };
  if (opt?.dimension) pl.dimension = opt.dimension;
};
pl.onScreenDisplay = { setActionBar(m) { pl.bar = m; } };
globalThis.__players = [pl];

// 1. Center-aligned 64x64 tiles: [-32,-32] holds the entire hub
const ts = Z.tiles(L.land(Z.plan()));
ok(ts.some(([x, z]) => x === -32 && z === -32), "hub tile [-32,-32] exists in center-aligned 64x64 grid");

// 2. Hub-first build enters immediately and leaves outer tiles for sequential streaming
D.diagReset();
cmds.length = 0;
Z.zooEnter(pl, "hall", true);
system.__flush();
ok(pl.dimension === zoo && Z.zooStatus().built === true, "Hub-first build teleports player into zoo and marks built");
ok(cmds.some((c) => c.startsWith("tickingarea add -32 64 -32 31 64 31 qolzoo true")), "uses preload=true at FLOOR=64 for hub tile");
const pendBefore = Z.zooPendingCount();
ok(pendBefore > 0, `outer tiles queued for sequential streaming (${pendBefore} pending)`);

// Stream two outer tiles sequentially via zooTick
Z.zooTick(10); system.__flush();
ok(Z.zooPendingCount() === pendBefore - 1, `zooTick streams 1 tile at a time (${Z.zooPendingCount()} left)`);
Z.zooTick(20); system.__flush();
ok(Z.zooPendingCount() === pendBefore - 2, `next zooTick streams the next tile (${Z.zooPendingCount()} left)`);

// 3. Forced chunk-load failure captures exact JSON diagnostics & rolls player back to Overworld
Z.zooLeave(pl);
ok(pl.dimension === over, "left zoo back to overworld");
const realGetBlock = zoo.getBlock.bind(zoo);
zoo.getBlock = () => undefined; // simulate unloaded custom void chunks
zoo.runCommand = (c) => {
  cmds.push(c);
  if (c.startsWith("tickingarea add")) throw new Error("Too many ticking areas");
  return { successCount: 1 };
};
D.diagReset();
pl.msgs.length = 0;
Z.zooEnter(pl, "hall", true);
system.__flush();
const failDiag = D.getLastDiag();
ok(failDiag.ok === false && failDiag.stage === "tile-load", `failure records stage=tile-load (${failDiag.stage})`);
ok(failDiag.tile.corners.every((v) => v === 0) && failDiag.tile.taErr.includes("Too many"), "failure records corners=[0,0,0,0] and tickingarea error");
ok(pl.dimension === over, "failed build rolls player safely back to overworld");
ok(pl.msgs.some((m) => m.includes("Diagnostics")), "failure chat message points to Menu > Zoo > Diagnostics");

// 4. Diagnostics viewer: Copy JSON modal + chunked chat dump
globalThis.__shown = [];
globalThis.__modals = [];
globalThis.__answers = [() => ({ selection: 5 })]; // tap Copy JSON (PC Only)
globalThis.__modalAnswers = [() => ({ canceled: true })];
D.showZooDiagnostics(pl, () => {}, () => {});
await Promise.resolve();
await Promise.resolve();
system.__flush();
ok(globalThis.__modals[0]?.controls?.some((c) => c[0] === "text" && String(c[3]?.defaultValue ?? "").includes('"stage":"tile-load"')), "Copy JSON opens selectable textField with full JSON");

pl.msgs.length = 0;
globalThis.__answers = [() => ({ selection: 4 })]; // tap Send JSON to Chat
D.showZooDiagnostics(pl, () => {}, () => {});
await Promise.resolve();
system.__flush();
ok(pl.msgs.some((m) => m.startsWith("§7[ZOO 1/")), "Send JSON to Chat outputs numbered copyable lines");

// 5. Probe (success case) and cancelZooBuild
zoo.getBlock = realGetBlock;
zoo.runCommand = (c) => {
  cmds.push(c);
  if (c.includes("tickingarea list")) return { successCount: 1, statusMessage: "none" };
  return { successCount: 1 };
};
let probeDone = false;
Z.runZooProbe(pl, () => { probeDone = true; });
system.__flush();
ok(probeDone && D.getLastDiag().ok === true && D.getLastDiag().stage === "probe-done", "5s zoo probe succeeds and saves probe-done diagnostics");

Z.cancelZooBuild(pl);
ok(Z.isZooBuilding() === false && D.getLastDiag().reason === "cancelled by user", "cancelZooBuild resets build state cleanly");

console.log(fails ? `\n${fails} FAILED` : "\nall passed");
process.exit(fails ? 1 : 0);
