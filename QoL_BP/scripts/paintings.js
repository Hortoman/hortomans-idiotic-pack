// FOR CLAUDE: read ../HANDOFF.md first. FORESKIN PAINTING. 2.7.0 REDESIGN (owner: "the painting does not trigger on the wall ... research better"): the ITEM places the entity ITSELF (`minecraft:entity_placer`
// in items/foreskin_painting.json: the game consumes the item and spawns `qol:foreskin_painting` in the block in front of the clicked face, like a spawn egg) and the entity picks one of the 7 pictures by
// itself (`minecraft:entity_spawned` + `randomize` in the entity). 2.6.0 relied on `afterEvents.itemUseOn`, which never fired. This script only does what data cannot:
// (1) SNAP: a new painting looks at its 4 side neighbours, takes the solid one (ties: the one the nearest player looks at), moves flush against that wall and turns parallel to it. No wall (floor / ceiling click, air):
//     the painting is removed and the item is dropped back. The supporting block is remembered (dynamic property `qol:wall`).
// (2) POP OFF: every 2 s the paintings near players check their wall; if it is gone the painting drops as an item (like vanilla, and like the CurseForge painting add-ons do).
// NOT TESTED IN GAME. Mock test: tests/paintings_test.mjs
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const PAINTING_ITEM = "qol:foreskin_painting", PAINTING_ENTITY = "qol:foreskin_painting", VARIANTS = 7, GAP = 0.03;
const DIRS = [{ dx: 0, dz: -1, name: "north" }, { dx: 0, dz: 1, name: "south" }, { dx: 1, dz: 0, name: "east" }, { dx: -1, dz: 0, name: "west" }];

const solid = (b) => { try { if (!b) return false; if (b.isAir || b.isLiquid) return false; return b.isSolid === undefined ? true : !!b.isSolid; } catch { return false; } };

/** Which side has the wall? `cell` = block coordinates of the painting's block, `look` = view direction of the nearest player (optional). Returns the DIRS entry or undefined. */
export function pickWall(dim, cell, look) {
  const found = DIRS.filter((d) => solid(dim.getBlock({ x: cell.x + d.dx, y: cell.y, z: cell.z + d.dz })));
  if (!found.length) return undefined;
  if (found.length === 1 || !look) return found[0];
  return found.reduce((a, b) => (b.dx * look.x + b.dz * look.z > a.dx * look.x + a.dz * look.z ? b : a));
}

// Picture sizes in blocks [width, height], variant 0..6 (= models/entity/qol_painting_N.geo.json; the test compares them).
export const DIMS = [[3, 4], [2.25, 4], [4, 4], [3, 4], [4, 3], [3, 4], [3, 4]];

/** 2.8.1 (owner test: "clipping into blocks, a bit of a yaw issue"): the picture is much bigger than its 1 block hitbox, so find where the WHOLE rectangle goes.
 *  Rules: the air layer in front of the wall must be free everywhere the picture covers (nothing may poke through it), the clicked wall block stays covered, and among the free spots the one with the most
 *  wall behind it wins (then the one closest to being centred on the click). Returns { x, y, z, yaw, support: ["x,y,z"] } (y = entity feet: the model is centred 0.5 above them), or undefined if nowhere fits. */
export function plan(dim, cell, wall, [W, H]) {
  const alongX = wall.dz !== 0, lat0 = alongX ? cell.x : cell.z, rows = Math.ceil(H), ideal = -Math.floor((rows - 1) / 2);
  const at = (lat, y, back) => (alongX ? { x: lat, y, z: cell.z + (back ? wall.dz : 0) } : { x: cell.x + (back ? wall.dx : 0), y, z: lat });
  let best;
  for (let shift = -2; shift <= 2; shift++) {
    const centre = lat0 + 0.5 + shift, from = Math.floor(centre - W / 2 + 1e-6), to = Math.floor(centre + W / 2 - 1e-6);
    if (lat0 < from || lat0 > to) continue;
    for (let t = -(rows - 1); t <= 0; t++) {
      let free = true; const support = []; let cells = 0;
      for (let y = cell.y + t; free && y < cell.y + t + rows; y++) for (let lat = from; lat <= to; lat++) {
        const front = dim.getBlock(at(lat, y, false));
        if (!front || solid(front)) { free = false; break; }
        cells++; const b = at(lat, y, true); if (solid(dim.getBlock(b))) support.push(`${b.x},${b.y},${b.z}`);
      }
      if (!free) continue;
      const score = (support.length / cells) * 100 - Math.abs(shift) * 3 - Math.abs(t - ideal);
      if (!best || score > best.score) best = { score, centre, bottom: cell.y + t, support };
    }
  }
  if (!best) return undefined;
  const y = best.bottom + H / 2 - 0.5, depth = 0.5 - GAP;
  return alongX ? { x: best.centre, y, z: cell.z + 0.5 + wall.dz * depth, yaw: 0, support: best.support }
                : { x: cell.x + 0.5 + wall.dx * depth, y, z: best.centre, yaw: 90, support: best.support };
}

