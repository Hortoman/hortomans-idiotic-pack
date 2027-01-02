import { world, system } from "@minecraft/server";
import { getCfg } from "./config.js";
import { isCreative, warnOnce } from "./util.js";
import { mobName } from "./mobs.js";
import { ZOO } from "./zoo_data.js";

const SHOW_TICKS = 80; // overhead bar stays for 4 s after the last hit
const bars = new Map(); // entityId -> { until, entity }

// ---- Animal indicators (Milk / Shear / Breed) --------------------------------------------------------
// Shown after the HP numbers and only when they apply, so most mobs get no extra text.
// Bedrock scripts can't read an animal's real love / breeding-cooldown timers, so those are tracked here:
// feeding an adult its breed item marks it "In love" for 30 s, and when a baby is born next to animals in
// love, the parents get a cooldown. Animals bred before the pack was running (or before a reload) read as
// ready to breed.
const MILKABLE = /^minecraft:(cow|mooshroom|goat)$/;
const SHEARABLE = /^minecraft:(sheep|mooshroom|snow_golem|bogged)$/;
const LOVE_TICKS = 600;
const love = new Map(); // entityId -> { love: untilTick, cool: untilTick }

const cooldownTicks = (br) => {
  const c = Number(br?.breedCooldown);
  return Number.isFinite(c) && c > 0 ? Math.min(c * 20, 12000) : 6000;
};

function animalTags(entity) {
  try {
    if (entity.hasComponent("minecraft:is_baby")) return "";
    const out = [];
    if (MILKABLE.test(entity.typeId)) out.push("§bMilk");
    if (SHEARABLE.test(entity.typeId) && !entity.hasComponent("minecraft:is_sheared")) out.push("§eShear");
    const br = entity.getComponent("minecraft:breedable");
    if (br) {
      const now = system.currentTick;
      const st = love.get(entity.id);
      if (st && now < st.love) out.push("§dIn love");
      else if (!(st && now < st.cool)) {
        let ok = true;
        if (br.requireTame && !entity.hasComponent("minecraft:is_tamed")) ok = false;
        if (br.requireFullHealth) { const h = health(entity); if (h && h.cur < h.max) ok = false; }
        if (ok) out.push("§dBreed");
      }
    }
    return out.join(" ");
  } catch { return ""; }
}

function hpBar(cur, max, len = 10) {
  const frac = max > 0 ? Math.max(0, Math.min(1, cur / max)) : 0;
  const n = Math.ceil(frac * len);
  const col = frac > 0.6 ? "§a" : frac > 0.3 ? "§e" : "§c";
  return `${col}${"█".repeat(n)}§8${"█".repeat(len - n)}`;
}

// 2.6.0 (owner: "they have a healthbar too for some reason"): the new creatures never get a bar (neither overhead nor under the crosshair)
// 2.11.0 (owner: aliens and the tree lurker "were intended to have one, unlike lasers"): aliens and the three lurkers have bars again.
const NO_BAR = /^qol:(idiot|laser_|ufo|foreskin_painting|chainsword_thrown|evil_thrown|marrow_thrown|marrow_ash|splash_regen$|boogie_thrown$|cat_shot|beam)/;   // 2.22.0: thrown things never have a bar
// 2.8.0 (owner: "I meant the lazers had health bars"): also decided by family, so a creature or projectile of this pack can never get a bar whatever its id is
const NO_BAR_FAMILIES = ["qol_laser", "qol_ufo", "qol_idiot", "qol_painting", "qol_weapon", "qol_thrown"];
// The game draws a bar of its own for these (minecraft:boss), and a script cannot ask an entity for it: ours would be the second one. hp_test.mjs holds this list against the entity files.
const OWN_BAR = /^(minecraft:(wither|ender_dragon)|qol:(ant_queen|ares_[13]|humbaba_(?:[123]|4a?b?c?d?)|hydra_[1-4]|nyarlathotep_[1-6]))$/;
export const hasOwnBar = (id) => OWN_BAR.test(id);
const noBar = (entity) => { if (NO_BAR.test(entity.typeId) || OWN_BAR.test(entity.typeId)) return true; try { const f = entity.getComponent("minecraft:type_family"); return !!f && NO_BAR_FAMILIES.some((x) => f.hasTypeFamily(x)); } catch { return false; } };
function health(entity) {
  try {
    if (noBar(entity)) return undefined;
    const h = entity.getComponent("minecraft:health");
    return h ? { cur: h.currentValue, max: h.effectiveMax } : undefined;
  } catch { return undefined; }
}

