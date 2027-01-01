// The health bars (hp.js): an animal's real name, the bar over the head, and no bar in the game's death message, which reads the name tag at the moment of the blow.
import { readFileSync } from "node:fs";
import { world, system, __subs } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";
const H = await import("./scripts/hp.js"), { ZOO } = await import("./scripts/zoo_data.js");
let bad = 0; const ok = (c, m) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + m); };
const due = []; system.runTimeout = (f, n = 1) => { due.push([system.currentTick + n, f]); };
const wait = (n) => { for (let i = 0; i < n; i++) { system.currentTick++; for (const d of due.splice(0)) if (d[0] <= system.currentTick) d[1](); else due.push(d); H.hpTick(system.currentTick); } };
const w = new World(), lang = Object.fromEntries(readFileSync(`${process.env.QOL_RP}/texts/en_US.lang`, "utf8").split("\n").filter((l) => /^entity\..*=/.test(l)).map((l) => { const i = l.indexOf("="); return [l.slice(7, i).replace(/\.name$/, ""), l.slice(i + 1).trim()]; }));
world.getDimension = () => w;
const person = (id, x) => { const p = mkPlayer(id, w, x, 0), get = p.getComponent; p.hp = 20; p.mode = "Survival"; p.getGameMode = () => p.mode; p.getComponent = (n) => (n === "minecraft:health" ? { currentValue: p.hp, effectiveMax: 20 } : get(n)); p.seen = []; p.getEntitiesFromViewDirection = () => p.seen.map((entity) => ({ entity })); return p; };
const beast = (id, x, hp = 90) => { const e = w.spawnEntity(id, { x, y: 64, z: 0 }), dyn = {}; e.hp = hp; e.getComponent = (n) => (n === "minecraft:health" ? { currentValue: e.hp, effectiveMax: hp } : undefined); e.hasComponent = () => false; e.getDynamicProperty = (k) => dyn[k]; e.setDynamicProperty = (k, v) => { dyn[k] = v; }; return e; };
const p = person("p", 0); world.getAllPlayers = () => [p];
H.initHp();
const hit = (m, n = 3) => { m.hp -= n; for (const f of __subs["after.entityHurt"]) f({ hurtEntity: m, damageSource: { damagingEntity: p, cause: "entityAttack" } }); };

// ---- the name
const wrong = ZOO.mobs.filter((m) => { const e = beast(m.id, 3); p.seen = [e]; const t = H.targetText(p); e.remove(); return t && !t.startsWith(`§f${lang[m.id] ?? m.name} `); });
ok(!wrong.length, `every animal is called by its name in the game: ${wrong.slice(0, 3).map((m) => m.id)}${wrong.length > 3 ? ` and ${wrong.length - 3} more` : ""}`);
const cow = beast("minecraft:cow", 3, 10); p.seen = [cow]; ok(H.targetText(p).startsWith("§fCow "), "the game's own keep theirs");
cow.nameTag = "Berta"; ok(H.targetText(p).startsWith("§fBerta "), "a name somebody gave it comes first");

// ---- the bar, and the blow that kills
const king = beast("qol:look_therizinosaurus_canon", 3); p.seen = [king];
hit(king); wait(4); ok(king.nameTag.includes("█") && king.nameTag.includes("87/90") && !H.targetText(p), "hit it, and the bar is over its head, not in two places");
p.hp = 5; wait(2); ok(king.nameTag === "" && H.targetText(p)?.startsWith("§fNew Therizinosaurus: Canon "), "one blow could kill him now: its tag is its name again, and the plate at the top has the bar");
hit(king); wait(1); ok(king.nameTag === "", "hitting it again does not bring the bar back while he may die");
p.hp = 20; wait(2); ok(king.nameTag.includes("84/90"), "he is well again: so is the bar");
p.location.x = -40; p.hp = 5; wait(2); ok(king.nameTag.includes("█"), "too far away to be killed by it: the bar stays"); p.location.x = 0;
p.mode = "Creative"; wait(2); ok(king.nameTag.includes("█"), "nobody dies in creative: the bar stays"); p.mode = "Survival"; p.hp = 20; wait(2);
H.bareName(king); ok(king.nameTag === "", "a script clears it right before its own blow"); wait(2); ok(king.nameTag.includes("█"), "and it is back after it");
wait(100); ok(king.nameTag === "" && !king.hasTag("qol_bar"), "gone by itself after four seconds");
const named = beast("minecraft:zombie", 2, 20); named.nameTag = "Paco"; p.hp = 20; hit(named); wait(2); ok(named.nameTag.startsWith("Paco\n"), "a named one keeps its name over the bar"); p.hp = 6; wait(2); ok(named.nameTag === "Paco", "and kills by that name");
p.hp = 20; hit(named, 1); wait(2); const meek = beast("minecraft:cow", 3, 10); p.hp = 3; hit(meek, 2); wait(2); ok(meek.nameTag.includes("█"), "an animal that hurts nobody keeps its bar, however badly he is");
const creeper = beast("minecraft:creeper", 3, 20); p.hp = 20; hit(creeper, 2); wait(2); ok(creeper.nameTag === "", "a creeper beside him may kill from full health"); creeper.location.x = 9; wait(2); ok(creeper.nameTag.includes("█"), "farther off it has its bar");
console.log(bad ? `\n${bad} FAILED` : "\nall passed");
