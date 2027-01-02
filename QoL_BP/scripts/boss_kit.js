// THE BOSS KIT: everything about a boss fight that is not one certain boss. humbaba.js was the first; how to make the next: .synaptic/knowledge/building/boss-pipeline.md
//   const K = bossKit({ family, bodies, joints, limb, flesh, gone, moves, temper, harm, reach, on: {...} })
//   bodies   the generated <boss>_data.js: every move tick by tick, with the joints. Nobody types a hit box by hand
//   limb     what strikes: name -> [[joint, joint, radius], ...]          flesh   what can be struck: [joint, joint, radius, part]          gone   body -> Set of parts it has not
//   moves    body -> name -> { at: [near, far] blocks, w weight, cd ticks, cost breath, heavy, far, stretch, soft, any, behind,
//              aim: how far before you a leap lands, strikes: in place of the drawn ones, again: ticks until the same blow may hit again, lock: ticks before the blow at which he stops turning,
//              fit: { d, by } blocks at which it lands and how far he shifts for that in a tick,
//              danger: [from, to] ticks at which it catches or crushes when no drawn blow says so (only the lab reads it),
//              hands: he aims until the end of the clip (something is thrown), round: { turn, room } for blows to his back, go/for: he is slid away, then: { p, move } what follows }
//              STRINGS: to: the stance a blow ends in, from: the stance it begins in (then it is never chosen from standing). link: goes on, ender: finishes, stop: lets go. At every joint he asks again how far you are }
//   temper   body -> { think: [a, b], ring, pace, turn, breath, rest: [a, b], on, lead, stand, mix: { p, light } }
//   on       own(f, p) -> true: it moves itself in this tick (between two moves), cue(f, move, name), event(f, what, power), during(f, p, move), ended(f, p, move) -> true if handled, change(f), lost(f), hurt(f, part, at), broken(f, part, at), swing(f, strike, at, first), step(f, at, joint), tired(f), favour(f, move, its row, what he sees, player) -> factor on its weight, 0 never, rage(f), slam(f, at, r), bit(f, p), stage(f, a) -> true if the tick is done
// temper also: prowl: how often he circles with the "run" gait, strings: [[how many blows before the end, share], ...], heft: blocks a tick he can gain or lose in a tick (weight), run: pace of the clip "run", for when you are far
// also: feet: body -> joints that make steps; fury: how much less he thinks when nearly spent; rage: the share of health at which he roars once
// S.late: { lock, turn, step, stretch }: he decides late. He turns with you until `lock` ticks before the blow, goes on turning at `turn` of his speed while it falls, and shifts by at most `step` blocks a tick so that it falls where you are (needs acts.reach, from the exporter)
// S.heft (0 to 1): no boss gets past armour (his word, 2026-12-31). He hits a suited player harder instead, and the armour does its full work on that: with t the share the suit lets through, t ** heft of the plain blow is felt. Better armour always means less. 1 or none: the same blow for everybody. acts.skid: how he stops when he has been running
// S.share: { body: share of its health one limb can take }, on.lose(f, part, at) -> true when a limb is lost and a new body stands there
// with S.late also: temper.cancel (how often a blow runs straight into the next one instead of a recovery), temper.charge (faster still when you are far), S.topple { r, keep } (who stands on a pillar has it knocked out from under him; keep: blocks that are never broken), S.guard { ticks, through } (a heavy blow throws a raised shield down)
// S.hurl { from: { body: [moves] }, gap, p }, on.hurl(f, tip, power): whom no limb can reach (high up, down a hole, far off) gets something thrown out of the swing of one of these moves
// S.trample { r, after, every, hurt, force }: who stands between his feet for `after` ticks is kicked out from there
// S.ruth { base, step, cap, rage, heal }: the dial of his blows. The first of a string at base times the drawn speed, each one after it `step` faster, up to cap; `rage` more as his health goes. acts.q marks the clips that can. temper.ruth may say it differently for a body
// S.limbs: beasts and arrows hurt single limbs too
// S.learn: true: he learns how you dodge (boss_habit.js): leans to your side, prefers late blows for who jumps at once, goes after who backs away
// S.earn { ticks, near, every, soft, brace }: OPENINGS ARE EARNED. A heavy blow that somebody within `near` of its reach got out of leaves him bent and panting for `ticks`, and soft: a blow then counts `soft` times. While a blow of his is on its way he is braced: it counts only `brace`. So whoever only stands there and hits loses against whoever steps aside and then hits
// S.counter: who is hit while he himself is swinging (12 ticks) is caught open: so many times the blow. The other half of S.earn
// S.combo { window, step, cap } and S.sets { body: { move: { to: [moves], slow, p } } }: CHAINS (his word, 2026-12-31: a light blow or a lone grab never kills a full, best armoured player; falling for a whole chain does). A move that HITS a player and stands in S.sets opens the next: he is slowed for `slow` ticks and one of `to`, whichever reaches, follows at once instead of the recovery. Each further hit within `window` ticks counts `step` more, up to `cap`; what is done to somebody in his hand keeps the count it began with. Out of the way of any one link: over, and the great ones then leave him bent (S.earn). K.links(f, p): how many so far. K.scored(f, p, move): for a hit that comes from something thrown
// S.crowd: so much tougher for each further player near him (0.65: two do 1.2 times the work of one). K.worth(f) is all three together; bosses that count for themselves multiply with it, the others wear it as the game's own Resistance
// S.own: he counts his health himself (the entity takes no damage: on.hurt gets how much and from whom). S.lap, S.hind, S.gap: how near is "against his belly", "at his back", "far away", for bodies of another size
// A fight f: stage "fight" is the only one in which he thinks; everything else belongs to the boss's own file. mode: think, act, glide. NOT TESTED IN GAME.
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { gripped } from "./thirdview.js";
import { habits } from "./boss_habit.js";
import { weights, draw, note, near as nearest, mix, turn, angle } from "./boss_brain.js";
import { BODIES_OF_LIMBS } from "./lasers.js";
import { wound as deal } from "./gun_damage.js";
import { bayonet } from "./gun_melee.js";
/** A body that looks the right way from its first moment. Spawned first and turned afterwards, the game leaves the trunk where it was and swings it round half a second later: Ares turned on his chains (his film, 2027-01-02) */
export const born = (dim, id, loc, yaw) => { try { return dim.spawnEntity(id, loc, { initialRotation: ((yaw + 540) % 360) - 180 }); } catch { return dim.spawnEntity(id, loc); } };

export const rnd = (a, b) => a + Math.random() * (b - a), alive = (e) => { try { return !!e && e.isValid; } catch { return false; } };
export const xyz = (v) => ({ x: v[0], y: v[1], z: v[2] });
export const cmd = (dim, c) => { try { return dim.runCommand(c); } catch (e) { warnOnce("boss-cmd", e); } };
export const set = (e, k, v) => { try { e.setProperty(k, v); } catch (x) { warnOnce("boss-prop", x); } };
export const say = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
export const sound = (f, id, at, pitch = 1, volume = 2) => { try { f.dim.playSound(id, at, { pitch, volume }); } catch {} };
export const dust = (f, id, at) => { try { f.dim.spawnParticle(id, at); } catch {} };
export const shake = (f, at, how, secs = 0.3, r = 26) => cmd(f.dim, `camerashake add @a[x=${at.x.toFixed(1)},y=${at.y.toFixed(1)},z=${at.z.toFixed(1)},r=${r}] ${how} ${secs} positional`);
export const later = (f, ticks, fn) => f.q.push({ at: f.clock + ticks, fn });
export const health = (p) => { try { return p.getComponent("minecraft:health")?.currentValue ?? 0; } catch { return 0; } };
export const fair = (p) => { try { const m = String(p.getGameMode?.() ?? "survival").toLowerCase(); return m !== "creative" && m !== "spectator" && health(p) > 0; } catch { return true; } };
export const around = (f, r) => { try { return world.getAllPlayers().filter((p) => p.dimension.id === f.dim.id && Math.hypot(p.location.x - f.base.x, p.location.z - f.base.z) < r && Math.abs(p.location.y - f.base.y) < 26); } catch { return []; } };
/** Whom he may strike: the players near him and any beast that has hurt him in the last half minute (f.grudge), or whoever f.foes() names (then he leaves the players alone: the zoo's court). */
export const prey = (f, r) => f.foes ? f.foes().filter((e) => alive(e) && e.dimension.id === f.dim.id && Math.hypot(e.location.x - f.base.x, e.location.z - f.base.z) < r) : f.grudge?.size ? [...around(f, r), ...angered(f, r)] : around(f, r);
const angered = (f, r) => { const out = []; for (const [k, g] of f.grudge) { if (!alive(g.e) || f.clock > g.until) { f.grudge.delete(k); continue; } const l = g.e.location; if (g.e.dimension.id === f.dim.id && Math.hypot(l.x - f.base.x, l.z - f.base.z) < r) out.push(g.e); } return out; };
export const solid = (dim, p) => { try { const b = dim.getBlock({ x: Math.floor(p.x), y: Math.floor(p.y), z: Math.floor(p.z) }); return !!b && !b.isAir && !b.isLiquid; } catch { return true; } };
/** From the drawing (x to one side, front is -z) into the world. */
const place = (x, y, z, l, c, s) => [l.x - x * c + z * s, l.y + y, l.z - x * s - z * c];
export const at = (f, x, y, z) => xyz(place(x, y, z, f.loc, Math.cos(f.yaw * Math.PI / 180), Math.sin(f.yaw * Math.PI / 180)));
export const facing = (f, p) => Math.atan2(-(p.x - f.loc.x), p.z - f.loc.z) * 180 / Math.PI;
export function white(f, out = 0.6) { for (const p of around(f, 40)) { try { p.camera.fade({ fadeColor: { red: 1, green: 1, blue: 1 }, fadeTime: { fadeInTime: 0, holdTime: 0.08, fadeOutTime: out } }); } catch {} } }
export function push(f, r, k) { for (const p of prey(f, 40)) { const dx = p.location.x - f.loc.x, dz = p.location.z - f.loc.z, d = Math.hypot(dx, dz) || 1; if (d < r) try { p.applyKnockback({ x: dx / d * k, z: dz / d * k }, 0.35); } catch {} } }
/** Lightning for the eye only: it hurts nobody, burns nothing, and is gone. Whoever stands near is covered first; what shall lie there goes through `spill`. */
export function bolt(f, p) {
  for (const q of around({ dim: f.dim, base: p }, 14)) try { q.addEffect("resistance", 24, { amplifier: 4, showParticles: false }); q.addEffect("fire_resistance", 80, { amplifier: 0, showParticles: false }); for (const t of [2, 6, 14, 24]) later(f, t, () => { if (alive(q)) q.extinguishFire?.(); }); } catch (e) { warnOnce("boss-cover", e); }
  try { f.dim.spawnEntity("minecraft:lightning_bolt", p); } catch (e) { warnOnce("boss-bolt", e); }
  shake(f, p, 0.6, 0.5, 40); const x = Math.floor(p.x), y = Math.floor(p.y), z = Math.floor(p.z);
  for (const t of [1, 3, 8, 11, 20]) later(f, t, () => cmd(f.dim, `fill ${x - 3} ${y - 2} ${z - 3} ${x + 3} ${y + 3} ${z + 3} air replace fire`));
}
const EDGE = { wooden_sword: 5, golden_sword: 5, stone_sword: 6, copper_sword: 6, iron_sword: 7, diamond_sword: 8, netherite_sword: 9, wooden_axe: 4, golden_axe: 4, stone_axe: 5, copper_axe: 5, iron_axe: 6, diamond_axe: 7, netherite_axe: 8, trident: 9, mace: 6, "qol:tantalum_sword": 11, "qol:tantalum_axe": 10, "qol:gilgamesh_chainsword": 10, "qol:chainsword_eyed": 10, "qol:chainsword_glimmer": 10, "qol:chainsword_awake": 15 };
export function sharp(item) {
  if (!item) return 1; let s = 0; try { s = item.getComponent("minecraft:enchantable")?.getEnchantment("sharpness")?.level ?? 0; } catch {}
  return (EDGE[item.typeId.replace("minecraft:", "")] ?? 1) + s * 1.25;
}
const held = (p) => { try { const it = p.getComponent("minecraft:equippable")?.getEquipment("Mainhand"); return /^qol:(laser_(gun|shotgun|rifle)|postal)/.test(it?.typeId ?? "") ? bayonet(p) ?? it : it; } catch { return undefined; } };   // a gun strikes with what is under its barrel
const eye = (p) => { const h = p.getHeadLocation(); return [h.x, h.y, h.z]; }, look = (p) => { const v = p.getViewDirection(); return [v.x, v.y, v.z]; };
const RIVAL = 2;          // boss against boss, or nobody would watch to the end
const isPlayer = (p) => p.typeId === "minecraft:player";
/** Beasts are of every size: how far from its middle one still touches it. */
const girth = (p) => { if (isPlayer(p)) return 0.34; try { return Math.max(0.34, Math.min(2.2, p.getAABB().extent.x)); } catch { return 0.7; } };
const hitBox = (p) => { if (!isPlayer(p)) { const l = p.location; let h = 1.8; try { h = Math.max(0.8, p.getHeadLocation().y - l.y); } catch {} return [[l.x, l.y + 0.2, l.z], [l.x, l.y + h, l.z]]; } const l = p.location, h = p.isSneaking ? 1.3 : 1.65; return [[l.x, l.y + 0.2, l.z], [l.x, l.y + h, l.z]]; };

