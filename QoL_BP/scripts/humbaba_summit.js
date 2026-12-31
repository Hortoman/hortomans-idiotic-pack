// THE SUMMIT OF BABEL, as Humbaba needs it (T11; his order of 2026-12-30): a pentagram with his post on one point and a fire on each of the other four, and behind every fire an altar with an item frame.
// Laid by the script and not by the tower's generator, so that a tower that stands already gets it too, and the zoo's court and the cheat can borrow it. Only blocks the game has. NOT TESTED IN GAME.
import { warnOnce } from "./util.js";
import { cmd } from "./boss_kit.js";

export const R = 11, POST_HIGH = 13, COLD = "minecraft:red_nether_brick", LIT = "minecraft:redstone_block", FRAME = "minecraft:frame";
/** The five points, from the middle. 0 is his post (north), 1 to 4 the fires, going round by east. */
export const points = (r = R) => { const turned = turns(r); r = size(r); return [0, 1, 2, 3, 4].map((i) => { const x = Math.round(Math.sin(i * 0.4 * Math.PI) * r) + 0, z = Math.round(-Math.cos(i * 0.4 * Math.PI) * r) + 0; return [[x, z], [-z + 0, x], [-x + 0, -z + 0], [z, -x + 0]][turned]; }); };
/** A radius can carry quarter turns, 100 for each: 109 is a star of 9 with his post east (he looks west), 309 with his post west. Plain numbers: post north, he looks south */
export const size = (r) => r % 100, turns = (r) => Math.floor(r / 100) % 4;
/** The altar behind fire i: its stone, and the frame on the side that looks at the middle (`face`: the way it looks, as the game counts: 2 north, 3 south, 4 west, 5 east). */
export function altar(i, r = R) {
  const [x, z] = points(r)[i], k = (size(r) + 3.4) / Math.hypot(x, z), a = Math.round(x * k), b = Math.round(z * k), [dx, dz, face] = Math.abs(a) > Math.abs(b) ? [-Math.sign(a), 0, a > 0 ? 4 : 5] : [0, -Math.sign(b), b > 0 ? 2 : 3];
  return { x: a, z: b, dx, dz, face, frame: { x: a + dx, z: b + dz } };
}
/** What runs out of point i: the near halves of its two lines, cell after cell. Two points together have the whole line between them. */
export function rays(i, r = R) {
  const P = points(r); return [2, 3].map((k) => { const [x0, z0] = P[i], [x1, z1] = P[(i + k) % 5], n = Math.max(Math.abs(x1 - x0), Math.abs(z1 - z0)), out = []; for (let q = 1; q <= Math.ceil(n / 2); q++) out.push([Math.round(x0 + (x1 - x0) * q / n), Math.round(z0 + (z1 - z0) * q / n)]); return out; });
}
const ring = (r) => { const s = new Set(); for (let a = 0; a < 360; a += 1.5) s.add(`${Math.round(Math.sin(a * Math.PI / 180) * r)},${Math.round(Math.cos(a * Math.PI / 180) * r)}`); return [...s].map((k) => k.split(",").map(Number)); };

