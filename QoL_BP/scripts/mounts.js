// Rideable arthropods (2.27.0 solifuge, 2.28.0 scorpion, 2.29.0 amblypygid and uropygid). Riding and steering are the game's own (rideable + input_ground_controlled). This file adds what the
// game has no part for: taming with thrown meat, wait / follow, and the rider's controls (2.28.0):
//   attack button = the mount attacks (playerSwingStart), use button while holding the REINS = its ability (lunge, sting or spray).
// The amblypygid also climbs walls under its rider: push forward into one.
import { world, system, ItemStack, ItemLockMode } from "@minecraft/server";
import { warnOnce, stageOf, stageDamage } from "./util.js";
import { getCfg, setWaypoint } from "./config.js";
import { setMenuOpen } from "./hud.js";
import { openMountWheel } from "./wheel.js";
import { spotFor } from "./whistle.js";
import { attack as grabAttack, sting as scorpionSting, SCORPION, AMBLY, URO } from "./scorpion.js";
import { spray, sprayStep, wildSprayStep } from "./whips.js";
import { timed } from "./ruler.js";
import { GIGA, openWings, glideStep, gliding, callOut, mend, drift } from "./gigatitan.js";
import { PHOENIX, PHOENIX_REINS, lately, riding, seat, flapKey, gape, snap, bite, aloft, phoenixStep, mendPhoenix } from "./phoenix_ride.js";

