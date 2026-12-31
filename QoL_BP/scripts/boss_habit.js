// WHAT A BOSS LEARNS OF YOU. Pure: no game calls. One small book per player, written once for each blow that could have hit him, and forgotten again when he changes his ways.
//   const H = habits()
//   H.wind(id, { x, z }, yaw)            a blow begins: where the player stands, where the boss looks
//   H.move(id, { x, z }, t)              every tick of the wind-up, t ticks into it
//   H.blow(id, { x, z }, t, hit)         the blow falls: what did he do about it? t: length of the wind-up
//   H.struck(id, winding)                he hits the boss; winding: while a blow was already on its way (greed)
//   H.of(id) -> { side -1..1, back, in, early, greed: 0..1, n }        side: + is the boss's right
//   H.lead(id, sure) -> degrees          how far he turns towards the side you always take. 0 until he is sure, and only half of the time: every habit has an answer that comes late and not always
//   H.like(id, m) -> factor on the weight of a move with these marks: slow (begins like another and falls later), far or road (goes after you), close, any
export const LEARN = { sure: 0.5, from: 3, keep: 0.72, turn: 11, half: 0.5 };
export function habits(rnd = Math.random) {
  const book = new Map(), get = (id) => { let b = book.get(id); if (!b) book.set(id, b = { side: 0, back: 0, in: 0, early: 0, greed: 0, n: 0 }); return b; }, ease = (b, k, v) => { b[k] = b[k] * LEARN.keep + v * (1 - LEARN.keep); }; let guess = false;
  return {
    wind(id, l, yaw) { const r = yaw * Math.PI / 180, b = get(id); b.at = { x: l.x, z: l.z, fx: -Math.sin(r), fz: Math.cos(r) }; b.off = undefined; guess = rnd() < LEARN.half; },
    move(id, l, t) { const b = book.get(id); if (b?.at && b.off === undefined && Math.hypot(l.x - b.at.x, l.z - b.at.z) > 0.9) b.off = t; },
    blow(id, l, t, hit) {
      const b = book.get(id); if (!b?.at) return; const x = l.x - b.at.x, z = l.z - b.at.z, on = x * b.at.fx + z * b.at.fz, side = x * -b.at.fz + z * b.at.fx, d = Math.hypot(x, z); b.at = undefined; b.n++;
      ease(b, "side", d > 1.1 && Math.abs(side) > Math.abs(on) * 0.7 ? Math.sign(side) : 0); ease(b, "back", d > 1.1 && on > Math.abs(side) ? 1 : 0); ease(b, "in", d > 0.8 && -on > Math.abs(side) ? 1 : 0); ease(b, "early", b.off !== undefined && b.off < t * 0.45 && !hit ? 1 : 0); ease(b, "greed", 0);
    },
    struck(id, winding) { const b = get(id); if (winding) ease(b, "greed", 1); },
    of: (id) => book.get(id) ?? { side: 0, back: 0, in: 0, early: 0, greed: 0, n: 0 },
    lead(id) { const b = book.get(id); return !b || !guess || b.n < LEARN.from || Math.abs(b.side) < LEARN.sure ? 0 : b.side * LEARN.turn; },
    like(id, m) { const b = book.get(id); if (!b || b.n < LEARN.from) return 1; let k = 1; if (m.slow) k *= 1 + 1.6 * b.early; if (m.far || m.road) k *= 1 + 0.9 * b.back; if (m.close) k *= 1 + 0.9 * b.in; if (m.quick) k *= 1 + 1.1 * b.greed; return k; },
    forget: (id) => { book.delete(id); },
  };
}
