// FOR CLAUDE: read ../HANDOFF.md first. WAR OF THE WORLDS (2.8.0, owner 2026-12-22): "I want this png to float and have a beam under it like the one from a beacon, drop aliens in waves. As a secret if the player
// stands in the beam he gets abducted." Earlier wording (docs/IDEAS.md): a pictured UFO "unceremoniously floats as a sprite in the night sky". The Mars dimension is LATER; for now the abductee is put down elsewhere.
// Pieces: `qol:ufo` (the picture as one flat plane, turned to face the nearest player every 5 ticks, bobbing) and `qol:ufo_beam` (two translucent boxes from the ground to the saucer), both made by make_ufo.py.
// 2.8.1: beam material switched to the one the saucer (which DID render) uses; aliens are carried down the beam by script (dropTick).
// Flow (one saucer per owner player, event id war_of_the_worlds, `custom` event contract of events.js): arrive 22-34 blocks away on open ground -> WAVES (aliens appear under the saucer INSIDE the beam, slow falling,
// next wave when the field is clear (10 s) or after 60 s) -> when the last wave is dead (or after 8 min) the beam goes out, survivors are removed and the saucer rises away.
// SECRET: any player (not spectator) who stands inside the beam for HOLD_TICKS is lifted by Levitation (script keeps him centred) up to the saucer, blinded, nauseous, and put down 25-45 blocks away, weakened.
// All logic runs from `ufoTick` (main.js, every tick); the per-owner `tick` of the event contract does nothing. Orphans (after a reload) are removed by the sweep.
// NOT TESTED IN GAME: the beam material (make_ufo.py), Levitation + teleport as the lift, entity.setRotation on a no-AI entity, addEffect on the spawned aliens, the sounds.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { gripped } from "./thirdview.js";
import { marsDim, marsPrepare, marsEnter } from "./mars.js";
import { placeBeacon } from "./portal.js";

export const UFO = "qol:ufo", BEAM = "qol:ufo_beam";
export const ALT = 24, BEAM_TOP = 3.2, BEAM_R = 1.25, IN_BEAM = 1.4, HOLD_TICKS = 40, LIFT_AMP = 4, LIFT_MAX = 200;
export const DROP_EVERY = 8, DROP_SPEED = 0.25;   // ticks between two aliens leaving the saucer; blocks per tick while riding the beam down
export const RING = [22, 34], FIRST_WAVE = 100, CLEAR_GAP = 200, FORCE_GAP = 1200, LIMIT = 9600, TAG = "qol_event";
export const WAVES = [
  ["qol:alien_cat", "qol:alien_cat", "qol:alien_cat"],
  ["qol:alien_cat", "qol:alien_cat", "qol:alien_dome", "qol:alien_gun"],
  ["qol:alien_cat", "qol:alien_cat", "qol:alien_cat", "qol:alien_dome", "qol:alien_gun", "qol:alien_gun"],
  ["qol:alien_dome", "qol:alien_dome", "qol:alien_gun", "qol:alien_gun", "qol:alien_gun", "qol:alien_cat", "qol:alien_cat", "qol:alien_cat"],
];
const states = new Map();   // owner player id -> state
const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const alive = (p) => { try { const h = p.getComponent("minecraft:health")?.currentValue; return h === undefined || h > 0; } catch { return true; } };
const say = (p, m) => { try { p.sendMessage(m); } catch {} };
const rand = (a, b) => a + Math.random() * (b - a);

// Open ground 22-34 blocks away (not water, chunk loaded). Returns {x, z, gy} (gy = the y of the first free block above the ground) or undefined.
export function pickSite(player) {
  const dim = player.dimension, l = player.location;
  for (let t = 0; t < 16; t++) {
    const a = rand(0, Math.PI * 2), d = rand(RING[0], RING[1]);
    const x = Math.floor(l.x + Math.cos(a) * d) + 0.5, z = Math.floor(l.z + Math.sin(a) * d) + 0.5;
    try {
      const b = dim.getTopmostBlock({ x, z });
      if (!b || b.isLiquid || /water|lava|leaves|ice/.test(b.typeId)) continue;
      return { x, z, gy: b.location.y + 1 };
    } catch { /* unloaded: next try */ }
  }
  return undefined;
}

