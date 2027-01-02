import { world, system } from "@minecraft/server";
import { getCfg } from "./config.js";
import { enchantLevel, warnOnce } from "./util.js";

// Auto tool switch: when you start hitting a block, the best tool in your hotbar is selected; since 1.9.0 when you hit a
// mob, the best weapon in your hotbar is selected (same "back to your earlier slot" rule for both).
// Which tool a block wants comes from the block's own "is_<tool>_item_destructible" tags, with a
// name-based fallback. Pickaxes that are too weak for the block (stone vs iron ore, etc.) are never picked.

const MAT = { wooden: 1, golden: 2, stone: 3, copper: 3.2, iron: 4, diamond: 5, netherite: 6, tantalum: 7 };
export const MAT_TIER = { wooden: 0, golden: 0, stone: 1, copper: 1, iron: 2, diamond: 3, netherite: 3, tantalum: 3 };

const FALLBACK = [
  ["axe", /(_log|_wood|_stem|_hyphae|planks|bookshelf|chest|barrel|crafting_table|_door|_sign|fence|ladder|pumpkin|melon|note_block|jukebox|lectern|loom|beehive|bee_nest|bamboo_block|mangrove_roots|campfire|composter|cartography|fletching|smithing|trapdoor|banner|_bed$)/],
  ["shovel", /(dirt|grass_block|podzol|mycelium|(^|_)sand$|gravel|clay|snow|soul_sand|soul_soil|farmland|dirt_path|mud|_powder$)/],
  ["hoe", /(leaves|hay_block|nether_wart_block|warped_wart_block|shroomlight|sponge|moss_block|sculk|target|dried_kelp_block)/],
  ["sword", /(cobweb|^bamboo$)/],
  ["shears", /wool/],
  ["pickaxe", /(stone|cobble|deepslate|_ore$|ancient_debris|obsidian|netherrack|basalt|blackstone|brick|terracotta|concrete$|iron_|gold_block|diamond_block|emerald_block|copper|andesite|diorite|granite|tuff|calcite|dripstone|prismarine|purpur|end_stone|glazed|(^|_)ice$|furnace|anvil|bell|hopper|cauldron|lantern|rail|spawner|amethyst|raw_|lodestone|netherite|quartz|sandstone|magma|bone_block|chain|smoker|grindstone|stonecutter|enchanting|brewing|dispenser|dropper|observer|piston|crying|respawn|redstone_block)/],
];

const catCache = new Map();
export function categories(block) {
  const id = block.typeId.replace("minecraft:", "");
  const out = new Set();
  try {
    for (const t of block.getTags?.() ?? []) {
      const m = /is_(pickaxe|axe|shovel|hoe|sword)_item_destructible/.exec(t);
      if (m) out.add(m[1]);
    }
  } catch {}
  if (!out.size) {
    let c = catCache.get(id);
    if (c === undefined) {
      c = FALLBACK.filter(([, re]) => re.test(id)).map(([k]) => k);
      catCache.set(id, c);
    }
    for (const k of c) out.add(k);
  }
  return out;
}

// Mining tier the block needs: 0 wood/gold, 1 stone, 2 iron, 3 diamond.
export function tierNeeded(id) {
  const s = id.replace("minecraft:", "");
  if (/ancient_debris|netherite_block|obsidian|respawn_anchor/.test(s)) return 3;
  if (/nether_gold|quartz|coal|redstone_block|redstone_lamp/.test(s)) return 0;
  if (/(diamond|gold|emerald|redstone)/.test(s)) return 2;
  if (/(iron|lapis|copper)/.test(s)) return 1;
  return 0;
}

function toolScore(item, cats, need) {
  if (!item) return -1;
  const dur = item.getComponent("minecraft:durability");
  if (dur && dur.maxDurability - dur.damage < 2) return -1; // nearly broken: leave it alone
  if (item.typeId === "minecraft:shears") return cats.has("shears") ? 45 : -1;
  const m = /^(?:minecraft|qol):(\w+)_(pickaxe|axe|shovel|hoe|sword)$/.exec(item.typeId);
  if (!m || !cats.has(m[2])) return -1;
  if (m[2] === "pickaxe" && (MAT_TIER[m[1]] ?? 0) < need) return -1;
  return (MAT[m[1]] ?? 1) * 10 + enchantLevel(item, "efficiency");
}

