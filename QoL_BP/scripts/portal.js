// FOR CLAUDE: read ../docs/LASER_GUNS.md first. THE MARTIAN BEACON (block id qol:return_pad; 2.17.0, replaces the gold platform). His words: "make a beam appear over you before taking you three seconds later. Force it to be only open air."
// Stand on the crafted block on Mars under open sky: the saucer's beam (qol:ufo_beam) comes down, 3 s later you are home. Step off = cancelled.
// 2.18.0: it works on EARTH too (back to Mars, to the spot you were last at or died at), and one appears on Earth where you are first abducted. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { MARS_ID, marsLeave, marsEnter } from "./mars.js";
import { MAX_Y } from "./marsgeo.js";

export const PAD_BLOCK = "qol:return_pad", WAIT = 60;
const BEAM = "qol:ufo_beam";
const riding = new Map(), told = new Set();   // player id -> { key, t0, beam }
const armed = new Set();   // he has been seen OFF a beacon since his last trip, so arriving on one does not send him straight back
export const SPOT = "qol:marsSpot", PLACED = "qol:beaconPlaced", TAG = "qol_beacon";
const rememberSpot = (p) => { const l = p.location; if (l.y > 1) { try { p.setDynamicProperty(SPOT, JSON.stringify({ x: l.x, y: l.y, z: l.z })); } catch {} } };
export function toMars(p) {
  let spot; try { spot = JSON.parse(p.getDynamicProperty(SPOT) ?? "null"); } catch {}
  return marsEnter(p, undefined, false, spot ?? undefined);
}
/** The first abduction only: a beacon on the ground at `at` in `dim`. */
export function placeBeacon(p, dim, at) {
  if (p.getDynamicProperty(PLACED)) return false;
  const x = Math.floor(at.x), z = Math.floor(at.z);
  for (const [dx, dz] of [[2, 0], [-2, 0], [0, 2], [0, -2], [1, 1]]) {
    try {
      const top = dim.getTopmostBlock({ x: x + dx, z: z + dz });
      if (!top || top.isLiquid || /water|lava|leaves/.test(top.typeId)) continue;
      dim.getBlock({ x: x + dx, y: top.location.y + 1, z: z + dz }).setType(PAD_BLOCK);
      p.setDynamicProperty(PLACED, true);
      p.sendMessage(`§b§oSomething was left behind for you: a Martian Beacon at x ${x + dx}, z ${z + dz}.`);
      return true;
    } catch (e) { warnOnce("beacon-place", e); }
  }
  return false;
}
export function openSky(dim, x, y, z) {
  let top = MAX_Y; try { top = Math.min(top, dim.heightRange.max - 1); } catch {}   // 2.22.0: the overworld is lower than Mars; asking above its ceiling threw, so the beacon never worked there
  for (let k = y + 1; k <= top; k++) { let b; try { b = dim.getBlock({ x, y: k, z }); } catch { break; } if (b && !b.isAir && !/light_block/.test(b.typeId)) return false; }
  return true;
}
function stop(id) { const r = riding.get(id); riding.delete(id); try { r?.beam?.remove(); } catch {} }
export function padStep(p, tick) {
  const l = p.location, at = { x: Math.floor(l.x), y: Math.floor(l.y - 0.2), z: Math.floor(l.z) };
  const on = p.dimension.getBlock(at)?.typeId === PAD_BLOCK, key = `${at.x} ${at.y} ${at.z}`;
  const r = riding.get(p.id);
  if (!on) { stop(p.id); told.delete(p.id); armed.add(p.id); return; }
  if (r && r.key === key) {
    const left = Math.max(1, Math.ceil((WAIT - (tick - r.t0)) / 20));
    const home = p.dimension.id === MARS_ID;
    try { p.onScreenDisplay.setActionBar(`§b${home ? "home" : "Mars"} in ${left}`); } catch {}
    if (tick - r.t0 >= WAIT) { stop(p.id); told.add(p.id); armed.delete(p.id); if (home) { rememberSpot(p); marsLeave(p); } else toMars(p); }
    return;
  }
  stop(p.id);
  if (told.has(p.id) || !armed.has(p.id)) return;
  if (!openSky(p.dimension, at.x, at.y, at.z)) { told.add(p.id); try { p.sendMessage("§7The beacon needs open sky above it."); } catch {} return; }
  let beam; try { beam = p.dimension.spawnEntity(BEAM, { x: at.x + 0.5, y: at.y + 1, z: at.z + 0.5 }); beam.addTag?.(TAG); } catch (e) { warnOnce("pad-beam", e); }
  try { p.dimension.runCommand(`playsound beacon.activate @a ${at.x} ${at.y} ${at.z}`); } catch {}
  riding.set(p.id, { key, t0: tick, beam });
}
export function portalTick(tick) {
  if (tick % 5 !== 0) return;
  const here = world.getAllPlayers().filter((p) => p.dimension.id === MARS_ID || p.dimension.id === "minecraft:overworld");
  for (const p of here) { try { padStep(p, tick); } catch (e) { warnOnce("pad", e); } }
  for (const id of [...riding.keys()]) if (!here.some((p) => p.id === id)) stop(id);
  if (tick % 40 === 0) for (const p of here) if (p.dimension.id === MARS_ID) rememberSpot(p);
  if (tick % 100 === 0) {   // beams left by a reload
    const mine = new Set([...riding.values()].map((r) => r.beam?.id));
    for (const p of here) { try { for (const e of p.dimension.getEntities({ type: BEAM, tags: [TAG] })) if (!mine.has(e.id)) e.remove(); } catch {} }
  }
}
export function portalForget(id) { stop(id); told.delete(id); armed.delete(id); }
export function initPortal() {
  world.afterEvents.entityDie.subscribe((ev) => { try { const p = ev.deadEntity; if (p?.typeId === "minecraft:player" && p.dimension.id === MARS_ID) rememberSpot(p); } catch (e) { warnOnce("pad-die", e); } });
}
