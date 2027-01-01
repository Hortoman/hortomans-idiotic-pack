// An animal of a retired body in a saved world becomes its heir, and loses nothing it can keep (mock only). The files: bare under the old id, and nothing of the old body left.
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { world, system } from "@minecraft/server";
const H = await import("./scripts/heirs.js"), SP = await import("./scripts/spawns.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8")); let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };
let born = [], refuse = false, nr = 0;
const dim = { id: "minecraft:overworld", getEntities: ({ type } = {}) => born.filter((e) => e.isValid && (!type || e.typeId === type)), spawnEntity(typeId, at, o) { if (refuse) throw new Error("not loaded"); return beast(typeId, at, { event: o?.spawnEvent, max: { "qol:look_baryonyx_concept": 40, "qol:look_therizinosaurus_canon": 90, "qol:solifuge": 40 }[typeId] }); } };
function beast(typeId, location, { name = "", tags = [], hp, max = 40, coat, event, yaw = 0 } = {}) {
  const h = { effectiveMax: max, currentValue: hp ?? max, setCurrentValue(v) { this.currentValue = v; } }, T = new Set(tags), e = { id: "b" + ++nr, typeId, dimension: dim, location, nameTag: name, event, isValid: true, yaw, getTags: () => [...T], hasTag: (t) => T.has(t), addTag: (t) => T.add(t), getRotation() { return { x: 0, y: this.yaw }; }, setRotation(r) { this.yaw = r.y; }, getProperty: (k) => (k === "qol:look_coat" ? coat : undefined), getComponent: (c) => (c.endsWith("health") ? h : undefined), remove() { this.isValid = false; } };
  born.push(e); return e;
}
world.getDimension = () => dim; H.initHeirs(); SP.initSpawns();
const load = (e, how = "entityLoad") => { globalThis.__fire("after", how, { entity: e, cause: "Loaded" }); system.__flush(); system.__flush(); return born.filter((b) => b.isValid && b !== e).at(-1); }, start = () => { born = []; };
for (const [old, heir, max] of [["qol:therizinosaurus", "qol:look_therizinosaurus_canon", 90], ["qol:baryonyx", "qol:look_baryonyx_concept", 50], ["qol:look_solifuge_redrawn", "qol:solifuge", 40]]) {
  start(); const e = beast(old, { x: 7.5, y: 70, z: -3.2 }, { name: "Gerda", tags: ["mine"], hp: max / 2, max, coat: 2, yaw: 140 }), n = load(e);
  ok(!e.isValid && n?.typeId === heir && dim.getEntities().length === 1, `${old} becomes ${heir}, one for one`);
  ok(n.nameTag === "Gerda" && n.hasTag("mine") && n.yaw === 140 && n.location.x === 7.5 && n.location.z === -3.2, "same name, tags, place and way it faces");
  const h = n.getComponent("minecraft:health"); ok(Math.abs(h.currentValue / h.effectiveMax - .5) < .01, `half its health is half its health (${h.currentValue} of ${h.effectiveMax})`);
  globalThis.__fire("after", "entitySpawn", { entity: n, cause: "Spawned" }); system.__flush(); ok(n.isValid && !born.some((b) => b.isValid && b !== n), "the heir stays, whatever the spawn rates say, and has no heir of its own");
  const f = rd(`${BP}/entities/${old.slice(4)}.json`)["minecraft:entity"]; ok(!f.component_groups && !f.events && !f.description.is_spawnable && f.description.is_summonable && !Object.keys(f.components).some((c) => /behavior|despawn/.test(c)), "the old id is a bare file without an egg, that neither thinks nor goes away");
  ok(!["models/entity/?.geo.json", "models/entity/?_a.geo.json", "textures/entity/?_a.png", "textures/entity/qol_?_a.png", "animations/?.animation.json"].some((p) => existsSync(`${RP}/${p.replace("?", old.slice(4))}`)), "nothing of the old body is left in the pack"); const look = (n) => rd(`${RP}/entity/${n}.entity.json`)["minecraft:client_entity"].description; ok(existsSync(`${BP}/entities/${heir.slice(4)}.json`) && look(old.slice(4)).geometry.default === look(heir.slice(4)).geometry.default && Object.values(look(heir.slice(4)).textures).includes(look(old.slice(4)).textures.default), "for the blink it is there it already looks like its heir");
}
start(); { const e = beast("qol:look_solifuge_redrawn", { x: 0, y: 64, z: 0 }, { coat: 2 }), n = load(e), ev = rd(`${BP}/entities/solifuge.json`)["minecraft:entity"]; ok(n.event === "qol:from_look_2", "the solifuge keeps its coat");
  for (const i of [0, 1, 2]) { const g = JSON.stringify(ev.events[`qol:from_look_${i}`]); ok(g.includes(`"qol:v${i}"`) && g.includes('"qol:adult"') && g.includes('"qol:kept"') && !g.includes("qol:hunt"), `coat ${i}: grown, stays, hunts nobody`); } }
start(); { const e = beast("qol:baryonyx", { x: 0, y: 64, z: 0 }); refuse = true; load(e); ok(e.isValid, "where the heir cannot be born the old one stays"); refuse = false; const n = load(e); ok(!e.isValid && n?.typeId === "qol:look_baryonyx_concept", "and the next load brings it"); }
start(); { const e = beast("qol:therizinosaurus", { x: 0, y: 64, z: 0 }, { tags: ["qolzoo_safari_valley_0"] }); load(e); ok(!dim.getEntities().length, "one that belonged to the zoo just goes: the zoo puts its own"); }
start(); { const e = beast("qol:therizinosaurus", { x: 0, y: 64, z: 0 }), n = load(e, "entitySpawn"); ok(!e.isValid && n?.typeId === "qol:look_therizinosaurus_canon", "/summon with the old name gives the new one"); }
start(); { const e = beast("qol:solifuge", { x: 0, y: 64, z: 0 }, { name: "Sol" }); load(e); ok(e.isValid && dim.getEntities().length === 1, "a solifuge was always called so: saved ones are not touched, they only look new"); }
console.log(bad ? `FAIL ${bad}` : "heirs_test passed"); process.exit(bad ? 1 : 0);
