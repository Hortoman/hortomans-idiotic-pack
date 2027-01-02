// FOR CLAUDE: read ../docs/LASER_GUNS.md first. LASERS. 2.19.0 (owner 2026-12-25: "laser guns work strange, maybe we should use only the beam and not the particle and make it a hitscan weapon, as
// its showing in strange directions"): every laser is HITSCAN now. `shoot` casts a ray, hurts the first thing in it and draws one straight `qol:beam` whose direction and length are entity
// properties (so it cannot point the wrong way the way the arrow model did). No particle trail. The gun alien still "fires" a `qol:laser_red` (invisible); this file turns it into a ray.
// Kept: the light block (at the impact), the 1 % gun jam, bloom / misfire. NOT TESTED IN GAME: the rays, applyDamage, how the beam looks, light block ids.
import { world, system, BlockPermutation } from "@minecraft/server";
import { warnOnce, eyeOf } from "./util.js";
import { wound, isDown, WINDOW } from "./gun_damage.js";
import { ribbon } from "./gun_feel.js";
import { once } from "./exo.js";
export { wound, WINDOW };

export const LASERS = { red: "qol:laser_red", green: "qol:laser_green", blue: "qol:laser_blue" };
export const COLOURS = { red: 0, green: 1, blue: 2 };
export const BEAM = "qol:beam";
export const RANGE = 48;        // blocks a ray reaches
export const BEAM_TICKS = 4;    // how long the beam stays on screen
const GUN = "qol:alien_gun";
export const JAM_FUSE = 40;
export const JAM_CHANCE = 0.01;
export const AIM_RANGE = 40;
// 2.7.0 (owner: "add a bloom to the aliens shots so that he is a bit inaccurate ... make sure he can misfire"): every shot is aimed with a random error. BLOOM_DEG = the usual error (a uniform
// point in a cone of this half-angle, so most shots land near the chest but many pass by), WILD_CHANCE of the shots are a real MISFIRE with a much wider cone.
export const BLOOM_DEG = 4;
export const WILD_CHANCE = 0.2;
export const WILD_DEG = 16;
const lights = new Set();       // { dim, x, y, z }   light blocks a beam placed
let lightMode = 0;              // 0 = untried, 1 = light_block_12, 2 = light_block + state, -1 = no light blocks here

function setLight(dim, x, y, z) {
  const b = dim.getBlock({ x, y, z });
  if (!b || b.typeId !== "minecraft:air") return false;
  if (lightMode <= 0 || lightMode === 1) {
    try { b.setType("minecraft:light_block_12"); lightMode = 1; return true; } catch (e) { if (lightMode === 1) return false; }
  }
  if (lightMode <= 0 || lightMode === 2) {
    try { b.setPermutation(BlockPermutation.resolve("minecraft:light_block", { block_light_level: 12 })); lightMode = 2; return true; } catch (e) { warnOnce("laser-light", e); lightMode = -1; }
  }
  return false;
}
function clearLight(l) {
  try {
    const b = l.dim.getBlock({ x: l.x, y: l.y, z: l.z });
    if (b && /light_block/.test(b.typeId)) b.setType("minecraft:air");
  } catch { /* chunk unloaded */ }
}

