import { world, system } from "@minecraft/server";
import { getCfg } from "./config.js";
import { warnOnce } from "./util.js";

// Chest dump. Bedrock scripts can't add a button to the chest screen, so this is run from the QoL menu (one-off, every
// container within reach) or by sneaking with an empty hand on one container (optional setting). See dumpMatching.
const BOX = /(^|_)(chest|barrel|shulker_box)$/;
const isBox = (id) => BOX.test(id.replace("minecraft:", "")) && !/ender_chest/.test(id);

const containerOf = (b) => { try { return b?.getComponent("minecraft:inventory")?.container; } catch { return undefined; } };

// The container you look at, else the nearest one within 5 blocks.
function findBox(player) {
  try {
    const hit = player.getBlockFromViewDirection({ maxDistance: 6 })?.block;
    if (hit && isBox(hit.typeId) && containerOf(hit)) return hit;
  } catch {}
  const dim = player.dimension;
  const px = Math.floor(player.location.x), py = Math.floor(player.location.y), pz = Math.floor(player.location.z);
  let best, bd = 1e9;
  for (let dx = -5; dx <= 5; dx++) for (let dy = -3; dy <= 4; dy++) for (let dz = -5; dz <= 5; dz++) {
    let b;
    try { b = dim.getBlock({ x: px + dx, y: py + dy, z: pz + dz }); } catch { continue; }
    if (!b || !isBox(b.typeId)) continue;
    const d = dx * dx + dy * dy + dz * dz;
    if (d < bd && containerOf(b)) { bd = d; best = b; }
  }
  return best;
}

// Every container within reach, nearest first.
function nearBoxes(player) {
  const dim = player.dimension;
  const px = Math.floor(player.location.x), py = Math.floor(player.location.y), pz = Math.floor(player.location.z);
  const out = [];
  for (let dx = -5; dx <= 5; dx++) for (let dy = -3; dy <= 4; dy++) for (let dz = -5; dz <= 5; dz++) {
    let b;
    try { b = dim.getBlock({ x: px + dx, y: py + dy, z: pz + dz }); } catch { continue; }
    if (b && isBox(b.typeId) && containerOf(b)) out.push({ b, d: dx * dx + dy * dy + dz * dz });
  }
  return out.sort((x, y) => x.d - y.d).map((o) => o.b);
}

// Dump matching items (1.9.5): only stackable items that a container ALREADY holds move into it, all of that item, as far as
// it fits (partial stacks first, then empty slots); the nearest container that holds the item goes first, then the next.
// Everything else stays in the inventory. The hotbar and non-stackable items (tools, armor) are never touched.
export function dumpMatching(player, only) {
  const boxes = only ? [only] : nearBoxes(player);
  const conts = boxes.map((b) => ({ b, c: containerOf(b) })).filter((x) => x.c);
  if (!conts.length) { player.sendMessage("§cNo chest, barrel or shulker box within reach."); return; }
  const inv = player.getComponent("minecraft:inventory").container;
  const has = conts.map((x) => { const set = new Set(); for (let i = 0; i < x.c.size; i++) { const it = x.c.getItem(i); if (it) set.add(it.typeId); } return set; });
  let moved = 0;
  const into = new Set();
  for (let i = 9; i < inv.size; i++) {
    let it = inv.getItem(i);
    if (!it || it.maxAmount <= 1) continue;
    for (let k = 0; k < conts.length && it; k++) {
      if (!has[k].has(it.typeId)) continue;
      const before = it.amount;
      const left = conts[k].c.addItem(it);
      const after = left ? left.amount : 0;
      if (after !== before) { moved += before - after; into.add(k); }
      it = left;
      inv.setItem(i, left);
    }
  }
  player.sendMessage(moved ? `§aDumped §f${moved} §aitems into §f${into.size} §acontainer${into.size === 1 ? "" : "s"}.` : "§7Nothing to dump: no container within reach holds an item you carry.");
}

export function initOrganize() {
  // Sneak + empty hand on a container (setting "chestSneak"). Replaces opening it, so it is off by default.
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      const player = e.player;
      if (e.itemStack || !player.isSneaking || !getCfg(player).chestSneak) return;
      if (!isBox(e.block.typeId)) return;
      e.cancel = true;
      const loc = e.block.location;
      const dim = e.block.dimension;
      system.run(() => { try { dumpMatching(player, dim.getBlock(loc)); } catch (err) { warnOnce("organize", err); } });
    } catch (err) { warnOnce("organize-evt", err); }
  });
}