export const MEATS = new Set(["beef", "porkchop", "chicken", "mutton", "rabbit"].map((n) => `minecraft:${n}`));
export const FEEDS = 3, STILL = 0.3, FEED_GAP = 60, FOCUS = 100;
const night = () => { const t = world.getTimeOfDay(); return t >= 13000 && t < 23000; };
const holding = (p, id) => { try { return p.getComponent("minecraft:inventory").container.getItem(p.selectedSlotIndex)?.typeId === id; } catch { return false; } };
// food = what you throw to tame; still = you must not move while it eats; calms = what makes a wild one stop hunting (without it, the food itself does)
export const REINS = "qol:reins";
export const CHOMP = 3, CHOMP_EVERY = 10, CHEW = 20;                       // solifuge: one bite each time a jaw closes
export const LUNGE = 10, LUNGE_CD = 60, LUNGE_TICKS = 14, LUNGE_H = 1.9;    // shorter and quicker than the mantis lunge will be
export const AMBLY_LUNGE = 6;
export const FISH_MEAT = new Set(["cod", "salmon", "tropical_fish"].map((n) => `minecraft:${n}`));
export const HEAD = "qol:mantis_head";
export const MANTIS = "qol:mantis";
export const LEAP_TICKS = 9, DOUBLE_TICKS = 8;
export const wearsHead = (p) => { try { return p.getComponent("minecraft:equippable")?.getEquipment("Head")?.typeId === HEAD; } catch { return false; } };
export const MOUNTS = {
  [MANTIS]: { name: "mantis", reach: 4.5, every: 35, damage: 14, food: MEATS, still: false, calms: wearsHead, waitText: "Keep the head on.", lunge: 14, push: 2.6, up: 0.55, hop: 3, jumps: true,
              hint: "Attack button: scythes. Use button (reins): lunge. Jump, then jump again in the air.", attack: (m, p) => slash(m, p), ability: (m, p) => lunge(m, lookDir(p)) },
  // wings: the second jump opens them (gigatitan.js); glides: it lets you down softly when you get off in the air
  [GIGA]: { name: "Gigatitan", reach: 4.5, every: 30, damage: 12, food: MEATS, still: false, calms: wearsHead, waitText: "Keep the mantis head on.", lunge: 10, push: 2.2, up: 0.5, wings: true, glides: true,
            hint: "From high ground: jump, then jump again in the air to glide. Look to steer, look down for speed. Attack button: forelegs. Use button (reins): call.", attack: (m, p) => slash(m, p), ability: (m, p) => callOut(m, (t) => note(p, t)) },
  // flaps: the jump button beats its wings (phoenix_ride.js); reins: its own, for a tap and a long press are two things
  [PHOENIX]: { name: "Black Phoenix", reach: 4, food: new Set(), still: true, flaps: true, glides: true, reins: PHOENIX_REINS,
               hint: "Jump: beat the wings, hold to keep beating. Look to steer. Use button (reins): tap to bite, hold to grab. With prey: tap to chew (twice at most), hold to let go.", attack: (m, p) => bite(m, p), ability: () => {} },
  "qol:mosasaur": { name: "mosasaur", reach: 4.5, every: 25, damage: 12, food: FISH_MEAT, still: false, free: true,
                    hint: "Look to steer. Jump: dash. Use button (reins): leap. Attack button: bite.", attack: (m, p) => slash(m, p), ability: (m, p) => leap(m, p) },
  "qol:elasmosaur": { name: "elasmosaur", reach: 5, every: 25, damage: 7, food: FISH_MEAT, still: false, free: true,
                      hint: "Look to steer. Jump: dash. Use button (reins): leap. Attack button: bite.", attack: (m, p) => slash(m, p), ability: (m, p) => leap(m, p) },
  "qol:jaekelopterus": { name: "Jaekelopterus", reach: 4.5, every: 25, damage: 12, food: FISH_MEAT, still: false, free: true,
                         hint: "Look to steer. Jump: dash. Use button (reins): leap. Attack button: claws.", attack: (m, p) => slash(m, p), ability: (m, p) => leap(m, p) },
  "qol:anomalocaris": { name: "Anomalocaris", reach: 4, every: 25, damage: 10, food: FISH_MEAT, still: false, free: true,
                        hint: "Look to steer. Use button (reins): boost. Attack button: claws.", attack: (m, p) => slash(m, p), ability: (m, p) => boost(m, p) },
  "qol:hatzegopteryx": { name: "Hatzegopteryx", reach: 4, every: 30, damage: 8, food: MEATS, still: false, free: true, glides: true, pouch: true,
                         hint: "Look to steer, jump to rise. Attack button: beak. Throat pouch: get off, then crouch + tap holding a chest.", attack: (m, p) => slash(m, p), ability: (m, p) => leap(m, p, true) },
  "qol:solifuge": { name: "solifuge", reach: 3.6, food: MEATS, still: true, hint: "Attack button: jaws. Use button (reins): lunge.",
                    attack: (m, p) => chew(m, p), ability: (m, p) => lunge(m, lookDir(p)) },
  [SCORPION]: { name: "scorpion", reach: 4.5, every: 30, food: new Set(["minecraft:spider_eye"]), still: false, hint: "Attack button: pincers. Use button (reins): sting.",
                attack: (m, p) => pinch(m, p), ability: (m, p) => tail(m, p), calms: (p) => night() && holding(p, "minecraft:soul_lantern") },
  // his pick (2026-12-28): a pheromone, then sugar, while the soldier ignores you
  "qol:soldier_ant": { name: "soldier ant", reach: 3.6, every: 20, damage: 8, food: new Set(["minecraft:sugar"]), still: false, calms: (p, m) => p.hasTag("qol_pheromone") && !m.hasTag("qol_angry"),
                       waitText: "Keep the pheromone on.", hint: "Attack button: jaws. Use button (reins): lunge.", attack: (m, p) => slash(m, p), ability: (m, p) => lunge(m, lookDir(p)) },
  [AMBLY]: { name: "whip spider", reach: 3.6, every: 20, food: new Set(["minecraft:glow_berries"]), still: true, climbs: 1.5, lunge: AMBLY_LUNGE,
             hint: "Attack button: grab. Use button (reins): lunge. Push into a wall to climb.", attack: (m, p) => pinch(m, p), ability: (m, p) => lunge(m, lookDir(p)) },
  [URO]: { name: "whip scorpion", reach: 4, every: 25, food: new Set(["minecraft:fermented_spider_eye"]), still: true, hint: "Attack button: pincers. Use button (reins): poison spray.",
           attack: (m, p) => pinch(m, p), ability: (m, p) => squirt(m, p) },
};

// a wild soldier ant is not in the family qol_mount: it joins when tamed
const WILD_MOUNTS = [{ families: ["qol_mount"] }, { type: "qol:soldier_ant", excludeFamilies: ["qol_mount"] }];
const fed = new Map();        // mount id -> { n, at }
const calm = new Map();       // mount id -> tick until which it does not hunt
const lastPos = new Map();    // player id -> location at the last feed check
const focus = new Map();      // player id -> { victim, until }: what the rider hit
const toggled = new Map();
const chewing = new Map();    // mount id -> { m, p, until, next }
const lunging = new Map();    // mount id -> { m, p, until, hit:Set }
const lastLunge = new Map();
const rides = new Map();      // player id -> { mount, slot }: who is holding reins we gave
const striking = new Map();   // mount id -> { e, until }
const lastBite = new Map();

