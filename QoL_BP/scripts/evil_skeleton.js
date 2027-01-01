// The Evil Fucking Skeleton (his name for it). One mob, five kinds (property qol:kind): 0 the Jawbone drags the jaw of a donkey, 1 the Thighbone stabs with a snapped femur, 2 the Spare Arm hits you with his own torn-off one,
// 3 the Legless hauls himself along the floor and goes for your ankles. An ordinary enemy, no boss. No pain, no guard, no flinch, no step back; what they have is instinct: they haul themselves towards you, stop dead, stare, and strike the moment one of their TWO blows would land.
// 4 the Legs are a head on two legs: it does nothing, it goes like hell, and when you catch it unaware the eyes it does not have pop out. A pair is a Legless on the shoulders of a Jawbone; a heap is any of 0 to 3 as a pile of bones, until you are near.
// The heavy one hangs over the skull until you are in reach. When others have you, he points, laughs and does push-ups. And when you kill something with one blow before his eyes, now and then he has had enough: "pfff, fuck this", the weapon flies, he leaves, and once nobody sees him he is gone.
// judge() is pure and tried in tests/evil_skeleton_test.mjs. Clips: tools/jawbone/.
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { isDancing } from "./boogie.js";
import { SQUAD, lane, opened, plan, way } from "./skeleton_squad.js";

export const SKELETON = "qol:evil_skeleton", MARROW = "qol:marrow_skeleton", ASH = "qol:marrow_ash";           // the burnt ones: the same mob, stronger, fire does nothing to them, every blow of theirs burns
export const ours = (m) => m?.typeId === SKELETON || m?.typeId === MARROW;
const hot = (m) => m?.typeId === MARROW;
export const ACT = { free: 0, light: 1, up: 2, down: 3, stalk: 4, chase: 5, mock: 6, rise: 7, quit: 8, leave: 9, heap: 10, assemble: 11, perch: 12, perch_hit: 13, sleep: 14, skid: 15, boo: 16, nod: 17, wake: 18, throw: 19, tear: 20, dance: 21, moon: 22, blow: 23 };                 // the numbers of qol:act
export const LOST = 240, SEE = 18, LOSE = 26, RING = 6.5;
// ticks as in the clips (tools/jawbone/jawmoves.py): hit is the tick the jaw arrives; he turns with you until `lock` ticks before it
export const LIGHT = { hit: [9, 10], lock: 4, end: 40, reach: 2.3, arc: 70, step: 1.8, damage: 5 };
export const LUNGE = 6;                                                        // the step into a blow takes the last six ticks; the reach itself is no longer than the jaw looks (1.8 to 2.4 blocks from his middle for the light one, 1.8 for the heavy one, measured in the clips; you are .3 wide)
export const RAISE = { end: 10, wait: 26 };
export const HEAVY = { hit: [7], lock: 4, end: 42, reach: 2.3, arc: 38, step: 2.6, damage: 12 };
/** Who has which blows. high: how far above or below him it still hits; slow: ticks of slowness; push: throws you. keep: nearer than this he does not come, the spear has no use for your nose. Reach measured in the clips (tools/jawbone/cousinmoves.py). */
export const KINDS = [
  { light: LIGHT, heavy: HEAVY, haul: 0.036, keep: 1.5 },
  { light: { hit: [9, 10, 11], lock: 5, end: 36, reach: 2.9, arc: 22, step: 1.5, damage: 6 }, heavy: { hit: [7], lock: 4, end: 42, reach: 2.2, arc: 32, step: 2.7, damage: 13 }, haul: 0.036, keep: 2.6 },          // far and narrow: step aside
  { light: { hit: [9, 10], lock: 4, end: 40, reach: 2.4, arc: 80, step: 1.6, damage: 3, push: 0.8, slap: true }, heavy: { hit: [7], lock: 4, end: 42, reach: 2.3, arc: 36, step: 2.6, damage: 9 }, haul: 0.036, keep: 1.7 },          // wide, weak, throws you
  { light: { hit: [9, 10], lock: 4, end: 34, reach: 2.2, arc: 75, step: 1.5, damage: 4, high: 0.5, slow: 50 }, heavy: { hit: [7], lock: 4, end: 42, reach: 2.3, arc: 36, step: 2.0, damage: 10, high: 1.6 }, haul: 0.03, keep: 1.3 },          // low: jump and it goes under you
];
/** Once the weapon is thrown: a rib in each fist, or one where the other arm is gone or carries him. twice: the tick of the second stab. */
const STAB = { hit: [7, 13], twice: 13, lock: 4, end: 30, reach: 1.9, arc: 40, step: 1.7, damage: 4 };
const TWO = { light: STAB, heavy: { hit: [7], lock: 4, end: 36, reach: 1.8, arc: 42, step: 2.8, damage: 10 }, haul: 0.036, keep: 1.3 }, ONE = { ...TWO, heavy: { ...TWO.heavy, end: 42, damage: 8 } };
export const RIBS = [TWO, TWO, ONE, { ...ONE, light: { ...STAB, high: 1.2 }, heavy: { ...ONE.heavy, high: 1.6 }, haul: 0.03 }];
const hotter = (T) => T.map((K) => ({ ...K, light: { ...K.light, damage: Math.round(K.light.damage * 1.5), burn: 3 }, heavy: { ...K.heavy, damage: Math.round(K.heavy.damage * 1.5), burn: 5 } }));
export const M_KINDS = hotter(KINDS), M_RIBS = hotter(RIBS), M_FORCE = 1.5;
/** The thighbone of Marrow is hollow and there is fire in it: a blowpipe. puffs: the ticks at which a splinter flies; weak, but it burns. again: ticks until the next time */
export const BLOW = { puffs: [18, 23, 28], end: 44, from: 4, to: 13, speed: 1.0, drop: 0.008, damage: 2, burn: 4, again: 180, odds: 0.3 };
/** The throw. free: the tick it leaves the hand; speed, drop: blocks a tick; from, to: how far away you are; damage by kind; rip: the ticks at which a rib comes out */
export const HURL = { free: 14, end: 28, speed: 0.95, drop: 0.028, from: 4.5, to: 13, damage: [7, 9, 5, 6], rip: [12, 27], tear: [44, 44, 28, 28], lies: 200 };
export const THROWN = "qol:evil_thrown", THROWN_HOT = "qol:marrow_thrown";
const armsOf = (m) => { try { return m.getProperty("qol:arms") ?? 0; } catch { return 0; } };
const kindOf = (m) => { try { const i = m.getProperty("qol:kind"); return (armsOf(m) >= 2 ? (hot(m) ? M_RIBS : RIBS) : hot(m) ? M_KINDS : KINDS)[i] ?? KINDS[0]; } catch { return KINDS[0]; } };
const isLegs = (m) => { try { return ours(m) && m.getProperty("qol:kind") === 4; } catch { return false; } };
const mountOf = (m) => { try { return m.getComponent("minecraft:riding")?.entityRidingOn; } catch { return undefined; } };
const carries = (m) => { try { return (m.getComponent("minecraft:rideable")?.getRiders().length ?? 0) > 0; } catch { return false; } };
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;

/** How far away you will be in t ticks, if you go on as you go now (nobody runs on for ever: 80 %). */
export const ahead = (see, t) => Math.max(0.6, see.d - see.closing * t * 0.8);
/** What each blow is worth now: chance to land x harm. A miss hardly counts: he has no fear of being hit for it.
 * see: d blocks; closing blocks a tick, + towards him; side blocks a tick across; facing 0..1 you look at him; busy you eat, drink or draw a bow; guard your shield is up at him; air you are in the air; health 0..1 yours; 
 * mem: waited ticks he has been holding back; missed: how often in a row each blow has gone past you: what does not work he does less; lights: light ones in a row, after a few he wants to see the heavy one */
