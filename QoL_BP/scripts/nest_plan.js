// The anthill's plan for the dungeon map (the contract is at the head of dungeon.js). Pure: no game API but what anthill.js brings along.
// The nest is one spiral with rooms on short tunnels, so a storey is ONE TURN of it, with everything that hangs from that turn: seen from above two turns would lie on each other.
// Where a cell belongs is asked of the plan's own pieces and never of its height, or a tunnel of the next turn would show through.
import { planSteps, nestCell } from "./anthill.js";

const SHAFT = 4, TURN = 32, STRETCH = 4;   // path cells above the spiral, in one turn of it, and in one patch of the map
export const SIGN = { larva: "egg", garden: "leaf", store: "chest", rubbish: "bone", queen: "crown" };
const PASS = /^minecraft:(brown_mushroom|red_mushroom|web|shroomlight)$/;   // what may stand in the way of nobody

export const nestId = (rec) => `nest:${rec.x},${rec.y},${rec.z}`;
/** A job: returns the plan of a nest from its record, or null when the record does not fit what the code would dig today. */
export function* nestDungeon(rec) {
  const plan = yield* planSteps(rec);
  if (!plan) return null;
  const { air, decor, spiral: sp } = plan, key = (x, y, z) => `${x},${y},${z}`;
  const storeyOf = (k) => Math.max(0, Math.floor((k - SHAFT) / TURN));
  const heap = (x, y, z) => { const t = decor.get(key(x, y, z)); return !!t && !PASS.test(t); };
  // Where one stands in this column near the height f: on the ground, or on one block of what lies there. Higher heaps are in the way.
  const stand = (x, f, z) => {
    for (const y of [f, f - 1, f + 1]) {
      if (!air.has(key(x, y, z)) || air.has(key(x, y - 1, z))) continue;
      const h = heap(x, y, z) ? 1 : 0;
      return heap(x, y + h, z) || !air.has(key(x, y + h + 1, z)) || heap(x, y + h + 1, z) ? null : y + h;
    }
    return null;
  };
  const taken = new Set(), patches = [];
  let work = 0;
  const patch = (kind, storey, high, columns, extra) => {
    const cells = [];
    for (const [x, f, z] of columns) {
      const y = stand(x, f, z); if (y === null) continue;
      const k = key(x, y, z); if (taken.has(k)) continue;
      taken.add(k); cells.push(x, y, z);
    }
    if (cells.length) patches.push({ kind, storey, high, cells, ...extra });
  };
  const wide = (line, w) => { const out = []; for (const [x, f, z] of line) for (let a = -w; a <= w; a++) for (let b = -w; b <= w; b++) out.push([x + a, f, z + b]); return out; };
  // The rooms first: a tunnel runs a little way into its room, and there it is room.
  for (const r of plan.rooms) {
    const n = Math.ceil(Math.max(r.a, r.b)) + 1, columns = [];
    for (let a = -n; a <= n; a++) for (let b = -n; b <= n; b++) if (Math.hypot(a, b) <= Math.max(r.a, r.b) + 0.5) columns.push([r.x + a, r.y, r.z + b]);
    patch("room", storeyOf(r.k), r.h, columns, { sign: SIGN[r.type], name: r.type, at: [r.x, r.z] });
    yield;
  }
  // The way in, then the spiral a few steps at a time.
  const stair = []; for (let j = 0; j <= 7; j++) stair.push([sp.ex, sp.f0 - SHAFT + 1 + Math.max(0, j - 1), sp.ez - j]);
  const mouths = [[sp.ex, stair[7][1], sp.ez - 7]];
  patch("road", 0, 4, wide(stair.slice(4), 1), { mouth: true });
  patch("road", 0, 4, wide(stair.slice(0, 4), 1));
  for (let k = SHAFT; k <= sp.cells; k += STRETCH) {
    const line = []; for (let q = k; q < k + STRETCH && q <= sp.cells; q++) line.push(nestCell(sp, q));
    patch("road", storeyOf(k), 4, wide(line, 1)); if (++work % 8 === 0) yield;
  }
  // The side tunnels. One from room to room changes storey half way.
  for (const road of plan.roads) {
    const n = road.line.length; if (road.kind === "mouth") mouths.push(road.line[n - 1]);
    for (let q = 0; q < n; q += STRETCH) patch("road", storeyOf(road.to !== undefined && q >= n / 2 ? road.to : road.k), road.kind === "link" ? 3 : 4, wide(road.line.slice(q, q + STRETCH), 2), road.kind === "mouth" && q + STRETCH >= n ? { mouth: true } : undefined);
    yield;
  }
  // The queen's own passage, straight off the last turn.
  const q = plan.rooms[plan.rooms.length - 1], end = nestCell(sp, sp.cells), pass = []; for (let j = 2; j <= 6; j++) pass.push([end[0] + q.dx * j, end[1], end[2] + q.dz * j]);
  patch("road", storeyOf(sp.cells), 4, wide(pass, 1));
  return { id: nestId(rec), title: "Anthill", storeys: storeyOf(sp.cells) + 1, patches, mouths };
}
