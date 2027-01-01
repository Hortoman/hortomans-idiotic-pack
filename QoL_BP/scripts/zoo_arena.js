// The zoo's fighting arena (T32, T34): a court in the race track's infield. An arena post picks up to four fighters; they are spawned and fight with
// the game's own AI and their own health (groups from make_arena.py): red goes for blue, blue for red. One picked alone goes for the player
// who steps into the other half. The game's own fighters (GUESTS: iron golem, Wither, Warden ...) have no such groups: the script sets them on
// their enemy with a blow in his name that takes no health (goad). Humbaba begins with his whole summoning, and the others come when he is off
// his post; he strikes whoever is on the other side, or, alone, the players. The script only starts the fight, keeps them on the court and says who won. Only mock-tested.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { ZOO } from "./zoo_data.js";
import { FLOOR } from "./zoo_base.js";
import { COURT, GAMES_DIM } from "./zoo_games.js";
import { pickMenu } from "./zoo_pick.js";
import { askForm } from "./forms.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { ceremony, restore, kit } from "./humbaba.js";
import * as Hydra from "./hydra.js";
import { BODIES_OF_LIMBS } from "./lasers.js";

export const POST = "qol:arena_post", TAG = "qolzoo_fight";
const PICK = "qol:arena_pick", LONGEST = 3600;
const TEAMS = ["§cRed", "§9Blue"], NEVER = ["qol:ant_queen", "qol:ant_larva"];          // the queen would lay eggs on the court
export const HUMBABA = "qol:humbaba", HYDRA = "qol:hydra";
/** From the game itself. egg: the picture; up: how far above the court it appears. The Ender Dragon is not among them: outside the End she only flies away. */
export const GUESTS = [["iron_golem", "Iron Golem", 100], ["wither", "Wither", 600, 1], ["warden", "Warden", 500], ["elder_guardian", "Elder Guardian", 80], ["ravager", "Ravager", 100]].map(([k, name, hp, up = 0]) => ({ id: "minecraft:" + k, name, hp, up, guest: true, icon: `textures/items/spawn_eggs/spawn_egg_${k}` }));
const EXTRA = [{ id: HUMBABA, name: "Humbaba", hp: 2440, boss: true, icon: "textures/items/qol_humbaba_eye" }, { id: HYDRA, name: "Pale Hydra", hp: 1600, boss: true, icon: "textures/ui/tome/hydra" }, ...GUESTS], GRIEF = "qol:arena_grief";
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const island = () => { try { return world.getDimension(GAMES_DIM); } catch { return undefined; } };
const watchers = () => world.getAllPlayers().filter((p) => p.dimension.id === GAMES_DIM && Math.hypot(p.location.x - (COURT.x0 + COURT.x1) / 2, p.location.z - (COURT.z0 + COURT.z1) / 2) < 62);

export const fighters = (data = ZOO) => [...EXTRA, ...data.mobs.filter((m) => m.hp > 0 && !m.id.startsWith("qol:look_") && !m.id.startsWith("qol:humbaba") && !m.id.startsWith("qol:hydra") && !NEVER.includes(m.id)).sort((a, b) => a.name.localeCompare(b.name))];
export const damageOf = (m) => m.bite || Math.max(1, Math.round(m.hp / 10));            // one that never bites still kicks
const MID = (COURT.x0 + COURT.x1 + 1) / 2, APART = 14;          // the animals look for a foe within 40 blocks (make_arena.py), so they begin nearer than the ends of the field
/** Red has the far, eastern half, blue the one with the bell. */
const spot = (team, i, many) => ({ x: MID + (team ? -APART : APART), y: FLOOR + 1, z: (COURT.z0 + COURT.z1 + 1) / 2 + (many > 1 ? (i ? 3.5 : -3.5) : 0) });

