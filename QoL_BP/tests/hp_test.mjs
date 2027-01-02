// The health bars (hp.js): an animal's real name, the bar over the head, and no bar in the game's death message, which reads the name tag at the moment of the blow.
import { readFileSync, readdirSync } from "node:fs";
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
// ---- one life, one bar: whoever has the game's own (a boss at the top of the screen, a mount's hearts) gets none of ours
{ const dir = `${process.env.QOL_BP}/entities`, boss = new Set(["minecraft:wither", "minecraft:ender_dragon"]), all = ["minecraft:zombie"];
  for (const f of readdirSync(dir)) { const t = readFileSync(`${dir}/${f}`, "utf8"), id = /"identifier"\s*:\s*"([^"]+)"/.exec(t)?.[1]; if (!id) continue; all.push(id); if (t.includes('"minecraft:boss"') && id !== "qol:study_bar") boss.add(id); }
  const off = [...new Set([...all, ...boss])].filter((id) => !!H.hasOwnBar?.(id) !== boss.has(id));
  ok(boss.size > 25 && !off.length, `hp.js knows the ${boss.size} who have a boss's bar, and nobody else (${off.slice(0, 4)})`);
  const b = beast("qol:humbaba_4abc", 3); p.seen = [b]; p.hp = 20; const plate = H.targetText(p); hit(b); wait(2); ok(!plate && b.nameTag === "" && !b.hasTag("qol_bar"), "a boss: no plate and nothing over its head, before the blow and after it");
  const horse = beast("minecraft:horse", 0, 30), cow2 = beast("minecraft:cow", 4, 10), get = p.getComponent; p.getComponent = (n) => (n === "minecraft:riding" ? { entityRidingOn: horse } : get(n));
  p.seen = [horse]; const own = H.targetText(p); p.seen = [horse, cow2]; ok(!own && H.targetText(p)?.startsWith("§fCow "), "in the saddle: nothing about the mount, and the cow behind its ears is seen"); p.getComponent = get; p.seen = [horse]; ok(H.targetText(p)?.startsWith("§fHorse "), "on foot it is an animal like any other"); }

// ---- the plate leaves as soon as the bar is over the head, also where it is a plain line (Full Map open, or the plate switched off)
{ const HUD = await import("./scripts/hud.js"), CFG = await import("./scripts/config.js"); w.base = (x, y) => (y < 64 ? "minecraft:stone" : "minecraft:air");
  for (const cfg of [{ jadeHud: true, giantMap: false }, { jadeHud: false, giantMap: false }, { jadeHud: true, giantMap: true }]) {
    const q = person("q" + JSON.stringify(cfg), 0), sheep = beast("minecraft:sheep", 3, 8), line = []; q.onScreenDisplay = { setTitle() {}, setActionBar: (t) => line.push(t) }; Object.assign(CFG.getCfg(q), { mobHp: 2, ...cfg }); q.seen = [sheep];
    const tick = () => { system.currentTick += 2; HUD.hudTick(q, system.currentTick & ~1, [q]); }; tick(); const before = line.at(-1); sheep.addTag("qol_bar"); tick();
    ok(/Sheep/.test(before) && line.at(-1) === "§q§j§j", `${JSON.stringify(cfg)}: the line is taken back when the bar goes over the head`); } }
console.log(bad ? `\n${bad} FAILED` : "\nall passed");
