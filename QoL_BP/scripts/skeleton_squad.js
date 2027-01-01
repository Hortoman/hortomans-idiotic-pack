// How several of them fight one (his order, 2027-01-01: "do their combat ai with groups in mind"). evil_skeleton.js still decides WHICH blow; this decides WHOSE TURN it is and WHERE everybody stands. One alone never comes here.
//  - Turns: with two after you one may strike, from three on two, from six on three. The others stand round you and wait. Whoever has your back needs no turn. So: keep turning, or get a wall behind you.
//  - Places: one keeps your eyes, the others run round you to the sides and behind. The spear stands a step further out and stabs past the others.
//  - One sets you up for the next: thrown off your feet by the Spare Arm, held by the ankle by the Legless, hit by a thrown weapon: the two nearest may strike at once, and they want the heavy one.
//  - Ranks: the highest sends the others first and watches, until one of them falls, he is hurt himself or it takes too long. If he falls, the rest go wild for six seconds.
//  - Nobody throws through a friend, and only one throws at a time. Those who wait may laugh, never all of them.
// plan() is pure and tried in tests/skeleton_squad_test.mjs. Mock only.
export const SQUAD = { call: 11, wake: [8, 28], heaps: [60, 110], ring: 4.1, spear: 2.9, hold: 60, pace: 0.125, crawl: 0.085, wild: 120, lead: 240, gap: 60 };
export const turns = (n) => (n < 2 ? 1 : n < 3 ? 1 : n < 6 ? 2 : 3);
/** Degrees round you, 0 is where the one who keeps your eyes stands. */
export const PLACES = { 2: [0, 150], 3: [0, 125, -125], 4: [0, 95, -95, 180], 5: [0, 70, -70, 145, -145], 6: [0, 60, -60, 120, -120, 180] };
const BUSY = new Set(["light", "up", "down"]), D = 180 / Math.PI, wrap = (a) => ((a % 360) + 540) % 360 - 180, bearing = (a, b) => Math.atan2(b.z - a.z, b.x - a.x) * D;
/** S: the minds after one foe: { m, s, ticket, struck, see, kind, rank, hurt 0..1 health }; G: what the group remembers: { since, wild, fell }. Writes k.ticket and k.plan { a, r, turn }. */
export function plan(S, foe, now, G = {}) {
  const n = S.length; if (n < 2) { for (const k of S) { k.plan = undefined; k.ticket = 0; } return G; }
  G.since ??= now; const top = S.reduce((a, b) => (b.rank > a.rank ? b : a)), leads = S.filter((k) => k.rank === top.rank).length === 1 && !G.fell && top.hurt > 0.7 && now - G.since < SQUAD.lead;
  const d = (k) => Math.hypot(k.m.location.x - foe.location.x, k.m.location.z - foe.location.z), behind = (k) => (k.see?.facing ?? 1) < 0.2;
  // whose turn
  for (const k of S) if (k.ticket && k.ticket <= now && !BUSY.has(k.s)) { k.ticket = 0; k.struck = now; }          // he had it and did nothing with it: the next one
  let free = turns(n) + ((G.wild ?? 0) > now ? 1 : 0) - S.filter((k) => (k.ticket ?? 0) > now || BUSY.has(k.s)).length;
  const worth = (k) => Math.min(120, now - (k.struck ?? G.since - 60)) - d(k) * 12 - (leads && k === top ? 400 : 0) - k.rank * 4 + (k.kind === 1 ? 10 : 0);
  for (const k of S.filter((k) => !((k.ticket ?? 0) > now) && !BUSY.has(k.s) && ["chase", "stalk"].includes(k.s) && d(k) < 7).sort((a, b) => worth(b) - worth(a))) { if (behind(k) && d(k) < 5) { k.ticket = now + 30; continue; } if (free > 0 && !(leads && k === top && n > 2)) { k.ticket = now + SQUAD.hold; free--; } }
  // who stands where: the places hang on the one who has your eyes, and who is nearest to a place gets it
  const eyes = S.includes(G.eyes) && valid(G.eyes) && (G.eyes.see?.facing ?? 1) > 0.5 ? G.eyes : S.reduce((a, b) => ((b.see?.facing ?? 0) > (a.see?.facing ?? 0) + 0.05 ? b : a)); G.eyes = eyes;
  const a0 = bearing(foe.location, eyes.m.location), want = (PLACES[n] ?? S.map((_, i) => i * 360 / n)).map((a) => a0 + a), left = S.filter((k) => k !== eyes); give(eyes, a0);
  const open = want.slice(1).sort((p, q) => Math.abs(wrap(q - a0)) - Math.abs(wrap(p - a0)));          // your back first
  for (const a of open) { if (!left.length) break; const k = left.reduce((x, y) => (cost(y, a) < cost(x, a) ? y : x)); left.splice(left.indexOf(k), 1); give(k, a); }
  function cost(k, a) { return Math.abs(wrap(bearing(foe.location, k.m.location) - a)) - (k.plan && Math.abs(wrap(k.plan.a - a)) < 40 ? 45 : 0) + (k.kind === 3 ? Math.abs(wrap(a - a0)) * 0.3 : 0); }          // he keeps his place if he can; one who crawls does not go far
  function give(k, a) { const turn = (k.ticket ?? 0) > now; k.plan = { a, turn, r: k.kind === 1 ? SQUAD.spear : turn ? 1.5 : SQUAD.ring }; }
  return G;
}
const valid = (k) => { try { return !!k?.m?.isValid; } catch { return false; } };
/** You are off your feet, held or struck from afar: the two nearest others strike now, and heavily. */
export function opened(S, by, foe, now) {
  const d = (k) => Math.hypot(k.m.location.x - foe.location.x, k.m.location.z - foe.location.z), L = S.filter((k) => k !== by && ["stalk", "chase"].includes(k.s) && d(k) < 6).sort((a, b) => d(a) - d(b)).slice(0, 2);
  for (const k of L) { k.ticket = now + 45; k.waited = Math.max(k.waited ?? 0, 75); k.lights = Math.max(k.lights ?? 0, 3); k.restTo = 0; } return L;
}
/** Does a friend stand in the way of what he wants to throw? */
export function lane(S, k, foe) {
  const a = k.m.location, b = foe.location, x = b.x - a.x, z = b.z - a.z, n = Math.hypot(x, z) || 1;
  return !S.some((o) => { if (o === k) return false; const p = o.m.location, t = ((p.x - a.x) * x + (p.z - a.z) * z) / n; return t > 0.5 && t < n - 0.3 && Math.abs(((p.x - a.x) * z - (p.z - a.z) * x) / n) < 0.75 && Math.abs(p.y - a.y) < 2; });
}
/** The way round you, never through you: a direction, or undefined when he is there. He comes nearer, he does not step back. */
export function way(k, see) {
  const q = k.plan, here = Math.atan2(-see.uz, -see.ux) * D, off = wrap(q.a - here); if (Math.abs(off) < 20) return undefined;
  const s = Math.sign(off), r = Math.max(q.r, 3.2), pull = Math.max(-0.4, Math.min(0.8, (see.d - r) * 0.5)), t = here / D;
  return { x: -Math.sin(t) * s - Math.cos(t) * pull, z: Math.cos(t) * s - Math.sin(t) * pull, far: Math.abs(off) };
}
