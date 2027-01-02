// Cooperative sampling, driven by the existing HUD tick. One active plane per player.
// A cell is atomic: leave room for the longest probe (glass + liquid search).
import { system } from "@minecraft/server";

const jobs = new Map();
const meters = new Map();
// LIMIT caps one player, SHARED caps everybody on this device together. The clock caps a slow phone: a pass stops
// after SLOW_MS (split between players) and that player's allowance halves, then grows back while passes stay under FAST_MS.
const LIMIT = 640, FLOOR = 160, SHARED = 1280, RESERVE = 64;
const SLOW_MS = 10, FAST_MS = 4, CLOCK_READS = 64;
// Re-reading a picture that is already complete is background work: spread it instead of spiking.
const CALM = 160;
const NONE = -1e9;
const RETRY = 12;
// flags: detail pass pending, done, or value only kept on screen (its column was edited, so nothing in it can be reused).
const PENDING = 0, DETAILED = 1, STALE = 2;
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

// True while the picture on screen can still change: missing cells, edits, or a refresh that found a difference.
export function planeBusy(id) {
  const job = jobs.get(id);
  return !!job && (job.dirty.length > 0 || !job.done && (!job.calm || !job.base));
}

// Recompute edited columns even during an unfinished sweep. The old value stays visible
// until its replacement arrives; never retain Block handles between ticks.
export function invalidatePlanes(dimId, x, z) {
  for (const job of jobs.values()) {
    if (job.dim.id !== dimId) continue;
    job.invalidate?.(x, z);
    if (job.stride) {
      // The cell that covers this block, not only the one sampled exactly on it.
      const half = (job.stride - 1) / 2;
      const c = Math.floor((x - job.x0 + half) / job.stride), r = Math.floor((z - job.z0 + half) / job.stride);
      if (c >= 0 && c < job.cols && r >= 0 && r < job.rows) invalidateCell(job, r * job.cols + c);
    } else {
      const c = sliceColumn(job, x, z);
      if (c >= 0) for (let i = c; i < job.values.length; i += job.cols) invalidateCell(job, i);
    }
  }
}

function invalidateCell(job, i) {
  job.flags[i] = STALE;
  if (job.ticks[i] === NONE) return;
  job.ticks[i] = NONE;
  job.dirty.push(i);
}

// A vertical slice walks (fx, fz) from right to left; -1 when the column is not on it.
function sliceColumn(job, x, z) {
  const dx = x - job.x0, dz = z - job.z0;
  const c = -(dx * job.fx + dz * job.fz);
  return c >= 0 && c < job.cols && dx === -c * job.fx && dz === -c * job.fz ? c : -1;
}

// Counts native reads and hands the engine one reused position object.
class Reader {
  constructor() { this.dim = null; this.heightRange = undefined; this.min = -64; this.max = 320; this.left = 0; this.limit = LIMIT; this.tick = -1; this.share = 1; this.pos = { x: 0, y: 0, z: 0 }; }
  aim(dim) {
    if (this.dim?.id !== dim.id) {
      const h = this.heightRange = dim.heightRange;
      this.min = h?.min ?? -64;
      this.max = h?.max ?? 320;
    }
    this.dim = dim;
    return this;
  }
  get id() { return this.dim.id; }
  at(x, y, z) {
    const p = this.pos;
    p.x = x; p.y = y; p.z = z;
    this.left--;
    return this.dim.getBlock(p);
  }
  // The engine's second argument is the height where the downward search starts (inclusive).
  top(x, z, from) {
    const p = this.pos;
    p.x = x; p.y = 0; p.z = z;
    this.left--;
    return from === undefined ? this.dim.getTopmostBlock(p) : this.dim.getTopmostBlock(p, from);
  }
  getBlock(pos) { this.left--; return this.dim.getBlock(pos); }
  getTopmostBlock(pos) { this.left--; return this.dim.getTopmostBlock(pos); }
}

// Reads handed out this tick to everybody: players who appear together must not each get a full share.
const grants = { tick: -1, sum: 0 };

// Auto-view's overhead probes and all planes share the same per-player cap.
export function planeReader(id, dim) {
  const tick = system.currentTick;
  let meter = meters.get(id);
  if (!meter) meters.set(id, meter = new Reader());
  if (meter.tick !== tick) {
    meter.tick = tick;
    let active = 0;
    for (const m of meters.values()) if (tick - m.tick <= 1) active++;
    meter.share = active;
    if (grants.tick !== tick) { grants.tick = tick; grants.sum = 0; }
    meter.left = Math.min(meter.limit, Math.floor(SHARED / active), SHARED - grants.sum);
    grants.sum += meter.left;
  }
  return meter.aim(dim);
}

