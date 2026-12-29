// The zoo's fighting arena (T32, T34): a court in the race track's infield. An arena post picks up to four fighters; they are spawned and fight with
// the game's own AI and their own health (groups from make_arena.py): red goes for blue, blue for red. One picked alone goes for the player
// who steps into the other half. The script only starts the fight, keeps them on the court and says who won. Only mock-tested.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { ZOO } from "./zoo_data.js";
import { FLOOR, COURT } from "./zoo_land.js";
import { pickMenu } from "./zoo_pick.js";
import { warnOnce } from "./util.js";

export const POST = "qol:arena_post", TAG = "qolzoo_fight";
const ZOO_ID = "qol:zoo", PICK = "qol:arena_pick", COUNT = 60, LONGEST = 3600;
const TEAMS = ["§cRed", "§9Blue"], NEVER = ["qol:ant_queen", "qol:ant_larva"];          // the queen would lay eggs on the court
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const zoo = () => { try { return world.getDimension(ZOO_ID); } catch { return undefined; } };
const watchers = () => world.getAllPlayers().filter((p) => p.dimension.id === ZOO_ID && Math.hypot(p.location.x - (COURT.x0 + COURT.x1) / 2, p.location.z - (COURT.z0 + COURT.z1) / 2) < 40);

export const fighters = (data = ZOO) => data.mobs.filter((m) => m.hp > 0 && !m.id.startsWith("qol:look_") && !NEVER.includes(m.id)).sort((a, b) => a.name.localeCompare(b.name));
export const damageOf = (m) => m.bite || Math.max(1, Math.round(m.hp / 10));            // one that never bites still kicks
const spot = (team, i, many) => ({ x: team ? COURT.x1 - 3.5 : COURT.x0 + 4.5, y: FLOOR + 1, z: (COURT.z0 + COURT.z1 + 1) / 2 + (many > 1 ? (i ? 3.5 : -3.5) : 0) });

let bout = null, loop = null;
export const boutState = () => bout;
/** Up to four picks in order: 1 and 3 are red, 2 and 4 blue. */
export const picked = () => {
  let ids = []; try { ids = JSON.parse(world.getDynamicProperty(PICK) ?? "[]"); } catch {}
  return ids.filter((id) => fighters().some((m) => m.id === id)).slice(0, 4);
};
export function choose(ids) { clearBout(); world.setDynamicProperty(PICK, JSON.stringify(ids.filter(Boolean).slice(0, 4))); }
const sidesOf = (ids) => [0, 1].map((team) => ids.filter((_, i) => i % 2 === team));

export function clearBout() {
  bout = null;
  if (loop !== null) { system.clearRun(loop); loop = null; }
  try { for (const m of zoo()?.getEntities({ tags: [TAG] }) ?? []) m.remove(); } catch (e) { warnOnce("arena-clear", e); }
}

export function startBout(player) {
  const dim = zoo(), ids = picked();
  if (!dim || player.dimension.id !== ZOO_ID) { say(player, "§7Fights are held on the zoo's court."); return false; }
  const sides = sidesOf(ids), solo = ids.length === 1;   // one picked: it waits for a player
  if (!ids.length) { say(player, "§7Choose the fighters first."); return false; }
  clearBout();
  const list = [], refused = [];
  sides.forEach((side, team) => side.forEach((id, i) => {
    const mob = fighters().find((m) => m.id === id);
    try {
      const at = spot(team, i, side.length), e = dim.spawnEntity(id, at);
      e.addTag(TAG); e.nameTag = `${TEAMS[team]}§r ${mob.name}`;
      try { e.addEffect("water_breathing", 1000000, { showParticles: false }); } catch {}
      system.run(() => { try { if (e.getProperty("qol:stage") !== undefined) e.triggerEvent("qol:adult"); e.triggerEvent("qol:arena_wait"); } catch (err) { warnOnce("arena-wait", err); } });
      list.push({ e, mob, team, at });
    } catch (err) { refused.push(mob.name); warnOnce("arena-spawn-" + id, err); }
  }));
  if (refused.length) say(player, `§cCould not spawn: ${refused.join(", ")}. (On Peaceful, hostile animals are removed.)`);
  if (!list.some((f) => f.team === 0) || (!solo && !list.some((f) => f.team === 1))) { clearBout(); return false; }
  bout = { list, t0: system.currentTick + COUNT, winner: null, solo, foe: null, started: false };
  if (solo) say(player, `§e${list[0].mob.name} waits. Step into the other half to fight it.`);
  loop = system.runInterval(() => { try { step(); } catch (e) { warnOnce("arena-step", e); } }, 1);
  return true;
}

