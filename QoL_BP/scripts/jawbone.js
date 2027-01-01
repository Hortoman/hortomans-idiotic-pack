// The Jawbone: a skeleton that drags the jaw of a donkey behind him. An ordinary enemy, no boss. He feels no pain and never guards, flinches or steps back; what he has is instinct:
// he hauls himself towards you, stops dead, stares, and the moment one of his TWO blows would land it comes. Light: he twists away, falls at you, and the jaw flies round after him on a long arm. Heavy: torn up over his back, where it hangs until you are in reach, then all of him goes down with it.
// And when a pack of others has you, he does not help them: he points, laughs and does push-ups with his eyes on you until you are free for him, or until you hit him.
// judge() is pure and tried in tests/jawbone_test.mjs.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { isDancing } from "./boogie.js";

export const JAWBONE = "qol:jawbone";
export const ACT = { free: 0, light: 1, up: 2, down: 3, stalk: 4, chase: 5, mock: 6, rise: 7 };                 // the numbers of qol:act
export const SEE = 18, LOSE = 26, RING = 6.5;
// ticks as in the clips (tools/jawbone/jawmoves.py): hit is the tick the jaw arrives; he turns with you until `lock` ticks before it
export const LIGHT = { hit: [9, 10], lock: 4, end: 40, reach: 2.3, arc: 70, step: 1.8, damage: 5 };
export const LUNGE = 6;                                                        // the step into a blow takes the last six ticks; the reach itself is no longer than the jaw looks (1.8 to 2.4 blocks from his middle for the light one, 1.8 for the heavy one, measured in the clips; you are .3 wide)
export const RAISE = { end: 10, wait: 26 };
export const HEAVY = { hit: [7], lock: 4, end: 42, reach: 2.3, arc: 38, step: 2.6, damage: 12 };
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;

/** How far away you will be in t ticks, if you go on as you go now (nobody runs on for ever: 80 %). */
export const ahead = (see, t) => Math.max(0.6, see.d - see.closing * t * 0.8);
/** What each blow is worth now: chance to land x harm. A miss hardly counts: he has no fear of being hit for it.
 * see: d blocks; closing blocks a tick, + towards him; side blocks a tick across; facing 0..1 you look at him; busy you eat, drink or draw a bow; guard your shield is up at him; air you are in the air; health 0..1 yours; 
 * mem: waited ticks he has been holding back */
export function judge(see, mem = {}) {
  const lands = (m, t) => clamp((m.reach + m.step - ahead(see, t)) / 1.1 + 0.2), slip = clamp(Math.abs(see.side) * 2.2, 0, 0.5);
  let l = lands(LIGHT, 9) * (1 - slip * 0.5), h = lands(HEAVY, 16) * (1 - slip) * (1 - (see.busy || see.air ? 0.1 : 0.56) * (0.4 + 0.6 * see.facing));
  if (see.guard) l *= 0.12;                                                     // a shield stops the light one; the heavy one goes through it
  const light = l * LIGHT.damage * (see.health < 0.3 ? 1.5 : 1) - (1 - l) * 1.5, heavy = h * HEAVY.damage - (1 - h) * 3;
  const need = Math.max(0.4, 3.6 - (mem.waited ?? 0) / 25);                     // hunger: the longer you are near, the less it takes
  return { light, heavy, need, pick: Math.max(light, heavy) < need ? "wait" : heavy > light ? "heavy" : "light" };
}
/** The jaw is up: does he let it fall now? */
export function falls(see, held) { return held >= 3 && ahead(see, 7) <= HEAVY.reach + HEAVY.step - 0.9 && (see.closing > -0.12 || see.d < 3); }