const lastSwitch = new Map();
// Return to the earlier slot: when auto tool picks a tool, the slot you were on is remembered; RETURN_AFTER ticks after
// the last block hit you go back to it, unless you changed slot yourself in the meantime.
// 1.9.15: the hit event only comes when you START on a block, so a long dig (obsidian: ~10 s) used to look like "stopped mining" and
// the tool jumped back mid-dig. The hold now lasts HOLD_TICKS after the last hit (HARD_HOLD for very hard blocks), and the return is
// BREAK_HOLD after every block that breaks (so a run of blocks never jumps back in between).
const HOLD_TICKS = 60;
const HARD_HOLD = 260;
const BREAK_HOLD = 40;   // after a block BREAKS the tool stays this long, so mining many blocks in a row never jumps back between them
const HARD = /obsidian|ancient_debris|netherite_block|respawn_anchor|reinforced/;
const ret = new Map(); // playerId -> { prev, picked, last, hold }

export function initAutoTool() {
  try { initAutoWeapon(); } catch (err) { warnOnce("autoweapon-init", err); }
  world.afterEvents.entityHitBlock.subscribe((e) => {
    try {
      const player = e.damagingEntity;
      if (!player || player.typeId !== "minecraft:player") return;
      const cfg = getCfg(player);
      if (!cfg.autoTool) return;
      const now = system.currentTick;
      const st = ret.get(player.id);
      const block = e.hitBlock;
      const hold = HARD.test(block.typeId) ? HARD_HOLD : HOLD_TICKS;
      if (st && st.picked === player.selectedSlotIndex) { st.last = now; st.hold = hold; } // still mining with the picked tool
      if (now - (lastSwitch.get(player.id) ?? -99) < 4) return;

      const cats = categories(block);
      if (!cats.size) return;
      const need = tierNeeded(block.typeId);
      const c = player.getComponent("minecraft:inventory").container;
      const held = player.selectedSlotIndex;
      const heldScore = toolScore(c.getItem(held), cats, need);
      let best = held;
      let bestScore = heldScore;
      for (let i = 0; i < 9; i++) {
        const s = toolScore(c.getItem(i), cats, need);
        if (s > bestScore) { best = i; bestScore = s; }
      }
      if (best !== held) {
        // Keep the ORIGINAL slot when auto tool switches again (pickaxe -> shovel) before the return happened.
        const keep = st && st.picked === held ? st.prev : held;
        player.selectedSlotIndex = best;
        lastSwitch.set(player.id, now);
        ret.set(player.id, { prev: keep, picked: best, last: now, hold });
      }
    } catch (err) { warnOnce("autotool", err); }
  });
  try {
    world.afterEvents.playerBreakBlock.subscribe((e) => {
      try {
        const st = ret.get(e.player.id);
        if (st && st.picked === e.player.selectedSlotIndex) { st.last = system.currentTick; st.hold = BREAK_HOLD; } // every break counts as "still mining"; a new hit restores the longer hold
      } catch (err) { warnOnce("autotool-break", err); }
    });
  } catch (err) { warnOnce("autotool-break-init", err); }
  try { initCrossbow(); } catch (err) { warnOnce("crossbow-init", err); }
}

// Weapon score: sword > axe of the same material, Sharpness adds. Nearly broken weapons are skipped.
export const WEAPON_DMG = { sword: { wooden: 5, golden: 5, stone: 6, copper: 6, iron: 7, diamond: 8, netherite: 9, tantalum: 11 }, axe: { wooden: 4, golden: 4, stone: 5, copper: 5, iron: 6, diamond: 7, netherite: 8, tantalum: 10 } };
function weaponScore(item) {
  if (!item) return -1;
  const m = /^(?:minecraft|qol):(\w+)_(sword|axe)$/.exec(item.typeId);
  if (!m) return -1;
  const dur = item.getComponent("minecraft:durability");
  if (dur && dur.maxDurability - dur.damage < 2) return -1;
  // damage first; on equal damage the sword wins (faster swings than an axe)
  return (WEAPON_DMG[m[2]][m[1]] ?? 4) + 1.25 * enchantLevel(item, "sharpness") + (m[2] === "sword" ? 0.1 : 0);
}

