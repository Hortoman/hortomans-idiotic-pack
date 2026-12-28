// THE ZOO (T25): a museum dimension `qol:zoo` to test everything, reached only from Cheats > Zoo. A floating island (zoo_land.js): the museum under
// a glass dome, with forests, cliffs, a pond, a track and platforms round it. What is shown comes from zoo_data.js (make_zoo.py reads the pack's
// files); when that changes, it is rebuilt on the next visit. Built by script (the dimension is empty), only mock-tested.
import { world, system, ItemStack } from "@minecraft/server";
import { ZOO } from "./zoo_data.js";
import { warnOnce } from "./util.js";
import { FLOOR, Z0, Z1, X0, plan as layout, design } from "./zoo_land.js";

export const ZOO_ID = "qol:zoo";
export { FLOOR, design };
const HOME_KEY = "qol:zoo_home", BUILT_KEY = "qol:zoo_built", SIZE_KEY = "qol:zoo_size", AREA = "qolzoo", LAYOUT = 3;
const STRIP = 96, MARGIN = 4, CLEAR_TOP = FLOOR + 45, WAIT_Y = FLOOR + 55, MAX_FILL = 32768;
const tagOf = (id) => "qolzoo_" + id.split(":")[1];
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const GEAR = ["minecraft:netherite_sword", "minecraft:netherite_pickaxe", "minecraft:netherite_axe", "minecraft:bow", "minecraft:crossbow", "minecraft:arrow", "minecraft:chest",
  "minecraft:soul_lantern", "minecraft:lead", "minecraft:name_tag", "minecraft:shears", "minecraft:water_bucket", "minecraft:golden_apple", "minecraft:elytra", "minecraft:firework_rocket",
  "minecraft:netherite_ingot", "minecraft:iron_chain", "minecraft:white_wool", "minecraft:totem_of_undying", "minecraft:redstone"];

export const plan = (data = ZOO) => layout(data);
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
/** Away with the old zoo, then the new one. `oldMax` is how far east the old one reached. */
export function* build(dim, p = plan(), oldMax = 0) {
  const clear = [X0 - MARGIN, 0, Z0 - MARGIN, Math.max(p.maxX, oldMax) + MARGIN, CLEAR_TOP, Z1 + MARGIN, "air"];
  for (const op of [clear, ...design(p)]) for (const c of commands(op)) { cmd(dim, c); yield; }
}
/** The ticking areas needed while building: strips of at most 100 chunks each. */
export function strips(maxX) {
  const out = [];
  for (let x = X0 - MARGIN; x <= maxX + MARGIN; x += STRIP) out.push([x, Math.min(x + STRIP - 1, maxX + MARGIN)]);
  return out;
}

