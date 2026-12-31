// Today's anthill, more alive: crumbs that name the rooms, one larder, a worker that walks the meat to a larva. Old nests stay as they are.
import { world, system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const A = await import("./scripts/anthill.js"), ANTS = await import("./scripts/ants.js"), C = await import("./scripts/colony.js"), K = await import("./scripts/crumbs.js"), L = await import("./scripts/porter.js");
let fails = 0; const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };
const KEY = "qol:anthills", ents = (globalThis.__ents ||= []), dig = (x, z) => { const w = new World(); globalThis.__dim = w; ents.length = 0; w.isChunkLoaded = () => true; w.spawnParticle = () => {}; let said; A.digNest(w, { x, y: 64, z }, (r) => (said = r)); system.__flush(); return { w, said, rec: A.recordAt(w.id, x, 64, z) }; };
globalThis.__players = []; world.setDynamicProperty(KEY, undefined); ANTS.initAnts();
const beat = globalThis.__intervals.find(([, n]) => n === 4)[0], run = (n, each) => { for (let i = 0; i < n; i++) { system.currentTick += 4; beat(); if (each?.(i)) return i; } return n; };

// ---- crumbs, over many nests
let crumbs = 0, grows = 0, lines = 0, doors = 0, bad = 0, air = 0;
for (let s = 0; s < 12; s++) {
  const p = A.planNest(s * 331, 64, s * 577, -64, A.seedAt(s * 331, s * 577)), before = JSON.stringify([p.box, p.rooms, p.mouths, [...p.air].length, [...p.floor].length, [...p.decor].length]), c = K.crumbsOf(p); crumbs += c.size;
  if (JSON.stringify([p.box, p.rooms, p.mouths, [...p.air].length, [...p.floor].length, [...p.decor].length]) !== before) bad++;
  for (const k of c.keys()) { const [x, y, z] = k.split(",").map(Number); if (p.air.has(k) || p.floor.has(k)) bad++; if (!p.air.has(`${x},${y + 1},${z}`)) air++; }
  for (const r of p.rooms) { const type = K.CRUMB[r.type]; if (!type) continue; const line = p.roads.find((q) => q.kind === r.type && q.k === r.k).line, near = (l) => { let n = 0, of = 0; for (const [x, y, z] of l) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const f of [y, y - 1]) { const g = `${x + a},${f - 1},${z + b}`; if (!p.air.has(`${x + a},${f},${z + b}`) || p.air.has(g) || p.floor.has(g)) continue; of++; if (c.get(g) === "minecraft:" + type) n++; } return of ? n / of : null; };
    const third = Math.floor(line.length / 3), a = near(line.slice(0, third)), b = near(line.slice(third, 2 * third)), z = near(line.slice(-2)); lines++; if (a < b) grows++; if (z === null || z > 0.95) doors++; }
}
ok(!bad, "the plan is not touched, and no crumb lies in the air or in the floor of a room (the cells stand there)"); ok(!air, "every crumb is walked over"); ok(grows >= lines * 0.9, `they thicken towards their room: ${grows} of ${lines} tunnels`); ok(doors === lines, "at the door the whole floor has its colour"); console.log("crumbs in a nest:", Math.round(crumbs / 12));

