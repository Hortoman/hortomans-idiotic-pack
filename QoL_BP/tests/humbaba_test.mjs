// Humbaba: the whole fight against made-up players, many times over. What it proves: every body, change and end is reached; nobody is hurt by what does not touch him; there are windows to strike. Not what it feels like.
import { world, system } from "@minecraft/server";
import * as H from "./scripts/humbaba.js";
import { BODIES } from "./scripts/humbaba_data.js";
import { ARENA_Y } from "./scripts/babel_rooms.js";
import { weights, draw, near } from "./scripts/boss_brain.js";
let seed = +(process.env.SEED ?? 1) * 7919 + 13; Math.random = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };          // the same fights every time; SEED=n for others
let bad = 0; const ok = (c, m) => { if (!c) { bad++; console.log("FAIL", m); } else console.log("ok  ", m); };
const LOUD = process.env.LOUD, warned = []; console.warn = (...a) => warned.push(a.join(" "));
let nid = 0; const Y = ARENA_Y + 1;
class Dim {
  constructor() { this.id = "minecraft:overworld"; this.ents = []; this.cmds = []; this.blocks = new Map(); this.bolts = []; this.items = []; }
  getBlock({ x, y, z }) { const k = `${x},${y},${z}`, d = this, t = this.blocks.get(k) ?? (y < Y ? "minecraft:stone" : x === 0 && z === 0 && y < Y + 9 ? "minecraft:pale_oak_log" : "minecraft:air"); return { x, y, z, typeId: t, isAir: t === "minecraft:air", isLiquid: false, location: { x, y, z }, dimension: d, setType(q) { d.blocks.set(k, q); } }; }
  runCommand(c) { this.cmds.push(c); return { successCount: 1 }; }
  playSound() {} spawnParticle() {}
  spawnItem(i, l) { this.items.push({ id: i.typeId, l, tick: system.currentTick }); return { clearVelocity() {}, applyImpulse() {} }; }
  spawnEntity(id, l) {
    if (/lightning/.test(id)) { this.bolts.push({ l, tick: system.currentTick }); return {}; }
    const b = Object.values(BODIES).find((q) => q.id === id), d = this, e = { id: `e${++nid}`, typeId: id, location: { ...l }, isValid: true, dimension: d, hp: b?.health ?? 20, props: { "qol:beaten": false }, v: { x: 0, y: 0, z: 0 }, rot: 0,
      setProperty(k, v) { this.props[k] = v; }, getProperty(k) { return this.props[k]; }, remove() { this.isValid = false; d.ents = d.ents.filter((q) => q !== this); }, teleport(p, o) { this.location = { x: p.x, y: p.y, z: p.z }; if (o?.rotation) this.rot = o.rotation.y; }, setRotation(r) { this.rot = r.y; },
      getComponent(n) { const e = this; return /health/.test(n) ? { get currentValue() { return e.hp; } } : undefined; }, getVelocity() { return this.v; }, clearVelocity() { this.v = { x: 0, y: 0, z: 0 }; }, applyImpulse(v) { this.v = { x: v.x, y: v.y, z: v.z }; },
      applyDamage(n, o) { if (this.ouch > system.currentTick) return false; this.ouch = system.currentTick + 10; if (this.hp - n <= 0) { this.props["qol:beaten"] = true; return true; } this.hp -= n; return true; } };
    this.ents.push(e); return e;
  }
  getEntities({ families }) { return this.ents.filter((e) => /humbaba/.test(e.typeId)); }
}
const dim = new Dim(); world.getDimension = () => dim;
const mk = (id, x, z) => ({ id, typeId: "minecraft:player", isValid: true, dimension: dim, location: { x, y: Y, z }, hp: 20, taken: 0, hits: 0, v: { x: 0, z: 0 }, bag: [], selectedSlotIndex: 0, camera: { fade() {} }, onScreenDisplay: { setActionBar() {}, setTitle() {} }, look: [0, 0, 1],
  getGameMode: () => "Survival", getHeadLocation() { return { x: this.location.x, y: this.location.y + 1.62, z: this.location.z }; }, getViewDirection() { return { x: this.look[0], y: this.look[1], z: this.look[2] }; }, getVelocity() { return { x: 0, y: 0, z: 0 }; },
  getComponent(n) { const p = this; return /health/.test(n) ? { get currentValue() { return p.hp; } } : /inventory/.test(n) ? { container: { getItem: (i) => p.bag[i], setItem: (i, v) => { p.bag[i] = v; } } } : { getEquipment: () => ({ typeId: "minecraft:diamond_sword", getComponent: () => undefined }) }; },
  applyDamage(n) { if (this.ouch > system.currentTick) return false; this.ouch = system.currentTick + 10; const m = n > 500 ? n : n * (this.armor ?? 0.32); this.taken += m; this.hits++; if (this.mortal) this.hp -= m; return true; }, applyKnockback(h, y) { this.v = { x: h.x * 0.6, z: h.z * 0.6 }; }, teleport(l) { this.location = { x: l.x, y: l.y, z: l.z }; }, clearVelocity() {}, addEffect() {}, sendMessage() {} });