let bout = null, loop = null;
/** The endless waves (zoo_waves.js) hang themselves in here, so that the two share the post and the court and never run at once. */
export const endless = { on: () => false, label: () => "Endless waves", use() {}, lost() {}, stop() {} };
const boss = kit.fights;
export const boutState = () => bout;
/** Up to four picks in order: 1 and 3 are red, 2 and 4 blue. */
export const picked = () => {
  let ids = []; try { ids = JSON.parse(world.getDynamicProperty(PICK) ?? "[]"); } catch {}
  const known = fighters(); return ids.filter((id, i) => { const m = known.find((q) => q.id === id); return m && (!m.boss || i === ids.indexOf(id)); }).slice(0, 4);          // there is only one of each boss
};
export function choose(ids) { if (!endless.on()) clearBout(); world.setDynamicProperty(PICK, JSON.stringify(ids.filter(Boolean).slice(0, 4))); }
const sidesOf = (ids) => [0, 1].map((team) => ids.filter((_, i) => i % 2 === team));

/** While the Wither or a ravager is here nothing on the court is broken; what the world's rule was is written down. */
function peace(on) {
  try {
    const was = world.getDynamicProperty(GRIEF);
    if (on && was === undefined) { world.setDynamicProperty(GRIEF, world.gameRules.mobGriefing ? "t" : "f"); world.gameRules.mobGriefing = false; }
    if (!on && was !== undefined) { world.gameRules.mobGriefing = was === "t"; world.setDynamicProperty(GRIEF, undefined); }
  } catch (e) { warnOnce("arena-grief", e); }
}
export function clearBout() {
  bout = null;
  if (loop !== null) { system.clearRun(loop); loop = null; }
  for (const f of [...boss.values()]) if (f.arena) kit.drop(f);
  const dim = island(); if (dim) { Hydra.offCourt(dim); if (!swept) { swept = true; Hydra.sweep(dim, STONES); } restore(dim); peace(false); }
  try { for (const m of island()?.getEntities({ tags: [TAG] }) ?? []) m.remove(); } catch (e) { warnOnce("arena-clear", e); }
}

let swept = false;
const TEAM_TAG = ["qol_arena_red", "qol_arena_blue"];
/** The fighters come onto the court. False when a side stays empty. */
function enter(player, all) {
  const dim = island(), refused = [], solo = bout.solo;
  for (const f of all) {
    const { mob, team, at } = f;
    try {
      const e = f.e = dim.spawnEntity(mob.id, { ...at, y: at.y + (mob.up ?? 0) });
      try { e.setRotation({ x: 0, y: team ? -90 : 90 }); } catch {} e.addTag(TAG); if (!solo) e.addTag(TEAM_TAG[team]); e.nameTag = `${TEAMS[team]}§r ${mob.name}`;
      try { e.addEffect("water_breathing", 1000000, { showParticles: false }); } catch {}
      if (!mob.guest) system.run(() => { try { if (e.getProperty("qol:stage") !== undefined) e.triggerEvent("qol:adult"); e.triggerEvent("qol:arena_" + (solo ? "wait" : team ? "blue" : "red")); } catch (err) { warnOnce("arena-wait", err); } });
      bout.list.push(f);
    } catch (err) { refused.push(`${mob.name} (${String(err?.message ?? err).slice(0, 80)})`); warnOnce("arena-spawn-" + mob.id, err); }
  }
  if (refused.length) for (const p of player ? [player] : watchers()) say(p, `§cCould not spawn: ${refused.join(", ")}`);
  if (!bout.list.some((f) => f.team === 0) || (!solo && !bout.list.some((f) => f.team === 1))) { clearBout(); return false; }
  return true;
}
/** The game's own fighters are made angry: a blow in the enemy's name, and the health it takes is given back. */
function goad(f) {
  const foes = bout.list.filter((q) => q.team !== f.team && alive(q)).flatMap(bodiesOf).filter((e) => e?.isValid), l = f.e.location; if (!foes.length) return;
  try { if (foes.some((e) => e.id === f.e.target?.id)) return; } catch {}
  const foe = foes.sort((a, b) => Math.hypot(a.location.x - l.x, a.location.z - l.z) - Math.hypot(b.location.x - l.x, b.location.z - l.z))[0];
  try { const h = f.e.getComponent("minecraft:health"), was = h.currentValue; if (was <= 2) return; f.e.applyDamage(1, { cause: "entityAttack", damagingEntity: foe }); system.run(() => { try { if (h.currentValue > 0 && h.currentValue < was) h.setCurrentValue(Math.min(was, h.currentValue + 1)); } catch {} }); } catch (e) { warnOnce("arena-goad", e); }
}

