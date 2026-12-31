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

const booms = [], beams0 = [], hurt = [], slots = Array(9).fill(undefined);
let wall, inRay = [];
const mob = (id, fam, distance) => ({ distance, entity: { id, typeId: id, getComponent: (c) => (c === "minecraft:health" ? (fam === "item" ? undefined : {}) : c !== "minecraft:type_family" ? undefined : { hasTypeFamily: (f) => f === fam }), applyDamage: (n, o) => hurt.push([id, n, o]) } });
const dim = { id: "minecraft:overworld", runCommand() {}, getBlock: () => undefined, getEntities: () => [], createExplosion: (at, r, o) => booms.push([r, o]),
  getBlockFromRay: () => wall, getEntitiesFromRay: () => inRay,
  spawnEntity: (id, at) => { const e = { typeId: id, at, props: {}, gone: false, setRotation() {}, setProperty: (k, v) => { e.props[k] = v; }, remove: () => { e.gone = true; } }; beams0.push(e); return e; } };
const p = { id: "p", dimension: dim, location: { x: 0, y: 64, z: 0 }, selectedSlotIndex: 0, getHeadLocation: () => ({ x: 0, y: 65.6, z: 0 }), getViewDirection: () => ({ x: 1, y: 0, z: 0 }),
  getComponent: () => ({ container: { size: 9, getItem: (i) => slots[i], setItem: (i, v) => { slots[i] = v; } } }), onScreenDisplay: { setActionBar() {} } };
const G1 = "qol:laser_gun_copper"; slots[0] = { typeId: G1 }; slots[1] = { typeId: "qol:tantalum_nugget", amount: 64 };
p.getEntitiesFromViewDirection = () => []; p.getGameMode = () => "survival"; p.getVelocity = () => ({ x: 0, y: 0, z: 0 }); p.playSound = () => {}; p.runCommand = () => {};
const calm = () => 0.5;
inRay = [mob("far", "monster", 20), mob("p", "player", 0.1), mob("drop", "item", 3), mob("near", "monster", 8)];
system.currentTick = 100; ok(L.fire(p, G1) === "shot" && hurt.length === 1 && hurt[0][0] === "near" && hurt[0][1] === 7 && hurt[0][2].damagingEntity === p, "hitscan: at once, only the nearest living thing, never yourself, copper 3.5 hearts");
const b0 = beams0[0]; ok(b0.typeId === "qol:beam" && b0.props["qol:colour"] === 2 && Math.abs(b0.props["qol:yaw"] + 90) < 8 && Math.abs(b0.props["qol:pitch"]) < 5 && L.GUN_WAIT === 12, `one blue beam pointing where you look (yaw ${b0.props["qol:yaw"].toFixed(1)})`);
ok(b0.props["qol:length"] > 6 && b0.props["qol:length"] < 8, "and it ends at what it hit: " + b0.props["qol:length"].toFixed(1));
system.__flush(); ok(b0.gone, "the beam disappears");
ok(L.fire(p, G1) === "no", "not twice in the same moment");
inRay = [mob("behind", "monster", 9)]; wall = { block: { location: { x: 5, y: 65, z: 0 } }, faceLocation: { x: 0, y: 0.5, z: 0 } }; hurt.length = 0;
system.currentTick = 200; ok(L.fire(p, G1) === "shot" && booms.length === 0 && slots[0] && hurt.length === 0, "a wall stops the ray; your gun never jams, even on the unluckiest roll");
system.currentTick = 300; wall = undefined; inRay = [];
{ L.initLaserGuns(); const n = beams0.length; globalThis.__fire("after", "itemStartUse", { source: p, itemStack: { typeId: G1 } }); for (let t = 0; t < 20; t++) { system.currentTick++; L.laserGunTick(); }
  ok(beams0.length - n === 2, "held for a second: full auto, two bursts (the second rounds come later here), " + (beams0.length - n) + " shots"); globalThis.__fire("after", "itemStopUse", { source: p }); const m = beams0.length; system.currentTick += 20; L.laserGunTick(); ok(beams0.length === m, "released: it stops"); system.__flush(); }
