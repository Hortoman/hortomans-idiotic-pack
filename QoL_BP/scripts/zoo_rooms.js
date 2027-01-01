// ONE ROOM OF A HOUSE beside the museum (insect house: zoo_bugs.js, gods and monsters: zoo_gods.js). The scene itself stands in zoo_dioramas.js, like every other; here is only where a room is and what holds it. Pure: no game.
// A house runs from its door to the south, like the museum's south wing, its middle at x = X. A room lies beside the walk (side 1 = west, -1 = east, u = z) or across its end (end: true, u = steps east of X, looking south).
// floor = a number of its own for each floor of each house: 9 and 8 insects, 7 and 6 gods. It keeps the names of the figures apart; what it means for people says `level`: 0 on the ground, -1 below.
import { DIORAMAS, cast, cell, stage, staged, backdrop } from "./zoo_dioramas.js";

/** g = the exhibit (zoo_catalog.js); front = where its low edge stands, back = the wall behind it, high = from floor to lintel. open: one of several in one cave, without walls or lintel of its own. mid: where its pedestal stands, if not in the middle. stand: how far before the sign the map puts a visitor. */
export function room(g, { X, side = 1, end, floor, level, u0, u1, front, back, y, high, open, stand = open ? 4 : 2, mid = Math.floor((u0 + u1) / 2) }) {
  const wing = end ? "basement" : "south", s = end ? 1 : side;
  const at = (u, v) => (end ? [X + u, v] : [X - s * v, u]), [ax, az] = at(u0, front), [bx, bz] = at(u1, back), [sx, sz] = at(mid, front - 1), [px, pz] = at(mid, front);
  const e = { ...g, X, wing, side: s, end: !!end, floor, level, open: !!open, stand, u0, u1, mid, front, back, y, high, still: true, water: false, shows: g.members.map((m) => m.id),
    x0: Math.min(ax, bx), x1: Math.max(ax, bx), z0: Math.min(az, bz), z1: Math.max(az, bz), face: end ? 2 : s > 0 ? 5 : 4, sign: { x: sx, y: y + 1, z: sz }, button: { x: px, y: y + 2, z: pz, top: true } };
  e.members = cast(e, front).map((m) => ({ ...m, spot: { x: m.spot.x + X, z: m.spot.z }, x0: e.x0, x1: e.x1 + 1, z0: e.z0, z1: e.z1 + 1 }));
  return e;
}
/** The groups of one house on its places, [ground floor, below]: first who has a place of his own in `halls`, then the others where there is room. Without a scene, no room. */
export function seat(groups, halls, places, X) {
  groups = groups.filter((g) => DIORAMAS[g.title]);
  const left = new Set(groups), spots = places.map((l) => [...l]), out = [];
  halls.forEach((names, k) => names.forEach((t, i) => { const g = groups.find((q) => q.title === t), at = spots[k]?.[i]; if (!g || !at) return; left.delete(g); spots[k][i] = undefined; out.push(room(g, { ...at, X })); }));
  for (const g of left) { const k = spots.findIndex((l) => l.some(Boolean)); if (k < 0) continue; const i = spots[k].findIndex(Boolean); out.push(room(g, { ...spots[k][i], X })); spots[k][i] = undefined; }
  return out;
}
const DARK = /^(night|cavern)$/, LIGHT = "light_block_15";
/** Walls, painted distance, scene and pedestal. look: { post, edge, foot } = the blocks of its corner posts and lintel, of the low edge, of the pedestal. rooms: all of the house, to see who stands beside whom. */
export function layRoom(box, e, rooms, look) {
  const D = DIORAMAS[e.title], { u0, u1, front, back, y, high, X, side: s } = e, W = u1 - u0 - 1, deep = back - front - 2, top = y + high;
  const part = (a, b, v0, v1, y0, y1, t) => { const q = e.end ? [X + a, v0, X + b, v1] : [X - s * v0, a, X - s * v1, b]; box(Math.min(q[0], q[2]), y0, Math.min(q[1], q[3]), Math.max(q[0], q[2]), y1, Math.max(q[1], q[3]), t); };
  const turned = (t) => (e.end ? t : t.replace('"pillar_axis"="x"', '"pillar_axis"="z"'));
  if (!e.open) for (const u of [u0, u1]) {                                                             // between two scenes the wall is painted calm and pale, as in the museum
    const next = rooms.find((x) => x !== e && x.floor === e.floor && x.side === s && x.end === e.end && (x.u0 === u || x.u1 === u)), dark = [e, next].filter(Boolean).every((x) => DARK.test(DIORAMAS[x.title].sky));
    part(u, u, front, back - 1, y + 1, top, dark ? "light_blue_terracotta" : "clay");
    for (const [a, b, h] of [[back - 3, back - 2, 3], [front + 3, back - 4, 2], [front + 1, front + 2, 1]]) part(u, u, a, b, y + 1, y + h, dark ? "cyan_terracotta" : "andesite");
    part(u, u, front, front, y + 1, top, look.post);
  }
  if (!e.open) backdrop((i, y0, y1, t) => part(u0 + i, u0 + i, back - 1, back - 1, y + y0, y + y1, t), W + 2, high, D.sky, D.far, u0, staged(D).pale);
  part(u0 + 1, u1 - 1, front, front, y + 1, y + 1, look.edge); if (!e.open) part(u0, u1, front, front, top, top, turned(look.post.includes("log") ? `${look.post} ["pillar_axis"="x"]` : look.post));
  for (let v = front + 2; v < back - 1; v += 4) part(u0 + 2, u1 - 2, v, v, y + Math.min(high - 1, 6), y + Math.min(high - 1, 6), LIGHT);     // seen by nobody, as in the museum
  const where = cell(e, front);
  stage(e.title, (x, v, x2, v2, y0, y1, t) => { const [ax, az] = where(x, v), [bx, bz] = where(x2, v2); box(X + Math.min(ax, bx), y + y0, Math.min(az, bz), X + Math.max(ax, bx), y + y1, Math.max(az, bz), turned(t)); }, W, deep, high);
  part(e.mid, e.mid, front, front, y + 1, y + 1, look.foot);
  box(e.sign.x, e.sign.y, e.sign.z, e.sign.x, e.sign.y, e.sign.z, `wall_sign ["facing_direction"=${e.face}]`);
  box(e.button.x, e.button.y, e.button.z, e.button.x, e.button.y, e.button.z, 'stone_button ["facing_direction"=1]');
}