export const ufoEvent = {
  active: (p) => states.has(p.id),
  start(player, onEnd) {
    if (states.has(player.id)) return false;
    const site = pickSite(player); if (!site) { say(player, "§cThe sky is too crowded for a saucer here (no open ground nearby). Try again somewhere flatter."); return false; }
    const dim = player.dimension, tick = system.currentTick;
    let ufo, beam;
    try {
      ufo = dim.spawnEntity(UFO, { x: site.x, y: site.gy + ALT, z: site.z });
      beam = dim.spawnEntity(BEAM, { x: site.x, y: site.gy, z: site.z });
    } catch (e) { warnOnce("ufo-spawn", e); try { ufo?.remove(); } catch {} return false; }
    states.set(player.id, { ownerId: player.id, dimId: dim.id, onEnd, ufo, beam, ufoId: ufo.id, beamId: beam.id, ...site, t0: tick, phase: "fight", wave: 0, next: tick + FIRST_WAVE, force: tick + FIRST_WAVE, aliens: [], queue: [], qNext: 0, drop: new Map(), hold: new Map(), lift: new Map(), leaveAt: 0 });
    say(player, "§a§lWAR OF THE WORLDS.§r §7Something hangs in the sky, and it has lit a lamp.");
    try { dim.playSound("beacon.activate", { x: site.x, y: site.gy, z: site.z }, { volume: 4 }); } catch { try { player.playSound("beacon.activate"); } catch {} }
    return true;
  },
  tick() { /* everything runs in ufoTick (main.js) */ },
};
export const ufoActive = (id) => states.has(id);

function spawnWave(s, tick) {
  const dim = world.getDimension(s.dimId), types = WAVES[s.wave];
  s.queue.push(...types); s.qNext = tick;
  s.wave++; s.next = tick + CLEAR_GAP; s.force = tick + FORCE_GAP;
  try { dim.playSound("mob.endermen.portal", { x: s.x, y: s.gy + 2, z: s.z }, { volume: 2, pitch: 0.6 }); } catch {}
  for (const p of dim.getPlayers({ location: { x: s.x, y: s.gy, z: s.z }, maxDistance: 70 })) say(p, `§a§oWave ${s.wave} of ${WAVES.length}§r §8(${types.length} of them)`);
}
// BEAMING DOWN (2.8.1, owner test of 2.8.0: "the aliens arent beamed down, they plop down lol"): one alien leaves the saucer every DROP_EVERY ticks and the SCRIPT carries it down the middle of the beam at
// DROP_SPEED blocks per tick (about 4 s for the whole way); gravity and its own walking are overridden by the teleport until it touches the ground.
function dropTick(s, tick) {
  const dim = world.getDimension(s.dimId);
  if (s.queue.length && tick >= s.qNext) {
    const id = s.queue.shift(); s.qNext = tick + DROP_EVERY;
    try {
      const at = { x: s.x, y: s.gy + ALT - BEAM_TOP - 1, z: s.z };
      const m = dim.spawnEntity(id, at); m.addTag(TAG);
      s.aliens.push(m); s.drop.set(m, at.y);
    } catch (e) { warnOnce("ufo-alien", e); }
  }
  for (const [m, y] of [...s.drop]) {
    if (!valid(m)) { s.drop.delete(m); continue; }
    const ny = Math.max(s.gy, y - DROP_SPEED);
    try { m.teleport({ x: s.x, y: ny, z: s.z }); } catch (e) { warnOnce("ufo-drop", e); }
    if (tick % 2 === 0) { try { dim.spawnParticle("minecraft:endrod", { x: s.x + rand(-0.5, 0.5), y: ny + rand(0, 1.5), z: s.z + rand(-0.5, 0.5) }); } catch {} }
    if (ny <= s.gy) { s.drop.delete(m); try { m.addEffect("slow_falling", 40, { showParticles: false }); } catch {} } else s.drop.set(m, ny);
  }
}

// ---- the secret
const inBeam = (s, p) => { const l = p.location; return Math.hypot(l.x - s.x, l.z - s.z) < IN_BEAM && l.y > s.gy - 3 && l.y < s.gy + ALT - BEAM_TOP; };
const abductable = (p) => { try { return String(p.getGameMode()).toLowerCase() !== "spectator" && alive(p); } catch { return false; } };

