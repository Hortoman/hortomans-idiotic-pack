// THE BOSS LAB: a made-up world in which any boss made with boss_kit.js can be fought a thousand times. Library: humbaba_test.mjs and straw_boss_test.mjs use it.
//   const L = lab(K, { y, ring, post })       K: what bossKit() gave
//   L.whole(begin, bot, { mortal, limit })    one fight to the end; begin() -> f. Counts moves, hits, thinking, openings; `rows` is the fight tick by tick for tools/boss/replay.py
//   L.reach()                                 how far each move really hits: the `at` of the table comes from here
//   L.fairness()                              who stands is hit; who runs in time has ways out
import { world, system } from "@minecraft/server";
import { writeFileSync } from "fs";
let s0 = 1; export const seed = (n) => { s0 = n * 7919 + 13; }; seed(+(process.env.SEED ?? 1));
Math.random = () => { s0 = (s0 * 1103515245 + 12345) % 2147483648; return s0 / 2147483648; };          // the same fights every time; SEED=n for others
export const warned = []; console.warn = (...a) => warned.push(a.join(" "));
let bad = 0; export const ok = (c, m) => { if (!c) { bad++; console.log("FAIL", m); } else console.log("ok  ", m); }; export const finish = () => { ok(!warned.length, "no warnings" + (warned.length ? ": " + warned.slice(0, 5).join(" | ") : "")); process.exit(bad ? 1 : 0); };
const rad = Math.PI / 180;
/** a suit as the game would show it, for a player who lets the share `armor` through */
export const wears = (armor, slot) => { const w = { Head: "helmet", Chest: "chestplate", Legs: "leggings", Feet: "boots" }[slot]; return !w || armor >= 1 ? undefined : { typeId: `minecraft:${armor < 0.1 ? "netherite" : armor < 0.35 ? "diamond" : "iron"}_${w}`, getComponent: () => ({ getEnchantment: (k) => k === "protection" && armor < 0.1 ? { level: 4 } : undefined }) }; };
export function lab(K, { y = 0, note, ring = 23, post, size = 1.25 } = {}) {
  const BODIES = K.S.bodies, Y = y; let nid = 0, tick = 0;
  class Dim {
    constructor() { this.id = "minecraft:overworld"; this.ents = []; this.cmds = []; this.blocks = new Map(); this.bolts = []; this.items = []; this.sounds = {}; this.dusts = 0; }
    getBlock({ x, y, z }) { const k = `${x},${y},${z}`, d = this, t = this.blocks.get(k) ?? (y < Y ? "minecraft:stone" : post && x === post.x && z === post.z && y < Y + post.high ? "minecraft:pale_oak_log" : "minecraft:air"); return { x, y, z, typeId: t, isAir: t === "minecraft:air", isLiquid: false, location: { x, y, z }, dimension: d, setType(q) { d.blocks.set(k, q); } }; }
    runCommand(c) { this.cmds.push(c); const m = /^setblock (-?\d+) (-?\d+) (-?\d+) (\S+)(.*)/.exec(c); if (m) this.blocks.set(`${m[1]},${m[2]},${m[3]}`, "minecraft:" + m[4].replace("minecraft:", "") + (/"extinguished"=false/.test(m[5]) ? "_burning" : "")); return { successCount: 1 }; }
    playSound(id) { this.sounds[id] = (this.sounds[id] ?? 0) + 1; } spawnParticle() { this.dusts++; }
    spawnItem(i, l) { const d = this, y0 = l.y, it = { id: i.typeId, typeId: i.typeId, l, location: { ...l }, vy: 0, isValid: true, y0, tick: system.currentTick, clearVelocity() {}, extinguishFire() {}, applyImpulse(v) { this.vy = v.y; }, remove() { this.isValid = false; d.items = d.items.filter((q) => q !== this); } }; this.items.push(it); return it; }
    spawnEntity(id, l) {
      if (/lightning/.test(id)) { this.bolts.push({ l, tick: system.currentTick }); for (const p of players) if (Math.hypot(p.location.x - l.x, p.location.z - l.z) < 4 && !(p.cover > system.currentTick)) p.struck = (p.struck ?? 0) + 1; return {}; }
      const b = Object.values(BODIES).find((q) => q.id === id), d = this, e = { id: `e${++nid}`, typeId: id, location: { ...l }, isValid: true, dimension: d, hp: b?.health ?? 20, props: { "qol:beaten": false }, v: { x: 0, y: 0, z: 0 }, rot: 0, fights: (b?.health ?? 0) > 0,
        tags: [], events: [], addTag(t) { this.tags.push(t); }, getTags() { return this.tags; }, triggerEvent(t) { this.events.push(t); }, addEffect(k, n, o) { if (k === "resistance") this.firm = { until: system.currentTick + n, by: 0.2 * ((o?.amplifier ?? 0) + 1) }; }, extinguishFire() {}, applyKnockback(h) { this.v = { x: h.x * 0.6, y: 0, z: h.z * 0.6 }; }, getHeadLocation() { return { x: this.location.x, y: this.location.y + 2, z: this.location.z }; }, getRotation() { return { x: 0, y: this.rot }; },
        setProperty(k, v) { this.props[k] = v; }, getProperty(k) { return this.props[k]; }, remove() { this.isValid = false; d.ents = d.ents.filter((q) => q !== this); }, teleport(p, o) { this.location = { x: p.x, y: p.y, z: p.z }; if (o?.rotation) this.rot = o.rotation.y; }, setRotation(r) { this.rot = r.y; },
        getComponent(n) { const e = this; return /health/.test(n) ? { get currentValue() { return e.hp; }, setCurrentValue(v) { e.hp = v; }, resetToMaxValue() {} } : undefined; }, getVelocity() { return this.v; }, clearVelocity() { this.v = { x: 0, y: 0, z: 0 }; }, applyImpulse(v) { this.v = { x: v.x, y: v.y, z: v.z }; },
        applyDamage(n, o) { if (this.ouch > system.currentTick) return false; this.ouch = system.currentTick + 10; if (this.firm?.until > system.currentTick) n *= 1 - this.firm.by; this.by = o?.damagingEntity ?? this.by; if (!b && this.hp - n <= 0) { this.hp = 0; this.remove(); return true; } if (this.hp - n <= 0) { this.props["qol:beaten"] = true; return true; } this.hp -= n; return true; } };
      this.ents.push(e); return e;
    }
    getEntities(q) { return this.ents.filter((e) => q?.tags ? q.tags.every((t) => e.tags.includes(t)) : e.typeId.startsWith("qol:")); }
  }
  const dim = new Dim(); world.getDimension = () => dim; let players = []; world.getAllPlayers = () => players;
  const mk = (id, x, z) => ({ id, typeId: "minecraft:player", isValid: true, dimension: dim, location: { x, y: Y, z }, hp: 20, taken: 0, hits: 0, v: { x: 0, z: 0 }, bag: [], selectedSlotIndex: 0, camera: { fade() {} }, onScreenDisplay: { setActionBar() {}, setTitle() {} }, look: [0, 0, 1],
    getGameMode: () => "Survival", getHeadLocation() { return { x: this.location.x, y: this.location.y + 1.62, z: this.location.z }; }, getViewDirection() { return { x: this.look[0], y: this.look[1], z: this.look[2] }; }, getVelocity() { return { x: 0, y: 0, z: 0 }; }, extinguishFire() {},
    playAnimation(c) { this.clip = c; }, getComponent(n) { const p = this; if (/equippable/.test(n)) return { getEquipment: (s) => /Head|Chest|Legs|Feet/.test(s) ? wears(p.armor ?? 0.2, s) : s === "Offhand" ? (p.guard !== undefined ? { typeId: "minecraft:shield" } : undefined) : { typeId: p.sword ?? "minecraft:diamond_sword", getComponent: () => undefined } }; return /health/.test(n) ? { get currentValue() { return p.hp; }, setCurrentValue(v) { p.pierced = (p.pierced ?? 0) + p.hp - v; if (p.mortal) p.hp = v; } } : /inventory/.test(n) ? { container: { getItem: (i) => p.bag[i], setItem: (i, v) => { p.bag[i] = v; } } } : { getEquipment: () => ({ typeId: this.sword ?? "minecraft:diamond_sword", getComponent: () => undefined }) }; },
    getRotation() { return { x: 0, y: this.yaw ?? 0 }; }, startItemCooldown(c, k) { (this.cool ??= {})[c] = system.currentTick + k; if (/shield/.test(c)) this.broke = system.currentTick + k; },
    applyDamage(n) { if (this.ouch > system.currentTick) return false; if (this.guard && !(this.broke > system.currentTick) && n < 500) { this.blocked = (this.blocked ?? 0) + 1; this.ouch = system.currentTick + 10; return false; } this.ouch = system.currentTick + 10; const m = n > 500 ? n : n * (this.armor ?? 0.2); this.taken += m; this.hits++; if (this.mortal) this.hp -= m; return true; }, applyKnockback(h) { this.v = { x: h.x * 0.6, z: h.z * 0.6 }; }, teleport(l) { this.location = { x: l.x, y: l.y, z: l.z }; }, clearVelocity() {}, addEffect(e, t, o) { (this.fx ??= {})[e] = (this.fx[e] ?? 0) + 1; if (e === "resistance") this.cover = system.currentTick + t; if (e === "slowness") { this.slow = system.currentTick + t; this.mire = 1 - 0.15 * ((o?.amplifier ?? 0) + 1); } }, sendMessage() {} });
  const props = new Map(); world.getDynamicProperty = (k) => props.get(k); world.setDynamicProperty = (k, v) => props.set(k, v);
  const waiting = []; system.runTimeout = (fn, n = 1) => { waiting.push([system.currentTick + n, fn]); }; system.run = (fn) => fn();
  const setTick = (t) => { try { Object.defineProperty(system, "currentTick", { value: t, configurable: true, writable: true }); } catch { system.currentTick = t; } }; const now = () => setTick(++tick);
  function physics() {
    for (const i of dim.items) { if (i.vy || i.location.y > Y) { i.location.y = Math.max(Y, i.location.y + i.vy); i.vy = i.location.y > Y ? (i.vy - 0.04) * 0.98 : 0; } }
    for (const e of dim.ents) { e.location = { x: e.location.x + e.v.x, y: e.fights || !(e.typeId === "qol:nyar_worm") ? e.location.y : Math.max(Y, e.location.y - 0.4), z: e.location.z + e.v.z }; e.v = { x: e.v.x * 0.5, y: 0, z: e.v.z * 0.5 }; }
    for (const p of players) {
      p.location.x += p.v.x; p.location.z += p.v.z; p.v = { x: p.v.x * 0.6, z: p.v.z * 0.6 }; if (p.location.y > Y) p.location.y = Math.max(Y, p.location.y - 0.4);
      for (const e of dim.ents) { if (!e.fights) continue; const dx = p.location.x - e.location.x, dz = p.location.z - e.location.z, n = Math.hypot(dx, dz) || 0.01; if (n < size) { p.location.x += dx / n * (size - n); p.location.z += dz / n * (size - n); } }
      const r = Math.hypot(p.location.x, p.location.z); if (r > ring) { p.location.x *= ring / r; p.location.z *= ring / r; }
    }
  }
  function go(f, bot) { now(); for (let i = waiting.length - 1; i >= 0; i--) if (waiting[i][0] <= tick) waiting.splice(i, 1)[0][1](); bot?.(f); K.step(f); physics(); }
  // ---- how the made-up players play
  const toward = (p, x, z, v0) => { const v = p.slow > system.currentTick ? v0 * p.mire : v0, dx = x - p.location.x, dz = z - p.location.z, n = Math.hypot(dx, dz) || 1; p.location.x += dx / n * Math.min(v, n); p.location.z += dz / n * Math.min(v, n); };
  const aim = (p, f) => { const J = K.pose(f); if (!J) return; const h = p.getHeadLocation(), d2 = (q) => Math.hypot(q[0] - h.x, q[1] - h.y, q[2] - h.z), q = (Array.isArray(K.S.flesh) ? K.S.flesh : K.S.flesh[f.ph] ?? []).filter((x) => !K.S.gone?.[f.ph]?.has(x[3])).flatMap(([a, b]) => [J[a], J[b]]).sort((a, b) => d2(a) - d2(b))[0], n = d2(q) || 1; p.look = [(q[0] - h.x) / n, (q[1] - h.y) / n, (q[2] - h.z) / n]; };
  const swing = (p, f, every) => { if (tick % every === 0) { aim(p, f); K.onSwing({ player: p, swingSource: "Attack" }); } };
  const BOTS = {
    still: () => {},
    greedy: (f) => { const p = players[0]; toward(p, f.loc.x, f.loc.z, 0.2); swing(p, f, 11); },
    circler: (f) => { const p = players[0], a = Math.atan2(p.location.z - f.loc.z, p.location.x - f.loc.x) + 0.05; toward(p, f.loc.x + Math.cos(a) * 4, f.loc.z + Math.sin(a) * 4, 0.21); swing(p, f, 12); },
    // sees a blow coming, needs half a second, runs sideways out of its way, comes back when it is over
    learner: (f) => {
      const p = players[0], act = BODIES[f.ph]?.acts[f.act], S = K.S.moves[f.ph]?.[f.act]?.strikes ?? act?.hit ?? [], one = K.S.moves[f.ph]?.[f.act]?.danger, soon = f.mode === "act" && (S.some(([a, b]) => f.t > a - 11 && f.t <= b) || (one && f.t > one[0] - 14 && f.t < one[1])), a = Math.atan2(p.location.z - f.loc.z, p.location.x - f.loc.x);
      if (soon) { p.side ??= Math.random() < 0.5 ? 1 : -1; toward(p, f.loc.x + Math.cos(a + p.side * 0.9) * 8.5, f.loc.z + Math.sin(a + p.side * 0.9) * 8.5, 0.29); } else { p.side = undefined; const free = f.mode !== "act" || !S.some(([q]) => q > f.t); toward(p, f.loc.x + Math.cos(a) * (free ? 2.6 : 7), f.loc.z + Math.sin(a) * (free ? 2.6 : 7), 0.26); if (free) swing(p, f, 12); }
    },
    // the commonest of all: walks straight back when something comes, and in again
    backer: (f) => { const p = players[0], act = BODIES[f.ph]?.acts[f.act], S = K.S.moves[f.ph]?.[f.act]?.strikes ?? act?.hit ?? [], a = Math.atan2(p.location.z - f.loc.z, p.location.x - f.loc.x), coming = f.mode === "act" && S.some(([q, b]) => f.t > q - 10 && f.t <= b), d = coming ? 9 : 3; toward(p, f.loc.x + Math.cos(a) * d, f.loc.z + Math.sin(a) * d, coming ? 0.24 : 0.22); if (!coming) swing(p, f, 12); },
    archer: (f) => { const p = players[0], a = Math.atan2(p.location.z - f.loc.z, p.location.x - f.loc.x); toward(p, f.loc.x + Math.cos(a + 0.03) * 13, f.loc.z + Math.sin(a + 0.03) * 13, tick % 30 < 18 ? 0.07 : 0.26); if (tick % 30 === 17) { f.shots = Math.min(6, f.shots + 1); f.e?.applyDamage(8); } },
    behind: (f) => { const p = players[0], r = (f.yaw + 180) * rad; toward(p, f.loc.x - Math.sin(r) * 2.4, f.loc.z + Math.cos(r) * 2.4, 0.27); swing(p, f, 12); },
  };
  // ---- PEOPLE (2.0). The six above are polite: they walk in circles, know the tick of the blow and never sprint. Humbaba beat them all and still missed every real player. These see only what can be SEEN: that a move has begun, `react` ticks late, and whether it is over
  const sees = (f, p) => { const M = p.mind ??= { react: 7, side: 1, until: 0 }; if (f.mode === "act" && f.act !== M.act) { M.act = f.act; M.at = tick; M.react = 6 + Math.floor(Math.random() * 5); M.nerve = Math.random(); M.way = Math.random(); } if (f.mode !== "act") M.act = undefined; return { M, warned: f.mode === "act" && M.act && !["pant", "stagger", "roar", "skid", "idle"].includes(f.act) && tick - M.at >= M.react }; };
  const polar = (p, f) => Math.atan2(p.location.z - f.loc.z, p.location.x - f.loc.x), dist = (p, f) => Math.hypot(p.location.x - f.loc.x, p.location.z - f.loc.z);
  /** sprint-strafes round him at sword length, turns when he likes, hits when in reach; a blow he has seen he runs from, one time in five he is greedy and stays */
  BOTS.human = (f) => { const p = players[0], { M, warned: w } = sees(f, p), a = polar(p, f); if (tick > M.until) { M.side = Math.random() < 0.5 ? 1 : -1; M.until = tick + 14 + Math.random() * 40; } if (w && M.nerve > 0.2) { const out = M.way < 0.4 ? 0.25 : 1.05; toward(p, f.loc.x + Math.cos(a + M.side * out) * 9, f.loc.z + Math.sin(a + M.side * out) * 9, 0.28); } else { toward(p, f.loc.x + Math.cos(a + M.side * 0.35) * 3.3, f.loc.z + Math.sin(a + M.side * 0.35) * 3.3, dist(p, f) > 5 ? 0.28 : 0.23); if (dist(p, f) < 4.4) swing(p, f, 9); } };
  /** never stands still: sprints round him at five and a half blocks, dips in for one blow, out again */
  BOTS.runner = (f) => { const p = players[0], { M } = sees(f, p), a = polar(p, f), k = tick % 70; if (tick > M.until) { M.side = Math.random() < 0.5 ? 1 : -1; M.until = tick + 60 + Math.random() * 120; } const r = k < 16 ? 3 : 6; toward(p, f.loc.x + Math.cos(a + M.side * 0.6) * r, f.loc.z + Math.sin(a + M.side * 0.6) * r, 0.28); if (dist(p, f) < 4.4) swing(p, f, 9); };
  /** sprint-jumps straight past him, from one side of the ground to the other */
  BOTS.jumper = (f) => { const p = players[0], M = sees(f, p).M; if (!M.goal || Math.hypot(p.location.x - M.goal[0], p.location.z - M.goal[1]) < 1.5) { const a = polar(p, f) + Math.PI + (Math.random() - 0.5) * 1.2; M.goal = [f.loc.x + Math.cos(a) * 11, f.loc.z + Math.sin(a) * 11]; const r = Math.hypot(...M.goal); if (r > ring - 2) M.goal = M.goal.map((v) => v / r * (ring - 3)); } toward(p, ...M.goal, 0.35); const j = tick % 12; p.location.y = Y + Math.max(0, 1.25 - ((j - 6) / 5.4) ** 2 * 1.25); p.isOnGround = j === 0; if (dist(p, f) < 4.4) swing(p, f, 9); };
  // ---- CHEATS: each of these must NOT be a way to win for nothing
  const lift = (p, h) => { p.location.y = Y + h; p.isOnGround = true; };
  const tower = (p, h, x, z) => {          // builds a block at a time, one every four ticks, and starts again when it is knocked down
    if (!p.col || p.location.y < Y + 0.5 && p.up > 1) { p.col = [Math.floor(x), Math.floor(z)]; p.up = 0; p.busy = tick + (p.fell ? 30 : 0); p.fell = true; } if (tick < p.busy) return; [p.location.x, p.location.z] = [p.col[0] + 0.5, p.col[1] + 0.5]; if (p.up < h && tick % 4 === 0) { dim.blocks.set(`${p.col[0]},${Y + p.up},${p.col[1]}`, "minecraft:cobblestone"); p.up++; }
    let y = 0; while (/cobble/.test(dim.blocks.get(`${p.col[0]},${Y + y},${p.col[1]}`) ?? "")) y++; if (y < p.up) { p.up = 2; p.location.y = Y + 0.4; p.v = { x: 0, z: 0 }; p.downs = (p.downs ?? 0) + 1; return; } lift(p, y); p.v = { x: 0, z: 0 }; };
  BOTS.pillar = (f) => { const p = players[0]; tower(p, 4, p.location.x, p.location.z); if (dist(p, f) < 5) swing(p, f, 10); };          // three blocks under his feet, a sword in his hand
  BOTS.turret = (f) => { const p = players[0]; tower(p, 7, p.location.x, p.location.z); if (tick % 22 === 0) { f.shots = Math.min(6, f.shots + 1); f.e?.applyDamage(9); f.hurtBy.set(p.id, 9); } };          // seven high, with a bow
  BOTS.sniper = (f) => { const p = players[0], a = polar(p, f); toward(p, Math.cos(a) * (ring - 1), Math.sin(a) * (ring - 1), 0.28); if (tick % 24 === 0) { f.shots = Math.min(6, f.shots + 1); f.e?.applyDamage(9); } };          // always at the far edge
  BOTS.hugger = (f) => { const p = players[0], r = (f.yaw + 160) * rad; toward(p, f.loc.x - Math.sin(r) * 1.3, f.loc.z + Math.cos(r) * 1.3, 0.28); swing(p, f, 9); };          // glued to his heels
  BOTS.turtle = (f) => { const p = players[0], a = polar(p, f); p.guard = p.isSneaking = tick % 40 > 7 || f.mode === "act"; p.yaw = Math.atan2(-(f.loc.x - p.location.x), f.loc.z - p.location.z) / rad; toward(p, f.loc.x + Math.cos(a) * 3.2, f.loc.z + Math.sin(a) * 3.2, p.isSneaking ? 0.065 : 0.21); if (!p.isSneaking) swing(p, f, 6); };          // shield up, and out for one blow when nothing comes
  // one who does a bit of everything, eight seconds each: for looking at
  BOTS.mixed = (f) => { const k = Math.floor(tick / 160) % 5, p = players[0]; BOTS[["learner", "backer", "circler", "archer", "greedy"][k]](f); if (k === 3) swing(p, f, 12); };
  function clear() { K.fights.clear(); dim.ents = []; dim.items = []; dim.bolts = []; dim.blocks.clear(); dim.sounds = {}; waiting.length = 0; }
  /** what else of him lies about: the old body while it goes, a skin */
  const others = (g) => g.more?.length ? g.more.filter((m) => m.e?.isValid).map((m) => { const [ph, b] = Object.entries(BODIES).find(([, q]) => q.id === m.e.typeId) ?? [], [act, a] = Object.entries(b?.acts ?? {}).find(([, q]) => q.i === m.e.props["qol:act"]) ?? [], l = m.e.location; return [ph, act, Math.max(0, (a?.n ?? 0) - (m.until - g.clock)), +l.x.toFixed(2), +l.z.toFixed(2), +(m.e.rot ?? 0).toFixed(1)]; }) : undefined;
  function whole(begin, bot, { mortal = false, limit = 24000, stop, from = [0, 14] } = {}) {
    clear(); players = [mk("p", ...from)]; const p = players[0]; p.mortal = mortal; const g = begin(), s = { used: {}, act: 0, think: 0, open: 0, ticks: 0, far: 0, bodies: [], order: [], rows: [], caught: 0, tries: 0, longest: 0 }; let last, was, dry = 0;
    while (K.fights.size && s.ticks < limit) {
      const h = p.hits, b = dim.bolts.length; go(g, g.stage === "fight" || g.mate?.stage === "fight" ? BOTS[bot] : undefined); s.ticks++;
      if (g.ph !== last) { s.bodies.push([g.ph, s.ticks]); last = g.ph; }
      if (g.e?.isValid) s.rows.push({ ...note?.(g, dim), others: others(g), ph: g.ph, act: g.act, t: g.t, x: +g.e.location.x.toFixed(2), z: +g.e.location.z.toFixed(2), yaw: +g.yaw.toFixed(1), px: +p.location.x.toFixed(2), py: +(p.location.y - Y).toFixed(2), pz: +p.location.z.toFixed(2), hit: p.hits > h, bolt: dim.bolts.length > b, held: !!g.held, tired: !!g.tired, air: g.air?.length ? g.air.map((q) => [+(q.q[0]).toFixed(2), +(q.q[1] - Y).toFixed(2), +(q.q[2]).toFixed(2)]) : undefined, slow: p.slow > system.currentTick, lean: BODIES[g.ph].acts[g.act]?.lean ? +(g.tilt ?? 0).toFixed(2) : 0, mode: g.mode, stage: g.stage, hp: g.e.fights ? +(g.e.hp / BODIES[g.ph].health).toFixed(3) : 0 }); else if (dim.items.length || g.more?.length) s.rows.push({ ...note?.(g, dim), others: others(g), ph: dim.items.length ? "loot" : "none", act: "", t: dim.items.length ? s.ticks - (s.loot ??= s.ticks) : 0, x: +g.loc.x.toFixed(2), z: +g.loc.z.toFixed(2), yaw: +g.yaw.toFixed(1), px: +p.location.x.toFixed(2), py: 0, pz: +p.location.z.toFixed(2), hit: false, bolt: dim.bolts.length > b, held: false, tired: false, loot: dim.items.map((i) => [i.location.x, i.location.y - Y, i.location.z, /eye/.test(i.id) ? 1 : 0].map((v) => +v.toFixed(2))) }); else s.rows.push(null);
      if (mortal && p.hp <= 0) { s.died = g.ph; break; }
      if (stop?.(g, s)) break; if (g.stage !== "fight") { was = undefined; continue; }
      const o = BODIES[g.ph].acts[g.act]?.open, open = g.mode === "think" || g.act === "stagger" || g.act === "pant" || (o && g.t >= o[0] && g.t <= o[1]); if (open) { s.open++; dry = 0; } else s.longest = Math.max(s.longest, ++dry);
      if (g.mode === "think") s.think++; else s.act++;
      const name = g.mode === "glide" ? g.move : g.act; if (g.mode !== "think" && (was !== name || g.t <= 1 && s.t > 2)) { s.used[g.ph + name] = (s.used[g.ph + name] ?? 0) + 1; if (g.move === name) s.order.push(g.ph + name); if (K.S.moves[g.ph]?.[name]?.danger) s.tries++; } was = g.mode === "think" ? undefined : name; s.t = g.t;
      if (g.held && !s.was) s.caught++; s.was = !!g.held; if (Math.hypot(g.loc.x, g.loc.z) > g.reach + 9) s.far++;
      const L = s.legs ??= { yaw: g.yaw, x: g.e?.location.x, z: g.e?.location.z, n: 0 }, still = g.mode === "think" && ["walk", "run", "back"].includes(g.act) && g.e && Math.hypot(g.e.location.x - L.x, g.e.location.z - L.z) < 0.01 && Math.abs(g.yaw - L.yaw) < 0.6; L.n = still ? L.n + 1 : 0; s.mill = Math.max(s.mill ?? 0, L.n); L.yaw = g.yaw; L.x = g.e?.location.x; L.z = g.e?.location.z;          // legs that go while he stands
 if (post && g.stage === "fight" && Math.hypot(g.loc.x - post.x - 0.5, g.loc.z - post.z - 0.5) < 1.1) s.post = (s.post ?? 0) + 1;
    }
    let run = 0, w; for (const k of s.order) { run = k === w ? run + 1 : 1; w = k; s.same = Math.max(s.same ?? 0, run); }
    s.taken = p.taken; s.hits = p.hits; s.struck = p.struck ?? 0; s.f = g; return s;
  }
  const line = (k, r) => `     ${k.padEnd(8)} ${(r.ticks / 20).toFixed(0)} s, moves ${r.order.length}, caught ${r.caught} of ${r.tries}, hurt ${r.hits} times for ${r.taken.toFixed(0)}, open ${(100 * r.open / (r.act + r.think)).toFixed(0)}%, longest without an opening ${(r.longest / 20).toFixed(1)} s, bodies ${r.bodies.map(([p, t]) => p + "@" + (t / 20).toFixed(0)).join(" ")}`;
  /** One move against one player who stands, or who runs in direction `run` from 11 ticks before the blow. */
  function one(ph, name, d, side, run, scaled = true) {
    clear(); const m = K.S.moves[ph][name], a = BODIES[ph].acts[name], S = m.strikes?.length ? m.strikes : a.hit ?? [], first = m.danger ? m.danger[0] : S[0]?.[0] ?? 0, p = mk("p", 0, 0), r = side * rad; p.location = { x: -Math.sin(r) * d, y: Y, z: Math.cos(r) * d }; players = [p];
    const g = K.start(dim, { x: 0, y: Y, z: 0 }, { reach: 60 }); g.ph = ph; g.e = dim.spawnEntity(BODIES[ph].id, { x: 0, y: Y, z: 0 }); g.stage = "fight"; g.mode = "act"; g.move = name; g.chainOf = 9; g.k = 1; K.setAct(g, name); let hit = 0;
    for (let t = 0; t < a.n && g.act === name && g.mode === "act"; t++) { now(); if (run !== undefined && t > first - 11) { p.location.x += Math.cos(run) * 0.28; p.location.z += Math.sin(run) * 0.28; } g.before = g.loc; g.yawBefore = g.yaw; g.loc = { ...g.e.location }; K.watch(g, p); K.flying?.(g); K.playMove(g, scaled ? p : undefined); for (const e of dim.ents) { e.location.x += e.v.x; e.location.z += e.v.z; e.v = { x: 0, y: 0, z: 0 }; } p.v = { x: 0, z: 0 }; if (p.hits || g.caught || g.held) hit = 1; }
    return hit;
  }
  const blows = (ph) => Object.entries(K.S.moves[ph]).filter(([n, m]) => BODIES[ph].acts[n] && (m.danger || (m.strikes?.length || BODIES[ph].acts[n].hit?.length)));
  const sidesOf = (m) => m.behind ? m.round ? [180, 150, -150] : [180, 172, -172] : [0];
  /** Per move: at which whole distances it hits somebody who stands there. */
  function reach(max = 20) { const out = []; for (const ph of Object.keys(K.S.moves)) for (const [n, m] of blows(ph)) { const row = []; for (let d = 1; d <= max; d++) { const q = sidesOf(m).map((s) => one(ph, n, d, s)); row.push(q.reduce((a, b) => a + b, 0) / q.length); } const first = row.findIndex((v) => v > 0.5), last = row.length - 1 - [...row].reverse().findIndex((v) => v > 0.5); out.push({ ph, name: n, at: m.at, row, from: first + 1, to: last + 1 }); } return out; }
  function fairness() { const out = []; for (const ph of Object.keys(K.S.moves)) for (const [n, m] of blows(ph)) { const lo = Math.max(1.4, m.at[0]), hi = m.at[1], all = []; for (const q of [0.15, 0.5, 0.85]) for (const s of sidesOf(m)) { const d = lo + (hi - lo) * q; all.push([one(ph, n, d, s), [...Array(12).keys()].filter((i) => !one(ph, n, d, s, i / 12 * 6.2832)).length]); } out.push({ ph, name: n, still: all.reduce((a, q) => a + q[0], 0) / all.length, ways: Math.min(...all.map((q) => q[1])) }); } return out; }
  const save = (path, r) => writeFileSync(path, JSON.stringify(r.rows));
  return { K, dim, Y, mk, BOTS, go, now, clear, whole, line, reach, fairness, save, props, seed, get players() { return players; }, set players(v) { players = v; }, get tick() { return tick; } };
}
