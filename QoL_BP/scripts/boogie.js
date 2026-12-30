// T45 THE BOOGIE BOMB (his order, 2026-12-30). Thrown, it makes every living thing within R blocks dance, except who threw it. Each one picks its own dance at random and does it twice (his rule).
// The moves: clips made by tools/dance (one dance, any body), called with entity.playAnimation, so no file of a vanilla mob is replaced. Who has no clip in dance_data.js turns and hops on the beat.
// While it dances: slowness 255 holds it and weakness 255 empties its blows (both end by themselves, so closing the world mid-dance leaves nobody frozen), its shots vanish, creepers do not swell.
// No recipe on purpose: he finds it too strong. Only from the menu and the creative inventory. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { SECONDS, CLIP } from "./dance_data.js";

export const THROWN = "qol:boogie_thrown", R = 8, MOST = 40;
const BEAT = 1200 / 132, NEVER = new Set(["minecraft:ender_dragon", "minecraft:armor_stand", "minecraft:npc", "minecraft:agent"]), NAMES = Object.keys(SECONDS);
const dancing = new Map();
const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
export const isDancing = (e) => dancing.has(e?.id);
const alive = (e) => { try { return !!e.getComponent("minecraft:health"); } catch { return false; } };
const ridden = (e) => { try { return (e.getComponent("minecraft:rideable")?.getRiders?.() ?? []).some((r) => r?.typeId === "minecraft:player"); } catch { return false; } };

// each round has a name of its own in the client, so that the second never waits for the first to let go
const play = (e, clip, name, round) => { try { e.playAnimation(`animation.qol_dance.${clip}.${name}`, { controller: `qol_dance_${round}`, blendOutTime: round === 1 ? 0 : 0.3 }); } catch (err) { warnOnce("boogie-play", err); } };

/** One dancer. `to`: the place it turns its face to. */
export function dance(e, to, name = NAMES[Math.floor(Math.random() * NAMES.length)]) {
  if (!valid(e) || dancing.has(e.id) || NEVER.has(e.typeId) || !alive(e) || ridden(e)) return false;
  const once = Math.round(SECONDS[name] * 20), ticks = once * 2, clip = CLIP[e.typeId], at = e.location;
  const yaw = to && Math.hypot(to.x - at.x, to.z - at.z) > 0.3 ? (Math.atan2(at.x - to.x, to.z - at.z) * 180) / Math.PI : 0;
  dancing.set(e.id, { e, from: system.currentTick, until: system.currentTick + ticks, clip, name, again: system.currentTick + once, yaw, beat: -1, man: e.typeId === "minecraft:player" });
  for (const fx of ["slowness", "weakness"]) try { e.addEffect(fx, ticks, { amplifier: 255, showParticles: false }); } catch (err) { warnOnce("boogie-" + fx, err); }
  if (clip) play(e, clip, name, 1);
  return true;
}

/** where the dance floor lies: the ground below, at most six blocks down */
function floorUnder(dim, at) {
  for (let y = Math.floor(at.y + 0.01), k = 0; k < 7; y--, k++) try { const b = dim.getBlock({ x: at.x, y: y - 1, z: at.z }); if (b && !b.isAir && !b.isLiquid) return y; } catch { break; }
  return Math.floor(at.y + 0.01);
}

export function boom(dim, at, thrower) {
  let n = 0;
  for (const e of dim.getEntities({ location: at, maxDistance: R, closest: MOST + 10 })) {
    if (n >= MOST) break;
    try { if (e.id !== thrower?.id && dance(e, thrower && valid(thrower) ? thrower.location : at)) n++; } catch (err) { warnOnce("boogie-one", err); }
  }
  const near = `${at.x.toFixed(1)} ${at.y.toFixed(1)} ${at.z.toFixed(1)}`;
  try { dim.runCommand(`execute positioned ${near} run stopsound @a[r=48] qol.boogie`); } catch {}          // a second bomb starts the song over, it does not sing on top of the first
  try { dim.playSound("qol.boogie", at, { volume: 2.5 }); } catch (err) { warnOnce("boogie-sound", err); }
  try { dim.spawnParticle("qol:boogie_burst", { x: at.x, y: at.y + 0.6, z: at.z }); } catch (err) { warnOnce("boogie-burst", err); }
  if (n) try { dim.spawnParticle("qol:boogie_floor", { x: at.x, y: floorUnder(dim, at) + 0.06, z: at.z }); } catch (err) { warnOnce("boogie-floor", err); }
  return n;
}

export function boogieTick(tick) {
  if (!dancing.size) return;
  for (const [id, d] of dancing) {
    if (tick >= d.until || !valid(d.e)) { dancing.delete(id); continue; }
    if (d.clip && d.again && tick >= d.again) { d.again = 0; play(d.e, d.clip, d.name, 2); }
    const beat = Math.floor((tick - d.from) / BEAT);
    if (beat !== d.sung && beat % 2 === 0) { d.sung = beat; try { const h = d.e.getHeadLocation(); d.e.dimension.spawnParticle("qol:boogie_note", { x: h.x, y: h.y + 0.6, z: h.z }); } catch {} }
    if (d.man) continue;                                                       // a player keeps his own eyes
    try {
      if (d.clip) { if (tick % 2 === 0) d.e.setRotation({ x: 0, y: d.yaw }); }
      else {
        const b = beat;
        if (b !== d.beat) { d.beat = b; d.e.setRotation({ x: b % 2 ? 20 : -20, y: d.yaw + (b % 8 > 3 ? (b % 4) * 90 : b % 2 ? 40 : -40) }); if (d.e.isOnGround) d.e.applyImpulse({ x: 0, y: 0.25, z: 0 }); }
      }
      if (d.e.typeId === "minecraft:creeper" && tick % 5 === 0) d.e.triggerEvent("minecraft:stop_exploding");
    } catch (err) { warnOnce("boogie-hold", err); }
  }
}

const landed = (ev) => {
  try {
    const p = ev.projectile; if (p?.typeId !== THROWN) return;
    let who; try { who = ev.source; } catch {}
    boom(ev.dimension, ev.location, who);
    try { p.remove(); } catch {}
  } catch (err) { warnOnce("boogie", err); }
};
export function initBoogie() {
  world.afterEvents.projectileHitBlock.subscribe(landed);
  world.afterEvents.projectileHitEntity.subscribe(landed);
  world.afterEvents.entitySpawn.subscribe(({ entity }) => {                    // a skeleton can dance or shoot, not both
    if (!dancing.size) return;
    try { const o = entity?.isValid && entity.getComponent("minecraft:projectile")?.owner; if (o && dancing.has(o.id) && !dancing.get(o.id).man) entity.remove(); } catch {}
  });
}
