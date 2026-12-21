// FOR CLAUDE: read ../HANDOFF.md first. FORESKIN PAINTING (2.6.0): right click a WALL side with `qol:foreskin_painting` -> spawns the custom entity `qol:foreskin_painting` (a flat picture, see make_paintings.py)
// flat against that wall, centred on the clicked point, with a RANDOM one of the 7 pictures (`qol:v0`..`qol:v6` event -> `minecraft:variant`). Survival uses the item up. Punching the painting breaks it (loot table gives the item back).
// Vanilla painting variants cannot be added by an add-on (only overwritten), hence the entity. NOT TESTED IN GAME. Mock test: tests/paintings_test.mjs
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const PAINTING_ITEM = "qol:foreskin_painting", PAINTING_ENTITY = "qol:foreskin_painting", VARIANTS = 7, GAP = 0.03;
const lastUse = new Map();   // player id -> tick (the event can arrive twice for one click)

/** Where the painting goes. face = "North" | "South" | "East" | "West" (the clicked side of the block). `fl` = faceLocation (relative 0..1 in 1.17; an absolute value is accepted too). Returns undefined for floor / ceiling. */
export function placement(block, face, fl) {
  const f = String(face).toLowerCase(), b = block, rel = (v, base) => (v >= 0 && v <= 1 ? base + v : v);
  const y = rel(fl.y, b.y) - 0.5;   // feet = centre - 0.5: the 1-block hitbox is centred on the picture
  if (f === "north") return { x: rel(fl.x, b.x), y, z: b.z - GAP, yaw: 0 };
  if (f === "south") return { x: rel(fl.x, b.x), y, z: b.z + 1 + GAP, yaw: 0 };
  if (f === "west") return { x: b.x - GAP, y, z: rel(fl.z, b.z), yaw: 90 };
  if (f === "east") return { x: b.x + 1 + GAP, y, z: rel(fl.z, b.z), yaw: 90 };
  return undefined;
}

export function hang(player, block, face, fl) {
  const at = placement(block.location, face, fl);
  if (!at) { try { player.sendMessage("§7A painting needs a wall, not a floor or ceiling."); } catch {} return false; }
  const e = player.dimension.spawnEntity(PAINTING_ENTITY, { x: at.x, y: at.y, z: at.z });
  try { e.triggerEvent("qol:v" + Math.floor(Math.random() * VARIANTS)); } catch (err) { warnOnce("painting-variant", err); }
  try { e.setRotation({ x: 0, y: at.yaw }); } catch (err) { warnOnce("painting-rot", err); }
  return true;
}

export function initPaintings() {
  world.afterEvents.itemUseOn.subscribe((ev) => {
    try {
      const p = ev.source, item = ev.itemStack;
      if (!p || p.typeId !== "minecraft:player" || !item || item.typeId !== PAINTING_ITEM) return;
      const now = system.currentTick, last = lastUse.get(p.id);
      if (last !== undefined && now - last < 4) return; lastUse.set(p.id, now);
      if (!hang(p, ev.block, ev.blockFace, ev.faceLocation)) return;
      const g = String(p.getGameMode()).toLowerCase();
      if (g === "creative" || g === "spectator") return;
      const c = p.getComponent("minecraft:inventory").container, i = p.selectedSlotIndex, cur = c.getItem(i);
      if (cur && cur.typeId === PAINTING_ITEM) { if (cur.amount <= 1) c.setItem(i, undefined); else { cur.amount -= 1; c.setItem(i, cur); } }
    } catch (e) { warnOnce("paintings", e); }
  });
}
