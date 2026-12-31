// FOR CLAUDE: read ../docs/LASER_GUNS.md first. THE PLAYER'S LASER GUNS. 2.22.0 (owner 2026-12-25): handguns and SHOTGUNS in iron / copper / gold, both eat TANTALUM NUGGETS (1 / 4 a shot), the shotgun is
// slower and scatters pellets whose damage adds up (deadly up close). The old Alien Blaster is retired: one held turns into the iron gun. A shotgun used on a close cat or ocelot becomes
// "Is this a postal reference?" (tighter spread, the cat's cry, a cat flies with the shot). Beams start at the barrel. No jam, no bloom for handguns.
// 2.87.0: the assault rifle (P3) and its cat: 6.7 shots a second, hotter and wider the longer you hold, then it must cool. Heads count half as much again, your own animals are let through, thumbs get a little help.
// 2.92.0 (owner 2026-12-31): the weakest gun now hits harder than the strongest did; every gun fires BURSTS of two, a nugget lasts longer, the item says its damage per bullet, and every shotgun has the same
// pellet: a better one throws more of them. Two blasts with every pellet in are worth what a rifle deals in the time until the next two.
// The kick and the flash in the hand are drawn by the attachable alone (make_lasers.py), from the same numbers as here: change WAIT, GAP, SHOTS, COOL, DAMAGE or PELLETS in both. The rays are in lasers.js. NOT TESTED IN GAME.
import { world, system, ItemStack } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { shoot, blast, beamAngles, bloom, look } from "./lasers.js";

export const AMMO = "qol:tantalum_nugget";
export const OLD_BLASTER = "qol:laser_blaster";
export const CAT_SHOT = "qol:cat_shot";
export const GAP = 2;             // ticks between the two rounds of a burst
export const GUN_WAIT = 12;       // from burst to burst. Before 2.92.0: one shot each 10
export const SHOTGUN_WAIT = 34;   // two blasts. Before: one each 30
export const RIFLE = { wait: 7, shots: 30, cool: 40, spread: [0.4, 3] };   // rounds until it is too hot, ticks to cool, degrees cold and hot. Before: one round each 3
export const CAT_RIFLE = { ...RIFLE, shots: 46, spread: [0.2, 1.5] };      // the cat keeps it cool and steady
export const COST = { gun: 1 / 2, rifle: 1 / 4, shotgun: 2 };              // nuggets for a burst: 4 rounds, 8 rounds and one blast out of a nugget
export const PELLET = 3;
export const HEAD = 1.5;
// where the barrel is on screen, as blocks forward / right / down from the eyes (measured on his screenshot of 2026-12-25)
const MUZZLE = { gun: [0.9, 0.75, 0.12], shotgun: [1.15, 0.62, 0.1], postal: [1.3, 0.5, 0.09], rifle: [1.25, 0.6, 0.1], postal_rifle: [1.4, 0.5, 0.09] };
const METAL = { iron: { colour: "green", damage: 5, rifle: 4, pellets: 7 }, copper: { colour: "blue", damage: 7, rifle: 6, pellets: 10 }, gold: { colour: "red", damage: 6, rifle: 5, pellets: 8 } };   // half hearts, for each round
export const GUNS = {};
for (const [m, v] of Object.entries(METAL)) {
  GUNS[`qol:laser_gun_${m}`] = { kind: "gun", colour: v.colour, damage: v.damage, cost: COST.gun, wait: GUN_WAIT };
  GUNS[`qol:laser_shotgun_${m}`] = { kind: "shotgun", metal: m, colour: v.colour, damage: PELLET, pellets: v.pellets, spread: 7, cost: COST.shotgun, wait: SHOTGUN_WAIT, withCat: `qol:postal_shotgun_${m}` };
  GUNS[`qol:postal_shotgun_${m}`] = { kind: "postal", metal: m, colour: v.colour, damage: PELLET, pellets: v.pellets, spread: 3.5, cost: COST.shotgun, wait: SHOTGUN_WAIT };
  GUNS[`qol:laser_rifle_${m}`] = { kind: "rifle", metal: m, colour: v.colour, damage: v.rifle, cost: COST.rifle, ...RIFLE, withCat: `qol:postal_rifle_${m}` };
  GUNS[`qol:postal_rifle_${m}`] = { kind: "postal_rifle", metal: m, colour: v.colour, damage: v.rifle, cost: COST.rifle, ...CAT_RIFLE };
}
const CATS = new Set(["minecraft:cat", "minecraft:ocelot"]);
const GRAB_REACH = 3.5;
const ready = new Map();        // player -> the tick from which any gun of his shoots again: changing guns does not shorten the wait
const heat = new Map();         // player -> { v: shots of heat, at, hot: too hot until this tick, n }
const open = new Map();         // player -> what is left of the nugget he opened last, 0 to 1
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
  if (!gun?.withCat || !CATS.has(cat.typeId)) return false;
  const at = cat.location;
  try { cat.remove(); } catch { return false; }
  c.setItem(slot, new ItemStack(gun.withCat, 1));
  sound(player.dimension, "mob.cat.meow", at);
  ready.set(player.id, system.currentTick + 10);   // the grabbing tap does not also fire
  return true;
}

