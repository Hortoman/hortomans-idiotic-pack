// TANTALUM GEAR (his order, 2027-01-01, 20:20 and 21:41). The Black Phoenix lets a Tantalum Upgrade fall. With it in the hand he taps a smithing table, picks what it goes into, and it costs the upgrade and one tantalum ingot. Enchantments, name and wear stay.
//   Martian exo armour   from diamond alone: netherite is its counterpart, for defence (his word, 2027-01-02, 05:53). Protects like diamond, and every piece gives +1 to whatever he fights with (Terran exo armour may come later)
//   sword and axe        2 more than netherite. None of it is safe from lava: that is what netherite is for
//   the tantalum guns    the same gun, marked (a property of the item, and a line under its name): its ABILITY is ready sooner, reaches farther and throws harder; its damage stays. More damage only from the armour
// Why not the game's own smithing recipe: Bedrock takes nothing but a netherite ingot as its third item, whatever tags another one has (MCPE-191386). Items, pictures: make_exo.py. NOT TESTED IN GAME.
import { world, system, ItemStack, EnchantmentType, BlockPermutation } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { askForm } from "./forms.js";
import { charmed, spells } from "./spells.js";
import { warnOnce } from "./util.js";
export const UPGRADE = "qol:tantalum_upgrade", INGOT = "qol:tantalum", MARK = "qol:tantalum", PIECES = { Head: "helmet", Chest: "chestplate", Legs: "leggings", Feet: "boots" };
const EXO = /^qol:martian_exo_/, TAKES = /^minecraft:(diamond)_(helmet|chestplate|leggings|boots|sword|axe)$/, GUN = /^qol:(laser_(gun|shotgun|rifle)|postal_(shotgun|rifle)|nailgun)_/;
/** how many pieces he wears: +1 each. Looked up once a tick */
const seen = new Map();
export function plus(p) {
  if (p?.typeId !== "minecraft:player") return 0; const now = system.currentTick, s = seen.get(p.id); if (s?.at === now) return s.n; let n = 0;
  try { const q = p.getComponent("minecraft:equippable"); for (const k in PIECES) if (EXO.test(q.getEquipment(k)?.typeId ?? "")) n++; } catch { n = 0; } seen.set(p.id, { at: now, n }); return n;
}
/** for the guns, which hit many times a second: once in each half second and target, as with any other weapon */
const paid = new Map();
export function once(p, id) { const n = plus(p); if (!n) return 0; const k = p.id + id, now = system.currentTick; if (now - (paid.get(k) ?? -99) < 10) return 0; if (paid.size > 200) paid.clear(); paid.set(k, now); return n; }
let quiet = false;
/** the guns reckon for themselves (gun_damage.js): while they strike, the game's own event adds nothing */
export function quietly(f) { quiet = true; try { return f(); } finally { quiet = false; } }
const BLOWS = new Set(["entityAttack", "projectile", "maceSmash", "ramAttack"]);
export function onBlow(ev) { const s = ev.damageSource, p = s?.damagingEntity; if (quiet || ev.cancel || !(ev.damage > 0) || !BLOWS.has(s?.cause) || p?.typeId !== "minecraft:player" || p.id === ev.hurtEntity?.id) return; const n = plus(p); if (n) ev.damage += n; }
// ---- ARMOUR TOUGHNESS (his "absorption", 2027-01-02, 05:44: the second number on diamond and netherite). Diamond has 2 a piece, netherite 3; the suit has diamond's. An item of a pack can only carry the armour points, so the toughness is reckoned here: the blow is made smaller before it lands, until the game's own sum comes out as it would for diamond
const POINTS = { leather: [1, 3, 2, 1], copper: [2, 4, 3, 1], golden: [2, 5, 3, 1], chainmail: [2, 5, 4, 1], iron: [2, 6, 5, 2], diamond: [3, 8, 6, 3], netherite: [3, 8, 6, 3], turtle: [2, 0, 0, 0], martian_exo: [3, 8, 6, 3] }, ROW = ["helmet", "chestplate", "leggings", "boots"];
export const TOUGH = 2, TOUGH_LINE = "§r§9+2 Armor Toughness";
const HARD = new Set(["entityAttack", "projectile", "entityExplosion", "blockExplosion", "maceSmash", "ramAttack", "anvil", "fallingBlock", "lightning", "fire", "fireTick", "lava", "contact", "thorns", "stalactite", "fireworks", "campfire", "soulCampfire", "magma"]);
/** what is left of a blow. A heavy one eats into the points, toughness holds against that */
export const left = (blow, points, tough) => blow * (1 - Math.min(20, Math.max(points / 5, points - 4 * blow / (tough + 8))) / 25);
export function soften(blow, points, game, own) { if (!(own > 0) || !(blow > 0)) return blow; const goal = left(blow, points, game + own); let a = 0, b = blow; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (left(m, points, game) > goal) b = m; else a = m; } return b; }
export function onTaken(ev) {
  const p = ev.hurtEntity; if (ev.cancel || p?.typeId !== "minecraft:player" || !(ev.damage > 0) || !HARD.has(ev.damageSource?.cause)) return; let points = 0, game = 0, own = 0; const q = p.getComponent("minecraft:equippable");
  for (const k in PIECES) { const m = /^(?:minecraft|qol):([a-z_]+)_(helmet|chestplate|leggings|boots)$/.exec(q?.getEquipment(k)?.typeId ?? ""); if (!m) continue; points += POINTS[m[1]]?.[ROW.indexOf(m[2])] ?? 0; if (m[1] === "martian_exo") own += TOUGH; else game += m[1] === "netherite" ? 3 : m[1] === "diamond" ? 2 : 0; }
  if (own) ev.damage = soften(ev.damage, points, game, own);
}
/** the line on the piece, as the game writes it on diamond */
export function labelled(it) { if (!it || !EXO.test(it.typeId)) return false; const l = it.getLore(); if (l.includes(TOUGH_LINE)) return false; it.setLore([TOUGH_LINE, ...l]); return true; }
// ---- the guns
export const BOOST = { cool: 0.6, full: 0.6, pierce: 3, reach: 1.35, cone: 1.2, width: 1.4, throw: 1.3, push: 1.2, lasts: 1.6, least: 1.6, slow: 1.5, carry: 1.3 };          // times so much; pierce: so many bodies more
const made = new Map();
/** the same gun with the better ability */
export function boosted(gun) {
  let g = made.get(gun); if (g) return g; const alt = { ...gun.alt }; for (const [k, v] of Object.entries(BOOST)) if (alt[k] !== undefined) alt[k] = k === "pierce" ? alt[k] + v : Array.isArray(alt[k]) ? alt[k].map((x) => +(x * v).toFixed(2)) : /cool|full|lasts|least|slow/.test(k) ? Math.round(alt[k] * v) : +(alt[k] * v).toFixed(2); g = { ...gun, alt, exo: true }; made.set(gun, g); return g;
}
export const marked = (it) => { try { return !!it && GUN.test(it.typeId) && it.getDynamicProperty(MARK) === true; } catch { return false; } };
/** the gun as it lies in his hand now */
export function inHand(p, gun) { if (!gun?.alt) return gun; try { const it = p.getComponent("minecraft:inventory").container.getItem(p.selectedSlotIndex); return charmed(marked(it) ? boosted(gun) : gun, spells(it)); } catch { return gun; } }
export function mark(it) { it.setDynamicProperty(MARK, true); it.setLore(["§r§bTantalum Upgrade", "§r§7Its ability: sooner, farther, harder"]); return it; }
// ---- the smithing table
/** what the upgrade makes of it: the name of the new thing, "gun" for the same one marked, or undefined */
export function becomes(it) { if (!it) return undefined; if (GUN.test(it.typeId)) return marked(it) ? undefined : "gun"; const m = TAKES.exec(it.typeId); return m ? (m[2] === "sword" || m[2] === "axe" ? `qol:tantalum_${m[2]}` : `qol:martian_exo_${m[2]}`) : undefined; }
/** a new thing with everything the old one had */
export function turned(it) {
  const to = becomes(it); if (!to) return undefined; if (to === "gun") { const g = it.clone(); return mark(g); } const n = new ItemStack(to, 1);
  try { const a = it.getComponent("minecraft:durability"), b = n.getComponent("minecraft:durability"); if (a && b) b.damage = Math.min(b.maxDurability - 1, Math.round(a.damage / a.maxDurability * b.maxDurability)); } catch (e) { warnOnce("exo-wear", e); }
  try { const a = it.getComponent("minecraft:enchantable"), b = n.getComponent("minecraft:enchantable"); for (const q of a?.getEnchantments() ?? []) try { b.addEnchantment({ type: new EnchantmentType(q.type.id), level: q.level }); } catch (e) { warnOnce("exo-enchant", e); } } catch (e) { warnOnce("exo-enchants", e); }
  if (it.nameTag) n.nameTag = it.nameTag; try { const l = it.getLore(); if (l.length) n.setLore(l); labelled(n); } catch {} return n;
}
const pretty = (id) => id.replace(/^\w+:/, "").split("_").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ");
const box = (p) => p.getComponent("minecraft:inventory").container;
export function choices(p) {
  const out = [], c = box(p); for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (becomes(it)) out.push({ slot: i, it }); }
  try { const q = p.getComponent("minecraft:equippable"); for (const k of [...Object.keys(PIECES), "Offhand"]) { const it = q.getEquipment(k); if (becomes(it)) out.push({ worn: k, it }); } } catch {} return out;
}
const find = (c, id) => { for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === id) return i; return -1; };
const take = (c, id) => { const i = find(c, id); if (i < 0) return false; const it = c.getItem(i); if (it.amount > 1) { it.amount--; c.setItem(i, it); } else c.setItem(i, undefined); return true; };
export function forge(p, w) {
  const c = box(p), free = String(p.getGameMode?.() ?? "").toLowerCase() === "creative", q = p.getComponent("minecraft:equippable"), now = w.worn ? q.getEquipment(w.worn) : c.getItem(w.slot); if (!now || now.typeId !== w.it.typeId || !becomes(now)) return "moved"; if (!free && (find(c, UPGRADE) < 0 || find(c, INGOT) < 0)) return "poor";
  const n = turned(now); if (!n) return "moved"; if (!free) { take(c, UPGRADE); take(c, INGOT); } if (w.worn) q.setEquipment(w.worn, n); else c.setItem(w.slot, n); try { p.playSound("smithing_table.use"); } catch {} return "done";
}
async function open(p) {
  const L = choices(p), c = box(p), say = (t) => { try { p.sendMessage(t); } catch {} }; if (!L.length) { say("§7The Tantalum Upgrade goes into §fdiamond armour, a diamond sword or axe§7, or into a §fgun that eats tantalum§7. You carry none."); return; }
  const f = new ActionFormData().title("Tantalum Upgrade").body(find(c, INGOT) < 0 ? "§cIt also takes one tantalum ingot." : "§7Costs the upgrade and one tantalum ingot. Enchantments stay. It burns in lava.");
  for (const { it, worn } of L) { const to = becomes(it); f.button(`${it.nameTag ?? pretty(it.typeId)}${worn ? " §8(worn)§r" : ""}\n§3${to === "gun" ? "better ability" : "→ " + pretty(to)}`); } f.button("Leave it");
  const r = await askForm(p, f, "exo"); if (!r || r.canceled || r.selection === undefined || r.selection >= L.length) return; const s = forge(p, L[r.selection]); if (s === "poor") say("§cYou need the upgrade and one tantalum ingot."); else if (s === "moved") say("§7It is not where it was."); else { const t = becomes(L[r.selection].it); say(t === "gun" ? "§bIt hums differently." : `§b${pretty(t)}.`); }
}
/** a custom axe does not strip wood by itself */
export function strip(block) { const id = block?.typeId ?? "", m = /^minecraft:(?!stripped_)(\w+_(?:log|wood|stem|hyphae)|bamboo_block)$/.exec(id); if (!m) return false; try { block.setPermutation(BlockPermutation.resolve(`minecraft:stripped_${m[1]}`, { pillar_axis: block.permutation.getState("pillar_axis") })); return true; } catch (e) { warnOnce("exo-strip", e); return false; } }
export function initExo() {
  world.beforeEvents.entityHurt?.subscribe((ev) => { try { onBlow(ev); onTaken(ev); } catch (e) { warnOnce("exo-blow", e); } });
  world.afterEvents.playerInventoryItemChange?.subscribe((ev) => { try { if (!EXO.test(ev.itemStack?.typeId ?? "")) return; const c = box(ev.player), it = c.getItem(ev.slot); if (labelled(it)) c.setItem(ev.slot, it); } catch (e) { warnOnce("exo-label", e); } });
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    const id = e.itemStack?.typeId, b = e.block, p = e.player; if (b?.typeId === "minecraft:smithing_table" && (id === UPGRADE || (e.itemStack && becomes(e.itemStack) && find(box(p), UPGRADE) >= 0))) { e.cancel = true; if (e.isFirstEvent !== false) system.run(() => open(p).catch((x) => warnOnce("exo-form", x))); return; }
    if (id === "qol:tantalum_axe" && e.isFirstEvent !== false && /_(log|wood|stem|hyphae)$|bamboo_block$/.test(b?.typeId ?? "")) system.run(() => { if (strip(b)) try { b.dimension.playSound("use.wood", b.location); } catch {} });
  });
}