const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };
const tamed = (e) => { try { return !!e.getComponent("minecraft:is_tamed"); } catch { return false; } };
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
const say = (p, t) => { try { p.sendMessage(t); } catch { /* */ } };
const set = (e, k, v) => { try { e.setProperty(k, v); } catch { /* */ } };

export function strike(mount, ticks = 12) {
  set(mount, "qol:strike", true);
  striking.set(mount.id, { e: mount, until: system.currentTick + ticks });
}
function strikeStep() {
  for (const [id, s] of striking) if (system.currentTick >= s.until || !valid(s.e)) { if (valid(s.e)) set(s.e, "qol:strike", false); striking.delete(id); }
}

// ---- taming: meat thrown beside a wild one while you hold still
export function feedStep() {
  const now = system.currentTick;
  for (const p of world.getAllPlayers()) {
    const was = lastPos.get(p.id), still = !!was && dist(was, p.location) < STILL;
    lastPos.set(p.id, { x: p.location.x, y: p.location.y, z: p.location.z });
    for (const q of WILD_MOUNTS) {
      let near = [];
      try { near = p.dimension.getEntities({ ...q, location: p.location, maxDistance: 12 }); } catch { continue; }
      for (const m of near) {
        const def = MOUNTS[m.typeId];
        if (!def || !valid(m) || tamed(m)) continue;
        const lit = !!def.calms?.(p, m);
        let meat;
        try { meat = p.dimension.getEntities({ type: "minecraft:item", location: m.location, maxDistance: 4 }).find((i) => def.food.has(i.getComponent("minecraft:item")?.itemStack?.typeId)); } catch { meat = undefined; }
        if (def.calms ? !lit : !meat) continue;            // the scorpion only eats while the soul lantern holds it calm
        if (!calm.has(m.id)) { try { m.triggerEvent("qol:calm"); } catch (e) { warnOnce("mount-calm", e); } }
        calm.set(m.id, { e: m, until: now + 200 });
        if (!meat) continue;
        const f = fed.get(m.id) ?? { n: 0, at: -FEED_GAP };
        if ((def.still && !still) || now - f.at < FEED_GAP) continue;
        const item = meat.getComponent("minecraft:item").itemStack;
        try {
          const at = meat.location; meat.remove();
          if (item.amount > 1) { item.amount -= 1; p.dimension.spawnItem(item, at); }
        } catch (e) { warnOnce("mount-eat", e); continue; }
        f.n += 1; f.at = now; fed.set(m.id, f); strike(m);
        if (f.n >= FEEDS) tame(m, p);
        else say(p, `§7It eats. ${def.waitText ?? (def.still ? "Stay still." : def.calms ? "Hold the light." : "Throw more.")} §8(${f.n}/${FEEDS})`);
      }
    }
  }
  for (const [id, c] of calm) if (now >= c.until) { calm.delete(id); if (valid(c.e) && !tamed(c.e)) try { c.e.triggerEvent("qol:hunt"); } catch (e) { warnOnce("mount-hunt", e); } }
}
export function tame(m, p) {
  try { m.getComponent("minecraft:tameable")?.tame(p); } catch (e) { warnOnce("mount-tame", e); }
  try { m.triggerEvent("qol:tamed"); } catch (e) { warnOnce("mount-tamed", e); }
  fed.delete(m.id); calm.delete(m.id);
  try { m.setDynamicProperty("qol:owner", p.id); } catch { /* */ }   // the whistle: a mount belongs to one player
  say(p, `§aThe ${MOUNTS[m.typeId].name} is yours. §7${stageOf(m) < 2 ? "It can be ridden once it is grown. Crouch + tap: wait or follow." : "Tap to ride, crouch + tap: wait or follow."}`);
}