const hpOf = (e) => { try { return e.getComponent("minecraft:health")?.currentValue; } catch { return undefined; } };
const alive = (f) => f.e.isValid && hpOf(f.e) !== 0;
const send = (f, what) => { try { f.e.triggerEvent("qol:arena_" + what); } catch (e) { warnOnce("arena-event", e); } };
/** Whoever wanders off the court is put back where it started. */
function keepIn(f) {
  const { x, y, z } = f.e.location;
  if (x < COURT.x0 || x > COURT.x1 + 1 || z < COURT.z0 || z > COURT.z1 + 1 || y > FLOOR + 6 || y < FLOOR) try { f.e.teleport(f.at); } catch {}
}
const MID = (COURT.x0 + COURT.x1 + 1) / 2;
const onCourt = (p, m = 0) => p.dimension.id === ZOO_ID && p.location.x >= COURT.x0 - m && p.location.x <= COURT.x1 + 1 + m && p.location.z >= COURT.z0 - m && p.location.z <= COURT.z1 + 1 + m && p.location.y < FLOOR + 6;
const end = (watching, winner, text) => { bout.winner = winner; for (const f of bout.list.filter(alive)) send(f, "wait"); for (const p of watching) say(p, text); };

function soloStep(watching) {
  const f = bout.list[0];
  if (!alive(f)) { end(watching, 1, "§a§lYou win!"); return; }
  if (!bout.foe) {
    const p = world.getAllPlayers().find((q) => onCourt(q) && q.location.x >= MID && hpOf(q) !== 0);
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
  if (!zoo() || !world.getAllPlayers().some((p) => p.dimension.id === ZOO_ID)) { clearBout(); return; }
  if (bout.winner !== null) return;     // the winners wait
  const watching = watchers(), t = system.currentTick - bout.t0;
  if (t <= 0) {
    if (t % 20 === 0) for (const p of watching) bar(p, t === 0 ? "§a§lFIGHT!" : `§e§l${-t / 20}`);
    if (t < 0) return;
  }
  if (!bout.started) { bout.started = true; if (!bout.solo) for (const f of bout.list) send(f, f.team ? "blue" : "red"); }
  if (t % 5 !== 0) return;
  for (const f of bout.list) if (alive(f)) keepIn(f);
  if (bout.solo) { soloStep(watching); return; }
  const left = [0, 1].map((team) => bout.list.some((f) => f.team === team && alive(f)));
  if (!left[0] || !left[1] || t >= LONGEST) {
    const w = left[0] && !left[1] ? 0 : left[1] && !left[0] ? 1 : -1;
    end(watching, w, w < 0 ? "§eA draw." : `§l${TEAMS[w]} §r§lwins!`);
  }
}

export function chooseForm(player) {
  return pickMenu(player, "Choose fighters", fighters(), picked(), choose, (i) => (i % 2 ? " (blue)" : " (red)"))
    .then(() => openPost(player)).catch((e) => warnOnce("arena-choose", e));
}
export function openPost(player) {
  const ids = picked(), name = (id) => fighters().find((m) => m.id === id)?.name;
  const [red, blue] = sidesOf(ids).map((s) => s.map(name).join(" and "));
  const f = new ActionFormData().title("Arena post")
    .body(ids.length === 1 ? `${red} against whoever steps into the other half.` : `Red: ${red || "nobody"}\nBlue: ${blue || "nobody"}`)
    .button(bout ? "Rematch" : "Start fight").button("Choose fighters").button("Clear the court");
  return f.show(player).then((r) => {
    if (r.canceled) return;
    if (r.selection === 0) { if (!ids.length) chooseForm(player); else startBout(player); }
    else if (r.selection === 1) chooseForm(player);
    else clearBout();
  }).catch((e) => warnOnce("arena-post", e));
}

export function initArena() {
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
