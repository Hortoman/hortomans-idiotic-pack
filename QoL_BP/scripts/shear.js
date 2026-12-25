// FOR CLAUDE: religion micropatch M3 (2.1.11). Read docs/RELIGION.md (contracts + board) and ../HANDOFF.md before changing this.
// SHEARING: shears on an ADULT villager / trader / illager / piglin, an enderman or another player (or sneak + shears in the air = yourself) circumcises the target
// (circ -> 1, never regrows) and drops a `qol:foreskin`. The shears lose durability, 2 s cooldown per shearer, creative targets allowed.
// EATING the Foreskin (food item, `items/foreskin.json`): the eater's circ -> 0 and NOTHING else, for every faith (user, 2.1.12): a Satanist regrows it and stays a
// Satanist, a Christian stays a Christian (his way to atheism is undecided); only a Jew or Muslim becomes atheist, through faith.js's invariant (jewish / muslim need circ 1).
// M14 (2.1.19): whoever becomes circumcised gets RED PARTICLES at his MIDPOINT (half his body height above the feet) for about 2 s (`bleed`).
// Everything here does nothing while `cfg.faith` is off for the actor.
// The faith / circumcision of PLAYERS is only written through faith.js (setFaith / setCirc). Villagers and endermen keep `qol:circ` as an entity property.
import { world, system, ItemStack } from "@minecraft/server";
import { getCfg } from "./config.js";
import { faithOn, getFaith, getCirc, setCirc, FAITH_LABEL } from "./faith.js";
import { damageTool } from "./harvest.js";
import { isCreative, warnOnce } from "./util.js";

export const FORESKIN = "qol:foreskin";
export const SHEAR_COOLDOWN = 40;   // ticks = 2 s
const K_CIRC = "qol:circ";
const last = new Map();      // shearer id -> tick of the last shearing
const lastEnt = new Map();   // shearer id -> tick of the last shears-on-entity interaction (so the same click is not also a self-shear)

// ---- M14: the red particles at the recipient's midpoint ----
export const BLEED_BURSTS = 20, BLEED_EVERY = 2;                 // 20 bursts, one every 2 ticks = 2 s
export const BLEED_PARTICLES = ["minecraft:redstone_ore_dust_particle", "minecraft:villager_angry"];   // red sparks; the 2nd is the fallback if the 1st is unknown
const BODY_H = { player: 1.8, villager: 1.95, enderman: 2.9 };
const alive = (e) => { try { if (e.isValid === false) return false; const h = e.getComponent("minecraft:health"); if (h && h.currentValue <= 0) return false; void e.location; return true; } catch { return false; } };
let particleName = 0;   // index into BLEED_PARTICLES that worked last
export function bleed(target, kind) {
  const h = BODY_H[kind] ?? 1.8;
  const burst = (i) => {
    try {
      if (!alive(target)) return;                                  // left, died, unloaded: stop at once
      const l = target.location, dim = target.dimension;
      for (let k = 0; k < 3; k++) {
        const at = { x: l.x + (Math.random() - 0.5) * 0.5, y: l.y + h / 2 + (Math.random() - 0.5) * 0.4, z: l.z + (Math.random() - 0.5) * 0.5 };
        try { dim.spawnParticle(BLEED_PARTICLES[particleName], at); } catch { if (particleName < BLEED_PARTICLES.length - 1) particleName++; }
      }
      if (i + 1 < BLEED_BURSTS) system.runTimeout(() => burst(i + 1), BLEED_EVERY);
    } catch (e) { warnOnce("bleed", e); }
  };
  burst(0);
}

const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const isShears = (item) => item?.typeId === "minecraft:shears";
const isBaby = (e) => { try { return !!e.getComponent("minecraft:is_baby"); } catch { return false; } };
// what can be sheared? players, endermen and the ADULT living humanoids (2.20.0). Never a baby of any kind, never a witch, never the undead.
const HUMANOIDS = { "minecraft:player": "player", "minecraft:enderman": "enderman", "minecraft:villager": "villager", "minecraft:villager_v2": "villager", "minecraft:wandering_trader": "wandering trader",
  "minecraft:pillager": "pillager", "minecraft:vindicator": "vindicator", "minecraft:evocation_illager": "evoker", "minecraft:piglin": "piglin", "minecraft:piglin_brute": "piglin brute" };
