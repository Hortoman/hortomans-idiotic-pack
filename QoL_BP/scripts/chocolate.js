// FOR CLAUDE: read ../HANDOFF.md first. Random event CHOCOLATE RAIN (2.2.10; reworked 2.3.0): a copy of "rain" that exists only during the event (a script cannot add a weather type, and the
// user wants ordinary rain left alone). It imitates what rain does: brown drops and splashes only where the sky is open (column check around the player), a brown fog (fogs/qol_chocolate.json
// pushed with /fog), the song `qol.chocolate_rain` as the rain sound (loud under open sky, stopped when covered, with a short delay so a doorway does not flicker it), and
// Poison I + Slowness II once a second while nothing solid is above the player's head (a ray straight up ignores plants, like rain). Custom event of events.js (ants.js contract).
// Banner kind 9 (hud_gen.py). Not tested in game (mock test: tests/events2_test.mjs). The 2.2.12 report "nothing happened, not even the music" is UNEXPLAINED: this version shows what it is doing.
import { system, world } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { addIdiot } from "./idiot.js";

export const CHOCOLATE_TICKS = 2400;     // 2 minutes
export const SONG_TICKS = 435, SONG_VOLUME = 4;   // the song is 21.7 s long
export const FOG_ID = "qol:chocolate_fog", FOG_NAME = "qol_choc";
const BANNER = 9;
const states = new Map();                // playerId -> { dimId, t0, onEnd, song, cover }

// true when nothing solid sits between the player's head and the sky (plants and other passable blocks do not count)
export function exposedToSky(player) {
  const l = player.location, dim = player.dimension;
  try {
    if (typeof dim.getBlockFromRay === "function") {
      return !dim.getBlockFromRay({ x: l.x, y: l.y + 1.8, z: l.z }, { x: 0, y: 1, z: 0 }, { maxDistance: 320, includePassableBlocks: false, includeLiquidBlocks: false });
    }
  } catch { /* fall back */ }
  try {
    const top = dim.getTopmostBlock({ x: Math.floor(l.x), z: Math.floor(l.z) });
    return !top || top.y < Math.floor(l.y + 1.8);
  } catch { return false; }
}

const cmd = (player, c) => { try { player.runCommand(c); return true; } catch (e) { warnOnce("choc-cmd", e); return false; } };
// 2.4.0 (user: "chocolate rain music only sounds at the spot where the event triggers"): `playSound` is a sound AT A PLACE, so it stayed behind when you walked. The song is now also a MUSIC
// track (`music.qol.chocolate_rain`, same mechanism as the Hava Nagila of days.js), which plays everywhere with the player and loops; if `playMusic` is not available the old positional sound is the fallback.
export const MUSIC_TRACK = "music.qol.chocolate_rain";
function silence(player, s) {
  if (s.song < 0) return;
  s.song = -1;
  if (s.music) { try { player.stopMusic(); } catch { /* no stopMusic */ } s.music = false; }
  cmd(player, "stopsound @s qol.chocolate_rain");
}
function playSong(player, s, tick) {
  s.song = tick;
  try { player.playMusic(MUSIC_TRACK, { loop: true, fade: 0.5, volume: 1 }); s.music = true; return; } catch (e) { warnOnce("choc-music", e); }
  try { player.playSound("qol.chocolate_rain", { volume: SONG_VOLUME }); return; } catch (e) { warnOnce("choc-song", e); }
  try { player.playSound("qol.chocolate_rain"); } catch (e) { warnOnce("choc-song2", e); try { player.sendMessage("§8[chocolate rain: the song could not play]"); } catch {} }
}
export const fogOff = (player) => { try { player.runCommand(`fog @s remove ${FOG_NAME}`); } catch { /* no fog pushed */ } };

