import { world, system, ItemStack, BlockPermutation } from "@minecraft/server";
import { getCfg } from "./config.js";
import { isCreative, mainhandSlot, prettyName, warnOnce } from "./util.js";
import { damageTool, removeBlock } from "./harvest.js";
import { categories, tierNeeded, MAT_TIER } from "./autotool.js";
import { timed } from "./ruler.js";

// Area tools (setting "fillMode", off by default; 1.9.0 added till / plant / path / strip to the old fill + tunnel mode, no new
// setting). All of them work the same way, the selection is a box between two corners and a confirm click:
//   FILL / TUNNEL as below, plus (all crouched)
//   TILL    crouch-use a hoe on dirt / grass          PLANT  crouch-place a seed on farmland (wheat, carrots, potatoes,
//   PATH    crouch-use a shovel on grass / dirt              beetroot, melon, pumpkin, torchflower, pitcher pod)
//   STRIP   crouch-use an axe on a log / wood / stem   -> the box is processed gradually with the held tool or the seeds.
//
// Fill / tunnel mode: both halves work the same way:
//
//   FILL    1. crouch-place a block                       -> corner A (the block stays where you put it)
//           2. crouch-place the SAME block elsewhere       -> corner B, the box is outlined with particles
//           3. crouch-place once more next to the final block -> confirm
//   TUNNEL  1. crouch-break a block with any tool (pickaxe, shovel, axe, hoe, shears) -> corner A
//           2. crouch-break another one                      -> corner B, the box is outlined
//           3. crouch-break a block next to the final block  -> confirm
//
// Uncrouching, switching items, going too far away or waiting 45 s cancels the selection. The work is then
// done gradually: FILL builds bottom to top with blocks from your inventory (one item per block) and only
// replaces air, liquids and fragile plants; TUNNEL mines top to bottom with the tool you hold (durability,
// Fortune and Silk Touch apply), only mining blocks that tool is suited to, and leaves containers, unbreakable
// blocks and anything touching water or lava alone.
// With the setting on, every crouch-placed block or crouch-broken pick/shovel block is treated as a corner.
const MAX_AXIS = 32;
const MAX_VOLUME = 8192;
const RATE = 3;           // blocks per tick
const EXPIRE = 900;       // ticks until an unconfirmed selection times out
const RANGE = 64;         // selection is cancelled if you walk this far from corner A

const FRAGILE = /^(short_grass|tall_grass|grass|tallgrass|fern|large_fern|double_plant|dead_bush|deadbush|seagrass|kelp|poppy|dandelion|\w+_tulip|blue_orchid|allium|azure_bluet|cornflower|lily_of_the_valley|oxeye_daisy|rose_bush|peony|lilac|sunflower|wither_rose|torchflower|pitcher_plant|vine|snow_layer|fire|soul_fire|brown_mushroom|red_mushroom|glow_lichen|sculk_vein|hanging_roots|spore_blossom|waterlily|sweet_berry_bush|cave_vines\w*|weeping_vines\w*|twisting_vines\w*|nether_sprouts|crimson_roots|warped_roots|bush|firefly_bush|leaf_litter|wildflowers|pink_petals|yellow_flower|red_flower|sapling|\w+_sapling)$/;
// Blocks that need facing/state, hold items or aren't plain building blocks can't be fill material.
const DENY = /(door|bed$|chest|barrel|shulker|sign|banner|stairs|slab|trapdoor|button|lever|torch|ladder|rail|pressure_plate|fence|_wall$|glass_pane|iron_bars|candle|_head$|skull|flower_pot|cake|anvil|furnace|smoker|crafting|command_block|redstone|piston|dispenser|dropper|hopper|observer|repeater|comparator|lantern|chain|carpet|lectern|bell|campfire|enchanting|brewing|cauldron|jukebox|note_block|spawner|portal|end_gate|tnt|farmland|sapling|flower|grass$|vine|fire|water|lava|air)/;
// Never tunnelled.
const NOMINE = /(bedrock|barrier|command_block|structure_block|structure_void|jigsaw|end_portal|end_gateway|reinforced_deepslate|light_block|border_block|^allow$|^deny$|spawner|^portal$)/;
const CONTAINER = /(chest|barrel|shulker_box|furnace|smoker|hopper|dispenser|dropper|crafter|brewing_stand|lectern|jukebox|decorated_pot|chiseled_bookshelf|beacon)/;
// Every mining tool can tunnel (1.8.10): pickaxe, shovel, axe (wood), hoe (leaves, hay...) and shears (wool...).
// Returns { mat, kind } or undefined.
function toolOf(id) {
  const m = /^minecraft:(\w+)_(pickaxe|shovel|axe|hoe)$/.exec(id);
  if (m) return { mat: m[1], kind: m[2] };
  return id === "minecraft:shears" ? { mat: "wooden", kind: "shears" } : undefined;
}

