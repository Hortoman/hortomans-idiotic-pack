// The map of a dungeon: it shows what is there, only what was walked, and lets go when the place is no longer what its plan says. Only mock-tested.
import { readFileSync } from "node:fs";
import { inflateSync } from "node:zlib";
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const A = await import("./scripts/anthill.js"), NP = await import("./scripts/nest_plan.js"), D = await import("./scripts/dungeon.js"), DR = await import("./scripts/dungeon_draw.js"), DM = await import("./scripts/dungeon_map.js");
const HUD = await import("./scripts/hud.js"), CFG = await import("./scripts/config.js"), N = await import("./scripts/nests.js"), T = await import("./scripts/dungeon_tiles.js"), { SONAR } = await import("./scripts/map_atlas.js"), CL = await import("./scripts/cave_legend.js");
const run = (g) => { for (;;) { const r = g.next(); if (r.done) return r.value; } };
const recordOf = (x, y, z, p) => JSON.parse(JSON.stringify({ x, y, z, dim: "minecraft:overworld", box: p.box, spiral: p.spiral, rooms: p.rooms, mouths: p.mouths, queenY: p.queenY }));

// ---- any plan: what the drawing says must be so
const FLOORS = new Set(Object.values(T.FLOOR).concat(SONAR.open_level));
function judge(d) {
  const bad = { notWalkable: 0, unseen: 0, arrows: 0, alone: 0, ways: 0 }, all = () => true;
  // every slope: from its near end a known step leads to a patch of the storey the arrow names, higher or lower as it says
  for (const s of d.slopes) { const to = d.patches[s.to]; if (to.storey !== s.into || s.up !== (s.into < s.storey) || !d.joins[s.from].includes(s.to)) bad.arrows++; }
  const ways = D.waysOut(d, all);
  for (let i = 0; i < d.patches.length; i++) { if (!(ways.steps[i] < Infinity)) { bad.alone++; continue; } let at = i, n = 0; while (ways.next[at] >= 0 && n++ < 9999) { if (!d.joins[at].includes(ways.next[at])) bad.ways++; at = ways.next[at]; } if (!d.patches[at].mouth) bad.ways++; }
  // half of the patches walked: a floor tile is a floor of a walked patch; nothing shows of the rest but one tile of its opening
  const half = (i) => (i * 7919) % 13 < 6;
  for (let storey = 0; storey < d.storeys; storey++) {
    const pic = DR.paintStorey(d, storey, { seen: half }), signed = new Set(); for (const s of pic.signs) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) signed.add((s.r + a) + "," + (s.c + b));
    if (pic.signs.some((s) => !half(s.patch))) bad.unseen++;
    pic.rows.forEach((row, r) => row.forEach((t, c) => {
      const near = d.columns.get(D.columnKey(c + pic.x0, r + pic.z0)) ?? [], mine = []; for (let i = 0; i < near.length; i += 2) mine.push(near[i + 1]);
      if (signed.has(r + "," + c)) return;
      if (FLOORS.has(t[1]) && !mine.some((p) => d.patches[p].storey === storey)) bad.notWalkable++;
      if (FLOORS.has(t[1]) && !mine.some((p) => half(p))) bad.unseen++;
      if (t[1] === SONAR.open_step && !mine.some((p) => half(p) && pic.steps.has(p))) bad.unseen++;
    }));
  }
  return bad;
}
const none = (b) => Object.values(b).every((v) => v === 0);

// ---- the anthill, over many seeds
{ let nests = 0, wrong = [], roofless = 0, cells = 0; const storeys = new Set();
  for (let i = 0; i < 60; i++) {
    const x = i * 337 - 9000, z = i * -211 + 5000, y = 60 + i % 25, p = A.planNest(x, y, z, -64, A.seedAt(x, z), (a, b) => y + ((a * 3 + b * 5) >> 4) % 4), rec = recordOf(x, y, z, p), plan = run(NP.nestDungeon(rec)); if (!plan) continue;
    nests++; const d = run(D.indexDungeon(plan)); storeys.add(d.storeys); const b = judge(d); if (!none(b)) wrong.push([i, JSON.stringify(b)]);
    for (const q of d.patches) for (let k = 0; k < q.cells.length; k += 3) { cells++; const [a, f, c] = q.cells.slice(k, k + 3); if (!p.air.has(`${a},${f},${c}`) || !p.air.has(`${a},${f + 1},${c}`) || (p.air.has(`${a},${f - 1},${c}`) && !p.decor.has(`${a},${f - 1},${c}`))) roofless++; }
  }
  ok(nests === 60, `every nest on uneven ground gets its plan back from its record (${nests}/60)`);
  ok(!wrong.length, `walkable, walked and true arrows in all of them (${wrong.slice(0, 2)}; storeys ${[...storeys].sort((a, b) => a - b)})`);
  ok(roofless === 0, `${cells} cells of the maps: room for a body and ground under it in the nest that was dug (${roofless} not)`);
  const p = A.planNest(5, 64, 5, -64, A.seedAt(5, 5)), rec = recordOf(5, 64, 5, p); rec.rooms[2].x++;
  ok(run(NP.nestDungeon(rec)) === null && run(NP.nestDungeon({ ...rec, rooms: undefined, mouths: undefined })) === null, "a record of another make, or a poor one, gives no plan"); }

