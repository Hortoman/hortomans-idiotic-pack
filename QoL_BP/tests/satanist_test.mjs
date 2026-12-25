// 2.1.15 (micropatch M7): Dead Bat, Dark Pact, baby-kill observance. Run (from QoL_BP): sh tests/run_tests.sh satanist_test.mjs
import fs from "fs";
import { __subs, system } from "@minecraft/server";
const S = await import("./scripts/satanist.js");
const F = await import("./scripts/faith.js");
const CFG = await import("./scripts/config.js");
await import("./scripts/days.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const fire = (name, ev) => (__subs[name] || []).forEach((f) => f(ev));
const setTime = (day, tod) => { globalThis.__day = day; globalThis.__tod = tod; globalThis.__abs = day * 24000 + tod; };
S.initSatanist();
const drops = [], dim = { id: "minecraft:overworld", spawnItem(i, l) { drops.push([i.typeId, i.amount, { ...l }]); } };
let N = 0;
function mk(faith, circ, o = {}) {
  const id = "s" + (++N), props = {};
  const p = { id, typeId: "minecraft:player", dimension: dim, location: { x: 1, y: 64, z: 2 }, msgs: [], effects: [], mode: o.mode ?? "survival", hand: o.hand, getGameMode() { return this.mode; }, sendMessage(m) { this.msgs.push(m); },
    addEffect(n, d, x) { this.effects.push([n, d, x?.amplifier]); }, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, given: [],
    getComponent(n) { if (n === "minecraft:equippable") return { getEquipmentSlot: () => ({ getItem: () => p.hand, setItem: (i) => { p.hand = i; } }) }; return { container: { addItem: (it) => p.given.push(it.typeId) } }; } };
  if (circ) F.setCirc(p, 1); F.setFaith(p, faith);
  props["qol:cfg"] = JSON.stringify({ allOn: true, faith: o.on !== false }); CFG.forgetCfg(id); return p;
}
const mob = (type, baby = false) => ({ typeId: type, dimension: dim, location: { x: 7, y: 70, z: 8 }, getComponent: (n) => (n === "minecraft:is_baby" && baby ? {} : undefined) });
const kill = (killer, dead) => fire("after.entityDie", { deadEntity: dead, damageSource: { damagingEntity: killer } });
const use = (p, id = "qol:dark_pact") => fire("after.itemCompleteUse", { source: p, itemStack: p.hand ?? { typeId: id } });
system.currentTick = 200000;

// Dead Bat
{ const p = mk("atheist", false); drops.length = 0; kill(p, mob("minecraft:bat")); ok(drops.length === 1 && drops[0][0] === "qol:dead_bat" && drops[0][1] === 1 && drops[0][2].y === 70, "killing a bat drops one Dead Bat where it died"); }
{ const p = mk("atheist", false); drops.length = 0; kill(p, mob("minecraft:cow")); kill(p, mob("minecraft:zombie")); ok(drops.length === 0, "other mobs drop no Dead Bat"); }
{ const p = mk("atheist", false, { on: false }); drops.length = 0; kill(p, mob("minecraft:bat")); ok(drops.length === 1, "2.5.0: religion off: the Dead Bat still drops"); }
{ drops.length = 0; kill(undefined, mob("minecraft:bat")); kill({ typeId: "minecraft:zombie" }, mob("minecraft:bat")); ok(drops.length === 0, "a bat dying without a player killer drops nothing"); }

// Dark Pact
for (const f of ["atheist", "christian", "jewish", "muslim"]) { const p = mk(f, true, { hand: { typeId: "qol:dark_pact", amount: 2 } }); use(p); ok(F.getFaith(p) === "satanist" && F.getCirc(p) === 1 && p.msgs.some((m) => /Dark Pact/.test(m)), `${f} eats it: Satanist, circumcision kept`); }
{ const p = mk("atheist", false, { hand: { typeId: "qol:dark_pact", amount: 1 } }); use(p); ok(F.getFaith(p) === "satanist" && F.getCirc(p) === 0, "uncircumcised atheist can eat it too"); }
{ const p = mk("satanist", false, { hand: { typeId: "qol:dark_pact", amount: 1 } }); use(p); ok(F.getFaith(p) === "satanist" && p.msgs.some((m) => /already/.test(m)), "a Satanist: told so (the eaten pact is wasted by the game)"); }
{ const p = mk("atheist", false, { hand: { typeId: "qol:dark_pact", amount: 1 }, mode: "creative" }); use(p); ok(F.getFaith(p) === "satanist", "creative: converts"); }
{ const p = mk("atheist", false, { hand: { typeId: "qol:dark_pact", amount: 1 }, on: false }); use(p); ok(F.getFaith(p) === "atheist" && p.msgs.length === 0, "religion off: inert item"); }
{ const p = mk("atheist", false, { hand: { typeId: "minecraft:stick", amount: 1 } }); fire("after.itemCompleteUse", { source: p, itemStack: p.hand }); ok(F.getFaith(p) === "atheist", "other items do nothing"); }

// Baby kill observance: only a Satanist, only on Black Sabbath night (Saturday, outside the sunlit window)
{ setTime(6, 15000); system.currentTick += 10000; const p = mk("satanist", false); kill(p, mob("minecraft:pig", true)); ok(p.effects.length === 1 && p.effects[0][0] === "speed", "Satanist kills a baby on Black Sabbath night: observance buff " + JSON.stringify(p.effects[0]));
  kill(p, mob("minecraft:cow", true)); ok(p.effects.length === 1, "a second baby inside the cooldown: nothing"); }
{ setTime(6, 15000); system.currentTick += 10000; const p = mk("satanist", false); kill(p, mob("minecraft:pig", false)); ok(p.effects.length === 0, "an adult mob does not count"); }
{ setTime(6, 6000); system.currentTick += 10000; const p = mk("satanist", false); kill(p, mob("minecraft:pig", true)); ok(p.effects.length === 0, "Saturday daytime is the Sabbath, not Black Sabbath: nothing"); }
{ setTime(2, 15000); system.currentTick += 10000; const p = mk("satanist", false); kill(p, mob("minecraft:pig", true)); ok(p.effects.length === 0, "another night: nothing"); }
{ setTime(6, 15000); system.currentTick += 10000; for (const f of ["atheist", "christian", "jewish"]) { const p = mk(f, true); kill(p, mob("minecraft:pig", true)); ok(p.effects.length === 0 && p.msgs.length === 0, `${f}: no effect and no message`); } }
{ setTime(6, 15000); system.currentTick += 10000; const p = mk("satanist", false, { on: false }); kill(p, mob("minecraft:pig", true)); ok(p.effects.length === 0, "religion off: nothing"); }

// files
{ const RP = process.env.QOL_RP, BP = process.env.QOL_BP, tex = JSON.parse(fs.readFileSync(RP + "/textures/item_texture.json", "utf8")).texture_data, lang = fs.readFileSync(RP + "/texts/en_US.lang", "utf8");
  for (const n of ["dead_bat", "dark_pact"]) { const it = JSON.parse(fs.readFileSync(`${BP}/items/${n}.json`, "utf8"))["minecraft:item"]; ok(it.description.identifier === `qol:${n}` && tex[`qol_${n}`] && fs.existsSync(`${RP}/${tex[`qol_${n}`].textures}.png`) && lang.includes(`item.qol:${n}=`), `item file, icon, texture key and lang name exist for ${n}`); }
  { const c = JSON.parse(fs.readFileSync(BP + "/items/dark_pact.json", "utf8"))["minecraft:item"].components; ok(c["minecraft:food"]?.can_always_eat === true && c["minecraft:use_modifiers"]?.use_duration > 0, "item: a food that can always be eaten, like the Foreskin"); }
  const r = JSON.parse(fs.readFileSync(BP + "/recipes/dark_pact.json", "utf8"))["minecraft:recipe_shapeless"];
  ok(r.result.item === "qol:dark_pact" && r.ingredients.map((i) => i.item).sort().join() === "qol:dead_bat,qol:foreskin" && r.tags.includes("crafting_table"), "recipe: Dead Bat + Foreskin -> Dark Pact");
  const g = mk("atheist", false); ok(S.giveSatanItem(g, "qol:dead_bat") && g.given[0] === "qol:dead_bat", "test menu helper gives items");
}
console.log(fails ? `\n${fails} FAILED` : "\nall passed"); process.exit(fails ? 1 : 0);