const MZ = (COURT.z0 + COURT.z1 + 1) / 2, STONES = { x: MID, y: FLOOR + 1, z: MZ, flat: 0.8 };
/** With all his lightning. On his own half, his post at its far end, his face to the other one (and, red or alone, to the bell). */
function humbaba(dim, side, tags, foes) {
  const f = ceremony(dim, { x: Math.floor(MID) + side * 18, y: FLOOR + 1, z: Math.floor(MZ) }, { r: side > 0 ? 109 : 309, altars: false, base: { x: MID, y: FLOOR + 1, z: MZ }, reach: 34, box: { x: 35, z: 14.5 }, tags, foes }); f.arena = true; return f;
}
/** It lies limp on its own half. Alone it waits for somebody to come near, with seven dripstones to be baited into; against others it is woken by `step`. */
const hydra = (dim, side, tags, foes, solo) => Hydra.onCourt(dim, solo ? STONES : { x: MID, y: FLOOR + 1, z: MZ }, { x: MID + side * 17, y: FLOOR + 1, z: MZ }, { yaw: side * 90, tags, foes, box: { x: 29, z: 10 }, stones: solo });
const isHydra = (f) => f.mob.id === HYDRA;
/** The entities to be struck: of Humbaba the body he has now, of the hydra one or, later, two. */
const bodiesOf = (f) => isHydra(f) ? Hydra.bodies(f.boss).map((g) => g.e) : [f.boss ? f.boss.e : f.e];
const readyNow = (f) => isHydra(f) ? Hydra.bodies(f.boss).some((g) => g.stage === "fight") : ["change", "fight"].includes(f.boss.stage) && f.boss.ph === "1";
/** Nothing of the game's own can hurt the hydra: its health is a bar the script moves. So every second each beast that has come up to it bites it for what it deals; the Wither shoots from far. */
const BITE = { iron_golem: 15, wither: 12, warden: 30, elder_guardian: 8, ravager: 12 };
function gnaw() {
  for (const h of bout.list.filter((q) => isHydra(q) && alive(q))) for (const f of bout.list) {
    if (f.team === h.team || f.boss || !alive(f)) continue; const key = f.mob.id.split(":")[1], l = f.e.location, far = key === "wither" ? 26 : 7.5; let w = 0.6; try { w = f.e.getAABB().extent.x; } catch {}
    const e = bodiesOf(h).filter((q) => Math.hypot(q.location.x - l.x, q.location.z - l.z) < far + w).sort((a, b) => Math.hypot(a.location.x - l.x, a.location.z - l.z) - Math.hypot(b.location.x - l.x, b.location.z - l.z))[0]; if (!e) continue;
    for (const b of BODIES_OF_LIMBS) if (b.owns(e)) { b.blow(e, BITE[key] ?? damageOf(f.mob), f.e); break; }
  }
}

