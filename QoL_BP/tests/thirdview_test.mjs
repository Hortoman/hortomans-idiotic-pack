// T51: seen from behind on a mount and in a grip, own view again when he walks. Real scorpion, saucer and Humbaba code. Mock only.
import { world, system } from "@minecraft/server";
import fs from "node:fs";
import * as V from "./scripts/thirdview.js";
import * as S from "./scripts/scorpion.js";
import * as O from "./scripts/overlays.js";
import * as R from "./scripts/rush.js";
import * as H from "./scripts/humbaba.js";
import { ARENA_Y } from "./scripts/babel_rooms.js";
import { getCfg } from "./scripts/config.js";
import { lab } from "./boss_lab.mjs";
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const BP = process.env.QOL_BP, src = (f) => fs.readFileSync(`${BP}/scripts/${f}.js`, "utf8");
let clock = 100;
function man(id) {
  const p = { id, typeId: "minecraft:player", isValid: true, dimension: { id: "minecraft:overworld", playSound() {}, spawnParticle() {} }, location: { x: 0, y: 64, z: 0 }, isOnGround: true, isInWater: false, hp: 20, ride: undefined, calls: [], broken: false,
    getGameMode: () => "Survival", getRotation: () => ({ x: 0, y: 0 }), getDynamicProperty: () => undefined, setDynamicProperty() {}, teleport(l) { this.location = l; }, applyDamage: () => true, addEffect() {}, playAnimation() {}, getVelocity: () => ({ x: 0, y: 0, z: 0 }), getViewDirection: () => ({ x: 0, y: 0, z: 1 }),
    getComponent: (c) => (c === "minecraft:riding" ? p.ride : c === "minecraft:health" ? { currentValue: p.hp, effectiveMax: 20 } : undefined) };
  p.camera = { setCamera(n) { if (p.broken) throw new Error("no"); p.calls.push(n); }, clear() { if (p.broken) throw new Error("no"); p.calls.push("clear"); } };
  return p;
}
const T3 = "minecraft:third_person", step = (p, n = 1, f) => { for (let i = 0; i < n; i++) { system.currentTick = ++clock; f?.(); V.thirdViewTick(p, clock); } }, said = (p) => p.calls.splice(0).join();
// ---- mounts
const a = man("a"); step(a, 50); ok(said(a) === "", "who only walks never hears of it");
a.ride = { entityRidingOn: {} }; step(a); ok(said(a) === T3 && V.fromBehind("a"), "on the mount: from behind in the same tick"); step(a, 300); ok(said(a) === "", "said once, not every tick");
a.ride = undefined; step(a); ok(said(a) === "clear" && !V.fromBehind("a"), "off the mount: his own view in the same tick"); step(a, 50); ok(said(a) === "", "and quiet");
// ---- grips
step(a, 40, () => V.gripped(a)); ok(said(a) === T3, "held: from behind"); step(a, V.GRACE); ok(said(a) === "", "a gap of a tick or two is no end"); step(a); ok(said(a) === "clear", "nobody says it is over: it ends by itself");
step(a, 10, () => V.gripped(a)); a.isOnGround = false; said(a); step(a, 12); ok(said(a) === "" && V.fromBehind("a"), "thrown: he sees himself fly"); a.isOnGround = true; step(a); ok(said(a) === "clear", "and has his eyes back when he lands");
step(a, 10, () => V.gripped(a)); a.isOnGround = false; said(a); step(a, V.LAND + 2); ok(said(a) === "clear", "but never longer than a second and a half"); a.isOnGround = true;
a.ride = {}; step(a, 5, () => V.gripped(a)); a.ride = undefined; step(a, 5, () => V.gripped(a)); ok(said(a) === T3, "torn off his mount: one view all the way"); step(a, 5); ok(said(a) === "clear", "then his own");
// ---- what can go wrong
a.ride = {}; step(a); said(a); a.hp = 0; step(a); ok(said(a) === "clear", "the dead see with their own eyes"); a.hp = 20; a.ride = undefined; step(a, 3); said(a);
a.ride = {}; step(a); said(a); a.dimension = { id: "qol:mars" }; step(a, V.AGAIN + 2); ok(said(a) === T3, "another world: said once more"); a.ride = undefined; step(a); said(a);
step(a, 5, () => V.gripped(a)); said(a); a.dimension = { id: "minecraft:overworld" }; step(a, V.AGAIN + 6); ok(said(a) === "clear,clear", "let go while a world loads: his view is given back twice");
a.ride = {}; step(a); said(a); a.ride = undefined; a.broken = true; step(a, 5); a.broken = false; step(a, V.AGAIN + 2); ok(said(a) === "clear", "an order that failed is given again: nobody stays outside his head"); step(a, 60); ok(said(a) === "", "and then no more");
a.ride = {}; step(a); said(a); getCfg(a).thirdView = false; step(a); ok(said(a) === "clear", "switched off in the saddle: at once"); step(a, 20, () => V.gripped(a)); ok(said(a) === "", "and it stays off"); getCfg(a).thirdView = true; a.ride = undefined; step(a, 5); said(a);
V.gripped({ id: "pig", typeId: "minecraft:pig" }); V.gripped(undefined); ok(true, "a pig in the claws is no matter");
const b = man("b"); a.ride = {}; step(a); step(b); ok(said(b) === "" && said(a) === T3, "each player his own"); V.thirdViewForget("a"); ok(!V.fromBehind("a"), "who leaves is forgotten");
// ---- the real scorpion
{ const v = man("v"), s = { id: "s", typeId: S.SCORPION, isValid: true, dimension: v.dimension, location: { x: 0, y: 64, z: 0 }, getRotation: () => ({ x: 0, y: 0 }), setProperty() {}, getProperty: () => 2, getComponent: () => undefined };
  system.currentTick = ++clock; const g = S.grab(s, v); let on = 0; step(v, S.HOLD - 2, () => { if (clock % 2) S.holdStep(); if (V.fromBehind("v")) on++; }); ok(g && said(v) === T3 && on > S.HOLD - 8, "the scorpion's claws: from behind all the time"); step(v, 10, () => { if (clock % 2) S.holdStep(); }); ok(!S.held.size && said(v) === "clear", "let go: his own view");
  system.currentTick = clock += 300; S.grab(s, v); step(v, 10, () => { if (clock % 2) S.holdStep(); }); said(v); s.isValid = false; step(v, 8, () => { if (clock % 2) S.holdStep(); }); ok(said(v) === "clear", "the scorpion dies with him in its claws: his own view"); }
