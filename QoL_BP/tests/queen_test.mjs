// 2.24.0: the queen and ant eggs (mock only), and the repaired ant models.
import { readFileSync } from "node:fs";
import { world, system, ItemStack } from "@minecraft/server";
import * as Q from "./scripts/queen.js";
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, r = (p) => JSON.parse(readFileSync(`${RP}/${p}`, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const blocks = new Map(), spawned = [], items = [];
const block = (x, y, z) => { const k = `${x},${y},${z}`; return { x, y, z, location: { x, y, z }, get typeId() { return blocks.get(k)?.t ?? (y < 64 ? "minecraft:dirt" : "minecraft:air"); }, get isAir() { return this.typeId === "minecraft:air"; }, isLiquid: false,
  get permutation() { return { getState: () => blocks.get(k)?.n }; }, setType(t) { blocks.set(k, { t }); }, setPermutation(p) { blocks.set(k, { t: "qol:ant_egg", n: p.states?.["qol:eggs"] ?? p.getState?.("qol:eggs") ?? 1 }); } }; };
const dim = { id: "minecraft:overworld", ents: [], getBlock: (l) => block(l.x, l.y, l.z), spawnEntity(t, l) { spawned.push(t); return { id: "s" + spawned.length, typeId: t, addTag() {}, location: l }; },
  spawnItem: (it) => items.push(it.typeId + " x" + it.amount), getEntities(o = {}) { return this.ents.filter((e) => !e.gone && (!o.type || e.typeId === o.type) && !o.families); } };
world.getDimension = () => dim;
const hp = { currentValue: 150, effectiveMax: 150, setCurrentValue(v) { this.currentValue = v; } };
const queen = { id: "q", typeId: Q.QUEEN, isValid: true, dimension: dim, location: { x: 0.5, y: 64, z: 0.5 }, props: {}, setProperty(k, v) { this.props[k] = v; }, getComponent: (k) => (k === "minecraft:health" ? hp : undefined) };
dim.ents.push(queen);
ok(Q.lay(queen, 4) === 4, "she lays a clutch on the ground around her");
ok([...blocks.values()].filter((b) => b.t === "qol:ant_egg").reduce((n, b) => n + b.n, 0) === 4, "four eggs stand in the world");
system.currentTick += Q.HATCH_MAX + 1; Q.hatchStep(); ok(spawned.filter((t) => t === "qol:ant_larva").length === 4 && Q.loadEggs().size === 0, "they hatch into four larvae");
Q.queenStep(queen);
hp.currentValue = 100;
const bread = { id: "i", typeId: "minecraft:item", location: queen.location, getComponent: () => ({ itemStack: { typeId: "minecraft:bread" } }), remove() { this.gone = true; } };
dim.ents.push(bread); Q.queenStep(queen); ok(bread.gone && hp.currentValue === 110, "thrown food is eaten and heals her");
const victim = { id: "v", typeId: "minecraft:pig", isValid: true, location: { x: 3, y: 64, z: 0 }, hurt: 0, getComponent: () => ({}), applyDamage(d) { this.hurt += d; } };
dim.ents.push(victim); system.currentTick += Q.HUNGER + 1; Q.queenStep(queen); ok(victim.hurt === Q.TANTRUM_DAMAGE && queen.props["qol:strike"] !== undefined, "starved, she lashes out at the nearest creature");
victim.hurt = 0; Q.onHurt({ hurtEntity: queen, damageSource: { damagingEntity: victim } }); system.currentTick += 50; Q.queenStep(queen); ok(victim.hurt === Q.STRIKE_DAMAGE, "she strikes back");
hp.currentValue = 60; spawned.length = 0; Q.onHurt({ hurtEntity: queen, damageSource: { damagingEntity: victim } }); Q.onHurt({ hurtEntity: queen, damageSource: { damagingEntity: victim } });
ok(spawned.filter((t) => t === "qol:soldier_ant").length === 2, "at half health she calls two soldiers, once");
items.length = 0; Q.onDie({ deadEntity: queen }); ok(items.some((i) => i.startsWith("qol:pheromone x4")) && items.some((i) => i.startsWith("qol:ant_egg x3")), "she drops pheromone and eggs");
for (const n of ["worker_ant", "soldier_ant", "ant_queen"]) {
  const g = r(`models/entity/${n}.geo.json`)["minecraft:geometry"][0], W = g.description.texture_width, H = g.description.texture_height;
  // box UV: a cube of size x,y,z uses 2(x+z) by (y+z) pixels, fractions rounded down. A body painted box by box (tools/small, tools/remodel) has a place of its own for each face instead
  const out = ({ uv: [u, v], uv_size: [w, h] }) => Math.min(u, u + w) < 0 || Math.min(v, v + h) < 0 || Math.max(u, u + w) > W || Math.max(v, v + h) > H;
  const bad = g.bones.flatMap((b) => b.cubes ?? []).filter((c) => { if (!Array.isArray(c.uv)) return !Object.keys(c.uv).length || Object.values(c.uv).some(out); const [x, y, z] = c.size.map(Math.floor), [u, v] = c.uv; return u < 0 || v < 0 || u + 2 * (x + z) > W || v + y + z > H; });
  ok(Array.isArray(g.bones) && bad.length === 0, `${n}: every face is inside its texture`);
  const a = r(`animations/${n}.animation.json`).animations, names = g.bones.map((b) => b.name), ce = r(`entity/${n}.entity.json`)["minecraft:client_entity"].description;
  ok(Object.values(ce.animations).every((x) => a[x] && Object.keys(a[x].bones).every((b) => names.includes(b))), `${n}: animations only move bones that exist`);
}
