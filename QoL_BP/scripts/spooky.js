// SPOOKY SCARY (his answer, 2027-01-01: "A raid of their own, Raid named spooky scary as random event"). A night raid of Evil Fucking Skeletons, in five waves. Same bones as Arack Attack (the contract is the one of events.js, `custom`), other guests. Mock only.
// Every wave is announced; the piles lie there already and get up as you come near; heads on legs run about in between, count for nothing and go when it ends.
import { world, system, ItemStack } from "@minecraft/server";
import { raidSpot } from "./anthill.js";
import { SKELETON } from "./evil_skeleton.js";
import { warnOnce } from "./util.js";

export const SPOOKY_TAG = "qol_spooky";
const EVENT = "qol_event", FAR = 48, PAUSE = 700;
export const LIMIT = 9600, MOST = 7;                            // ticks until they lose interest; so many at once who count
const J = "kind_0", T = "kind_1", A = "kind_2", L = "kind_3", R = "kind_4", P = "pair", HJ = "heap_0", HT = "heap_1", HL = "heap_3";
export const WAVES = [[L, A], [HJ, HT, R], [J, A, L, R], [T, HL, P, R], [J, T, A, P, R, R]];
export const LINES = ["§7Something rattles, and it is not the wind.", "§7Those bones were not there this morning.", "§7They have brought friends. What is left of them.", "§7Two of them share a pair of legs.", "§7All of them now. Mind your ribs; they know what ribs are for."];
export const REWARD = [["minecraft:bone_block", 6], ["minecraft:carved_pumpkin", 1], ["minecraft:skeleton_skull", 1], ["minecraft:experience_bottle", 8]];

const raids = new Map();                                        // player id -> { player, dimId, spot, wave, owed, next, since, alive: Map(id -> entity), fools: Map, t0, onEnd }
const rnd = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
const tell = (p, m) => { try { p.sendMessage(m); } catch { /* just left */ } };
const standing = (e) => { try { return !!e?.isValid; } catch { return false; } };
function sweep(r) { for (const e of [...r.alive.values(), ...r.fools.values()]) if (standing(e)) try { e.remove(); } catch (err) { warnOnce("spooky-sweep", err); } r.alive.clear(); r.fools.clear(); }
function finish(r, words) { raids.delete(r.player.id); sweep(r); if (words) tell(r.player, words); try { r.onEnd?.(); } catch (e) { warnOnce("spooky-end", e); } }
export const raidOf = (id) => raids.get(id);

export const spookyEvent = {
  active: (p) => raids.has(p.id),
  start(player, onEnd, opts = {}) {
    if (raids.has(player.id)) return false;
    const spot = raidSpot(player);
    if (!spot) { if (opts.manual) { tell(player, "§cNo open ground nearby for a raid: try again on grass or dirt."); return true; } return false; }
    const tick = system.currentTick;
    raids.set(player.id, { player, dimId: player.dimension.id, spot, wave: 0, owed: [...WAVES[0]], next: tick + 80, since: tick, alive: new Map(), fools: new Map(), t0: tick, onEnd });
    tell(player, `§6§lSPOOKY SCARY.§r ${LINES[0]} §8(${spot.x} ${spot.y} ${spot.z})`); try { player.playSound("mob.wither.ambient", { volume: 0.5, pitch: 1.5 }); } catch { /* */ }
    return true;
  },
  tick(player, tick) {
    const r = raids.get(player.id);
    if (!r || tick < r.next) return;
    r.next = tick + 10; r.player = player;
    if (player.dimension.id !== r.dimId) return finish(r, "§7The rattling stays behind.");
    if (tick - r.t0 > LIMIT) return finish(r, "§7The bones lost interest.");
    for (const [id, e] of r.alive) if (!standing(e)) r.alive.delete(id);          // dead, or had enough and left: that counts
    if (!r.owed.length) {
      if (r.wave === WAVES.length - 1) { if (!r.alive.size) finish(r, "§aSpooky Scary is over. §7Sweep up."); return; }
      if (r.alive.size > 1 && tick - r.since < PAUSE) return;
      r.wave++; r.owed = [...WAVES[r.wave]]; r.since = tick; tell(player, `§6Spooky Scary§7: wave ${r.wave + 1} of ${WAVES.length}. ${LINES[r.wave]}`);
    }
    if (r.alive.size >= MOST) return;
    if (Math.hypot(player.location.x - r.spot.x, player.location.z - r.spot.z) > FAR) { const s = raidSpot(player); if (!s) { r.next = tick + 60; return; } r.spot = s; }
    const born = r.owed.shift(), a = Math.random() * 2 * Math.PI, d = 1 + Math.random() * 2; r.next = tick + rnd(12, 30);
    try {
      let at = { x: r.spot.x + 0.5 + Math.cos(a) * d, y: r.spot.y, z: r.spot.z + 0.5 + Math.sin(a) * d }; try { const g = player.dimension.getBlock({ x: Math.floor(at.x), y: at.y, z: Math.floor(at.z) }); if (g && !g.isAir) at = { x: r.spot.x + 0.5, y: r.spot.y, z: r.spot.z + 0.5 }; } catch { /* */ }
      const e = player.dimension.spawnEntity(SKELETON, at, { spawnEvent: `qol:${born}` }); e.addTag(SPOOKY_TAG); e.addTag(EVENT); (born === R ? r.fools : r.alive).set(e.id, e);
      if (!/heap|kind_4/.test(born)) e.triggerEvent(born === L ? "qol:crawl" : "qol:chase");          // they know where you are
    } catch (err) { warnOnce("spooky-wave", err); }
  },
};
function onDie(e) {
  const d = e.deadEntity; if (d?.typeId !== SKELETON) return;
  for (const r of raids.values()) {
    if (!r.alive.delete(d.id)) continue;
    if (r.owed.length || r.wave < WAVES.length - 1 || r.alive.size) return;
    for (const [id, n] of REWARD) try { d.dimension.spawnItem(new ItemStack(id, n), d.location); } catch (err) { warnOnce("spooky-pay", err); }
    return;
  }
}
/** The world was shut in the middle of it: they belong to no raid any more. */
function onLoad(e) {
  if (e.entity?.typeId !== SKELETON || !e.entity.hasTag(SPOOKY_TAG)) return;
  for (const r of raids.values()) if (r.alive.has(e.entity.id) || r.fools.has(e.entity.id)) return;
  system.run(() => { if (standing(e.entity)) try { e.entity.remove(); } catch { /* */ } });
}
export function initSpooky() {
  world.afterEvents.entityDie.subscribe((e) => { try { onDie(e); } catch (err) { warnOnce("spooky-die", err); } });
  world.afterEvents.entityLoad.subscribe((e) => { try { onLoad(e); } catch (err) { warnOnce("spooky-load", err); } });
}
export function spookyForget(id) { const r = raids.get(id); if (r) { raids.delete(id); sweep(r); } }
