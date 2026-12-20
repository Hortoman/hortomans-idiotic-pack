// FOR CLAUDE: read ../HANDOFF.md first. SCRIPT CRAFTING (2.2.10): the JSON recipes of `recipes/` still did not work in the user's game (F2, two attempts), so the same five recipes are
// ALSO done by script: Beta > Crafting. It counts the ingredients in the inventory, removes them and gives the result. Recipes (same as the JSON files):
//   Kippa (16 colours): 5 wool of that colour + 1 Foreskin | Communion: Foreskin Regeneration Potion + bread | Dark Pact: Dead Bat + Foreskin
//   Mecca block: Foreskin + obsidian | Foreskin Regeneration Potion: Foreskin + a bottle of water (any `minecraft:potion` is accepted; potion kind is not checked).
// Not tested in game (mock test: tests/craft_test.mjs).
import { ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const COLOURS = ["white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black"];
const kippaId = (c) => (c === "white" ? "qol:kippa" : `qol:kippa_${c}`);
export const RECIPES = [
  ...COLOURS.map((c) => ({ key: "kippa_" + c, title: `Kippa (${c.replace("_", " ")})`, sub: `5 ${c.replace("_", " ")} wool + 1 Foreskin`, need: { [`minecraft:${c}_wool`]: 5, "qol:foreskin": 1 }, result: kippaId(c) })),
  { key: "communion", title: "Communion", sub: "Foreskin Regeneration Potion + bread", need: { "qol:regen_potion": 1, "minecraft:bread": 1 }, result: "qol:communion" },
  { key: "dark_pact", title: "Dark Pact", sub: "Dead Bat + Foreskin", need: { "qol:dead_bat": 1, "qol:foreskin": 1 }, result: "qol:dark_pact" },
  { key: "mecca_block", title: "Mecca block", sub: "Foreskin + obsidian", need: { "qol:foreskin": 1, "minecraft:obsidian": 1 }, result: "qol:mecca_block" },
  { key: "regen_potion", title: "Foreskin Regeneration Potion", sub: "Foreskin + a bottle of water", need: { "qol:foreskin": 1, "minecraft:potion": 1 }, result: "qol:regen_potion" },
];
const say = (p, m) => { try { p.sendMessage(m); } catch {} };

export function craft(player, key) {
  const r = RECIPES.find((x) => x.key === key);
  if (!r) return { ok: false, why: "Unknown recipe." };
  try {
    const c = player.getComponent("minecraft:inventory").container;
    const have = {};
    for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it && r.need[it.typeId]) have[it.typeId] = (have[it.typeId] ?? 0) + it.amount; }
    const missing = Object.entries(r.need).filter(([id, n]) => (have[id] ?? 0) < n).map(([id, n]) => `${n - (have[id] ?? 0)} x ${id.replace("minecraft:", "").replace("qol:", "").replaceAll("_", " ")}`);
    if (missing.length) { const why = "Missing: " + missing.join(", "); say(player, "§c" + why); return { ok: false, why }; }
    for (const [id, n] of Object.entries(r.need)) {   // take the ingredients
      let left = n;
      for (let i = 0; i < c.size && left > 0; i++) {
        const it = c.getItem(i);
        if (!it || it.typeId !== id) continue;
        const take = Math.min(left, it.amount); left -= take;
        if (take === it.amount) c.setItem(i, undefined); else { it.amount -= take; c.setItem(i, it); }
      }
    }
    const rest = c.addItem(new ItemStack(r.result, 1));
    if (rest) player.dimension.spawnItem(rest, player.location);
    say(player, `§aCrafted: ${r.title}`);
    return { ok: true, why: "" };
  } catch (e) { warnOnce("craft", e); return { ok: false, why: "Error." }; }
}
