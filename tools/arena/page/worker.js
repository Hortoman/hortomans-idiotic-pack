// Runs a fight ahead of the picture and sends it in pieces; or runs many without a picture and sends who won; or, when somebody plays, one tick for each tick the page asks for.
import { fight } from "./sim.js";
let job = 0, now; const rest = () => new Promise((r) => setTimeout(r));
export async function run(q, post) {
  if (q.step) { if (!now) return; if (q.hand) now.hand(q.hand); const part = []; let f; for (let i = 0; i < q.step && (f = now.tick()); i++) part.push(f); post({ part, result: now.result, over: !f, problems: now.problems.slice(0, 3) }); if (!f) now = undefined; return; }
  if (q.ask) { now?.[q.ask]?.(q.with); return; }
  const me = ++job; now = undefined; if (q.stop) return;
  if (q.live) { now = fight({ ...q.setup, live: true, immortal: q.immortal }, { seed: q.seed }); post({ live: true }); return; }
  if (q.many) { for (let i = 0; i < q.many; i++) { const F = fight({ ...q.setup, quiet: true }, { seed: q.seed + i }); let n = 0; while (!F.result) { F.tick(); if (++n % 400 === 0) { await rest(); if (me !== job) return; } } post({ one: F.result, i, many: q.many, seed: q.seed + i, problems: F.problems.slice(0, 3) }); } post({ ready: true }); return; }
  const F = fight(q.setup, { seed: q.seed }); let part = []; for (;;) { const f = F.tick(); if (f) part.push(f); if (part.length >= 40 || !f) { post({ part, result: F.result, over: !f, problems: F.problems.slice(0, 3) }); part = []; await rest(); if (me !== job) return; } if (!f) return; }
}
if (typeof WorkerGlobalScope !== "undefined" && self instanceof WorkerGlobalScope) { self.onmessage = (e) => run(e.data, (m) => self.postMessage(m)).catch((x) => self.postMessage({ error: String(x?.stack ?? x) })); self.postMessage({ hello: true }); }