export function startBout(player) {
  const dim = island(), ids = picked();
  if (endless.on()) { say(player, "§7The waves have the court. Wait until nobody stands any more."); return false; }
  if (!dim || player.dimension.id !== GAMES_DIM) { say(player, "§7Fights are held on the court of the Games island."); return false; }
  const sides = sidesOf(ids), solo = ids.length === 1;   // one picked: it waits for a player
  if (!ids.length) { say(player, "§7Choose the fighters first."); return false; }
  clearBout();
  const known = fighters(), all = sides.flatMap((side, team) => side.map((id, i) => ({ mob: known.find((m) => m.id === id), team, at: spot(team, i, side.length) }))), big = all.some((f) => f.mob.boss);
  if (all.some((f) => f.mob.guest)) peace(true);
  bout = { list: [], t0: system.currentTick, winner: null, solo, foe: null, long: big || all.some((f) => f.mob.guest) ? LONGEST * 4 : LONGEST };
  if (big) {                                                                       // first the bosses, each on his own half; the others when these are ready
    const mine = bout; for (const f of all.filter((q) => q.mob.boss)) {
      const foes = solo ? undefined : () => mine.list.filter((q) => q.team !== f.team && alive(q)).flatMap(bodiesOf), side = f.team ? -1 : 1, tags = [TAG, TEAM_TAG[f.team]];
      try { f.boss = f.mob.id === HYDRA ? hydra(dim, side, tags, foes, solo) : humbaba(dim, side, tags, foes); } catch (err) { warnOnce("arena-boss", err); say(player, `§c${f.mob.name} could not be raised here.`); clearBout(); return false; }
      bout.list.push(f);
    }
    bout.waits = all.filter((f) => !f.mob.boss);
    if (solo && all[0].mob.id === HYDRA) say(player, "§eThe hydra lies on the red half. Go near and it wakes. The stones are there to bait it into.");
  } else if (!enter(player, all)) return false;
  if (solo && !big) say(player, `§e${bout.list[0].mob.name} waits on the red half. Step onto the blue one, by the bell, to fight it.`);
  loop = system.runInterval(timed("zoo_arena", () => { try { step(); } catch (e) { warnOnce("arena-step", e); } }), 1);
  return true;
}

const hpOf = (e) => { try { return e.getComponent("minecraft:health")?.currentValue; } catch { return undefined; } };
const alive = (f) => f.boss && isHydra(f) ? !f.boss.home.dead && Hydra.bodies(f.boss).length > 0 : f.boss ? [...boss.values()].includes(f.boss) && !["dying", "over"].includes(f.boss.stage) : !!f.e?.isValid && hpOf(f.e) !== 0;
const send = (f, what) => { if (f.boss || f.mob.guest) return; try { f.e.triggerEvent("qol:arena_" + what); } catch (e) { warnOnce("arena-event", e); } };
const onCourt = (p, m = 0) => p.dimension.id === GAMES_DIM && p.location.x >= COURT.x0 - m && p.location.x <= COURT.x1 + 1 + m && p.location.z >= COURT.z0 - m && p.location.z <= COURT.z1 + 1 + m && p.location.y < FLOOR + 6;
const end = (watching, winner, text) => { bout.winner = winner; for (const f of bout.list.filter(alive)) send(f, "wait"); for (const p of watching) say(p, text); };

function soloStep(watching) {
  const f = bout.list[0];
  if (!alive(f)) { if (f.boss?.won || f.boss?.home?.won) end(watching, 0, `§l${f.mob.name} wins!`); else end(watching, 1, "§a§lYou win!"); return; }
  if (f.boss) return;          // he looks for you himself, and leaves when nobody is left
  if (f.mob.guest) return;          // so does the game's own beast
  if (!bout.foe) {
    const p = world.getAllPlayers().find((q) => onCourt(q) && q.location.x < MID && hpOf(q) !== 0);
    if (p) { bout.foe = p; send(f, "solo"); say(p, "§a§lFIGHT!"); }
    return;
  }
  const p = bout.foe;
  if (hpOf(p) === 0) { end([p], 0, `§l${f.mob.name} wins!`); return; }
  if (!onCourt(p, 2)) {   // walked away: it goes back and heals
    bout.foe = null; send(f, "wait");
    try { f.e.teleport(f.at); f.e.getComponent("minecraft:health")?.resetToMaxValue(); } catch {}
    say(p, "§7You left the court.");
  }
}