/** c: the block in the middle, one above the floor. o: r, altars, wood, was (a list that gets what stood there: undo). Everything cold. */
export function lay(dim, c, o = {}) {
  const r = o.r ?? R, P = points(r), wood = o.wood ?? "minecraft:pale_oak_log";
  const put = (x, y, z, type, states) => { try { const at = { x: c.x + x, y: c.y + y, z: c.z + z }, b = dim.getBlock(at); if (!b) return; if (o.was) o.was.push([at.x, at.y, at.z, b.typeId]); if (states) cmd(dim, `setblock ${at.x} ${at.y} ${at.z} ${type.replace("minecraft:", "")} ${states}`); else if (b.typeId !== type) b.setType(type); } catch (e) { warnOnce("summit-put", e); } };
  if (!o.was) {                                                                    // a tower from before: the post stood in the middle, and the fires on a cross
    for (let y = 0; y < POST_HIGH + 1; y++) try { const b = dim.getBlock({ x: c.x, y: c.y + y, z: c.z }); if (b && !b.isAir) b.setType("minecraft:air"); } catch {}
    for (const [x, z] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1], [5, 0], [-5, 0], [0, 5], [0, -5]]) cmd(dim, `setblock ${c.x + x} ${c.y} ${c.z + z} air`);
  }
  for (const [x, z] of ring(size(r))) put(x, -1, z, "minecraft:polished_blackstone_bricks");
  // his post, on the northern point, with a foot of stairs, and two horns of black stone behind it
  const [px, pz] = P[0]; put(px, -1, pz, "minecraft:chiseled_nether_bricks"); for (let y = 0; y < POST_HIGH; y++) put(px, y, pz, wood);
  for (const [dx, dz, w] of [[1, 0, 1], [-1, 0, 0], [0, 1, 3], [0, -1, 2]]) put(px + dx, 0, pz + dz, "minecraft:polished_blackstone_brick_stairs", `["weirdo_direction"=${w}]`);
  for (const [dx, dz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) put(px + dx, 0, pz + dz, "minecraft:polished_blackstone_brick_slab", "[]");
  if (o.altars !== false) for (const s of [-1, 1]) [4, 4, 4, 4, 4, 4, 3, 3, 3, 2].forEach((x, y) => put(px + s * x, y, pz - 2, y === 6 ? "minecraft:gilded_blackstone" : y > 7 ? "minecraft:bone_block" : "minecraft:polished_blackstone_bricks"));
  for (let i = 1; i < 5; i++) {
    const [x, z] = P[i]; for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) put(x + dx, -1, z + dz, "minecraft:polished_blackstone_bricks");
    put(x, -1, z, "minecraft:chiseled_nether_bricks"); put(x, 0, z, "minecraft:campfire", '["extinguished"=true]');
    if (o.altars === false) continue; const a = altar(i, r), sx = a.dz ? 1 : 0, sz = a.dx ? 1 : 0;
    ["polished_blackstone_bricks", "chiseled_polished_blackstone", "polished_blackstone_bricks"].forEach((t, y) => put(a.x, y, a.z, "minecraft:" + t));
    for (const s of [-1, 1]) { put(a.x + sx * s, 0, a.z + sz * s, "minecraft:polished_blackstone_brick_wall"); put(a.x + sx * s, 1, a.z + sz * s, "minecraft:soul_lantern"); }
    put(a.x, 3, a.z, "minecraft:bone_block"); if (o.was) o.was.push([c.x + a.frame.x, c.y + 1, c.z + a.frame.z, dim.getBlock({ x: c.x + a.frame.x, y: c.y + 1, z: c.z + a.frame.z })?.typeId ?? "minecraft:air"]); frame(dim, c, i, r);
  }
  for (let i = 0; i < 5; i++) for (const w of rays(i, r)) for (const [x, z] of w) put(x, -1, z, COLD);
}
/** A new, empty frame: whatever hung in the old one is gone with it. */
export function frame(dim, c, i, r = R) { const a = altar(i, r), at = `${c.x + a.frame.x} ${c.y + 1} ${c.z + a.frame.z}`; cmd(dim, `setblock ${at} air`); cmd(dim, `setblock ${at} frame ["facing_direction"=${a.face}]`); }
export const framed = (dim, c, i, r = R) => { const a = altar(i, r); try { const b = dim.getBlock({ x: c.x + a.frame.x, y: c.y + 1, z: c.z + a.frame.z }); return !b || /frame/.test(b.typeId); } catch { return true; } };
export const fire = (dim, c, i, on, r = R) => { const [x, z] = points(r)[i]; cmd(dim, `setblock ${c.x + x} ${c.y} ${c.z + z} campfire ["extinguished"=${!on}]`); };
/** The lines out of point i, lit (or cold again) from cell `a` up to cell `b`. Returns the places of the running end. */
export function run(dim, c, i, a, b, on = true, r = R) {
  const ends = []; for (const w of rays(i, r)) for (let q = a; q < Math.min(b, w.length); q++) { const [x, z] = w[q], at = { x: c.x + x, y: c.y - 1, z: c.z + z }; try { dim.getBlock(at)?.setType(on ? LIT : COLD); } catch (e) { warnOnce("summit-run", e); } if (q === Math.min(b, w.length) - 1) ends.push({ x: at.x + 0.5, y: at.y + 1.1, z: at.z + 0.5 }); }
  return ends;
}
export const length = (r = R) => Math.max(...rays(0, r).map((w) => w.length), ...rays(1, r).map((w) => w.length));
/** Puts back what lay() took away, Returns what could not be reached (its chunk is asleep). */
export function undo(dim, was) {
  const left = [], seen = new Set(), all = []; for (const q of was) { const k = q.slice(0, 3).join(); if (!seen.has(k)) { seen.add(k); all.push(q); } }
  const soft = (q) => { try { return /frame|lantern/.test(dim.getBlock({ x: q[0], y: q[1], z: q[2] })?.typeId ?? "") ? 1 : 0; } catch { return 0; } };          // what hangs or stands on something goes first, or it falls down as an item
  for (const q of all.map((v) => [v, soft(v)]).sort((m, n) => n[1] - m[1] || n[0][1] - m[0][1]).map((v) => v[0])) { let b; try { b = dim.getBlock({ x: q[0], y: q[1], z: q[2] }); } catch {} if (!b) { left.push(q); continue; } try { b.setType(q[3]); } catch (e) { warnOnce("summit-undo", e); } }
  return left;
}
