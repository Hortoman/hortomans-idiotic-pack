// FOR CLAUDE (any instance): read ../HANDOFF.md before changing anything here, run ../handoff_check.py, and update both before handing the files back.
// JOCKEY VOICE (2.1.5): the chicken jockey scream (sound `qol.chicken_jockey`) came back as a SCRIPT voice, because the jockeys are vanilla mobs now (a resource
// pack cannot tell a baby zombie from an adult one in sounds.json). A baby zombie that is tagged `qol_event` or is riding a chicken screams when it is HURT
// and when it DIES, and now and then on its own while a player is near. `ALL_BABIES = true` would make every baby zombie scream. The vanilla zombie
// sounds still play underneath (a script cannot mute them).
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";

export const SOUND = "qol.chicken_jockey";
export const ALL_BABIES = false;
const AMBIENT_EVERY = 20, AMBIENT_CHANCE = 0.35, RADIUS = 24;
const lastHurt = new Map();   // entityId -> tick

const baby = (e) => { try { return !!e.getComponent("minecraft:is_baby"); } catch { return false; } };
const hasTag = (e, t) => { try { return e.hasTag(t); } catch { return false; } };
const ridingChicken = (e) => { try { return e.getComponent("minecraft:riding")?.entityRidingOn?.typeId === "minecraft:chicken"; } catch { return false; } };
export const isJockey = (e) => e?.typeId === "minecraft:zombie" && (ALL_BABIES ? baby(e) : (hasTag(e, "qol_event") || (baby(e) && ridingChicken(e))));
function scream(e, vol = 1) {
  try { e.dimension.playSound(SOUND, e.location, { volume: vol, pitch: 0.9 + Math.random() * 0.3 }); } catch (err) { warnOnce("voice-play", err); }
}
export function initVoice() {
  world.afterEvents.entityHurt.subscribe((ev) => {
    try {
      const e = ev.hurtEntity, t = system.currentTick;
      if (!isJockey(e) || t - (lastHurt.get(e.id) ?? -1e9) < 10) return;
      lastHurt.set(e.id, t); scream(e);
      if (lastHurt.size > 400) for (const [k, v] of lastHurt) if (t - v > 600) lastHurt.delete(k);
    } catch (err) { warnOnce("voice-hurt", err); }
  });
  world.afterEvents.entityDie.subscribe((ev) => { try { if (isJockey(ev.deadEntity)) scream(ev.deadEntity, 1.2); } catch (err) { warnOnce("voice-die", err); } });
  system.runInterval(timed("voice", () => {
    for (const p of world.getAllPlayers()) {
      try {
        const js = p.dimension.getEntities({ type: "minecraft:zombie", location: p.location, maxDistance: RADIUS }).filter(isJockey);
        if (js.length && Math.random() < AMBIENT_CHANCE) scream(js[Math.floor(Math.random() * js.length)], 0.8);
      } catch (err) { warnOnce("voice-ambient", err); }
    }
  }), AMBIENT_EVERY);
}
