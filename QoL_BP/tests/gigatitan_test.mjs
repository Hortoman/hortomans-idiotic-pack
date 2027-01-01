// The Gigatitan (mock only): the glide never gains height, ends where it must, lets a rider down softly; the call; the wild ways it shares with the mantis; files agree.
import { readFileSync, existsSync } from "node:fs";
import { world, system, ItemStack } from "@minecraft/server";
const M = await import("./scripts/mounts.js"), W = await import("./scripts/mantis.js"), G = await import("./scripts/gigatitan.js"), Z = await import("./scripts/zoo.js"), { ZOO } = await import("./scripts/zoo_data.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8")), ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const look = (pitch, yaw = 0) => { const a = pitch * Math.PI / 180, b = yaw * Math.PI / 180; return { x: -Math.sin(b) * Math.cos(a), y: -Math.sin(a), z: Math.cos(b) * Math.cos(a) }; };

// the rule by itself, for every look and from every speed, one that rises too
let worst = -9; for (let pitch = -90; pitch <= 90; pitch += 5) for (let yaw = 0; yaw < 360; yaw += 45) { let v = { x: 0.4, y: 1.2, z: -0.4 }; for (let i = 0; i < 60; i++) { v = G.glideSpeed(v, look(pitch, yaw)); worst = Math.max(worst, v.y); } }
ok(worst <= -G.SINK, `whatever the rider looks at, every tick goes down (${worst.toFixed(3)} at best)`);
let wild = -9, r = 7; const dice = () => (r = r * 48271 % 2147483647) / 2147483647; { let v = { x: 0, y: 0, z: 0 }; for (let i = 0; i < 20000; i++) { v = G.glideSpeed(v, look(dice() * 180 - 90, dice() * 360)); wild = Math.max(wild, v.y); } } ok(wild <= -G.SINK, "nor by swinging the view about");
const steady = (pitch) => { let v = { x: 0, y: 0, z: 0 }; for (let i = 0; i < 200; i++) v = G.glideSpeed(v, look(pitch)); return v; };
ok(steady(45).z > steady(0).z * 1.5 && steady(45).y < steady(0).y * 2 && steady(-45).z < steady(0).z, "looking down: faster and lower; looking up: slower");
ok(steady(0).z / -steady(0).y > 4, "level it goes much further than it drops");

const ents = []; let land = () => ({ typeId: "minecraft:air" });
const dim = { id: "overworld", getBlock: (l) => land(l), playSound() {}, getEntities: (o) => ents.filter((e) => !e.gone && (!o.type || e.typeId === o.type) && !o.families && Math.hypot(e.location.x - o.location.x, e.location.z - o.location.z) <= o.maxDistance), spawnItem() {} };
const beast = (typeId, x = 0) => ({ id: typeId + x, typeId, isValid: true, dimension: dim, location: { x, y: 100, z: 0 }, props: {}, fx: [], ev: [], vel: { x: 0, y: 0, z: 0 }, isOnGround: true, isInWater: false,
  getComponent(k) { return k === "minecraft:is_tamed" ? (this.tame ? {} : undefined) : k === "minecraft:health" ? {} : undefined; }, triggerEvent(e) { this.ev.push(e); if (e === "qol:open" || e === "qol:shut") this.props["qol:wings"] = e === "qol:open"; },
  setProperty(k, v) { this.props[k] = v; }, getProperty(k) { return this.props[k]; }, getRotation: () => ({ x: 0, y: 0 }), setRotation() {}, getVelocity() { return this.vel; }, clearVelocity() { this.vel = { x: 0, y: 0, z: 0 }; },
  applyImpulse(v) { this.vel = { x: this.vel.x + v.x, y: this.vel.y + v.y, z: this.vel.z + v.z }; }, addEffect(n, t) { this.fx.push([n, t]); }, applyDamage(d) { this.hurt = (this.hurt ?? 0) + d; } });
const said = [], p = { id: "p", typeId: "minecraft:player", isValid: true, dimension: dim, location: { x: 0, y: 100, z: 0 }, fx: [], pitch: 0, isOnGround: false, isInWater: false, onScreenDisplay: { setActionBar: (t) => said.push(t) }, sendMessage() {}, getGameMode: () => "survival",
  getViewDirection() { return look(this.pitch); }, getRotation: () => ({ x: 0, y: 0 }), addEffect(n, t) { this.fx.push([n, t]); }, getComponent(k) { return k === "minecraft:riding" && this.mount ? { entityRidingOn: this.mount } : k === "minecraft:equippable" ? { getEquipment: () => p.head } : undefined; } };
