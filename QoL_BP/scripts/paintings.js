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

/** Where the painting goes: the middle of its cell, pushed to the wall side. y = the cell's floor (the 1 block hitbox sits in the cell). yaw 0 for a north / south wall, 90 for east / west. */
export function snapped(cell, wall) {
  return { x: cell.x + 0.5 + wall.dx * (0.5 - GAP), y: cell.y, z: cell.z + 0.5 + wall.dz * (0.5 - GAP), yaw: wall.dx ? 90 : 0 };
}

function giveBack(dim, at) { try { dim.spawnItem(new ItemStack(PAINTING_ITEM, 1), at); } catch (e) { warnOnce("painting-giveback", e); } }

export function onSpawn(ent) {
  const dim = ent.dimension, l = ent.location, cell = { x: Math.floor(l.x), y: Math.floor(l.y + 0.01), z: Math.floor(l.z) };
  let look; try { let best = 8; for (const p of dim.getPlayers({ location: l, maxDistance: 8 })) { const d = Math.hypot(p.location.x - l.x, p.location.z - l.z); if (d < best) { best = d; look = p.getViewDirection(); } } } catch {}
  const wall = pickWall(dim, cell, look);
  if (!wall) { giveBack(dim, { x: cell.x + 0.5, y: cell.y + 0.5, z: cell.z + 0.5 }); try { ent.remove(); } catch {} return false; }
  const at = snapped(cell, wall);
  try { ent.teleport({ x: at.x, y: at.y, z: at.z }, { rotation: { x: 0, y: at.yaw } }); } catch (e) { warnOnce("painting-teleport", e); }
  try { ent.setRotation({ x: 0, y: at.yaw }); } catch {}
  try { ent.setDynamicProperty("qol:wall", `${cell.x + wall.dx},${cell.y},${cell.z + wall.dz}`); } catch {}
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
      const [x, y, z] = w.split(",").map(Number), b = e.dimension.getBlock({ x, y, z });
      if (b && !solid(b)) { giveBack(e.dimension, { x: e.location.x, y: e.location.y + 0.5, z: e.location.z }); try { e.remove(); } catch {} }
    }
  } catch (err) { warnOnce("paintings-tick", err); }
}
