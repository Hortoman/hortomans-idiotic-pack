// The map of the zoo takes a visitor to what they chose: where they come to stand is measured in the blocks the builder lays, then the journey itself, over land that is not loaded yet.
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const Z = await import("./scripts/zoo.js"), G = await import("./scripts/zoo_guide.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
function ground(ops) { const grid = new Map(); for (const o of ops) for (let a = o[0] >> 4; a <= o[3] >> 4; a++) for (let b = o[2] >> 4; b <= o[5] >> 4; b++) { const k = a + "," + b; (grid.get(k) ?? grid.set(k, []).get(k)).push(o); }
  return (x, y, z) => { x = Math.floor(x); y = Math.floor(y); z = Math.floor(z); const l = grid.get((x >> 4) + "," + (z >> 4)) ?? []; for (let i = l.length - 1; i >= 0; i--) { const o = l[i]; if (x >= o[0] && x <= o[3] && y >= o[1] && y <= o[4] && z >= o[2] && z <= o[5]) return o[6].split(" ")[0]; } return "air"; }; }
const I = await import("./scripts/zoo_isles.js"), E = await import("./scripts/zoo_isle.js"), MUSEUM = I.isle("museum"), NATURE = I.isle("zoo"), p = Z.plan(); G.usePlan(Z.planIn);
for (const isle of [NATURE, MUSEUM]) await one(isle);
async function one(isle) {
console.log(`---- ${isle.title}`);
const at = ground(isle.ops ? isle.ops() : Z.design(p));
const FREE = /^(air|light_block.*)$/, SOFT = /^(air|glass|water|light_block.*|short_grass|fern|large_fern|tall_grass|deadbush|dandelion|poppy|oxeye_daisy|.*mushroom|wall_sign|stone_button|deepslate_tile_wall|.*_slab|lantern|iron_chain|hanging_roots|seagrass|kelp)$/;
const sight = (a, b) => { const d = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z); for (let t = 0.3; t < d - 0.8; t += 0.1) { const k = t / d, n = at(a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * k, a.z + (b.z - a.z) * k); if (!SOFT.test(n)) return `${n} ${t.toFixed(1)} of ${d.toFixed(1)} blocks away`; } return ""; };
const angle = (a, b, c) => { const u = [b.x - a.x, b.z - a.z], v = [c.x - a.x, c.z - a.z]; return Math.acos((u[0] * v[0] + u[1] * v[1]) / Math.hypot(...u) / Math.hypot(...v)) * 180 / Math.PI; };
const eyeOf = (q) => ({ ...q, y: q.y + 1.62 }), goals = isle.plan ? G.houses().flatMap((h) => h.goals) : G.placesOf(isle);
const fault = (name, f) => { const l = goals.map((g) => [g.title, f(g)]).filter(([, e]) => e); ok(!l.length, `${name} (${goals.length} places)${l.length ? ": " + l.map((q) => q.join(": ")).join("; ") : ""}`); };
fault("firm ground under the feet, in all four corners of the visitor", (g) => [[-0.3, -0.3], [0.3, -0.3], [-0.3, 0.3], [0.3, 0.3]].map(([a, b]) => at(g.to.x + a, g.to.y - 1, g.to.z + b)).find((t) => FREE.test(t) || /water|lava|slab|stairs|leaves|cactus|magma|fire/.test(t)));
fault("nothing in the way of feet and head", (g) => [0, 1, 1.7].flatMap((h) => [[-0.3, -0.3], [0.3, 0.3], [-0.3, 0.3], [0.3, -0.3]].map(([a, b]) => at(g.to.x + a, g.to.y + h, g.to.z + b))).find((t) => !FREE.test(t)));
const rooms = isle.plan ? isle.plan().rooms : p.safari;
fault("outside every room", (g) => rooms.find((e) => g.to.x > e.x0 && g.to.x < e.x1 && g.to.z > e.z0 && g.to.z < e.z1 && Math.abs(g.to.y - e.y) < 6)?.title);
fault("what they came for is in sight", (g) => g.ids.length ? sight(eyeOf(g.to), g.look) : "");
// The visitor stands where the scene is best seen, the sign at the edge of the glass: a turn of the head away at most. The name stands on the screen on arrival anyway.
fault("and so is its sign", (g) => { const e = rooms.find((r) => r.title.split("\n")[0] === g.title && r.members.length); if (!e) return ""; const s = { x: e.sign.x + 0.5, y: e.sign.y + 0.5, z: e.sign.z + 0.5 }, a = angle(g.to, g.look, s); return sight(eyeOf(g.to), s) || (a > 85 ? `${Math.round(a)} degrees to the side` : ""); });
fault("whoever arrives reads its name", (g) => { const n = G.placeName(g.to.x, g.to.y, g.to.z, isle.dim); return n === ({ "Living Animals": "Safari", "To Its Door": n }[g.title] ?? g.title) ? "" : n; });
}
const goals = G.placesOf(NATURE), at = ground(Z.design(p)), FREE = /^(air|light_block.*)$/;