// Put the abductee down 25-45 blocks away (the Mars dimension replaces this later). Falls back to the spot under the beam.
export function landing(s, p) {
  const dim = world.getDimension(s.dimId);
  for (let t = 0; t < 10; t++) {
    const a = rand(0, Math.PI * 2), d = rand(25, 45), x = Math.floor(s.x + Math.cos(a) * d) + 0.5, z = Math.floor(s.z + Math.sin(a) * d) + 0.5;
    try { const b = dim.getTopmostBlock({ x, z }); if (b && !b.isLiquid && !/water|lava/.test(b.typeId)) return { x, y: b.location.y + 1, z }; } catch { /* unloaded */ }
  }
  return { x: s.x, y: s.gy, z: s.z };
}
function finishLift(s, p) {
  s.lift.delete(p.id);
  try { p.removeEffect("levitation"); } catch {}
  try { p.addEffect("blindness", 80, { showParticles: false }); p.addEffect("nausea", 20 * 12, { showParticles: false }); p.addEffect("weakness", 20 * 30, { showParticles: false }); p.addEffect("slow_falling", 20 * 8, { showParticles: false }); } catch {}
  try { p.playSound("mob.endermen.portal", { volume: 1, pitch: 0.5 }); } catch {}
  // 2.9.0: the abductee is taken to MARS; "home" is a spot on the ground near the saucer. Without the dimension he is put down there directly, as before.
  const down = landing(s, p);
  try { placeBeacon(p, world.getDimension(s.dimId), down); } catch (e) { warnOnce("ufo-beacon", e); }   // 2.18.0: the way back, so dying there costs nothing
  if (marsDim() && marsEnter(p, { d: s.dimId, ...down }, true)) { say(p, "§8§oThe saucer takes off with you inside."); return; }
  try { p.teleport(down); } catch (e) { warnOnce("ufo-land", e); }
  say(p, "§8§oYou wake up lying in the grass. Some of your time is missing. You do not want to know what for.");
}
function stepLift(s, p, tick) {
  const st = s.lift.get(p.id), l = p.location; gripped(p, tick);
  try { p.addEffect("levitation", 6, { amplifier: LIFT_AMP, showParticles: false }); } catch {}
  if (tick % 4 === 0 && Math.hypot(l.x - s.x, l.z - s.z) > 0.3) { try { p.teleport({ x: s.x, y: l.y, z: s.z }, { keepVelocity: true }); } catch {} }
  if (l.y >= s.gy + ALT - BEAM_TOP - 1 || tick - st.t0 > LIFT_MAX) finishLift(s, p);
}
function abductTick(s, tick) {
  const dim = world.getDimension(s.dimId);
  for (const p of dim.getPlayers({ location: { x: s.x, y: s.gy + ALT / 2, z: s.z }, maxDistance: ALT + 8 })) {
    if (s.lift.has(p.id)) { if (!alive(p)) s.lift.delete(p.id); else stepLift(s, p, tick); continue; }
    if (s.phase !== "fight" || !abductable(p)) continue;
    if (inBeam(s, p)) {
      const n = (s.hold.get(p.id) ?? 0) + 1; s.hold.set(p.id, n);
      if (n >= HOLD_TICKS) { s.hold.delete(p.id); s.lift.set(p.id, { t0: tick }); try { marsPrepare(); } catch {} try { p.playSound("beacon.power_select", { volume: 1, pitch: 0.5 }); } catch {} }
    } else if (s.hold.has(p.id)) { const n = s.hold.get(p.id) - 2; if (n <= 0) s.hold.delete(p.id); else s.hold.set(p.id, n); }
  }
}

