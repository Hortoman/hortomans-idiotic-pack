// ANY GUN FOR A PET ALIEN (his order, 2027-01-02, 05:04). Hold a gun of the pack, tap your gun alien with the glasses: he takes it in place of his own, and gives back the one he had from you. Crouch and tap with an empty hand: you have it again.
// He shoots it with its own damage, pace, reach and figure, without ammunition and without its ability. Dying he drops it. What he holds is drawn by a second render controller (make_pet_guns.py), told by the property qol:gun.
import { world, system, ItemStack } from "@minecraft/server";
import { GUNS } from "./lasergun.js";
import { shoot, blast, normal, PET } from "./lasers.js";
import { scorch, chip, sound, splash, burst } from "./gun_feel.js";
import { legs, leaveNail } from "./nailgun.js";
import { squirt } from "./poop.js";
import { stink } from "./stink.js";
import { mark, marked } from "./exo.js";
import { warnOnce } from "./util.js";
import { beside, burn, charmed, SPELL, spells, write } from "./spells.js";

export const ALIEN = "qol:alien_gun", KEY = "qol:pet_gun", LIST = Object.keys(GUNS).sort(), UPGRADED = 0.75;          // the order of LIST is the number in qol:gun, from 1 (make_pet_guns.py sorts the same way)
const held = new Map(), next = new Map();
/** { id, up, name } of the gun somebody gave him, or undefined */
export function gunOf(e) { if (!held.has(e.id)) { let g; try { g = JSON.parse(e.getDynamicProperty(KEY) ?? "null") ?? undefined; } catch { /* none */ } held.set(e.id, g && GUNS[g.id] ? g : undefined); } return held.get(e.id); }
function keep(e, g) { held.set(e.id, g); e.setDynamicProperty(KEY, g ? JSON.stringify(g) : undefined); e.setProperty("qol:gun", g ? LIST.indexOf(g.id) + 1 : 0); }
const thing = (g) => { const it = new ItemStack(g.id, 1); if (g.up) mark(it); if (g.name) it.nameTag = g.name; if (g.sp) write(it, g.sp); return it; };
export function yours(e, p) { try { const t = e.getComponent("minecraft:tameable") ?? e.getComponent("minecraft:is_tamed"); if (!e.getComponent("minecraft:type_family")?.hasTypeFamily("qol_tamed")) return false; const id = t?.tamedToPlayerId; return !id || id === p.id; } catch { return false; } }
/** @returns "took", "gave" or undefined: what a tap with this in the hand does */
export function swap(p, e) {
  const c = p.getComponent("minecraft:inventory").container, i = p.selectedSlotIndex, it = c.getItem(i), had = gunOf(e), say = (t) => { try { p.onScreenDisplay.setActionBar(t); } catch { /* */ } };
  if (it && GUNS[it.typeId]) { keep(e, { id: it.typeId, up: marked(it) || undefined, name: it.nameTag || undefined, sp: Object.keys(spells(it)).length ? spells(it) : undefined }); c.setItem(i, had ? thing(had) : undefined); sound(e.dimension, "random.orb", e.location, 0.7, 0.6); say("§aHe takes it. §7Crouch and tap with an empty hand to have it back"); return "took"; }
  if (!it && had) { keep(e, undefined); c.setItem(i, thing(had)); sound(e.dimension, "random.orb", e.location, 1.3, 0.6); say("§7He has his own gun again"); return "gave"; }
  return undefined;
}
/** his shot, in place of his own (lasers.js). False: he has nothing of yours. He pulls the trigger about every 10 ticks: a quick gun shoots several times in between */
export function fire(e, dim, target, from) {
  const g = gunOf(e), gun = g && charmed(GUNS[g.id], g.sp ?? {}); if (!gun) return false; const w = gun.wait * (g.up ? UPGRADED : 1), now = system.currentTick; if (now < (next.get(e.id) ?? 0)) return true; const n = Math.max(1, Math.min(4, Math.floor(10 / w))); next.set(e.id, now + Math.round(w * n));
  const again = (k) => { try { if (!e.isValid || !target.isValid || gunOf(e) !== g) return; const a = e.location; one(e, dim, target, k ? { ...a, y: a.y + 0.4 } : from, gun); } catch (x) { warnOnce("pet-again", x); } };
  again(0); for (let k = 1; k < n; k++) system.runTimeout(() => again(k), Math.round(k * w)); return true;
}
function one(e, dim, target, from, gun) {
  let tall = 1.2; try { tall = target.getHeadLocation().y - target.location.y; } catch { /* */ } const t = target.location, d = { x: t.x - from.x, y: t.y + Math.max(0.3, tall * 0.65) - from.y, z: t.z - from.z }, n = Math.hypot(d.x, d.y, d.z) || 1, dir = { x: d.x / n, y: d.y / n, z: d.z / n };
  const friend = (q) => { try { return q.typeId === "minecraft:player" || !!q.getComponent("minecraft:is_tamed") || !!q.getComponent("minecraft:type_family")?.hasTypeFamily("qol_alien"); } catch { return false; } };
  const o = { shooter: e, damage: gun.damage, colour: gun.colour, skip: friend, range: gun.range }, start = { x: from.x + dir.x * 0.6, y: from.y + dir.y * 0.6, z: from.z + dir.z * 0.6 }; let hits;
  if (gun.base === "shotgun") { const r = blast(dim, from, dir, { ...o, start, pellets: gun.pellets, spread: gun.spread, falloff: gun.falloff, pierce: gun.pierce }); hits = r.hits; for (const m of r.marks.slice(0, 5)) scorch(dim, m.at, normal(m.face), gun.colour, 0.7); }
  else { const r = shoot(dim, from, dir, { ...o, start, pierce: gun.pierce ?? 1, wide: gun.base === "nailgun" ? 0.025 : gun.base === "hose" ? 0.11 : undefined }); hits = r.hits; if (gun.base === "hose") { squirt(dim, start, r.end); for (const x of hits) stink(x.e, 1, e); } if (gun.base === "nailgun") for (const x of hits) legs(x, dim);
    if (r.face) { if (gun.base === "nailgun") leaveNail(dim, r.end, dir); if (gun.base === "nailgun" || gun.base === "hose") chip(dim, r.end, normal(r.face), gun.colour); else scorch(dim, r.end, normal(r.face), gun.colour); } }
  if (gun.rays) for (const q of beside(dir)) hits = hits.concat(shoot(dim, from, q, { ...o, damage: gun.damage * (gun.base === "shotgun" ? SPELL.pelletRays : SPELL.rays), start, wide: 0.025 }).hits); if (gun.flame) burn(hits);
  sound(dim, { rifle: "qol.gun.rifle", nailgun: "qol.gun.nail", hose: "qol.gun.squirt", shotgun: "qol.gun.shotgun" }[gun.base] ?? "qol.gun.handgun", from, 1.15, 0.6); for (const x of hits) { splash(dim, x.at, gun.colour); if (x.kill) burst(dim, x.at, gun.colour); }
}
export function initPetGuns() {
  PET.fire = fire;
  world.beforeEvents.playerInteractWithEntity.subscribe((ev) => { try {
    const e = ev.target, p = ev.player, id = ev.itemStack?.typeId; if (e?.typeId !== ALIEN || !(GUNS[id] || (!id && p.isSneaking && gunOf(e))) || !yours(e, p)) return; ev.cancel = true; system.run(() => { try { if (e.isValid) swap(p, e); } catch (x) { warnOnce("pet-gun", x); } });
  } catch (x) { warnOnce("pet-gun-tap", x); } });
  world.afterEvents.entityDie.subscribe((ev) => { const e = ev.deadEntity; try { if (e?.typeId !== ALIEN) return; const g = gunOf(e); held.delete(e.id); next.delete(e.id); if (g) e.dimension.spawnItem(thing(g), { x: e.location.x, y: e.location.y + 0.4, z: e.location.z }); } catch (x) { warnOnce("pet-gun-drop", x); } });
}
