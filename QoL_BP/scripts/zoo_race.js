// The zoo's race track (T31, his order of 2026-12-29). A race post by the start line: choose up to four animals, start, 3 s countdown, each runs one
// lap at its own speed and waits at the line until the race is rerun or new racers are chosen. A player who crosses the line gets a lap time.
// The animals are moved by script along their lane, so no AI, hurdle or water can stop them. Only mock-tested.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { ZOO } from "./zoo_data.js";
import { FLOOR } from "./zoo_base.js";
import { GAMES_DIM, TRACK } from "./zoo_games.js";
import { pickMenu } from "./zoo_pick.js";
import { askForm } from "./forms.js";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";

export const POST = "qol:race_post";
const TAG = "qolzoo_race", AREA = "qolrace", PICK = "qol:race_pick", BEST = "qol:lap_best";
const LANES = 4, COUNT = 60, PACE = 30;                        // ticks of countdown; blocks a second for movement 1.0
const LINE = TRACK.line + 0.5;
const inset = (lane) => 0.9 + lane * 1.35;
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const here = () => world.getAllPlayers().filter((p) => p.dimension.id === GAMES_DIM);

export const runners = (data = ZOO) => data.mobs.filter((m) => m.speed > 0 && !m.id.startsWith("qol:look_")).sort((a, b) => a.name.localeCompare(b.name));
const lapOf = (d) => 2 * (TRACK.x1 + 1 - TRACK.x0 - 2 * d) + 2 * (TRACK.z1 + 1 - TRACK.z0 - 2 * d);
export const LAP = lapOf(TRACK.wide / 2);                      // every lane counts as the middle one, so no lane is shorter
/** Where the lane is after the share u (0..1) of a lap: from the line, east along the north side, then round. */
export function lanePoint(lane, u) {
  const d = inset(lane), xa = TRACK.x0 + d, xb = TRACK.x1 + 1 - d, za = TRACK.z0 + d, zb = TRACK.z1 + 1 - d, w = xb - xa, h = zb - za;
  let s = (LINE - xa + u * lapOf(d)) % lapOf(d);
  if (s < w) return { x: xa + s, z: za };
  if ((s -= w) < h) return { x: xb, z: za + s };
  if ((s -= h) < w) return { x: xb - s, z: zb };
  return { x: xa, z: zb - (s - w) };
}
const height = (m, p) => {
  let y = FLOOR + 1 + (m.fly ? 1.2 : m.water ? 0.5 : 0);
  if (p.z > TRACK.z1 - TRACK.wide) for (const hx of TRACK.hurdles) { const near = 1 - Math.abs(p.x - hx - 0.5) / 2; if (near > 0) y += 1.3 * Math.min(1, near * 1.6); }
  return y;
};

let race = null, loop = null;
const island = () => { try { return world.getDimension(GAMES_DIM); } catch { return undefined; } };
export const raceState = () => race;
export const picked = () => {
  try { return JSON.parse(world.getDynamicProperty(PICK) ?? "[]").filter((id) => runners().some((m) => m.id === id)).slice(0, LANES); } catch { return []; }
};
export function choose(ids) { clearRace(); world.setDynamicProperty(PICK, JSON.stringify(ids.filter(Boolean).slice(0, LANES))); }

export function clearRace() {
  const dim = island();
  race = null;
  if (loop !== null) { system.clearRun(loop); loop = null; }
  if (!dim) return;
  try { for (const m of dim.getEntities({ tags: [TAG] })) m.remove(); } catch (e) { warnOnce("race-clear", e); }
  try { dim.runCommand(`tickingarea remove ${AREA}`); } catch {}
}

function place(r, u) {
  const p = lanePoint(r.lane, u), to = lanePoint(r.lane, u + 0.01);
  const at = { x: p.x, y: height(r.mob, p), z: p.z };
  try { r.e.teleport(at, { facingLocation: { x: to.x, y: at.y, z: to.z } }); } catch {}
  return at;
}

export function startRace(player) {
  const dim = island(), ids = picked();
  if (!dim || player.dimension.id !== GAMES_DIM) { say(player, "§7Races are run on the track of the Games island."); return false; }
  if (!ids.length) { say(player, "§7Choose the racers first."); return false; }
  clearRace();
  try { dim.runCommand(`tickingarea add ${TRACK.x0} ${FLOOR} ${TRACK.z0} ${TRACK.x1} ${FLOOR} ${TRACK.z1} ${AREA}`); } catch (e) { warnOnce("race-area", e); }   // the far end stays loaded
  const list = [], refused = [];
  ids.forEach((id, lane) => {
    const mob = runners().find((m) => m.id === id);
    try {
      const p = lanePoint(lane, 0), e = spawnRacer(dim, mob, lane, { x: p.x, y: height(mob, p), z: p.z });
      list.push({ e, mob, lane, ticks: Math.ceil((LAP / (mob.speed * PACE)) * 20), done: false });
      place(list[list.length - 1], 0);
    } catch (err) { refused.push(`${mob.name} (${String(err?.message ?? err).slice(0, 80)})`); warnOnce("race-spawn-" + id, err); }
  });
  if (refused.length) say(player, `§cCould not spawn: ${refused.join(", ")}`);
  if (!list.length) { clearRace(); return false; }
  race = { racers: list, t0: system.currentTick + COUNT, places: 0 };
  loop = system.runInterval(timed("zoo_race", () => { try { step(); } catch (e) { warnOnce("race-step", e); } }), 1);
  return true;
}

