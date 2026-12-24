// FOR CLAUDE: read ../HANDOFF.md first. FITTING BUILDINGS TO THE GROUND (2.16.0, owner: "make it properly adapt to the terrain like villager villages"). Pure maths, no game API.
// Vanilla villages: each house keeps its own height, the ground is eased into its base (`beard_thin`) and paths follow the land (`terrain_matching`). Our towns are built by script, so this does the same.
export const REACH = 4;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
/** distance (in rings) from column (x, z) to a pad { x1, z1, x2, z2, g } */
export const ringOf = (p, x, z) => Math.max(p.x1 - x, x - p.x2, p.z1 - z, z - p.z2, 0);
/** The level the natural height `h` must become near these pads: flat on a pad, at most one block of step per ring around it, untouched further out. */
export function graded(pads, x, z, h, reach = REACH) {
  let near = [];
  for (const p of pads) { const r = ringOf(p, x, z); if (r === 0) return p.g; if (r <= reach) near.push([r, p.g]); }
  for (const [r, g] of near.sort((a, b) => b[0] - a[0])) h = clamp(h, g - r, g + r);   // the nearest pad has the last word
  return h;
}
/** The commands' boxes for one column whose surface moves from `from` to `to`: [y1, y2, id] bottom to top. `clearTo` = highest thing to remove (trees). */
export function column(from, to, top, under, clearTo = from) {
  const out = [];
  if (to > from) { if (to - 1 >= from) out.push([from, to - 1, under]); out.push([to, to, top]); }
  else if (to < from) out.push([to, to, top]);
  if (Math.max(from, clearTo) > to) out.push([to + 1, Math.max(from, clearTo), "air"]);
  return out;
}
/** Level of a building: the median ground of its footprint (`low` = the lower quarter: dug into a slope). */
export function levelOf(heights, low = false) { const a = [...heights].sort((p, q) => p - q); return a[Math.floor((a.length - 1) * (low ? 0.25 : 0.5))]; }
