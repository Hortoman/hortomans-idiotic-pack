// The zoo's fighting arena (T32, his order of 2026-12-29): a court in the race track's infield. An arena post picks two teams of up to two animals;
// they are spawned and fight each other whatever their temper, never a player. The fight is run by script: movement, hits and health are ours, so
// shy, tame and water animals fight too, and nothing from outside (players, air, their own AI) can hurt or move them. Only mock-tested.
import { world, system } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { ZOO } from "./zoo_data.js";
import { FLOOR, COURT } from "./zoo_land.js";
import { strike } from "./mounts.js";
import { warnOnce } from "./util.js";

export const POST = "qol:arena_post", TAG = "qolzoo_fight";
const ZOO_ID = "qol:zoo", PICK = "qol:arena_pick", COUNT = 60, HIT = 20, LONGEST = 3600;
const TEAMS = ["§cRed", "§9Blue"], NEVER = ["qol:ant_queen", "qol:ant_larva"];          // the queen would lay eggs on the court
const SHOOTERS = ["qol:alien_gun", "qol:astronaut_parched", "qol:spitter"];             // hit from a distance
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const zoo = () => { try { return world.getDimension(ZOO_ID); } catch { return undefined; } };
const watchers = () => world.getAllPlayers().filter((p) => p.dimension.id === ZOO_ID && Math.hypot(p.location.x - (COURT.x0 + COURT.x1) / 2, p.location.z - (COURT.z0 + COURT.z1) / 2) < 40);

export const fighters = (data = ZOO) => data.mobs.filter((m) => m.hp > 0 && !m.id.startsWith("qol:look_") && !NEVER.includes(m.id)).sort((a, b) => a.name.localeCompare(b.name));
export const damageOf = (m) => m.bite || Math.max(1, Math.round(m.hp / 10));            // one that never bites still kicks
const reach = (a, b) => (SHOOTERS.includes(a.mob.id) ? 9 : 1.4 + (a.mob.large ? 1.2 : 0) + (b.mob.large ? 1.2 : 0));
const speed = (m) => Math.min(8, Math.max(2, m.speed * 30)) / 20;                      // blocks a tick
const spot = (team, i, many) => ({ x: team ? COURT.x1 - 3.5 : COURT.x0 + 4.5, y: FLOOR + 1, z: (COURT.z0 + COURT.z1 + 1) / 2 + (many > 1 ? (i ? 3.5 : -3.5) : 0) });

let bout = null, loop = null;
export const boutState = () => bout;
/** Four places: two red, then two blue. */
export const picked = () => {
  let ids = []; try { ids = JSON.parse(world.getDynamicProperty(PICK) ?? "[]"); } catch {}
  return [0, 1, 2, 3].map((i) => (fighters().some((m) => m.id === ids[i]) ? ids[i] : null));
};
export function choose(ids) { clearBout(); world.setDynamicProperty(PICK, JSON.stringify(ids.slice(0, 4))); }

export function clearBout() {
  bout = null;
  if (loop !== null) { system.clearRun(loop); loop = null; }
  try { for (const m of zoo()?.getEntities({ tags: [TAG] }) ?? []) m.remove(); } catch (e) { warnOnce("arena-clear", e); }
}

export function startBout(player) {
  const dim = zoo(), ids = picked();
  if (!dim || player.dimension.id !== ZOO_ID) { say(player, "§7Fights are held on the zoo's court."); return false; }
  const sides = [ids.slice(0, 2).filter(Boolean), ids.slice(2).filter(Boolean)];
  if (!sides[0].length || !sides[1].length) { say(player, "§7Both sides need at least one fighter."); return false; }
  clearBout();
  const list = [], refused = [];
  sides.forEach((side, team) => side.forEach((id, i) => {
    const mob = fighters().find((m) => m.id === id);
    try {
      const at = spot(team, i, side.length), e = dim.spawnEntity(id, at);
      e.addTag(TAG); e.nameTag = `${TEAMS[team]}§r ${mob.name}`;
      for (const [fx, amp] of [["resistance", 255], ["weakness", 255], ["water_breathing", 0]]) try { e.addEffect(fx, 1000000, { amplifier: amp, showParticles: false }); } catch {}   // only the script hurts
      system.run(() => { try { if (e.getProperty("qol:stage") !== undefined) e.triggerEvent("qol:adult"); } catch {} });
      list.push({ e, mob, team, hp: mob.hp, x: at.x, z: at.z, next: 0 });
    } catch (err) { refused.push(mob.name); warnOnce("arena-spawn-" + id, err); }
  }));
  if (refused.length) say(player, `§cCould not spawn: ${refused.join(", ")}. (On Peaceful, hostile animals are removed.)`);
  if (!list.some((f) => f.team === 0) || !list.some((f) => f.team === 1)) { clearBout(); return false; }
  bout = { list, t0: system.currentTick + COUNT, winner: null };
  loop = system.runInterval(() => { try { step(); } catch (e) { warnOnce("arena-step", e); } }, 1);
  return true;
}

