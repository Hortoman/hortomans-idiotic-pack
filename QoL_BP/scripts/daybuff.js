// FOR CLAUDE: religion balance pass part 1 (2.1.26; it replaces science.js of 2.1.20). Read docs/RELIGION.md (contracts + board) and ../HANDOFF.md before changing this.
// BASE DAY BUFFS: while a faith's own day runs (`faithDayActive`) its members carry the base buff below, refreshed every second (a 5 s effect, 12 s for night vision so it
// never flickers) and taken away at once, ONLY if this module gave it, when the day ends, the player changes faith, or the religion switch goes off. These are ON TOP of the
// observance acts of faith.js (`OBSERVANCE`, a bigger buff earned by one act). IDEAS the user handed to me ("give ideas and implement them yourself"), all numbers placeholders:
//   Atheist  Science Day (Wed sunlit):   Haste I                       (tinkering)
//   Christian Holy Sunday (Sun sunlit):  Regeneration I                (mercy). OBSERVANCE "turn the other cheek": hurting a PLAYER or VILLAGER that day
//                                         loses the buff for the rest of the day + Weakness I 60 s.
//   Jewish   Sabbath (Sat sunlit):       Resistance I + Saturation     (the day of rest: safe and fed; the Sabbath restrictions of days.js stay)
//   Muslim   Jumu'ah (Fri sunlit):       Speed I + Saturation          (the Saturation IS the fast: the hunger bar never drops; eating is punished by diet.js)
//   Satanist Black Sabbath (Sat night):  Night Vision + Strength I     (night predator). NO BEDS that night: a bed cannot be used (cancelled, he is told).
//   Jewish with the KIPPA ON THE HEAD (any day): Absorption I (2 golden hearts, 5 min), re-given every 5 minutes while it stays on.
// Everything is gated by the player's own `cfg.faith`; creative / spectator players get the buffs but are never punished.
import { world, system } from "@minecraft/server";
import { getCfg } from "./config.js";
import { faithOn, getFaith, onFaithChange } from "./faith.js";
import { faithDayActive, effectiveDay } from "./days.js";
import { isKippa, GLASSES } from "./kippa.js";
import { warnOnce } from "./util.js";

// [effect, amplifier, duration in ticks]; every one is refreshed once a second
export const BASE = {
  atheist: [["haste", 0, 100]],
  christian: [["regeneration", 0, 100]],
  jewish: [["resistance", 0, 100], ["saturation", 0, 40]],
  muslim: [["speed", 0, 100], ["saturation", 0, 40]],
  satanist: [["night_vision", 0, 240], ["strength", 0, 100]],
};
export const KIPPA_ABSORB = { effect: "absorption", amp: 0, ticks: 6000 };   // 5 min, given again every 6000 ticks
export const CHEEK_WEAKNESS_TICKS = 1200;                                   // 60 s
const granted = new Map();     // playerId -> Set of effect names WE gave (saturation is never removed: it is instant)
const broken = new Map();      // playerId -> effective day on which the Christian lost his buff
const kippaAt = new Map();     // playerId -> tick of the last Kippa absorption

function take(player) {
  const s = granted.get(player.id); if (!s) return;
  granted.delete(player.id);
  for (const n of s) { try { player.removeEffect(n); } catch (e) { warnOnce("daybuff-remove", e); } }
}
const headIsKippa = (p) => { try { const id = p.getComponent("minecraft:equippable")?.getEquipmentSlot("Head")?.getItem()?.typeId; return isKippa(id); } catch { return false; } };

const headIsGlasses = (p) => { try { return p.getComponent("minecraft:equippable")?.getEquipmentSlot("Head")?.getItem()?.typeId === GLASSES; } catch { return false; } };

export function daybuffTick(player, tick) {
  if (tick % 20 !== 0) return;
  try {
    const on = faithOn(getCfg(player));
    const faith = on ? getFaith(player) : null;
    // Kippa absorption (any day, a Jew with the Kippa on his head)
    if ((faith === "jewish" && headIsKippa(player)) || (faith === "atheist" && headIsGlasses(player))) {   // 2.14.0: glasses = the atheist's kippa
      if (tick - (kippaAt.get(player.id) ?? -1e9) >= KIPPA_ABSORB.ticks) { kippaAt.set(player.id, tick); try { player.addEffect(KIPPA_ABSORB.effect, KIPPA_ABSORB.ticks, { amplifier: KIPPA_ABSORB.amp, showParticles: false }); } catch (e) { warnOnce("daybuff-kippa", e); } }
    } else kippaAt.delete(player.id);
    const active = on && BASE[faith] && faithDayActive(player, faith) && !(faith === "christian" && broken.get(player.id) === effectiveDay());
    if (!active) { take(player); return; }
    const set = granted.get(player.id) ?? new Set();
    for (const [name, amp, dur] of BASE[faith]) {
      try { player.addEffect(name, dur, { amplifier: amp, showParticles: false }); if (name !== "saturation") set.add(name); } catch (e) { warnOnce("daybuff-add", e); }
    }
    granted.set(player.id, set);
  } catch (e) { warnOnce("daybuff-tick", e); }
}

const isCreativeLike = (p) => { const g = String(p.getGameMode()).toLowerCase(); return g === "creative" || g === "spectator"; };
const BED = /(^|:)bed$/;
export function initDaybuff() {
  onFaithChange((player, from) => { try { if (from) take(player); if (from === "jewish") kippaAt.delete(player.id); } catch (e) { warnOnce("daybuff-faith", e); } });
  // Christian: "turn the other cheek"
  world.afterEvents.entityHurt.subscribe((e) => {
    try {
      const p = e.damageSource?.damagingEntity, t = e.hurtEntity;
      if (!p || p.typeId !== "minecraft:player" || !t || t === p) return;
      if (!(t.typeId === "minecraft:player" || t.typeId === "minecraft:villager" || t.typeId === "minecraft:villager_v2")) return;
      if (!faithOn(getCfg(p)) || getFaith(p) !== "christian" || !faithDayActive(p, "christian")) return;
      if (broken.get(p.id) === effectiveDay()) return;
      broken.set(p.id, effectiveDay());
      take(p);
      if (!isCreativeLike(p)) { try { p.addEffect("weakness", CHEEK_WEAKNESS_TICKS, { amplifier: 0 }); } catch (err) { warnOnce("daybuff-weak", err); } }
      try { p.sendMessage("§cHoly Sunday: you struck a neighbour. The mercy is gone for today."); } catch {}
    } catch (err) { warnOnce("daybuff-cheek", err); }
  });
  // Satanist: no beds on Black Sabbath night
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      if (!BED.test(e.block?.typeId ?? "") || !faithDayActive(e.player, "satanist")) return;
      e.cancel = true; const p = e.player; system.run(() => { try { p.sendMessage("§5Black Sabbath: a Satanist does not sleep tonight."); } catch {} });
    } catch (err) { warnOnce("daybuff-bed", err); }
  });
}
export function daybuffForget(id) { granted.delete(id); broken.delete(id); kippaAt.delete(id); }
