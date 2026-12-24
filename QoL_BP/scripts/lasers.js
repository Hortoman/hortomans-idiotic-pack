// FOR CLAUDE: read ../HANDOFF.md first. LASERS (2.5.0, owner request): `qol:laser_red / _green / _blue` are custom arrows (bare shaft, one colour, no gravity, fast) fired by the aliens.
// 2.6.0 (owner: "i can only see a small particle and not the beam", "it seems to hit the ground as theyve only hit me while flying", "only the gun alien should shoot lasers"): the old client animation used the wrong
// rotation expressions (the real arrow's are `-query.target_y_rotation` etc, copied from Mojang's samples), the shaft is now 2x2x40 px; a particle LINE is drawn every tick between the laser's last and current spot;
// every red laser is RE-AIMED by script at the chest of the nearest player (`aim`), because the stock aim sent shots into the ground; only `alien_gun` fires lasers (dome / cat are melee).
// This file: (1) the LIGHT: Bedrock has no coloured light, so a laser leaves a trail of coloured particles and carries a script-placed light block that follows it
// (`light_block_12`, falling back to the `light_block` + state form; one warning and no light if neither exists); (2) the 1 % GUN JAM: when `qol:alien_gun` fires, 1 shot in 100
// is eaten, he flashes red and beeps for 2 s and blows up (`qol:jam` event = red `mark_variant` + `minecraft:explode` fuse, see mob_import.py); (3) `fireLaser` for the Beta test menu.
// NOT TESTED IN GAME: light block ids, `ProjectileComponent.shoot` / `.owner`, the trail particles, the explosion.
import { world, system, BlockPermutation } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const LASERS = { red: "qol:laser_red", green: "qol:laser_green", blue: "qol:laser_blue" };
const GUN = "qol:alien_gun";
// every beam that gets a trail and a light: the aliens' and the player guns' (2.17.0, lasergun.js)
const BEAMS = [...Object.entries(LASERS), ["red", "qol:shot_blaster"], ["green", "qol:shot_iron"], ["blue", "qol:shot_copper"], ["red", "qol:shot_gold"]];
export const JAM_FUSE = 40;
export const SLOW = 1;   // ticks of red beeping before a jammed gun goes off; a laser slower than this (blocks per tick) is spent
export const JAM_CHANCE = 0.01;
export const SPEED = 3;
export const TRAIL_STEP = 0.3;
export const AIM_RANGE = 40;
// 2.7.0 (owner: "add a bloom to the aliens shots so that he is a bit inaccurate ... make sure he can misfire"): every shot is aimed with a random error. BLOOM_DEG = the usual error (a uniform
// point in a cone of this half-angle, so most shots land near the chest but many pass by), WILD_CHANCE of the shots are a real MISFIRE with a much wider cone.
export const BLOOM_DEG = 4;
export const WILD_CHANCE = 0.2;
export const WILD_DEG = 16;
const last = new Map();         // entityId -> last position (for the particle line)
const lights = new Map();       // entityId -> { dim, x, y, z }   the light block this laser placed
const seen = new Set();         // lasers already looked at for the jam
const slow = new Map();         // entityId -> ticks in a row it has barely moved (water, a wall)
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

export function lasersTick(tick) {
  const alive = new Set();
  const dims = new Set(); for (const p of world.getAllPlayers()) dims.add(p.dimension);
  for (const dim of dims) {
    for (const [color, id] of BEAMS) {
      let list = []; try { list = dim.getEntities({ type: id }); } catch { continue; }
      for (const e of list) {
        alive.add(e.id);
        let l; try { l = e.location; } catch { continue; }
        const x = Math.floor(l.x), y = Math.floor(l.y), z = Math.floor(l.z);
        if (!seen.has(e.id)) { seen.add(e.id); try { if (e.nameTag) e.nameTag = ""; if (e.hasTag("qol_bar")) e.removeTag("qol_bar"); } catch { /* 2.8.0: a laser never carries a name or a health bar */ } let jammed = false; try { jammed = jamCheck(e, dim); } catch (err) { warnOnce("laser-jam", err); } if (jammed) continue; try { aim(e, dim); } catch (err) { warnOnce("laser-aim", err); } try { l = e.location; } catch { continue; } }
        const was = last.get(e.id);
        if (was && Math.hypot(l.x - was.x, l.y - was.y, l.z - was.z) < SLOW) slow.set(e.id, (slow.get(e.id) ?? 0) + 1); else slow.delete(e.id);
        if (slow.get(e.id) >= 2) { alive.delete(e.id); try { e.remove(); } catch {} continue; }
        trail(dim, color, e.id, l);
        if (lightMode === -1 || tick % 2 !== 0) continue;
        const old = lights.get(e.id);
        if (old && old.x === x && old.y === y && old.z === z) continue;
        if (setLight(dim, x, y, z)) { if (old) clearLight(old); lights.set(e.id, { dim, x, y, z }); }
      }
    }
  }
  for (const [id, l] of lights) if (!alive.has(id)) { clearLight(l); lights.delete(id); }
  for (const id of seen) if (!alive.has(id)) seen.delete(id);
  for (const id of last.keys()) if (!alive.has(id)) last.delete(id);
  for (const id of slow.keys()) if (!alive.has(id)) slow.delete(id);
}

