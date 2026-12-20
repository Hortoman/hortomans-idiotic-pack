import { world } from "@minecraft/server";
import { getCfg } from "./config.js";
import { setDeath, getDeath, mainhandSlot, warnOnce } from "./util.js";

// [block id, growth state name, mature value]
const CROPS = {
  "minecraft:wheat": ["growth", 7],
  "minecraft:carrots": ["growth", 7],
  "minecraft:potatoes": ["growth", 7],
  "minecraft:beetroot": ["growth", 7],
  "minecraft:nether_wart": ["age", 3],
};

const lastWarn = new Map();
export function extrasForget(id) { lastWarn.delete(id); }

function harvestCrop(e) {
  if (e.isFirstEvent === false) return;
  const player = e.player;
  const cfg = getCfg(player);
  if (!cfg.cropHarvest || player.isSneaking) return;
  const crop = CROPS[e.block.typeId];
  if (!crop) return;
  const [state, mature] = crop;
  const perm = e.block.permutation;
  if (perm.getState(state) !== mature) return;
  const p = e.block.location;
  let ok = false;
  try { ok = player.runCommand(`loot spawn ~ ~ ~ mine ${p.x} ${p.y} ${p.z}`).successCount > 0; } catch {}
  if (!ok) {
    try { e.block.dimension.runCommand(`setblock ${p.x} ${p.y} ${p.z} air destroy`); } catch {}
    try { e.block.setType(perm.type.id); } catch {}
  }
  try { e.block.setPermutation(e.block.permutation.withState(state, 0)); } catch {}
}

export function sortInventory(player) {
  const c = player.getComponent("minecraft:inventory").container;
  const items = [];
  for (let i = 9; i < c.size; i++) { const it = c.getItem(i); if (it) items.push(it); }
  const out = [];
  for (const it of items) {
    let left = it.amount;
    if (it.maxAmount > 1) {
      for (const o of out) {
        if (left > 0 && o.amount < o.maxAmount && o.isStackableWith(it)) {
          const t = Math.min(o.maxAmount - o.amount, left);
          o.amount += t;
          left -= t;
        }
      }
    }
    if (left > 0) { it.amount = left; out.push(it); }
  }
  out.sort((a, b) => a.typeId.localeCompare(b.typeId) || b.amount - a.amount);
  for (let i = 9; i < c.size; i++) c.setItem(i, out[i - 9]);
}

export function initExtras() {
  try {
    world.afterEvents.playerInteractWithBlock.subscribe((e) => {
      try { harvestCrop(e); } catch (err) { warnOnce("crop", err); }
    });
  } catch (err) { warnOnce("crop-init", err); }

  world.afterEvents.entityDie.subscribe((e) => {
    try {
      const p = e.deadEntity;
      if (p.typeId !== "minecraft:player") return;
      const l = p.location;
      setDeath(p, { x: Math.floor(l.x), y: Math.floor(l.y), z: Math.floor(l.z), dim: p.dimension.id, at: world.getAbsoluteTime() }); // `at` = when, so the map marker can expire after a day
    } catch (err) { warnOnce("death", err); }
  });

  world.afterEvents.playerSpawn.subscribe((e) => {
    try {
      const p = e.player;
      if (e.initialSpawn) {
        if (!p.getDynamicProperty("qol:intro")) {
          p.setDynamicProperty("qol:intro", true);
          p.sendMessage("§aHortomans Idiotic Pack: §fstand still, look §estraight down§f and press sneak for the settings menu; look §estraight up§f and press sneak for the map menu (minimap, giant map, sonar, full side map).");
        }
      } else if (getCfg(p).deathCoords) {
        const d = getDeath(p);
        if (d) p.sendMessage(`§cYou died at §f${d.x} ${d.y} ${d.z} §7(${d.dim.replace("minecraft:", "")})${getCfg(p).deathTrail !== false ? " §7- follow the particles" : ""}`);
      }
    } catch (err) { warnOnce("spawn", err); }
  });
}

export function extrasTick(player, tick) {
  const cfg = getCfg(player);
  if (cfg.nightVision && tick % 100 === 0) {
    try { player.addEffect("night_vision", 600, { amplifier: 0, showParticles: false }); } catch {}
  }
  if (cfg.durabilityWarn && tick % 20 === 0) {
    try {
      const item = mainhandSlot(player)?.getItem();
      const dur = item?.getComponent("minecraft:durability");
      if (dur) {
        const left = dur.maxDurability - dur.damage;
        if (left <= Math.max(10, dur.maxDurability * 0.1) && tick - (lastWarn.get(player.id) ?? -999) >= 100) {
          lastWarn.set(player.id, tick);
          player.onScreenDisplay.setActionBar(`§c⚠ Tool almost broken (${left} uses left)`);
          player.playSound("note.bass");
        }
      }
    } catch {}
  }
}
