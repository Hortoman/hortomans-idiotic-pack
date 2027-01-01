// The fight of the wild Therizinosaurus (claws.js): it starts nothing, warns, runs at you and shoves you away; the heavy blow is for who stays; a real window after it, and sometimes a quick slap for who comes straight back; slower uphill; nobody dies of one blow.
import { readFileSync, existsSync } from "node:fs";
import { world, system } from "@minecraft/server";
const C = await import("./scripts/claws.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8"));
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };
const ent = rd(`${BP}/entities/look_therizinosaurus_canon.json`)["minecraft:entity"], G = ent.component_groups, moves = Object.values(rd(`${RP}/animation_controllers/look_therizinosaurus_canon.animation_controllers.json`).animation_controllers)[0].states, clips = rd(`${RP}/animations/look_therizinosaurus_canon.animation.json`).animations;
const clip = (n) => clips[`animation.qol_look_therizinosaurus_canon.${n}`];

// ---- a small land with the pace of the game: the king goes at what his groups say (measured on the official server: 4.95 blocks a second at .34, 7.4 at .42), a player at 5.6 running and, uphill, at what his jumps allow
const PACE = (m) => 4.95 * (m / 0.34) ** 1.903;
let level = "Normal", hill = 0, list = [], floor = () => "minecraft:podzol"; const due = [], heard = [];
world.getDifficulty = () => level; system.runTimeout = (f, n = 1) => { due.push([system.currentTick + n, f]); };
const high = (x) => (hill ? 64 + Math.floor(Math.max(0, x) / hill) : 64);
const dim = { id: "overworld", playSound: (id) => heard.push(id), getEntities: (q) => list.filter((m) => m.typeId === q.type && Math.hypot(m.location.x - q.location.x, m.location.z - q.location.z) <= q.maxDistance),
  getBlock: ({ x, y, z }) => ({ typeId: y < high(x) ? floor(x, y, z) : "minecraft:air" }) };
/** The game's own sum for the blow of a mob. */
const taken = (n) => (level === "Easy" ? Math.min(n / 2 + 1, n) : level === "Hard" ? n * 1.5 : n);
const person = (id, x = 0) => ({ id, typeId: "minecraft:player", isValid: true, dimension: dim, location: { x, y: high(x), z: 0 }, hp: 20, mode: "survival", took: [], pushes: [], v: { x: 0, z: 0 }, getGameMode() { return this.mode; }, getComponent() { return { currentValue: this.hp }; },
  applyDamage(n, o) { const t = taken(n); this.hp = Math.max(0, this.hp - t); this.took.push({ at: system.currentTick, took: +t.toFixed(3), by: o.damagingEntity.id, clip: o.damagingEntity.props["qol:look_move"] }); },
  applyKnockback(v, up) { this.pushes.push({ v, up }); this.air = { x: v.x, z: v.z, up, y: 0 }; } });
const king = (id, x, tags = []) => ({ id, typeId: C.KING, isValid: true, dimension: dim, location: { x, y: high(x), z: 0 }, events: [], tags, props: { "qol:look_move": 0 }, yaw: 90, groups: new Set(["qol:roam"]), hasTag(t) { return this.tags.includes(t); }, getTags() { return this.tags; }, getProperty(k) { return this.props[k]; }, setProperty(k, v) { this.props[k] = v; }, setRotation(r) { this.yaw = r.y; }, getRotation() { return { x: 0, y: this.yaw }; }, getComponent: () => ({ currentValue: 90 }),
  triggerEvent(e) { this.events.push(e); const a = ent.events[e]; for (const g of a.remove.component_groups) this.groups.delete(g); for (const g of a.add.component_groups) { if (!G[g]) throw new Error(g); this.groups.add(g); } for (const [k, v] of Object.entries(a.set_property ?? {})) this.props[k] = v; } });