// What each tool does to a block. ok(block, dim) = it can be done here, done(block) = it already was (the vanilla click
// that marks corner A has already changed that block). `say` = word for messages.
const aboveAir = (dim, b) => { try { return !!dim.getBlock({ x: b.x, y: b.y + 1, z: b.z })?.isAir; } catch { return false; } };
const USE = {
  till: { say: "Till", ing: "Tilling", past: "tilled", ok: (b, dim) => /^(dirt|grass_block|dirt_path)$/.test(short(b.typeId)) && aboveAir(dim, b), done: (b) => short(b.typeId) === "farmland", apply: (b) => b.setType("minecraft:farmland") },
  path: { say: "Path", ing: "Making path", past: "turned into path", ok: (b, dim) => /^(grass_block|dirt|podzol|mycelium|coarse_dirt|rooted_dirt)$/.test(short(b.typeId)) && aboveAir(dim, b), done: (b) => short(b.typeId) === "dirt_path" || short(b.typeId) === "grass_path", apply: (b) => b.setType("minecraft:dirt_path") },
  strip: { say: "Strip", ing: "Stripping", past: "stripped", ok: (b) => /^\w+_(log|wood|stem|hyphae)$/.test(short(b.typeId)) && !short(b.typeId).startsWith("stripped_"), done: (b) => short(b.typeId).startsWith("stripped_"),
    apply: (b) => { const id = `minecraft:stripped_${short(b.typeId)}`; try { b.setPermutation(BlockPermutation.resolve(id, b.permutation.getAllStates())); } catch { b.setType(id); } } },
};
const TOOL_MODE = { hoe: "till", shovel: "path", axe: "strip" };
// Crop block -> the item that plants it.
const CROPS = { wheat: "wheat_seeds", beetroot: "beetroot_seeds", carrots: "carrot", potatoes: "potato", melon_stem: "melon_seeds", pumpkin_stem: "pumpkin_seeds", torchflower_crop: "torchflower_seeds", pitcher_crop: "pitcher_pod" };
const canPlant = (b, dim) => {
  try { return !!b && b.isAir && short(dim.getBlock({ x: b.x, y: b.y - 1, z: b.z })?.typeId ?? "") === "farmland"; } catch { return false; }
};

const sel = new Map();  // playerId -> selection
const jobs = new Map(); // playerId -> running job

const short = (id) => id.replace("minecraft:", "");
const isReplaceable = (b) => !!b && (b.isAir || b.isLiquid || FRAGILE.test(short(b.typeId)));
const allowed = (perm) => !DENY.test(short(perm.type.id));
const adjacent = (p, q) => Math.abs(p.x - q.x) + Math.abs(p.y - q.y) + Math.abs(p.z - q.z) === 1;
const say = (player, msg) => { try { player.onScreenDisplay.setActionBar(msg); } catch {} };