// ---- the journey. Time goes by in steps here, so that land can come late.
let now = 0, queue = []; system.runTimeout = (f, n = 1) => { queue.push([now + Math.max(1, n), f]); }; system.run = (f) => system.runTimeout(f, 1);
const pass = (n) => { for (const end = now + n; now < end;) { now++; const due = queue.filter(([t]) => t <= now); queue = queue.filter(([t]) => t > now); for (const [, f] of due) f(); } };
const w = new World(); w.id = "qol:zoo"; world.getDimension = () => w; w.base = (x, y, z) => { const t = at(x, y, z); return "minecraft:" + t; };
const areas = new Map(), LATE = 60; let most = 0; w.runCommand = (c) => { const [, , verb] = c.split(" "), q = c.split(" "); if (q[1] === "add") { if (areas.has(q[8])) throw new Error("that name is taken"); areas.set(q[8], { x0: +q[2], z0: +q[4], x1: +q[5], z1: +q[7], from: now }); most = Math.max(most, areas.size); } else if (q[1] === "remove") areas.delete(q[2]); return { successCount: 1 }; };
const real = w.getBlock.bind(w); let always = false, never = false; const loaded = (x, z) => always || (!never && [...areas.values()].some((a) => now - a.from >= LATE && x >> 4 >= a.x0 >> 4 && x >> 4 <= a.x1 >> 4 && z >> 4 >= a.z0 >> 4 && z >> 4 <= a.z1 >> 4)) || Math.hypot(x, z) < 40;
w.getBlock = (l) => { if (!loaded(Math.floor(l.x), Math.floor(l.z))) return undefined; const b = real(l); return b && { ...b, isAir: b.typeId === "minecraft:air", isLiquid: /water|lava/.test(b.typeId) }; };
const who = (id) => { const q = mkPlayer(id, w, 0, 0); q.isValid = true; q.moves = 0; q.location = { x: 0.5, y: 65, z: 0.5 }; q.teleport = (l, o) => { q.moves++; q.location = { ...l }; q.rot = o.rotation; q.ground = w.getBlock({ ...l, y: l.y - 1 })?.typeId; }; return q; };
const a = who("a"), b = who("b"), far = goals.find((g) => g.title === "Mountain"), same = (l, t) => Math.hypot(l.x - t.x, l.y - t.y, l.z - t.z) < 0.01;
let word = []; const said = (t) => (why) => word.push(t + ":" + (why ?? "there"));
Z.zooVisit(a, far, said("a")); pass(40); ok(!a.moves && !word.length, "land not loaded: the visitor stays where they are");
Z.zooVisit(a, far, said("again")); ok(word.join() === "again:busy", "a second tap meanwhile does not start a second journey");
Z.zooVisit(b, goals.find((g) => g.title === "Lake"), said("b")); pass(60); ok(a.moves === 1 && b.moves === 1 && same(a.location, far.to) && word.slice(1).sort().join() === "a:there,b:there", `both arrive once their land is there, on ${a.ground} and ${b.ground}: ${word}`);
const view = [-Math.sin(a.rot.y * Math.PI / 180), Math.cos(a.rot.y * Math.PI / 180)], want = [far.look.x - far.to.x, far.look.z - far.to.z], len = Math.hypot(...want); ok(Math.abs(view[0] - want[0] / len) < 0.01 && Math.abs(view[1] - want[1] / len) < 0.01 && Math.abs(a.rot.x) < 50, `and look at it (${a.rot.y.toFixed(0)}, ${a.rot.x.toFixed(0)})`);
pass(200); ok(!areas.size && most <= 3, `no land is kept loaded behind them (at most ${most} areas at a time)`);
word = []; for (const g of [goals.find((g) => g.title === "Lake"), far, goals.find((g) => g.title === "Lake")]) { Z.zooVisit(a, g, said("a")); pass(70); if (!same(a.location, g.to)) word.push("not at " + g.title); } ok(word.join() === "a:there,a:there,a:there", `the next journey right after the one before: ${word}`); pass(200); ok(!areas.size, "and nothing stays loaded"); a.moves = 1;
never = true; word = []; a.location = { x: 0.5, y: 65, z: 0.5 }; Z.zooVisit(a, far, said("a")); pass(1000); ok(a.moves === 1 && word.join() === "a:lost" && !areas.size, `land that never comes: told so, not moved, nothing left behind: ${word}`);
never = false; always = true; word = []; for (const g of goals) { a.moves = 0; Z.zooVisit(a, g, said(g.title)); pass(5); if (!same(a.location, g.to) || a.moves !== 1) ok(false, `${g.title}: came out at ${JSON.stringify(a.location)}`); } ok(word.length === goals.length && word.every((t) => t.endsWith(":there")), `every one of the ${goals.length} places, one after the other`);
const t = far.to, X = Math.floor(t.x), Y = t.y, zz = Math.floor(t.z); w.fill(X, Y, zz, X, Y + 1, zz, "minecraft:stone"); a.moves = 0; Z.zooVisit(a, far, said("x")); pass(5); ok(a.moves === 1 && !same(a.location, t) && Math.hypot(a.location.x - t.x, a.location.z - t.z) < 3 && !FREE.test(at(a.location.x, a.location.y - 1, a.location.z)), "somebody built on the spot: beside it, on firm ground");
w.fill(X - 3, Y - 4, zz - 3, X + 3, Y + 5, zz + 3, "minecraft:air"); a.moves = 0; word = []; Z.zooVisit(a, far, said("x")); pass(5); ok(!a.moves && word.join() === "x:lost", "the floor dug away: nobody is dropped into the hole");
const t0 = goals.find((g) => g.title === "Residence").to, k0 = Z.tilesOf ? Z.tilesOf(t0) : { x: Math.floor(t0.x / 32) * 32, z: Math.floor(t0.z / 32) * 32 }; world.setDynamicProperty("qol:zoo_pending", JSON.stringify([[k0.x, k0.z]])); word = []; const k = goals.find((g) => g.title === "Residence"); Z.zooVisit(a, k, said("x")); pass(5); ok(!a.moves && word.join() === "x:building", "a part that is not built yet takes nobody"); world.setDynamicProperty("qol:zoo_pending", "[]");
process.exit(bad ? 1 : 0);
