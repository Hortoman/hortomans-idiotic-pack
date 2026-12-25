// 2.1.21 (micropatch M9): diet penalties. Run (from QoL_BP): sh tests/run_tests.sh diet_test.mjs
import { system, __subs } from "@minecraft/server";
const D = await import("./scripts/diet.js");
const F = await import("./scripts/faith.js");
const CFG = await import("./scripts/config.js");
await import("./scripts/days.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
let N = 0;
function mk(faith, o = {}) {
  const id = "d" + (++N), props = {};
  const p = { id, typeId: "minecraft:player", msgs: [], effects: [], mode: o.mode ?? "survival", playSound() {}, getGameMode() { return this.mode; }, sendMessage(m) { this.msgs.push(m); }, addEffect(n, d, op) { this.effects.push([n, d, op?.amplifier]); }, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, location: { x: 0, y: 64, z: 0 }, removed: [], removeEffect(n) { this.removed.push(n); }, hp: { currentValue: 20, effectiveMax: 20 }, food: { currentValue: 20, effectiveMax: 20 }, sat: { currentValue: 5, setCurrentValue(v) { this.currentValue = v; } },
    getComponent(n) { return { "minecraft:health": this.hp, "minecraft:player.hunger": this.food, "minecraft:player.saturation": this.sat }[n]; } };
  if (faith === "jewish" || faith === "muslim") F.setCirc(p, 1); F.setFaith(p, faith);
  props["qol:cfg"] = JSON.stringify({ allOn: true, faith: o.on !== false }); CFG.forgetCfg(id); return p;
}
const setTime = (day, tod) => { globalThis.__day = day; globalThis.__tod = tod; globalThis.__abs = day * 24000 + tod; };
const eat = (p, id) => (__subs["after.itemCompleteUse"] || []).forEach((f) => f({ source: p, itemStack: { typeId: id } }));
const score = (p) => Number(p.getDynamicProperty("qol:idiot")) || 0;
const eff = (p, n) => p.effects.find((e) => e[0] === n);
system.currentTick = 100000; D.initDiet();
const FRI = 5;
ok(D.FULL.nausea === 15 && D.FULL.weakness === 120 && D.FULL.idiot === 10, "the Christian (full) penalty: Nausea 15 s, Weakness 120 s, +10");
const S = D.scaled(D.FULL); ok(S.nausea === 4 && S.weakness === 30 && S.idiot === 3, "permanent rules are a quarter of it: " + JSON.stringify(S) + " (proportionally less, same effects)");
// Christian
{ setTime(FRI, 6000); for (const m of ["beef", "cooked_beef", "porkchop", "cooked_porkchop", "mutton", "cooked_mutton", "chicken", "cooked_chicken", "rabbit", "cooked_rabbit", "rabbit_stew"]) { const c = mk("christian"); eat(c, "minecraft:" + m); ok(eff(c, "nausea")?.[1] === 300 && eff(c, "weakness")?.[1] === 2400 && score(c) === 10, `christian, Friday, ${m}: full penalty`); }
  const c = mk("christian"); eat(c, "minecraft:cod"); eat(c, "minecraft:salmon"); eat(c, "minecraft:rotten_flesh"); eat(c, "minecraft:bread"); ok(c.effects.length === 0 && score(c) === 0, "fish, rotten flesh, bread: fine");
  setTime(FRI, 14000); const n = mk("christian"); eat(n, "minecraft:beef"); ok(eff(n, "nausea") && score(n) === 10, "Friday night is still Friday");
  setTime(4, 6000); const t = mk("christian"); eat(t, "minecraft:beef"); ok(t.effects.length === 0, "Thursday: meat is fine");
  setTime(6, 6000); const s = mk("christian"); eat(s, "minecraft:beef"); ok(s.effects.length === 0, "Saturday: meat is fine"); }
// Jew / Muslim pork, every day
{ for (const d of [1, 4, 6]) { setTime(d, 6000); const j = mk("jewish"); eat(j, "minecraft:porkchop"); ok(eff(j, "nausea")?.[1] === 80 && eff(j, "weakness")?.[1] === 600 && score(j) === 3, `jew, weekday ${d}, pork: the shorter penalty`); }
  setTime(2, 6000); const j = mk("jewish"); eat(j, "minecraft:beef"); eat(j, "minecraft:cooked_chicken"); ok(j.effects.length === 0, "jew: other meat is fine");
  const m = mk("muslim"); eat(m, "minecraft:cooked_porkchop"); ok(eff(m, "nausea")?.[1] === 80 && score(m) === 3, "muslim, pork: the shorter penalty"); }
// Muslim fast
{ setTime(FRI, 6000); const m = mk("muslim"); eat(m, "minecraft:bread"); ok(eff(m, "nausea")?.[1] === 300 && score(m) === 10, "muslim eating on a sunlit Friday: the full penalty");
  const p = mk("muslim"); eat(p, "minecraft:porkchop"); ok(p.effects.length === 2 && eff(p, "nausea")[1] === 300 && score(p) === 10, "pork during the fast: ONE penalty, the strongest (full)");
  setTime(FRI, 14000); const n = mk("muslim"); eat(n, "minecraft:bread"); ok(n.effects.length === 0, "Friday after sunset the fast is over");
  setTime(2, 6000); const d = mk("muslim"); eat(d, "minecraft:bread"); ok(d.effects.length === 0, "other days: no fast"); }
// Satanist host
{ setTime(2, 6000); for (const h of ["bread", "cookie", "pumpkin_pie", "golden_apple", "enchanted_golden_apple", "golden_carrot", "apple", "cod", "salmon"]) { const s = mk("satanist"); eat(s, "minecraft:" + h); ok(eff(s, "weakness")?.[1] === 600 && score(s) === 3, `satanist, ${h} (if the block failed): the shorter penalty`); }
  const s = mk("satanist"); eat(s, "minecraft:porkchop"); eat(s, "minecraft:cooked_beef"); eat(s, "minecraft:rotten_flesh"); ok(s.effects.filter((e) => e[0] === "nausea").length === 0 && score(s) === 0, "satanist: meat and rotten flesh are no sin"); }
// exemptions
{ setTime(FRI, 6000); const c = mk("christian", { on: false }); eat(c, "minecraft:beef"); ok(c.effects.length === 0 && score(c) === 0 && c.msgs.length === 0, "religion off: nothing");
  const a = mk("atheist"); eat(a, "minecraft:porkchop"); ok(a.effects.length === 0, "atheist: no diet");
  const cr = mk("christian", { mode: "creative" }); eat(cr, "minecraft:beef"); ok(cr.effects.length === 0 && score(cr) === 0, "creative: exempt");
  const k = mk("christian"); eat(k, "qol:foreskin"); eat(k, "qol:communion"); eat(k, "qol:dark_pact"); ok(k.effects.length === 0, "the custom foods are never penalised");
  const m = mk("christian"); eat(m, "minecraft:beef"); ok(m.msgs.some((x) => /Sinner/.test(x)), "the player is told"); }
// ---- 2.1.23: no food block; vegetables are in the Satanist's penalty list; bad meat gives no golden hearts ----
const use = (p, id) => { const e = { source: p, itemStack: { typeId: id }, cancel: false }; (__subs["before.itemUse"] || []).forEach((f) => f(e)); system.__flush(); return e; };
const cake = (p, type = "minecraft:cake") => { const e = { player: p, block: { typeId: type }, cancel: false }; (__subs["before.playerInteractWithBlock"] || []).forEach((f) => f(e)); system.__flush(); return e; };
{ setTime(2, 6000); const s = mk("satanist");
  ok(!(__subs["before.itemUse"] || []).length && !(__subs["before.playerInteractWithBlock"] || []).length, "diet.js subscribes to NO before-event: nothing can be blocked");
  ok(use(s, "minecraft:apple").cancel === false && cake(s).cancel === false, "a Satanist can start eating an apple and use a cake (no block)");
  for (const v of ["apple", "carrot", "potato", "baked_potato", "poisonous_potato", "beetroot", "beetroot_soup", "melon_slice", "sweet_berries", "glow_berries", "dried_kelp", "mushroom_stew", "chorus_fruit"]) { const p = mk("satanist"); eat(p, "minecraft:" + v); ok(eff(p, "nausea")?.[1] === 80 && eff(p, "weakness")?.[1] === 600 && score(p) === 3, `satanist, ${v}: in the nausea list (the shorter penalty)`); }
  for (const id of ["qol:foreskin", "qol:communion", "qol:regen_potion", "qol:dark_pact", "minecraft:milk_bucket", "minecraft:honey_bottle", "minecraft:potion"]) { const p = mk("satanist"); eat(p, id); ok(p.effects.length === 0, `satanist, ${id}: no penalty`); } }
// bad meat: no Hunger effect, no golden hearts, saturation untouched
{ for (const id of ["chicken", "beef", "porkchop", "mutton", "rabbit", "rotten_flesh"]) { const s = mk("satanist"); s.sat.currentValue = 9; eat(s, "minecraft:" + id); ok(s.removed.includes("hunger") && !eff(s, "absorption") && s.sat.currentValue === 9, `${id}: Hunger effect removed, NO absorption, saturation left alone`); }
  const o = mk("christian"); eat(o, "minecraft:chicken"); ok(o.removed.length === 0, "other faiths: vanilla"); }
// overheal (cooked meat only)
{ for (const id of ["cooked_beef", "cooked_porkchop", "cooked_mutton", "cooked_chicken", "cooked_rabbit", "rabbit_stew"]) { const s = mk("satanist"); eat(s, "minecraft:" + id); ok(eff(s, "absorption")?.[1] === 2400 && eff(s, "absorption")[2] === 0, `${id} + hunger full + health full: Absorption I for 2 minutes`); }
  const a = mk("satanist"); a.hp.currentValue = 14; eat(a, "minecraft:cooked_beef"); ok(!eff(a, "absorption"), "health not full: no absorption");
  const b = mk("satanist"); b.food.currentValue = 17; eat(b, "minecraft:cooked_beef"); ok(!eff(b, "absorption"), "hunger not full after the bite: no absorption");
  const c = mk("satanist"); eat(c, "minecraft:cooked_beef"); eat(c, "minecraft:cooked_beef"); ok(c.effects.filter((e) => e[0] === "absorption").every((e) => e[2] === 0), "never stronger than level I, however many bites");
  const d = mk("satanist"); d.getComponent = () => undefined; eat(d, "minecraft:cooked_beef"); ok(!eff(d, "absorption"), "hunger component unavailable: no absorption (nothing breaks)");
  const e = mk("christian"); eat(e, "minecraft:cooked_beef"); ok(!eff(e, "absorption"), "other faiths: none");
  const cr = mk("satanist", { mode: "creative" }); eat(cr, "minecraft:cooked_beef"); ok(!eff(cr, "absorption"), "creative: none"); }
console.log(fails ? `\n${fails} FAILED` : "\nall passed"); process.exit(fails ? 1 : 0);
