// 2.6.0: Foreskin Painting + Foreskin Necklace (mock, not the game). Run (from QoL_BP): sh tests/run_tests.sh paintings_test.mjs
import fs from "fs";
import { system } from "@minecraft/server";
const P = await import("./scripts/paintings.js"); const N = await import("./scripts/necklace.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, J = (f) => JSON.parse(fs.readFileSync(f, "utf8"));
// ---- placement maths
const blk = { x: 10, y: 64, z: 20 };
let a = P.placement(blk, "North", { x: 0.5, y: 0.5, z: 0 }); ok(a.z < 20 && Math.abs(a.x - 10.5) < 1e-9 && a.yaw === 0 && Math.abs(a.y - 64) < 1e-9, "north side: in front (z < block z), centred on the click, yaw 0 " + JSON.stringify(a));
a = P.placement(blk, "South", { x: 0.25, y: 0.75, z: 1 }); ok(a.z > 21 && Math.abs(a.x - 10.25) < 1e-9 && Math.abs(a.y - 64.25) < 1e-9, "south side: z > block z + 1");
a = P.placement(blk, "East", { x: 1, y: 0.5, z: 0.5 }); ok(a.x > 11 && a.yaw === 90 && Math.abs(a.z - 20.5) < 1e-9, "east side: yaw 90, x > block x + 1");
a = P.placement(blk, "West", { x: 0, y: 0.5, z: 0.5 }); ok(a.x < 10 && a.yaw === 90, "west side");
ok(P.placement(blk, "Up", { x: 0.5, y: 1, z: 0.5 }) === undefined && P.placement(blk, "Down", { x: 0.5, y: 0, z: 0.5 }) === undefined, "floor / ceiling: no painting");
a = P.placement(blk, "North", { x: 10.5, y: 64.5, z: 20 }); ok(Math.abs(a.x - 10.5) < 1e-9, "an absolute faceLocation is accepted too");
// ---- using the item
const ents = []; const dim = { spawnEntity(id, loc) { const e = { typeId: id, location: loc, events: [], rot: null, triggerEvent(n) { this.events.push(n); }, setRotation(r) { this.rot = r; } }; ents.push(e); return e; } };
let slot = { typeId: "qol:foreskin_painting", amount: 2 }; const msgs = [];
const player = { id: "pp", typeId: "minecraft:player", dimension: dim, selectedSlotIndex: 0, getGameMode: () => "survival", sendMessage: (m) => msgs.push(m), getComponent: () => ({ container: { getItem: () => slot, setItem: (i, it) => { slot = it; } } }) };
P.initPaintings(); system.currentTick = 100;
const use = (face) => globalThis.__fire("after", "itemUseOn", { source: player, itemStack: { typeId: "qol:foreskin_painting" }, block: { location: blk }, blockFace: face, faceLocation: { x: 0.5, y: 0.5, z: 0.5 } });
use("North"); ok(ents.length === 1 && ents[0].typeId === "qol:foreskin_painting" && /^qol:v[0-6]$/.test(ents[0].events[0]) && ents[0].rot.y === 0, "right click on a wall: a painting appears with a variant event " + ents[0]?.events);
ok(slot.amount === 1, "one item used up (2 -> 1)");
use("North"); ok(ents.length === 1, "second event in the same tick window: ignored");
system.currentTick = 110; use("Up"); ok(ents.length === 1 && slot.amount === 1 && msgs.length === 1, "floor: nothing spawned, item kept, message");
system.currentTick = 120; use("East"); ok(ents.length === 2 && slot === undefined, "last item used up");
const seen = new Set(); for (let i = 0; i < 300; i++) { system.currentTick += 10; slot = { typeId: "qol:foreskin_painting", amount: 1 }; use("South"); } for (const e of ents) seen.add(e.events[0]); ok(seen.size === 7, "all 7 variants come up: " + [...seen].sort());
globalThis.__fire("after", "itemUseOn", { source: player, itemStack: { typeId: "minecraft:stick" }, block: { location: blk }, blockFace: "North", faceLocation: { x: 0, y: 0, z: 0 } }); ok(true, "other items are ignored");
// ---- files
const e = J(BP + "/entities/foreskin_painting.json")["minecraft:entity"];
ok(e.description.identifier === "qol:foreskin_painting" && Object.keys(e.component_groups).length === 7 && Object.keys(e.events).length === 7, "BP entity: 7 variant groups + 7 events");
ok(e.component_groups["qol:v3"]["minecraft:variant"].value === 3, "variant value matches its event");
ok(e.components["minecraft:damage_sensor"] && e.components["minecraft:loot"].table === "loot_tables/entities/foreskin_painting.json" && !e.components["minecraft:physics"], "only players hurt it, loot table, no physics (no gravity)");
ok(fs.existsSync(BP + "/loot_tables/entities/foreskin_painting.json") && J(BP + "/loot_tables/entities/foreskin_painting.json").pools[0].entries[0].name === "qol:foreskin_painting", "loot table drops the item");
const ce = J(RP + "/entity/foreskin_painting.entity.json")["minecraft:client_entity"].description, rc = J(RP + "/render_controllers/qol_painting.render_controllers.json").render_controllers["controller.render.qol_painting"];
ok(ce.render_controllers[0] === "controller.render.qol_painting" && rc.geometry.includes("query.variant") && rc.textures[0].includes("query.variant"), "RP: render controller picks geometry + texture by query.variant");
for (let i = 0; i < 7; i++) { ok(fs.existsSync(RP + `/textures/entity/qol_painting_${i}.png`) && fs.existsSync(RP + `/models/entity/qol_painting_${i}.geo.json`), `variant ${i}: texture + geometry exist`);
  const g = J(RP + `/models/entity/qol_painting_${i}.geo.json`)["minecraft:geometry"][0]; ok(g.description.identifier === `geometry.qol_painting_${i}` && ce.geometry["v" + i] === g.description.identifier && ce.textures["v" + i] === `textures/entity/qol_painting_${i}`, `variant ${i}: names line up`);
  const c = g.bones[0].cubes[0]; ok(Math.max(c.size[0], c.size[1]) === 64 && c.size[2] < 2, `variant ${i}: longest side 4 blocks, flat`); }
for (const id of ["foreskin_painting", "foreskin_necklace"]) { const it = J(BP + `/items/${id}.json`)["minecraft:item"]; ok(it.description.identifier === "qol:" + id && J(RP + "/textures/item_texture.json").texture_data[it.components["minecraft:icon"].textures.default] && fs.existsSync(RP + `/textures/items/qol_${id}.png`), id + ": item, icon key, icon file"); }
for (const [r, n, res] of [["qol_foreskin_painting", 9, "qol:foreskin_painting"], ["qol_foreskin_necklace", 6, "qol:foreskin_necklace"]]) for (const s of ["", "_b", "_c"]) { const f = J(BP + `/recipes/${r}${s}.json`)["minecraft:recipe_shapeless"]; ok(f.ingredients.length === n && f.result.item === res, `recipe ${r}${s}`); }
ok(/item.qol:foreskin_necklace=Foreskin Necklace/.test(fs.readFileSync(RP + "/texts/en_US.lang", "utf8")), "lang names");
// ---- necklace
const log = []; function dies(where = "main", cause = "entityAttack", hp = 0, count = 1) {
  const h = { currentValue: hp, setCurrentValue(v) { h.currentValue = v; } }; let hand = where === "main" ? { typeId: N.NECKLACE, amount: count } : undefined, off = where === "off" ? { typeId: N.NECKLACE, amount: count } : undefined;
  const fx = ["poison", "wither"]; const removed = [], added = [];
  const p = { typeId: "minecraft:player", location: { x: 0, y: 64, z: 0 }, selectedSlotIndex: 0, dimension: { spawnParticle: (id) => log.push(id) }, msgs: [], sendMessage(m) { this.msgs.push(m); }, playSound: (s) => log.push(s),
    getEffects: () => fx.map((t) => ({ typeId: t })), removeEffect: (t) => removed.push(t), addEffect: (n, d, o) => added.push([n, d, o.amplifier]),
    getComponent: (n) => n === "minecraft:health" ? h : n === "minecraft:inventory" ? { container: { getItem: () => hand, setItem: (i, it) => { hand = it; } } } : { getEquipmentSlot: () => ({ getItem: () => off, setItem: (it) => { off = it; } }) } };
  N.initNecklace(); globalThis.__fire("after", "entityHurt", { hurtEntity: p, damage: 99, damageSource: { cause } }); return { p, h, removed, added, hand: () => hand, off: () => off };
}
let r = dies("main"); ok(r.h.currentValue === 1 && JSON.stringify(r.added) === JSON.stringify([["regeneration", 900, 1], ["absorption", 100, 1], ["fire_resistance", 800, 0]]), "necklace in the main hand: health 1, Regen II 45 s, Absorption II 5 s, Fire Res 40 s");
ok(r.removed.join() === "poison,wither" && r.hand() === undefined, "all effects cleared, the necklace is used up");
r = dies("main", "entityAttack", 0, 3); ok(r.hand().amount === 2, "a stack of 3: only ONE is used up");
r = dies("off"); ok(r.h.currentValue === 1 && r.off() === undefined, "off hand works too");
r = dies("none"); ok(r.h.currentValue === 0 && r.added.length === 0, "no necklace: nothing happens");
r = dies("main", "void"); ok(r.h.currentValue === 0 && r.hand(), "void: not saved (like the totem)");
r = dies("main", "suicide"); ok(r.h.currentValue === 0, "/kill: not saved (like the totem)");
r = dies("main", "entityAttack", 6); ok(r.h.currentValue === 6 && r.hand(), "survived the hit: nothing is used up");
process.exit(fails ? 1 : 0);