// ---- the whole show, once per tick
function face(s, tick) {
  if (!valid(s.ufo)) return;
  const dim = world.getDimension(s.dimId), y = s.gy + ALT + Math.sin((tick - s.t0) / 25) * 0.35 + (s.rise ?? 0);
  if (tick % 2 === 0) { try { s.ufo.teleport({ x: s.x, y, z: s.z }); } catch {} }
  if (tick % 5 === 0) {
    let best, bd = 1e9;
    for (const p of dim.getPlayers({ location: { x: s.x, y: s.gy, z: s.z }, maxDistance: 120 })) { const d = Math.hypot(p.location.x - s.x, p.location.z - s.z); if (d < bd) { bd = d; best = p; } }
    if (best) { try { s.ufo.setRotation({ x: 0, y: (-Math.atan2(best.location.x - s.x, best.location.z - s.z) * 180) / Math.PI }); } catch {} }
  }
}
function cleanup(s) { for (const e of [s.ufo, s.beam]) { try { if (valid(e)) e.remove(); } catch {} } }
function endEvent(ownerId, s, why) {
  states.delete(ownerId);
  cleanup(s);
  for (const m of s.aliens) { try { if (valid(m)) m.remove(); } catch {} }   // whoever is left is beamed back up
  try { s.onEnd?.(); } catch {}
  try { const o = world.getAllPlayers().find((p) => p.id === ownerId); if (o) say(o, why === "done" ? "§a§lWAR OF THE WORLDS.§r §7The sky is empty again. §8They will be back." : "§7The saucer is gone. §8Nobody explains."); } catch {}
}

export function ufoTick(tick) {
  for (const [ownerId, s] of [...states]) {
    try {
      const owner = world.getAllPlayers().find((p) => p.id === ownerId);
      if (!owner || !alive(owner) || owner.dimension.id !== s.dimId) { for (const p of s.lift.keys()) { const pl = world.getAllPlayers().find((q) => q.id === p); if (pl) finishLift(s, pl); } endEvent(ownerId, s, "left"); continue; }
      if (!valid(s.ufo) && tick - s.t0 > 200 && s.phase === "fight") { endEvent(ownerId, s, "lost"); continue; }
      face(s, tick);
      if (s.phase === "fight") {
        // sparks at the foot AND all the way up the column, so the beam is visible even if the beam entity does not render
        if (tick % 2 === 0) { try { const d = world.getDimension(s.dimId); d.spawnParticle("minecraft:endrod", { x: s.x + rand(-1.2, 1.2), y: s.gy + 0.3, z: s.z + rand(-1.2, 1.2) }); for (let i = 0; i < 3; i++) d.spawnParticle("minecraft:endrod", { x: s.x + rand(-0.9, 0.9), y: s.gy + rand(0, ALT - BEAM_TOP), z: s.z + rand(-0.9, 0.9) }); } catch {} }
        s.aliens = s.aliens.filter(valid);
        if (s.wave < WAVES.length && ((tick >= s.next && s.aliens.length === 0 && s.queue.length === 0) || tick >= s.force)) spawnWave(s, tick);
        dropTick(s, tick);
        abductTick(s, tick);
        const cleared = s.wave >= WAVES.length && s.aliens.length === 0 && s.queue.length === 0;
        if (cleared || tick - s.t0 > LIMIT) {
          s.why = cleared ? "done" : "timeout"; s.queue = []; s.drop.clear(); s.phase = "leave"; s.leaveAt = tick;
          try { if (valid(s.beam)) s.beam.remove(); } catch {}
          for (const m of s.aliens) { try { if (valid(m)) m.remove(); } catch {} }
          s.aliens = [];
          try { world.getDimension(s.dimId).playSound("beacon.deactivate", { x: s.x, y: s.gy, z: s.z }, { volume: 4 }); } catch {}
          for (const p of [...s.lift.keys()]) { const pl = world.getAllPlayers().find((q) => q.id === p); if (pl) finishLift(s, pl); }
        }
      } else {   // leaving: the saucer rises and goes
        s.rise = (tick - s.leaveAt) * 0.5;
        if (tick - s.leaveAt > 80) endEvent(ownerId, s, s.why);
      }
    } catch (e) { warnOnce("ufo-tick", e); }
  }
  if (tick % 100 === 0) sweep();
}

// Saucers and beams that no running event owns (left over from a reload or a crash) are removed.
function sweep() {
  const keep = new Set(); for (const s of states.values()) { keep.add(s.ufoId); keep.add(s.beamId); }
  for (const d of ["overworld", "nether", "the_end"]) {
    try { for (const id of [UFO, BEAM]) for (const e of world.getDimension(d).getEntities({ type: id })) if (!keep.has(e.id) && !e.hasTag?.("qol_beacon")) e.remove(); } catch { /* dimension or chunk not ready */ }
  }
}
export function ufoForget(id) { const s = states.get(id); if (s) endEvent(id, s, "left"); }
