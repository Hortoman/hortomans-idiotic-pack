// The Tower of Babel, 2.13.0: found by its crown in any rotation, pit dug layer by layer (only cells that are air in the finished tower are ever written), resume, houses, menu placement. Mock only.
import { world, system } from "@minecraft/server";
import * as B from "./scripts/babel.js";
import { PIT, PIT_Y0 } from "./scripts/babel_pit.js";

let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const H = PIT.length, idx = (x, y, z) => ((x + 96) * H + (y - PIT_Y0)) * 192 + (z + 96);
const inv = (x, z, r) => (r === 1 ? [z, -1 - x] : r === 2 ? [-1 - x, -1 - z] : r === 3 ? [-1 - z, x] : [x, z]);
const inPit = new Uint8Array(192 * H * 192);
for (let l = 0; l < H; l++) for (const [x1, z1, x2, z2] of B.rectsOf(PIT_Y0 + l)) for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) inPit[idx(x, PIT_Y0 + l, z)] = 1;

function mk(centre, rot, groundY) {
  const cells = new Uint8Array(192 * H * 192);      // 0 = untouched, 1 = air written, 2 = surface written
  const log = { cmds: [], outside: 0, big: 0, bad: 0 };
  const special = (x, y, z) => {
    if (y === 317) { if (x >= centre.x - 2 && x <= centre.x + 1 && z >= centre.z - 2 && z <= centre.z + 1) return "minecraft:gold_block"; return null; }
    if (y === 68) for (const cx of [-2, 1]) { const [a, b] = B.rotate(cx, -96, rot); if (x === centre.x + a && z === centre.z + b) return "minecraft:sea_lantern"; }
    return null;
  };
  const gy = (x, z) => groundY(x - centre.x, z - centre.z);
  const typeAt = (x, y, z) => special(x, y, z) ?? (y <= gy(x, z) ? (y === gy(x, z) ? "minecraft:sand" : "minecraft:stone") : "minecraft:air");
  const dim = { id: "minecraft:overworld",
    getBlock({ x, y, z }) { return { typeId: typeAt(x, y, z), y }; },
    getTopmostBlock({ x, z }) { const crown = special(x, 317, z); const y = crown ? 317 : gy(x, z); return { typeId: typeAt(x, y, z), y }; },
    spawnEntity() {},
    runCommand(c) {
      log.cmds.push(c);
      const m = c.match(/^fill (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (\S+)/);
      if (!m) return;
      const [x0, y0, z0, x1, y1, z1] = m.slice(1, 7).map(Number), id = m[7];
      if ((x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 32768 || x1 < x0 || y1 < y0 || z1 < z0) log.big++;
      if (id !== "air" && id !== "sand") log.bad++;
      for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) {
        const [cx, cz] = inv(x - centre.x, z - centre.z, rot);
        for (let y = y0; y <= y1; y++) { if (cx < -96 || cx > 95 || cz < -96 || cz > 95 || !inPit[idx(cx, y, cz)]) log.outside++; else cells[idx(cx, y, cz)] = id === "air" ? 1 : 2; }
      }
    } };
  return { dim, cells, log };
}
const player = (dim, x, z) => ({ id: "p1", dimension: dim, location: { x, y: 80, z }, msgs: [], fx: [], sendMessage(m) { this.msgs.push(m); }, addEffect(n) { this.fx.push(n); }, playSound() {}, onScreenDisplay: { setTitle() {}, setActionBar() {} } });
const setup = (dim, p) => { globalThis.__dim = dim; globalThis.__players = [p]; world.setDynamicProperty("qol:babelSites", undefined); B.babelReset(); };
const run = (limit = 20000) => { let n = 0; while (B.digging() && n < limit) { B.digTick(n); n++; } return n; };
const left = (cells, upTo) => { let k = 0; for (let x = -96; x < 96; x++) for (let z = -96; z < 96; z++) for (let y = PIT_Y0; y <= upTo; y++) if (inPit[idx(x, y, z)] && cells[idx(x, y, z)] !== 1) k++; return k; };

const hill = (x, z) => 68 + (x > 60 && z > 20 ? 9 : 0);
for (let rot = 0; rot < 4; rot++) {
  const c = { x: 1008, z: -512 }, w = mk(c, rot, hill), p = player(w.dim, c.x + 100, c.z);
  setup(w.dim, p);
  let found; for (let k = 0; k < 20 && !found; k++) found = B.findTower(w.dim, p.location.x, p.location.z);   // 24 chunks a second
  ok(found && found.x === c.x && found.z === c.z && found.rot === rot, `rotation ${rot}: the tower is found by its crown, centre and turn right (${JSON.stringify(found)})`);
  B.babelReset(); for (let k = 0; k < 20 && !B.digging(); k++) B.scanTick();
  ok(!!B.digging(), `rotation ${rot}: the dig starts by itself`);
  const ticks = run();
  const top = B.babelSites()[0];
  ok(top.st === "done" && top.rim === 64, `rotation ${rot}: the dig finishes (${ticks} ticks, about ${Math.round(ticks / 20)} s)`);
  ok(w.log.outside === 0, `rotation ${rot}: nothing outside the finished tower's air is ever written (${w.log.outside})`);
  ok(w.log.big === 0 && w.log.bad === 0, `rotation ${rot}: every fill is within the game's 32768 limit and uses air or the surface block`);
  ok(left(w.cells, hill(96, 96)) === 0, `rotation ${rot}: every pit cell up to the highest ground ends as air (${left(w.cells, hill(96, 96))} left)`);
}
{ // layer by layer, top first, and the old surface is laid one layer lower
  const c = { x: 0, z: 0 }, w = mk(c, 0, () => 68), p = player(w.dim, 100, 0); setup(w.dim, p); for (let k = 0; k < 20 && !B.digging(); k++) B.scanTick();
  for (let t = 0; t < 120; t++) B.digTick(t);
  for (let t = 120; t < 320; t++) B.digTick(t);
  const ys = w.log.cmds.filter((s) => s.startsWith("fill")).map((s) => Number(s.split(" ")[2]));
  ok(ys.length && Math.max(...ys) <= 74 && ys[0] >= 68, "digging starts just above the ground, not at the tower's crown");
  ok(ys.every((y, i) => i === 0 || y <= ys[i - 1] + 1), "it only ever moves down a layer at a time");
  ok(w.log.cmds.some((s) => s.endsWith("sand")), "the surface block is carried down");
  ok(p.fx.includes("slow_falling") && p.fx.includes("resistance"), "a player near the pit is protected");
  // walk away and come back: the dig resumes where it stopped
  const at = B.babelSites()[0].lv; p.location.x = 5000; B.scanTick(); ok(!B.digging(), "walking away pauses the dig");
  p.location.x = 100; B.scanTick(); ok(!!B.digging(), "coming back resumes it");
  run(); ok(B.babelSites()[0].st === "done" && at < 74, "and it finishes from the saved layer");
  // houses
  const list = B.houseList(B.babelSites()[0]);
  ok(list.length > 30, `a village of ${list.length} houses`);
  ok(list.every((q) => Math.max(q.x1, -q.x2 - 1, q.z1, -q.z2 - 1) >= 98), "all outside the pit");
  ok(list.every((q, i) => list.every((r, j) => i >= j || q.x2 < r.x1 || r.x2 < q.x1 || q.z2 < r.z1 || r.z2 < q.z1)), "no two overlap");
  ok(!list.some((q) => q.z2 < 0 && q.x1 < 16 && q.x2 > -16), "the north gate stays open");
  w.log.cmds.length = 0; for (let k = 0; k < 60; k++) B.housesTick();
  ok(B.babelSites()[0].h === "1".repeat(list.length), "every house gets built, two at a time");
  ok(w.log.cmds.filter((s) => /ladder \["facing_direction"=3\]/.test(s)).length >= list.length, "each has a ladder inside, up to the roof hole");
  B.whereBabel(p); ok(/x 0, z 0/.test(p.msgs.at(-1)), "Where is Babel names it");
}
{ // placed from the menu
  const c = { x: 224, z: 0 }, w = mk(c, 0, () => 68), p = player(w.dim, 100, 3); setup(w.dim, p);
  const placed = []; world.structureManager = { place: (n, d, at) => placed.push([n, at.x, at.y, at.z]) };
  globalThis.__intervals = [];
  ok(B.placeTower(p) === true, "Build Babel here starts");
  ok(B.placeTower(p) === false, "a second press while it is still loading starts nothing");
  for (const [f] of [...globalThis.__intervals]) f();
  ok(placed.length === 9 && placed.every((q) => q[2] === -64) && placed[0][1] === c.x - 32 && placed[0][3] === c.z - 32, "nine pieces, centre piece 120 blocks east");
  ok(!!B.digging(), "and the dig follows");
}
{ // 2.16.0: water. Natural water in the pit wall is sealed; designed water is left; easing the ground never steps more than one block
  let y; for (let k = 0; k < H && y === undefined; k++) if (B.rectsOf(PIT_Y0 + k).length) y = PIT_Y0 + k + 20;
  const wetSet = [], fake = { getBlock: () => ({ typeId: "minecraft:water" }), runCommand: (c) => wetSet.push(c) };
  const d = { s: { x: 0, z: 0, rot: 0 } }, sealed = B.sealLayer(fake, d, y);
  const design = new Set(); for (const [x1, z1, x2, z2] of B.waterOf(y)) for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) design.add(x + "," + z);
  ok(sealed > 0 && wetSet.every((c) => { const [, x, yy, z, id] = c.split(" "); return id === "sandstone" && +yy === y && !inPit[idx(+x, y, +z)] && !design.has(x + "," + z); }), `water in the wall of layer ${y} is sealed (${sealed}), the pit cells and built water are not touched`);
  const all = []; for (let k = 0; k < H; k++) all.push(...B.waterOf(PIT_Y0 + k)); ok(all.length > 0, "the design's own water is listed");
  const { graded, column } = await import("./scripts/blend.js"), pad = { x1: 0, x2: 4, z1: 0, z2: 4, g: 70 };
  ok([80, 60].every((h) => { let prev = 70; for (let x = 5; x <= 8; x++) { const v = graded([pad], x, 2, h); if (Math.abs(v - prev) > 1) return false; prev = v; } return graded([pad], 20, 2, h) === h; }), "the ground steps down to a house one block at a time, and is untouched further out");
  ok(column(60, 63, "sand", "sandstone").join(" ") === "60,62,sandstone 63,63,sand" && column(66, 63, "sand", "sandstone").join(" ") === "63,63,sand 64,66,air", "filled with what is there, cut with the surface laid back");
}
{ // T13: only the edge of the tower is loaded at first
  const c = { x: 1008, z: -512 }, w = mk(c, 1, () => 68), p = player(w.dim, c.x + 110, c.z); setup(w.dim, p);
  let probed = false, full = false; const get = w.dim.getBlock.bind(w.dim), topm = w.dim.getTopmostBlock.bind(w.dim), run0 = w.dim.runCommand.bind(w.dim);
  const loadedAt = (x, z) => full || Math.hypot(x - p.location.x, z - p.location.z) < 72 || (probed && Math.abs(x - c.x) < 64 && Math.abs(z - c.z) < 64);
  w.dim.getBlock = (q) => (loadedAt(q.x, q.z) ? get(q) : undefined);
  w.dim.getTopmostBlock = (q) => (!loadedAt(q.x, q.z) ? undefined : Math.abs(q.x - c.x) < 48 && Math.abs(q.z - c.z) < 48 && !(Math.abs(q.x - c.x) <= 2 && Math.abs(q.z - c.z) <= 2) ? { typeId: "minecraft:sandstone", y: 200 } : topm(q));
  w.dim.runCommand = (s) => { if (/tickingarea add .* qolbabelp/.test(s)) probed = true; if (/tickingarea add .* qolbabel0/.test(s)) full = true; return run0(s); };
  for (let k = 0; k < 40 && !B.digging(); k++) B.scanTick();
  ok(probed && full && B.digging()?.s.x === c.x && B.digging().s.z === c.z && B.digging().s.rot === 1, "seen from 110 blocks by its height: loads the middle, then the rim, then digs");
}
{ // T13: walk away half way, come back: no layer is left floating
  const c = { x: 1008, z: -512 }, w = mk(c, 0, () => 68), p = player(w.dim, c.x + 100, c.z); setup(w.dim, p);
  B.startDig({ ...c, rot: 0 }); let n = 0; while (B.babelSites()[0].lv === undefined || B.babelSites()[0].lv > 40) B.digTick(n++);
  const from = B.babelSites()[0].from; p.location.x += 9000; B.scanTick(); ok(!B.digging(), "walking away stops the dig");
  p.location.x -= 9000; B.scanTick(); ok(!!B.digging(), "coming back resumes it"); run();
  ok(B.babelSites()[0].st === "done" && left(w.cells, 68) === 0, `and every pit cell ends as air (${left(w.cells, 68)} left, started at ${from})`);
}
// T13, 2026-12-30: ground that is not there. The game may return a block that throws when it is read.
const holes = (w, bad) => { const get = w.dim.getBlock.bind(w.dim), topm = w.dim.getTopmostBlock.bind(w.dim), thrower = { get typeId() { throw new Error("LocationInUnloadedChunkError"); }, get y() { return 0; } };
  w.dim.getBlock = (q) => (bad(q.x, q.z) ? thrower : get(q)); w.dim.getTopmostBlock = (q) => (bad(q.x, q.z) ? thrower : topm(q)); };
{ // one chunk that is no corner of a piece comes in late
  const c = { x: 0, z: 0 }, w = mk(c, 0, () => 68), p = player(w.dim, 100, 0); setup(w.dim, p); let late = true;
  holes(w, (x, z) => late && x >= -80 && x < -64 && z >= -80 && z < -64);
  B.startDig({ ...c, rot: 0 }); let n = 0; for (; n < 300; n++) B.digTick(n);
  ok(!B.digging().ready && w.log.cmds.filter((s) => s.startsWith("fill")).length === 0, "a chunk that is not there yet: the dig waits");
  ok(w.log.cmds.filter((s) => /tickingarea add .* qolbabel0/.test(s)).length > 1, "and asks the game for the ground again");
  late = false; run(); ok(B.babelSites()[0].st === "done" && left(w.cells, 68) === 0, "it comes in: the whole pit is dug");
}
{ // the ground goes away in the middle of the dig, and comes back
  const c = { x: 0, z: 0 }, w = mk(c, 0, () => 68), p = player(w.dim, 100, 0); setup(w.dim, p); let gone = false; holes(w, (x) => gone && x < -64);
  B.startDig({ ...c, rot: 0 }); let n = 0; while (!(B.babelSites()[0].lv < 40)) B.digTick(n++);
  const lv = B.digging().s.lv; gone = true; for (let k = 0; k < 400; k++) B.digTick(n++);
  ok(B.digging()?.s.lv === lv, "ground lost half way: no layer is skipped"); gone = false; run(); ok(left(w.cells, 68) === 0, "and the rest is dug when it is back");
}
{ // the game refuses the ticking areas: the player is told why
  const c = { x: 0, z: 0 }, w = mk(c, 0, () => 68), p = player(w.dim, 100, 0); setup(w.dim, p); holes(w, (x) => x < 0);
  const run0 = w.dim.runCommand.bind(w.dim); w.dim.runCommand = (s) => { if (s.startsWith("tickingarea add")) throw new Error("The maximum number of ticking areas has been reached"); return run0(s); };
  B.startDig({ ...c, rot: 0 }); for (let n = 0; n < 1500; n++) B.digTick(n);
  ok(p.msgs.filter((m) => /do not load.*maximum number of ticking areas/.test(m)).length === 1, "refused ticking areas: he reads why, once a minute");
}
{ // what world generation really leaves (official server 1.26.71): the middle piece alone, no gate lamps
  const c = { x: -352, z: 688 }, w = mk(c, 0, hill), p = player(w.dim, c.x + 60, c.z); setup(w.dim, p);
  const get = w.dim.getBlock.bind(w.dim); let whole = false; const placed = [];
  w.dim.getBlock = (q) => { const b = get(q); return !whole && b.typeId === "minecraft:sea_lantern" ? { typeId: "minecraft:stone", y: q.y } : b; };
  const run0 = w.dim.runCommand.bind(w.dim), cleared = []; w.dim.runCommand = (s) => { const m = s.match(/^fill (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) air$/); if (m && +m[5] - +m[2] === 7) { cleared.push(m.slice(1).map(Number)); return; } return run0(s); };
  world.structureManager = { place: (n, d, at) => { placed.push([n, at.x, at.z]); whole = true; } };
  for (let k = 0; k < 20 && !B.digging(); k++) B.scanTick();
  ok(placed.length === 9 && placed[0][1] === c.x - 32 && placed[0][2] === c.z - 32 && !!B.digging(), "only the middle was generated: the whole tower is placed over it and the dig starts");
  ok(cleared.length === 48 && cleared.every((q) => q[0] === c.x - 32 && q[3] === c.x + 31 && (q[3] - q[0] + 1) * (q[4] - q[1] + 1) * (q[5] - q[2] + 1) <= 32768) && cleared[0][1] === -64 && cleared[47][4] === 319, "the old middle is taken away first, within the fill limit");
  run(); ok(B.babelSites()[0].st === "done" && left(w.cells, 77) === 0 && w.log.outside === 0, "and the pit is dug to the bottom");
}
{ // a tower an older version called finished without digging it
  const c = { x: 0, z: 0 }, w = mk(c, 0, () => 68), p = player(w.dim, 60, 0); setup(w.dim, p);
  world.setDynamicProperty("qol:babelSites", JSON.stringify([{ ...c, rot: 0, st: "done", rim: 64 }]));
  B.scanTick(); ok(!!B.digging(), "an old undug tower starts digging when he comes near"); run(); ok(left(w.cells, 68) === 0, "and is dug");
}
const lay = JSON.parse((await import("node:fs")).readFileSync(`${process.env.QOL_BP}/worldgen/structures/babel.json`, "utf8"));
ok(lay["minecraft:jigsaw"].liquid_settings === "ignore_waterlogging", "the tower's slabs and stairs no longer soak up underground water");
console.log(fails ? `${fails} FAILED` : "ALL PASSED"); process.exit(fails ? 1 : 0);
