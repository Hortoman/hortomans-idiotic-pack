// FOR CLAUDE: read ../HANDOFF.md first. LURKER AMBUSHES (2.7.0, owner: "add the rock troll, devils horse and tree lurker as lurkers (chance to spawn when lumbering, mining or swimming)").
// A small chance, per action, that a lurker turns up near the player: chopping a log -> TREE LURKER, breaking stone / ore / deepslate -> ROCK TROLL, swimming -> DEVIL'S HORSE (it flies in over the water).
// Survival / adventure players only, a cooldown per player and kind so it stays an event, never a swarm. It appears IN the broken block (the horse right above the swimmer), with a whisper. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const LOG_RE = /(_log|_stem|_wood|_hyphae)$/;
export const ROCK_RE = /^minecraft:(stone|cobblestone|deepslate|cobbled_deepslate|granite|diorite|andesite|tuff|calcite|blackstone|netherrack|basalt|smooth_basalt)$|_ore$|^minecraft:ancient_debris$/;
export const KINDS = {
  tree: { id: "qol:tree_lurker", chance: 0.04, cooldown: 3600, say: "§8Something tall has noticed the chopping." },
  rock: { id: "qol:rock_troll", chance: 0.025, cooldown: 3600, say: "§8The rock itself did not like that." },
  horse: { id: "qol:devils_horse", chance: 0.012, cooldown: 4800, say: "§8A wing-beat over the water, and it is not a bird." },   // chance is PER SECOND of swimming
};
const last = new Map();   // `${player id}:${kind}` -> tick
const rnd = () => Math.random();

/** Pure: decide if a lurker of `kind` should come for this player now. `r` = random number 0..1. */
export function roll(kind, tick, key, r = rnd()) {
  const k = KINDS[kind], at = last.get(key + ":" + kind);
  if (!k || (at !== undefined && tick - at < k.cooldown)) return false;
  return r < k.chance;
}

// 2.11.0 (owner: "lurkers have to spawn in the exact block that made them spawn, not at a distance"): `at` = the broken block; without one (swimming) right above the player.
export function ambush(player, kind, at) {
  const k = KINDS[kind], p = player.location;
  const spot = at ? { x: at.x + 0.5, y: at.y, z: at.z + 0.5 } : { x: p.x, y: p.y + 1, z: p.z };
  const m = player.dimension.spawnEntity(k.id, spot);
  try { m.addEffect("resistance", 100, { amplifier: 4, showParticles: false }); } catch {}   // or the leaves / stone around would suffocate it
  try { player.sendMessage(k.say); } catch {}
  return m;
}

const eligible = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g === "survival" || g === "adventure"; } catch { return true; } };
function maybe(player, kind, tick, at) {
  const key = player.id; if (player.dimension?.id === "qol:pouch" || !eligible(player) || !roll(kind, tick, key)) return false;
  last.set(key + ":" + kind, tick); try { ambush(player, kind, at); } catch (e) { warnOnce("ambush-" + kind, e); return false; } return true;
}

export function initLurkerSpawns() {
  world.afterEvents.playerBreakBlock.subscribe((e) => {
    try {
      const id = e.brokenBlockPermutation.type.id, tick = system.currentTick;
      if (LOG_RE.test(id)) maybe(e.player, "tree", tick, e.block.location); else if (ROCK_RE.test(id)) maybe(e.player, "rock", tick, e.block.location);
    } catch (err) { warnOnce("lurkerspawn-break", err); }
  });
}
export function lurkerSpawnTick(tick) {
  if (tick % 20 !== 0) return;
  try { for (const p of world.getAllPlayers()) if (p.isSwimming) maybe(p, "horse", tick); } catch (err) { warnOnce("lurkerspawn-swim", err); }
}
export const lurkerSpawnForget = () => last.clear();
