// Rideable arthropods (2.27.0; the solifuge first). Riding and steering are the game's own (rideable + input_ground_controlled). This file adds what the
// game has no part for: taming with thrown meat, wait / follow, and the mount biting while you are on its back.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const MOUNTS = {
  "qol:solifuge": { name: "solifuge", bite: 4, reach: 3.6, every: 8 },     // quick jaws
};
export const MEATS = new Set(["beef", "porkchop", "chicken", "mutton", "rabbit"].map((n) => `minecraft:${n}`));
export const FEEDS = 3, STILL = 0.3, FEED_GAP = 60, FOCUS = 100;

const fed = new Map();        // mount id -> { n, at }
const calm = new Map();       // mount id -> tick until which it does not hunt
const lastPos = new Map();    // player id -> location at the last feed check
const focus = new Map();      // player id -> { victim, until }: what the rider hit
const toggled = new Map();
const striking = new Map();   // mount id -> { e, until }
const lastBite = new Map();

const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };
const tamed = (e) => { try { return !!e.getComponent("minecraft:is_tamed"); } catch { return false; } };
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
const say = (p, t) => { try { p.sendMessage(t); } catch { /* */ } };
const set = (e, k, v) => { try { e.setProperty(k, v); } catch { /* */ } };

export function strike(mount) {
  set(mount, "qol:strike", true);
  striking.set(mount.id, { e: mount, until: system.currentTick + 12 });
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
    for (const type of Object.keys(MOUNTS)) {
      let near = [];
      try { near = p.dimension.getEntities({ type, location: p.location, maxDistance: 12 }); } catch { continue; }
      for (const m of near) {
        if (!valid(m) || tamed(m)) continue;
        let meat;
        try { meat = p.dimension.getEntities({ type: "minecraft:item", location: m.location, maxDistance: 4 }).find((i) => MEATS.has(i.getComponent("minecraft:item")?.itemStack?.typeId)); } catch { meat = undefined; }
        if (!meat) continue;
        if (!calm.has(m.id)) { try { m.triggerEvent("qol:calm"); } catch (e) { warnOnce("mount-calm", e); } }
        calm.set(m.id, { e: m, until: now + 200 });
        const f = fed.get(m.id) ?? { n: 0, at: -FEED_GAP };
        if (!still || now - f.at < FEED_GAP) continue;
        const item = meat.getComponent("minecraft:item").itemStack;
        try {
          const at = meat.location; meat.remove();
          if (item.amount > 1) { item.amount -= 1; p.dimension.spawnItem(item, at); }
        } catch (e) { warnOnce("mount-eat", e); continue; }
        f.n += 1; f.at = now; fed.set(m.id, f); strike(m);
        if (f.n >= FEEDS) tame(m, p);
        else say(p, `§7It eats. Stay still. §8(${f.n}/${FEEDS})`);
      }
    }
  }
  for (const [id, c] of calm) if (now >= c.until) { calm.delete(id); if (valid(c.e) && !tamed(c.e)) try { c.e.triggerEvent("qol:hunt"); } catch (e) { warnOnce("mount-hunt", e); } }
}
export function tame(m, p) {
  try { m.getComponent("minecraft:tameable")?.tame(p); } catch (e) { warnOnce("mount-tame", e); }
  try { m.triggerEvent("qol:tamed"); } catch (e) { warnOnce("mount-tamed", e); }
  fed.delete(m.id); calm.delete(m.id);
  say(p, `§aThe ${MOUNTS[m.typeId].name} is yours. §7Tap to ride, crouch + tap: wait or follow.`);
}

// ---- wait / follow (crouch + tap, like the cargo birds but the other way round: a plain tap mounts)
function onInteract(e) {
  const m = e.target, p = e.player;
  if (!MOUNTS[m?.typeId] || !p.isSneaking || !tamed(m)) return;
  e.cancel = true;
  const now = system.currentTick;
  if (now - (toggled.get(m.id) ?? -20) < 10) return;
  toggled.set(m.id, now);
  system.run(() => {
    try {
      let waiting = false; try { waiting = !!m.getProperty("qol:waiting"); } catch { /* */ }
      set(m, "qol:waiting", !waiting);
      m.triggerEvent(waiting ? "qol:follow" : "qol:wait");
      say(p, waiting ? "§7It comes with you." : "§7It stays here.");
    } catch (err) { warnOnce("mount-wait", err); }
  });
}

// ---- biting while ridden
const mountOf = (p) => { try { return p.getComponent("minecraft:riding")?.entityRidingOn; } catch { return undefined; } };
const families = (e) => { try { return e.getComponent("minecraft:type_family")?.getTypeFamilies() ?? []; } catch { return []; } };
const spare = (v, m) => !valid(v) || v.id === m.id || v.typeId === "minecraft:player" || v.typeId === "minecraft:item" || tamed(v);
export function victimFor(p, m, reach) {
  const f = focus.get(p.id);
  if (f && system.currentTick < f.until && !spare(f.victim, m) && dist(f.victim.location, m.location) <= reach + 1) return f.victim;
  let look; try { look = p.getViewDirection(); } catch { return undefined; }
  let near = []; try { near = m.dimension.getEntities({ location: m.location, maxDistance: reach, families: ["monster"] }); } catch { return undefined; }
  return near.find((v) => { if (spare(v, m)) return false; const dx = v.location.x - m.location.x, dz = v.location.z - m.location.z; return dx * look.x + dz * look.z > 0; });
}
export function rideStep() {
  const now = system.currentTick;
  for (const p of world.getAllPlayers()) {
    const m = mountOf(p), def = MOUNTS[m?.typeId];
    if (!def || now - (lastBite.get(m.id) ?? -def.every) < def.every) continue;
    const v = victimFor(p, m, def.reach);
    if (!v) continue;
    lastBite.set(m.id, now); strike(m);
    try { v.applyDamage(def.bite, { cause: "entityAttack", damagingEntity: m }); } catch (e) { warnOnce("mount-bite", e); }
  }
}
function onHit(e) {
  const p = e.damagingEntity;
  if (p?.typeId !== "minecraft:player" || !MOUNTS[mountOf(p)?.typeId]) return;
  focus.set(p.id, { victim: e.hitEntity, until: system.currentTick + FOCUS });
}
export function initMounts() {
  world.beforeEvents.playerInteractWithEntity.subscribe((e) => { try { onInteract(e); } catch (err) { warnOnce("mount-interact", err); } });
  world.afterEvents.entityHitEntity.subscribe((e) => { try { onHit(e); } catch (err) { warnOnce("mount-hit", err); } });
  system.runInterval(() => { try { rideStep(); strikeStep(); } catch (e) { warnOnce("mount-ride", e); } }, 4);
  system.runInterval(() => { try { feedStep(); } catch (e) { warnOnce("mount-feed", e); } }, 10);
}
