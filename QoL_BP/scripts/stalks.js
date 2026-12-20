import { world } from "@minecraft/server";
import { getCfg } from "./config.js";
import { isCreative, warnOnce } from "./util.js";

// Stalk crops (sugar cane, cactus, bamboo, kelp). Left-click works like normal on the base ("mother")
// block. Left-click any higher segment and the whole stalk is harvested, except the base, which stays
// to regrow. Right-click harvesting of wheat & co. lives in extras.js.
const STALKS = new Set(["minecraft:sugar_cane", "minecraft:cactus", "minecraft:bamboo", "minecraft:kelp"]);

function idAt(dim, x, y, z) {
  try { return dim.getBlock({ x, y, z })?.typeId; } catch { return undefined; }
}

function harvestBlock(player, dim, x, y, z, id, cfg, creative) {
  if (!creative) {
    let ok = false;
    try {
      const where = cfg.dropsToPlayer ? "~ ~ ~" : `${x} ${y} ${z}`;
      ok = player.runCommand(`loot spawn ${where} mine ${x} ${y} ${z} mainhand`).successCount > 0;
    } catch {}
    if (!ok) { try { dim.runCommand(`setblock ${x} ${y} ${z} air destroy`); } catch {} return; }
  }
  // Kelp grows in water: leave water behind instead of a hole.
  try { dim.runCommand(`setblock ${x} ${y} ${z} ${id === "minecraft:kelp" ? "water" : "air"} replace`); } catch {}
}

export function initStalks() {
  world.afterEvents.playerBreakBlock.subscribe((e) => {
    try {
      const id = e.brokenBlockPermutation.type.id;
      if (!STALKS.has(id)) return;
      const player = e.player;
      const cfg = getCfg(player);
      if (!cfg.stalkHarvest) return;
      const dim = e.block.dimension;
      const { x, y, z } = e.block.location;

      let base = y;
      while (idAt(dim, x, base - 1, z) === id && y - base < 320) base--;
      if (base === y) return; // you hit the base itself: plain vanilla break

      const creative = isCreative(player);
      for (let yy = base + 1; yy < y; yy++) harvestBlock(player, dim, x, yy, z, id, cfg, creative);
      for (let yy = y + 1; yy < y + 64 && idAt(dim, x, yy, z) === id; yy++) harvestBlock(player, dim, x, yy, z, id, cfg, creative);
    } catch (err) { warnOnce("stalks", err); }
  });
}