// ---- the idle hands are painted for the first person
{ const p = man("h"); world.getAllPlayers = () => [p]; const say = () => { let n = -1; step(p, 400, () => { R.rushTick([p]); n = Math.max(n, O.idleStep(p, clock, true, () => 0)); }); return n; }; ok(say() >= 0, "on foot the idle hands come"); p.ride = {}; step(p, 2, () => O.idleStep(p, clock, true)); ok(say() === -1, "in the saddle they do not"); }
// ---- the real Humbaba, whole fights
{ const Y = ARENA_Y + 1, L = lab(H.kit, { y: Y, ring: 23, post: { x: 0, z: -11, high: 0 } }); let held = 0, seen = 0, stuck = 0, grabs = 0, out = 0, was = false, q;
  const bot = (f) => {
    const p = world.getAllPlayers()[0];
    if (q !== p) { q = p; V.thirdViewForget(p.id); const old = p.getComponent.bind(p); p.getComponent = (n) => (n === "minecraft:riding" ? undefined : old(n)); p.camera.setCamera = p.camera.clear = () => {}; p.getDynamicProperty = () => undefined; Object.defineProperty(p, "isOnGround", { get: () => p.location.y <= Y + 0.01 }); }
    V.thirdViewTick(p, system.currentTick); const h = !!f.held, b3 = V.fromBehind(p.id);
    if (h) { held++; if (b3) seen++; if (!was) grabs++; out = 0; } else if (b3) { if (++out > V.LAND + 1) stuck++; } else out = 0;
    was = h;
  };
  const fresh = () => { const g = H.standing(L.dim, { x: 0, y: Y, z: 0 }, { id: "t" }); H.hang(g); H.wake(g); return g; };
  for (const k of ["greedy", "circler", "archer", "still"]) L.whole(fresh, k, { limit: 8000, stop: (f) => { bot(f); return false; } });
  ok(grabs > 2 && seen / held > 0.93 && !stuck, `Humbaba caught him ${grabs} times: from behind in ${seen} of ${held} ticks, and never left so`); }
// ---- wired
ok(/gripped\(p, tick\)/.test(src("ufo")) && /gripped\(v\.p\)/.test(src("boss_kit")), "the saucer's beam and every boss of the kit tell it");
ok(/thirdViewTick\(p, tick\)/.test(src("main")) && /thirdViewForget\(e\.playerId\)/.test(src("main")) && /F\.thirdView/.test(src("menu")), "main loop, leaving, menu");
for (const m of ["mosasaur", "elasmosaur", "hatzegopteryx"]) { const seat = JSON.parse(fs.readFileSync(`${BP}/entities/${m}.json`))["minecraft:entity"].component_groups["qol:tamed"]["minecraft:rideable"].seats[0]; ok(seat.third_person_camera_radius === 8 && seat.position.length === 3, `${m}: the camera stands 8 blocks away`); }
process.exit(fails ? 1 : 0);
