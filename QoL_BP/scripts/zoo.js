// THE ZOO (T25): a museum dimension `qol:zoo` to test everything, reached only from Cheats > Zoo. A floating island (zoo_land.js): spawn and utilities
// in the exact centre, museum wings leaving it, test grounds in the four corners. What is shown comes from zoo_data.js (make_zoo.py reads the pack's
// files); when that changes, it is rebuilt on the next visit, tile by tile so that no size is too big. Built by script, only mock-tested.
// Past the island the ground of four dimensions goes on for ever (zoo_terrain.js).
import { world, system, ItemStack } from "@minecraft/server";
import { ZOO } from "./zoo_data.js";
import { warnOnce } from "./util.js";
import { FLOOR, WINGS, CHESTS, HALF, plan as layout, land, design } from "./zoo_land.js";
import { terrainTick, forget } from "./zoo_terrain.js";

export const ZOO_ID = "qol:zoo";
export { FLOOR, design };
const HOME_KEY = "qol:zoo_home", BUILT_KEY = "qol:zoo_built", SIZE_KEY = "qol:zoo_size", AREA = "qolzoo", LAYOUT = 6;
const TILE = 128, CLEAR_TOP = FLOOR + 45, WAIT_Y = FLOOR + 55, MAX_FILL = 32768, NEAR = 48, SKY = 319, DEEP = -64, HELD = 240;
const tagOf = (id) => "qolzoo_" + id.split(":")[1];
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const GEAR = ["minecraft:netherite_sword", "minecraft:netherite_pickaxe", "minecraft:netherite_axe", "minecraft:bow", "minecraft:crossbow", "minecraft:arrow", "minecraft:chest",
  "minecraft:soul_lantern", "minecraft:lead", "minecraft:name_tag", "minecraft:shears", "minecraft:water_bucket", "minecraft:golden_apple", "minecraft:elytra", "minecraft:firework_rocket",
  "minecraft:netherite_ingot", "minecraft:iron_chain", "minecraft:white_wool", "minecraft:totem_of_undying", "minecraft:redstone"];

export const plan = (data = ZOO, wings = WINGS) => layout(data, wings);
export function supplies(data = ZOO) {
  return { "Mod items": data.items, "Mod blocks": data.blocks, "Spawn eggs": data.mobs.map((m) => m.id + "_spawn_egg"), "Food and lures": data.foods, "Gear": GEAR };
}
export const signature = (data = ZOO) => {
  const s = LAYOUT + JSON.stringify(data) + GEAR.join();
  let h = 0; for (let i = 0; i < s.length; i++) h = (Math.imul(h, 31) + s.charCodeAt(i)) | 0;
  return String(h);
};

