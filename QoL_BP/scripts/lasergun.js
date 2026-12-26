// FOR CLAUDE: read ../docs/LASER_GUNS.md first. THE PLAYER'S LASER GUNS. 2.22.0 (owner 2026-12-25): handguns and SHOTGUNS in iron / copper / gold, both eat TANTALUM NUGGETS (1 / 4 a shot), the shotgun is
// slower and scatters pellets whose damage adds up (deadly up close). The old Alien Blaster is retired: one held turns into the iron gun. A shotgun used on a close cat or ocelot becomes
// "Is this a postal reference?" (tighter spread, the cat's cry, a cat flies with the shot). Beams start at the barrel. No jam, no bloom for handguns. The rays are in lasers.js. NOT TESTED IN GAME.
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { shoot, blast, beamAngles } from "./lasers.js";

export const AMMO = "qol:tantalum_nugget";
export const OLD_BLASTER = "qol:laser_blaster";
export const CAT_SHOT = "qol:cat_shot";
export const GUN_WAIT = 10;       // handgun: one shot per damage window (a hurt mob cannot be hurt again for 10 ticks)
export const SHOTGUN_WAIT = 30;   // shotgun: much slower
// where the barrel is on screen, as blocks forward / right / down from the eyes (measured on his screenshot of 2026-12-25)
const MUZZLE = { gun: [0.9, 0.75, 0.12], shotgun: [1.15, 0.62, 0.1], postal: [1.3, 0.5, 0.09] };
const METAL = { iron: { colour: "green", damage: 2, pellet: 1 }, copper: { colour: "blue", damage: 4, pellet: 2 }, gold: { colour: "red", damage: 3, pellet: 1.5 } };   // half hearts
export const GUNS = {};
for (const [m, v] of Object.entries(METAL)) {
  GUNS[`qol:laser_gun_${m}`] = { kind: "gun", colour: v.colour, damage: v.damage, ammo: 1, wait: GUN_WAIT };
  GUNS[`qol:laser_shotgun_${m}`] = { kind: "shotgun", metal: m, colour: v.colour, damage: v.pellet, pellets: 8, spread: 7, ammo: 4, wait: SHOTGUN_WAIT };
  GUNS[`qol:postal_shotgun_${m}`] = { kind: "postal", metal: m, colour: v.colour, damage: v.pellet, pellets: 8, spread: 3.5, ammo: 4, wait: SHOTGUN_WAIT };
}
const CATS = new Set(["minecraft:cat", "minecraft:ocelot"]);
const GRAB_REACH = 3.5;
const last = new Map();
const sound = (dim, id, at, pitch = 1, volume = 1) => { try { dim.runCommand(`playsound ${id} @a ${at.x.toFixed(1)} ${at.y.toFixed(1)} ${at.z.toFixed(1)} ${volume} ${pitch}`); } catch {} };
const inventory = (p) => p.getComponent("minecraft:inventory").container;
const creative = (p) => { try { return String(p.getGameMode()).toLowerCase() === "creative"; } catch { return false; } };

/** Take `n` nuggets from the inventory, all or nothing. */
export function takeAmmo(player, n) {
  if (creative(player)) return true;
  const c = inventory(player), stacks = []; let have = 0;
  for (let i = 0; i < c.size && have < n; i++) { const it = c.getItem(i); if (it?.typeId === AMMO) { stacks.push([i, it]); have += it.amount; } }
  if (have < n) return false;
  for (const [i, it] of stacks) { const k = Math.min(n, it.amount); n -= k; if (it.amount === k) c.setItem(i, undefined); else { it.amount -= k; c.setItem(i, it); } }
  return true;
}

// the cat that flies with a postal shot: only a picture, moved along the line a few blocks per tick
function flyCat(dim, from, to) {
  const g = beamAngles(from, to), steps = Math.max(1, Math.ceil(g.length / 3));
  let cat; try { cat = dim.spawnEntity(CAT_SHOT, from); cat.setRotation({ x: 0, y: g.yaw }); } catch (e) { warnOnce("cat-shot", e); return; }
  const move = (i) => {
    try {
      if (i > steps) { cat.remove(); return; }
      const k = i / steps;
      cat.teleport({ x: from.x + (to.x - from.x) * k, y: from.y + (to.y - from.y) * k, z: from.z + (to.z - from.z) * k }, { rotation: { x: 0, y: g.yaw } });
    } catch { return; }
    system.runTimeout(() => move(i + 1), 1);
  };
  move(1);
}

/** The cat or ocelot close in front of the player, if any. */
function catAhead(player) {
  try { const f = player.getEntitiesFromViewDirection({ maxDistance: GRAB_REACH })[0]; return f && CATS.has(f.entity.typeId) ? f.entity : undefined; } catch { return undefined; }
}
export function grabCat(player, cat) {
  const c = inventory(player), slot = player.selectedSlotIndex, gun = GUNS[c.getItem(slot)?.typeId];
  if (gun?.kind !== "shotgun" || !CATS.has(cat.typeId)) return false;
  const at = cat.location;
  try { cat.remove(); } catch { return false; }
  c.setItem(slot, new ItemStack(`qol:postal_shotgun_${gun.metal}`, 1));
  sound(player.dimension, "mob.cat.meow", at);
  last.set(player.id, system.currentTick);   // the grabbing tap does not also fire
  return true;
}

