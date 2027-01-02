import { world, system } from "@minecraft/server";
import { getCfg } from "./config.js";
import { isCreative, prettyName, warnOnce } from "./util.js";

// Auto refill. The held hotbar slot is refilled from the main inventory (slots 9-35) when it runs out:
//   * blocks - you place the last block of a stack:       same item
//   * food   - you finish eating the last one:            same food, else the LARGEST stack of good food
//   * tools  - the held tool breaks:                      same tool, else the best tool of the same kind
//   * armor  - a worn piece breaks (nearly used up, you took a hit, slot now empty): same piece, else the best
//              piece for that slot from the main inventory. Taking armor off by hand never swaps.
// The hotbar slot is remembered every tick because by the time the event arrives the stack is gone.
const lastItem = new Map(); // playerId -> Array(9): last non-empty item seen in each hotbar slot
const prev = new Map();     // playerId -> { slot, item, left }: held item one tick ago

const MAT = { wooden: 1, golden: 2, stone: 3, copper: 3.2, iron: 4, diamond: 5, netherite: 6, tantalum: 7 };
const TOOL = /^(?:minecraft|qol):(\w+)_(pickaxe|axe|shovel|hoe|sword)$/;
// Food worth auto-equipping when nothing of the eaten type is left: cooked or ready-to-eat only.
const GOOD_FOOD = /^minecraft:(bread|apple|cooked_\w+|baked_potato|carrot|golden_carrot|melon_slice|cookie|pumpkin_pie|dried_kelp|sweet_berries|glow_berries|beetroot_soup|mushroom_stew|rabbit_stew)$/;
const ANY_FOOD = /^minecraft:(apple|golden_apple|enchanted_golden_apple|bread|cooked_\w+|baked_potato|potato|poisonous_potato|carrot|golden_carrot|beetroot|melon_slice|cookie|pumpkin_pie|dried_kelp|sweet_berries|glow_berries|beef|porkchop|mutton|chicken|rabbit|cod|salmon|tropical_fish|pufferfish|rotten_flesh|spider_eye|beetroot_soup|mushroom_stew|rabbit_stew|suspicious_stew|chorus_fruit|honey_bottle)$/;

const ARMOR = /^(?:minecraft|qol):(\w+)_(helmet|chestplate|leggings|boots)$/;
const ARMOR_SLOTS = ["Head", "Chest", "Legs", "Feet"];
const ARMOR_MAT = { leather: 1, golden: 2, chainmail: 3, copper: 3.5, turtle: 3.5, iron: 4, diamond: 5, netherite: 6, martian_exo: 7 };
const ARMOR_NEARLY_GONE = 10; // a piece with this much or less left counts as "was about to break"
const worn = new Map();   // playerId -> { Head, Chest, Legs, Feet }: { item, left } seen last tick
const hurtAt = new Map(); // playerId -> tick of the last damage taken

const isFood = (item) => {
  try { if (item.getComponent("minecraft:food")) return true; } catch {}
  return ANY_FOOD.test(item.typeId);
};
const durLeft = (item) => {
  try { const d = item.getComponent("minecraft:durability"); return d ? d.maxDurability - d.damage : undefined; } catch { return undefined; }
};

export function refillTick(player) {
  const cfg = getCfg(player);
  if (!cfg.autoRefill) return;
  const now = system.currentTick;
  if (now % 20 === 0 || now - (hurtAt.get(player.id) ?? -99) <= 3) try { armorTick(player); } catch (err) { warnOnce("refill-armor", err); }
  const c = player.getComponent("minecraft:inventory").container;
  const slot = player.selectedSlotIndex;
  const it = c.getItem(slot);

  // Tool break: the held tool was nearly used up a tick ago and the slot is now empty.
  const p = prev.get(player.id);
  if (!it && p && p.item && p.slot === slot && p.left !== undefined && p.left <= 2 && !isCreative(player)) {
    prev.set(player.id, { slot, item: undefined, left: undefined });
    try { refill(player, slot, p.item, "tool"); } catch (err) { warnOnce("refill-tool", err); }
    return;
  }
  prev.set(player.id, { slot, item: it, left: it ? durLeft(it) : undefined });

  if (!it) return;
  let arr = lastItem.get(player.id);
  if (!arr) { arr = new Array(9).fill(undefined); lastItem.set(player.id, arr); }
  arr[slot] = it;
}

// Armor: remember each worn piece once a second and after every hit; when one vanishes right after damage while it was nearly used up,
// it broke, so the best matching piece from the main inventory is put on.
function armorTick(player) {
  const eq = player.getComponent("minecraft:equippable");
  if (!eq || isCreative(player)) return;
  let w = worn.get(player.id);
  if (!w) { w = {}; worn.set(player.id, w); }
  for (const slot of ARMOR_SLOTS) {
    const it = eq.getEquipment(slot);
    if (it) { w[slot] = { item: it, left: durLeft(it) }; continue; }
    const was = w[slot];
    if (!was) continue;
    w[slot] = undefined;
    if (was.left !== undefined && was.left <= ARMOR_NEARLY_GONE && system.currentTick - (hurtAt.get(player.id) ?? -99) <= 3) {
      replaceArmor(player, eq, slot, was.item);
    }
  }
}