// ---- building
/** A fill as commands of at most MAX_FILL blocks each (the game's limit). */
export function commands([x0, y0, z0, x1, y1, z1, type]) {
  const out = [], tall = y1 - y0 + 1, wide = z1 - z0 + 1;
  const step = Math.max(1, Math.floor(MAX_FILL / (tall * wide)));
  for (let x = x0; x <= x1; x += step) out.push(`fill ${x} ${y0} ${z0} ${Math.min(x1, x + step - 1)} ${y1} ${z1} ${type}`);
  return out;
}
// The game only fills loaded blocks and allows few ticking areas, so the zoo is built one tile at a time: any size works.
/** The tiles [x0, z0] that any of these rectangles touch. */
export function tiles(rects) {
  const out = new Map();
  for (const r of rects) for (let x = Math.floor(r.x0 / TILE); x <= Math.floor(r.x1 / TILE); x++)
    for (let z = Math.floor(r.z0 / TILE); z <= Math.floor(r.z1 / TILE); z++) out.set(`${x},${z}`, [x * TILE, z * TILE]);
  return [...out.values()];
}
/** The part of a fill inside a tile, or null. */
export function clip([x0, y0, z0, x1, y1, z1, type], [tx, tz]) {
  const a = Math.max(x0, tx), b = Math.min(x1, tx + TILE - 1), c = Math.max(z0, tz), d = Math.min(z1, tz + TILE - 1);
  return a > b || c > d ? null : [a, y0, c, b, y1, d, type];
}
function* buildTile(dim, tile, ops, old) {
  // only the island itself, the lands round it stay. An arm may grow into them, so past the central square it is cleared to the sky
  const arm = (r) => r.x1 >= HALF || r.x0 < -HALF || r.z1 >= HALF || r.z0 < -HALF;
  const clear = old.map((r) => [r.x0, arm(r) ? DEEP : 0, r.z0, r.x1, arm(r) ? SKY : CLEAR_TOP, r.z1, "air"]);
  for (const op of [...clear, ...ops]) {
    const part = clip(op, tile);
    if (part) for (const c of commands(part)) { cmd(dim, c); yield; }
  }
}
/** How far the island reaches, as stored: older versions saved only its east end. */
function oldLand() {
  const v = world.getDynamicProperty(SIZE_KEY);
  if (typeof v === "number") return [{ x0: -36, x1: v + 4, z0: -100, z1: 99 }];
  try { return JSON.parse(v ?? "[]"); } catch { return []; }
}
const loadedAt = (dim, x, z) => { try { return !!dim.getBlock({ x, y: FLOOR, z }); } catch { return false; } };
function whenLoaded(dim, points, then, fail, tries = 0) {
  if (points.every(([x, z]) => loadedAt(dim, x, z))) then();
  else if (tries > 120) fail();
  else system.runTimeout(() => whenLoaded(dim, points, then, fail, tries + 1), 5);
}
/** Clears the old zoo and builds the new one, one ticking area at a time. */
function rebuildAll(dim, p, player, done, fail) {
  const ops = design(p), now = land(p).map(({ x0, x1, z0, z1 }) => ({ x0, x1, z0, z1 })), all = [...now, ...oldLand()];
  const queue = tiles(all);
  world.setDynamicProperty(SIZE_KEY, JSON.stringify(all));          // if the game closes halfway, the next build still clears all of it
  const next = (i) => {
    unload(dim);
    if (i >= queue.length) {
      forget(all.filter((r) => !now.some((n) => r.x0 >= n.x0 && r.x1 <= n.x1 && r.z0 >= n.z0 && r.z1 <= n.z1)));
      world.setDynamicProperty(SIZE_KEY, JSON.stringify(now)); done(); return;
    }
    const [x, z] = queue[i], far = [x + TILE - 1, z + TILE - 1];
    try { player.onScreenDisplay.setActionBar(`§7Building the zoo: part ${i + 1} of ${queue.length}`); } catch {}
    cmd(dim, `tickingarea add ${x} 0 ${z} ${far[0]} 0 ${far[1]} ${AREA}`);
    whenLoaded(dim, [[x, z], [far[0], z], [x, far[1]], far], () => system.runTimeout(() => {   // a moment for saved animals to load
      try {
        for (const m of dim.getEntities({})) if (m.location.x >= x && m.location.x < x + TILE && m.location.z >= z && m.location.z < z + TILE && m.getTags().some((t) => t.startsWith("qolzoo_"))) m.remove();
      } catch (e) { warnOnce("zoo-old-animals", e); }
      system.runJob((function* () {
        try { yield* buildTile(dim, queue[i], ops, all); next(i + 1); } catch (e) { fail(e); }
      })());
    }, 20), () => fail("a part did not load"));
  };
  next(0);
}

/** The hub's supply chests, emptied and filled again on every visit. */
export function stock(dim) {
  let at = 0; const missing = [];
  for (const ids of Object.values(supplies())) {
    for (let i = 0; i < ids.length; i += 27) {
      const spot = CHESTS[at++];
      if (!spot) { warnOnce("zoo-chests", "more supplies than chests"); break; }
      const b = dim.getBlock(spot);
      if (!b) continue;
      if (b.typeId !== "minecraft:chest") b.setType("minecraft:chest");
      const c = b.getComponent("minecraft:inventory")?.container;
      if (!c) continue;
      c.clearAll?.();
      ids.slice(i, i + 27).forEach((id, slot) => {
        try {
          const item = new ItemStack(id, 1);
          item.amount = item.maxAmount ?? 1;
          c.setItem(slot, item);
        } catch { missing.push(id); }
      });
    }
  }
  if (missing.length) warnOnce("zoo-items", "not an item: " + missing.join(", "));
  return missing;
}

