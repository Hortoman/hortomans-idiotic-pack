// FOR CLAUDE: read ../HANDOFF.md first. LASERS (2.5.0, owner request): `qol:laser_red / _green / _blue` are custom arrows (bare shaft, one colour, no gravity, fast) fired by the aliens.
// This file: (1) the LIGHT: Bedrock has no coloured light, so a laser leaves a trail of coloured particles and carries a script-placed light block that follows it
// (`light_block_12`, falling back to the `light_block` + state form; one warning and no light if neither exists); (2) the 5 % GUN JAM: when `qol:alien_gun` fires, 1 shot in 20
// is eaten, the gun fizzles and he blows up (`qol:jam` event = `minecraft:explode` component group, see mob_import.py); (3) `fireLaser` for the Beta test menu.
// NOT TESTED IN GAME: light block ids, `ProjectileComponent.shoot` / `.owner`, the trail particles, the explosion.
import { world, system, BlockPermutation } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const LASERS = { red: "qol:laser_red", green: "qol:laser_green", blue: "qol:laser_blue" };
const LASER_IDS = Object.values(LASERS), GUN = "qol:alien_gun";
export const JAM_CHANCE = 0.05;
const lights = new Map();       // entityId -> { dim, x, y, z }   the light block this laser placed
const seen = new Set();         // lasers already looked at for the jam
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
  if (tick % 2 !== 0) return;
  const alive = new Set();
  const dims = new Set(); for (const p of world.getAllPlayers()) dims.add(p.dimension);
  for (const dim of dims) {
    for (const [color, id] of Object.entries(LASERS)) {
      let list = []; try { list = dim.getEntities({ type: id }); } catch { continue; }
      for (const e of list) {
        alive.add(e.id);
        let l; try { l = e.location; } catch { continue; }
        const x = Math.floor(l.x), y = Math.floor(l.y), z = Math.floor(l.z);
        try { dim.spawnParticle(`qol:laser_trail_${color}`, l); } catch (err) { warnOnce("laser-trail", err); }
        if (!seen.has(e.id)) { seen.add(e.id); try { jamCheck(e, dim); } catch (err) { warnOnce("laser-jam", err); } }
        if (lightMode === -1) continue;
        const old = lights.get(e.id);
        if (old && old.x === x && old.y === y && old.z === z) continue;
        if (setLight(dim, x, y, z)) { if (old) clearLight(old); lights.set(e.id, { dim, x, y, z }); }
      }
    }
  }
  for (const [id, l] of lights) if (!alive.has(id)) { clearLight(l); lights.delete(id); }
  for (const id of seen) if (!alive.has(id)) seen.delete(id);
}

// a laser that has just appeared: if the gun alien shot it, 5 % of the time it jams
function jamCheck(laser, dim) {
  if (laser.typeId !== LASERS.red || Math.random() >= JAM_CHANCE) return;
  let owner; try { owner = laser.getComponent("minecraft:projectile")?.owner; } catch { /* property missing */ }
  if (!owner || owner.typeId !== GUN) {
    owner = undefined; let best = 4;
    for (const g of dim.getEntities({ type: GUN, location: laser.location, maxDistance: 4 })) { const d = Math.hypot(g.location.x - laser.location.x, g.location.z - laser.location.z); if (d < best) { best = d; owner = g; } }
  }
  if (!owner) return;
  try { laser.remove(); } catch { /* already gone */ }
  try { dim.spawnParticle("minecraft:basic_smoke_particle", owner.location); } catch {}
  try { dim.runCommand(`playsound random.fizz @a ${owner.location.x} ${owner.location.y} ${owner.location.z} 1 0.6`); } catch {}
  system.runTimeout(() => { try { if (owner.isValid) owner.triggerEvent("qol:jam"); } catch (e) { warnOnce("laser-jam-event", e); } }, 12);
}

// Beta test: fire one laser from the player's eyes along the view direction
export function fireLaser(player, color) {
  const id = LASERS[color]; if (!id) return false;
  const h = player.getHeadLocation(), v = player.getViewDirection();
  const e = player.dimension.spawnEntity(id, { x: h.x + v.x * 1.2, y: h.y + v.y * 1.2 - 0.1, z: h.z + v.z * 1.2 });
  try { e.getComponent("minecraft:projectile").shoot({ x: v.x * 4, y: v.y * 4, z: v.z * 4 }); } catch (err) { warnOnce("laser-shoot", err); try { e.applyImpulse({ x: v.x * 2, y: v.y * 2, z: v.z * 2 }); } catch {} }
  return true;
}
export function lasersForget() { for (const l of lights.values()) clearLight(l); lights.clear(); }