// ---- a new nest
const { w, said, rec } = dig(1000, 2000), store = rec.rooms.find((r) => r.type === "store");
ok(said === "done" && rec.c === 1 && store, "a nest is dug, and its record says it has crumbs and a larder"); { const c = K.crumbsOf(A.planFrom(rec)); ok(c.size > 100 && [...c].every(([k, t]) => w.typeAt(...k.split(",").map(Number)) === t), `its ${c.size} crumbs are in its floor`); }
ok(ents.some((e) => e.typeId === "qol:worker_ant" && Math.hypot(e.location.x - store.x, e.location.z - store.z) < 3 && Math.abs(e.location.y - store.y) < 1), "a worker lives in the larder");
const at = { x: store.x + 0.5, y: store.y, z: store.z + 0.5 };
const item = (id, x = at.x, y = at.y, z = at.z) => { const e = w.spawnEntity("minecraft:item", { x, y, z }), st = { typeId: id }; e.getComponent = (n) => (n === "minecraft:item" ? { itemStack: st } : undefined); return e; };
const chest = () => { const got = []; const b = w.getBlock.bind(w); w.getBlock = (l) => { const o = b(l); if (o && store.chest && l.x === store.chest[0] && l.y === store.chest[1] && l.z === store.chest[2]) o.getComponent = () => ({ container: { emptySlotsCount: 27 - got.length, addItem: (s) => { got.push(s.typeId); } } }); return o; }; return got; };
const got = chest(), only = (keep) => { for (const e of [...ents]) if (!keep(e)) e.remove(); }, cellSum = () => { let n = 0; for (const [k, v] of w.m) if (k.endsWith("#p") && v.type?.id === "qol:larval_cell") n += v.states["qol:larvae"]; return n; };
only((e) => e.typeId === "qol:worker_ant" && Math.hypot(e.location.x - store.x, e.location.z - store.z) < 3 && Math.abs(e.location.y - store.y) < 1);
const worker = ents[0], shows = mkPlayer("p", w, store.x, store.z); shows.tags.add("qol_pheromone"); shows.props["qol:pher"] = Date.now() + 1e9; Math.random = () => 0.99;   // nothing grows or wriggles out by itself
globalThis.__players = [shows]; ok(L.larderAt(w.id, at)?.room.type === "store" && !L.larderAt("minecraft:nether", at) && !L.larderAt(w.id, { x: 0, y: 64, z: 0 }), "the larder is found from any place of its nest, and only there");
const meat = item("minecraft:beef"), iron = item("minecraft:iron_ingot"), larvae = cellSum(); C.allot(w, at, at);
ok(got.join() === "minecraft:iron_ingot" && !iron.isValid && meat.isValid, "the iron is in the chest, for the player; the meat waits");
let through = 0, jump = 0, was = { ...worker.location }, held = 0, steps = run(700, () => { const l = worker.location; if (!/air$/.test(w.typeAt(Math.floor(l.x), Math.floor(l.y + 0.01), Math.floor(l.z)))) through++; jump = Math.max(jump, Math.hypot(l.x - was.x, l.y - was.y, l.z - was.z)); was = { ...l }; if (meat.isValid && Math.hypot(meat.location.x - l.x, meat.location.z - l.z) < 0.01 && L.isPorter(worker.id)) held++; return !meat.isValid; });
console.log(`the walk: ${steps * 4 / 20} s, ${held} steps with the meat, longest step ${jump.toFixed(1)}, ${through} inside a block`);
ok(!meat.isValid && held > 20, "the worker walks it there, the meat on its back"); ok(jump < 3.5, "on foot: no leap"); system.__flush(); ok(cellSum() === larvae - 1 && ents.some((e) => e !== worker && /worker_ant|soldier_ant/.test(e.typeId)), "and a larva grows from it"); ok(!L.waiting().size && !L.isPorter(worker.id), "nothing is remembered afterwards");
// ---- disturbed on the way
{ const m = item("minecraft:beef"); worker.location = { ...at }; C.allot(w, at, at); run(30); ok(L.isPorter(worker.id), "on its way again"); shows.tags.delete("qol_pheromone"); shows.location = { ...worker.location }; run(2); ok(!L.isPorter(worker.id) && m.isValid, "somebody without pheromone comes close: it drops the meat and is an ant like the others"); const lies = { ...m.location }; run(40); ok(m.location.x === lies.x, "which stays where it fell"); shows.tags.add("qol_pheromone"); m.location = { ...at }; worker.location = { ...at }; run(3); ok(L.isPorter(worker.id), "at peace again: it is fetched after all");
  worker.isValid = false; run(3); ok(!L.isPorter(worker.id) && L.waiting().size === 1, "the porter dies: another may come"); m.isValid = false; run(2); ok(!L.waiting().size, "somebody took the meat: forgotten"); worker.isValid = true; }
{ const m = item("minecraft:beef"); C.allot(w, at, at); globalThis.__players = []; run(20); ok(m.isValid && !L.isPorter(worker.id), "nobody near: nothing runs"); system.currentTick += 6000; run(2); ok(!L.waiting().size, "and the piece is forgotten in time"); globalThis.__players = [shows]; m.remove(); }
{ const none = [...w.m].filter(([k, v]) => k.endsWith("#p") && v.type?.id === "qol:larval_cell"); for (const [k, v] of none) w.m.set(k, { ...v, states: { ...v.states, "qol:larvae": 0 }, getState(n) { return this.states[n]; } }); const m = item("minecraft:beef"); worker.location = { ...at }; C.allot(w, at, at); run(40); ok(m.isValid && !L.waiting().size, "no larva is hungry: the meat stays in the larder"); m.remove(); for (const [k, v] of none) w.m.set(k, v); }
{ const queen = w.spawnEntity("qol:ant_queen", { x: at.x + 5, y: at.y, z: at.z }), a = item("minecraft:beef"), b = item("minecraft:leather"); C.allot(w, at, at); ok(Math.abs(a.location.x - queen.location.x) < 0.1 && L.waiting().has(b.id), "the queen's half is hers as before"); queen.remove(); a.remove(); b.remove(); run(1); }
// ---- a nest from before
{ const list = JSON.parse(world.getDynamicProperty(KEY)); for (const r of list) delete r.c; world.setDynamicProperty(KEY, JSON.stringify(list)); ok(L.larderAt(w.id, at) === null, "an old nest has no larder"); ok(!!A.planFrom(list[0]), "its map is worked out as ever"); const n = cellSum(), m = item("minecraft:beef"), i = item("minecraft:iron_ingot"), had = got.length, cell = rec.rooms.find((r) => r.type === "larva"), home = { x: cell.x + 0.5, y: cell.y, z: cell.z + 0.5 }; m.location = { ...home }; i.location = { ...home };
  C.allot(w, home, home); ok(!m.isValid && i.isValid && got.length === had && !L.waiting().size, "there the meat is gone at once and the iron stays on the floor, as before"); system.__flush(); ok(cellSum() === n - 1, "and the larva grows"); }
console.log(fails ? `${fails} FAILED` : "all good"); process.exit(fails ? 1 : 0);
