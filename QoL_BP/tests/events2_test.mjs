// 2.2.10: Chocolate Rain, Baal, script crafting, Kippa equip, HUD tokens. Run (from QoL_BP): sh tests/run_tests.sh events2_test.mjs
import fs from "fs";
import { system, world } from "@minecraft/server";
const CH = await import("./scripts/chocolate.js");
const BA = await import("./scripts/baal.js");
const CR = await import("./scripts/craft.js");
const KI = await import("./scripts/kippa.js");
const F = await import("./scripts/faith.js");
const CFG = await import("./scripts/config.js");
const SF = await import("./scripts/screenfx.js");
const EV = await import("./scripts/events.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
let N = 0;
function mk(faith, faithOn = true, top = 10) {
  const id = "e" + (++N), p = {
    id, typeId: "minecraft:player", msgs: [], effects: [], parts: [], hits: [], sounds: [], bars: [], hp: 20, location: { x: 0, y: 70, z: 0 },
    dimension: { id: "minecraft:overworld", getTopmostBlock: () => (top === null ? undefined : { y: top }), spawnParticle(n) { p.parts.push(n); }, spawnEntity: (t) => ({ typeId: t, isValid: true, addTag() {}, remove() {} }), spawnItem() {} },
    sendMessage(m) { this.msgs.push(m); }, addEffect(n, d, o) { this.effects.push([n, d, o]); }, playSound(s) { this.sounds.push(s); }, applyDamage(a) { this.hp -= a; this.hits.push(a); },
    onScreenDisplay: { setActionBar: (t) => p.bars.push(t) },
    getComponent(n) { return n === "minecraft:health" ? { get currentValue() { return p.hp; } } : null; },
  };
  const props = {}; p.getDynamicProperty = (k) => props[k]; p.setDynamicProperty = (k, v) => { props[k] = v; };
  F.setCirc(p, 1); F.setFaith(p, faith); props["qol:cfg"] = JSON.stringify({ faith: faithOn }); CFG.forgetCfg(id); return p;
}
// ---- Chocolate rain
{ const p = mk("atheist", true, 80); let ended = 0, kind = -1;
  ok(CH.chocolateEvent.start(p, () => ended++, { banner: (k) => (kind = k) }) && kind === 9 && CH.chocolateEvent.active(p), "chocolate rain starts with banner kind 9");
  ok(p.sounds.length === 0, "nothing plays at the very start: the rain sound follows the sky");
  ok(CH.chocolateEvent.start(p, () => {}) === false, "no double start");
  CH.chocolateEvent.tick(p, 1000); ok(p.effects.length === 0, "under a roof (top block above the head): nothing");
  p.dimension.getTopmostBlock = () => ({ y: 40 }); p.effects.length = 0; CH.chocolateEvent.tick(p, 1020);
  ok(p.effects.some((e) => e[0] === "poison") && p.effects.some((e) => e[0] === "slowness"), "open sky: poison and slowness");
  CH.chocolateEvent.tick(p, 1021); ok(p.effects.length === 2, "effects only once a second");
  CH.chocolateEvent.tick(p, 1020 + 2400 + 1); ok(!CH.chocolateEvent.active(p) && ended === 1, "ends after two minutes and calls onEnd");
  ok(CH.exposedToSky(mk("atheist", true, null)) === true, "no block above at all = exposed");
  const q = mk("atheist", true, 40); CH.chocolateEvent.start(q, () => {}, {}); CH.chocolateEvent.tick(q, 4); ok(q.parts.includes("qol:chocolate_drop") && q.parts.includes("qol:chocolate_splash"), "brown drops are spawned where the sky is open");
}
// ---- the song is the rain sound
{ const p = mk("atheist", true, 40); p.cmds = []; p.runCommand = (c) => { if (/stopsound/.test(c)) p.cmds.push(c); else p.other = (p.other ?? []).concat(c); }; CH.chocolateEvent.start(p, () => {}, {}); ok(/^fog @s push qol:chocolate_fog qol_choc/.test(p.other[0]), "brown fog is pushed at the start");
  CH.chocolateEvent.tick(p, 100); ok(p.sounds.length === 1 && p.sounds[0] === "qol.chocolate_rain", "under open sky the song starts (loud)");
  CH.chocolateEvent.tick(p, 110); CH.chocolateEvent.tick(p, 200); ok(p.sounds.length === 1, "it is not restarted while it plays");
  p.dimension.getTopmostBlock = () => ({ y: 90 }); CH.chocolateEvent.tick(p, 210);
  ok(p.cmds.length === 0, "one covered look does not stop it yet (doorway)"); CH.chocolateEvent.tick(p, 220);
  ok(p.cmds.length === 1 && /stopsound @s qol\.chocolate_rain/.test(p.cmds[0]), "stepping under a roof stops the song");
  CH.chocolateEvent.tick(p, 240); ok(p.cmds.length === 1, "silent stays silent (no repeated stop)");
  p.dimension.getTopmostBlock = () => ({ y: 40 }); CH.chocolateEvent.tick(p, 250); ok(p.sounds.length === 2, "back out in the rain: the song starts again");
  CH.chocolateEvent.tick(p, 250 + 440); ok(p.sounds.length === 3, "the song loops when it ends");
  CH.chocolateEvent.tick(p, 250 + 2500); ok(p.cmds.length === 2 && p.other.some((c) => /fog @s remove qol_choc/.test(c)), "the end of the event stops the song and removes the fog");
}
// ---- Baal
const T0 = 5000; system.currentTick = T0; BA.initBaal();
{ const p = mk("satanist", true); let kind = -1, ended = 0;
  ok(BA.baalEvent.start(p, () => ended++, { banner: (k) => (kind = k) }) && kind === 10, "Baal starts, banner kind 10");
  ok(BA.baalStep(p.id, T0) === 0 && BA.baalStep(p.id, T0 + 16) === 2 && BA.baalStep(p.id, T0 + 400) === 4, "overlay: flashes, fades, then stays at the last step");
  BA.baalEvent.tick(p, T0 + 10); ok(p.hits.length === 0, "no damage before the first interval");
  BA.baalEvent.tick(p, T0 + 80); ok(p.hits.length === 1 && p.hp === 19, "ticking damage every 80 ticks");
  // sacrifice by killing a neutral mob
  globalThis.__fire("after", "entityDie", { damageSource: { damagingEntity: p }, deadEntity: { typeId: "minecraft:cow" } });
  ok(BA.baalEvent.active(p), "a cow (passive) is not a sacrifice");
  globalThis.__fire("after", "entityDie", { damageSource: { damagingEntity: p }, deadEntity: { typeId: "minecraft:goat" } });
  ok(!BA.baalEvent.active(p) && BA.baalStep(p.id, T0 + 90) === -1 && ended === 1 && p.msgs.some((m) => /accepts the sacrifice/.test(m)), "a neutral mob kill ends it, overlay off");
}
{ const p = mk("christian", true); p.hp = 1; BA.baalEvent.start(p, () => {}, {});
  BA.baalEvent.tick(p, T0 + 80);
  ok(p.hp === 1 && p.hits.length === 0 && !BA.baalEvent.active(p), "a Christian at the last tick is saved: no damage");
  ok(p.sounds.includes("qol.angel") && p.bars.some((b) => /devotion banished Baal/.test(b)) && p.msgs.some((m) => /devotion banished Baal/.test(m)), "angel sound and the text");
  ok(SF.flashStep(p.id, T0 + 80) === 0 && SF.flashStep(p.id, T0 + 80 + 16 * 4) === 4 && SF.flashStep(p.id, T0 + 80 + 16 * 5) === -1, "long white flash (16 ticks per step)");
}
for (const [f, on, label] of [["satanist", true, "satanist"], ["atheist", true, "atheist"], ["christian", false, "believer with the religion system OFF"]]) {
  const p = mk(f, on); p.hp = 1; BA.baalEvent.start(p, () => {}, {}); BA.baalEvent.tick(p, T0 + 80);
  ok(p.hits.length === 1 && p.hp <= 0 && !p.sounds.includes("qol.angel"), `${label}: not saved, takes the hit`);
}
{ const p = mk("muslim", true); BA.baalEvent.start(p, () => {}, {}); p.hp = 20; BA.baalEvent.tick(p, T0 + 80); ok(p.hits.length === 1 && BA.baalEvent.active(p), "a believer with plenty of health just takes the tick");
  ok(BA.believer(mk("jewish", true)) && !BA.believer(mk("satanist", true)) && !BA.believer(mk("atheist", true)), "believer = christian / jewish / muslim only"); }
// ---- registered as random events
ok(EV.EVENT_IDS.includes("chocolate_rain") && EV.EVENT_IDS.includes("baal") && EV.eventTitle("baal") === "Baal", "both events are in the event list");
// ---- script crafting
{ const items = []; const inv = { size: 36, getItem: (i) => items[i], setItem: (i, v) => { items[i] = v; }, addItem: (it) => { items.push({ typeId: it.typeId, amount: it.amount }); } };
  const p = mk("atheist", true); p.getComponent = (n) => (n === "minecraft:inventory" ? { container: inv } : null);
  items[0] = { typeId: "minecraft:blue_wool", amount: 3 }; items[1] = { typeId: "minecraft:blue_wool", amount: 4 }; items[2] = { typeId: "qol:foreskin", amount: 1 };
  const r = CR.craft(p, "kippa_blue");
  ok(r.ok && items[0] === undefined && items[1].amount === 2 && items[2] === undefined && items.some((x) => x && x.typeId === "qol:kippa_blue"), "kippa: 5 wool + foreskin consumed across stacks, result given");
  const m = CR.craft(p, "mecca_block"); ok(!m.ok && /obsidian/.test(m.why) && /foreskin/.test(m.why), "missing ingredients are named: " + m.why);
  ok(CR.RECIPES.length === 20 && CR.RECIPES.find((x) => x.key === "kippa_white").result === "qol:kippa", "20 recipes, white = qol:kippa");
}
// ---- the Kippa goes on the head by using it
{ const p = mk("atheist", true); let head = null, hand = { typeId: "qol:kippa_red" };
  p.getComponent = (n) => (n === "minecraft:equippable" ? { getEquipmentSlot: (s) => (s === "Head" ? { getItem: () => head, setItem: (v) => { head = v; } } : { getItem: () => hand, setItem: (v) => { hand = v; } }) } : null);
  ok(KI.equipKippa(p) && head.typeId === "qol:kippa_red" && hand === undefined, "kippa from the hand to the empty head slot");
  head = { typeId: "minecraft:iron_helmet" }; hand = { typeId: "qol:kippa" }; KI.equipKippa(p); ok(head.typeId === "qol:kippa" && hand.typeId === "minecraft:iron_helmet", "swaps with a helmet");
  hand = { typeId: "minecraft:stick" }; ok(KI.equipKippa(p) === false, "other items untouched");
}
// ---- files
const BP = process.env.QOL_BP, RP = process.env.QOL_RP;
for (const f of ["textures/ui/qol_baal.png", "textures/ui/qol_banner_baal.png", "textures/ui/qol_banner_chocolate_rain.png", "sounds/qol/angel.ogg", "sounds/qol/baal.ogg", "sounds/qol/chocolate_rain.ogg", "particles/qol_chocolate_drop.json", "textures/particle/qol_choc.png", "models/entity/qol_kippa.geo.json"]) ok(fs.existsSync(`${RP}/${f}`), f + " ships");
const hud = JSON.parse(fs.readFileSync(`${RP}/ui/hud_screen.json`, "utf8"));
ok(Object.keys(hud).filter((k) => k.startsWith("qol_baal_")).length === 5 && hud.qol_banner_9_0 && hud.qol_banner_10_4, "hud has the Baal overlay (5 steps) and banners 9, 10");
ok(JSON.stringify(hud.qol_banner_9_0.bindings).includes("\u00a7s\u00a7a") && JSON.stringify(hud.qol_banner_10_0.bindings).includes("\u00a7t\u00a7a"), "banner tokens s and t");
// ---- 2.3.1: one timer for all random events, with a flashing warning; Baal pulses like a heart
{ const p = mk("atheist", true, 40); p.getGameMode = () => "survival"; p.bars = [];
  const t0 = system.currentTick;
  EV.eventsTick(p, t0);
  const left0 = EV.eventTimerLeft(p.id); ok(left0 >= 12000 - 1 && left0 <= 24000, "the timer starts at 10-20 minutes: " + left0);
  EV.eventTimerSkip(p.id);
  let flashes = 0; const f0 = SF.flashStep(p.id, t0);
  for (let t = t0 + 1; t < t0 + 200; t++) { EV.eventsTick(p, t); if (SF.flashStep(p.id, t) !== -1) flashes++; }
  ok(p.bars.filter((b) => /RANDOM EVENT IS COMING/.test(b)).length >= 6, "warning text appears several times in the last seconds: " + p.bars.length);
  ok(flashes > 10, "the screen flashes during the countdown: " + flashes);
  ok(!p.msgs.some((m) => /CHOCOLATE|BAAL|JOCKEY|ANT|DAY/.test(m)), "no event before the end of the countdown");
  for (let t = t0 + 200; t < t0 + 260; t++) EV.eventsTick(p, t);
  ok(p.msgs.some((m) => /CHOCOLATE|BAAL|JOCKEY|ANT|DAY/.test(m)), "at zero ONE random event starts: " + p.msgs.join("|"));
  ok(EV.eventTimerLeft(p.id) === -1, "the timer is reset while an event runs");
}
ok(BA.heartStep(0) === 0 && BA.heartStep(4) === 2 && BA.heartStep(8) === 4 && BA.heartStep(11) === 1 && BA.heartStep(30) === 4, "Baal heartbeat: two beats after each hit, then rest");
console.log(fails ? `${fails} FAILED` : "all passed"); process.exit(fails ? 1 : 0);
