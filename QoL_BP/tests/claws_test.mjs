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
