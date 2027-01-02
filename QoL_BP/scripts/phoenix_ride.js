// THE BLACK PHOENIX UNDER A RIDER (T64; the owner, 2027-01-01, 22:24 and 22:27). On the ground the game's own riding; in the air everything here, as with the Gigatitan (gigatitan.js): its riding controls are off and the server gives it its speed every tick.
// It glides exactly as a player with an elytra does, a little better. JUMP beats the wings: the first pair, then the second; each of the two blows is half of what a rocket gives an elytra. Held down, it goes on beating. From the ground the same button takes off.
// USE (its own reins): a tap bites, hard, and has to be timed; held, the mouth stays open and takes hold of the first thing it meets, which hardly hurts, and carries it away for as long as you like. With something in the beak a tap CHEWS it, and after the second time it slips away; another long press lets it go (23:19). Players too, and they get free by crouching (23:23); the bite still spares them. Taming, reins and the buttons themselves: mounts.js. NOT TESTED IN GAME.
import { system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { gripped } from "./thirdview.js";
import { BEAK, SADDLE } from "./phoenix_ride_data.js";
export const PHOENIX = "qol:black_phoenix", PHOENIX_REINS = "qol:phoenix_reins";
export const FLAP = 26, BLOWS = [[3, 9], [12, 18]];          // ticks of one beat (tools/ares/phoenix.py: FLAP), and when each pair of wings strikes down
export const QUICK = 1.12, ROCKET = 1.67;          // a little quicker than an elytra; blocks a tick towards which a rocket pulls
const PULL = 1 - 0.68 ** (1 / 6);          // so much of the way to there is made in a tick of a blow: what comes out of its six ticks is half of what a rocket gives (phoenix_ride_test.mjs measures it)
export const BITE = 28, GRIP = 1, CHEW = 12, CHEWS = 2, HOLD = 7, STRIKE = 5, EVERY = 14, HUGE = 260;          // damage of the bite, of the grab; ticks after which a tap is a grab; from the tap to the snap; between two bites; what has more health than this it cannot lift
const GAPE = 3.1;          // blocks: how far round the beak the mouth reaches. Where the beak is: phoenix_ride_data.js, from the drawing
const flying = new Map(), mouths = new Map(), heldJump = new Set();          // mount id ->
const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };
const riderOf = (p) => { try { return p.getComponent("minecraft:riding")?.entityRidingOn?.id; } catch { return undefined; } };
const set = (m, k, v) => { try { m.setProperty(k, v); } catch (e) { warnOnce("phoenix-" + k, e); } };
const sound = (m, id, pitch, volume = 2) => { try { m.dimension.playSound(id, m.location, { pitch, volume }); } catch {} };
/** One tick of an elytra, as the game itself reckons it, with a little less drag. v, look: blocks a tick, a direction of length 1 */
export function wind(v, look) {
  let { x, y, z } = v; const flat = Math.hypot(look.x, look.z), speed = Math.hypot(x, z), c = flat * flat, up = Math.asin(Math.max(-1, Math.min(1, look.y)));
  y += -0.08 + c * 0.06; if (y < 0 && flat > 0.001) { const d = y * -0.1 * c; x += look.x * d / flat; y += d; z += look.z * d / flat; }
  if (up > 0 && flat > 0.001) { const d = speed * Math.sin(up) * 0.04; x -= look.x * d / flat; z -= look.z * d / flat; y += d * 3.2; }
  if (flat > 0.001) { x += (look.x / flat * speed - x) * 0.1; z += (look.z / flat * speed - z) * 0.1; } return { x: x * 0.992, y: y * 0.98, z: z * 0.992 };
}
/** and one tick of a blow */
export function blow(v, look) { const k = ROCKET * QUICK, f = (a, l) => a + (l * k - a) * PULL + l * 0.03; return { x: f(v.x, look.x), y: f(v.y, look.y), z: f(v.z, look.z) }; }
export const aloft = (m) => flying.has(m?.id);
function beat(f) { f.t = 0; show(f, "qol:beat", 1); }          // the clip goes round and round as long as this stays 1: nothing starts anew between two beats
// On his phone the jump button also got him off (his test, 2027-01-02). The bird says now that it can jump (can_power_jump), as the mantis does; and who falls off within half a second of a press, without crouching, is set back
const pressed = new Map(), rode = new Map(), BACK = 10;
export const riding = (p, m) => rode.set(p.id, { m, at: system.currentTick });
/** the bird he sat on a moment ago */
export function lately(p) { const r = rode.get(p.id); return r && system.currentTick - r.at <= BACK && valid(r.m) ? r.m : undefined; }
export function seat(m, p) { try { if (p.isSneaking || riderOf(p) !== undefined) return false; m.getComponent("minecraft:rideable")?.addRider(p); return true; } catch (e) { warnOnce("phoenix-seat", e); return false; } }
const slipped = (f) => valid(f.p) && valid(f.m) && system.currentTick - (pressed.get(f.p.id) ?? -99) <= BACK && seat(f.m, f.p);
/** the jump button, pressed or let go */
export function flapKey(m, p, down) {
  if (!down) { heldJump.delete(p.id); return; } heldJump.add(p.id); pressed.set(p.id, system.currentTick); const f = flying.get(m.id);
  if (f) { if (f.t === undefined) beat(f); else if (f.t > BLOWS[0][1]) f.more = true; return; }
  let d = { x: 0, y: 0, z: 1 }; try { d = p.getViewDirection(); } catch {} const n = Math.hypot(d.x, d.z) || 1, ground = m.isOnGround !== false; try { m.triggerEvent("qol:open"); } catch (e) { warnOnce("phoenix-open", e); return; }
  const g = { m, p, age: 0, v: { x: d.x / n * 0.45, y: ground ? 0.55 : 0.1, z: d.z / n * 0.45 } }; flying.set(m.id, g); beat(g);
}
function shut(f) { flying.delete(f.m.id); try { f.m.triggerEvent("qol:shut"); } catch (e) { warnOnce("phoenix-shut", e); } for (const k of ["qol:beat", "qol:bank", "qol:climb", "qol:dive"]) set(f.m, k, 0); }
/** a world that was closed in mid-air */
export function mendPhoenix(m) { try { if (m.getProperty("qol:wings") === true && !flying.has(m.id)) m.triggerEvent("qol:shut"); } catch {} }
const whole = (v, most) => Math.max(-most, Math.min(most, Math.round(v)));
function show(f, k, v) { if (f[k] === v) return; f[k] = v; set(f.m, k, v); }
/** @returns why the flight is over, or nothing */
function over(f) { const { m, p } = f; if (!valid(p) || riderOf(p) !== m.id) return "rider"; if (f.age > 12 && m.isOnGround === true && f.v.y < 0.1) return "ground"; if (m.isInWater === true) return "water"; try { if (m.dimension.getBlock(m.location)) return; } catch {} return "unloaded"; }
function fly(f, drift) {
  const { m, p } = f, why = over(f); if (why === "rider" && slipped(f)) return; if (why) { shut(f); if (why === "rider") drift?.(p); if (why === "ground") { sound(m, "mob.ravager.step", 0.7); sound(m, "mob.phantom.flap", 0.5); } return; }
  const look = p.getViewDirection(), at = m.location; f.age++;
  if (f.at) { const went = Math.hypot(at.x - f.at.x, at.y - f.at.y, at.z - f.at.z), due = Math.hypot(f.v.x, f.v.y, f.v.z); f.stuck = went < due * 0.3 && due > 0.3 ? (f.stuck ?? 0) + 1 : 0; if (f.stuck > 3) f.v = { x: f.v.x * 0.5, y: f.v.y * 0.7, z: f.v.z * 0.5 }; } f.at = { ...at };          // against a wall it loses what it had
  f.v = wind(f.v, look); if (f.t !== undefined) {
    if (BLOWS.some(([a, b]) => f.t >= a && f.t < b)) f.v = blow(f.v, look); for (const [i, [a]] of BLOWS.entries()) if (f.t === a) { sound(m, "mob.enderdragon.flap", i ? 0.95 : 0.8, 2.4); if (f.age < 14) for (let k = 0; k < 10; k++) try { m.dimension.spawnParticle("minecraft:basic_smoke_particle", { x: at.x + (Math.random() - 0.5) * 8, y: at.y + 0.3, z: at.z + (Math.random() - 0.5) * 8 }); } catch {} }
    if (++f.t >= FLAP) { f.t = undefined; if (f.more || heldJump.has(p.id)) { f.more = false; beat(f); } else show(f, "qol:beat", 0); } }
  m.clearVelocity(); m.applyImpulse(f.v);
  const want = p.getRotation().y, have = m.getRotation().y, d = ((want - have + 540) % 360) - 180, step = Math.max(-9, Math.min(9, d * 0.35)); if (Math.abs(d) > 1) m.setRotation({ x: 0, y: have + step });
  f.lean = (f.lean ?? 0) + (step * 6 - (f.lean ?? 0)) * 0.2; const flat = Math.hypot(f.v.x, f.v.z), up = Math.atan2(f.v.y, flat) * 180 / Math.PI; show(f, "qol:bank", whole(-f.lean, 50)); show(f, "qol:climb", whole(up * 0.8, 65)); for (const [k, n] of [["cs", "qol:climb"], ["ls", "qol:bank"]]) f[k] = (f[k] ?? 0) + (f[n] - (f[k] ?? 0)) * 0.33;          // as softly as the game shows it
  show(f, "qol:dive", f.t === undefined ? whole(Math.max(0, -up - 12) * 2.6, 100) : 0);
}
// ---- the mouth
/** where the middle of the beak is, as it is drawn: stretched down, or holding something. Turned with the body, and with how steeply it flies and how far it leans */
export function beak(m, how = "down") {
  let yaw = 0; try { yaw = m.getRotation().y; } catch {} const f = flying.get(m.id), [go, up] = !f ? BEAK[how].foot : f.t === undefined ? BEAK[how].air : BEAK[how].beat[Math.min(f.t, FLAP - 1)], c = (f?.cs ?? 0) * Math.PI / 180, l = (f?.ls ?? 0) * Math.PI / 180, a = yaw * Math.PI / 180;
  const u = up * Math.cos(l), side = -up * Math.sin(l), x = go * Math.cos(c) - u * Math.sin(c) + SADDLE[2] * -1, y = go * Math.sin(c) + u * Math.cos(c) + SADDLE[1]; return { x: m.location.x - Math.sin(a) * x - Math.cos(a) * side, y: m.location.y + y, z: m.location.z + Math.cos(a) * x - Math.sin(a) * side };
}
const mid = (e) => { const l = e.location; try { const h = e.getHeadLocation(); return { x: l.x, y: (l.y + h.y) / 2, z: l.z }; } catch { return l; } };
function near(m, r, spare) { const q = beak(m); try { return m.dimension.getEntities({ location: { ...q, y: q.y - 1 }, maxDistance: r + 3 }).filter((e) => !spare(e, m) && !String(e.typeId).startsWith("qol:phoenix_egg")).map((e) => ({ e, l: mid(e) })).map((o) => ({ ...o, d: Math.hypot(o.l.x - q.x, (o.l.y - q.y) * 0.8, o.l.z - q.z) })).filter((o) => o.d < r).sort((a, b) => a.d - b.d).map((o) => o.e); } catch { return []; } }
const isPlayer = (e) => e?.typeId === "minecraft:player", mode = (p) => { try { return String(p.getGameMode?.() ?? "survival").toLowerCase(); } catch { return "survival"; } }, bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
/** whom the open mouth takes: what the bite takes, and any other player who is not in creative or has not just slipped out of it */
const grabs = (o, spare) => (e, m) => isPlayer(e) ? e.id === o.p?.id || /creative|spectator/.test(mode(e)) || (o.free?.[e.id] ?? 0) > system.currentTick || riderOf(e) !== undefined : spare(e, m);
const health = (e) => { try { return e.getComponent("minecraft:health")?.effectiveMax ?? 20; } catch { return 20; } };
function drop(o, far = false) { const v = o.prey; o.prey = undefined; set(o.m, "qol:maw", 0); if (!valid(v)) return; try { const f = flying.get(o.m.id); v.clearVelocity(); if (f) v.applyImpulse({ x: f.v.x * (far ? 1 : 0.5), y: Math.min(0, f.v.y), z: f.v.z * (far ? 1 : 0.5) }); } catch {} }
/** the use button, pressed */
export function gape(m, p) { const o = mouths.get(m.id) ?? { m, last: -99 }; o.p = p; mouths.set(m.id, o); o.down = system.currentTick; }
/** and let go. Empty beak: a tap was a bite, a long press a try to take hold. Full: a tap chews; a long press has let go already, while it was held */
export function snap(m, p) { const o = mouths.get(m.id); if (!o || o.down === undefined) return; const long = system.currentTick - o.down >= HOLD; o.down = undefined; if (long) { if (!o.prey) set(m, "qol:maw", 0); return; } if (o.prey) chew(o); else bite(m, p); }
function chew(o) { const now = system.currentTick; if (now - o.last < EVERY) return; o.last = now; o.munch = now + STRIKE; try { o.m.playAnimation("animation.qol_ares_phoenix.chew", { controller: "qol_phoenix_bite", blendOutTime: 0.1 }); } catch (e) { warnOnce("phoenix-chew", e); } }
export function bite(m, p) {
  const o = mouths.get(m.id) ?? { m, last: -99 }; mouths.set(m.id, o); o.p = p; const now = system.currentTick; if (now - o.last < EVERY || o.prey) return false; o.last = now; o.snap = now + STRIKE;
  try { m.playAnimation("animation.qol_ares_phoenix.bite", { controller: "qol_phoenix_bite", blendOutTime: 0.1 }); } catch (e) { warnOnce("phoenix-bite", e); } sound(m, "mob.phantom.bite", 0.5, 2.5); return true;
}
function jaws(o, now, spare) {
  const { m } = o; if (!valid(m)) { mouths.delete(m.id); return; } const ridden = valid(o.p) && riderOf(o.p) === m.id;
  if (o.snap !== undefined && now >= o.snap) { o.snap = undefined; sound(m, "mob.evocation_fangs.attack", 0.6, 2); for (const v of near(m, GAPE, spare).slice(0, 4)) try { v.applyDamage(BITE, { cause: "entityAttack", damagingEntity: m }); m.dimension.spawnParticle("qol:gore", mid(v)); } catch (e) { warnOnce("phoenix-teeth", e); } }
  if (o.munch !== undefined && now >= o.munch) {
    o.munch = undefined; const v = o.prey; if (valid(v)) { sound(m, "mob.phantom.bite", 0.55, 2.5); sound(m, "dig.bone_block", 0.6, 1.5); try { v.applyDamage(CHEW, { cause: "entityAttack", damagingEntity: m }); for (let i = 0; i < 3; i++) m.dimension.spawnParticle("qol:gore", mid(v)); } catch (e) { warnOnce("phoenix-teeth", e); } o.chewed = (o.chewed ?? 0) + 1; if (o.chewed >= CHEWS) { drop(o); try { o.p.onScreenDisplay.setActionBar("§7It slips out of the beak."); } catch {} } }
  }
  if (!ridden) { if (o.prey) drop(o); if (o.down !== undefined) { o.down = undefined; set(m, "qol:maw", 0); } return; }
  if (o.down !== undefined && o.prey && now - o.down >= HOLD) { o.down = undefined; drop(o, true); sound(m, "mob.phantom.idle", 0.8); return; }
  if (o.down !== undefined && !o.prey && now - o.down >= HOLD) {
    if (now - o.down === HOLD) { set(m, "qol:maw", 1); sound(m, "mob.phantom.idle", 0.6); }
    const v = near(m, GAPE + 0.4, grabs(o, spare)).find((e) => health(e) <= HUGE); if (v) { o.prey = v; o.chewed = 0; o.down = undefined; set(m, "qol:maw", 2); try { v.applyDamage(GRIP, { cause: "entityAttack", damagingEntity: m }); } catch {} sound(m, "mob.phantom.bite", 0.8, 2); if (isPlayer(v)) bar(v, "§7It has you. §fCrouch§7 to get free."); } }
  if (o.prey) { const v = o.prey; if (!valid(v) || v.dimension.id !== m.dimension.id) { o.prey = undefined; set(m, "qol:maw", 0); return; } if (isPlayer(v)) { let down = false; try { down = v.isSneaking; } catch {} if (down || health(v) <= 0) { (o.free ??= {})[v.id] = now + 40; drop(o); bar(o.p, "§7He has wriggled free."); return; } gripped(v); if (now % 30 === 0) bar(v, "§7Crouch to get free."); } const q = beak(m, "grip"), f = flying.get(m.id); let h = 1; try { h = Math.max(0.3, v.getHeadLocation().y - v.location.y); } catch {} try { v.teleport({ x: q.x + (f?.v.x ?? 0), y: q.y - h * 0.62 + (f?.v.y ?? 0), z: q.z + (f?.v.z ?? 0) }, { keepVelocity: false }); } catch (e) { warnOnce("phoenix-carry", e); drop(o); } }
}
export const carries = (m) => mouths.get(m?.id)?.prey;
/** every tick. drift: lets down softly who got off in the air; spare: whom it never touches (both from mounts.js) */
export function phoenixStep(drift, spare) { for (const f of [...flying.values()]) { if (!valid(f.m)) { flying.delete(f.m.id); drift?.(f.p); continue; } try { fly(f, drift); } catch (e) { warnOnce("phoenix-fly", e); shut(f); } } const now = system.currentTick; for (const o of [...mouths.values()]) try { jaws(o, now, spare); } catch (e) { warnOnce("phoenix-jaws", e); } }