/** Things that fall out in the very moment of a bolt: [place, id]. Lightning and its fire destroy what lies there, so each is watched until the fire is out: put out if it burns, laid down again if it is gone and nobody near has it. */
export function spill(f, list) {
  const has = (id) => { let n = 0; for (const p of around({ dim: f.dim, base: list[0][0] }, 12)) try { const c = p.getComponent("minecraft:inventory").container; for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it?.typeId === id) n += it.amount; } } catch {} return n; };
  const drop = (g, up) => { try { g.e = f.dim.spawnItem(new ItemStack(g.id, 1), g.p); g.e.clearVelocity?.(); if (up) g.e.applyImpulse?.({ x: rnd(-0.05, 0.05), y: 0.32, z: rnd(-0.05, 0.05) }); } catch (x) { warnOnce("boss-spill", x); } };
  for (const [p, id] of list) {
    const g = { id, p: { ...p }, had: has(id) }; drop(g, true);
    for (const t of [1, 2, 3, 4, 6, 8, 10, 12, 15, 18, 22]) later(f, t, () => { if (g.done) return; if (g.e && g.e.isValid !== false) { try { g.p = { ...(g.e.location ?? g.p) }; g.e.extinguishFire?.(); } catch {} return; } if (has(id) > g.had) { g.done = true; return; } drop(g, false); });
  }
}

const PLATES = { helmet: 0, chestplate: 1, leggings: 2, boots: 3 }, METAL = { leather: [1, 3, 2, 1], copper: [2, 4, 3, 1], golden: [2, 5, 3, 1], chainmail: [2, 5, 4, 1], iron: [2, 6, 5, 2], diamond: [3, 8, 6, 3], netherite: [3, 8, 6, 3], turtle: [2, 0, 0, 0], martian_exo: [3, 8, 6, 3] };
/** The share of a blow that his suit lets through, as Bedrock reckons it: 4 % off for each point of armour, then 4 % off for each level of Protection. */
export function through(p) {
  let points = 0, levels = 0; try { const q = p.getComponent("minecraft:equippable"); for (const s of ["Head", "Chest", "Legs", "Feet"]) { const it = q?.getEquipment(s); if (!it) continue; const [, m, w] = /^(?:minecraft|qol):([a-z_]+)_(helmet|chestplate|leggings|boots)$/.exec(it.typeId) ?? []; points += METAL[m]?.[PLATES[w]] ?? 0; try { levels += it.getComponent("minecraft:enchantable")?.getEnchantment("protection")?.level ?? 0; } catch {} } } catch (e) { warnOnce("boss-suit", e); }
  return (1 - 0.04 * Math.min(20, points)) * (1 - 0.04 * Math.min(20, levels));
}