world.getAllPlayers = () => [p];
const press = () => M.onJump({ player: p, button: "Jump", newButtonState: "Pressed" });
const tick = (m, n = 1) => { for (let i = 0; i < n; i++) { system.currentTick += 1; G.glideStep(); if (m.props["qol:wings"]) for (const k of ["x", "y", "z"]) m.location[k] += m.vel[k]; } };
const fresh = () => { const m = beast(G.GIGA); m.tame = true; p.mount = m; p.pitch = 0; p.fx = []; p.isOnGround = false; return m; };
let m = fresh(); press(); ok(!G.gliding(m) && !m.ev.length, "on the ground jump is the game's own");
m.isOnGround = false; m.vel = { x: 0, y: 0.9, z: 0 }; press(); ok(G.gliding(m) && m.ev.join() === "qol:open" && !m.fx.length, "in the air it opens the wings, and nothing lifts it");
let last = m.location.y, up = 0; for (let i = 0; i < 200; i++) { p.pitch = i % 3 ? -90 : 30; if (i % 7 === 0) { press(); M.useReins(p); M.onSwing({ player: p, swingSource: "Attack" }); } tick(m); if (m.location.y >= last) up += 1; last = m.location.y; }
ok(!up && m.ev.length === 1, "200 ticks of looking up, jumping, calling and striking: lower every tick, opened once");
ok(!m.props["qol:call"] && said.some((t) => /wings/.test(t)), "no call in the air");
m.isOnGround = true; tick(m); ok(!G.gliding(m) && m.ev.at(-1) === "qol:shut", "ground ends it"); ok(!p.fx.length, "and nobody floats after a landing in the saddle");
for (const [what, make] of [["water", (m) => { m.isInWater = true; }], ["land that is not loaded", () => { land = () => undefined; }]]) { m = fresh(); m.isOnGround = false; press(); tick(m, 5); make(m); tick(m); ok(!G.gliding(m) && m.ev.at(-1) === "qol:shut", what + " ends it"); land = () => ({}); }
m = fresh(); m.isOnGround = false; press(); tick(m, 5); p.mount = undefined; tick(m, 400); ok(m.ev.at(-1) === "qol:shut" && p.fx.length >= 20 && p.fx.every(([n]) => n === "slow_falling"), "off in the air: it folds, and the rider sinks softly for as long as it takes");
p.isOnGround = true; tick(m); const n = p.fx.length; tick(m, 100); ok(p.fx.length === n, "until the feet touch something");
m = fresh(); m.isOnGround = false; press(); tick(m, 5); m.isValid = false; p.mount = undefined; tick(m); ok(!G.gliding(m) && p.fx.length > 0, "it dies under the rider: let down softly too");
m = fresh(); m.isOnGround = false; press(); tick(m, 5); p.isValid = false; tick(m); ok(m.ev.at(-1) === "qol:shut", "the rider leaves the game: it folds"); p.isValid = true;
m = fresh(); m.props["qol:wings"] = true; G.mend(m); ok(m.ev.join() === "qol:shut", "left with open wings by a server that stopped: mended when somebody mounts");

m = fresh(); system.currentTick += 1000; const near = ["minecraft:spider", "minecraft:chicken", "minecraft:cow", "minecraft:creeper"].map((t) => beast(t, 5)), far = beast("minecraft:spider", 40); ents.push(...near, far);
M.useReins(p); ok(near.map((e) => e.fx.length).join() === "1,1,0,0" && !far.fx.length && m.props["qol:call"], "the call: the spider and the chicken near it keep still, the cow, the creeper and the far one do not care");
M.useReins(p); ok(near[0].fx.length === 1, "not twice in a row"); tick(m, G.CALL_TICKS + 1); ok(m.props["qol:call"] === false, "and the wings lie down again");
const cow = near[2]; ents.length = 0; ents.push(cow); cow.location = { x: 0, y: 100, z: 2 }; system.currentTick += 100; M.onSwing({ player: p, swingSource: "Attack" }); ok(cow.hurt === 12, "attack button: the forelegs");

ents.length = 0; p.mount = undefined; const w = beast(G.GIGA, 25); ents.push(w); W.mantisStep(); ok(w.ev.at(-1) === "qol:watch", "wild, far off: it freezes and stares, like the mantis");
w.location.x = 7; system.currentTick += 10; W.mantisStep(); ok(w.ev.at(-1) === "qol:pounce", "near: it comes"); p.head = new ItemStack(M.HEAD, 1); W.mantisStep(); ok(w.ev.at(-1) === "qol:roam", "with a mantis head on you are left alone");

const e = rd(`${BP}/entities/gigatitan.json`)["minecraft:entity"], c = rd(`${RP}/entity/gigatitan.entity.json`)["minecraft:client_entity"].description, geo = rd(`${RP}/models/entity/gigatitan.geo.json`)["minecraft:geometry"][0], clips = rd(`${RP}/animations/gigatitan.animation.json`).animations;
const names = []; (function walk(o) { if (o && typeof o === "object") for (const [k, v] of Object.entries(o)) { if (k === "component_groups" && Array.isArray(v)) names.push(...v); walk(v); } })(e.events);
ok(names.every((g) => e.component_groups[g]), "every group an event names exists"); ok(!JSON.stringify(e).includes("mantis_male") && !JSON.stringify(e).includes('"qol:mantis"'), "nothing in its file points at the mantis itself");
ok(e.component_groups["qol:foot"]["minecraft:input_ground_controlled"] && !e.component_groups["qol:tamed"]["minecraft:input_ground_controlled"] && e.component_groups["qol:air"]["minecraft:physics"].has_gravity === false, "the rider's own controls hang from the ground, not from the air");
const tames = Object.entries(e.events).filter(([, v]) => JSON.stringify(v.sequence ?? v).includes('"qol:tamed"')); ok(tames.length >= 2 && tames.every(([, v]) => JSON.stringify(v).includes('"qol:foot"')), "however it is tamed, it can be steered: " + tames.map(([k]) => k));
const bones = new Set(geo.bones.map((b) => b.name)); ok(Object.values(clips).every((a) => Object.keys(a.bones).every((b) => bones.has(b))), "every clip moves bones it has"); ok(Object.values(c.textures).every((t) => existsSync(`${RP}/${t}.png`)), "textures");
ok(geo.bones.length <= rd(`${RP}/models/entity/mantis.geo.json`)["minecraft:geometry"][0].bones.length, `no more bones than the mantis (${geo.bones.length})`);
ok(!existsSync(`${BP}/spawn_rules/gigatitan.json`) && Z.plan().house.some((e) => e.shows.includes(G.GIGA)) && !Z.plan().exhibits.some((e) => e.shows.includes(G.GIGA)), "never born wild; its room is in the insect house");
