import { world, system, ItemStack } from "@minecraft/server";
import { getCfg } from "./config.js";
import { N6, N26, key, mainhandSlot, isCreative, enchantLevel, warnOnce } from "./util.js";

const LOG_RE = /(_log|_wood|_stem|_hyphae)$/;
const LEAF_RE = /(_leaves|nether_wart_block|warped_wart_block|shroomlight)$/;
const ORE_RE = /(_ore|ancient_debris)$/;
const SOIL_RE = /(dirt|grass_block|podzol|moss_block)$/;

const TIER = { wooden: 0, golden: 0, stone: 1, iron: 2, diamond: 3, netherite: 3 };
// First match wins, so the nether variants come before "gold".
const ORE_TIER = [
  ["nether_gold", 0], ["quartz", 0], ["coal", 0],
  ["ancient_debris", 3], ["diamond", 2], ["emerald", 2], ["gold", 2], ["redstone", 2],
  ["iron", 1], ["lapis", 1], ["copper", 1],
];
const ORE_XP = [
  ["coal", [0, 2]], ["nether_gold", [0, 1]], ["lapis", [2, 5]], ["redstone", [1, 5]],
  ["diamond", [3, 7]], ["emerald", [3, 7]], ["quartz", [2, 5]],
];
const SAPLINGS = {
  oak: "minecraft:oak_sapling", spruce: "minecraft:spruce_sapling", birch: "minecraft:birch_sapling",
  jungle: "minecraft:jungle_sapling", acacia: "minecraft:acacia_sapling", dark_oak: "minecraft:dark_oak_sapling",
  cherry: "minecraft:cherry_sapling", pale_oak: "minecraft:pale_oak_sapling",
};

const busy = new Set();

const species = (id) => id.replace("minecraft:", "").replace("stripped_", "").replace(/_(log|wood|stem|hyphae)$/, "");
const oreFamily = (id) => id.replace("minecraft:", "").replace("lit_", "").replace("deepslate_", "");
const rand = (a, b) => a + Math.floor(Math.random() * (b - a + 1));

function toolInfo(item) {
  const m = /^minecraft:(\w+?)_(pickaxe|axe)$/.exec(item?.typeId ?? "");
  return m ? { tier: TIER[m[1]] ?? 0, kind: m[2] } : undefined;
}

// Spends one durability point (respecting Unbreaking). Returns false when the tool must not be used any more.
export function damageTool(player) {
  const slot = mainhandSlot(player);
  const item = slot?.getItem();
  if (!item) return false;
  const dur = item.getComponent("minecraft:durability");
  if (!dur) return true;
  if (Math.random() < 1 / (enchantLevel(item, "unbreaking") + 1)) {
    if (dur.damage >= dur.maxDurability - 1) return false; // keep the tool alive
    dur.damage += 1;
    slot.setItem(item);
  }
  return true;
}

// Drops the block's loot as if mined with the held tool (Fortune / Silk Touch work), then removes the block.
export function removeBlock(player, dim, p, cfg, creative) {
  if (!creative) {
    let ok = false;
    try {
      const where = cfg.dropsToPlayer ? "~ ~ ~" : `${p.x} ${p.y} ${p.z}`;
      ok = player.runCommand(`loot spawn ${where} mine ${p.x} ${p.y} ${p.z} mainhand`).successCount > 0;
    } catch {}
    if (!ok) {
      try { dim.runCommand(`setblock ${p.x} ${p.y} ${p.z} air destroy`); } catch {}
      return;
    }
  }
  try { dim.runCommand(`setblock ${p.x} ${p.y} ${p.z} air replace`); } catch {}
}

function flood(dim, start, accept, limit, bounds) {
  const seen = new Set([key(start)]);
  const queue = [start];
  const out = [];
  while (queue.length && out.length < limit) {
    const p = queue.shift();
    for (const [dx, dy, dz] of N26) {
      const q = { x: p.x + dx, y: p.y + dy, z: p.z + dz };
      if (Math.abs(q.x - start.x) > bounds || Math.abs(q.z - start.z) > bounds || Math.abs(q.y - start.y) > 48) continue;
      const k = key(q);
      if (seen.has(k)) continue;
      seen.add(k);
      let b;
      try { b = dim.getBlock(q); } catch { continue; }
      if (b && accept(b)) { out.push(q); queue.push(q); if (out.length >= limit) break; }
    }
  }
  return out;
}

const isNaturalLeaf = (b) => {
  if (!LEAF_RE.test(b.typeId)) return false;
  try { return b.permutation.getState("persistent_bit") !== true; } catch { return true; }
};

function hasNaturalLeaves(dim, logs) {
  for (const p of logs) {
    for (let dx = -2; dx <= 2; dx++) for (let dy = -2; dy <= 2; dy++) for (let dz = -2; dz <= 2; dz++) {
      let b;
      try { b = dim.getBlock({ x: p.x + dx, y: p.y + dy, z: p.z + dz }); } catch { continue; }
      if (b && isNaturalLeaf(b)) return true;
    }
  }
  return false;
}

