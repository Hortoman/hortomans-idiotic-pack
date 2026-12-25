// 2.1.14 (micropatch M6): the Kaaba (Mecca block) and the Hajj. Run (from QoL_BP): sh tests/run_tests.sh mecca_test.mjs
import fs from "fs";
import { __subs, system } from "@minecraft/server";
const M = await import("./scripts/mecca.js");
const F = await import("./scripts/faith.js");
const CFG = await import("./scripts/config.js");
await import("./scripts/days.js");
const { MECCA } = await import("./scripts/idiot.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const fire = (name, ev) => (__subs[name] || []).forEach((f) => f(ev));
const setTime = (day, tod) => { globalThis.__day = day; globalThis.__tod = tod; globalThis.__abs = day * 24000 + tod; };
M.initMecca();
const dim = { id: "minecraft:overworld" }, nether = { id: "minecraft:nether" };
let N = 0;
function mk(faith, circ, o = {}) {
  const id = "m" + (++N), props = {};
  const p = { id, typeId: "minecraft:player", msgs: [], effects: [], given: [], mode: o.mode ?? "survival", dimension: dim, getGameMode() { return this.mode; }, sendMessage(m) { this.msgs.push(m); },
    addEffect(n, d, x) { this.effects.push([n, d, x?.amplifier]); }, getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; },
    getComponent: () => ({ container: { addItem: (it) => { p.given.push(it.typeId); } } }) };
  if (circ) F.setCirc(p, 1); F.setFaith(p, faith);
  props["qol:cfg"] = JSON.stringify({ allOn: true, faith: o.on !== false }); CFG.forgetCfg(id); return p;
}
const bx = Math.floor(MECCA.x), bz = Math.floor(MECCA.z);   // a block column right on Mecca
const mkBlock = (d, x, z, type = "qol:mecca_block") => { const b = { typeId: type, dimension: d, location: { x, y: 64, z }, removed: false, setType(t) { this.removed = t === "minecraft:air"; } }; return b; };
const place = (p, x = bx, z = bz, d = dim) => { const b = mkBlock(d, x, z); fire("after.playerPlaceBlock", { player: p, block: b }); system.__flush(); return b; };
const click = (p, x = bx, z = bz, item = undefined, d = dim, first = true) => { const b = mkBlock(d, x, z); fire("after.playerInteractWithBlock", { player: p, block: b, itemStack: item, isFirstEvent: first }); return b; };
let t = 100000; const next = () => { system.currentTick = (t += 100); };
next();

// geometry of the rule
ok(M.nearMecca("minecraft:overworld", bx, bz), "Mecca itself counts");
ok(M.nearMecca("minecraft:overworld", 49, -21) && !M.nearMecca("minecraft:overworld", 50, -21) && M.nearMecca("minecraft:overworld", 40, -31) && !M.nearMecca("minecraft:overworld", 40, -32), "within 10 blocks horizontally (block centres), not 11");
ok(!M.nearMecca("minecraft:nether", bx, bz) && !M.nearMecca("minecraft:the_end", bx, bz), "overworld only");
ok(M.HAJJ_RADIUS === 10 && M.MECCA_BLOCK === "qol:mecca_block", "constants");

// placing near Mecca
setTime(1, 6000);
for (const f of ["atheist", "christian", "jewish", "satanist"]) { next(); const p = mk(f, true); const b = place(p); ok(F.getFaith(p) === "muslim" && !b.removed && p.msgs.some((m) => /Hajj/.test(m)), `a circumcised ${f} places it at Mecca: Muslim, block stays`); }
{ next(); const p = mk("atheist", false); const b = place(p); ok(F.getFaith(p) === "atheist" && b.removed && p.given.includes("qol:mecca_block") && p.msgs.some((m) => /circumcised/.test(m)), "uncircumcised: message, placement undone, item handed back"); }
{ next(); const p = mk("atheist", false, { mode: "creative" }); const b = place(p); ok(b.removed && p.given.length === 0, "creative: undone, nothing handed back (it was never used up)"); }
{ next(); const p = mk("atheist", true, { on: false }); const b = place(p); ok(F.getFaith(p) === "atheist" && !b.removed && p.msgs.length === 0, "religion off: plain block"); }
{ next(); const p = mk("atheist", true); const b = place(p, bx + 30, bz); ok(F.getFaith(p) === "atheist" && !b.removed && p.msgs.length === 0, "far from Mecca: plain block, nothing happens"); }
{ next(); const p = mk("atheist", true); const b = place(p, bx, bz, nether); ok(F.getFaith(p) === "atheist" && !b.removed, "nether: plain block"); }

