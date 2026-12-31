// PICTURES OVER THE SCREEN (T48, owner 2026-12-30). 1) Who stands still for 8 seconds gets a pair of gloved hands: they open a bottle and drink, or smoke. Any move, look or blow ends it at once; then half a minute of peace.
// His own hand is away meanwhile (2.91.1): an animation on the player that takes both arms out of the first person view and touches nothing anybody else sees.
// 2) A fall he was SAVED from: something must be there that did it (water, a mount, a boat, slime, hay, a bed, a web, a ladder, the pack's own chain...), and it took all of the damage or so much that it did not kill: a face, .3 s and a short fade.
//    Until 2.91.0 "no damage was heard of" was enough. In the game that was any fall (his test, 2026-12-30): a stutter in the air or a late word of the damage looked the same.
// Only decides WHAT to show: hud.js puts it into the subtitle, hud_gen.py drew a picture for each code. Frames come from tools/overlay/make.py. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { getCfg } from "./config.js";
import { stillFor, heldLately } from "./rush.js";
import { flying } from "./chainsword.js";
import { warnOnce } from "./util.js";
import { fromBehind } from "./thirdview.js";

export const IDLE_AFTER = 160, IDLE_REST = 600, FRAME_TICKS = 2;
/** First frame and how many, in the order of hud_gen.py; `gap` = ticks without a picture before it. The mock test compares them with tools/overlay/frames.json. */
export const CLIPS = { drink: [0, 67], smoke: [67, 84], breath: [151, 62] };
export const SHOWS = [[["drink", 0]], [["smoke", 0], ["breath", 18]]];
export const FACE_HOLD = 6, FACE_FADE = 3, FACE_REST = 60, LEAST = 4;   // LEAST: the fall should have taken two hearts (7 blocks), his word

/** The hand goes away or comes back. The one animation takes the place of the other because both have the same `controller`. The first step he takes stops it on his own device, before the script even knows. */
function hand(player, away) {
  try { player.playAnimation(`animation.qol.idle_hand.${away ? "away" : "back"}`, { controller: "qol_idle_hand", blendOutTime: 0, ...(away ? { stopExpression: "query.modified_move_speed > 0.1 || variable.attack_time > 0.0" } : {}) }); } catch (e) { warnOnce("idle-hand", e); }
}
const idle = new Map();     // player -> { show, t0 } while it plays, { until } while it rests
/** The number of the picture of the hands to show now, -1 for none. `free` = nothing else covers his screen. */
export function idleStep(player, tick, free = true, rnd = Math.random) {
  const id = player.id, s = idle.get(id), ready = free && !fromBehind(id) && getCfg(player).idleHands !== false && stillFor(id) >= IDLE_AFTER;
  if (!ready) { if (s?.show) { idle.set(id, { until: tick + IDLE_REST }); hand(player, false); } return -1; }
  if (!s?.show) {
    if (s && tick < s.until) return -1;
    idle.set(id, { show: SHOWS[Math.floor(rnd() * SHOWS.length) % SHOWS.length], t0: tick }); hand(player, true); return idleStep(player, tick, free, rnd);
  }
  let t = tick - s.t0;
  for (const [name, gap] of s.show) {
    t -= gap; if (t < 0) return -1;
    const [first, n] = CLIPS[name]; if (t < n * FRAME_TICKS) return first + Math.floor(t / FRAME_TICKS);
    t -= n * FRAME_TICKS;
  }
  idle.set(id, { until: tick + IDLE_REST }); hand(player, false); return -1;
}

const faces = new Map();    // player -> tick
export function face(id, tick = system.currentTick) { if (tick - (faces.get(id) ?? -999) < FACE_REST) return false; faces.set(id, tick); return true; }
/** 0 while the face is full, 1 to 3 while it fades, -1 without it. */
export function faceStep(id, tick) {
  const t = tick - (faces.get(id) ?? -999); if (t < 0 || t >= FACE_HOLD + FACE_FADE) return -1;
  return t < FACE_HOLD ? 0 : t - FACE_HOLD + 1;
}

