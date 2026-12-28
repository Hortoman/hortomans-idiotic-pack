// THE ZOO (T25, his order 2026-12-28): a museum dimension `qol:zoo` to test everything, reached only from Cheats > Zoo.
// A lobby with supply chests, a hallway with every animal in a glass box on both sides, and an open yard with a pool at the far end.
// What is shown comes from zoo_data.js (make_zoo.py reads the pack's files); when that changes, the museum is rebuilt on the next visit.
// Built by script (the dimension is empty), only mock-tested.
import { world, system, ItemStack } from "@minecraft/server";
import { ZOO } from "./zoo_data.js";
import { warnOnce } from "./util.js";

export const ZOO_ID = "qol:zoo";
export const FLOOR = 64;
const HOME_KEY = "qol:zoo_home", BUILT_KEY = "qol:zoo_built", SIZE_KEY = "qol:zoo_size", AREA = "qolzoo", LAYOUT = 2;
const YARD = 40, HALF = 22;                       // the yard is YARD long; everything stays within z -HALF..HALF
const tagOf = (id) => "qolzoo_" + id.split(":")[1];
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const GEAR = ["minecraft:netherite_sword", "minecraft:netherite_pickaxe", "minecraft:netherite_axe", "minecraft:bow", "minecraft:crossbow", "minecraft:arrow", "minecraft:chest",
  "minecraft:soul_lantern", "minecraft:lead", "minecraft:name_tag", "minecraft:shears", "minecraft:water_bucket", "minecraft:golden_apple", "minecraft:elytra", "minecraft:firework_rocket",
  "minecraft:netherite_ingot", "minecraft:iron_chain", "minecraft:white_wool", "minecraft:totem_of_undying", "minecraft:redstone"];

// ---- the plan: pure, so the test can read it
/** Where every exhibit goes. A box: walls at x0 and x1 (shared with the neighbour), interior between them; side -1 is north of the hall, 1 south. */
export function plan(data = ZOO) {
  const order = [...data.mobs].sort((a, b) => (a.water - b.water) || (a.large - b.large) || a.name.localeCompare(b.name));
  const ends = { [-1]: 8, [1]: 8 };
  const boxes = order.map((m) => {
    const side = ends[-1] <= ends[1] ? -1 : 1, inner = m.large ? 9 : 5, high = m.large ? 8 : 4;
    const x0 = ends[side], x1 = x0 + inner + 1;
    ends[side] = x1;
    const z0 = side < 0 ? -3 - inner - 1 : 3, z1 = z0 + inner + 1;
    return { ...m, side, x0, x1, z0, z1, high };
  });
  const hallEnd = Math.max(ends[-1], ends[1]);
  return { boxes, hallEnd, yard: { x0: hallEnd + 1, x1: hallEnd + 1 + YARD, z0: -HALF, z1: HALF }, maxX: hallEnd + 1 + YARD };
}
export function supplies(data = ZOO) {
  return { "Mod items": data.items, "Mod blocks": data.blocks, "Spawn eggs": data.mobs.map((m) => m.id + "_spawn_egg"), "Food and lures": data.foods, "Gear": GEAR };
}
export const signature = (data = ZOO) => {
  const s = LAYOUT + JSON.stringify(data) + GEAR.join();
  let h = 0; for (let i = 0; i < s.length; i++) h = (Math.imul(h, 31) + s.charCodeAt(i)) | 0;
  return String(h);
};

