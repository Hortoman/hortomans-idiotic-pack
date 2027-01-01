// THE ARENA: any boss against any boss, or a team of mobs and players. The bosses run on their own scripts from the pack (scripts/), the rest of the world is made up here.
// fight(setup, { seed, record }) -> { tick() -> frame | null when over, result }.   setup: { teams: [[unit...], [unit...]], limit }   unit: { kind, ph, only, way, gear }
import { world, system, waited } from "./mc.js";
import * as Hum from "./scripts/humbaba.js"; import * as Hyd from "./scripts/hydra.js"; import * as Nya from "./scripts/nyarlathotep.js"; import * as Are from "./scripts/ares.js";
import { BODIES_OF_LIMBS } from "./scripts/lasers.js";
import { ACTS as WORM_ACTS } from "./scripts/nyar_worms_data.js";
import { MOBS, WAYS, GEAR } from "./roster.js";
import { KNOWN } from "./known.js"; import * as Star from "./scripts/humbaba_summit.js"; import { rite, tower } from "./conductor.js"; import { SCORES } from "./scores.js";

const Y = 100, RING = 30, D = Math.PI / 180, two = (v) => Math.round(v * 100) / 100, flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const KIT = { humbaba: { m: Hum, K: Hum.kit, r: 1.25 }, hydra: { m: Hyd, K: Hyd.kit, r: 2.2 }, nyar: { m: Nya, K: Nya.kit, r: 1.5 }, ares: { m: Are, K: Are.kit, r: 2.4 } }, KITS = Object.entries(KIT);
const NAMES = {}; for (const [k, { K }] of KITS) for (const [ph, b] of Object.entries(K.S.bodies)) { const by = Object.fromEntries(Object.entries(b.acts).map(([n, a]) => [a.i, n])); if (NAMES[b.id]) Object.assign(NAMES[b.id].by, by); else NAMES[b.id] = { k, ph, b, by }; }          // two bodies can be one animal (Ares, mouth shut and open)
const wormAct = Object.fromEntries(Object.entries(WORM_ACTS).map(([n, a]) => [a.i, n]));
export const problems = []; { const w = console.warn; console.warn = (...a) => { const t = a.join(" "); if (!problems.includes(t)) problems.push(t); w?.apply(console, a); }; }
const seeded = (n) => { let a = (n * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

export function fight(setup, { seed = 1 } = {}) {
  Math.random = seeded(seed); const rnd = (a, b) => a + Math.random() * (b - a);
  for (const [, { K }] of KITS) K.fights.clear(); problems.length = 0;
  let nid = 0, t = 0, ev = [], dust = [], arrows = [], waiting = []; const ents = new Set(), dead = [], units = [], props = new Map(), blocks = new Map(), t0 = system.currentTick; const now = () => system.currentTick;
  const add = (what, ...a) => ev.push([what, ...a]);
  system.runTimeout = (fn, n = 1) => { waiting.push([now() + Math.max(1, n), fn]); }; system.run = (fn) => { waiting.push([now() + 1, fn]); };
  world.getDynamicProperty = (k) => props.get(k); world.setDynamicProperty = (k, v) => props.set(k, v);

  // ---- the world: flat ground, nothing to hide behind; the wall round the court is stone only when Ares is here, who runs into it
  const wall = setup.teams.flat().some((u) => u.kind === "ares");
  const dim = { id: "minecraft:overworld",
    getBlock({ x, y, z }) { const k = `${x},${y},${z}`, id = blocks.get(k) ?? (y < Y || wall && y < Y + 3 && Math.hypot(x, z) > RING + 1 ? "minecraft:stone" : "minecraft:air"); return { typeId: id, isAir: id === "minecraft:air", isLiquid: false, location: { x, y, z }, dimension: dim, setType(q) { blocks.set(k, q); } }; },
    runCommand: () => ({ successCount: 1 }), playSound(id, at, o = {}) { if (at && !setup.quiet) add("snd", id, two(at.x), two(at.y - Y), two(at.z), two(o.pitch ?? 1), o.volume ?? 1); }, spawnItem: (i, l) => ({ typeId: i.typeId, location: { ...l }, isValid: true, clearVelocity() {}, extinguishFire() {}, applyImpulse() {}, remove() { this.isValid = false; } }),
    spawnParticle(id, l) { if (l && dust.length < 48) dust.push([/flame|fire/.test(id) ? 1 : /soul/.test(id) ? 2 : /smoke|ring/.test(id) ? 3 : /heart/.test(id) ? 4 : /dark/.test(id) ? 5 : /muck/.test(id) ? 6 : 0, two(l.x), two(l.y - Y), two(l.z)]); },
    getEntities: (q) => [...ents].filter((e) => q?.tags ? q.tags.every((g) => e.tags.includes(g)) : e.typeId.startsWith("qol:")),
    spawnEntity(id, l) { if (/lightning/.test(id)) { add("bolt", two(l.x), two(l.y - Y), two(l.z)); return {}; } return body(id, l); } };
  world.getDimension = () => dim;
  /** any body: of a boss, a worm, a mob, a player */
  function body(id, l, more = {}) {
    const b = NAMES[id], worm = id === "qol:nyar_worm", e = { id: `e${++nid}`, n: nid, typeId: id, location: { ...l }, isValid: true, dimension: dim, hp: b?.b.health || (worm ? 14 : 20), props: { "qol:beaten": false }, v: { x: 0, y: 0, z: 0 }, rot: 0, tags: [], boss: b && b.b.health > 0 ? b : undefined, worm, made: t, low: 1.8, w: 0.6, dealt: 0, took: 0,
      addTag(q) { this.tags.push(q); }, getTags() { return this.tags; }, triggerEvent() {}, extinguishFire() {}, setOnFire(s) { this.burns = now() + s * 20; }, playAnimation() {}, sendMessage() {}, clearDynamicProperties() {},
      addEffect(k, n, o) { if (k === "slowness") { this.slow = now() + n; this.mire = 1 - 0.15 * ((o?.amplifier ?? 0) + 1); } if ((k === "wither" || k === "poison") && !this.boss) { this.sick = now() + n; } if (k === "resistance" && this.boss) this.hard = { until: now() + n, by: 0.2 * ((o?.amplifier ?? 0) + 1) }; if (k === "resistance" && (o?.amplifier ?? 0) > 3) this.cover = now() + n; },
      applyKnockback(h, up = 0) { if (this.firm || this.boss) return; const k = 1 - (this.kb ?? 0); this.v = { x: (h.x ?? 0) * 0.6 * k, y: 0, z: (h.z ?? 0) * 0.6 * k }; this.vy = Math.min(0.55, up * 0.9) * k; },
      getHeadLocation() { return { x: this.location.x, y: this.location.y + (this.boss ? 2 : this.eye ?? 1.6), z: this.location.z }; }, getViewDirection() { return { x: this.look?.[0] ?? 0, y: this.look?.[1] ?? 0, z: this.look?.[2] ?? 1 }; }, getRotation() { return { x: 0, y: this.rot }; }, getAABB() { return { center: this.location, extent: { x: this.w / 2, y: this.low / 2, z: this.w / 2 } }; },
      setProperty(k, v) { this.props[k] = v; }, getProperty(k) { return this.props[k]; }, remove() { this.isValid = false; ents.delete(this); }, teleport(p, o) { this.location = { x: p.x, y: p.y, z: p.z }; if (o?.rotation) this.rot = o.rotation.y; }, setRotation(r) { this.rot = r.y; }, tryTeleport(p, o) { this.teleport(p, o); return true; },
      getComponent(k) { const q = this; return /health/.test(k) ? { get currentValue() { return Math.max(0, q.hp); }, get effectiveMax() { return q.max ?? b?.b.health ?? 20; }, setCurrentValue(v) { if (q.lose) q.lose(q.hp - v); else q.hp = v; }, resetToMaxValue() { q.hp = q.max ?? q.hp; } } : undefined; },
      getVelocity() { return { ...this.v }; }, clearVelocity() { this.v = { x: 0, y: 0, z: 0 }; }, applyImpulse(v) { if (this.boss || this.worm) this.v = { x: v.x, y: v.y, z: v.z }; else { this.v.x += v.x; this.v.z += v.z; this.vy = (this.vy ?? 0) + v.y; } },
      applyDamage(n, o) { return harm(this, n, o); }, ...more };
    if (id === "minecraft:player" || MOBS[id.replace(/^\w+:/, "")]) e.max ??= e.hp; ents.add(e); return e;
  }
  const kitOf = (e) => e.boss && KIT[e.boss.k];
  /** What the game does when something is hurt: ten ticks in which nothing more gets through, and the bosses are told. */
  function harm(e, n, o = {}) {
    const by = o.damagingEntity; if (!e.isValid || e.hp <= 0 || e.cover > now()) return false;
    if (e.boss) { const { K } = kitOf(e); if (K.S.own) return false; if (e.ouch > now()) return false; e.ouch = now() + 10; if (e.hard?.until > now()) n *= 1 - e.hard.by; if (e.hp - n <= 0) e.props["qol:beaten"] = true; else e.hp -= n; credit(by, e, n); if (by) system.run(() => K.onHurt({ hurtEntity: e, damage: n, damageSource: { cause: o.cause ?? "entityAttack", damagingEntity: by } })); return true; }
    if (e.ouch > now()) return false; e.ouch = now() + 10;
    if (e.guard && !(e.broke > now()) && n < 500) { add("block", ...spot(e)); return false; } const m = n > 500 ? n : n * (e.armor ?? 1); credit(by, e, m); if (e.lose) e.lose(m); else e.hp -= m; if (by?.boss) e.hits = (e.hits ?? 0) + 1; if (m > 0.4) add("hit", ...spot(e), Math.min(40, Math.round(m)), e.unit?.team ?? 2); if (e.hp <= 0) die(e); return true;
  }
  const spot = (e) => [two(e.location.x), two(e.location.y - Y + e.low * 0.6), two(e.location.z)];
  function credit(by, e, n) { e.took += n; const u = by?.unit ?? unitOf(by); if (u) u.dealt += n; }
  function die(e) { if (!e.isValid) return; e.hp = 0; e.isValid = false; ents.delete(e); if (!e.worm) { e.gone = t; dead.push(e); if (e.unit) { e.unit.fell = t; add("falls", e.unit.n); } } }
  const whose = new Map();
  /** A boss that counts his own health says only who touched him: what he lost in this tick is shared out among those. */
  function share(f, lost) { const now_ = f.hurtBy, was = f.told_ ?? new Map(), L = []; let all = 0; for (const [id, n] of now_) { const d = n - (was.get(id) ?? 0); if (d > 0) { L.push([id, d]); all += d; } } f.told_ = new Map(now_); if (lost > 0) for (const [id, d] of L) { const u = whose.get(id); if (u) u.dealt += lost * d / all; } }
  const unitOf = (e) => { if (!e?.boss) return e?.unit; for (const u of units) if (u.boss && fightsOf(u).some((f) => f.e === e || f.e?.id === e.id)) return u; };

  // ---- the two sides
  const fightsOf = (u) => { const out = []; for (const [k, f] of KIT[u.boss].K.fights) if (String(f.id ?? k).startsWith(u.uid)) out.push(f); return out; };
  let wave = 1, calm = 0; const live = (e) => !!e && e.isValid && e.hp > 0, ripe = new Set(["fight", "lie", "sleep"]);
  const bodiesOf = (u) => u.beaten ? [] : u.pending ? [] : u.boss ? fightsOf(u).filter((f) => f.e?.isValid && ripe.has(f.stage) && !f.buried).map((f) => Object.assign(f.e, { f })) : live(u.e) ? [u.e] : [];
  let around = [[], []]; const enemies = (team) => around[1 - team];
  const wormsOf = (team) => units.filter((u) => u.team === team && u.boss === "nyar").flatMap((u) => { const P = fightsOf(u)[0]?.party; return P ? [...P.B.list].filter((w) => w.e.isValid && w.act !== "enter" && w.act !== "wither").map((w) => Object.assign(w.e, { wormy: w })) : []; });
  /** Humbaba's whole ritual, as on the summit: the four gifts by the clock, the star, the eye, the first bolt. From there on he fights */
  function ritual(u, base, o) {
    const r = u.team ? 211 : 11, f = u.star = Hum.standing(dim, base, { ...o, r, base, altars: true }); u.given = 0; Hum.hang(f); add("star", Star.points(r), [1, 2, 3, 4].map((i) => { const a = Star.altar(i, r); return [a.x, a.z]; }), [0, 1, 2, 3, 4].map((i) => Star.rays(i, r)));
    for (let i = 1; i < 5; i++) waiting.push([now() + 50 + (i - 1) * 150, () => { u.given = i; add("given", i); dim.playSound("respawn_anchor.charge", { x: Star.points(r)[i][0], y: Y, z: Star.points(r)[i][1] }, { pitch: 0.6 }); waiting.push([now() + 18, () => { add("lit", i, i === 4 ? 28 : 0); Hum.strike(f, i, i === 4); }]); }]); return f;
  }
  function enter(u, i, many) {
    const side = u.team ? 1 : -1, big = !!u.boss, x = (i - (many - 1) / 2) * (big ? 9 : many > 5 ? 2.6 : 4), z = side * (big ? 11 : 13 + (i % 2) * 1.5), from = { x, y: Y, z }, yaw = u.team ? 180 : 0, foes = () => enemies(u.team);
    if (u.boss) {
      const { m, K } = KIT[u.boss], base = { x: 0, y: Y, z: 0 }, o = { id: u.uid, reach: 27, foes, yaw }; let f;
      if (u.boss === "nyar") { f = m.begin(dim, base, { ...o, ph: +u.ph || 1 }); f.e.teleport(from); f.loc = { ...from }; f.yaw = yaw; }
      else if (u.boss === "hydra") { f = K.start(dim, base, o); f.yaw = yaw; f.loc = { ...from }; if (u.ph === "twins") m.tear(f, from); else m.stand(f, u.ph || "1", from); }
      else if (u.ph === "0") f = ritual(u, base, o);
      else { f = K.start(dim, base, o); f.yaw = yaw; f.loc = { ...from }; const up = K.S.bodies[u.ph || "1"].acts.roar ? "roar" : "stagger"; K.body(f, u.ph || "1", up, from); m.halfway?.(f); f.stage = "change"; f.q.push({ at: f.clock + K.S.bodies[u.ph || "1"].acts[up].n, fn: () => K.ready(f) }); }
      u.first = f.ph; return;
    }
    if (u.kind === "player") { const G = GEAR[u.gear] ?? GEAR.diamond, e = u.e = body("minecraft:player", from, { max: 20, eye: 1.62, armor: G.armor, gold: 0, apples: G.apples, bag: [], selectedSlotIndex: 0, camera: { fade() {} }, onScreenDisplay: { setActionBar() {}, setTitle() {} }, getGameMode: () => "survival", startItemCooldown(c, k) { if (/shield/.test(c)) this.broke = now() + k; },
        lose(n) { if (n > 0) { const g = Math.min(this.gold, n); this.gold -= g; n -= g; } this.hp -= n; if (this.hp <= 0) system.run(() => die(this)); } });
      const own = e.getComponent; e.getComponent = function (k) { if (/equippable/.test(k)) return { getEquipment: (s) => { const w = { Head: "helmet", Chest: "chestplate", Legs: "leggings", Feet: "boots" }[s]; if (w) return G.suit ? { typeId: `minecraft:${G.suit}_${w}`, getComponent: () => ({ getEnchantment: (q) => q === "protection" && G.protection ? { level: G.protection } : undefined }) } : undefined; return s === "Offhand" ? (G.shield ? { typeId: "minecraft:shield" } : undefined) : { typeId: G.sword, getComponent: () => ({ getEnchantment: (q) => q === "sharpness" && G.sharp ? { level: G.sharp } : undefined }) }; } }; if (/inventory/.test(k)) return { container: { size: 0, getItem() {}, setItem() {} } }; return own.call(this, k); }; e.G = G; e.way = WAYS[u.way] ?? WAYS.good;
    } else { const M = MOBS[u.kind], e = u.e = body((M.pack ? "qol:" : "minecraft:") + u.kind, from, { M, max: M.hp, w: M.w, low: M.h, eye: M.h * 0.85, firm: M.still, kb: M.kb ?? 0 }); e.hp = M.hp; if (M.fly) e.location.y = Y + M.fly; }
    u.e.unit = u; u.e.rot = yaw; whose.set(u.e.id, u);
  }
  setup.teams.forEach((list, team) => list.forEach((q, i) => { const u = { ...q, team, n: units.length, uid: `u${units.length}|`, dealt: 0, boss: KIT[q.kind] ? q.kind : undefined }; units.push(u); if (q.wave > 1) u.pending = true; else enter(u, i, list.filter((v) => !(v.wave > 1)).length); }));
  world.getAllPlayers = () => units.filter((u) => u.kind === "player" && live(u.e)).map((u) => u.e);

  // ---- hitting
  const J = new Map(), poseOf = (f) => { let q = J.get(f); if (!q || q.t !== t) J.set(f, q = { t, J: KIT[f.e.boss.k].K.pose(f) }); return q.J; };
  const soft = (f) => { const S = KIT[f.e.boss.k].K.S, all = Array.isArray(S.flesh) ? S.flesh : S.flesh[f.ph] ?? []; return all.filter((x) => !S.gone?.[f.ph]?.has(x[3])); };
  const seg = (p, a, b) => { const v = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [p[0] - a[0], p[1] - a[1], p[2] - a[2]], l = v[0] * v[0] + v[1] * v[1] + v[2] * v[2] || 1, u = Math.max(0, Math.min(1, (v[0] * w[0] + v[1] * w[1] + v[2] * w[2]) / l)); return Math.hypot(w[0] - v[0] * u, w[1] - v[1] * u, w[2] - v[2] * u); };
  /** how far e is from the skin of what it goes for */
  function gap(e, x) { const l = e.location; if (!x.boss) return flat(l, x.location) - x.w / 2 - e.w / 2; const M = poseOf(x.f); if (!M) return flat(l, x.location) - 1.5; let best = 99; for (const [a, b, r] of soft(x.f)) for (const h of [0.6, e.low * 0.9]) best = Math.min(best, seg([l.x, l.y + h, l.z], M[a], M[b]) - r); return best - e.w / 2; }
  /** a mob or an arrow meets a boss: the way it does on the zoo's court */
  function strikeBoss(x, n, who, cause = "entityAttack") { const { K } = kitOf(x); if (K.S.own) { for (const b of BODIES_OF_LIMBS) if (b.owns(x)) { b.blow(x, n, who); break; } } else { if (harm(x, n, { damagingEntity: who, cause }) !== false && cause === "entityAttack") K.onStruck({ hitEntity: x, damagingEntity: who }); } }
  function strike(e, x, n, up = 0.3) { const dx = x.location.x - e.location.x, dz = x.location.z - e.location.z, d = Math.hypot(dx, dz) || 1; if (x.boss) return strikeBoss(x, n, e); if (harm(x, n, { damagingEntity: e }) && !x.firm) x.applyKnockback({ x: dx / d * 0.7, z: dz / d * 0.7 }, up); }
  const d0 = (e, x) => x.boss ? gap(e, x) : flat(e.location, x.location);
  function shoot(e, x, n, kind = 0, miss = 0.9, speed = 1.6, ray = false) { const L_ = x.boss ? soft(x.f).filter((s) => x.boss.k !== "hydra" || /^head/.test(s[3])) : [], q = x.boss ? poseOf(x.f)?.[L_[Math.floor(Math.random() * L_.length)]?.[0] ?? 0] : undefined, s = [e.location.x, e.location.y + e.eye, e.location.z], r = () => rnd(-miss, miss), w = x.f || x.boss ? { x: 0, z: 0 } : x.walk ?? { x: 0, z: 0 }, base = q ? [...q] : [x.location.x, x.location.y + x.low * 0.6, x.location.z], far = Math.hypot(base[0] - s[0], base[2] - s[2]) / speed, to = [base[0] + w.x * far * 0.8 + r(), base[1] + r() * 0.5, base[2] + w.z * far * 0.8 + r()], l = Math.hypot(to[0] - s[0], to[1] - s[1], to[2] - s[2]); arrows.push({ e, x, s, to, n: Math.max(2, Math.round(l / speed)), t: 0, dmg: n, kind, ray }); }
  function fly() {
    for (const a of arrows) if (++a.t === a.n) { const x = a.x; if (!x.isValid) continue;
      if (!x.boss) { if (Math.hypot(a.to[0] - x.location.x, a.to[2] - x.location.z) < x.w / 2 + (a.kind ? 1.6 : 0.45)) { if (a.ray) x.ouch = 0; if (harm(x, a.dmg, { damagingEntity: a.e, cause: "projectile" }) && a.kind) x.addEffect("wither", 60); if (a.ray && x.hp <= 0) dim.playSound("qol.gun.kill", x.location); } if (a.kind) add("puff", two(a.to[0]), two(a.to[1] - Y), two(a.to[2])); continue; }
      if (!ripe.has(x.f.stage)) continue; const M = poseOf(x.f); if (!M) continue; let best = 9; for (const [i, j, r] of soft(x.f)) best = Math.min(best, seg(a.to, M[i], M[j]) - r); if (a.kind) add("puff", two(a.to[0]), two(a.to[1] - Y), two(a.to[2])); if (best > (a.kind ? 1.4 : 0.7)) continue;
      const { K } = kitOf(x); K.onShot({ source: a.e, location: { x: a.to[0], y: a.to[1], z: a.to[2] }, getEntityHit: () => ({ entity: x }) }); if (!K.S.own) harm(x, a.dmg, { damagingEntity: a.e, cause: "projectile" }); }
    arrows = arrows.filter((a) => a.t < a.n);
  }

  // ---- how mobs and players play
  const held = (e) => { for (const u of units) if (u.boss && u.team !== e.unit.team) for (const f of fightsOf(u)) if (f.held?.p === e) return f; };
  const face = (e, l) => { e.rot = Math.atan2(-(l.x - e.location.x), l.z - e.location.z) / D; }, show = (e, c, again) => { if (e.clip !== c || again) { e.clip = c; e.since = t; } };
  const go = (e, x, z, v) => { if (e.slow > now()) v *= e.mire; const dx = x - e.location.x, dz = z - e.location.z, n = Math.hypot(dx, dz) || 1, k = Math.min(v, n) / n; e.location.x += dx * k; e.location.z += dz * k; e.went = Math.min(v, n); };
  /** the nearest one, looked for anew every two seconds */
  function quarry(e) { const team = e.unit.team, W = e.way;
    if (W?.eyes > 0.4 && !W.bow) {                                                    // who knows the fight: a full worm on its way home first, then the small skull that eats them, then the rest
      const fed = wormsOf(1 - team).filter((w) => w.wormy.m.home && w.wormy.m.fat > 0 && flat(w.location, e.location) < 6 + W.eyes * 6).sort((a, b) => flat(a.location, e.location) - flat(b.location, e.location))[0]; if (fed && (e.unit.n + Math.floor(t / 90)) % 10 < W.eyes * 10) return fed;
      const s = enemies(team).find((x) => x.boss?.k === "nyar" && x.f?.party?.second === x.f && flat(x.location, e.location) < 16); if (s) return e.foe = s;
    } if (!e.foe || !e.foe.isValid || e.foe.boss && !enemies(team).includes(e.foe) || t >= (e.look2 ?? 0)) { e.look2 = t + 30 + Math.random() * 20; e.foe = undefined; let best = 1e9; for (const x of enemies(team)) { const d = flat(x.location, e.location) - (x.boss ? 2 : 0); if (d < best) { best = d; e.foe = x; } } } let near; if (e.foe?.typeId !== "qol:nyar_worm") for (const w of wormsOf(1 - team)) { const d = flat(w.location, e.location); if (d < 3 && (!near || d < near.d)) near = { d, w }; } return near && e.unit.n % 2 === Math.floor(t / 50) % 2 ? near.w : e.foe; }
  function beast(e) {
    const M = e.M, x = quarry(e); e.went = 0; if (!x) return show(e, "stand"); const l = x.location, d = gap(e, x), mid = flat(e.location, l), dx = (l.x - e.location.x) / (mid || 1), dz = (l.z - e.location.z) / (mid || 1); face(e, l); e.last ??= t;
    if (M.shoots) {                                                                 // keeps its distance and shoots
      const S = M.shoots, far = S.far; e.turn ??= Math.random() < 0.5 ? 1 : -1; if (Math.random() < 0.01) e.turn *= -1; const a = Math.atan2(-dz, -dx), r = mid > far + 2 || mid < far - 3 ? far : mid; go(e, l.x + Math.cos(a + 0.3 * e.turn) * r, l.z + Math.sin(a + 0.3 * e.turn) * r, r === mid ? M.v * 0.5 : M.v);
      e.next ??= t + rnd(20, 60); if (t >= e.next && mid < far + 6) { e.next = t + rnd(...S.every); shoot(e, x, S.hit, S.kind ?? 0, S.miss, S.speed); show(e, "attack", true); } else if (t - (e.since ?? 0) > 9 || e.clip !== "attack") show(e, e.next - t < 20 ? "aim" : "walk"); return;
    }
    if (e.boomAt) { if (t >= e.boomAt) { e.boomAt = 0; e.last = t; if (mid < 15) { add("boom", ...spot(e), ...spot(x)); if (x.boss) strikeBoss(x, M.boom, e, "sonicBoom"); else { const a = x.armor; x.armor = 1; harm(x, M.boom, { damagingEntity: e, cause: "sonicBoom" }); x.armor = a; } } } return; }
    if (d < M.reach && t - (e.struckAt ?? -99) >= M.cd) { e.struckAt = e.last = t; strike(e, x, M.hit); show(e, "attack", true); }
    if (d > M.reach * 0.55) go(e, l.x, l.z, M.v); else if (d < -0.1) go(e, e.location.x - dx, e.location.z - dz, 0.1);
    if (M.boom && t - e.last > 100 && mid < 15) { e.boomAt = t + 34; show(e, "boom"); return; }
    if (t - (e.struckAt ?? -99) > 12) show(e, e.went > 0.02 ? "walk" : "stand");
  }
  /** the ways out of a blow, seen from the boss: round him to one side or the other, away, past him, under him */
  const OUTS = { left: [1.05, 2.5], right: [-1.05, 2.5], back: [0.1, 6], past: [2.6, 1], under: [0.3, -4], wide_left: [0.5, 5], wide_right: [-0.5, 5] };
  const IDLE = new Set(["pant", "stagger", "roar", "skid", "idle", "walk", "run", "back", "turn_l", "turn_r", "crash", "lie"]);
  /** the blow has fallen: who knows the boss goes back in now and does not wait for the end of the move */
  const over = (f) => { const { S } = KIT[f.e.boss.k].K, m = S.moves[f.ph]?.[f.move], h = m?.danger ? [m.danger] : m?.strikes?.length ? m.strikes : S.bodies[f.ph].acts[f.act]?.hit ?? []; return !!h.length && f.t > Math.max(...h.map(([, b]) => b)) + 2; };
  function person(e) {
    const W = e.way, x = quarry(e), l = e.location; e.guard = e.isSneaking = false; e.went = 0; if (!x) return show(e, "stand"); const f = x.boss ? x.f : undefined, c = { ...x.location }, M = e.mind ??= { side: 1, until: 0 };
    if (f && f.act !== M.act) { M.act = f.act; M.at = t; M.react = W.late + Math.floor(Math.random() * 5); M.nerve = Math.random(); M.way = Math.random(); }
    if (f?.stage === "lie") {                                                         // the hydra is down: up on its back, and out with the stakes
      const s = f.stakes?.find((q) => q.hp > 0); if (s) { const a = f.yaw * D, w = { x: f.loc.x - s.q[0] * Math.cos(a) + s.q[2] * Math.sin(a), y: Y + s.q[1], z: f.loc.z - s.q[0] * Math.sin(a) - s.q[2] * Math.cos(a) }, d = flat(w, l); face(e, w); if (d > 1.4) go(e, w.x, w.z, 0.25); const P = (f.plates ?? []).filter((q) => q?.isValid && flat(q.location, l) < 0.9).sort((q, r) => r.location.y - q.location.y)[0]; if (P) l.y = P.location.y + 0.5; if (d < 2.4 && t % 9 === 0) { const h = e.getHeadLocation(), v = [w.x - h.x, w.y + 0.4 - h.y, w.z - h.z], n = Math.hypot(...v); e.look = v.map((q) => q / n); Hyd.pull(e); show(e, "strike", true); } else if (t - (e.since ?? 0) > 8) show(e, "run"); return; }
    }
    let at = c; if (f) { const P = poseOf(f), S = KIT[f.e.boss.k].K.S; if (P && x.boss.k === "hydra") { let b = 1e9; for (const [i, , , part] of soft(f)) if (/^head/.test(part) && !(f.ph === "3" && f.pool?.[part.slice(-1)] <= 0)) { const q = P[i], d = Math.hypot(q[0] - l.x, q[2] - l.z) + q[1] - Y; if (d < b) { b = d; at = { x: q[0], y: q[1], z: q[2] }; } } } }
    const mid = flat(l, c), a = Math.atan2(l.z - c.z, l.x - c.x), twins = f && (f.ph === "R" || f.ph === "L"); if (t > M.until) { M.side = Math.random() < 0.5 ? 1 : -1; M.until = t + rnd(14, 54); } face(e, at);
    if (e.eat) { go(e, c.x + Math.cos(a + 0.3 * M.side) * 15, c.z + Math.sin(a + 0.3 * M.side) * 15, 0.08); show(e, "eat"); if (f) f.heals = f.clock; if (t >= e.eat) { e.eat = 0; e.apples--; e.gold = 4; e.regen = t + 100; } return; }
    if (M.now) { if (M.act !== M.now.act) M.now = undefined; else if ((e.hits ?? 0) > M.now.had) M.now.hit = 1; }
    const mine = !f || f.target === undefined || f.target === e.id, weak = e.hp < 9 && e.apples > 0 && !(e.regen > t); if (weak && (mid > 8 || !mine || e.hp < 5)) { e.eat = t + 32; return; }
    const warned = f && f.mode === "act" && f.stage === "fight" && !IDLE.has(f.act) && t - M.at >= M.react && (mine || mid < 7) && M.nerve > W.greed && !(W.sharp && over(f));
    for (const w of wormsOf(1 - e.unit.team)) { const q = w.wormy; if (q.at === e.id && /spring|nip|late/.test(q.act) && q.t > 17 && q.t < 30 && W.eyes > (q.m.leaps ?? 0) * 0.1 + ((w.n * 37) % 100) / 100) { const r = q.yaw * D; l.x += Math.cos(r) * 0.22 * q.side; l.z += Math.sin(r) * 0.22 * q.side; } }
    if (warned || weak || twins) { if (e.G.shield && W.shield > M.way && mid < 6 && !(e.broke > t + t0) && !twins) { e.guard = e.isSneaking = true; show(e, "guard"); return; } const key = f && f.e.boss.k + f.ph + f.act; if (f && M.told !== M.at) { M.told = M.at; M.opt = W.tries ? Object.keys(OUTS)[Math.floor(Math.random() * 7)] : W.knows ? KNOWN[key]?.[0] : undefined; if (W.tries && !weak && !twins) (setup.lessons ??= []).push(M.now = { key, act: f.act, opt: M.opt, had: e.hits ?? 0, hit: 0 }); }
      if (M.opt && !weak && !twins) { const [da, dr] = OUTS[M.opt]; go(e, c.x + Math.cos(a + da) * Math.max(1, mid + dr), c.z + Math.sin(a + da) * Math.max(1, mid + dr), 0.28); show(e, "run"); return; }
      const out = M.way < 0.5 ? 0.25 : 1.05, r = twins ? 13 : W.bow ? 15 : W.sharp ? Math.min(9, mid + 2.5) : 10; go(e, c.x + Math.cos(a + M.side * out) * r, c.z + Math.sin(a + M.side * out) * r, 0.28); show(e, "run"); if (!twins && mid < 14) e.rot += 180; return; }
    if (W.gun) {                                                                    // the pack's own guns: the lasergun from afar, the shotgun when they are close. He runs all the time, as one does
      const close = d0(e, x) < 5.5, want = close ? 6.5 : 10, crowd = enemies(e.unit.team).filter((q) => flat(q.location, l) < 6).length; go(e, c.x + Math.cos(a + 0.45 * M.side) * want, c.z + Math.sin(a + 0.45 * M.side) * want, crowd > 2 ? 0.3 : 0.24); show(e, "aim"); if (t < (e.ready ?? 0)) return; const at = { x: l.x, y: l.y + 1.4, z: l.z };
      if (close) { e.ready = t + 34; dim.playSound("qol.gun.shotgun", at, { pitch: 1 }); for (let i = 0; i < 10; i++) shoot(e, x, 3, 0, 0.9, 4.5, true); } else { e.ready = t + 12; dim.playSound("qol.gun.handgun", at, { pitch: 1 }); shoot(e, x, 7, 0, 0.35, 5, true); } return;
    }
    if (W.bow) { go(e, c.x + Math.cos(a + 0.25 * M.side) * 13, c.z + Math.sin(a + 0.25 * M.side) * 13, t % 30 < 18 ? 0.07 : 0.26); show(e, "aim"); if (t % 30 === 17) shoot(e, x, 9, 0, 0.45, 2.6); return; }
    const reach = f ? 4.4 : 2.9, d = f ? gap(e, x) : gap(e, x), off = Math.hypot(at.x - l.x, at.z - l.z), dip = W.dips ? (t % 70 < 16 ? 2.6 : 6) : x.boss?.k === "hydra" ? 1.7 : x.boss?.k === "ares" ? 6.2 : f ? 3.2 : 1.9, b = Math.atan2(l.z - at.z, l.x - at.x);
    go(e, at.x + Math.cos(b + M.side * W.round) * dip, at.z + Math.sin(b + M.side * W.round) * dip, off > 5 ? 0.28 : 0.23);
    if (d < reach - 0.6 && off < reach + 1.5 && t - (e.swung ?? -99) >= 11 && !(e.goaded > t)) { e.swung = t; show(e, "strike", true); if (f) swing(e, x); else strike(e, x, e.G.edge, 0.3); } else if (t - (e.swung ?? -99) > 8) show(e, e.went > 0.03 ? "run" : "stand");
  }
  function swing(e, x) {
    const f = x.f, { K } = kitOf(x), P = poseOf(f); if (!P) return; const h = e.getHeadLocation(), far = (q) => Math.hypot(q[0] - h.x, q[1] - h.y, q[2] - h.z), hyd = x.boss.k === "hydra", q = soft(f).filter((s) => !hyd || /^head/.test(s[3])).flatMap(([a, b]) => [P[a], P[b]]).sort((a, b) => far(a) - far(b))[0]; if (!q) return; const n = far(q) || 1; e.look = [(q[0] - h.x) / n, (q[1] - h.y) / n, (q[2] - h.z) / n];
    const mine = [...K.fights].filter(([, g]) => units[+/^u(\d+)/.exec(g.id ?? "")?.[1]]?.team === e.unit.team); for (const [k] of mine) K.fights.delete(k); K.onSwing({ player: e, swingSource: "Attack" }); for (const [k, g] of mine) K.fights.set(k, g);
  }
  function mortal(e) {
    const f = held(e); if (f) { if (e.mind?.now) e.mind.now.hit = 1; show(e, "stand"); e.rot = f.yaw + 180; e.eat = 0; } else if (t > 24) (e.unit.kind === "player" ? person : beast)(e);
    if (e.sick > now() && t % 40 === 0) { e.ouch = 0; const a = e.armor; e.armor = 1; harm(e, 1); e.armor = a; } if (e.burns > now() && t % 20 === 0) { e.ouch = 0; const a = e.armor; e.armor = 1; harm(e, 1); e.armor = a; }
    if (e.unit.kind === "player") { if (e.regen > t && t % 25 === 0) e.hp = Math.min(20, e.hp + 1); if (t % 80 === 0) e.hp = Math.min(20, e.hp + 1); if (!(e.regen > t)) e.gold = 0; }
    if (e.typeId === "minecraft:wither" && t % 20 === 0) e.hp = Math.min(e.max, e.hp + 1);
  }
  function physics() {
    for (const e of ents) { const l = e.location, r0 = Math.hypot(l.x, l.z);
      if (e.boss || !e.unit) { e.location = { x: l.x + e.v.x, y: e.worm ? Math.max(Y, l.y - 0.4) : l.y, z: l.z + e.v.z }; e.v = { x: e.v.x * 0.5, y: 0, z: e.v.z * 0.5 }; if (e.boss && r0 > RING + 3) { e.location.x *= (RING + 3) / r0; e.location.z *= (RING + 3) / r0; } }
      else { const was = e.was ?? l, free = !held(e); l.x += e.v.x; l.z += e.v.z; e.v = { x: e.v.x * 0.6, y: 0, z: e.v.z * 0.6 }; const floor = Y + (e.M?.fly ?? 0); if (free) { if (e.vy > 0 || l.y > floor + 0.01) { l.y = Math.max(floor, l.y + (e.vy ?? 0)); e.vy = (e.vy ?? 0) - 0.08; if (l.y <= floor + 0.001) e.vy = 0; } else l.y += (floor - l.y) * 0.1; } if (r0 > RING) { l.x *= RING / r0; l.z *= RING / r0; } e.walk = { x: (l.x - was.x) * 0.4 + (e.walk?.x ?? 0) * 0.6, z: (l.z - was.z) * 0.4 + (e.walk?.z ?? 0) * 0.6 }; e.was = { ...l }; } }
    const list = [...ents].filter((e) => e.unit || e.boss); for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) { const a = list[i], b = list[j]; if (a.boss && b.boss && a.boss.k === "hydra" && b.boss.k === "hydra" && a.f?.twin || held2(a) || held2(b) || a.f?.held?.p === b || b.f?.held?.p === a) continue; const A = a.boss ? KIT[a.boss.k].r : a.w / 2, B = b.boss ? KIT[b.boss.k].r : b.w / 2, dx = b.location.x - a.location.x, dz = b.location.z - a.location.z, n = Math.hypot(dx, dz) || 0.01, m = A + B; if (n >= m || Math.abs(a.location.y - b.location.y) > 3) continue; const k = (m - n) * 0.5 / n, wa = a.boss && !b.boss ? 0 : a.boss || b.boss ? b.boss && !a.boss ? 1.6 : 0.4 : 0.5, wb = b.boss && !a.boss ? 0 : a.boss && !b.boss ? 1.6 : a.boss ? 0.4 : 0.5; a.location.x -= dx * k * wa; a.location.z -= dz * k * wa; b.location.x += dx * k * wb; b.location.z += dz * k * wb; }
  }
  const held2 = (e) => e.unit && held(e);

  // ---- what is written down
  const seen = new Map(), age = (e, k) => { const s = seen.get(e.id); if (s?.k === k) return t - s.t; seen.set(e.id, { k, t }); return 0; };
  const jolts = new Map(), joltAge = (e) => { const k = e.props["qol:jolt"], s = jolts.get(e.id); if (s?.k === k) return t - s.t; jolts.set(e.id, { k, t }); return 0; };
  function frame() {
    const A = [], main = new Map(); for (const [, { K }] of KITS) for (const f of K.fights.values()) if (f.e) main.set(f.e.id, f);
    for (const e of ents) { const l = e.location, at = [two(l.x), two(l.y - Y), two(l.z)];
      if (e.unit) { A.push([e.n, e.typeId.replace("minecraft:", ""), e.clip ?? "stand", t - (e.since ?? 0), ...at, Math.round(e.rot * 10) / 10, 0, e.hp / e.max, e.unit.team, e.unit.n]); continue; } if (/plate|egg/.test(e.typeId)) continue;
      const i = e.props["qol:act"] ?? 0, f = main.get(e.id), x = e.typeId === "qol:nyar_worm" ? (e.props["qol:kind"] ?? 0) * 4 + (e.props["qol:fat"] ?? 0) : e.typeId === "qol:hydra_goop" ? (e.props["qol:small"] ? 1 : 0) : e.props["qol:jolt"] ? e.props["qol:jolt"] * 100 + Math.min(99, joltAge(e)) : e.props["qol:dress"] || (e.props["qol:coat"] ?? 0);
      A.push([e.n, e.typeId, i, f ? Math.round((f.t ?? 0) * 10) / 10 : age(e, i), ...at, Math.round((f ? f.yaw : e.rot) * 10) / 10, x, -1]); const q = A.at(-1), a = e.props["qol:lean"] ?? 0, b = e.props["qol:surge"] ?? 0, c = e.props["qol:gaze"] ?? 0; if (a || b || c) { q[12] = a; q[13] = b; q[14] = c; } }
    for (let i = dead.length - 1; i >= 0; i--) { const e = dead[i]; if (t - e.gone > 40) { dead.splice(i, 1); continue; } A.push([e.n, e.typeId.replace("minecraft:", ""), "dead", t - e.gone, two(e.location.x), two(Math.max(0, e.location.y - Y - (t - e.gone) * 0.2)), two(e.location.z), Math.round(e.rot), 0, 0, e.unit?.team, e.unit?.n]); }
    const U = units.map((u) => { if (u.pending) return [1, "", "on the way"]; if (!u.boss) return [u.e.hp > 0 ? u.e.hp / u.e.max : 0, "", u.e.clip ?? ""]; const F = fightsOf(u); if (u.beaten || !F.length) return [0, "", ""]; const g = F.filter((f) => f.e?.isValid), m = g[0]; if (!m) return [0, F[0]?.ph ?? "", ""]; const h = m.e.boss ? Math.max(0, m.e.hp) / m.e.boss.b.health : 0, worms = m.party ? m.party.B.list.size : 0, s = m.party?.second?.e?.isValid && m.party.second !== m ? m.party.second : undefined; return [["dying", "over"].includes(m.stage) || m.dead && !m.party ? 0 : m.party?.A.ph === 4 ? m.party.A.standing().reduce((x, T) => x + T.hp / T.max, 0) / Math.max(1, m.party.A.standing().length) : h, g.map((f) => f.ph).join("+"), g.map((f) => f.act).join(" + "), worms, s ? s.e.hp / s.e.boss.b.health : -1, m.both ? m.both.anger : -1]; });
    const air = []; for (const [, { K }] of KITS) for (const f of K.fights.values()) for (const q of f.air ?? []) air.push([two(q.q[0]), two(q.q[1] - Y), two(q.q[2]), !f.ph || KITS[0][1].K.fights.get(f.id) !== f && ![...KITS[0][1].K.fights.values()].includes(f) ? 2 : f.ph === "3" ? 5 : f.ph[0] === "4" ? 7 : 6, 0]); for (const a of arrows) { const u = a.t / a.n; air.push([...a.s.map((c, i) => two(c + (a.to[i] - c) * u - (i === 1 ? Y - Math.sin(u * Math.PI) * (a.kind || a.ray ? 0 : 0.5) : 0))), a.ray ? 8 : a.kind, Math.round(Math.atan2(-(a.to[0] - a.s[0]), a.to[2] - a.s[2]) / D)]); }
    const out = { A, U, E: ev, S: air, P: dust }; ev = []; dust = []; return out;
  }
  const beaten = (u) => { if (u.pending) return false; if (u.beaten) return true; if (!u.boss) return !live(u.e); const F = fightsOf(u); if (!F.length || F.every((f) => f.stage === "over" || f.stage === "dying" || f.dead && !f.party) || F.some((f) => f.party?.done)) return true;
    if (u.boss === "hydra" && F.every((f) => f.ph === "5") || u.boss === "ares" && F.every((f) => f.act === "die")) return true; const a = F[0].ph; if (u.only && a !== u.first && !(u.boss === "humbaba" && a[0] === "4" && u.first[0] === "4")) return true; return false; };
  const strength = (u) => u.pending ? 1 : u.beaten ? 0 : !u.boss ? Math.max(0, u.e.hp / u.e.max) : (() => { const order = { humbaba: ["1", "2", "3", "4"], hydra: ["1", "2", "3", "4", "R"], nyar: ["1", "2", "3", "4"], ares: ["1", "2", "3"] }[u.boss], F = fightsOf(u).filter((f) => f.e?.isValid); if (!F.length) return 0; if (u.boss === "nyar" && F[0].party.A.ph === 4) { const A = F[0].party.A, now = Math.min(1, A.standing().reduce((x, T) => x + T.hp / T.max, 0)); return u.only ? now : now / (4 - Math.max(0, order.indexOf(u.first))); } const i = u.only ? 0 : Math.max(0, order.indexOf(F[0].ph === "L" ? "R" : F[0].ph[0])), hp = Math.max(0, F[0].e.hp / (F[0].e.boss?.b.health || 1)); if (u.boss === "ares") return F[0].ph === "3" ? (u.only || u.first === "3" ? hp : hp / 2) : !u.only ? (1 + hp) / 2 : u.first === "1" ? Math.max(0, hp * 2 - 1) : hp * 2; const first = u.only ? 0 : Math.max(0, order.indexOf(u.first === "L" ? "R" : u.first[0])), n = u.only ? 1 : order.length - first; return (n - (i - first) - 1 + Math.max(0, F[0].e.hp / (F[0].e.boss?.b.health || 1))) / n; })();
  // ---- the music: the same conductor as the music page (tools/sound/conductor.js), listening to what really happens here
  const him = units.find((u) => u.boss === "humbaba"), band = setup.quiet ? undefined : him ? rite(SCORES.humbaba) : !units.some((u) => u.boss) && setup.floor ? tower(SCORES.babel) : undefined, HEAVY = { ravager: 3, warden: 5, iron_golem: 3, wither: 6 }; let last;
  function listen() {
    if (!band) return; let O; if (him) { const f = fightsOf(him).find((q) => q.stage !== "over"); O = band.step(t, { given: him.given ?? 0, f: f ? { ph: f.ph, act: f.act, t: f.t, stage: f.stage } : undefined, cry: f?.mouth && f.mouth.at >= f.clock - 1 && f.mouth.told !== f.mouth.at ? (f.mouth.told = f.mouth.at, f.mouth.kind) : undefined, dead: him.beaten && !f }, true); }
    else { const P = units.filter((u) => u.kind === "player" && live(u.e)).map((u) => u.e); if (!P.length && !last) return; const near = (e) => P.some((p) => flat(p.location, e.location) < 20); O = band.step(t, units.reduce((s, u) => s + (u.kind !== "player" && live(u.e) && near(u.e) ? HEAVY[u.kind] ?? 1 : 0), 0), setup.floor, true); last = true; }
    for (const o of O) add("mus", o);
  }
  /** Babel comes in waves: the next one when the floor is empty and he has had a moment to breathe */
  function waves() { if (!units.some((u) => u.pending)) return; if (units.some((u) => u.wave && !u.pending && live(u.e))) { calm = 0; return; } if (++calm < 130) return; calm = 0; wave = Math.min(...units.filter((u) => u.pending).map((u) => u.wave)); const L = units.filter((u) => u.pending && u.wave === wave); add("wave", wave); L.forEach((u, i) => { u.pending = false; enter(u, i, L.length); const a = i / L.length * 6.283 + wave, l = u.e.location; l.x = Math.cos(a) * 25; l.z = Math.sin(a) * 25; }); }
  const limit = setup.limit ?? 9600; let end = 0, result;
  function tick() {
    if (end && t > end) return null; t++; system.currentTick++; waited();
    for (const [when, fn] of waiting.filter((q) => q[0] <= now())) { try { fn(); } catch (e) { console.warn("later: " + e); } } waiting = waiting.filter((q) => q[0] > now());
    around = [0, 1].map((team) => units.filter((u) => u.team === team).flatMap(bodiesOf)); for (const e of [...ents]) if (e.unit && live(e)) mortal(e);
    for (const [k, { K }] of KITS) for (const f of [...K.fights.values()]) { if (k === "nyar" && f.second) continue; if (K.fights.get(f.id) !== f) continue; (k === "hydra" ? Hyd.step : K.step)(f); const hp = f.e?.hp ?? 0; if (f.e) { const u = units[+/^u(\d+)/.exec(f.id ?? "")?.[1]]; if (u) whose.set(f.e.id, u); } if (K.S.own) share(f, f.sawE === f.e?.id ? (f.sawHp ?? 0) - hp : 0); if (f.sawE === f.e?.id && hp < (f.sawHp ?? 0) - 0.5 && f.e?.isValid) add("hurt", two(f.loc.x), two(f.loc.y - Y + 2.4), two(f.loc.z), Math.round(f.sawHp - hp)); f.sawE = f.e?.id; f.sawHp = hp; }
    waves(); fly(); physics(); listen(); const F = frame();
    for (const u of units) if (!u.beaten && beaten(u)) { u.beaten = true; u.fell ??= t; if (u.boss) F.E.push(["falls", u.n]); }
    for (const u of units) if (u.boss && !u.beaten) { const p = fightsOf(u).map((f) => f.ph).join("+"); if (p !== u.was) { F.E.push(["body", u.n, p]); u.was = p; } }
    if (!end) { const left = [0, 1].map((k) => units.some((u) => u.team === k && !u.beaten)); if (!left[0] || !left[1] || t >= limit) { const S = [0, 1].map((k) => { const l = units.filter((u) => u.team === k); return l.reduce((a, u) => a + strength(u), 0) / l.length; }); result = { winner: left[0] && !left[1] ? 0 : left[1] && !left[0] ? 1 : -1, late: left[0] && left[1], ticks: t, left: S, units: units.map((u) => ({ kind: u.kind, team: u.team, alive: !u.beaten, dealt: Math.round(u.dealt), fell: u.fell, left: strength(u) })) }; end = t + (setup.quiet ? 0 : him?.beaten ? 340 : 130); F.E.push(["end", result.winner]); } }
    return F;
  }
  return { tick, units, get result() { return result; }, get t() { return t; }, problems };
}
