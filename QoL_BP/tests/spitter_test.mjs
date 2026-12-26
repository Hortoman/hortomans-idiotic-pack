// 2.28.0: the spitter's spit (mock only): frill opens, spit flies with particles, poisons and blinds; nothing through walls or at creative players.
import { world, system } from "@minecraft/server";
const S = await import("./scripts/spitter.js");
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
let wall = false; const parts = [], fx = []; let hurt = 0, mode = "survival", ents = [];
const dim = { id: "minecraft:overworld", getEntities: () => ents, getBlockFromRay: () => (wall ? {} : undefined), spawnParticle: (n) => parts.push(n), playSound() {} };
const m = { id: "s", typeId: S.SPITTER, isValid: true, dimension: dim, location: { x: 0, y: 64, z: 0 }, props: {}, setProperty(k, v) { this.props[k] = v; } };
const p = { id: "p", isValid: true, dimension: dim, location: { x: 7, y: 64, z: 0 }, getGameMode: () => mode, applyDamage: (d) => { hurt += d; }, addEffect: (n) => fx.push(n) };
world.getAllPlayers = () => [p]; ents = [m];
const run = (n) => { for (let i = 0; i < n; i++) { system.currentTick++; S.spitStep(); } };
system.currentTick = 100; wall = true; S.lookStep(); ok(!m.props["qol:spitting"], "not through a wall");
wall = false; mode = "creative"; S.lookStep(); ok(!m.props["qol:spitting"], "not at a creative player");
mode = "Survival"; S.lookStep(); ok(m.props["qol:spitting"] === true, "frill opens");
run(S.WINDUP - 1); ok(parts.length === 0, "wind-up first");
run(14); ok(parts.length > 0 && parts.every((n) => n === "qol:spit"), "spit is visible");
ok(hurt === S.DAMAGE && fx.includes("poison") && fx.includes("blindness"), "hit: hurt, poisoned, blinded");
ok(m.props["qol:spitting"] === false && S.globs.length === 0, "frill shuts again");
S.lookStep(); ok(m.props["qol:spitting"] === false, "it has to wait before the next spit");