export function judge(see, mem = {}, K = KINDS[0]) {
  const LIGHT = K.light, HEAVY = K.heavy;
  const lands = (m, t) => clamp((m.reach + m.step - ahead(see, t)) / 1.1 + 0.2), slip = clamp(Math.abs(see.side) * 2.2, 0, 0.5);
  let l = lands(LIGHT, 9) * (1 - slip * 0.5), h = lands(HEAVY, 16) * (1 - slip) * (1 - (see.busy || see.air ? 0.1 : 0.56) * (0.4 + 0.6 * see.facing));
  const miss = mem.missed ?? {}; l *= 1 - 0.15 * (miss.light ?? 0); h = Math.min(1, h * (1 + 0.14 * Math.min(4, mem.lights ?? 0))) * (1 - 0.2 * (miss.heavy ?? 0));
  if (see.guard) l *= 0.12;                                                     // a shield stops the light one; the heavy one goes through it
  const light = l * LIGHT.damage * (see.health < 0.3 ? 1.5 : 1) - (1 - l) * 1.5, heavy = h * HEAVY.damage - (1 - h) * 3;
  const need = Math.max(0.4, 3.6 - (mem.waited ?? 0) / 25);                     // hunger: the longer you are near, the less it takes
  return { light, heavy, need, pick: Math.max(light, heavy) < need ? "wait" : heavy > light ? "heavy" : "light" };
}
/** The jaw is up: does he let it fall now? */
export function falls(see, held, HEAVY = KINDS[0].heavy) { return held >= 3 && ahead(see, 7) <= HEAVY.reach + HEAVY.step - 0.9 && (see.closing > -0.12 || see.d < 3); }

// ticks as in the clip `mock`: it goes round and round; from floor[0] to floor[1] he is down there and must get up first
export const MOCK = { gang: 3, free: 1, near: 6, from: 12, end: 228, floor: [66, 212], rise: 16, again: 160, laughs: [8, 26, 44, 156, 180], reps: [82, 94, 106, 118, 130, 142, 160, 172, 184, 196] };
/** The ways he mocks you; every round he takes another one. The Spare Arm has push-ups of his own: thud is when he has noticed that he is pointing with the arm he stands on. */
export const MOCKS = { mock: MOCK, dance: { end: 160, laughs: [6, 20, 52, 92, 132], reps: [] }, moon: { end: 160, laughs: [4, 16, 44, 86, 118], reps: [] } };
export const OOPS = { end: 228, floor: [66, 186], laughs: [8, 26, 44, 84, 126], reps: [82, 94, 106, 118], thud: 152 };
const roundOf = (k) => k.s === "mock" && k.m.getProperty?.("qol:kind") === 2 ? OOPS : MOCKS[k.s];
const another = (not) => { const a = Object.keys(MOCKS).filter((x) => x !== not); return a[Math.floor(Math.random() * a.length)]; };
// the sulk. chance: now and then; hp: what you killed had at least this much life, a chicken impresses nobody; ticks as in the clips; turn: when the feet go round, away: how far, to his right (the swing of the arm takes him along); lands: where the weapon comes down, blocks to his right and in front of him as he stood
export const QUIT = { chance: 0.3, hp: 8, sees: 14, front: 75, say: 22, drop: 33, end: 42, turn: [24, 38], away: 165, lands: [[1.61, 1.2], [1.61, 1.2], [1.61, 1.2], [1.46, 1.38]], least: 20, far: 64, words: "pfff, fuck this" };
// the pile: how near you must come, or how near with your back to it; ticks of the clip
export const HEAP = { near: 4.5, back: 10, end: 28 };
// the upper one of a pair: he hits for both, the lower one is his legs
export const RIDE = { hit: [9, 10, 11], lock: 4, end: 30, again: 26, reach: 2.0, arc: 65, damage: 6, high: 3.2 };
// the head on legs. speed: blocks a tick (11 a second: a sprinting player makes 5.6); near: caught if you get this close from behind, or while it sleeps
export const LEGS = { speed: 0.55, near: 3.5, back: 100, skid: 16, boo: 58, nod: 26, turn: 42, dash: [14, 46], rest: [10, 40], sleep: [160, 400], nap: 0.12, flee: 70 };
const wounded = new Set();                                                      // mobs somebody has hurt before: whoever dies and is not in here died of one blow
const minds = new Map();                                                        // id -> { m, foe, s, at, dir, waited, stillTo, moveTo, was; load: carries one; go, till: the head on legs; yaw: how he stood when he had enough }
const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const man = (e) => e?.typeId === "minecraft:player";
const prey = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g !== "creative" && g !== "spectator"; } catch { return true; } };
const exhibit = (m) => { try { return m.getTags().some((t) => t.startsWith("qolzoo_")); } catch { return false; } };
const alive = (e, m) => { try { return valid(e) && e.dimension.id === m.dimension.id && (man(e) ? prey(e) : true) && (e.getComponent("minecraft:health")?.currentValue ?? 1) > 0; } catch { return false; } };
const share = (e) => { try { const h = e.getComponent("minecraft:health"); return h.currentValue / h.effectiveMax; } catch { return 1; } };
const sound = (m, id, pitch = 1, volume = 1) => { try { m.dimension.playSound(id, m.location, { pitch, volume }); } catch { /* */ } };
const shielded = (p) => { try { if (!p.isSneaking) return false; const q = p.getComponent("minecraft:equippable"); return ["Offhand", "Mainhand"].some((s) => q?.getEquipment(s)?.typeId === "minecraft:shield"); } catch { return false; } };
const flat = (a, b) => ({ x: b.x - a.x, z: b.z - a.z, d: Math.hypot(b.x - a.x, b.z - a.z) || 0.001 });
/** How many others have you. Everything hostile close by counts, unless the game says it is after somebody else; another of his own only if he is not laughing himself. */
export function gang(p, me) {
  let n = 0;
  try { for (const e of p.dimension.getEntities({ families: ["monster"], location: p.location, maxDistance: MOCK.near })) { if (e.id === me.id || !valid(e) || exhibit(e) || isLegs(e) || LAUGHS.has(minds.get(e.id)?.s)) continue; let t; try { t = e.target; } catch { /* */ } if (!t || t.id === p.id) n++; } } catch (e) { warnOnce("skeleton-gang", e); }
  return n;
}
const LAUGHS = new Set(["mock", "dance", "moon", "rise"]);
const using = new Set();                                                        // players with something at the mouth or a drawn bow