// What this pass has to read, nearest first. Warm cells never enter the loop.
function plan(job, tick) {
  const todo = job.todo = [];
  const { ticks, values, ttl, order } = job;
  const near = job.near ?? order.length, far = job.farTtl ?? ttl;
  let cold = 0;
  for (let k = 0; k < order.length; k++) {
    const i = order[k], t = ticks[i];
    if (t === NONE) { cold++; todo.push(i); }
    else if (tick - t >= (values[i] == null || values[i].mem && !job.fromMemory ? RETRY : k < near ? ttl : far)) todo.push(i);
  }
  job.calm = cold === 0 && job.whole;
  job.cursor = 0;
  job.pass = 0;
  job.done = false;
  job.dirty.length = 0;
  job.begin?.();
}

function planDetail(job) {
  const todo = job.todo = [];
  const { ticks, flags, order } = job;
  for (let k = 0; k < order.length; k++) if (flags[order[k]] === PENDING && ticks[order[k]] !== NONE) todo.push(order[k]);
  job.pass = 1;
  job.cursor = 0;
  if (job.detailCalm) job.calm = true;
}

export function advancePlane(id) {
  const job = jobs.get(id);
  if (!job || job.done && !job.dirty.length) return false;
  const tick = system.currentTick;
  const meter = planeReader(id, job.dim);
  const { cols, values, ticks, flags, dirty, detail } = job;
  const start = meter.left;
  const stop = job.calm ? start - CALM : 0;
  const began = Date.now(), slowMs = Math.max(FAST_MS, SLOW_MS / meter.share);
  let check = start - CLOCK_READS, slow = false;
  while (meter.left >= (dirty.length && detail ? 2 * RESERVE : RESERVE)) {
    if (meter.left <= check) {
      check = meter.left - CLOCK_READS;
      slow = Date.now() - began >= slowMs;
      if (slow) break;
    }
    const edited = dirty.length > 0;
    if (!edited) {
      if (meter.left <= stop) break;
      if (job.cursor === job.todo.length) {
        if (!detail || job.pass) {
          job.done = job.whole = true;
          job.finished = tick;
          break;
        }
        planDetail(job);
        continue;
      }
    }
    const i = edited ? dirty.pop() : job.todo[job.cursor++];
    const c = i % cols, r = (i - c) / cols;
    const x = job.x0 + (job.stride ? c * job.stride : -c * job.fx);
    const z = job.z0 + (job.stride ? r * job.stride : -c * job.fz);
    if (edited || !job.pass) {
      const old = values[i];
      const value = job.read(meter, x, z, job.y0 - r, c, !edited && ticks[i] === NONE && flags[i] !== STALE ? old : undefined, !edited && ticks[i] !== NONE);
      if (old !== value && (old == null || value == null || !job.same?.(old, value))) job.base = null;
      values[i] = value;
      ticks[i] = tick;
      flags[i] = PENDING;
    }
    if (detail && flags[i] === PENDING && (edited || job.pass)) {
      if (detail(meter, values[i], x, z)) job.base = null;
      flags[i] = DETAILED;
    }
  }
  if (slow) meter.limit = Math.max(FLOOR, meter.limit >> 1);
  else if (meter.limit < LIMIT && start - meter.left >= FLOOR / 2 && Date.now() - began <= FAST_MS) meter.limit = Math.min(LIMIT, meter.limit + 64);
  return true;
}

// Move a plane that keeps its size by whole cells: native copies, then forget what wrapped around a row.
function shift(job, prev, dc, dr) {
  const { cols, rows } = job, n = cols * rows;
  const values = job.values = prev.values, ticks = job.ticks = prev.ticks, flags = job.flags = prev.flags;
  const by = dr * cols + dc;
  if (Math.abs(dc) >= cols || Math.abs(dr) >= rows) { values.fill(undefined); ticks.fill(NONE); return; }
  if (by > 0) {
    values.copyWithin(0, by); ticks.copyWithin(0, by); flags.copyWithin(0, by);
    values.fill(undefined, n - by); ticks.fill(NONE, n - by);
  } else if (by < 0) {
    values.copyWithin(-by, 0, n + by); ticks.copyWithin(-by, 0, n + by); flags.copyWithin(-by, 0, n + by);
    values.fill(undefined, 0, -by); ticks.fill(NONE, 0, -by);
  }
  if (dc) for (let r = 0; r < n; r += cols) {
    const a = dc > 0 ? r + cols - dc : r, b = dc > 0 ? r + cols : r - dc;
    values.fill(undefined, a, b);
    ticks.fill(NONE, a, b);
  }
}

