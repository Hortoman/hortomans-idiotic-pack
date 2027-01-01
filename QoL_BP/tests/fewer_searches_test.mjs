// The four trims of 2.71: reins, armour, taming and gun-alien lasers look less often and still do all they did. Families are read from the entity files.
import { readFileSync, readdirSync } from "node:fs";
import { world, system, ItemStack } from "@minecraft/server";
const BP = process.env.QOL_BP, ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const M = await import("./scripts/mounts.js"), R = await import("./scripts/refill.js"), L = await import("./scripts/lasers.js");
const files = new Map(readdirSync(`${BP}/entities`).filter((f) => f.endsWith(".json")).map((f) => JSON.parse(readFileSync(`${BP}/entities/${f}`, "utf8"))["minecraft:entity"]).map((e) => [e.description.identifier, e]));
const familiesOf = (id, group) => { const e = files.get(id), f = (o) => o?.["minecraft:type_family"]?.family; return f(e.component_groups?.[group]) ?? f(e.components) ?? []; };

// ---- taming: every wild mount is found, the wild soldier ant too, by two searches and not one for each kind
let ents = [], searches = [];
const fits = (e, o) => !e.gone && (!o.type || e.typeId === o.type) && (!o.families || o.families.every((f) => e.families.includes(f))) && !(o.excludeFamilies ?? []).some((f) => e.families.includes(f)) && Math.hypot(e.location.x - o.location.x, e.location.z - o.location.z) <= o.maxDistance;
const dim = { id: "overworld", getEntities: (o) => { searches.push(o); return ents.filter((e) => fits(e, o)); }, spawnItem() {} };
let head, hand = "minecraft:air", worn = {}, bagReads = 0, slots = new Array(36).fill(undefined), hidden = new Set(["qol_pheromone"]);
const box = { size: 36, getItem: (i) => { bagReads++; return i === p.selectedSlotIndex && hand !== "minecraft:air" ? { typeId: hand } : slots[i]; }, setItem: (i, v) => { slots[i] = v; } };
const p = { id: "p", typeId: "minecraft:player", dimension: dim, location: { x: 0, y: 64, z: 0 }, selectedSlotIndex: 0, sendMessage() {}, onScreenDisplay: { setActionBar() {} }, getGameMode: () => "survival", hasTag: (t) => hidden.has(t), addEffect() {},
  getDynamicProperty: () => undefined, setDynamicProperty() {}, getViewDirection: () => ({ x: 1, y: 0, z: 0 }),
  getComponent(k) { if (k === "minecraft:inventory") return { container: box }; if (k === "minecraft:equippable") return { getEquipment: (s) => { armourReads++; return s === "Head" && head ? head : worn[s]; }, setEquipment: (s, v) => { worn[s] = v; } }; if (k === "minecraft:riding" && this.mount) return { entityRidingOn: this.mount }; } };
let armourReads = 0;
world.getAllPlayers = () => [p]; globalThis.__tod = 15000;
const beast = (typeId, families) => ({ id: typeId, typeId, families, isValid: true, dimension: dim, location: { x: 3, y: 64, z: 0 }, tame: false, hasTag: () => false, setProperty() {}, getProperty: () => 2,
  getComponent(k) { if (k === "minecraft:is_tamed") return this.tame ? {} : undefined; if (k === "minecraft:tameable") return { tame: () => true }; }, triggerEvent(e) { if (e === "qol:tamed") this.tame = true; } });
for (const [id, def] of Object.entries(M.MOUNTS)) {
  if (id === "qol:black_phoenix") continue;            // nobody tames it with food: it hatches or gives itself to whoever saved it (phoenix_egg.js, phoenix_nest.js)
  hand = id === "qol:scorpion" ? "minecraft:soul_lantern" : "minecraft:air"; head = def.calms === M.wearsHead ? new ItemStack(M.HEAD, 1) : undefined;
  const m = beast(id, familiesOf(id, "qol:wild")); ents = [m]; searches = []; let own = 0;
  for (let i = 0; i < M.FEEDS + 1; i++) { ents.push({ id: "i" + i, typeId: "minecraft:item", families: [], location: { x: 3, y: 64, z: 1 }, getComponent: () => ({ itemStack: new ItemStack([...def.food][0], 1) }), remove() { this.gone = true; } }); system.currentTick += M.FEED_GAP + 1; M.feedStep(); }
  own = searches.filter((o) => o.type !== "minecraft:item").length / (M.FEEDS + 1);
  ok(m.tame && own === 2, `${def.name}: found wild and tamed with ${own} searches a step`);
}
{ const m = beast("qol:soldier_ant", familiesOf("qol:soldier_ant", "qol:tamed")); m.tame = true; ents = [m]; ok(m.families.includes("qol_mount") && !familiesOf("qol:soldier_ant", "qol:wild").includes("qol_mount"), "the soldier ant joins the family qol_mount only when tamed"); }

