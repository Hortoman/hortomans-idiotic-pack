// Crumbs in the floor of an anthill (the owner's answer, 2026-12-31: "in today's nests"): blocks of the colour of a room, dots on the main way, a line in its tunnel, the whole floor at its door.
// Worked out from the finished plan with a hash of its own, never with the plan's luck: the shape, the map and the records of older nests come out as they always did. A nest dug before this has none.
import { system } from "@minecraft/server";
import { nestCell } from "./anthill.js";
import { warnOnce } from "./util.js";

export const CRUMB = { garden: "moss_block", larva: "calcite", store: "red_terracotta", rubbish: "soul_soil" };
const REACH = 8;                                              // steps of the main way, on both sides of a tunnel, that carry a few dots
const luck = (x, y, z) => ((Math.imul(x, 40503) ^ Math.imul(y, 65497) ^ Math.imul(z, 28057)) >>> 0) % 997 / 997;

/** "x,y,z" -> block. Only the ground of ways; the floors of the rooms are not touched, for the cells stand on them. */
export function crumbsOf(plan) {
  const out = new Map(), key = (x, y, z) => `${x},${y},${z}`;
  const strew = (x, f, z, wide, share, type) => {
    for (let a = -wide; a <= wide; a++) for (let b = -wide; b <= wide; b++) for (const y of [f, f - 1]) {
      const under = key(x + a, y - 1, z + b);
      if (!plan.air.has(key(x + a, y, z + b)) || plan.air.has(under)) continue;
      if (!plan.floor.has(under) && !plan.decor.has(under) && !out.has(under) && luck(x + a, y, z + b) < share) out.set(under, "minecraft:" + type);
      break;
    }
  };
  for (const r of plan.rooms) {
    const type = CRUMB[r.type], line = plan.roads.find((q) => q.kind === r.type && q.k === r.k)?.line; if (!type || !line) continue;
    line.forEach(([x, y, z], i) => { const t = (i + 1) / line.length; strew(x, y, z, 2, t > 0.8 ? 1 : 0.12 + 0.6 * t, type); });
  }
  for (const r of plan.rooms) if (CRUMB[r.type]) for (let d = -REACH; d <= REACH; d++) {
    const k = r.k + d; if (k < 4 || k > plan.spiral.cells) continue;
    const [x, y, z] = nestCell(plan.spiral, k); strew(x, y, z, 1, 0.14 * (1 - Math.abs(d) / (REACH + 1)), CRUMB[r.type]);
  }
  return out;
}
export function layCrumbs(dim, plan) {
  system.runJob((function* () {
    let n = 0;
    for (const [k, type] of crumbsOf(plan)) {
      const [x, y, z] = k.split(",").map(Number);
      try { const b = dim.getBlock({ x, y, z }); if (b && b.typeId !== "minecraft:bedrock") b.setType(type); } catch (e) { warnOnce("crumbs", e); }
      if (++n % 40 === 0) yield;
    }
  })());
}