// ---- wait / follow (crouch + tap, or radial command wheel with Pack Menu/Reins/Whistle/petWheel cfg)
function onInteract(e) {
  const m = e.target, p = e.player;
  if (!MOUNTS[m?.typeId] || !tamed(m)) return;
  if (MOUNTS[m.typeId].pouch && e.itemStack?.typeId === "minecraft:chest") return;    // the game opens the throat pouch
  const itemId = e.itemStack?.typeId;
  const wantWheel = (itemId === "qol:mod_menu") || (p.isSneaking && (
    itemId === REINS || itemId === PHOENIX_REINS || itemId === "qol:copper_whistle" || itemId === "qol:gold_whistle" || !!getCfg(p).petWheel
  ));
  if (!p.isSneaking && !wantWheel) return;
  e.cancel = true;
  const now = system.currentTick;
  if (now - (toggled.get(m.id) ?? -20) < 10) return;
  toggled.set(m.id, now);
  if (wantWheel) {
    system.run(() => {
      openMountWheel(p, m, {
        MOUNTS,
        spotFor,
        setWaypoint,
        onOpen: () => setMenuOpen(p.id, true),
        onClose: () => setMenuOpen(p.id, false),
      });
    });
    return;
  }
  system.run(() => {
    try {
      let waiting = false; try { waiting = !!m.getProperty("qol:waiting"); } catch { /* */ }
      set(m, "qol:waiting", !waiting);
      m.triggerEvent(waiting ? "qol:follow" : "qol:wait");
      say(p, waiting ? "§7It comes with you." : "§7It stays here.");
    } catch (err) { warnOnce("mount-wait", err); }
  });
}

