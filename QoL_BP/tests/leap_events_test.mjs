// 2.1.4: creeper leap, vanilla jockeys, shelved ant event, one-page-per-event menu. Run: bash tests/run_tests.sh leap_events_test.mjs
import fs from "fs";
const CR = await import("./scripts/creeper.js");
const EV = await import("./scripts/events.js");
const MENU = await import("./scripts/menu.js");
const { getCfg } = await import("./scripts/config.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const tick = () => new Promise((r) => setTimeout(r, 5));

// ---------- 1. the flight model ----------
ok(Math.abs(CR.MAX_RISE - 20.625) < 0.01, "a rocket-like climb in one fuse (30 ticks) reaches " + CR.MAX_RISE.toFixed(1) + " blocks");
ok(CR.timeFor(0) === 0 && CR.timeFor(6) === 14 && CR.timeFor(CR.MAX_RISE + 1) === Infinity, "timeFor: 6 blocks = 14 ticks, more than the max = never");
let mono = true; for (let h = 1; h < 20; h++) if (CR.timeFor(h + 1) < CR.timeFor(h)) mono = false; ok(mono, "timeFor never gets shorter for a higher target");

// ---------- 2. the leap on a fake world ----------
const dimBase = (extra = {}) => { const d = { id: "minecraft:overworld", ents: [], ray: undefined, getEntities({ type, location, maxDistance }) { return this.ents.filter((e) => e.isValid && (!type || e.typeId === type) && Math.hypot(e.location.x - location.x, e.location.z - location.z) <= maxDistance); }, getBlockFromRay() { return this.ray; }, ...extra }; return d; };
const mkPlayer = (id, dim, y = 70, x = 0, z = 0) => { const p = { id, typeId: "minecraft:player", dimension: dim, location: { x, y, z }, props: {}, tags: new Set(), msgs: [], setDynamicProperty(k, v) { this.props[k] = v; }, getDynamicProperty(k) { return this.props[k]; }, sendMessage(m) { this.msgs.push(m); }, hasTag(t) { return this.tags.has(t); }, addTag(t) { this.tags.add(t); }, removeTag(t) { this.tags.delete(t); }, onScreenDisplay: { setActionBar() {} }, getGameMode: () => "survival" }; return p; };
let N = 0;
const mkCreeper = (dim, x, y, z, target) => { const c = { id: "c" + (++N), typeId: "minecraft:creeper", dimension: dim, location: { x, y, z }, isValid: true, events: [], vel: [], target, triggerEvent(n) { this.events.push(n); }, clearVelocity() { this.v = { x: 0, y: 0, z: 0 }; }, applyImpulse(v) { this.vel.push({ ...v }); this.v = { x: (this.v?.x ?? 0) + v.x, y: (this.v?.y ?? 0) + v.y, z: (this.v?.z ?? 0) + v.z }; } }; dim.ents.push(c); return c; };
// run the world: each tick call creeperTick, then physics (the velocity the creeper was given moves it, gravity is 0.08)
function run(dim, p, c, from, to, hooks = {}) {
  for (let t = from; t <= to; t++) {
    hooks[t]?.();
    CR.creeperTick(p, t);
    if (c.v) { c.location.x += c.v.x; c.location.y += c.v.y - 0.08; c.location.z += c.v.z; c.v = undefined; } else c.location.y = Math.max(64, c.location.y - 0.08);
    if (c.location.y < 64) c.location.y = 64;
  }
}
{ const dim = dimBase(), p = mkPlayer("p1", dim, 70, 0, 0); const c = mkCreeper(dim, 2, 64, 0, p);
  run(dim, p, c, 100, 100);
  ok(c.events.join() === "minecraft:start_exploding_forced", "target above (6 blocks), inside the cylinder, in sight: the hiss starts (vanilla forced fuse)");
  run(dim, p, c, 101, 115); ok(c.vel.length === 0, "no push before the timed launch (14 ticks of climb, fuse 30: launch at tick 116)");
  run(dim, p, c, 116, 116); ok(c.vel.length === 1 && c.vel[0].y > 0.2, "launch exactly at fuse end minus the climb time: " + JSON.stringify(c.vel[0]));
  const ys = []; for (let t = 117; t <= 130; t++) { run(dim, p, c, t, t); ys.push(c.location.y); }
  ok(ys.every((y, i) => i === 0 || y >= ys[i - 1] - 1e-9), "the climb never goes down");
  console.log("  height at fuse end:", c.location.y.toFixed(2), "target:", p.location.y, " x:", c.location.x.toFixed(2));
  ok(Math.abs(c.location.y - 70) < 1.2, "at the end of the fuse it is at the player's height (within 1.2 blocks)");
  ok(Math.abs(c.location.x) < 1.2, "it homed in on the player horizontally (started 2 blocks off, now " + c.location.x.toFixed(2) + ")");
  ok(c.events.length === 1, "the hiss was started only once");
}
// the target moves up during the hiss: the launch moves earlier
{ const dim = dimBase(), p = mkPlayer("p2", dim, 70, 0, 0); const c = mkCreeper(dim, 0, 64, 0, p);
  run(dim, p, c, 200, 205, {}); const before = c.vel.length;
  run(dim, p, c, 206, 214, { 206: () => { p.location.y = 72; } });   // dy 8 -> 17 ticks of climb: launch at 230-17 = 213
  ok(before === 0 && c.vel.length >= 1, "player went 2 blocks higher: it launches at tick 213 instead of 216 (" + c.vel.length + " pushes by tick 214)");
}
// ---------- 3. the cases where it must NOT leap ----------
const noLeap = (name, setup) => { const dim = dimBase(), p = mkPlayer("n" + (++N), dim, 70, 0, 0); const c = mkCreeper(dim, 1, 64, 0, p); setup(dim, p, c); run(dim, p, c, 0, 40); ok(c.events.length === 0 && c.vel.length === 0, "no leap: " + name); };
noLeap("player inside its normal reach (2 above, next to it)", (d, p, c) => { p.location.y = 66; });
noLeap("player below it", (d, p, c) => { p.location.y = 60; });
noLeap("player outside the cylinder (5 blocks away sideways)", (d, p, c) => { c.location.x = 5; });
noLeap("another player is its target", (d, p, c) => { c.target = mkPlayer("other", d); });
noLeap("no target at all", (d, p, c) => { c.target = undefined; });
noLeap("no line of sight (a block in the ray)", (d, p, c) => { d.ray = { block: {} }; });
noLeap("too high for one fuse (30 blocks)", (d, p, c) => { p.location.y = 94; });
noLeap("the switch is off", (d, p, c) => { p.setDynamicProperty("qol:cfg", JSON.stringify({ creeperLeap: false })); });
{ const dim = dimBase(), p = mkPlayer("z1", dim, 70, 0, 0); const z = { id: "z", typeId: "minecraft:zombie", dimension: dim, location: { x: 1, y: 64, z: 0 }, isValid: true, triggerEvent() { throw new Error("no"); } }; dim.ents.push(z); CR.creeperTick(p, 0); ok(true, "other mobs are ignored (type filter)"); }
// a dead creeper is dropped and a leaving player clears its leaps
{ const dim = dimBase(), p = mkPlayer("d1", dim, 70, 0, 0); const c = mkCreeper(dim, 1, 64, 0, p); run(dim, p, c, 300, 301); c.isValid = false; run(dim, p, c, 302, 305); CR.creeperForget("d1"); ok(c.events.length === 1, "an exploded creeper just disappears from the list"); }

// ---------- 4. jockeys are vanilla, one hit point, fireproof ----------
const mkWorldDim = (opts = {}) => { const spawned = []; const dim = { id: "minecraft:overworld", spawned, getBlock({ x, y, z }) { const t = y <= 63 ? "minecraft:grass_block" : "minecraft:air"; return { typeId: t, isAir: t.endsWith("air"), isLiquid: false, isSolid: !t.endsWith("air"), location: { x, y, z } }; }, getTopmostBlock({ x, z }) { return this.getBlock({ x, y: 63, z }); },
  spawnEntity(id, loc) { if (opts.failBabyId && id.includes("<")) throw new Error("no such event"); const hp = { cur: id.includes("zombie") ? 20 : 4, setCurrentValue(v) { if (opts.noSet) throw new Error("refused"); this.cur = v; }, get currentValue() { return this.cur; } };
    const e = { typeId: id, location: loc, tags: new Set(), isValid: true, effects: [], events: [], damaged: [], riders: [], addTag(t) { this.tags.add(t); }, removeTag(t) { this.tags.delete(t); }, remove() { this.isValid = false; }, triggerEvent(n) { this.events.push(n); }, addEffect(n, d) { this.effects.push(n); }, applyDamage(d) { this.damaged.push(d); hp.cur -= d; },
      getComponent(n) { if (n === "minecraft:health") return hp; if (n === "minecraft:rideable") return { addRider: (r) => { this.riders.push(r); return true; } }; }, hp }; spawned.push(e); return e; }, getEntities: () => [] }; return dim; };
{ const dim = mkWorldDim(), p = mkPlayer("j1", dim, 64, 0, 0); p.dimension = dim; p.getRotation = () => ({ y: 0 }); p.getViewDirection = () => ({ x: 0, y: 0, z: 1 });
  const r = EV.spawnTestMob(p, "jockey"); const [z, ch] = [dim.spawned.find((e) => /zombie/.test(e.typeId)), dim.spawned.find((e) => e.typeId === "minecraft:chicken")];
  ok(z && ch && z.typeId === "minecraft:zombie<minecraft:as_baby>" && ch.typeId === "minecraft:chicken", "the jockey is a VANILLA baby zombie + a VANILLA chicken: " + dim.spawned.map((e) => e.typeId).join(" + "));
  ok(z.hp.cur === 1 && ch.hp.cur === 1, "both have ONE hit point (zombie 20 -> " + z.hp.cur + ", chicken 4 -> " + ch.hp.cur + ")");
  ok(z.tags.has("qol_event") && ch.tags.has("qol_event"), "both carry the event tag (the idiot meter counts them)");
  ok(z.effects.includes("fire_resistance") && ch.effects.includes("fire_resistance"), "both get fire resistance (the baby zombie would burn in the sun)");
  ok(ch.riders.includes(z), "the zombie rides the chicken");
}
{ const dim = mkWorldDim({ failBabyId: true, noSet: true }), p = mkPlayer("j2", dim, 64, 0, 0); p.getRotation = () => ({ y: 0 }); p.getViewDirection = () => ({ x: 0, y: 0, z: 1 });
  EV.spawnTestMob(p, "jockey"); const z = dim.spawned.find((e) => /zombie/.test(e.typeId));
  ok(z.typeId === "minecraft:zombie" && z.events.includes("minecraft:as_baby"), "if the spawn event is refused: plain zombie + triggerEvent as_baby");
  ok(z.hp.cur === 1 && z.damaged.length === 1 && z.damaged[0] === 19, "if setting the health is refused: it is hit for the difference (19) instead");
}
const evSrc = fs.readFileSync("./scripts/events.js", "utf8");
ok(!/qol:jockey_(rider|chicken)/.test(evSrc), "no custom jockey entity is referenced any more");
ok(EV.TEST_MOBS.every((m) => !!m.event) && EV.TEST_MOBS.find((m) => m.id === "jockey").event === "chicken_jockey" && EV.TEST_MOBS.find((m) => m.id === "worker").event === "my_antagonist", "every test mob belongs to an event");
// ---------- 5. the ant event is shelved ----------
ok(EV.eventShelved("my_antagonist") && !EV.eventShelved("chicken_jockey"), "my_antagonist is shelved, the jockey event is not");
{ const dim = mkWorldDim(), p = mkPlayer("s1", dim, 64, 0, 0); p.getRotation = () => ({ y: 0 }); const real = Math.random; Math.random = () => 0; let started = new Set();
  for (let t = 0; t < 60000; t += 100) { try { EV.eventsTick(p, t); } catch {} } Math.random = real;
  ok(!p.msgs.some((m) => /ANTAGONIST/i.test(m)), "60000 ticks of the scheduler never start the ant event");
}
// ---------- 6. the menu: one page per event ----------
const shown = []; globalThis.__shown = shown; const go = (text) => (form) => { const i = form.buttons.findIndex((b) => b.includes(text)); return { canceled: false, selection: i }; };
{ const dim = mkWorldDim(), p = mkPlayer("m1", dim, 64, 0, 0);
  globalThis.__answers = [go("Beta"), go("Events"), go("Random events"), go("My ANTagonist"), () => ({ canceled: true, cancelationReason: "UserClosed" })];
  MENU.openMenu(p); await tick(); await tick(); await tick(); await tick(); await tick(); await tick();
  const by = (t) => shown.find((s) => s.title === t);
  const root = shown[0], beta = by("Beta"), events = by("Events"), rnd = by("Random events"), ant = shown.find((s) => /ANTagonist/i.test(s.title));
  console.log("  Events:", JSON.stringify(events?.buttons.map((b) => b.split("\n")[0])));
  console.log("  Random events:", JSON.stringify(rnd?.buttons.map((b) => b.split("\n")[0])));
  console.log("  ant page:", JSON.stringify(ant?.buttons.map((b) => b.split("\n")[0])));
  ok(root.buttons.some((b) => b.startsWith("crazyst")), "the root menu has the crazyst entry (verbatim)");
  ok(beta && !beta.buttons.some((b) => /Anthill|pheromone|Ant items/i.test(b)), "the Beta page has no loose ant buttons");
  ok(events && ["Daily events", "Random events", "Coming soon"].every((n) => events.buttons.some((b) => b.startsWith(n))), "Events = Daily events + Random events + Coming soon");
  ok(rnd && rnd.buttons.filter((b) => /Chicken Jockey|ANTagonist/i.test(b)).length === 2 && !rnd.buttons.some((b) => /Worker ant/i.test(b)), "Random events lists one page per event, no loose mobs");
  ok(ant && ant.buttons.some((b) => /shelved/.test(b)) && ant.buttons.some((b) => /Anthill entrance/.test(b)) && ant.buttons.some((b) => /Worker ant/.test(b)) && ant.buttons.some((b) => /Trigger/.test(b)), "the ant page holds: shelved note, Trigger, its mobs, the anthill entrance and the ant items");
}
console.log(fails ? `\n${fails} FAILED` : "\nall passed");