// ---- building
function* box(dim, x0, y0, z0, x1, y1, z1, type) {
  let n = 0, seen = 0;
  for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) {
    const b = dim.getBlock({ x, y, z });
    if (b && b.typeId !== type) { b.setType(type); if (++n % 200 === 0) yield; }
    if (++seen % 1000 === 0) yield;   // looking costs time too
  }
}
function* walls(dim, x0, y0, z0, x1, y1, z1, type) {
  yield* box(dim, x0, y0, z0, x1, y1, z0, type); yield* box(dim, x0, y0, z1, x1, y1, z1, type);
  yield* box(dim, x0, y0, z0, x0, y1, z1, type); yield* box(dim, x1, y0, z0, x1, y1, z1, type);
}
export function* build(dim, p = plan(), oldMax = 0) {
  const F = FLOOR, air = "minecraft:air";
  yield* box(dim, -1, F - 8, -HALF - 1, Math.max(p.maxX, oldMax) + 1, F + 10, HALF + 1, air);     // away with the old museum
  // lobby and hallway
  yield* box(dim, 0, F, -9, 8, F, 9, "minecraft:quartz_block");
  yield* box(dim, 8, F, -2, p.hallEnd, F, 2, "minecraft:smooth_stone");
  yield* walls(dim, 0, F + 1, -9, 8, F + 4, 9, "minecraft:glass");
  yield* box(dim, 8, F + 1, -2, 8, F + 4, 2, air);
  for (let x = 4; x <= p.hallEnd; x += 6) yield* box(dim, x, F, 0, x, F, 0, "minecraft:sea_lantern");
  // the exhibits
  for (const e of p.boxes) {
    yield* box(dim, e.x0, F, e.z0, e.x1, F, e.z1, e.water ? "minecraft:sand" : "minecraft:grass_block");
    yield* walls(dim, e.x0, F + 1, e.z0, e.x1, F + e.high, e.z1, "minecraft:glass");
    yield* box(dim, e.x0, F + e.high + 1, e.z0, e.x1, F + e.high + 1, e.z1, "minecraft:glass");
    if (e.water) yield* box(dim, e.x0 + 1, F + 1, e.z0 + 1, e.x1 - 1, F + e.high, e.z1 - 1, "minecraft:water");
    for (const x of [e.x0 + 1, e.x1 - 1]) for (const z of [e.z0 + 1, e.z1 - 1]) yield* box(dim, x, F, z, x, F, z, "minecraft:sea_lantern");
  }
  // gaps beside the hallway where one side is shorter
  for (const side of [-1, 1]) {
    const end = Math.max(8, ...p.boxes.filter((e) => e.side === side).map((e) => e.x1));
    if (end < p.hallEnd) yield* box(dim, end, F + 1, 3 * side, p.hallEnd, F + 2, 3 * side, "minecraft:glass");
  }
  // the yard: open sky, a wall, a pool to try the water mounts in
  const y = p.yard;
  yield* box(dim, y.x0, F, y.z0, y.x1, F, y.z1, "minecraft:grass_block");
  yield* walls(dim, y.x0 - 1, F + 1, y.z0, y.x1, F + 6, y.z1, "minecraft:glass");
  yield* box(dim, y.x0 - 1, F + 1, -2, y.x0 - 1, F + 4, 2, air);
  const px0 = y.x0 + 14, px1 = y.x0 + 36, pz0 = 4, pz1 = 18;
  yield* box(dim, px0, F - 7, pz0, px1, F - 7, pz1, "minecraft:sand");
  yield* walls(dim, px0, F - 6, pz0, px1, F, pz1, "minecraft:glass");
  yield* box(dim, px0 + 1, F - 6, pz0 + 1, px1 - 1, F, pz1 - 1, "minecraft:water");
  for (let x = y.x0 + 4; x < y.x1; x += 8) for (let z = y.z0 + 4; z < 0; z += 8) yield* box(dim, x, F, z, x, F, z, "minecraft:sea_lantern");
}

