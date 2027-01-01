// FOR CLAUDE: THE THINGS THAT BRING YOU BACK (his order, 2027-01-01, 20:04: "totems, foreskin necklaces, and phoenix downs as separate items", "the same reviving effect"). The Totem of Undying is the game's own again and does its work by itself.
// Ours are two: qol:foreskin_necklace (crafted) and qol:phoenix_down (falls from the Black Phoenix). Held in either hand they catch the blow that would have killed: world.beforeEvents.entityHurt (stable since @minecraft/server 2.6.0, game 26.10)
// is called off, and the player gets what a totem gives: 1 health, regeneration II 45 s, absorption II 5 s, fire resistance 40 s, everything else he had gone. Falling out of the world and /kill they do not stop, as a totem does not.
// NOT KNOWN UNTIL SEEN IN GAME: whether `damage` is counted before or after armour. If before, one in good armour loses it to a blow he would have survived.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
export const RELICS = { "qol:foreskin_necklace": { says: "§eThe necklace snaps. You do not.", sound: "random.totem" }, "qol:phoenix_down": { says: "§6§oSomething with black wings remembers you.", sound: "random.totem", also: "mob.phantom.swoop" } };
const TOTEM = "minecraft:totem_of_undying", NEVER = new Set(["void", "selfDestruct", "override"]), busy = new Set();
const slot = (p, s) => { try { return p.getComponent("minecraft:equippable")?.getEquipment(s); } catch { return undefined; } };
/** Which hand holds one: "Mainhand", "Offhand" or undefined. A real totem in a hand goes first: the game sees to that. */
export function held(p) { const a = slot(p, "Mainhand"), b = slot(p, "Offhand"); if (a?.typeId === TOTEM || b?.typeId === TOTEM) return undefined; return RELICS[a?.typeId] ? "Mainhand" : RELICS[b?.typeId] ? "Offhand" : undefined; }
/** Would this blow kill him? Absorption counts as health. */
export function deadly(p, damage) { let h = 20, a = 0; try { h = p.getComponent("minecraft:health").currentValue; } catch { return false; } try { a = ((p.getEffect("absorption")?.amplifier ?? -1) + 1) * 4; } catch {} return damage >= h + a; }
export function onBlow(ev) {
  const p = ev.hurtEntity; if (p?.typeId !== "minecraft:player") return false; if (busy.has(p.id)) { ev.cancel = true; return true; }          // the rest of the same tick does not count either
  if (NEVER.has(ev.damageSource?.cause) || !deadly(p, ev.damage)) return false; const hand = held(p); if (!hand) return false; ev.cancel = true; busy.add(p.id); system.run(() => { try { rise(p, hand); } catch (e) { warnOnce("relic", e); } system.runTimeout(() => busy.delete(p.id), 10); }); return true;
}
function rise(p, hand) {
  const eq = p.getComponent("minecraft:equippable"), it = eq.getEquipment(hand), r = RELICS[it?.typeId]; if (!r) return; eq.setEquipment(hand, undefined); const l = p.location;
  for (const e of p.getEffects?.() ?? []) try { p.removeEffect(e.typeId); } catch {}
  try { p.getComponent("minecraft:health").setCurrentValue(1); } catch {} try { p.extinguishFire?.(); } catch {}
  for (const [id, s, a] of [["regeneration", 45, 1], ["absorption", 5, 1], ["fire_resistance", 40, 0]]) try { p.addEffect(id, s * 20, { amplifier: a }); } catch (e) { warnOnce("relic-effect", e); }
  for (let i = 0; i < 3; i++) try { p.dimension.spawnParticle("minecraft:totem_particle", { x: l.x, y: l.y + 0.6 + i * 0.5, z: l.z }); } catch {}
  for (const s of [r.sound, r.also]) if (s) try { p.dimension.playSound(s, l); } catch {} try { p.sendMessage(r.says); } catch {}
}
export function initRelics() { world.beforeEvents.entityHurt?.subscribe((ev) => { try { onBlow(ev); } catch (e) { warnOnce("relic-blow", e); } }); }
