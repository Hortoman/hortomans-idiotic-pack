// FOR CLAUDE (any instance): read ../HANDOFF.md before changing anything here, run ../handoff_check.py, and update both before handing the files back.
// SCHIZOPHRENIA (2.1.5, menu "crazyst", `cfg.schizo`, default OFF). A monster you have SEEN (in front of you, within RANGE, in line of sight) that then
// stays out of your view for a moment (WAIT ticks, random) gets one roll: CHANCE to vanish (it is removed: no loot, no kill). The spot where it stood is
// remembered; when you LOOK BACK at that spot (within 30 degrees, in sight, not too far) the whole SCREEN FLASHES WHITE like a flashbang (screenfx.js, the
// HUD overlay), once. A remembered spot expires after 60 s. Event mobs (`qol_event`), shifted ones, twins and bosses never vanish.
import { getCfg } from "./config.js";
import { isZoo } from "./zoo_isles.js";
import { flash } from "./screenfx.js";
import { warnOnce } from "./util.js";

export const CHANCE = 0.3, RANGE = 40, BACK_RANGE = 48, WAIT_MIN = 15, WAIT_MAX = 30, TTL = 1200;
const SEEN_COS = Math.cos((55 * Math.PI) / 180), BACK_COS = Math.cos((30 * Math.PI) / 180);
const EVERY = 4;
const BOSS = new Set(["minecraft:ender_dragon", "minecraft:wither", "minecraft:elder_guardian", "minecraft:warden"]);
const SKIP_TAGS = ["qol_event", "qol_shift", "qol_twin"];

const track = new Map();   // `${pid}|${mobId}` -> { seen, wait, rolled }
const ghosts = [];         // { pid, dim, pos, t }

const head = (p) => { try { return p.getHeadLocation(); } catch { return { x: p.location.x, y: p.location.y + 1.62, z: p.location.z }; } };
// cos of the angle between where the player looks and the point, and the distance
export function aim(player, pt) {
  const h = head(player), v = player.getViewDirection();
  const dx = pt.x - h.x, dy = pt.y - h.y, dz = pt.z - h.z, d = Math.hypot(dx, dy, dz) || 1e-6;
  return { cos: (dx * v.x + dy * v.y + dz * v.z) / d, dist: d };
}
function clear(dim, a, b) {
  const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, d = Math.hypot(dx, dy, dz);
  if (d < 0.5) return true;
  try { return !dim.getBlockFromRay(a, { x: dx / d, y: dy / d, z: dz / d }, { maxDistance: d, includeLiquidBlocks: false, includePassableBlocks: false }); } catch { return true; }
}
// His rule (2026-12-28): only monsters vanish. The pack's animals are the ones that grow (`qol:stage`, make_growth.py SIZES), hunters included.
const animal = (m) => { try { return m.getProperty("qol:stage") !== undefined; } catch { return false; } };
const eligible = (m) => !animal(m) && !BOSS.has(m.typeId) && !SKIP_TAGS.some((t) => { try { return m.hasTag(t); } catch { return false; } });

export function schizoTick(player, tick) {
  if (tick % EVERY !== 0) return;
  let cfg; try { cfg = getCfg(player); } catch { return; }
  if (!cfg.schizo || isZoo(player.dimension.id)) return;   // no vanishing exhibits
  const dim = player.dimension, h = head(player);
  let mobs = []; try { mobs = dim.getEntities({ families: ["monster"], location: player.location, maxDistance: RANGE + 8 }); } catch { mobs = []; }
  for (const m of mobs) {
    if (!eligible(m)) continue;
    const key = `${player.id}|${m.id}`, mid = { x: m.location.x, y: m.location.y + 1, z: m.location.z };
    const a = aim(player, mid);
    const seen = a.dist <= RANGE && a.cos >= SEEN_COS && clear(dim, h, mid);
    let st = track.get(key);
    if (seen) { track.set(key, { seen: tick, wait: Math.floor(WAIT_MIN + Math.random() * (WAIT_MAX - WAIT_MIN + 1)), rolled: false }); continue; }
    if (!st || st.rolled || tick - st.seen < st.wait) continue;
    st.rolled = true;
    if (Math.random() < CHANCE) {
      try { ghosts.push({ pid: player.id, dim: dim.id, pos: { x: m.location.x, y: m.location.y + 1, z: m.location.z }, t: tick }); m.remove(); track.delete(key); } catch (e) { warnOnce("schizo-vanish", e); }
    }
  }
  // looking back at an empty spot
  for (let i = ghosts.length - 1; i >= 0; i--) {
    const g = ghosts[i];
    if (g.pid !== player.id) continue;
    if (tick - g.t > TTL || g.dim !== dim.id && tick - g.t > 20) { ghosts.splice(i, 1); continue; }
    if (g.dim !== dim.id) continue;
    const a = aim(player, g.pos);
    if (a.dist <= BACK_RANGE && a.cos >= BACK_COS && clear(dim, h, g.pos)) { flash(player.id, tick); ghosts.splice(i, 1); }
  }
  if (tick % 400 === 0) for (const [k, s] of track) if (tick - s.seen > 600) track.delete(k);   // forget old tracks
}
export function schizoForget(pid) {
  for (const k of [...track.keys()]) if (k.startsWith(pid + "|")) track.delete(k);
  for (let i = ghosts.length - 1; i >= 0; i--) if (ghosts[i].pid === pid) ghosts.splice(i, 1);
}
export const ghostCount = () => ghosts.length;