// ---- fighting from the saddle
const mountOf = (p) => { try { return p.getComponent("minecraft:riding")?.entityRidingOn; } catch { return undefined; } };
const alive = (e) => { try { return !!e.getComponent("minecraft:health"); } catch { return false; } };
const spare = (v, m) => !valid(v) || v.id === m.id || v.typeId === "minecraft:player" || v.typeId === "minecraft:item" || !alive(v) || tamed(v);
export function lookDir(p) {
  let v = { x: 0, z: 1 }; try { v = p.getViewDirection(); } catch { /* */ }
  const d = Math.hypot(v.x, v.z) || 1; return { x: v.x / d, z: v.z / d };
}
/** every living thing within reach on the side the direction points to, nearest first */
export function inFront(m, dir, reach) {
  let near = []; try { near = m.dimension.getEntities({ location: m.location, maxDistance: reach }); } catch { return []; }
  return near.filter((v) => !spare(v, m) && (v.location.x - m.location.x) * dir.x + (v.location.z - m.location.z) * dir.z > 0).sort((a, b) => dist(a.location, m.location) - dist(b.location, m.location));
}
export function victimFor(p, m, reach) {
  const f = focus.get(p.id);
  if (f && system.currentTick < f.until && !spare(f.victim, m) && dist(f.victim.location, m.location) <= reach + 1) return f.victim;
  return inFront(m, lookDir(p), reach)[0];
}
const hurt = (v, n, by) => { try { v.applyDamage(n * stageDamage(by), { cause: "entityAttack", damagingEntity: by }); } catch (e) { warnOnce("mount-bite", e); } };
function chomp(m, p) {
  const v = p ? victimFor(p, m, MOUNTS[m.typeId].reach) : undefined;
  if (v) hurt(v, CHOMP, m);
}
/** solifuge: the jaws start working; one bite now and one every time a jaw closes again */
export function chew(m, p) {
  const now = system.currentTick, c = chewing.get(m.id);
  strike(m, CHEW);
  if (c && now < c.until) { c.until = now + CHEW; return; }
  chomp(m, p);
  chewing.set(m.id, { m, p, until: now + CHEW, next: now + CHOMP_EVERY });
}
function pinch(m, p) {
  const def = MOUNTS[m.typeId];
  if (system.currentTick - (lastBite.get(m.id) ?? -100) < def.every) return;
  const v = victimFor(p, m, def.reach);
  if (!v) { strike(m); return; }
  lastBite.set(m.id, system.currentTick);
  grabAttack(m, v, true, false);
}
const note = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch { say(p, t); } };
function tail(m, p) {
  const v = victimFor(p, m, MOUNTS[SCORPION].reach + 1);
  if (!scorpionSting(m, v)) note(p, "§8The tail is still recharging.");
  else if (!v) note(p, "§7The sting strikes empty air.");
}
function squirt(m, p) {
  let v = { x: 0, y: 0, z: 1 }; try { v = p.getViewDirection(); } catch { /* */ }
  if (!spray(m, { x: v.x, y: Math.max(-0.3, v.y), z: v.z }, (e) => !spare(e, m))) note(p, "§8The poison is still filling up.");
}
function slash(m, p) {
  const def = MOUNTS[m.typeId];
  if (system.currentTick - (lastBite.get(m.id) ?? -100) < def.every) return;
  lastBite.set(m.id, system.currentTick);
  strike(m);
  const v = victimFor(p, m, def.reach);
  if (v) hurt(v, def.damage, m);
}
// upward shove that still works under a rider (effects do; a plain impulse may be ignored)
const rise = (m, ticks, amplifier) => { try { m.addEffect("levitation", ticks, { amplifier, showParticles: false }); } catch (e) { warnOnce("mount-rise", e); } };
export function leap(m, p, anywhere = false) {
  const now = system.currentTick;
  if (!anywhere && m.isInWater === false) { note(p, "§8It leaps from the water."); return false; }
  if (now - (lastLunge.get(m.id) ?? -LUNGE_CD) < LUNGE_CD) return false;
  lastLunge.set(m.id, now);
  rise(m, LEAP_TICKS, 17);
  try { m.addEffect("speed", LUNGE_TICKS * 2, { amplifier: 5, showParticles: false }); } catch { /* */ }
  return true;
}
// anomalocaris: a rocket-like beat of the fins. Only water gives it speed; in the air it keeps what it has
export const BOOST_TICKS = 30, BOOST_CD = 40;
export function boost(m, p) {
  const now = system.currentTick;
  if (m.isInWater === false) { note(p, "§8It can only push off water."); return false; }
  if (now - (lastLunge.get(m.id) ?? -BOOST_CD) < BOOST_CD) return false;
  lastLunge.set(m.id, now);
  let v = { x: 0, y: 0, z: 1 }; try { v = p.getViewDirection(); } catch { /* */ }
  try { m.applyImpulse({ x: v.x * 1.5, y: v.y * 1.5, z: v.z * 1.5 }); } catch { /* the effect still works under a rider */ }
  try { m.addEffect("speed", BOOST_TICKS, { amplifier: 9, showParticles: false }); } catch { /* */ }
  strike(m, BOOST_TICKS);
  return true;
}
// the mantis: the first jump is the game's own (hold and release, like a horse), the second is this, once per flight
const jumped = new Set();
export function onJump(e) {
  if (String(e.button) !== "Jump") return;
  const down = String(e.newButtonState) === "Pressed"; let m = mountOf(e.player); if (down && !m) { const b = lately(e.player); if (b && seat(b, e.player)) m = b; }
  if (!down || MOUNTS[m?.typeId]?.flaps) { if (!down) flapKey(m, e.player, false); else if (tamed(m)) flapKey(m, e.player, true); return; }
  if (MOUNTS[m?.typeId]?.wings) { if (tamed(m) && m.isOnGround === false && !m.isInWater) openWings(m, e.player); return; }
  if (!MOUNTS[m?.typeId]?.jumps || !tamed(m) || m.isOnGround !== false || jumped.has(m.id)) return;
  jumped.add(m.id);
  rise(m, DOUBLE_TICKS, 19);
  try { m.addEffect("speed", 20, { amplifier: 3, showParticles: false }); } catch { /* */ }
}
export function landStep() {
  for (const p of world.getAllPlayers()) { const m = mountOf(p); if (m?.typeId === PHOENIX) riding(p, m); if (m && jumped.has(m.id) && m.isOnGround !== false) jumped.delete(m.id); }
}
export function lunge(m, dir) {
  const now = system.currentTick;
  if (now - (lastLunge.get(m.id) ?? -LUNGE_CD) < LUNGE_CD) return false;
  lastLunge.set(m.id, now);
  const def = MOUNTS[m.typeId], h = def?.push ?? LUNGE_H, up = def?.up ?? 0.3;
  try { m.applyImpulse({ x: dir.x * h, y: up, z: dir.z * h }); }
  catch { try { m.applyKnockback({ x: dir.x * h, z: dir.z * h }, up); } catch (e) { warnOnce("mount-lunge", e); } }
  if (def?.hop && tamed(m)) rise(m, def.hop, 9);
  try { m.addEffect("speed", LUNGE_TICKS, { amplifier: 7, showParticles: false }); } catch { /* */ }   // in case the shove is ignored under a rider
  strike(m, LUNGE_TICKS);
  lunging.set(m.id, { m, dir, damage: MOUNTS[m.typeId]?.lunge ?? LUNGE, until: now + LUNGE_TICKS, hit: new Set() });
  return true;
}
function fightStep() {
  const now = system.currentTick;
  for (const [id, c] of chewing) {
    if (now >= c.until || !valid(c.m)) { chewing.delete(id); continue; }
    if (now >= c.next) { c.next = now + CHOMP_EVERY; chomp(c.m, c.p); }
  }
  for (const [id, l] of lunging) {
    if (now >= l.until || !valid(l.m)) { lunging.delete(id); continue; }
    let near = [];
    if (tamed(l.m)) near = inFront(l.m, l.dir, 3.2);
    else try { near = l.m.dimension.getEntities({ type: "minecraft:player", location: l.m.location, maxDistance: 2.8 }); } catch { /* */ }
    for (const v of near) if (!l.hit.has(v.id)) { l.hit.add(v.id); hurt(v, l.damage, l.m); }
  }
}
// a wild solifuge lunges by itself at a player a few blocks off
export function wildLungeStep() {
  for (const p of world.getAllPlayers()) {
    let g = "survival"; try { g = String(p.getGameMode()).toLowerCase(); } catch { /* */ }
    if (g === "creative" || g === "spectator") continue;
    let near = []; try { near = p.dimension.getEntities({ type: "qol:solifuge", location: p.location, maxDistance: 9 }); } catch { continue; }
    for (const m of near) {
      if (m.hasTag?.("qolzoo_fight") || m.hasTag?.("qolzoo_calm")) continue;
      const d = dist(p.location, m.location);
      if (!valid(m) || tamed(m) || calm.has(m.id) || stageOf(m) === 0 || d < 4 || Math.abs(p.location.y - m.location.y) > 3) continue;
      const x = p.location.x - m.location.x, z = p.location.z - m.location.z, n = Math.hypot(x, z) || 1;
      if (now() - (lastLunge.get(m.id) ?? -200) >= 100) lunge(m, { x: x / n, z: z / n });
    }
  }
}
const now = () => system.currentTick;

