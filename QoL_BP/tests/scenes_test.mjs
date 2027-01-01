// The still scenes of the museum, the basement and the two houses beside it, as the builder lays them: glass only where it holds something, no water that could run out, and every figure seen from where a visitor stands.
const Z = await import("./scripts/zoo.js"), D = await import("./scripts/zoo_dioramas.js"), { ZOO } = await import("./scripts/zoo_data.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const look = (p) => {
  const grid = new Map(); for (const o of Z.design(p)) for (let a = o[0] >> 4; a <= o[3] >> 4; a++) for (let b = o[2] >> 4; b <= o[5] >> 4; b++) { const k = a + "," + b; (grid.get(k) ?? grid.set(k, []).get(k)).push(o); }
  return (x, y, z) => { x = Math.floor(x); y = Math.floor(y); z = Math.floor(z); const l = grid.get((x >> 4) + "," + (z >> 4)) ?? []; for (let i = l.length - 1; i >= 0; i--) { const o = l[i]; if (x >= o[0] && x <= o[3] && y >= o[1] && y <= o[4] && z >= o[2] && z <= o[5]) return o[6].split(" ")[0]; } return "air"; };
};
const OUT = { 2: [0, -1], 3: [0, 1], 4: [-1, 0], 5: [1, 0] };
/** The columns of a room's front, between its corner posts: the plane one step behind the sign. */
const front = (e) => { const [ox, oz] = OUT[e.face], out = []; const fx = e.sign.x - ox, fz = e.sign.z - oz; for (let u = -20; u <= 20; u++) { const x = oz ? fx + u : fx, z = ox ? fz + u : fz; if (oz ? x > e.x0 && x < e.x1 : z > e.z0 && z < e.z1) out.push([x, z]); } return out; };
const OPEN = /^(air|light_block.*|short_grass|fern|large_fern|tall_grass|deadbush|dandelion|poppy|oxeye_daisy|azure_bluet|cornflower|brown_mushroom|red_mushroom|.*_slab|wall_sign|stone_button|hanging_roots|pink_petals|leaf_litter|waterlily)$/, GREEN = /grass$|fern|deadbush|dandelion|poppy|daisy|bluet|cornflower|mushroom|hanging_roots|petals|leaf_litter|waterlily|_slab$|^lantern$|soul_lantern|seagrass|kelp|coral|sea_pickle/;
const p = Z.plan(), at = look(p), rooms = p.rooms, sea = (e) => e.still && D.DIORAMAS[e.title]?.sea;
const fault = (name, list, f) => { const l = list.map((e) => [e.title, f(e)]).filter(([, r]) => r); ok(list.length && !l.length, `${name} (${list.length})${l.length ? ": " + l.map((q) => q.join(": ")).join("; ") : ""}`); };
const still = rooms.filter((e) => e.still), dry = still.filter((e) => !sea(e));

const leaks = (at, e) => { const out = []; for (let x = e.x0 - 1; x <= e.x1 + 1; x++) for (let z = e.z0 - 1; z <= e.z1 + 1; z++) for (let y = e.y - 1; y <= e.y + 10; y++) if (at(x, y, z) === "water") for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, -1, 0]]) { const t = at(x + a, y + b, z + c); if (OPEN.test(t)) out.push(`${t} at ${x + a} ${y + b} ${z + c}`); } return out.length ? `${out.length} ways out, ${out[0]}` : ""; };
fault("no water can run out", rooms, (e) => leaks(at, e));
fault("a still scene is open: no glass before it", dry, (e) => { const g = front(e).flatMap(([x, z]) => [0, 1, 2, 3, 4, 5, 6, 7].filter((k) => !(e.house !== "museum" && k >= (e.high ?? 8))).map((k) => at(x, e.y + 1 + k, z))).filter((t) => t === "glass").length; return g ? `${g} panes` : ""; });
fault("and its low edge is half a block, which one sees over", dry, (e) => { const t = front(e).map(([x, z]) => at(x, e.y + 1, z)).filter((b) => !/_slab$|smooth_quartz|_log$|^gold_block$|^gilded_blackstone$/.test(b)); return t.length ? t.join() : ""; });
fault("no lid over a still scene", p.exhibits.filter((e) => e.still && e.floor === 1), (e) => at((e.x0 + e.x1) >> 1, e.y + 7, (e.z0 + e.z1) >> 1) === "glass" ? "a lid" : "");
fault("the glass of a sea stands exactly as high as its water", still.filter(sea), (e) => { const [ox, oz] = OUT[e.face], [x, z] = front(e).filter(([a, b]) => Math.abs(a - e.sign.x) + Math.abs(b - e.sign.z) > 2)[1]; for (let y = e.y + 1; y < e.y + 9; y++) { const g = at(x, y, z) === "glass", w = at(x - ox * 3, y, z - oz * 3) === "water"; if (w && !g) return `water without glass at ${y - e.y}`; if (g && !w && y > e.y + 3) return `glass without water at ${y - e.y}`; } return ""; });
fault("sign and button keep something to hang on", rooms, (e) => { const [ox, oz] = OUT[e.face]; return [[e.sign.x - ox, e.sign.y, e.sign.z - oz], e.button.top ? [e.button.x, e.button.y - 1, e.button.z] : [e.button.x - ox, e.button.y, e.button.z - oz]].map((s) => at(...s)).find((t) => OPEN.test(t) || t === "glass"); });

