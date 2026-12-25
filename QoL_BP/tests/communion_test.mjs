// 2.1.12 (micropatch M4): Foreskin Regeneration Potion, Communion, recipes, Christian observance. Run (from QoL_BP): sh tests/run_tests.sh communion_test.mjs
import fs from "fs";
import { __subs, system } from "@minecraft/server";
const C = await import("./scripts/communion.js");
const F = await import("./scripts/faith.js");
const CFG = await import("./scripts/config.js");
await import("./scripts/days.js");   // registers the calendar check observe() needs
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const fire = (name, ev) => (__subs[name] || []).forEach((f) => f(ev));
const flush = () => system.__flush();
C.initCommunion();
let N = 0;
function mkPlayer(faith = "atheist", o = {}) {
  const id = "p" + (++N), props = {};
  const p = { id, name: id, typeId: "minecraft:player", msgs: [], effects: [], getGameMode: () => "survival", sendMessage(m) { this.msgs.push(m); }, addEffect(n, d, a) { this.effects.push([n, d, a]); }, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; } };
  if (o.circ || faith === "jewish" || faith === "muslim") F.setCirc(p, 1);
  F.setFaith(p, faith);
  p.setDynamicProperty("qol:cfg", JSON.stringify({ faith: o.on !== false, allOn: true })); CFG.forgetCfg(id);
  return p;
}
const setTime = (day, tod) => { globalThis.__day = day; globalThis.__tod = tod; globalThis.__abs = day * 24000 + tod; };
const drink = (p) => fire("after.itemCompleteUse", { source: p, itemStack: { typeId: "qol:regen_potion" } });
const eat = (p) => fire("after.itemCompleteUse", { source: p, itemStack: { typeId: "qol:communion" } });
const start = (p) => { const e = { source: p, itemStack: { typeId: "qol:communion" }, cancel: false }; fire("before.itemUse", e); flush(); return e; };
const sunday = 0, monday = 1; system.currentTick = 100000;

