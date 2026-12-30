// FOR CLAUDE: read ../docs/CARGO_BIRDS.md first. 2.23.0: pelican and frigatebird (flying chest pets) and the seagull thief. NOT TESTED IN GAME.
// Tamed cargo bird: interact = wait / follow (cancelled, so nothing else happens), crouch + interact = left alone so the game opens its inventory.
import { world, system, ItemStack } from "@minecraft/server";
import { addIdiot } from "./idiot.js";
import { isCreative, warnOnce } from "./util.js";
import { timed } from "./ruler.js";

export const CARGO = ["qol:pelican", "qol:frigatebird"];
export const GULL = "qol:seagull";
export const FISH = ["minecraft:cod", "minecraft:salmon", "minecraft:tropical_fish"];
export const FOOD = new Set(["apple", "baked_potato", "beef", "beetroot", "beetroot_soup", "bread", "carrot", "chicken", "cod", "cooked_beef", "cooked_chicken", "cooked_cod", "cooked_mutton",
  "cooked_porkchop", "cooked_rabbit", "cooked_salmon", "cookie", "dried_kelp", "glow_berries", "golden_apple", "golden_carrot", "honey_bottle", "melon_slice", "mushroom_stew", "mutton",
  "porkchop", "potato", "pumpkin_pie", "rabbit", "rabbit_stew", "salmon", "sweet_berries", "tropical_fish", "enchanted_golden_apple"].map((n) => "minecraft:" + n));
export const RANGE = 20, COOLDOWN = 600, SPEED = 0.55, REACH = 1.3, EAT_TICKS = 50, IDIOT_POINTS = 3, SINK = 0.35;
export const carrying = new Map(); // gull id -> { gull, item, at }
const settling = new Map();       // waiting bird id -> bird

const toggled = new Map();     // bird id -> tick of the last wait/follow toggle (a held button repeats)
export const dives = new Map(); // gull id -> { gull, player, t, leaving }
const rested = new Map();      // gull id -> tick it may dive again
const get = (o, k) => { try { return o.getProperty(k); } catch { return undefined; } };
const tamed = (e) => { try { return !!e.getComponent("minecraft:is_tamed"); } catch { return false; } };
const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const slotItem = (p) => { try { return p.getComponent("minecraft:inventory").container.getItem(p.selectedSlotIndex); } catch { return undefined; } };
const mortal = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g === "survival" || g === "adventure"; } catch { return !isCreative(p); } };

export function toggleWait(player, bird) {
  const waiting = !get(bird, "qol:waiting");
  bird.triggerEvent(waiting ? "qol:wait" : "qol:follow");
  try { player.sendMessage(waiting ? "§7It settles down and waits." : "§7It takes off after you."); } catch {}
}

export function onInteract(e) {
  const b = e.target, p = e.player;
  if (!CARGO.includes(b?.typeId)) return;
  const held = e.itemStack?.typeId;
  if (!tamed(b)) {   // feeding is the game's own taming; just remember who did it
    if (FISH.includes(held)) system.run(() => { try { b.setDynamicProperty("qol:owner", p.id); } catch (err) { warnOnce("bird-owner", err); } });
    return;
  }
  if (held === "minecraft:name_tag" || held === "minecraft:lead") return;
  const owner = (() => { try { return b.getDynamicProperty("qol:owner"); } catch { return undefined; } })();
  if (owner && owner !== p.id) { e.cancel = true; return; }
  if (p.isSneaking) return;
  e.cancel = true;
  if (system.currentTick - (toggled.get(b.id) ?? -1e9) < 10) return;
  toggled.set(b.id, system.currentTick);
  system.run(() => { try { if (valid(b)) toggleWait(p, b); } catch (err) { warnOnce("bird-wait", err); } });
}

/** Empty or full sack: full = anything at all inside. */
export function fillCheck(dim) {
  for (const type of CARGO) for (const b of dim.getEntities({ type })) {
    try {
      if (get(b, "qol:waiting")) settling.set(b.id, b);
      const c = b.getComponent("minecraft:inventory")?.container, full = !!c && c.emptySlotsCount < c.size;
      if (get(b, "qol:full") !== full) b.setProperty("qol:full", full);
    } catch (err) { warnOnce("bird-fill", err); }
  }
}

export function lookForFood(player) {
  if (!mortal(player) || !FOOD.has(slotItem(player)?.typeId)) return false;
  if ([...dives.values()].some((d) => d.player.id === player.id)) return false;   // one gull at a time
  for (const gull of player.dimension.getEntities({ type: GULL, location: player.location, maxDistance: RANGE })) {
    if (dives.has(gull.id) || system.currentTick < (rested.get(gull.id) ?? 0)) continue;
    gull.setProperty("qol:swoop", true);
    dives.set(gull.id, { gull, player, t: 0, leaving: 0 });
    return true;
  }
  return false;
}