// ---- a made-up place of three storeys with ladders of air, a gate and storeys that lie on each other
function tower() {
  const patches = [], put = (kind, storey, y, x0, z0, x1, z1, extra) => { const cells = []; for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) cells.push(x, typeof y === "function" ? y(x) : y, z); patches.push({ kind, storey, high: 4, cells, ...extra }); return patches.length - 1; };
  const door = put("road", 0, 60, 0, 0, 2, 3, { mouth: true }), hall = put("room", 0, 60, 0, 4, 8, 12, { sign: "leaf" }), ramp = put("road", 0, (x) => 60 - (x - 8), 9, 6, 12, 8), low = put("road", 1, (x) => 60 - (x - 8), 13, 6, 18, 8), store = put("room", 1, 50, 19, 3, 27, 11, { sign: "chest" });
  const foot = put("room", 2, 40, 0, 2, 27, 12, { sign: "crown" }), out = put("road", 2, 40, 28, 5, 30, 7, { mouth: true });
  const state = { shut: [], air: { a: 0, b: -1 } };
  return { plan: { id: "test:tower", title: "Tower", storeys: 3, patches, mouths: [[1, 60, 0], [30, 40, 6]], shafts: [{ id: "a", x: 4, z: 11, a: hall, b: foot }, { id: "b", x: 25, z: 9, a: store, b: foot }], live: () => state }, state, p: { door, hall, ramp, low, store, foot, out } };
}
{ const { plan, state, p } = tower(), d = run(D.indexDungeon(plan)), b = judge(d);
  ok(none(b), `the tower: walkable, walked, true arrows (${JSON.stringify(b)})`);
  const all = () => true, known = (i) => i !== p.out;
  ok(D.waysOut(d, known, [], state.air).steps[p.foot] === Infinity, "at the foot, with one draught down and one at rest, no way out is claimed");
  state.air = { a: 1, b: -1 }; let w = D.waysOut(d, known, [], state.air);
  ok(w.next[p.foot] === p.hall, "the draught turns: now it carries you up"); ok(D.waysOut(d, known, [p.door], state.air).steps[p.foot] === Infinity, "with the gate shut there is none again");
  ok(D.waysOut(d, all, [], state.air).next[p.foot] === p.out, "and the gate below, once found, is nearer");
  const signs = (storey, live) => DR.signsOf(d, storey, all, null, live).map((s) => s.sign).sort().join(" ");
  ok(signs(2, state) === "air_down air_up crown out", `the signs of the lowest storey: ${signs(2, state)}`);
  ok(signs(2, { shut: [p.foot], air: {} }) === "air_dead air_dead out shut", "at rest and shut they change shape, not only colour");
  ok(D.patchAt(d, 4.5, 60, 8.5) === p.hall && D.patchAt(d, 4.5, 40, 8.5) === p.foot && D.patchAt(d, 4.5, 52, 8.5) === -1, "one column, two storeys: the height tells them apart");
  ok(DR.paintSheet(d, { seen: all }, 81, 61, 0).rows.every((r) => r.length === 81), "the sheet keeps the size of the full map"); }