function spawnRacer(dim, mob, lane, at) {
  const e = dim.spawnEntity(mob.id, at);
  e.addTag(TAG); e.nameTag = `${mob.name} (lane ${lane + 1})`;
  for (const [fx, amp] of [["resistance", 255], ["weakness", 255], ["water_breathing", 0]]) try { e.addEffect(fx, 1000000, { amplifier: amp, showParticles: false }); } catch {}   // nobody hurts anybody
  system.run(() => { try { if (e.getProperty("qol:stage") !== undefined) e.triggerEvent("qol:adult"); } catch {} });
  return e;
}

function step() {
  if (!race) return;
  const watching = here();
  if (!watching.length) { clearRace(); return; }
  const t = system.currentTick - race.t0;
  if (t <= 0) {
    for (const r of race.racers) place(r, 0);
    if (t % 20 === 0) for (const p of watching) bar(p, t === 0 ? "§a§lGO!" : `§e§l${-t / 20}`);
    return;
  }
  for (const r of race.racers) {
    if (!r.e.isValid) {   // vanished: put it back where it should be by now
      if (t % 20 !== 0) continue;
      const q = lanePoint(r.lane, Math.min(1, t / r.ticks));
      try { r.e = spawnRacer(island(), r.mob, r.lane, { x: q.x, y: height(r.mob, q), z: q.z }); } catch (err) { warnOnce("race-respawn", err); continue; }
    }
    if (r.done) { if (t % 5 === 0) place(r, 1); continue; }
    const u = Math.min(1, t / r.ticks), at = place(r, u);
    if (r.mob.water && t % 3 === 0) try { r.e.dimension.spawnParticle("minecraft:water_splash_particle", at); } catch {}
    if (u >= 1) {
      r.done = true;
      const n = ++race.places, line = `§b${n === 1 ? "§lWinner: §r§b" : ""}${n}. ${r.mob.name} §7${(r.ticks / 20).toFixed(1)} s`;
      for (const p of watching) say(p, line);
    }
  }
}

// ---- your own lap
const laps = new Map();   // id -> { x, z, from, seen }
export function lapTick(player, tick) {
  if (player.dimension.id !== GAMES_DIM) { laps.delete(player.id); return; }
  const { x, y, z } = player.location, was = laps.get(player.id), now = { x, z, from: was?.from, seen: was?.seen ?? new Set() };
  laps.set(player.id, now);
  if (x < TRACK.x0 - 6 || x > TRACK.x1 + 7 || z < TRACK.z0 - 6 || z > TRACK.z1 + 7) { now.from = undefined; return; }
  if (x > TRACK.x1 - TRACK.wide) now.seen.add("east");
  if (x < TRACK.x0 + TRACK.wide) now.seen.add("west");
  if (z > TRACK.z1 - TRACK.wide) now.seen.add("south");
  const onLine = z >= TRACK.z0 && z < TRACK.z0 + TRACK.wide && y < FLOOR + 8;
  if (was && onLine && (was.x < LINE) !== (x < LINE) && Math.abs(x - was.x) < 8) {
    if (now.from !== undefined && now.seen.size === 3) {
      const s = (tick - now.from) / 20, best = player.getDynamicProperty(BEST);
      const record = !(best <= s);
      if (record) player.setDynamicProperty(BEST, s);
      say(player, `§aLap: ${s.toFixed(2)} s ${record ? "§6§lYour best!" : `§7(best ${best.toFixed(2)} s)`}`);
    }
    now.from = tick; now.seen = new Set();
  }
  if (now.from !== undefined && tick % 4 === 0 && !race) bar(player, `§fLap §e${((tick - now.from) / 20).toFixed(1)} s`);
}

// ---- the post
export function chooseForm(player) {
  return pickMenu(player, "Choose racers", runners(), picked(), choose).then(() => openPost(player)).catch((e) => warnOnce("race-choose", e));
}
export function openPost(player) {
  const ids = picked(), names = ids.map((id) => runners().find((m) => m.id === id).name);
  const f = new ActionFormData().title("Race post")
    .body(`Racers: ${names.join(", ") || "none yet"}\nYour own time: cross the chequered line and go round.`)
    .button(race ? "Run it again" : "Start race").button("Choose racers").button("Clear the track");
  return askForm(player, f, "race").then((r) => {
    if (r.canceled) return;
    if (r.selection === 0) { if (!ids.length) chooseForm(player); else startRace(player); }
    else if (r.selection === 1) chooseForm(player);
    else clearRace();
  }).catch((e) => warnOnce("race-post", e));
}

export function initRace() {
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      if (e.block.typeId !== POST) return;
      e.cancel = true;
      if (e.isFirstEvent === false) return;
      const player = e.player;
      system.run(() => openPost(player));
    } catch (err) { warnOnce("race-use", err); }
  });
  system.runInterval(timed("zoo_race", () => {
    for (const p of world.getAllPlayers()) try { lapTick(p, system.currentTick); } catch (e) { warnOnce("lap", e); }
  }), 1);
}