// an animal without a scene still lives in its room, behind glass and, upstairs, under a lid
const gone = {}; for (const t of ["Kangaroo", "Pelican", "Seagull", "Giant Scorpion", "Mosasaur", "Pale Hydra"]) { gone[t] = D.DIORAMAS[t]; delete D.DIORAMAS[t]; }
{ const q = Z.plan({ ...ZOO }), a = look(q), live = q.exhibits.filter((e) => !e.still);
  fault("the living are behind glass from the floor to the lintel", live, (e) => { const h = e.wing === "basement" ? 7 : e.floor ? 6 : 8; const open = front(e).flatMap(([x, z]) => Array.from({ length: h - 1 }, (_, k) => a(x, e.y + 1 + k, z))).filter((t) => OPEN.test(t) && !/stairs/.test(t)); return live.length !== 5 ? `${live.length} of 5` : open.length ? `${open.length} holes, ${open[0]}` : ""; });
  fault("nobody gets out of such a room", live, (e) => { const todo = [[(e.x0 + e.x1) >> 1, e.y + 4, (e.z0 + e.z1) >> 1]], seen = new Set(); while (todo.length) { const [x, y, z] = todo.pop(), k = `${x},${y},${z}`; if (seen.has(k) || !(OPEN.test(a(x, y, z)) || a(x, y, z) === "water") || /_slab$/.test(a(x, y, z))) continue; if (x < e.x0 || x > e.x1 || z < e.z0 || z > e.z1 || y > e.y + 9) return `out at ${k}`; seen.add(k); todo.push([x + 1, y, z], [x - 1, y, z], [x, y + 1, z], [x, y - 1, z], [x, y, z + 1], [x, y, z - 1]); } return seen.size < 50 ? "nobody fits in" : ""; });
  fault("and under a lid upstairs", live.filter((e) => e.floor === 1), (e) => a((e.x0 + e.x1) >> 1, e.y + 7, (e.z0 + e.z1) >> 1) === "glass" ? "" : "no lid"); fault("their water stays in too", live, (e) => leaks(a, e)); }
{ const q = Z.plan({ ...ZOO }); ok(!q.rooms.some((e) => e.title === "Pale Hydra") && !q.boxes.some((b) => b.id === "qol:hydra_1"), "but a boss without a scene gets no room: never the living thing"); }
Object.assign(D.DIORAMAS, gone);

// what a visitor sees of each figure, from five places along the front
const G = /^(air|glass|water|light_block.*|wall_sign|stone_button|iron_chain|deepslate_tile_wall)$/;
const way = (a, b) => { const d = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z); for (let t = 0.3; t < d; t += 0.1) { const k = t / d, x = a.x + (b.x - a.x) * k, y = a.y + (b.y - a.y) * k, z = a.z + (b.z - a.z) * k, n = at(x, y, z); if (!G.test(n) && !(/_slab$/.test(n) && y % 1 > 0.5)) return GREEN.test(n) ? "green" : (way.last = `${n} ${[x, y, z].map(Math.floor)}`, "block"); } return ""; };
const seen = (e, m) => { const [ox, oz] = OUT[e.face], far = e.stand ?? (e.floor === 0 ? 4 : 1.5), h = (m.h ?? 1) * ({ young: 0.45, teen: 0.7 }[m.still?.age] ?? 1); let free = 0, green = 0, why; for (const u of [-4, -2, 0, 2, 4]) { const eye = { x: e.sign.x + 0.5 + ox * far + (oz ? u : 0), y: e.y + 2.62, z: e.sign.z + 0.5 + oz * far + (ox ? u : 0) }, w = way(eye, { x: m.spot.x, y: m.y + Math.max(0.25, h * 0.7), z: m.spot.z }); if (!w) free++; else if (w === "green") green++; else why = way.last; } return { free, green, why }; };
const all = still.flatMap((e) => e.members.map((m) => ({ title: `${e.title}, ${m.name ?? m.id} ${m.still?.age ?? "adult"}`, ...seen(e, m) })));
if (process.env.LIST) for (const m of all.filter((q) => q.free < 5)) console.log("     ", m.why, m.title, m.free, "of 5, green", m.green);
fault("every figure is seen from at least two of five places before its room", all, (m) => (m.free >= 2 ? "" : `${m.free} (${m.green} behind plants)`));
process.exit(bad ? 1 : 0);
