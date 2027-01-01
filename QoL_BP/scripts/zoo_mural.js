// The map of the zoo on the front of the north wing, west of its door: seen from the hub. The picture is `qol:zoo_mural`, painted by tools/zoo_mural.py from the plan the game builds.
// Under it stands a map table: a tap on it (or on the wall behind the picture) asks where to, and takes the visitor there (zoo_guide.js says where that is, zooVisit in zoo.js does it). Both are put back when missing, so a rebuild of the zoo costs nothing. Only mock-tested.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { FLOOR } from "./zoo_land.js";
import { ZOO } from "./zoo_data.js";
import { ZOO_ID, plan, isZooBuilding, zooVisit } from "./zoo.js";
import { guide, goalOf, placeName, setGoal, there, usePlan } from "./zoo_guide.js";
import { showForm } from "./forms.js";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";

export const MURAL = "qol:zoo_mural", TABLE = "minecraft:cartography_table";
export const WALL = { x0: -19, x1: -5, y0: FLOOR + 1, y1: FLOOR + 9, z: -23 };                    // the stone front it hangs on
export const HANG = { x: -11.5, y: FLOOR + 2.12, z: WALL.z + 1.03 }, DESK = { x: -12, y: FLOOR + 1, z: WALL.z + 2 };
const TAG = "qolzoo_mural", NEAR = 40;
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const hub = () => { try { return world.getDimension(ZOO_ID); } catch { return undefined; } };

function hang(dim) {
  const wall = dim.getBlock({ x: WALL.x0 + 1, y: WALL.y0, z: WALL.z }), desk = dim.getBlock(DESK);
  if (!wall || !desk || wall.isAir) return;                    // not loaded, or not built yet
  const all = dim.getEntities({ type: MURAL });
  for (const e of all.slice(1)) e.remove();                     // one that came back late with its chunk
  const e = all[0] ?? dim.spawnEntity(MURAL, HANG);
  if (!all.length) { e.addTag(TAG); e.setRotation({ x: 0, y: 0 }); }
  if (desk.isAir) desk.setType(TABLE);
}

function arrive(p) {
  const g = goalOf(p.id);
  if (!g || p.dimension.id !== ZOO_ID || !there(g, p.location)) return;
  setGoal(p.id); say(p, `§aHere you are: §f${g.title}`);
  try { p.playSound("random.orb"); } catch {}
}
export function muralTick() {
  const inZoo = world.getAllPlayers().filter((p) => { try { return p.dimension.id === ZOO_ID; } catch { return false; } });
  for (const p of inZoo) arrive(p);
  if (isZooBuilding() || !inZoo.some((p) => Math.abs(p.location.x) < NEAR && Math.abs(p.location.z) < NEAR && p.location.y > FLOOR - 2)) return;
  const dim = hub(); if (dim) hang(dim);
}

/** Takes them there. Where the zoo is not built yet, the star on the minimap leads there instead. */
export function visit(p, g) {
  let waits = true; system.runTimeout(() => { if (waits) say(p, `§7On the way to §f${g.title}§7...`); }, 10);
  zooVisit(p, g, (why) => {
    waits = false; setGoal(p.id);
    if (!why) { say(p, `§aHere you are: §f${g.title}`); try { p.playSound("random.orb"); } catch {} return; }
    if (why === "building") { setGoal(p.id, g); say(p, `§e${g.title}§f is still being built. §7The star on your minimap leads you there.`); return; }
    say(p, why === "busy" ? "§7Somebody is on the way already. Try again in a moment." : `§cNo firm ground found at ${g.title}. §7You stay where you are.`);
  });
}
function list(p, title, body, rows, back) {
  const f = new ActionFormData().title(title).body(body);
  for (const [label, icon] of rows) if (icon) f.button(label, icon); else f.button(label);
  showForm(p, f, (a) => { if (a.canceled) back?.(); else rows[a.selection]?.[2](); }, (e) => warnOnce("mural-form", e));
}
const iconOf = (ids) => ids.map((id) => [...ZOO.mobs, ...ZOO.figures].find((m) => m.id === id)?.icon).find(Boolean);
/** Where to? First what kind of animal, then which, or a place outside. */
export function openGuide(p, back) {
  const l = p.location, now = goalOf(p.id), again = () => openGuide(p, back);
  list(p, "Map of the Zoo", `§fYou are here: §e${placeName(l.x, l.y, l.z)}${now ? `\n§fOn your way to: §e${now.title}` : ""}\n§7Choose, and you are there.`, [
    ...(now ? [["§f§lStop Leading Me", "textures/ui/menu/reset", () => { setGoal(p.id); say(p, "§7No goal any more."); }]] : []),
    ...guide().filter((part) => part.goals.length).map((part) => [`§f§l${part.title}§r\n§7${part.goals.length === 1 ? part.goals[0].title : `${part.goals.length} ${part.key === "outside" ? "places" : part.key === "safari" ? "lands of the safari" : "animals"}`}`, iconOf([part.face, ...part.goals.flatMap((g) => g.ids)]) ?? "textures/ui/menu/zoo_grounds",
      () => (part.goals.length === 1 ? visit(p, part.goals[0]) : list(p, part.title, "Where to?", part.goals.map((g) => [`§f§l${g.title}§r\n§7${g.note}`, iconOf(g.ids), () => visit(p, g)]), again))]),
  ], back);
}

const isWall = (l) => l.z === WALL.z && l.x >= WALL.x0 && l.x <= WALL.x1 && l.y >= WALL.y0 && l.y <= WALL.y1, isDesk = (l) => l.x === DESK.x && l.y === DESK.y && l.z === DESK.z;
export function initMural() {
  usePlan(plan);
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      const l = e.block.location;
      if (!(isDesk(l) || (isWall(l) && e.player.location.z > WALL.z)) || e.player.dimension.id !== ZOO_ID) return;
      e.cancel = true;
      if (e.isFirstEvent === false) return;
      const p = e.player; system.run(() => openGuide(p));
    } catch (err) { warnOnce("mural-use", err); }
  });
  system.runInterval(timed("zoo_mural", () => { try { muralTick(); } catch (e) { warnOnce("mural", e); } }), 20);
}