const pace = (k) => { const of = [...k.groups].filter((g) => G[g]["minecraft:movement"]); if (of.length !== 1) throw new Error(`paces at once: ${of}`); return G[of[0]]["minecraft:movement"].value; };
let p = person("p"), foe = p, still = true; world.getAllPlayers = () => [p];
const go = (e, dx, dz, n) => { const d = Math.hypot(dx, dz) || 1; e.location.x += (dx / d) * n; e.location.z += (dz / d) * n; e.location.y = high(e.location.x); };
function tick(act) {
  system.currentTick++;
  if (p.air) { p.location.x += p.air.x; p.location.z += p.air.z; p.air.y += p.air.up; p.air.up = (p.air.up - 0.08) * 0.98; p.air.x *= 0.91; p.air.z *= 0.91; if (p.air.y <= 0) p.air = undefined; } else act?.();
  for (const m of list) if (!still && m.groups.has("qol:chase")) { const dx = foe.location.x - m.location.x, dz = foe.location.z - m.location.z; if (Math.hypot(dx, dz) > 1.5) go(m, dx, dz, PACE(pace(m)) / 20); m.yaw = Math.atan2(-dx, dz) * 180 / Math.PI; }
  for (const d of due.splice(0)) if (d[0] <= system.currentTick) d[1](); else due.push(d);
  if (system.currentTick % 5 === 0) C.kingStep();
}
const wait = (n, act) => { for (let i = 0; i < n; i++) tick(act); }, until = (f, most = 2000, act) => { let n = 0; while (!f() && n++ < most) tick(act); return n < most; };
const fresh = (x, tags) => { for (const m of list) m.isValid = false; system.currentTick += 1000; C.kingStep(); due.length = 0; heard.length = 0; p = foe = person("p"); world.getAllPlayers = () => [p]; still = true; hill = 0; level = "Normal"; floor = () => "minecraft:podzol"; const k = king(`k${system.currentTick}`, x, tags); list = [k]; return k; };
const plays = (m) => { const n = m.props["qol:look_move"]; return n ? moves[`m${n}`].animations[0] : "calm"; }, only = (m, ...g) => m.groups.size === g.length && g.every((x) => m.groups.has(x)), state = (m) => C.kingState(m.id);
const hit = (m, by = p) => C.onHurt({ hurtEntity: m, damageSource: { damagingEntity: by, cause: "entityAttack" } });
const luck = Math.random, dice = (n) => { Math.random = n === undefined ? luck : () => n; };

// ---- its files
ok(ent.components["minecraft:health"].max === 90 && [ent.components, ...Object.values(G)].every((g) => !g["minecraft:attack"]?.damage), "90 health, and only the script lands its blows");
ok(G["qol:chase"]["minecraft:follow_range"].value >= C.KING_LEASH && G["qol:chase"]["minecraft:behavior.melee_box_attack"], "it finds its way to you from as far as it stays angry");
ok(["qol:hold", "qol:chase"].every((g) => G[g]["minecraft:timer"].time_down_event.event === "qol:calm") && G["qol:chase"]["minecraft:timer"].time * 20 > C.KING_TIRED && G["qol:hold"]["minecraft:timer"].time * 20 > Math.max(C.KING_SNUB, C.KING_BLOW + 2 * C.KING_SPENT + C.KING_SLAP), "left alone by a server that stopped, it calms by its own clock, and never before its time");
ok(["run", "warn", "attack", "slash", "snub"].every((c, i) => moves[`m${[C.KING_MOVE.run, C.KING_MOVE.warn, C.KING_MOVE.blow, C.KING_MOVE.slap, C.KING_MOVE.snub][i]}`].animations[0] === c) && Math.round(clip("attack").animation_length * 20) === C.KING_BLOW && Math.round(clip("slash").animation_length * 20) === C.KING_SLAP, "the numbers name the right clips, and last as long");
const flat = PACE(G["qol:flat"]["minecraft:movement"].value), up = PACE(G["qol:hill"]["minecraft:movement"].value);
ok(flat > 5.61 * 1.03 && flat < 5.61 * 1.15, `on the flat a little faster than a player who runs: ${flat.toFixed(2)} blocks a second against 5.61`);
ok(up < 2.2 * 0.8, `uphill clearly slower than one who climbs a block at a time: ${up.toFixed(2)} against 2.2`);
ok(Math.abs(Number(clip("run").anim_time_update.match(/ground_speed \* ([\d.]+)/)?.[1]) * 4.36 - clip("run").animation_length) < 0.001 && clip("run").anim_time_update.includes(": 1.0"), "the stride goes by the ground covered, and by the clock when it is only shown");

