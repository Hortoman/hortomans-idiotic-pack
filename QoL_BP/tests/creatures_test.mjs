// 2.5.0: aliens, tree lurker, lasers, idiots (files + logic on a fake world). Run: sh tests/run_tests.sh creatures_test.mjs  (from QoL_BP)
import fs from "fs";
import { world, system } from "@minecraft/server";
const BP = process.env.BP ?? "../../QoL_BP", RP = process.env.RP ?? "../../QoL_RP";
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const find = (rel) => { for (const base of [process.cwd() + "/../..", process.cwd() + "/.."]) { if (fs.existsSync(`${base}/QoL_BP/${rel}`)) return `${base}/QoL_BP/${rel}`; } return null; };
const root = (() => { for (const b of [process.cwd() + "/../..", process.cwd() + "/..", process.env.PACK_ROOT ?? ""]) if (b && fs.existsSync(b + "/QoL_BP/manifest.json")) return b; return process.env.PACK_ROOT; })();
const J = (p) => JSON.parse(fs.readFileSync(p, "utf8"));
if (root) {
  const BPd = root + "/QoL_BP", RPd = root + "/QoL_RP";
  // Seconds, named by the file's format: {min, max} from 1.26, {range_min, range_max} before. With a bare number a 1.26 file is dropped whole.
  const odd = [];
  for (const f of fs.readdirSync(`${BPd}/entities`)) {
    const file = J(`${BPd}/entities/${f}`), late = file.format_version.split(".").map(Number)[1] >= 26, low = late ? "min" : "range_min", high = late ? "max" : "range_max";
    const walk = (o) => { if (!o || typeof o !== "object") return; for (const [k, v] of Object.entries(o)) { const t = k === "minecraft:behavior.nearest_attackable_target" ? v.attack_interval : undefined; if (t !== undefined && !(t[low] >= 0 && t[high] >= t[low])) odd.push(f); walk(v); } };
    walk(file);
  }
  ok(!odd.length, `attack_interval of nearest_attackable_target is written as the file's format wants it: ${odd.join(", ") || "all"}`);
  // From 1.26 "breeds_with" names the mate as a key, and what is born is in "minecraft:offspring". The old form is refused, and nothing is born.
  const barren = [];
  for (const f of fs.readdirSync(`${BPd}/entities`)) {
    const file = J(`${BPd}/entities/${f}`), e = file["minecraft:entity"], late = file.format_version.split(".").map(Number)[1] >= 26;
    for (const g of [e.components ?? {}, ...Object.values(e.component_groups ?? {})]) {
      const w = g["minecraft:breedable"]?.breeds_with;
      if (w && (late ? w.mate_type || !Object.keys(w).every((m) => e.components["minecraft:offspring"]?.offspring_pairs?.[m]) : !w.mate_type)) barren.push(f);
    }
  }
  ok(!barren.length, "breeding is written the way each file's format wants" + (barren.length ? ": " + barren : ""));
  // The game refuses a whole number whose range does not grow, and then drops every property of that animal.
  const flat = fs.readdirSync(`${BPd}/entities`).filter((f) => Object.values(J(`${BPd}/entities/${f}`)["minecraft:entity"].description.properties ?? {}).some((v) => v.range && !(v.range[1] > v.range[0])));
  ok(!flat.length, "every property has a range that grows " + flat.join(", "));
  const locked = fs.readdirSync(`${BPd}/recipes`).filter((f) => { const file = J(`${BPd}/recipes/${f}`), r = Object.values(file).find((v) => typeof v === "object"); return file.format_version.split(".").map(Number)[1] >= 20 && r.unlock?.context !== "AlwaysUnlocked"; });
  ok(!locked.length, "every recipe from 1.20 on is unlocked with an object, not a list" + (locked.length ? ": " + locked : ""));
  for (const n of ["alien_gun", "alien_dome", "alien_cat", "tree_lurker", "devils_horse", "idiot", "laser_red", "laser_green", "laser_blue"]) {
    const bp = J(`${BPd}/entities/${n}.json`)["minecraft:entity"], ce = J(`${RPd}/entity/${n}.entity.json`)["minecraft:client_entity"].description;
    ok(bp.description.identifier === `qol:${n}` && ce.identifier === `qol:${n}`, `${n}: same identifier in BP and RP`);
    ok(fs.existsSync(`${RPd}/${ce.textures.default}.png`), `${n}: texture exists`);
    const geoId = ce.geometry.default; const geoFile = fs.readdirSync(`${RPd}/models/entity`).map((f) => J(`${RPd}/models/entity/${f}`)).find((g) => g["minecraft:geometry"]?.[0].description.identifier === geoId);
    ok(!!geoFile, `${n}: geometry ${geoId} exists`);
  }
  for (const c of ["red", "green", "blue"]) {
    const p = J(`${BPd}/entities/laser_${c}.json`)["minecraft:entity"].components["minecraft:projectile"];
    ok(p.gravity === 0 && p.power >= 4 && p.on_hit.impact_damage.damage > 0 && !!p.on_hit.remove_on_hit, `laser_${c}: no gravity, fast, damages, removed on hit`);
    ok(!fs.existsSync(`${RPd}/particles/qol_laser_trail_${c}.json`) && J(`${RPd}/entity/laser_${c}.entity.json`)["minecraft:client_entity"].description.scripts.scale === "0.0", `laser_${c}: no particle trail, the arrow is invisible`);
  }
  const al = J(`${BPd}/entities/alien_gun.json`)["minecraft:entity"];
  ok(al.components["minecraft:shooter"].def === "qol:laser_red" && !!al.components["minecraft:behavior.ranged_attack"] && !!al.events["qol:jam"] && !!al.component_groups["qol:jammed"]["minecraft:explode"], "alien_gun: shoots red, can jam and explode");
  for (const n of ["alien_dome", "alien_cat"]) { const c = J(`${BPd}/entities/${n}.json`)["minecraft:entity"].components; ok(!c["minecraft:shooter"] && !!c["minecraft:attack"] && !!c["minecraft:behavior.melee_attack"], `${n}: MELEE only (no lasers)`); }
  for (const n of ["tree_lurker", "devils_horse"]) { const c = J(`${BPd}/entities/${n}.json`)["minecraft:entity"].components; ok(c["minecraft:attack"].damage > 0 && !!c["minecraft:behavior.melee_attack"] && !!c["minecraft:behavior.nearest_attackable_target"] && c["minecraft:knockback_resistance"].value === 1, `${n}: hostile melee, cannot be shoved`); }
  ok(!!J(`${BPd}/entities/devils_horse.json`)["minecraft:entity"].components["minecraft:movement.hover"], "devils_horse flies (hover movement)");
  const la = J(`${RPd}/animations/qol_laser.animation.json`).animations["animation.qol_laser.move"].bones.body.rotation;
  ok(la[1] === "-query.target_y_rotation" && /target_x_rotation/.test(la[0]), "laser animation uses the real arrow's rotation expressions");
  const ls = J(`${RPd}/models/entity/qol_laser.geo.json`)["minecraft:geometry"][0].bones[0].cubes[0];
  ok(ls.size[2] >= 32 && ls.size[0] >= 2, "laser shaft is long and thick enough to see (" + ls.size + ")");
  const g = J(`${RPd}/models/entity/tree_lurker.geo.json`)["minecraft:geometry"][0], top = Math.max(...g.bones.flatMap((b) => b.cubes.map((c) => c.origin[1] + c.size[1])));
  ok(top === 80, "tree_lurker is 80 px = 5 blocks tall (top " + top + ")");
  const gi = J(`${RPd}/models/entity/qol_idiot.geo.json`)["minecraft:geometry"][0];
  ok(gi.bones[0].cubes.length === 1 && gi.bones[0].cubes.every((c) => c.size.some((s) => s < 0.1)), "idiot: ONE box, a flat plane (no volume, no second plane)");
}
const L = await import("./scripts/lurkers.js"); const I = await import("./scripts/idiots.js"); const LA = await import("./scripts/lasers.js");
// lurker hit -> launch (2.6.0)
import { __subs } from "@minecraft/server";
L.initLurkers(); const kb = [];
const victim = { typeId: "minecraft:player", location: { x: 3, y: 64, z: 0 }, applyKnockback(f, v) { kb.push([f.x, f.z, Math.hypot(f.x, f.z), v]); }, dimension: { playSound() {} } };
const hit = (cause, who) => __subs["after.entityHurt"].forEach((f) => f({ hurtEntity: victim, damageSource: { cause, damagingEntity: who } }));
const dim = { id: "minecraft:overworld", ents: [], getEntities({ type }) { return this.ents.filter((e) => !type || e.typeId === type); } };
const player = { id: "p", dimension: dim, location: { x: 1, y: 64, z: 0 }, playSound() {} };
world.getAllPlayers = () => [player];
hit("entityAttack", { typeId: "qol:tree_lurker", location: { x: 0, y: 64, z: 0 } });
ok(kb.length === 1 && kb[0][0] > 1 && Math.abs(kb[0][1]) < 1e-9 && kb[0][3] >= 1 && kb[0][2] >= 1.5, "tree lurker hit: thrown away from it with a big vertical push " + JSON.stringify(kb[0]));
kb.length = 0; hit("entityAttack", { typeId: "minecraft:zombie", location: { x: 0, y: 64, z: 0 } }); hit("projectile", { typeId: "qol:tree_lurker", location: { x: 0, y: 64, z: 0 } });
ok(kb.length === 0, "other attackers / non-melee causes: nothing");
hit("entityAttack", { typeId: "qol:devils_horse", location: { x: 0, y: 64, z: 0 } }); ok(kb.length === 1, "devil's horse shoves too");
ok(!/slow_falling|levitation/i.test(fs.readFileSync(process.cwd() + "/scripts/lurkers.js", "utf8").replace(/\/\/.*$/gm, "")), "no Slow Falling / Levitation any more");
// idiots: 10 near = gang up, fewer = calm again
const events = [];
const mk = (n) => ({ id: "i" + n, typeId: "qol:idiot", location: { x: 8, y: 64, z: 0 }, props: {}, getDynamicProperty(k) { return this.props[k]; }, setDynamicProperty(k, v) { this.props[k] = v; }, triggerEvent(e) { events.push([n, e]); }, setRotation(r) { this.rot = r; }, applyImpulse(v) { this.imp = v; }, remove() { this.gone = true; }, teleport() {} });
dim.ents.length = 0; for (let i = 0; i < 10; i++) dim.ents.push(mk(i)); player.location = { x: 0, y: 64, z: 0 };
I.idiotsTick(5); ok(events.filter((e) => e[1] === "qol:gang_up").length === 10, "10 idiots near: all gang up");
dim.ents.length = 9; events.length = 0; I.idiotsTick(10); ok(events.filter((e) => e[1] === "qol:calm").length === 9 && dim.ents[0].imp && dim.ents[0].imp.x < 0, "9 idiots: calm again and they walk toward the player");
// 2.7.0: bloom / misfire / damage / cadence / old bars
const BPd = process.env.PACK_ROOT + "/QoL_BP";
{
  const ang = (a, b) => Math.acos(Math.max(-1, Math.min(1, a.x * b.x + a.y * b.y + a.z * b.z))) * 180 / Math.PI;
  for (const d0 of [{ x: 0, y: 0, z: 1 }, { x: 0, y: 1, z: 0 }, { x: 0.6, y: 0.48, z: -0.64 }]) {
    const n = Math.hypot(d0.x, d0.y, d0.z), d = { x: d0.x / n, y: d0.y / n, z: d0.z / n }; let mx = 0, sum = 0, unit = true;
    for (let i = 0; i < 2000; i++) { const b = LA.bloom(d, 4); const a = ang(d, b); mx = Math.max(mx, a); sum += a; if (Math.abs(Math.hypot(b.x, b.y, b.z) - 1) > 1e-9) unit = false; }
    ok(mx <= 4.0001 && sum / 2000 > 1.5 && unit, "bloom stays inside the cone and is a unit vector (max " + mx.toFixed(2) + ", mean " + (sum / 2000).toFixed(2) + ")");
  }
  ok(LA.WILD_DEG > 3 * LA.BLOOM_DEG && LA.WILD_CHANCE > 0.1, "misfires are much wider than the normal bloom and common");
  const alg = J(`${BPd}/entities/alien_gun.json`)["minecraft:entity"].components["minecraft:behavior.ranged_attack"];
  ok(alg.attack_interval_max <= 1 && alg.attack_interval_min <= 0.5, "high cadence: " + alg.attack_interval_min + "-" + alg.attack_interval_max + " s");
  ok(J(`${BPd}/entities/laser_red.json`)["minecraft:entity"].components["minecraft:projectile"].on_hit.impact_damage.damage <= 1, "laser damage is 1 (half a heart)");
  const H = await import("./scripts/hp.js"); const old = { typeId: "qol:alien_gun", nameTag: "Alien Gun\n§a██████ 10/10", tags: ["qol_bar"], hasTag(t) { return this.tags.includes(t); }, removeTag(t) { this.tags = this.tags.filter((x) => x !== t); }, setDynamicProperty() {} };
  H.initHp(); __subs["after.entitySpawn"].forEach((f) => f({ entity: old }));
  ok(old.nameTag.includes("█"), "aliens have health bars again (2.11.0)");
  old.typeId = "qol:idiot"; __subs["after.entitySpawn"].forEach((f) => f({ entity: old }));
  ok(!old.nameTag.includes("█") && !old.hasTag("qol_bar"), "an old bar on an idiot is stripped when it loads: '" + old.nameTag + "'");
}
console.log(fails ? `\n${fails} FAILED` : "\nall passed"); process.exit(fails ? 1 : 0);