let players = []; world.getAllPlayers = () => players; const props = new Map(); world.getDynamicProperty = (k) => props.get(k); world.setDynamicProperty = (k, v) => props.set(k, v);
const timeouts = []; system.runTimeout = (fn, n = 1) => { timeouts.push([system.currentTick + n, fn]); }; system.run = (fn) => fn();
let tick = 0; const setTick = (t) => { try { Object.defineProperty(system, "currentTick", { value: t, configurable: true, writable: true }); } catch { system.currentTick = t; } };
const R = 23;
function physics() { for (const e of dim.ents) { e.location = { x: e.location.x + e.v.x, y: e.location.y, z: e.location.z + e.v.z }; e.v = { x: e.v.x * 0.5, y: 0, z: e.v.z * 0.5 }; } for (const p of players) { p.location.x += p.v.x; p.location.z += p.v.z; p.v = { x: p.v.x * 0.6, z: p.v.z * 0.6 }; if (p.location.y > Y) p.location.y = Math.max(Y, p.location.y - 0.4); for (const e of dim.ents) { if (!/humbaba_[1-4]/.test(e.typeId)) continue; const dx = p.location.x - e.location.x, dz = p.location.z - e.location.z, n = Math.hypot(dx, dz) || 0.01; if (n < 1.25) { p.location.x += dx / n * (1.25 - n); p.location.z += dz / n * (1.25 - n); } } const r = Math.hypot(p.location.x, p.location.z); if (r > R) { p.location.x *= R / r; p.location.z *= R / r; } } }
function go(f, bot) { setTick(++tick); for (let i = timeouts.length - 1; i >= 0; i--) if (timeouts[i][0] <= tick) timeouts.splice(i, 1)[0][1](); bot?.(f); H.step(f); physics(); }
// ---- how the made-up players play
const toward = (p, x, z, v) => { const dx = x - p.location.x, dz = z - p.location.z, n = Math.hypot(dx, dz) || 1; p.location.x += dx / n * Math.min(v, n); p.location.z += dz / n * Math.min(v, n); };
const aim = (p, f) => { const J = H.pose(f); if (!J) return; const q = (f.ph === "3" ? [0, 3, 4, 7, 8, 16] : [0, 3, 4, 7, 11, 13, 16, 8, 12]).map((i) => J[i]).sort((a, b) => Math.hypot(a[0] - p.location.x, a[1] - p.location.y - 1.6, a[2] - p.location.z) - Math.hypot(b[0] - p.location.x, b[1] - p.location.y - 1.6, b[2] - p.location.z))[0], h = p.getHeadLocation(), d = [q[0] - h.x, q[1] - h.y, q[2] - h.z], n = Math.hypot(...d) || 1; p.look = d.map((v) => v / n); };
const BOTS = {
  still: () => {},
  greedy: (f) => { const p = players[0]; toward(p, f.loc.x, f.loc.z, 0.2); if (tick % 11 === 0) { aim(p, f); H.onSwing({ player: p, swingSource: "Attack" }); } },
  circler: (f) => { const p = players[0], a = Math.atan2(p.location.z - f.loc.z, p.location.x - f.loc.x) + 0.05; toward(p, f.loc.x + Math.cos(a) * 4, f.loc.z + Math.sin(a) * 4, 0.21); if (tick % 12 === 0) { aim(p, f); H.onSwing({ player: p, swingSource: "Attack" }); } },
  // sees a blow coming, needs a third of a second, runs sideways out of its way, comes back when it is over
  learner: (f) => { const p = players[0], act = BODIES[f.ph]?.acts[f.act], S = act?.hit ?? [], soon = f.mode === "act" && (S.some(([a, b]) => f.t > a - 11 && f.t <= b) || (f.act === "chain" && f.t > 26) || (f.act === "grab" && f.t > 28) || (f.act === "drop" && f.t > 34 && f.t < 56)), a = Math.atan2(p.location.z - f.loc.z, p.location.x - f.loc.x);
    if (soon) { p.side ??= Math.random() < 0.5 ? 1 : -1; toward(p, f.loc.x + Math.cos(a + p.side * 0.9) * 8.5, f.loc.z + Math.sin(a + p.side * 0.9) * 8.5, 0.29); } else { p.side = undefined; const free = f.mode !== "act" || !S.some(([q]) => q > f.t); toward(p, f.loc.x + Math.cos(a) * (free ? 2.6 : 7), f.loc.z + Math.sin(a) * (free ? 2.6 : 7), 0.26); if (free && tick % 12 === 0) { aim(p, f); H.onSwing({ player: p, swingSource: "Attack" }); } } },
  archer: (f) => { const p = players[0], a = Math.atan2(p.location.z - f.loc.z, p.location.x - f.loc.x); toward(p, f.loc.x + Math.cos(a + 0.03) * 13, f.loc.z + Math.sin(a + 0.03) * 13, tick % 30 < 18 ? 0.07 : 0.26); if (tick % 30 === 17) { f.shots = Math.min(6, f.shots + 1); f.e?.applyDamage(8); } },
  behind: (f) => { const p = players[0], r = (f.yaw + 180) * Math.PI / 180; toward(p, f.loc.x - Math.sin(r) * 2.4, f.loc.z + Math.cos(r) * 2.4, 0.27); if (tick % 12 === 0) { aim(p, f); H.onSwing({ player: p, swingSource: "Attack" }); } },
};
// ---- 1. the brain
{ const t = weights({ a: { at: [0, 5], w: 10 }, b: { at: [8, 12], w: 10 }, c: { at: [0, 5], w: 10, behind: true } }, { d: 3, behind: false }, {}, 0); ok(t.a === 10 && !t.b && !t.c, "distance and side decide what can be drawn"); const n = {}; for (let i = 0; i < 4000; i++) { const k = draw({ x: 3, y: 1 }); n[k] = (n[k] ?? 0) + 1; } ok(n.x / n.y > 2.5 && n.x / n.y < 3.6, "weights are shares"); ok(Math.abs(near([0, 0, 0], [2, 0, 0], [1, 1, -1], [1, 1, 1]).d - 1) < 1e-9, "distance of two limbs"); ok(weights({ a: { at: [0, 5], w: 10 } }, { d: 3 }, { ready: { a: 50 } }, 0).a < 1, "on cooldown: rare, not impossible"); }
// ---- 2. the summit, the offering, the opening
const site = { x: 0, z: 0, st: "done" }; props.set("qol:babelSites", JSON.stringify([site])); players = [mk("p", 0, 14)]; const P = players[0];
H.summitTick(); let f = H.fights.get("0,0"); ok(f?.stage === "hung" && f.e?.typeId === "qol:humbaba_0", "he hangs on his post when somebody comes near");
ok([...dim.blocks.entries()].filter(([, v]) => /log/.test(v)).length === 4 && dim.cmds.filter((c) => /stairs/.test(c)).length === 4, "the post grows to 13 with its own wood, foot of stone stairs");
const fires = [[5, 0], [-5, 0], [0, 5], [0, -5]], gifts = ["qol:dark_pact_b", "qol:kippa", "qol:mecca_block", "qol:communion_c"];
P.bag = [{ typeId: "x", amount: 1 }]; ok(H.offer(P, site, { x: 5, y: Y, z: 0 }, "minecraft:stick") === "no", "a stick is no offering");
gifts.forEach((g, i) => { P.bag[0] = { typeId: g, amount: 2 }; const r = H.offer(P, site, { x: fires[i][0], y: Y, z: fires[i][1] }, g); if (r !== "given" || P.bag[0].amount !== 1) ok(false, "gift " + g + " " + r); if (i === 0) ok(H.offer(P, site, { x: -5, y: Y, z: 0 }, "qol:dark_pact") === "again", "each gift once"); });
ok(dim.bolts.length === 4 && dim.cmds.filter((c) => /campfire/.test(c)).length === 4, "four gifts, four bolts, four fires"); const t0 = tick; dim.bolts = [];
for (let i = 0; i < 60; i++) go(f); ok(f.stage === "eye" && f.e.props["qol:act"] === 1 && f.song === null, "the eye opens, the music stops"); while (f.ph === "0" && tick < t0 + 400) go(f); ok(f.ph === "1" && dim.bolts.at(-1)?.tick === tick, "bolt and flesh in the same tick"); ok(f.song === H.SONG[1], "first song"); while (f.stage !== "fight" && tick < t0 + 800) { go(f); if (f.act === "break_free" && f.t >= BODIES[1].acts.break_free.n - 1) f.done = 1; if (f.stage === "change" && f.act === "idle") break; }
console.log("     ", f.stage, f.act, tick - t0, "ticks");
ok(f.stage === "fight", "he is off the post and fights");
// ---- 3. all of it, to the end, by each kind of player
const sum = {};
function whole(kind, mortal) {
  H.humbabaReset(); dim.ents = []; dim.items = []; dim.bolts = []; players = [mk("p", 0, 14)]; const p = players[0]; p.mortal = mortal; const g = H.start(dim, { x: 0, y: Y, z: 0 }, { id: "t" }); g.yaw = 0; H.hang(g); H.wake(g); const s = { used: {}, act: 0, think: 0, tired: 0, thrown: 0, hit: 0, ticks: 0, far: 0 }, changes = []; let last = "", was;
  while (H.fights.size && s.ticks < 24000) { go(g, g.stage === "fight" ? BOTS[kind] : undefined); s.ticks++; if (mortal && p.hp <= 0) { s.died = g.ph; break; } if (g.stage === "fight") { if (g.mode === "glide" && g.t === 1) (s.order ??= []).push("glide"); if (g.held && !s.was) s.caught = (s.caught ?? 0) + 1; s.was = !!g.held; if (g.act === "grab" && g.t === 1 || g.act === "chain" && g.t === 1) s.tries = (s.tries ?? 0) + 1; if (g.mode === "glide" && g.t === 1) s.used[g.ph + g.move] = (s.used[g.ph + g.move] ?? 0) + 1; if (g.mode === "act") s.act++; else s.think++; if (g.tired) s.tired++; const o = BODIES[g.ph].acts[g.act]?.open; if (o && g.t >= o[0] && g.t <= o[1]) s.open = (s.open ?? 0) + 1; }
    if (g.stage === "fight" && g.mode === "act" && was !== `${g.act}${g.t < 2}` && g.t < 2) { (s.order ??= []).push(g.act); s.used[g.ph + g.act] = (s.used[g.ph + g.act] ?? 0) + 1; } was = `${g.act}${g.t < 2}`; if (g.ph !== last) { changes.push([g.ph, s.ticks]); last = g.ph; } if (Math.hypot(g.loc.x, g.loc.z) > 26) s.far++; if (g.stage === "fight" && Math.hypot(g.loc.x - 0.5 * 0, g.loc.z) < 1.3) s.post = (s.post ?? 0) + 1; }
  s.changes = changes; { let run = 0, w = ""; for (const k of s.order ?? []) { run = k === w ? run + 1 : 1; w = k; s.same = Math.max(s.same ?? 0, run); } } s.taken = p.taken; s.hits = p.hits; return s;
}
for (const k of Object.keys(BOTS)) {
  const mort = k !== "still", r = whole(k === "still" ? "greedy" : k, false), n = Object.values(r.used).reduce((a, b) => a + b, 0); sum[k] = r; if (k === "still") continue;
  console.log(`     ${k.padEnd(8)} ${(r.ticks / 20).toFixed(0)} s, moves ${n}, caught ${r.caught ?? 0} of ${r.tries ?? 0}, hurt ${r.hits} times for ${r.taken.toFixed(0)}, thinking ${(100 * r.think / (r.act + r.think)).toFixed(0)}%, resting ${(100 * r.tired / (r.act + r.think)).toFixed(0)}%, bodies ${r.changes.map(([p, t]) => p + "@" + (t / 20).toFixed(0)).join(" ")}`);
  ok(r.changes.map((c) => c[0]).join() === "0,1,2,3,4,dying,erased,remains", `${k}: all bodies, in order`); ok(dim.items.map((i) => i.id).sort().join() === "qol:broken_hilt,qol:humbaba_eye", `${k}: hilt and eye lie there`); ok(dim.bolts.length === 5 && dim.items[0].tick - dim.bolts[4].tick >= 12 && dim.items[0].tick - dim.bolts[4].tick < 20, `${k}: five bolts, the last one breaks him into two things`); ok(!r.far, `${k}: he never leaves the summit`);
  ok((r.same ?? 0) <= 3, `${k}: never the same move more than three times running (${r.same})`);
  ok(!r.post, `${k}: he goes round his post (${r.post ?? 0})`);
  if (LOUD) console.log(r.used);
}
{ const used = new Set(); for (let i = 0; i < 6; i++) for (const k of ["circler", "learner", "archer", "behind"]) Object.keys(whole(k, false).used).forEach((q) => used.add(q)); const want = Object.entries(H.MOVES).flatMap(([p, m]) => Object.keys(m).map((k) => p + k)).filter((k) => !used.has(k)); ok(!want.length, "every move is used by somebody" + (want.length ? ": not " + want : "")); }
// ---- 4. blows hurt only what they touch
{ let wrong = 0, n = 0; for (const ph of ["1", "2", "3", "4"]) for (const [name, m] of Object.entries(BODIES[ph].acts)) for (const [i, s] of (m.hit ?? []).entries()) { if (name === "drop" || name === "burst") continue; H.humbabaReset(); dim.ents = []; players = []; const g = H.start(dim, { x: 0, y: Y, z: 0 }, {}); g.ph = ph; g.e = dim.spawnEntity(BODIES[ph].id, { x: 0, y: Y, z: 0 }); H.setAct(g, name); g.stage = "fight"; const spots = []; for (let x = -12; x <= 12; x++) for (let z = -12; z <= 12; z++) spots.push(mk(`${x}_${z}`, x, z)); players = spots; for (let t = s[0]; t <= s[1]; t++) { g.t = t; H.bite(g, s, i); } n++; const hit = spots.filter((p) => p.hits); if (!hit.length || hit.length > 200) { wrong++; console.log("     ", ph, name, i, hit.length); } } ok(!wrong, `each of ${n} blows touches somebody and nobody touches everybody`); }
// ---- 4b. fair: who stands is hit; who sees it coming and runs the right way is not
{ const lazy = [], cruel = [], table = []; for (const ph of ["1", "2", "3", "4"]) for (const [name, m] of Object.entries(H.MOVES[ph])) { const a = BODIES[ph].acts[name]; if (["skitter", "glide"].includes(name)) continue; const first = name === "chain" ? a.n - 2 : name === "drop" ? 44 : name === "grab" ? 43 : name === "whirl" ? 44 : a.hit[0][0], all = [];
  const go1 = (d, side, run) => { H.humbabaReset(); dim.ents = []; const p = mk("p", 0, 0), r = side * Math.PI / 180; p.location = { x: -Math.sin(r) * d, y: Y, z: Math.cos(r) * d }; players = [p]; const g = H.start(dim, { x: 0, y: Y, z: 0 }, { reach: 60 }); g.ph = ph; g.e = dim.spawnEntity(BODIES[ph].id, { x: 0, y: Y, z: 0 }); g.stage = "fight"; g.mode = "act"; g.move = name; g.chainOf = 9; g.k = 1; H.setAct(g, name); let hit = 0;
    for (let t = 0; t < a.n + (name === "chain" ? 1 : -1) && g.act === name; t++) { setTick(++tick); if (run !== undefined && t > first - 11) { p.location.x += Math.cos(run) * 0.28; p.location.z += Math.sin(run) * 0.28; } g.before = g.loc; g.yawBefore = g.yaw; g.loc = { ...g.e.location }; H.watch(g, p); H.playMove(g, p); for (const e of dim.ents) { e.location.x += e.v.x; e.location.z += e.v.z; e.v = { x: 0, y: 0, z: 0 }; } p.v = { x: 0, z: 0 }; if (p.hits) hit = 1; } if (g.caught || g.coming) hit = 1; return hit; };
  const lo = Math.max(1.4, m.at[0]), hi = m.at[1]; for (const q of [0.15, 0.5, 0.85]) { const d = lo + (hi - lo) * q, sides = name === "kick" ? [180, 172, -172] : m.behind ? [180, 150, -150] : [0]; for (const side of sides) { const still = go1(d, side), out = [...Array(12).keys()].filter((i) => !go1(d, side, i / 12 * 6.2832)).length; all.push([d, side, still, out]); } }
  const st = all.reduce((n, q) => n + q[2], 0) / all.length, ways = Math.min(...all.map((q) => q[3])); table.push(`${ph}${name} ${Math.round(st * 100)}%/${ways}`); if (st < 0.5) lazy.push(ph + name); if (ways < 2) cruel.push(`${ph}${name}`); }
  console.log("     hit when standing / ways out of 12:", table.join(", ")); ok(!lazy.length, "who stands still is hit" + (lazy.length ? ": not by " + lazy : "")); ok(!cruel.length, "there is always a way out" + (cruel.length ? ": not from " + cruel : "")); }
