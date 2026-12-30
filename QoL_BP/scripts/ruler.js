// What the loops of the pack cost, tick by tick, and how fast the world runs. Shown in /qol:diag. The map is inside. Not counted: answers to events (a hit, a tap), and the long jobs (harvest, anthill, zoo, trail).
// The clock counts whole milliseconds, so one tick says little; the average over a window is right.
import { system } from "@minecraft/server";

const WINDOW = 600;                       // ticks, 30 s: the figures cover the last 30 to 60 s
const SLOW = 10, OVER = 50;               // ms: a tick worth a look; a tick that makes the world late
const fresh = () => ({ sum: new Map(), ticks: [], began: Date.now(), first: system.currentTick ?? 0 });
let now, old, tick = -1, spent = 0, shot = null;

export function rulerReset() { now = old = undefined; tick = -1; spent = 0; shot = null; }

export function add(name, ms) {
  const t = system.currentTick ?? 0;
  now ??= fresh();
  if (t !== tick) {
    if (tick >= 0) { now.ticks.push(spent); if (shot && tick > shot.first) shot.ticks.push(spent); }
    if (t - now.first >= WINDOW) { old = { ...now, ended: Date.now(), last: t }; now = fresh(); }
    tick = t; spent = 0;
  }
  spent += ms;
  now.sum.set(name, (now.sum.get(name) ?? 0) + ms);
  if (shot && t > shot.first) shot.sum.set(name, (shot.sum.get(name) ?? 0) + ms);
}

// Wraps a function given to runInterval.
export const timed = (name, fn) => () => { const t = Date.now(); try { fn(); } finally { add(name, Date.now() - t); } };

// For a row of calls: each lap(name) books the time since the one before.
export function laps() {
  let t = Date.now();
  return (name) => { const n = Date.now(); add(name, n - t); t = n; };
}

const round = (v) => Math.round(v * 100) / 100;
// One stretch on its own, for a test: rulerStart(), and rulerStop() gives the same figures for what ran in between.
export function rulerStart() { shot = fresh(); }
export function rulerStop() { const s = shot; shot = null; return figures(s ? [s] : []); }

export const rulerSummary = () => figures([old, now].filter(Boolean));
function figures(both) {
  const ticks = both.flatMap((w) => w.ticks), n = ticks.length;
  if (!n) return { avgMs: 0, p95Ms: 0, maxMs: 0, slow: 0, over: 0, tps: 0, ticks: 0, top: [] };
  const sorted = [...ticks].sort((a, b) => a - b), sum = new Map();
  for (const w of both) for (const [k, v] of w.sum) sum.set(k, (sum.get(k) ?? 0) + v);
  const wall = Date.now() - both[0].began, gone = (system.currentTick ?? 0) - both[0].first;
  return {
    avgMs: round(ticks.reduce((a, b) => a + b, 0) / n), p95Ms: sorted[Math.min(n - 1, Math.floor(n * 0.95))], maxMs: sorted[n - 1],
    slow: ticks.filter((v) => v >= SLOW).length, over: ticks.filter((v) => v >= OVER).length,
    tps: wall > 0 ? Math.min(20, Math.round((gone / wall) * 10000) / 10) : 0, ticks: n,
    top: [...sum].filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([k, v]) => [k, round(v / n)]),
  };
}

// Counted when asked, never by itself.
export function loadedMobs(player) {
  try {
    const all = player.dimension.getEntities({ excludeTypes: ["minecraft:item", "minecraft:player", "minecraft:xp_orb", "minecraft:arrow"] }), o = player.location;
    return { all: all.length, near: all.filter((e) => { const p = e.location; return Math.hypot(p.x - o.x, p.y - o.y, p.z - o.z) <= 32; }).length };
  } catch { return { all: 0, near: 0 }; }
}