export function bossKit(S) {
  const { bodies: BODIES, joints: N, limb: LIMB, flesh: FLESH, moves: MOVES, temper: TEMPER } = S, on = S.on ?? {}, HAND = S.hand ?? 4, fights = new Map(), fleshOf = (f) => Array.isArray(FLESH) ? FLESH : FLESH[f.ph] ?? [];          // one list for all bodies, or one for each
  const act = (f) => BODIES[f.ph].acts[f.act], moveOf = (f) => MOVES[f.ph]?.[f.move];

  // ---- his body
  function setAct(f, name) {
    const a = BODIES[f.ph].acts[name]; if (!a) { warnOnce("boss-act", name); return; }
    f.act = name; f.t = 0; f.hits = new Set(); f.said = new Set(); f.sub = 0; if (S.ruth) { const q = a.q && f.mode === "act" ? tempo(f) : 1, k = Math.round(q * 10); f.tempo = k / 10; if (f.paced !== k && (a.q || f.paced !== 10)) { f.paced = k; set(f.e, "qol:pace", k); } } set(f.e, "qol:act", a.i);
  }
  /** How fast this blow goes: the first is there to be read, and then he does not let go. */
  const stride = (f, p) => beastly(f, p) ? S.ruth.step2 ?? S.late.step : S.late.step;
  const beastly = (f, p = f.quarry) => !!S.ruth && !!p && !isPlayer(p);          // against beasts nothing holds him back; against people a blow can be read and stepped out of
  function tempo(f) { const r = beastly(f) ? S.ruth.beast ?? S.ruth : TEMPER[f.ph].ruth ?? S.ruth, v = vigour(f); return Math.min(r.cap, r.base + r.step * (f.combo ?? 0) + r.rage * (v < 0.5 ? 1 : v < 0.75 ? 0.5 : 0)); }
  /** Where the joints are now, in the world, from the clip that plays and its tick. */
  function pose(f, t = f.t, loc = f.loc, yaw = f.yaw) {
    const a = act(f), j = a?.j; if (!j) return undefined; const M = f.memo ??= []; for (const m of M) if (m.a === a && m.t === t && m.yaw === yaw && m.x === loc.x && m.y === loc.y && m.z === loc.z && m.g === f.looks) return m.out;          // asked several times a tick
    const turned = S.gaze?.acts[f.act] && f.looks ? f.looks * S.gaze.most * Math.PI / 180 : 0; const rows = j.length / (N * 3); let k = (a.loop ? t % a.n : Math.min(t, a.n - 1)) / 2; k = Math.min(k, rows - 1); const i = Math.floor(k), w = k - i, r = Math.min(rows - 1, i + 1), c = Math.cos(yaw * Math.PI / 180), s = Math.sin(yaw * Math.PI / 180), out = [];
    const v = (row, q) => (j.charCodeAt(row * N * 3 + q) - 0x100) / 25 - 20;
    for (let q = 0; q < N * 3; q += 3) {
      let x = v(i, q) * (1 - w) + v(r, q) * w, z = v(i, q + 2) * (1 - w) + v(r, q + 2) * w; if (turned && S.gaze.joints.includes(q / 3)) { const g = S.gaze.from * 3, x0 = v(i, g) * (1 - w) + v(r, g) * w, z0 = v(i, g + 2) * (1 - w) + v(r, g + 2) * w, C = Math.cos(turned), D = Math.sin(turned); [x, z] = [x0 + (x - x0) * C - (z - z0) * D, z0 + (x - x0) * D + (z - z0) * C]; }          // the head is where he points it, and there it bites
      out.push(place(x, v(i, q + 1) * (1 - w) + v(r, q + 1) * w, z, loc, c, s));
    }
    M.unshift({ a, t, yaw, g: f.looks, x: loc.x, y: loc.y, z: loc.z, out }); if (M.length > 3) M.length = 3; return out;
  }
  /** The same way, bent where his ground ends and where something stands in the middle of it. */
  function bend(f, vx, vz) {
    const b = f.base, out = Math.hypot(f.loc.x + vx - b.x, f.loc.z + vz - b.z);
    if (out > f.reach && out > Math.hypot(f.loc.x - b.x, f.loc.z - b.z)) {          // the edge of his ground: along it, never dead against it
      const x = f.loc.x - b.x, z = f.loc.z - b.z, d = Math.hypot(x, z) || 1, k = (vx * x + vz * z) / (d * d); vx -= x * (k + 0.004 / d); vz -= z * (k + 0.004 / d); if (Math.hypot(vx, vz) < 0.02) vx = vz = 0;
    }
    if (f.box) { const x = f.loc.x + vx - b.x, z = f.loc.z + vz - b.z; if (Math.abs(x) > f.box.x && x * vx > 0) vx = 0; if (Math.abs(z) > f.box.z && z * vz > 0) vz = 0; }          // a court has corners
    for (const o of f.posts) {                                                     // something stands on his ground: he goes round it, not into it
      const x = f.loc.x - o.x, z = f.loc.z - o.z, d = Math.hypot(x, z) || 1, n = Math.hypot(x + vx, z + vz);
      if (n < o.r && n < d) { const k = (vx * x + vz * z) / (d * d), tx = vx - x * k, tz = vz - z * k, t = Math.hypot(tx, tz), go = Math.hypot(vx, vz); if (t > 0.01) { vx = tx / t * go; vz = tz / t * go; } else { vx = -z / d * go; vz = x / d * go; } }
    }
    return [vx, vz];
  }
  /** One tick of going: vx, vz in blocks. The game moves him, so it looks smooth; if it does not obey, he is carried instead. */
  function drive(f, vx, vz) {
    const e = f.e; if (f.shove) { vx += f.shove.x; vz += f.shove.z; } [vx, vz] = bend(f, vx, vz);          // f.shove: something else pushes him, blocks a tick, on top of his own will
    const v = Math.hypot(vx, vz);
    try {
      if (f.carried) {
        const to = { x: f.loc.x + vx, y: f.loc.y, z: f.loc.z + vz };
        if (v > 0.001 && !solid(f.dim, { x: to.x + Math.sign(vx) * 0.8, y: to.y + 1.2, z: to.z + Math.sign(vz) * 0.8 })) e.teleport(to, { rotation: { x: 0, y: f.yaw } }); else if (v > 0.001 || f.yaw !== f.shown) e.setRotation({ x: 0, y: f.yaw });
      } else {
        e.setRotation({ x: 0, y: f.yaw });
        if (v > 0.001 || f.moving) { const g = e.getVelocity(); e.clearVelocity(); e.applyImpulse({ x: vx, y: Math.min(0, g.y), z: vz }); }
      }
    } catch (x) { warnOnce("boss-drive", x); f.carried = true; }
    f.shown = f.yaw; f.moving = v > 0.001; f.want = (f.want ?? 0) + v;
    if (f.want > 2) {
      const gone = Math.hypot(f.loc.x - (f.from?.x ?? f.loc.x), f.loc.z - (f.from?.z ?? f.loc.z)), wall = () => solid(f.dim, { x: f.loc.x + Math.sign(vx) * 1.1, y: f.loc.y + 1.2, z: f.loc.z }) || solid(f.dim, { x: f.loc.x, y: f.loc.y + 1.2, z: f.loc.z + Math.sign(vz) * 1.1 });
      if (f.from && gone < 0.3 && !f.carried && !wall()) { if (++f.stuck >= 2) f.carried = true; } else f.stuck = 0; f.want = 0; f.from = { ...f.loc };
    }
    return [vx, vz];
  }
  function body(f, ph, name, loc = f.loc, kept = undefined) {          // kept: one that stands there already, from before the world was closed
    const old = f.e; f.ph = ph; f.loc = { ...loc };
    f.e = kept ?? born(f.dim, BODIES[ph].id, loc, f.yaw); if (!kept) try { f.e.teleport(loc, { rotation: { x: 0, y: f.yaw } }); } catch {}
    for (const t of f.tags ?? []) try { f.e.addTag(t); } catch {}
    if (old && alive(old)) { try { old.remove(); } catch {} }
    f.carried = f.carried ?? false; f.coat = f.paced = f.leaned = f.heaved_ = f.lookd = undefined; f.rate = 1; f.stuck = 0; f.want = 0; f.from = undefined; setAct(f, name); return f.e;
  }
  const extra = (f, kind, name, loc, ticks) => { try { const e = born(f.dim, BODIES[kind].id, loc, f.yaw); e.teleport(loc, { rotation: { x: 0, y: f.yaw } }); set(e, "qol:act", BODIES[kind].acts[name].i); f.more.push({ e, until: f.clock + ticks }); return e; } catch (x) { warnOnce("boss-extra", x); } };
  // ---- learning, and what a blow of yours is worth just now
  const LASTS = {}, blowsOf = (f, m = MOVES[f.ph]?.[f.move], n = f.move) => LASTS[f.ph + n] ??= ((q, h) => { const B = q?.danger ? [q.danger] : q?.strikes?.length ? q.strikes : h ?? []; return B.length ? [Math.min(...B.map((b) => b[0])), Math.max(...B.map((b) => b[1]))] : [0, -1]; })(m, BODIES[f.ph].acts[n]?.hit), habit = (f) => f.habit ??= habits();
  const winding = (f) => f.mode === "act" && !!f.move && f.act === f.move && f.t <= blowsOf(f)[1], company = (f) => f.crowded ??= (f.foes ? prey(f, 40) : around(f, 40)).filter(isPlayer).length;
  const bared = (f) => f.stage === "fight" && f.bare > f.clock;
  function worth(f) { const E = S.earn, n = S.crowd ? company(f) : 1; return (E ? bared(f) ? E.soft : winding(f) ? E.brace : 1 : 1) / (1 + (S.crowd ?? 0) * Math.max(0, n - 1)); }
  /** Every tick of a fight: he watches what you do about his blows, and what his missing costs him. */
  function study(f, p) {
    if (f.clock % 20 === 0) f.crowded = undefined;
    if (!S.own && (S.earn || S.crowd) && f.clock % 10 === 0) { const l = Math.min(3, Math.round((1 - Math.min(1, worth(f))) / 0.2)); if (l > 0) try { f.e.addEffect("resistance", 11, { amplifier: l - 1, showParticles: false }); } catch {} }          // the game reckons his health: then its own Resistance, a fifth a step
    if (f.mode !== "act" || !f.move || f.act !== f.move) { f.wound_ = undefined; return; } const m = MOVES[f.ph][f.move], [a, b] = blowsOf(f); if (b < 0) return;
    if (p && S.learn) { const H = habit(f), l = p.location; if (f.wound_ !== f.beganAt) { f.wound_ = f.beganAt; if (isPlayer(p)) H.wind(p.id, l, facing(f, l)); } if (f.t < a) H.move(p.id, l, f.t); else if (f.t === a + 1 && f.toldAt !== f.beganAt) { f.toldAt = f.beganAt; H.blow(p.id, l, a, f.landed); } }
    if (S.earn && m.heavy && !m.grab && p && f.t > b && !f.landed && f.earnt !== f.beganAt && f.clock > (f.mem.earnAt ?? 0)) { f.earnt = f.beganAt; const s = see(f, p); if (s.d < m.at[1] + (m.stretch ?? 0) + S.earn.near) { f.mem.earnAt = f.clock + S.earn.every; f.owes = S.earn.ticks; f.bare = f.clock + (BODIES[f.ph].acts[f.act].n - f.t) + S.earn.ticks; on.bared?.(f, p); } }
  }

  // ---- chains
  const links = (f, p) => { const c = f.linked_?.get(p.id); return c && f.clock - c.at <= (S.combo?.window ?? 0) ? c.n : 0; };
  const ramp = (f, p) => !S.combo || !isPlayer(p) ? 1 : Math.min(S.combo.cap, 1 + S.combo.step * (f.held?.p === p || f.linked_?.get(p.id)?.by === f.beganAt ? Math.max(0, links(f, p) - 1) : links(f, p)));
  /** each MOVE is one link, however often it hits */
  function count(f, p) { if (!S.combo || !isPlayer(p)) return; const M = f.linked_ ??= new Map(), c = M.get(p.id), n = links(f, p); M.set(p.id, { n: f.held?.p === p || n && c.by === f.beganAt ? Math.max(1, n) : n + 1, at: f.clock, by: f.beganAt }); if (f.held?.p !== p && f.act === f.move) scored(f, p, f.move); }
  function scored(f, p, name) { const q = S.sets?.[f.ph]?.[name]; if (!q || f.stage !== "fight" || !isPlayer(p) || f.owed && f.owed.by === f.beganAt && f.owed.name === name) return; f.owed = { p, q, name, at: f.clock, by: f.beganAt, sure: Math.random() < (q.p ?? 0.85) }; if (q.slow) try { p.addEffect("slowness", q.slow, { amplifier: 2, showParticles: false }); } catch {} }
  /** The blow that hit has opened the next one. true: it begins now */
  function follow(f) {
    const o = f.owed; if (!o) return false; if (f.clock - o.at > 34 || !alive(o.p) || !fair(o.p) || f.held || !o.sure) { f.owed = undefined; return false; }
    if (f.mode === "act" && f.move === o.name && f.act === o.name && f.t < Math.max(blowsOf(f)[1] + 3, 0)) return false; if (f.mode === "act" && f.move && f.move !== o.name) { f.owed = undefined; return false; }
    const s = see(f, o.p), can = o.q.to.filter((k) => { const m = MOVES[f.ph][k]; return m && BODIES[f.ph].acts[k] && s.d > m.at[0] - 1.6 && s.d < m.at[1] + 1.4 && (on.favour?.(f, k, m, s, o.p) ?? 1) > 0; });
    if (!can.length) return false; if (Math.abs(s.a) > 55) { swivel(f, facing(f, o.p.location), TEMPER[f.ph].turn * 1.3); return false; }
    f.owed = undefined; f.target = o.p.id; f.until = f.clock + 120; if (S.phrase) { f.phrase = Math.max(f.phrase ?? 0, (f.blows ?? 0) + 3); f.settle = 0; } const k = can[Math.floor(Math.random() * can.length)]; begin(f, k); f.mem.breath = Math.max(1, f.mem.breath); f.chain_ = (f.chain_ ?? 0) + 1; on.chained?.(f, o.name, k, o.p); return true;
  }

  function start(dim, base, opts = {}) {
    const f = { dim, base, id: opts.id, yaw: opts.yaw ?? 0, loc: { ...base }, clock: 0, q: [], more: [], mem: {}, stage: opts.stage ?? "wait", reach: opts.reach ?? S.reach, posts: opts.posts ?? (opts.post ? [{ x: base.x, z: base.z, r: opts.post }] : []), box: opts.box, foes: opts.foes, tags: opts.tags, parts: {}, alone: 0, song: undefined, hurtBy: new Map(), back: 0, away: 0, shots: 0 };
    fights.set(opts.id ?? `here${dim.id}`, f); return f;
  }
  function drop(f) { for (const m of f.more) if (alive(m.e)) try { m.e.remove(); } catch {} if (alive(f.e)) try { f.e.remove(); } catch {} freeHeld(f); for (const [k, v] of fights) if (v === f) fights.delete(k); }
  function ready(f) { f.stage = "fight"; f.mode = "think"; f.wait = 24; f.mem = { breath: TEMPER[f.ph].breath, broken: new Set() }; f.parts = {}; f.back = f.away = f.shots = f.under = 0; f.runs = f.prowl = f.tired = f.rev = false; f.revAt = f.legsAt = undefined; f.drift = f.move = f.vx = f.vz = undefined; f.spin = f.dull = f.tilt = 0; f.pivot = false; f.glued = f.flee = 0; f.air = []; f.stuckOn = undefined; setAct(f, "idle"); }          // a new body remembers nothing of the last one

  /** He is heavy: the turn begins slowly and does not stop at once. */
  function swivel(f, to, max) { const want = Math.max(-max, Math.min(max, angle(f.yaw, to) * 0.8)), k = max / (S.sway ?? 3); f.spin = (f.spin ?? 0) + Math.max(-k, Math.min(k, want - (f.spin ?? 0))); f.yaw += f.spin; }
  /** He goes where his body points: he turns first and gathers speed as he comes about; what lies behind him he reaches backwards. Speed comes and goes by his own weight, never at once. */
  function steer(f, vx, vz) {
    const T = TEMPER[f.ph], h = T.heft ?? 9, w = Math.hypot(vx, vz), D = 180 / Math.PI; let off = 0, go = 0; if (f.vx === undefined) f.sp = 0;
    if (w > 0.001) { const way = Math.atan2(-vx, vz) * D, wish = Math.abs(angle(f.yaw, way)) > (f.rev ? 95 : 125); if (wish !== !!f.rev && f.clock - (f.revAt ?? -99) > 16) { f.rev = wish; f.revAt = f.clock; }
      const back = !!f.rev, d = back ? angle(f.yaw + 180, way) : angle(f.yaw, way); off = Math.max(-18, Math.min(18, d)); go = back ? -Math.min(w, T.pace) : w * Math.max(0.12, Math.cos((d - off) / D)); }
    f.sp += Math.max(-h, Math.min(h, go - f.sp)); const y = (f.yaw + off) / D; [f.vx, f.vz] = drive(f, -Math.sin(y) * f.sp, Math.cos(y) * f.sp); const real = Math.hypot(f.vx, f.vz); if (real < Math.abs(f.sp)) f.sp = Math.sign(f.sp) * real;
  }
  const LEGS = { walk: 1, back: 1, trot: 1, run: 1, turn_r: 1, turn_l: 1 };
  /** Which legs, and how fast: always as fast as he really goes. Turning on the spot is walking too (feet stand S.tread blocks from his middle), going backwards has its own clip, and running begins once he has the speed for it. */
  function gait(f, vx, vz, hurry) {
    const A = BODIES[f.ph].acts, v = Math.hypot(vx, vz), turn = Math.abs(angle(f.yawBefore ?? f.yaw, f.yaw)) * Math.PI / 180 * (S.tread ?? 1), all = Math.hypot(v, turn), y = f.yaw * Math.PI / 180, on = vz * Math.cos(y) - vx * Math.sin(y);
    const spin = angle(f.yawBefore ?? f.yaw, f.yaw), round = f.act === "turn_r" || f.act === "turn_l", pivot = !!A.turn_r && v < (A.walk.pace ?? 2) / 20 * (A.walk.lean && Math.abs(spin) > A.walk.lean * 2 ? 0.8 : round ? 0.45 : 0.3) && Math.abs(spin) > (round ? 0.5 : 1.1);          // a turn on the spot has a clip in which the planted foot stays where it is
    const a = pivot ? spin > 0 ? "turn_r" : "turn_l" : all < (f.act === "idle" ? 0.035 : 0.015) ? "idle" : hurry && A.run && v > A.run.pace / 20 * (f.act === "run" ? 0.3 : 0.5) && (!A.trot || v > A.run.pace / 20 * (f.act === "run" ? 0.5 : 0.66)) ? "run" : A.back && v > 0.02 && on < v * (f.act === "back" ? 0 : -0.35) ? "back" : A.trot && v > (A.walk.pace ?? 2) / 20 * (f.act === "trot" ? 1.15 : 1.45) ? "trot" : "walk";          // acts.trot: a third gait between the two, so that nobody gallops in slow motion
    const swap = f.act !== a && (a === "idle" || !(f.act in LEGS) || f.clock - (f.legsAt ?? -99) > (pivot && !round ? 3 : 11)), b = swap ? a : f.act; if (swap) { setAct(f, a); f.legsAt = f.clock; } if (b === "idle") { f.rate = 1; return; }          // he keeps to a gait for half a second: a heavy one does not dither
    const pace = Math.max(3, Math.min(20, Math.round((A[b].turns ? Math.abs(spin) / A[b].turns : all / ((A[b].pace ?? 2) / 20)) * 10))); f.rate = pace / 10; if (f.paced !== pace) { f.paced = pace; set(f.e, "qol:pace", pace); }
    if (A[b].lean) { const to = Math.max(-1.3, Math.min(1.3, spin / (A[b].lean * f.rate))); f.tilt = swap ? 0 : (f.tilt ?? 0) + (to - (f.tilt ?? 0)) * (b === "walk" ? 0.2 : b === "trot" ? 0.35 : 0.6); const l = Math.round(f.tilt * 10); if (f.leaned !== l) { f.leaned = l; set(f.e, "qol:lean", l); } }          // into the bend, and the feet with it
    if (S.surge) { const to = Math.max(-1, Math.min(1, ((f.sp ?? 0) - (f.spWas ?? 0)) / ((TEMPER[f.ph].heft ?? 0.03) * 0.8))); f.spWas = f.sp ?? 0; f.heave = (f.heave ?? 0) + (to - (f.heave ?? 0)) * 0.3; const l = Math.round(f.heave * 10); if (f.heaved_ !== l) { f.heaved_ = l; set(f.e, "qol:surge", l); } }          // S.surge: starting he comes up in front, braking all that is heavy goes on without him
  }
  // ---- what he sees
  /** He aims at where you will be, not at where you are. Who keeps running in one circle is met; who turns back in time is not. */
  const ahead = (f, p, ticks) => { const v = f.pace?.id === p.id ? f.pace : { x: 0, z: 0 }, k = ticks * TEMPER[f.ph].lead; return { x: p.location.x + v.x * k, z: p.location.z + v.z * k }; };
  /** S.gaze { from, joints, most, acts }: the head follows you, whatever the rest of him does: -1 to 1 of `most` degrees, on the property qol:gaze */
  function gazing(f, p) { const a = p ? angle(f.yaw, facing(f, p.location)) : 0, to = Math.abs(a) > 130 ? 0 : Math.max(-1, Math.min(1, a / S.gaze.most)); f.looks = (f.looks ?? 0) + Math.max(-0.09, Math.min(0.09, (to - (f.looks ?? 0)) * 0.3)); const l = Math.round(f.looks * 20); f.looks = Math.abs(f.looks) < 0.01 ? 0 : f.looks; if (f.lookd !== l) { f.lookd = l; set(f.e, "qol:gaze", l); } }
  function watch(f, p) { const l = p.location, w = f.pace; if (w?.id !== p.id) { f.pace = { id: p.id, x: 0, z: 0, l: { ...l } }; return; } const dx = l.x - w.l.x, dz = l.z - w.l.z, j = Math.hypot(dx, dz) > 1 ? 0 : 1; w.x += (dx * j - w.x) * 0.25; w.z += (dz * j - w.z) * 0.25; w.l = { ...l }; if (S.guard) f.guard = Math.max(0, Math.min(60, (f.guard ?? 0) + (shielded(f, p) ? 1 : -1))); }
  function see(f, p) {
    const l = p.location, d = Math.hypot(l.x - f.loc.x, l.z - f.loc.z), a = angle(f.yaw, facing(f, l));
    const up = l.y - f.loc.y; return { d, a, behind: Math.abs(a) > 115 && f.back > 22, under: f.under > 40, up, away: f.away > 60 || f.shots >= 3, guard: (f.guard ?? 0) > 14, perch: S.topple && up > 2.2 && perched(f, p) };
  }
  /** He stands on a pillar: solid under his feet, air on at least three sides of it. -> the column */
  function perched(f, p) {
    const x = Math.floor(p.location.x), y = Math.floor(p.location.y - 0.1), z = Math.floor(p.location.z); if (f.perchAt === f.clock) return f.perch; f.perchAt = f.clock; f.perch = undefined; if (y - f.loc.y > 24) return undefined;
    for (const [i, j] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) if (Math.abs(x + i + 0.5 - p.location.x) < 0.85 && Math.abs(z + j + 0.5 - p.location.z) < 0.85 && solid(f.dim, { x: x + i, y, z: z + j })) { const n = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([a, b]) => !solid(f.dim, { x: x + i + a, y, z: z + j + b })).length; if (n >= 3) return f.perch = { x: x + i, y, z: z + j }; }
    return undefined;
  }
  /** What he strikes shakes what stands near: the pillar goes, and who was on it comes down to him. */
  function topple(f, p) {
    const c = perched(f, p); if (!c) return false; const y0 = Math.floor(f.loc.y); for (let y = c.y; y >= y0; y--) { let id = ""; try { id = f.dim.getBlock({ x: c.x, y, z: c.z })?.typeId ?? ""; } catch {} if (!id || /air$/.test(id) || (S.topple.keep ?? /^$/).test(id) || /bedrock|barrier|obsidian/.test(id)) continue; cmd(f.dim, `setblock ${c.x} ${y} ${c.z} air destroy`); }
    const dx = f.loc.x - p.location.x, dz = f.loc.z - p.location.z, d = Math.hypot(dx, dz) || 1; harm(f, p, S.topple.hurt ?? 4, undefined); try { p.applyKnockback({ x: dx / d * 0.7, z: dz / d * 0.7 }, 0.12); } catch {}
    sound(f, "random.explode", p.location, 1.3, 1.5); shake(f, p.location, 0.3, 0.3); f.perchAt = undefined; return true;
  }
  function pickTarget(f) {
    const all = prey(f, 44).filter(fair); if (!all.length) return undefined;
    if (f.target && f.clock < f.until) { const p = all.find((q) => q.id === f.target); if (p) return p; }
    const score = (p) => (f.hurtBy.get(p.id) ?? 0) * 0.4 - Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z) + Math.min(16, (f.clock - (f.eyed?.get(p.id) ?? f.clock - 900)) / 40) + rnd(0, 5), best = all.sort((a, b) => score(b) - score(a))[0];          // whom he has not looked at for a while is due: nobody holds him for the others all evening
    f.target = best.id; f.until = f.clock + rnd(160, 320); f.hurtBy.clear(); (f.eyed ??= new Map()).set(best.id, f.clock); return best;
  }

  /** 1 fresh, 0 spent. The less is left of a body, the less it thinks and the longer its strings (S.fury: how much). */
  const vigour = (f) => { try { const h = f.e.getComponent("minecraft:health"); return h ? Math.max(0, Math.min(1, h.currentValue / BODIES[f.ph].health)) : 1; } catch { return 1; } };
  const calm = (f) => 1 - (S.fury ?? 0.4) * (1 - vigour(f));
  // ---- the phrase (S.phrase): so many blows, landed or not, and then he must stop. Without it one blow came out of the other up to eighteen moves long
  const blowsIn = (f, name) => { const m = MOVES[f.ph][name], a = BODIES[f.ph].acts[name]; return m?.stop ? 0 : m?.grabs || m?.thrown ? 2 : Math.max(1, (m?.strikes?.length ? m.strikes : a?.hit ?? []).length); };
  const phraseOf = (f) => { const P = S.phrase, v = vigour(f), t = P.blows[v > 0.75 ? 0 : v > 0.5 ? 1 : 2]; let n = 1 + draw(Object.fromEntries(t.map((w, i) => [i, w]))) * 1; return n + (beastly(f) ? P.beast.more : 0); };
  const spent = (f) => !!S.phrase && f.phrase > 0 && (f.blows ?? 0) >= f.phrase;
  const fits = (f, name) => !S.phrase || !f.phrase || (f.blows ?? 0) + blowsIn(f, name) <= f.phrase + 1;
  const fitting = (f, w) => { if (S.phrase && f.phrase) for (const k of Object.keys(w)) if (!fits(f, k)) delete w[k]; return w; };
  /** The end of a phrase: he stands, breathes and looks at you. Longer after a long one. Nobody hits out of it, not even when you drink in the first half. */
  function settle(f) { const P = S.phrase, n = Math.min(8, f.blows ?? 1), t = Math.round((P.still + P.each * n + rnd(0, P.any)) * (beastly(f) ? P.beast.less : 1) * calm(f)); f.settle = f.clock + t; f.settled = t; f.phrase = 0; f.blows = 0; f.combo = 0; f.hop = 0; f.heals = 0; f.mem.phrases = (f.mem.phrases ?? 0) + 1; return t; }
  // ---- choosing
  function begin(f, name) {
    const m = MOVES[f.ph][name], was = f.landed; f.combo = f.mode === "act" && f.move && !f.tired ? Math.min(8, (f.combo ?? 0) + 1) : 0; note(f.mem, name, m, f.clock); if (S.phrase) { if (!f.phrase || f.clock - (f.lastBlow ?? 0) > 60) { f.phrase = phraseOf(f); f.blows = 0; } f.blows += blowsIn(f, name); f.lastBlow = f.clock + (BODIES[f.ph].acts[name]?.n ?? 40); } f.move = name; f.beganAt = f.clock; f.owes = f.cut = undefined; if (m.to && !m.from) f.left = howMany(f);
    if (m.go) { f.mode = "glide"; f.gone = 0; f.side = Math.random() < 0.5 ? 1 : -1; setAct(f, "walk"); } else { f.mode = "act"; f.landed = false; f.k = 1; f.chainOf = 0; f.hurls = false; setAct(f, name); if (m.from) f.landed = was; }
    on.cue?.(f, m, name);
  }
  /** How many blows this string shall have before its end. The less is left of him, the longer. */
  function howMany(f) { const T = TEMPER[f.ph].strings ?? [[1, 1]], t = {}; for (const [n, w] of T) t[n] = w; return +draw(t) + (Math.random() < 1.6 * (1 - calm(f)) ? 1 : 0); }
  /** What a move is worth right now: will it meet you where you are going to be, how much harm for how much of his time, and is a hug any use against what stands there. */
  function weigh(f, table, s, m, now, p = f.quarry) {
    const w = weights(table, s, m, now), R = S.ruth; if (on.favour) for (const k of Object.keys(w)) { const v = on.favour(f, k, MOVES[f.ph][k], s, p) ?? 1; if (v > 0) w[k] *= v; else delete w[k]; }
    if (S.sets && p && isPlayer(p) && health(p) > 12) for (const k of Object.keys(w)) if (S.sets[f.ph]?.[k]) w[k] *= 1.3;          // you are whole: he looks for the blow that opens you
    if (S.learn && p && isPlayer(p)) for (const k of Object.keys(w)) { const q = MOVES[f.ph][k]; w[k] *= habit(f).like(p.id, { slow: q.slow, far: q.far, road: BODIES[f.ph].acts[k]?.road, close: q.close, quick: q.quick ?? (blowsOf(f, q, k)[0] < 15 && !q.heavy) }); }
    if (!R || !p) return w; const beast = !isPlayer(p);
    for (const k of Object.keys(w)) {
      const q = MOVES[f.ph][k], a = BODIES[f.ph].acts[k]; if (!a || q.stop) continue; if (beast && q.grabs) { w[k] *= 0.06; continue; }
      const B = q.strikes?.length ? q.strikes : a.hit ?? []; if (!B.length) { if (beast) w[k] *= q.go ? 0.6 : 0.4; continue; }
      const sp = a.q ? tempo(f) : 1, t1 = B[0][0] / sp, to = ahead(f, p, Math.min(16, t1 * 0.8)), d = Math.hypot(to.x - f.loc.x, to.z - f.loc.z), z = a.reach?.[0], go = a.road ? Math.max(...a.road) : 0;
      if (z?.[1] && !q.behind) { const near = z[0] - 0.4 - stride(f, p) * t1 * 0.35, far = z[1] + 0.3 + stride(f, p) * t1 * 0.4 + go * 0.3, off = d < near ? near - d : d > far ? d - far : 0; w[k] *= 0.25 + 1.15 / (1 + off * off * (q.far ? 0.15 : 1.2)); }
      const hurt = B.reduce((n, b) => n + (b[3] ?? 6), 0), worth = hurt / (a.n / sp) / (S.par ?? 0.3); w[k] *= Math.max(0.35, Math.min(2.2, worth)) ** (beast ? 1.1 : 0.6);
      if ((f.hurry ?? 0) > 1 && a.road && Math.min(...a.road) < -0.8) w[k] *= 1 + f.hurry;                                 // hard pressed he strikes while he makes room
    }
    return w;
  }
  /** A joint of a string: he ends in some stance, and only what begins there can follow. In reach: go on, or the end. A step too far: the long end. Gone, or behind him: he lets go. */
  function joint(f, p, m) {
    const at = Object.entries(MOVES[f.ph]).filter(([, q]) => q.from === m.to), stop = at.find(([, q]) => q.stop)?.[0]; if (!at.length) return false; if (!p || f.held) { stop ? begin(f, stop) : rest(f); return true; }
    const s = see(f, p), over = --f.left <= 0 || spent(f) || !!S.phrase && f.blows >= f.phrase - 1, pick = (k) => weigh(f, Object.fromEntries(at.filter(([, q]) => q[k])), { ...s, behind: false }, { ...f.mem, last: f.mem.last?.slice(0, 1) }, f.clock);
    let t = Math.abs(s.a) > 105 || s.up > 3.4 || spent(f) ? {} : over ? pick("ender") : pick("link"); if (!over && Math.max(0, ...Object.values(t)) < 2) t = Math.abs(s.a) > 60 ? {} : pick("ender");
    if (stop && (over ? Math.random() < (TEMPER[f.ph].lets ?? 0.2) : false)) t = {};
    const name = Math.max(0, ...Object.values(t)) >= 1 ? draw(t) : stop, on_ = S.ruth && !spent(f) && name === stop && f.mem.breath > 0 && Math.random() < TEMPER[f.ph].cancel ? (() => { const w = fitting(f, weigh(f, free(f.ph), s, f.mem, f.clock)), n = Math.abs(s.a) < 80 || s.behind ? draw(w) : undefined; return n && w[n] > 1.5 ? n : undefined; })() : undefined; if (beastly(f, p) && (f.hurry ?? 0) > 1 && s.d < (S.nose ?? 3.4) && f.clock > (f.hopAt ?? 0) && Math.random() < 0.5) { rest(f); if (f.mode === "think") { f.wait = 0; f.hop = 8; f.hopAt = f.clock + 22; } return true; } if (on_) { begin(f, on_); return true; } if (!name) { rest(f); return true; } begin(f, name); return true;
  }
  const farOnes = (ph) => (S.farOnes ??= {})[ph] ??= Object.fromEntries(Object.entries(free(ph)).filter(([, m]) => m.far || m.thrown));
  const free = (ph) => S.free?.[ph] ?? ((S.free ??= {})[ph] = Object.fromEntries(Object.entries(MOVES[ph]).filter(([, m]) => !m.from)));          // what can be begun from standing
  /** Between his feet is no place to live: who stays there gets a knee, a heel, an elbow, and is out where a blow can find him. */
  function trample(f, p) {
    const c = S.trample; f.close = Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z) < c.r && p.location.y - f.loc.y < 3 ? (f.close ?? 0) + 1 : Math.max(0, (f.close ?? 0) - 2);
    if (f.close < c.after || f.held || f.tired || f.stage !== "fight" || f.clock < (f.stamped ?? 0)) return; f.stamped = f.clock + c.every; f.close = 0; const x = p.location.x - f.loc.x, z = p.location.z - f.loc.z;
    if (harm(f, p, c.hurt, { x: x || 0.1, z }, 0.3, c.force)) { sound(f, "mob.ravager.stun", f.loc, 0.8, 1.5); shake(f, p.location, 0.2, 0.2); f.landed = true; }
  }
  function think(f, p) {
    const T = TEMPER[f.ph], s = see(f, p), m = f.mem;
    if (S.late && m.breath <= 0 && s.d > 11 && s.d < 40) m.breath = T.breath * 0.4;          // nobody near enough to use it: then he does not stand there panting for an archer
    if (m.breath <= 0) {                                                             // out of breath: the opening everybody can see
      m.breath = T.breath; if (BODIES[f.ph].acts.pant) { f.mode = "act"; f.move = undefined; f.tired = true; f.landed = true; setAct(f, "pant"); on.tired?.(f); f.vx = f.vz = undefined; drive(f, 0, 0); return; }
      f.wait = Math.round(rnd(...T.rest)); f.tired = true; f.drift = 0;
    }
    // somebody hangs at his back and will not leave it: he does not spin after him for ever. He breaks out straight ahead and comes about
    f.glued = Math.abs(s.a) > 85 && s.d < 6.5 ? (f.glued ?? 0) + 1 : Math.max(0, (f.glued ?? 0) - 1);
    if (f.flee > 0 || f.glued > (S.ruth ? 80 : 46) && BODIES[f.ph].acts.run && !f.tired) {
      if (!(f.flee > 0)) { f.flee = 30; f.glued = 0; on.cue?.(f, { heavy: true }, "flee"); }
      const R = BODIES[f.ph].acts.run, y = f.yaw * Math.PI / 180, hx = f.base.x - f.loc.x, hz = f.base.z - f.loc.z, h = Math.hypot(hx, hz) || 1, k = Math.max(0, h / f.reach - 0.55) * 2; let x = -Math.sin(y) + hx / h * k, z = Math.cos(y) + hz / h * k; const n = Math.hypot(x, z) || 1; x /= n; z /= n;
      swivel(f, Math.atan2(-x, z) * 180 / Math.PI, T.turn * 0.4); steer(f, x * R.pace / 20 * 1.15, z * R.pace / 20 * 1.15); gait(f, f.vx, f.vz, true); if (--f.flee === 0) f.wait = 1; return;
    }
    if (S.phrase && f.settle > f.clock) { swivel(f, facing(f, p.location), T.turn * 0.35); if (f.settle - f.clock > f.settled * 0.35) { f.vx = f.vz = undefined; f.sp = 0; drive(f, 0, 0); if (f.act !== "idle") setAct(f, "idle"); return; } f.wait = 2; return stroll(f, p, s, T); }          // his turn is over: first he stands, then he walks about you
    if (f.hop > 0) {                                                                   // too near for his arms: he springs back, eyes on you, and out of that comes the next blow
      f.hop--; const w = f.hop < 5 && !f.tired && Math.abs(s.a) < 60 ? weigh(f, free(f.ph), s, m, f.clock) : {}, n = Math.max(0, ...Object.values(w)) > 4 ? draw(w) : undefined; if (n) { f.hop = 0; begin(f, n); return; }
      const hx = f.base.x - f.loc.x, hz = f.base.z - f.loc.z, hl = Math.hypot(hx, hz) || 1, wall = Math.max(0, hl / f.reach - 0.6) * 2.5; let x = (f.loc.x - p.location.x) / (s.d || 1) + hx / hl * wall, z = (f.loc.z - p.location.z) / (s.d || 1) + hz / hl * wall; const l = Math.hypot(x, z) || 1, v = Math.min(0.5, (BODIES[f.ph].acts.run?.pace ?? 4) / 20 * (T.haste ?? 1) * 1.15);
      swivel(f, facing(f, p.location), T.turn * 1.4); const e = v * Math.min(1, f.hop / 3 + 0.35); f.vx = x / l * e; f.vz = z / l * e; f.sp = 0; gait(f, ...drive(f, f.vx, f.vz)); if (!f.hop) f.wait = 1; return;
    }
    if (f.heals && f.clock - f.heals < 30 && !f.tired && s.d > 3) { const w = weigh(f, s.d > T.ring ? farOnes(f.ph) : free(f.ph), s, m, f.clock), n = Math.abs(s.a) < 60 ? draw(w) : undefined; if (n && w[n] > 0.8) { f.heals = 0; begin(f, n); return; } f.wait = Math.min(f.wait, 2); }          // you drink, you eat: he has seen it, and comes. While he pants himself he lets you
    const hot = S.late && !f.tired && f.wait > 1 && f.clock % 3 === 0 && s.d > T.ring && Math.abs(s.a) < 40 && Math.max(0, ...Object.values(weigh(f, farOnes(f.ph), s, m, f.clock))) > 5;          // he does not wait for his turn when you are where a leap lands
    if (--f.wait > 0 && !hot) return stroll(f, p, s, T);
    if (BODIES[f.ph].acts.skid && f.act === "run" && (f.sp ?? 0) > BODIES[f.ph].acts.run.pace / 20 * 0.55 && s.d < T.ring && Math.abs(s.a) > 35 && f.clock > (f.mem.slid ?? 0)) { f.mem.slid = f.clock + 160; const y = f.yaw * Math.PI / 180; f.slide = { x: -Math.sin(y) * f.sp, z: Math.cos(y) * f.sp }; f.mode = "act"; f.move = undefined; f.landed = true; f.runs = false; setAct(f, "skid"); return; }          // too fast to stop: he slides, and hits you out of the slide
    f.tired = false;
    const w = weigh(f, free(f.ph), s, m, f.clock); if (s.up > 3.4 && !s.perch) for (const k of Object.keys(w)) if (!MOVES[f.ph][k].far && !MOVES[f.ph][k].thrown) delete w[k];         // flying, or on a pillar: what reaches far, or nothing
    if (S.hurl?.from[f.ph] && !s.perch && f.clock > (f.mem.hurlAt ?? 0) && (s.up > 2.6 || s.up < -1.2 || s.d > S.hurl.gap && s.away) && (s.up > 3.4 || Math.random() < S.hurl.p)) {          // out of reach is not out of danger
      if (Math.abs(s.a) > 40) { f.wait = 1; return swivel(f, facing(f, p.location), T.turn); }
      const list = S.hurl.from[f.ph]; f.mem.hurlAt = f.clock + S.hurl.cd; begin(f, list[Math.floor(Math.random() * list.length)]); f.hurls = true; return;
    }
    const best = Math.max(0, ...Object.values(w));                                  // only things he has just done, or that would hardly reach: then he walks instead of repeating himself
    if (S.ruth && (best < (beastly(f, p) ? 3 : 1.2) || beastly(f, p) && (f.hurry ?? 0) > 1 && Math.random() < 0.6) && s.d < (S.nose ?? 3.4) && !f.tired && f.clock > (f.hopAt ?? 0)) { f.hop = 9; f.hopAt = f.clock + 26; f.vx = f.vz = undefined; return stroll(f, p, s, T, false); }
    if (best < 1.6 && (f.dull = (f.dull ?? 0) + 1) < 5) { f.wait = S.late ? 3 : 9; return stroll(f, p, s, T, s.d > T.ring); } f.dull = 0;
    const name = draw(w);
    if (!name) { f.wait = 6; return stroll(f, p, s, T, true); }
    if (!MOVES[f.ph][name].behind && !MOVES[f.ph][name].all && Math.abs(s.a) > (S.late ? 50 : 28)) { f.wait = 1; swivel(f, facing(f, p.location), T.turn * Math.max(0.3, Math.min(1, 1.25 - Math.abs(f.sp ?? 0) / (T.pace * 1.6))));          // he brakes before he whips round
      const y = f.yaw * Math.PI / 180, v = s.d > 4 && !(BODIES[f.ph].acts.turn_r && Math.abs(s.a) > 14) ? T.pace * 0.5 : 0; steer(f, -Math.sin(y) * v, Math.cos(y) * v); return gait(f, f.vx, f.vz); }          // first he turns to you, on his feet
    begin(f, name);
  }
  /** Away from you and round to one side, eyes on you, and then at once the next thing: distance is what a long arm needs. */
  function glide(f, p) {
    const m = moveOf(f), a = Math.atan2(f.loc.z - p.location.z, f.loc.x - p.location.x), out = Math.hypot(f.loc.x - f.base.x, f.loc.z - f.base.z), home = Math.atan2(f.base.z - f.loc.z, f.base.x - f.loc.x);
    const way = out > f.reach - 5 ? home : a + f.side * 0.6, v = m.go * Math.min(1, (f.gone + 1) / 4, (m.for - f.gone) / 5); swivel(f, facing(f, p.location), TEMPER[f.ph].turn); gait(f, ...drive(f, Math.cos(way) * v, Math.sin(way) * v)); f.t += f.rate; on.glide?.(f);
    if (++f.gone < m.for) return;
    const s = see(f, p), far = Object.fromEntries(Object.entries(free(f.ph)).filter(([, q]) => q.at[0] >= 4).map(([k, q]) => [k, { ...q, soft: 5 }])), n = Math.abs(s.a) < 50 && draw(weigh(f, far, { ...s, behind: false }, f.mem, f.clock));
    if (n) begin(f, n); else { f.mode = "think"; f.wait = 3; f.drift = undefined; setAct(f, "idle"); }
  }
  /** Between two moves: he circles, sways, looks. This is when he can be hurt. */
  function stroll(f, p, s, T, close) {
    if (f.drift === undefined || --f.driftFor <= 0) { f.drift = f.tired || Math.random() < T.stand ? 0 : Math.random() < 0.5 ? 1 : -1; f.driftFor = Math.round(rnd(16, 44)); f.prowl = !!f.drift && !close && !!BODIES[f.ph].acts.run && Math.random() < (T.prowl ?? 0); if (f.prowl) { f.driftFor += S.late ? 14 : 40; f.wait += Math.round(S.late ? rnd(6, 16) : rnd(26, 50)); } }          // now and then he goes round you the fast way, low, looking for your side
    const want = facing(f, p.location), R = BODIES[f.ph].acts.run; let vx = 0, vz = 0;
    if (!f.tired) {
      f.runs = !!R && s.d > T.ring + (f.runs ? 1.2 : 3.2);                          // far away he goes another way: faster, lower, on more limbs. He keeps to it until he is there
      const dx = (p.location.x - f.loc.x) / (s.d || 1), dz = (p.location.z - f.loc.z) / (s.d || 1), near = f.runs ? 1 : f.prowl ? Math.max(-0.5, Math.min(0.6, (s.d - T.ring - 0.6) / 3)) : Math.max(f.drift && !close ? -0.25 : -0.7, Math.min(1, (s.d - (close ? 5 : T.ring)) / 2.5)), side = close ? 0 : f.drift * (f.runs ? 0.25 : f.prowl ? 1 : 0.8), go = Math.abs(near) > 0.35 || side;
      if (go) { const x = dx * near - dz * side, z = dz * near + dx * side, n = Math.hypot(x, z) || 1, v = f.runs || f.prowl ? R.pace / 20 * (T.haste ?? 1) * (f.runs && s.d > T.ring + 4 ? T.charge ?? 1 : 1) : T.pace * (!R && s.d > 13 ? 1.5 : 1); vx = x / n * v; vz = z / n * v; }
    }
    [vx, vz] = bend(f, vx, vz); const moves = Math.hypot(vx, vz) > 0.01, fast = f.runs || f.prowl, way = moves ? Math.atan2(-vx, vz) * 180 / Math.PI : want, lim = fast ? 85 : 62, d = angle(want, way), head = !moves || close || Math.abs(d) > 120 ? want : want + Math.max(-lim, Math.min(lim, d));
    // walking he can only take a gentle bend, for each foot stands long; for more he stops, turns on the spot and walks on
    const A = BODIES[f.ph].acts, off = Math.abs(angle(f.yaw, head)), slow = !!A.turn_r && !!A.walk.lean && !fast && !f.tired; f.pivot = slow && off > (f.pivot ? 9 : 38); if (f.pivot) vx = vz = 0;
    swivel(f, head, slow && !f.pivot && (f.sp ?? 0) > T.pace * 0.4 ? Math.min(T.turn * 0.8, A.walk.lean * 1.3) : T.turn * (f.tired ? 0.3 : fast ? 0.52 : 0.8)); steer(f, vx, vz); gait(f, f.vx, f.vz, fast && moves);
  }

  /** He aims with the limb, not with his chest: how far beside his nose, in degrees, a straight blow comes down. Only for one that falls in a line; what sweeps finds you anyway */
  const LANE = {}; function lane(f, name, a) {
    const k = f.ph + name; if (LANE[k] !== undefined) return LANE[k]; LANE[k] = 0; const h = a.hit?.[0], m = MOVES[f.ph][name]; if (!h || !m || m.behind || m.strikes || m.to || m.from) return 0;
    const j = LIMB[h[2]]?.at(-1)[1], o = { x: 0, y: 0, z: 0 }, at_ = (t) => pose(f, t, o, 0)?.[j], p = at_(h[0]), q = at_(h[1]); if (!p || !q || Math.abs(p[0] - q[0]) > 0.7 || q[2] < 2) return 0;
    const d = Math.atan2(-q[0], q[2]) * 180 / Math.PI; return LANE[k] = Math.abs(d) > 3 && Math.abs(d) < 18 ? d : 0;
  }
  // ---- a move, tick by tick
  function playMove(f, p) {
    const a = act(f), T = TEMPER[f.ph], m = moveOf(f), mine = f.act === f.move ? m : undefined, B = mine?.strikes ?? a.hit ?? [], t = f.t, first = B.find(([, b]) => t <= b), late = S.late && mine && !mine.hands ? S.late : undefined, lock = late ? mine.late ?? (a.road && mine.far ? late.leap ?? 6 : mine.heavy ? late.heavy ?? late.lock : late.lock) : mine?.lock ?? 5;
    let dx = 0, dz = 0;
    if (p && !f.held) {                                                              // he turns with you until shortly before he strikes; then what is thrown is thrown
      const until = mine?.until ?? (mine?.hands ? a.n - lock : first ? first[0] - lock : -1);
      if (m?.behind) {                                                               // a blow for his back: the body goes round with the arm, and he makes himself room
        const r = m.round; if (r?.whip) { if (t > 2 && t < first?.[0] - 2) swivel(f, facing(f, ahead(f, p, 3)), r.whip); } else if (r && t > (r.since ?? 8) && t <= first?.[1]) { f.yaw -= r.turn; const x = f.loc.x - p.location.x, z = f.loc.z - p.location.z, d = Math.hypot(x, z) || 1; if (d < r.room && t < first[0]) { dx = x / d * (r.push ?? 0.13); dz = z / d * (r.push ?? 0.13); } }
      } else if (t < until) swivel(f, facing(f, ahead(f, p, Math.min(14, (first ? (first[0] + first[1]) / 2 : a.n + 1) - t))) + (S.learn && isPlayer(p) && !m?.all ? habit(f).lead(p.id) : 0) - (mine ? lane(f, f.move, a) : 0), T.turn * (B.indexOf(first) > 0 ? 0.55 : m?.from ? 0.8 : 1)); else if (late && first && !a.road) swivel(f, facing(f, ahead(f, p, 2)), T.turn * late.turn * (mine.heavy ? 0.4 : 1)); else if (Math.abs(f.spin ?? 0) > 0.05) { f.spin *= 0.6; f.yaw += f.spin; }          // the turn he was in dies away, it is not cut off
      const far = late && a.reach?.[Math.max(0, B.indexOf(first))], room = far ? far[1] - Math.min(0.9, (far[1] - far[0]) / 2) : undefined;          // where, in front of him, the limb hits best
      if (a.road && t <= Math.max(0, until) && a.road[a.n - 1] > 1) { const to = ahead(f, p, Math.min(14, first ? first[1] - t : 0) * Math.min(1, (S.leapLead ?? 0.45) + f.shots * (S.learns ?? 0.05))), d = Math.hypot(to.x - f.loc.x, to.z - f.loc.z); f.k = Math.max(m?.link ? 0.35 : 0.25, Math.min((m?.link ? 1.2 : 1.55) * (late?.stretch ?? 1) * (late && !m?.link && (f.away > 60 || f.shots >= 3 || d > 13) ? 2.1 : 1), (d - (room ?? m?.aim ?? T.aim ?? 5)) / Math.max(0.5, room !== undefined ? a.road[Math.min(a.n - 1, first?.[1] ?? a.n - 1)] : a.road[a.n - 1]))); }          // a leap ends where you were, not always equally far
    }
    const feet = late && beastly(f, p) && a.road && !mine.far && !mine.behind;          // a string that carries him forward carries him to the distance where the limb meets you, and no nearer
    if (late && (!a.road || feet) && !mine.fit && (!mine.behind || mine.round?.whip) && first && p && !f.held && t > 3 && a.reach) {          // he follows through: the feet carry the blow to where you went
      const q = Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z), z = a.reach[Math.max(0, B.indexOf(first))], best = z[1] - Math.min(0.9, (z[1] - z[0]) / 2), v = Math.max(-stride(f, p) * (mine.behind ? 1.2 : beastly(f, p) ? Math.min(1.25, 0.7 + 0.25 * (f.hurry ?? 0)) : 0.5), Math.min(stride(f, p) * (mine.heavy && t >= first[0] - lock ? 0.3 : 1), (q - best) * 0.3)); if (z[1] && q > 0.5 && Math.abs(q - best) > 0.25) { dx = (p.location.x - f.loc.x) / q * v; dz = (p.location.z - f.loc.z) / q * v; }
    }
    if (mine?.fit && p && t > 6 && t < a.n - lock) { const q = Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z), v = Math.max(-mine.fit.by, Math.min(q > mine.fit.d + 2 ? mine.fit.far ?? mine.fit.by : mine.fit.by, (q - mine.fit.d) * 0.15)); if (q > 0.5) { dx = (p.location.x - f.loc.x) / q * v; dz = (p.location.z - f.loc.z) / q * v; } }          // what he throws has one length: he shifts until you stand at its end
    if (a.road && t > 0) { let go = (a.road[Math.min(t, a.n - 1)] - a.road[Math.min(t - 1, a.n - 1)]) * (f.k ?? 1); const r = f.yaw * Math.PI / 180, z = feet && first && p && a.reach?.[Math.max(0, B.indexOf(first))]; if (z?.[1] && go > 0 && Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z) < z[1] - Math.min(0.9, (z[1] - z[0]) / 2) + 0.3) go = 0; dx = (feet ? dx : 0) - Math.sin(r) * go; dz = (feet ? dz : 0) + Math.cos(r) * go; }
    if (f.act === "skid" && f.slide) { const k = Math.max(0, 1 - t / 15) ** 1.4; dx = f.slide.x * k; dz = f.slide.z * k; if (p) swivel(f, facing(f, p.location), T.turn * 0.7); if (t >= 9 && p) { f.slide = undefined; f.mode = "think"; f.wait = 1; f.drift = undefined; f.sp = 0; f.vx = f.vz = undefined; f.act = "idle"; return think(f, p); } f.vx = f.vz = undefined; }
    if (t < 8 && f.vx !== undefined) { f.vx *= 0.72; f.vz *= 0.72; dx += f.vx; dz += f.vz; } else f.vx = f.vz = undefined;          // what speed he had goes into the blow
    if (f.more_) { f.sum.x += dx; f.sum.z += dz; } else { drive(f, dx + (f.sum?.x ?? 0), dz + (f.sum?.z ?? 0)); f.sum = { x: 0, z: 0 }; }
    if (S.topple && B.length && p && t === B[0][0] && !f.held && p.location.y - f.loc.y < -1.2 && f.clock > (f.heaved ?? 0) && Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z) < (S.topple.r ?? 6.5) + 1) { f.heaved = f.clock + 60; const x = f.loc.x - p.location.x, z = f.loc.z - p.location.z, d = Math.hypot(x, z) || 1; harm(f, p, (S.topple.hurt ?? 4) * 1.4, undefined); try { p.applyKnockback({ x: x / d * 0.5, z: z / d * 0.5 }, 1.05); } catch {} sound(f, "random.explode", p.location, 1.1, 1.5); shake(f, p.location, 0.4, 0.4); f.landed = true; }          // dug in: the ground under you heaves you out
    if (S.topple && mine && p && first && t === first[0] && !f.held && p.location.y - f.loc.y > 2.2 && Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z) < (S.topple.r ?? 6.5)) topple(f, p);
    B.forEach((s, i) => { if (t >= s[0] && t <= s[1]) { if (on.swing) { const q = pose(f)?.[LIMB[s[2]][LIMB[s[2]].length - 1][1]]; if (q) on.swing(f, s, xyz(q), t === s[0]); } if (f.hurls && t === s[0] + 1) { const q = pose(f)?.[LIMB[s[2]][LIMB[s[2]].length - 1][1]]; if (q) on.hurl?.(f, q, s[3]); } bite(f, s, i); } else if (t === s[1] + 1) landed(f, s); });
    for (const e of a.ev ?? []) if (e[0] === t && !f.said.has(e)) { f.said.add(e); on.event?.(f, e[1], e[2]); }
    if (f.held) holdOn(f, a);
    on.during?.(f, p, m);
    if (a.links?.includes(t) && f.stage === "fight" && linked(f, p, m)) return;
    if (late && T.cancel && !spent(f) && B.length && t === B.at(-1)[1] + 5 && !mine.to && (!mine.heavy || f.landed) && !f.held && f.stage === "fight" && f.mem.breath > 0 && p && Math.random() < T.cancel) { const s = see(f, p), w = fitting(f, weigh(f, free(f.ph), s, f.mem, f.clock)), n = Math.abs(s.a) < 70 || s.behind ? draw(w) : undefined; const pressed = beastly(f, p) && (f.hurry ?? 0) > 1 && s.d < (S.nose ?? 3.4) && f.clock > (f.hopAt ?? 0) && Math.random() < 0.6; if (n && w[n] > 3 && !pressed) { begin(f, n); return; } if (S.ruth && s.d < (beastly(f, p) ? S.nose ?? 3.4 : 2) && f.clock > (f.hopAt ?? 0)) { rest(f); if (f.mode === "think") { f.wait = 0; f.hop = 8; f.hopAt = f.clock + 22; } return; } }          // the end of one blow is the beginning of the next
    if (++f.t >= (f.cut ?? a.n)) endMove(f, p, m);
  }
  /** At a link the string goes on, or not. Who has stepped away is not followed by blows into the air; who stays may meet another move than the one he expects. */
  function linked(f, p) {
    if (!p) return false; const s = see(f, p), T = TEMPER[f.ph], M = T.mix; if (spent(f) && act(f).n - f.t >= 24) { rest(f, 8); return true; }
    if (s.d < 9.2 && Math.random() < 1 - (1 - T.on) * calm(f)) {
      if (M && f.chainOf < 2 && Math.random() < M.p) { const w = weigh(f, free(f.ph), s, f.mem, f.clock); delete w[f.move]; for (const k of Object.keys(w)) if (MOVES[f.ph][k].heavy && M.light) delete w[k]; const n = draw(w); if (n) { const c = f.chainOf + 1; begin(f, n); f.chainOf = c; return true; } }
      return false;
    }
    if (act(f).n - f.t < 24) return false;
    rest(f, 8); return true;
  }
  function rest(f, more = 0) { f.cut = undefined; const T = TEMPER[f.ph]; f.mode = "think"; f.held = undefined; f.tired = false; f.wait = Math.round(rnd(...T.think) * calm(f)) + more; f.drift = undefined; setAct(f, "idle"); if (spent(f)) f.wait = settle(f);
    if (S.rage && !f.mem.raged && vigour(f) < S.rage && BODIES[f.ph].acts.roar) { f.mem.raged = true; f.mode = "act"; f.move = undefined; f.landed = true; setAct(f, "roar"); on.rage?.(f); } }          // once in each body he says that it is getting serious
  function endMove(f, p, m) {
    if (f.owes && f.stage === "fight" && BODIES[f.ph].acts.pant && f.act === f.move) { const n = f.owes; f.owes = undefined; freeHeld(f); f.mode = "act"; f.move = undefined; f.landed = true; f.vx = f.vz = undefined; setAct(f, "pant"); f.cut = Math.min(n, BODIES[f.ph].acts.pant.n); return; }          // you were out of the way of the great one: he hangs there and gets his breath. Yours
    if (on.ended?.(f, p, m)) return;
    if (m?.to && f.act === f.move && f.stage === "fight" && joint(f, p, m)) return;
    if (m?.then && f.act === f.move && Math.random() < m.then.p) { begin(f, m.then.move); return; }
    if (m?.far && !f.landed && p && f.mem.breath > 0) { const d = see(f, p); if (d.away && d.d > 9) { freeHeld(f); rest(f); f.wait = 5; return; } }          // fell short of a shooter: up and after him, no pause for thought
    freeHeld(f); rest(f, m?.stop ? 6 : (m?.heavy && !f.landed ? S.slack ?? 16 : 0) + (f.landed || S.slack !== undefined ? 0 : 5));
  }
  /** Beasts (f.foes) take more: they have the health of ten players and never step aside, so they stand under his belly where few blows reach. */
  function harm(f, p, n, dir, up = 0.25, force = 0.5) {
    const t = isPlayer(p) && S.heft < 1 ? through(p) : 1, whole = n * S.harm * (f.weakArm ? 0.75 : 1) * t ** ((S.heft ?? 1) - 1) * (S.counter && isPlayer(p) && system.currentTick - (f.swings?.get(p.id) ?? -99) < 12 ? S.counter : 1) * ramp(f, p);          // what he swings; the suit then takes its share of it
    const down = S.guard && f.unguard?.[p.id] > f.clock;                              // his shield has been struck down: no attacker is named, for against a named one the game would still let it stop the blow
    if (S.guard && !down && shielded(f, p)) {                                                 // a shield stops a slap. It does not stop a tree
      const big = n >= (S.guard.from ?? 9) || moveOf(f)?.heavy; sound(f, "item.shield.block", p.location, 0.7, 1.5); try { const h = p.getComponent("minecraft:health"), due = whole * t * (big ? S.guard.through ?? 0.1 : S.guard.slap ?? 0.03); if (h.currentValue > 1) { h.setCurrentValue(Math.max(1, h.currentValue - due)); } if (big) { (f.unguard ??= {})[p.id] = f.clock + (S.guard.ticks ?? 80); for (const c of ["shield", "minecraft:shield"]) try { p.startItemCooldown(c, S.guard.ticks ?? 80); } catch {} sound(f, "random.break", p.location, 0.6, 1.5); } if (dir) { const d = Math.hypot(dir.x, dir.z) || 1; p.applyKnockback({ x: dir.x / d * (big ? 1 : 0.4), z: dir.z / d * (big ? 1 : 0.4) }, 0.2); } } catch (e) { warnOnce("boss-guard", e); }
      on.bit?.(f, p); return true;
    }
    if (!isPlayer(p)) for (const b of BODIES_OF_LIMBS) if (b.owns(p)) return b.blow(p, n * S.harm * (S.beasts ?? 2.5) * RIVAL, f.e);          // boss against boss: a body whose health the script moves
    try { if (p.applyDamage(whole * (isPlayer(p) ? 1 : (S.beasts ?? 2.5) * (/^qol:humbaba/.test(p.typeId) ? RIVAL * 3 : 1)), down ? { cause: "entityAttack" } : { cause: "entityAttack", damagingEntity: f.e }) === false) return false; } catch (e) { warnOnce("boss-harm", e); return false; }
    count(f, p); if (dir && isPlayer(p) && S.sets?.[f.ph]?.[f.move] && f.act === f.move) { force *= 0.35; up *= 0.5; }          // what opens you leaves you where he wants you
    if (dir) { const d = Math.hypot(dir.x, dir.z) || 1; try { p.applyKnockback({ x: dir.x / d * force, z: dir.z / d * force }, up); } catch {} }
    on.bit?.(f, p); return true;
  }
  /** A shield that is up and turned to him stops what armour would not. */
  function shielded(f, p) { try { if (!p.isSneaking) return false; const q = p.getComponent("minecraft:equippable"); if (![q?.getEquipment("Offhand"), q?.getEquipment("Mainhand")].some((i) => i?.typeId === "minecraft:shield")) return false; return Math.abs(angle(p.getRotation().y, facing({ loc: p.location }, f.loc))) < 80; } catch { return false; } }
  /** Does this limb, on its way from the last tick to this one, meet the body of this player? */
  function touch(p, limb, now, was) {
    const [a, b] = hitBox(p); for (const [j, k, r] of LIMB[limb]) for (let s = 0; s <= 3; s++) if (nearest(mix(was[j], now[j], s / 3), mix(was[k], now[k], s / 3), a, b).d < r + girth(p)) return true;
    return false;
  }
  /** Something he throws: from q ([x, y, z]) with speed v (blocks a tick), falling by o.fall. o: size, trail(q) every tick, meets(p, q) once for each player of o.met, lands(q) on a block. */
  function toss(f, q, v, o) { (f.air ??= []).push({ q: [...q], v: [...v], o: { size: 0.75, fall: 0.045, met: new Set(), ...o }, t: 0 }); }
  function flying(f) {
    if (!f.air?.length) return; const left = [];
    for (const g of f.air) {
      const was = g.q, o = g.o; g.v[1] -= o.fall; g.q = [was[0] + g.v[0], was[1] + g.v[1], was[2] + g.v[2]]; let gone = ++g.t > 80;
      for (const p of prey(f, 60)) { if (gone || o.met.has(p.id) || !fair(p)) continue; const l = p.location; for (const k of [0.33, 0.67, 1]) { const x = was[0] + g.v[0] * k, y = was[1] + g.v[1] * k, z = was[2] + g.v[2] * k; if (Math.hypot(x - l.x, z - l.z) < o.size && y > l.y - 0.3 && y < l.y + 2.1) { o.met.add(p.id); try { o.meets(p, [x, y, z]); } catch (e) { warnOnce("boss-toss", e); } gone = true; break; } } }
      if (!gone && solid(f.dim, xyz(g.q))) { gone = true; o.lands?.(was); } if (!gone) { o.trail?.(g.q); left.push(g); }
    }
    f.air = left;
  }
  const meets = (f, p, limb) => { const now = pose(f), was = pose(f, Math.max(0, f.t - 1), f.before ?? f.loc, f.yawBefore ?? f.yaw); return !!now && touch(p, limb, now, was); };
  /** A foot or a hand that comes down while he walks: on.step. */
  function steps(f) {
    const a = act(f), was = f.trod; f.trod = f.t; if (f.act in LEGS && a.ev && f.t > was) for (const [t, what] of a.ev) if (Math.floor((f.t - t) / a.n) > Math.floor((was - t) / a.n)) on.event?.(f, what);          // a gait too has its sounds
    const F = S.feet?.[f.ph]; if (!F || !on.step || !(f.act in LEGS)) { f.up = undefined; return; } const J = pose(f), up = f.up ??= {};
    for (const j of F) { const h = J[j][1] - f.loc.y; if (h > (S.lift ?? 0.42)) up[j] = true; else if (up[j] && h < (S.floor ?? 0.25)) { up[j] = false; on.step(f, xyz(J[j]), j); } }
  }
  /** The limb itself, swept from the last tick to this one, against each player's body. What does not touch does not hurt. */
  function bite(f, [, , limb, power], i) {
    const now = pose(f), was = pose(f, Math.max(0, f.t - 1), f.before ?? f.loc, f.yawBefore ?? f.yaw); if (!now) return;
    for (const p of prey(f, 40)) {
      if (!fair(p) || f.hits.has(`${i}:${p.id}`) || p.id === f.held?.p.id) continue;
      if (!touch(p, limb, now, was)) continue;
      const e = LIMB[limb][LIMB[limb].length - 1][1], dir = { x: now[e][0] - was[e][0], z: now[e][2] - was[e][2] };
      if (harm(f, p, power, Math.hypot(dir.x, dir.z) > 0.2 ? dir : { x: p.location.x - f.loc.x, z: p.location.z - f.loc.z }, 0.2 + power * 0.018, 0.3 + power * 0.05)) { f.landed = true; f.hits.add(`${i}:${p.id}`); const again = moveOf(f)?.again; if (again && f.act === f.move) later(f, again, () => f.hits.delete(`${i}:${p.id}`)); }
    }
  }
  /** Where a heavy limb comes down the floor answers: a shock to those who stand beside it. */
  function landed(f, [, , limb, power]) {
    const now = pose(f), e = LIMB[limb][LIMB[limb].length - 1][1], q = now?.[e]; if (!q || power < 9 || q[1] > f.loc.y + 1.6) return; slam(f, xyz(q), 2.6, power * 0.35);
  }
  function slam(f, q, r, power) {
    q.y = f.loc.y + 0.1; on.slam?.(f, q, r);
    for (const p of prey(f, 40)) { const l = p.location, d = Math.hypot(l.x - q.x, l.z - q.z); if (d < r && l.y - q.y < 0.7 && fair(p) && ![...f.hits].some((h) => h.endsWith(p.id))) { if (harm(f, p, power * (1 - d / r * 0.5), { x: l.x - q.x, z: l.z - q.z }, 0.4, 0.45)) f.landed = true; } }
  }
  // ---- caught
  /** What is done to him is seen on him: an animation of his own model, tick for tick with the one who does it (acts.victim, written by the exporter). His own head comes off. */
  function act_on(f, v, name) { if (!S.victims || !isPlayer(v.p) || !BODIES[f.ph].acts[name]?.victim) return; v.shown = true; try { v.p.playAnimation(`${S.victims}.${f.ph}_${name}`, { controller: "qol_victim", blendOutTime: 0.1 }); } catch (e) { warnOnce("boss-victim", e); } }
  function whole_again(v) { if (!v?.shown) return; v.shown = false; try { v.p.playAnimation(`${S.victims}.none`, { controller: "qol_victim", blendOutTime: 0 }); } catch {} }
  function holdOn(f, a) {
    const v = f.held, h = a.held; if (!h) return;
    if (!alive(v.p) || health(v.p) <= 0 || v.p.dimension.id !== f.dim.id) { f.held = undefined; return; }
    gripped(v.p);                                                                    // he sees himself from behind while it lasts
    const q = at(f, ...h[Math.min(f.t, h.length - 1)]), l = v.p.location, o = v.to ?? f.loc; if (Math.hypot(l.x - o.x, l.y - o.y, l.z - o.z) > (v.to ? 8 : 26)) { f.held = undefined; whole_again(v); return; }          // a pearl, a teleport, a bed: whoever is suddenly somewhere else has slipped out of the hand and is not dragged back
    v.from ??= { ...l, t: f.t }; const w = Math.min(1, (f.t - v.from.t + 1) / 6), to = { x: v.from.x + (q.x - v.from.x) * w, y: v.from.y + (q.y - v.from.y) * w, z: v.from.z + (q.z - v.from.z) * w }; v.to = to;
    try { if (solid(f.dim, { x: to.x, y: to.y + 0.4, z: to.z })) to.y = Math.max(to.y, f.loc.y); v.p.teleport(to, { keepVelocity: false, ...(a.victim ? { rotation: { x: 0, y: f.yaw + 180 } } : {}) }); v.p.clearVelocity?.(); } catch (e) { warnOnce("boss-hold", e); }
  }
  function freeHeld(f) { const v = f.held; f.held = undefined; if (v?.doomed && alive(v.p)) execute(f, v); else whole_again(v); f.caught = undefined; f.coming = undefined; if (v && alive(v.p)) try { v.p.addEffect("slow_falling", 30, { showParticles: false }); } catch {} }

  /** The head is off already. Now he dies of it. */
  function execute(f, v) { v.doomed = false; if (f.held === v) f.held = undefined; try { v.p.applyDamage(1000, { cause: "entityAttack", ...(alive(f.e) ? { damagingEntity: f.e } : {}) }); } catch (e) { warnOnce("boss-execute", e); } later(f, 40, () => whole_again(v)); }

  // ---- being struck. The game knows one upright box; the script knows every limb
  /** AIM: so much wider than the bone each limb may be struck: measured against the drawn bodies, a fifth of what one sees of Nyarlathotep and the Hydra was air (2027-01-02) */
  const AIM = 0.4;
  function limbUnder(f, from, dir, reach) {
    if (S.own && f.stage !== "fight") return undefined; const J = pose(f), end = [from[0] + dir[0] * reach, from[1] + dir[1] * reach, from[2] + dir[2] * reach]; let best; if (!J) return undefined;
    for (const [a, b, r, part] of fleshOf(f)) { if (S.gone?.[f.ph]?.has(part)) continue; const q = nearest(from, end, J[a], J[b]); if (q.d < r + AIM && (!best || q.s < best.s)) best = { part, s: q.s, p: mix(from, end, q.s) }; }
    return best;
  }
  /** The part of him nearest to a point. */
  function partAt(f, q) { const J = pose(f); let best; if (!J) return undefined; for (const [a, b, r, part] of fleshOf(f)) { if (S.gone?.[f.ph]?.has(part)) continue; const n = nearest(q, q, J[a], J[b]), d = n.d - r; if (!best || d < best.d) best = { part, d, p: mix(J[a], J[b], n.t) }; } return best; }
  /** What the game itself has done to him, with its own number: a beast's blow hurts the limb that is nearest to it, an arrow the one it sticks in. What a player strikes is counted where he looks (onStruck, onSwing). */
  function onHurt(e) {
    if (!S.limbs) return; const f = [...fights.values()].find((q) => alive(q.e) && q.e.id === e.hurtEntity?.id), s = e.damageSource, p = s?.damagingEntity; if (!f || f.stage !== "fight" || !(e.damage > 0)) return;
    if (p && !isPlayer(p) && !f.foes) { (f.grudge ??= new Map()).set(p.id, { e: p, until: f.clock + 600 }); if (f.grudge.size > 12) f.grudge.delete(f.grudge.keys().next().value); }
    const shot = s.cause === "projectile", l = p?.location; if (!shot && (!p || isPlayer(p))) return; let q;
    if (shot) { if (!f.shotAt || f.clock - f.shotAt.t > 3) return; q = f.shotAt.q; }
    else if (s.cause === "sonicBoom") q = [f.loc.x, f.loc.y + 3, f.loc.z];
    else { const dx = f.loc.x - l.x, dz = f.loc.z - l.z, d = Math.hypot(dx, dz) || 1, k = Math.min(0.9, d / 2); q = [l.x + dx / d * k, l.y + rnd(0.7, 2.3), l.z + dz / d * k]; }
    const n = partAt(f, q); if (n) wound(f, n.part, e.damage, xyz(n.p));
  }
  /** So much of a limb's share of his health, and it gives way: he staggers, and what that limb does is weaker until the next body. */
  function wound(f, part, n, p) {
    if (f.stage !== "fight" || !part || part === "trunk") return; const v = (f.parts[part] ?? 0) + n; f.parts[part] = v;
    if (v < BODIES[f.ph].health * (part === "head" ? 0.27 : S.share?.[f.ph[0]] ?? 0.23) || f.mem.broken.has(part) || f.held || f.clock < (f.mem.steady ?? 0)) return;
    if (part !== "head" && on.lose?.(f, part, p)) return; f.mem.broken.add(part); f.mem.steady = f.clock + 360; f.weakArm = f.mem.broken.has("armR"); f.mode = "act"; f.move = undefined; f.landed = true; setAct(f, "stagger"); f.mem.breath = TEMPER[f.ph].breath; on.broken?.(f, part, p);
  }
  const blame = (f, p, n) => { if (S.counter && isPlayer(p)) (f.swings ??= new Map()).set(p.id, system.currentTick); f.hurtBy.set(p.id, (f.hurtBy.get(p.id) ?? 0) + n); if (S.learn && isPlayer(p)) habit(f).struck(p.id, winding(f)); };
  function onStruck(e) {
    const f = [...fights.values()].find((q) => alive(q.e) && q.e.id === e.hitEntity?.id), p = e.damagingEntity; if (f && S.ruth) f.hurry = Math.min(4, (f.hurry ?? 0) + (p && isPlayer(p) ? 0.35 : 0.8)); if (!f || p?.typeId !== "minecraft:player") return;
    (f.struck ??= new Map()).set(p.id, system.currentTick); const q = limbUnder(f, eye(p), look(p), 6), n = sharp(held(p)); blame(f, p, n);
    if (q) { on.hurt?.(f, q.part, xyz(q.p), true, n, p); wound(f, q.part, n, xyz(q.p)); }
  }
  /** A swing the game thinks went through the air: did it meet an arm, a leg, the head? */
  function onSwing(e) {
    const p = e.player; if (e.swingSource && !["Attack", "Mine", "None"].includes(e.swingSource)) return; const t = system.currentTick;
    for (const f of fights.values()) {
      if (f.stage !== "fight" || !alive(f.e) || p.dimension.id !== f.dim.id) continue; const q = limbUnder(f, eye(p), look(p), HAND); if (!q) continue;
      system.runTimeout(() => { try {
        if (!alive(f.e) || Math.abs((f.struck?.get(p.id) ?? -99) - t) <= 2 || t - ((f.swung ??= new Map()).get(p.id) ?? -99) < 9) return; f.swung.set(p.id, t);
        const n = sharp(held(p)); if (!S.own && f.e.applyDamage(n, { cause: "entityAttack", damagingEntity: p }) === false) return; blame(f, p, n); on.hurt?.(f, q.part, xyz(q.p), false, n, p); wound(f, q.part, n, xyz(q.p));
      } catch (x) { warnOnce("boss-swing", x); } }, 1);
    }
  }
  /** Who shoots him from far is remembered; after some of that he comes. */
  function onShot(e) {
    const t = e.getEntityHit()?.entity, f = [...fights.values()].find((q) => alive(q.e) && q.e.id === t?.id); if (!f || !e.source) return; const l = e.source.location;
    if (Math.hypot(l.x - f.loc.x, l.z - f.loc.z) > 9) f.shots = Math.min(6, f.shots + 1); blame(f, e.source, 6); if (e.location) f.shotAt = { t: f.clock, q: [e.location.x, e.location.y, e.location.z] }; on.shot?.(f, e);
  }
  /** A laser meets its limbs, not its box (lasers.js). Light counts for less than steel in the hand: S.light */
  const rays = {
    /** a blow that has met it already, by somebody who does not aim (another boss, a beast on the zoo's court) */
    blow(e, n, who) { const f = [...fights.values()].find((g) => g.e?.id === e.id); if (!f || f.stage !== "fight") return false; const part = S.meets?.(f) ?? fleshOf(f)[0][3], l = e.location; if (who) blame(f, who, n); on.hurt?.(f, part, { x: l.x, y: l.y + 2, z: l.z }, true, n, undefined); return true; },
    owns: (e) => { for (const f of fights.values()) if (f.e?.id === e.id) return !!S.own; return false; },          // does the script move its health?
    /** is a beam to look for its limbs, and pass by its box? */
    limbs: (e) => { for (const f of fights.values()) if (f.e?.id === e.id) return !!S.own || f.stage === "fight"; return false; },
    meet(dim, from, dir, range) {
      let best; for (const f of fights.values()) { if (f.dim.id !== dim.id || !alive(f.e) || (!S.own && f.stage !== "fight") || Math.hypot(f.loc.x - from.x, f.loc.z - from.z) > range + 14) continue; const q = f.stage === "sleep" ? asleep(f, from, dir, range) : limbUnder(f, [from.x, from.y, from.z], [dir.x, dir.y, dir.z], range); if (q && (!best || q.s * range < best.dist)) best = { dist: Math.max(0.1, q.s * range - 0.3), f, part: q.part }; }
      if (!best) return undefined; const { f, part } = best; return { dist: best.dist, e: { id: f.e.id + part, struck(n, p, q) { if (f.stage === "sleep") { on.woken?.(f, p); return; } if (f.stage !== "fight") return; if (S.own) n *= S.light ?? 0.4; else if (!gone(f, n, p)) return; if (p && Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z) > 9 && f.clock - (f.lit ?? -99) > 30) { f.lit = f.clock; f.shots = Math.min(6, f.shots + 1); } if (p) blame(f, p, n); on.hurt?.(f, part, q, true, n, p); wound(f, part, n, q); } } };
    },
  };
  /** A boss whose health the game itself counts: so much is taken from it */
  const gone = (f, n, p) => { try { deal(f.e, n, p); return alive(f.e); } catch (e) { warnOnce("boss-shot-limb", e); return false; } };
  /** Arrows and tridents: the game stops them at its one upright box, so they flew through every head that sticks out of it (his word, 2027-01-02). Here they meet the limb, a tick ahead */
  const FLYING = ["minecraft:arrow", "minecraft:thrown_trident"];
  function arrows(f) {
    for (const type of FLYING) for (const e of f.dim.getEntities({ type, location: f.loc, maxDistance: (S.long ?? 11) + 5 })) try {
      if (e.typeId !== type || !e.isValid || (f.met ??= new Set()).has(e.id)) continue; const v = e.getVelocity(), n = Math.hypot(v.x, v.y, v.z), p = e.getComponent("minecraft:projectile")?.owner; if (n < 0.3 || !p || !isPlayer(p)) continue;
      const l = e.location, q = limbUnder(f, [l.x, l.y, l.z], [v.x / n, v.y / n, v.z / n], n + 0.3); if (!q) continue; const trident = type !== "minecraft:arrow", hurt = trident ? 8 : Math.max(1, Math.ceil(n * 2)); if (trident) { f.met.add(e.id); e.clearVelocity(); } else e.remove();          // a trident is somebody's: it only falls
      try { p.playSound("random.bowhit"); } catch { /* */ } if (!S.own && !gone(f, hurt, p)) return; if (Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z) > 9) f.shots = Math.min(6, f.shots + 1); blame(f, p, hurt); on.hurt?.(f, q.part, xyz(q.p), true, hurt, p); wound(f, q.part, hurt, xyz(q.p));
    } catch (x) { warnOnce("boss-arrow", x); }
  }
  function asleep(f, from, dir, range) { const J = pose(f); if (!J) return undefined; const a = [from.x, from.y, from.z], b = [a[0] + dir.x * range, a[1] + dir.y * range, a[2] + dir.z * range]; let best; for (const [u, v, r, part] of fleshOf(f)) { const q = nearest(a, b, J[u], J[v]); if (q.d < r && (!best || q.s < best.s)) best = { part, s: q.s }; } return best; }
  BODIES_OF_LIMBS.add(rays);          // every boss: until 2.113.2 guns met Ares and Humbaba only at their box
  /** A thrown thing sticks in the limb it meets, and stays in that limb (chainsword.js: bigTargets). */
  function limbAt(dim, l) {
    for (const f of fights.values()) {
      if (f.stage !== "fight" || f.dim.id !== dim.id || !alive(f.e) || Math.hypot(l.x - f.loc.x, l.z - f.loc.z) > (S.long ?? 11)) continue; const J = pose(f), q = [l.x, l.y, l.z];
      for (const [a, b, r, part] of fleshOf(f)) {
        if (S.gone?.[f.ph]?.has(part)) continue; const n = nearest(q, q, J[a], J[b]); if (n.d >= r + 0.3) continue;
        return { e: f.e, where: () => { const M = pose(f); return M ? xyz(mix(M[a], M[b], n.t)) : undefined; }, struck: (h, p, at) => { blame(f, p, h); on.hurt?.(f, part, at, true, h, p); wound(f, part, h, at); } };
      }
    }
  }

  // ---- one tick of one fight
  function step(f) {
    f.clock++;
    for (let i = f.q.length - 1; i >= 0; i--) if (f.q[i] && f.q[i].at <= f.clock) { const { fn } = f.q.splice(i, 1)[0]; try { fn(); } catch (e) { warnOnce("boss-later", e); } }
    f.more = f.more.filter((m) => { if (f.clock < m.until && alive(m.e)) return true; try { if (alive(m.e)) m.e.remove(); } catch {} return false; });
    if (f.stage === "over") return;
    if (!f.e && f.stage === "change") return;                                      // nothing of him is there for a moment
    if (!alive(f.e)) { if (f.clock > 2) drop(f); return; }
    if (f.stage === "fight") try { arrows(f); } catch (e) { warnOnce("boss-arrows", e); }
    f.before = f.loc; f.yawBefore = f.yaw; f.loc = { ...f.e.location };
    const a = act(f); if (a.coat) { let c = a.coat[0][1]; for (const [t, n] of a.coat) if (f.t >= t) c = n; if (c !== f.coat) { f.coat = c; set(f.e, "qol:coat", c); } }
    if (f.stage === "fight" && on.busy?.(f)) {                                       // something else moves him (he dances): his own will waits, and so does his end
      if (f.mode !== "think" || f.act !== "idle") { freeHeld(f); f.mode = "think"; f.move = undefined; f.tired = false; f.landed = true; setAct(f, "idle"); }
      f.wait = 14; f.vx = f.vz = undefined; f.runs = f.prowl = f.pivot = false; f.spin = 0; f.t++; try { f.yaw = f.e.getRotation().y; } catch {} flying(f); return;
    }
    if (f.stage !== "fight") { if (on.stage?.(f, a)) return; if (f.stage === "change" || f.stage === "dying") { drive(f, 0, 0); for (const e of a.ev ?? []) if (e[0] === f.t) on.event?.(f, e[1], e[2]); } f.t++; return; }
    const p = pickTarget(f);
    if (!p) { if (++f.alone > 100) on.lost?.(f); } else f.alone = 0;
    let spent = false; try { spent = f.e.getProperty("qol:beaten") === true; } catch {}
    if (spent) return on.change?.(f);
    f.quarry = p; if (f.hurry) f.hurry = Math.max(0, f.hurry - 0.02); if (p) { watch(f, p); if (S.trample) trample(f, p); const s = see(f, p); f.back = Math.abs(s.a) > 115 && s.d < (S.hind ?? 6) ? f.back + 1 : Math.max(0, f.back - 2); f.away = s.d > (S.gap ?? 12.5) ? f.away + 1 : 0; f.under = s.d < (S.lap ?? 2.6) && Math.abs(s.a) < 115 ? Math.min(90, f.under + 1) : Math.max(0, f.under - 2); if (f.clock % 60 === 0) f.shots = Math.max(0, f.shots - 1); }
    if (S.gaze) gazing(f, p);
    study(f, p); on.tick?.(f, p); steps(f); flying(f); if (f.owed) follow(f);
    if (f.mode === "glide" && p) glide(f, p); else if (f.mode === "act") {          // at 1.5 times the drawn speed every other tick counts double
      f.sub = (f.sub ?? 0) + (f.tempo ?? 1); let n = Math.floor(f.sub + 1e-6); f.sub -= n; f.sum = { x: 0, z: 0 }; const was = f.act; while (n-- > 0) { f.more_ = n > 0; playMove(f, p); if (f.mode !== "act" || f.act !== was || f.t === 0) { if (f.more_ && f.mode === "act") drive(f, f.sum.x, f.sum.z); f.more_ = false; break; } } f.more_ = false;
    } else if (p && on.own?.(f, p)) f.t += f.act === "idle" ? 1 : f.rate ?? 1;          // it goes somewhere for a reason of its own (the twins side by side): nothing else is thought of meanwhile
    else if (p) { think(f, p); if (f.mode === "think") f.t += f.act === "idle" ? 1 : f.rate ?? 1; } else { drive(f, 0, 0); if (f.act !== "idle") setAct(f, "idle"); f.t++; }
    if (f.act === "stagger" && f.mode === "act" && f.t >= act(f).n) rest(f, 26);
  }
  function listen() {
    world.afterEvents.entityHitEntity.subscribe((e) => { try { onStruck(e); } catch (x) { warnOnce("boss-struck", x); } });
    try { world.afterEvents.playerSwingStart.subscribe((e) => { try { onSwing(e); } catch (x) { warnOnce("boss-swing0", x); } }); } catch (x) { warnOnce("boss-noswing", x); }
    if (S.ruth || S.heals) try { world.afterEvents.itemStartUse.subscribe((e) => { try { const i = e.itemStack, food = /potion|apple|stew|soup|milk|bottle/.test(i?.typeId ?? "") || !!i?.getComponent?.("minecraft:food"); if (food) for (const f of fights.values()) if (f.stage === "fight" && f.quarry?.id === e.source?.id) f.heals = f.clock; } catch (x) { warnOnce("boss-heals", x); } }); } catch (x) { warnOnce("boss-noheal", x); }
    if (S.limbs) world.afterEvents.entityHurt.subscribe((e) => { system.run(() => { try { onHurt(e); } catch (x) { warnOnce("boss-hurt", x); } }); });          // a tick later: then it is known where the arrow stuck
    world.afterEvents.projectileHitEntity.subscribe((e) => { try { onShot(e); } catch (x) { warnOnce("boss-shot", x); } });
  }
  /** The song of the fight, null for silence, undefined when the boss has nothing to say here (radio.js). */
  const songFor = (p) => { for (const f of fights.values()) if (f.song !== undefined && p.dimension.id === f.dim.id && Math.hypot(p.location.x - f.base.x, p.location.z - f.base.z) < 64 && Math.abs(p.location.y - f.base.y) < 40) return f.song; return undefined; };
  return { toss, flying, S, fights, act, setAct, pose, drive, body, extra, start, drop, ready, watch, see, begin, playMove, rest, act_on, execute, harm, bite, meets, vigour, worth, links, scored, habit, bared, slam, holdOn, freeHeld, limbUnder, wound, onStruck, onSwing, onShot, onHurt, limbAt, step, listen, songFor };
}