// ticks as in the clip `mock`: it goes round and round; from floor[0] to floor[1] he is down there and must get up first
export const MOCK = { gang: 3, free: 1, near: 6, from: 12, end: 228, floor: [66, 212], rise: 16, again: 160, laughs: [8, 26, 44, 156, 180], reps: [82, 94, 106, 118, 130, 142, 160, 172, 184, 196] };
const minds = new Map();                                                        // id -> { m, foe, s, at, dir, waited, stillTo, moveTo, was }
const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const man = (e) => e?.typeId === "minecraft:player";
const prey = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g !== "creative" && g !== "spectator"; } catch { return true; } };
const exhibit = (m) => { try { return m.getTags().some((t) => t.startsWith("qolzoo_")); } catch { return false; } };
const alive = (e, m) => { try { return valid(e) && e.dimension.id === m.dimension.id && (man(e) ? prey(e) : true) && (e.getComponent("minecraft:health")?.currentValue ?? 1) > 0; } catch { return false; } };
const share = (e) => { try { const h = e.getComponent("minecraft:health"); return h.currentValue / h.effectiveMax; } catch { return 1; } };
const sound = (m, id, pitch = 1, volume = 1) => { try { m.dimension.playSound(id, m.location, { pitch, volume }); } catch { /* */ } };
const shielded = (p) => { try { if (!p.isSneaking) return false; const q = p.getComponent("minecraft:equippable"); return ["Offhand", "Mainhand"].some((s) => q?.getEquipment(s)?.typeId === "minecraft:shield"); } catch { return false; } };
const flat = (a, b) => ({ x: b.x - a.x, z: b.z - a.z, d: Math.hypot(b.x - a.x, b.z - a.z) || 0.001 });
/** How many others have you. Everything hostile close by counts, unless the game says it is after somebody else; another Jawbone only if he is not laughing himself. */
export function gang(p, me) {
  let n = 0;
  try { for (const e of p.dimension.getEntities({ families: ["monster"], location: p.location, maxDistance: MOCK.near })) { if (e.id === me.id || !valid(e) || exhibit(e) || LAUGHS.has(minds.get(e.id)?.s)) continue; let t; try { t = e.target; } catch { /* */ } if (!t || t.id === p.id) n++; } } catch (e) { warnOnce("jawbone-gang", e); }
  return n;
}
const LAUGHS = new Set(["mock", "rise"]);
const using = new Set();                                                        // players with something at the mouth or a drawn bow