function canMine(b, kind, tier) {
  if (!b || b.isAir || b.isLiquid) return false;
  const id = short(b.typeId);
  if (NOMINE.test(id) || CONTAINER.test(id)) return false;
  if (!categories(b).has(kind)) return false;
  return kind !== "pickaxe" || tierNeeded(b.typeId) <= tier;
}

function nearLiquid(dim, c) {
  for (const [dx, dy, dz] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) {
    try { if (dim.getBlock({ x: c.x + dx, y: c.y + dy, z: c.z + dz })?.isLiquid) return true; } catch {}
  }
  return false;
}

function count(player, itemId) {
  const c = player.getComponent("minecraft:inventory").container;
  let n = 0;
  for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (it && it.typeId === itemId) n += it.amount; }
  return n;
}

function consume(player, itemId) {
  const c = player.getComponent("minecraft:inventory").container;
  for (let i = 0; i < c.size; i++) {
    const it = c.getItem(i);
    if (it && it.typeId === itemId) {
      if (it.amount > 1) { it.amount -= 1; c.setItem(i, it); } else c.setItem(i, undefined);
      return true;
    }
  }
  return false;
}

function cancel(player, why) {
  sel.delete(player.id);
  say(player, `§7${why === undefined ? "Cancelled" : `Cancelled: ${why}`}`);
}

// The cells to work on for the box between corners a and b (inclusive).
function plan(s, b, max) {
  const a = s.a, dim = s.dim;
  const lo = { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), z: Math.min(a.z, b.z) };
  const hi = { x: Math.max(a.x, b.x), y: Math.max(a.y, b.y), z: Math.max(a.z, b.z) };
  const dx = hi.x - lo.x + 1, dy = hi.y - lo.y + 1, dz = hi.z - lo.z + 1;
  if (dx > MAX_AXIS || dy > MAX_AXIS || dz > MAX_AXIS || dx * dy * dz > MAX_VOLUME) {
    return { ok: false, why: `box too big (max ${MAX_AXIS} per side)` };
  }
  const mine = s.mode === "mine";
  const rule = USE[s.mode];
  const cells = [];
  let skipped = 0;
  for (let y = lo.y; y <= hi.y; y++) for (let x = lo.x; x <= hi.x; x++) for (let z = lo.z; z <= hi.z; z++) {
    let blk;
    try { blk = dim.getBlock({ x, y, z }); } catch { continue; }
    if (!blk) continue;
    if (mine) {
      if (canMine(blk, s.kind, s.tier)) cells.push({ x, y, z });
      else if (!blk.isAir && !blk.isLiquid) skipped++;
    } else if (rule) {
      if (rule.ok(blk, dim)) cells.push({ x, y, z });
    } else if (s.mode === "plant") {
      if (canPlant(blk, dim)) cells.push({ x, y, z });
    } else if (isReplaceable(blk)) cells.push({ x, y, z });
  }
  if (!cells.length) return { ok: false, why: mine ? "nothing in that box suits this tool" : rule ? `nothing in that box can be ${rule.past}` : s.mode === "plant" ? "no free farmland in that box" : "nothing in that box can be filled" };
  if (cells.length > max) return { ok: false, why: `${cells.length} blocks is over your limit of ${max}` };
  if (mine) cells.reverse(); // top to bottom
  return { ok: true, cells, lo, hi, skipped };
}

// Outline of the box, drawn for the selecting player only.
function outline(player, lo, hi) {
  const x0 = lo.x, y0 = lo.y, z0 = lo.z, x1 = hi.x + 1, y1 = hi.y + 1, z1 = hi.z + 1;
  const len = (x1 - x0 + y1 - y0 + z1 - z0) * 4;
  const step = len > 240 ? 2 : 1;
  const dot = (x, y, z) => { try { player.spawnParticle("minecraft:villager_happy", { x, y, z }); } catch {} };
  for (let x = x0; x <= x1; x += step) for (const y of [y0, y1]) for (const z of [z0, z1]) dot(x, y, z);
  for (let y = y0; y <= y1; y += step) for (const x of [x0, x1]) for (const z of [z0, z1]) dot(x, y, z);
  for (let z = z0; z <= z1; z += step) for (const x of [x0, x1]) for (const y of [y0, y1]) dot(x, y, z);
}

