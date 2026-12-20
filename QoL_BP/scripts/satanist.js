// FOR CLAUDE: religion micropatch M7 (2.1.15). Read docs/RELIGION.md (contracts + board) and ../HANDOFF.md before changing this.
// THE SATANIST'S THINGS.
//   Dead Bat (`qol:dead_bat`): a player who kills a BAT gets one (script drop; bats drop nothing in vanilla).
//   Dark Pact (`qol:dark_pact`, recipe recipes/dark_pact.json = Dead Bat + Foreskin, shapeless): a FOOD (2.1.18, like the Foreskin: eat it, `afterEvents.itemCompleteUse`).
//     Any non-Satanist becomes Satanist (why = "darkpact", any faith, any circumcision, circumcision unchanged). The game itself uses the eaten pact up,
//     so a Satanist (or a player with religion off) who eats one WASTES it (eating cannot be cancelled here; flagged to the user).
//   Baby kill: a player killing a BABY mob reports `observe(player, "babykill")`; faith.js decides (Satanist + Black Sabbath night window + cooldown).
//   (Black Sabbath's own base buff and the "no beds that night" rule are NOT built: design pass, like the other faiths' base buffs.)
// Everything is gated by `cfg.faith` of the player: religion off = the Dead Bat is not dropped and the Pact is an inert item.
import { world, ItemStack } from "@minecraft/server";
import { getCfg } from "./config.js";
import { faithOn, getFaith, setFaith, observe, FAITH_LABEL } from "./faith.js";
import { warnOnce } from "./util.js";

export const DEAD_BAT = "qol:dead_bat";
export const DARK_PACT = "qol:dark_pact";
const say = (p, t) => { try { p.sendMessage(t); } catch {} };

// -> { ok, changed, consumed, reason }
export function darkPact(player) {
  try {
    if (!faithOn(getCfg(player))) return { ok: false, changed: false, consumed: false, reason: "The religion system is off." };
    if (getFaith(player) === "satanist") { say(player, "§7You already belong to him. The pact is wasted."); return { ok: true, changed: false, consumed: false, reason: "Already Satanist." }; }
    const r = setFaith(player, "satanist", "darkpact");
    say(player, r.ok ? `§4You signed the Dark Pact. You are now ${FAITH_LABEL.satanist}.` : `§c${r.reason}`);
    return { ok: r.ok, changed: r.changed, consumed: r.ok && r.changed, reason: r.reason };
  } catch (e) { warnOnce("dark-pact", e); return { ok: false, changed: false, consumed: false, reason: "Error." }; }
}

const isBaby = (e) => { try { return !!e.getComponent("minecraft:is_baby"); } catch { return false; } };

export function initSatanist() {
  world.afterEvents.entityDie.subscribe((e) => {
    try {
      const killer = e.damageSource?.damagingEntity, dead = e.deadEntity;
      if (killer?.typeId !== "minecraft:player" || !dead) return;
      // 2.5.0 (owner: "dead bats to drop when killing a bat"): the Dead Bat drops whenever a player kills a bat, whatever the religion switch says (it used to need the switch on).
      if (dead.typeId === "minecraft:bat") {
        const dim = dead.dimension ?? killer.dimension;
        let loc = killer.location; try { loc = dead.location ?? loc; } catch {}
        dim.spawnItem(new ItemStack(DEAD_BAT, 1), loc);
      }
      if (faithOn(getCfg(killer)) && isBaby(dead)) observe(killer, "babykill");
    } catch (err) { warnOnce("satanist-die", err); }
  });
  world.afterEvents.itemCompleteUse.subscribe((e) => {
    try { if (e.itemStack?.typeId === DARK_PACT) darkPact(e.source); } catch (err) { warnOnce("satanist-eat", err); }
  });
}

// Test menu helper: put a Dead Bat or a Dark Pact in the player's inventory.
export function giveSatanItem(player, id) {
  try { player.getComponent("minecraft:inventory").container.addItem(new ItemStack(id, 1)); return true; } catch (e) { warnOnce("give-satan", e); return false; }
}
