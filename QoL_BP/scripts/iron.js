// FOR CLAUDE: iron that rusts as copper greens (his order, 2027-01-01). Blocks, textures and recipes come from ../make_iron.py. The ages: clean, stained, rusted, corroded.
// - Blocks without wax carry the component qol:rusts and get the game's random ticks. Water makes it quick (rust needs it), dry Mars slow. Waxed ones carry nothing and cost nothing.
// - Honeycomb in the hand waxes, an axe takes the wax off, then one age after the other. Vanilla iron blocks are left alone: nobody's old house starts to rust.
import { world, system } from "@minecraft/server";
import { warnOnce, mainhandSlot, isCreative } from "./util.js";
import { FORMS, AGES } from "./iron_data.js";
const BY = new Map(); for (const form of FORMS) AGES.forEach((a, age) => { for (const wax of [false, true]) BY.set(`qol:${wax ? "waxed_" : ""}${a}${form}`, { form, age, wax }); });
/** { form, age 0..3, wax } of one of these blocks, or undefined */
export const ironOf = (id) => BY.get(id);
export const ironId = (form, age, wax) => `qol:${wax ? "waxed_" : ""}${AGES[age]}${form}`;
export const CHANCE = { dry: 0.057, wet: 0.24, mars: 0.014 };          // for each random tick; dry is the copper's own number, the rest is my choice
const AROUND = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
export function rustTick(block, roll = Math.random()) {
  const k = ironOf(block.typeId); if (!k || k.wax || k.age > 2) return false; let c = block.dimension.id === "qol:mars" ? CHANCE.mars : CHANCE.dry; if (roll >= CHANCE.wet) return false;
  if (roll >= c && !AROUND.some(([x, y, z]) => { try { const b = block.offset({ x, y, z }); return b && /water|bubble_column/.test(b.typeId); } catch { return false; } })) return false;
  block.setType(ironId(k.form, k.age + 1, false)); return true;
}
/** what the thing in his hand makes of this block: the id it turns into, or undefined */
export function worked(blockId, itemId) {
  const k = ironOf(blockId); if (!k || !itemId) return undefined;
  if (itemId === "minecraft:honeycomb") return k.wax ? undefined : { to: ironId(k.form, k.age, true), sound: "copper.wax.on", dust: "minecraft:wax_particle" };
  if (/_axe$/.test(itemId)) return k.wax ? { to: ironId(k.form, k.age, false), sound: "copper.wax.off", dust: "minecraft:wax_particle" } : k.age ? { to: ironId(k.form, k.age - 1, false), sound: "scrape", dust: "minecraft:wax_particle" } : undefined;
}
function spend(player, item) {          // one comb, or a little of the axe
  if (isCreative(player)) return; const slot = mainhandSlot(player), held = slot?.getItem?.(); if (!held || held.typeId !== item) return;
  if (item === "minecraft:honeycomb") { if (held.amount > 1) { held.amount--; slot.setItem(held); } else slot.setItem(undefined); return; }
  const d = held.getComponent("minecraft:durability"); if (!d) return; if (d.damage + 1 >= d.maxDurability) { slot.setItem(undefined); player.playSound("random.break"); } else { d.damage++; slot.setItem(held); }
}
export function initIron() {
  system.beforeEvents?.startup?.subscribe?.((ev) => { try { ev.blockComponentRegistry?.registerCustomComponent("qol:rusts", { onRandomTick: (e) => { try { rustTick(e.block); } catch (x) { warnOnce("iron-rust", x); } } }); } catch (x) { warnOnce("iron-register", x); } });
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      const w = worked(e.block.typeId, e.itemStack?.typeId); if (!w) return; e.cancel = true; if (e.isFirstEvent === false) return; const { block, player } = e, item = e.itemStack.typeId, was = block.typeId;
      system.run(() => { try { if (block.typeId !== was) return; block.setType(w.to); const l = block.center(); block.dimension.playSound(w.sound, l); for (let i = 0; i < 6; i++) block.dimension.spawnParticle(w.dust, { x: l.x + (Math.random() - 0.5) * 1.2, y: l.y + (Math.random() - 0.5) * 1.2, z: l.z + (Math.random() - 0.5) * 1.2 }); spend(player, item); } catch (x) { warnOnce("iron-work", x); } });
    } catch (x) { warnOnce("iron-use", x); }
  });
}