// Select the best weapon (by damage) in the hotbar if it beats the one held. Used after a hit and, since 1.0.5, before the first hit.
function upgradeWeapon(player, now, st) {
  const c = player.getComponent("minecraft:inventory").container;
  const held = player.selectedSlotIndex;
  if (/^qol:(laser_(gun|shotgun|rifle)|postal)/.test(c.getItem(held)?.typeId ?? "")) return;   // T52: a gun strikes for itself, with what is under its barrel
  let best = held, bestScore = weaponScore(c.getItem(held));
  for (let i = 0; i < 9; i++) {
    const sc = weaponScore(c.getItem(i));
    if (sc > bestScore) { best = i; bestScore = sc; }
  }
  if (best === held) return;
  const keep = st && st.picked === held ? st.prev : held;
  player.selectedSlotIndex = best;
  lastSwitch.set(player.id, now);
  ret.set(player.id, { prev: keep, picked: best, last: now, hold: HOLD_TICKS });
}

function initAutoWeapon() {
  world.afterEvents.entityHitEntity.subscribe((e) => {
    try {
      const player = e.damagingEntity;
      if (!player || player.typeId !== "minecraft:player") return;
      const cfg = getCfg(player);
      if (!cfg.autoTool) return;
      if (!e.hitEntity?.getComponent("minecraft:health")) return; // boats, minecarts, armor stands...
      const now = system.currentTick;
      const st = ret.get(player.id);
      if (st && st.picked === player.selectedSlotIndex) st.last = now; // still fighting with the picked weapon
      if (now - (lastSwitch.get(player.id) ?? -99) < 4) return;
      upgradeWeapon(player, now, st);
    } catch (err) { warnOnce("autoweapon", err); }
  });
}

export function autoToolTick(player, tick) {
  const st = ret.get(player.id);
  // Before the first hit: holding a sword or axe and looking at a mob within reach selects the strongest weapon in the bar.
  if (tick % 5 === 0 && weaponScore(player.getComponent("minecraft:inventory")?.container?.getItem(player.selectedSlotIndex)) >= 0 && getCfg(player).autoTool) {
    try {
      const hit = player.getEntitiesFromViewDirection({ maxDistance: 4.5 })[0]?.entity;
      if (hit && hit.id !== player.id && hit.getComponent("minecraft:health") && tick - (lastSwitch.get(player.id) ?? -99) >= 4) upgradeWeapon(player, tick, st);
    } catch (err) { warnOnce("autoweapon-look", err); }
  }
  if (!st) return;
  const cfg = getCfg(player);
  if (!cfg.autoTool || player.selectedSlotIndex !== st.picked) { ret.delete(player.id); return; }
  if (tick - st.last >= (st.hold ?? HOLD_TICKS)) {
    ret.delete(player.id);
    if (st.prev !== st.picked) { try { player.selectedSlotIndex = st.prev; } catch (err) { warnOnce("autotool-return", err); } }
  }
}

// ---- Crossbows. After you FIRE a crossbow it is empty, so auto tool swaps in another crossbow: a hotbar one (you switch to its
// slot) or else one from the inventory (swapped into the empty crossbow's slot, the empty one goes to the inventory slot it came
// from). As far as I could find the API exposes no "charged" flag or separate item id for a loaded crossbow (it is hidden item
// data), so the loaded state is TRACKED from events, per slot:
//   - drawing a crossbow (itemStartUse) and letting go (itemStopUse / itemReleaseUse / itemCompleteUse) after the full draw time
//     (25 ticks, 5 less per Quick Charge level) = that slot is "loaded";
//   - an arrow / firework rocket spawning from you while a crossbow is in your main hand = a shot, that slot is "empty".
// A slot never seen either way is "unknown". The swap prefers loaded, then unknown, and never picks a known-empty one.
const bowState = new Map(); // playerId -> Map(slot -> "loaded" | "empty")
const bowDraw = new Map();  // playerId -> { slot, tick, need }
const lastShot = new Map(); // playerId -> tick (multishot spawns three arrows at once)
const isBow = (it) => it?.typeId === "minecraft:crossbow";
const slotsOf = (id) => { let m = bowState.get(id); if (!m) { m = new Map(); bowState.set(id, m); } return m; };

