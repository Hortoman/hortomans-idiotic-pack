// 2.1.13 (micropatch M5): the Kippa; 2.1.14: gentiles are insulted and fined, recipe. Run (from QoL_BP): sh tests/run_tests.sh kippa_test.mjs
import fs from "fs";
import { system } from "@minecraft/server";
const K = await import("./scripts/kippa.js");
const F = await import("./scripts/faith.js");
const CFG = await import("./scripts/config.js");
await import("./scripts/days.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
let N = 0;
function mk(faith, circ, on = true) {
  const id = "k" + (++N), props = {};
  const p = { id, typeId: "minecraft:player", msgs: [], effects: [], head: null, mode: "survival", playSound() {}, getGameMode() { return this.mode; }, sendMessage(m) { this.msgs.push(m); }, addEffect(n, d, o) { this.effects.push([n, d, o?.amplifier]); }, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; },
    getComponent(n) { return n === "minecraft:equippable" ? { getEquipmentSlot: () => ({ getItem: () => (p.head ? { typeId: p.head } : undefined) }) } : { container: { addItem: (it) => { p.given = it.typeId; } } }; } };
  if (circ) F.setCirc(p, 1); F.setFaith(p, faith);
  props["qol:cfg"] = JSON.stringify({ faith: on }); CFG.forgetCfg(id); return p;
}
const setTime = (day, tod) => { globalThis.__day = day; globalThis.__tod = tod; globalThis.__abs = day * 24000 + tod; };
let tk = 0; const put = (p) => { p.head = null; K.kippaTick(p, (tk += 10)); p.head = "qol:kippa"; K.kippaTick(p, (tk += 10)); };
system.currentTick = 100000; const SAT = 6;
{ setTime(SAT, 6000);
  const a = mk("atheist", true); put(a); ok(F.getFaith(a) === "jewish" && a.msgs.some((m) => /now Jewish/.test(m)), "circumcised atheist, Sabbath: becomes Jewish");
  for (const f of ["christian", "satanist", "muslim"]) { const p = mk(f, true); put(p); ok(F.getFaith(p) === "jewish" && F.getCirc(p) === 1, `a circumcised ${f} becomes Jewish too`); }
  const u = mk("atheist", false); put(u); ok(F.getFaith(u) === "atheist" && u.msgs.some((m) => /circumcised/.test(m)), "uncircumcised: message only");
  const j = mk("jewish", true); put(j); ok(j.effects.length === 1 && j.effects[0][0] === "strength", "a Jew: observance buff: " + JSON.stringify(j.effects[0]));
  j.head = null; K.kippaTick(j, (tk += 10)); j.head = "qol:kippa"; K.kippaTick(j, (tk += 10)); ok(j.effects.length === 1, "put on again inside the cooldown: nothing");
  const l = mk("jewish", true); l.head = "qol:kippa"; K.kippaTick(l, (tk += 10)); ok(l.effects.length === 0, "already on at the first look: state only");
  const s = mk("atheist", true); s.head = null; K.kippaTick(s, 10); s.head = "qol:kippa"; K.kippaTick(s, 15); ok(F.getFaith(s) === "atheist", "only every 10th tick looks");
  const off = mk("atheist", true, false); put(off); ok(F.getFaith(off) === "atheist", "religion off: nothing");
  setTime(5, 6000); const f = mk("atheist", true); put(f); ok(F.getFaith(f) === "atheist", "Friday: nothing");
  setTime(SAT, 14000); const n = mk("atheist", true); put(n); ok(F.getFaith(n) === "atheist", "Saturday night is outside the sunlit window: nothing");
  setTime(SAT, 6000); const g = mk("atheist", true); ok(K.giveKippa(g) && g.given === "qol:kippa", "test menu helper gives the item");
}