const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const isDead = (p) => { try { return p.isValid === false || p.getComponent("minecraft:health")?.currentValue <= 0; } catch { return true; } };
/** Your mount and everything tamed: the ray goes on behind them. */
export function isFriend(player, e) {
  try { if (player.getComponent("minecraft:riding")?.entityRidingOn?.id === e.id) return true; } catch {}
  try { return !!e.getComponent("minecraft:is_tamed") || !!e.getComponent("minecraft:type_family")?.hasTypeFamily("qol_tamed"); } catch { return false; }
}
// Thumbs on glass, or a stick: a shot that would just miss a monster (2.5 degrees or less) is turned onto it. Whoever has a mouse aims alone.
export const HELP = 2.5, HELP_RANGE = 32;
const PEACE = ["minecraft:enderman", "minecraft:zombie_pigman"];   // they do nothing until they are hit: nobody is helped into that
export function helped(player, dim, h, v, skip) {
  let how; try { how = player.inputInfo?.lastInputModeUsed; } catch {}
  if (how !== "Touch" && how !== "Gamepad") return v;
  try {
    if (look(dim, h, v, HELP_RANGE, player, skip).hit) return v;
    let best = HELP, out = v;
    for (const e of dim.getEntities({ families: ["monster"], location: h, maxDistance: HELP_RANGE })) {
      if (skip(e) || PEACE.includes(e.typeId)) continue;
      const a = e.location, top = e.getHeadLocation().y, d = { x: a.x - h.x, y: a.y + (top - a.y) * 0.7 - h.y, z: a.z - h.z }, n = Math.hypot(d.x, d.y, d.z) || 1, dir = { x: d.x / n, y: d.y / n, z: d.z / n };
      const off = Math.acos(Math.min(1, dir.x * v.x + dir.y * v.y + dir.z * v.z)) * 180 / Math.PI - Math.atan(0.3 / n) * 180 / Math.PI;
      if (off < best && look(dim, h, dir, HELP_RANGE, player, skip).hit?.id === e.id) { best = off; out = dir; }
    }
    return out;
  } catch (e) { warnOnce("gun-help", e); return v; }
}
/** The heat of his rifle now: it cools by itself while he does not shoot. */
function warm(player, gun, now) {
  const w = heat.get(player.id) ?? { v: 0, at: now, hot: 0, n: 0, shown: -1 }; heat.set(player.id, w);
  w.v = Math.max(0, w.v - Math.max(0, now - w.at - gun.wait - 1) * 0.6); return w;
}
function showHeat(player, w, gun) { const n = Math.floor(w.v / gun.shots * 6); if (n === w.shown) return; w.shown = n; if (n) bar(player, `${n > 4 ? "§c" : n > 2 ? "§6" : "§e"}${"▮".repeat(n)}§8${"▮".repeat(6 - n)}`); }
function feel(player, heavy) { try { player.runCommand(`camerashake add @s ${heavy ? "0.35 0.2" : "0.07 0.1"} positional`); } catch {} }