const isTamed = (e) => { try { return !!e.getComponent("minecraft:type_family")?.hasTypeFamily("qol_tamed"); } catch { return false; } };
// a laser that has just appeared: if the gun alien shot it, 5 % of the time it jams
function jamCheck(laser, dim) {
  if (laser.typeId !== LASERS.red) return false;
  let owner; try { owner = laser.getComponent("minecraft:projectile")?.owner; } catch { /* property missing */ }
  if (!owner || owner.typeId !== GUN) {
    owner = undefined; let best = 4;
    for (const g of dim.getEntities({ type: GUN, location: laser.location, maxDistance: 4 })) { const d = Math.hypot(g.location.x - laser.location.x, g.location.z - laser.location.z); if (d < best) { best = d; owner = g; } }
  }
  if (!owner) return false;
  const has = (t) => { try { return owner.hasTag(t); } catch { return false; } };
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

// a dotted-line BEAM: a particle every TRAIL_STEP blocks between the last and the current position
function trail(dim, color, id, l) {
  const p = last.get(id); last.set(id, { x: l.x, y: l.y, z: l.z });
  const name = `qol:laser_trail_${color}`;
  try {
    if (!p) { dim.spawnParticle(name, l); return; }
    const dx = l.x - p.x, dy = l.y - p.y, dz = l.z - p.z, d = Math.hypot(dx, dy, dz), n = Math.min(24, Math.max(1, Math.round(d / TRAIL_STEP)));
    for (let i = 1; i <= n; i++) dim.spawnParticle(name, { x: p.x + (dx * i) / n, y: p.y + (dy * i) / n, z: p.z + (dz * i) / n });
  } catch (err) { warnOnce("laser-trail", err); }
}

// the stock aim hit the ground: point the laser at the chest of the nearest player and set its speed ourselves
function aim(laser, dim) {
  if (laser.typeId !== LASERS.red) return;
  let owner; try { owner = laser.getComponent("minecraft:projectile")?.owner; } catch { /* property missing */ }
  if (!owner || owner.typeId !== GUN) {
    owner = undefined; let best = 4;
    for (const g of dim.getEntities({ type: GUN, location: laser.location, maxDistance: 4 })) { const d = Math.hypot(g.location.x - laser.location.x, g.location.z - laser.location.z); if (d < best) { best = d; owner = g; } }
  }
  if (!owner) return;
  const o = owner.location, from = { x: o.x, y: o.y + 0.4, z: o.z };
  let target, best = AIM_RANGE;
  const tamed = isTamed(owner);   // 2.14.0: a pet (glasses) shoots monsters, and straighter
  for (const p of tamed ? dim.getEntities({ families: ["monster"], excludeFamilies: ["qol_alien"], location: o, maxDistance: AIM_RANGE }) : dim.getPlayers({ location: o, maxDistance: AIM_RANGE })) { const d = Math.hypot(p.location.x - o.x, p.location.y - o.y, p.location.z - o.z); if (d < best) { best = d; target = p; } }
  if (!target) return;
  const t = target.location, dx = t.x - from.x, dy = t.y + 1.0 - from.y, dz = t.z - from.z, d = Math.hypot(dx, dy, dz) || 1;
  const dir = bloom({ x: dx / d, y: dy / d, z: dz / d }, tamed ? 1 : Math.random() < WILD_CHANCE ? WILD_DEG : BLOOM_DEG);
  const v = { x: dir.x * SPEED, y: dir.y * SPEED, z: dir.z * SPEED };
  laser.teleport({ x: from.x + (dx / d) * 0.8, y: from.y + (dy / d) * 0.8, z: from.z + (dz / d) * 0.8 });
  const proj = laser.getComponent("minecraft:projectile");
  try { proj.shoot(v); } catch (e) { warnOnce("laser-reshoot", e); try { laser.clearVelocity(); laser.applyImpulse(v); } catch {} }
}

// Beta test: fire one laser from the player's eyes along the view direction
export function fireLaser(player, color) {
  const id = LASERS[color]; if (!id) return false;
  const h = player.getHeadLocation(), v = player.getViewDirection();
  const e = player.dimension.spawnEntity(id, { x: h.x + v.x * 1.2, y: h.y + v.y * 1.2 - 0.1, z: h.z + v.z * 1.2 });
  try { e.getComponent("minecraft:projectile").shoot({ x: v.x * SPEED, y: v.y * SPEED, z: v.z * SPEED }); } catch (err) { warnOnce("laser-shoot", err); try { e.applyImpulse({ x: v.x * SPEED, y: v.y * SPEED, z: v.z * SPEED }); } catch {} }
  return true;
}
export function lasersForget() { for (const l of lights.values()) clearLight(l); lights.clear(); }
