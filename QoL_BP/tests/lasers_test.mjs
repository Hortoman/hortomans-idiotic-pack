// 2.17.0: the player's laser guns, coltan and tantalum, the return pad. Mock only.
import { world, system } from "@minecraft/server";
import fs from "node:fs";
import * as L from "./scripts/lasergun.js";
import * as P from "./scripts/portal.js";
import * as G from "./scripts/marsgeo.js";
import * as T from "./scripts/mars_towns.js";
import * as C from "./scripts/mars_complex.js";
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const json = (f) => JSON.parse(fs.readFileSync(`${process.env.QOL_BP}/${f}`, "utf8"));

const shots = [], booms = [], slots = Array(9).fill(undefined);
const dim = { id: "minecraft:overworld", runCommand() {}, spawnParticle() {}, createExplosion: (at, r, o) => booms.push([r, o]),
  spawnEntity: (id) => { const p = {}; const e = { typeId: id, p, getComponent: () => ({ set owner(o) { p.owner = o; }, shoot: (v) => { p.v = v; } }) }; shots.push(e); return e; } };
const p = { id: "p", dimension: dim, location: { x: 0, y: 64, z: 0 }, selectedSlotIndex: 0, getHeadLocation: () => ({ x: 0, y: 65.6, z: 0 }), getViewDirection: () => ({ x: 1, y: 0, z: 0 }),
  getComponent: () => ({ container: { size: 9, getItem: (i) => slots[i], setItem: (i, v) => { slots[i] = v; } } }), onScreenDisplay: { setActionBar() {} } };
const G1 = "qol:laser_gun_copper"; slots[0] = { typeId: G1 };
const calm = () => 0.5;
system.currentTick = 100; ok(L.fire(p, G1, calm) === "shot" && shots[0].typeId === "qol:shot_copper" && shots[0].p.owner === p, "the copper gun fires its own shot, owned by the player");
const v = shots[0].p.v; ok(Math.abs(Math.hypot(v.x, v.y, v.z) - 3) < 1e-6 && v.x / 3 > Math.cos(4.01 * Math.PI / 180), "at the aliens' speed, within their 4 degree bloom");
ok(L.fire(p, G1, calm) === "no", "not twice in the same moment");
system.currentTick = 200; ok(L.fire(p, G1, () => 0.001) === "shot" && booms.length === 0 && slots[0], "your gun never jams, even on the unluckiest roll");
system.currentTick = 300;
const dmg = (s) => json(`entities/${s}.json`)["minecraft:entity"].components["minecraft:projectile"].on_hit.impact_damage.damage;
ok(dmg("shot_blaster") === 1 && dmg("shot_iron") === 2 && dmg("shot_gold") === 3 && dmg("shot_copper") === 4, "damage: alien half a heart, iron 1, gold 1.5, copper 2 hearts");
for (const [m, g] of [["iron", "iron"], ["copper", "copper"], ["gold", "gold"]]) { const r = json(`recipes/qol_laser_gun_${g}.json`)["minecraft:recipe_shaped"]; ok(r.pattern.join("|") === "MMM|RT " && r.key.M.item === `minecraft:${m}_ingot`, `${g} gun: his shape`); }
const pr = json("recipes/qol_return_pad.json")["minecraft:recipe_shaped"]; ok(pr.pattern.join("|") === "TTT|TRT|TTT", "pad: 8 tantalum round 1 redstone");
const f = json("recipes/qol_tantalum.json")["minecraft:recipe_furnace"]; ok(f.input === "qol:coltan_ore" && f.output === "qol:tantalum", "coltan smelts to tantalum");

