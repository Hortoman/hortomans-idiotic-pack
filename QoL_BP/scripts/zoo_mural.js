// The map of the zoo on the front of the north wing, west of its door: seen from the hub. The picture is `qol:zoo_mural`, painted by tools/zoo_mural.py from the plan the game builds.
// Under it stands a map table: a tap on it (or on the wall behind the picture) asks where to, and takes the visitor there (zoo_guide.js and zoo_isles.js say where that is, travel in zoo_isle.js does it). Both are put back when missing, so a rebuild of the zoo costs nothing. Only mock-tested.
import { world, system } from "@minecraft/server";
import { FLOOR } from "./zoo_land.js";
import { ZOO } from "./zoo_data.js";
import { ZOO_ID, plan, isZooBuilding } from "./zoo.js";
import { ISLES, isle, isZoo } from "./zoo_isles.js";
import { askFirst, backOf, goBack, travel } from "./zoo_isle.js";
import { guide, goalOf, placeName, placesOf, setGoal, there, usePlan } from "./zoo_guide.js";
import { showShelf } from "./forms.js";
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
/** One island: its shelves, or its places if it has only a few. The hub is a place of it for whoever is in the zoo; from outside Go to the Zoo leads there. */
function openIsle(p, i, back) {
  const again = () => openIsle(p, i, back);
  if (i.places) return goalsPage(p, i.title, placesOf(i), back);
  const parts = guide().map((x) => ({ ...x, goals: x.goals.filter((g) => g.title !== "Museum Hub" || isZoo(p.dimension.id)) })).filter((x) => x.goals.length), kinds = parts.filter((x) => x.key === "animals");
  const kindsPage = () => shelf(p, "Animals", "§7Which kind?", kinds.map((k) => [`§f${fit(k.title)}`, iconOf([k.face, ...k.goals.flatMap((g) => g.ids)]), () => goalsPage(p, k.title, k.goals, kindsPage)]), again);
  shelf(p, i.title, "§7Animals stand in the museum and the two houses beside it. The living ones walk free, deep under the basement.", [
    [`§fAnimals\n${many(kinds.reduce((n, k) => n + k.goals.length, 0), "rooms")}`, iconOf([kinds[2]?.face ?? kinds[0]?.face]) ?? "mobs", kindsPage],
    ...parts.filter((x) => x.key !== "animals").map((x) => [x.key === "safari" ? "§fLiving\nAnimals" : `§f${x.title}\n${many(x.goals.length, "places")}`, iconOf(x.goals.flatMap((g) => g.ids)) ?? x.icon, () => goalsPage(p, x.title, x.goals.map((g) => ({ ...g, icon: x.icon })), again)]),
  ], back);
}
const DIMS = { "minecraft:overworld": "the Overworld", "minecraft:nether": "the Nether", "minecraft:the_end": "the End", "qol:mars": "Mars" };
const whereIs = (at) => (isZoo(at.d) ? placeName(at.x, at.y, at.z, at.d) : DIMS[at.d] ?? "outside");
/** Zoo Map: the islands first, then what the chosen one holds. The same from the wall, the wheel and the menu. */
export function openGuide(p, back) {
  const l = p.location, now = goalOf(p.id), from = backOf(p), again = () => openGuide(p, back);
  const body = `§fYou are here: §e${isZoo(p.dimension.id) ? placeName(l.x, l.y, l.z, p.dimension.id) : whereIs({ d: p.dimension.id })}${from ? `\n§fYou came from: §e${whereIs(from)}` : ""}${now ? `\n§fOn your way to: §e${now.title}` : ""}`;
  shelf(p, "Zoo Map", body, [
    ...ISLES.map((i) => (i.dim === p.dimension.id ? [`§a● ${i.title}\nyou are here`, i.icon, () => openIsle(p, i, again)] : [`§f${i.title}\n§7${i.short}`, i.icon, () => openIsle(p, i, again)])),
    ...(from ? [["§bBack to Where\nYou Were", "waypoint", () => goBack(p, (why) => { if (!why) say(p, `§aBack again: §f${whereIs(from)}`); })]] : []),
    ...(now ? [["§fStop\nLeading Me", "reset", () => { setGoal(p.id); say(p, "§7No goal any more."); }]] : []),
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
