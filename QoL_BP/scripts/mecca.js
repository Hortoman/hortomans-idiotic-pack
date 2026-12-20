// FOR CLAUDE: religion micropatch M6 (2.1.14). Read docs/RELIGION.md (contracts + board) and ../HANDOFF.md before changing this.
// THE KAABA (`qol:mecca_block`, block file blocks/mecca_block.json: an obsidian-textured cloth body with a gold band round its upper part;
// recipe recipes/mecca_block.json = 1 Foreskin + 1 obsidian, shapeless) and the HAJJ.
//   The block only counts when it is in the OVERWORLD within HAJJ_RADIUS (10) blocks of MECCA (idiot.js, the real coordinates 1:1).
//   Placing it there, or right-clicking one that is there, is ONE atomic interaction for that player:
//     a CIRCUMCISED non-Muslim -> Muslim (why = "hajj"; every faith can convert, a Satanist's exit);
//     an UNCIRCUMCISED non-Muslim -> message only; a placement is then UNDONE (the block is removed, the item handed back), a right-click changes nothing;
//     a MUSLIM -> the repeat Hajj = `observe(player, "hajj")` (Jumu'ah, placeholder buff, cooldown inside faith.js).
//   The block stays for everybody: each player converts alone. Away from MECCA it is a plain decorative block.
//   Gated by `cfg.faith` of the player: religion off = plain block. The Kaaba never makes a player an idiot.
import { world, system, ItemStack } from "@minecraft/server";
import { getCfg } from "./config.js";
import { faithOn, getFaith, getCirc, setFaith, observe, FAITH_LABEL } from "./faith.js";
import { MECCA } from "./idiot.js";
import { isCreative, warnOnce } from "./util.js";

export const MECCA_BLOCK = "qol:mecca_block";
export const HAJJ_RADIUS = 10;
const say = (p, t) => { try { p.sendMessage(t); } catch {} };

// Horizontal distance from the middle of the block column to MECCA.
export function nearMecca(dimId, x, z) { return dimId === "minecraft:overworld" && Math.hypot(x + 0.5 - MECCA.x, z + 0.5 - MECCA.z) <= HAJJ_RADIUS; }

// One Hajj interaction. -> { kind, ok, changed, reason }  kind: off | far | converted | refused | repeat | already
export function hajj(player, dimId, x, z) {
  try {
    if (!faithOn(getCfg(player))) return { kind: "off", ok: false, changed: false, reason: "The religion system is off." };
    if (!nearMecca(dimId, x, z)) return { kind: "far", ok: false, changed: false, reason: "This is not Mecca." };
    if (getFaith(player) === "muslim") {
      const r = observe(player, "hajj");
      if (!r.applied && r.reason) say(player, `§7${r.reason}`);
      return { kind: "repeat", ok: r.ok, changed: false, reason: r.reason };
    }
    if (getCirc(player) !== 1) {
      say(player, "§cThe Hajj needs a circumcised pilgrim. Nothing happens.");
      return { kind: "refused", ok: false, changed: false, reason: "Uncircumcised." };
    }
    const r = setFaith(player, "muslim", "hajj");
    if (r.ok && r.changed) say(player, `§aYou made the Hajj. You are now ${FAITH_LABEL.muslim}.`);
    return { kind: r.ok ? "converted" : "refused", ok: r.ok, changed: r.changed, reason: r.reason };
  } catch (e) { warnOnce("hajj", e); return { kind: "off", ok: false, changed: false, reason: "Error." }; }
}

const last = new Map();   // playerId -> tick of the last Hajj interaction (a click can raise two events)
const fresh = (p) => { const t = system.currentTick; if (t - (last.get(p.id) ?? -1e9) < 10) return false; last.set(p.id, t); return true; };

function undoPlacement(player, block) {
  try { block.setType("minecraft:air"); } catch (e) { warnOnce("hajj-undo", e); }
  if (isCreative(player)) return;
  try { player.getComponent("minecraft:inventory").container.addItem(new ItemStack(MECCA_BLOCK, 1)); } catch (e) { warnOnce("hajj-undo-item", e); }
}

export function initMecca() {
  world.afterEvents.playerPlaceBlock.subscribe((e) => {
    try {
      if (e.block.typeId !== MECCA_BLOCK || !fresh(e.player)) return;
      const l = e.block.location, r = hajj(e.player, e.block.dimension.id, l.x, l.z);
      if (r.kind === "refused") { const b = e.block, p = e.player; system.run(() => undoPlacement(p, b)); }
    } catch (err) { warnOnce("mecca-place", err); }
  });
  world.afterEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      if (e.block.typeId !== MECCA_BLOCK || e.isFirstEvent === false) return;
      if (e.itemStack?.typeId === MECCA_BLOCK) return;   // that click places a block, not a pilgrimage
      if (!fresh(e.player)) return;
      const l = e.block.location;
      hajj(e.player, e.block.dimension.id, l.x, l.z);
    } catch (err) { warnOnce("mecca-interact", err); }
  });
}
export function meccaForget(playerId) { last.delete(playerId); }

// Test menu helper: put a Mecca block in the player's inventory.
export function giveMecca(player) {
  try { player.getComponent("minecraft:inventory").container.addItem(new ItemStack(MECCA_BLOCK, 1)); return true; } catch (e) { warnOnce("give-mecca", e); return false; }
}