/** Chests round the lobby, emptied and filled again on every visit. */
export function stock(dim) {
  const spots = [];
  for (const z of [-8, 8]) for (let x = 1; x <= 7; x += 2) spots.push({ x, y: FLOOR + 1, z });
  for (let z = -6; z <= 6; z += 2) spots.push({ x: 1, y: FLOOR + 1, z });
  let at = 0; const missing = [];
  for (const [group, ids] of Object.entries(supplies())) {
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
          item.amount = group === "Food and lures" || /nugget|arrow|wool|ingot|redstone|firework|raw_|tantalum$/.test(id) ? item.maxAmount ?? 1 : 1;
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
const cmd = (dim, c) => { try { dim.runCommand(c); } catch (e) { warnOnce("zoo-area", e); } };
const SPOTS = (p) => ({ hall: { x: 4.5, y: FLOOR + 1, z: 0.5 }, yard: { x: p.yard.x0 + 3.5, y: FLOOR + 1, z: 0.5 } });

export function zooEnter(player, where = "hall", rebuild = false) {
  const dim = dimension();
  if (!dim) { say(player, "§cThe zoo needs Minecraft 26.50 or newer."); return false; }
  if (busy.has(player.id)) return false;
  const p = plan(), sig = signature(), oldMax = Number(world.getDynamicProperty(SIZE_KEY)) || 0;
  const fresh = rebuild || world.getDynamicProperty(BUILT_KEY) !== sig;
  if (!fresh && player.dimension.id === ZOO_ID) { player.teleport(SPOTS(p)[where], { dimension: dim }); return true; }
  busy.add(player.id);
  cmd(dim, `tickingarea remove ${AREA}`);
  cmd(dim, `tickingarea add -2 0 ${-HALF - 2} ${Math.max(p.maxX, oldMax) + 2} 0 ${HALF + 2} ${AREA}`);
  say(player, fresh ? "§7Building the zoo, this takes a moment..." : "§7Opening the zoo...");
  let tries = 0;
  const loaded = () => [-2, Math.floor(p.maxX / 2), Math.max(p.maxX, oldMax) + 2].every((x) => [-HALF - 2, HALF + 2].every((z) => { try { return !!dim.getBlock({ x, y: FLOOR, z }); } catch { return false; } }));
  const arrive = () => {
    try {
      stock(dim);
      player.teleport(SPOTS(p)[where], { dimension: dim });
      system.runTimeout(() => { try { populate(dim, p); } catch (e) { warnOnce("zoo-populate", e); } busy.delete(player.id); system.runTimeout(() => { if (player.dimension.id === ZOO_ID) report(player, dim, p); }, 60); }, 60);   // wait for the saved animals to load first
      say(player, "§a§oWelcome to the zoo. §r§7Animals along the hall, supplies here, the yard at the far end. Leave: Cheats > Zoo.");
    } catch (e) { busy.delete(player.id); warnOnce("zoo-arrive", e); }
  };
  const wait = () => {
    if (!loaded()) { if (++tries > 120) { busy.delete(player.id); say(player, "§cThe zoo did not load. Try again."); return; } system.runTimeout(wait, 5); return; }
    if (!fresh) { arrive(); return; }
    // inside already (a rebuild): step out of the way first
    if (player.dimension.id === ZOO_ID) { try { player.addEffect("slow_falling", 600, { showParticles: false }); player.addEffect("resistance", 600, { amplifier: 4, showParticles: false }); player.teleport({ x: 4.5, y: FLOOR + 30, z: 0.5 }, { dimension: dim }); } catch {} }
    system.runJob((function* () {
      try {
        for (const e of p.boxes) for (const m of dim.getEntities({ type: e.id, tags: [tagOf(e.id)] })) m.remove();
        yield* build(dim, p, oldMax);
        world.setDynamicProperty(BUILT_KEY, sig); world.setDynamicProperty(SIZE_KEY, p.maxX);
        arrive();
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
  if (!inside.length) { try { dim.runCommand(`tickingarea remove ${AREA}`); } catch {} return; }
  if (world.getDynamicProperty(BUILT_KEY) !== signature()) return;
  const p = plan();
  populate(dim, p, p.boxes.filter((e) => inside.some((q) => Math.abs((e.x0 + e.x1) / 2 - q.location.x) < 48)));
}
export const zooForget = (id) => busy.delete(id);
