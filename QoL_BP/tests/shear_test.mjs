// 2.1.11 (micropatch M3): shears + Foreskin. Run (from QoL_BP): sh tests/run_tests.sh shear_test.mjs
import fs from "fs";
import { __subs, system } from "@minecraft/server";
const S = await import("./scripts/shear.js");
const F = await import("./scripts/faith.js");
const CFG = await import("./scripts/config.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const fire = (name, ev) => (__subs[name] || []).forEach((f) => f(ev));
const flush = () => system.__flush();
S.initShear();
const dim = { id: "minecraft:overworld", drops: [], spawnItem(i, l) { this.drops.push([i.typeId, i.amount, { ...l }]); }, parts: [], spawnParticle(n, l) { this.parts.push([n, { ...l }]); } };
function shearsItem(dmg = 0) { const dur = { damage: dmg, maxDurability: 238 }; return { typeId: "minecraft:shears", getComponent: (n) => n === "minecraft:durability" ? dur : undefined, dur }; }
let N = 0;
function mkPlayer(faith = "atheist", o = {}) {
  const id = o.id ?? "p" + (++N), props = {};
  const p = { id, name: id, typeId: "minecraft:player", dimension: dim, location: { x: 5, y: 64, z: 5 }, msgs: [], isSneaking: !!o.sneak, mode: o.mode ?? "survival", hand: undefined,
    sendMessage(m) { this.msgs.push(m); }, getGameMode() { return this.mode; }, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, hasTag() { return false; },
    getComponent(n) { if (n === "minecraft:equippable") return { getEquipmentSlot: () => ({ getItem: () => p.hand, setItem: (i) => { p.hand = i; } }) }; } };
  p.hand = o.hand === undefined ? shearsItem() : o.hand;
  if (faith === "jewish" || faith === "muslim") F.setCirc(p, 1);
  F.setFaith(p, faith);
  p.setDynamicProperty("qol:cfg", JSON.stringify({ faith: o.on !== false, allOn: true })); CFG.forgetCfg(id);
  return p;
}
function mkMob(type, o = {}) { const props = {}; return { id: "m" + (++N), typeId: type, dimension: dim, location: { x: 6, y: 64, z: 5 }, baby: !!o.baby, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, getComponent(n) { return n === "minecraft:is_baby" && this.baby ? {} : undefined; } }; }
const interact = (p, tg, item = p.hand) => { const e = { player: p, target: tg, itemStack: item, cancel: false }; fire("before.playerInteractWithEntity", e); flush(); return e; };
const use = (p, item = p.hand) => { const e = { source: p, itemStack: item, cancel: false }; fire("before.itemUse", e); flush(); return e; };
const advance = (t) => { system.currentTick += t; };
system.currentTick = 1000;

// ---------- 1. shearing creatures ----------
{ const p = mkPlayer("atheist"), v = mkMob("minecraft:villager_v2");
  const e = interact(p, v);
  ok(v.getDynamicProperty("qol:circ") === 1 && dim.drops.length === 1 && dim.drops[0][0] === "qol:foreskin" && dim.drops[0][1] === 1, "shears on an adult villager: it is circumcised and a Foreskin drops");
  ok(e.cancel === true, "the shearing click does not open the trade window");
  ok(p.hand.dur.damage === 1, "the shears lost 1 durability");
  advance(10); interact(p, v); ok(dim.drops.length === 1, "an already circumcised villager gives nothing (no regrowth)");
  ok(p.msgs.some((m) => /already circumcised/.test(m)), "...and the shearer is told: " + p.msgs.at(-1));
  const e2 = interact(p, v); ok(e2.cancel === false, "...and the click is NOT cancelled then (trade works as usual)");
  advance(100); const en = mkMob("minecraft:enderman"); interact(p, en); ok(en.getDynamicProperty("qol:circ") === 1 && dim.drops.length === 2, "enderman: same");
  advance(100); const bb = mkMob("minecraft:villager_v2", { baby: true }); const eb = interact(p, bb); ok(bb.getDynamicProperty("qol:circ") === undefined && dim.drops.length === 2 && eb.cancel === false, "a BABY villager cannot be sheared");
  advance(100); const cow = mkMob("minecraft:cow"); interact(p, cow); ok(dim.drops.length === 2, "other mobs are not touched");
  advance(100); const old = mkMob("minecraft:villager"); interact(p, old); ok(old.getDynamicProperty("qol:circ") === 1, "the old villager id works too");
}
// ---------- 2. cooldown, durability, creative ----------
{ const p = mkPlayer("atheist"), a = mkMob("minecraft:villager_v2"), b = mkMob("minecraft:villager_v2"); const n0 = dim.drops.length;
  advance(100); interact(p, a); advance(39); interact(p, b); ok(dim.drops.length === n0 + 1 && b.getDynamicProperty("qol:circ") === undefined, "2 s cooldown: a second shearing after 39 ticks does nothing");
  advance(1); interact(p, b); ok(dim.drops.length === n0 + 2, "...after 40 ticks it works");
  const w = mkPlayer("atheist", { hand: shearsItem(237) }), c = mkMob("minecraft:villager_v2"); advance(100); interact(w, c);
  ok(c.getDynamicProperty("qol:circ") === undefined && w.msgs.some((m) => /too worn/.test(m)), "shears with 1 durability left are refused, not broken");
  const cr = mkPlayer("atheist", { mode: "creative", hand: shearsItem(5) }), d = mkMob("minecraft:enderman"); advance(100); interact(cr, d); ok(d.getDynamicProperty("qol:circ") === 1 && cr.hand.dur.damage === 5, "a creative shearer: works, no durability lost");
}
// ---------- 3. players: others and yourself ----------
{ const p = mkPlayer("atheist"), t = mkPlayer("christian", { hand: null }), cr = mkPlayer("atheist", { mode: "creative", hand: null }); advance(100);
  interact(p, t); ok(F.getCirc(t) === 1 && F.getFaith(t) === "christian" && t.msgs.some((m) => /circumcised you/.test(m)), "shearing another player circumcises him, his faith stays, he is told");
  advance(100); interact(p, cr); ok(F.getCirc(cr) === 1, "a creative player can be sheared");
  advance(100); const before = dim.drops.length; interact(p, t); ok(dim.drops.length === before, "an already circumcised player: nothing");
  const me = mkPlayer("atheist", { sneak: true }); advance(100); const n = dim.drops.length;
  use(me); advance(3); flush(); ok(F.getCirc(me) === 1 && dim.drops.length === n + 1, "sneak + shears in the air circumcises yourself");
  const me2 = mkPlayer("atheist"); advance(100); use(me2); advance(3); flush(); ok(F.getCirc(me2) === 0, "shears in the air WITHOUT sneaking: nothing");
  const me3 = mkPlayer("atheist", { sneak: true }), v = mkMob("minecraft:villager_v2"); advance(100); interact(me3, v); use(me3); advance(3); flush(); ok(v.getDynamicProperty("qol:circ") === 1 && F.getCirc(me3) === 0, "the click on the villager is not ALSO a self-shear");
}
// ---------- 4. the religion switch off ----------
{ const p = mkPlayer("atheist", { on: false }), v = mkMob("minecraft:villager_v2"), n = dim.drops.length; advance(100); const e = interact(p, v);
  ok(v.getDynamicProperty("qol:circ") === undefined && dim.drops.length === n && e.cancel === false, "cfg.faith off: shears do their normal (vanilla) thing");
  const q = mkPlayer("atheist", { on: false, sneak: true }); advance(100); use(q); advance(3); flush(); ok(F.getCirc(q) === 0, "...also in the air");
}
// ---------- 5. eating the Foreskin ----------
{ const eat = (p) => { fire("after.itemCompleteUse", { source: p, itemStack: { typeId: "qol:foreskin" } }); };
  const at = mkPlayer("atheist"); F.setCirc(at, 1); eat(at); ok(F.getCirc(at) === 0 && F.getFaith(at) === "atheist", "an atheist eating it: foreskin restored, still atheist");
  const at2 = mkPlayer("atheist"); eat(at2); ok(F.getCirc(at2) === 0 && at2.msgs.some((m) => /Nothing to restore/.test(m)), "an uncircumcised atheist: nothing to restore");
  const ch = mkPlayer("christian"); F.setCirc(ch, 1); eat(ch); ok(F.getFaith(ch) === "christian" && F.getCirc(ch) === 0, "a Christian is restored and STAYS Christian (user 2.1.12: his way to atheism is undecided)");
  const ch2 = mkPlayer("christian"); eat(ch2); ok(F.getFaith(ch2) === "christian" && F.getCirc(ch2) === 0, "an uncircumcised Christian: stays Christian");
  const je = mkPlayer("jewish"); eat(je); ok(F.getFaith(je) === "atheist" && F.getCirc(je) === 0, "a Jew becomes atheist and restored (the invariant holds)");
  const mu = mkPlayer("muslim"); eat(mu); ok(F.getFaith(mu) === "atheist" && F.getCirc(mu) === 0, "a Muslim: same");
  const hooks = []; F.onFaithChange((p, from, to, why) => hooks.push([from, to, why])); const mu2 = mkPlayer("muslim"); eat(mu2); ok(hooks.some((h) => h[0] === "muslim" && h[1] === "atheist"), "the faith-change hook fires for the conversion (cleanup of the day's music etc.): " + JSON.stringify(hooks.at(-1)));
  const sa = mkPlayer("satanist"); F.setCirc(sa, 1); const e = use(sa, { typeId: "qol:foreskin" }); ok(e.cancel === false, "a Satanist may start eating it (user 2.1.12)");
  eat(sa); ok(F.getFaith(sa) === "satanist" && F.getCirc(sa) === 0, "...he regrows it and STAYS a Satanist");
  const off = mkPlayer("christian", { on: false }); F.setCirc(off, 1); eat(off); ok(F.getFaith(off) === "christian" && F.getCirc(off) === 1, "religion off: eating it is just food");
  const e3 = use(mkPlayer("christian"), { typeId: "qol:foreskin" }); ok(e3.cancel === false, "other faiths may start eating it");
}
// ---------- 7. M14: red particles at the midpoint ----------
{ dim.parts.length = 0; const p = mkPlayer("atheist"), v = mkMob("minecraft:villager_v2"); v.location = { x: 10, y: 64, z: 10 }; advance(100); interact(p, v);
  ok(dim.parts.length === S.BLEED_BURSTS * 3 && dim.parts.every(([n]) => n === S.BLEED_PARTICLES[0]), "villager: 20 bursts x 3 red particles");
  ok(dim.parts.every(([, l]) => Math.abs(l.y - (64 + 1.95 / 2)) <= 0.21 && Math.abs(l.x - 10) <= 0.26 && Math.abs(l.z - 10) <= 0.26), "...all at the midpoint of the body (about y 64.98), not at the feet or the head");
  ok(S.BLEED_BURSTS * S.BLEED_EVERY === 40, "...and it lasts 2 seconds (40 ticks)");
  dim.parts.length = 0; advance(100); interact(p, v); ok(dim.parts.length === 0, "an already circumcised target: no particles (they do not stack)"); }
{ dim.parts.length = 0; const p = mkPlayer("atheist"), en = mkMob("minecraft:enderman"); en.location = { x: 0, y: 70, z: 0 }; advance(100); interact(p, en);
  ok(dim.parts.length === 60 && dim.parts.every(([, l]) => Math.abs(l.y - (70 + 1.45)) <= 0.21), "enderman: midpoint is higher (body 2.9)"); }
{ dim.parts.length = 0; const p = mkPlayer("atheist"), q = mkPlayer("christian"); q.location = { x: 3, y: 64, z: 3 }; advance(100); interact(p, q);
  ok(dim.parts.length === 60 && dim.parts.every(([, l]) => Math.abs(l.y - 64.9) <= 0.21) && F.getCirc(q) === 1, "a player target: particles at his midpoint (y 64.9)"); }
{ dim.parts.length = 0; const p = mkPlayer("atheist"); advance(100); p.isSneaking = true; use(p); advance(5); system.__flush(); ok(dim.parts.length === 60 && F.getCirc(p) === 1, "self-shear: particles too"); }
{ dim.parts.length = 0; const p = mkPlayer("atheist"), v = mkMob("minecraft:villager_v2"); v.isValid = true; advance(100);
  const orig = system.runTimeout; let n = 0; system.runTimeout = (f, d) => { orig((n++ < 3 ? f : () => { v.isValid = false; f(); }), d); };
  interact(p, v); system.runTimeout = orig; ok(dim.parts.length > 0 && dim.parts.length < 60, "the recipient leaves / is gone mid-way: the particles stop at once (" + dim.parts.length + " of 60)"); }
{ dim.parts.length = 0; const p = mkPlayer("atheist", { on: false }), v = mkMob("minecraft:villager_v2"); advance(100); interact(p, v); ok(dim.parts.length === 0, "religion off: nothing happens at all"); }
// ---------- 6. files ----------
{ const it = JSON.parse(fs.readFileSync(process.env.QOL_BP + "/items/foreskin.json", "utf8"))["minecraft:item"]; const tex = JSON.parse(fs.readFileSync(process.env.QOL_RP + "/textures/item_texture.json", "utf8")).texture_data;
  ok(it.description.identifier === "qol:foreskin" && it.components["minecraft:food"].can_always_eat === true && it.components["minecraft:icon"].textures.default === "qol_foreskin", "items/foreskin.json: a food item with the icon key qol_foreskin");
  ok(tex.qol_foreskin && fs.existsSync(process.env.QOL_RP + "/" + tex.qol_foreskin.textures + ".png") && /item\.qol:foreskin=/.test(fs.readFileSync(process.env.QOL_RP + "/texts/en_US.lang", "utf8")), "icon file, item_texture.json entry and lang name exist");
  S.shearForget("nobody"); }
console.log(fails ? `\n${fails} FAILED` : "\nall passed");
