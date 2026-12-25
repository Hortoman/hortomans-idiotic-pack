// 2.1.26: atheist x2 idiot points (from 2.1.20) + the base day buffs, Kippa absorption, turn the other cheek, no beds. Run (from QoL_BP): sh tests/run_tests.sh daybuff_test.mjs
import { system, __subs } from "@minecraft/server";
const DB = await import("./scripts/daybuff.js");
const F = await import("./scripts/faith.js");
const CFG = await import("./scripts/config.js");
const I = await import("./scripts/idiot.js");
await import("./scripts/days.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
let N = 0;
function mk(faith, o = {}) {
  const id = "s" + (++N), props = {};
  const p = { id, typeId: "minecraft:player", msgs: [], effects: [], removed: [], mode: o.mode ?? "survival", head: o.head, playSound() {}, getGameMode() { return this.mode; }, sendMessage(m) { this.msgs.push(m); },
    addEffect(n, d, op) { this.effects.push([n, d, op?.amplifier, op?.showParticles]); }, removeEffect(n) { this.removed.push(n); }, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, location: { x: 0, y: 64, z: 0 },
    getComponent(n) { return n === "minecraft:equippable" ? { getEquipmentSlot: () => ({ getItem: () => (this.head ? { typeId: this.head } : undefined) }) } : undefined; } };
  if (o.circ || faith === "jewish" || faith === "muslim") F.setCirc(p, 1); F.setFaith(p, faith);
  props["qol:cfg"] = JSON.stringify({ allOn: true, faith: o.on !== false, ...(o.meter === false ? { idiotMeter: false } : {}) }); CFG.forgetCfg(id); return p;
}
const setTime = (day, tod) => { globalThis.__day = day; globalThis.__tod = tod; globalThis.__abs = day * 24000 + tod; };
const score = (p) => Number(p.getDynamicProperty("qol:idiot")) || 0;
const eff = (p, n) => p.effects.filter((e) => e[0] === n);
system.currentTick = 100000; DB.initDaybuff();
// ---- x2 idiot points (2.1.20) ----
{ const a = mk("atheist"); I.addIdiot(a, 5, "t"); ok(score(a) === 10, "atheist: 5 points count 10");
  for (const f of ["christian", "satanist"]) { const p = mk(f); I.addIdiot(p, 5, "t"); ok(score(p) === 5, `${f}: normal points`); }
  const j = mk("jewish"); I.addIdiot(j, 5, "t"); ok(score(j) === 5, "jewish: normal points");
  const off = mk("atheist", { on: false }); I.addIdiot(off, 5, "t"); ok(score(off) === 5, "religion off: no doubling");
  const cr = mk("atheist", { mode: "creative" }); I.addIdiot(cr, 5, "t"); ok(score(cr) === 0, "creative: still no points");
  const nm = mk("atheist", { meter: false }); I.addIdiot(nm, 5, "t"); ok(score(nm) === 0, "meter switched off: no points"); }
// ---- base buffs per faith ----
const DAYS = [["atheist", 3, 6000, [["haste", 0]]], ["christian", 0, 6000, [["regeneration", 0]]], ["jewish", 6, 6000, [["resistance", 0], ["saturation", 0]]], ["muslim", 5, 6000, [["speed", 0], ["saturation", 0]]], ["satanist", 6, 14000, [["night_vision", 0], ["strength", 0]]]];
for (const [f, d, t, list] of DAYS) {
  setTime(d, t); const p = mk(f); DB.daybuffTick(p, 20);
  ok(list.every(([n, a]) => eff(p, n).length === 1 && eff(p, n)[0][2] === a && eff(p, n)[0][3] === false) && p.effects.length === list.length, `${f}: ${list.map((x) => x[0]).join(" + ")} on his own day`);
  DB.daybuffTick(p, 30); ok(p.effects.length === list.length, `${f}: only every 20th tick`);
  DB.daybuffTick(p, 40); ok(p.effects.length === 2 * list.length, `${f}: refreshed every second`);
  setTime((d + 1) % 7, 6000); DB.daybuffTick(p, 60);
  ok(p.removed.sort().join() === list.map((x) => x[0]).filter((n) => n !== "saturation").sort().join() && p.effects.length === 2 * list.length, `${f}: day over: our effects removed (not saturation), nothing new`);
  DB.daybuffTick(p, 80); ok(p.removed.length === list.filter((x) => x[0] !== "saturation").length, `${f}: ...and not removed twice`);
}
{ setTime(6, 14000); const s = mk("satanist"); DB.daybuffTick(s, 20); ok(eff(s, "night_vision")[0][1] === 240, "night vision lasts 12 s (no flicker)");
  setTime(6, 6000); const s2 = mk("satanist"); DB.daybuffTick(s2, 20); ok(s2.effects.length === 0, "Saturday daytime: a Satanist gets nothing (Black Sabbath is the night)");
  const j = mk("jewish"); DB.daybuffTick(j, 20); ok(eff(j, "resistance").length === 1, "...and the Jew has his Sabbath then");
  setTime(6, 14000); const j2 = mk("jewish"); DB.daybuffTick(j2, 20); ok(j2.effects.length === 0, "Saturday night: no Sabbath buff"); }
{ setTime(3, 6000); const c = mk("christian"); DB.daybuffTick(c, 20); ok(c.effects.length === 0, "other faiths' days: nothing"); }
{ setTime(3, 6000); const a = mk("atheist"); DB.daybuffTick(a, 20); F.setFaith(a, "christian"); ok(a.removed.includes("haste"), "faith changed mid-day: the buff goes at once"); DB.daybuffTick(a, 40); ok(eff(a, "haste").length === 1, "...and no new one");
  const b = mk("atheist"); DB.daybuffTick(b, 20); b.setDynamicProperty("qol:cfg", JSON.stringify({ allOn: true, faith: false })); CFG.forgetCfg(b.id); DB.daybuffTick(b, 40); ok(b.removed.includes("haste"), "religion off mid-day: removed");
  const o = mk("atheist", { on: false }); DB.daybuffTick(o, 20); ok(o.effects.length === 0, "religion off: nothing");
  const x = mk("atheist"); DB.daybuffTick(x, 20); DB.daybuffForget(x.id); setTime(4, 6000); DB.daybuffTick(x, 40); ok(x.removed.length === 0, "after leaving, its memory is gone"); }
// ---- Kippa absorption ----
{ setTime(1, 6000); system.currentTick = 200000; const j = mk("jewish", { head: "qol:kippa" }); DB.daybuffTick(j, 20);
  ok(eff(j, "absorption").length === 1 && eff(j, "absorption")[0][1] === 6000 && eff(j, "absorption")[0][2] === 0, "a Jew with the Kippa on: Absorption I for 5 min (any day)");
  DB.daybuffTick(j, 40); ok(eff(j, "absorption").length === 1, "not given again at once");
  DB.daybuffTick(j, 6020); ok(eff(j, "absorption").length === 2, "given again after 5 minutes");
  const g = mk("atheist", { head: "qol:kippa" }); DB.daybuffTick(g, 20); ok(eff(g, "absorption").length === 0, "a gentile in a Kippa: no buff");
  const n = mk("jewish"); DB.daybuffTick(n, 20); ok(eff(n, "absorption").length === 0, "a Jew without it: none");
  const b = mk("jewish", { head: "qol:kippa" }); DB.daybuffTick(b, 20); ok(eff(b, "absorption").length === 1, "a coloured Kippa counts too (2.1.28)"); }
// ---- turn the other cheek ----
const hit = (p, t) => (__subs["after.entityHurt"] || []).forEach((f) => f({ damageSource: { damagingEntity: p }, hurtEntity: t }));
{ setTime(0, 6000); const c = mk("christian"); DB.daybuffTick(c, 20);
  hit(c, { typeId: "minecraft:zombie" }); ok(c.removed.length === 0, "hitting a zombie is fine");
  hit(c, { typeId: "minecraft:villager_v2" }); ok(c.removed.includes("regeneration") && eff(c, "weakness")[0][1] === 1200 && c.msgs.some((m) => /struck a neighbour/.test(m)), "hitting a villager: the buff is gone + Weakness 60 s");
  DB.daybuffTick(c, 40); ok(eff(c, "regeneration").length === 1, "...and it is NOT given again that day");
  hit(c, { typeId: "minecraft:player" }); ok(eff(c, "weakness").length === 1, "(only once)");
  setTime(7, 6000); DB.daybuffTick(c, 60); ok(eff(c, "regeneration").length === 2, "the next Sunday it is back");
  const k = mk("christian", { mode: "creative" }); setTime(0, 6000); hit(k, { typeId: "minecraft:player" }); ok(eff(k, "weakness").length === 0, "creative: no Weakness");
  setTime(2, 6000); const d = mk("christian"); hit(d, { typeId: "minecraft:player" }); ok(d.msgs.length === 0, "another day: nothing");
  setTime(0, 6000); const a = mk("atheist"); hit(a, { typeId: "minecraft:player" }); ok(a.msgs.length === 0, "not a Christian: nothing"); }
// ---- no beds on Black Sabbath ----
const bed = (p, type = "minecraft:bed") => { const e = { player: p, block: { typeId: type }, cancel: false }; (__subs["before.playerInteractWithBlock"] || []).forEach((f) => f(e)); system.__flush(); return e; };
{ setTime(6, 14000); const s = mk("satanist"); ok(bed(s).cancel === true && s.msgs.some((m) => /does not sleep/.test(m)), "Black Sabbath night: a Satanist cannot use a bed");
  ok(bed(s, "minecraft:chest").cancel === false, "other blocks are fine");
  setTime(2, 14000); const t = mk("satanist"); ok(bed(t).cancel === false, "other nights: he can sleep");
  setTime(6, 14000); const c = mk("christian"); ok(bed(c).cancel === false, "other faiths can sleep that night");
  const off = mk("satanist", { on: false }); ok(bed(off).cancel === false, "religion off: nothing"); }
console.log(fails ? `\n${fails} FAILED` : "\nall passed"); process.exit(fails ? 1 : 0);