const failed = new Map();   // id -> why the game refused to spawn it
const centre = (e) => ({ x: (e.x0 + e.x1) / 2 + 0.5, y: FLOOR + 1, z: (e.z0 + e.z1) / 2 + 0.5 });
const loadedBoxes = (dim, boxes) => boxes.filter((e) => { const c = centre(e); return loadedAt(dim, Math.floor(c.x), Math.floor(c.z)); });
/** Says which loaded boxes are still empty, so he can pass it on. */
export function report(player, dim, p = plan()) {
  const empty = loadedBoxes(dim, p.boxes).filter((e) => { try { return !dim.getEntities({ type: e.id, tags: [tagOf(e.id)] }).length; } catch { return true; } });
  if (!empty.length) return empty;
  let peaceful = false; try { peaceful = String(world.getDifficulty()) === "Peaceful"; } catch {}
  say(player, `§eEmpty boxes (${empty.length}): ${empty.map((e) => e.name).join(", ")}.`);
  if (peaceful) say(player, "§eThe world is on Peaceful, which removes hostile animals. Switch to Easy and open the zoo again.");
  const why = empty.find((e) => failed.has(e.id));
  if (why) say(player, `§7First error (${why.name}): ${failed.get(why.id)}`);
  return empty;
}
/** Every box has its animal: missing ones are spawned (named, so they never despawn), extra ones removed. */
export function populate(dim, p = plan(), boxes = loadedBoxes(dim, p.boxes)) {
  for (const e of boxes) {
    const tag = tagOf(e.id);
    let have = []; try { have = dim.getEntities({ type: e.id, tags: [tag] }); } catch {}
    for (const extra of have.slice(1)) { try { extra.remove(); } catch {} }
    if (have.length) continue;
    try {
      const m = dim.spawnEntity(e.id, centre(e));
      m.addTag(tag); m.nameTag = e.name;
      system.run(() => { try { if (m.getProperty("qol:stage") !== undefined) m.triggerEvent("qol:adult"); } catch {} });   // shown grown
    } catch (err) { failed.set(e.id, String(err?.message ?? err)); warnOnce("zoo-spawn-" + e.id, err); }
  }
}

// ---- going in and out
const busy = new Set();
let building = false;
const dimension = () => { try { return world.getDimension(ZOO_ID); } catch { return undefined; } };
const cmd = (dim, c) => { try { dim.runCommand(c); } catch (e) { warnOnce("zoo-command", e); } };
const SPOTS = { hall: { x: 0.5, y: FLOOR + 1, z: 0.5 }, yard: { x: 29.5, y: FLOOR + 1, z: 29.5 } };
const unload = (dim) => { for (const n of ["", 0, 1, 2, 3, 4, 5]) { try { dim.runCommand(`tickingarea remove ${AREA}${n}`); } catch {} } };
/** While someone visits, the hub and the start of every wing stay ticking (two strips, within the game's limit); the rest is loaded by whoever walks there. */
const keepHub = (dim, p) => {
  unload(dim);
  const reach = (wing) => Math.min(Math.max(p.ends[wing] ?? 0, 16), HELD);
  cmd(dim, `tickingarea add ${-reach("west")} 0 -16 ${reach("east")} 0 16 ${AREA}0`);
  cmd(dim, `tickingarea add -16 0 ${-reach("north")} 16 0 ${reach("south")} ${AREA}1`);
};