function hpText(entity, info = true) {
  const h = health(entity);
  if (!h) return undefined;
  const tags = info ? animalTags(entity) : "";
  return `§f${entity.nameTag || mobName(entity.typeId)} ${hpBar(h.cur, h.max)} §f${Math.ceil(h.cur)}/${Math.ceil(h.max)}${tags ? ` ${tags}` : ""}`;
}

// The mob you are looking at (or undefined).
// A mob that already shows its bar overhead is skipped, so the same HP is never shown twice at once; so is the one they ride, whose hearts the game shows.
export function targetText(player, info = true) {
  try {
    for (const hit of player.getEntitiesFromViewDirection({ maxDistance: 24 })) {
      if (hit.entity.id === player.id) continue;
      if (hit.entity.hasTag("qol_bar")) return undefined;
      if (hit.entity.id === player.getComponent("minecraft:riding")?.entityRidingOn?.id) continue;
      const t = hpText(hit.entity, info);
      if (t) return t;
    }
  } catch {}
  return undefined;
}

// Any line that holds a bar block is ours. Stripping them means a bar can never be stacked on a bar (the "bar appears
// twice" bug: a stored/current name that already contained a bar was used as the mob's real name).
const stripBar = (name) => String(name ?? "").split("\n").filter((l) => !l.includes("█")).join("\n");

function restore(entity) {
  try {
    const orig = entity.getDynamicProperty("qol:orig");
    entity.nameTag = typeof orig === "string" ? stripBar(orig) : stripBar(entity.nameTag);
    entity.setDynamicProperty("qol:orig", undefined);
    entity.removeTag("qol_bar");
  } catch {}
}

// The game's death message reads the name tag, and scripts cannot step in before a blow lands. So the bar leaves the head of whoever
// could kill a player with its next blow: the plate at the top shows it meanwhile (targetText skips only what carries the tag).
const BLOW = 12, NEAR = 16;                                    // health one blow may take on Hard, from any animal not named here; how near it must be
const HARD_BLOW = { "minecraft:warden": [45, 20], "minecraft:iron_golem": [32, 5], "minecraft:ravager": [18, 8], "minecraft:vindicator": [20, 5], "minecraft:piglin_brute": [20, 5], "minecraft:creeper": [43, 5] };
const BITES = new Map(ZOO.mobs.map((m) => [m.id, m.bite]));
const HARMLESS = /^minecraft:(cow|mooshroom|sheep|pig|chicken|rabbit|horse|donkey|mule|villager|villager_v2|wandering_trader|cat|ocelot|parrot|squid|glow_squid|bat|turtle|strider|camel|sniffer|armadillo|frog|tadpole|axolotl|allay|cod|salmon|tropicalfish|snow_golem)$/;
function couldKill(entity) {
  const id = entity.typeId, bite = BITES.get(id);             // 0 for those whose blow is a script's, so it says nothing about the harmless
  if (HARMLESS.test(id)) return false;
  const [most, near] = HARD_BLOW[id] ?? [Math.max(BLOW, (bite ?? 0) * 1.5), NEAR], a = entity.location;
  return world.getAllPlayers().some((p) => {
    if (p.dimension.id !== entity.dimension.id || isCreative(p)) return false;
    const b = p.location; if (Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) > near) return false;
    const hp = p.getComponent("minecraft:health")?.currentValue; return hp > 0 && hp <= most;
  });
}
/** Its own name back at once: for a script, right before a blow of its own that may kill. */
export function bareName(entity) { try { if (entity.hasTag("qol_bar")) restore(entity); } catch {} }

// Writes the name tag from the ORIGINAL name + the current bar (only when it changed).
function draw(entity, info) {
  const h = health(entity);
  if (!h) return false;
  if (couldKill(entity)) { bareName(entity); return true; }
  if (!entity.hasTag("qol_bar") || typeof entity.getDynamicProperty("qol:orig") !== "string") {
    entity.setDynamicProperty("qol:orig", stripBar(entity.nameTag));
    entity.addTag("qol_bar");
  }
  const orig = stripBar(entity.getDynamicProperty("qol:orig")); // stripped again in case an old version stored a bar
  const tags = info ? animalTags(entity) : "";
  const bar = `${hpBar(h.cur, h.max)} §f${Math.ceil(h.cur)}/${Math.ceil(h.max)}${tags ? ` ${tags}` : ""}`;
  const name = orig ? `${orig}\n${bar}` : bar;
  if (entity.nameTag !== name) entity.nameTag = name;
  return true;
}

function showOverhead(entity, info = true) {
  const h = health(entity);
  if (!h) return;
  draw(entity, info);
  bars.set(entity.id, { until: system.currentTick + SHOW_TICKS, entity, info });
}