const isTamed = (e) => { try { return !!e.getComponent("minecraft:type_family")?.hasTypeFamily("qol_tamed"); } catch { return false; } };
function ownerOf(laser, dim) {
  let owner; try { owner = laser.getComponent("minecraft:projectile")?.owner; } catch { /* property missing */ }
  if (owner?.typeId === GUN) return owner;
  owner = undefined; let best = 4;
  for (const g of dim.getEntities({ type: GUN, location: laser.location, maxDistance: 4 })) { const d = Math.hypot(g.location.x - laser.location.x, g.location.z - laser.location.z); if (d < best) { best = d; owner = g; } }
  return owner;
}
// a laser that has just appeared: if the gun alien shot it, 5 % of the time it jams
function jamCheck(laser, dim, owner) {
  const has = (t) => { try { return owner.hasTag(t); } catch { return false; } };
  if (has("qolzoo_fight")) return false;   // in the arena it shoots for real and never jams
  if (has("qol_jammed")) { try { laser.remove(); } catch {} return true; }   // a jammed gun fires nothing more
  if (has("qol_tamed") || isTamed(owner) || Math.random() >= JAM_CHANCE) return false;          // glasses: a tamed gun alien never jams
  try { owner.addTag("qol_jammed"); owner.triggerEvent("qol:jam"); } catch (e) { warnOnce("laser-jam-event", e); }
  try { laser.remove(); } catch { /* already gone */ }
  try { dim.spawnParticle("minecraft:basic_smoke_particle", owner.location); } catch {}
  try { dim.runCommand(`playsound random.fizz @a ${owner.location.x} ${owner.location.y} ${owner.location.z} 1 0.6`); } catch {}
  for (let i = 0; i < JAM_FUSE; i += 5) system.runTimeout(() => { try { if (owner.isValid) { const o = owner.location; dim.runCommand(`playsound note.bit @a ${o.x} ${o.y} ${o.z} 1 ${(1.2 + i / JAM_FUSE).toFixed(2)}`); } } catch {} }, i);
  return true;
}

/** `dir` (unit vector) turned by a random angle of up to `deg` degrees (uniform over the cone's disc). Pure maths, tested. */
export function bloom(dir, deg, rnd = Math.random) {
  const ang = Math.sqrt(rnd()) * deg * Math.PI / 180, rot = rnd() * Math.PI * 2;
  let ux = 0, uy = 1, uz = 0; if (Math.abs(dir.y) > 0.95) { ux = 1; uy = 0; }      // any vector not parallel to dir
  let ax = uy * dir.z - uz * dir.y, ay = uz * dir.x - ux * dir.z, az = ux * dir.y - uy * dir.x; const al = Math.hypot(ax, ay, az) || 1; ax /= al; ay /= al; az /= al;   // axis 1
  const bx = dir.y * az - dir.z * ay, by = dir.z * ax - dir.x * az, bz = dir.x * ay - dir.y * ax;                                                                   // axis 2
  const s = Math.sin(ang), c = Math.cos(ang), px = Math.cos(rot) * s, py = Math.sin(rot) * s;
  const out = { x: dir.x * c + ax * px + bx * py, y: dir.y * c + ay * px + by * py, z: dir.z * c + az * px + bz * py }, n = Math.hypot(out.x, out.y, out.z) || 1;
  return { x: out.x / n, y: out.y / n, z: out.z / n };
}

const add = (a, d, k) => ({ x: a.x + d.x * k, y: a.y + d.y * k, z: a.z + d.z * k });
const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
const len = (v) => Math.hypot(v.x, v.y, v.z);

// yaw / pitch (Minecraft degrees: yaw 0 = south, pitch down = positive) and length of the line a -> b
export function beamAngles(a, b) {
  const d = sub(b, a), n = len(d) || 1;
  return { yaw: (Math.atan2(-d.x, d.z) * 180) / Math.PI, pitch: (-Math.asin(Math.max(-1, Math.min(1, d.y / n))) * 180) / Math.PI, length: n };
}

function light(dim, at) {
  if (lightMode === -1) return;
  const x = Math.floor(at.x), y = Math.floor(at.y), z = Math.floor(at.z);
  try {
    if (!setLight(dim, x, y, z)) return;
    const l = { dim, x, y, z }; lights.add(l);
    system.runTimeout(() => { clearLight(l); lights.delete(l); }, BEAM_TICKS);
  } catch (e) { warnOnce("laser-light", e); }
}

