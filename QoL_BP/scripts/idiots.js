// FOR CLAUDE: read ../HANDOFF.md first. THE IDIOTS (2.5.0, owner request): `qol:idiot` is the pack logo as a flat sprite (no volume; 2.6.0: ONE plane, turned to face the player every 5 ticks, the owner said two planes were wrong). One appears near a player every time he
// GAINS AN IDIOT LEVEL (idiot.js `onIdiotLevel`). They are passive and just follow him (script impulses toward the player), laugh now and then with the dumb laugh, and as soon as 10 or more
// idiots are near one player they all GANG UP (`qol:gang_up` event: fast, melee). They are frail (4 hp, 1 damage). Each lives 2 in-game days, at most MAX_NEAR near a player.
// NOT TESTED IN GAME: impulses as the follow method, the sprite planes, the gang-up behaviours, the spawn spot.
import { world, system } from "@minecraft/server";
import { onIdiotLevel } from "./idiot.js";
import { warnOnce } from "./util.js";

export const IDIOT = "qol:idiot";
export const GANG_AT = 10, MAX_NEAR = 30, LIFE_TICKS = 48000, FOLLOW_FROM = 3, TELEPORT_FROM = 40;
const BORN = "qol:born";
const gang = new Set();   // entity ids that were told to gang up

export function spawnIdiot(player) {
  const near = player.dimension.getEntities({ type: IDIOT, location: player.location, maxDistance: 48 });
  if (near.length >= MAX_NEAR) return false;
  const a = Math.random() * Math.PI * 2, d = 4 + Math.random() * 4, l = player.location;
  const e = player.dimension.spawnEntity(IDIOT, { x: l.x + Math.cos(a) * d, y: l.y + 1, z: l.z + Math.sin(a) * d });
  try { e.setDynamicProperty(BORN, system.currentTick); } catch {}
  try { player.playSound("qol.idiot_laugh", { volume: 0.7, pitch: 1.5 }); } catch {}
  return true;
}
export function initIdiots() { onIdiotLevel((player) => { try { spawnIdiot(player); } catch (e) { warnOnce("idiot-spawn", e); } }); }

export function idiotsTick(tick) {
  if (tick % 5 !== 0) return;
  for (const p of world.getAllPlayers()) {
    let mine = [];
    try { mine = p.dimension.getEntities({ type: IDIOT, location: p.location, maxDistance: 64 }); } catch { continue; }
    if (!mine.length) continue;
    const ganging = mine.length >= GANG_AT;
    const l = p.location;
    for (const e of mine) {
      try {
        const born = e.getDynamicProperty(BORN);
        if (typeof born === "number" && tick - born > LIFE_TICKS) { e.remove(); continue; }
        if (ganging && !gang.has(e.id)) { gang.add(e.id); e.triggerEvent("qol:gang_up"); }
        else if (!ganging && gang.has(e.id)) { gang.delete(e.id); e.triggerEvent("qol:calm"); }
        if (!ganging) {   // passive: walk toward the player
          const q = e.location, dx = l.x - q.x, dz = l.z - q.z, d = Math.hypot(dx, dz);
          if (d > TELEPORT_FROM) { e.teleport({ x: l.x + 2, y: l.y + 1, z: l.z + 2 }); continue; }
          if (d > FOLLOW_FROM) e.applyImpulse({ x: (dx / d) * 0.16, y: 0.04, z: (dz / d) * 0.16 });
        }
        { const q = e.location; e.setRotation({ x: 0, y: (-Math.atan2(l.x - q.x, l.z - q.z) * 180) / Math.PI }); }   // the flat sprite always looks at the player
        if (Math.random() < 1 / 160) { p.playSound("qol.idiot_laugh", { volume: 0.5, pitch: 1.3 + Math.random() * 0.5 }); }
      } catch (err) { warnOnce("idiot-tick", err); }
    }
  }
}