// ---- it starts nothing
{ const k = fresh(20); wait(100); ok(!k.events.length, "from far it goes its own way");
  k.location.x = 12; wait(20); ok(plays(k) === "warn" && only(k, "qol:hold"), "you come near, it stands and warns");
  wait(30); k.props["qol:look_move"] = 3; wait(5); ok(plays(k) === "warn", "a tap does not change what it means");
  k.location.x = 16; wait(5); ok(plays(k) === "snub", "you step back, it turns its face away"); wait(C.KING_SNUB + 5); ok(plays(k) === "calm" && only(k, "qol:roam") && !p.took.length, "then it strolls again, and nobody was hurt"); }
{ const k = fresh(-10); p.mode = "creative"; wait(80); hit(k); ok(!k.events.length, "it does not mind who builds"); }
{ const k = fresh(-10, ["qolzoo_calm"]); wait(80); hit(k); ok(!k.events.length, "one of the zoo stays an exhibit"); const q = fresh(-10, ["qolzoo_lab", "qolzoo_wild"]); wait(20); ok(plays(q) === "warn", "but the one the lab lets loose is as in the wild"); }

// ---- first it wants you gone
{ const k = fresh(12); still = false; wait(20); wait(C.WARNING - 15); ok(plays(k) === "warn", "three seconds are three seconds"); ok(until(() => state(k) === "angry", 30) && plays(k) === "run" && only(k, "qol:chase", "qol:chase_player", "qol:flat"), "you stayed: it runs at you");
  ok(until(() => p.took.length, 100) && p.took[0].took <= 2 && p.pushes.length === 1 && p.hp >= 18, `the first contact takes a heart at most: ${p.took[0]?.took / 2}`);
  ok(p.pushes[0].v.x < -0.9 && p.pushes[0].up <= 0.42 && plays(k) === "warn" && only(k, "qol:hold"), "it pushes you away from it, in a low arc no fall can hurt, and stands there with its claws up");
  wait(20); const d = Math.hypot(p.location.x - k.location.x, p.location.z); ok(d > 7 && d < 14, `you land ${d.toFixed(1)} blocks away`);
  const from = p.location.x; wait(50, () => go(p, -1, 0, 0.28)); ok(state(k) === "snub" && p.took.length === 1, `run, and it lets you go: ${(from - p.location.x).toFixed(0)} blocks later`); }
{ const k = fresh(12); still = false; until(() => p.took.length); wait(C.KING_ROOM - 10); ok(state(k) === "stand", "it gives you three seconds to leave"); ok(until(() => state(k) === "blow", 200), "who is still there gets the heavy blow"); const at = system.currentTick; wait(C.KING_BLOW - 5);
  ok(p.took.length === 2 && p.took[1].took === 10 && p.took[1].at - at >= C.KING_CUTS[0] - 1 && p.took[1].at - at <= C.KING_CUTS[0] + 1, "one blow when the claws come down, not two"); }
{ const k = fresh(2.5); hit(k); wait(5); ok(state(k) === "angry" && !p.took.length, "hit without warning, it comes at once"); until(() => p.took.length); ok(p.took[0].took <= 2 && p.pushes.length === 1, "and still shoves first"); wait(25); p.air = undefined; p.location.x = k.location.x - 3; hit(k); until(() => state(k) === "blow", 30); ok(state(k) === "blow", "keep hitting, and the heavy blow comes without more ado"); }
{ const k = fresh(2.5); floor = (x) => (x < -4 ? "minecraft:air" : "minecraft:podzol"); hit(k); until(() => p.took.length); ok(Math.hypot(p.pushes[0].v.x, p.pushes[0].v.z) <= 0.31, "with a drop behind you it only nudges"); const q = fresh(2.5); floor = (x) => (x < -4 ? "minecraft:lava" : "minecraft:podzol"); hit(q); until(() => p.took.length); ok(Math.hypot(p.pushes[0].v.x, p.pushes[0].v.z) <= 0.31, "nor does it throw you into lava"); }
{ fresh(2.5); ok(C.onHurt && !p.pushes.length, "nothing is left of the scene before"); }

