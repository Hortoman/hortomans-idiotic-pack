// What any boss needs to choose its moves. Pure: no game calls, so it can be tried a million times in a test. The why: .synaptic/knowledge/building/boss-fights.md
// A move: { at: [from, to] blocks, w weight, cd ticks, behind: only for somebody at his back, far: an answer to one who stays away, heavy: long recovery, cost: breath, close: reaches who stands against his belly, when(see, mem) }

/** 1 inside the band, fading to 0 within `soft` blocks outside it */
export const band = (d, [a, b], soft = 1.6) => d < a ? Math.max(0, 1 - (a - d) / soft) : d > b ? Math.max(0, 1 - (d - b) / soft) : 1;
/** How likely each move is now. A move on cooldown is not forbidden, only rare; what he has just done he likes less. */
export function weights(moves, see, mem, now) {
  const out = {};
  for (const [name, m] of Object.entries(moves)) {
    if (m.behind ? !see.behind : see.behind && !m.any) continue;
    if (m.when && !m.when(see, mem)) continue;
    let w = m.w * band(see.d, m.far && see.away ? [m.at[0], m.at[1] + (m.stretch ?? 9)] : m.at, m.soft);          // who stays away is leapt after, even if one leap is not enough
    if (m.close && see.under) w = m.w * 5;                                          // who has been leaning on his belly for a while: the few blows that reach there
    if (now < (mem.ready?.[name] ?? 0)) w *= m.close && see.under ? 0.5 : m.far && see.away ? 0.3 : 0.05;
    const last = mem.last ?? [];
    if (last[0] === name && last[1] === name && last[2] === name) { if (!m.behind || m.tire) continue; w *= 0.5; }          // for his back he has only one or two: those may come again
    if (last[0] === name) w *= 0.15; else if (last[1] === name) w *= 0.5;
    if (m.far && see.away) w *= 3; if (m.all && see.behind) w *= 2.5;
    if (see.guard) w *= m.grabs ? 4 : m.heavy ? 1.6 : 0.6;                          // behind a shield: hands go round it, weight goes through it
    if (see.perch) w *= m.heavy ? 2 : 1;
    if (m.arm && mem.broken?.has(m.arm)) w *= 0.4;
    if (w > 0) out[name] = w;
  }
  return out;
}
export function draw(table, rnd = Math.random) {
  const e = Object.entries(table), sum = e.reduce((n, [, w]) => n + w, 0);
  if (!sum) return undefined;
  let r = rnd() * sum;
  for (const [name, w] of e) if ((r -= w) < 0) return name;
  return e[e.length - 1][0];
}
export function note(mem, name, m, now) {
  mem.last = [name, ...(mem.last ?? [])].slice(0, 3); (mem.ready ??= {})[name] = now + (m.cd ?? 60); mem.breath = (mem.breath ?? 0) - (m.cost ?? 1);
}
// ---- shapes
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const clamp = (x) => x < 0 ? 0 : x > 1 ? 1 : x;
export { mix, sub, dot };
/** The nearest points of two segments: { d, s along the first, t along the second }. */
export function near(p1, q1, p2, q2) {
  const u = sub(q1, p1), v = sub(q2, p2), w = sub(p1, p2), a = dot(u, u), e = dot(v, v), f = dot(v, w); let s, t;
  if (a < 1e-9 && e < 1e-9) { s = 0; t = 0; } else if (a < 1e-9) { s = 0; t = clamp(f / e); } else {
    const c = dot(u, w);
    if (e < 1e-9) { t = 0; s = clamp(-c / a); } else {
      const b = dot(u, v), k = a * e - b * b; s = k > 1e-9 ? clamp((b * f - c * e) / k) : 0; t = (b * s + f) / e;
      if (t < 0) { t = 0; s = clamp(-c / a); } else if (t > 1) { t = 1; s = clamp((b - c) / a); }
    }
  }
  const d = sub(mix(p1, q1, s), mix(p2, q2, t)); return { d: Math.sqrt(dot(d, d)), s, t };
}
/** Turns `from` towards `to`, both in degrees, by at most `by`. */
export function turn(from, to, by) { const d = angle(from, to); return from + Math.max(-by, Math.min(by, d)); }
export const angle = (a, b) => ((((b - a) % 360) + 540) % 360) - 180;          // right for any number of turns: yaw only ever counts on