export function steal(gull, player) {
  const c = player.getComponent("minecraft:inventory").container, it = c.getItem(player.selectedSlotIndex);
  if (!it || !FOOD.has(it.typeId)) return false;
  if (it.amount > 1) { it.amount -= 1; c.setItem(player.selectedSlotIndex, it); } else c.setItem(player.selectedSlotIndex, undefined);
  player.applyDamage(1, { cause: "entityAttack", damagingEntity: gull });
  carrying.set(gull.id, { gull, item: it.typeId, at: system.currentTick + EAT_TICKS });
  mouth(gull, it.typeId);
  try { player.sendMessage("§cIdiot, the seagull took your food."); } catch {}
  try { addIdiot(player, IDIOT_POINTS, "the seagull took your food"); } catch (err) { warnOnce("gull-idiot", err); }
  return true;
}

/** What the gull is holding in its beak (the model's rightItem bone shows the main-hand item). */
export function mouth(gull, item) { try { gull.runCommand(`replaceitem entity @s slot.weapon.mainhand 0 ${item ?? "air"}`); } catch (err) { warnOnce("gull-mouth", err); } }

export function eatStep() {
  for (const [id, c] of carrying) {
    if (system.currentTick < c.at) continue;
    carrying.delete(id);
    if (!valid(c.gull)) continue;
    mouth(c.gull);
    try { c.gull.dimension.playSound?.("random.burp", c.gull.location); } catch {}
  }
}

/** Killed before it swallowed: the food falls out. */
export function onDie(e) {
  const c = e.deadEntity && carrying.get(e.deadEntity.id);
  if (!c) return;
  carrying.delete(e.deadEntity.id);
  e.deadEntity.dimension.spawnItem(new ItemStack(c.item, 1), e.deadEntity.location);
}

/** A waiting bird sinks to whatever is under it (ground or water): the game alone left it hanging in the air. */
export function settleStep() {
  for (const [id, b] of settling) {
    try {
      if (!valid(b) || !get(b, "qol:waiting")) { settling.delete(id); continue; }
      const l = b.location, hit = b.dimension.getBlockFromRay({ x: l.x, y: l.y + 0.2, z: l.z }, { x: 0, y: -1, z: 0 }, { includeLiquidBlocks: true, includePassableBlocks: false, maxDistance: 96 });
      if (!hit) { settling.delete(id); continue; }
      const floor = hit.block.location.y + (hit.faceLocation?.y ?? 1), gap = l.y - floor;
      if (gap <= 0.05) { settling.delete(id); continue; }
      b.tryTeleport({ x: l.x, y: l.y - Math.min(SINK, gap), z: l.z }, { checkForBlocks: false });
    } catch (err) { warnOnce("bird-settle", err); settling.delete(id); }
  }
}

function end(id, d) { dives.delete(id); rested.set(id, system.currentTick + COOLDOWN); try { if (valid(d.gull)) d.gull.setProperty("qol:swoop", false); } catch {} }

export function diveStep() {
  for (const [id, d] of dives) {
    try {
      const { gull, player } = d;
      if (!valid(gull) || !valid(player) || gull.dimension.id !== player.dimension.id || ++d.t > 100) { end(id, d); continue; }
      const g = gull.location, head = { x: player.location.x, y: player.location.y + 1.4, z: player.location.z };
      if (d.leaving) {   // up and away with the goods
        gull.tryTeleport({ x: g.x + d.away.x * SPEED, y: g.y + 0.35, z: g.z + d.away.z * SPEED }, { checkForBlocks: true });
        if (++d.leaving > 25) end(id, d);
        continue;
      }
      if (!FOOD.has(slotItem(player)?.typeId) || !mortal(player)) { end(id, d); continue; }   // you put it away in time
      const dx = head.x - g.x, dy = head.y - g.y, dz = head.z - g.z, len = Math.hypot(dx, dy, dz);
      if (len <= REACH) {
        steal(gull, player);
        const h = Math.hypot(dx, dz) || 1;
        d.away = { x: dx / h, z: dz / h }; d.leaving = 1; gull.setProperty("qol:swoop", false);
        continue;
      }
      if (!gull.tryTeleport({ x: g.x + dx / len * SPEED, y: g.y + dy / len * SPEED, z: g.z + dz / len * SPEED }, { checkForBlocks: true, facingLocation: head })) end(id, d);   // something in the way
    } catch (err) { warnOnce("gull-dive", err); end(id, d); }
  }
}

export function initBirds() {
  world.beforeEvents.playerInteractWithEntity.subscribe((e) => { try { onInteract(e); } catch (err) { warnOnce("bird-interact", err); } });
  world.afterEvents.entityDie.subscribe((e) => { try { onDie(e); } catch (err) { warnOnce("gull-die", err); } });
  system.runInterval(timed("birds", () => { try { diveStep(); eatStep(); settleStep(); } catch (err) { warnOnce("gull-step", err); } }), 1);
  system.runInterval(timed("birds", () => {
    const dims = new Map();
    for (const p of world.getAllPlayers()) {
      try { dims.set(p.dimension.id, p.dimension); lookForFood(p); } catch (err) { warnOnce("gull-look", err); }
    }
    for (const d of dims.values()) { try { fillCheck(d); } catch (err) { warnOnce("bird-fill", err); } }
  }), 10);
}
