// The Jawbone (mock only): which of his two blows he chooses and when, the heavy one held up and let fall, lock and dodge, shield, no pain, never backwards, ledge; clips, files and numbers agree.
import { readFileSync, existsSync } from "node:fs";
import { world, system } from "@minecraft/server";
const J = await import("./scripts/jawbone.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
// ---- what he thinks
const see = (o) => ({ d: 4, up: 0, closing: 0, side: 0, facing: 1, busy: false, guard: false, air: false, health: 1, own: 1, ...o }), pick = (o, m = { waited: 20 }) => J.judge(see(o), m).pick;
ok(pick({ d: 6 }, { waited: 0 }) === "wait" && pick({ d: 9 }, { waited: 300 }) === "wait", "out of reach he waits, however long");
ok(pick({ d: 3 }) === "light", "near, and you look at him: the light one");
ok(pick({ d: 3.4, guard: true }, { waited: 60 }) === "heavy", "behind a shield: the heavy one");
ok(pick({ d: 4, busy: true }) === "heavy", "you eat or draw a bow: the heavy one");
ok(pick({ d: 4, facing: 0 }) === "heavy", "your back is turned: the heavy one");
ok(J.judge(see({ d: 5, closing: 0.15 }), {}).light > J.judge(see({ d: 5 }), {}).light, "you run at him: he counts where you will be");
ok(J.judge(see({}), { waited: 90 }).need < J.judge(see({}), { waited: 0 }).need, "his hunger grows");
ok(!J.falls(see({ d: 7 }), 20) && J.falls(see({ d: 3 }), 3) && !J.falls(see({ d: 3 }), 1), "the jaw stays up until you are in reach");
// ---- what he does
const ent = rd(`${BP}/entities/jawbone.json`)["minecraft:entity"]; let list = [], mode = "survival", ground = () => true, took = [], dt = 0;
const dim = { id: "overworld", playSound() {}, getBlockFromRay: () => undefined, getBlock: ({ x, y, z }) => ({ isAir: !(y < 64 && ground(x, z)), isLiquid: false }), getEntities: (q) => list.filter((m) => m.typeId === q.type && Math.hypot(m.location.x - q.location.x, m.location.z - q.location.z) <= q.maxDistance) };
const p = { id: "p", typeId: "minecraft:player", isValid: true, isOnGround: true, isSneaking: false, dimension: dim, location: { x: 0, y: 64, z: 0 }, view: null, shield: false, getGameMode: () => mode, getViewDirection() { const m = list[0]; if (this.view) return this.view; const x = m.location.x - this.location.x, z = m.location.z - this.location.z, n = Math.hypot(x, z) || 1; return { x: x / n, y: 0, z: z / n }; },
  getComponent(c) { return c.includes("equippable") ? { getEquipment: (s) => this.shield && s === "Offhand" ? { typeId: "minecraft:shield" } : undefined } : { currentValue: 20, effectiveMax: 20 }; }, applyDamage(n, o) { took.push([system.currentTick, n, o.cause]); }, applyKnockback() {} };
world.getAllPlayers = () => [p];
const man = (x, tags = []) => ({ id: `j${Math.random()}`, typeId: J.JAWBONE, isValid: true, isOnGround: true, dimension: dim, location: { x, y: 64, z: 0 }, v: { x: 0, z: 0 }, yaw: 90, groups: new Set(["qol:roam"]), props: { "qol:act": 0 }, acts: [], getTags: () => tags, getHeadLocation() { return { ...this.location, y: 65.8 }; }, getRotation() { return { x: 0, y: this.yaw }; }, setRotation(r) { this.yaw = r.y; },
  applyImpulse(i) { this.v.x += i.x; this.v.z += i.z; }, getComponent: () => ({ currentValue: 36, effectiveMax: 36 }), setProperty(k, v) { this.props[k] = v; if (this.acts.at(-1)?.[1] !== v) this.acts.push([system.currentTick, v]); },
  triggerEvent(e) { const a = ent.events[e]; for (const g of a.remove.component_groups) this.groups.delete(g); for (const g of a.add.component_groups) this.groups.add(g); for (const [k, v] of Object.entries(a.set_property ?? {})) this.setProperty(k, v); } });
const run = (n, move) => { for (let i = 0; i < n; i++) { system.currentTick++; move?.(i); if (system.currentTick % 10 === 0) J.lookStep(); const m = list[0]; const k = J.mindOf(m); if (k) J.think(k);
  if (m.groups.has("qol:chase")) { const x = p.location.x - m.location.x, z = p.location.z - m.location.z, d = Math.hypot(x, z); if (d > 1) { m.location.x += x / d * 0.2; m.location.z += z / d * 0.2; } } m.location.x += m.v.x; m.location.z += m.v.z; m.v.x *= 0.546; m.v.z *= 0.546; } };
const fresh = (x = 12, tags) => { J.jawboneReset(); took = []; p.location = { x: 0, y: 64, z: 0 }; p.view = null; p.shield = p.isSneaking = false; list = [man(x, tags)]; return list[0]; };
const went = (m, a) => m.acts.some((q) => q[1] === a);
let m = fresh(30); run(40); ok(!m.acts.length, "from far he strolls");
m = fresh(); run(30); ok(went(m, J.ACT.chase), "he sees you and comes"); run(60); ok(went(m, J.ACT.stalk), "near you he slows down and stalks, he does not just run into you");
{ m = fresh(); let back = 0, still = 0, last; run(400, () => { const k = J.mindOf(m); if (k?.s !== "stalk") { last = undefined; return; } const d = Math.hypot(m.location.x, m.location.z); if (last && d > last + 0.02) back++; if (last && Math.abs(d - last) < 1e-4) still++; last = d; }); ok(!back && still > 5, `never a step back, and dead stops between (${still} ticks still)`); }
{ let n = 0, first = []; for (let r = 0; r < 30; r++) { m = fresh(); run(30 + 260); first.push(m.acts.find((q) => q[1] === 1 || q[1] === 2)?.[1]); n += took.length; } ok(first.every(Boolean) && n >= 30, `who stands still is hit: ${n} blows in 30 rounds of 14 s`); }
{ let L = 0, H = 0; for (let r = 0; r < 60; r++) { m = fresh(); run(400, () => { const t = system.currentTick / 14; p.location.x = 1.6 * Math.sin(t); p.location.z = 1.6 * Math.cos(t * 0.7); }); L += m.acts.filter((q) => q[1] === 1).length; H += m.acts.filter((q) => q[1] === 2).length; } ok(L > 20 && H > 20, `he uses both: ${L} light, ${H} heavy in 60 rounds of 20 s`); }
// ticks: nothing lands sooner than the clip says
{ let quick = 99; for (let r = 0; r < 20; r++) { m = fresh(); run(300); for (const [t, n] of took) { const a = m.acts.filter((q) => q[0] <= t).at(-1); quick = Math.min(quick, a[1] === 3 ? t - m.acts.filter((q) => q[0] <= t && q[1] === 2).at(-1)[0] : t - a[0]); } } ok(quick >= 9, `from first sign to hit never under ${quick} ticks`); }
// stepping out after the lock
{ let hit = 0, blows = 0; for (let r = 0; r < 60; r++) { m = fresh(); let out = 0; run(300, () => { const a = m.acts.at(-1); if (a && a[1] === 3 && system.currentTick - a[0] >= 2 && system.currentTick - a[0] <= 9) { const x = p.location.x - m.location.x, z = p.location.z - m.location.z, d = Math.hypot(x, z) || 1; p.location.x += -z / d * 0.28; p.location.z += x / d * 0.28; } }); blows += m.acts.filter((q) => q[1] === 3).length; hit += took.filter((q) => q[1] === J.HEAVY.damage).length; } ok(blows > 10 && hit / blows < 0.45, `sidestep as it falls and most heavy ones miss: ${hit} of ${blows} hit`); }
m = fresh(4); p.shield = p.isSneaking = true; J.notice(m, p); let k = J.mindOf(m); m.location.x = 2; m.yaw = 90; J.strike({ m, foe: p, cut: new Set() }, J.LIGHT); ok(!took.length, "a shield stops the light one"); J.strike({ m, foe: p, cut: new Set() }, J.HEAVY); ok(took.length === 1 && took[0][1] === 6, "of the heavy one half comes through");
m = fresh(2); m.yaw = -90; J.strike({ m, foe: p, cut: new Set() }, J.HEAVY); ok(!took.length, "nobody behind him is hit");
for (const st of ["chase", "stalk", "light", "up", "down"]) { m = fresh(4.5); J.notice(m, p); run(3); k = J.mindOf(m); k.s = st; const at = k.at, l = { ...m.v }; for (let i = 0; i < 4; i++) J.onHurt({ hurtEntity: m, damage: 9, damageSource: { damagingEntity: p } }); if (k.s !== st || k.at !== at || m.v.x !== l.x) ok(false, `${st}: a hit disturbs him`); }
ok(true, "four hits in a row change nothing he does");
m = fresh(4); ground = (x) => x > 3.5; ok(!J.slide(m, -1, 0, 0.1) && J.slide(m, 1, 0, 0.1), "he does not step over an edge"); ground = () => true;
{ m = fresh(4); J.notice(m, p); k = J.mindOf(m); run(2); k.s = "up"; k.at = system.currentTick; p.location.x = -9; run(J.RAISE.end + J.RAISE.wait + 2); ok(went(m, J.ACT.down) && !took.length, "you walk away from the raised jaw: it falls all the same, on nobody"); }
mode = "creative"; m = fresh(5); run(60); ok(!m.acts.length, "creative: he does not mind you"); mode = "survival"; m = fresh(5, ["qolzoo_calm"]); run(60); ok(!m.acts.length, "one of the zoo stays an exhibit");
m = fresh(5); run(40); p.location.x = -60; run(5); ok(m.groups.has("qol:roam") && m.groups.size === 1 && m.props["qol:act"] === 0, "you are gone: he strolls again");
// ---- mockery
{ const zombie = (i, o = {}) => ({ id: `z${i}`, typeId: "minecraft:zombie", isValid: true, location: { x: i - 2, y: 64, z: 2 }, getTags: () => [], ...o }); let pack = []; const old = dim.getEntities; dim.getEntities = (q) => q.families ? [...pack, ...list].filter((e) => Math.hypot(e.location.x - q.location.x, e.location.z - q.location.z) <= q.maxDistance) : old(q);
  m = fresh(10); pack = [1, 2].map((i) => zombie(i)); run(60); ok(!went(m, J.ACT.mock), "two others at you: he joins in");
  m = fresh(10); pack = [1, 2, 3].map((i) => zombie(i)); run(60); const was = { ...m.location }; ok(m.props["qol:act"] === J.ACT.mock, "three others at you: he points and laughs"); run(300); ok(m.props["qol:act"] === J.ACT.mock && !took.length && Math.abs(m.location.x - was.x) < 0.1, "and goes on for as long as they have you, without a blow");
  while ((system.currentTick - J.mindOf(m).at) % J.MOCK.end !== 100) run(1); pack = pack.slice(0, 1); run(12); ok(m.props["qol:act"] === J.ACT.rise, "you are free while he is on the floor: he gets up first"); run(20); ok(!["mock", "rise"].includes(J.mindOf(m).s), "then he comes for you"); run(300); ok(took.length > 0, "and means it");
  m = fresh(10); pack = [1, 2, 3].map((i) => zombie(i)); run(60); J.onHurt({ hurtEntity: m, damage: 1, damageSource: { damagingEntity: p } }); ok(J.mindOf(m).s !== "mock", "you hit him: the fun is over"); run(60); ok(!m.acts.slice(-3).some((q) => q[1] === J.ACT.mock && q[0] > system.currentTick - 60), "and he does not start again at once");
  m = fresh(10); pack = [1, 2, 3].map((i) => zombie(i, { target: { id: "a_cow" } })); run(60); ok(!went(m, J.ACT.mock), "three that are after a cow are no gang");
  m = fresh(10); J.notice(m, p); J.mindOf(m).s = "up"; J.mindOf(m).at = system.currentTick; pack = [1, 2, 3].map((i) => zombie(i)); run(8); ok(J.mindOf(m).s === "up", "a blow that has begun is finished first");
  pack = []; J.jawboneReset(); const four = [man(9), man(10), man(11), man(8)]; four.forEach((x, i) => { x.location.z = i; x.location.x = 4; }); list = four; took = []; for (const x of four) J.notice(x, p); for (let i = 0; i < 60; i++) { system.currentTick++; for (const x of four) J.think(J.mindOf(x)); } const n = four.filter((x) => J.mindOf(x).s === "mock").length; ok(n >= 1 && n < 4, `four of his own kind: ${n} laugh, the others work`);
  dim.getEntities = old; }
// ---- the files
const clips = rd(`${RP}/animations/jawbone.animation.json`).animations, len = (n) => Math.round(clips[`animation.qol_jawbone.${n}`].animation_length * 20), st = Object.values(rd(`${RP}/animation_controllers/jawbone.animation_controllers.json`).animation_controllers)[0].states, d = rd(`${RP}/entity/jawbone.entity.json`)["minecraft:client_entity"].description, bones = new Set(rd(`${RP}/models/entity/jawbone.geo.json`)["minecraft:geometry"][0].bones.map((b) => b.name));
ok(len("light") === J.LIGHT.end && len("heavy_up") === J.RAISE.end && len("heavy_down") === J.HEAVY.end && len("mock") === J.MOCK.end && len("rise") === J.MOCK.rise, "the clips are as long as the script thinks");
ok([["light", 1], ["heavy_up", 2], ["heavy_down", 3], ["stalk", 4], ["chase", 5], ["mock", 6], ["rise", 7]].every(([n, i]) => st.free.transitions.some((t) => t[n]?.includes(`== ${i}`))) && ["roam", "hold", "chase"].every((g) => ent.component_groups[`qol:${g}`]["minecraft:movement"]), "the numbers name the right clips, and he always has legs");
ok(Object.values(clips).every((c) => Object.keys(c.bones).every((b) => bones.has(b))) && existsSync(`${RP}/${d.textures.default}.png`) && ["eyeL", "eyeR"].every((e) => clips["animation.qol_jawbone.look"].bones[e]), "every moved bone exists, the eyes look for themselves");