const alive = (f) => f.hp > 0 && f.e.isValid;
const put = (f, look) => { try { f.e.teleport({ x: f.x, y: FLOOR + 1, z: f.z }, look ? { facingLocation: { x: look.x, y: FLOOR + 1, z: look.z } } : undefined); } catch {} };
function fall(f, watching) {
  try { f.e.removeEffect("resistance"); f.e.kill(); } catch (e) { warnOnce("arena-fall", e); }
  for (const p of watching) say(p, `§7${f.mob.name} (${TEAMS[f.team]}§7) is down.`);
}
function step() {
  if (!bout) return;
  const dim = zoo();
  if (!dim || !world.getAllPlayers().some((p) => p.dimension.id === ZOO_ID)) { clearBout(); return; }
  const watching = watchers(), t = system.currentTick - bout.t0;
  if (t <= 0) {
    for (const f of bout.list) put(f, { x: (COURT.x0 + COURT.x1) / 2, z: f.z });
    if (t % 20 === 0) for (const p of watching) bar(p, t === 0 ? "§a§lFIGHT!" : `§e§l${-t / 20}`);
    return;
  }
  const up = bout.list.filter(alive);
  if (bout.winner !== null) { if (t % 5 === 0) for (const f of up) put(f); return; }     // the winners wait
  if (t % 20 === 0) try { for (const a of dim.getEntities({ type: "minecraft:arrow", location: { x: (COURT.x0 + COURT.x1) / 2, y: FLOOR + 1, z: (COURT.z0 + COURT.z1) / 2 }, maxDistance: 20 })) a.remove(); } catch {}
  for (const f of up) {
    if (!alive(f)) continue;
    let foe, d = Infinity;
    for (const o of up) if (o.team !== f.team && alive(o)) { const n = Math.hypot(o.x - f.x, o.z - f.z); if (n < d) { d = n; foe = o; } }
    if (!foe) break;
    if (d > reach(f, foe)) {
      const s = Math.min(speed(f.mob), d - reach(f, foe) + 0.05) / d;
      f.x = Math.min(COURT.x1, Math.max(COURT.x0 + 1, f.x + (foe.x - f.x) * s));
      f.z = Math.min(COURT.z1, Math.max(COURT.z0 + 1, f.z + (foe.z - f.z) * s));
    } else if (t >= f.next) {
      f.next = t + HIT;
      foe.hp -= damageOf(f.mob) * (0.8 + Math.random() * 0.4);                           // no two rematches alike
      strike(f.e);
      try { dim.spawnParticle(SHOOTERS.includes(f.mob.id) ? "minecraft:basic_flame_particle" : "minecraft:critical_hit_emitter", { x: foe.x, y: FLOOR + 2, z: foe.z }); } catch {}
      if (foe.hp <= 0) fall(foe, watching);
    }
    put(f, foe);
  }
  const left = [0, 1].map((team) => bout.list.some((f) => f.team === team && alive(f)));
  if (!left[0] || !left[1] || t >= LONGEST) {
    bout.winner = left[0] && !left[1] ? 0 : left[1] && !left[0] ? 1 : -1;
    for (const p of watching) say(p, bout.winner < 0 ? "§eA draw." : `§l${TEAMS[bout.winner]} §r§lwins!`);
  }
  if (t % 5 === 0 || bout.winner !== null) {
    const side = (team) => bout.list.filter((f) => f.team === team).map((f) => `${f.mob.name} ${Math.max(0, Math.ceil(f.hp))}`).join(", ");
    for (const p of watching) bar(p, `§c${side(0)} §f| §9${side(1)}`);
  }
}

export function chooseForm(player) {
  const list = fighters(), names = ["- nobody -", ...list.map((m) => `${m.name} (${m.hp} hp, ${damageOf(m)})`)], now = picked();
  const f = new ModalFormData().title("Choose fighters");
  for (let i = 0; i < 4; i++) f.dropdown(`${i < 2 ? "Red" : "Blue"} ${(i % 2) + 1}`, names, { defaultValueIndex: list.findIndex((m) => m.id === now[i]) + 1 });
  return f.show(player).then((r) => {
    if (r.canceled) return;
    choose(r.formValues.filter((v) => typeof v === "number").map((v) => list[v - 1]?.id ?? null));
    openPost(player);
  }).catch((e) => warnOnce("arena-choose", e));
}
export function openPost(player) {
  const ids = picked(), name = (id) => fighters().find((m) => m.id === id)?.name;
  const side = (a) => a.filter(Boolean).map(name).join(" and ") || "nobody";
  const f = new ActionFormData().title("Arena post").body(`Red: ${side(ids.slice(0, 2))}\nBlue: ${side(ids.slice(2))}`)
    .button(bout ? "Rematch" : "Start fight").button("Choose fighters").button("Clear the court");
  return f.show(player).then((r) => {
    if (r.canceled) return;
    if (r.selection === 0) { if (!ids.slice(0, 2).some(Boolean) || !ids.slice(2).some(Boolean)) chooseForm(player); else startBout(player); }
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
