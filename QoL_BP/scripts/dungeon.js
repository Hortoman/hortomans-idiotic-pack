// THE PLAN OF A DUNGEON, made ready for the map (dungeon_map.js). Pure: no game API, no tiles, no colours.
//
// THE CONTRACT. Whoever makes a dungeon hands over one object and knows nothing of maps:
//   id       a text that names this one place in this world
//   title    what the player calls it
//   storeys  how many, counted from the top (storey 0 is the highest)
//   patches  what is walkable, in pieces: [{ kind, storey, high, cells: [x, y, z, x, y, z ...], sign?, mouth? }]
//              cells: where the feet stand, one per column. A patch is WHAT YOU SEE AT ONCE when you stand in it: a room, or some four steps of a corridor. Stepping in shows all of it.
//              kind:  "room" or "road"; a road is a plain floor, a room has the colour of its sign
//              sign:  what is kept there, one of SIGNS in dungeon_tiles.js; none is allowed, and then the room is only a room
//              high:  room for the head above the floor. mouth: true where the patch opens on the outside
//   mouths   [[x, y, z] ...] the doorsteps
//   shafts?  [{ id, x, z, a, b }] a hole that carries, or a ladder: patch a is the upper end, b the lower one
//   live?    () => ({ shut: [patch ...], air: { [shaft id]: 1 up, -1 down, 0 dead } }) what changes by itself; asked for at every redraw, so it must be cheap
// Nobody hands over slopes: where a step leads from a patch to one of another storey, there is a slope, and its arrow is worked out here. So it cannot disagree with the plan.

const NB = [[1, 0], [0, 1], [-1, 0], [0, -1]];
export const columnKey = (x, z) => (x + 0x2000000) * 0x4000000 + (z + 0x2000000);

/** A job: the plan with everything the map asks of it. */
export function* indexDungeon(plan) {
  const { patches } = plan, columns = new Map();
  let x0 = Infinity, z0 = Infinity, y0 = Infinity, x1 = -Infinity, z1 = -Infinity, y1 = -Infinity, work = 0;
  for (let p = 0; p < patches.length; p++) {
    const c = patches[p].cells;
    for (let i = 0; i < c.length; i += 3) {
      const x = c[i], y = c[i + 1], z = c[i + 2], k = columnKey(x, z), had = columns.get(k);
      if (had) had.push(y, p); else columns.set(k, [y, p]);
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; if (y < y0) y0 = y; if (y > y1) y1 = y;
      if (++work % 400 === 0) yield;
    }
  }
  const cols = x1 - x0 + 1, rows = z1 - z0 + 1;
  // Each storey seen from above: patch + 1 and height of every column. A column that two floors of one storey share is kept apart.
  const storeys = Array.from({ length: plan.storeys }, () => ({ patch: new Uint16Array(cols * rows), y: new Int16Array(cols * rows), twice: [], sum: 0, n: 0 }));
  for (let p = 0; p < patches.length; p++) {
    const { storey, cells: c } = patches[p], s = storeys[storey];
    for (let i = 0; i < c.length; i += 3) {
      const at = (c[i + 2] - z0) * cols + c[i] - x0; s.sum += c[i + 1]; s.n++;
      if (!s.patch[at]) { s.patch[at] = p + 1; s.y[at] = c[i + 1]; } else s.twice.push(at, c[i + 1], p + 1);
      if (++work % 400 === 0) yield;
    }
  }
  // Which patches touch, and the steps that lead to another storey.
  const joins = patches.map(() => new Set()), steps = new Map();
  for (let p = 0; p < patches.length; p++) {
    const c = patches[p].cells;
    for (let i = 0; i < c.length; i += 3) {
      for (const [dx, dz] of NB) {
        const near = columns.get(columnKey(c[i] + dx, c[i + 2] + dz)); if (!near) continue;
        for (let j = 0; j < near.length; j += 2) {
          const q = near[j + 1]; if (q === p || Math.abs(near[j] - c[i + 1]) > 1) continue;
          joins[p].add(q);
          if (patches[q].storey !== patches[p].storey) { const k = p * 65536 + q; if (!steps.has(k)) steps.set(k, { from: p, to: q, x: c[i], z: c[i + 2] }); }
        }
      }
      if (++work % 200 === 0) yield;
    }
  }
  // One arrow for one slope, though three patches may meet there: the first stands for its neighbours.
  const slopes = [];
  for (const s of steps.values()) {
    const from = patches[s.from].storey, to = patches[s.to].storey;
    if (slopes.some((o) => o.storey === from && o.into === to && Math.hypot(o.sx - s.x, o.sz - s.z) < 5)) continue;
    const [x, z] = middle(patches[s.from]);
    slopes.push({ storey: from, into: to, up: to < from, from: s.from, to: s.to, x, z, sx: s.x, sz: s.z });
  }
  for (const h of plan.shafts ?? []) { joins[h.a].add(h.b); joins[h.b].add(h.a); }
  return { ...plan, columns, cols, rows, box: [x0, y0, z0, x1, y1, z1], floors: storeys, joins: joins.map((s) => [...s]), slopes, centres: patches.map(middle) };
}