// ---- stepping out, and the slap
const blown = (x = 2.5) => { const k = fresh(x); hit(k); until(() => p.took.length); p.air = undefined; p.took = []; p.location.x = k.location.x - 3; wait(20); hit(k); until(() => state(k) === "blow", 40); return k; };
{ const k = blown(); wait(20); p.location.x = k.location.x - 6; wait(50); ok(!p.took.length, "stepping out in time saves you"); wait(10); ok(state(k) === "spent" && only(k, "qol:hold"), "after the blow it is spent for a moment"); wait(C.KING_SPENT - 10); ok(!p.took.length && state(k) === "spent", "two seconds and more to get away"); p.location.x = k.location.x - 20; wait(15); ok(state(k) === "snub", "gone by then, it lets you go"); }
{ dice(0); const k = blown(); wait(20); p.location.x = k.location.x - 6; wait(45); p.location.x = k.location.x - 3; ok(until(() => state(k) === "slap", 10) && plays(k) === "slash", "straight back before its face: the quick slap"); const at = system.currentTick; until(() => p.took.length, 30);
  ok(p.took[0].took === 1 && p.took[0].at - at >= 9, `half a heart, half a second after its first sign: ${p.took[0]?.at - at} ticks`); const n = p.took.length; p.location.x = k.location.x - 6; wait(25); p.location.x = k.location.x - 3; wait(20); ok(p.took.length === n, "one slap for each blow, no more"); }
{ dice(0); const k = blown(); wait(20); p.location.x = k.location.x - 6; wait(45); p.location.x = k.location.x - 3; until(() => state(k) === "slap", 10); p.location.x = k.location.x - 7; wait(C.KING_SLAP); ok(!p.took.length, "who sees it and steps back is not touched"); }
{ dice(0); const k = blown(); wait(20); p.location.x = k.location.x - 6; wait(45); p.location.x = k.location.x + 3; wait(20); ok(state(k) !== "slap", "from behind there is none"); }
{ dice(0); const k = blown(); wait(60); ok(state(k) === "blow", "nor for who never left"); }
{ let n = 0; dice(); for (let i = 0; i < 200; i++) { const k = blown(); wait(20); p.location.x = k.location.x - 6; wait(45); p.location.x = k.location.x - 3; if (until(() => state(k) === "slap", 10)) n++; } ok(n > 60 && n < 140, `sometimes, not every time: ${n} of 200`); }

// ---- the land
{ const k = fresh(-10); still = false; hill = 1; p.location = { x: 12, y: high(12), z: 0 }; hit(k); wait(20); ok(k.groups.has("qol:flat"), "on the flat at its full pace"); let near = 99; const act = () => { go(p, 1, 0, 2.2 / 20); near = Math.min(near, p.location.x - k.location.x); }; until(() => k.groups.has("qol:hill"), 100, act); ok(k.location.y >= 66 && k.location.y <= 68, `two or three steps up it gets heavy: y ${k.location.y - 64}`); const gap = p.location.x - k.location.x; wait(60, act); ok(p.location.x - k.location.x > gap + 1.5, `and you leave it behind: ${gap.toFixed(1)} blocks, three seconds later ${(p.location.x - k.location.x).toFixed(1)}`);
  hill = 0; until(() => k.groups.has("qol:flat"), 100, act); ok(k.groups.has("qol:flat") && !k.groups.has("qol:hill"), "on level ground again it gets its pace back"); }
{ const k = fresh(-10); still = false; const jump = high; hit(k); p.location.x = 30; let slow = 0; const y = () => { k.location.y = 64 + (Math.floor(k.location.x / 7) & 1); }; wait(60, () => { y(); if (k.groups.has("qol:hill")) slow++; }); ok(!slow, "one step in the way is no hill"); void jump; }
{ const k = fresh(-14); still = false; hit(k); let caught = false; wait(C.KING_TIRED + 20, () => { go(p, 1, 0, 5.61 / 20); caught ||= p.took.length > 0; }); ok(!caught && state(k) !== "angry", "with a good start you get away on the flat too: it tires"); const q = fresh(-3.5); still = false; hit(q); wait(200, () => go(p, 1, 0, 5.61 / 20)); ok(p.took.length === 1, "with a short one it catches you"); }