/** Chests round the lobby, emptied and filled again on every visit. */
export function stock(dim) {
  const spots = [];
  for (const z of [-8, 8]) for (let x = 1; x <= 7; x += 2) spots.push({ x, y: FLOOR + 1, z });
  for (let z = -6; z <= 6; z += 2) spots.push({ x: 1, y: FLOOR + 1, z });
  let at = 0; const missing = [];
  for (const ids of Object.values(supplies())) {
    for (let i = 0; i < ids.length; i += 27) {
      const b = dim.getBlock(spots[at++]);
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
/** Says which boxes are still empty, so he can pass it on. */
export function report(player, dim, p = plan()) {
  const empty = p.boxes.filter((e) => { try { return !dim.getEntities({ type: e.id, tags: [tagOf(e.id)] }).length; } catch { return true; } });
  if (!empty.length) return empty;
  let peaceful = false; try { peaceful = String(world.getDifficulty()) === "Peaceful"; } catch {}
  say(player, `§eEmpty boxes (${empty.length}): ${empty.map((e) => e.name).join(", ")}.`);
  if (peaceful) say(player, "§eThe world is on Peaceful, which removes hostile animals. Switch to Easy and open the zoo again.");
  const why = empty.find((e) => failed.has(e.id));
  if (why) say(player, `§7First error (${why.name}): ${failed.get(why.id)}`);
  return empty;
}
/** Every box has its animal: missing ones are spawned (named, so they never despawn), extra ones removed. */
export function populate(dim, p = plan(), boxes = p.boxes) {
  for (const e of boxes) {
    const tag = tagOf(e.id);
    let have = []; try { have = dim.getEntities({ type: e.id, tags: [tag] }); } catch {}
    for (const extra of have.slice(1)) { try { extra.remove(); } catch {} }
    if (have.length) continue;
    try {
      const m = dim.spawnEntity(e.id, { x: (e.x0 + e.x1) / 2 + 0.5, y: FLOOR + 1, z: (e.z0 + e.z1) / 2 + 0.5 });
      m.addTag(tag); m.nameTag = e.name;
      system.run(() => { try { if (m.getProperty("qol:stage") !== undefined) m.triggerEvent("qol:adult"); } catch {} });   // shown grown
    } catch (err) { failed.set(e.id, String(err?.message ?? err)); warnOnce("zoo-spawn-" + e.id, err); }
  }
}

// ---- going in and out
const busy = new Set();
const dimension = () => { try { return world.getDimension(ZOO_ID); } catch { return undefined; } };
const cmd = (dim, c) => { try { dim.runCommand(c); } catch (e) { warnOnce("zoo-command", e); } };
const SPOTS = (p) => ({ hall: { x: 4.5, y: FLOOR + 1, z: 0.5 }, yard: { x: p.yard.x + 0.5, y: FLOOR + 1, z: p.yard.z + 0.5 } });
const unload = (dim) => { for (let n = 0; n < 6; n++) { try { dim.runCommand(`tickingarea remove ${AREA}${n}`); } catch {} } try { dim.runCommand(`tickingarea remove ${AREA}`); } catch {} };
/** Only the museum stays ticking while someone visits: the grounds are loaded by whoever walks there. */
const keepMuseum = (dim, p) => { unload(dim); cmd(dim, `tickingarea add -2 0 -16 ${p.hallEnd + 2} 0 16 ${AREA}`); };

export function zooEnter(player, where = "hall", rebuild = false) {
  const dim = dimension();
  if (!dim) { say(player, "§cThe zoo needs Minecraft 26.50 or newer."); return false; }
  if (busy.has(player.id)) return false;
  const p = plan(), sig = signature(), oldMax = Number(world.getDynamicProperty(SIZE_KEY)) || 0;
  const fresh = rebuild || world.getDynamicProperty(BUILT_KEY) !== sig;
  if (!fresh && player.dimension.id === ZOO_ID) { player.teleport(SPOTS(p)[where], { dimension: dim }); return true; }
  busy.add(player.id);
  const areas = fresh ? strips(Math.max(p.maxX, oldMax)) : [];
  if (fresh) { unload(dim); areas.forEach(([a, b], n) => cmd(dim, `tickingarea add ${a} 0 ${Z0 - MARGIN} ${b} 0 ${Z1 + MARGIN} ${AREA}${n}`)); }
  else keepMuseum(dim, p);
  say(player, fresh ? "§7Building the zoo, this takes a moment..." : "§7Opening the zoo...");
  let tries = 0;
  const corners = fresh ? areas.flatMap(([a, b]) => [[a, Z0], [a, Z1], [b, Z0], [b, Z1]]) : [[0, 0], [p.hallEnd, 0]];
  const loaded = () => corners.every(([x, z]) => { try { return !!dim.getBlock({ x, y: FLOOR, z }); } catch { return false; } });
  const arrive = () => {
    try {
      if (fresh) keepMuseum(dim, p);
      stock(dim);
      player.teleport(SPOTS(p)[where], { dimension: dim });
      system.runTimeout(() => { try { populate(dim, p); } catch (e) { warnOnce("zoo-populate", e); } busy.delete(player.id); system.runTimeout(() => { if (player.dimension.id === ZOO_ID) report(player, dim, p); }, 60); }, 60);   // wait for the saved animals to load first
      say(player, "§a§oWelcome to the zoo. §r§7Animals along the hall, supplies here. Cliffs, pond, track and platforms outside the dome. Leave: Cheats > Zoo.");
    } catch (e) { busy.delete(player.id); warnOnce("zoo-arrive", e); }
  };
  const wait = () => {
    if (!loaded()) { if (++tries > 120) { busy.delete(player.id); say(player, "§cThe zoo did not load. Try again."); return; } system.runTimeout(wait, 5); return; }
    if (!fresh) { arrive(); return; }
    // inside already (a rebuild): wait on a glass pad above everything that is cleared
    if (player.dimension.id === ZOO_ID) { cmd(dim, `fill 2 ${WAIT_Y} -2 6 ${WAIT_Y} 2 glass`); try { player.teleport({ x: 4.5, y: WAIT_Y + 1, z: 0.5 }, { dimension: dim }); } catch {} }
    system.runJob((function* () {
      try {
        for (const e of p.boxes) for (const m of dim.getEntities({ type: e.id, tags: [tagOf(e.id)] })) m.remove();
        yield* build(dim, p, oldMax);
        world.setDynamicProperty(BUILT_KEY, sig); world.setDynamicProperty(SIZE_KEY, p.maxX);
        arrive();
        cmd(dim, `fill 2 ${WAIT_Y} -2 6 ${WAIT_Y} 2 air`);
      } catch (e) { busy.delete(player.id); warnOnce("zoo-build", e); say(player, "§cBuilding the zoo failed."); }
    })());
  };
  // remember the way back, once, before the first step inside
  if (player.dimension.id !== ZOO_ID) { const l = player.location; player.setDynamicProperty(HOME_KEY, JSON.stringify({ d: player.dimension.id, x: l.x, y: l.y, z: l.z })); }
  system.runTimeout(wait, 5);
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
/** While someone is inside, an empty box near them gets its animal back (far ones may have despawned). Once nobody is, stop keeping it loaded. */
export function zooTick(tick) {
  if (tick % 200 !== 0 || busy.size) return;
  const dim = dimension();
  if (!dim) return;
  const inside = world.getAllPlayers().filter((p) => p.dimension.id === ZOO_ID);
  if (!inside.length) { unload(dim); return; }
  if (world.getDynamicProperty(BUILT_KEY) !== signature()) return;
  const p = plan();
  populate(dim, p, p.boxes.filter((e) => inside.some((q) => Math.abs((e.x0 + e.x1) / 2 - q.location.x) < 48)));
}
export const zooForget = (id) => busy.delete(id);
