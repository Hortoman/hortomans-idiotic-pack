// THE NEST ON PAVONIS MONS (T64; the owner, 2027-01-01, 20:04 and 23:19). Once the Black Phoenix has flown out of the factory it lives on the highest point of the rim of Pavonis, full grown, and broods. Body and moves: phoenix.js, whose table of stages is carried on here.
// It knows who saved it (world property "qol:phoenix": by). For him it gets up, backs carefully away from the egg and bows its head to the ground: he may take it. Everybody else it screams at and blows back, and never hurts.
// The egg gone, it rears where it stands, beats its wings and flies off; a few minutes later it is back. A new egg lies there EGG_DAYS days after the last was taken. What becomes of an egg: phoenix_egg.js.
// The nest is laid in blocks the first time somebody comes near after the bird is free. NOT TESTED IN GAME.
import { world, system, ItemStack } from "@minecraft/server";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";
import { BODIES } from "./ares_data.js";
import { MARS_ID, isBuilt } from "./mars.js";
import { X0, Z0 } from "./marsgeo.js";
import { birds, hatch, drop, memory, remember, STAGE, SAYS, go, looking, turn, people, tell, feathers, sound, act, onStruck } from "./phoenix.js";
import { EGG, EGG_ITEM, onNest } from "./phoenix_egg.js";
export const NEST = { x: X0 + 3345, y: 239, z: Z0 + 2047 }, EGG_DAYS = 8, AWAY = 2400;          // where one stands beside the egg; days to the next egg; ticks it stays away
const ACTS = BODIES[4].acts, MID = { x: NEST.x + 0.5, y: NEST.y, z: NEST.z + 0.5 }, R_IN = 6.6, R_OUT = 10, BACK_TO = 9.5, D2R = Math.PI / 180;
const hash = (x, y, z) => { let h = Math.imul(x * 374761393 ^ y * 1103515245 ^ z * 668265263, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
/** What it is woven of: black stems and basalt, bones, iron it has carried here from the factory. ax: which way a stick lies */
function stick(x, y, z, ax) { const k = ax === "x" ? [x + y * 2 + z >> 2, y, z] : [x, y, z + y * 2 + x >> 2], h = hash(...k), s = (id) => `${id}["pillar_axis"="${ax}"]`; return h < 0.46 ? s("crimson_stem") : h < 0.68 ? s("basalt") : h < 0.75 ? s("stripped_crimson_stem") : h < 0.81 ? s("bone_block") : h < 0.88 ? "qol:waxed_rusted_iron_girder" : h < 0.91 ? "qol:waxed_corroded_iron_plating" : h < 0.95 ? "coal_block" : s("polished_basalt"); }          // one stick is four blocks long
/** @returns [[x, y, z, block], ...], world places. top(x, z): the highest block of the mountain there */
export function nestBlocks(top) {
  const out = [], F = NEST.y - 1, lie = (x, z) => (Math.abs(x) > Math.abs(z) ? "z" : "x");          // the sticks lie round the bowl
  for (let x = -13; x <= 13; x++) for (let z = -13; z <= 13; z++) {
    const r = Math.hypot(x, z), a = Math.atan2(z, x), gate = Math.abs(a - Math.PI / 2) < 0.24, rim = R_OUT + 1.3 * Math.sin(a * 5 + 1) * 0.5 + (hash(x, 0, z) - 0.5) * 1.6; if (r > rim + 0.2 && !(r < rim + 2.6 && hash(x, 7, z) < 0.14)) continue; const X = NEST.x + x, Z = NEST.z + z, g = top(X, Z), ax = lie(x, z);
    if (r > rim + 0.2) { out.push([X, F + 1 + Math.floor(hash(x, 3, z) * 2), Z, stick(X, F, Z, ax === "x" ? "z" : "x")]); continue; }          // a few ends stick out
    for (let y = F; y > Math.min(g, F - 1) && y > F - 14; y--) if (r < rim - (F - y) * 0.34 || y <= g + 1) out.push([X, y, Z, stick(X, y, Z, (y & 1) ? ax : ax === "x" ? "z" : "x")]);
    const wall = r <= R_IN ? 0 : gate ? 0 : Math.min(3, Math.round((r - R_IN) * 1.1 + (hash(x, 5, z) - 0.35) * 1.6)); for (let k = 1; k <= Math.max(0, wall); k++) out.push([X, F + k, Z, stick(X, F + k, Z, ax)]);
    for (let y = F + Math.max(0, wall) + 1; y <= F + 9; y++) if (y <= g) out.push([X, y, Z, "air"]);          // the peak does not look into it
    if (!wall && r < R_IN) { if (r < 1.6) out.push([X, F, Z, "magma"]); else if (hash(x, 9, z) < 0.45) out.push([X, F + 1, Z, hash(x, 11, z) < 0.8 ? "black_carpet" : "gray_carpet"]); }          // warm under the egg, and down all round it
  }
  for (const [x, z] of [[9, 4], [-8, 6], [-9, -4], [4, -9], [8, -6]]) for (let k = 1, n = 3 + Math.floor(hash(x, 1, z) * 5); k <= n; k++) if (F - 2 - k > top(NEST.x + x, NEST.z + z)) out.push([NEST.x + x, F - 2 - k, NEST.z + z, 'iron_chain["pillar_axis"="y"]']);          // what is left of his
  return out;
}
const KEY = "qol:phoenix_nest"; let laying, bird, gone = -99999, empty = 0;
const near = (r) => world.getAllPlayers().filter((p) => p.dimension.id === MARS_ID && Math.hypot(p.location.x - MID.x, p.location.z - MID.z) < r);
function lay(d) {
  if (!laying) { for (let x = -14; x <= 14; x += 14) for (let z = -14; z <= 14; z += 14) { if (!isBuilt(NEST.x + x >> 4, NEST.z + z >> 4)) return; try { if (!d.getBlock({ x: NEST.x + x, y: NEST.y, z: NEST.z + z })) return; } catch { return; } } laying = nestBlocks((x, z) => { try { return d.getTopmostBlock({ x, z })?.location.y ?? NEST.y - 3; } catch { return NEST.y - 3; } }); }
  for (const [x, y, z, id] of laying.splice(0, 120)) try { d.runCommand(`setblock ${x} ${y} ${z} ${id}`); } catch (e) { warnOnce("phoenix-nest", e); } if (!laying.length) { laying = undefined; try { world.setDynamicProperty(KEY, 1); } catch {} }
}
const today = () => { try { return world.getDay(); } catch { return 0; } };
const hasEgg = (m) => m && (m.egg === undefined || today() >= m.egg);
/** the egg that lies in the nest, as long as it may be taken there */
function egg(d) { let all = []; try { all = d.getEntities({ type: EGG, location: MID, maxDistance: 2.5 }).filter((e) => e.getProperty("qol:nest") === true); } catch { return undefined; } const want = hasEgg(memory()); if (!want) { for (const e of all) e.remove(); return undefined; } if (all[0]) return all[0]; try { const e = d.spawnEntity(EGG, MID); e.setProperty("qol:nest", true); e.setRotation({ x: 0, y: 40 }); return e; } catch (e) { warnOnce("phoenix-nest-egg", e); } }
const saved = (p) => !!memory()?.by?.includes(p.id);
const from = (b, p) => Math.hypot(p.location.x - MID.x, p.location.z - MID.z);
const height = (b) => { const r = Math.hypot(b.loc.x - MID.x, b.loc.z - MID.z); return NEST.y + Math.max(0, Math.min(2, (r - R_IN - 0.5) * 0.8)); };          // where it stands when it stands on the rim
const level = (b) => { b.loc.y += (height(b) - b.loc.y) * 0.15; };
const someone = (b, r) => people(b, r).filter((p) => Math.abs(p.location.y - NEST.y) < 12).sort((p, q) => from(b, p) - from(b, q));
/** whoever is no friend of it, or has struck it, and comes too close */
const foe = (b, r) => someone(b, r).find((p) => from(b, p) < r && (!saved(p) || b.cross > b.n)), friend = (b, r) => (b.cross > b.n ? undefined : someone(b, r).find((p) => from(b, p) < r && saved(p)));
const BROOD = 1.5;          // so far behind the egg it stands with its breast over it
function arrive(b) { b.stage = "brood"; go(b, "brood", "brood"); }
Object.assign(STAGE, {
  brood(b) { const f = friend(b, 12), e = foe(b, 13), p = someone(b, 40)[0]; if (p) { const d = looking(b, p.location); if (Math.abs(d) > 60) { b.yaw += Math.sign(d) * 0.5; } } else looking(b, undefined); level(b); const a = b.yaw * D2R; b.loc.x += (MID.x + Math.sin(a) * BROOD - b.loc.x) * 0.1; b.loc.z += (MID.z - Math.cos(a) * BROOD - b.loc.z) * 0.1; if (e) return go(b, "up", "stands"); if (f && hasEgg(memory())) { tell(b, "§7§oIt knows you."); return go(b, "up", "stands"); } },
  up(b) { if (b.t >= ACTS.stands.n) go(b, foe(b, 15) ? "threat" : "face", foe(b, 15) ? "threat" : "hope"); },
  /** it turns to you first, the egg still under it */
  face(b) { const e = foe(b, 13); if (e) return go(b, "threat", "threat"); const p = friend(b, 24); if (!p) { if (b.since > 100) go(b, "down", "stands"); return; } const d = looking(b, p.location); turn(b, p.location, 1.6); if (Math.abs(d) < 14 && b.since > 24) go(b, "yield", "back"); if (b.since > 260) go(b, "down", "stands"); },
  /** and then away from it, backwards, step by step */
  yield(b) { const a = b.yaw * D2R, s = BACK_PACE; b.loc.x += Math.sin(a) * s; b.loc.z -= Math.cos(a) * s; level(b); const e = foe(b, 13); if (e) return go(b, "threat", "threat"); if (Math.hypot(b.loc.x - MID.x, b.loc.z - MID.z) > BACK_TO) { tell(b, "§7§oIt has stepped back from the egg."); b.offers = true; go(b, "offer", "bow"); } },
  offer(b) { const e = foe(b, 13), p = friend(b, 30); if (e) return go(b, "threat", "threat"); if (p) looking(b, p.location); if (b.taken) { b.taken = false; b.offers = false; return go(b, "watch", "hope"); } if (!p && b.since > 200 || b.since > 2400) { b.offers = false; go(b, "home", "stalk"); } },
  /** it sees the egg in your hands, and looks at you for a while */
  watch(b) { const p = someone(b, 30)[0]; if (p) { looking(b, p.location); turn(b, p.location, 1); } if (b.since === 40) tell(b, "§7§oIt looks at you for a long time."); if (b.since > 110) { b.o.wild = true; go(b, "rise", "rise"); } },
  /** back over the egg */
  home(b) { const a = b.yaw * D2R, x = MID.x + Math.sin(a) * BROOD - b.loc.x, z = MID.z - Math.cos(a) * BROOD - b.loc.z, n = Math.hypot(x, z); b.loc.x += x / Math.max(n, 0.01) * Math.min(n, 0.16); b.loc.z += z / Math.max(n, 0.01) * Math.min(n, 0.16); level(b); if (foe(b, 13)) return go(b, "threat", "threat"); if (n < 0.2) go(b, "down", "stands"); },
  down(b) { if (b.t >= 6) arrive(b); },
  threat(b) { const p = foe(b, 20); if (p) turn(b, p.location, 5); b.offers = false; if (b.t >= ACTS.threat.n) { if (foe(b, 15) && b.since < 400) { b.t = 0; return go(b, "guard", "hope"); } go(b, "home", "stalk"); } },
  guard(b) { const p = foe(b, 22); if (!p) return go(b, "home", "stalk"); turn(b, p.location, 3); looking(b, p.location); if (b.since > 50 && from(b, p) < 15) go(b, "threat", "threat"); },
  /** off: what the rearing and the first beats began (phoenix.js: rise, takeoff), and then away over the edge */
  off(b) { const a = b.yaw * D2R; b.fast = Math.min(1.5, (b.fast ?? 0.2) + 0.03); b.loc.x -= Math.sin(a) * b.fast; b.loc.z += Math.cos(a) * b.fast; b.loc.y += Math.max(0.12, 0.5 - b.since * 0.006); if (b.since > 110) { b.gone = true; drop(b); bird = undefined; gone = system.currentTick; } },
  /** and home again: a long glide round the peak, wings up, down */
  come(b) { const k = Math.min(1, b.since / 170), r = 90 * (1 - k) ** 1.15, w = b.from0 + k * 3.6, x = MID.x + Math.cos(w) * r, z = MID.z + Math.sin(w) * r, dx = x - b.loc.x, dz = z - b.loc.z; if (Math.hypot(dx, dz) > 0.05) b.yaw = Math.atan2(-dx, dz) / D2R; b.loc.x = x; b.loc.z = z; b.loc.y = NEST.y + 46 * (1 - k) ** 1.4; if (k > 0.78 && b.act !== "hover") act(b, "hover"); if (k >= 1) { b.loc.y = NEST.y; sound(b, "mob.ravager.step", 0.5); feathers(b, 24, 6); go(b, "landed", "hope"); } },
  landed(b) { if (b.since > 50) arrive(b); },
});
const BACK_PACE = 2 * 50 / 16 / ACTS.back.n;          // twice its drawn stride, for it is twice as big here
SAYS.gust = (b) => {
  sound(b, "mob.enderdragon.flap", 0.6, 4); const a = b.yaw * D2R; for (let i = 0; i < 18; i++) { const s = (Math.random() - 0.5) * 1.4, r = 4 + Math.random() * 8; try { b.dim.spawnParticle("minecraft:basic_smoke_particle", { x: b.loc.x - Math.sin(a + s) * r, y: b.loc.y + 0.3 + Math.random() * 2, z: b.loc.z + Math.cos(a + s) * r }); } catch {} }
  for (const p of people(b, 17)) { if (saved(p) && !(b.cross > b.n)) continue; const x = p.location.x - b.loc.x, z = p.location.z - b.loc.z, n = Math.hypot(x, z) || 1; try { p.applyKnockback({ x: x / n * 1.5, z: z / n * 1.5 }, 0.3); } catch {} }
};
/** somebody takes the egg out of the nest. @returns whether he may */
export function takes(p) {
  const d = p.dimension, m = memory(); if (!hasEgg(m)) return false; if (!saved(p) || bird?.cross > bird?.n) { try { p.onScreenDisplay.setActionBar("§7It is not yours to take."); } catch {} if (bird && /brood|landed|offer/.test(bird.stage)) go(bird, bird.stage === "brood" ? "up" : "threat", bird.stage === "brood" ? "stands" : "threat"); return false; }
  if (bird && !bird.offers) { try { p.onScreenDisplay.setActionBar("§7Wait. It is still over it."); } catch {} return false; }
  for (const e of d.getEntities({ type: EGG, location: MID, maxDistance: 2.5 })) if (e.getProperty("qol:nest") === true) e.remove(); remember({ ...m, egg: today() + EGG_DAYS }); try { const left = p.getComponent("minecraft:inventory").container.addItem(new ItemStack(EGG_ITEM, 1)); if (left) d.spawnItem(left, p.location); } catch (e) { warnOnce("phoenix-take", e); } if (bird) bird.taken = true; tell({ dim: d, loc: MID }, "§6§oThe egg is warm. It wants to stay so."); return true;
}
/** struck on its nest: it does not strike back, but for a minute nobody is a friend */
export function angered(b) { if (b !== bird) return; b.cross = b.n + 1200; b.offers = false; if (/brood|up|face|yield|offer|watch|home|landed|down|guard/.test(b.stage)) go(b, "threat", "threat"); }
/** for the cheat menu: as if he had saved it */
export function befriend(p) { const m = memory() ?? { free: today(), by: [] }; if (!m.by.includes(p.id)) m.by.push(p.id); delete m.egg; remember(m); gone = -99999; }
export function nestTick() {
  if (!memory()) { if (bird) { drop(bird); bird = undefined; } return; } const who = near(150); if (!who.length) { if (bird && ++empty > 10) { drop(bird); bird = undefined; } return; } empty = 0; const d = who[0].dimension;
  let done; try { done = world.getDynamicProperty(KEY); } catch {} if (!done || laying) { lay(d); return; } try { if (!d.getBlock(MID)) return; } catch { return; } egg(d);
  if (bird) return; if (system.currentTick - gone < AWAY) return; for (const e of d.getEntities({ type: BODIES[4].id, location: MID, maxDistance: 120 })) if (!birds.some((b) => b.e.id === e.id)) try { e.remove(); } catch {}          // one that an interrupted world has left behind
  const first = gone < 0, w = Math.random() * 6.28, at = first ? { x: MID.x, y: NEST.y, z: MID.z + BROOD } : { x: MID.x + Math.cos(w) * 90, y: NEST.y + 46, z: MID.z + Math.sin(w) * 90 }; bird = hatch(d, at, first ? 180 : 0, { wild: true, off: (b) => go(b, "off", "fly") }, first ? "brood" : "glide"); if (!bird) return; bird.given = true; bird.cross = 0; try { bird.e.triggerEvent("qol:grow"); } catch (e) { warnOnce("phoenix-grow", e); } if (!first) { bird.from0 = w; bird.stage = "come"; tell({ dim: d, loc: MID }, "§7§oA shadow goes over the mountain."); }
}
export const nestBird = () => bird, nestReset = () => { bird = undefined; gone = -99999; laying = undefined; empty = 0; };
export function initNest() { onNest(takes); onStruck(angered); system.runInterval(timed("phoenix-nest", () => { try { nestTick(); } catch (e) { warnOnce("phoenix-nest-tick", e); } }), 20); }