function open(m, t) {                                                           // nothing solid between his skull and your chest
  try { const a = m.getHeadLocation(), b = { x: t.location.x, y: t.location.y + 1.2, z: t.location.z }, d = { x: b.x - a.x, y: b.y - a.y, z: b.z - a.z }, n = Math.hypot(d.x, d.y, d.z); return n < 0.5 || !m.dimension.getBlockFromRay(a, { x: d.x / n, y: d.y / n, z: d.z / n }, { maxDistance: n, includePassableBlocks: false, includeLiquidBlocks: false }); } catch { return true; }
}
export function look(k) {
  const { m, foe } = k, a = m.location, b = foe.location, f = flat(a, b), ux = f.x / f.d, uz = f.z / f.d; let v = { x: 0, z: 0 }, facing = 0.5;
  if (k.was && k.was.id === foe.id) { const n = Math.max(1, system.currentTick - k.was.t), x = (b.x - k.was.x) / n, z = (b.z - k.was.z) / n; if (Math.hypot(x, z) < 1) { const o = k.v ?? v; v = { x: o.x + (x - o.x) * 0.4, z: o.z + (z - o.z) * 0.4 }; } }          // his feet, smoothed; a jump of the numbers is a teleport
  k.was = { id: foe.id, x: b.x, z: b.z, t: system.currentTick }; k.v = v;
  try { const w = foe.getViewDirection(), n = Math.hypot(w.x, w.z) || 1; facing = clamp(-(w.x * ux + w.z * uz) / n); } catch { /* */ }
  return { d: f.d, up: b.y - a.y, closing: -(v.x * ux + v.z * uz), side: v.x * -uz + v.z * ux, facing, busy: using.has(foe.id), guard: man(foe) && facing > 0.4 && shielded(foe), air: foe.isOnGround === false, health: share(foe), ux, uz };
}
const show = (k, act) => { try { k.m.setProperty("qol:act", act); } catch (e) { warnOnce("jawbone-act", e); } };
const legs = (k, event) => { if (k.legs === event) return; k.legs = event; try { k.m.triggerEvent(event); } catch (e) { warnOnce("jawbone-legs", e); } };
function to(k, s) {
  const from = k.s; k.s = s; k.at = system.currentTick; k.cut = new Set(); k.hitOne = false;
  if (s === "calm") { k.legs = undefined; legs(k, "qol:calm"); show(k, ACT.free); minds.delete(k.m.id); return; }
  legs(k, s === "chase" ? "qol:chase" : "qol:hold"); show(k, ACT[s]);
  if (s === "stalk") { if (from === "chase") { k.dir = Math.random() < 0.5 ? 1 : -1; sound(k.m, "mob.skeleton.say", 0.5, 0.8); } k.stillTo = 0; k.moveTo = k.at + 16 + Math.random() * 30; }
  if (s === "up") { k.aim = undefined; sound(k.m, "mob.skeleton.say", 0.35, 1.2); }
}
function face(k, x, z, by = 180) {
  try { const now = k.m.getRotation().y, want = Math.atan2(-x, z) * 180 / Math.PI, d = ((want - now) % 360 + 540) % 360 - 180; k.m.setRotation({ x: 0, y: now + clamp(d, -by, by) }); } catch { /* */ }
}
/** Steps of his own, for the last blocks and the lunge: blocks a tick. Never over an edge, never into a wall. */
export function slide(m, x, z, speed) {
  try {
    if (m.isOnGround === false) return false;
    const n = Math.hypot(x, z) || 1, l = m.location, at = { x: l.x + (x / n) * 0.9, y: Math.floor(l.y + 0.2), z: l.z + (z / n) * 0.9 }, solid = (y) => { const b = m.dimension.getBlock({ x: at.x, y, z: at.z }); return !!b && !b.isAir && !b.isLiquid; };
    if (solid(at.y + 1) || !(solid(at.y) || solid(at.y - 1) || solid(at.y - 2))) return false;
    m.applyImpulse({ x: (x / n) * speed * 0.454, y: solid(at.y) ? 0.1 : 0, z: (z / n) * speed * 0.454 }); return true;          // the ground eats .546 of it each tick
  } catch { return true; }
}
/** One blow, in the tick it arrives: whoever stands in the arc, once. */
export function strike(k, B) {
  const m = k.m, y = m.getRotation().y * Math.PI / 180, fx = -Math.sin(y), fz = Math.cos(y), all = new Map(alive(k.foe, m) ? [[k.foe.id, k.foe]] : []);
  for (const p of world.getAllPlayers()) if (alive(p, m)) all.set(p.id, p);
  for (const e of all.values()) {
    const f = flat(m.location, e.location); if (k.cut.has(e.id) || f.d > B.reach || Math.abs(e.location.y - m.location.y) > 2.2) continue;
    if (f.d > 0.8 && Math.acos(clamp((f.x * fx + f.z * fz) / f.d, -1, 1)) * 180 / Math.PI > B.arc) continue;
    if (!open(m, e)) continue;
    k.cut.add(e.id); let guard = false; if (man(e) && shielded(e)) try { const w = e.getViewDirection(); guard = w.x * f.x + w.z * f.z < 0; } catch { /* */ }
    if (guard) sound(e, "item.shield.block", 0.8);
    if (guard && B === LIGHT) continue;
    k.hitOne = true; sound(e, B === HEAVY ? "mob.zombie.wood" : "mob.skeleton.hurt", B === HEAVY ? 0.6 : 0.8);
    try { e.applyDamage(guard ? Math.round(B.damage / 2) : B.damage, guard ? { cause: "override" } : { cause: "entityAttack", damagingEntity: m }); } catch (err) { warnOnce("jawbone-hit", err); }
    if (B === HEAVY) try { e.applyKnockback({ x: (f.x / f.d) * 0.9, z: (f.z / f.d) * 0.9 }, 0.32); } catch { /* */ }
  }
}
function swing(k, B, see, age) {
  const first = B.hit[0], lock = first - B.lock;
  if (age <= lock) { k.aim = { x: see.ux * see.d + (k.v?.x ?? 0) * (first - age) * 0.7, z: see.uz * see.d + (k.v?.z ?? 0) * (first - age) * 0.7 }; face(k, k.aim.x, k.aim.z, 24); }          // where you will be; then he is committed
  if (age > first - LUNGE && age <= first && k.aim && see.d > 1.2) slide(k.m, k.aim.x, k.aim.z, B.step / LUNGE);
  if (B.hit.includes(age)) { if (age === first) { sound(k.m, "item.trident.throw", B === HEAVY ? 0.55 : 0.9); if (B === HEAVY) sound(k.m, "dig.bone_block", 0.5, 1.5); } strike(k, B); }
}
export function think(k) {
  const { m, foe } = k, now = system.currentTick, age = now - k.at;
  if (!valid(m)) { minds.delete(m.id); return; }
  if (isDancing(m) || !alive(foe, m)) { to(k, "calm"); return; }
  const see = look(k);
  if (see.d > LOSE) { to(k, "calm"); return; }
  if (now % 11 === 0 && (k.s === "chase" || (k.s === "stalk" && now >= k.stillTo))) sound(m, "step.gravel", 0.45 + Math.random() * 0.15, 0.7);          // the jaw over the ground: you hear him before you see him
  if (k.s === "light") { swing(k, LIGHT, see, age); if (age >= LIGHT.end) { k.waited = k.hitOne ? 60 : 30; to(k, "stalk"); } return; }          // blood: hungrier still
  if (k.s === "up") { face(k, see.ux, see.uz, 14); const held = age - RAISE.end; if (falls(see, held) || held >= RAISE.wait) to(k, "down"); return; }          // you did not come: it falls all the same
  if (k.s === "down") { swing(k, HEAVY, see, age); if (age >= HEAVY.end) { k.waited = 0; to(k, "stalk"); } return; }
  if (k.s === "mock") {
    const beat = age % MOCK.end; face(k, see.ux, see.uz, 3);
    if (MOCK.laughs.includes(beat)) sound(m, "mob.witch.ambient", 0.5 + Math.random() * 0.1, 1.2);
    if (MOCK.reps.includes(beat)) sound(m, "mob.skeleton.step", 0.6, 1);
    if (age % 10 === 0 && gang(foe, m) <= MOCK.free) enough(k); return;
  }
  if (k.s === "rise") { if (age >= MOCK.rise) to(k, "chase"); return; }
  if (age % 10 === 5 && man(foe) && see.d <= MOCK.from && now >= (k.seriousTo ?? 0) && gang(foe, m) >= MOCK.gang && open(m, foe)) { to(k, "mock"); return; }
  if (k.s === "chase") { if (see.d <= RING - 0.6 && Math.abs(see.up) < 2.5 && open(m, foe)) to(k, "stalk"); return; }
  // near: a few steps, a dead stop, a stare, and always towards you
  k.waited = (k.waited ?? 0) + 1;
  if (see.d > RING + 1.2 || Math.abs(see.up) > 2.5) { to(k, "chase"); return; }
  if (age >= 6 && now % 4 === 0) { const j = judge(see, k); k.last = j; if (j.pick !== "wait" && open(m, foe)) { k.waited = 0; to(k, j.pick === "heavy" ? "up" : "light"); return; } }
  face(k, see.ux, see.uz, now < k.stillTo ? 4 : 12);
  if (now < k.stillTo) return;
  if (k.stillTo) { k.stillTo = 0; k.moveTo = now + 20 + Math.random() * 34; k.dir = -k.dir; show(k, ACT.stalk); }
  if (now >= k.moveTo || see.d < 1.5) { k.stillTo = now + 10 + Math.random() * 18; show(k, ACT.free); return; }          // standing still is the idle clip
  if (!slide(m, see.ux - see.uz * k.dir * 0.3, see.uz + see.ux * k.dir * 0.3, 0.036)) { k.dir = -k.dir; if (now % 20 === 0 && see.d > 3) to(k, "chase"); }
}
/** You are free, or you hit him: the fun is over. */
function enough(k) { const beat = (system.currentTick - k.at) % MOCK.end; k.seriousTo = system.currentTick + MOCK.again; k.waited = 40; to(k, beat >= MOCK.floor[0] && beat < MOCK.floor[1] ? "rise" : "chase"); }
export function notice(m, foe) { if (minds.has(m.id) || !valid(m) || exhibit(m) || isDancing(m) || !alive(foe, m)) return false; const k = { m, foe, dir: 1, waited: 0, stillTo: 0, moveTo: 0 }; minds.set(m.id, k); to(k, "chase"); return true; }
export function lookStep() {
  for (const p of world.getAllPlayers()) {
    if (!prey(p)) continue;
    let near = []; try { near = p.dimension.getEntities({ type: JAWBONE, location: p.location, maxDistance: SEE }); } catch { continue; }
    for (const m of near) if (!minds.has(m.id) && open(m, p)) notice(m, p);
  }
}
/** It does not hurt. A blow only tells him where you are. */
export function onHurt(e) {
  const m = e.hurtEntity, by = e.damageSource?.damagingEntity; if (m?.typeId !== JAWBONE || !valid(m)) return;
  sound(m, "dig.bone_block", 0.8, 0.8); if (by && by.id !== m.id) notice(m, by);
  const k = minds.get(m.id); if (k?.s === "mock" && man(by)) { k.foe = by; enough(k); }          // who hits him has time for him
}
export const mindOf = (m) => minds.get(m.id);
export function jawboneReset() { minds.clear(); using.clear(); }
export function initJawbone() {
  world.afterEvents.entityHurt.subscribe((e) => { try { onHurt(e); } catch (err) { warnOnce("jawbone-hurt", err); } });
  world.afterEvents.entityDie.subscribe((e) => { const m = e.deadEntity; try { if (m?.typeId === JAWBONE) { minds.delete(m.id); sound(m, "mob.skeleton.death", 0.55); } } catch { /* */ } });
  for (const [ev, on] of [["itemStartUse", true], ["itemStopUse", false], ["itemReleaseUse", false], ["itemCompleteUse", false]]) try { world.afterEvents[ev].subscribe((e) => { try { if (on && e.itemStack?.typeId !== "minecraft:shield") using.add(e.source.id); else using.delete(e.source.id); } catch { /* */ } }); } catch (err) { warnOnce("jawbone-use", err); }
  system.runInterval(timed("jawbone", () => { try { lookStep(); } catch (e) { warnOnce("jawbone-look", e); } }), 10);
  system.runInterval(timed("jawbone", () => { for (const k of [...minds.values()]) try { think(k); } catch (e) { warnOnce("jawbone-think", e); } }), 1);
}