/** The visible line from a to b: one ribbon (gun_feel.js). A shotgun used to set ten entities in the world for each blast, and the ribbon costs the server nothing. If the game refuses it, the entity of 2.19.0 */
let ribbons = true;
export function drawBeam(dim, a, b, colour, wide) {
  if (ribbons && dim.spawnParticle) { try { ribbon(dim, a, b, colour, wide); return; } catch (e) { warnOnce("laser-ribbon", e); if (!/unloaded|LocationIn|OutOf/i.test(String(e?.name) + e)) ribbons = false; } }
  const g = beamAngles(a, b);
  try {
    const e = dim.spawnEntity(BEAM, a);
    try { e.setRotation({ x: 0, y: 0 }); } catch {}
    e.setProperty("qol:colour", COLOURS[colour] ?? 0);
    e.setProperty("qol:yaw", g.yaw);
    e.setProperty("qol:pitch", g.pitch);
    e.setProperty("qol:length", Math.min(64, g.length));
    system.runTimeout(() => { try { e.remove(); } catch {} }, BEAM_TICKS);
  } catch (err) { warnOnce("laser-beam", err); }
}

// Big bodies whose box says nothing about where their flesh is (the pale hydra) answer for themselves: { owns(entity), meet(dim, from, dir, range) -> { dist, e: { id, struck(damage, shooter, point) } } }
export const BODIES_OF_LIMBS = new Set();
/** pet_guns.js: fire(alien, dim, target, from) for an alien who holds a gun somebody gave him; true if it has shot */
export const PET = { fire: undefined };
// one ray from `from` along `dir`: how far it gets and the living thing (if any) that stops it
function cast(dim, from, dir, range, shooter, skip) {
  let dist = range, hit, face;
  try {
    const b = dim.getBlockFromRay(from, dir, { maxDistance: range, includeLiquidBlocks: false, includePassableBlocks: false });
    if (b) { dist = Math.min(range, len(sub(add(b.block.location, b.faceLocation, 1), from))); face = b.face ?? "Up"; }
  } catch (e) { warnOnce("laser-ray-block", e); }
  try {
    const found = dim.getEntitiesFromRay(from, dir, { maxDistance: Math.max(0.1, dist) }).sort((p, q) => p.distance - q.distance);
    for (const f of found) {
      const e = f.entity;
      if ([...BODIES_OF_LIMBS].some((b) => (b.limbs ?? b.owns)(e))) continue;
      if (e.id === shooter?.id || f.distance > dist || !e.getComponent("minecraft:health") || skip?.(e)) continue;
      hit = e; dist = f.distance; face = undefined; break;
    }
  } catch (e) { warnOnce("laser-ray-entity", e); }
  if (shooter?.typeId !== GUN || isTamed(shooter)) for (const b of BODIES_OF_LIMBS) { try { const m = b.meet(dim, from, dir, dist); if (m && m.dist < dist) { dist = m.dist; hit = m.e; face = undefined; } } catch (e) { warnOnce("laser-limb", e); } }
  return { dist, hit, face };
}
/** Did the ray meet the head? Only on what stands tall enough to have one apart from its back. */
export function atHead(e, from, dir, dist) {
  try { const y = e.location.y, tall = e.getHeadLocation().y - y; return tall >= 1.2 && from.y + dir.y * dist - y >= tall * 0.85; } catch { return false; }
}
/** The ray alone, without a shot: what would it meet? */
export const look = (dim, from, dir, range, shooter, skip) => cast(dim, from, dir, range, shooter, skip);
const FACES = { Up: [0, 1, 0], Down: [0, -1, 0], North: [0, 0, -1], South: [0, 0, 1], East: [1, 0, 0], West: [-1, 0, 0] };
/** which way the face that was hit looks */
export const normal = (face) => { const n = FACES[face]; return n && { x: n[0], y: n[1], z: n[2] }; };

/** Hitscan. A ray from `from` along the unit vector `dir`: stops at the first solid block or living thing, which is hurt.
 *  opts: { shooter, damage, colour, start (where the drawn beam begins), skip(entity), boost(entity) (a multiplier), head (how many times the damage on a head), pierce (how many bodies it goes through), wide (of the beam), range }.
 *  Returns { end, hit, crit, kill, dist, face, hits: [{ e, crit, kill, dist, at }] } (hit = the first entity or undefined, face = of the block it ended on). */
