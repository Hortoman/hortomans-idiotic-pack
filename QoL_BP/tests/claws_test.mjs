// 2.31.0 (mock only): giants warn first, hunters stalk then leap, the chupacabra drinks; the files of all seven agree.
import { readFileSync, existsSync } from "node:fs";
import { world, system } from "@minecraft/server";
const C = await import("./scripts/claws.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
let list = [];
const dim = { id: "overworld", getEntities: () => list };
const p = { id: "p", typeId: "minecraft:player", dimension: dim, location: { x: 0, y: 64, z: 0 }, getGameMode: () => "survival" };
world.getAllPlayers = () => [p];
const beast = (typeId, x) => ({ id: typeId + x, typeId, isValid: true, dimension: dim, location: { x, y: 64, z: 0 }, events: [], props: {},
  triggerEvent(e) { this.events.push(e); }, setProperty(k, v) { this.props[k] = v; }, setRotation() {}, applyImpulse(v) { this.shove = v; } });
const g = beast("qol:therizinosaurus", 10); list = [g];
C.clawStep(); ok(g.events.at(-1) === "qol:watch" && g.props["qol:strike"] === true && !g.shove, "a giant rears up first");
system.currentTick += C.WARNING + 1; C.clawStep(); ok(g.events.at(-1) === "qol:pounce", "still there: it comes");
const h = beast("qol:maip", 20); list = [h];
C.clawStep(); ok(h.events.at(-1) === "qol:stalk", "a hunter stalks from far");
h.location.x = 7; system.currentTick += 5; C.clawStep(); ok(h.events.at(-1) === "qol:pounce" && h.shove.x < -1, "then leaps");
const c = beast("qol:chupacabra", 7); list = [c]; system.currentTick += 5; C.clawStep(); ok(c.shove.y === 0.7, "the chupacabra leaps high");
let hp = 10; c.getComponent = () => ({ effectiveMax: 30, get currentValue() { return hp; }, setCurrentValue(v) { hp = v; } });
C.onHurt({ hurtEntity: { typeId: "minecraft:sheep" }, damageSource: { damagingEntity: c, cause: "entityAttack" } }); ok(hp === 10 + C.DRAIN, "it heals from what it bites");
const REPLACED_SPAWN = { therizinosaurus: "look_therizinosaurus_canon", baryonyx: "look_baryonyx_concept" };
for (const id of ["chupacabra", ...C.GIANTS.map((s) => s.slice(4)), ...C.HUNTERS.map((s) => s.slice(4))]) {
  const e = rd(`${BP}/entities/${id}.json`)["minecraft:entity"], d = rd(`${RP}/entity/${id}.entity.json`)["minecraft:client_entity"].description;
  const spawnId = REPLACED_SPAWN[id] ?? id;
  ok(Object.values(d.textures).every((t) => existsSync(`${RP}/${t}.png`)) && ["a", "b", "c"].every((k) => existsSync(`${RP}/models/entity/${id}_${k}.geo.json`)) && !!e.component_groups["qol:v2"] && existsSync(`${BP}/spawn_rules/${spawnId}.json`), `${id}: three colours, files there (spawn: ${spawnId})`);
}
// The wild Therizinosaurus of today: it starts nothing, warns three seconds, and cuts when its claws come down.
{
  list = []; system.currentTick = 20000; const due = []; system.runTimeout = (f, n = 1) => { due.push([system.currentTick + n, f]); };
  const wait = (n) => { for (let i = 0; i < n; i++) { system.currentTick++; for (const d of due.splice(0)) if (d[0] <= system.currentTick) d[1](); else due.push(d); if (system.currentTick % 5 === 0) C.kingStep(); } };
  const ent = rd(`${BP}/entities/look_therizinosaurus_canon.json`)["minecraft:entity"], moves = Object.values(rd(`${RP}/animation_controllers/look_therizinosaurus_canon.animation_controllers.json`).animation_controllers)[0].states, clips = rd(`${RP}/animations/look_therizinosaurus_canon.animation.json`).animations;
  let hp = 20, mode = "survival", took = [], pushed = 0; p.location = { x: 0, y: 64, z: 0 }; p.isValid = true; p.getGameMode = () => mode; p.getComponent = () => ({ currentValue: hp }); p.applyDamage = (n, o) => { took.push([system.currentTick, n, o.damagingEntity.id]); };
  const king = (id, x, tags = []) => ({ ...beast(C.KING, x), id, tags, props: { "qol:look_move": 0 }, yaw: 0, groups: new Set(["qol:roam"]), getTags() { return this.tags; }, getProperty(k) { return this.props[k]; }, setRotation(r) { this.yaw = r.y; }, getRotation() { return { x: 0, y: this.yaw }; }, getComponent: () => ({ currentValue: 90 }),
    triggerEvent(e) { this.events.push(e); const a = ent.events[e]; for (const g of a.remove.component_groups) this.groups.delete(g); for (const g of a.add.component_groups) { if (!ent.component_groups[g]) throw new Error(g); this.groups.add(g); } for (const [k, v] of Object.entries(a.set_property ?? {})) this.props[k] = v; } });
  dim.getEntities = (q) => list.filter((m) => m.typeId === q.type && Math.hypot(m.location.x - q.location.x, m.location.z - q.location.z) <= q.maxDistance);
  const plays = (m) => { const n = m.props["qol:look_move"]; return n ? moves[`m${n}`].animations[0] : "calm"; }, only = (m, ...g) => m.groups.size === g.length && g.every((x) => m.groups.has(x));
  ok(ent.components["minecraft:health"].max === 90 && [ent.components, ...Object.values(ent.component_groups)].every((g) => !g["minecraft:attack"]?.damage), "king: 90 health, and only the script lands its blow");
  ok(ent.component_groups["qol:chase"]["minecraft:follow_range"].value >= C.KING_LEASH && ent.component_groups["qol:chase"]["minecraft:behavior.melee_box_attack"], "king: it finds its way to you from as far as it stays angry");
  ok(["qol:hold", "qol:chase"].every((g) => ent.component_groups[g]["minecraft:timer"].time_down_event.event === "qol:calm") && ent.component_groups["qol:chase"]["minecraft:timer"].time * 20 > C.KING_TIRED && ent.component_groups["qol:hold"]["minecraft:timer"].time * 20 > C.KING_SNUB, "king: left alone by a server that stopped, it calms by its own clock");
  ok(["run", "warn", "attack", "snub"].every((c, i) => moves[`m${[C.KING_MOVE.run, C.KING_MOVE.warn, C.KING_MOVE.blow, C.KING_MOVE.snub][i]}`].animations[0] === c) && Math.round(clips["animation.qol_look_therizinosaurus_canon.attack"].animation_length * 20) === C.KING_BLOW, "king: the numbers name the right clips");
  const k = king("k1", 20); list = [k]; wait(100); ok(!k.events.length && plays(k) === "calm", "king: from far it goes its own way");
  k.location.x = 12; wait(20); ok(plays(k) === "warn" && only(k, "qol:hold"), "king: you come near, it stands and warns");
  wait(30); k.props["qol:look_move"] = 3; wait(5); ok(plays(k) === "warn", "king: a tap does not change what it means");
  k.location.x = 16; wait(5); ok(plays(k) === "snub", "king: you step back, it turns its face away"); wait(C.KING_SNUB + 5); ok(plays(k) === "calm" && only(k, "qol:roam") && !took.length, "king: then it strolls again, and nobody was hurt");
  k.location.x = 12; wait(20); wait(C.WARNING - 10); ok(plays(k) === "warn", "king: three seconds are three seconds"); wait(15); ok(only(k, "qol:chase", "qol:chase_player"), "king: you stayed, it comes");
  k.location.x = 3; wait(5); const at = system.currentTick - system.currentTick % 5; ok(plays(k) === "attack" && !took.length && only(k, "qol:hold"), "king: at arm's length it stands and strikes, and touching it does not hurt");
  wait(70); ok(took.length === 1 && took[0][1] === 14 && took[0][0] - at >= C.KING_CUTS[0] - 5 && took[0][0] - at <= C.KING_CUTS[0] + 1, "king: one blow of 14 when the claws come down, not two");
  took = []; wait(15); p.location.x = -4; wait(75); ok(!took.length, "king: stepping out in time saves you");
  p.location.x = -40; wait(10); ok(plays(k) === "snub", "king: you are gone, it lets you go"); wait(C.KING_SNUB + 5); ok(plays(k) === "calm", "king: calm again");
  p.location.x = -20; wait(5); C.onHurt({ hurtEntity: k, damageSource: { damagingEntity: p, cause: "projectile" } }); ok(only(k, "qol:chase", "qol:chase_player"), "king: hit without warning, it comes at once");
  wait(C.KING_TIRED + 5); ok(plays(k) === "snub", "king: one it cannot reach tires it");
  const wolf = { id: "w", typeId: "minecraft:wolf", isValid: true, dimension: dim, location: { x: 30, y: 64, z: 0 }, getComponent: () => ({ currentValue: 8 }), applyDamage(n) { took.push(["wolf", n]); } }, k2 = king("k2", 32); list = [k2];
  C.onHurt({ hurtEntity: k2, damageSource: { damagingEntity: wolf, cause: "entityAttack" } }); ok(only(k2, "qol:chase"), "king: against a beast it does not turn on you"); took = []; wait(60); ok(took.length === 1 && took[0][0] === "wolf", "king: and the beast gets the blow");
  const heard = []; dim.playSound = (id) => heard.push(id); const k5 = king("k5", 25); list = [k5]; for (let i = 0; i < 3; i++) C.onHurt({ hurtEntity: k5, damageSource: { cause: "fire" } }); ok(heard.length === 1 && !k5.events.length, "king: it cries out once, not at every tick of a fire, and blames nobody");
  const names = rd(`${RP}/sounds/sound_definitions.json`).sound_definitions, look = rd(`${RP}/entity/look_therizinosaurus_canon.entity.json`)["minecraft:client_entity"].description.sound_effects, cues = Object.entries(clips).flatMap(([n, a]) => Object.values(a.sound_effects ?? {}).map((s) => [n.split(".").pop(), s.effect]));
  ok(cues.map((q) => q.join()).sort().join(" ") === "idle,calm snub,snub soft,soft warn,warn" && [...cues.map(([, e]) => look[e]), heard[0]].every((n) => names[n]?.sounds.every((s) => existsSync(`${RP}/${s.name}.ogg`))), "king: five calls, each with its clip and its file");
  mode = "creative"; const k3 = king("k3", -10); list = [k3]; wait(80); C.onHurt({ hurtEntity: k3, damageSource: { damagingEntity: p, cause: "entityAttack" } }); ok(!k3.events.length, "king: it does not mind who builds"); mode = "survival";
  const k4 = king("k4", -10, ["qolzoo_calm"]); list = [k4]; wait(80); C.onHurt({ hurtEntity: k4, damageSource: { damagingEntity: p, cause: "entityAttack" } }); ok(!k4.events.length, "king: one of the zoo stays an exhibit");
}