export function zooEnter(player, where = "hall", rebuild = false) {
  const dim = dimension();
  if (!dim) { say(player, "§cThe zoo needs Minecraft 26.50 or newer."); return false; }
  if (busy.has(player.id)) return false;
  if (building) { say(player, "§7The zoo is being built, try again in a moment."); return false; }
  const p = plan(), sig = signature(), fresh = rebuild || world.getDynamicProperty(BUILT_KEY) !== sig;
  if (!fresh && player.dimension.id === ZOO_ID) { player.teleport(SPOTS[where], { dimension: dim }); return true; }
  busy.add(player.id);
  // remember the way back, once, before the first step inside
  if (player.dimension.id !== ZOO_ID) { const l = player.location; player.setDynamicProperty(HOME_KEY, JSON.stringify({ d: player.dimension.id, x: l.x, y: l.y, z: l.z })); }
  say(player, fresh ? "§7Building the zoo, this takes a while..." : "§7Opening the zoo...");
  const fail = (e) => { building = false; busy.delete(player.id); unload(dim); warnOnce("zoo-build", e); say(player, "§cThe zoo did not load. Try again."); };
  const arrive = () => {
    try {
      stock(dim);
      player.teleport(SPOTS[where], { dimension: dim });
      system.runTimeout(() => { try { populate(dim, p); } catch (e) { warnOnce("zoo-populate", e); } busy.delete(player.id); system.runTimeout(() => { if (player.dimension.id === ZOO_ID) report(player, dim, p); }, 60); }, 60);   // wait for the saved animals to load first
      say(player, "§a§oWelcome to the zoo. §r§7Supplies here in the middle, animals along the four wings, villas and test grounds in the corners, and past the island: Overworld north-west, Nether south-west, Mars north-east, End south-east. Leave: Cheats > Zoo.");
    } catch (e) { fail(e); }
  };
  const open = () => { keepHub(dim, p); whenLoaded(dim, [[0, 0], [-11, 9], [11, -9]], arrive, () => fail("the hub did not load")); };
  if (!fresh) { open(); return true; }
  building = true;
  // inside already (a rebuild): wait on a glass pad above everything that is cleared
  if (player.dimension.id === ZOO_ID) { cmd(dim, `fill -2 ${WAIT_Y} -2 2 ${WAIT_Y} 2 glass`); try { player.teleport({ x: 0.5, y: WAIT_Y + 1, z: 0.5 }, { dimension: dim }); } catch {} }
  system.runTimeout(() => rebuildAll(dim, p, player, () => {
    building = false; world.setDynamicProperty(BUILT_KEY, sig);
    open();
    system.runTimeout(() => cmd(dim, `fill -2 ${WAIT_Y} -2 2 ${WAIT_Y} 2 air`), 100);
  }, fail), 5);
  return true;
}
export function zooLeave(player) {
  if (player.dimension.id !== ZOO_ID) { say(player, "§7You are not in the zoo."); return false; }
  let h; try { h = JSON.parse(player.getDynamicProperty(HOME_KEY)); } catch {}
  let dim, to;
  try { if (h) { dim = world.getDimension(h.d.replace("minecraft:", "")); to = { x: h.x, y: h.y, z: h.z }; } } catch {}
  if (!dim) { dim = world.getDimension("overworld"); const s = world.getDefaultSpawnLocation(); to = { x: s.x + 0.5, y: s.y > 320 ? 100 : s.y, z: s.z + 0.5 }; }
  try { player.teleport(to, { dimension: dim }); } catch (e) { warnOnce("zoo-leave", e); return false; }
  return true;
}
/** While someone is inside, an empty box near them gets its animal. Once nobody is, stop keeping the hub loaded. */
export function zooTick(tick) {
  if (tick % 10 !== 0 || busy.size || building) return;
  const dim = dimension();
  if (!dim) return;
  const inside = world.getAllPlayers().filter((p) => p.dimension.id === ZOO_ID);
  if (!inside.length) { unload(dim); return; }
  if (world.getDynamicProperty(BUILT_KEY) !== signature()) return;
  const p = plan();
  try { terrainTick(dim, inside, p); } catch (e) { warnOnce("zoo-terrain", e); }
  if (tick % 40 !== 0) return;
  const near = p.boxes.filter((e) => inside.some((q) => Math.abs((e.x0 + e.x1) / 2 - q.location.x) < NEAR && Math.abs((e.z0 + e.z1) / 2 - q.location.z) < NEAR));
  populate(dim, p, loadedBoxes(dim, near));
}
export const zooForget = (id) => busy.delete(id);
