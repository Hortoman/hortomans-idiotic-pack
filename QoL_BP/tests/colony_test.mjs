// T9.5: a nest soldier takes a creature home, the ants kill it, the organic drops are shared; named and tamed ones are left alone.
import { system } from "@minecraft/server";
const C = await import("./scripts/colony.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const items = [], ents = [], dim = { id: "minecraft:overworld", getBlock: () => undefined, spawnParticle() {},
  getEntities(q) { return ents.concat(items).filter((e) => e.isValid && (!q.type || e.typeId === q.type) && (!q.families || e.fam === q.families[0]) && Math.hypot(e.location.x - q.location.x, e.location.z - q.location.z) <= q.maxDistance); } };
let n = 0;
function mk(typeId, x, o = {}) {
  const tags = new Set(o.tags ?? []), props = {}; let hp = o.hp ?? 10;
  const e = { id: "e" + n++, typeId, fam: o.fam, nameTag: o.name ?? "", isValid: true, dimension: dim, location: { x, y: 64, z: 0 },
    hasTag: (t) => tags.has(t), addTag: (t) => tags.add(t), removeTag: (t) => tags.delete(t), getTags: () => [...tags],
    getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, getProperty: () => undefined, teleport(l) { this.location = { ...l }; },
    applyDamage(d) { hp -= d; if (hp <= 0) { this.isValid = false; for (const id of ["minecraft:beef", "minecraft:iron_ingot"]) items.push(mkItem(id, this.location)); } },
    getComponent: (k) => k === "minecraft:health" ? { currentValue: hp, effectiveMax: o.hp ?? 10 } : k === "minecraft:type_family" ? { hasTypeFamily: (f) => f === o.fam } : undefined };
  ents.push(e); return e;
}
function mkItem(id, at) { return { id: "i" + n++, typeId: "minecraft:item", isValid: true, location: { ...at }, getComponent: () => ({ itemStack: { typeId: id } }), teleport(l) { this.location = { ...l }; }, remove() { this.isValid = false; } }; }
const walk = (e, x, z, s) => { const d = Math.hypot(x - e.location.x, z - e.location.z), k = Math.min(1, s / (d || 1)); e.location = { x: e.location.x + (x - e.location.x) * k, y: 64, z: e.location.z + (z - e.location.z) * k }; return true; };
const soldier = mk("qol:soldier_ant", 0, { fam: "qol_ant", tags: ["qol_nest"] }), helper = mk("qol:worker_ant", 1, { fam: "qol_ant", tags: ["qol_nest"] });
const queen = mk("qol:ant_queen", -4, { fam: "qol_ant", hp: 150 });
const pet = mk("minecraft:wolf", 3, { name: "Rex" }), cow = mk("minecraft:cow", 12);
ok(!C.prey(pet) && !C.prey(queen) && C.prey(cow), "pets, ants and bosses are never prey");
let taken = false;
for (let t = 0; t < 600 && cow.isValid; t += 4) { C.soldierStep(soldier, t, walk); taken ||= Math.hypot(cow.location.x - soldier.location.x, cow.location.z - soldier.location.z) < 0.1; system.__flush?.(); }
system.__flush?.();
ok(taken && !cow.isValid && pet.isValid, "the soldier carries the cow home and the ants kill it");
const M = await import("./scripts/mounts.js");
const def = M.MOUNTS["qol:soldier_ant"], p = { hasTag: (t) => t === "qol_pheromone" }, calm = mk("qol:soldier_ant", 40, { fam: "qol_ant" });
ok(def.calms(p, calm) && !def.calms({ hasTag: () => false }, calm), "a soldier eats sugar only from someone wearing the pheromone");
calm.addTag("qol_angry"); ok(!def.calms(p, calm), "an angry one never does");
const beef = items.find((i) => i.getComponent().itemStack.typeId === "minecraft:beef"), iron = items.find((i) => i.getComponent().itemStack.typeId === "minecraft:iron_ingot");
ok(beef.location.x === -4 && iron.location.x !== -4, "meat goes to the queen, the iron stays for the player");
