// T45: the boogie bomb. Everybody near dances but the thrower; a dance is done twice; who cannot dance is left alone; every clip exists and is as long as the script believes.
import { readFileSync, readdirSync } from "node:fs";
import { system } from "@minecraft/server";
const B = await import("./scripts/boogie.js"), D = await import("./scripts/dance_data.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const fx = [], cmds = [], sounds = [], ents = []; let n = 0;
const mob = (typeId, x, o = {}) => { const e = { id: "e" + n++, typeId, isValid: true, location: { x, y: 64, z: 0 }, isOnGround: true, plays: [], fx: [], ev: [], hops: 0, rot: null, getComponent: (c) => (c === "minecraft:health" ? (o.dead ? undefined : {}) : c === "minecraft:rideable" ? { getRiders: () => o.riders ?? [] } : undefined),
  playAnimation(a, k) { this.plays.push([a, k]); }, addEffect(f, t, k) { this.fx.push([f, t, k.amplifier]); }, setRotation(r) { this.rot = r; }, getHeadLocation() { return { x, y: 65.6, z: 0 }; }, dimension: { spawnParticle: (id) => fx.push(id) }, applyImpulse() { this.hops++; }, triggerEvent(v) { this.ev.push(v); }, remove() { this.isValid = false; } }; ents.push(e); return e; };
const dim = { getEntities: (q) => ents.filter((e) => Math.abs(e.location.x - q.location.x) <= q.maxDistance), playSound: (s) => sounds.push(s), spawnParticle: (id) => fx.push(id), runCommand: (c) => cmds.push(c), getBlock: ({ y }) => ({ isAir: y >= 62, isLiquid: false }) };
const me = mob("minecraft:player", 5), friend = mob("minecraft:player", 1), zombie = mob("minecraft:zombie", 2), sol = mob("qol:scorpion", 3), creeper = mob("minecraft:creeper", 4), far = mob("minecraft:zombie", 40), item = mob("minecraft:item", 1, { dead: true }), horse = mob("minecraft:horse", 2, { riders: [me] });
B.initBoogie(); const bomb = { typeId: B.THROWN, remove() { this.gone = true; } };
globalThis.__fire("after", "projectileHitBlock", { projectile: bomb, dimension: dim, location: { x: 0, y: 64, z: 0 }, source: me });
ok(bomb.gone && sounds[0] === "qol.boogie", "it lands, plays its beat and is gone");
ok(zombie.plays.length === 1 && sol.plays.length === 1 && friend.plays.length === 1, "zombie, scorpion and the other player dance");
ok(!me.plays.length && !me.fx.length && !far.plays.length && !item.fx.length && !horse.fx.length, "not the thrower, not who is far, not an item, not a mount with its rider");
ok(/^animation\.qol_dance\.\w+\.(default|gangnam|carlton)$/.test(zombie.plays[0][0]), "a clip by its name: " + zombie.plays[0][0]);
const name = zombie.plays[0][0].split(".").pop(); ok(zombie.fx[0][1] === 2 * Math.round(D.SECONDS[name] * 20), "held for two rounds of the dance");
globalThis.__fire("after", "projectileHitEntity", { projectile: { typeId: B.THROWN, remove() {} }, dimension: dim, location: { x: 0, y: 64, z: 0 }, source: me });
ok(zombie.plays.length === 1, "a second bomb does not start it over");
const arrow = { isValid: true, getComponent: () => ({ owner: zombie }), remove() { this.gone = true; } }, mine = { isValid: true, getComponent: () => ({ owner: me }), remove() { this.gone = true; } };
globalThis.__fire("after", "entitySpawn", { entity: arrow }); globalThis.__fire("after", "entitySpawn", { entity: mine }); ok(arrow.gone && !mine.gone, "a dancer's arrow vanishes, mine does not");
for (let t = 0; t < 700; t++) { system.currentTick = t; B.boogieTick(t); }
ok(zombie.rot?.x === 0 && creeper.hops > 5 && creeper.ev.length > 5, "held facing the thrower; who has no clip hops, and a creeper does not blow up");
ok(zombie.plays.length === 2 && zombie.plays[1][0] === zombie.plays[0][0] && zombie.plays[1][1].controller !== zombie.plays[0][1].controller, "the same dance, twice"); ok(![zombie, sol, creeper, friend].some(B.isDancing), "it ends"); ok(fx[0] === "qol:boogie_burst" && fx[1] === "qol:boogie_floor" && fx.includes("qol:boogie_note"), "glitter, a floor of lights, notes over the dancers"); ok(friend.rot === null, "nobody turns a player's head");
const seen = new Set(); for (let i = 0; i < 200; i++) { const e = mob("minecraft:zombie", 0); B.dance(e, null); seen.add(e.plays[0][0]); } ok(seen.size === 3, "each picks its own, all three come up");
const P = readdirSync(process.env.QOL_RP + "/particles").map((f) => JSON.parse(readFileSync(`${process.env.QOL_RP}/particles/${f}`)).particle_effect.description.identifier); ok(["qol:boogie_burst", "qol:boogie_floor", "qol:boogie_note"].every((i) => P.includes(i)) && cmds.length === 2, "the effects exist; a second bomb stops the first song");
const all = {}, dir = process.env.QOL_RP + "/animations"; for (const f of readdirSync(dir).filter((f) => f.startsWith("dance_"))) Object.assign(all, JSON.parse(readFileSync(`${dir}/${f}`)).animations);
const miss = [], off = []; for (const c of new Set(Object.values(D.CLIP))) for (const [d, s] of Object.entries(D.SECONDS)) { const a = all[`animation.qol_dance.${c}.${d}`]; if (!a) miss.push(c + "." + d); else if (Math.abs(a.animation_length - s) > 0.02) off.push(c + "." + d); }
ok(!miss.length && !off.length, `${Object.keys(D.CLIP).length} mobs, every clip is there and lasts what the script believes ${miss.concat(off).slice(0, 5)}`);
