// ONE BLOW OUT OF THE OTHER (T59): `hammer_from_reap_r` is drawn to begin where the sweep has left off, so between the two nobody stands up straight. The clips: tools/hydra/attacks.py (FLOWS), tools/nyarlathotep/living/flows.py. Here: what may follow what, and when it does.
//   const NEXT = joined(MOVES, BODIES, SETS)      finds the joined clips by their names and gives each the facts of the blow it is
//   const flow = flowing(kit, NEXT, { most: { body: n }, odds: { body: 0..1 } })      flow(f, p) once a tick, from S.on.tick
export const base = (name) => name?.split("_from_")[0];
export function joined(MOVES, BODIES, SETS, bodies = Object.keys(MOVES)) {
  const NEXT = {};
  for (const b of bodies) {
    const N = NEXT[b] = {}, acts = BODIES[b].acts;
    for (const n of Object.keys(acts)) {
      const [to, from] = n.split("_from_"); if (!from) continue; (N[from] ??= []).push(n);
      const m = MOVES[b][to], off = acts[n].n - acts[to].n, on = (q) => [q[0] + off, q[1] + off, ...q.slice(2)];          // it is the same clip without its first ticks. Arms that close on whoever was just hit go after him a little: he has been thrown back
      MOVES[b][n] = { ...m, w: 0, cd: 0, cost: 0.6, far: undefined, when: undefined, flow: true, off, ...(m.grab ? { fit: { d: m.fit?.d ?? m.at[1] * 0.65, by: 0.22 } } : {}), ...(m.danger ? { danger: on(m.danger) } : m.strikes?.length ? { strikes: m.strikes.map(on) } : {}), ...(m.until ? { until: Math.max(2, m.until + off) } : {}) };
      if (SETS[b]?.[to]) SETS[b][n] = SETS[b][to];
    }
    for (const n of Object.keys(MOVES[b])) if (n.endsWith("_late") && N[n.slice(0, -5)]) N[n] = N[n.slice(0, -5)];
  } return NEXT;
}
/** The blow has gone by. Does the next one come out of it? After a hit nearly always; after a miss now and then, but never after one of the great blows: who has stepped out of that one has earned his turn */
export function flowing(K, NEXT, { most, odds, skip = () => false }) {
  const { moves: MOVES, bodies: BODIES } = K.S, ends = {}, end = (ph, n) => ends[ph + n] ??= ((m, a) => Math.max(...[...(m.danger ? [m.danger] : []), ...(m.strikes?.length ? m.strikes : a.hit ?? [a.danger ?? [0, -9]])].map((q) => q[1])) + 2)(MOVES[ph][n], BODIES[ph].acts[n]);
  return function flow(f, p) {
    if (f.mode !== "act" || !f.move) { f.flows = 0; return false; } const n = NEXT[f.ph]?.[base(f.move)]; if (!n || f.act !== f.move || f.held || !p || f.stage !== "fight" || skip(f) || f.t !== end(f.ph, f.move)) return false; if (!f.move.includes("_from_")) f.flows = 0;
    const hit = f.owed?.sure && f.owed.by === f.beganAt, q = hit ? f.owed.p : p, m0 = MOVES[f.ph][f.move]; if ((f.flows ?? 0) >= most[f.ph] + (hit ? 1 : 0) || !hit && (m0.heavy || Math.random() > odds[f.ph] * (1.35 - 0.7 * K.vigour(f)) || f.mem.breath <= 0)) return false;
    const s = K.see(f, q); if (Math.abs(s.a) > (hit ? 75 : 50)) return false; const can = n.filter((k) => { const m = MOVES[f.ph][k]; return s.d > m.at[0] - 1 && s.d < m.at[1] + (m.grab ? 1.6 : 0.8) && !(m.arm && f.mem.broken.has(m.arm)) && (K.S.on.favour?.(f, k, m, s, q) ?? 1) > 0; }); if (!can.length) return false;
    const to = hit ? f.owed.q.to : [], wish = can.filter((k) => to.includes(k) || to.includes(base(k))), list = wish.length ? wish : can, k = list[Math.floor(Math.random() * list.length)], from = f.move, c = f.flows ?? 0;
    f.owed = undefined; f.target = q.id; K.begin(f, k); f.flows = c + 1; f.mem.breath = Math.max(hit ? 1 : 0, f.mem.breath); if (hit) { f.chain_ = (f.chain_ ?? 0) + 1; K.S.on.chained?.(f, from, k, q); } return true;
  };
}