/** A burst costs so much of a nugget. What is left of an opened one is kept for the next. */
function feed(player, cost) {
  const left = open.get(player.id) ?? 0; if (left >= cost - 1e-6) { open.set(player.id, left - cost); return true; }
  const n = Math.ceil(cost - left - 1e-6); if (!takeAmmo(player, n)) return false; open.set(player.id, left + n - cost); return true;
}
/** Pull the trigger: two rounds, the second a moment later and where he looks by then. Hitscan from the eyes, the beam drawn from the barrel. Returns "shot", "empty", "cat" or "no". */
export function fire(player, id) {
  const gun = GUNS[id], now = system.currentTick;
  if (!gun || now < (ready.get(player.id) ?? 0)) return "no";
  if (gun.withCat) { const cat = catAhead(player); if (cat) return grabCat(player, cat) ? "cat" : "no"; }
  ready.set(player.id, now + gun.wait);
  const hot = gun.shots ? warm(player, gun, now) : undefined;
  if (hot && now < hot.hot) return "hot";
  if (!feed(player, gun.cost)) {
    ready.set(player.id, now + Math.max(gun.wait, 20)); const need = Math.ceil(gun.cost);
    sound(player.dimension, "random.click", player.getHeadLocation(), 0.7);
    try { player.onScreenDisplay.setActionBar(`§cNeeds ${need} tantalum nugget${need > 1 ? "s" : ""}`); } catch {}
    return "empty";
  }
  round(player, gun, now, hot, false);
  system.runTimeout(() => { try { if (!isDead(player) && inventory(player).getItem(player.selectedSlotIndex)?.typeId === id) round(player, gun, now, hot, true); } catch (e) { warnOnce("gun-second", e); } }, GAP);
  return "shot";
}
function round(player, gun, began, hot, second) {
  const h = player.getHeadLocation(), v = player.getViewDirection(), dim = player.dimension, now = system.currentTick;
  const [fwd, right, down] = MUZZLE[gun.kind], side = Math.hypot(v.x, v.z) || 1;   // the gun is in the right hand
  let vel = { x: 0, y: 0, z: 0 }; try { vel = player.getVelocity(); } catch {}      // while moving, the server's idea of you is a couple of ticks behind your screen
  const start = { x: h.x + v.x * fwd - (v.z / side) * right + vel.x * 2, y: h.y + v.y * fwd - down + vel.y * 2, z: h.z + v.z * fwd + (v.x / side) * right + vel.z * 2 };
  const skip = (e) => isFriend(player, e), aim = helped(player, dim, h, v, skip);
  let hits, crit = false, kill = false;
  if (hot) {
    const steady = player.isSneaking ? 0.5 : 1, [cold, wide] = gun.spread, k = hot.v / gun.shots, dir = bloom(aim, (cold + (wide - cold) * k) * steady);
    const r = shoot(dim, h, dir, { shooter: player, damage: gun.damage, colour: gun.colour, start, skip, head: HEAD });
    hits = r.hit ? [r.hit] : []; crit = r.crit; kill = r.kill; hot.v += 1; hot.at = began; hot.n++;
    sound(dim, "firework.blast", h, 1.5 + k * 0.4 + Math.random() * 0.1, 0.45);
    if (gun.kind === "postal_rifle") { if (hot.n % 3 === 1) sound(dim, "mob.cat.hit", h, 0.9 + k * 0.9, 0.8); if (hot.n % 10 === 1) flyCat(dim, start, r.end); }   // the hotter, the higher the cat
    else sound(dim, "mob.blaze.shoot", h, 1.9, 0.35);
    if (hot.v >= gun.shots) { hot.hot = began + gun.cool; hot.v = 0; hot.shown = -1; sound(dim, "random.fizz", h, 0.9, 0.8); if (gun.kind === "postal_rifle") sound(dim, "mob.cat.hiss", h); bar(player, "§cToo hot"); }
    else showHeat(player, hot, gun);
  } else if (gun.kind === "gun") {
    const r = shoot(dim, h, aim, { shooter: player, damage: gun.damage, colour: gun.colour, start, skip, head: HEAD }); crit = r.crit; kill = r.kill;
    hits = r.hit ? [r.hit] : [];
    sound(dim, "mob.blaze.shoot", h, 1.8);
    sound(dim, "firework.blast", h, 1.7, 0.4);
  } else {
    const r = blast(dim, h, aim, { shooter: player, damage: gun.damage, pellets: gun.pellets, spread: gun.spread, colour: gun.colour, start, skip });
    hits = r.hits.map((x) => x.e); kill = r.hits.some((x) => x.kill);
    for (const x of r.hits) if (x.distance < 6) { try { const h = Math.hypot(v.x, v.z) || 1, k = 1.1 - x.distance / 10; x.e.applyKnockback({ x: (v.x / h) * k, z: (v.z / h) * k }, 0.3); } catch {} }
    if (gun.kind === "postal") { sound(dim, "mob.cat.hit", h, second ? 1.25 : 1); if (!second) flyCat(dim, start, r.end); }
    else { sound(dim, "random.explode", h, 1.9, 0.5); sound(dim, "mob.blaze.shoot", h, 0.8); }
  }
  if (hits.length) { try { player.playSound("random.orb", { pitch: kill ? 0.8 : crit ? 2.4 : 1.9, volume: kill ? 0.8 : 0.5 }); } catch {} }   // the hit marker: higher for a head, low for a kill
  if (!hot || hot.n % 2) feel(player, gun.pellets > 0);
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
    if (now !== h.id || isDead(h.player)) { held.delete(key); continue; }
    try { fire(h.player, h.id); } catch (e) { warnOnce("gun-auto", e); }
  }
}
export function laserGunForget(id) { ready.delete(id); heat.delete(id); held.delete(id); open.delete(id); }
export function initLaserGuns() {
  world.afterEvents.itemUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (GUNS[id]) fire(ev.source, id); } catch (e) { warnOnce("gun-use", e); } });
  world.afterEvents.itemStartUse.subscribe((ev) => { try { const id = ev.itemStack?.typeId; if (GUNS[id]) held.set(ev.source.id, { player: ev.source, id }); } catch (e) { warnOnce("gun-hold", e); } });
  world.afterEvents.itemStopUse.subscribe((ev) => { try { held.delete(ev.source.id); } catch (e) { warnOnce("gun-release", e); } });
  world.beforeEvents.playerInteractWithEntity.subscribe((e) => {
    try {
      if (!GUNS[e.itemStack?.typeId]?.withCat || !CATS.has(e.target?.typeId)) return;
      e.cancel = true;
      const player = e.player, cat = e.target;
      system.run(() => { try { grabCat(player, cat); } catch (err) { warnOnce("cat-grab", err); } });
    } catch (err) { warnOnce("cat-grab", err); }
  });
}