function startJob(player, s) {
  jobs.set(player.id, { player, mode: s.mode, dim: s.dim, itemId: s.itemId, perm: s.perm, cropId: s.cropId, cells: s.cells, i: 0, done: 0, kept: 0, skipped: s.skipped ?? 0, hint: 0 });
  say(player, `§a${s.mode === "mine" ? "Tunnelling" : USE[s.mode]?.ing ?? (s.mode === "plant" ? "Planting" : "Filling")} ${s.cells.length} blocks...`);
}

function finish(player, job, why) {
  jobs.delete(player.id);
  if (why) { say(player, why); return; }
  if (USE[job.mode]) { say(player, `§a${USE[job.mode].say} done: §f${job.done} §ablocks ${USE[job.mode].past}`); return; }
  say(player, job.mode === "mine"
    ? `§aTunnel done: §f${job.done} §ablocks mined${job.kept ? ` §7(${job.kept} next to liquid left alone)` : ""}`
    : job.mode === "plant" ? `§aPlanting done: §f${job.done} §aof ${prettyName(job.itemId)}` : `§aFill done: §f${job.done} §ablocks of ${prettyName(job.itemId)}`);
}

function stepJob(job) {
  const { player, dim } = job;
  const creative = isCreative(player);
  const feet = { x: Math.floor(player.location.x), y: Math.floor(player.location.y), z: Math.floor(player.location.z) };
  const mine = job.mode === "mine";
  const rule = USE[job.mode];
  const cfg = getCfg(player);
  if (mine || rule) {
    // The held tool does the work, so it has to stay in hand.
    if (mainhandSlot(player)?.getItem()?.typeId !== job.itemId) {
      if (system.currentTick - job.hint > 40) { job.hint = system.currentTick; say(player, `§e${mine ? "Tunnel" : rule.say} paused: hold your ${prettyName(job.itemId)}`); }
      return;
    }
  }
  const tool = mine ? toolOf(job.itemId) : undefined;
  let n = 0;
  while (job.i < job.cells.length && n < RATE) {
    const c = job.cells[job.i];
    let blk;
    try { blk = dim.getBlock(c); } catch { blk = undefined; }
    if (!blk) { job.i++; continue; } // unloaded
    if (mine) {
      if (!canMine(blk, tool.kind, MAT_TIER[tool.mat] ?? 0)) { job.i++; continue; }
      if (nearLiquid(dim, c)) { job.kept++; job.i++; continue; }
      if (!creative && !damageTool(player)) { finish(player, job, `§cTunnel stopped: tool almost broken (${job.done} mined)`); return; }
      removeBlock(player, dim, c, cfg, creative);
      job.done++; n++; job.i++;
    } else if (rule) {
      if (!rule.ok(blk, dim)) { job.i++; continue; }
      if (!creative && !damageTool(player)) { finish(player, job, `§c${rule.say} stopped: tool almost broken (${job.done} done)`); return; }
      try { rule.apply(blk); job.done++; n++; } catch {}
      job.i++;
    } else if (job.mode === "plant") {
      if (!canPlant(blk, dim)) { job.i++; continue; }
      if (!creative && !consume(player, job.itemId)) { finish(player, job, `§cPlanting stopped: out of ${prettyName(job.itemId)} (${job.done} planted)`); return; }
      try { blk.setType(job.cropId); job.done++; n++; } catch {}
      job.i++;
    } else {
      if (!isReplaceable(blk)) { job.i++; continue; } // no longer free
      if (c.x === feet.x && c.z === feet.z && (c.y === feet.y || c.y === feet.y + 1)) { job.i++; continue; } // not inside you
      if (!creative && !consume(player, job.itemId)) { finish(player, job, `§cFill stopped: out of ${prettyName(job.itemId)} (${job.done} placed)`); return; }
      try { blk.setPermutation(job.perm); job.done++; n++; } catch {}
      job.i++;
    }
  }
  if (n > 0 && job.done % 9 < RATE) { try { player.playSound(mine ? "dig.stone" : rule ? "dig.grass" : "use.stone", { volume: 0.5 }); } catch {} }
  if (job.i >= job.cells.length) finish(player, job);
}