// ---- a player in a nest that was really dug (in the mock)
const w = new World(); globalThis.__dim = w; N.initNests(); DM.initDungeons();
let dug; A.digNest(w, { x: 37, y: 64, z: -21 }, (r) => { dug = r; });
const rec = A.nestRecords()[0], d = run(D.indexDungeon(run(NP.nestDungeon(rec))));
const cells = new Map(); d.patches.forEach((q, i) => { for (let k = 0; k < q.cells.length; k += 3) cells.set(q.cells.slice(k, k + 3).join(), i); });
const beside = (k) => { const [x, y, z] = k.split(",").map(Number), o = []; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const h of [0, 1, -1]) if (cells.has(`${x + a},${y + h},${z + b}`)) o.push(`${x + a},${y + h},${z + b}`); return o; };
const route = (from, to) => { const prev = new Map([[from, null]]), q = [from]; for (const k of q) { if (to(k)) { const r = []; for (let c = k; c; c = prev.get(c)) r.push(c); return r.reverse(); } for (const n of beside(k)) if (!prev.has(n)) { prev.set(n, k); q.push(n); } } return []; };
function guest(id, cfg = {}) {
  const p = mkPlayer(id, w, 0, 0); p.sent = []; p.yaw = 180; p.getRotation = () => ({ x: 0, y: p.yaw }); p.isSneaking = false; p.getSpawnPoint = () => undefined; p.getEntitiesFromViewDirection = () => [];
  p.onScreenDisplay = { setTitle: (t, o) => p.sent.push({ t, s: o?.subtitle ?? "" }), setActionBar() {} }; Object.assign(CFG.getCfg(p), { mobHp: 0, minimap: true, ...cfg }); p.location = { x: 37.5, y: 64, z: -34.5 }; p.modes = []; return p;
}
const label = (p) => p.sent.at(-1).s.match(/Storey \d+\/\d+|Cave View|Surface/)?.[0] ?? "Surface";
const tick = (p, n = 1) => { for (let i = 0; i < n; i++) { system.currentTick++; HUD.hudTick(p, system.currentTick, [p]); if (p.sent.length && p.modes.at(-1) !== label(p)) p.modes.push(label(p)); } };
const OUT = ["up_out", "down_out", "out"].map((k) => T.SIGNS[k][4]);
const step = (p, path, n = 3) => { for (const k of path) { const [x, y, z] = k.split(",").map(Number); p.location = { x: x + 0.5, y, z: z + 0.5 }; tick(p, n); if (/Way out[ :]/.test(p.sent.at(-1)?.s ?? "") && !/none known/.test(p.sent.at(-1).s)) { p.told = (p.told ?? 0) + 1; if (!OUT.some((t) => p.sent.at(-1).t.includes(t))) (p.mute ??= []).push(k); } } };
const start = [...cells.keys()].find((k) => d.patches[cells.get(k)].mouth), down = route(start, (k) => d.patches[cells.get(k)].name === "queen");
{ ok(dug === "done" && down.length > 60, `a nest of ${d.storeys} storeys, ${down.length} steps to the queen`);
  const p = guest("g1"); tick(p, 40); step(p, down); tick(p, 20);
  const want = ["Surface", ...Array.from({ length: d.storeys }, (_, i) => `Storey ${i + 1}/${d.storeys}`)];
  ok(p.modes.join() === want.join(), `from the grass to the queen: each picture once, in order, nothing in between (${p.modes})`);
  ok(/Way out ▲ §f\d+ steps/.test(p.sent.at(-1).s), "the line under the map says how far the known way out is");
  ok(world.getDynamicProperty("qol:dungeon_marks") === undefined, "an untouched nest shows no change");
  step(p, [...down].reverse(), 2); ok(p.told > 250 && !p.mute, `whenever the line names a way out, its sign is on the map (${p.told} steps, ${p.mute?.length ?? 0} without)`); const [x, y, z] = start.split(",").map(Number); for (let i = 1; i < 12; i++) { p.location = { x: x + 0.5, y: Math.min(64, y + i), z: z + 0.5 - i }; tick(p, 3); } tick(p, 40);
  ok(p.modes.at(-1) === "Surface" && p.modes.length === 2 * d.storeys + 1, `and back out: ${p.modes.slice(d.storeys + 1)}`);
  // up and down on one slope
  const edge = down.findIndex((k, i) => i && d.patches[cells.get(k)].storey !== d.patches[cells.get(down[i - 1])].storey), was = p.modes.length; step(p, down.slice(0, edge)); const inside = p.modes.length;
  for (let i = 0; i < 12; i++) step(p, [down[edge + i % 2 - 1]], 2);
  ok(p.modes.length === inside && inside > was, "dancing on a slope does not make the picture jump");
  // memory
  const mem = JSON.parse(p.props["qol:walked"]), id = NP.nestId(rec); ok(mem[id] && p.props["qol:walked"].length < 120, `what was walked is kept in ${p.props["qol:walked"].length} letters`);
  const q = guest("g1"); q.props = p.props; HUD.hudForget("g1"); step(q, down.slice(0, 12)); CFG.getCfg(q).giantMap = true; tick(q, 40); const back = q.sent.at(-1).t; ok(back.includes(T.FLOOR.crown), "back another day, the full map still knows the queen's room");
  const o = guest("g2"); step(o, down.slice(0, 12)); CFG.getCfg(o).giantMap = true; tick(o, 40); ok(!o.sent.at(-1).t.includes(T.FLOOR.crown) && o.sent.at(-1).t.split("\n").length === 61, "somebody else sees only what they walked themselves");
  const many = {}; for (let i = 0; i < 30; i++) many["nest:" + i] = [i, "1.1", "1"]; const r = guest("g3"); r.props["qol:walked"] = JSON.stringify(many); step(r, down.slice(0, 20)); tick(r, 60); const left = Object.keys(JSON.parse(r.props["qol:walked"])); ok(left.length === 12 && left.includes(id), `never more than twelve places (${left.length})`);
  const s = guest("g4"); s.props["qol:walked"] = JSON.stringify({ [id]: [1, "7.7", "_______________________"] }); step(s, down.slice(0, 12)); CFG.getCfg(s).giantMap = true; tick(s, 40); ok(!s.sent.at(-1).t.includes(T.FLOOR.crown), "what was walked in a place that has changed its plan is forgotten, not guessed"); }
{ const p = guest("c1", { mapView: 2 }); step(p, down.slice(0, 30)); tick(p, 20); ok(p.modes.every((m) => m === "Cave View") && !p.msgs.some((m) => /Dungeon map/.test(m)), "who chose the Cave View keeps it, and is told nothing of plans"); const q = guest("c2", { mapView: 1 }); step(q, down.slice(0, 30)); ok(!q.modes.some((m) => /Storey|Cave/.test(m)), "who chose the Surface keeps it");
  CFG.getCfg(p).mapView = 0; tick(p, 10); ok(/Storey/.test(p.modes.at(-1)), "back on Auto the plan comes at once, with what was walked meanwhile"); }