function feel(player, heavy) { try { player.runCommand(`camerashake add @s ${heavy ? "0.35 0.2" : "0.07 0.1"} positional`); } catch {} }

/** Pull the trigger: hitscan from the eyes, the beam drawn from the barrel. Returns "shot", "empty", "cat" or "no". */
export function fire(player, id) {
  const gun = GUNS[id], now = system.currentTick;
  if (!gun || now - (last.get(player.id) ?? -gun.wait) < gun.wait) return "no";
  if (gun.kind === "shotgun") { const cat = catAhead(player); if (cat) return grabCat(player, cat) ? "cat" : "no"; }
  last.set(player.id, now);
  const h = player.getHeadLocation(), v = player.getViewDirection(), dim = player.dimension;
  if (!takeAmmo(player, gun.ammo)) {
    sound(dim, "random.click", h, 0.7);
    try { player.onScreenDisplay.setActionBar(`§cNeeds ${gun.ammo} tantalum nugget${gun.ammo > 1 ? "s" : ""}`); } catch {}
    return "empty";
  }
  const [fwd, right, down] = MUZZLE[gun.kind], side = Math.hypot(v.x, v.z) || 1;   // the gun is in the right hand
  let vel = { x: 0, y: 0, z: 0 }; try { vel = player.getVelocity(); } catch {}      // while moving, the server's idea of you is a couple of ticks behind your screen
  const start = { x: h.x + v.x * fwd - (v.z / side) * right + vel.x * 2, y: h.y + v.y * fwd - down + vel.y * 2, z: h.z + v.z * fwd + (v.x / side) * right + vel.z * 2 };
  let hits;
  if (gun.kind === "gun") {
    const r = shoot(dim, h, v, { shooter: player, damage: gun.damage, colour: gun.colour, start });
    hits = r.hit ? [r.hit] : [];
    sound(dim, "mob.blaze.shoot", h, 1.8);
    sound(dim, "firework.blast", h, 1.7, 0.4);
  } else {
    const r = blast(dim, h, v, { shooter: player, damage: gun.damage, pellets: gun.pellets, spread: gun.spread, colour: gun.colour, start });
    hits = r.hits.map((x) => x.e);
    for (const x of r.hits) if (x.distance < 6) { try { const h = Math.hypot(v.x, v.z) || 1, k = 1.1 - x.distance / 10; x.e.applyKnockback({ x: (v.x / h) * k, z: (v.z / h) * k }, 0.3); } catch {} }
    if (gun.kind === "postal") { sound(dim, "mob.cat.hit", h, 1); flyCat(dim, start, r.end); }
    else { sound(dim, "random.explode", h, 1.9, 0.5); sound(dim, "mob.blaze.shoot", h, 0.8); }
  }
  if (hits.length) { try { player.playSound("random.orb", { pitch: 1.9, volume: 0.5 }); } catch {} }   // the hit marker
  feel(player, gun.kind !== "gun");
  return "shot";
}

// 2.20.0: full auto. While the use button is held the gun fires again every `wait` ticks; switching to another item stops it.
const held = new Map();
/** An Alien Blaster from before 2.22.0 becomes the iron gun. */
export function swapOld(player) {
  const c = inventory(player), slot = player.selectedSlotIndex;
  if (c.getItem(slot)?.typeId !== OLD_BLASTER) return false;
  c.setItem(slot, new ItemStack("qol:laser_gun_iron", 1)); return true;
}
export function laserGunTick() {
  if (system.currentTick % 10 === 0) for (const p of world.getAllPlayers()) { try { swapOld(p); } catch {} }
  for (const [key, h] of held) {
    let now; try { now = inventory(h.player).getItem(h.player.selectedSlotIndex)?.typeId; } catch { held.delete(key); continue; }
    if (now !== h.id) { held.delete(key); continue; }
    try { fire(h.player, h.id); } catch (e) { warnOnce("gun-auto", e); }
  }
}
export function laserGunForget(id) { last.delete(id); held.delete(id); }
export function initLaserGuns() {
  world.afterEvents.itemUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (GUNS[id]) fire(ev.source, id); } catch (e) { warnOnce("gun-use", e); } });
  world.afterEvents.itemStartUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (GUNS[id]) held.set(ev.source.id, { player: ev.source, id }); } catch (e) { warnOnce("gun-hold", e); } });
  world.afterEvents.itemStopUse.subscribe((ev) => { try { held.delete(ev.source.id); } catch (e) { warnOnce("gun-release", e); } });
  world.beforeEvents.playerInteractWithEntity.subscribe((e) => {
    try {
      if (GUNS[e.itemStack?.typeId]?.kind !== "shotgun" || !CATS.has(e.target?.typeId)) return;
      e.cancel = true;
      const player = e.player, cat = e.target;
      system.run(() => { try { grabCat(player, cat); } catch (err) { warnOnce("cat-grab", err); } });
    } catch (err) { warnOnce("cat-grab", err); }
  });
}