function step() {
  if (!bout) return;
  if (!island() || !world.getAllPlayers().some((p) => p.dimension.id === GAMES_DIM)) { clearBout(); return; }
  if (bout.winner !== null) return;     // the winners wait
  const t = system.currentTick - bout.t0;
  if (t % 5 !== 0) return;
  const watching = watchers();
  if (bout.waits) {                                                                // until he is off his post
    if (!bout.list.every(alive)) { if (bout.solo) soloStep(watching); else clearBout(); return; }
    const slow = bout.list.filter((f) => !readyNow(f)); if (slow.some((f) => !isHydra(f))) return;          // until Humbaba is off his post
    if (!bout.solo) for (const f of slow) if (f.boss.stage === "sleep") Hydra.wake(f.boss); if (slow.length) return;
    const all = bout.waits; bout.waits = undefined; bout.t0 = system.currentTick; if (all.length && !enter(undefined, all)) return;
  }
  if (t % 20 === 0 && !bout.solo) gnaw();
  if (t % 30 === 0) for (const f of bout.list) if (f.mob.guest && alive(f) && !bout.solo) goad(f);
  if (bout.solo) { soloStep(watching); return; }
  const left = [0, 1].map((team) => bout.list.some((f) => f.team === team && alive(f)));
  if (!left[0] || !left[1] || t >= bout.long) {
    const w = left[0] && !left[1] ? 0 : left[1] && !left[0] ? 1 : -1;
    end(watching, w, w < 0 ? "§eA draw." : `§l${TEAMS[w]} §r§lwins!`);
  }
}

export function chooseForm(player) {
  return pickMenu(player, "Choose fighters", fighters(), picked(), choose, (i) => (i % 2 ? " (blue)" : " (red)"))
    .then(() => openPost(player)).catch((e) => warnOnce("arena-choose", e));
}
export function openPost(player) {
  endless.lost(player);          // his own things, if a game of waves was cut short
  if (!bout && !endless.on()) clearBout();          // the world was closed in the middle of a fight
  const ids = picked(), name = (id) => fighters().find((m) => m.id === id)?.name;
  const [red, blue] = sidesOf(ids).map((s) => s.map(name).join(" and "));
  const f = new ActionFormData().title("Arena post")
    .body(ids.length === 1 ? `${red} against whoever steps into the other half.` : `Red: ${red || "nobody"}\nBlue: ${blue || "nobody"}`)
    .button(bout ? "Rematch" : "Start fight").button("Choose fighters").button("Clear the court").button(endless.on() ? `${endless.label()}\n§rJoin, or give up` : endless.label());
  return askForm(player, f, "arena").then((r) => {
    if (r.canceled) return;
    if (r.selection === 0) { if (!ids.length) chooseForm(player); else startBout(player); }
    else if (r.selection === 1) chooseForm(player);
    else if (r.selection === 3) endless.use(player);
    else if (!endless.on()) clearBout();
  }).catch((e) => warnOnce("arena-post", e));
}

export function initArena() {
  system.runTimeout(() => { if (!bout && !endless.on()) peace(false); }, 60);
  try { world.beforeEvents.explosion.subscribe((e) => { try { if ((bout || endless.on()) && e.dimension.id === GAMES_DIM) e.setImpactedBlocks([]); } catch (x) { warnOnce("arena-boom", x); } }); } catch (x) { warnOnce("arena-noboom", x); }          // a Wither's birth and its skulls break nothing here
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      if (e.block.typeId !== POST) return;
      e.cancel = true;
      if (e.isFirstEvent === false) return;
      const player = e.player;
      system.run(() => openPost(player));
    } catch (err) { warnOnce("arena-use", err); }
  });
}
/** The bosses of the court for the endless waves: raised as for one who picked them alone, so they go for the players. */
export const courtBoss = {
  clear: clearBout, peace, drop: clearBout, won: (f) => !!(f.boss.won || f.boss.home?.won), alive: (f) => alive(f),
  raise(id) { clearBout(); const dim = island(), tags = [TAG, TEAM_TAG[0]], f = { mob: fighters().find((m) => m.id === id), team: 0 }; f.boss = id === HYDRA ? hydra(dim, 1, tags, undefined, true) : humbaba(dim, 1, tags, undefined); return f; },
  stir(f) { if (isHydra(f) && f.boss.stage === "sleep") Hydra.wake(f.boss); },
  /** A beast of the game that has not seen him yet: a blow in his name that takes no health. */
  goad(e, foe) { try { const h = e.getComponent("minecraft:health"), was = h.currentValue; if (was <= 2) return; e.applyDamage(1, { cause: "entityAttack", damagingEntity: foe }); system.run(() => { try { if (h.currentValue > 0 && h.currentValue < was) h.setCurrentValue(Math.min(was, h.currentValue + 1)); } catch {} }); } catch (x) { warnOnce("arena-goad", x); } },
};