// ---- the place is changed
{ const beyond = (k) => { const [x, y, z] = k.split(",").map(Number); return [1, 2, 3].flatMap((n) => [[n, 0], [-n, 0], [0, n], [0, -n]]).map(([a, b]) => [x + a, y, z + b]).find(([a, b, c]) => !d.columns.get(D.columnKey(a, c)) && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([m, n]) => cells.has(`${a + m},${b},${c + n}`))); };
  const p = guest("w1"), first = down.findIndex((k) => d.patches[cells.get(k)].storey === 1), room = down.findIndex((k, i) => i >= first + 9 && beyond(k)), at = down[room], side = beyond(at); step(p, down.slice(0, room + 1)); tick(p, 20);
  const clean = p.sent.at(-1).t;
  const block = (l) => ({ x: l[0], y: l[1], z: l[2] }), brk = (l, t = "minecraft:stone") => { w.getBlock(block(l)).setType("minecraft:air"); globalThis.__fire("after", "playerBreakBlock", { dimension: w, block: { location: block(l), dimension: w }, brokenBlockPermutation: { type: { id: t } } }); }, set = (l, t) => { w.getBlock(block(l)).setType(t); globalThis.__fire("after", "playerPlaceBlock", { dimension: w, block: { location: block(l), dimension: w, typeId: t } }); };
  ok(!!side && !clean.includes(T.MARK.hole), "a whole wall beside the road"); brk(side); tick(p, 10); ok(p.sent.at(-1).t.includes(T.MARK.hole), "a wall broken through is shown broken"); set(side, "minecraft:dirt"); tick(p, 10); ok(p.sent.at(-1).t === clean, "filled in again it is a wall again");
  const front = down[room - 6].split(",").map(Number); set(front, "minecraft:torch"); tick(p, 10); ok(p.sent.at(-1).t === clean, "a torch changes nothing"); set(front, "minecraft:cobblestone"); tick(p, 10); ok(p.sent.at(-1).t.includes(T.MARK.block), "a block in the road is shown");
  const wall = [...cells.keys()].filter((k) => cells.get(k) === cells.get(front.join())); for (const k of wall) set(k.split(",").map(Number), "minecraft:cobblestone"); tick(p, 10); ok(/Way out: none known/.test(p.sent.at(-1).s), "a road walled up is no way out any more");
  for (const k of wall) brk(k.split(",").map(Number)); tick(p, 10); ok(/Way out ▲/.test(p.sent.at(-1).s) && p.sent.at(-1).t === clean, "cleared, it is one again");
  // by no hand: a piston, water, a command
  const q = guest("w2"); w.getBlock(block(front)).setType("minecraft:cobblestone"); step(q, down.slice(0, room + 1)); tick(q, 20); ok(q.sent.at(-1).t.includes(T.MARK.block), "what no event told is seen by the one who walks there"); w.getBlock(block(front)).setType("minecraft:air"); brk(front); tick(q, 45);
  ok(typeof world.getDynamicProperty("qol:dungeon_marks") === "string", "changes are kept with the world");
  // too much of it: the plan is given up
  const loose = [...cells.keys()].filter((k) => d.patches[cells.get(k)].storey <= 1).slice(0, 70); for (const k of loose) set(k.split(",").map(Number), "minecraft:cobblestone"); tick(q, 40);
  ok(q.modes.at(-1) === "Cave View", `rebuilt beyond belief: the cave view is back (${q.modes.slice(-2)})`); ok(JSON.parse(world.getDynamicProperty("qol:dungeon_marks"))[NP.nestId(rec)] === 0, "and stays so for that place");
  for (const k of loose) brk(k.split(",").map(Number)); }
{ // a nest without a record, or of older make: today's cave view, nothing else
  const key = "qol:anthills", raw = world.getDynamicProperty(key);
  world.setDynamicProperty(key, "[]"); const p = guest("n1"); step(p, down.slice(0, 30)); tick(p, 20); ok(!!raw && !p.modes.some((m) => /Storey/.test(m)) && p.modes.includes("Cave View"), `no record, no map: ${p.modes}`);
  const old = JSON.parse(raw); old[0].rooms[1].y++; world.setDynamicProperty("qol:dungeon_marks", "{}"); world.setDynamicProperty(key, JSON.stringify(old)); const q = guest("n2"); step(q, down.slice(0, 30)); tick(q, 20); ok(!q.modes.some((m) => /Storey/.test(m)), "a record that does not fit: no map either"); world.setDynamicProperty(key, raw); }

