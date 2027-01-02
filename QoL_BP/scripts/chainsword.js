// FOR CLAUDE: read .synaptic/knowledge/game/chainsword.md first. GILGAMESH'S CHAINSWORD (2.15.0, owner 2026-12-23): "trident-like (swing or throw), joined to the player by a visible leash;
// use again after throwing = lunge to the weapon; if it already hit the ground, it flies back to you instead."  REVERSED 2.16.0 (2026-12-24 21:10): lunge only when stuck (mob or block); in the air it comes back.
// The item never leaves the hand: throwing swaps it for `qol:chainsword_out` (the chain), coming back swaps it again, so there is always exactly one. NOT TESTED IN GAME.
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce, eyeOf } from "./util.js";
import { along, edge, spells, SPELL, thrown } from "./spells.js";

export const SWORD = "qol:gilgamesh_chainsword", OUT = "qol:chainsword_out", THROWN = "qol:chainsword_thrown";
export const HILT = "qol:broken_hilt", EYED = "qol:chainsword_eyed", GLIMMER = "qol:chainsword_glimmer", AWAKE = "qol:chainsword_awake";
// THE EYE OF HUMBABA IN THE SWORD (T47, owner 2026-12-30): the same sword with an eye in the hilt. It wears like netherite, with a bar, one for each blow or throw that lands. In three stages the energy inside
// shows through the cracks; where any other weapon would break it turns for good into Humbaba's Cursed Chainsword: 15 damage, 48 blocks of chain, twice as fast (his numbers). The count is kept in the sword itself.
export const BREAKING = "qol:chainsword_breaking", BREAKS = 2031, OPENS = 677, FALLS = 1354, BLADES = [SWORD, EYED, GLIMMER, BREAKING, AWAKE], FEEDS = [EYED, GLIMMER, BREAKING], USED = "qol:used";
const FORCE = { out: 1.6, back: 1.8, chain: 24, damage: 10, lunge: 1.6 }, FREE = { out: 3.2, back: 3.6, chain: 48, damage: 15, lunge: 3.2 };
export const force = (id) => id === AWAKE ? FREE : FORCE;
/** T52: called when a swing begins, f(player): the gun comes into the hand (lasergun.js) */
export const onGrab = [];
const spent = new Set();        // he crouched to let go of the chain: until he stands up, that crouch means nothing else
export function crouchSpent(player) { if (!spent.has(player.id)) return false; if (player.isSneaking) return true; spent.delete(player.id); return false; }
export const swinging = (id) => flying.get(id)?.mode === "swing";
// THE KICK (his order, 2026-12-31): being pulled to an enemy ends an arm's length before it with a kick. It flies back, is slow and weak for a moment, and you hop away from it. What does not move (bosses) throws you back farther instead
export const KICK = { reach: 2.6, damage: 4, away: 1.7, up: 0.45, dazed: 30, back: 0.45, off: 1.3 };
export const bigTargets = [];   // for bodies far larger than their point on the floor: f(dim, at) -> { e, where(), struck(damage, player) } (humbaba.js)
export const SPEED = 1.6, BACK_SPEED = 1.8, GRAVITY = 0.03, CHAIN = 24, DAMAGE = 10, HIT_R = 1.1, LUNGE_TICKS = 40, LUNGE_SPEED = 1.6, GIVE_UP = 600;
export const SWING_HIGH = 3, SWING_G = 0.08, SWING_DRAG = 0.99, SWING_PUSH = 0.035;
export const flying = new Map();   // player id -> { e, mode: "out" | "mob" | "ground" | "back" | "lunge" | "swing", pos, vel, target, hit, t0 }

const add = (a, b, k = 1) => ({ x: a.x + b.x * k, y: a.y + b.y * k, z: a.z + b.z * k });
const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
const len = (a) => Math.hypot(a.x, a.y, a.z);
const chest = (p) => ({ x: p.location.x, y: p.location.y + 1.1, z: p.location.z });
const bag = (p) => p.getComponent("minecraft:inventory").container;
const sound = (dim, id, at, pitch = 1) => { try { dim.runCommand(`playsound ${id} @a ${at.x.toFixed(1)} ${at.y.toFixed(1)} ${at.z.toFixed(1)} 1 ${pitch}`); } catch {} };
const rotOf = (v) => ({ x: (-Math.atan2(v.y, Math.hypot(v.x, v.z)) * 180) / Math.PI, y: (Math.atan2(-v.x, v.z) * 180) / Math.PI });

