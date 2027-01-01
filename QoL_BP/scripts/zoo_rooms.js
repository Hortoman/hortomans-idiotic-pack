// ONE ROOM OF A HOUSE of the museum island (the hall: zoo_museum.js, insect house: zoo_bugs.js, gods and monsters: zoo_gods.js). The scene itself stands in zoo_dioramas.js; here is only where a room is and what holds it. Pure: no game.
// A house runs from its door to the south, its middle at x = X. A room lies beside the walk (side 1 = west, -1 = east, u = z) or across its end (end: true, u = steps east of X, looking south).
// Whoever comes in by the door has the rooms of the east side coming from his left, as the scenes are written; those of the west side are mirrored.
// floor = a number of its own for each part of a house: 5 the hall, 9 insects, 7 and 6 gods. It keeps the names of the figures apart; what it means for people says `level`: 0 on the ground, -1 below.
import { DIORAMAS, cast, cell, stage, staged, backdrop } from "./zoo_dioramas.js";

/** house, title; front = where its low edge stands, back = the wall behind it, high = from floor to lintel. open: one of several in one cave, without walls or lintel of its own. stand: how far before the low edge the map puts a visitor, at the middle of the scene (`eye`); the pedestal (`mid`) stands near the corner he comes from, so that it hides nobody. */
export function room({ house, title, X, side = 1, end, floor, level = 0, u0, u1, front, back, y, high, open, stand = 4 }) {
  const D = DIORAMAS[title], wing = end ? "end" : "south", s = end ? 1 : side, mirror = !end && s > 0;
  const at = (u, v) => (end ? [X + u, v] : [X - s * v, u]), place = cell({ wing, side: s, u0, u1, mirror }, front);
  const post = (x) => { const [a, b] = place(x, -2), [c, d] = place(x, -1); return { sign: { x: X + a, y: y + 1, z: b }, foot: { x: X + c, z: d } }; };
  const mid = post(D.mid ?? 2), [ex, ez] = place(D.eye ?? (u1 - u0 - 1) >> 1, -1 - stand), [ax, az] = at(u0, front), [bx, bz] = at(u1, back);
  const e = { title, house, X, wing, side: s, end: !!end, mirror, floor, level, open: !!open, view: { x: X + ex + 0.5, z: ez + 0.5 }, u0, u1, front, back, y, high, still: true,
    x0: Math.min(ax, bx), x1: Math.max(ax, bx), z0: Math.min(az, bz), z1: Math.max(az, bz), face: end ? 2 : s > 0 ? 5 : 4, sign: mid.sign, button: { ...mid.foot, y: y + 2, top: true },
    labels: (D.labels ?? []).map(([x, t]) => ({ title: t, ...post(x) })) };
  e.members = cast(e, front).map((m) => ({ ...m, spot: { x: m.spot.x + X, z: m.spot.z }, x0: e.x0, x1: e.x1 + 1, z0: e.z0, z1: e.z1 + 1 }));
  e.shows = [...new Set(e.members.map((m) => m.alive))];
  return e;
}
const DARK = /^(night|cavern)$/, LIGHT = "light_block_15";
/** Walls, painted distance, scene, pedestal and plates. look: { post, edge, foot } = the blocks of its corner posts and lintel, of the low edge, of the pedestal. rooms: all of the house, to see who stands beside whom. */
export function layRoom(box, e, rooms, look) {
  const D = DIORAMAS[e.title], { u0, u1, front, back, y, high, X, side: s } = e, W = u1 - u0 - 1, deep = back - front - 2, top = y + high;
  const part = (a, b, v0, v1, y0, y1, t) => { const q = e.end ? [X + a, v0, X + b, v1] : [X - s * v0, a, X - s * v1, b]; box(Math.min(q[0], q[2]), y0, Math.min(q[1], q[3]), Math.max(q[0], q[2]), y1, Math.max(q[1], q[3]), t); };
  const turned = (t) => (e.end ? t : t.replace('"pillar_axis"="x"', '"pillar_axis"="z"'));
  if (!e.open) for (const u of [u0, u1]) {                                                             // between two scenes the wall is painted calm and pale
    const next = rooms.find((x) => x !== e && x.floor === e.floor && x.side === s && x.end === e.end && (x.u0 === u || x.u1 === u)), dark = [e, next].filter(Boolean).every((x) => DARK.test(DIORAMAS[x.title].sky));
    part(u, u, front, back - 1, y + 1, top, dark ? "light_blue_terracotta" : "clay");
    for (const [a, b, h] of [[back - 3, back - 2, 3], [front + 3, back - 4, 2], [front + 1, front + 2, 1]]) part(u, u, a, b, y + 1, y + h, dark ? "cyan_terracotta" : "andesite");
    part(u, u, front, front, y + 1, top, look.post);
  }
  if (!e.open) backdrop((i, y0, y1, t) => part(u0 + i, u0 + i, back - 1, back - 1, y + y0, y + y1, t), W + 2, high, D.sky, D.far, u0, staged(D).pale);
  part(u0 + 1, u1 - 1, front, front, y + 1, y + 1, look.edge); if (!e.open) part(u0, u1, front, front, top, top, turned(look.post.includes("log") ? `${look.post} ["pillar_axis"="x"]` : look.post));
  for (let v = front + 2; v < back - 1; v += 4) part(u0 + 2, u1 - 2, v, v, y + Math.min(high - 1, 7), y + Math.min(high - 1, 7), LIGHT);     // seen by nobody
  const where = cell(e, front);
  stage(e.title, (x, v, x2, v2, y0, y1, t) => { const [ax, az] = where(x, v), [bx, bz] = where(x2, v2); box(X + Math.min(ax, bx), y + y0, Math.min(az, bz), X + Math.max(ax, bx), y + y1, Math.max(az, bz), turned(t)); }, W, deep, high);
  box(e.sign.x, y + 5, e.sign.z, e.sign.x, y + 5, e.sign.z, LIGHT);
  for (const q of [e.button, ...e.labels.map((l) => l.foot)]) box(q.x, y + 1, q.z, q.x, y + 1, q.z, look.foot);
  for (const q of [e, ...e.labels]) box(q.sign.x, q.sign.y, q.sign.z, q.sign.x, q.sign.y, q.sign.z, `wall_sign ["facing_direction"=${e.face}]`);
  box(e.button.x, e.button.y, e.button.z, e.button.x, e.button.y, e.button.z, 'stone_button ["facing_direction"=1]');
}
