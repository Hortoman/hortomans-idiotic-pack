// Cooperative sampling, driven by the existing HUD tick. One active plane per player.
// A cell is atomic: leave room for the longest probe (glass + liquid search).
import { system } from "@minecraft/server";

const jobs = new Map();
const meters = new Map();
const LIMIT = 640, RESERVE = 64;
const orders = new Map();

function order(cols, rows) {
  const key = cols * 1000 + rows;
  if (!orders.has(key)) {
    const indices = Array.from({ length: cols * rows }, (_, i) => i);
    const dist = i => (i % cols - (cols - 1) / 2) ** 2 + (Math.floor(i / cols) - (rows - 1) / 2) ** 2;
    indices.sort((a, b) => dist(a) - dist(b));
    orders.set(key, indices);
  }
  return orders.get(key);
}

export function forgetPlane(id) {
  jobs.delete(id);
  meters.delete(id);
}

export function resetPlanes() { jobs.clear(); meters.clear(); }

export function planeBusy(id) {
  const job = jobs.get(id);
  return !!job && (!job.done || job.dirty.length > 0);
}

// Recompute edited columns even during an unfinished sweep. An existing image remains
// visible until its replacement arrives; never retain Block handles between ticks.
export function invalidatePlanes(dimId, x, z) {
  for (const job of jobs.values()) {
    if (job.dim.id !== dimId) continue;
    job.invalidate?.(x, z);
    for (const i of job.columns.get(x + "," + z) ?? []) {
      if (!job.cells[i]) continue;
      job.cells[i] = undefined;
      job.dirty.push(i);
    }
  }
}

export function advancePlane(id) {
  const job = jobs.get(id);
  if (!job || job.done && !job.dirty.length) return false;
  const tick = system.currentTick;
  let meter = meters.get(id);
  if (!meter || meter.tick !== tick) {
    meter = { tick, left: LIMIT };
    meters.set(id, meter);
  }
  const dim = job.dim;
  const reader = {
    id: dim.id, heightRange: dim.heightRange,
    getBlock(pos) { meter.left--; return dim.getBlock(pos); },
    getTopmostBlock(pos) { meter.left--; return dim.getTopmostBlock(pos); },
  };
  while (meter.left >= (job.dirty.length && job.detail ? 2 * RESERVE : RESERVE)) {
    const dirty = job.dirty.length > 0;
    if (!dirty && job.cursor === job.order.length) {
      if (!job.detail || job.pass) {
        job.done = true;
        job.finished = tick;
        break;
      }
      job.pass = 1;
      job.cursor = 0;
    }
    const i = dirty ? job.dirty.pop() : job.order[job.cursor++];
    const pos = job.positions[i];
    if (job.skip && job.skip(i % job.cols, Math.floor(i / job.cols))) continue;
    let cell = job.cells[i];
    if (dirty || !job.pass) {
      if (!dirty && cell && tick - cell.tick < (cell.value == null ? 12 : job.ttl)) continue;
      const value = job.read(reader, ...pos);
      if (!dirty && cell && job.retain) job.retain(value, cell.value);
      cell = job.cells[i] = { value, tick };
      if (job.cache) job.cache(pos, cell);
    }
    if (job.detail && (dirty || job.pass) && cell && !cell.detailed) {
      job.detail(reader, cell.value, ...pos);
      cell.detailed = true;
    }
  }
  return true;
}

export function samplePlane(id, dim, spec) {
  const { key, kind, cols, rows, position, lookup, skip } = spec;
  const makeOrder = () => {
    const base = order(cols, rows);
    return skip ? base.filter((i) => !skip(i % cols, Math.floor(i / cols))) : base;
  };
  const prev = jobs.get(id);
  if (prev?.key === key && prev.dim.id === dim.id) {
    // Reuse the spatial index and cell storage for stationary refreshes.
    if (prev.done && system.currentTick - prev.finished >= spec.refresh) {
      Object.assign(prev, spec, { order: makeOrder(), cursor: 0, pass: 0, done: false });
    }
  } else {
    const positions = [], cells = [], columns = new Map(), index = new Map();
    const reuse = prev?.kind === kind && prev.dim.id === dim.id;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const pos = position(c, r);
      const column = pos[0] + "," + pos[1];
      const loc = pos.length === 2 ? column : column + "," + pos[2];
      const i = positions.length;
      positions.push(pos);
      if (skip && skip(c, r)) {
        cells.push(undefined);
        continue;
      }
      if (!columns.has(column)) columns.set(column, []);
      columns.get(column).push(i);
      index.set(loc, i);
      const prior = reuse ? prev.cells[prev.index.get(loc)] : undefined;
      cells.push(prior ?? lookup?.(pos));
    }
    jobs.set(id, { ...spec, dim, positions, cells, columns, index, order: makeOrder(),
      cursor: 0, pass: 0, dirty: [], done: false });
  }
  advancePlane(id);
  return jobs.get(id);
}
