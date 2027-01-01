// Not a test: how soon the floor finds a place for a log (floor_log.js, seek), by slope and by trees, for somebody who walks straight on. sh tests/run_tests.sh floor_find.mjs
// The ground is made up: hills 120 blocks long that rise one in so many, with soft waves, and ten trees a chunk as in the game's own file for this wood (a third with high crowns and trunks of two by two, a third pines, a third spruces with low leaves).
import { world, system } from "@minecraft/server";
import { mkPlayer } from "./world_mock.mjs";
import { wood, ticks } from "./floor_wood.mjs";
const F = await import("./scripts/floor.js"), L = await import("./scripts/floor_log.js"), N = await import("./scripts/nests.js");
for (const [f, n] of [["grave", "GRAVE"], ["dung", "DUNG"], ["fire", "FIRE"], ["sap", "SAP"], ["night", "NIGHT"]]) { const t = (await import(`./scripts/floor_${f}.js`))[n]; for (const k of Object.keys(t)) if (k !== "id") delete t[k]; }
const SEEDS = 7, MOST = 300, WALK = 4.3;                      // walks for each number, seconds at most, blocks a second
const hash = (a, b, c) => { let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(c, 2147483647 - 5); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const smooth = (x, z, s, seed) => { const i = Math.floor(x / s), j = Math.floor(z / s), u = x / s - i, v = z / s - j, f = (t) => t * t * (3 - 2 * t), a = f(u), b = f(v); return (hash(i, j, seed) * (1 - a) + hash(i + 1, j, seed) * a) * (1 - b) + (hash(i, j + 1, seed) * (1 - a) + hash(i + 1, j + 1, seed) * a) * b; };
let day = 10; world.getDay = () => day; world.gameRules ??= {}; world.getDimension = () => wood();
function land(rise, trees, seed) {
  const w = wood(), tops = new Map(), near = new Map();
  const top = (x, z) => { const k = x * 65536 + z; let y = tops.get(k); if (y === undefined) tops.set(k, (y = Math.floor(70 + (rise ? Math.abs(((z % 240) + 240) % 240 - 120) / rise : 0) + 4 * smooth(x, z, 22, seed) + 1.2 * smooth(x, z, 7, seed + 9)))); return y; };
  const chunk = (i, j) => { const k = `${i},${j}`; if (!near.has(k)) near.set(k, Array.from({ length: trees }, (_, n) => ({ x: i * 16 + Math.floor(hash(i * 31 + n, j, seed + 1) * 16), z: j * 16 + Math.floor(hash(i, j * 31 + n, seed + 2) * 16), kind: Math.floor(hash(i + n, j - n, seed + 3) * 3) }))); return near.get(k); };
  const tree = (x, y, z) => { for (let i = (x - 3) >> 4; i <= (x + 3) >> 4; i++) for (let j = (z - 3) >> 4; j <= (z + 3) >> 4; j++) for (const t of chunk(i, j)) {
    const h = y - top(t.x, t.z), dx = x - t.x, dz = z - t.z; if (h < 1 || h > 24) continue;
    if (t.kind === 0 ? (dx === 0 || dx === 1) && (dz === 0 || dz === 1) : !dx && !dz && h < 10) return "minecraft:spruce_log";
    const r = Math.abs(dx) + Math.abs(dz); if (t.kind === 0 ? h > 14 && r <= 4 : t.kind === 1 ? h > 6 && h < 10 && r <= 2 : h >= 2 && h < 10 && r <= 3 - (h % 2)) return "minecraft:spruce_leaves";
  } };
  w.typeAt = (x, y, z) => { const own = w.m.get(`${x},${y},${z}`); if (own) return own; const t = top(x, z); return y > t ? (tree(x, y, z) ?? "minecraft:air") : y === t ? "minecraft:podzol" : "minecraft:dirt"; };
  const skip = /air$|_leaves$|leaf_litter|fern|sapling|moss_carpet|floor_sign/;
  w.getTopmostBlock = ({ x, z }) => { for (let y = top(x, z) + 24; ; y--) if (!skip.test(w.typeAt(x, y, z))) return w.getBlock({ x, y, z }); };
  w.top = top; return w;
}
const mounds = {}; for (let i = -40; i <= 40; i++) for (let j = -40; j <= 40; j++) mounds[`${i},${j}`] = { s: 0 };
function walk(rise, trees, seed) {
  F.setFloor(false); const w = land(rise, trees, seed), p = mkPlayer("p", w, 40, 40), way = hash(seed, 1, 1) * Math.PI * 2, v = { x: Math.cos(way), z: Math.sin(way) };
  p.getViewDirection = () => ({ ...v, y: 0 }); world.getAllPlayers = () => [p]; world.getDimension = () => w; world.setDynamicProperty("qol:nests", JSON.stringify(mounds)); N.loadNests?.();
  p.location = { x: 40, y: w.top(40, 40) + 1, z: 40 }; F.setFloor(true); let first, all = 0;
  for (let s = 0; s < MOST; s += 5) {
    p.location = { x: 40 + v.x * WALK * s, y: 0, z: 40 + v.z * WALK * s }; p.location.y = w.top(Math.floor(p.location.x), Math.floor(p.location.z)) + 1;
    F.floorStep(); ticks(100); all = Object.values(F.records()).filter((r) => r.log).length; if (all && first === undefined) { first = s + 5; break; }
  }
  return first ?? Infinity;
}
// of a thousand spots in new land: how many pass each question, in the order the floor asks them
function gates(rise, trees) {
  const w = land(rise, trees, 77), n = [0, 0, 0, 0], p = (a) => Math.floor(hash(a, 5, 5) * 4000);
  for (let k = 0; k < 2000; k++) {
    const x = p(k), z = p(k + 9999), y = w.top(x, z) + 1; if (F.crowns(w, { x: x - 2, y, z: z - 2 }, { x: x + 2, y: y + 3, z: z + 2 })) continue; n[0]++;
    const lie = [0, 2].flatMap((t) => L.ways(w, x, y, z, t, 1, 10)); if (!lie.length) continue; n[1]++;
    const fits = lie.find((l) => L.roomy(w, l)); if (!fits) continue; n[2]++; if (L.lonely(w, fits)) n[3]++;
  }
  return n.map((v) => (v / 2).toFixed(1));
}
console.log("of 1000 spots: no crown over it, the ground is even enough, room for the log, nothing built");
for (const trees of [0, 5, 7, 10]) for (const rise of [0, 4, 2]) console.log(`trees ${trees}, ${rise ? `one up in ${rise}` : "level"}: ${gates(rise, trees).join("  ")}`);
console.log(`seconds of walking until the first log lies (${SEEDS} walks, at most ${MOST}): half of them by, and how many within two minutes`);
for (const trees of [0, 5, 7, 10]) for (const rise of [0, 4, 2]) { const got = []; for (let s = 1; s <= SEEDS; s++) got.push(walk(rise, trees, s * 101)); got.sort((a, b) => a - b); console.log(`trees ${String(trees).padStart(2)} a chunk, ${rise ? `one up in ${rise}` : "level     "}: ${String(got[SEEDS / 2 | 0]).padStart(8)} s, ${got.filter((g) => g <= 120).length} of ${SEEDS}`); }
