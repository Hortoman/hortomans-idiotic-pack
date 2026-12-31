// THE SONG OF THE CHOCOLATE HOSE (T54, his order 2026-12-31): it begins where the singing begins, stops when he stops, and goes on from there if he shoots again soon.
// The game cannot start a sound in its middle. So the song lies in the pack ten times, each time beginning a second later (make_gun_fx.py, `song`), and we play the one that begins where it stopped. NOT TESTED IN GAME.
import { system } from "@minecraft/server";
import { SPECS } from "./gun_data.js";
import { chocolateEvent } from "./chocolate.js";
const { parts, step, long } = SPECS.song;                // how many beginnings, ticks between them, length of the whole in ticks
export const REST = 9, KEEP = 200;                       // so long after the last shot it stops; so long it remembers the place
const songs = new Map();                                 // player -> { player, on: tick it began or -1, from: place it began at, at: place it stopped at, last: the last shot, off }
const run = (p, c) => { try { p.runCommand(c); } catch { /* he left */ } };
const name = (i) => `qol.gun.song${i}`;
const hush = (s) => { if (s.part !== undefined) run(s.player, `stopsound @a[r=48] ${name(s.part)}`); s.on = -1; };
/** a place in the song -> the beginning that is nearest */
export const partAt = (place) => Math.round((((place % long) + long) % long) / step) % parts;
function play(s, place, now) { s.part = partAt(place); s.from = s.part * step; s.on = now; run(s.player, `playsound ${name(s.part)} @a[r=24] ~~~ 1 1`); }
export function songShot(player) {
  if (chocolateEvent.active(player)) return;             // it already sounds from the sky
  const now = system.currentTick; let s = songs.get(player.id); if (!s) songs.set(player.id, (s = { player, on: -1, at: 0, last: -999, off: -999 }));
  if (s.on < 0) play(s, now - s.off <= KEEP ? s.at : 0, now); s.last = now;
}
export function songTick() {
  const now = system.currentTick;
  for (const [id, s] of songs) {
    if (s.on >= 0) { const place = s.from + now - s.on; if (now - s.last > REST) { s.at = place; s.off = now; hush(s); } else if (place >= long) play(s, 0, now); }
    else if (now - s.off > KEEP) songs.delete(id);
  }
}
export function songForget(id) { songs.delete(id); }
