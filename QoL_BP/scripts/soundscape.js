// OUR OWN MUSIC (T58): Babel, which changes with the enemies near you, and Humbaba from the first gift to his last bolt. What plays when is decided by conductor.js (the same file the arena and the listening page use);
// here is only what the game has to be asked and told. The loops are music (they follow the player and obey his music slider), the moments and riffs are sounds on top.
// Choice of each player (menu): 0 ours, 1 the four songs of the private music pack (radio.js, as before), 2 none. A radio wins everywhere except in the fight. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { tower, rite, WEIGHT } from "./conductor.js";
import { BABEL, HUMBABA } from "./score_data.js";
import { kit, towerState } from "./humbaba.js";
import { babelSites } from "./babel.js";
import { FLOORS, ARENA_Y } from "./babel_rooms.js";
import { storeyAt } from "./babel_floors.js";
import { getCfg } from "./config.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
const NAME = "music.qol.score.", NEAR = 16, LEVEL = 6, SUMMIT = 34;
const on = new Map();          // player id -> { kind, key, c: conductor, danger, at, heard }
/** half the width of a storey: outside its walls you are not in the tower */
const wide = new Map(FLOORS.map(([n, , , rooms]) => [n, Math.max(...rooms.flatMap(([x, z, w, d]) => [-x, -z, x + w, z + d])) + 6]));
const flat = (p, q) => Math.hypot(p.location.x - q.x, p.location.z - q.z);
/** Which music belongs to where he is: { kind, key, ... } or undefined */
export function placeOf(p) {
  let best; for (const [id, f] of kit.fights) { if (f.dim.id !== p.dimension.id) continue; const d = flat(p, f.base), dy = p.location.y - f.base.y, hung = f.stage === "hung"; if (d < (hung ? SUMMIT : 64) && dy > (hung ? -4 : -40) && dy < 40 && (!best || d < best.d)) best = { d, f, id }; }
  if (best) return { kind: "rite", key: `r${best.id}`, f: best.f, id: best.id };
  if (p.dimension.id !== "minecraft:overworld") return undefined;
  for (const s of babelSites()) {
    const x = Math.abs(p.location.x - s.x), z = Math.abs(p.location.z - s.z); if (x > 100 || z > 100) continue; const id = `${s.x},${s.z}`;
    if (p.location.y >= ARENA_Y - 1) { if (Math.hypot(x, z) < SUMMIT && towerState(id).dead) return { kind: "rite", key: `r${id}`, id }; continue; }
    const n = storeyAt(p.location.y)?.[0]; if (n && Math.max(x, z) <= wide.get(n)) return { kind: "tower", key: `t${id}`, floor: n };
  }
  return undefined;
}
export const danger = (p) => { let sum = 0; for (const e of p.dimension.getEntities({ location: p.location, maxDistance: NEAR, families: ["monster"] })) if (Math.abs(e.location.y - p.location.y) < LEVEL) sum += WEIGHT[e.typeId] ?? 1; return sum; };
/** what the conductor ordered, said to the game */
export function obey(p, orders) {
  let bed; for (const o of orders) if ("bed" in o) bed = o;          // a loop that ends and another that begins in the same tick is one change, and it is faded
  try { if (bed?.bed) p.playMusic(NAME + bed.bed, { fade: 0.3, loop: true }); else if (bed) p.stopMusic(); } catch (e) { warnOnce("score-bed", e); }
  for (const o of orders) try { if (o.cut) p.runCommand(`stopsound @s ${NAME}${o.cut}`); if (o.scene || o.over) p.playSound(NAME + (o.scene ?? o.over)); } catch (e) { warnOnce("score-scene", e); }
}
const leave = (p, s) => { obey(p, s.c.step(system.currentTick, ...(s.kind === "tower" ? [0, 1] : [{}]), false)); on.delete(p.id); };
/** radio.js asks: is our music busy with him? Then it keeps quiet */
export const scored = (p) => on.has(p.id);
export const mode = (p) => { try { return getCfg(p).bossMusic ?? 0; } catch { return 0; } };
/** station: does a radio play for him (it wins, but not in the fight) */
export function scoreStep(p, station) {
  const now = system.currentTick; let s = on.get(p.id);
  if (!s || now % 10 === 0) { const w = mode(p) === 0 ? placeOf(p) : undefined, take = w && !(station && !(w.f && w.f.stage !== "hung" && w.f.stage !== "over")) ? w : undefined; if (s && s.key !== take?.key) { leave(p, s); s = undefined; } if (!take) return; s ??= { kind: take.kind, key: take.key, c: take.kind === "tower" ? tower(BABEL) : rite(HUMBABA), danger: 0 }; on.set(p.id, s); s.w = take; if (s.kind === "tower") s.danger = danger(p); }
  if (s.kind === "tower") return obey(p, s.c.step(now, s.danger, s.w.floor));
  const f = kit.fights.get(s.w.id), M = f?.mouth, st = towerState(s.w.id), cry = M && M.at !== undefined && M.at !== s.heard ? M.kind : undefined; if (M) s.heard = M.at;
  obey(p, s.c.step(now, { given: st.o.length, f: f && f.stage !== "over" ? { ph: f.ph, act: f.act, t: f.t, stage: f.stage } : undefined, cry, dead: !!st.dead || f?.stage === "over" }));
}
export const scoreForget = (id) => on.delete(id);
export function initSoundscape(stationFor) {
  const heard = new Map(); system.runInterval(timed("soundscape", () => { const now = system.currentTick; for (const p of world.getAllPlayers()) try { if (!on.has(p.id) && now % 10) continue; if (now % 20 === 0 || !heard.has(p.id)) heard.set(p.id, !!stationFor(p)); scoreStep(p, heard.get(p.id)); } catch (e) { warnOnce("score", e); } }), 1);
}