export function open(m, t) {                                                           // nothing solid between his skull and your chest
  try { const a = m.getHeadLocation(), b = { x: t.location.x, y: t.location.y + 1.2, z: t.location.z }, d = { x: b.x - a.x, y: b.y - a.y, z: b.z - a.z }, n = Math.hypot(d.x, d.y, d.z); return n < 0.5 || !m.dimension.getBlockFromRay(a, { x: d.x / n, y: d.y / n, z: d.z / n }, { maxDistance: n, includePassableBlocks: false, includeLiquidBlocks: false }); } catch { return true; }
}
export function look(k) {
  const { m, foe } = k, a = m.location, b = foe.location, f = flat(a, b), ux = f.x / f.d, uz = f.z / f.d; let v = { x: 0, z: 0 }, facing = 0.5;
  if (k.was && k.was.id === foe.id) { const n = Math.max(1, system.currentTick - k.was.t), x = (b.x - k.was.x) / n, z = (b.z - k.was.z) / n; if (Math.hypot(x, z) < 1) { const o = k.v ?? v; v = { x: o.x + (x - o.x) * 0.4, z: o.z + (z - o.z) * 0.4 }; } }          // his feet, smoothed; a jump of the numbers is a teleport
  k.was = { id: foe.id, x: b.x, z: b.z, t: system.currentTick }; k.v = v;
  try { const w = foe.getViewDirection(), n = Math.hypot(w.x, w.z) || 1; facing = clamp(-(w.x * ux + w.z * uz) / n); } catch { /* */ }
  return { d: f.d, up: b.y - a.y, closing: -(v.x * ux + v.z * uz), side: v.x * -uz + v.z * ux, facing, busy: using.has(foe.id), guard: man(foe) && facing > 0.4 && shielded(foe), air: foe.isOnGround === false, health: share(foe), ux, uz };
}
/** Is he in anybody's picture? A wide one, and nothing solid between. */
export function watched(m) {
  for (const p of world.getAllPlayers()) {
    try {
      if (p.dimension.id !== m.dimension.id) continue;
      const f = flat(p.location, m.location), y = m.location.y - p.location.y; if (Math.hypot(f.d, y) > QUIT.far) continue;
      const w = p.getViewDirection(), n = Math.hypot(f.x, y, f.z) || 1; if (Math.acos(clamp((w.x * f.x + w.y * y + w.z * f.z) / n, -1, 1)) * 180 / Math.PI > 65) continue;
      if (open(m, p)) return true;
    } catch { return true; }          // not sure: then he stays
  }
  return false;
}
const show = (k, act) => { k.act = act; try { k.m.setProperty("qol:act", act); } catch (e) { warnOnce("skeleton-act", e); } };
const legs = (k, event) => { if (k.legs === event) return; k.legs = event; try { k.m.triggerEvent(event); } catch (e) { warnOnce("skeleton-legs", e); } };
const LIES = new Set(["quit", "assemble", "perch", "perch_hit", "idle", "dash", "skid", "sleep", "boo", "nod", "wake"]), LOOKS = { idle: 0, dash: ACT.chase };
function to(k, s) {
  const from = k.s; k.s = s; k.at = system.currentTick; k.cut = new Set(); k.hitOne = false;
  if (s === "calm") { const up = !!mountOf(k.m); k.legs = undefined; legs(k, up ? "qol:lie" : "qol:calm"); show(k, up ? ACT.perch : ACT.free); minds.delete(k.m.id); return; }
  legs(k, s === "chase" ? (k.m.getProperty("qol:kind") === 3 ? "qol:crawl" : "qol:chase") : s === "leave" ? "qol:leave" : LIES.has(s) ? "qol:lie" : "qol:hold"); show(k, LOOKS[s] ?? ACT[s]);
  if (s === "stalk") { if (from === "chase") { k.dir = Math.random() < 0.5 ? 1 : -1; sound(k.m, "mob.skeleton.say", 0.5, 0.8); } k.stillTo = 0; k.moveTo = k.at + 16 + Math.random() * 30; }
  if (s === "up") { k.aim = undefined; sound(k.m, "mob.skeleton.say", 0.35, 1.2); }
}
function face(k, x, z, by = 180) {
  try { const now = k.m.getRotation().y, want = Math.atan2(-x, z) * 180 / Math.PI, d = ((want - now) % 360 + 540) % 360 - 180; k.m.setRotation({ x: 0, y: now + clamp(d, -by, by) }); } catch { /* */ }
}
const BURNS = /lava|fire|magma|cactus/;
/** Steps of his own, for the last blocks and the lunge: blocks a tick. Never over an edge, into a wall or into what burns. */
export function slide(m, x, z, speed, far = 0.9) {
  try {
    if (m.isOnGround === false) return false;
    const n = Math.hypot(x, z) || 1, l = m.location, at = { x: l.x + (x / n) * far, y: Math.floor(l.y + 0.2), z: l.z + (z / n) * far }, block = (y) => m.dimension.getBlock({ x: at.x, y, z: at.z })?.typeId ?? "", solid = (y) => { const b = m.dimension.getBlock({ x: at.x, y, z: at.z }); return !!b && !b.isAir && !b.isLiquid; };
    if ([at.y, at.y - 1].some((y) => BURNS.test(block(y)))) return false;
    if (solid(at.y + 1) || !(solid(at.y) || solid(at.y - 1) || solid(at.y - 2))) return false;
    m.applyImpulse({ x: (x / n) * speed * 0.454, y: solid(at.y) ? 0.1 : 0, z: (z / n) * speed * 0.454 }); return true;          // the ground eats .546 of it each tick
  } catch { return true; }
}
const light = (e, s) => { try { e.setOnFire(s, true); } catch { /* it does not burn */ } };
const spark = (dim, at, id = "minecraft:basic_flame_particle") => { try { dim.spawnParticle(id, at); } catch { /* not loaded */ } };
/** One blow, in the tick it arrives: whoever stands in the arc, once. */
export function strike(k, B) {
  const m = k.m, y = m.getRotation().y * Math.PI / 180, fx = -Math.sin(y), fz = Math.cos(y), all = new Map(alive(k.foe, m) ? [[k.foe.id, k.foe]] : []);
  for (const p of world.getAllPlayers()) if (alive(p, m)) all.set(p.id, p);
  for (const e of all.values()) {
    const f = flat(m.location, e.location); if (k.cut.has(e.id) || f.d > B.reach || Math.abs(e.location.y - m.location.y) > (B.high ?? 2.2)) continue;
    if (f.d > 0.8 && Math.acos(clamp((f.x * fx + f.z * fz) / f.d, -1, 1)) * 180 / Math.PI > B.arc) continue;
    if (!open(m, e)) continue;
    k.cut.add(e.id); let guard = false; if (man(e) && shielded(e)) try { const w = e.getViewDirection(); guard = w.x * f.x + w.z * f.z < 0; } catch { /* */ }
    if (guard) sound(e, "item.shield.block", 0.8);
    if (guard && B !== kindOf(m).heavy) continue;
    k.hitOne = true; sound(e, B === kindOf(m).heavy ? "mob.zombie.wood" : B.slap ? "mob.slime.attack" : "mob.skeleton.hurt", B === kindOf(m).heavy ? 0.6 : 0.8);
    const harm = Math.round(B.damage * stage.force(m)); try { e.applyDamage(guard ? Math.round(harm / 2) : harm, guard ? { cause: "override" } : { cause: "entityAttack", damagingEntity: m }); } catch (err) { warnOnce("skeleton-hit", err); }
    const push = B === kindOf(m).heavy ? 0.9 : B.push; if (push) try { e.applyKnockback({ x: (f.x / f.d) * push, z: (f.z / f.d) * push }, 0.32); } catch { /* */ }
    if (B.burn && !guard) light(e, B.burn);
    if ((B.slow || B.slap) && !guard && e.id === k.foe?.id) opened(squadOf(k), k, e, system.currentTick);          // held, or off your feet: now the others
    if (B.slow) try { e.addEffect("slowness", B.slow, { amplifier: 1, showParticles: false }); } catch { /* */ }
  }
}
const FADE = 200;                                                                // ten seconds, and one of the misses is forgotten: he tries it again
/** Does he throw it now? You keep away, you run, you stand where he cannot get at you, you draw a bow. */
export function hurls(see, rnd = Math.random) {
  if (see.d < HURL.from || see.d > HURL.to) return false;
  return rnd() < 0.03 + (see.closing < -0.08 ? 0.2 : 0) + (Math.abs(see.up) > 2.2 ? 0.35 : 0) + (see.busy ? 0.2 : 0);
}
let throwing = true;
/** for the tests: nobody throws. Says how it was before. */
export const setThrow = (on) => { const was = throwing; throwing = on; return was; };
export const splinters = [], ashes = [];                                        // { dim, at, v, by, until } out of the blowpipe; { e, at, t0 } what is left of a burnt one
function puff(k, see) {
  const m = k.m, y = m.getRotation().y * Math.PI / 180, fx = -Math.sin(y), fz = Math.cos(y), l = m.location, at = { x: l.x + fx * 1.7, y: l.y + 2.0, z: l.z + fz * 1.7 }, t = Math.max(1, (see.d - 1.7) / BLOW.speed), w = 0.06, g = { x: k.foe.location.x + (k.v?.x ?? 0) * t * 0.6 - at.x, y: k.foe.location.y + 1.2 - at.y, z: k.foe.location.z + (k.v?.z ?? 0) * t * 0.6 - at.z }, n = Math.hypot(g.x, g.z) || 1, j = () => (Math.random() - 0.5) * 2 * w;
  splinters.push({ dim: m.dimension, at, v: { x: (g.x / n + j()) * BLOW.speed, y: g.y / t + BLOW.drop * t / 2 + j(), z: (g.z / n + j()) * BLOW.speed }, by: m, until: system.currentTick + 24 }); sound(m, "mob.llama.spit", 0.6, 1.2); sound(m, "fire.ignite", 1.4, 0.6);
}
/** He falls apart where he stood, glowing, and then there is nothing. */
export function crumble(m) {
  try {
    const at = { ...m.location }, y = m.getRotation().y, kind = m.getProperty("qol:kind") ?? 0, arms = armsOf(m), dim = m.dimension, e = dim.spawnEntity(ASH, at); e.setProperty("qol:kind", kind); e.setProperty("qol:arms", arms); try { e.setRotation({ x: 0, y }); } catch { /* */ }
    ashes.push({ e, at, t0: system.currentTick }); sound(e, "random.fizz", 0.6, 1); sound(e, "dig.bone_block", 0.6, 1.3); try { m.remove(); } catch { /* the game lets it lie there a moment */ }
  } catch (e) { warnOnce("skeleton-ash", e); }
}
export const flying = [];                                                       // { e, at, v, kind, by, foe, t0, still }
function hurl(k, see) {
  const m = k.m, kind = m.getProperty("qol:kind") ?? 0, y = m.getRotation().y * Math.PI / 180, fx = -Math.sin(y), fz = Math.cos(y), l = m.location, at = { x: l.x + fx * 0.7 - fz * 0.25, y: l.y + (kind === 3 ? 1.1 : 2.0), z: l.z + fz * 0.7 + fx * 0.25 };
  const t = Math.max(1, see.d / HURL.speed), g = { x: k.foe.location.x + (k.v?.x ?? 0) * t * 0.7 - at.x, y: k.foe.location.y + 1.1 - at.y, z: k.foe.location.z + (k.v?.z ?? 0) * t * 0.7 - at.z }, n = Math.hypot(g.x, g.z) || 1, v = { x: (g.x / n) * HURL.speed, y: g.y / t + HURL.drop * t / 2, z: (g.z / n) * HURL.speed };
  let e; try { e = m.dimension.spawnEntity(hot(m) ? THROWN_HOT : THROWN, at); e.setProperty("qol:kind", kind); } catch (err) { warnOnce("skeleton-throw", err); }
  try { m.setProperty("qol:arms", 1); } catch { /* */ }
  sound(m, "item.trident.throw", 0.6, 1.3); if (e) { const f = { e, at, v, kind, hot: hot(m), by: m, foe: k.foe, t0: system.currentTick }; flying.push(f); aim(f); }
}
const aim = (f) => { try { f.e.teleport(f.at, { rotation: { x: 0, y: Math.atan2(-f.v.x, f.v.z) * 180 / Math.PI } }); f.e.setProperty("qol:tilt", Math.round(clamp(-Math.atan2(f.v.y, Math.hypot(f.v.x, f.v.z)) * 180 / Math.PI, -90, 90))); } catch { /* */ } };
/** What is in the air, one tick on. It hits the first one in its way; a shield stops it; in a wall or on the ground it stays for ten seconds. */
export function flyStep() {
  const now = system.currentTick;
  for (let i = splinters.length - 1; i >= 0; i--) {
    const f = splinters[i], n = Math.hypot(f.v.x, f.v.y, f.v.z); let wall; try { wall = f.dim.getBlockFromRay(f.at, { x: f.v.x / n, y: f.v.y / n, z: f.v.z / n }, { maxDistance: n, includePassableBlocks: false, includeLiquidBlocks: true }); } catch { wall = true; }
    let over = !!wall || now > f.until;
    if (!over) for (const p of world.getAllPlayers()) {
      if (!prey(p) || p.dimension.id !== f.dim.id) continue; const l = p.location, x = { x: f.at.x + f.v.x * 0.5, y: f.at.y + f.v.y * 0.5, z: f.at.z + f.v.z * 0.5 }; if (Math.hypot(l.x - x.x, l.z - x.z) > 0.75 || x.y < l.y - 0.1 || x.y > l.y + 2) continue;
      over = true; let guard = false; if (shielded(p)) try { const w = p.getViewDirection(); guard = w.x * f.v.x + w.z * f.v.z < 0; } catch { /* */ }
      if (guard) sound(p, "item.shield.block", 1.2); else { try { p.applyDamage(BLOW.damage, valid(f.by) ? { cause: "entityAttack", damagingEntity: f.by } : { cause: "override" }); } catch (e) { warnOnce("skeleton-splinter", e); } light(p, BLOW.burn); sound(p, "random.fizz", 1.3, 0.6); } break;
    }
    if (over) { splinters.splice(i, 1); continue; }
    for (const q of [0, 0.5]) spark(f.dim, { x: f.at.x + f.v.x * q, y: f.at.y + f.v.y * q, z: f.at.z + f.v.z * q });
    f.at = { x: f.at.x + f.v.x, y: f.at.y + f.v.y, z: f.at.z + f.v.z }; f.v.y -= BLOW.drop;
  }
  for (let i = ashes.length - 1; i >= 0; i--) { const a = ashes[i], t = now - a.t0; if (t % 2 === 0 && valid(a.e)) for (let j = 0; j < 2; j++) spark(a.e.dimension, { x: a.at.x + Math.random() - 0.5, y: a.at.y + Math.random() * Math.max(0.3, 1.8 - t * 0.12), z: a.at.z + Math.random() - 0.5 }, j ? "minecraft:lava_particle" : "minecraft:basic_flame_particle"); if (t >= 36) { ashes.splice(i, 1); try { a.e.remove(); } catch { /* */ } } }
  for (let i = flying.length - 1; i >= 0; i--) {
    const f = flying[i], gone = () => { flying.splice(i, 1); try { f.e.remove(); } catch { /* */ } };
    if (!valid(f.e) || now - f.t0 > 600) { gone(); continue; }
    if (f.still) { if (now - f.still > HURL.lies) gone(); continue; }
    const dim = f.e.dimension, n = Math.hypot(f.v.x, f.v.y, f.v.z) || 1; let wall; try { wall = dim.getBlockFromRay(f.at, { x: f.v.x / n, y: f.v.y / n, z: f.v.z / n }, { maxDistance: n + 0.2, includePassableBlocks: false, includeLiquidBlocks: false }); } catch { /* */ }
    const land = () => { f.still = now; try { f.e.setProperty("qol:still", true); } catch { /* */ } };
    if (!f.spent) {
      for (const p of world.getAllPlayers()) {
        if (!alive(p, f.e)) continue; let near = false; for (const q of [0.35, 0.7, 1]) { const x = { x: f.at.x + f.v.x * q, y: f.at.y + f.v.y * q, z: f.at.z + f.v.z * q }, l = p.location; if (Math.hypot(l.x - x.x, l.z - x.z) < 0.65 && x.y > l.y - 0.2 && x.y < l.y + 2.0) near = true; }
        if (!near) continue;
        f.spent = true; let guard = false; if (shielded(p)) try { const w = p.getViewDirection(); guard = w.x * f.v.x + w.z * f.v.z < 0; } catch { /* */ }
        sound(p, guard ? "item.shield.block" : "mob.zombie.wood", 0.8); if (!guard) { try { p.applyDamage(Math.round(HURL.damage[f.kind] * (f.hot ? M_FORCE : 1)), valid(f.by) ? { cause: "entityAttack", damagingEntity: f.by } : { cause: "override" }); } catch (e) { warnOnce("skeleton-thrown", e); } const k = minds.get(f.by?.id); if (k) { k.hitOne = true; if (k.foe?.id === p.id) opened(squadOf(k), k, p, now); } if (f.hot) light(p, 4); }
        f.v = { x: -f.v.x * 0.12, y: 0.1, z: -f.v.z * 0.12 }; break;
      }
      if (f.spent) continue;
    }
    if (wall) { try { const b = wall.block?.location, q = wall.faceLocation; if (b && q) f.at = { x: b.x + q.x, y: b.y + q.y, z: b.z + q.z }; } catch { /* */ } f.at.y += 0.08; aim(f); land(); sound(f.e, "dig.bone_block", 0.8, 1); continue; }
    f.at = { x: f.at.x + f.v.x, y: f.at.y + f.v.y, z: f.at.z + f.v.z }; f.v.y -= HURL.drop; aim(f);
  }
}
const learn = (k, blow) => { k.missed ??= {}; k.missed[blow] = k.hitOne ? 0 : Math.min(3, (k.missed[blow] ?? 0) + 1); if (!k.hitOne) k.fade = system.currentTick + FADE; k.restTo = system.currentTick + 3 + Math.random() * Math.random() * 40; };          // and a breather, mostly short, never the same: no clock
/** The others of his kind who are after the same one: what they do and where they stand. */
const squadOf = (k) => { const g = groups.get(k.foe?.id); return g?.S.includes(k) ? g.S : [k]; };          // he and those who are after the same one; the pair, the piles and the heads on legs are in no group
const groups = new Map();                                                       // foe id -> { S, G: what the group remembers }
const RANK = [3, 3, 2, 1, 0], rankOf = (m) => (hot(m) ? 4 : 0) + (RANK[m.getProperty("qol:kind")] ?? 0), ALONE = new Set(["perch", "perch_hit", "assemble", "quit", "leave"]);
/** Who is after whom, and the plan of every group: four times a second. */
export function squadStep() {
  const now = system.currentTick, by = new Map();
  for (const k of minds.values()) { if (!valid(k.m) || !valid(k.foe) || LEGGY.has(k.s) || ALONE.has(k.s) || k.load) { k.plan = undefined; continue; } const S = by.get(k.foe.id) ?? []; S.push(k); by.set(k.foe.id, S); k.kind = k.m.getProperty("qol:kind") ?? 0; k.rank = rankOf(k.m); k.hurt = share(k.m); }
  for (const id of groups.keys()) if (!by.has(id)) groups.delete(id);
  for (const [id, S] of by) { const g = groups.get(id) ?? { G: {} }; g.S = S; groups.set(id, g); const first = S.length > 1 && !g.G.since; plan(S, S[0].foe, now, g.G); if (first) { const top = S.reduce((a, b) => (b.rank > a.rank ? b : a)); if (S.some((k) => k.rank < top.rank)) sound(top.m, "mob.skeleton.say", 0.3, 1.5); } }
}
/** One of a group is dead. The one over them all: the rest go wild. */
function fell(m) { for (const { S, G } of groups.values()) { const k = S.find((q) => q.m.id === m.id); if (!k) continue; const rest = S.filter((q) => q !== k); if (!rest.length) return; G.fell = true; if (rest.every((q) => q.rank < k.rank)) { G.wild = system.currentTick + SQUAD.wild; for (const q of rest) { q.waited = Math.max(q.waited ?? 0, 80); q.restTo = 0; } sound(rest[0].m, "mob.skeleton.hurt", 0.4, 1.4); } return; } }
const calls = [];                                                               // { m, foe, at }: one has seen you, and the others hear of it a moment later
function call(m, foe) {
  try { for (const o of m.dimension.getEntities({ families: ["qol_evil_skeleton"], location: m.location, maxDistance: SQUAD.call })) { if (o.id === m.id || minds.has(o.id) || Math.abs(o.location.y - m.location.y) > 4 || calls.some((c) => c.m.id === o.id) || isLegs(o)) continue; const [a, b] = o.getProperty?.("qol:act") === ACT.heap ? SQUAD.heaps : SQUAD.wake; calls.push({ m: o, foe, at: system.currentTick + a + Math.random() * (b - a) }); } } catch { /* */ }          // the piles last: you think they are only bones
}
export function callStep() { const now = system.currentTick; for (let i = calls.length - 1; i >= 0; i--) { const c = calls[i]; if (now < c.at) continue; calls.splice(i, 1); if (alive(c.foe, c.m) && flat(c.m.location, c.foe.location).d < LOSE - 1) notice(c.m, c.foe); } }
const fellows = (k) => [...minds.values()].filter((o) => o !== k && o.foe?.id === k.foe.id && valid(o.m) && o.m.dimension.id === k.m.dimension.id);
function swing(k, B, see, age) {
  if (age === B.twice) k.cut.clear();
  const first = B.hit[0], lock = first - B.lock;
  if (age <= lock) { k.aim = { x: see.ux * see.d + (k.v?.x ?? 0) * (first - age) * 0.7, z: see.uz * see.d + (k.v?.z ?? 0) * (first - age) * 0.7 }; face(k, k.aim.x, k.aim.z, 24); }          // where you will be; then he is committed
  if (age > first - LUNGE && age <= first && k.aim && see.d > 1.2) slide(k.m, k.aim.x, k.aim.z, B.step / LUNGE);
  if (B.hit.includes(age)) { if (age === first || age === B.twice) { sound(k.m, "item.trident.throw", B === kindOf(k.m).heavy ? 0.55 : 0.9); if (B === kindOf(k.m).heavy) sound(k.m, "dig.bone_block", 0.5, 1.5); } strike(k, B); }
}
export function think(k) {
  const { m, foe } = k, now = system.currentTick, age = now - k.at, K = kindOf(m), LIGHT = K.light, HEAVY = K.heavy;
  if (!valid(m)) { minds.delete(m.id); return; }
  if (k.s === "quit") {          // his own movement, filmed by the owner: hand up beside the face, slapped down, and the swing takes him round and off
    if (age < QUIT.turn[0]) { if (age <= 10 && alive(foe, m)) { const f = flat(m.location, foe.location); face(k, f.x, f.z, 24); } try { k.yaw = m.getRotation().y; } catch { /* */ } }
    else if (k.yaw !== undefined) { const t = clamp((age - QUIT.turn[0]) / (QUIT.turn[1] - QUIT.turn[0])); try { m.setRotation({ x: 0, y: ((k.yaw + QUIT.away * t * t * (3 - 2 * t)) % 360 + 540) % 360 - 180 }); } catch { /* */ } }
    if (age === QUIT.say + 1 && armsOf(m) >= 2) try { m.setProperty("qol:arms", 1); } catch { /* */ }          // ribs he throws away too
    if (age === QUIT.say) { try { m.nameTag = QUIT.words; } catch { /* */ } sound(m, "mob.villager.no", 0.45, 1.2); sound(m, "item.trident.throw", 0.7); }
    if (age === QUIT.drop) { try { const a = (k.yaw ?? 0) * Math.PI / 180, l = m.location, [r, f] = QUIT.lands[m.getProperty("qol:kind")] ?? QUIT.lands[0]; m.dimension.spawnItem(new ItemStack("minecraft:bone", 1), { x: l.x - Math.cos(a) * r - Math.sin(a) * f, y: l.y + 0.3, z: l.z - Math.sin(a) * r + Math.cos(a) * f }); } catch (e) { warnOnce("skeleton-drop", e); } sound(m, "dig.bone_block", 0.9, 1); }
    if (age >= QUIT.end) to(k, "leave"); return;
  }
  if (k.s === "leave") { if (age === 30) try { m.nameTag = ""; } catch { /* */ }          // his words hang there a moment longer
    if (age >= QUIT.least && age % 5 === 0 && !watched(m)) { minds.delete(m.id); try { m.remove(); } catch (e) { warnOnce("skeleton-gone", e); } } return; }          // nothing brings him back, not even a blow
  if (isDancing(m) || !alive(foe, m)) { to(k, "calm"); return; }
  if (now % 20 === 0) { let have = k.act; try { have = m.getProperty("qol:act"); } catch { /* */ } if (have !== k.act || now % 400 === 0) { const ev = k.legs; k.legs = undefined; legs(k, ev); show(k, k.act); } }          // the clock in the files (120 s, for one whose script is gone) calms him: he means it still
  const see = k.see = look(k);
  if (see.d > LOSE && !(k.s === "perch" || k.s === "perch_hit")) { to(k, "calm"); return; }
  if (LEGGY.has(k.s)) { leggy(k, see, age, now); return; }
  if (k.s === "assemble") { if (age < 20 && age % 3 === 0) sound(m, "mob.skeleton.step", 0.7 + Math.random() * 0.6, 1); if (age === HEAP.end - 1) sound(m, "mob.skeleton.say", 0.5, 1); if (age >= HEAP.end) to(k, "chase"); return; }
  if (k.s === "perch" || k.s === "perch_hit") {          // on the shoulders of another
    if (age % 5 === 0 && !mountOf(m)) { to(k, "chase"); return; }          // the lower one is dead: he goes on by himself
    if (k.s === "perch") { if (age >= RIDE.again && see.d <= RIDE.reach + 0.5 && Math.abs(see.up) < 3 && open(m, foe)) to(k, "perch_hit"); return; }
    if (age <= RIDE.hit[0] - RIDE.lock) face(k, see.ux, see.uz, 24);
    if (RIDE.hit.includes(age)) { if (age === RIDE.hit[0]) sound(m, "item.trident.throw", 0.7); strike(k, RIDE); }
    if (age >= RIDE.end) to(k, "perch"); return;
  }
  if (k.s === "throw") {          // he takes his time, and turns with you until just before it goes
    if (age <= HURL.free - 2) { const t = see.d / HURL.speed * 0.7; face(k, see.ux * see.d + (k.v?.x ?? 0) * t, see.uz * see.d + (k.v?.z ?? 0) * t, 18); }
    if (age === 3) sound(m, "mob.skeleton.say", 0.4, 1.2); if (age === HURL.free) hurl(k, see); if (age >= HURL.end) to(k, "tear"); return;
  }
  if (k.s === "blow") {
    face(k, see.ux, see.uz, 10); if (age === 12) sound(m, "mob.skeleton.say", 0.35, 0.8); if (BLOW.puffs.includes(age)) puff(k, see);
    if (age >= BLOW.end) { k.blowAt = now + BLOW.again; to(k, "chase"); } return;
  }
  if (k.s === "tear") {          // his own ribs; it does not hurt
    const kind = m.getProperty("qol:kind") ?? 0, end = HURL.tear[kind], n = HURL.rip.indexOf(age); if (n >= 0 && (n === 0 || end > HURL.rip[1] + 5)) { try { m.setProperty("qol:arms", 2 + n); } catch { /* */ } sound(m, "dig.bone_block", 0.6, 1.5); sound(m, "mob.zombie.woodbreak", 1.4, 0.5); }
    if (age >= end) to(k, "chase"); return;
  }
  if (now % 10 === 0) k.load = carries(m);          // somebody on his shoulders: he only brings him to you
  if (now % 11 === 0 && (k.s === "chase" || (k.s === "stalk" && now >= k.stillTo))) sound(m, "step.gravel", 0.45 + Math.random() * 0.15, 0.7);          // the jaw over the ground: you hear him before you see him
  if (k.s === "light") { swing(k, LIGHT, see, age); if (age >= LIGHT.end) { learn(k, "light"); k.lights = (k.lights ?? 0) + 1; k.waited = k.hitOne ? 60 : 30; k.ticket = 0; k.struck = now; to(k, "stalk"); } return; }          // blood: hungrier still
  if (k.s === "up") { face(k, see.ux, see.uz, 14); const held = age - RAISE.end; if (falls(see, held, HEAVY) || held >= RAISE.wait) to(k, "down"); return; }          // you did not come: it falls all the same
  if (k.s === "down") { swing(k, HEAVY, see, age); if (age >= HEAVY.end) { learn(k, "heavy"); k.lights = 0; k.waited = 0; k.ticket = 0; k.struck = now; to(k, "stalk"); } return; }
  if (MOCKS[k.s]) {
    const R = roundOf(k), beat = age % R.end; face(k, see.ux, see.uz, 3);
    if (age && beat === 0) { if (gang(foe, m) > MOCK.free) to(k, another(k.s)); else enough(k); return; }          // and now something else
    if (R.laughs.includes(beat)) sound(m, "mob.witch.ambient", 0.5 + Math.random() * 0.1, 1.2);
    if (R.reps.includes(beat)) sound(m, "mob.skeleton.step", 0.6, 1);
    if (beat === R.thud) { sound(m, "mob.skeleton.hurt", 0.45, 1); sound(m, "dig.bone_block", 0.5, 1.6); }
    if (age % 10 === 0 && gang(foe, m) <= MOCK.free) enough(k); return;
  }
  if (k.s === "rise") { if (age >= MOCK.rise) to(k, "chase"); return; }
  const S = squadOf(k), some = S.length > 1, laughing = some ? S.filter((o) => LAUGHS.has(o.s)).length : 0;
  if (!(some && (laughing >= Math.max(1, S.length - 3) || k.ticket > now)) && !k.load && age % 10 === 5 && man(foe) && see.d <= MOCK.from && now >= (k.seriousTo ?? 0) && gang(foe, m) >= MOCK.gang && open(m, foe)) { to(k, another()); return; }
  if (k.s === "chase" && now % 20 === 0) { if (open(m, foe)) k.seen = now; else if (now - (k.seen ??= now) > LOST) { to(k, "calm"); return; } }          // behind walls for that long: you have got away
  if (throwing && hot(m) && !k.load && age % 10 === 7 && (k.s === "chase" || k.s === "stalk") && m.getProperty("qol:kind") === 1 && armsOf(m) === 0 && now >= (k.blowAt ?? 0) && see.d >= BLOW.from && see.d <= BLOW.to && Math.random() < BLOW.odds && open(m, foe) && lane(S, k, foe)) { to(k, "blow"); return; }
  if (hot(m) && now % 9 === 0) spark(m.dimension, { x: m.location.x + Math.random() * 0.6 - 0.3, y: m.location.y + 0.4 + Math.random() * 1.5, z: m.location.z + Math.random() * 0.6 - 0.3 });
  if (throwing && !k.load && age % 10 === 3 && (k.s === "chase" || k.s === "stalk") && armsOf(m) === 0 && hurls(see) && open(m, foe) && (!some || (now - (groups.get(foe.id)?.threw ?? -999) > SQUAD.gap && lane(S, k, foe)))) { if (some) groups.get(foe.id).threw = now; to(k, "throw"); return; }
  if (k.s === "chase") { if (see.d <= (k.load ? 3 : RING - 0.6) && Math.abs(see.up) < 2.5 && open(m, foe)) to(k, "stalk"); return; }
  // near: a few steps, a dead stop, a stare, and always towards you
  k.waited = (k.waited ?? 0) + 1;
  if (k.missed && now >= k.fade) { k.fade = now + FADE; for (const b in k.missed) k.missed[b] = Math.max(0, k.missed[b] - 1); }
  if (see.d > RING + 1.2 || (see.d > 4.2 && see.closing < -0.12 && age > 10) || Math.abs(see.up) > 2.5) { to(k, "chase"); return; }
  if (!k.load && age >= 6 && now % 4 === 0 && now >= (k.restTo ?? 0) && (!k.plan || k.ticket > now)) { const j = judge(see, k, K); k.last = j; if (j.pick !== "wait" && open(m, foe) && !fellows(k).some((o) => (o.s === "light" || o.s === "down") && now - o.at < 8)) { k.waited = 0; to(k, j.pick === "heavy" ? "up" : "light"); return; } }
  if (k.plan && see.d < 7) {          // his place in the group: round you at a run, his eyes on you again when he is there
    const w = way(k, see); if (w) { if (k.act !== ACT.chase) show(k, ACT.chase); k.stillTo = 0; k.moveTo = now + 8; face(k, w.far > 45 ? w.x : see.ux, w.far > 45 ? w.z : see.uz, 22); if (slide(m, w.x, w.z, k.kind === 3 ? SQUAD.crawl : SQUAD.pace)) return; k.plan = undefined; }
    else { if (k.act === ACT.chase) { show(k, ACT.stalk); k.moveTo = now + 10; } if (!k.plan.turn && see.d <= k.plan.r + 0.3) { face(k, see.ux, see.uz, 12); if (k.act !== ACT.free) show(k, ACT.free); k.stillTo = now + 4; return; } }          // not his turn: he stands there and looks at you
  }
  // two of them in one place: they spread round you, sideways, never back
  let side = 0; for (const o of fellows(k)) { const f = flat(o.m.location, m.location); if (f.d < 1.5 && Math.abs(o.m.location.y - m.location.y) < 1.5 && !mountOf(o.m)) { const t = (-f.x * see.uz + f.z * see.ux); side += (Math.abs(t) > 0.15 ? Math.sign(t) : m.id < o.m.id ? 1 : -1) * (1.6 - f.d); } }
  const tight = Math.abs(side) > 0.25, close = see.d < (k.load ? 1.5 : K.keep);
  face(k, see.ux, see.uz, now < k.stillTo ? 4 : 12);
  if (now < k.stillTo && !tight) return;
  if (k.stillTo) { k.stillTo = 0; k.moveTo = now + 20 + Math.random() * 34; k.dir = -k.dir; show(k, ACT.stalk); }
  if (!tight && (now >= k.moveTo || close)) { k.stillTo = now + (k.load && see.d > 2 ? 3 : 10 + Math.random() * 18); show(k, ACT.free); return; }          // standing still is the idle clip
  const in_ = close ? 0 : 1, turn = tight ? clamp(side, -1, 1) * (close ? 1 : 1.2) : k.dir * 0.3, gx = see.ux * in_ - see.uz * turn, gz = see.uz * in_ + see.ux * turn;
  if (!slide(m, gx, gz, K.haul)) { k.dir = -k.dir; if (now % 20 === 0 && see.d > 3) to(k, "chase"); }
}
const LEGGY = new Set(["idle", "dash", "skid", "sleep", "boo", "nod", "wake"]), rnd = ([a, b]) => a + Math.random() * (b - a);
/** The head on legs: stands about, sleeps, goes off like a shot in any direction, slides to a stop. It hurts nobody. */
function leggy(k, see, age, now) {
  const m = k.m, y = m.getRotation().y * Math.PI / 180, front = Math.acos(clamp((see.ux * -Math.sin(y) + see.uz * Math.cos(y)), -1, 1)) * 180 / Math.PI, near = see.d < LEGS.near && Math.abs(see.up) < 3;
  const free = (x, z) => { let n = 0; try { const l = m.location; for (let i = 1; i <= 7; i++) { const q = { x: l.x + x * i * 1.3, z: l.z + z * i * 1.3 }, at = (y) => m.dimension.getBlock({ x: q.x, y: Math.floor(l.y + 0.2) + y, z: q.z }), hard = (y) => { const b = at(y); return !!b && !b.isAir && !b.isLiquid; }; if (hard(1) || !(hard(0) || hard(-1) || hard(-2))) break; n = i; } } catch { /* */ } return n; };          // how far it could run that way
  const off = (x, z, n, force) => { const d = Math.hypot(x, z) || 1; let best = -1; for (const t of [0, 0.5, -0.5, 1, -1, 1.5, -1.5]) { const a = Math.atan2(z, x) + t, q = { x: Math.cos(a), z: Math.sin(a) }, v = free(q.x, q.z) - Math.abs(t); if (v > best) { best = v; k.go = q; } if (v >= 7) break; }          // the way it wants, or the nearest one that is open
    if (best < 1 && !force) { k.till = now + 20; if (k.s !== "idle") to(k, "idle"); return; }
    k.go ??= { x: x / d, z: z / d }; k.till = now + n; to(k, "dash"); }, anywhere = () => { const a = Math.random() * 2 * Math.PI; off(Math.cos(a), Math.sin(a), rnd(LEGS.dash)); };
  if (k.s === "sleep") { if (near) { to(k, "boo"); return; } if (age % 40 === 20) sound(m, "mob.skeleton.say", 0.3, 0.4); if (now >= k.till) { k.till = now + 20; to(k, "wake"); } return; }
  if (k.s === "nod") { if (near) { to(k, "boo"); return; } if (age >= LEGS.nod) to(k, "sleep"); return; }
  if (k.s === "wake") { if (age >= LEGS.nod / 2) { k.till = now + rnd(LEGS.rest); to(k, "idle"); } return; }
  if (k.s === "idle") {
    if (near) { if (front > LEGS.back) to(k, "boo"); else off(-see.ux + see.uz * (Math.random() - 0.5), -see.uz - see.ux * (Math.random() - 0.5), rnd(LEGS.dash)); return; }          // from behind it has not seen you
    if (now >= (k.till ?? 0)) { if (Math.random() < LEGS.nap && see.d > 6) { k.till = now + rnd(LEGS.sleep); to(k, "nod"); } else anywhere(); } return;
  }
  if (k.s === "dash") {
    face(k, k.go.x, k.go.z, 60); if (now % 3 === 0) sound(m, "mob.skeleton.step", 1.5 + Math.random() * 0.4, 0.8);
    if (now >= k.till || !slide(m, k.go.x, k.go.z, LEGS.speed, 1.9)) { sound(m, "step.gravel", 1.6, 1.2); to(k, "skid"); } return;
  }
  if (k.s === "skid") { if (age < 11) slide(m, k.go.x, k.go.z, LEGS.speed * 0.6 * (1 - age / 11)); if (age >= LEGS.skid) { if (Math.random() < 0.7) anywhere(); else { k.till = now + rnd(LEGS.rest); to(k, "idle"); } } return; }
  // boo: round to you in the air, eyes out, down, and the legs run before it does
  if (age < 6) face(k, see.ux, see.uz, 45);
  if (age === 14) sound(m, "dig.bone_block", 0.7, 1.4);
  if (age === 3) { sound(m, "random.pop", 0.6, 1.5); sound(m, "mob.ghast.scream", 1.9, 0.5); }
  if (age === 20 || age === 29) sound(m, "mob.skeleton.hurt", 1.6, 0.7);
  if (age >= LEGS.turn) face(k, -see.ux, -see.uz, 20);
  if (age >= LEGS.boo) { off(-see.ux, -see.uz, LEGS.flee, true); }
}
/** You are free, or you hit him: the fun is over. */
function enough(k) { const R = roundOf(k), beat = (system.currentTick - k.at) % R.end; k.seriousTo = system.currentTick + MOCK.again; k.waited = 40; to(k, R.floor && beat >= R.floor[0] && beat < R.floor[1] ? "rise" : "chase"); }
/** You have killed something with one blow. Whoever of them saw it, in front of him and in the open, may have had enough. */
export function impressed(dead, by, rnd = Math.random) {
  let n = 0;
  for (const k of [...minds.values()]) {
    try {
      const m = k.m, busy = k.s === "mock" ? (() => { const R = roundOf(k), b = (system.currentTick - k.at) % R.end; return b >= R.floor[0] - 6 && b < R.floor[1] + 14; })() : !["chase", "stalk", "dance"].includes(k.s);
      if (busy || !valid(m) || m.hasTag?.("qol_wave") || isLegs(m) || carries(m) || dead.id === m.id || m.dimension.id !== dead.dimension.id) continue;
      const f = flat(m.location, dead.location), y = m.getRotation().y * Math.PI / 180; if (f.d > QUIT.sees || Math.abs(dead.location.y - m.location.y) > 4) continue;
      if (f.d > 1 && Math.acos(clamp((f.x * -Math.sin(y) + f.z * Math.cos(y)) / f.d, -1, 1)) * 180 / Math.PI > QUIT.front) continue;
      if (!open(m, dead) || rnd() >= QUIT.chance) continue;
      k.foe = by; to(k, "quit"); n++;
    } catch (e) { warnOnce("skeleton-saw", e); }
  }
  return n;
}
export function onDeath(e) {
  const d = e.deadEntity, by = e.damageSource?.damagingEntity; let id; try { id = d?.id; } catch { return 0; }
  const fresh = !wounded.has(id); wounded.delete(id);
  if (!fresh || !minds.size || !man(by) || !valid(d) || man(d)) return 0;
  let hp = 0; try { hp = d.getComponent("minecraft:health")?.effectiveMax ?? 0; } catch { /* */ }
  return hp >= QUIT.hp ? impressed(d, by) : 0;
}
export function onWound(e) {
  const d = e.hurtEntity; if (!minds.size) return;
  try { if ((d.getComponent("minecraft:health")?.currentValue ?? 0) > 0) { if (wounded.size > 400) wounded.clear(); wounded.add(d.id); } } catch { /* */ }
}
export function notice(m, foe) { if (minds.has(m.id) || !valid(m) || exhibit(m) || isDancing(m) || !alive(foe, m)) return false; const k = { m, foe, dir: 1, waited: 0, stillTo: 0, moveTo: 0 }; minds.set(m.id, k); if (!isLegs(m)) call(m, foe); let act; try { act = m.getProperty("qol:act"); } catch { /* */ } to(k, isLegs(m) ? "idle" : act === ACT.heap ? "assemble" : mountOf(m) ? "perch" : armsOf(m) === 1 ? "tear" : "chase"); return true; }
/** A pile does not wake for everybody: you stand beside it, or you turn your back on it. */
function stirs(m, p) { const f = flat(m.location, p.location); if (Math.abs(p.location.y - m.location.y) > 3 || f.d > HEAP.back) return false; if (f.d <= HEAP.near) return true; try { const w = p.getViewDirection(); return w.x * f.x + w.z * f.z > 0.5 * f.d; } catch { return false; } }
/** The pair is born as one with a wish: here comes the other one. Once. */
function mate(m) {
  try { if (m.getProperty("qol:pair") !== true) return; m.setProperty("qol:pair", false); if (exhibit(m)) return; const r = m.dimension.spawnEntity(m.typeId, m.location, { spawnEvent: "qol:kind_3" }); if (!m.getComponent("minecraft:rideable")?.addRider(r)) warnOnce("skeleton-pair", "no seat"); else { r.triggerEvent("qol:lie"); r.setProperty("qol:act", ACT.perch); } } catch (e) { warnOnce("skeleton-pair", e); }
}
/** skeleton_gang.js tells: how near you must be before one who is busy with his own kind notices you, and who was left in the middle of a scene. */
export const stage = { deaf: () => Infinity, lost: () => false, force: () => 1 };          // force: how hard he hits, x; the waves of the zoo (zoo_waves.js) raise it
export function lookStep() {
  for (const p of world.getAllPlayers()) {
    if (system.currentTick % 100 === 0) try { for (const type of [THROWN, THROWN_HOT, ASH]) for (const e of p.dimension.getEntities({ type, location: p.location, maxDistance: 48 })) if (![...flying, ...ashes].some((f) => f.e.id === e.id)) e.remove(); } catch { /* */ }          // left over from before the world was shut
    if (!prey(p)) continue;
    let near = []; try { near = p.dimension.getEntities({ families: ["qol_evil_skeleton"], location: p.location, maxDistance: SEE }); } catch { continue; }
    for (const m of near) { mate(m); if (minds.has(m.id)) continue; if (stage.lost(m)) { try { m.setProperty("qol:act", 0); m.triggerEvent("qol:calm"); } catch { /* */ } } if (flat(m.location, p.location).d > stage.deaf(m)) continue; if (m.getProperty?.("qol:act") === ACT.heap) { if (exhibit(m)) m.triggerEvent("qol:calm"); else if (stirs(m, p) && open(m, p)) notice(m, p); continue; } if (m.getProperty?.("qol:act") === ACT.leave || m.getProperty?.("qol:act") === ACT.quit) { const k = { m, foe: p }; minds.set(m.id, k); to(k, "leave"); } else if (open(m, p)) notice(m, p); }
  }
}
/** It does not hurt. A blow only tells him where you are. */
export function onHurt(e) {
  const m = e.hurtEntity, by = e.damageSource?.damagingEntity; if (!ours(m) || !valid(m)) return;
  sound(m, "dig.bone_block", 0.8, 0.8); { const k = minds.get(m.id); if (k && man(by) && prey(by) && by.id !== k.foe?.id && (k.s === "chase" || k.s === "stalk") && flat(m.location, by.location).d < RING + 2) { k.foe = by; k.was = k.v = undefined; k.missed = {}; } }          // another one hits him from close by: then him
  if (by && by.id !== m.id && m.getProperty?.("qol:act") !== ACT.leave) notice(m, by);
  const k = minds.get(m.id); if (k && LEGGY.has(k.s) && k.s !== "boo" && man(by)) { k.foe = by; to(k, "boo"); return; } if (k && MOCKS[k.s] && man(by)) { k.foe = by; enough(k); }          // who hits him has time for him
}
export const mindOf = (m) => minds.get(m.id);
export function skeletonReset() { minds.clear(); groups.clear(); calls.length = 0; flying.length = splinters.length = ashes.length = 0; using.clear(); wounded.clear(); }
export function initEvilSkeleton() {
  world.afterEvents.entityHurt.subscribe((e) => { try { onWound(e); onHurt(e); } catch (err) { warnOnce("skeleton-hurt", err); } });
  world.afterEvents.entityDie.subscribe((e) => { const m = e.deadEntity; try { onDeath(e); } catch (err) { warnOnce("skeleton-death", err); } try { if (ours(m)) { fell(m); minds.delete(m.id); sound(m, "mob.skeleton.death", 0.55); if (hot(m)) crumble(m); } } catch { /* */ } });
  for (const [ev, on] of [["itemStartUse", true], ["itemStopUse", false], ["itemReleaseUse", false], ["itemCompleteUse", false]]) try { world.afterEvents[ev].subscribe((e) => { try { if (on && e.itemStack?.typeId !== "minecraft:shield") using.add(e.source.id); else using.delete(e.source.id); } catch { /* */ } }); } catch (err) { warnOnce("skeleton-use", err); }
  system.runInterval(timed("evil_skeleton", () => { try { lookStep(); } catch (e) { warnOnce("skeleton-look", e); } }), 10);
  system.runInterval(timed("evil_skeleton", () => { const now = system.currentTick; try { callStep(); if (now % 5 === 0) squadStep(); } catch (e) { warnOnce("skeleton-squad", e); } for (const k of [...minds.values()]) try { think(k); } catch (e) { warnOnce("skeleton-think", e); } try { flyStep(); } catch (e) { warnOnce("skeleton-fly", e); } }), 1);
}
