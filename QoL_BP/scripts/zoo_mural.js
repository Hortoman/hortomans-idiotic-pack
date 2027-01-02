// The map of the zoo on the front of the museum's hall, right of its door: seen on arrival. The picture is `qol:zoo_mural`, painted by tools/zoo_mural.py from the plan the game builds.
// Under it stands a map table: a tap on it (or on the wall behind the picture) asks where to, and takes the visitor there (zoo_guide.js and zoo_isles.js say where that is, travel in zoo_isle.js does it). Both are put back when missing, so a rebuild of the zoo costs nothing. Only mock-tested.
import { world, system } from "@minecraft/server";
import { DESK, HANG, MUSEUM_DIM, WALL } from "./zoo_museum.js";
import { ZOO } from "./zoo_data.js";
import { planIn } from "./zoo.js";
import { doors, isle, isZoo } from "./zoo_isles.js";
import { askFirst, backOf, goBack, travel } from "./zoo_isle.js";
import { doorAt, doorGoal, goalIn, goalOf, houses, placeName, placesOf, setGoal, square, there, usePlan } from "./zoo_guide.js";
import { showShelf } from "./forms.js";
import { timed } from "./ruler.js";
import { warnOnce } from "./util.js";

export const MURAL = "qol:zoo_mural", TABLE = "minecraft:cartography_table";
const TAG = "qolzoo_mural", NEAR = 40;
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const hub = () => { try { return world.getDimension(MUSEUM_DIM); } catch { return undefined; } };

function hang(dim) {
  const wall = dim.getBlock({ x: WALL.x0 + 1, y: WALL.y0, z: WALL.z }), desk = dim.getBlock(DESK);
  if (!wall || !desk || wall.isAir) return;                    // not loaded, or not built yet
  const all = dim.getEntities({ type: MURAL });
  for (const e of all.slice(1)) e.remove();                     // one that came back late with its chunk
  const e = all[0] ?? dim.spawnEntity(MURAL, HANG);
  if (!all.length) { e.addTag(TAG); e.setRotation({ x: 0, y: 180 }); }
  if (desk.isAir) desk.setType(TABLE);
}

function arrive(p) {
  const g = goalIn(p.id, p.dimension.id);
  if (!g || !there(g, p.location)) return;
  setGoal(p.id); say(p, `§aHere you are: §f${g.title}`);
  try { p.playSound("random.orb"); } catch {}
}
export function muralTick() {
  const all = world.getAllPlayers().filter((p) => { try { return isZoo(p.dimension.id); } catch { return false; } });
  for (const p of all) arrive(p);
  if (!all.some((p) => p.dimension.id === MUSEUM_DIM && Math.hypot(p.location.x - HANG.x, p.location.z - HANG.z) < NEAR && p.location.y > WALL.y0 - 3)) return;
  const dim = hub(); if (dim) hang(dim);
}

