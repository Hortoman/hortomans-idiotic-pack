// THE GUN AS A WEAPON OF THE HAND (T52, his order 2026-12-31): the ordinary attack with a gun strikes with whatever weapon is in the OFF HAND, as a bayonet, for that weapon's own damage and enchantments. Nothing there: the butt.
// 2026-12-31: a script put the sword into the off hand. In his game it never arrived (his test, 2027-01-02): Bedrock lets no sword in there without an experiment.
// Since 2.112.0: "Bayonet" on the wheel asks WHICH weapon of his bag. It STAYS in the bag and the gun remembers it: nothing can be lost, and it wears there. To be seen it needs something in the off hand, for only that the model can ask:
// a thing of ours that may lie there (qol:fixed_1 to 12, make_lasers.py), invisible, locked to its slot, there only while a gun is held. Off hand full (totem, shield): the blade works all the same and is not drawn.
// The game deals the bare hand's 1 by itself and tells us after; the rest is asked for on top (gun_damage.js, `atop`). Running, or hanging from the chain, it counts half as much again. NOT TESTED IN GAME.
import { world, system, ItemStack, ItemLockMode } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { askForm } from "./forms.js";
import { timed } from "./ruler.js";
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
const isChain = (id) => BLADES.includes(id), worth = (it) => power(it?.typeId) && power(it.typeId) + 1.25 * enchantLevel(it, "sharpness"), same = (a, b) => a === b || (isChain(a) && isChain(b));          // the one with the eye changes its name as it opens
const bagOf = (p) => p.getComponent("minecraft:inventory")?.container, KEY = "qol:bayonet", picks = new Map();          // player id -> { id, slot } or null
const pick = (p) => { if (!picks.has(p.id)) { let c = null; try { c = JSON.parse(p.getDynamicProperty?.(KEY) ?? "null"); } catch { /* nothing remembered */ } picks.set(p.id, c); } return picks.get(p.id); };
function choose(p, c) { picks.set(p.id, c); try { p.setDynamicProperty?.(KEY, c ? JSON.stringify(c) : undefined); } catch (e) { warnOnce("bayonet-note", e); } }
/** The weapon under the barrel and how to change it where it lies: { it, put } or undefined */
export function mounted(player) {
  try {
    const c = pick(player), bag = bagOf(player);
    if (c && bag) { let at = same(bag.getItem(c.slot)?.typeId, c.id) ? c.slot : undefined; if (at === undefined) { let most = 0; for (let i = 0; i < bag.size; i++) { const it = bag.getItem(i), n = it && same(it.typeId, c.id) ? worth(it) : 0; if (n > most) { most = n; at = i; } } } if (at !== undefined) return { it: bag.getItem(at), put: (v) => bag.setItem(at, v) }; }
    const g = gear(player), it = g?.getEquipment(OFF); return power(it?.typeId) ? { it, put: (v) => g.setEquipment(OFF, v) } : undefined;          // somebody whose game does let it in
  } catch { return undefined; }
}
export const bayonet = (player) => mounted(player)?.it;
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
  if (!it) return; const put = mounted(player)?.put ?? (() => {});
  const fire = enchantLevel(it, "fire_aspect"), push = enchantLevel(it, "knockback");
  try { if (fire) target.setOnFire(4 * fire, true); } catch { /* it does not burn */ }
  try { if (push) { const v = player.getViewDirection(), n = Math.hypot(v.x, v.z) || 1; target.applyKnockback({ x: v.x / n * 0.5 * push, z: v.z / n * 0.5 * push }, 0.3); } } catch { /* it does not move */ }
  if (BLADES.includes(it.typeId)) {                                    // the one with the eye counts its blows, and shows it; the plain one does not wear
    const l = target.location, at = { x: l.x, y: l.y + 1, z: l.z }; fedUnder(player, it, put, at);
    if (it.typeId === AWAKE) try { player.dimension.spawnParticle("qol:violet", at); } catch {}
    return;
  }
  if (creative) return;
  try {
    const d = it.getComponent("minecraft:durability"); if (!d || Math.random() * (1 + enchantLevel(it, "unbreaking")) >= 1) return;
    if (d.damage + 1 >= d.maxDurability) { put(undefined); player.playSound("random.break"); return; }
    d.damage += 1; put(it);
  } catch (e) { warnOnce("bayonet-wear", e); }
}
const say = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch { /* */ } }, called = (it) => it.nameTag || NAMES[it.typeId] || prettyName(it.typeId);
/** Every weapon of the bag, the best first: { it, slot, n } */
export function weapons(player) { const bag = bagOf(player), out = []; for (let i = 0; i < bag.size; i++) { const it = bag.getItem(i), n = worth(it); if (n) out.push({ it, slot: i, n }); } return out.sort((a, b) => b.n - a.n); }
const TEX = { wooden: "wood", golden: "gold" }, icon = (id) => { const m = /^minecraft:(\w+)_(sword|axe)$/.exec(id); return m ? `textures/items/${TEX[m[1]] ?? m[1]}_${m[2]}` : id === "qol:gilgamesh_chainsword" ? "textures/items/qol_chainsword" : id.startsWith("qol:") ? `textures/items/qol_${id.slice(4)}` : /trident|mace/.test(id) ? `textures/items/${id.slice(10)}` : undefined; };
/** The button: which weapon of the bag goes under the barrel? Returns "on", "off" or "no". */
export async function fitBayonet(player) {
  try {
    const all = weapons(player), now = pick(player) && mounted(player)?.it; if (!all.length) { choose(player, null); dress(player); say(player, "§eNo sword, axe, spear, trident, mace or chainsword in your bag"); return "no"; }
    const f = new ActionFormData().title("Bayonet").body("Which weapon goes under the barrel? It stays in your bag. The attack button strikes with it, for its own damage and enchantments."), c = pick(player);
    for (const { it, slot } of all) f.button(`${called(it)}${c && c.slot === slot && same(c.id, it.typeId) ? " §2(on)" : ""}\n§8${Math.round(worth(it) * 10) / 10} damage`, icon(it.typeId)); if (now) f.button("Take it off");
    const r = await askForm(player, f, "bayonet"); if (!r || r.canceled || r.selection === undefined) return "no"; const w = all[r.selection];
    if (!w) { choose(player, null); dress(player); say(player, "§7Bayonet off"); return "off"; }
    if (bagOf(player).getItem(w.slot)?.typeId !== w.it.typeId) { say(player, "§eThat weapon is not there any more"); return "no"; }
    choose(player, { id: w.it.typeId, slot: w.slot }); const seen = dress(player); try { player.playSound("random.click"); } catch { /* */ } say(player, `§aBayonet: §f${called(w.it)}${seen ? "" : " §7(works, but your off hand is full, so it is not shown)"}`); return "on";
  } catch (e) { warnOnce("bayonet-fit", e); return "no"; }
}
// ---- what the model sees
const MARK = "qol:fixed_", GUN = /^qol:(laser_(gun|shotgun|rifle)|postal_(shotgun|rifle)|nailgun|chocolate_hose)_/, METAL = ["wooden", "stone", "copper", "iron", "golden", "diamond", "netherite"];
/** which of the twelve blades of the model this weapon is, 1 to 12 */
export function look(id) { const k = BLADES.indexOf(id); if (k >= 0) return 8 + k; if (id === "minecraft:trident") return 6; if (id === "minecraft:mace" || id.startsWith("qol:tantalum")) return 7; return METAL.findIndex((m) => id.includes(m + "_")) + 1 || 4; }
/** The sign in the off hand comes and goes with the gun. False: there is a blade and no room to show it */
export function dress(player) {
  const g = gear(player), bag = bagOf(player); if (!g || !bag) return true; const off = g.getEquipment(OFF), mine = off?.typeId?.startsWith(MARK), held = GUN.test(bag.getItem(player.selectedSlotIndex)?.typeId ?? ""), c = held && pick(player) ? mounted(player)?.it : undefined, want = c && !(off && !mine && off.typeId === c.typeId) ? MARK + look(c.typeId) : undefined;
  if (!want) { if (mine) g.setEquipment(OFF, undefined); return true; } if (off && !mine) return false; if (off?.typeId === want) return true;
  const it = new ItemStack(want, 1); try { it.lockMode = ItemLockMode.slot; it.keepOnDeath = true; } catch { /* */ } g.setEquipment(OFF, it); return true;
}
/** one that got loose: out of the bag with it */
function sweep(player) { const bag = bagOf(player); for (let i = 0; i < (bag?.size ?? 0); i++) if (bag.getItem(i)?.typeId.startsWith(MARK)) bag.setItem(i, undefined); }
export function initBayonet() {
  let n = 0; system.runInterval(timed("bayonet", () => { n++; for (const p of world.getAllPlayers()) try { dress(p); if (n % 20 === 0) sweep(p); } catch (e) { warnOnce("bayonet-sign", e); } }), 5);
  world.afterEvents.entitySpawn.subscribe((e) => { try { if (e.entity?.typeId === "minecraft:item" && e.entity.getComponent("minecraft:item")?.itemStack?.typeId.startsWith(MARK)) e.entity.remove(); } catch { /* gone already */ } });
  world.afterEvents.playerLeave.subscribe((e) => picks.delete(e.playerId));
}
const NAMES = Object.fromEntries(BLADES.map((id) => [id, id === AWAKE ? "Humbaba's Cursed Chainsword" : "Gilgamesh's Chainsword"]));