// ---- the controls
export function onSwing(e) {
  const p = e.player, m = mountOf(p), def = MOUNTS[m?.typeId];
  if (!def || !tamed(m)) return;
  const src = String(e.swingSource ?? "Attack");
  if (src === "Attack" || src === "Mine" || src === "None") def.attack(m, p);
}
export function useReins(p) {
  const m = mountOf(p), def = MOUNTS[m?.typeId];
  if (def && tamed(m)) def.ability(m, p);
}
const bag = (p) => p.getComponent("minecraft:inventory").container;
const takeReins = (c) => { for (let i = 0; i < c.size; i++) if ([REINS, PHOENIX_REINS].includes(c.getItem(i)?.typeId)) c.setItem(i, undefined); };
/** reins appear in your hand when you mount and vanish when you get off */
export function reinsStep() {
  for (const p of world.getAllPlayers()) {
    const m = mountOf(p), on = !!MOUNTS[m?.typeId] && tamed(m), had = rides.get(p.id);
    try {
      if (on && had?.mount !== m.id) {
        const c = bag(p); takeReins(c);
        const was = p.selectedSlotIndex;
        let slot = !c.getItem(was) ? was : -1;
        for (let i = 0; slot < 0 && i < 9; i++) if (!c.getItem(i)) slot = i;
        if (slot >= 0) {
          const it = new ItemStack(MOUNTS[m.typeId].reins ?? REINS, 1); try { it.lockMode = ItemLockMode.slot; } catch { /* */ }
          c.setItem(slot, it); p.selectedSlotIndex = slot;
          say(p, `§7${MOUNTS[m.typeId].hint}`);
        } else say(p, "§cNo free hotbar slot for the reins. §7Empty one and mount again to use the lunge or sting.");
        if (m.typeId === GIGA) mend(m); if (m.typeId === PHOENIX) mendPhoenix(m);
        rides.set(p.id, { mount: m.id, was, glides: !!MOUNTS[m.typeId].glides });
      } else if (!on) {
        if (had || system.currentTick % 100 < 5) takeReins(bag(p));      // 36 slots: on getting off, else now and then for reins left by an older session
        if (had?.glides) { try { p.addEffect("slow_falling", 200, { showParticles: false }); } catch { /* */ } }   // got off in the air
        if (had) { p.selectedSlotIndex = had.was; rides.delete(p.id); }
      }
    } catch (e) { warnOnce("mount-reins", e); }
  }
}
// the mount turns with your view at once instead of swinging round slowly
export function turnStep() {
  for (const p of world.getAllPlayers()) {
    const m = mountOf(p);
    if (!MOUNTS[m?.typeId] || MOUNTS[m.typeId].free || gliding(m) || aloft(m)) continue;      // the look-to-steer ones turn by themselves
    try {
      const want = p.getRotation().y, have = m.getRotation().y, d = ((want - have + 540) % 360) - 180;
      if (Math.abs(d) > 8) m.setRotation({ x: 0, y: have + Math.max(-30, Math.min(30, d)) });
    } catch (e) { warnOnce("mount-turn", e); }
  }
}
// climbing under a rider: the game's climbing only works for a mob that steers itself, so while you push into a wall the mount is floated up it
export function climbStep() {
  for (const p of world.getAllPlayers()) {
    const m = mountOf(p), def = MOUNTS[m?.typeId];
    if (!def?.climbs || !tamed(m)) continue;
    try {
      const dir = lookDir(p), at = m.location, look = { x: dir.x, y: 0, z: dir.z }, o = { maxDistance: def.climbs, includePassableBlocks: false, includeLiquidBlocks: false };
      const wall = (h) => !!m.dimension.getBlockFromRay({ x: at.x, y: at.y + h, z: at.z }, look, o);
      if (!wall(0.2) || (m.isOnGround !== false && !wall(1.2))) continue;      // a one-block step is walked up as usual
      let push = 1; try { push = p.inputInfo.getMovementVector().y; } catch { /* */ }
      if (push > 0.2) m.addEffect("levitation", 4, { amplifier: 3, showParticles: false });
      else m.addEffect("slow_falling", 10, { showParticles: false });           // hang on the wall instead of dropping off it
    } catch (e) { warnOnce("mount-climb", e); }
  }
}
function onHit(e) {
  const p = e.damagingEntity;
  if (p?.typeId !== "minecraft:player" || !MOUNTS[mountOf(p)?.typeId]) return;
  focus.set(p.id, { victim: e.hitEntity, until: system.currentTick + FOCUS });
}
// a wild solifuge's own bites: keep the jaws chewing
function onHurt(e) {
  const a = e.damageSource?.damagingEntity;
  if (a?.typeId === "qol:solifuge" && e.damageSource.cause === "entityAttack" && !tamed(a)) strike(a, CHOMP_EVERY + 2);
}
export function initMounts() {
  world.beforeEvents.playerInteractWithEntity.subscribe((e) => { try { onInteract(e); } catch (err) { warnOnce("mount-interact", err); } });
  world.afterEvents.entityHitEntity.subscribe((e) => { try { onHit(e); } catch (err) { warnOnce("mount-hit", err); } });
  try { world.afterEvents.playerButtonInput.subscribe((e) => { try { onJump(e); } catch (err) { warnOnce("mount-jump", err); } }); } catch (e) { warnOnce("mount-buttons", e); }
  world.afterEvents.playerSwingStart.subscribe((e) => { try { onSwing(e); } catch (err) { warnOnce("mount-swing", err); } });
  world.afterEvents.itemUse.subscribe((e) => { try { if (e.itemStack?.typeId === REINS) useReins(e.source); } catch (err) { warnOnce("mount-use", err); } });
  for (const [ev, go] of [["itemStartUse", gape], ["itemStopUse", snap]]) try { world.afterEvents[ev].subscribe((e) => { try { if (e.itemStack?.typeId !== PHOENIX_REINS) return; const m = mountOf(e.source); if (m?.typeId === PHOENIX && tamed(m)) go(m, e.source); } catch (err) { warnOnce("mount-" + ev, err); } }); } catch (e) { warnOnce("mount-" + ev, e); }
  world.afterEvents.entityHurt.subscribe((e) => { try { onHurt(e); } catch (err) { warnOnce("mount-hurt", err); } });
  system.runInterval(timed("mounts", () => { try { turnStep(); fightStep(); strikeStep(); sprayStep(); climbStep(); landStep(); glideStep(); phoenixStep(drift, spare); } catch (e) { warnOnce("mount-ride", e); } }), 1);
  system.runInterval(timed("mounts", () => { try { reinsStep(); wildLungeStep(); wildSprayStep((m) => calm.has(m.id)); } catch (e) { warnOnce("mount-reins", e); } }), 5);
  system.runInterval(timed("mounts", () => { try { feedStep(); } catch (e) { warnOnce("mount-feed", e); } }), 10);
}
