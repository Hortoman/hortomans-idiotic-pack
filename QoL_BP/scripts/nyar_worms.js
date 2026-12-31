// THE WORMS of Nyarlathotep: what each does on the floor. Who pays and who is healed stands in nyar_blood.js; here they fall, creep, warn, leap (three times at most), get fat, and carry it home.
//   const B = brood(H)      H: { A the account, dim, prey() -> players, strike(player, hearts, worm), home(worm) -> { x, y, z, r } | null, calm(player) -> false while a heavy blow is about to land, fx: { sound(id, at, pitch, volume), dust(id, at) } }
//   B.drop(kind, at, high)  one comes out at `at`       B.tick() every tick       B.end() all wither, nobody pays       B.list the living ones
// One worm costs the game three calls a tick while it moves and none while it lies. NOT TESTED IN GAME.
import { warnOnce } from "./util.js";
import { ACTS, KINDS } from "./nyar_worms_data.js";
export const WORM = "qol:nyar_worm", REACH = { near: 3.2, leap: 5.6, nip: 4.8, long: 7.2 };
/** What is special about each: how far it leaps, how fast it creeps, what its bite does besides, what it leaves when it dies. */
export const KIND = {
  earthworm: { leap: 1, pace: 1, bite: 1 }, palelong: { leap: 1.3, pace: 0.95, bite: 1 }, vein: { leap: 1, pace: 1.35, bite: 0.8, rest: 0.6 }, arm: { leap: 0.9, pace: 0.9, bite: 1, does: ["slowness", 30, 3] },
  entrail: { leap: 0.9, pace: 0.8, bite: 1.2, pool: true }, rot: { leap: 0.9, pace: 0.8, bite: 1, does: ["slowness", 50, 0], stink: true }, turd: { leap: 1, pace: 0.9, bite: 0.8, does: ["nausea", 100, 0], blind: true },
};
const alive = (e) => { try { return !!e && e.isValid; } catch { return false; } }, set = (e, k, v) => { try { e.setProperty(k, v); } catch (x) { warnOnce("worm-prop", x); } }, turn = (a, b) => ((b - a + 540) % 360) - 180, flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export function brood(H) {
  const { A, dim } = H, list = new Set(), pools = [], fx = H.fx ?? { sound() {}, dust() {} }; let clock = 0;
  const act = (w, name) => { w.act = name; w.t = 0; w.bit = false; set(w.e, "qol:act", ACTS[name].i); };
  function drop(kind, at, high = false, from) {
    const m = A.send(kind, from); if (!m) return null; let e; try { e = dim.spawnEntity(WORM, at); } catch (x) { warnOnce("worm-spawn", x); A.worms.delete(m); return null; }
    const w = { m, e, K: KIND[m.kind], yaw: Math.random() * 360, wait: 0, side: Math.random() < 0.5 ? -1 : 1, up: high }; set(e, "qol:kind", KINDS.indexOf(m.kind)); act(w, "fall"); list.add(w); fx.sound("mob.slime.big", at, 0.7, 1); return w;
  }
  /** v blocks in this tick, straight ahead. Only when it moves is the game asked for anything. */
  function go(w, v) {
    try { if (w.shown === undefined || Math.abs(turn(w.shown, w.yaw)) > 1.5) { w.e.setRotation({ x: 0, y: w.yaw }); w.shown = w.yaw; } if (v > 0.001 || w.moving) { const r = w.yaw * Math.PI / 180, g = w.e.getVelocity(); w.e.clearVelocity(); w.e.applyImpulse({ x: -Math.sin(r) * v, y: Math.min(0, g.y), z: Math.cos(r) * v }); w.moving = v > 0.001; } } catch (x) { warnOnce("worm-go", x); }
  }
  const face = (w, p, max) => { const d = turn(w.yaw, Math.atan2(-(p.x - w.l.x), p.z - w.l.z) * 180 / Math.PI); w.yaw += Math.max(-max, Math.min(max, d)); return Math.abs(d); };
  const creep = (w, name, v) => { if (w.act !== name) act(w, name); const pace = Math.max(3, Math.min(20, Math.round(v / ACTS[name].pace * 10))); if (w.pace !== pace) { w.pace = pace; set(w.e, "qol:pace", pace); } go(w, v / 20); };
  const near = (w) => { let b, d = 1e9; for (const p of H.prey()) { const q = flat(p.location, w.l) - ((w.m.kind !== "turd" && p.id === H.smells?.()) ? 4 : 0); if (q < d) { d = q; b = p; } } return b; };
  /** They come from all sides, not in a row: each keeps to its own side of you, and only two may be about to leap at the same player. */
  const mayLeap = (w, p) => H.calm(p) && [...list].filter((q) => q !== w && q.at === p.id && ["spring", "nip", "late"].includes(q.act) && q.t < 34).length < 2;
  function leap(w, p) {
    const again = w.m.leaps > 0; act(w, again ? "nip" : A.ph > 1 && Math.random() < 0.3 ? "late" : "spring"); w.at = p.id; fx.sound("mob.silverfish.hit", w.l, 0.5, 0.8);          // the second and third come sooner, but the warning is as long
  }
  function leaping(w, p) {
    const a = ACTS[w.act], t = w.t, still = a.hit[0] - 5; if (p && t < still) face(w, p.location, 9);
    if (p && t === still) w.k = Math.max(0.35, Math.min(1.12 * w.K.leap, (flat(p.location, w.l) + 0.4) / (a.road.at(-1) + 0.9)));                                            // it aims at where you stand now, and overshoots a little: aside is safe, back is not
    const s = ((a.road[Math.min(t + 1, a.road.length - 1)] ?? 0) - (a.road[Math.min(t, a.road.length - 1)] ?? 0)) * (w.k ?? 1); go(w, s);
    if (!w.bit && t >= a.hit[0] && t <= a.hit[1] + 1) { const r = w.yaw * Math.PI / 180, dx = -Math.sin(r), dz = Math.cos(r); for (const q of H.prey()) { const x = q.location.x - w.l.x, z = q.location.z - w.l.z, on = x * dx + z * dz, off = Math.abs(x * dz - z * dx); if (on > -0.6 && on < 1.1 + s && off < 0.62 && Math.abs(q.location.y - w.l.y) < 1.7) { w.bit = true; bite(w, q); break; } } }
    if (t === a.hit[1] + 2) { A.leapt(w.m, w.bit); if (w.bit) { set(w.e, "qol:fat", w.m.fat); w.e.addEffect?.("absorption", 1, { showParticles: false }); } }
    if (t >= (w.bit ? a.open[0] + 8 : a.open[1])) { act(w, "crawl"); w.wait = Math.round((w.K.rest ?? 1) * (6 + Math.random() * 14)); }                                      // missed: it lies there emptied. That is your turn
  }
  function bite(w, p) { H.strike(p, w.K.bite, w); fx.sound("mob.phantom.bite", w.l, 0.6 + 0.1 * w.m.fat, 1.4); fx.dust("qol:gore", { ...p.location, y: p.location.y + 1 }); const d = w.K.does; try { if (d) p.addEffect(d[0], d[1], { amplifier: d[2], showParticles: false }); if (w.K.blind) { p.addEffect("blindness", 26, { amplifier: 0, showParticles: false }); H.smell?.(p); } } catch (x) { warnOnce("worm-bite", x); } }
  function gone(w, paid) {
    list.delete(w); if (!paid) A.killed(w.m); const l = w.l; if (!l) return; if (paid) return; fx.sound("mob.slime.squish", l, 0.6, 1.2); fx.dust("qol:gore", { x: l.x, y: l.y + 0.4, z: l.z });
    if (w.K.pool || w.K.stink) pools.push({ ...l, until: clock + 120, stink: !!w.K.stink });
  }
  function one(w) {
    if (!alive(w.e)) return gone(w); w.l = { ...w.e.location }; if (w.fly) return; const a = ACTS[w.act];          // thrown: whoever threw it carries it through the air (humbaba.js)
    if (w.act === "fall") { go(w, 0); if (++w.t >= a.n) { act(w, "crawl"); w.wait = 4 + Math.random() * 8; } return; }
    if (w.act === "wither") { go(w, 0); if (++w.t >= a.n) { list.delete(w); A.worms.delete(w.m); try { w.e.remove(); } catch {} } return; }
    if (w.act === "enter") { go(w, 0); if (++w.t === 18) { w.m.at = w.l; A.arrived(w.m); } if (w.t >= a.n) { list.delete(w); try { w.e.remove(); } catch {} } return; }
    if (a.hit) { leaping(w, H.prey().find((q) => q.id === w.at)); w.t++; return; }
    if (w.m.home) {                                                                                 // full, or tired of missing
      if (w.gulp === undefined) { w.gulp = w.m.fat && !w.m.help ? 30 : 0; if (w.act !== "home") act(w, w.m.fat ? "home" : "crawl"); } if (w.gulp > 0) { w.gulp--; if (w.gulp % 10 === 0) fx.sound("mob.warden.heartbeat", w.l, 1.6, 0.8); return go(w, 0); }          // full: it lies there and swallows. That is the moment to kill it
      const h = H.home(w.m); if (!h) return go(w, 0); const d = flat(h, w.l); if (d < h.r + 0.9) { if (face(w, h, 14) < 30) act(w, "enter"); else go(w, 0); return; }
      face(w, h, 5); creep(w, w.m.fat ? "home" : "crawl", A.pace(w.m)); if (w.m.fat && clock % 14 === w.side + 1) fx.dust("minecraft:redstone_ore_dust_particle", { x: w.l.x, y: w.l.y + 0.1, z: w.l.z }); return;
    }
    if (w.act === "home") act(w, "crawl"); w.gulp = undefined; const p = near(w); if (!p) return creep(w, "crawl", 0.3); const d = flat(p.location, w.l), far = REACH[w.m.leaps ? "nip" : "leap"] * w.K.leap; if (w.wait > 0) w.wait--;
    if (d < far && d > 1 && w.wait <= 0 && Math.abs(p.location.y - w.l.y) < 2.2 && mayLeap(w, p)) { if (face(w, p.location, 11) < 24) return leap(w, p); return go(w, 0); }          // made up its mind: it turns to you and does nothing else
    const to = { x: p.location.x - w.l.x, z: p.location.z - w.l.z }, n = d || 1, s = d < REACH.near ? -0.5 : 1, side = d < far + 2 ? w.side * (w.wait > 0 ? 1.1 : 0.45) : w.side * 0.2;          // near you it circles until its turn comes, and does not lie down under your sword
    face(w, { x: w.l.x + to.x / n * s - to.z / n * side, z: w.l.z + to.z / n * s + to.x / n * side }, 8); creep(w, "crawl", A.pace(w.m) * w.K.pace * (d > 9 ? 1.5 : 1));
  }
  function tick() {
    clock++; for (const w of [...list]) try { one(w); } catch (x) { warnOnce("worm-tick", x); }
    for (let i = pools.length - 1; i >= 0; i--) { const q = pools[i]; if (clock > q.until) { pools.splice(i, 1); continue; } if (clock % 10 === 0) { fx.dust(q.stink ? "minecraft:basic_smoke_particle" : "minecraft:redstone_ore_dust_particle", { x: q.x + Math.random() - 0.5, y: q.y + 0.15, z: q.z + Math.random() - 0.5 }); for (const p of H.prey()) if (flat(p.location, q) < 1.3 && Math.abs(p.location.y - q.y) < 1.2) try { p.addEffect(q.stink ? "slowness" : "poison", 30, { amplifier: q.stink ? 1 : 0, showParticles: false }); } catch {} } }
  }
  /** it was thrown and has arrived. p: into somebody, who is bitten at once */
  function land(w, p) { w.fly = undefined; w.l = { ...w.e.location }; if (p) { bite(w, p); A.leapt(w.m, true); set(w.e, "qol:fat", w.m.fat); } act(w, "crawl"); w.wait = p ? 10 : 6; }
  return { list, pools, drop, land, tick, end() { for (const w of list) if (w.act !== "wither") act(w, "wither"); pools.length = 0; }, clear() { for (const w of list) try { w.e.remove(); } catch {} list.clear(); } };
}