function takeSapling(player, dim, pos, id) {
  try {
    const c = player.getComponent("minecraft:inventory").container;
    for (let i = 0; i < c.size; i++) {
      const it = c.getItem(i);
      if (it && it.typeId === id) {
        if (it.amount > 1) { it.amount -= 1; c.setItem(i, it); } else c.setItem(i, undefined);
        return true;
      }
    }
  } catch {}
  try {
    for (const ent of dim.getEntities({ type: "minecraft:item", location: pos, maxDistance: 10 })) {
      const st = ent.getComponent("minecraft:item")?.itemStack;
      if (st && st.typeId === id) {
        const loc = ent.location;
        ent.remove();
        if (st.amount > 1) dim.spawnItem(new ItemStack(id, st.amount - 1), loc);
        return true;
      }
    }
  } catch {}
  return false;
}

function replant(player, dim, pos, saplingId) {
  try {
    const b = dim.getBlock(pos);
    const below = dim.getBlock({ x: pos.x, y: pos.y - 1, z: pos.z });
    if (!b || !b.isAir || !below || !SOIL_RE.test(below.typeId)) return;
    if (takeSapling(player, dim, pos, saplingId)) b.setType(saplingId);
  } catch (e) { warnOnce("replant", e); }
}

function onTree(e, cfg) {
  const player = e.player;
  const tool = toolInfo(e.itemStackBeforeBreak);
  if (!tool || tool.kind !== "axe") return;
  if (cfg.sneakToActivate && !player.isSneaking) return;
  if (cfg.fillMode && player.isSneaking) return; // fill/tunnel mode on: crouch + axe marks tunnel corners (1.8.10)
  if (busy.has(player.id)) return;
  const dim = e.block.dimension;
  const start = e.block.location;
  const sp = species(e.brokenBlockPermutation.type.id);
  const logs = flood(dim, start, (b) => LOG_RE.test(b.typeId) && species(b.typeId) === sp, cfg.maxBlocks, 14);
  if (!logs.length || !hasNaturalLeaves(dim, logs)) return; // never dismantle player-built log structures
  const creative = isCreative(player);
  busy.add(player.id);
  system.runJob((function* () {
    try {
      let n = 0;
      for (const p of logs) {
        if (!creative && !damageTool(player)) break;
        removeBlock(player, dim, p, cfg, creative);
        if (++n % 10 === 0) yield;
      }
      if (cfg.leafDecay) {
        const dist = new Map();
        let frontier = [start, ...logs];
        for (const p of frontier) dist.set(key(p), 0);
        const leaves = [];
        for (let d = 1; d <= 6 && frontier.length && leaves.length < 600; d++) {
          const next = [];
          for (const p of frontier) {
            for (const [dx, dy, dz] of N6) {
              const q = { x: p.x + dx, y: p.y + dy, z: p.z + dz };
              const k = key(q);
              if (dist.has(k)) continue;
              dist.set(k, d);
              let b;
              try { b = dim.getBlock(q); } catch { continue; }
              if (b && isNaturalLeaf(b)) { leaves.push(q); next.push(q); }
            }
          }
          frontier = next;
          yield;
        }
        let m = 0;
        for (const p of leaves) {
          try { dim.runCommand(`setblock ${p.x} ${p.y} ${p.z} air ${creative ? "replace" : "destroy"}`); } catch {}
          if (++m % 20 === 0) yield;
        }
      }
      const sap = SAPLINGS[sp];
      if (cfg.replant && sap && !creative) {
        const base = [start, ...logs].reduce((a, b) => (b.y < a.y ? b : a));
        system.runTimeout(() => replant(player, dim, base, sap), 30);
      }
    } catch (err) { warnOnce("tree", err); }
    busy.delete(player.id);
  })());
}

function onOre(e, cfg) {
  const player = e.player;
  const tool = toolInfo(e.itemStackBeforeBreak);
  if (!tool || tool.kind !== "pickaxe") return;
  if (cfg.sneakToActivate && !player.isSneaking) return;
  if (cfg.fillMode && player.isSneaking) return; // with fill/tunnel mode on, crouch + any tool marks tunnel corners instead
  if (busy.has(player.id)) return;
  const fam = oreFamily(e.brokenBlockPermutation.type.id);
  const need = (ORE_TIER.find(([n]) => fam.includes(n)) ?? [0, 0])[1];
  if (tool.tier < need) return;
  const dim = e.block.dimension;
  const ores = flood(dim, e.block.location, (b) => ORE_RE.test(b.typeId) && oreFamily(b.typeId) === fam, cfg.maxBlocks, 20);
  if (!ores.length) return;
  const creative = isCreative(player);
  const xp = ORE_XP.find(([n]) => fam.includes(n))?.[1];
  busy.add(player.id);
  system.runJob((function* () {
    try {
      let n = 0;
      for (const p of ores) {
        if (!creative && !damageTool(player)) break;
        removeBlock(player, dim, p, cfg, creative);
        if (xp && !creative && enchantLevel(mainhandSlot(player)?.getItem(), "silk_touch") === 0) {
          try { player.addExperience(rand(xp[0], xp[1])); } catch {}
        }
        if (++n % 10 === 0) yield;
      }
    } catch (err) { warnOnce("vein", err); }
    busy.delete(player.id);
  })());
}

export function initHarvest() {
  world.afterEvents.playerBreakBlock.subscribe((e) => {
    try {
      const cfg = getCfg(e.player);
      const id = e.brokenBlockPermutation.type.id;
      if (cfg.treeCap && LOG_RE.test(id)) onTree(e, cfg);
      else if (cfg.veinMiner && ORE_RE.test(id)) onOre(e, cfg);
    } catch (err) { warnOnce("break", err); }
  });
}
