// THE BLACK PHOENIX (T64), phase 4 of Ares and no fight. His orders: .synaptic/playgrounds/T64-ares/fight.md. Its moves: tools/ares/phoenix.py; clips and ticks: ares_data.js, body 4.
// It comes out of the split back of the Forgotten Abomination (hatch, called by ares.js), shut in its own wings; spreads them, roars, flies up, finds the lid of the shaft shut, falls. There it lies like a wet bird. Whoever LOOKS at it instead of striking it is understood, the sooner the longer
// he looks; then it lifts its head and looks at the lever, and only from then on the lever lives (o.arm). Struck, it throws itself back from you, screaming, and trusts nobody: it begins from nothing again (my choice; asked).
// The lid open: it looks up, shakes itself, looks at you, flies. In the middle of its flight a spark falls, and is a Phoenix Down when it touches the ground; and the Tantalum Upgrade with it.
// One bird for the whole world. Grown, on its nest: phoenix_nest.js, which carries the table STAGE on. What it remembers: world property "qol:phoenix" { free: day, by: [ids of those who were there] }. NOT TESTED IN GAME.
import { world, system, ItemStack } from "@minecraft/server";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";
import { BODIES } from "./ares_data.js";
const ACTS = BODIES[4].acts, ID = BODIES[4].id, MEMORY = "qol:phoenix", DOWN = "qol:phoenix_down", TEMPLATE = "qol:tantalum_upgrade";
export const TRUST = 300, LIFTS = 0.45;          // ticks of being looked at until it knows what it wants to show you; the share of them at which it lifts its head
const PULL = 0.055, rnd = (a, b) => a + Math.random() * (b - a), D2R = Math.PI / 180;
export const birds = [];          // at most one; a list, so that a test can hold several
const facing = (a, b) => (Math.atan2(-(b.x - a.x), b.z - a.z) / D2R + 360) % 360, off = (from, to) => ((to - from + 540) % 360) - 180;
export const sound = (b, id, pitch = 1, volume = 2, l = b.loc) => { try { b.dim.playSound(id, l, { pitch, volume }); } catch {} }, puff = (b, id, l) => { try { b.dim.spawnParticle(id, l); } catch {} };
export const people = (b, r = 60) => { try { return b.dim.getPlayers({ location: b.loc, maxDistance: r }); } catch { return []; } }; export const tell = (b, t) => { for (const p of people(b, 90)) try { p.sendMessage(t); } catch {} };
const nearest = (b, r) => people(b, r).sort((p, q) => Math.hypot(p.location.x - b.loc.x, p.location.z - b.loc.z) - Math.hypot(q.location.x - b.loc.x, q.location.z - b.loc.z))[0];
export const feathers = (b, n, r = 2) => { for (let i = 0; i < n; i++) puff(b, "minecraft:basic_smoke_particle", { x: b.loc.x + rnd(-r, r), y: b.loc.y + rnd(0.5, 3), z: b.loc.z + rnd(-r, r) }); };
export function act(b, name) { b.act = name; b.t = 0; try { b.e.setProperty("qol:act", ACTS[name].i); } catch (e) { warnOnce("phoenix-act", e); } }
export const go = (b, stage, name) => { b.stage = stage; b.since = 0; act(b, name); };
export const SAYS = {
  squelch: (b) => { sound(b, "mob.slime.big", 0.45, 3); for (let i = 0; i < 5; i++) puff(b, "qol:gore", { x: b.loc.x + rnd(-1, 1), y: b.loc.y + 1.5, z: b.loc.z + rnd(-1, 1) }); }, step: (b) => { sound(b, "mob.ravager.step", 0.9, 1.2); feathers(b, 2, 1.5); }, rustle: (b) => sound(b, "mob.phantom.flap", 0.5, 2.5), unfold: (b) => { sound(b, "mob.phantom.flap", 0.35, 4); sound(b, "mob.enderdragon.flap", 0.6, 3); },
  scream: (b) => { sound(b, "mob.enderdragon.growl", 1.25, 4); sound(b, "mob.phantom.death", 0.5, 5); try { b.dim.runCommand(`camerashake add @a[x=${b.loc.x.toFixed(0)},y=${b.loc.y.toFixed(0)},z=${b.loc.z.toFixed(0)},r=40] 0.4 1.2 positional`); } catch {} }, sniff: (b) => sound(b, "mob.horse.breathe", 1.3, 2), beat: (b) => { sound(b, "mob.enderdragon.flap", 0.8, 3); if (b.low) feathers(b, 8, 4); },
  clang: (b) => { const l = { ...b.loc, y: b.loc.y + 3 }; sound(b, "random.anvil_land", 0.35, 6, l); sound(b, "mob.phantom.hurt", 0.5, 5, l); feathers(b, 20); }, slam: (b) => { sound(b, "mace.heavy_smash_ground", 0.7, 3); feathers(b, 24, 4); }, thud: (b) => sound(b, "mob.ravager.step", 0.7, 2), moan: (b) => sound(b, "mob.phantom.idle", 0.5, 3), shriek: (b) => sound(b, "mob.phantom.hurt", 0.9, 4), wheeze: (b) => sound(b, "mob.horse.breathe", 0.8, 1.2), coo: (b) => sound(b, "mob.phantom.idle", 0.8, 1.6),
};
export const memory = () => { try { return JSON.parse(world.getDynamicProperty(MEMORY) ?? "null"); } catch { return null; } };
export const remember = (m) => { try { world.setDynamicProperty(MEMORY, JSON.stringify(m)); } catch (e) { warnOnce("phoenix-memory", e); } };
export const forget = () => { try { world.setDynamicProperty(MEMORY, undefined); } catch {} };
/** o: mid (the middle of the floor), ring (how far from it it may lie), lid (height of the lid, none under the sky), lever (where the lever is), isOpen(), arm(), gone(bird) */
export function hatch(dim, at, yaw, o = {}, stage = "birth") {
  let e; try { e = dim.spawnEntity(ID, at); } catch (x) { warnOnce("phoenix-spawn", x); return undefined; } const b = { e, dim, loc: { ...at }, yaw, o, vy: 0, trust: 0, look: 0, n: 0, calm: 0, floor: o.floor ?? o.mid?.y ?? at.y, from: { ...at } }; birds.push(b); go(b, stage, stage === "lie" ? "lie" : stage); move(b); return b;
}
export function drop(b) { if (b.husk) { for (let i = 0; i < 20; i++) try { const l = b.husk.location; b.dim.spawnParticle("minecraft:basic_smoke_particle", { x: l.x + rnd(-3, 3), y: l.y + rnd(0, 2), z: l.z + rnd(-3, 3) }); } catch {} try { b.husk.remove(); } catch {} } const i = birds.indexOf(b); if (i >= 0) birds.splice(i, 1); try { b.e.remove(); } catch {} }
function move(b) { try { b.e.teleport(b.loc, { rotation: { x: 0, y: b.yaw } }); } catch (e) { warnOnce("phoenix-move", e); } }
export function looking(b, to) { const d = to ? off(b.yaw, facing(b.loc, to)) : 0, want = Math.max(-1, Math.min(1, d / 60)); b.look += Math.max(-0.07, Math.min(0.07, want - b.look)); const l = Math.round(b.look * 20); if (l !== b.shown) { b.shown = l; try { b.e.setProperty("qol:look", l); } catch {} } return d; }
export const turn = (b, to, most) => { const d = off(b.yaw, facing(b.loc, to)); b.yaw = (b.yaw + Math.max(-most, Math.min(most, d)) + 360) % 360; };
/** does he look at it: its breast less than 15 degrees off the middle of his screen, more when it is close */
export function watched(b, p) { let h, v; try { h = p.getHeadLocation(); v = p.getViewDirection(); } catch { return false; } const x = b.loc.x - h.x, y = b.loc.y + 1 - h.y, z = b.loc.z - h.z, d = Math.hypot(x, y, z); return d < 48 && (x * v.x + y * v.y + z * v.z) / d > Math.cos(Math.max(15, 200 / d) * D2R); }
/** where it comes down: near the middle, not on what it came out of, and on nobody's head */
function bed(b) { const m = b.o.mid ?? b.from, all = people(b, 60); let best; for (let i = 0; i < 48; i++) { const a = i * 0.3927, r = 3 + Math.floor(i / 16) * 4.5, q = { x: m.x + Math.cos(a) * r, z: m.z + Math.sin(a) * r }, d = Math.min(10, Math.hypot(q.x - b.from.x, q.z - b.from.z)) * 2 + Math.min(9, ...all.map((p) => Math.hypot(q.x - p.location.x, q.z - p.location.z))) * 2 - r * 0.3; if (!best || d > best.d) best = { ...q, d }; } return { x: best.x, z: best.z }; }
/** Flight is blows, not a lift (his word, 2027-01-01, 21:51): while the wings go down it is thrown upwards, then it hangs, sinks a little, and is thrown again. tick: since the blow began; every BEAT ticks one (the clips climb and takeoff have the same) */
export const BEAT = ACTS.climb.n, BLOW = 4, SECOND = Math.round(BEAT * 0.42);          // two blows a beat: the first pair of wings, then the second (phoenix.py: APART)
function thrown(b, tick, power) { const k = ((tick % BEAT) + BEAT) % BEAT; if (tick >= 0 && (k < BLOW || k >= SECOND && k < SECOND + BLOW)) b.vy += power * 0.83; b.vy = (b.vy - 0.016) * 0.885; b.loc.y += b.vy; const m = b.o.mid; if (m) { b.loc.x += (m.x - b.loc.x) * 0.06; b.loc.z += (m.z - b.loc.z) * 0.06; } }
const freed = (b) => !b.o.lid || b.o.isOpen?.();
/** the two things that fall out of its flight */
export const sparks = [];
function gifts(b) { if (b.given) return; b.given = true; const m = { ...b.loc }; sparks.push({ dim: b.dim, x: m.x + 1.2, y: m.y - 1, z: m.z, item: DOWN, floor: b.floor, t: 0 }, { dim: b.dim, x: m.x - 1.5, y: m.y - 2.5, z: m.z + 1, item: TEMPLATE, floor: b.floor, t: 0 }); }
function falling() {
  for (const s of [...sparks]) { s.t++; s.y -= s.item === DOWN ? 0.16 : 0.2; s.x += Math.sin(s.t * 0.11) * 0.05; s.z += Math.cos(s.t * 0.09) * 0.05; const l = { x: s.x, y: s.y, z: s.z }; try { if (s.item === DOWN) { s.dim.spawnParticle("minecraft:endrod", l); if (s.t % 3 === 0) s.dim.spawnParticle("minecraft:totem_particle", l); } else if (s.t % 2) s.dim.spawnParticle("minecraft:blue_flame_particle", l); if (s.t % 16 === 0) s.dim.playSound("block.amethyst_block.chime", l, { pitch: s.item === DOWN ? 1.4 : 0.8, volume: 2 }); } catch {}
    let ground = s.y <= s.floor + 0.3; try { ground ||= !s.dim.getBlock(l)?.isAir && s.t > 10; } catch {} if (!ground) continue; sparks.splice(sparks.indexOf(s), 1); l.y = Math.max(l.y + 0.4, s.floor + 0.3);
    try { const i = s.dim.spawnItem(new ItemStack(s.item, 1), l); i.clearVelocity?.(); } catch (e) { warnOnce("phoenix-gift", e); } try { if (s.item === DOWN) for (let i = 0; i < 4; i++) s.dim.spawnParticle("minecraft:totem_particle", l); s.dim.playSound("beacon.activate", l, { pitch: s.item === DOWN ? 1.6 : 0.9, volume: 2 }); } catch {} }
}
export const STAGE = {
  birth(b) { if (b.t >= ACTS.birth.n) { go(b, "takeoff", "takeoff"); if (b.o.lid && !freed(b)) tell(b, "§7§oIt has smelled the sky."); } },
  takeoff(b) { b.low = true; if (b.t >= 8) thrown(b, b.t - 8, b.t < 8 + BEAT ? 0.42 : 0.34); if (b.t >= ACTS.takeoff.n) b.o.off ? b.o.off(b) : go(b, "climb", "climb"); },
  climb(b) {
    b.low = b.since < 14; thrown(b, b.since, 0.34); const lid = b.o.lid ?? b.floor + 46; if (!freed(b) && b.loc.y > lid - 6) { b.loc.y = lid - 6; go(b, "bump", "bump"); return; }
    if (!freed(b)) return; if (b.loc.y > b.floor + (lid - b.floor) * 0.4) gifts(b); if (b.loc.y > lid - 22) go(b, "dart", "dart");          // it shuts its wings before the hole: the lid is narrower than it is wide
  },
  dart(b) { b.vy = Math.min(1.7, b.vy + 0.09); b.loc.y += b.vy; const m = b.o.mid; if (m) { b.loc.x += (m.x - b.loc.x) * 0.2; b.loc.z += (m.z - b.loc.z) * 0.2; } gifts(b); if (b.loc.y > (b.o.lid ?? b.floor + 46) + 45) away(b); },
  bump(b) { if (b.t >= ACTS.bump.n) { b.vy = 0; b.to = bed(b); tell(b, "§7§oThe lid was made for something stronger than it."); go(b, "fall", "tumble"); } },
  fall(b) { b.vy -= PULL; b.loc.y += b.vy; b.loc.x += (b.to.x - b.loc.x) * 0.05; b.loc.z += (b.to.z - b.loc.z) * 0.05; if (b.loc.y <= b.floor) { b.loc.y = b.floor; b.loc.x = b.to.x; b.loc.z = b.to.z; b.vy = 0; const p = nearest(b, 60); if (p) b.yaw = (facing(b.loc, p.location) + 340) % 360; go(b, "splat", "splat"); } },
  splat(b) { if (b.t >= ACTS.splat.n) go(b, "lie", "lie"); },
  /** it lies there, wet, and looks at you */
  lie(b) { const p = trusting(b); if (freed(b) && b.since > 40) return go(b, "rise", "rise"); if (b.trust > TRUST * LIFTS && b.calm > 30) { tell(b, "§7§oIt has stopped shaking."); return go(b, "lift", "lift"); } if (p && Math.abs(looking(b, p.location)) > 70) turn(b, p.location, 0.6); },
  flinch(b) { if (b.t >= ACTS.flinch.n) go(b, "lie", "lie"); },
  recoil(b) { if (b.t < 28 && b.push) { b.loc.x += b.push.x; b.loc.z += b.push.z; const m = b.o.mid, r = m && Math.hypot(b.loc.x - m.x, b.loc.z - m.z), most = (b.o.ring ?? 30) - 9; if (r > most) { b.loc.x = m.x + (b.loc.x - m.x) * most / r; b.loc.z = m.z + (b.loc.z - m.z) * most / r; } } b.low = true; if (b.t >= ACTS.recoil.n) go(b, "lie", "lie"); },
  lift(b) { if (b.t >= ACTS.lift.n) go(b, "hope", "hope"); },
  /** and now from you to the lever, and back to you */
  hope(b) {
    const p = trusting(b); if (freed(b) && b.since > 20) return go(b, "rise", "rise"); const known = b.trust >= TRUST, l = b.o.lever;
    if (known && !b.told) { b.told = b.n; b.o.arm?.(); tell(b, "§7§oIt looks at you. Then past you, at the lever. Then at you."); }
    const at = known && l && b.since % 130 < 75 ? l : p?.location; if (at) { const d = looking(b, at); if (Math.abs(d) > 48) turn(b, at, 1.1); }
    if (known && b.n - b.told > 130 && !b.there && way_(b)) go(b, "walk", "stalk");
  },
  /** on the wrists of its lower wings, as he went on his, to the lever it cannot pull */
  walk(b) {
    trusting(b); if (freed(b)) return go(b, "rise", "rise"); const w = way_(b); if (!w || b.since > 400) { b.there = true; return go(b, "hope", "hope"); }
    const d = off(b.yaw, w.yaw); b.yaw = (b.yaw + Math.max(-2.2, Math.min(2.2, d)) + 360) % 360; looking(b, b.o.lever); if (Math.abs(d) > 50) return; const a = b.yaw * D2R; b.loc.x -= Math.sin(a) * PACE; b.loc.z += Math.cos(a) * PACE;
  },
  rise(b) { const p = nearest(b, 60); if (b.t < 24 || b.t > 64) looking(b, undefined); else if (p) looking(b, p.location); if (b.t === 30 && !b.o.wild) tell(b, "§7§oLight. It had forgotten."); if (b.t >= ACTS.rise.n) { b.vy = 0; go(b, "takeoff", "takeoff"); } },
};
const PACE = 50 / 16 / ACTS.stalk.n;          // blocks a tick: as far as its feet carry it (tools/ares/gaits.py: BULL, walk, one stride)
/** which way to the lever, round what it came out of; nothing when it is there, or something stands before it */
function way_(b) {
  const l = b.o.lever; if (!l || Math.hypot(l.x - b.loc.x, l.z - b.loc.z) < 7) return undefined; const m = b.o.mid, r = m && Math.hypot(b.loc.x - m.x, b.loc.z - m.z), most = (b.o.ring ?? 30) - 8; if (r > most && Math.hypot(l.x - m.x, l.z - m.z) > r) return undefined;
  let yaw = facing(b.loc, l); const h = Math.hypot(b.from.x - b.loc.x, b.from.z - b.loc.z), d = off(yaw, facing(b.loc, b.from)); if (b.husk && h < 11 && Math.abs(d) < 65) yaw += d > 0 ? d - 65 : d + 65;
  const a = yaw * D2R; try { const q = b.dim.getBlock({ x: b.loc.x - Math.sin(a) * 3, y: b.loc.y + 1.3, z: b.loc.z + Math.cos(a) * 3 }); if (q && !q.isAir) return undefined; } catch { return undefined; } return { yaw };
}
function trusting(b) { b.calm++; const all = people(b, 48), p = nearest(b, 48), eyes = all.some((q) => watched(b, q)); b.trust += eyes ? 1 : all.length ? 0.15 : 0; if (eyes && !b.seen && b.calm > 20) { b.seen = true; tell(b, "§7§oYou look at it. It looks at you."); } return p; }
let angry = () => {}; export const onStruck = (f) => { angry = f; };          // phoenix_nest.js
/** somebody has struck it. It cannot be hurt any more than it is; but it notices */
export function struck(b, by) {
  if (b.o.wild) { angry(b); return; } if (b.stage === "lie" || b.stage === "hope" || b.stage === "lift" || b.stage === "walk" || b.stage === "flinch") { b.calm = 0; b.trust = 0; b.there = false; b.seen = false; if (b.stage === "flinch") return; if (b.calmer > b.n) return go(b, "flinch", "flinch"); b.calmer = b.n + 90; const q = by?.location ?? b.from, a = Math.atan2(b.loc.z - q.z, b.loc.x - q.x); b.push = { x: Math.cos(a) * 0.3, z: Math.sin(a) * 0.3 }; if (by) b.yaw = facing(b.loc, q); tell(b, "§c§oIt thinks you are one of them."); go(b, "recoil", "recoil"); }
}
function away(b) { const by = people(b, 120).map((p) => p.id); try { world.setDynamicProperty(MEMORY, JSON.stringify({ free: world.getDay?.() ?? 0, by })); } catch (e) { warnOnce("phoenix-memory", e); } tell(b, "§6§oIt does not look back. It will know you."); tell(b, "§7§oIt flies north-west, to the three mountains, and the middle one of them: Pavonis."); b.gone = true; drop(b); b.o.gone?.(b); }
export function step(b) { let ok = true; try { ok = b.e.isValid !== false; } catch { ok = false; } if (!ok) { const i = birds.indexOf(b); if (i >= 0) birds.splice(i, 1); b.o.lost?.(b); return; } b.n++; for (const e of ACTS[b.act].ev ?? []) if (e[0] === b.t) try { SAYS[e[1]]?.(b); } catch (x) { warnOnce("phoenix-says", x); } STAGE[b.stage](b); if (b.gone) return; b.t++; b.since++; const a = ACTS[b.act]; if (a.loop) b.t %= a.n; move(b); }
export const tick = () => { for (const b of [...birds]) try { step(b); } catch (e) { warnOnce("phoenix-step", e); } if (sparks.length) falling(); };
export function initPhoenix() { system.runInterval(timed("phoenix", tick), 1); world.afterEvents.entityHitEntity.subscribe((e) => { const b = birds.find((q) => q.e.id === e.hitEntity?.id); if (b) struck(b, e.damagingEntity); }); world.afterEvents.projectileHitEntity?.subscribe((e) => { const t = e.getEntityHit?.()?.entity, b = t && birds.find((q) => q.e.id === t.id); if (b) struck(b, e.source); }); }
