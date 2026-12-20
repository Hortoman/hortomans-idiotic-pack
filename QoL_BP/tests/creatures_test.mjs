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
  for (const n of ["alien_gun", "alien_dome", "alien_cat", "tree_lurker", "idiot", "laser_red", "laser_green", "laser_blue"]) {
    const bp = J(`${BPd}/entities/${n}.json`)["minecraft:entity"], ce = J(`${RPd}/entity/${n}.entity.json`)["minecraft:client_entity"].description;
    ok(bp.description.identifier === `qol:${n}` && ce.identifier === `qol:${n}`, `${n}: same identifier in BP and RP`);
    ok(fs.existsSync(`${RPd}/${ce.textures.default}.png`), `${n}: texture exists`);
    const geoId = ce.geometry.default; const geoFile = fs.readdirSync(`${RPd}/models/entity`).map((f) => J(`${RPd}/models/entity/${f}`)).find((g) => g["minecraft:geometry"]?.[0].description.identifier === geoId);
    ok(!!geoFile, `${n}: geometry ${geoId} exists`);
  }
  for (const c of ["red", "green", "blue"]) {
    const p = J(`${BPd}/entities/laser_${c}.json`)["minecraft:entity"].components["minecraft:projectile"];
    ok(p.gravity === 0 && p.power >= 4 && p.on_hit.impact_damage.damage > 0 && !!p.on_hit.remove_on_hit, `laser_${c}: no gravity, fast, damages, removed on hit`);
    ok(fs.existsSync(`${RPd}/particles/qol_laser_trail_${c}.json`) && fs.existsSync(`${RPd}/textures/particle/qol_laser_${c}.png`), `laser_${c}: trail particle + texture`);
  }
  const al = J(`${BPd}/entities/alien_gun.json`)["minecraft:entity"];
  ok(al.components["minecraft:shooter"].def === "qol:laser_red" && !!al.components["minecraft:behavior.ranged_attack"] && !!al.events["qol:jam"] && !!al.component_groups["qol:jammed"]["minecraft:explode"], "alien_gun: shoots red, can jam and explode");
  ok(!J(`${BPd}/entities/tree_lurker.json`)["minecraft:entity"].components["minecraft:attack"], "tree_lurker: has no attack");
  const g = J(`${RPd}/models/entity/tree_lurker.geo.json`)["minecraft:geometry"][0], top = Math.max(...g.bones.flatMap((b) => b.cubes.map((c) => c.origin[1] + c.size[1])));
  ok(top === 80, "tree_lurker is 80 px = 5 blocks tall (top " + top + ")");
  const gi = J(`${RPd}/models/entity/qol_idiot.geo.json`)["minecraft:geometry"][0];
  ok(gi.bones[0].cubes.every((c) => c.size.some((s) => s < 0.1)), "idiot: every box is a flat plane (no volume)");
}
const L = await import("./scripts/lurkers.js"); const I = await import("./scripts/idiots.js"); const LA = await import("./scripts/lasers.js");
// lurker launch
const effects = [];
const dim = { id: "minecraft:overworld", ents: [], getEntities({ type }) { return this.ents.filter((e) => !type || e.typeId === type); } };
const player = { id: "p", dimension: dim, location: { x: 1, y: 64, z: 0 }, addEffect(n, d, o) { effects.push([n, d, o.amplifier]); }, playSound() {} };
world.getAllPlayers = () => [player];
dim.ents.push({ id: "l1", typeId: "qol:tree_lurker", location: { x: 0, y: 64, z: 0 } });
L.lurkersTick(4); ok(effects.some((e) => e[0] === "levitation" && e[2] === 9) && effects.some((e) => e[0] === "slow_falling"), "shoving the lurker: Levitation 10 + Slow Falling");
effects.length = 0; L.lurkersTick(8); ok(effects.length === 0, "cooldown: no second launch right away");
effects.length = 0; player.location = { x: 6, y: 64, z: 0 }; L.lurkersTick(200); ok(effects.length === 0, "far away: nothing");
// idiots: 10 near = gang up, fewer = calm again
const events = [];
const mk = (n) => ({ id: "i" + n, typeId: "qol:idiot", location: { x: 8, y: 64, z: 0 }, props: {}, getDynamicProperty(k) { return this.props[k]; }, setDynamicProperty(k, v) { this.props[k] = v; }, triggerEvent(e) { events.push([n, e]); }, applyImpulse(v) { this.imp = v; }, remove() { this.gone = true; }, teleport() {} });
dim.ents.length = 0; for (let i = 0; i < 10; i++) dim.ents.push(mk(i)); player.location = { x: 0, y: 64, z: 0 };
I.idiotsTick(5); ok(events.filter((e) => e[1] === "qol:gang_up").length === 10, "10 idiots near: all gang up");
dim.ents.length = 9; events.length = 0; I.idiotsTick(10); ok(events.filter((e) => e[1] === "qol:calm").length === 9 && dim.ents[0].imp && dim.ents[0].imp.x < 0, "9 idiots: calm again and they walk toward the player");
console.log(fails ? `\n${fails} FAILED` : "\nall passed"); process.exit(fails ? 1 : 0);