// the same sword in another shape: what it has counted, its name and which blade it is go along
const read = (it, k) => { try { return it?.getDynamicProperty?.(k); } catch { return undefined; } };
export function like(it, to) {
  const n = new ItemStack(to, 1); try { const u = read(it, USED), b = to === OUT ? it.typeId : undefined; if (u !== undefined) n.setDynamicProperty(USED, u); if (b && b !== SWORD) n.setDynamicProperty("qol:blade", b); if (it.nameTag) n.nameTag = it.nameTag; if (FEEDS.includes(to) && u) wear(n, u); along(it, n); } catch (e) { warnOnce("chain-like", e); }
  return n;
}
/** Which sword it is after so many blows. */
export const stageOf = (n) => n >= BREAKS ? AWAKE : n >= FALLS ? BREAKING : n >= OPENS ? GLIMMER : EYED;
const wear = (it, n) => { try { const d = it.getComponent?.("minecraft:durability"); if (d) d.damage = Math.min(n, d.maxDurability - 1); } catch (e) { warnOnce("chain-wear", e); } };
const later = (n, f) => system.runTimeout(() => { try { f(); } catch { /* he left */ } }, n);
/** The sword in slot i (or its chain, while it is away) has now counted n blows. Returns "opens", "falls" or "breaks" when it turned into something else. */
function count(player, c, i, it, n, at) {
  const out = it.typeId === OUT, id = out ? read(it, "qol:blade") : it.typeId, next = stageOf(n);
  it.setDynamicProperty(USED, n);
  if (id !== EYED || next !== id) { try { player.dimension.spawnParticle("qol:violet", at ?? chest(player)); } catch {} }
  if (next === id) { wear(it, n); c.setItem(i, it); return undefined; }
  if (out) { it.setDynamicProperty("qol:blade", next); c.setItem(i, it); } else c.setItem(i, like(it, next));
  const say = (t) => { try { player.onScreenDisplay.setActionBar(t); } catch {} };
  if (next !== AWAKE) { sound(player.dimension, "respawn_anchor.charge", player.location, next === GLIMMER ? 0.6 : 0.45); say(next === GLIMMER ? "§5§oSomething in the hilt has opened its eye." : "§5§oThe blade is coming apart. Something inside is not."); return next === GLIMMER ? "opens" : "falls"; }
  sound(player.dimension, "random.break", player.location, 0.8);                       // any other weapon would be gone now
  later(8, () => { const l = chest(player); sound(player.dimension, "mob.warden.sonic_boom", player.location, 0.7); say("§d§lIt should have broken.");
    for (let k = 0; k < 14; k++) { const a = k / 14 * 6.283; player.dimension.spawnParticle("qol:violet", add(l, { x: Math.cos(a) * 1.4, y: Math.sin(a * 2) * 0.5, z: Math.sin(a) * 1.4 })); } });
  return "breaks";
}
/** A blow has landed with this blade: the eye in it has seen another one. */
export function fed(player, at, away = false) {
  try {
    const c = bag(player), i = away ? [...Array(c.size).keys()].find((k) => { const it = c.getItem(k); return it?.typeId === OUT && FEEDS.includes(read(it, "qol:blade")); }) : FEEDS.includes(c.getItem(player.selectedSlotIndex ?? 0)?.typeId) ? player.selectedSlotIndex ?? 0 : undefined;   // the one that struck, also when he owns two
    if (i === undefined) return undefined; const it = c.getItem(i);
    return count(player, c, i, it, (read(it, USED) ?? 0) + 1, at);
  } catch (e) { warnOnce("chain-fed", e); }
}
/** The same for a sword under the barrel of a gun (gun_melee.js): `put` sets it back in its place. It opens, cracks and breaks there as it would in the hand. */
export function fedUnder(player, it, put, at) {
  try { if (!FEEDS.includes(it?.typeId)) return undefined; return count(player, { setItem: (_, v) => put(v) }, 0, it, (read(it, USED) ?? 0) + 1, at); } catch (e) { warnOnce("chain-under", e); }
}
/** Digging wears a sword too, and the game does that alone. Its own bar is let near the count, never past it, so that the game cannot break the sword before the eye does. */
export function minded(player) {
  const c = bag(player), i = player.selectedSlotIndex ?? 0, it = c.getItem(i); if (!FEEDS.includes(it?.typeId)) return;
  const n = read(it, USED) ?? 0, d = it.getComponent?.("minecraft:durability")?.damage ?? n; if (d > n + 8) count(player, c, i, it, d);
}
// swap the first stack of `from` (the held slot first) for one `to`
export function swap(player, from, to) {
  const c = bag(player), held = player.selectedSlotIndex ?? 0;
  for (const i of [held, ...Array(c.size).keys()]) { const it = c.getItem(i); if (it?.typeId === from) { c.setItem(i, like(it, to)); return true; } }
  return false;
}
function bladeIn(player) { const c = bag(player); for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it?.typeId === OUT) { const b = read(it, "qol:blade"); return BLADES.includes(b) ? b : SWORD; } } return SWORD; }
const chainOf = (player) => { const c = bag(player); for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it?.typeId === OUT) return it; } };
export function retrieve(player) {
  const s = flying.get(player.id); flying.delete(player.id);
  try { s?.e.remove(); } catch {}
  if (swap(player, OUT, s?.blade ?? bladeIn(player))) sound(player.dimension, "item.trident.return", player.location);
}
const show = (e, blade) => { try { e.setProperty("qol:blade", Math.max(0, BLADES.indexOf(blade))); } catch (err) { warnOnce("chain-look", err); } };
export function throwSword(player, blade = SWORD) {
  if (flying.has(player.id) || !swap(player, blade, OUT)) return false;
  const SPEED = force(blade).out, S = spells(chainOf(player));
  const dir = player.getViewDirection(), pos = add(eyeOf(player), dir, 0.8), vel = { x: dir.x * SPEED, y: dir.y * SPEED, z: dir.z * SPEED };
  let e; try { e = player.dimension.spawnEntity(THROWN, pos); } catch (err) { warnOnce("chain-spawn", err); swap(player, OUT, blade); return false; }
  show(e, blade);
  flying.set(player.id, { e, blade, S, dim: player.dimension.id, mode: "out", pos, vel, hit: new Set(), t0: system.currentTick });
  sound(player.dimension, "item.trident.throw", pos, 0.8);
  return true;
}
function lunge(player, s) {
  s.mode = "lunge"; s.t0 = system.currentTick;
  sound(player.dimension, "item.trident.riptide_1", player.location);
}
// 2.16.0 (owner: "lunge right to the item, not a fixed distance", no slow falling): the player is carried to the blade itself, tick by tick; a wall stops him
const free = (dim, p) => !solid(dim, p) && !solid(dim, { x: p.x, y: p.y + 1.5, z: p.z });
function pull(player, s, short = 0) {
  const dim = player.dimension, from = player.location, goal = { x: s.pos.x, y: s.pos.y - 0.5, z: s.pos.z }, d = sub(goal, from), n = len(d);
  if (n < 0.4 + short) return false;
  const k = Math.min(1, force(s.blade).lunge / n, (n - short) / n), bits = Math.max(1, Math.ceil(n * k / 0.8)); let to, up = 0;
  for (let i = 1; i <= bits; i++) {                                   // looked at every .8 blocks: at this speed a thin wall was jumped over
    const next = add(from, d, k * i / bits); next.y += up;
    if (!free(dim, next)) { if (!up && free(dim, { ...next, y: next.y + 1 })) { up = 1; next.y += 1; } else break; }
    to = next;
  }
  if (!to) return false;
  try { player.teleport(to); } catch (e) { warnOnce("chain-lunge", e); return false; }
  return k < 1 && n * (1 - k) > short + 0.01;   // true while there is still way to go
}
const alive = (t) => { try { return !!t && t.isValid !== false && (t.getComponent("minecraft:health")?.currentValue ?? 1) > 0; } catch { return false; } };
/** how far the legs are from its flank: for a big body its box counts, not its middle */
const gapTo = (player, s) => { const c = chest(player), q = s.pos; return Math.hypot(c.x - q.x, (c.y - q.y) * 0.6, c.z - q.z); };
export function kick(player, s) {
  const t = s.target, dim = player.dimension, c = player.location, q = s.pos; let x = q.x - c.x, z = q.z - c.z, n = Math.hypot(x, z);
  if (n < 0.2) { const v = player.getViewDirection(); x = v.x; z = v.z; n = Math.hypot(x, z) || 1; } x /= n; z /= n;
  const was = t.location, foot = { x: q.x - x * 0.4, y: q.y, z: q.z - z * 0.4 };
  try { t.applyDamage(KICK.damage, { cause: "entityAttack", damagingEntity: player }); if (s.big?.e === t) s.big.struck(KICK.damage, player, q); } catch (e) { warnOnce("kick-hit", e); }
  try { t.addEffect("slowness", KICK.dazed, { amplifier: 4, showParticles: false }); t.addEffect("weakness", KICK.dazed, { amplifier: 9, showParticles: false }); } catch { /* nothing dazes it */ }
  try { t.applyKnockback({ x: x * KICK.away, z: z * KICK.away }, KICK.up); } catch { /* it does not move */ }
  const hop = (k, up) => { try { player.applyKnockback({ x: -x * k, z: -z * k }, up); } catch (e) { warnOnce("kick-hop", e); } };
  hop(KICK.back, 0.3);
  later(3, () => { if (!alive(t)) return; const l = t.location; if ((l.x - was.x) * x + (l.z - was.z) * z < 0.35) hop(KICK.off, 0.42); });          // it stood like a wall: then it is you who flies
  try { player.playAnimation("animation.qol.kick", { controller: "qol_kick", blendOutTime: 0.1 }); } catch (e) { warnOnce("kick-move", e); }
  try { dim.spawnParticle("minecraft:critical_hit_emitter", foot); } catch {} try { player.runCommand("camerashake add @s 0.4 0.2 rotational"); } catch {}
  sound(dim, "qol.gun.butt", foot, 0.7); sound(dim, "game.player.attack.strong", foot, 0.8);
}
// ROPE SWING (T12): the blade stuck in a block above you while you are falling = you hang from the chain and swing. Walk keys push, sneak lets go
// (you keep your speed and the sword comes back), use still pulls you to the blade, touching ground ends it with the blade left where it is.
export function catches(player, s) {
  if (player.isOnGround !== false || player.isSneaking || (player.getVelocity?.().y ?? 0) >= 0) return false;
  return s.pos.y - (player.location.y + 1.1) >= SWING_HIGH;
}
function grab(player, s, tick) {
  const v = player.getVelocity?.() ?? { x: 0, y: 0, z: 0 };
  s.mode = "swing"; s.t0 = tick; s.v = { x: v.x, y: v.y, z: v.z }; s.rope = Math.min(force(s.blade).chain, len(sub(chest(player), s.pos)));
  sound(player.dimension, "item.trident.return", player.location, 0.6);
  for (const f of onGrab) { try { f(player); } catch (e) { warnOnce("chain-grab", e); } }
}
function letGo(player, s) {
  spent.add(player.id);
  const v = s.v;
  retrieve(player);
  try { player.applyKnockback({ x: v.x * 1.2, z: v.z * 1.2 }, Math.max(0.3, v.y + 0.3)); } catch (e) { warnOnce("chain-letgo", e); }
}
function swing(player, s) {
  if (player.isSneaking) return letGo(player, s);
  const dim = player.dimension, v = s.v;
  if (!solid(dim, s.pos) && !solid(dim, add(s.pos, s.vel, 0.4))) { s.mode = "out"; s.vel = { x: 0, y: 0, z: 0 }; return; }   // the block it was in is gone
  let push = { x: 0, y: 0 }; try { push = player.inputInfo.getMovementVector(); } catch {}
  const look = player.getViewDirection(), n = Math.hypot(look.x, look.z) || 1, fx = look.x / n, fz = look.z / n;
  v.x = (v.x + (fx * push.y + fz * push.x) * SWING_PUSH) * SWING_DRAG;   // push.y is forward, push.x is left
  v.z = (v.z + (fz * push.y - fx * push.x) * SWING_PUSH) * SWING_DRAG;
  v.y = (v.y - SWING_G) * SWING_DRAG;
  const c = chest(player), next = add(c, v), d = sub(next, s.pos), r = len(d);
  if (r > s.rope) {                                       // the chain is taut: stay on the circle and lose the speed that pulls outward
    const u = { x: d.x / r, y: d.y / r, z: d.z / r }, out = Math.max(0, v.x * u.x + v.y * u.y + v.z * u.z);
    Object.assign(next, add(s.pos, u, s.rope)); v.x -= u.x * out; v.y -= u.y * out; v.z -= u.z * out;
  }
  const feet = { x: next.x, y: next.y - 1.1, z: next.z };
  if (v.y <= 0 && solid(dim, feet)) { s.mode = "ground"; return; }          // landed
  if (!free(dim, feet)) { v.x *= -0.3; v.z *= -0.3; v.y = Math.min(v.y, 0) * 0.3; return; }   // a wall: bounce off it
  try { player.teleport(feet); } catch (e) { warnOnce("chain-swing", e); s.mode = "ground"; }
}
/** The item was used. Returns what happened. */
export function use(player, id) {
  if (BLADES.includes(id)) return throwSword(player, id) ? "thrown" : "no";
  if (id !== OUT) return "no";
  const s = flying.get(player.id);
  if (!s) { retrieve(player); return "restored"; }   // the world was reloaded, or the chain was picked up again
  // 2.16.0 (owner): stuck in a block or a mob = it pulls you there; still in the air = it comes back
  if (s.mode === "ground" || s.mode === "mob" || s.mode === "swing") { lunge(player, s); return "lunge"; }
  if (s.mode === "out") { s.mode = "back"; s.hit.clear(); return "back"; }
  return "busy";
}