/** Takes them to a goal of any island. Where the main one is not built yet, the star on the minimap leads there instead. back: the menu to come back to if they think better of it. */
export function visit(p, g, back) {
  askFirst(p, isle(g.isle ?? "zoo"), g, () => {
    let waits = true; system.runTimeout(() => { if (waits) say(p, `§7On the way to §f${g.title}§7...`); }, 10);
    travel(p, g, (why) => {
      waits = false; setGoal(p.id);
      if (!why) { say(p, `§aHere you are: §f${g.title}`); try { p.playSound("random.orb"); } catch {} return; }
      if (why === "building") { setGoal(p.id, g); say(p, `§e${g.title}§f is still being built. §7The star on your minimap leads you there.`); return; }
      say(p, why === "busy" ? "§7Somebody is on the way already. Try again in a moment." : `§cNo firm ground found at ${g.title}. §7You stay where you are.`);
    });
    return true;
  }, back);
}
/** Who may go anywhere from here: everybody in the zoo, and a creative player wherever he is. */
export const mayTravel = (p) => { try { return isZoo(p.dimension.id) || String(p.getGameMode()).toLowerCase() === "creative"; } catch { return false; } };
const iconOf = (ids) => ids.map((id) => [...ZOO.mobs, ...ZOO.figures].find((m) => m.id === id)?.icon).find(Boolean);
const shelf = (p, title, body, cards, back) => showShelf(p, title, body, cards, back, (e) => warnOnce("mural-form", e));
/** A name of two words or more on two lines, so that it fits under its picture. */
const fit = (t) => { const at = [...t.matchAll(/ /g)].map((m) => m.index).sort((a, b) => Math.abs(a - t.length / 2) - Math.abs(b - t.length / 2))[0]; return t.length > 13 && at ? `${t.slice(0, at)}\n${t.slice(at + 1)}` : t; };
const many = (n, word) => `§7${n} ${word}`;
function goalsPage(p, title, goals, back) {
  const again = () => goalsPage(p, title, goals, back);
  shelf(p, title, "§7Choose, and you are there.", goals.map((g) => [`§f${fit(g.title)}`, iconOf(g.ids) ?? g.icon, () => visit(p, g, again)]), back);
}
/** The houses of the museum for a menu: name, picture, and the page of its rooms. */
export const houseDoors = () => houses().map((h) => ({ title: h.title, scenes: h.goals.length - 1, icon: iconOf(h.goals[1]?.ids ?? []) ?? h.icon, open: (p, back) => goalsPage(p, h.title, h.goals, back) }));
/** One island: its places. The museum: its square (from outside Go to the Zoo leads there) and its three houses, and in each the rooms. */
function openIsle(p, i, back) {
  const again = () => openIsle(p, i, back);
  if (i.plan) return shelf(p, i.title, "§7Which house?", [...(isZoo(p.dimension.id) ? [["§fMuseum\nSquare", i.icon, () => visit(p, square(), again)]] : []), ...houseDoors().map((h) => [`§f${fit(h.title)}\n${many(h.scenes, "scenes")}`, h.icon, () => h.open(p, again)])], back);
  return goalsPage(p, i.title, placesOf(i), back);
}
const DIMS = { "minecraft:overworld": "the Overworld", "minecraft:nether": "the Nether", "minecraft:the_end": "the End", "qol:mars": "Mars" };
const whereIs = (at) => (isZoo(at.d) ? placeName(at.x, at.y, at.z, at.d) : DIMS[at.d] ?? "outside");
/** Through a door of Zoo Map: to the place behind it, or to the page of its island. */
export function openDoor(p, d, back) { const g = doorGoal(d); if (g) visit(p, g, back); else openIsle(p, isle(d.isle), back); }
export const openSquare = (p, back) => visit(p, square(), back);
export const hereIs = (p) => whereIs({ d: p.dimension.id, ...p.location });
export const doorOf = (p) => doorAt(p.location.x, p.location.y, p.location.z, p.dimension.id)?.key;
/** The way back to the island he came from, if there is one. */
export const wayBack = (p) => { const from = backOf(p); return from && (() => goBack(p, (why) => { if (!why) say(p, `§aBack again: §f${whereIs(from)}`); })); };
/** Zoo Map: the doors first (zoo_isles.js), then what the chosen one holds. The same from the wall, the wheel and the menu. */
export function openGuide(p, back) {
  const now = goalOf(p.id), from = backOf(p), here = doorOf(p), again = () => openGuide(p, back);
  const body = `§fYou are here: §e${hereIs(p)}${from ? `\n§fYou came from: §e${whereIs(from)}` : ""}${now ? `\n§fOn your way to: §e${now.title}` : ""}`;
  shelf(p, "Zoo Map", body, [
    ...doors().map((d) => [d.key === here ? `§a● ${d.title}\nyou are here` : `§f${d.title}\n§7${d.short}`, d.icon, () => openDoor(p, d, again)]),
    ...(from ? [["§bBack to Where\nYou Were", "waypoint", wayBack(p)]] : []),
    ...(now ? [["§fStop\nLeading Me", "reset", () => { setGoal(p.id); say(p, "§7No goal any more."); }]] : []),
  ], back);
}

const isWall = (l) => l.z === WALL.z && l.x >= WALL.x0 && l.x <= WALL.x1 && l.y >= WALL.y0 && l.y <= WALL.y1, isDesk = (l) => l.x === DESK.x && l.y === DESK.y && l.z === DESK.z;
export function initMural() {
  usePlan(planIn);
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      const l = e.block.location;
      if (!(isDesk(l) || (isWall(l) && e.player.location.z < WALL.z)) || e.player.dimension.id !== MUSEUM_DIM) return;
      e.cancel = true;
      if (e.isFirstEvent === false) return;
      const p = e.player; system.run(() => openGuide(p));
    } catch (err) { warnOnce("mural-use", err); }
  });
  system.runInterval(timed("zoo_mural", () => { try { muralTick(); } catch (e) { warnOnce("mural", e); } }), 20);
}