// ---- 5. dying, leaving
{ const r = []; for (let i = 0; i < 5; i++) r.push(whole("greedy", true)); console.log("     greedy with 20 hearts-halves and good armour dies in body", r.map((q) => q.died ?? "never").join(" ")); }
{ H.humbabaReset(); dim.ents = []; players = [mk("p", 0, 10)]; const g = H.start(dim, { x: 0, y: Y, z: 0 }, { id: "0,0" }); H.hang(g); H.wake(g); for (let i = 0; i < 2000 && g.stage !== "fight"; i++) go(g); players[0].hp = 0; for (let i = 0; i < 130; i++) go(g); ok(g.stage === "hung" && g.ph === "0" && H.towerState("0,0").o.length === 4, "you die: he hangs again, the gifts stay"); players[0].hp = 20; ok(H.offer(players[0], site, { x: 5, y: Y, z: 0 }, undefined) === "wake", "touch a fire and it starts again"); }
{ H.humbabaReset(); dim.ents = []; players = [mk("p", 0, 10)]; const g = H.fightHere(players[0], "3"); for (let i = 0; i < 400; i++) go(g, BOTS.greedy); ok(g.stage === "fight" && g.ph === "3", "Cheats: any body, anywhere"); ok(H.stopHere(players[0]) === 1 && !dim.ents.length, "and away again"); }
// ---- 6. he is carried when the game does not let itself be pushed
{ H.humbabaReset(); dim.ents = []; players = [mk("p", 0, 14)]; const g = H.fightHere(players[0], "1"); for (let i = 0; i < 700; i++) { setTick(++tick); H.step(g); g.e.v = { x: 0, y: 0, z: 0 }; } ok(g.carried, "impulses ignored: he is carried instead"); }
ok(!warned.length, "no warnings" + (warned.length ? ": " + warned.slice(0, 5).join(" | ") : ""));
process.exit(bad ? 1 : 0);
