// FOR CLAUDE: the abandoned factory on Mars (T64; his order, 2027-01-01, 17:10). The build is made by ../mars_factory.py (one structure per chunk, placed by mars.js); this is what lives in it:
// - Two seals made by those who caught him: the chains, and the lid over the shaft. He hangs limp and nothing but the lever on the console wakes him (his word, 2027-01-01).
// - One lever, a real circuit: any redstone that lights the console's lamp counts. First pull: the two leaves of the lid draw shut over the pit, and the last of them cuts the main chain, which runs from his tail through the lid to the beam under the roof; the two at his sides cannot hold him alone (his word, 22:24). While he lives it does nothing. When the last phase has come, the next pull sends
//   the current lamp after lamp up the wall and the shaft, and the leaves draw apart: the way out for the Black Phoenix (phoenix.js). The lever comes to life when the bird, lying there, has begun to trust you and looks at it: arm(). People always have the ramp, beside the lid.
// State, one for the world, in the property "qol:factory": hanging (lid open), fight (shut), bird (shut: he is dead and it is out), final (shut, the lever lives), open. Not tested in game.
import { world, system } from "@minecraft/server";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";
import { MARS_ID, PAD, rebuildFactory } from "./mars.js";
import { PITMID, ARENA, LID, CHAINS, LEVER, LAMP, LINE } from "./mars_factory_data.js";
import { hangHere, hanging, wake, kit } from "./ares.js";
import { hatch, birds, drop, memory, forget } from "./phoenix.js";
const KEY = "qol:factory", BACK = -4.3;          // so far behind his middle the stump of his tail hangs, by which he hangs head down: its chain comes down through the centre of the shaft
const at = ([x, y, z]) => ({ x: PAD.x + x, y, z: PAD.z + z }), mid = { x: PAD.x + PITMID[0] + 0.5, y: PITMID[1], z: PAD.z + PITMID[2] + 0.5 };
export const MID = mid;
export const state = () => { try { return world.getDynamicProperty(KEY) ?? "hanging"; } catch { return "hanging"; } };
const turn = (s) => { try { world.setDynamicProperty(KEY, s); } catch (e) { warnOnce("factory-state", e); } };
const cmd = (d, c) => { try { d.runCommand(c); } catch (e) { warnOnce("factory-cmd", e); } }, fill = (d, a, b, t) => cmd(d, `fill ${a.x} ${a.y} ${a.z} ${b.x} ${b.y} ${b.z} ${t}`);
const sound = (d, id, l, pitch = 1, volume = 2) => { try { d.playSound(id, l, { pitch, volume }); } catch {} }, puff = (d, id, l) => { try { d.spawnParticle(id, l); } catch {} };
const near = (p, l, r) => p.dimension.id === MARS_ID && Math.hypot(p.location.x - l.x, p.location.z - l.z) < r;
const there = () => world.getAllPlayers().filter((p) => near(p, mid, 47) && p.location.y > 28 && p.location.y < LID.y + 6), tell = (t) => { for (const p of world.getAllPlayers()) if (near(p, mid, 60)) try { p.sendMessage(t); } catch {} };
const block = (d, c) => { try { return d.getBlock(at(c)); } catch { return undefined; } };
const fight = () => kit.fights.get("factory");
// ---- the chains: blocks down to where his own begin
const chains = (d, whole) => CHAINS.forEach(([x, z, from, to], i) => { const a = at([PITMID[0] + x, from, PITMID[2] + z]), b = { ...a, y: to }; if (whole) fill(d, a, b, 'iron_chain ["pillar_axis"="y"]'); else fill(d, a, { ...a, y: a.y + [5, 11, 7][i] }, "air"); });
// ---- the lid: two leaves that draw apart from the middle, a row at a time
export const rows = (r = LID.r) => { const out = []; for (let s = 0; s <= r; s++) { const w = Math.floor(Math.sqrt((r + 0.3) ** 2 - s * s)); out.push((s ? [-s, s] : [0]).map((x) => [[LID.x + x, LID.y, LID.z - w], [LID.x + x, LID.y, LID.z + w]])); } return out; };
const leaf = (d, r, t) => { for (const [a, b] of r) fill(d, at(a), at(b), t); }, grind = (d, pitch) => { const l = at([LID.x, LID.y, LID.z]); sound(d, "tile.piston.out", l, pitch, 5); sound(d, "mob.irongolem.repair", l, 0.5, 3); return l; };
const apart = (d) => rows().forEach((r) => leaf(d, r, "air"));
let work;          // what the lid is doing: { n, lit, open } drawing apart, { n, shut } drawing shut
function shutting(d) { if (work.n % 5) return; const all = rows(), i = all.length - 1 - work.shut++; leaf(d, all[i], i % 4 ? "qol:waxed_rusted_iron_plating" : "qol:waxed_rusted_riveted_iron"); const l = grind(d, 0.4); if (i) return; sound(d, "random.anvil_land", l, 0.4, 6); work = undefined; const f = fight(); if (f?.stage === "sleep") { sound(d, "random.anvil_break", { x: l.x, y: mid.y + 40, z: l.z }, 0.35, 6); for (let k = 0; k < 14; k++) puff(d, "minecraft:lava_particle", { x: l.x + Math.random() - 0.5, y: l.y - 0.4, z: l.z + Math.random() - 0.5 }); wake(f); tell("§7§oThe gate has closed through the main chain."); } }
function current(d) {
  if (!work) return; work.n++; if (work.shut !== undefined) { shutting(d); return; }
  if (work.lit < LINE.length) { if (work.n % 5) return; const [lamp, feed] = LINE[work.lit++]; try { block(d, feed)?.setType("minecraft:redstone_block"); } catch (e) { warnOnce("factory-line", e); } sound(d, "random.click", at(lamp), 0.6 + work.lit * 0.04); return; }
  if (work.n % 7) return; const all = rows(), r = all[work.open++]; if (r) { leaf(d, r, "air"); const l = grind(d, 0.5); for (let i = 0; i < 6; i++) puff(d, "minecraft:basic_smoke_particle", { x: l.x + (Math.random() - 0.5) * 14, y: l.y - 0.5, z: l.z + (Math.random() - 0.5) * 14 }); }
  if (work.open >= all.length) { work = undefined; turn("open"); tell("§7§oDaylight falls into the pit."); }
}
/** the last phase has begun: from now on the lever does something */
export function arm() { if (state() === "open") return; turn("final"); tell("§7§oSomewhere in the wall a relay has closed."); }
export function openPit(d) { if (work || state() !== "final") return false; work = { n: 0, lit: 0, open: 0 }; tell("§7§oThe line takes the current."); return true; }
/** the lamp over the console burns with the lever, also where the wall passes no current on */
const glow = (b, on) => { try { const lit = /^minecraft:(lit_)?redstone_lamp$/.exec(b.typeId); if (lit && !!lit[1] !== on) b.setType(on ? "minecraft:lit_redstone_lamp" : "minecraft:redstone_lamp"); } catch (e) { warnOnce("factory-lamp", e); } };
let was;          // how the current stood when last looked at; not known yet: the first look only looks
function lever(d) {
  const b = block(d, LAMP); if (!b) return; let on = false; try { on = (b.getRedstonePower() ?? 0) > 0 || block(d, LEVER)?.permutation?.getState?.("open_bit") === true; } catch {} glow(b, on); if (was === undefined) { was = on; return; } if (on === was) return; was = on;
  if (openPit(d)) return; if (state() === "open" || work) return;          // in the last phase any move of the lever counts: it was left pulled down at the first
  if (!on) return; const f = fight(); if (state() === "hanging" && f?.stage === "sleep") { work = { n: 0, shut: 0 }; tell("§7§oHigh above, the gate begins to close."); return; } sound(d, "random.anvil_land", at(LEVER), 0.5, 1); tell("§7§oThe lever moves. The seal holds.");
}
// ---- him
let looked = 0;          // looks without finding him: the mobs of a place load after its blocks
/** He who hangs there already is kept. Until 2.113.1 he was taken away and hung again each time the world was opened or somebody came back: he vanished, and the new one rose into place before his eyes (his film, 2027-01-02) */
function hang(d) {
  const base = { x: mid.x, y: mid.y, z: mid.z + BACK }, kept = hanging(d, base); if (!kept.him && ++looked < 2) return; looked = 0;
  for (const e of kept.rest) try { e.remove(); } catch {}
  chains(d, true); hangHere(d, base, { kept, yaw: 180, mid, ring: ARENA + 2.5, woke: () => { turn("fight"); chains(d, false); }, bird: nest(), over: () => turn("bird") });
}
/** what the bird must know of this place */
const nest = () => ({ mid, ring: ARENA + 2.5, lid: LID.y, lever: at(LEVER), isOpen: () => state() === "open" && !work, arm, gone: () => tell("§7§oThe chains hang empty.") });
/** somebody left while it lay there, or the world was closed: it still lies there */
function still(d) { if (birds.length || memory()) return; for (const e of d.getEntities({ location: mid, maxDistance: 100, families: ["qol_ares"] })) try { e.remove(); } catch {} hatch(d, { x: mid.x - 6, y: mid.y, z: mid.z + 4 }, 90, nest(), "lie"); }
/** as he was found: chains whole, lid open, line dark, lever up */
export function reset(d) { const f = fight(); if (f) kit.drop(f); for (const b of [...birds]) drop(b); forget(); work = undefined; was = undefined; for (const [, feed] of LINE) try { block(d, feed)?.setType("qol:waxed_rusted_riveted_iron"); } catch {} apart(d); const l = at(LEVER); cmd(d, `setblock ${l.x} ${l.y} ${l.z} lever ["lever_direction"="south","open_bit"=false]`); turn("hanging"); }
export function factoryTick(tick) {
  if (work) { const d = world.getDimension(MARS_ID); current(d); } if (tick % 5) return; const who = there(); if (!who.length) { if (tick % 20 === 0 && state() === "hanging" && !fight()) { const p = world.getAllPlayers().find((q) => near(q, mid, 60) && q.location.y > 28); if (p && /^qol:waxed/.test(block(p.dimension, [PITMID[0], PITMID[1] - 1, PITMID[2]])?.typeId ?? "")) hang(p.dimension); } return; }          // he hangs there before anybody can see him appear
  const d = who[0].dimension; lever(d); if (tick % 20) return;
  const s = state(), f = fight(); if (f) return; if (s === "fight") { reset(d); return; }          // everybody left or died: by the time somebody comes again he hangs there as before
  if (s === "bird" || s === "final" || s === "open") { still(d); return; }
  if (s === "hanging" && /^qol:waxed/.test(block(d, [PITMID[0], PITMID[1] - 1, PITMID[2]])?.typeId ?? "")) hang(d);
}
/** a factory laid by 2.110.0 is full of blocks the game did not know: once in each world it is laid again from its files */
const MADE = "qol:factory_made", TODAY = 2;
export function renew() { try { if ((world.getDynamicProperty(MADE) ?? 0) >= TODAY) return false; rebuildFactory(); world.setDynamicProperty(MADE, TODAY); return true; } catch (e) { warnOnce("factory-renew", e); return false; } }
export function initFactory() { system.runTimeout(renew, 60); let n = 0; system.runInterval(timed("factory", () => { try { factoryTick(n++); } catch (e) { warnOnce("factory", e); } }), 1); }