// The cell of a patch nearest to its middle: a sign must stand on the floor it speaks of.
function middle({ cells: c, at }) {
  let x = 0, z = 0, best = 0, near = Infinity; const n = c.length / 3;
  if (at) [x, z] = at; else { for (let i = 0; i < c.length; i += 3) { x += c[i] / n; z += c[i + 2] / n; } }
  for (let i = 0; i < c.length; i += 3) { const d = Math.hypot(c[i] - x, c[i + 2] - z); if (d < near) { near = d; best = i; } }
  return [c[best], c[best + 2]];
}

/** The patch somebody stands, jumps or rides in, or -1: off the plan. */
export function patchAt(d, x, y, z) {
  const near = d.columns.get(columnKey(Math.floor(x), Math.floor(z))); if (!near) return -1;
  const feet = Math.floor(y + 0.01); let best = -1, top = -Infinity;
  for (let i = 0; i < near.length; i += 2) if (near[i] <= feet + 1 && feet - near[i] < (d.patches[near[i + 1]].high ?? 4) && near[i] > top) { top = near[i]; best = near[i + 1]; }
  return best;
}

/** How far every patch is from the open, in steps, over what `known(patch)` allows, and the next patch on the way there. */
export function waysOut(d, known, shut = [], air = {}) {
  const n = d.patches.length, steps = new Float64Array(n).fill(Infinity), next = new Int32Array(n).fill(-1), done = new Uint8Array(n), closed = new Set(shut);
  const lift = new Map(); for (const h of d.shafts ?? []) { lift.set(h.b * 65536 + h.a, air[h.id] ?? 1); lift.set(h.a * 65536 + h.b, -(air[h.id] ?? -1)); }
  const edge = [];   // reached, not settled: only a few at a time
  d.patches.forEach((p, i) => { if (p.mouth && known(i) && !closed.has(i)) { steps[i] = 0; edge.push(i); } });
  for (;;) {
    if (!edge.length) return { steps, next };
    let best = 0; for (let i = 1; i < edge.length; i++) if (steps[edge[i]] < steps[edge[best]]) best = i;
    const at = edge[best]; edge[best] = edge[edge.length - 1]; edge.pop();
    done[at] = 1;
    for (const q of d.joins[at]) {
      if (done[q] || !known(q) || closed.has(q)) continue;
      const a = d.centres[at], b = d.centres[q], hole = lift.get(q * 65536 + at);
      if (hole !== undefined && hole <= 0) continue;          // walked from q to `at`: only if the draught carries that way
      const s = steps[at] + Math.max(1, Math.round(Math.hypot(a[0] - b[0], a[1] - b[1])));
      if (s < steps[q]) { if (steps[q] === Infinity) edge.push(q); steps[q] = s; next[q] = at; }
    }
  }
}

/** The same for every storey the way still crosses: storey -> its turn. */
export function allTurns(d, ways, from) { const out = new Map(); for (let t = firstTurn(d, ways, from); t; t = t.to >= 0 ? firstTurn(d, ways, t.to) : null) { const { storey } = d.patches[t.patch]; if (!out.has(storey)) out.set(storey, t); } return out; }

/** The sign to make for: the slope, shaft or mouth where the known way out leaves this storey. null when no way is known. */
export function firstTurn(d, ways, from) {
  if (!(ways.steps[from] < Infinity)) return null;
  const storey = d.patches[from].storey; let at = from;
  while (ways.next[at] >= 0 && d.patches[ways.next[at]].storey === storey) at = ways.next[at];
  return { patch: at, to: ways.next[at], steps: ways.steps[from] };
}