// right-click on a block that stands there: each player converts alone
{ next(); const a = mk("atheist", true), c = mk("christian", true); click(a); click(c); ok(F.getFaith(a) === "muslim" && F.getFaith(c) === "muslim", "right-click: every player converts on their own"); }
{ next(); const p = mk("atheist", false); click(p); ok(F.getFaith(p) === "atheist" && p.msgs.some((m) => /circumcised/.test(m)), "right-click, uncircumcised: message only"); }
{ next(); const p = mk("atheist", true); click(p, bx, bz, { typeId: "qol:mecca_block" }); ok(F.getFaith(p) === "atheist", "holding a Mecca block: that click is a placement, no Hajj"); }
{ next(); const p = mk("atheist", true); click(p, bx, bz, undefined, dim, false); ok(F.getFaith(p) === "atheist", "a repeated event of the same click is ignored"); }
{ next(); const p = mk("atheist", true); click(p); const f1 = F.getFaith(p); click(p); ok(f1 === "muslim" && F.getFaith(p) === "muslim", "two events inside 10 ticks do not double-fire"); }

// repeat Hajj = Muslim observance on Jumu'ah (Friday = day 5, sunlit)
{ setTime(5, 6000); next(); const p = mk("muslim", true); click(p); ok(p.effects.length === 1 && p.effects[0][0] === "resistance", "Muslim, Friday: observance buff " + JSON.stringify(p.effects[0])); next(); p.effects.length = 0; click(p); ok(p.effects.length === 0, "inside the cooldown: no second buff"); }
{ setTime(5, 6000); next(); const p = mk("muslim", true); place(p); ok(p.effects.length === 1, "placing it near Mecca as a Muslim on Friday counts too"); }
{ setTime(2, 6000); next(); const p = mk("muslim", true); click(p); ok(p.effects.length === 0 && F.getFaith(p) === "muslim", "Muslim on another day: nothing but a note"); }
{ setTime(5, 6000); next(); const p = mk("muslim", true); click(p, bx + 30, bz); ok(p.effects.length === 0, "far from Mecca: no observance"); }

// hajj() direct
{ next(); const p = mk("satanist", true); const r = M.hajj(p, "minecraft:overworld", bx, bz); ok(r.kind === "converted" && r.changed, "hajj(): satanist converts (the Satanist's exit)"); const r2 = M.hajj(p, "minecraft:nether", bx, bz); ok(r2.kind === "far", "hajj(): nether = far"); }

// files
{ const RP = process.env.QOL_RP, BP = process.env.QOL_BP;
  const blk = JSON.parse(fs.readFileSync(BP + "/blocks/mecca_block.json", "utf8"))["minecraft:block"];
  ok(blk.description.identifier === "qol:mecca_block" && blk.components["minecraft:geometry"] === "geometry.qol_mecca", "block file: id + geometry id");
  const mi = blk.components["minecraft:material_instances"]; ok(mi.body && mi.ring && mi["*"], "block file: body / ring / default material instances");
  const geo = JSON.parse(fs.readFileSync(RP + "/models/blocks/qol_mecca.geo.json", "utf8"))["minecraft:geometry"][0];
  ok(geo.description.identifier === "geometry.qol_mecca", "geometry id matches");
  const cubes = geo.bones[0].cubes; const body = cubes[0], ring = cubes[1];
  ok(ring.size[0] === 16 && ring.size[2] === 16 && ring.origin[1] > 0 && ring.origin[1] + ring.size[1] < 16 && ring.origin[1] >= 8, "a gold ring round the UPPER part (above the middle, below the top), full width");
  ok(body.size[0] < ring.size[0] && body.size[1] === 16, "the ring stands proud of the body");
  const mats = new Set(cubes.flatMap((c) => Object.values(c.uv).map((f) => f.material_instance))); ok(mats.has("body") && mats.has("ring") && [...mats].every((m) => mi[m]), "every face names a defined material instance");
  const tt = JSON.parse(fs.readFileSync(RP + "/textures/terrain_texture.json", "utf8")).texture_data;
  ok(["qol_mecca_body", "qol_mecca_ring"].every((k) => tt[k] && fs.existsSync(RP + "/" + tt[k].textures + ".png")), "both textures registered and present");
  ok(/tile.qol:mecca_block.name=/.test(fs.readFileSync(RP + "/texts/en_US.lang", "utf8")), "block is named");
  const rc = JSON.parse(fs.readFileSync(BP + "/recipes/mecca_block.json", "utf8"))["minecraft:recipe_shapeless"];
  ok(rc.ingredients.some((i) => i.item === "qol:foreskin") && rc.ingredients.some((i) => i.item === "minecraft:obsidian") && rc.result.item === "qol:mecca_block", "recipe: Foreskin + obsidian -> Mecca block");
  const g = mk("atheist", false); ok(M.giveMecca(g) && g.given[0] === "qol:mecca_block", "test menu helper gives the block");
}
console.log(fails ? `\n${fails} FAILED` : "\nall passed"); process.exit(fails ? 1 : 0);