const { beamAngles } = await import("./scripts/lasers.js");
const a1 = beamAngles({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 5 }), a2 = beamAngles({ x: 0, y: 0, z: 0 }, { x: 0, y: 5, z: 0.001 });
ok(Math.abs(a1.yaw) < 1e-9 && a1.length === 5 && a2.pitch < -89, "angles: south is yaw 0, straight up is pitch -90");
{ // the gun alien: his invisible arrow becomes a ray at the player, other aliens are passed through
  const { lasersTick } = await import("./scripts/lasers.js"); const alien = { id: "al", typeId: "qol:alien_gun", location: { x: 0, y: 64, z: 0 }, hasTag: () => false, getComponent: () => undefined };
  let removed = false; const arrow = { typeId: "qol:laser_red", location: { x: 0, y: 64.4, z: 0 }, getComponent: () => ({ owner: alien }), remove: () => { removed = true; } };
  const d2 = { ...dim, getEntities: (q) => (q.type === "qol:laser_red" ? [arrow] : []), getPlayers: () => [{ location: { x: 10, y: 64, z: 0 } }] };
  const R = Math.random; Math.random = () => 0.5; inRay = [mob("mate", "qol_alien", 2), mob("victim", "player", 8)]; hurt.length = 0; world.getAllPlayers = () => [{ dimension: d2 }]; lasersTick(); Math.random = R;
  ok(removed && hurt.length === 1 && hurt[0][0] === "victim" && hurt[0][1] === 1, "alien shot: instant, half a heart, not his own kind");
}
{ // 2.22.0: ammo, shotguns, the cat, the retired blaster
  L.laserGunForget("p"); const nug = () => slots.reduce((n, s) => n + (s?.typeId === L.AMMO ? s.amount : 0), 0);
  slots.fill(undefined); slots[0] = { typeId: G1 }; slots[1] = { typeId: L.AMMO, amount: 5 }; system.currentTick = 1000; inRay = [];
  ok(L.fire(p, G1) === "shot" && nug() === 4, "a handgun opens 1 nugget");
  const SG = "qol:laser_shotgun_iron"; slots[0] = { typeId: SG }; system.currentTick = 1100; hurt.length = 0; const before = beams0.length;
  const m = mob("near", "monster", 3); m.entity.applyKnockback = () => {}; inRay = [m];
  ok(L.fire(p, SG) === "shot" && nug() === 2 && beams0.length - before === 7, "a shotgun burst costs 2 nuggets (the half that was left stays) and draws 7 pellets, " + nug());
  ok(hurt.length === 1 && hurt[0][1] === 21, "all 7 pellets on one close mob are dealt as ONE hit of 10.5 hearts: " + hurt.map((h) => h[1]));
  system.currentTick = 1110; ok(L.fire(p, SG) === "no", "the shotgun is slower");
  slots[1] = undefined; L.laserGunForget("p"); system.currentTick = 1200; ok(L.fire(p, SG) === "empty", "no nuggets, no shot");
  p.getGameMode = () => "creative"; system.currentTick = 1300; ok(L.fire(p, SG) === "shot", "creative needs none"); p.getGameMode = () => "survival";
  let gone = false; const cat = { typeId: "minecraft:ocelot", location: { x: 2, y: 64, z: 0 }, remove: () => { gone = true; } };
  p.getEntitiesFromViewDirection = () => [{ entity: cat }]; system.currentTick = 1400;
  ok(L.fire(p, SG) === "cat" && gone && slots[0].typeId === "qol:postal_shotgun_iron", "a shotgun used on a close cat becomes the postal one");
  p.getEntitiesFromViewDirection = () => []; slots[1] = { typeId: L.AMMO, amount: 4 }; system.currentTick = 1500; const n0 = beams0.length; dim.runCommand = (c) => { (globalThis.__cmds ||= []).push(c); };
  ok(L.fire(p, "qol:postal_shotgun_iron") === "shot" && beams0.slice(n0).some((e) => e.typeId === "qol:cat_shot") && globalThis.__cmds.some((c) => c.includes("mob.cat.hit")) && !globalThis.__cmds.some((c) => c.includes("random.explode")), "postal: the cat's cry and a flying cat");
  ok(L.GUNS["qol:postal_shotgun_iron"].spread < L.GUNS[SG].spread, "and a tighter spread");
  slots[0] = { typeId: L.OLD_BLASTER }; ok(L.swapOld(p) && slots[0].typeId === "qol:laser_gun_iron", "an old Alien Blaster becomes the iron gun");
  for (const f of ["chainsword_thrown", "splash_regen", "cat_shot"]) { const c = json(`entities/${f}.json`)["minecraft:entity"].components; ok(!c["minecraft:health"] && c["minecraft:damage_sensor"], f + ": no health, cannot be hurt"); }
  system.__flush();
}
{ // the beacon on Earth: nothing may be asked above the world's ceiling
  const ow = { heightRange: { min: -64, max: 320 }, getBlock: ({ y }) => { if (y >= 320) throw new Error("out of world"); return { isAir: true, typeId: "minecraft:air" }; } };
  ok(P.openSky(ow, 0, 70, 0) === true, "open sky on Earth is found without errors");
}
const dmg = () => 0;
for (const [g, n] of [["qol:laser_gun_iron", 5], ["qol:laser_gun_gold", 6], ["qol:laser_gun_copper", 7]]) ok(L.GUNS[g].damage === n, `${g}: ${n / 2} hearts`);
for (const [m, g] of [["iron", "iron"], ["copper", "copper"], ["gold", "gold"]]) { const r = json(`recipes/qol_laser_gun_${g}.json`)["minecraft:recipe_shaped"]; ok(r.pattern.join("|") === "MMM|RT " && r.key.M.item === `minecraft:${m}_ingot`, `${g} gun: his shape`); }
const pr = json("recipes/qol_return_pad.json")["minecraft:recipe_shaped"]; ok(pr.pattern.join("|") === "TTT|TRT|TTT", "pad: 8 tantalum round 1 redstone");
const f = json("recipes/qol_tantalum_raw.json")["minecraft:recipe_furnace"]; ok(f.input === "qol:raw_coltan" && f.output === "qol:tantalum", "coltan smelts to tantalum");

