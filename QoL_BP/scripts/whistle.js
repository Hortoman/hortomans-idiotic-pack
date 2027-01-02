// T26 MOUNT WHISTLE (his rules, 2026-12-28): blow = the last ridden mount comes; crouch + blow = pick from your mounts. Only name-tagged mounts, each belonging to one player.
// A far mount is not loaded and a script cannot fetch it: its last place is kept loaded for a moment with a ticking area. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { askForm } from "./forms.js";
import { warnOnce } from "./util.js";
import { MOUNTS } from "./mounts.js";
import { timed } from "./ruler.js";
import { setHerd } from "./map_signs.js";
import { readJson } from "./waypoints.js";

export const WHISTLES = new Set(["qol:copper_whistle", "qol:gold_whistle"]);   // both call everything until the animal tiers exist
const LIST = "qol:mounts", LAST = "qol:mount_last", OWNER = "qol:owner", AREA = "qolwhistle", MAX = 40;
const WATER = new Set(["qol:mosasaur", "qol:elasmosaur", "qol:jaekelopterus", "qol:anomalocaris"]);
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const valid = (e) => { try { return !!e && e.isValid; } catch { return false; } };
const tamed = (e) => { try { return !!e.getComponent("minecraft:is_tamed"); } catch { return false; } };
// the health bar borrows the name tag
const nameOf = (e) => { try { return (e.hasTag("qol_bar") ? e.getDynamicProperty("qol:orig") : e.nameTag) || ""; } catch { return ""; } };
const read = (p) => { try { return JSON.parse(p.getDynamicProperty(LIST) ?? "[]"); } catch { return []; } };
const write = (p, l) => { try { p.setDynamicProperty(LIST, JSON.stringify(l.slice(-MAX))); } catch (e) { warnOnce("whistle-save", e); } };
setHerd((p) => readJson(p, LIST, []).map((r) => ({ id: r.id, type: r.t, dim: r.d, x: r.x, y: r.y, z: r.z })));   // where they were last seen: signs on the map
const placeOf = (e) => ({ d: e.dimension.id, x: Math.floor(e.location.x), y: Math.floor(e.location.y), z: Math.floor(e.location.z) });