// ---- 2.1.14: gentiles in a Kippa ----
const score = (p) => Number(p.getDynamicProperty("qol:idiot")) || 0;
const insulted = (p) => p.msgs.some((m) => /not Jewish, idiot/.test(m));
{ setTime(5, 6000);   // a Friday: no conversion possible, still an idiot
  for (const f of ["atheist", "christian", "satanist", "muslim"]) { const p = mk(f, true); put(p); ok(insulted(p) && score(p) === (f === "atheist" ? 20 : 10) && F.getFaith(p) === f, `${f} in a Kippa on a Friday: told so, +10 idiot points (x2 for the atheist, M8), faith unchanged`); }
  const j = mk("jewish", true); put(j); ok(!insulted(j) && score(j) === 0, "a Jew is never insulted and gets no points");
  setTime(SAT, 6000);
  const c = mk("atheist", true); put(c); ok(insulted(c) && score(c) === 20 && F.getFaith(c) === "jewish" && c.msgs.some((m) => /now Jewish/.test(m)), "Sabbath, circumcised gentile: insulted AND converted (both messages, +10)");
  const u = mk("atheist", false); put(u); ok(insulted(u) && score(u) === 20 && u.msgs.some((m) => /circumcised/.test(m)) && F.getFaith(u) === "atheist", "Sabbath, uncircumcised: insulted, +10, the circumcision message, no conversion");
  const o = mk("atheist", true, false); put(o); ok(!insulted(o) && score(o) === 0, "religion off: no insult, no points");
  const cr = mk("atheist", true); cr.mode = "creative"; put(cr); ok(insulted(cr) && score(cr) === 0, "creative: the message, but the idiot meter ignores creative (no points)");
  const m = mk("atheist", false); setTime(5, 6000); put(m); const first = score(m); m.head = null; K.kippaTick(m, (tk += 10)); m.head = "qol:kippa"; K.kippaTick(m, (tk += 10)); ok(first === 20 && score(m) === 40, "every time it goes on again: +10 again");
  ok(K.KIPPA_IDIOT === 10, "KIPPA_IDIOT is 10");
}
{ const RP = process.env.QOL_RP, BP = RP.replace("QoL_RP", "QoL_BP");
  const COL = ["white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black"];
  const lang = fs.readFileSync(RP + "/texts/en_US.lang", "utf8"), tex = JSON.parse(fs.readFileSync(RP + "/textures/item_texture.json", "utf8")).texture_data;
  ok(!fs.existsSync(BP + "/recipes/kippa.json"), "the old any-wool recipe is gone (2.1.28: one Kippa per colour; 2.2.10: the cap geometry qol_kippa.geo.json is the NEW model)");
  let all = true, why = "";
  for (const c of COL) {
    const id = c === "white" ? "qol:kippa" : `qol:kippa_${c}`, key = id.replace(":", "_"), icon = c === "white" ? "qol_kippa_icon" : `qol_kippa_icon_${c}`;   // 2.4.0: icon keys renamed (unique short names)
    try {
      const r = JSON.parse(fs.readFileSync(`${BP}/recipes/${key}.json`, "utf8"))["minecraft:recipe_shapeless"];
      if (!(r.result.item === id && r.tags.includes("crafting_table") && r.ingredients.length === 6 && r.ingredients.filter((i) => i.item === `minecraft:${c}_wool`).length === 5 && r.ingredients.filter((i) => i.item === "qol:foreskin").length === 1)) throw new Error("recipe");
      const it = JSON.parse(fs.readFileSync(`${BP}/items/${key}.json`, "utf8"))["minecraft:item"];
      if (!(it.description.identifier === id && it.components["minecraft:wearable"].slot === "slot.armor.head" && it.components["minecraft:wearable"].protection === 0 && it.components["minecraft:max_stack_size"] === 1 && it.components["minecraft:icon"].textures.default === icon)) throw new Error("item");
      const at = JSON.parse(fs.readFileSync(`${RP}/attachables/${key}.json`, "utf8"))["minecraft:attachable"].description;
      if (!(at.identifier === id && at.geometry.default === "geometry.qol_kippa" && at.render_controllers[0] === "controller.render.qol_kippa" && at.materials.default === "entity_alphatest" && at.textures.default === `textures/attachable/${key}`)) throw new Error("attachable");
      if (!(fs.existsSync(`${RP}/${at.textures.default}.png`) && fs.existsSync(`${RP}/textures/items/${icon}.png`) && tex[icon] && lang.includes(`item.${id}=`))) throw new Error("art / icon / name");
    } catch (e) { all = false; why += ` ${c}:${e.message}`; }
  }
  ok(all, "16 Kippas: recipe (5 wool of the colour + Foreskin, shapeless), item (wearable, protection 0, stack 1), attachable (2.2.10 small cap geometry + item_default controller), texture, icon, name" + why);
  ok(/item.qol:kippa=White Kippa/.test(lang) && K.isKippa("qol:kippa") && K.isKippa("qol:kippa_red") && !K.isKippa("qol:kippa_") === false && !K.isKippa("minecraft:iron_helmet") && !K.isKippa(undefined), "isKippa: the white id, every colour, nothing else");
}
{ const p = mk("atheist", true); setTime(SAT, 6000); p.head = null; K.kippaTick(p, (tk += 10)); p.head = "qol:kippa_red"; K.kippaTick(p, (tk += 10)); ok(F.getFaith(p) === "jewish", "a RED Kippa works like the white one (Sabbath conversion)"); }
console.log(fails ? `\n${fails} FAILED` : "\nall passed"); process.exit(fails ? 1 : 0);