// ---- others
{ const k = fresh(32); p.location.x = -20; const wolf = foe = { id: "w", typeId: "minecraft:wolf", isValid: true, dimension: dim, location: { x: 30, y: 64, z: 0 }, getComponent: () => ({ currentValue: 8 }), took: [], applyDamage(n) { this.took.push(n); } }; hit(k, wolf); ok(only(k, "qol:chase", "qol:flat"), "against a beast it does not turn on you"); wait(60); ok(wolf.took.join() === String(C.KING_DAMAGE), "and the beast gets the blow at once, no shove"); }
{ const k = fresh(25); for (let i = 0; i < 3; i++) C.onHurt({ hurtEntity: k, damageSource: { cause: "fire" } }); ok(heard.length === 1 && !k.events.length, "it cries out once, not at every tick of a fire, and blames nobody");
  const names = rd(`${RP}/sounds/sound_definitions.json`).sound_definitions, look = rd(`${RP}/entity/look_therizinosaurus_canon.entity.json`)["minecraft:client_entity"].description.sound_effects, cues = Object.entries(clips).flatMap(([n, a]) => Object.values(a.sound_effects ?? {}).map((s) => [n.split(".").pop(), s.effect]));
  ok(cues.map((q) => q.join()).sort().join(" ") === "idle,calm snub,snub soft,soft warn,warn" && [...cues.map(([, e]) => look[e]), heard[0]].every((n) => names[n]?.sounds.every((s) => existsSync(`${RP}/${s.name}.ogg`))), "five calls, each with its clip and its file"); }
{ const k = fresh(2.5); hit(k); until(() => p.took.length); wait(C.KING_ROOM + 5); p.location.x = -200; wait(5); ok(state(k) === "snub", "gone too far: it gives up"); }

{ const k = fresh(2.5); k.nameTag = "██ 87/90"; k.tags.push("qol_bar"); const own = { "qol:orig": "" }; k.getDynamicProperty = (n) => own[n]; k.setDynamicProperty = (n, v) => { own[n] = v; }; k.removeTag = (t) => { k.tags = k.tags.filter((x) => x !== t); }; let read; const was = p.applyDamage; p.applyDamage = function (n, o) { read ??= o.damagingEntity.nameTag; was.call(this, n, o); };
  hit(k); until(() => p.took.length); ok(read === "", "when a blow lands the animal carries its own name, not its bar"); }

// ---- three hundred fights, on each difficulty a hundred: he stands, he hits and stays, he hits and steps back
for (const now of ["Easy", "Normal", "Hard"]) {
  let first = 0, blow = 0, slap = 0, dead = 0, slaps = 0, blows = 0;
  for (let i = 0; i < 100; i++) {
    const k = fresh(4 + Math.random() * 9); still = false; level = now; const style = i % 3; let n = 0;
    for (let t = 0; t < 900 && p.hp > 0; t++) tick(() => { const d = p.location.x - k.location.x; if (++n % 12 === 0 && Math.abs(d) < 4 && style) hit(k); if (style === 2) { const out = state(k) === "blow" && Math.abs(d) < 7; go(p, out ? Math.sign(d) || 1 : Math.abs(d) > 3 ? -d : 0, 0, out || Math.abs(d) > 3 ? 0.25 : 0); } });
    for (const [j, x] of p.took.entries()) { if (!j) { first = Math.max(first, x.took); if (x.took >= 20) dead++; } if (x.clip === C.KING_MOVE.blow) { blow = Math.max(blow, x.took); blows++; } if (x.clip === C.KING_MOVE.slap) { slap = Math.max(slap, x.took); slaps++; } }
  }
  ok(!dead && first <= 2 && blow === C.KING_TAKES.blow[now] && blow < 20 && slap === 1, `${now}: first contact ${first / 2} hearts at most, heavy blow ${blow / 2} (${blows} of them), slap ${slap / 2} (${slaps}): none kills from full health`);
}
console.log(bad ? `\n${bad} FAILED` : "\nall passed");
