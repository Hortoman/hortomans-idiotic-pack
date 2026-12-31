// ARACK ATTACK (the owner's answer, 2026-12-31): the night twin of My ANTagonist. Our whip spiders, whip scorpions, solifuges and scorpions come with the game's own spiders, in waves that grow.
// The event contract is the one of events.js (`custom`), the size of the raid is the ant raid's own. Untested in game.
// The animals drop only what wild ones drop. What the raid pays lies where the last one fell. Whatever is left goes when it ends; one you tamed meanwhile is yours.
import { world, system, ItemStack } from "@minecraft/server";
import { TOTAL, MAX_ALIVE, LIMIT } from "./ants.js";
import { raidSpot } from "./anthill.js";
import { warnOnce } from "./util.js";

export const ARACK_TAG = "qol_arack";
const EVENT = "qol_event", FAR = 48, PAUSE = 600;             // a spot further than FAR is chosen anew; a wave waits for the one before it this long at most
const S = "minecraft:spider", C = "minecraft:cave_spider", WHIP = "qol:amblypygid", VINEGAR = "qol:uropygid", SUN = "qol:solifuge", STING = "qol:scorpion";
export const WAVES = [[S, S], [S, S, WHIP], [S, S, WHIP, SUN], [S, S, C, WHIP, VINEGAR], [S, S, C, SUN, VINEGAR, STING]];
const KINDS = new Set(WAVES.flat());
export const REWARD = [["minecraft:glow_berries", 3], ["minecraft:fermented_spider_eye", 3], ["minecraft:spider_eye", 3]];   // what tames a whip spider, a whip scorpion and a scorpion

const raids = new Map();                                       // player id -> { player, dimId, spot, wave, owed, spawned, next, since, alive: Map(entity id -> entity), t0, onEnd }
const rnd = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
const tell = (p, m) => { try { p.sendMessage(m); } catch { /* just left */ } };
const standing = (e) => { try { return !!e?.isValid; } catch { return false; } };
const tamed = (e) => { try { return !!e.getComponent("minecraft:is_tamed"); } catch { return false; } };
const free = (e) => { for (const t of [ARACK_TAG, EVENT]) try { e.removeTag(t); } catch { /* gone */ } };
function sweep(raid) { for (const e of raid.alive.values()) if (standing(e)) { if (tamed(e)) free(e); else try { e.remove(); } catch (err) { warnOnce("arack-sweep", err); } } raid.alive.clear(); }
function finish(raid, words) { raids.delete(raid.player.id); sweep(raid); if (words) tell(raid.player, words); try { raid.onEnd?.(); } catch (e) { warnOnce("arack-end", e); } }
export const raidOf = (id) => raids.get(id);

export const arackEvent = {
  active: (p) => raids.has(p.id),
  start(player, onEnd, opts = {}) {
    if (raids.has(player.id)) return false;
    const spot = raidSpot(player);
    if (!spot) { if (opts.manual) { tell(player, "§cNo open ground nearby for a raid: try again on grass or dirt."); return true; } return false; }
    const tick = system.currentTick;
    raids.set(player.id, { player, dimId: player.dimension.id, spot, wave: 0, owed: [...WAVES[0]], spawned: 0, next: tick + 80, since: tick, alive: new Map(), t0: tick, onEnd });
    tell(player, `§5§lARACK ATTACK.§r §7Something with too many legs is on its way, and it has brought the family. §8(${spot.x} ${spot.y} ${spot.z})`);
    return true;
  },
  tick(player, tick) {
    const r = raids.get(player.id);
    if (!r || tick < r.next) return;
    r.next = tick + 10; r.player = player;
    if (player.dimension.id !== r.dimId) return finish(r, "§7The spiders lost your trail.");
    if (tick - r.t0 > LIMIT) return finish(r, "§7The spiders lost interest.");
    for (const [id, e] of r.alive) if (!standing(e)) r.alive.delete(id); else if (tamed(e)) { free(e); r.alive.delete(id); }
    if (!r.owed.length) {
      if (r.wave === WAVES.length - 1) { if (!r.alive.size) finish(r, "§aArack Attack is over. §7The rest is housekeeping."); return; }
      if (r.alive.size > 1 && tick - r.since < PAUSE) return;
      r.wave++; r.owed = [...WAVES[r.wave]]; r.since = tick;
      tell(player, `§5Arack Attack§7: wave ${r.wave + 1} of ${WAVES.length}.`);
    }
    if (!r.group) {                                             // up to three together, but one at a call: each costs the game its own milliseconds
      r.group = Math.max(0, Math.min(3, r.owed.length, MAX_ALIVE - r.alive.size, TOTAL - r.spawned));
      if (!r.group) return;
    }
    if (Math.hypot(player.location.x - r.spot.x, player.location.z - r.spot.z) > FAR) { const s = raidSpot(player); if (!s) { r.next = tick + 60; return; } r.spot = s; }
    const id = r.owed.shift(), i = --r.group; r.spawned++;
    if (!r.group) r.next = tick + rnd(50, 90);
    try { const e = player.dimension.spawnEntity(id, { x: r.spot.x + 0.5 + (i - 1) * 2, y: r.spot.y, z: r.spot.z + 0.5 }); e.addTag(ARACK_TAG); e.addTag(EVENT); r.alive.set(e.id, e); if (id.startsWith("qol:")) for (const v of ["qol:adult", "qol:hunt"]) e.triggerEvent(v); }   // the young of the wild do not fight
    catch (err) { warnOnce("arack-wave", err); }
  },
};
function onDie(e) {
  const d = e.deadEntity;
  if (!KINDS.has(d?.typeId)) return;
  for (const r of raids.values()) {
    if (!r.alive.delete(d.id)) continue;
    if (r.owed.length || r.wave < WAVES.length - 1 || r.alive.size) return;
    for (const [id, n] of REWARD) d.dimension.spawnItem(new ItemStack(id, n), d.location);
    return;
  }
}
// One that was away with its land, or was saved while the world closed, belongs to no raid any more.
function onLoad(e) {
  if (!KINDS.has(e.entity?.typeId) || !e.entity.hasTag(ARACK_TAG)) return;
  for (const r of raids.values()) if (r.alive.has(e.entity.id)) return;
  system.run(() => { const m = e.entity; if (!standing(m)) return; if (tamed(m)) free(m); else m.remove(); });
}
export function initArack() {
  world.afterEvents.entityDie.subscribe((e) => { try { onDie(e); } catch (err) { warnOnce("arack-die", err); } });
  world.afterEvents.entityLoad.subscribe((e) => { try { onLoad(e); } catch (err) { warnOnce("arack-load", err); } });
}
export function arackForget(id) { const r = raids.get(id); if (r) { raids.delete(id); sweep(r); } }