// ---- reins: gone at once when you get off; the bag of someone on foot is read once in 100 ticks
hand = "minecraft:air"; head = undefined; ents = []; const horse = beast("qol:solifuge", []); horse.tame = true;
system.currentTick = 100001; while (system.currentTick % 100 !== 40) system.currentTick++;
p.mount = horse; M.reinsStep(); ok(slots.some((s) => s?.typeId === M.REINS), "reins on mounting");
p.mount = undefined; system.currentTick += 5; M.reinsStep(); ok(!slots.some((s) => s?.typeId === M.REINS), "taken back the moment you get off");
bagReads = 0; slots[20] = new ItemStack(M.REINS, 1); let steps = 0; while (slots[20] && steps < 40) { system.currentTick += 5; M.reinsStep(); steps++; }
ok(steps <= 20, `reins left over from an older session vanish within 100 ticks (${steps * 5})`);
bagReads = 0; for (let i = 0; i < 20; i++) { system.currentTick += 5; M.reinsStep(); } ok(bagReads === 36, `on foot: ${bagReads} slots read in 100 ticks, not 720`);

// ---- armour: a broken piece is replaced as before; at rest it is looked at once a second
R.initRefill(); slots = new Array(36).fill(undefined);
const piece = (id, left) => ({ typeId: id, amount: 1, getComponent: (k) => (k === "minecraft:durability" ? { maxDurability: 100, damage: 100 - left } : undefined), isStackableWith: () => false });
const run = (n) => { for (let i = 0; i < n; i++) { system.currentTick++; R.refillTick(p); } };
const hit = () => globalThis.__fire("after", "entityHurt", { hurtEntity: p });
worn = { Chest: piece("minecraft:iron_chestplate", 14) }; slots[12] = piece("minecraft:diamond_chestplate", 90); run(25);
hit(); worn.Chest = piece("minecraft:iron_chestplate", 6); run(12); hit(); worn.Chest = undefined; run(2);
ok(worn.Chest?.typeId === "minecraft:diamond_chestplate" && !slots[12], "worn down between two looks, then broken by a hit: the next best piece goes on");
slots[12] = piece("minecraft:iron_chestplate", 90); run(60); worn.Chest = undefined; run(60); ok(!worn.Chest, "taken off by hand: nothing is put on");
armourReads = 0; run(200); ok(armourReads === 40, `at rest: ${armourReads} looks in 200 ticks, not 800`);

// ---- lasers: nothing is searched until the game says one appeared
let arrows = [], looks = 0, shots = 0;
const sky = { getEntities: (o) => { if (o.type === "qol:laser_red") { looks++; return arrows.filter((a) => !a.gone); } return []; }, getPlayers: () => [], runCommand() {}, spawnParticle() {} };
const gunner = { id: "al", typeId: "qol:alien_gun", location: { x: 0, y: 64, z: 0 }, hasTag: () => false, getComponent: () => undefined };
const arrow = () => ({ typeId: "qol:laser_red", location: { x: 0, y: 64.4, z: 0 }, getComponent: () => ({ owner: gunner }), remove() { this.gone = true; shots++; } });
world.getAllPlayers = () => [{ dimension: sky }]; Math.random = () => 0.5;
const wait = (n) => { looks = 0; for (let i = 0; i < n; i++) { system.currentTick++; L.lasersTick(); } return looks; };
L.initLasers(); ok(wait(200) === 20, "before the first shot: one look in 10 ticks");
const a = arrow(); arrows = [a]; globalThis.__fire("after", "entitySpawn", { entity: a }); system.currentTick++; L.lasersTick(); ok(shots === 1, "a shot is answered on the very next tick");
wait(60); ok(wait(400) === 0, "after it: no search at all while nobody shoots");
const b = arrow(); arrows = [b]; globalThis.__fire("after", "entitySpawn", { entity: b }); wait(1); ok(shots === 2, "and the next shot is caught as well");
{ // a game that does not announce lasers: the slow look finds one, and from then on every tick is searched, as it was
  const D = await import("./scripts/lasers.js?again"); const c = arrow(); arrows = [c]; for (let i = 0; i < 10; i++) { system.currentTick++; D.lasersTick(); }
  looks = 0; for (let i = 0; i < 20; i++) { system.currentTick++; D.lasersTick(); } ok(shots === 3 && looks === 20, "a shot nobody announced is still answered, and the search goes back to every tick");
}