export function shearKind(e) {
  const kind = HUMANOIDS[e?.typeId];
  if (!kind) return undefined;
  return kind !== "player" && isBaby(e) ? undefined : kind;
}
const circOf = (e, kind) => (kind === "player" ? getCirc(e) : e.getDynamicProperty(K_CIRC) === 1 ? 1 : 0);
const nameOf = (e, kind) => (kind === "player" ? e.name ?? "someone" : kind);

// -> true when a foreskin was taken. Never throws.
export function shear(shearer, target) {
  try {
    const kind = shearKind(target); if (!kind) return false;
    const t = system.currentTick;
    if (circOf(target, kind) === 1) { say(shearer, `§7${target === shearer ? "You are" : kind === "player" ? nameOf(target, kind) + " is" : "It is"} already circumcised.`); return false; }
    if (t - (last.get(shearer.id) ?? -1e9) < SHEAR_COOLDOWN) return false;
    if (!isCreative(shearer) && !damageTool(shearer)) { say(shearer, "§cYour shears are too worn."); return false; }   // damageTool keeps a nearly broken tool alive: refuse instead
    if (kind === "player") setCirc(target, 1, "shear"); else target.setDynamicProperty(K_CIRC, 1);
    last.set(shearer.id, t);
    bleed(target, kind);
    try { target.dimension.spawnItem(new ItemStack(FORESKIN, 1), target.location); } catch (e) { warnOnce("shear-drop", e); }
    say(shearer, target === shearer ? "§eYou circumcised yourself. A Foreskin falls to the ground." : `§eYou circumcised ${kind === "player" ? nameOf(target, kind) : "the " + kind}. A Foreskin falls to the ground.`);
    if (kind === "player" && target !== shearer) say(target, `§e${shearer.name ?? "Someone"} circumcised you.`);
    return true;
  } catch (e) { warnOnce("shear", e); return false; }
}

// afterEvents.itemCompleteUse for the Foreskin. -> true when it changed something
export function eatForeskin(player) {
  try {
    if (!faithOn(getCfg(player))) return false;
    const from = getFaith(player);
    const r = setCirc(player, 0, "foreskin");   // a Jew / Muslim becomes atheist inside setCirc (the invariant)
    const msg = r.faith !== from ? ` You are now ${FAITH_LABEL[r.faith]}.` : "";
    say(player, r.changed ? `§eYou ate it. Your foreskin is restored.${msg}` : `§7You ate it. Nothing to restore.`);
    return true;
  } catch (e) { warnOnce("eat-foreskin", e); return false; }
}

export function initShear() {
  // shears on another creature / player (the world is read-only inside a before event: do the work next tick)
  world.beforeEvents.playerInteractWithEntity.subscribe((e) => {
    try {
      const p = e.player, tg = e.target;
      if (!isShears(e.itemStack) || !shearKind(tg) || !faithOn(getCfg(p))) return;
      lastEnt.set(p.id, system.currentTick);
      const kind = shearKind(tg);
      if (kind !== "player" && circOf(tg, kind) === 0 && system.currentTick - (last.get(p.id) ?? -1e9) >= SHEAR_COOLDOWN) e.cancel = true;   // no trade window for the shearing click
      system.run(() => { shear(p, tg); });
    } catch (err) { warnOnce("shear-interact", err); }
  });
  // sneak + shears in the air = yourself
  world.beforeEvents.itemUse.subscribe((e) => {
    try {
      const p = e.source;
      if (!isShears(e.itemStack) || !p.isSneaking || !faithOn(getCfg(p))) return;
      const at = system.currentTick;
      system.runTimeout(() => { if ((lastEnt.get(p.id) ?? -1e9) >= at - 1) return; shear(p, p); }, 2);   // a click on an entity is not a self-shear
    } catch (err) { warnOnce("shear-use", err); }
  });
  world.afterEvents.itemCompleteUse.subscribe((e) => {
    try { if (e.itemStack?.typeId === FORESKIN) eatForeskin(e.source); } catch (err) { warnOnce("shear-eat", err); }
  });
}
export function shearForget(id) { last.delete(id); lastEnt.delete(id); }
