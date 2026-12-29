// Cooperative sampling, driven by the existing HUD tick. One active plane per player.
// A cell is atomic: leave room for the longest probe (glass + liquid search).
import { system } from "@minecraft/server";

const jobs = new Map();
const meters = new Map();
const LIMIT = 640, RESERVE = 64;
const orders = new Map();

function order(cols, rows, shape, skip) {
  const key = cols * 1000 + rows;
  if (!orders.has(key)) {
    const indices = Array.from({ length: cols * rows }, (_, i) => i);
    const dist = i => (i % cols - (cols - 1) / 2) ** 2 + (Math.floor(i / cols) - (rows - 1) / 2) ** 2;
    indices.sort((a, b) => dist(a) - dist(b));
    orders.set(key, indices);
  }
  const base = orders.get(key);
  if (!skip) return base;
  const mask = key + ":" + shape;
  if (!orders.has(mask)) orders.set(mask, base.filter(i => !skip(i % cols, Math.floor(i / cols))));
  return orders.get(mask);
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
    if (job.stride) {
      const i = planeIndex(job, x, z);
      if (i >= 0) invalidateCell(job, i);
    } else {
      const column = job.columns.get(x + "," + z);
      if (column) for (const i of column) invalidateCell(job, i);
    }
  }
}

function invalidateCell(job, i) {
  if (!job.cells[i]) return;
  job.cells[i] = undefined;
  job.base = null;
  job.dirty.push(i);
}

// A horizontal lattice has one cell per sampled column. Only a vertical
// slice needs a multi-value column index and an explicit Y coordinate.
function planeIndex(job, x, z) {
  const c = (x - job.x0) / job.stride, r = (z - job.z0) / job.stride;
  return c >= 0 && c < job.cols && r >= 0 && r < job.rows &&
    Number.isInteger(c) && Number.isInteger(r) ? r * job.cols + c : -1;
}

// Auto-view's overhead probes and all planes share the same per-player cap.
export function planeReader(id, dim) {
  const tick = system.currentTick;
  let meter = meters.get(id);
  if (!meter || meter.tick !== tick) {
    meter = { tick, left: LIMIT };
    meters.set(id, meter);
  }
  return {
    id: dim.id, heightRange: dim.heightRange,
    getBlock(pos) { meter.left--; return dim.getBlock(pos); },
    getTopmostBlock(pos) { meter.left--; return dim.getTopmostBlock(pos); },
  };
}

export function advancePlane(id) {
  const job = jobs.get(id);
  if (!job || job.done && !job.dirty.length) return false;
  const tick = system.currentTick;
  const reader = planeReader(id, job.dim);
  const meter = meters.get(id);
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
    let pos;
    let cell = job.cells[i];
    if (dirty || !job.pass) {
      if (!dirty && cell && tick - cell.tick < (cell.value == null ? 12 : job.ttl)) continue;
      pos = job.positions?.[i] ?? job.position(i % job.cols, Math.floor(i / job.cols));
      const value = job.read(reader, ...pos);
      job.base = null;
      if (!dirty && cell && job.retain) job.retain(value, cell.value);
      cell = job.cells[i] = { value, tick };
      if (job.cache) job.cache(pos, cell);
    }
    if (job.detail && (dirty || job.pass) && cell && !cell.detailed) {
      pos ??= job.positions?.[i] ?? job.position(i % job.cols, Math.floor(i / job.cols));
      job.detail(reader, cell.value, ...pos);
      job.base = null;
      cell.detailed = true;
    }
  }
  return true;
}

export function samplePlane(id, dim, spec) {
  const { key, kind, cols, rows, position, lookup, skip } = spec;
  const prev = jobs.get(id);
  if (prev?.key === key && prev.dim.id === dim.id) {
    // Reuse the spatial index and cell storage for stationary refreshes.
    if (prev.done && system.currentTick - prev.finished >= spec.refresh) {
      Object.assign(prev, spec, { cursor: 0, pass: 0, done: false });
    }
  } else {
    const reuse = prev?.kind === kind && prev.dim.id === dim.id;
    const cells = new Array(cols * rows);
    const job = { ...spec, dim, cells, order: order(cols, rows, spec.shape, skip),
      cursor: 0, pass: 0, dirty: [], done: false };
    if (spec.stride) {
      [job.x0, job.z0] = position(0, 0);
      if (reuse || lookup) for (const i of job.order) {
        const x = job.x0 + (i % cols) * spec.stride;
        const z = job.z0 + Math.floor(i / cols) * spec.stride;
        const prior = reuse ? prev.cells[planeIndex(prev, x, z)] : undefined;
        cells[i] = prior ?? lookup?.([x, z]);
      }
    } else {
      job.positions = [];
      job.columns = new Map();
      job.index = new Map();
      for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
        const i = r * cols + c;
        const pos = job.positions[i] = position(c, r);
        const column = pos[0] + "," + pos[1];
        const loc = column + "," + pos[2];
        if (!job.columns.has(column)) job.columns.set(column, []);
        job.columns.get(column).push(i);
        job.index.set(loc, i);
        if (reuse) cells[i] = prev.cells[prev.index.get(loc)];
      }
    }
    jobs.set(id, job);
  }
  advancePlane(id);
  return jobs.get(id);
}