function giveBack(dim, at) { try { dim.spawnItem(new ItemStack(PAINTING_ITEM, 1), at); } catch (e) { warnOnce("painting-giveback", e); } }

// The yaw is put back a few times: the game may still turn a freshly placed entity toward the player who placed it (hypothesis for the "yaw issue").
function square(ent, x, y, z, yaw) {
  try { ent.teleport({ x, y, z }, { rotation: { x: 0, y: yaw } }); } catch (e) { warnOnce("painting-teleport", e); }
  try { ent.setRotation({ x: 0, y: yaw }); } catch {}
}

export function onSpawn(ent, tries = 0) {
  const variant = (() => { try { return ent.getComponent("minecraft:variant")?.value; } catch { return undefined; } })();
  if (variant === undefined && tries < 4) { system.runTimeout(() => onSpawn(ent, tries + 1), 2); return undefined; }   // the random picture is applied by the game just after the spawn
  const dim = ent.dimension, l = ent.location, cell = { x: Math.floor(l.x), y: Math.floor(l.y + 0.01), z: Math.floor(l.z) };
  let look, player; try { let best = 8; for (const p of dim.getPlayers({ location: l, maxDistance: 8 })) { const d = Math.hypot(p.location.x - l.x, p.location.z - l.z); if (d < best) { best = d; player = p; look = p.getViewDirection(); } } } catch {}
  const back = (why) => { giveBack(dim, { x: cell.x + 0.5, y: cell.y + 0.5, z: cell.z + 0.5 }); try { ent.remove(); } catch {} if (why) { try { player?.sendMessage(why); } catch {} } return false; };
  const wall = pickWall(dim, cell, look);
  if (!wall) return back();
  const size = DIMS[variant ?? 0] ?? DIMS[0], at = plan(dim, cell, wall, size);
  if (!at) return back(`§7No room for this picture there: it needs ${size[0]} x ${size[1]} blocks of free air in front of the wall.`);
  square(ent, at.x, at.y, at.z, at.yaw);
  try { ent.setDynamicProperty("qol:wall", at.support.join(";")); ent.setDynamicProperty("qol:yaw", at.yaw); } catch {}
  for (const d of [2, 10]) system.runTimeout(() => { try { if (ent.isValid !== false) square(ent, at.x, at.y, at.z, at.yaw); } catch {} }, d);
  return true;
}

export function initPaintings() {
  world.afterEvents.entitySpawn.subscribe((ev) => {
    try { const e = ev.entity; if (e && e.typeId === PAINTING_ENTITY && e.getDynamicProperty("qol:wall") === undefined) onSpawn(e); } catch (err) { warnOnce("paintings", err); }
  });
}

// every 2 s: a painting whose wall is gone pops off and drops its item
export function paintingsTick(tick) {
  if (tick % 40 !== 0) return;
  try {
    for (const p of world.getAllPlayers()) for (const e of p.dimension.getEntities({ type: PAINTING_ENTITY, location: p.location, maxDistance: 48 })) {
      const w = e.getDynamicProperty("qol:wall"); if (typeof w !== "string") continue;
      const gone = w.split(";").filter(Boolean).some((c) => { const [x, y, z] = c.split(",").map(Number), b = e.dimension.getBlock({ x, y, z }); return b && !solid(b); });
      const yaw = e.getDynamicProperty("qol:yaw"); try { if (typeof yaw === "number" && Math.abs(e.getRotation().y - yaw) > 0.5) e.setRotation({ x: 0, y: yaw }); } catch {}
      if (gone) { giveBack(e.dimension, { x: e.location.x, y: e.location.y + 0.5, z: e.location.z }); try { e.remove(); } catch {} }
    }
  } catch (err) { warnOnce("paintings-tick", err); }
}
