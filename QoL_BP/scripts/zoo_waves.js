// ENDLESS WAVES on the zoo's court (his order, 2027-01-01: "a wave gamemode in the zoo arena where the objective isnt completion but how long you can last, so make it like cod zombies, indefinitely running with boss waves and your equipment getting better every couple of waves").
// Start and join at the arena post (zoo_arena.js). Everybody starts with a wooden sword; every other wave the pack hands out something better; every fifth wave is a boss. Nobody can win. Who falls comes back with the next wave, as long as one still stands.
// What a player brought along is stored in the world before he gets anything (stash), and given back at the end, when he leaves, when he comes back after the game was shut, or after he died. Numbers and choices are pure and tried in tests/zoo_waves_test.mjs. Mock only.
import { world, system, ItemStack, ItemLockMode, BlockVolume } from "@minecraft/server";
import { FLOOR } from "./zoo_base.js";
import { COURT, GAMES_DIM, POSTS } from "./zoo_games.js";
import { made } from "./boss_gear.js";
import { courtBoss, endless, HUMBABA, HYDRA } from "./zoo_arena.js";
import { MARROW, SKELETON, mindOf, notice, ours, stage } from "./evil_skeleton.js";
import { KING, kingLab, kingState } from "./claws.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";

const EVENT = "qol_event", KEEP = "qol:waves_keep", BEST = "qol:waves_best", MARK = "qol:waves_stash"; export const TAG = "qol_wave";
export const REST = 240, FIRST = 120, BOSS_EVERY = 5, AWAY = 200;                // ticks of rest between two waves, before the first; ticks outside the court until you are out
// ---- what you get. Each step puts things in their places over what was there
const A = (m, prot) => Object.fromEntries([["Head", "helmet"], ["Chest", "chestplate"], ["Legs", "leggings"], ["Feet", "boots"]].map(([s, n]) => [s, [`${m}_${n}`, 1, { unbreaking: 3, ...(prot ? { protection: prot } : {}) }]]));
/** [wave, what it is called, worn, bag by slot]: 0 blade, 1 bow, 2 gun, 3 second gun, 4 food, 5 apples, 6 the big apples, 9 arrows, 10 and 11 tantalum */
export const LADDER = [
  [1, "a wooden sword and some bread", {}, { 0: ["wooden_sword"], 4: ["bread", 16] }],
  [3, "a stone sword, a bow and leather", A("leather"), { 0: ["stone_sword", 1, { unbreaking: 3 }], 1: ["bow", 1, { unbreaking: 3 }], 9: ["arrow", 48] }],
  [5, "an iron sword and a shield", { Offhand: ["shield", 1, { unbreaking: 3 }] }, { 0: ["iron_sword", 1, { unbreaking: 3 }], 4: ["cooked_beef", 16] }],
  [7, "iron armour and golden apples", A("iron"), { 5: ["golden_apple", 4] }],
  [9, "a sharper sword, a stronger bow", {}, { 0: ["iron_sword", 1, { sharpness: 3, unbreaking: 3 }], 1: ["bow", 1, { power: 3, unbreaking: 3 }] }],
  [11, "a laser gun", A("iron", 2), { 2: ["qol:laser_gun_copper"], 10: ["qol:tantalum_nugget", 32] }],
  [13, "a diamond sword", {}, { 0: ["diamond_sword", 1, { sharpness: 3, unbreaking: 3 }], 5: ["golden_apple", 8] }],
  [15, "diamond armour", A("diamond", 2), { 1: ["bow", 1, { power: 5, flame: 1, unbreaking: 3 }] }],
  [17, "a laser shotgun", {}, { 3: ["qol:laser_shotgun_copper"], 10: ["qol:tantalum_nugget", 64] }],
  [19, "netherite, head to foot", A("netherite", 3), {}],
  [21, "the chainsword", {}, { 0: ["qol:chainsword_awake"], 6: ["enchanted_golden_apple", 1], 11: ["qol:tantalum_nugget", 64] }],
  [23, "the best armour there is, and a totem", { ...A("netherite", 4), Offhand: ["totem_of_undying"] }, { 7: ["shield", 1, { unbreaking: 3 }] }],
  [25, "better guns", {}, { 2: ["qol:postal_rifle_copper"], 3: ["qol:laser_shotgun_iron"], 6: ["enchanted_golden_apple", 2] }],
];
/** After the ladder: every other wave two more hearts, up to twenty. */
export const hearts = (w) => Math.max(0, Math.min(10, Math.floor((w - 25) / 2)));
/** All a player should have at wave w: { worn, bag }. */
export function kitAt(w) { const worn = {}, bag = {}; for (const [n, , a, b] of LADDER) if (n <= w) { Object.assign(worn, a); Object.assign(bag, b); } return { worn, bag }; }
// ---- who comes
/** [entity, born as, from wave, weight, until wave]. The husks are the crowd: they do not burn by day. */
export const CROWD = [["minecraft:husk", 0, 1, 10, 14], [SKELETON, "kind_3", 1, 3, 99], [SKELETON, "kind_2", 1, 3, 99], [SKELETON, "kind_0", 2, 5, 99], ["minecraft:spider", 0, 2, 4, 12], [SKELETON, "kind_1", 3, 4, 99], ["qol:solifuge", 0, 4, 4, 99], ["qol:amblypygid", 0, 6, 3, 99], [SKELETON, "pair", 6, 3, 99], ["qol:uropygid", 0, 8, 3, 99], ["minecraft:vindicator", 0, 9, 4, 99], ["qol:scorpion", 0, 11, 2, 99], ["qol:rock_troll", 0, 12, 2, 99], [MARROW, "kind_3", 11, 2, 99], [MARROW, "kind_0", 13, 4, 99], [MARROW, "kind_1", 14, 4, 99], ["qol:mantis", 0, 16, 2, 99], [MARROW, "pair", 18, 3, 99], [KING, 0, 21, 1, 99]];
/** Every fifth wave, round and round: [name, entity, how many the first time]. The two of the pack come with everything they can do. */
export const BOSSES = [["The Ravager", "minecraft:ravager", 1], ["The Elder Marrow", MARROW, 1], ["The Warden", "minecraft:warden", 1], ["The Pale Hydra", HYDRA, 1], ["The Wither", "minecraft:wither", 1], ["Humbaba", HUMBABA, 1]];
export const bossOf = (w) => (w % BOSS_EVERY ? undefined : (() => { const i = w / BOSS_EVERY - 1, [name, id, n] = BOSSES[i % BOSSES.length], round = Math.floor(i / BOSSES.length); return { name, id, n: [HYDRA, HUMBABA].includes(id) ? 1 : n + round, round }; })());
export const boneNight = (w) => w % 10 === 7;                                     // only skeletons: they fight as a group (skeleton_squad.js)
export const countOf = (w, players = 1) => Math.round(Math.min(48, 6 + 2 * w) * (w % BOSS_EVERY ? 1 : 0.35) * (1 + 0.5 * (players - 1)));
export const atOnce = (w, players = 1) => Math.min(16, (w % BOSS_EVERY ? Math.min(12, 5 + Math.floor(w / 2)) : 4) + 2 * (players - 1));
/** x health, x harm: slowly at first, then it never stops. */
export const tough = (w) => (w <= 10 ? 1 + 0.08 * (w - 1) : Math.min(40, 1.72 * 1.07 ** (w - 10))), force = (w) => 1 + 0.04 * Math.max(0, w - 3);
export function draw(w, rnd = Math.random) { const L = CROWD.filter(([id, , from, , to]) => w >= from && w <= to && (!boneNight(w) || id === SKELETON || id === MARROW)); let x = rnd() * L.reduce((s, q) => s + q[3], 0); for (const q of L) if ((x -= q[3]) < 0) return q; return L.at(-1); }
export const DROPS = { ammo: ["§bFull ammo", "minecraft:arrow"], boom: ["§cKaboom", "minecraft:tnt"], insta: ["§eOne blow is enough", "minecraft:skeleton_skull"], mend: ["§aAll healed, all mended", "minecraft:golden_apple"] };
const LUCK = 0.045, MOST_DROPS = 3, INSTA = 400, LIES = 500;