// ---- falls. Counted from his own height, tick by tick: only what goes down fast is a fall, so ladders, stairs, sinking and slow falling are none
const FAST = 0.35, STALL = 20, WAIT = 6;            // STALL: so long without ground, water or a mount and it was no fall. WAIT: the damage may be told late
const falls = new Map();    // player -> { y, x, z, d, soft, crawl, acc, slow, v, hp, low, took, other, by, end }
const health = (p) => { try { return p.getComponent("minecraft:health")?.currentValue ?? 0; } catch { return 0; } };
const yellow = (p) => { try { const e = p.getEffect?.("absorption"); return e ? (e.amplifier + 1) * 4 : 0; } catch { return 0; } };
const mounted = (p) => { try { return !!p.getComponent("minecraft:riding"); } catch { return false; } };
const chained = (id) => { const m = flying.get(id)?.mode; return m === "swing" || m === "lunge"; };
/** The chain counts only in the last block before the ground, or every swing would flash (his word, 2026-12-30). At full speed one tick is up to four blocks: then the last tick is the last block. */
function lastMoment(p, speed) {
  try { return !!p.dimension.getBlockFromRay({ x: p.location.x, y: p.location.y + 0.1, z: p.location.z }, { x: 0, y: -1, z: 0 }, { maxDistance: Math.max(1, speed) + 0.1, includeLiquidBlocks: false, includePassableBlocks: false }); } catch { return false; }
}
const spared = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); if (g === "creative" || g === "spectator") return true; } catch {} try { return world.gameRules?.fallDamage === false; } catch { return false; } };
const SOFT_INSIDE = /water|lava|bubble_column|powder_snow|(^|:)web$|berry_bush|ladder|vine|scaffolding|honey_block/, SOFT_UNDER = /slime|honey_block|hay_block|(^|:)(\w+_)?bed$/;
/** What caught him: in the block he is in, or under any part of his feet. `up`: how far he has bounced already. "" if it is only ground. */
function cushion(p, up = 0) {
  const l = p.location, at = (x, y, z) => { try { return p.dimension.getBlock({ x: Math.floor(x), y: Math.floor(y), z: Math.floor(z) })?.typeId ?? ""; } catch { return ""; } };
  if (p.isInWater) return "water"; const own = at(l.x, l.y + 0.05, l.z); if (SOFT_INSIDE.test(own)) return own;
  for (const [a, b] of [[0, 0], [0.29, 0.29], [0.29, -0.29], [-0.29, 0.29], [-0.29, -0.29]]) for (let y = 0.05; y <= 0.95 + Math.min(4, up); y += 0.5) { const t = at(l.x + a, l.y - y, l.z + b); if (SOFT_UNDER.test(t)) return t; }
  return "";
}
/** What the game takes for so many blocks, without anything to soften it. */
export const fallDamage = (blocks) => Math.max(0, Math.floor(blocks - 2.9));
/** Was he saved? `by` = what caught him, `took` = what the fall took from him, `hp` = what he had before it. He is alive. */
export function saved(blocks, hp, took, by) { const raw = fallDamage(blocks); return !!by && raw >= LEAST && (took <= 0 || raw > hp || (raw === hp && took < raw)); }

export function fallTick(player, tick) {
  const id = player.id, l = player.location, d = player.dimension.id; let s = falls.get(id);
  const fresh = () => { s = { y: l.y, x: l.x, z: l.z, d, soft: 0, crawl: 0, acc: 0, slow: 0, v: 0, hp: 0, low: 1e9, took: 0, other: 0, by: "" }; falls.set(id, s); };
  if (!s) return fresh();
  if (s.acc) s.low = Math.min(s.low, health(player));
  if (s.end !== undefined) {                       // it is over; the game may take its damage a moment later
    if (tick - s.end < WAIT) { if (!s.by) s.by = mounted(player) ? "mount" : cushion(player, l.y - s.y); return; }
    const { acc, hp, took, by, full, low, other } = s; fresh();
    if (health(player) > 0 && saved(acc, hp - other, Math.max(took, full - low - other), by)) face(id, tick);          // two witnesses: the word of the game, and his hearts
    return;
  }
  const dy = s.y - l.y, far = Math.hypot(l.x - s.x, l.z - s.z) > 8 || Math.abs(dy) > 6 || s.d !== d; s.y = l.y; s.x = l.x; s.z = l.z;
  if (far || player.isGliding || player.isFlying || heldLately(id)) return fresh();            // a teleport, wings, or the pack itself holding him until there is ground
  const over = (by) => { s.by = by; s.end = tick; }, rope = chained(id);
  if (rope && s.acc > 0 && !lastMoment(player, s.v)) return fresh();
  if (rope || mounted(player)) { if (s.acc > 0) over(rope ? "chain" : "mount"); else { s.soft = s.crawl = 0; } return; }
  if (dy > FAST) { if (!s.acc) { if (spared(player)) return fresh(); s.acc = s.soft; } s.acc += dy; s.v = dy; s.slow = 0; const h = health(player); if (!(s.full >= h)) { s.full = h; s.hp = h + yellow(player); } return; }
  if (!s.acc) { if (dy > 0.001 && ++s.crawl <= 8) s.soft += dy; else if (dy <= 0.001 || s.crawl > 8) { s.soft = 0; if (dy <= 0.001) s.crawl = 0; } return; }
  s.slow++; if (dy > 0) s.acc += dy;
  const by = cushion(player, -dy); if (by || player.isOnGround) return over(by);
  if (s.slow >= STALL) fresh();                    // hanging in the air (a stutter, a push upwards): neither hurt nor saved
}
export function overlaysTick(player, tick) { if (getCfg(player).fallFace === false) { falls.delete(player.id); return; } try { fallTick(player, tick); } catch (e) { warnOnce("fall-face", e); } }
export function initOverlays() {
  world.afterEvents.entityHurt.subscribe((e) => { try { const s = falls.get(e.hurtEntity?.id); if (s?.acc) s[e.damageSource?.cause === "fall" ? "took" : "other"] += e.damage; } catch { /* he left */ } });
}
export function overlaysForget(id) { idle.delete(id); faces.delete(id); falls.delete(id); }
