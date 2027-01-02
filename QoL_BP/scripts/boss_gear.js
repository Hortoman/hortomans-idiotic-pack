// THE BOSS KIT (his order of 2026-12-30): one tap and you can try a boss. Netherite with every enchantment on the body, every gun in every metal (laser rifles as the ones with the cat; nailguns and chocolate hoses too), blades, bow, potions, apples.
// What was worn goes into the bag; what finds no room lies at your feet. A cheat, for testing only. NOT TESTED IN GAME.
import { ItemStack, EnchantmentType } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { ON_GUN, ON_CHAIN } from "./spells.js";

const M = ["copper", "gold", "iron"], ALL = { unbreaking: 3, mending: 1 };
// Everything it can carry at its highest (his word, 2027-01-02). Where the game allows only one of two, my choice: rifles pierce, hand guns and shotguns fire three rays; the chainsword takes Sharpness, not Smite.
const { multishot, ...PIERCING } = ON_GUN, { piercing, ...RAYS } = ON_GUN, { smite, ...CHAIN } = ON_CHAIN;
const gun = (id) => [`qol:${id}`, 1, /rifle/.test(id) ? PIERCING : RAYS];
export const WORN = {
  Head: ["netherite_helmet", 1, { protection: 4, respiration: 3, aqua_affinity: 1, thorns: 3, ...ALL }], Chest: ["netherite_chestplate", 1, { protection: 4, thorns: 3, ...ALL }],
  Legs: ["netherite_leggings", 1, { protection: 4, swift_sneak: 3, thorns: 3, ...ALL }], Feet: ["netherite_boots", 1, { protection: 4, feather_falling: 4, depth_strider: 3, soul_speed: 3, thorns: 3, ...ALL }], Offhand: ["totem_of_undying"],
};
/** The first nine are the hotbar: what one reaches for in a fight. */
export const BAG = [
  ["netherite_sword", 1, { sharpness: 5, fire_aspect: 2, knockback: 2, looting: 3, ...ALL }], gun("postal_rifle_copper"), gun("laser_gun_iron"), ["qol:chainsword_awake", 1, CHAIN], ["bow", 1, { power: 5, punch: 2, flame: 1, infinity: 1, unbreaking: 3 }], ["enchanted_golden_apple", 16], ["golden_apple", 64], ["cooked_beef", 64], ["shield", 1, ALL],
  ...M.map((m) => gun(`laser_gun_${m}`)), ...M.map((m) => gun(`laser_shotgun_${m}`)), gun("postal_rifle_gold"), gun("postal_rifle_iron"),
  ...M.map((m) => gun(`nailgun_${m}`)), ...M.map((m) => gun(`chocolate_hose_${m}`)), ["qol:poop", 64], ["qol:tantalum_nugget", 64], ["qol:tantalum_nugget", 64], ["arrow", 1], ["milk_bucket"],
];
/** Given last, after the bottles: what an empty bag has no room for lies at your feet, and it had better be these. */
export const SPARE = [["qol:tantalum_nugget", 64], ["totem_of_undying"], ["totem_of_undying"]];
/** Bottles by the game's own number: strength II, swiftness II, regeneration II, fire resistance (long); healing II to throw. */
export const BOTTLES = [["potion", 33, 2], ["potion", 16, 1], ["potion", 30, 1], ["potion", 13, 1], ["splash_potion", 22, 4]];
export function made([id, n = 1, spells]) {
  const it = new ItemStack(id.includes(":") ? id : "minecraft:" + id, n);
  if (spells) { const E = it.getComponent("minecraft:enchantable"); for (const [k, level] of Object.entries(spells)) try { E.addEnchantment({ type: new EnchantmentType(k), level }); } catch (e) { warnOnce("gear-" + id + "-" + k, e); } }
  return it;
}
export function bossGear(p) {
  const bag = p.getComponent("minecraft:inventory").container, on = p.getComponent("minecraft:equippable"), room = (it) => { const left = bag.addItem(it); if (left) p.dimension.spawnItem(left, p.location); };
  for (const [slot, what] of Object.entries(WORN)) try { const old = on.getEquipment(slot); on.setEquipment(slot, made(what)); if (old) room(old); } catch (e) { warnOnce("gear-" + slot, e); }
  BAG.forEach((what, i) => { try { const it = made(what); if (i < 9) { const old = bag.getItem(i); bag.setItem(i, it); if (old) room(old); } else room(it); } catch (e) { warnOnce("gear-" + what[0], e); } });
  for (const [id, data, n] of BOTTLES) for (let i = 0; i < n; i++) try { p.runCommand(`give @s ${id} 1 ${data}`); } catch (e) { warnOnce("gear-bottle", e); }
  for (const what of SPARE) try { room(made(what)); } catch (e) { warnOnce("gear-" + what[0], e); }
  try { p.getComponent("minecraft:health")?.resetToMaxValue(); p.addEffect("saturation", 20, { amplifier: 4, showParticles: false }); } catch {}
  return true;
}