function swapAfterShot(player) {
  const cfg = getCfg(player);
  if (!cfg.autoCrossbow) return;
  const c = player.getComponent("minecraft:inventory").container;
  const held = player.selectedSlotIndex;
  if (!isBow(c.getItem(held))) return;
  const st = slotsOf(player.id);
  for (const i of [...st.keys()]) if (!isBow(c.getItem(i))) st.delete(i); // that slot no longer holds a crossbow
  st.set(held, "empty");
  const pick = (from, to) => {
    let unknown = -1;
    for (let i = from; i < to; i++) {
      if (i === held || !isBow(c.getItem(i))) continue;
      const s = st.get(i);
      if (s === "loaded") return i;
      if (s === undefined && unknown < 0) unknown = i;
    }
    return unknown;
  };
  const h = pick(0, 9);
  if (h >= 0) { player.selectedSlotIndex = h; return; }
  const inv = pick(9, c.size);
  if (inv >= 0) {
    const was = st.get(inv);
    c.swapItems(held, inv, c);
    if (was === undefined) st.delete(held); else st.set(held, was);
    st.set(inv, "empty");
  }
}

function initCrossbow() {
  world.afterEvents.entitySpawn.subscribe((e) => {
    try {
      const id = e.entity?.typeId;
      if (id !== "minecraft:arrow" && id !== "minecraft:fireworks_rocket") return;
      let owner;
      try { owner = e.entity.getComponent("minecraft:projectile")?.owner; } catch {}
      if (!owner || owner.typeId !== "minecraft:player") { // no owner info: the nearest player holding a crossbow
        owner = undefined;
        for (const p of e.entity.dimension.getPlayers({ location: e.entity.location, maxDistance: 4 })) {
          if (isBow(mainhandItem(p))) { owner = p; break; }
        }
      }
      if (!owner || owner.typeId !== "minecraft:player" || !isBow(mainhandItem(owner))) return;
      const now = system.currentTick;
      if (now - (lastShot.get(owner.id) ?? -99) < 5) return;
      lastShot.set(owner.id, now);
      system.run(() => { try { swapAfterShot(owner); } catch (err) { warnOnce("crossbow-swap", err); } });
    } catch (err) { warnOnce("crossbow", err); }
  });
  world.afterEvents.itemStartUse.subscribe((e) => {
    try {
      if (!isBow(e.itemStack)) return;
      const need = Math.max(5, 25 - 5 * enchantLevel(e.itemStack, "quick_charge")) - 2;
      bowDraw.set(e.source.id, { slot: e.source.selectedSlotIndex, tick: system.currentTick, need });
      slotsOf(e.source.id).delete(e.source.selectedSlotIndex); // being drawn: no longer known as empty
    } catch (err) { warnOnce("crossbow-draw", err); }
  });
  const released = (e) => {
    try {
      const d = bowDraw.get(e.source?.id);
      if (!d || !isBow(e.itemStack)) return;
      bowDraw.delete(e.source.id);
      if (system.currentTick - d.tick >= d.need) slotsOf(e.source.id).set(d.slot, "loaded");
    } catch (err) { warnOnce("crossbow-release", err); }
  };
  for (const ev of ["itemStopUse", "itemReleaseUse", "itemCompleteUse"]) {
    try { world.afterEvents[ev].subscribe(released); } catch (err) { warnOnce(`crossbow-${ev}`, err); }
  }
}

function mainhandItem(p) { try { return p.getComponent("minecraft:inventory").container.getItem(p.selectedSlotIndex); } catch { return undefined; } }

export function autoToolForget(id) { lastSwitch.delete(id); ret.delete(id); bowState.delete(id); bowDraw.delete(id); lastShot.delete(id); }
