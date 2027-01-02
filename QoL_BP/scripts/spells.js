// ENCHANTMENTS ON GUNS AND CHAINSWORDS (his order and his picks, 2027-01-02, 05:53 and 06:10): the game's own enchantments with a meaning of ours, from the table or from books on an anvil.
// Guns: everything I offered but Punch. Chainsword: all. Exo armour keeps the ordinary ones.
// An item has ONE slot in the game's list, and bow and crossbow are two: so ours say "all", take whatever comes, and here each one that means nothing on them turns into its nearest relative. Nothing he paid for is lost. NOT TESTED IN GAME.
import { world, EnchantmentType } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const ON_GUN = { power: 5, flame: 1, piercing: 4, multishot: 1, quick_charge: 3, infinity: 1 }, ON_CHAIN = { sharpness: 5, smite: 5, fire_aspect: 2, knockback: 2, looting: 3, loyalty: 3 };
export const SPELL = { power: 0.1, sooner: 0.15, free: 1 / 3, rays: 0.4, pelletRays: 2, off: 6, burns: 5, back: 0.4, sharp: 1.25, smite: 2.5, fire: 4 };
const TO_GUN = { fire_aspect: "flame", fire_protection: "flame", punch: "piercing", knockback: "piercing", riptide: "piercing", breach: "piercing", lunge: "piercing", unbreaking: "quick_charge", efficiency: "quick_charge", loyalty: "quick_charge", feather_falling: "quick_charge", soul_speed: "quick_charge", swift_sneak: "quick_charge", depth_strider: "quick_charge", mending: "infinity", looting: "infinity", fortune: "infinity", silk_touch: "infinity", luck_of_the_sea: "infinity", channeling: "multishot", thorns: "multishot", wind_burst: "multishot" };
const TO_CHAIN = { flame: "fire_aspect", fire_protection: "fire_aspect", punch: "knockback", wind_burst: "knockback", fortune: "looting", silk_touch: "looting", luck_of_the_sea: "looting", infinity: "looting", unbreaking: "loyalty", mending: "loyalty", efficiency: "loyalty", quick_charge: "loyalty", riptide: "loyalty", channeling: "loyalty", lure: "loyalty", lunge: "loyalty", bane_of_arthropods: "sharpness" };
const CURSE = /^(vanishing|binding)$|curse/, GUN = /^qol:(laser_(gun|shotgun|rifle)|postal_(shotgun|rifle)|nailgun|chocolate_hose)_/, CHAIN = /^qol:(gilgamesh_chainsword|chainsword_(eyed|glimmer|breaking|awake|out))$/;
const book = (it) => it?.getComponent?.("minecraft:enchantable"), bare = (id) => String(id).replace(/^minecraft:/, "");
/** { enchantment: level } of an item */
export function spells(it) { const out = {}; try { for (const q of book(it)?.getEnchantments() ?? []) out[bare(q.type.id)] = q.level; } catch { /* none */ } return out; }
/** puts them on; what the game refuses beside another one (Multishot beside Piercing) is left out */
export function write(it, S) { let n = 0; const b = book(it); if (b) for (const [k, level] of Object.entries(S)) try { b.addEnchantment({ type: new EnchantmentType(k), level }); n++; } catch { /* the game's own rule */ } return n; }
/** the same sword or gun in another shape keeps them */
export const along = (from, to) => { const S = spells(from); if (Object.keys(S).length) write(to, S); return to; };
/** what these enchantments become on a gun or a chainsword: no level is thrown away that would have counted */
export function fitting(S, chain) {
  const own = chain ? ON_CHAIN : ON_GUN, to = chain ? TO_CHAIN : TO_GUN, out = {};
  for (const [k, n] of Object.entries(S)) if (own[k] || CURSE.test(k)) out[k] = n;
  for (const [k, n] of Object.entries(S)) { if (out[k]) continue; let t = to[k] ?? (chain ? "sharpness" : "power"); if (chain && t === "sharpness" && out.smite) t = "smite"; if (t === "piercing" && out.multishot || t === "multishot" && out.piercing) t = "power"; out[t] = Math.max(out[t] ?? 0, Math.min(own[t], n)); }
  return out;
}
/** @returns true if something on it had to change */
export function settle(it) {
  const gun = GUN.test(it?.typeId ?? ""), chain = CHAIN.test(it?.typeId ?? ""); if (!gun && !chain) return false; const S = spells(it), F = fitting(S, chain), a = Object.keys(S); if (a.every((k) => F[k] === S[k])) return false;
  const b = book(it); b.removeAllEnchantments(); write(it, F); return true;
}
// ---- what they do to a gun
const made = new Map();
export function charmed(gun, S) {
  if (!gun) return gun; const k = Object.keys(ON_GUN).map((n) => S[n] ?? 0).join(); if (k === "0,0,0,0,0,0") return gun; let m = made.get(gun); if (!m) made.set(gun, m = new Map()); if (m.has(k)) return m.get(k);
  const power = 1 + SPELL.power * (S.power ?? 0), g = { ...gun, damage: +(gun.damage * power).toFixed(2), power, pierce: 1 + (S.piercing ?? 0), rays: !!S.multishot, flame: !!S.flame, free: S.infinity ? SPELL.free : 0 };
  if (gun.alt) { g.alt = { ...gun.alt, cool: Math.max(1, Math.round(gun.alt.cool * (1 - SPELL.sooner * (S.quick_charge ?? 0)))) }; if (typeof gun.alt.damage === "number") g.alt.damage = +(gun.alt.damage * power).toFixed(2); }
  m.set(k, g); return g;
}
/** the two weaker rays of Multishot */
export const beside = (v) => [-1, 1].map((s) => { const a = s * SPELL.off * Math.PI / 180, c = Math.cos(a), n = Math.sin(a); return { x: v.x * c - v.z * n, y: v.y, z: v.x * n + v.z * c }; });
export function burn(hits) { for (const x of hits) try { if (!x.e.struck) x.e.setOnFire?.(SPELL.burns, true); } catch { /* it does not burn */ } }
// ---- and to a thrown chainsword. In the hand the game does it by itself
const family = (e, f) => { try { return !!e.getComponent("minecraft:type_family")?.hasTypeFamily(f); } catch { return false; } };
export const edge = (S, t) => SPELL.sharp * (S.sharpness ?? 0) + (S.smite && family(t, "undead") ? SPELL.smite * S.smite : 0);
export function thrown(S, t, v) {
  if (S.fire_aspect) try { t.setOnFire?.(SPELL.fire * S.fire_aspect, true); } catch { /* it does not burn */ }
  if (S.knockback) try { const n = Math.hypot(v.x, v.z) || 1; t.applyKnockback({ x: v.x / n * 0.6 * S.knockback, z: v.z / n * 0.6 * S.knockback }, 0.3); } catch { /* it does not move */ }
}
// ---- the eye goes into the plain sword at the crafting table, which makes a new item: what stood on the old one follows, for a minute
const laid = new Map();
export function initSpells() {
  world.afterEvents.playerInventoryItemChange?.subscribe((ev) => { try {
    const p = ev.player, was = ev.beforeItemStack, now = ev.itemStack, c = p.getComponent("minecraft:inventory").container;
    if (was?.typeId === "qol:gilgamesh_chainsword" && now?.typeId !== was.typeId) { const S = spells(was); if (Object.keys(S).length) laid.set(p.id, { S, name: was.nameTag, at: Date.now() }); }
    if (now?.typeId === "qol:gilgamesh_chainsword") laid.delete(p.id);
    const it = GUN.test(now?.typeId ?? "") || CHAIN.test(now?.typeId ?? "") ? c.getItem(ev.slot) : undefined; if (!it || it.typeId !== now.typeId) return; let change = settle(it);
    const l = laid.get(p.id); if (it.typeId === "qol:chainsword_eyed" && l && Date.now() - l.at < 60000 && !Object.keys(spells(it)).length && it.getDynamicProperty("qol:used") === undefined) { laid.delete(p.id); change = write(it, l.S) > 0; if (l.name) it.nameTag = l.name; }
    if (change) c.setItem(ev.slot, it);
  } catch (e) { warnOnce("spells", e); } });
  world.afterEvents.playerLeave.subscribe((e) => laid.delete(e.playerId));
}
