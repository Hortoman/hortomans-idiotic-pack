// The Full Map moves with a finger. No script hears a touch, but a finger dragged over the screen turns the camera, and that turn can be read:
// while the Full Map is open and the player stands still, the turn moves the land under the finger instead, and the view goes back where it was
// when the map is closed. The body only turns on its heel. One step and the map is back over the player.
import { system } from "@minecraft/server";
import { strideOf } from "./map_zoom.js";
import { knownIn } from "./map_memory.js";
import { warnOnce } from "./util.js";

const CELLS = 0.8;          // points of the map for one degree: about as far as the finger went
const START = 3;            // degrees before a turn counts as a drag
const STILL = 10;           // ticks he must have stood before a turn moves the map: who walks looks where he goes
const SETTLE = 6;           // ticks in which the view is still on its way after we turned it
const LEVEL = 55;           // looking this far up or down, a drag would soon end at the sky or the ground: the view is put level
const QUIET = 5;            // and only while the finger rests
const NEAR = 64, HELL = 160; // blocks one can always look away from oneself; in the Nether nothing is remembered

const pans = new Map();
export function panForget(id) { pans.delete(id); }
/** Where the Full Map looks when it was moved, in blocks, or null while it lies over the player. */
export const panOf = (id) => { const s = pans.get(id); return s?.off ? { x: s.at.x + s.off.x, z: s.at.z + s.off.z } : null; };
/** One tap: back over the player. */
export function panHome(id) { const s = pans.get(id); if (!s?.off) return false; s.off = null; s.sum = 0; return true; }

const wrap = (d) => ((d % 360) + 540) % 360 - 180;
const yawPitch = (p) => { const r = p.getRotation(); return { x: r.x ?? 0, y: r.y ?? 0 }; };
const rides = (p) => { try { return !!p.getComponent("minecraft:riding")?.entityRidingOn; } catch { return false; } };
function look(player, rot) {
  try { player.teleport(player.location, { rotation: rot }); return true; } catch (e) { warnOnce("map-pan", e); return false; }
}
function room(dimId, at, off, view, z) {
  if (Math.abs(off.x) <= NEAR && Math.abs(off.z) <= NEAR) return true;
  if (dimId === "minecraft:nether") return Math.abs(off.x) <= HELL && Math.abs(off.z) <= HELL;
  const w = view.cols * z / 4, h = view.rows * z / 4, x = at.x + off.x, y = at.z + off.z;
  return knownIn(dimId, x - w, y - h, x + w, y + h);     // known land stays in the middle half of the picture
}

/** Once a tick. open: the Full Map is on the screen; movable: it shows the surface from above. True when the picture has to move. */
export function panTick(player, cfg, view, open, movable) {
  const id = player.id, now = system.currentTick;
  let s = pans.get(id);
  if (!open) {
    if (!s) return false;
    pans.delete(id);
    const l = player.location;
    if (s.turned && s.dim === player.dimension.id && !rides(player) && Math.hypot(l.x - s.at.x, l.z - s.at.z) < 0.3) look(player, s.home);
    return false;
  }
  const rot = yawPitch(player), l = player.location, dim = player.dimension.id;
  if (!s || s.dim !== dim || Math.hypot(l.x - s.at.x, l.z - s.at.z) > 0.3 || Math.abs(l.y - s.at.y) > 1.5) {
    const had = !!s?.off;
    pans.set(id, { at: { x: l.x, y: l.y, z: l.z }, dim, since: now, tick: now, home: rot, last: rot, off: null, sum: 0, turned: false, busy: 0, quiet: 0 });
    return had;
  }
  const gap = now - s.tick > 2, was = s.last;
  s.tick = now; s.last = rot;
  if (!movable || gap || now < s.busy || rides(player)) return movable || rides(player) ? false : panHome(id);
  if (now - s.since < STILL) { s.home = rot; return false; }
  const dy = wrap(rot.y - was.y), dx = rot.x - was.x;
  if (Math.abs(dy) < 0.05 && Math.abs(dx) < 0.05) {
    if (++s.quiet >= QUIET && s.turned && Math.abs(rot.x) > LEVEL && look(player, { x: 0, y: rot.y })) s.busy = now + SETTLE;
    return false;
  }
  s.quiet = 0;
  if (!s.off) {
    s.sum += Math.hypot(dy, dx);
    if (s.sum < START) return false;
  }
  s.turned = true;
  const k = CELLS * strideOf(cfg), old = s.off ?? { x: 0, z: 0 }, next = { x: old.x - dy * k, z: old.z - dx * k };
  const way = [next, { x: next.x, z: old.z }, { x: old.x, z: next.z }].find((o) => room(dim, s.at, o, view, strideOf(cfg)));
  if (!way) return false;
  s.off = way;
  return true;
}
