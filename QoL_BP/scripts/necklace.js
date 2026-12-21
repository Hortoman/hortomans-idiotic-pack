// FOR CLAUDE: read ../HANDOFF.md first. FORESKIN NECKLACE (2.6.0): "an exact clone of the Totem of Undying in effect". There is no custom totem component, and @minecraft/server 1.17.0 has NO before-hurt event
// (it exists only in newer / beta versions), so this is a SCRIPT clone: a necklace in the MAIN or OFF hand when a player's health reaches 0 (`afterEvents.entityHurt`) -> health 1, all effects cleared,
// Regeneration II 45 s, Absorption II 5 s, Fire Resistance 40 s (vanilla numbers), totem particles + sound, ONE necklace used up. Not for `void` or `/kill`, like the totem.
// BIG UNKNOWN (not testable here): whether the game still lets a script rescue a player whose health already hit 0 inside this event. If not, he dies with it in his hand.
// Plan B if so: trigger at "health <= 2 after a hit" (not exact) or use the beta API `beforeEvents.entityHurt` (cancel). NOT TESTED IN GAME. Mock test: tests/necklace_test.mjs
import { world } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const NECKLACE = "qol:foreskin_necklace";
const NO_SAVE = new Set(["void", "suicide"]);   // vanilla: the totem does not save from the void or /kill

function findNecklace(p) {
  try {   // main hand
    const c = p.getComponent("minecraft:inventory").container, i = p.selectedSlotIndex, it = c.getItem(i);
    if (it && it.typeId === NECKLACE) return { take() { if (it.amount <= 1) c.setItem(i, undefined); else { it.amount -= 1; c.setItem(i, it); } } };
  } catch {}
  try {   // off hand
    const s = p.getComponent("minecraft:equippable").getEquipmentSlot("Offhand"), it = s.getItem();
    if (it && it.typeId === NECKLACE) return { take() { if (it.amount <= 1) s.setItem(undefined); else { it.amount -= 1; s.setItem(it); } } };
  } catch {}
  return undefined;
}

export function revive(p) {
  const found = findNecklace(p); if (!found) return false;
  try { p.getComponent("minecraft:health").setCurrentValue(1); } catch (e) { warnOnce("necklace-health", e); }
  try { for (const fx of p.getEffects()) p.removeEffect(fx.typeId); } catch {}
  try { p.addEffect("regeneration", 900, { amplifier: 1 }); p.addEffect("absorption", 100, { amplifier: 1 }); p.addEffect("fire_resistance", 800, { amplifier: 0 }); } catch (e) { warnOnce("necklace-fx", e); }
  try { p.dimension.spawnParticle("minecraft:totem_particle", { x: p.location.x, y: p.location.y + 1, z: p.location.z }); } catch {}
  try { p.playSound("random.totem", { volume: 1 }); } catch {}
  found.take();
  try { p.sendMessage("§6The Foreskin Necklace crumbles. You are not dead (yet)."); } catch {}
  return true;
}

export function initNecklace() {
  world.afterEvents.entityHurt.subscribe((e) => {
    try {
      const p = e.hurtEntity;
      if (!p || p.typeId !== "minecraft:player") return;
      if (NO_SAVE.has(String(e.damageSource?.cause))) return;
      if (p.getComponent("minecraft:health").currentValue > 0) return;
      revive(p);
    } catch (err) { warnOnce("necklace", err); }
  });
}