let G = null;                                                                    // { players: Map(id -> { p, out, away }), wave, phase, at, owed, alive: Map(id -> { e, at }), boss, drops, given, insta, t0, kills, loop }
export const game = () => G;
const say = (p, t) => { try { p.sendMessage(t); } catch { /* just left */ } }, title = (p, t, subtitle) => { try { p.onScreenDisplay.setTitle(t, { fadeInDuration: 5, stayDuration: 45, fadeOutDuration: 10, subtitle }); } catch { /* */ } }, play = (p, id, pitch = 1) => { try { p.playSound(id, { pitch }); } catch { /* */ } };
const island = () => { try { return world.getDimension(GAMES_DIM); } catch { return undefined; } }, ok = (e) => { try { return !!e?.isValid; } catch { return false; } }, hp = (e) => { try { return e.getComponent("minecraft:health"); } catch { return undefined; } };
const MID = { x: (COURT.x0 + COURT.x1 + 1) / 2, z: (COURT.z0 + COURT.z1 + 1) / 2 }, IN = { x: MID.x - 8, y: FLOOR + 1, z: MID.z }, STAND = { x: POSTS.arena[0] + 0.5, y: FLOOR + 1, z: POSTS.arena[1] - 2 + 0.5 };
const inside = (l, m = 0) => l.x >= COURT.x0 - m && l.x <= COURT.x1 + 1 + m && l.z >= COURT.z0 - m && l.z <= COURT.z1 + 1 + m && l.y > FLOOR - 4 && l.y < FLOOR + 24;
const standing = () => [...(G?.players.values() ?? [])].filter((q) => !q.out && ok(q.p) && (hp(q.p)?.currentValue ?? 1) > 0), everyone = (t) => { for (const q of G.players.values()) if (ok(q.p)) say(q.p, t); };
export const best = () => Number(world.getDynamicProperty(BEST) ?? 0) || 0;
// ---- his own things
const SLOTS = ["Head", "Chest", "Legs", "Feet", "Offhand"], BOX = 27, ROOM = 2;          // two barrels hold the 36 places of the bag and the five on the body
const bagOf = (p) => p.getComponent("minecraft:inventory").container, wornOf = (p) => p.getComponent("minecraft:equippable"), idOf = (p) => "qol:waves_" + String(p.id).replace(/[^\w]/g, "m");
const things = (p) => { const b = bagOf(p), w = wornOf(p); return [...Array.from({ length: 36 }, (_, i) => b.getItem(i)), ...SLOTS.map((s) => w.getEquipment(s))]; };
function strip(p) { const b = bagOf(p), w = wornOf(p); for (let i = 0; i < 36; i++) b.setItem(i, undefined); for (const s of SLOTS) w.setEquipment(s, undefined); }
/** A piece of sky over his head, for a moment: nobody is there, and it is loaded because he is. */
const sky = (p, up) => ({ x: Math.floor(p.location.x), y: p.dimension.heightRange.max - 3 - up, z: Math.floor(p.location.z) });
const boxes = (dim, at) => Array.from({ length: ROOM }, (_, i) => dim.getBlock({ x: at.x + i, y: at.y, z: at.z }));
const clearBoxes = (dim, at) => { for (const b of boxes(dim, at)) try { const c = b.getComponent("minecraft:inventory")?.container; if (c) for (let i = 0; i < c.size; i++) c.setItem(i, undefined); b.setType("minecraft:air"); } catch { /* */ } };
const same = (a, b) => (!a && !b) || (!!a && !!b && a.typeId === b.typeId && a.amount === b.amount);
/** What is stored under his name, read back out of the world. Undefined: nothing could be read. */
function unpack(p, up) {
  const dim = p.dimension, at = sky(p, up); try { world.structureManager.place(idOf(p), dim, at); const B = boxes(dim, at).map((b) => b.getComponent("minecraft:inventory")?.container); return B.every(Boolean) ? Array.from({ length: 41 }, (_, i) => B[Math.floor(i / BOX)].getItem(i % BOX)) : undefined; } catch (e) { warnOnce("waves-unpack", e); return undefined; } finally { clearBoxes(dim, at); }
}
/** Stored, read back and compared; only then is anything taken from him. */
export function stash(p) {
  if (p.getDynamicProperty(MARK)) return giveBack(p) && stash(p);          // the last time never ended
  const dim = p.dimension, at = sky(p, 0), T = things(p); let fine = false;
  try {
    const B = boxes(dim, at); for (const b of B) b.setType("minecraft:barrel"); const C = boxes(dim, at).map((b) => b.getComponent("minecraft:inventory").container); T.forEach((it, i) => it && C[Math.floor(i / BOX)].setItem(i % BOX, it));
    try { world.structureManager.delete(idOf(p)); } catch { /* there was none */ } world.structureManager.createFromWorld(idOf(p), dim, at, { x: at.x + ROOM - 1, y: at.y, z: at.z }, { includeEntities: false, saveMode: "World" }); clearBoxes(dim, at);
    const back = unpack(p, 4); fine = !!back && back.every((it, i) => same(it, T[i]));
  } catch (e) { warnOnce("waves-stash", e); } finally { clearBoxes(dim, at); }
  if (!fine) return false; p.setDynamicProperty(MARK, true); strip(p); return true;
}
/** Everything as it was. Cannot be read: he keeps what he has, and it stays stored. */
export function giveBack(p) {
  if (!p.getDynamicProperty(MARK)) return true; const T = unpack(p, 0); if (!T) { say(p, "§cYour own things could not be fetched here. They are safe: come back to the arena post and tap it."); return false; }
  const b = bagOf(p), w = wornOf(p); strip(p); T.forEach((it, i) => { if (it) try { if (i < 36) b.setItem(i, it); else w.setEquipment(SLOTS[i - 36], it); } catch (e) { warnOnce("waves-give", e); try { p.dimension.spawnItem(it, p.location); } catch { /* */ } } });
  p.setDynamicProperty(MARK, undefined); try { world.structureManager.delete(idOf(p)); } catch (e) { warnOnce("waves-delete", e); } for (const x of ["health_boost", "regeneration", "saturation", "fire_resistance"]) try { p.removeEffect(x); } catch { /* */ } return true;
}
/** Made, and tied to the bag: it cannot be dropped or put in a chest. */
const tied = (what) => { const it = made(what); try { it.lockMode = ItemLockMode.inventory; } catch { /* */ } return it; };
export function equip(p, w, all = false) {
  const b = bagOf(p), on = wornOf(p), kit = all ? kitAt(w) : (() => { const s = LADDER.find(([n]) => n === w); return s ? { worn: s[2], bag: s[3] } : { worn: {}, bag: {} }; })();
  for (const [s, what] of Object.entries(kit.worn)) try { on.setEquipment(s, tied(what)); } catch (e) { warnOnce("waves-wear-" + s, e); } for (const [i, what] of Object.entries(kit.bag)) try { b.setItem(Number(i), tied(what)); } catch (e) { warnOnce("waves-bag-" + what[0], e); }
  if (hearts(w)) try { p.addEffect("health_boost", 1000000, { amplifier: hearts(w) - 1, showParticles: false }); } catch { /* */ }
}
/** What is used up is filled again: a part between two waves, all of it with full ammo. */
export function refill(p, w, full = false) { const b = bagOf(p), { bag } = kitAt(w); for (const i of [4, 5, 6, 9, 10, 11]) { const what = bag[i]; if (!what) continue; try { const have = b.getItem(i), top = what[1] ?? 1, n = Math.min(top, (have?.typeId?.endsWith(what[0].replace(/^.*:/, "")) ? have.amount : 0) + (full ? top : Math.ceil(top / 3))); if (!have || have.typeId.endsWith(what[0].replace(/^.*:/, ""))) b.setItem(i, tied([what[0], n])); } catch (e) { warnOnce("waves-refill", e); } } }
function heal(p) { try { hp(p).resetToMaxValue(); p.addEffect("saturation", 20, { amplifier: 4, showParticles: false }); } catch { /* */ } }
// ---- rules of the world that are borrowed and given back, also after the game was shut
function keep(on) { try { const was = world.getDynamicProperty(KEEP); if (on && was === undefined) { world.setDynamicProperty(KEEP, world.gameRules.keepInventory ? "t" : "f"); world.gameRules.keepInventory = true; } if (!on && was !== undefined) { world.gameRules.keepInventory = was === "t"; world.setDynamicProperty(KEEP, undefined); } } catch (e) { warnOnce("waves-keep", e); } }
const sweep = (items) => { const dim = island(); if (!dim) return; try { for (const e of dim.getEntities({ tags: [TAG] })) e.remove(); if (items) for (const e of dim.getEntities({ type: "minecraft:item" })) if (inside(e.location, 2)) e.remove(); } catch (e) { warnOnce("waves-sweep", e); } };
// ---- coming and going
const creative = (p) => { try { return /creative|spectator/i.test(String(p.getGameMode())); } catch { return false; } };
function enter(p) {
  if (creative(p)) { say(p, "§7You are in creative: nothing here would even look at you. Survival first."); return false; }
  if (String(world.getDifficulty?.() ?? "") === "Peaceful") { say(p, "§7The world is on Peaceful: nobody would come."); return false; }
  if (!stash(p)) { say(p, "§cYour things could not be stored safely, so I did not touch them. No waves for you today."); return false; }
  G.players.set(p.id, { p, out: true }); return true;
}
export function start(p) {
  if (G) return join(p); const dim = island(); if (!dim || p.dimension.id !== GAMES_DIM) { say(p, "§7The waves come to the court of the Games island."); return false; }
  courtBoss.clear(); sweep(true); G = { players: new Map(), wave: 0, phase: "rest", at: system.currentTick + FIRST, owed: 0, alive: new Map(), boss: undefined, drops: [], given: 0, insta: 0, kills: 0, t0: system.currentTick, next: 0 };
  if (!enter(p)) { G = null; return false; } keep(true); courtBoss.peace(true); stage.force = (m) => (G && m.hasTag?.(TAG) ? force(G.wave) : 1);
  title(p, "§cEndless waves", best() ? `The record is wave ${best()}` : "Nobody has lasted yet"); say(p, "§eNobody wins here. Your own things are put away until it is over. §7Everybody else: tap the post to join."); bring(G.players.get(p.id), 1, true);
  G.loop = system.runInterval(timed("zoo_waves", () => { try { step(); } catch (e) { warnOnce("waves-step", e); } }), 5); return true;
}
export function join(p) { if (!G || G.players.has(p.id)) return false; if (!enter(p)) return false; everyone(`§e${p.name ?? "Somebody"} joins with the next wave.`); return true; }
function bring(q, w, all) { q.out = false; q.away = 0; q.p.teleport({ x: IN.x, y: IN.y, z: IN.z + (Math.random() - 0.5) * 6 }, { dimension: island(), rotation: { x: 0, y: -90 } }); equip(q.p, w, all); heal(q.p); }
export function leave(p, words) { const q = G?.players.get(p.id); if (!q) return; G.players.delete(p.id); if (ok(p) && (hp(p)?.currentValue ?? 1) > 0) { giveBack(p); if (words) say(p, words); } if (![...G.players.values()].length) over(); }
/** Nobody stands any more. */
export function over() {
  if (!G) return; const g = G, lasted = g.wave; G = null; if (g.loop !== undefined) system.clearRun(g.loop); stage.force = () => 1; if (g.boss) courtBoss.clear(); for (const { e } of g.alive.values()) if (ok(e)) e.remove(); sweep(true); courtBoss.peace(false);
  const was = best(), record = lasted > was; if (record) world.setDynamicProperty(BEST, lasted); const min = Math.round((system.currentTick - g.t0) / 1200);
  for (const { p } of g.players.values()) { if (!ok(p)) continue; title(p, `§cWave ${lasted}`, record ? "§eA new record" : `The record is ${was}`); say(p, `§lYou lasted ${lasted} wave${lasted === 1 ? "" : "s"}§r, ${g.kills} killed, ${min} minute${min === 1 ? "" : "s"}.${record ? " §eNobody got further." : ""}`); if ((hp(p)?.currentValue ?? 1) > 0) { giveBack(p); try { p.teleport(STAND, { dimension: island() }); } catch { /* */ } } }
  system.runTimeout(() => { if (!G) keep(false); }, 200);          // a dead one must still find his things when he opens his eyes
}
// ---- a wave
export function begin() {
  const g = G; g.wave++; g.phase = "fight"; g.given = 0; const n = Math.max(1, g.players.size), w = g.wave, step_ = LADDER.find(([x]) => x === w), b = bossOf(w); g.owed = countOf(w, n); g.since = system.currentTick; g.next = system.currentTick + 30;
  for (const q of g.players.values()) { if (!ok(q.p) || (hp(q.p)?.currentValue ?? 1) <= 0) continue; if (q.out) bring(q, w, true); else { equip(q.p, w); refill(q.p, w); } title(q.p, `§cWave ${w}`, b ? `§4${b.n > 1 ? b.n + " x " : ""}${b.name}` : boneNight(w) ? "Bones, nothing but bones" : step_ ? `You get ${step_[1]}` : w > 25 && w % 2 && hearts(w) > hearts(w - 2) ? "Two more hearts" : ""); play(q.p, b ? "mob.wither.spawn" : "raid.horn", b ? 0.7 : 1); if (step_) say(q.p, `§aNew: ${step_[1]}.`); }
  if (b) raise(b);
}
function raise(b) {
  if (b.id === HYDRA || b.id === HUMBABA) { try { G.boss = courtBoss.raise(b.id); courtBoss.peace(true); } catch (e) { warnOnce("waves-boss", e); G.boss = undefined; G.owed += 12; } return; }
  for (let i = 0; i < b.n; i++) { const e = born([b.id, b.id === MARROW ? "kind_0" : 0], b.id === MARROW ? 3 : 1); if (e) { e.nameTag = `§4${b.name}`; if (b.id === MARROW) for (const k of ["kind_1", "kind_2", "pair"]) born([MARROW, k]); } }
}
/** A place on the court that is not in anybody's face: 11 to 24 blocks from the nearest. */
export function spot(players, rnd = Math.random) { let good; for (let i = 0; i < 24; i++) { const at = { x: COURT.x0 + 2 + rnd() * (COURT.x1 - COURT.x0 - 3), y: FLOOR + 1, z: COURT.z0 + 2 + rnd() * (COURT.z1 - COURT.z0 - 3) }, d = Math.min(...players.map((p) => Math.hypot(p.location.x - at.x, p.location.z - at.z))); if (d >= 11 && d <= 22) return at; if (!good || Math.abs(d - 16) < good[0]) good = [Math.abs(d - 16), at]; } return good[1]; }
function born([id, as], more = 1) {
  const P = standing().map((q) => q.p); if (!P.length) return undefined;
  try {
    const at = spot(P), e = island().spawnEntity(id, id === "minecraft:wither" ? { ...at, y: at.y + 2 } : at, as ? { spawnEvent: `qol:${as}` } : undefined); e.addTag(TAG); e.addTag(EVENT); G.alive.set(e.id, { e, at: system.currentTick });
    const x = tough(G.wave) * more, pack = id.startsWith("qol:"); try { island().spawnParticle("minecraft:large_explosion", { ...at, y: at.y + 1 }); } catch { /* */ }
    system.run(() => { if (!ok(e)) return; try { if (pack && !ours(e) && id !== KING) { if (e.getProperty("qol:stage") !== undefined) e.triggerEvent("qol:adult"); e.triggerEvent("qol:arena_solo"); } if (as) e.triggerEvent(as === "kind_3" ? "qol:crawl" : "qol:chase"); } catch (err) { warnOnce("waves-wake-" + id, err); }
      try { const h = hp(e), max = h.effectiveMax, amp = Math.min(255, Math.ceil((max * (x - 1)) / 4)) - 1; if (amp >= 0) { e.addEffect("health_boost", 1000000, { amplifier: amp, showParticles: false }); system.run(() => { try { h.resetToMaxValue(); } catch { /* */ } }); } const s = Math.floor((G?.wave ?? 0) / 7) - 1; if (s >= 0 && !ours(e)) e.addEffect("strength", 1000000, { amplifier: Math.min(4, s), showParticles: false }); if ((G?.wave ?? 0) >= 6 && id === "minecraft:husk") e.addEffect("speed", 1000000, { amplifier: G.wave >= 11 ? 1 : 0, showParticles: false }); } catch (err) { warnOnce("waves-strong", err); } });
    return e;
  } catch (err) { warnOnce("waves-born-" + id, err); return undefined; }
}
/** They all know where you are, and nobody leaves the court. */
function herd() {
  const P = standing().map((q) => q.p); if (!P.length) return; try { for (const e of island().getEntities({ families: ["qol_evil_skeleton"], location: { ...MID, y: FLOOR + 1 }, maxDistance: 45 })) if (ours(e) && !G.alive.has(e.id) && inside(e.location, 1) && !(e.getTags?.() ?? []).some((t) => t.startsWith("qolzoo_"))) { e.addTag(TAG); e.addTag(EVENT); G.alive.set(e.id, { e, at: system.currentTick }); } } catch { /* the upper one of a pair is born by himself a moment later */ }
  const now = system.currentTick, few = !G.owed && G.alive.size <= 3;
  for (const [id, r] of [...G.alive]) {
    const e = r.e; if (!ok(e)) { G.alive.delete(id); continue; } const l = e.location, p = P.reduce((a, b) => (Math.hypot(a.location.x - l.x, a.location.z - l.z) <= Math.hypot(b.location.x - l.x, b.location.z - l.z) ? a : b)), d = Math.hypot(p.location.x - l.x, p.location.z - l.z);
    if (!inside(l, 1) || (few && d > 20 && now - G.since > 900)) { try { e.teleport(spot(P)); } catch { /* */ } continue; }
    if (ours(e)) { if (!mindOf(e) && e.getProperty?.("qol:kind") !== 4) notice(e, p); continue; }
    if (e.typeId === KING) { if (["calm", "snub"].includes(kingState(e.id))) kingLab(e, p, "angry", false); continue; }          // he fights by his own script (claws.js), which leaves an animal of the zoo alone until told
    if (now - r.at > 40) { let t; try { t = e.target; } catch { /* */ } if (!t && !r.goad) { r.goad = now; courtBoss.goad(e, p); } else if (t || now - (r.goad ?? 0) > 100) r.goad = 0; }
  }
}
// ---- what lies about
function drop(l, kind = Object.keys(DROPS)[Math.floor(Math.random() * 4)]) { try { const e = island().spawnItem(new ItemStack(DROPS[kind][1], 1), { x: l.x, y: l.y + 0.5, z: l.z }); e.nameTag = DROPS[kind][0]; G.drops.push({ kind, e, l: { ...l }, until: system.currentTick + LIES }); } catch (e) { warnOnce("waves-drop", e); } }
export function take(kind) {
  const P = standing().map((q) => q.p); for (const q of G.players.values()) if (ok(q.p)) { title(q.p, DROPS[kind][0], ""); play(q.p, "random.levelup", 1.4); }
  if (kind === "ammo") for (const p of P) refill(p, G.wave, true); if (kind === "mend") for (const p of P) { heal(p); equip(p, LADDER.filter(([n]) => n <= G.wave).at(-1)[0], false); const k = kitAt(G.wave); for (const [s, what] of Object.entries(k.worn)) try { wornOf(p).setEquipment(s, tied(what)); } catch { /* */ } refill(p, G.wave); }
  if (kind === "insta") G.insta = system.currentTick + INSTA; if (kind === "boom") for (const { e } of [...G.alive.values()]) if (ok(e) && !/^§4/.test(e.nameTag ?? "")) { try { island().spawnParticle("minecraft:huge_explosion_emitter", e.location); } catch { /* */ } try { e.kill(); } catch { /* */ } }
}
function pickup() {
  for (const d of [...G.drops]) {
    const at = ok(d.e) ? d.e.location : d.l, near = standing().find((q) => Math.hypot(q.p.location.x - at.x, q.p.location.z - at.z) < (ok(d.e) ? 1.8 : 3.5)); if (!near && ok(d.e) && system.currentTick < d.until) { try { island().spawnParticle("minecraft:totem_particle", { ...at, y: at.y + 0.6 }); } catch { /* */ } continue; }
    G.drops.splice(G.drops.indexOf(d), 1); if (ok(d.e)) d.e.remove(); else if (near) try { const b = bagOf(near.p); for (let i = 0; i < 36; i++) { const it = b.getItem(i); if (it?.typeId === DROPS[d.kind][1] && it.amount === 1 && it.lockMode !== ItemLockMode.inventory) { b.setItem(i, undefined); break; } } } catch { /* */ } if (near) take(d.kind);
  }
}
// ---- the clock
export function step() {
  const g = G, now = system.currentTick; if (!g) return;
  for (const q of [...g.players.values()]) { if (!ok(q.p)) { g.players.delete([...g.players].find(([, x]) => x === q)?.[0]); continue; } if (q.out) continue; if ((hp(q.p)?.currentValue ?? 1) <= 0) { q.out = true; continue; } const there = q.p.dimension.id === GAMES_DIM && inside(q.p.location, 3); if (there) q.away = 0; else if (q.p.dimension.id !== GAMES_DIM || (q.away = (q.away ?? 0) + 5) > AWAY) { leave(q.p, "§7You left the court. Your things are back."); if (!G) return; } else if (q.away === 5) say(q.p, "§eBack to the court, or you are out in ten seconds."); }
  if (!standing().length) { over(); return; } pickup();
  if (now % 20 === 0) { const left = g.owed + g.alive.size + (g.boss ? 1 : 0), t = g.phase === "rest" ? `§7Wave ${g.wave + 1} in §f${Math.max(0, Math.ceil((g.at - now) / 20))}` : `§cWave ${g.wave} §7· §f${left} §7left`; for (const q of g.players.values()) try { q.p.onScreenDisplay.setActionBar(`${t} §7· ${g.kills} killed${g.insta > now ? " · §eone blow" : ""}${q.out ? " · §7you are back next wave" : ""}`); } catch { /* */ } herd(); }
  if (g.phase === "rest") { if (now >= g.at) begin(); return; }
  if (g.boss && !courtBoss.alive(g.boss)) { const won = !courtBoss.won(g.boss); courtBoss.drop(); courtBoss.peace(true); g.boss = undefined; if (won) { g.kills++; everyone("§6The boss is down."); drop(IN, "ammo"); } } else if (g.boss) courtBoss.stir(g.boss);
  if (g.owed > 0 && now >= g.next && g.alive.size < atOnce(g.wave, g.players.size)) { g.owed--; g.next = now + Math.max(8, 30 - g.wave); born(draw(g.wave)); }
  if (!g.owed && !g.alive.size && !g.boss) { g.phase = "rest"; g.at = now + REST; if (g.wave > best()) world.setDynamicProperty(BEST, g.wave); for (const q of standing()) { heal(q.p); play(q.p, "random.orb", 0.8); } everyone(`§aWave ${g.wave} is over.§7 ${LADDER.some(([n]) => n === g.wave + 1) ? "Something better is coming." : bossOf(g.wave + 1) ? "Breathe. The next one is big." : "Breathe."}`); try { for (const e of island().getEntities({ type: "minecraft:item" })) if (inside(e.location, 2) && !g.drops.some((d) => d.e?.id === e.id)) e.remove(); } catch (e) { warnOnce("waves-tidy", e); } }
}
export function onDie(e) {
  const d = e.deadEntity; if (!G || !d) return; let id; try { id = d.id; } catch { return; }
  const q = G.players.get(id); if (q) { q.out = true; everyone(`§c${q.p.name ?? "One"} is down.${standing().length ? " §7Back with the next wave." : ""}`); return; }
  const r = G.alive.get(id); if (!r) return; G.alive.delete(id); G.kills++; const by = e.damageSource?.damagingEntity; if (by?.typeId === "minecraft:player" && G.given < MOST_DROPS && Math.random() < LUCK) { G.given++; try { drop(d.location); } catch { /* */ } } if (/^§4/.test(r.e.nameTag ?? "")) try { drop(d.location, "ammo"); } catch { /* */ }
}
function onHurt(e) { if (!G || G.insta <= system.currentTick || e.damageSource?.damagingEntity?.typeId !== "minecraft:player") return; const r = G.alive.get(e.hurtEntity?.id); if (r && !/^§4/.test(r.e.nameTag ?? "")) system.run(() => { try { if (ok(r.e)) r.e.kill(); } catch { /* */ } }); }
/** He opens his eyes: in the game he waits at the post, out of it he gets his things. */
export function onSpawn(e) {
  const p = e.player; if (!p.getDynamicProperty(MARK)) return; const q = G?.players.get(p.id);
  if (q) { q.p = p; if (q.out) system.runTimeout(() => { try { p.teleport(STAND, { dimension: island() }); } catch (err) { warnOnce("waves-wait", err); } }, 2); return; }
  const again = (n) => system.runTimeout(() => { if (!ok(p) || G?.players.has(p.id)) return; if (!giveBack(p) && n < 5) again(n + 1); }, 40); again(0);
}
export const menu = { on: () => !!G, label: () => (G ? `Waves: wave ${G.wave}, ${G.players.size} in` : `Endless waves${best() ? ` (record: ${best()})` : ""}`), use(p) { if (!G) start(p); else if (G.players.has(p.id)) leave(p, "§7You gave up. Your things are back."); else join(p); }, lost: (p) => { if (p.getDynamicProperty?.(MARK) && !G?.players.has(p.id)) giveBack(p); }, stop: over };
export function wavesReset() { G = null; }
export function initWaves() {
  Object.assign(endless, menu); system.runTimeout(() => { if (!G) { keep(false); sweep(false); } }, 80);
  world.afterEvents.entityDie.subscribe((e) => { try { onDie(e); } catch (err) { warnOnce("waves-die", err); } }); world.afterEvents.entityHurt.subscribe((e) => { try { onHurt(e); } catch (err) { warnOnce("waves-hurt", err); } });
  world.afterEvents.playerSpawn.subscribe((e) => { try { onSpawn(e); } catch (err) { warnOnce("waves-spawn", err); } }); world.afterEvents.playerLeave.subscribe((e) => { if (G?.players.delete(e.playerId) && !G.players.size) over(); });
}
