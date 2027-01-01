// A probe for the official server: what a script's blow really takes from a player without armour on each difficulty, how far a shove throws him, and how fast the wild Therizinosaurus really runs, flat and uphill.
// Not in the pack. It is the script of a small pack of its own beside ours (depends on @minecraft/server and @minecraft/server-gametest, both "beta"); then: scriptevent probe:king
// It answers in the log, lines that begin with KING. How to read them: README.md, "The blow of the king".
import { world, system } from "@minecraft/server";
import { spawnSimulatedPlayer } from "@minecraft/server-gametest";

const KING = "qol:look_therizinosaurus_canon", Y = 150, say = (o) => console.warn("KING " + JSON.stringify(o));
const wait = (n) => new Promise((f) => system.runTimeout(f, n)), round = (n) => +n.toFixed(2);
const health = (p) => p.getComponent("minecraft:health");

async function harm(d, bot, king) {
  for (const level of ["Easy", "Normal", "Hard"]) {
    world.setDifficulty(level); await wait(5);
    const row = { level: world.getDifficulty() };
    for (const n of [1, 2, 6, 9.34, 10, 14]) {
      health(bot).resetToMaxValue(); await wait(30);           // longer than the moment in which a second blow does not count
      const was = health(bot).currentValue; bot.applyDamage(n, { cause: "entityAttack", damagingEntity: king }); await wait(3);
      row[`asked ${n}`] = round(was - health(bot).currentValue);
    }
    say(row);
  }
}
async function shove(bot) {
  for (const [far, up] of [[3.5, 0.4], [0.6, 0.2], [1, 0.4]]) {
    bot.teleport({ x: 0.5, y: Y + 1, z: 0.5 }); health(bot).resetToMaxValue(); await wait(40);
    const was = health(bot).currentValue, a = { ...bot.location }; bot.applyKnockback({ x: far, z: 0 }, up); await wait(40);
    say({ shove: [far, up], blocks: round(Math.hypot(bot.location.x - a.x, bot.location.z - a.z)), lost: round(was - health(bot).currentValue) });
  }
}
/** It runs after him, who is always twelve blocks ahead: blocks a second over the last three of five. */
async function race(d, bot, name, top) {
  bot.teleport({ x: 14.5, y: top(14) + 1, z: 0.5 }); await wait(10);      // near first: an animal more than 44 blocks from every player goes at once
  const king = d.spawnEntity(KING, { x: 2.5, y: top(2) + 1, z: 0.5 }); await wait(20);
  const ahead = system.runInterval(() => { try { const x = Math.min(118, king.location.x + 12); bot.teleport({ x, y: top(Math.floor(x)) + 1, z: 0.5 }); } catch { /* */ } }, 1);
  king.applyDamage(1, { cause: "entityAttack", damagingEntity: bot }); await wait(40);
  const a = { ...king.location }, t = system.currentTick; await wait(60);
  const s = (system.currentTick - t) / 20, b = king.location; system.clearRun(ahead);
  say({ race: name, "blocks a second": round(Math.hypot(b.x - a.x, b.z - a.z) / s), climbed: round(b.y - a.y), pace: round(king.getComponent("minecraft:movement").currentValue) }); king.remove(); await wait(5);
}
async function run(part) {
  const d = world.getDimension("overworld"), level = world.getDifficulty();
  d.runCommand("gamerule naturalregeneration false"); d.runCommand("gamerule domobspawning false"); d.runCommand(`tickingarea add -16 0 -16 127 0 15 king true`); await wait(100);
  const flat = () => Y, hill = (k) => (x) => Y + Math.floor(Math.max(0, x - 8) / k);
  const build = (top) => { for (let x = -12; x < 124; x++) d.runCommand(`fill ${x} ${Y} -4 ${x} ${Y + 62} 4 air`); for (let x = -12; x < 124; x++) d.runCommand(`fill ${x} ${Math.max(Y, top(x) - 1)} -4 ${x} ${top(x)} 4 stone`); };
  build(flat);
  const bot = spawnSimulatedPlayer({ dimension: d, x: 0.5, y: Y + 1, z: 0.5 }, "Tester", "Survival"); await wait(60);
  try {
    const still = d.spawnEntity(KING, { x: -6.5, y: Y + 1, z: 0.5 }); still.addTag("qolzoo_probe");      // an exhibit never defends itself
    if (part !== "race" && part !== "shove") await harm(d, bot, still); still.remove(); if (part !== "race") await shove(bot); if (part === "shove") return; world.setDifficulty("Easy");
    await race(d, bot, "flat", flat);
    for (const k of [1, 2, 3]) { build(hill(k)); await wait(20); await race(d, bot, `one up in ${k}`, hill(k)); }
  } finally { world.setDifficulty(level); d.runCommand("tickingarea remove king"); say({ done: 1 }); }
}
system.afterEvents.scriptEventReceive.subscribe((e) => { if (e.id === "probe:king") run(e.message).catch((err) => say({ error: String(err) })); });
say({ ready: 1 });