export const chocolateEvent = {
  active: (p) => states.has(p.id),
  start(player, onEnd, opts = {}) {
    if (states.has(player.id)) return false;
    const tick = system.currentTick;
    states.set(player.id, { dimId: player.dimension.id, t0: tick, onEnd, song: -1, cover: 0 });   // song: tick the song started, -1 = silent
    try { opts.banner?.(BANNER); } catch {}
    cmd(player, `fog @s push ${FOG_ID} ${FOG_NAME}`);
    let sky = false; try { sky = exposedToSky(player); } catch {}
    try { player.sendMessage(`§6§lCHOCOLATE RAIN.§r §7Something brown is falling from the sky. It is not chocolate. Do not taste it.`); } catch {}
    return true;
  },
  tick(player, tick) {
    const s = states.get(player.id); if (!s) return;
    const end = (msg) => { silence(player, s); fogOff(player); states.delete(player.id); try { player.sendMessage(msg); } catch {} try { s.onEnd?.(); } catch {} };
    let hp = 1; try { hp = player.getComponent("minecraft:health")?.currentValue ?? 1; } catch {}
    if (hp <= 0) { silence(player, s); fogOff(player); states.delete(player.id); return; }
    if (player.dimension.id !== s.dimId) { end("§8The brown sky is gone. The smell stays."); return; }
    if (tick - s.t0 > CHOCOLATE_TICKS) { end("§7The sky is finished. §8It was never chocolate."); return; }
    const dim = player.dimension, l = player.location;
    let exposed = null;
    if (tick % 10 === 0) {   // the rain sound: starts at once under open sky, stops after two covered looks in a row (20 ticks), starts over when you step out
      exposed = exposedToSky(player);
      if (exposed) { s.cover = 0; if (s.song < 0 || (!s.music && tick - s.song >= SONG_TICKS)) playSong(player, s, tick); }
      else if (++s.cover >= 2) silence(player, s);
    }
    if (tick % 2 === 0) {    // drops and splashes, only in columns whose sky is open; the height of the drops follows the ground
      const cache = new Map();
      for (let i = 0; i < 22; i++) {
        const a = Math.random() * 6.2832, d = 2 + Math.random() * 12;
        const x = l.x + Math.cos(a) * d, z = l.z + Math.sin(a) * d, key = Math.floor(x) + "," + Math.floor(z);
        try {
          let top = cache.get(key);
          if (top === undefined) { const b = dim.getTopmostBlock({ x: Math.floor(x), z: Math.floor(z) }); top = b ? b.y : -64; cache.set(key, top); }
          if (top > l.y + 40) continue;                       // a cliff or a roof far above: not this column
          if (top >= Math.floor(l.y + 2) && d < 6) continue;  // something solid close above the player's level: a roof or a tree near them
          const ground = Math.max(top + 1, l.y - 12);
          dim.spawnParticle("qol:chocolate_drop", { x, y: ground + 6 + Math.random() * 10, z });
          if (Math.random() < 0.35) dim.spawnParticle("qol:chocolate_splash", { x, y: ground + 0.05, z });
        } catch (e) { warnOnce("choc-particle", e); break; }
      }
    }
    if (tick % 20 === 0) {
      if (exposed === null) exposed = exposedToSky(player);
      if (exposed) {
        if (!s.tasted) { s.tasted = true; try { addIdiot(player, 2, "stood in the shit rain"); } catch {} }   // 2.4.0: once per event
        try { player.addEffect("poison", 100, { amplifier: 0, showParticles: true }); } catch (e) { warnOnce("choc-poison", e); }
        try { player.addEffect("slowness", 60, { amplifier: 1, showParticles: false }); } catch (e) { warnOnce("choc-slow", e); }
      }
    }
  },
};
export function chocolateForget(id) { states.delete(id); }

// a fog pushed by an event that was cut short (the game was closed) would stay on the player: clear it for everybody on load and when they spawn
export function initChocolate() {
  try { world.afterEvents.playerSpawn.subscribe((e) => { try { if (!states.has(e.player.id)) fogOff(e.player); } catch {} }); } catch (e) { warnOnce("choc-init", e); }
  system.runTimeout(() => { for (const p of world.getAllPlayers()) { try { if (!states.has(p.id)) fogOff(p); } catch {} } }, 100);
}
