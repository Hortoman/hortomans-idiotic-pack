// FOR CLAUDE: read ../HANDOFF.md first. Random event BAAL (2.2.10, user request). Baal's picture flashes on the whole screen, then stays at a low alpha (hud_gen.py, token
// "§v§<a-e>"; textures/ui/qol_baal.png is a PLACEHOLDER until the user sends the real image). Every BAAL_HIT_TICKS the player takes BAAL_DAMAGE (magic) until they KILL A NEUTRAL MOB
// (the sacrifice; two goats are spawned nearby so there is always one). At the last tick a BELIEVER (religion system on, faith christian / jewish / muslim: NOT satanist, NOT atheist) is
// saved by their god: long white flash, angelic sound `qol.angel`, "Your devotion banished Baal." Satanists and atheists get no rescue. Custom event of events.js (ants.js contract).
// Not tested in game (mock test: tests/events2_test.mjs).
import { system, world } from "@minecraft/server";
import { getCfg } from "./config.js";
import { faithOn, getFaith } from "./faith.js";
import { flash } from "./screenfx.js";
import { warnOnce } from "./util.js";
import { addIdiot } from "./idiot.js";

export const BAAL_HIT_TICKS = 80, BAAL_DAMAGE = 1, BAAL_LIMIT = 6000;
const BANNER = 10, OVERLAY_STEP_TICKS = 8;
export const NEUTRAL = new Set(["minecraft:goat", "minecraft:wolf", "minecraft:bee", "minecraft:polar_bear", "minecraft:llama", "minecraft:trader_llama", "minecraft:panda", "minecraft:dolphin",
  "minecraft:iron_golem", "minecraft:enderman", "minecraft:zombie_pigman", "minecraft:zombified_piglin", "minecraft:piglin", "minecraft:spider", "minecraft:cave_spider", "minecraft:fox"]);
const states = new Map();      // playerId -> { dimId, t0, next, onEnd, goats: [entity] }

export const believer = (player) => { try { return faithOn(getCfg(player)) && ["christian", "jewish", "muslim"].includes(getFaith(player)); } catch { return false; } };
// overlay step for hud.js: 0..3 while it flashes and fades, 4 = the steady low alpha, -1 when no curse is active
export function baalStep(id, tick) {
  const s = states.get(id);
  if (!s) return -1;
  const intro = Math.floor((tick - s.t0) / OVERLAY_STEP_TICKS);
  if (intro < 4) return Math.max(0, intro);
  return heartStep(tick - (s.next - BAAL_HIT_TICKS));
}
// 2.3.1 (user): the faint Baal pulses like a heartbeat in time with the damage. d = ticks since the last hit: a hard beat on the hit, a softer second beat, then rest.
export function heartStep(d) {
  if (d < 0) return 4;
  if (d < 3) return 0;      // beat 1 (the hit)
  if (d < 6) return 2;
  if (d < 10) return 4;
  if (d < 13) return 1;     // beat 2
  if (d < 17) return 3;
  return 4;
}
const say = (p, m) => { try { p.sendMessage(m); } catch {} };
const hp = (p) => { try { return p.getComponent("minecraft:health")?.currentValue ?? 20; } catch { return 20; } };
function finish(player, s, msg) {
  states.delete(player.id);
  say(player, msg);
  for (const g of s.goats) { try { if (g.isValid) system.runTimeout(() => { try { if (g.isValid) g.remove(); } catch {} }, 2400); } catch {} }
  try { s.onEnd?.(); } catch {}
}

export const baalEvent = {
  active: (p) => states.has(p.id),
  start(player, onEnd, opts = {}) {
    if (states.has(player.id)) return false;
    const tick = system.currentTick, goats = [];
    const l = player.location;
    for (let i = 0; i < 2; i++) {        // the sacrifice is always at hand
      try {
        const g = player.dimension.spawnEntity("minecraft:goat", { x: l.x + (i ? 4 : -4), y: l.y + 1, z: l.z + (i ? -2 : 3) });
        g.addTag("qol_event"); goats.push(g);
      } catch (e) { warnOnce("baal-goat", e); }
    }
    states.set(player.id, { dimId: player.dimension.id, t0: tick, next: tick + BAAL_HIT_TICKS, onEnd, goats });
    try { opts.banner?.(BANNER); } catch {}
    try { player.playSound("qol.baal", { volume: 1 }); } catch {}
    say(player, "§4§lHe demands a sacrifice...");
    return true;
  },
  tick(player, tick) {
    const s = states.get(player.id); if (!s) return;
    if (hp(player) <= 0) { states.delete(player.id); say(player, "§4He took what was His."); try { addIdiot(player, 5, "let a goat-headed devil kill you"); } catch {} return; }
    if (player.dimension.id !== s.dimId) { finish(player, s, "§8He lost your trail."); return; }
    if (tick - s.t0 > BAAL_LIMIT) { finish(player, s, "§8He looks away. The hunger passes."); return; }
    if (tick < s.next) return;
    s.next = tick + BAAL_HIT_TICKS;
    if (hp(player) - BAAL_DAMAGE <= 0.5 && believer(player)) {   // the last tick: a god saves a believer
      flash(player.id, tick, 16);
      try { player.playSound("qol.angel", { volume: 1 }); } catch {}
      try { player.addEffect("regeneration", 200, { amplifier: 2, showParticles: false }); player.addEffect("resistance", 200, { amplifier: 4, showParticles: false }); } catch {}
      try { player.onScreenDisplay.setActionBar("§f§lA light you cannot name stands between you and Him."); } catch {}
      finish(player, s, "§f§lA light you cannot name stands between you and Him.");
      return;
    }
    try { player.applyDamage(BAAL_DAMAGE, { cause: "magic" }); } catch (e) { warnOnce("baal-hit", e); }
    try { player.playSound("mob.warden.heartbeat", { volume: 1 }); } catch { /* no heartbeat sound: the picture still pulses */ }
  },
};
export function baalForget(id) { states.delete(id); }

export function initBaal() {
  world.afterEvents.entityDie.subscribe((e) => {
    try {
      const killer = e.damageSource?.damagingEntity;
      if (!killer || killer.typeId !== "minecraft:player") return;
      const s = states.get(killer.id);
      if (!s || !NEUTRAL.has(e.deadEntity?.typeId)) return;
      finish(killer, s, "§4He is satisfied. §8For now.");
      try { addIdiot(killer, 1, "sacrificed a poor animal to Baal"); } catch {}
    } catch (err) { warnOnce("baal-die", err); }
  });
}
