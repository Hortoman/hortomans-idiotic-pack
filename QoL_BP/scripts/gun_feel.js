// WHAT A SHOT LOOKS AND SOUNDS LIKE (T52, 2026-12-31). No damage and no rules here: everything may fail and the gun still shoots.
// How the gun in the hand knows what happened: a script cannot speak to a held model, but it can start a named COOLDOWN on the player, and the model can read how much of it is left (`q.cooldown_time_remaining`).
// So cooldowns that belong to no item are our wires: qol_kick (a round left the barrel), qol_slam (an ability did), qol_heat (its length IS the heat, and it runs down by itself as the barrel cools), qol_rest (too hot),
// qol_able (the ability is not ready). A model that never hears anything falls back on the old rhythm of the button (make_lasers.py, `v.wired`). NOT TESTED IN GAME.
import { system, MolangVariableMap } from "@minecraft/server";
import { warnOnce } from "./util.js";
export const KICK = 10, SLAM = 16;
export const wire = (player, name, ticks) => { try { player.startItemCooldown("qol_" + name, Math.max(1, Math.round(ticks))); } catch (e) { warnOnce("gun-wire", e); } };
export const RGB = { red: [1, 0.22, 0.16], green: [0.3, 1, 0.38], blue: [0.3, 0.6, 1], cat: [1, 0.6, 0.2], brown: [0.36, 0.19, 0.08], steel: [0.85, 0.88, 0.95] };
/** one particle with numbers of ours; `who` is a dimension (all see it) or a player (only he does) */
export function spark(who, id, at, vars) {
  const m = new MolangVariableMap(); for (const [k, v] of Object.entries(vars)) m.setFloat("variable." + k, v);
  who.spawnParticle(id, at, m);
}
const tint = (c) => { const [r, g, b] = RGB[c] ?? RGB.red; return { r, g, b }; };
/** The straight line from a to b: ONE long particle laid along it, no trail and nothing that flies. Throws if the game will not (lasers.js then draws the old one). */
export function ribbon(dim, a, b, colour, wide = 0.05) {
  const d = { x: b.x - a.x, y: b.y - a.y, z: b.z - a.z }, n = Math.hypot(d.x, d.y, d.z); if (n < 0.3) return;
  spark(dim, "qol:gun_ray", { x: a.x + d.x / 2, y: a.y + d.y / 2, z: a.z + d.z / 2 }, { ...tint(colour), dx: d.x / n, dy: d.y / n, dz: d.z / n, half: n / 2, wide });
}
const safely = (what, f) => { try { f(); } catch (e) { warnOnce("gun-" + what, e); } };
/** where a round met a block: a burn that stays a while on the face it hit, and sparks */
export function scorch(dim, at, face, colour, big = 1) { safely("scorch", () => { const n = face ?? { x: 0, y: 1, z: 0 }; spark(dim, "qol:gun_scorch", { x: at.x + n.x * 0.02, y: at.y + n.y * 0.02, z: at.z + n.z * 0.02 }, { ...tint(colour), nx: n.x, ny: n.y, nz: n.z, big }); }); chip(dim, at, face, colour, big); }
/** what flies off a wall: bright bits away from the face, a flash in front of it, and a little dust, so that a miss is seen from far as well (his order, 2027-01-02) */
export function chip(dim, at, face, colour, big = 1) { safely("chip", () => { const n = face ?? { x: 0, y: 1, z: 0 }, p = { x: at.x + n.x * 0.08, y: at.y + n.y * 0.08, z: at.z + n.z * 0.08 }; spark(dim, "qol:gun_chip", p, { ...tint(colour), nx: n.x, ny: n.y, nz: n.z, n: Math.round(9 * Math.min(2, big)), big: Math.min(2, big) }); spark(dim, "qol:gun_pop", p, { ...tint(colour), big: 0.45 * big }); dim.spawnParticle("minecraft:basic_smoke_particle", p); }); }
/** where it met flesh */
export function splash(dim, at, colour, crit) { safely("splash", () => spark(dim, "qol:gun_sparks", at, { ...tint(colour), n: crit ? 14 : 7, fast: crit ? 6 : 4 })); }
export function burst(dim, at, colour, big = 1) { safely("burst", () => spark(dim, "qol:gun_pop", at, { ...tint(colour), big })); }
/** The cross that says "you hit": only he sees it, just in front of what he hit, as large as its distance, so it is always the same size on his screen and always under his crosshair. 0 hit, 1 head, 2 kill */
export function mark(player, eye, dir, dist, kind) { safely("mark", () => { const d = Math.max(0.6, dist - 0.35); spark(player, "qol:gun_mark", { x: eye.x + dir.x * d, y: eye.y + dir.y * d, z: eye.z + dir.z * d }, { size: d * (kind === 2 ? 0.05 : 0.036), kind }); }); }
const take = new Map();
/** a sound for all in the place, never twice exactly the same */
export function sound(dim, id, at, pitch = 1, volume = 1, loose = 0.06) { const p = pitch * (1 + (Math.random() - 0.5) * 2 * loose); try { dim.runCommand(`playsound ${id} @a[x=${at.x.toFixed(1)},y=${at.y.toFixed(1)},z=${at.z.toFixed(1)},r=48] ${at.x.toFixed(1)} ${at.y.toFixed(1)} ${at.z.toFixed(1)} ${volume} ${p.toFixed(3)}`); } catch {} }
/** a sound only for him; `gap` ticks apart at least, so a shotgun does not ring ten times */
export function ping(player, id, pitch = 1, volume = 1, gap = 1) { const k = player.id + id, now = system.currentTick; if (now - (take.get(k) ?? -99) < gap) return; take.set(k, now); try { player.playSound(id, { pitch, volume }); } catch {} }
export function shake(player, [how, secs]) { try { player.runCommand(`camerashake add @s ${how} ${secs} rotational`); } catch {} }
export function feelForget(id) { for (const k of take.keys()) if (k.startsWith(id)) take.delete(k); }
