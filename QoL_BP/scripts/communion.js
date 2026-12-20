// FOR CLAUDE: religion micropatch M4 (2.1.12). Read docs/RELIGION.md (contracts + board) and ../HANDOFF.md before changing this.
// THE FORESKIN REGENERATION POTION (`qol:regen_potion`, looks like communion wine) and the COMMUNION (`qol:communion`).
//   Potion: drinking it restores the foreskin (circ -> 0) and nothing else; a Jew / Muslim becomes atheist through faith.js's invariant. Satanists and Christians keep their faith.
//   Communion: a non-Christian who eats it becomes Christian (any faith, any circumcision, circumcision unchanged: this is a Satanist's way out). A CHRISTIAN eating it (any time, user 2026-12-17):
//   on Holy Sunday it refreshes the observance buff (`observe(player, "communion", {refresh:true})`, no cooldown); on any other day it does nothing (the item is used up).
// Recipes (shapeless, `recipes/`): Foreskin + water bottle -> potion; potion + bread -> Communion. Everything is gated by `cfg.faith` of the player (off = plain food).
import { world } from "@minecraft/server";
import { getCfg } from "./config.js";
import { faithOn, getFaith, setFaith, setCirc, observe, FAITH_LABEL } from "./faith.js";
import { warnOnce } from "./util.js";

export const POTION = "qol:regen_potion", COMMUNION = "qol:communion";
const say = (p, t) => { try { p.sendMessage(t); } catch {} };

export function drinkPotion(player) {
  try {
    if (!faithOn(getCfg(player))) return false;
    const from = getFaith(player), r = setCirc(player, 0, "potion");
    const msg = r.faith !== from ? ` You are now ${FAITH_LABEL[r.faith]}.` : "";
    say(player, r.changed ? `§eYour foreskin has grown back.${msg}` : "§7You drank it. Nothing to regrow.");
    return true;
  } catch (e) { warnOnce("drink-potion", e); return false; }
}

export function eatCommunion(player) {
  try {
    if (!faithOn(getCfg(player))) return false;
    if (getFaith(player) === "christian") { const r = observe(player, "communion", { refresh: true }); if (!r.applied) say(player, "§7The Communion does nothing for you today."); return r.applied; }
    const r = setFaith(player, "christian", "communion");
    say(player, r.ok ? `§eYou took Communion. You are now ${FAITH_LABEL.christian}.` : `§c${r.reason}`);
    return r.ok && r.changed;
  } catch (e) { warnOnce("eat-communion", e); return false; }
}

export function initCommunion() {
  // 2.1.13: Communion can be eaten any time (no cancelling at use). Christian off Holy Sunday = no effect; on Holy Sunday = refreshes the observance.
  world.afterEvents.itemCompleteUse.subscribe((e) => {
    try {
      const id = e.itemStack?.typeId;
      if (id === POTION) drinkPotion(e.source);
      else if (id === COMMUNION) eatCommunion(e.source);
    } catch (err) { warnOnce("communion-done", err); }
  });
}