function replaceArmor(player, eq, slot, old) {
  const m = ARMOR.exec(old.typeId);
  if (!m) return;
  const c = player.getComponent("minecraft:inventory").container;
  let same = -1, best = -1, bestScore = -1;
  for (let i = 9; i < c.size; i++) {
    const cand = c.getItem(i);
    const cm = cand ? ARMOR.exec(cand.typeId) : null;
    if (!cm || cm[2] !== m[2]) continue;
    const left = durLeft(cand);
    if (left !== undefined && left < 5) continue; // not worth putting on
    if (cand.typeId === old.typeId) { if (same < 0) same = i; continue; }
    const score = (ARMOR_MAT[cm[1]] ?? 1) * 1000 + (left ?? 0);
    if (score > bestScore) { best = i; bestScore = score; }
  }
  const pick = same >= 0 ? same : best;
  if (pick < 0) return;
  const item = c.getItem(pick);
  eq.setEquipment(slot, item);
  c.setItem(pick, undefined);
  player.onScreenDisplay.setActionBar(`§7New armor: §f${prettyName(item.typeId)}`);
}

function take(c, from, slot, msg, player) {
  c.setItem(slot, c.getItem(from));
  c.setItem(from, undefined);
  player.onScreenDisplay.setActionBar(msg);
}

function refill(player, slot, item, mode) {
  const c = player.getComponent("minecraft:inventory").container;
  if (player.selectedSlotIndex !== slot || c.getItem(slot)) return; // slot changed or already filled

  if (mode === "tool") {
    const m = TOOL.exec(item.typeId);
    let same = -1, best = -1, bestScore = -1;
    for (let i = 9; i < c.size; i++) {
      const cand = c.getItem(i);
      if (!cand) continue;
      if (cand.typeId === item.typeId) { if (same < 0) same = i; continue; }
      const cm = m ? TOOL.exec(cand.typeId) : null;
      if (cm && cm[2] === m[2]) {
        const score = (MAT[cm[1]] ?? 1) * 1000 + (durLeft(cand) ?? 0);
        if (score > bestScore) { best = i; bestScore = score; }
      }
    }
    const pick = same >= 0 ? same : best;
    if (pick >= 0) take(c, pick, slot, `§7New tool: §f${prettyName(c.getItem(pick).typeId)}`, player);
    return;
  }

  // Blocks and food: the same item first.
  for (let i = 9; i < c.size; i++) {
    const cand = c.getItem(i);
    if (cand && cand.isStackableWith(item)) { take(c, i, slot, `§7Refilled §f${prettyName(item.typeId)}`, player); return; }
  }
  if (mode === "food" && isFood(item)) {
    let best = -1, bestAmt = 0;
    for (let i = 9; i < c.size; i++) {
      const cand = c.getItem(i);
      if (cand && GOOD_FOOD.test(cand.typeId) && cand.amount > bestAmt) { best = i; bestAmt = cand.amount; }
    }
    if (best >= 0) take(c, best, slot, `§7Out of ${prettyName(item.typeId)}: §f${prettyName(c.getItem(best).typeId)}`, player);
  }
}

function later(player, mode, itemOf) {
  const slot = player.selectedSlotIndex;
  const item = itemOf(slot);
  if (!item) return;
  // Wait a tick so the stack has been used up before checking the slot.
  system.runTimeout(() => { try { refill(player, slot, item, mode); } catch (err) { warnOnce("refill", err); } }, 1);
}

export function initRefill() {
  world.afterEvents.playerPlaceBlock.subscribe((e) => {
    try {
      const player = e.player;
      if (!getCfg(player).autoRefill || isCreative(player)) return;
      later(player, "block", (slot) => lastItem.get(player.id)?.[slot]);
    } catch (err) { warnOnce("refill-evt", err); }
  });
  try {
    world.afterEvents.entityHurt.subscribe((e) => {
      if (e.hurtEntity?.typeId === "minecraft:player") hurtAt.set(e.hurtEntity.id, system.currentTick);
    });
  } catch (err) { warnOnce("refill-hurt-init", err); }
  try {
    world.afterEvents.itemCompleteUse.subscribe((e) => {
      try {
        const player = e.source;
        if (!player || player.typeId !== "minecraft:player" || !getCfg(player).autoRefill || isCreative(player)) return;
        later(player, "food", (slot) => lastItem.get(player.id)?.[slot] ?? e.itemStack);
      } catch (err) { warnOnce("refill-food", err); }
    });
  } catch (err) { warnOnce("refill-food-init", err); }
}

export function refillForget(id) { lastItem.delete(id); prev.delete(id); worn.delete(id); hurtAt.delete(id); }