// ---- the tiles: light is floor, dark is rock, and the legend knows every sign
{ const png = readFileSync(`${process.env.QOL_RP}/font/glyph_E3.png`); let i = 8, idat = [], w0 = 0, type = 0; while (i < png.length) { const n = png.readUInt32BE(i), t = png.toString("latin1", i + 4, i + 8); if (t === "IHDR") { w0 = png.readUInt32BE(i + 8); type = png[i + 17]; } if (t === "IDAT") idat.push(png.subarray(i + 8, i + 8 + n)); i += 12 + n; }
  const raw = inflateSync(Buffer.concat(idat)), bpp = type === 6 ? 4 : 3, line = w0 * bpp, px = Buffer.alloc(line * w0);
  for (let y = 0; y < w0; y++) { const f = raw[y * (line + 1)]; for (let x = 0; x < line; x++) { const a = x >= bpp ? px[y * line + x - bpp] : 0, b = y ? px[(y - 1) * line + x] : 0, c = x >= bpp && y ? px[(y - 1) * line + x - bpp] : 0, q = a + b - c, pa = Math.abs(q - a), pb = Math.abs(q - b), pc = Math.abs(q - c); px[y * line + x] = raw[y * (line + 1) + 1 + x] + [0, a, b, (a + b) >> 1, pa <= pb && pa <= pc ? a : pb <= pc ? b : c][f]; } }
  const light = (ch) => { const k = ch.codePointAt(0) & 255; let s = 0; for (let y = 0; y < 16; y++) for (let x = 0; x < 10; x++) { const o = ((k >> 4) * 16 + y) * line + ((k & 15) * 16 + x) * bpp; s += (px[o] * 2 + px[o + 1] * 5 + px[o + 2]) / 8 / 160; } return s; };
  ok(w0 === 256 && Object.values(T.FLOOR).every((t) => light(t) > 130), `every floor is light (${Object.values(T.FLOOR).map((t) => Math.round(light(t)))}; the rock's pale line is about 80)`);
  const plain = CL.dungeonText(); ok(["up", "down", "up_out", "down_out", "out", "crown", "egg", "leaf", "chest", "bone"].every((k) => plain.includes(T.SMALL[k])) && !["air_up", "shut", "drop", "meat"].some((k) => plain.includes(T.SMALL[k])), "the legend explains what an anthill has and nothing it has not");
  DM.registerDungeons(() => [], ["air", "shut", "drop", "meat"]); const legend = CL.dungeonText(); ok(Object.values(T.SMALL).every((t) => legend.includes(t)) && Object.values(T.FLOOR).slice(1).every((t) => legend.includes(t)) && [T.MARK.fog, T.MARK.hole, T.MARK.block].every((t) => legend.includes(t)), "a dungeon that has more brings its signs along"); }