function victim(dim, at, player, s) {
  for (const f of bigTargets) { const b = f(dim, at); if (b && !s.hit.has(b.e.id)) { s.big = b; return b.e; } }
  let list = []; try { list = dim.getEntities({ location: { x: at.x, y: at.y - 0.8, z: at.z }, maxDistance: HIT_R }); } catch {}
  return list.find((t) => t.id !== player.id && !s.hit.has(t.id) && !["minecraft:item", "minecraft:xp_orb", THROWN].includes(t.typeId) && !t.typeId.startsWith("qol:laser") && !t.getComponent("minecraft:is_tamed"));
}
function strike(player, t, s) {
  s.hit.add(t.id);
  const S = s.S ?? {}, n = force(s.blade).damage + edge(S, t); try { t.applyDamage(n, { cause: "entityAttack", damagingEntity: player }); if (s.big?.e === t) s.big.struck(n, player, s.pos); } catch (e) { warnOnce("chain-hit", e); }
  if (s.big?.e !== t) thrown(S, t, s.vel);
  if (FEEDS.includes(s.blade)) { const w = fed(player, s.pos, true); if (w) { s.blade = { opens: GLIMMER, falls: BREAKING, breaks: AWAKE }[w]; show(s.e, s.blade); } } else if (s.blade === AWAKE) try { player.dimension.spawnParticle("qol:violet", s.pos); } catch {}
}
const solid = (dim, p) => { try { const b = dim.getBlock({ x: Math.floor(p.x), y: Math.floor(p.y), z: Math.floor(p.z) }); return !!b && !b.isAir && !b.isLiquid; } catch { return false; } };
function fly(player, dim, s) {
  s.vel.y -= GRAVITY;
  const steps = Math.max(1, Math.ceil(len(s.vel) / 0.4));
  for (let i = 0; i < steps; i++) {
    const next = add(s.pos, s.vel, 1 / steps);
    if (solid(dim, next)) { s.mode = "ground"; sound(dim, "item.trident.hit_ground", s.pos); return; }
    s.pos = next;
    const t = victim(dim, s.pos, player, s);
    if (t) { strike(player, t, s); s.mode = "mob"; s.target = t; sound(dim, "item.trident.hit", s.pos); return; }
  }
  if (len(sub(s.pos, chest(player))) > force(s.blade).chain) { s.vel.x = 0; s.vel.z = 0; s.vel.y = Math.min(s.vel.y, 0); }   // end of the chain: it drops
}
const heart = (s) => { const w = s.big?.e === s.target ? s.big.where() : undefined, l = s.target.location; return w ?? { x: l.x, y: l.y + 1, z: l.z }; };
export function step(player, s, tick) {
  const dim = player.dimension;
  if (s.mode === "ground" && catches(player, s)) grab(player, s, tick);
  if (s.dim !== dim.id || !s.e.isValid || tick - s.t0 > GIVE_UP || len(sub(s.pos, chest(player))) > force(s.blade).chain * 2) return retrieve(player);
  if (s.mode === "out") fly(player, dim, s);
  else if (s.mode === "mob") {
    if (s.target?.isValid) s.pos = heart(s);
    else { s.mode = "out"; s.target = undefined; s.vel = { x: 0, y: 0, z: 0 }; }   // whatever it was in died: it falls
  } else if (s.mode === "back") {
    const d = sub(chest(player), s.pos), n = len(d), BACK_SPEED = force(s.blade).back * (1 + SPELL.back * (s.S?.loyalty ?? 0));
    if (n <= BACK_SPEED) return retrieve(player);
    s.vel = { x: (d.x / n) * BACK_SPEED, y: (d.y / n) * BACK_SPEED, z: (d.z / n) * BACK_SPEED };
    const from = s.pos, bits = Math.ceil(BACK_SPEED / 1.8), way = s.vel;            // looked at every 1.8 blocks: Humbaba's comes back so fast that it passed over whoever stood between
    for (let i = 1; i <= bits; i++) { s.pos = add(from, way, i / bits); const t = victim(dim, s.pos, player, s); if (t) strike(player, t, s); }
  } else if (s.mode === "swing") {
    swing(player, s);
    if (flying.get(player.id) !== s) return;
  } else if (s.mode === "lunge") {
    if (s.target?.isValid) s.pos = heart(s);
    const enemy = alive(s.target);
    if (enemy && gapTo(player, s) <= KICK.reach) { kick(player, s); return retrieve(player); }
    if (tick - s.t0 > LUNGE_TICKS || !pull(player, s, enemy ? KICK.reach - 1 : 0)) { if (enemy && gapTo(player, s) <= KICK.reach + 0.6) kick(player, s); return retrieve(player); }
  }
  try { s.e.teleport(s.pos, { rotation: rotOf(s.mode === "back" ? { x: -s.vel.x, y: -s.vel.y, z: -s.vel.z } : s.vel) }); } catch {}
  if (tick % 2 === 0) { leash(dim, chest(player), s.pos); if (s.blade === AWAKE || (s.blade === BREAKING && tick % 4 === 0) || (s.blade === GLIMMER && tick % 8 === 0)) try { dim.spawnParticle("qol:violet", s.pos); } catch {} }
}
// the visible chain: links from the player to the blade
export function leash(dim, a, b) {
  const d = sub(b, a), n = Math.min(80, Math.ceil(len(d) / 0.45));
  for (let i = 1; i < n; i++) { try { dim.spawnParticle("qol:chain_link", add(a, d, i / n)); } catch {} }
}
export function chainswordTick(tick) {
  const players = world.getAllPlayers();
  for (const p of players) { const s = flying.get(p.id); if (s) { try { step(p, s, tick); } catch (e) { warnOnce("chain-step", e); retrieve(p); } } }
  if (tick % 20 === 0) for (const p of players) { try { minded(p); } catch (e) { warnOnce("chain-minded", e); } }
  if (tick % 100 === 0) {   // blades nobody owns (reload, the owner left)
    const owned = new Set([...flying.values()].map((s) => s.e.id));
    for (const id of new Set(players.map((p) => p.dimension))) { try { for (const e of id.getEntities({ type: THROWN })) if (!owned.has(e.id)) e.remove(); } catch {} }
  }
}
export function chainswordForget(id) { spent.delete(id); const s = flying.get(id); flying.delete(id); try { s?.e.remove(); } catch {} }
export function giveChain(player, id, n = 1) { try { const left = bag(player).addItem(new ItemStack(id, n)); if (left) player.dimension.spawnItem(left, player.location); return true; } catch (e) { warnOnce("give-chain", e); return false; } }
/** For trying them out: every stage, the third ten blows before its end. */
export function giveEyes(player) {
  try { for (const [id, n] of [[EYED, 0], [GLIMMER, OPENS], [BREAKING, BREAKS - 10], [AWAKE, 0]]) { const it = new ItemStack(id, 1); if (n) { it.setDynamicProperty(USED, n); wear(it, n); } bag(player).addItem(it); } return true; } catch (e) { warnOnce("give-eyes", e); return false; }
}
export function initChainsword() {
  world.afterEvents.itemUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (BLADES.includes(id) || id === OUT) use(ev.source, id); } catch (e) { warnOnce("chain-use", e); } });
  world.afterEvents.entityHitEntity.subscribe((ev) => { try { const p = ev.damagingEntity; if (p?.typeId !== "minecraft:player") return; const id = bag(p).getItem(p.selectedSlotIndex ?? 0)?.typeId; if (FEEDS.includes(id)) { const l = ev.hitEntity.location; fed(p, { x: l.x, y: l.y + 1, z: l.z }); } } catch (e) { warnOnce("chain-feed", e); } });
}