// enough to leave
const t = T.nearestTown("plain", G.X0, G.Z0), town = T.build(t);
const count = (id) => town.stocks.reduce((n, s) => n + s.items.filter((i) => i[1] === id).reduce((a, i) => a + i[2], 0), 0);
ok(count("qol:raw_coltan") >= 8 && count("minecraft:redstone") >= 1 && town.boxes.some((b) => b[6] === "crafting_table"), `every town: ${count("qol:raw_coltan")} raw coltan in furnaces, redstone, a crafting table`);
const fsT = await import("node:fs"), dirT = `${process.env.QOL_BP}/structures/qol/`, inTomb = (id) => fsT.readdirSync(dirT).some((f) => f.startsWith("tomb_") && fsT.readFileSync(dirT + f).includes(id));
ok(inTomb("qol:coltan_ore") && C.LOOT.treasure.some((i) => i[0] === "qol:tantalum") && inTomb("minecraft:furnace"), "the complex: exposed coltan, tantalum in the treasure, a furnace");
let veins = 0; for (let x = 0; x < 64; x++) for (let y = 40; y < 72; y++) for (let z = 0; z < 64; z++) if (G.coltanAt(x, y, z)) veins++;
ok(veins > 2000 && veins < 15000, `large coltan veins: ${veins} blocks in a 64 x 32 x 64 sample`);
let biggest = 0; for (let cx = 0; cx < 6; cx++) for (let cz = 0; cz < 6; cz++) { let n = 0; for (let x = 0; x < 11; x++) for (let y = 0; y < 11; y++) for (let z = 0; z < 11; z++) if (G.coltanAt(cx * 11 + x, 44 + y, cz * 11 + z)) n++; biggest = Math.max(biggest, n); }
ok(biggest > 100, "a vein holds well over 100 blocks: " + biggest);
const seen = new Set(), by = {}; for (const c of ["orange", "red", "white", "brown"]) for (let x = 0; x < 80; x++) for (let y = 40; y < 70; y++) for (let z = 0; z < 40; z++) { const m = G.mineral(c + "_terracotta", x, y, z); seen.add(m); if (m.startsWith("qol:")) (by[c] ||= new Set()).add(m); }
ok(!by.orange && [...by.red][0].endsWith("iron_ore") && by.red.size === 1 && [...by.white][0].endsWith("gold_ore") && by.white.size === 1 && [...by.brown][0].endsWith("redstone_ore") && by.brown.size === 1, "one ore per colour: red iron, cream gold, brown redstone, none in orange");
ok(G.mineral("red_sand", 1, 50, 1) === "red_sand" && ![...seen].includes("qol:coltan_ore"), "nothing in sand; coltan only in plain terracotta");
const rpRoot = process.env.QOL_RP, terr = JSON.parse(fs.readFileSync(rpRoot + "/textures/terrain_texture.json")).texture_data;
ok([...seen].filter((i) => i.startsWith("qol:")).every((i) => { const n = i.slice(4); return terr["qol_" + n] && fs.existsSync(`${rpRoot}/textures/blocks/qol_${n}.png`) && json(`blocks/${n}.json`) && json(`loot_tables/blocks/qol_${n}.json`); }), "every ore block has a texture and a drop");
// real terrain
const found = new Set(); for (let i = 0; i < 40; i++) { const cx = Math.floor((G.LANDING.x + i * 48) / 16), cz = Math.floor((G.LANDING.z + 120) / 16); for (const b of G.chunkBoxes(cx, cz).boxes) if (b[6].startsWith("qol:")) found.add(b[6]); }
ok(found.has("qol:coltan_ore") && found.size >= 3, "real Mars ground around the landing field holds: " + [...found].join(" "));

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