// Shared corner logic for both modes. `loc` is the block just placed / broken.
function corner(player, s, loc, cfg) {
  if (s.phase === 1) {
    const p = plan(s, loc, cfg.fillMax ?? 256);
    if (!p.ok) { cancel(player, p.why); return; }
    Object.assign(s, { phase: 2, b: { ...loc }, cells: p.cells, lo: p.lo, hi: p.hi, skipped: p.skipped, expire: system.currentTick + EXPIRE });
    const mine = s.mode === "mine", rule = USE[s.mode];
    const extra = mine ? (p.skipped ? ` (${p.skipped} can't be mined with this tool)` : "") : rule ? "" : ` (${isCreative(player) ? "creative" : `you have ${count(player, s.itemId)}`})`;
    const name = mine ? "Tunnel" : rule ? rule.say : s.mode === "plant" ? "Plant" : "Fill";
    say(player, `§a${name}: §f${p.cells.length} §ablocks${extra}. §7${mine ? "Crouch-break" : rule ? "Crouch-use" : "Crouch-place"} next to the last block to confirm, uncrouch to cancel.`);
    return;
  }
  return "confirm";
}

export function initFill() {
  // ---- FILL: crouch-place ----
  world.afterEvents.playerPlaceBlock.subscribe((e) => {
    try {
      const player = e.player;
      const cfg = getCfg(player);
      if (!cfg.fillMode || !player.isSneaking || jobs.has(player.id)) return;
      const block = e.block;
      const loc = block.location;
      const perm = block.permutation;
      const seed = CROPS[short(perm.type.id)]; // planting a seed marks a PLANT box, any other block a FILL box
      const mode = seed ? "plant" : "fill";
      const itemId = seed ?? block.getItemStack?.(1)?.typeId ?? perm.type.id;
      let s = sel.get(player.id);

      if (!s) {
        if (!seed && !allowed(perm)) return; // an ordinary placement, not a fill corner
        sel.set(player.id, { player, mode, phase: 1, itemId, cropId: perm.type.id, perm, a: { ...loc }, dim: block.dimension, expire: system.currentTick + EXPIRE, empty: 0 });
        say(player, `§a${seed ? "Plant" : "Fill"}: corner A set. §7Crouch-place the same ${seed ? "seed" : "block"} for corner B.`);
        return;
      }
      if (s.mode !== mode) return;
      if (itemId !== s.itemId || block.dimension.id !== s.dim.id) { cancel(player, "different block"); return; }
      if (corner(player, s, loc, cfg) !== "confirm") return;

      // Phase 2: a placement next to corner B confirms; anywhere else cancels.
      if (adjacent(loc, s.b)) {
        try { block.setType("minecraft:air"); } catch {}
        if (!isCreative(player)) { try { player.getComponent("minecraft:inventory").container.addItem(new ItemStack(itemId, 1)); } catch {} }
        sel.delete(player.id);
        startJob(player, s);
      } else cancel(player, "confirm by placing next to the last block");
    } catch (err) { warnOnce("fill", err); }
  });

  // ---- TILL / PATH / STRIP: crouch-use a hoe / shovel / axe ----
  world.afterEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      if (e.isFirstEvent === false) return;
      const player = e.player;
      const cfg = getCfg(player);
      if (!cfg.fillMode || !player.isSneaking || jobs.has(player.id)) return;
      const toolId = e.itemStack?.typeId ?? "";
      const m = /^minecraft:\w+_(hoe|shovel|axe)$/.exec(toolId);
      if (!m) return;
      const mode = TOOL_MODE[m[1]];
      const rule = USE[mode];
      const block = e.block;
      const loc = block.location;
      let s = sel.get(player.id);

      if (!s) {
        // The vanilla click has usually changed this block already, so "already done" counts as well.
        if (!rule.ok(block, block.dimension) && !rule.done(block)) return; // an ordinary click, not a corner
        sel.set(player.id, { player, mode, phase: 1, itemId: toolId, a: { ...loc }, dim: block.dimension, expire: system.currentTick + EXPIRE, empty: 0 });
        say(player, `§a${rule.say}: corner A set. §7Crouch-use the same tool for corner B.`);
        return;
      }
      if (s.mode !== mode) return;
      if (toolId !== s.itemId || block.dimension.id !== s.dim.id) { cancel(player, "different tool"); return; }
      if (corner(player, s, loc, cfg) !== "confirm") return;
      if (adjacent(loc, s.b)) {
        sel.delete(player.id);
        startJob(player, s);
      } else cancel(player, "confirm by using it next to the last block");
    } catch (err) { warnOnce("area-use", err); }
  });

  // ---- TUNNEL: crouch-break with any tool ----
  world.afterEvents.playerBreakBlock.subscribe((e) => {
    try {
      const player = e.player;
      const cfg = getCfg(player);
      if (!cfg.fillMode || !player.isSneaking || jobs.has(player.id)) return;
      const toolId = e.itemStackBeforeBreak?.typeId ?? "";
      const tool = toolOf(toolId);
      if (!tool) return;
      const loc = e.block.location;
      let s = sel.get(player.id);

      if (!s) {
        sel.set(player.id, { player, mode: "mine", phase: 1, itemId: toolId, kind: tool.kind, tier: MAT_TIER[tool.mat] ?? 0, a: { ...loc }, dim: e.block.dimension, expire: system.currentTick + EXPIRE, empty: 0 });
        say(player, "§aTunnel: corner A set. §7Crouch-break another block for corner B.");
        return;
      }
      if (s.mode !== "mine") return;
      if (toolId !== s.itemId || e.block.dimension.id !== s.dim.id) { cancel(player, "different tool"); return; }
      if (corner(player, s, loc, cfg) !== "confirm") return;

      // Phase 2: breaking a block next to corner B confirms; anywhere else cancels.
      if (adjacent(loc, s.b)) {
        sel.delete(player.id);
        startJob(player, s);
      } else cancel(player, "confirm by breaking next to the last block");
    } catch (err) { warnOnce("tunnel", err); }
  });

  system.runInterval(timed("fill", () => {
    const now = system.currentTick;
    for (const [id, s] of sel) {
      try {
        const player = s.player;
        const held = mainhandSlot(player)?.getItem();
        if (!player.isSneaking) { cancel(player, "you uncrouched"); continue; }
        if (now > s.expire) { cancel(player, "timed out"); continue; }
        if (player.dimension.id !== s.dim.id || Math.hypot(player.location.x - s.a.x, player.location.z - s.a.z) > RANGE) { cancel(player, "too far away"); continue; }
        if (held) { s.empty = 0; if (held.typeId !== s.itemId) { cancel(player, "you switched items"); continue; } }
        else if (++s.empty > 10) { cancel(player, "you switched items"); continue; } // grace period so auto refill can swap stacks
        if (s.phase === 2 && now % 10 === 0) outline(player, s.lo, s.hi);
      } catch { sel.delete(id); }
    }
    for (const [id, job] of jobs) {
      try { stepJob(job); } catch (err) { jobs.delete(id); warnOnce("fill-job", err); }
    }
  }), 1);
}

export function fillForget(id) { sel.delete(id); jobs.delete(id); }