function blankCells(job) {
  const n = job.cols * job.rows;
  job.values = new Array(n).fill(undefined);
  job.ticks = new Float64Array(n).fill(NONE);
  job.flags = new Uint8Array(n);
}

// Another size or zoom: carry over whatever was sampled at exactly the same place.
function transfer(job, prev) {
  blankCells(job);
  const s = job.stride, p = prev.stride;
  for (const i of job.order) {
    const c = i % job.cols, r = (i - c) / job.cols;
    let j = -1;
    if (s) {
      const pc = (job.x0 + c * s - prev.x0) / p, pr = (job.z0 + r * s - prev.z0) / p;
      if (pc >= 0 && pc < prev.cols && pr >= 0 && pr < prev.rows && Number.isInteger(pc) && Number.isInteger(pr)) j = pr * prev.cols + pc;
    } else {
      const pc = sliceColumn(prev, job.x0 - c * job.fx, job.z0 - c * job.fz), pr = prev.y0 - job.y0 + r;
      if (pc >= 0 && pr >= 0 && pr < prev.rows) j = pr * prev.cols + pc;
    }
    if (j < 0) continue;
    job.values[i] = prev.values[j];
    job.ticks[i] = prev.ticks[j];
    if (s === p || prev.flags[j] === STALE) job.flags[i] = prev.flags[j];
  }
}

/**
 * spec() is only built when `key` changes. Horizontal planes give { x0, z0, stride }; a vertical slice gives
 * { x0, z0, fx, fz } (column c is c steps against fx, fz) and y0, the height of its top row.
 * read(reader, x, z, y, c, partial, again) returns one value; `partial` is a value kept from another `level` by
 * adopt(), `again` says a finished cell is being refreshed. detail(...) returns true when the picture changed.
 */
export function samplePlane(id, dim, key, spec) {
  const tick = system.currentTick;
  const prev = jobs.get(id);
  if (prev?.key === key && prev.dim.id === dim.id) {
    if (prev.done && tick - prev.finished >= prev.refresh) plan(prev, tick);
  } else {
    const job = spec();
    const { cols, rows } = job;
    job.key = key;
    job.dim = dim;
    job.y0 ??= 0;
    job.order = order(cols, rows, job.shape, job.skip);
    job.dirty = [];
    job.base = null;
    job.whole = false;
    const reuse = prev?.kind === job.kind && prev.dim.id === dim.id;
    const dc = (job.x0 - prev?.x0) / job.stride, dr = (job.z0 - prev?.z0) / job.stride;
    if (!reuse) blankCells(job);
    else if (cols === prev.cols && rows === prev.rows && job.shape === prev.shape && job.stride === prev.stride &&
        (job.stride ? Number.isInteger(dc) && Number.isInteger(dr) : job.fx === prev.fx && job.fz === prev.fz && sliceSteps(job, prev) !== null)) {
      if (job.stride) shift(job, prev, dc, dr);
      else shift(job, prev, sliceSteps(job, prev), prev.y0 - job.y0);
      if (job.order.length < cols * rows) clip(job);
    } else transfer(job, prev);
    if (reuse && job.level !== prev.level) for (const i of job.order) {
      // A cell still waiting for its reads moves along too: what it already holds is tied to its height.
      if (job.values[i] == null || job.flags[i] === STALE) continue;
      job.flags[i] = PENDING;
      if (!job.adopt(job.values[i])) job.ticks[i] = NONE;
    }
    if (job.lookup) for (const i of job.order) if (job.ticks[i] === NONE) {
      const c = i % cols;
      const hit = job.lookup(job.x0 + c * job.stride, job.z0 + (i - c) / cols * job.stride);
      if (hit) { job.values[i] = hit; job.ticks[i] = hit.tick; job.flags[i] = PENDING; }
    }
    plan(job, tick);
    jobs.set(id, job);
  }
  advancePlane(id);
  return jobs.get(id);
}

function sliceSteps(job, prev) {
  const dx = job.x0 - prev.x0, dz = job.z0 - prev.z0;
  const k = -(dx * job.fx + dz * job.fz);
  return dx === -k * job.fx && dz === -k * job.fz ? k : null;
}

// Cells that slid outside a round or hexagonal window must not colour the ones that stay.
const outside = new Map();
function clip(job) {
  let out = outside.get(job.order);
  if (!out) {
    const inside = new Set(job.order);
    out = [];
    for (let i = 0; i < job.cols * job.rows; i++) if (!inside.has(i)) out.push(i);
    outside.set(job.order, out);
  }
  for (const i of out) { job.values[i] = undefined; job.ticks[i] = NONE; }
}
