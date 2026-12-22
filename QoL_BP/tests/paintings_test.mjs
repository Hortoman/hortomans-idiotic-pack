// 2.7.0: Foreskin Painting + Foreskin Necklace (totem trick) (mock, not the game). Run (from QoL_BP): sh tests/run_tests.sh paintings_test.mjs
import fs from "fs";
import { system, world } from "@minecraft/server";
const P = await import("./scripts/paintings.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, J = (f) => JSON.parse(fs.readFileSync(f, "utf8"));
// ---- wall snapping (2.7.0: the item is an entity_placer; the script only snaps)
const world_blocks = new Set(); const mkBlock = (s) => ({ isAir: !s, isLiquid: false, isSolid: s });
const dimB = { getBlock: ({ x, y, z }) => mkBlock(world_blocks.has(`${x},${y},${z}`)), players: [], getPlayers() { return this.players; }, items: [], spawnItem(it, at) { this.items.push([it.typeId, at]); } };
const cell = { x: 10, y: 64, z: 20 };
world_blocks.add("10,64,19"); let w = P.pickWall(dimB, cell); ok(w && w.name === "north", "wall on the north side is found");
const flat = (axis, at) => { for (let a = 0; a < 30; a++) for (let y = 60; y < 75; y++) world_blocks.add(axis === "z" ? `${a},${y},${at}` : `${at},${y},${a + 5}`); };
flat("z", 19); let s = P.plan(dimB, cell, w, [3, 4]); ok(Math.abs(s.x - 10.5) < 1e-9 && s.z > 20.0 && s.z < 20.1 && s.yaw === 0 && s.y === 63 + 2 - 0.5 && s.support.length === 12, "north wall: flush (z " + s.z.toFixed(3) + "), yaw 0, centred on the click, all 12 blocks behind it");
for (let a = 0; a < 30; a++) for (let b = 15; b < 25; b++) world_blocks.add(`${a},63,${b}`); s = P.plan(dimB, cell, w, [3, 4]); ok(s.y - 1.5 >= 64 - 1e-9, "a floor in front: the picture stands ON it instead of clipping (bottom " + (s.y + 0.5 - 2) + ")");
for (let y = 60; y < 75; y++) { world_blocks.add(`9,${y},20`); } s = P.plan(dimB, cell, w, [3, 4]); ok(s && s.x - 1.5 >= 10 - 1e-9, "a block sticking out at the left: the picture moves right");
for (let y = 60; y < 75; y++) world_blocks.add(`11,${y},20`); ok(P.plan(dimB, cell, w, [3, 4]) === undefined && P.plan(dimB, cell, w, [1, 1]) !== undefined, "no free air wide enough: no place (nothing is ever placed clipping)");
world_blocks.clear(); world_blocks.add("11,64,20"); w = P.pickWall(dimB, cell); s = P.plan(dimB, cell, w, [4, 3]); ok(w.name === "east" && s.x > 10.9 && s.x < 11.0 && s.yaw === 90, "east wall: yaw 90, flush");
world_blocks.clear(); world_blocks.add("9,64,20"); w = P.pickWall(dimB, cell); s = P.plan(dimB, cell, w, [3, 4]); ok(w.name === "west" && s.x < 10.1 && s.yaw === 90, "west wall");
world_blocks.clear(); world_blocks.add("10,64,21"); w = P.pickWall(dimB, cell); s = P.plan(dimB, cell, w, [2.25, 4]); ok(w.name === "south" && s.z > 20.9, "south wall");
world_blocks.clear(); ok(P.pickWall(dimB, cell) === undefined, "no wall (floor / ceiling / air click): nothing found");
world_blocks.add("10,64,19"); world_blocks.add("10,64,21"); ok(P.pickWall(dimB, cell, { x: 0, z: 1 }).name === "south" && P.pickWall(dimB, cell, { x: 0, z: -1 }).name === "north", "corridor: the wall the player looks at wins");
// onSpawn with a fake entity
const mkEnt = (loc) => ({ variant: 0, getComponent() { return this.variant === undefined ? undefined : { value: this.variant }; }, getRotation() { return this.rot ?? { x: 0, y: 0 }; }, typeId: "qol:foreskin_painting", location: loc, dimension: dimB, props: {}, removed: false, tp: null, rot: null, getDynamicProperty(k) { return this.props[k]; }, setDynamicProperty(k, v) { this.props[k] = v; }, teleport(l, o) { this.tp = [l, o]; }, setRotation(r) { this.rot = r; }, remove() { this.removed = true; } });
world_blocks.clear(); world_blocks.add("10,64,19"); let ent = mkEnt({ x: 10.5, y: 64, z: 20.5 }); ok(P.onSpawn(ent) === true && ent.tp[0].z > 20.0 && ent.tp[0].z < 20.1 && ent.tp[1].rotation.y === 0 && ent.props["qol:wall"] === "10,64,19" && ent.props["qol:yaw"] === 0 && !ent.removed, "spawned painting is moved to the wall, wall remembered");
world_blocks.clear(); ent = mkEnt({ x: 10.5, y: 64, z: 20.5 }); ok(P.onSpawn(ent) === false && ent.removed && dimB.items.length === 1 && dimB.items[0][0] === "qol:foreskin_painting", "no wall: painting removed, item dropped back");
// the picture is read from the game a moment after the spawn
world_blocks.clear(); world_blocks.add("10,64,19"); ent = mkEnt({ x: 10.5, y: 64, z: 20.5 }); ent.variant = undefined; P.onSpawn(ent); ok(!ent.tp, "picture not chosen yet: wait"); ent.variant = 4; system.__flush(); ok(ent.tp && ent.props["qol:wall"], "placed once the picture is known");
// initPaintings + pop-off
P.initPaintings(); world_blocks.add("10,64,19"); ent = mkEnt({ x: 10.5, y: 64, z: 20.5 }); globalThis.__fire("after", "entitySpawn", { entity: ent }); ok(ent.props["qol:wall"] === "10,64,19", "entitySpawn event runs the snap");
ent.dimension.getEntities = () => [ent]; const pl = { dimension: ent.dimension, location: { x: 10, y: 64, z: 20 } }; world.getAllPlayers = () => [pl];
dimB.items.length = 0; P.paintingsTick(40); ok(!ent.removed && !dimB.items.length, "wall still there: painting stays");
world_blocks.clear(); P.paintingsTick(80); ok(ent.removed && dimB.items.length === 1, "wall mined away: painting pops off and drops its item");
// ---- files
const e = J(BP + "/entities/foreskin_painting.json")["minecraft:entity"];
ok(e.description.identifier === "qol:foreskin_painting" && Object.keys(e.component_groups).length === 7 && Object.keys(e.events).length === 8, "BP entity: 7 variant groups + 7 events");
ok(e.component_groups["qol:v3"]["minecraft:variant"].value === 3, "variant value matches its event");
ok(e.components["minecraft:damage_sensor"] && e.components["minecraft:loot"].table === "loot_tables/entities/foreskin_painting.json" && !e.components["minecraft:physics"], "only players hurt it, loot table, no physics (no gravity)");
ok(fs.existsSync(BP + "/loot_tables/entities/foreskin_painting.json") && J(BP + "/loot_tables/entities/foreskin_painting.json").pools[0].entries[0].name === "qol:foreskin_painting", "loot table drops the item");
const ce = J(RP + "/entity/foreskin_painting.entity.json")["minecraft:client_entity"].description, rc = J(RP + "/render_controllers/qol_painting.render_controllers.json").render_controllers["controller.render.qol_painting"];
ok(ce.render_controllers[0] === "controller.render.qol_painting" && rc.geometry.includes("query.variant") && rc.textures[0].includes("query.variant"), "RP: render controller picks geometry + texture by query.variant");
for (let i = 0; i < 7; i++) { ok(fs.existsSync(RP + `/textures/entity/qol_painting_${i}.png`) && fs.existsSync(RP + `/models/entity/qol_painting_${i}.geo.json`), `variant ${i}: texture + geometry exist`);
  const g = J(RP + `/models/entity/qol_painting_${i}.geo.json`)["minecraft:geometry"][0]; ok(g.description.identifier === `geometry.qol_painting_${i}` && ce.geometry["v" + i] === g.description.identifier && ce.textures["v" + i] === `textures/entity/qol_painting_${i}`, `variant ${i}: names line up`);
  const c = g.bones[0].cubes[0]; ok(P.DIMS[i][0] === c.size[0] / 16 && P.DIMS[i][1] === c.size[1] / 16, `variant ${i}: size table matches the model`); ok(Math.max(c.size[0], c.size[1]) === 64 && c.size[2] < 2, `variant ${i}: longest side 4 blocks, flat`); }
ok(J(BP + "/items/foreskin_painting.json")["minecraft:item"].components["minecraft:entity_placer"].entity === "qol:foreskin_painting", "painting item = entity_placer for the painting entity");
ok(e.events["minecraft:entity_spawned"].randomize.length === 7, "the entity picks one of 7 variants by itself on spawn");
for (const id of ["foreskin_painting"]) { const it = J(BP + `/items/${id}.json`)["minecraft:item"]; ok(it.description.identifier === "qol:" + id && J(RP + "/textures/item_texture.json").texture_data[it.components["minecraft:icon"].textures.default] && fs.existsSync(RP + `/textures/items/qol_${id}.png`), id + ": item, icon key, icon file"); }
for (const [r, n, res] of [["qol_foreskin_painting", 9, "qol:foreskin_painting"]]) for (const s of ["", "_b", "_c"]) { const f = J(BP + `/recipes/${r}${s}.json`)["minecraft:recipe_shapeless"]; ok(f.ingredients.length === n && f.result.item === res, `recipe ${r}${s}`); }
ok(/item.qol:foreskin_painting=Foreskin Painting/.test(fs.readFileSync(RP + "/texts/en_US.lang", "utf8")), "lang name");
// ---- necklace = the vanilla totem in disguise (2.7.0)
ok(!fs.existsSync(BP + "/items/foreskin_necklace.json") && !fs.existsSync(BP + "/scripts/necklace.js"), "no custom necklace item / script any more");
for (const s of ["", "_b", "_c"]) { const f = J(BP + `/recipes/qol_foreskin_necklace${s}.json`)["minecraft:recipe_shapeless"]; ok(f.result.item === "minecraft:totem_of_undying" && f.ingredients.filter((i) => i.item === "qol:foreskin").length === 5 && f.ingredients.filter((i) => i.item === "minecraft:string").length === 1, "necklace recipe" + s + ": 5 foreskin + 1 string -> a real totem"); }
ok(fs.existsSync(RP + "/textures/items/totem.png") && J(RP + "/textures/item_texture.json").texture_data.totem.textures === "textures/items/totem", "totem icon repainted at the vanilla path");
ok(/^item\.totem\.name=Foreskin Necklace$/m.test(fs.readFileSync(RP + "/texts/en_US.lang", "utf8")), "totem renamed");
process.exit(fails ? 1 : 0);
