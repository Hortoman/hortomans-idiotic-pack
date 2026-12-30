// PICTURES OVER THE SCREEN (T48, owner 2026-12-30). 1) Who stands still for 8 seconds gets a pair of gloved hands: they open a bottle and drink, or smoke. Any move, look or blow ends it at once; then half a minute of peace.
// 2) A fall whose damage was avoided, all of it for whatever reason (water, a mount, a boat, slime, the pack's own chain...) or so much of it that it did not kill: a face, .3 s and a short fade.
// Only decides WHAT to show: hud.js puts it into the subtitle, hud_gen.py drew a picture for each code. Frames come from tools/overlay/make.py. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { getCfg } from "./config.js";
import { stillFor, heldLately } from "./rush.js";
import { flying } from "./chainsword.js";
import { warnOnce } from "./util.js";

export const IDLE_AFTER = 160, IDLE_REST = 600, FRAME_TICKS = 2;
/** First frame and how many, in the order of hud_gen.py; `gap` = ticks without a picture before it. The mock test compares them with tools/overlay/frames.json. */
export const CLIPS = { drink: [0, 67], smoke: [67, 84], breath: [151, 62] };
export const SHOWS = [[["drink", 0]], [["smoke", 0], ["breath", 18]]];
export const FACE_HOLD = 6, FACE_FADE = 3, FACE_REST = 60, LEAST = 4;   // LEAST: the fall should have taken two hearts (7 blocks), his word

const idle = new Map();     // player -> { show, t0 } while it plays, { until } while it rests
/** The number of the picture of the hands to show now, -1 for none. `free` = nothing else covers his screen. */
export function idleStep(player, tick, free = true, rnd = Math.random) {
  const id = player.id, s = idle.get(id), ready = free && getCfg(player).idleHands !== false && stillFor(id) >= IDLE_AFTER;
  if (!ready) { if (s?.show) idle.set(id, { until: tick + IDLE_REST }); return -1; }
  if (!s?.show) {
    if (s && tick < s.until) return -1;
    idle.set(id, { show: SHOWS[Math.floor(rnd() * SHOWS.length) % SHOWS.length], t0: tick }); return idleStep(player, tick, free, rnd);
  }
  let t = tick - s.t0;
  for (const [name, gap] of s.show) {
    t -= gap; if (t < 0) return -1;
    const [first, n] = CLIPS[name]; if (t < n * FRAME_TICKS) return first + Math.floor(t / FRAME_TICKS);
    t -= n * FRAME_TICKS;
  }
  idle.set(id, { until: tick + IDLE_REST }); return -1;
}

const faces = new Map();    // player -> tick
export function face(id, tick = system.currentTick) { if (tick - (faces.get(id) ?? -999) < FACE_REST) return false; faces.set(id, tick); return true; }
/** 0 while the face is full, 1 to 3 while it fades, -1 without it. */
export function faceStep(id, tick) {
  const t = tick - (faces.get(id) ?? -999); if (t < 0 || t >= FACE_HOLD + FACE_FADE) return -1;
  return t < FACE_HOLD ? 0 : t - FACE_HOLD + 1;
}

// ---- falls. Counted from his own height, tick by tick: only what goes down fast is a fall, so ladders, stairs, sinking and slow falling are none
const FAST = 0.35, SLOW_END = 3, WAIT = 4;
const falls = new Map();    // player -> { y, x, z, d, soft, acc, slow, hp, took, end }
const health = (p) => { let a = 0; try { const e = p.getEffect?.("absorption"); if (e) a = (e.amplifier + 1) * 4; } catch {} try { return (p.getComponent("minecraft:health")?.currentValue ?? 0) + a; } catch { return 0; } };
const mounted = (p) => { try { return !!p.getComponent("minecraft:riding"); } catch { return false; } };
const chained = (id) => { const m = flying.get(id)?.mode; return m === "swing" || m === "lunge"; };
/** The chain counts only in the last block before the ground, or every swing would flash (his word, 2026-12-30). At full speed one tick is up to four blocks: then the last tick is the last block. */
function lastMoment(p, speed) {
  try { return !!p.dimension.getBlockFromRay({ x: p.location.x, y: p.location.y + 0.1, z: p.location.z }, { x: 0, y: -1, z: 0 }, { maxDistance: Math.max(1, speed) + 0.1, includeLiquidBlocks: false, includePassableBlocks: false }); } catch { return false; }
}
const spared = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); if (g === "creative" || g === "spectator") return true; } catch {} try { return world.gameRules?.fallDamage === false; } catch { return false; } };
/** What the game takes for so many blocks, without anything to soften it. */
export const fallDamage = (blocks) => Math.max(0, Math.floor(blocks - 2.9));
/** Was he saved? `took` = what the fall took from him, `hp` = what he had before it. He is alive. */
export function saved(blocks, hp, took) { const raw = fallDamage(blocks); return raw >= LEAST && (took <= 0 || raw > hp || (raw === hp && took < raw)); }

export function fallTick(player, tick) {
  const id = player.id, l = player.location, d = player.dimension.id; let s = falls.get(id);
  const fresh = () => { s = { y: l.y, x: l.x, z: l.z, d, soft: 0, crawl: 0, acc: 0, slow: 0, v: 0, hp: 0, took: 0 }; falls.set(id, s); };
  if (!s) return fresh();
  if (s.end !== undefined) {                       // it is over; the game may take its damage a moment later
    if (tick - s.end < WAIT) return;
    const { acc, hp, took } = s; fresh();
    if (health(player) > 0 && saved(acc, hp, took)) face(id, tick);
    return;
  }
  const dy = s.y - l.y, far = Math.hypot(l.x - s.x, l.z - s.z) > 8 || Math.abs(dy) > 6 || s.d !== d; s.y = l.y; s.x = l.x; s.z = l.z;
  if (far || player.isGliding || player.isFlying || heldLately(id)) return fresh();            // a teleport, wings, or the pack itself holding him until there is ground
  const rope = chained(id);
  if (rope && s.acc > 0 && !lastMoment(player, s.v)) return fresh();
  if (rope || mounted(player)) { if (s.acc > 0) s.end = tick; else { s.soft = s.crawl = 0; } return; }
  if (dy > FAST) { if (!s.acc) { if (spared(player)) return fresh(); s.acc = s.soft; } s.acc += dy; s.v = dy; s.slow = 0; if (!s.took) s.hp = health(player); return; }
  if (!s.acc) { if (dy > 0.001 && ++s.crawl <= 8) s.soft += dy; else if (dy <= 0.001 || s.crawl > 8) { s.soft = 0; if (dy <= 0.001) s.crawl = 0; } return; }
  s.slow++; if (dy > 0) s.acc += dy;
  if (player.isOnGround || player.isInWater || s.slow >= SLOW_END) s.end = tick;
}
export function overlaysTick(player, tick) { if (getCfg(player).fallFace === false) { falls.delete(player.id); return; } try { fallTick(player, tick); } catch (e) { warnOnce("fall-face", e); } }
export function initOverlays() {
  world.afterEvents.entityHurt.subscribe((e) => { try { const s = falls.get(e.hurtEntity?.id); if (s && e.damageSource?.cause === "fall") s.took += e.damage; } catch { /* he left */ } });
}
export function overlaysForget(id) { idle.delete(id); faces.delete(id); falls.delete(id); }