// enough to leave
const t = T.nearestTown("plain", G.X0, G.Z0), town = T.build(t);
const count = (id) => town.stocks.reduce((n, s) => n + s.items.filter((i) => i[1] === id).reduce((a, i) => a + i[2], 0), 0);
ok(count("qol:coltan_ore") >= 8 && count("minecraft:redstone") >= 1 && town.boxes.some((b) => b[6] === "crafting_table"), `every town: ${count("qol:coltan_ore")} coltan in furnaces, redstone, a crafting table`);
ok(C.ops.some((o) => o[6] === "qol:coltan_ore") && C.LOOT.treasure.some((i) => i[0] === "qol:tantalum") && C.ops.some((o) => o[6] === "furnace"), "the complex: exposed coltan, tantalum in the treasure, a furnace");
let veins = 0; for (let x = 0; x < 64; x++) for (let y = 40; y < 72; y++) for (let z = 0; z < 64; z++) if (G.coltanAt(x, y, z)) veins++;
ok(veins > 40 && veins < 1500, `coltan veins in the rock: ${veins} blocks in a 64 x 32 x 64 sample`);

// the pad
let roof = false, gone = 0; const beams = [];
const mars = { id: "qol:mars", runCommand() {}, getBlock: ({ y }) => (y === 99 ? { typeId: P.PAD_BLOCK } : y === 120 && roof ? { isAir: false, typeId: "minecraft:stone" } : { isAir: true, typeId: "minecraft:air" }),
  spawnEntity: (id) => { const e = { id, remove: () => gone++ }; beams.push(e); return e; }, getEntities: () => [] };
const q = { id: "q", dimension: mars, location: { x: 1.5, y: 100, z: 1.5 }, msgs: [], sendMessage(m) { this.msgs.push(m); }, onScreenDisplay: { setActionBar() {} }, getDynamicProperty: () => undefined, setDynamicProperty() {}, runCommand() {}, addEffect() {}, removeEffect() {},
  teleport(l, o) { this.location = l; if (o?.dimension) this.dimension = o.dimension; } };
world.getDimension = () => ({ id: "minecraft:overworld" }); world.getDefaultSpawnLocation = () => ({ x: 0, y: 70, z: 0 });
roof = true; q.location = { x: 9, y: 105, z: 9 }; const real = mars.getBlock; mars.getBlock = () => ({ isAir: true, typeId: "minecraft:air" }); P.padStep(q, -5); mars.getBlock = real; q.location = { x: 1.5, y: 100, z: 1.5 }; P.padStep(q, 0); P.padStep(q, 100); ok(beams.length === 0 && q.dimension === mars && q.msgs.length === 1, "indoors: nothing happens, told once");
roof = false; mars.getBlock = ((g) => (a) => (a.x === 9 ? { isAir: true, typeId: "minecraft:air" } : g(a)))(mars.getBlock); q.location = { x: 9, y: 105, z: 9 }; P.padStep(q, 105); q.location = { x: 1.5, y: 100, z: 1.5 }; P.padStep(q, 200);
ok(beams.length === 1, "open sky: the beam comes down");
P.padStep(q, 240); ok(q.dimension === mars, "not before 3 seconds"); P.padStep(q, 260); ok(q.dimension.id === "minecraft:overworld" && gone === 1, "then home, and the beam goes");
{ // 2.18.0: the beacon on Earth
  const props = {}, set = [], over = { id: "minecraft:overworld", runCommand() {}, getTopmostBlock: () => ({ typeId: "minecraft:grass_block", location: { y: 69 } }), getBlock: (a) => ({ setType: (id) => set.push([id, a]) }) };
  const u = { id: "u", getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, sendMessage() {} };
  ok(P.placeBeacon(u, over, { x: 10, y: 70, z: 10 }) === true && set[0][0] === P.PAD_BLOCK && set[0][1].y === 70, "first abduction: a beacon on the ground nearby");
  ok(P.placeBeacon(u, over, { x: 50, y: 70, z: 50 }) === false && set.length === 1, "only the first time");
  const src = fs.readFileSync(`${process.env.QOL_BP}/scripts/ufo.js`, "utf8"); ok(src.includes("placeBeacon(p") && src.includes('hasTag?.("qol_beacon")'), "the abduction places it, and the saucer's tidy-up leaves its beam alone");
}
console.log(fails ? `${fails} FAILED` : "ALL PASSED"); process.exit(fails ? 1 : 0);
