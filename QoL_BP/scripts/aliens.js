// FOR CLAUDE: read ../docs/ALIENS.md first. ALIENS ON MARS (2.14.0): neutral colonists (component group `qol:colonist`), beds at night, the trapdoor doors, and the glasses.
// Taming, following, sitting are the game's own components (entities/alien_*.json). NOT TESTED IN GAME.
import { world, system, BlockPermutation } from "@minecraft/server";
import { MARS_ID, marsDim } from "./mars.js";
import * as T from "./mars_towns.js";
import { GLASSES } from "./kippa.js";
import { addIdiot } from "./idiot.js";
import { warnOnce } from "./util.js";

export const NIGHT_FROM = 13000, NIGHT_TO = 23000, BED_NEAR = 2.2, AWAKE_TICKS = 600, DOOR_NEAR = 2.2, GLASSES_IDIOT = 10;
const awake = new Map();   // entity id -> tick until which a disturbed alien stays up
const family = (e, f) => { try { return !!e.getComponent("minecraft:type_family")?.hasTypeFamily(f); } catch { return false; } };
const aliens = (dim) => { try { return dim.getEntities({ families: ["qol_alien"] }); } catch { return []; } };

export function settle(e) {
  if (family(e, "qol_tamed")) { if (!e.hasTag("qol_tamed")) { e.addTag("qol_tamed"); e.removeTag("qol_colonist"); e.removeTag("qol_asleep"); } return; }
  if (e.hasTag("qol_colonist") || e.hasTag("qol_event")) return;
  e.triggerEvent("qol:settle"); e.addTag("qol_colonist");
}
// a house's alien, placed once when its chunk is built
export function moveIn(dim, house) {
  const e = dim.spawnEntity(`qol:alien_${house.kind}`, house.spawn, { spawnEvent: "qol:settle" });   // born with it: a home (minecraft:home) given by an event after birth does nothing, and the game does not say so
  e.addTag("qol_colonist");
  e.setDynamicProperty("qol:bed", JSON.stringify(house.bed));
  return e;
}
export function sleepTick(e, night, tick) {
  if (!e.hasTag("qol_colonist")) return;
  let bed; try { bed = JSON.parse(e.getDynamicProperty("qol:bed") ?? "null"); } catch {}
  if (!bed) return;
  const asleep = e.hasTag("qol_asleep");
  if (!night || (awake.get(e.id) ?? 0) > tick) {
    if (asleep || e.hasTag("qol_night")) { e.triggerEvent("qol:wake"); e.removeTag("qol_asleep"); e.removeTag("qol_night"); }
    return;
  }
  if (asleep) return;
  const l = e.location;
  if (Math.hypot(l.x - (bed.x + 1), l.z - (bed.z + 0.5), l.y - bed.y) <= BED_NEAR) {
    e.teleport({ x: bed.x + 1, y: bed.y + 0.6, z: bed.z + 0.5 }, { rotation: { x: 0, y: -90 } });
    e.triggerEvent("qol:sleep"); e.addTag("qol_asleep");
  } else if (!e.hasTag("qol_night")) { e.triggerEvent("qol:night"); e.addTag("qol_night"); }   // go home
}
export function disturbed(e, tick) {
  if (!e || !family(e, "qol_alien")) return;
  awake.set(e.id, tick + AWAKE_TICKS);
  if (e.hasTag("qol_asleep") || e.hasTag("qol_night")) { e.triggerEvent("qol:wake"); e.removeTag("qol_asleep"); e.removeTag("qol_night"); }
}
// shut unless somebody is at it
export function doorTick(dim, player) {
  const p = player.location;
  for (const h of T.housesNear(p.x, p.z, 60)) {
    const d = h.door; if (Math.abs(d.x - p.x) > 40 || Math.abs(d.z - p.z) > 40) continue;
    const b = dim.getBlock(d); if (!b || b.typeId !== "minecraft:iron_trapdoor") continue;
    const near = dim.getEntities({ location: { x: d.x + 0.5, y: d.y, z: d.z + 0.5 }, maxDistance: DOOR_NEAR }).some((e) => e.typeId === "minecraft:player" || e.typeId.startsWith("qol:alien_"));
    const shut = !near;
    if (b.permutation.getState("open_bit") !== shut) b.setPermutation(BlockPermutation.resolve("minecraft:iron_trapdoor", { direction: 2, open_bit: shut, upside_down_bit: false }));
  }
}
export function aliensTick(tick) {
  if (tick % 4 !== 0) return;
  const there = world.getAllPlayers().filter((p) => p.dimension.id === MARS_ID);
  if (!there.length) return;
  const dim = marsDim(); if (!dim) return;
  for (const p of there) { try { doorTick(dim, p); } catch (e) { warnOnce("alien-door", e); } }
  if (tick % 20 !== 0) return;
  const tod = world.getTimeOfDay(), night = tod >= NIGHT_FROM && tod < NIGHT_TO;
  for (const e of aliens(dim)) { try { settle(e); sleepTick(e, night, tick); } catch (err) { warnOnce("alien-tick", err); } }
}

// ---- the glasses: every wearer is a nerd idiot
const worn = new Map();
export function glassesTick(player, tick) {
  if (tick % 10 !== 0) return;
  let on; try { on = player.getComponent("minecraft:equippable")?.getEquipmentSlot("Head")?.getItem()?.typeId === GLASSES; } catch { return; }
  const was = worn.get(player.id); worn.set(player.id, on);
  if (on && was === false) { try { player.sendMessage("§cNerd idiot."); } catch {} addIdiot(player, GLASSES_IDIOT, "glasses, you nerd idiot"); }
}
export function aliensForget(id) { worn.delete(id); }
export function initAliens() {
  world.afterEvents.entityHurt.subscribe((ev) => { try { disturbed(ev.hurtEntity, system.currentTick); } catch (e) { warnOnce("alien-hurt", e); } });
}