export function shoot(dim, from, dir, { shooter, damage = 1, colour = "red", start, skip, head = 1, pierce = 1, wide, range = RANGE, boost } = {}) {
  const hits = []; let ray;
  for (let i = 0; i < pierce; i++) {
    ray = cast(dim, from, dir, range, shooter, (e) => hits.some((h) => h.e.id === e.id) || !!skip?.(e));
    const e = ray.hit; if (!e || hits.some((h) => h.e.id === e.id)) break;
    const crit = head > 1 && atHead(e, from, dir, ray.dist), at = add(from, dir, ray.dist), n = damage * (crit ? head : 1) * (boost?.(e) ?? 1);
    if (e.struck) e.struck(n + once(shooter, e.id), shooter, at); else wound(e, n, shooter);
    hits.push({ e, crit, damage: n, kill: isDown(e), dist: ray.dist, at });
    if (e.struck) break;                                          // a body of limbs stops everything
  }
  if (pierce > 1 && ray.hit && hits.length === pierce) ray = { dist: ray.dist, hit: ray.hit };
  const end = add(from, dir, ray.dist), one = hits[0];
  drawBeam(dim, start ?? from, end, colour, wide);
  light(dim, add(from, dir, Math.max(0, ray.dist - 0.6)));
  return { end, hit: one?.e, crit: !!one?.crit, kill: hits.some((h) => h.kill), dist: one?.dist ?? ray.dist, face: ray.face, hits };
}

/** Where the pellets go: always the same figure, one in the middle and the rest in one or two rings, so a blast is worth what the aim is worth and not what the dice say. [degrees off, turn] for each */
export function pattern(pellets, spread, twist = 0) {
  const out = [[0, 0]], inner = pellets > 8 ? 3 : 0, outer = pellets - 1 - inner;
  for (let i = 0; i < inner; i++) out.push([spread * 0.42, (i / inner) * Math.PI * 2 + twist]);
  for (let i = 0; i < outer; i++) out.push([spread * (i % 2 ? 0.95 : 0.68), (i / outer) * Math.PI * 2 - twist]);
  return out.slice(0, pellets);
}
/** how much of a pellet is left after so many blocks: [full until, least from, least] */
export const fall = (dist, f) => (!f ? 1 : dist <= f[0] ? 1 : dist >= f[1] ? f[2] : 1 - (1 - f[2]) * (dist - f[0]) / (f[1] - f[0]));
/** `dir` turned by `deg` degrees towards `turn` (radians round the line) */
const tilt = (dir, deg, turn) => (deg ? bloom(dir, deg, ((k) => () => (k++ ? turn / (Math.PI * 2) : 1))(0)) : dir);
/** A SHOTGUN blast. The pellets that land on one target are added up and dealt at once.
 *  Returns { hits: [{ e, damage, distance, at, kill, pellets }], end (where an unscattered shot would stop), marks: [{ at, face }] of the blocks met }. */
