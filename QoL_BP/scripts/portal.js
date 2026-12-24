// FOR CLAUDE: read ../docs/LASER_GUNS.md first. THE TANTALUM RETURN PAD (2.17.0, replaces the gold platform). His words: "make a beam appear over you before taking you three seconds later. Force it to be only open air."
// Stand on the crafted block on Mars under open sky: the saucer's beam (qol:ufo_beam) comes down, 3 s later you are home. Step off = cancelled. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { MARS_ID, marsLeave } from "./mars.js";
import { MAX_Y } from "./marsgeo.js";

export const PAD_BLOCK = "qol:return_pad", WAIT = 60;
const BEAM = "qol:ufo_beam";
const riding = new Map(), told = new Set();   // player id -> { key, t0, beam }
export function openSky(dim, x, y, z) {
  for (let k = y + 1; k <= MAX_Y; k++) { const b = dim.getBlock({ x, y: k, z }); if (b && !b.isAir && !/light_block/.test(b.typeId)) return false; }
  return true;
}
function stop(id) { const r = riding.get(id); riding.delete(id); try { r?.beam?.remove(); } catch {} }
export function padStep(p, tick) {
  const l = p.location, at = { x: Math.floor(l.x), y: Math.floor(l.y - 0.2), z: Math.floor(l.z) };
  const on = p.dimension.getBlock(at)?.typeId === PAD_BLOCK, key = `${at.x} ${at.y} ${at.z}`;
  const r = riding.get(p.id);
  if (!on) { stop(p.id); told.delete(p.id); return; }
  if (r && r.key === key) {
    const left = Math.max(1, Math.ceil((WAIT - (tick - r.t0)) / 20));
    try { p.onScreenDisplay.setActionBar(`§bhome in ${left}`); } catch {}
    if (tick - r.t0 >= WAIT) { stop(p.id); told.add(p.id); marsLeave(p); }
    return;
  }
  stop(p.id);
  if (told.has(p.id)) return;
  if (!openSky(p.dimension, at.x, at.y, at.z)) { told.add(p.id); try { p.sendMessage("§7The pad needs open sky above it."); } catch {} return; }
  let beam; try { beam = p.dimension.spawnEntity(BEAM, { x: at.x + 0.5, y: at.y + 1, z: at.z + 0.5 }); } catch (e) { warnOnce("pad-beam", e); }
  try { p.dimension.runCommand(`playsound beacon.activate @a ${at.x} ${at.y} ${at.z}`); } catch {}
  riding.set(p.id, { key, t0: tick, beam });
}
export function portalTick(tick) {
  if (tick % 5 !== 0) return;
  const there = world.getAllPlayers().filter((p) => p.dimension.id === MARS_ID);
  for (const p of there) { try { padStep(p, tick); } catch (e) { warnOnce("pad", e); } }
  for (const id of [...riding.keys()]) if (!there.some((p) => p.id === id)) stop(id);
  if (tick % 100 === 0 && there.length) {   // beams left by a reload
    const mine = new Set([...riding.values()].map((r) => r.beam?.id));
    try { for (const e of there[0].dimension.getEntities({ type: BEAM })) if (!mine.has(e.id)) e.remove(); } catch {}
  }
}
export function portalForget(id) { stop(id); told.delete(id); }
