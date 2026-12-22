// FOR CLAUDE: read ../HANDOFF.md first. LURKER AMBUSHES (2.7.0, owner: "add the rock troll, devils horse and tree lurker as lurkers (chance to spawn when lumbering, mining or swimming)").
// A small chance, per action, that a lurker turns up near the player: chopping a log -> TREE LURKER, breaking stone / ore / deepslate -> ROCK TROLL, swimming -> DEVIL'S HORSE (it flies in over the water).
// Survival / adventure players only, a cooldown per player and kind so it stays an event, never a swarm. It appears 10-14 blocks away on the surface (the horse in the air), with a whisper. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";

export const LOG_RE = /(_log|_stem|_wood|_hyphae)$/;
export const ROCK_RE = /^minecraft:(stone|cobblestone|deepslate|cobbled_deepslate|granite|diorite|andesite|tuff|calcite|blackstone|netherrack|basalt|smooth_basalt)$|_ore$|^minecraft:ancient_debris$/;
export const KINDS = {
  tree: { id: "qol:tree_lurker", chance: 0.04, cooldown: 3600, say: "§8Something tall has noticed the chopping.", air: 0 },
  rock: { id: "qol:rock_troll", chance: 0.025, cooldown: 3600, say: "§8The rock itself did not like that.", air: 0 },
  horse: { id: "qol:devils_horse", chance: 0.012, cooldown: 4800, say: "§8A wing-beat over the water, and it is not a bird.", air: 4 },   // chance is PER SECOND of swimming
};
const last = new Map();   // `${player id}:${kind}` -> tick
const rnd = () => Math.random();

/** Pure: decide if a lurker of `kind` should come for this player now. `r` = random number 0..1. */
export function roll(kind, tick, key, r = rnd()) {
  const k = KINDS[kind], at = last.get(key + ":" + kind);
  if (!k || (at !== undefined && tick - at < k.cooldown)) return false;
  return r < k.chance;
}

function surfaceY(dim, x, z, fallback) {
  try { const b = dim.getTopmostBlock({ x, z }); if (b) return b.location.y + 1; } catch {}
  return fallback;
}

export function ambush(player, kind) {
  const k = KINDS[kind], a = rnd() * Math.PI * 2, r = 10 + rnd() * 4, p = player.location;
  const x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r, y = k.air ? p.y + k.air : surfaceY(player.dimension, Math.floor(x), Math.floor(z), p.y);
  const m = player.dimension.spawnEntity(k.id, { x, y, z });
  try { player.sendMessage(k.say); } catch {}
  return m;
}

const eligible = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g === "survival" || g === "adventure"; } catch { return true; } };
function maybe(player, kind, tick) {
  const key = player.id; if (!eligible(player) || !roll(kind, tick, key)) return false;
  last.set(key + ":" + kind, tick); try { ambush(player, kind); } catch (e) { warnOnce("ambush-" + kind, e); return false; } return true;
}

export function initLurkerSpawns() {
  world.afterEvents.playerBreakBlock.subscribe((e) => {
    try {
      const id = e.brokenBlockPermutation.type.id, tick = system.currentTick;
      if (LOG_RE.test(id)) maybe(e.player, "tree", tick); else if (ROCK_RE.test(id)) maybe(e.player, "rock", tick);
    } catch (err) { warnOnce("lurkerspawn-break", err); }
  });
}
export function lurkerSpawnTick(tick) {
  if (tick % 20 !== 0) return;
  try { for (const p of world.getAllPlayers()) if (p.isSwimming) maybe(p, "horse", tick); } catch (err) { warnOnce("lurkerspawn-swim", err); }
}
export const lurkerSpawnForget = () => last.clear();