/** Writes a mount down for this player, when it is tamed, named and his. Riding an unclaimed one claims it. */
export function note(p, m, ridden = false) {
  if (!MOUNTS[m?.typeId] || !tamed(m)) return false;
  let owner = m.getDynamicProperty(OWNER);
  if (!owner && ridden) { m.setDynamicProperty(OWNER, p.id); owner = p.id; }
  if (owner !== p.id) return false;
  const name = nameOf(m), list = read(p), i = list.findIndex((r) => r.id === m.id);
  if (!name) { if (i >= 0) { list.splice(i, 1); write(p, list); } return false; }
  const rec = { id: m.id, t: m.typeId, n: name, ...placeOf(m) };
  if (i < 0) list.push(rec); else if (JSON.stringify(list[i]) === JSON.stringify(rec)) { /* unchanged */ } else list[i] = rec;
  write(p, list);
  if (ridden) p.setDynamicProperty(LAST, m.id);
  return true;
}
export function scanStep() {
  for (const p of world.getAllPlayers()) {
    let on; try { on = p.getComponent("minecraft:riding")?.entityRidingOn; } catch {}
    if (on) note(p, on, true);
    for (const r of read(p)) { const e = world.getEntity(r.id); if (valid(e)) note(p, e); }   // where it is now
    let near = []; try { near = p.dimension.getEntities({ location: p.location, maxDistance: 16, families: ["qol_mount"] }); } catch {}
    for (const e of near) note(p, e);
  }
}
/** A free place beside the player: land mounts on ground with headroom, water mounts in water. */
export function spotFor(p, type) {
  const c = p.location, dim = p.dimension, wet = WATER.has(type);
  const at = (x, y, z) => { try { return dim.getBlock({ x, y, z }); } catch { return undefined; } };
  for (let r = 2; r <= (wet ? 12 : 6); r++) for (let a = 0; a < 16; a++) {
    const x = Math.floor(c.x + Math.cos(a / 16 * Math.PI * 2) * r), z = Math.floor(c.z + Math.sin(a / 16 * Math.PI * 2) * r);
    for (const dy of [0, 1, -1, -2, -3]) {
      const y = Math.floor(c.y) + dy, here = at(x, y, z), up = at(x, y + 1, z), under = at(x, y - 1, z);
      if (!here || !up || !under) continue;
      if (wet ? here.typeId === "minecraft:water" : here.isAir && up.isAir && !under.isAir && !under.isLiquid) return { x: x + 0.5, y, z: z + 0.5 };
    }
  }
  return undefined;
}
function bring(p, e) {
  const spot = spotFor(p, e.typeId);
  if (!spot) { say(p, WATER.has(e.typeId) ? "§7It needs water near you." : "§7No room for it here."); return false; }
  try { e.teleport(spot, { dimension: p.dimension }); } catch (err) { warnOnce("whistle-bring", err); return false; }
  p.setDynamicProperty(LAST, e.id); note(p, e);
  say(p, `§a${nameOf(e)} comes to you.`);
  return true;
}
const calling = new Set();
export function call(p, id) {
  const rec = read(p).find((r) => r.id === id);
  if (!rec) { say(p, "§7No mount to call. Name-tag a tamed mount and ride it once."); return; }
  if (rec.d !== p.dimension.id) { say(p, `§7${rec.n} is in another dimension and cannot hear you.`); return; }
  const e = world.getEntity(id);
  if (valid(e)) { bring(p, e); return; }
  if (calling.size) return;
  calling.add(p.id);
  const dim = p.dimension, run = (c) => { try { dim.runCommand(c); } catch (err) { warnOnce("whistle-area", err); } };
  run(`tickingarea add circle ${rec.x} ${rec.y} ${rec.z} 1 ${AREA}`);
  say(p, `§7You whistle far for ${rec.n}...`);
  let tries = 0;
  const done = () => { run(`tickingarea remove ${AREA}`); calling.delete(p.id); };
  const wait = () => {
    const found = world.getEntity(id);
    if (valid(found)) { try { bring(p, found); } finally { done(); } return; }
    if (++tries >= 20) { done(); say(p, `§7${rec.n} does not answer.`); return; }
    system.runTimeout(wait, 10);
  };
  system.runTimeout(wait, 10);
}
export function blow(p) {
  try { p.dimension.playSound("note.flute", p.location, { pitch: 1.6 }); } catch {}
  const list = read(p);
  if (!p.isSneaking) { call(p, p.getDynamicProperty(LAST) ?? list.at(-1)?.id); return; }
  if (!list.length) { call(p, undefined); return; }
  const form = new ActionFormData().title("Your mounts");
  for (const r of list) form.button(`${r.n}\n§8${MOUNTS[r.t]?.name ?? r.t}`);
  askForm(p, form, "whistle").then((res) => { if (!res.canceled) call(p, list[res.selection].id); }).catch((e) => warnOnce("whistle-form", e));
}
export function initWhistle() {
  const last = new Map();
  world.afterEvents.itemUse.subscribe((e) => {
    try {
      if (!WHISTLES.has(e.itemStack?.typeId)) return;
      const p = e.source; if (system.currentTick - (last.get(p.id) ?? -100) < 20) return;
      last.set(p.id, system.currentTick); blow(p);
    } catch (err) { warnOnce("whistle-use", err); }
  });
  world.afterEvents.entityDie.subscribe((e) => {
    try {
      const d = e.deadEntity, id = MOUNTS[d?.typeId] && d.getDynamicProperty(OWNER); if (!id) return;
      for (const p of world.getAllPlayers()) if (p.id === id) write(p, read(p).filter((r) => r.id !== d.id));
    } catch (err) { warnOnce("whistle-die", err); }
  });
  system.runInterval(timed("whistle", () => { try { scanStep(); } catch (e) { warnOnce("whistle-scan", e); } }), 40);
}