// ---------- 1. the potion ----------
{ const a = mkPlayer("atheist", { circ: true }); drink(a); ok(F.getCirc(a) === 0 && F.getFaith(a) === "atheist" && a.msgs.some((m) => /grown back/.test(m)), "an atheist: foreskin regrown, faith unchanged");
  const a2 = mkPlayer("atheist"); drink(a2); ok(F.getCirc(a2) === 0 && a2.msgs.some((m) => /Nothing to regrow/.test(m)), "already uncircumcised: nothing to regrow");
  const ch = mkPlayer("christian", { circ: true }); drink(ch); ok(F.getCirc(ch) === 0 && F.getFaith(ch) === "christian", "a Christian: regrown, STAYS Christian");
  const sa = mkPlayer("satanist", { circ: true }); drink(sa); ok(F.getCirc(sa) === 0 && F.getFaith(sa) === "satanist", "a Satanist: regrown, STAYS Satanist");
  const je = mkPlayer("jewish"); drink(je); ok(F.getCirc(je) === 0 && F.getFaith(je) === "atheist" && je.msgs.some((m) => /now Atheist/.test(m)), "a Jew: regrown and becomes atheist (the invariant): " + je.msgs.at(-1));
  const mu = mkPlayer("muslim"); const hooks = []; F.onFaithChange((p, f, t, w) => hooks.push([f, t, w])); drink(mu); ok(F.getFaith(mu) === "atheist" && hooks.some((h) => h[0] === "muslim" && h[1] === "atheist"), "a Muslim: same, and the faith-change hook fires");
  const off = mkPlayer("atheist", { circ: true, on: false }); drink(off); ok(F.getCirc(off) === 1, "religion off: it is just a drink");
}
// ---------- 2. Communion: conversion ----------
{ for (const f of ["atheist", "satanist", "jewish", "muslim"]) { const p = mkPlayer(f); const circ = F.getCirc(p); const e = start(p); eat(p); ok(e.cancel === false && F.getFaith(p) === "christian" && F.getCirc(p) === circ, `a ${f} eating Communion becomes Christian, circumcision unchanged (${circ})`); }
  const off = mkPlayer("satanist", { on: false }); eat(off); ok(F.getFaith(off) === "satanist", "religion off: nothing");
  const sat = mkPlayer("satanist"); const n = []; F.onFaithChange((p, f, t, w) => { if (p === sat) n.push(w); }); eat(sat); ok(n.length === 1 && n[0] === "communion", "the hook sees why = communion");
}
// ---------- 3. Communion: a Christian eats it ANY time (2.1.13) ----------
{ const ch = mkPlayer("christian");
  setTime(monday, 6000); let e = start(ch); eat(ch); ok(e.cancel === false && ch.effects.length === 0 && F.getFaith(ch) === "christian" && ch.msgs.some((m) => /does nothing for you today/.test(m)), "a Christian on a Monday: eats it, no effect at all: " + ch.msgs.at(-1));
  setTime(sunday, 6000); e = start(ch); eat(ch); ok(e.cancel === false && ch.effects.length === 1 && ch.effects[0][0] === "absorption", "on Holy Sunday: the observance buff: " + JSON.stringify(ch.effects[0]));
  eat(ch); ok(ch.effects.length === 2, "a second Communion inside the old 5 minute cooldown REFRESHES the buff");
  setTime(sunday, 13000); const night = mkPlayer("christian"); eat(night); ok(night.effects.length === 0, "Sunday night is not Holy Sunday (the window is the sunlit one): no effect");
  setTime(sunday, 6000); const off = mkPlayer("christian", { on: false }); eat(off); ok(off.effects.length === 0, "religion off: plain food");
  const at = mkPlayer("atheist"); setTime(monday, 6000); eat(at); ok(F.getFaith(at) === "christian" && at.effects.length === 0, "a non-Christian converts any day, with no buff");
}
// ---------- 4. files ----------
{ const BP = process.env.QOL_BP, RP = process.env.QOL_RP;
  const lang = fs.readFileSync(RP + "/texts/en_US.lang", "utf8"), tex = JSON.parse(fs.readFileSync(RP + "/textures/item_texture.json", "utf8")).texture_data;
  const item = (n) => JSON.parse(fs.readFileSync(`${BP}/items/${n}.json`, "utf8"))["minecraft:item"];
  const pot = item("regen_potion"), com = item("communion");
  ok(pot.description.identifier === "qol:regen_potion" && pot.components["minecraft:use_animation"] === "drink" && pot.components["minecraft:food"].can_always_eat && pot.components["minecraft:food"].using_converts_to === "minecraft:glass_bottle", "the potion: a drink, always edible, leaves a glass bottle");
  ok(com.description.identifier === "qol:communion" && com.components["minecraft:food"].can_always_eat, "the Communion: a food item, always edible");
  for (const [id, key] of [["regen_potion", "qol_regen_potion"], ["communion", "qol_communion"]]) ok(tex[key] && fs.existsSync(`${RP}/${tex[key].textures}.png`) && lang.includes(`item.qol:${id}=`), `icon file, texture key and lang name exist for ${id}`);
  ok(/item\.qol:regen_potion=Foreskin Regeneration Potion/.test(lang), "the potion is named Foreskin Regeneration Potion");
  const recipes = ["regen_potion.json", "communion.json"].map((f) => JSON.parse(fs.readFileSync(`${BP}/recipes/${f}`, "utf8"))["minecraft:recipe_shapeless"]);
  const byRes = Object.fromEntries(recipes.map((r) => [r.result.item, r]));
  ok(recipes.length === 2 && recipes.every((r) => r.tags.includes("crafting_table") && r.description.identifier.startsWith("qol:")), "two shapeless crafting-table recipes");
  ok(JSON.stringify(byRes["qol:regen_potion"].ingredients.map((i) => i.item)) === JSON.stringify(["qol:foreskin", "minecraft:potion"]) && byRes["qol:regen_potion"].ingredients[1].data === 0, "potion = Foreskin + water bottle (potion aux 0)");
  ok(JSON.stringify(byRes["qol:communion"].ingredients.map((i) => i.item)) === JSON.stringify(["qol:regen_potion", "minecraft:bread"]), "Communion = potion + bread");
  const known = new Set(fs.readdirSync(BP + "/items").map((f) => JSON.parse(fs.readFileSync(`${BP}/items/${f}`, "utf8"))["minecraft:item"].description.identifier));
  ok(recipes.every((r) => r.ingredients.filter((i) => i.item.startsWith("qol:")).every((i) => known.has(i.item)) && known.has(r.result.item)), "every qol: item named in a recipe has an item file");
}
console.log(fails ? `\n${fails} FAILED` : "\nall passed");