// 2.7.0 (owner: "healthbar still shows"): a creature that must never have a bar can still carry an OLD one (hit under 2.5.0 when it had bars, the name tag is saved with the mob). Strip it.
function stripOld(ent) {
  try { if (noBar(ent) && (ent.hasTag("qol_bar") || String(ent.nameTag).includes("█"))) { ent.nameTag = stripBar(ent.nameTag); ent.removeTag("qol_bar"); ent.setDynamicProperty("qol:orig", undefined); } } catch {}
}
export function initHp() {
  try { world.afterEvents.entitySpawn.subscribe((e) => stripOld(e.entity)); } catch (err) { warnOnce("hp-strip", err); }
  // Feeding an adult a breed item = in love for 30 s.
  try {
    world.afterEvents.playerInteractWithEntity.subscribe((e) => {
      try {
        const t = e.target, item = e.itemStack;
        if (!item || t.hasComponent("minecraft:is_baby")) return;
        const br = t.getComponent("minecraft:breedable");
        if (!br) return;
        if (!Array.from(br.breedItems ?? []).some((x) => (x?.typeId ?? x) === item.typeId)) return;
        const now = system.currentTick;
        const st = love.get(t.id);
        if ((st && now < st.love) || (st && now < st.cool)) return;
        love.set(t.id, { love: now + LOVE_TICKS, cool: 0 });
      } catch (err) { warnOnce("love", err); }
    });
    // A baby is born: the parents (animals in love nearby) go on cooldown.
    world.afterEvents.entitySpawn.subscribe((e) => {
      try {
        if (String(e.cause) !== "Born") return;
        const baby = e.entity;
        const now = system.currentTick;
        let n = 0;
        for (const p of baby.dimension.getEntities({ type: baby.typeId, location: baby.location, maxDistance: 8 })) {
          if (p.id === baby.id) continue;
          const st = love.get(p.id);
          if (!st || now >= st.love) continue;
          love.set(p.id, { love: 0, cool: now + cooldownTicks(p.getComponent("minecraft:breedable")) });
          if (++n >= 2) break;
        }
      } catch (err) { warnOnce("born", err); }
    });
  } catch (err) { warnOnce("breed-init", err); }

  try { world.afterEvents.entityHealthChanged.subscribe((e) => { try { const b = bars.get(e.entity.id); if (b) draw(e.entity, b.info); } catch {} }); } catch (err) { warnOnce("hp-changed", err); }
  world.afterEvents.entityHurt.subscribe((e) => {
    try {
      const src = e.damageSource.damagingEntity;
      if (!src || src.typeId !== "minecraft:player") return;
      const mode = getCfg(src).mobHp ?? 2; // 0 off, 1 bar, 2 bar + animal tags
      if (!mode || e.hurtEntity.typeId === "minecraft:player") return;
      showOverhead(e.hurtEntity, mode === 2);
      // 2.11.0 (owner: the bar showed the HP from BEFORE the hit): the value can lag inside the hurt event, so draw again on the next ticks
      const hurt = e.hurtEntity, again = () => { try { const b = bars.get(hurt.id); if (b) draw(hurt, b.info); } catch {} };
      system.runTimeout(again, 1); system.runTimeout(again, 3);
    } catch (err) { warnOnce("hp", err); }
  });
}

// Every second: drop expired bars, and clean up bars left behind by a reload.
export function hpTick(tick) {
  // The bar follows the mob's HP (regeneration, other damage) without extending how long it stays.
  if (tick % 2 === 0) {
    for (const [id, b] of bars) {
      try {
        if (tick >= b.until) continue;
        const h = health(b.entity);
        if (!h || h.cur <= 0) { restore(b.entity); bars.delete(id); continue; }
        draw(b.entity, b.info);
      } catch { bars.delete(id); }
    }
  }
  if (tick % 20 !== 0) return;
  for (const [id, st] of love) if (tick >= st.love && tick >= st.cool) love.delete(id);
  for (const [id, b] of bars) {
    if (tick >= b.until) { restore(b.entity); bars.delete(id); }
  }
  if (tick % 100 === 0) {
    try { for (const p of world.getAllPlayers()) for (const ent of p.dimension.getEntities({ location: p.location, maxDistance: 64, families: ["qol_painting"] })) stripOld(ent); } catch {}
  }
  if (tick % 200 === 0) {
    try {
      for (const dimId of ["overworld", "nether", "the_end"]) {
        for (const ent of world.getDimension(dimId).getEntities({ tags: ["qol_bar"] })) {
          if (!bars.has(ent.id)) restore(ent);
        }
      }
    } catch {}
  }
}
