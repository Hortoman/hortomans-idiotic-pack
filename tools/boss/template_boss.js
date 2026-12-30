// NAME, the boss of PLACE (T-number). His orders: .synaptic/playgrounds/T<n>-<name>/fight.md. How it is made: .synaptic/knowledge/building/boss-pipeline.md
// Copy to QoL_BP/scripts/<name>.js, put it in the init list of main.js, bossSong into radio.js, a page into menu.js, a row into module-map.md. NOT TESTED IN GAME.
import { system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { BODIES } from "./NAME_data.js";                                           // written by tools/<name>/install.py through tools/boss/pack_boss.py
import { bossKit, later, sound, dust, shake, facing, bolt, white } from "./boss_kit.js";

const JOINTS = 21;                                                                 // how many the exporter writes, and in which order: say it here
const LIMB = { R: [[6, 7, 0.4], [7, 8, 0.5]] };                                    // what strikes
const FLESH = [[0, 1, 0.55, "head"], [3, 4, 0.75, "trunk"], [5, 6, 0.42, "armR"]]; // what can be struck. "trunk" never breaks, every other part makes him stagger once
// at: from the table of reach (REACH=1 boss_look.mjs), never guessed. Every distance needs two moves, or one that leaves it
// close: reaches who leans on his belly. Every body needs one of those, and one for his back that reaches 2 blocks
export const MOVES = { 1: {
  quick: { at: [3, 6], w: 26, cd: 40, cost: 1, any: true },
  heavy: { at: [3, 7], w: 11, cd: 130, cost: 2, heavy: true },
  leap: { at: [7, 12], w: 22, cd: 110, cost: 2, heavy: true, far: true, soft: 5 },
  behind: { at: [0, 6], w: 20, cd: 90, cost: 1, behind: true, round: { turn: 2.4, room: 4.8 } },
} };
export const TEMPER = { 1: { think: [22, 54], ring: 7.5, aim: 5.2, pace: (BODIES[1].acts.walk.pace ?? 2) / 20, turn: 4.5, breath: 7, rest: [54, 76], on: 0.55, lead: 0.55, stand: 0.45 } };
const K = bossKit({
  family: "qol_NAME", bodies: BODIES, joints: JOINTS, limb: LIMB, flesh: FLESH, moves: MOVES, temper: TEMPER, harm: 2, reach: 17, fury: 0.4, rage: 0.45, feet: { 1: [15, 18] },
  on: {
    cue: (f, m, name) => sound(f, m.heavy ? "mob.ravager.roar" : "mob.hoglin.angry", f.loc, 0.8, 2),
    event: (f, what, power) => { if (what === "roar") { sound(f, "mob.warden.roar", f.loc, 0.8, 5); shake(f, f.loc, 0.4, 1); } },
    swing: (f, strike, q, first) => { if (first) sound(f, "mob.phantom.swoop", q, 0.7, 1.6); },
    step: (f, q) => sound(f, "mob.ravager.step", q, 0.7), hurt: (f, part, q) => dust(f, "qol:gore", q), tired: (f) => sound(f, "mob.horse.breathe", f.loc, 0.4, 3), slam: (f, q) => { sound(f, "mace.heavy_smash_ground", q, 0.7, 3); shake(f, q, 0.35); },
    change: (f) => { f.stage = "change"; f.q = []; bolt(f, f.loc); white(f); later(f, 40, () => { f.stage = "over"; K.drop(f); }); },          // his health is spent: the next body, or the end. Rewards: spill(f, [[place, id]]) in the tick of the last bolt
    lost: (f) => K.drop(f),                                                        // nobody left
  },
});
export const kit = K, bossSong = K.songFor;
export function fightHere(player) { const l = player.location, f = K.start(player.dimension, { x: l.x, y: Math.floor(l.y), z: l.z + 12 }, { reach: 40 }); f.yaw = facing(f, l); K.body(f, "1", "idle"); K.ready(f); return f; }
export function labStart(dim, c) { const f = K.start(dim, c, { id: "t" }); K.body(f, "1", "idle"); K.ready(f); return f; }          // for the report card
export function initNAME() { K.listen(); system.runInterval(timed("NAME", () => { for (const f of [...K.fights.values()]) try { K.step(f); } catch (e) { warnOnce("NAME-step", e); } }), 1); }