export function blast(dim, from, dir, { shooter, damage = 1, pellets = 8, spread = 7, range = 24, falloff, twist = 0, colour = "red", start, skip, boost, pierce = 1 } = {}) {
  const tally = new Map(), marks = []; let mid = range;
  pattern(pellets, spread, twist).forEach(([deg, turn], i) => {
    const d = tilt(dir, deg, ((turn % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2)), through = new Set(); let dist, hit, face, at;
    for (let k = 0; k < pierce; k++) {
      ({ dist, hit, face } = cast(dim, from, d, range, shooter, (e) => through.has(e.id) || !!skip?.(e))); at = add(from, d, dist); if (hit && through.has(hit.id)) break;
      if (!i && !k) mid = dist;
      if (hit) { const t = tally.get(hit.id) ?? { e: hit, damage: 0, distance: dist, pellets: 0 }; t.damage += damage * fall(dist, falloff); t.pellets++; t.at = at; tally.set(hit.id, t); through.add(hit.id); if (hit.struck) break; } else { if (face) marks.push({ at, face }); break; }
    }
    drawBeam(dim, start ?? from, at, colour, 0.035);
  });
  const hits = [...tally.values()];
  for (const h of hits) { h.damage *= boost?.(h.e) ?? 1; if (h.e.struck) h.e.struck(h.damage + once(shooter, h.e.id), shooter, h.at); else wound(h.e, h.damage, shooter); h.kill = isDown(h.e); }
  light(dim, add(from, dir, Math.max(0, mid - 0.6)));
  return { hits, end: add(from, dir, mid), marks };
}

const family = (e, f) => { try { return !!e.getComponent("minecraft:type_family")?.hasTypeFamily(f); } catch { return false; } };

// the gun alien's shot: from his hand at the nearest target, with bloom; a tamed one (glasses) shoots monsters, and straighter
function alienShot(owner, dim) {
  const o = owner.location, from = { x: o.x, y: o.y + 0.4, z: o.z }, tamed = isTamed(owner);
  let target, best = AIM_RANGE;
  for (const p of tamed ? dim.getEntities({ families: ["monster"], excludeFamilies: ["qol_alien"], location: o, maxDistance: AIM_RANGE }) : dim.getPlayers({ location: o, maxDistance: AIM_RANGE })) { const d = len(sub(p.location, o)); if (d < best) { best = d; target = p; } }
  if (!target) return;
  try { if (tamed && PET.fire?.(owner, dim, target, from)) return; } catch (e) { warnOnce("pet-shot", e); }
  const d = sub({ x: target.location.x, y: target.location.y + 1.0, z: target.location.z }, from), n = len(d) || 1;
  const dir = bloom({ x: d.x / n, y: d.y / n, z: d.z / n }, tamed ? 1 : Math.random() < WILD_CHANCE ? WILD_DEG : BLOOM_DEG);
  shoot(dim, add(from, dir, 0.5), dir, { shooter: owner, damage: 1, colour: "green",   // 2.22.0: they carry the iron laser gun
    skip: (e) => family(e, "qol_alien") || (tamed && e.typeId === "minecraft:player") });
}

// The game says when a laser appears, so the worlds are searched only around a shot. Until it has said so once, a look every 10 ticks (a laser lives 30);
// one found that way unannounced means this game does not tell, and then every tick is searched as before.
const SHOT_FOR = 40;
let shotAt = -99, told = false, untold = false;
export function initLasers() {
  world.afterEvents.entitySpawn.subscribe((e) => { try { if (e.entity?.typeId === LASERS.red) { told = true; shotAt = system.currentTick; } } catch { /* already gone */ } });
}
export function lasersTick() {
  const now = system.currentTick, quiet = now - shotAt > SHOT_FOR;
  if (quiet && !untold && (told || now % 10)) return;
  const dims = new Set(); for (const p of world.getAllPlayers()) dims.add(p.dimension);
  for (const dim of dims) {
    let list = []; try { list = dim.getEntities({ type: LASERS.red }); } catch { continue; }
    for (const e of list) {
      try {
        const owner = ownerOf(e, dim); if (!owner) continue;   // summoned by hand: leave it
        if (quiet) untold = true;
        if (!jamCheck(e, dim, owner)) { alienShot(owner, dim); e.remove(); }
      } catch (err) { warnOnce("laser-alien", err); }
    }
  }
}

// Beta test: one laser from the player's eyes along the view direction
export function fireLaser(player, color) {
  if (!LASERS[color]) return false;
  const h = eyeOf(player), v = player.getViewDirection();
  shoot(player.dimension, h, v, { shooter: player, damage: 1, colour: color, start: add({ x: h.x, y: h.y - 0.25, z: h.z }, v, 0.9) });
  return true;
}
export function lasersForget() { for (const l of lights) clearLight(l); lights.clear(); }
