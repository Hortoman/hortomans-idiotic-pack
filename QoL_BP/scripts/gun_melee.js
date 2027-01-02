// THE GUN AS A WEAPON OF THE HAND (T52, his order 2026-12-31): the ordinary attack with a gun strikes with whatever weapon is in the OFF HAND, as a bayonet, for that weapon's own damage and enchantments. Nothing there: the butt.
// Bedrock lets a sword into the off hand only with the experiment "Off-hand Parity" (26.70), but a script may put it there: the wheel has "Bayonet" while a gun is held. The model shows the blade (make_lasers.py).
// The game deals the bare hand's 1 by itself and tells us after; the rest is asked for on top (gun_damage.js, `atop`). Running, or hanging from the chain, it counts half as much again. NOT TESTED IN GAME.
import { warnOnce, enchantLevel, prettyName } from "./util.js";
import { WEAPON_DMG } from "./autotool.js";
import { BLADES, AWAKE, force, swinging, fedUnder } from "./chainsword.js";
import { SPECS } from "./gun_data.js";
const FIST = 1, OFF = "Offhand", TIER = { wooden: 0, golden: 0, stone: 1, copper: 1, iron: 2, diamond: 3, netherite: 4 };
const gear = (p) => p.getComponent("minecraft:equippable");
/** What a weapon deals in the hand, without enchantments. 0: not a weapon */
export function power(id = "") {
  if (BLADES.includes(id)) return force(id).damage;
  if (id === "minecraft:trident") return 9; if (id === "minecraft:mace") return 6;
  const m = /^(?:minecraft|qol):(\w+)_(sword|axe|spear)$/.exec(id); if (!m) return 0;
  return m[2] === "spear" ? 2 + (TIER[m[1]] ?? 0) : WEAPON_DMG[m[2]][m[1]] ?? 4;
}
/** The weapon under the barrel, or undefined. */
export function bayonet(player) { try { const it = gear(player)?.getEquipment(OFF); return power(it?.typeId) ? it : undefined; } catch { return undefined; } }
const family = (e, f) => { try { return !!e.getComponent("minecraft:type_family")?.hasTypeFamily(f); } catch { return false; } };
const pace = (p) => { try { const v = p.getVelocity(); return Math.hypot(v.x, v.z); } catch { return 0; } };
export const charging = (p) => { try { return swinging(p.id) || p.isSprinting === true && pace(p) > 0.15; } catch { return false; } };
/** What this blow is worth on this target: { total, base: what the game has dealt already, blade } */
export function blow(player, target) {
  const it = bayonet(player); let n = it ? power(it.typeId) : SPECS.melee.butt;
  if (it) n += 1.25 * enchantLevel(it, "sharpness") + (family(target, "undead") ? 2.5 * enchantLevel(it, "smite") : 0) + (family(target, "arthropod") ? 2.5 * enchantLevel(it, "bane_of_arthropods") : 0);
  return { total: n * (charging(player) ? SPECS.melee.charge : 1), base: FIST, blade: it };
}
/** Fire, a shove and the wear of the blade. */
export function after(player, target, it, creative) {
  if (!it) return;
  const fire = enchantLevel(it, "fire_aspect"), push = enchantLevel(it, "knockback");
  try { if (fire) target.setOnFire(4 * fire, true); } catch { /* it does not burn */ }
  try { if (push) { const v = player.getViewDirection(), n = Math.hypot(v.x, v.z) || 1; target.applyKnockback({ x: v.x / n * 0.5 * push, z: v.z / n * 0.5 * push }, 0.3); } } catch { /* it does not move */ }
  if (BLADES.includes(it.typeId)) {                                    // the one with the eye counts its blows, and shows it; the plain one does not wear
    const l = target.location, at = { x: l.x, y: l.y + 1, z: l.z }; fedUnder(player, it, (v) => gear(player).setEquipment(OFF, v), at);
    if (it.typeId === AWAKE) try { player.dimension.spawnParticle("qol:violet", at); } catch {}
    return;
  }
  if (creative) return;
  try {
    const d = it.getComponent("minecraft:durability"); if (!d || Math.random() * (1 + enchantLevel(it, "unbreaking")) >= 1) return;
    if (d.damage + 1 >= d.maxDurability) { gear(player).setEquipment(OFF, undefined); player.playSound("random.break"); return; }
    d.damage += 1; gear(player).setEquipment(OFF, it);
  } catch (e) { warnOnce("bayonet-wear", e); }
}
const worth = (it) => power(it?.typeId) && power(it.typeId) + 1.25 * enchantLevel(it, "sharpness");
const isChain = (it) => BLADES.includes(it?.typeId);
/** Under the barrel, in turn: the best ordinary blade of the bag, then the best chainsword, then nothing. An item is never gone and never twice: first it is seen in its new place, then it leaves the old one. Returns "on", "off" or "no". */
export function fitBayonet(player) {
  const say = (t) => { try { player.onScreenDisplay.setActionBar(t); } catch {} };
  try {
    const g = gear(player), bag = player.getComponent("minecraft:inventory").container, off = g.getEquipment(OFF);
    if (off && !power(off.typeId)) { say(`§eYour off hand is holding: ${prettyName(off.typeId)}`); return "no"; }
    const best = (kind) => { let at, most = 0; for (let i = 0; i < bag.size; i++) { const it = bag.getItem(i), n = isChain(it) === kind ? worth(it) : 0; if (n > most) { most = n; at = i; } } return at; };
    const next = off ? (isChain(off) ? undefined : best(true)) : best(false) ?? best(true);
    if (next === undefined && !off) { say("§eNo sword, axe, spear, trident, mace or chainsword in your bag"); return "no"; }
    if (next === undefined) {
      const free = [...Array(bag.size).keys()].reverse().find((i) => !bag.getItem(i)); if (free === undefined) { say("§eNo room in your bag for the blade"); return "no"; }
      g.setEquipment(OFF, undefined); if (g.getEquipment(OFF)) { say("§eThe blade will not come off"); return "no"; }
      bag.setItem(free, off); say("§7Bayonet off"); return "off";
    }
    const it = bag.getItem(next); g.setEquipment(OFF, it);
    if (g.getEquipment(OFF)?.typeId !== it.typeId) { say("§eThe game does not let that into the off hand"); return "no"; }
    bag.setItem(next, off); say(`§aBayonet: §f${NAMES[it.typeId] ?? prettyName(it.typeId)} §7(${power(it.typeId)} damage)`); return "on";
  } catch (e) { warnOnce("bayonet-fit", e); return "no"; }
}
const NAMES = Object.fromEntries(BLADES.map((id) => [id, id === AWAKE ? "Humbaba's Cursed Chainsword" : "Gilgamesh's Chainsword"]));
