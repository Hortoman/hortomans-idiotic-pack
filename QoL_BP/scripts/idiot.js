import { world, system, BlockPermutation } from "@minecraft/server";
import { getCfg } from "./config.js";
import { warnOnce } from "./util.js";
import { faithOn, getFaith } from "./faith.js";

// Idiot meter (Beta, 1.9.3; rules reworked 1.9.5). On by default; the only menu entry is the on / off toggle on the Beta page
// (`cfg.idiotMeter`; off = no points, no bar, no sign for that player). The score is 0..254 raw points kept per player in
// the dynamic property "qol:idiot". 25 points = one bar, 10 cells are drawn as a 20-column bar (one column per half cell). Going over 254 resets
// to 0 and puts a sign where the player stands (or died): "<name> became a total idiot right here", facing Mecca.
// Reaching 250+ flashes purple for 20 s, then stays purple until the reset; a reset inside the flash waits for the flash to
// end before the bar shows 0. The score decays by one bar per in-game day (never at 250+).
// Only SELF-INFLICTED things count (see the rules below). The bar is two rows under the HUD map text (hud.js calls
// meterLine / idiotDirty); idiot.js never imports hud.js.
//
// Raw points: half a heart = 2, a heart = 4 (damage x 2), death = 25 (a whole bar), baby / worthless animal = 1,
// killing a pet or tame = 4, a voluntary debuff (bad food, bad potion) = 4, weak furnace fuel = 1 per 20 items (see below).
const MAX = 254, FLASH_TICKS = 400, KEY = "qol:idiot";
const state = new Map(); // playerId -> { score, flashUntil, holdUntil, dirty, fx, hostileUntil, fuelCool, fuelCarry }

const st = (p) => {
  let s = state.get(p.id);
  if (!s) {
    let score = 0;
    try { score = Math.max(0, Math.min(MAX, Number(p.getDynamicProperty(KEY)) || 0)); } catch {}
    let prevDeath = null;
    try { const raw = p.getDynamicProperty("qol:idiotPrev"); if (typeof raw === "string") prevDeath = JSON.parse(raw); } catch {}
    s = { score, flashUntil: 0, holdUntil: 0, fxStart: -1e9, fxLevel: 0, dirty: true, fx: [], hostileUntil: 0, fuelCool: 0, fuelCarry: 0,
      msgs: [], cur: null, curUntil: 0, snap: {}, prevDeath, lastCause: null, spawnTick: -1e9, tele: -1e9, signAt: null, hitCool: 0 };
    state.set(p.id, s);
  }
  return s;
};
const active = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g !== "creative" && g !== "spectator" && getCfg(p).idiotMeter !== false; } catch { return false; } };
const save = (p, s) => { try { p.setDynamicProperty(KEY, s.score); } catch {} };
const savePrev = (p, s) => { try { p.setDynamicProperty("qol:idiotPrev", s.prevDeath ? JSON.stringify(s.prevDeath) : undefined); } catch {} };
const alive = (p) => { try { const h = p.getComponent("minecraft:health")?.currentValue; return h === undefined || h > 0; } catch { return true; } };
// "a wolf" -> "a dog", "an iron golem": names for the "idiot you ..." line
const nice = (id) => { const n = short(id).replace(/_/g, " "); return n === "wolf" ? "dog" : n === "zombie pigman" ? "zombified piglin" : n; };
const aan = (id) => { const n = nice(id); return `${/^[aeiou]/.test(n) ? "an" : "a"} ${n}`; };
const short = (id) => String(id ?? "").replace("minecraft:", "");

export function idiotForget(id) { state.delete(id); }
export function idiotDirty(id) { const s = state.get(id); if (!s || !s.dirty) return false; s.dirty = false; return true; }

// ---- Sign
const blockAt = (dim, x, y, z) => { try { return dim.getBlock({ x, y, z }); } catch { return undefined; } };
const replaceable = (b) => !!b && (b.isAir || (!b.isLiquid && /^minecraft:(short_grass|tall_grass|grass|fern|snow_layer|deadbush|vine)$/.test(b.typeId)));
const solid = (b) => !!b && !b.isAir && !b.isLiquid && (b.isSolid ?? true);

// Kaaba, 21.4225 N 39.8262 E, with degrees used as blocks: x = +39.83 (east), z = -21.42 (north is -z).
// The sign faces that spot (ground_sign_direction: 0 south, 4 west, 8 north, 12 east; yaw 0 = south, +90 = west).
export const MECCA = { x: 39.8262, z: -21.4225 };   // 2.1.14: also read by mecca.js (Hajj)
function towardMecca(pos) {
  const yaw = (Math.atan2(-(MECCA.x - (pos.x + 0.5)), MECCA.z - (pos.z + 0.5)) * 180) / Math.PI;
  return Math.round(((yaw % 360) + 360) % 360 / 22.5) & 15;
}

// Where the sign can go, best first: 1) free blocks with ground under them at or near the feet, 2) the nearest solid block
// straight below the feet, 3) over the void: a memorial bedrock block under the feet (closest free spot) with the sign on top.
// spawnSign tries them one after the other until a sign really stands there (1.9.12: it used to try only the first).
function signSpots(dim, at) {
  const bx = Math.floor(at.x), by = Math.floor(at.y), bz = Math.floor(at.z);
  const out = [];
  const ok = (x, y, z) => replaceable(blockAt(dim, x, y, z)) && solid(blockAt(dim, x, y - 1, z));
  const order = [[0, 0, 0]];
  for (let dy = 1; dy <= 6; dy++) order.push([0, -dy, 0]);
  for (let dy = 1; dy <= 2; dy++) order.push([0, dy, 0]);
  for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]]) for (const dy of [0, -1, 1]) order.push([dx, dy, dz]);
  for (const [dx, dy, dz] of order) if (ok(bx + dx, by + dy, bz + dz)) out.push({ sign: { x: bx + dx, y: by + dy, z: bz + dz } });
  let minY = -64;
  try { minY = dim.heightRange.min; } catch {}
  for (let y = by - 1; y >= minY; y--) {
    const b = blockAt(dim, bx, y, bz);
    if (!b) break; // not loaded
    if (solid(b) && replaceable(blockAt(dim, bx, y + 1, bz))) { out.push({ sign: { x: bx, y: y + 1, z: bz } }); break; }
  }
  if (out.length) return out.slice(0, 8);
  const free = (x, y, z) => { const b = blockAt(dim, x, y, z); return !!b && (b.isAir || b.isLiquid) && replaceable(blockAt(dim, x, y + 1, z)); };
  for (const [dx, dy, dz] of [[0, 0, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0], [0, -1, 0], [1, 0, 1], [-1, 0, -1], [1, 0, -1], [-1, 0, 1]]) {
    const x = bx + dx, y = by - 1 + dy, z = bz + dz;
    if (free(x, y, z)) out.push({ memorial: { x, y, z }, sign: { x, y: y + 1, z } });
  }
  return out.slice(0, 6);
}

function spawnSign(player, at) {
  try {
    const dim = player.dimension;
    for (const spot of signSpots(dim, at)) {
      try {
        if (spot.memorial) {
          const m = dim.getBlock(spot.memorial);
          if (m.isLiquid || !m.isAir) m.setType("minecraft:air");
          m.setType("minecraft:bedrock");
        }
        const block = dim.getBlock(spot.sign);
        const n = towardMecca(spot.sign);
        try { block.setPermutation(BlockPermutation.resolve("minecraft:standing_sign", { ground_sign_direction: n })); } catch { block.setType("minecraft:standing_sign"); }
        const now = dim.getBlock(spot.sign);
        if (!/sign/.test(now?.typeId ?? "sign")) continue; // did not stay: try the next spot
        now.getComponent("minecraft:sign")?.setText(`${player.name}\nbecame a total\nidiot right here`);
        try { st(player).signAt = { x: spot.sign.x, z: spot.sign.z, dim: dim.id }; } catch {}
        return;
      } catch (e) { warnOnce("idiot-sign-try", e); }
    }
  } catch (e) { warnOnce("idiot-sign", e); }
}

// Flash step for the on-screen face: 0..9 (0 = fully visible, fading), -1 = not showing. Ten steps of 8 ticks = 4 s.
export const FX_STEPS = 5, FX_STEP_TICKS = 16;
export function idiotFx(player, tick) {
  const s = state.get(player.id);
  if (!s) return -1;
  const k = Math.floor((tick - s.fxStart) / FX_STEP_TICKS);
  return k >= 0 && k < FX_STEPS ? k : -1;
}

// The level (1..10) whose dice-pip faces the flash shows; hud.js turns it into a zero-width colour-code token.
export function idiotFxLevel(id) { return state.get(id)?.fxLevel ?? 0; }
export function idiotScore(id) { return state.get(id)?.score ?? 0; }
// True while an "idiot you ..." line is queued or showing, so the mob HP bar leaves the action bar alone.
export function idiotMsgActive(id) { const s = state.get(id); return !!s && (s.msgs.length > 0 || (!!s.cur && system.currentTick < s.curUntil)); }

// ---- Points
// 2.5.0: callbacks told when a player reaches a new idiot level (idiots.js spawns an Idiot)
const levelListeners = [];
export function onIdiotLevel(fn) { levelListeners.push(fn); }
export function addIdiot(player, pts, reason, at) {
  if (!(pts > 0) || !active(player)) return;
  try { if (faithOn(getCfg(player)) && getFaith(player) === "atheist") pts *= 2; } catch (e) { warnOnce("idiot-x2", e); }   // 2.1.20 (M8): atheists get DOUBLE points (cosmetic, all points, religion switch on)
  const s = st(player), tick = system.currentTick;
  const before = s.score;
  s.score += pts;
  const levelUp = s.score >= 250 || Math.floor(s.score / 25) > Math.floor(before / 25);
  if (levelUp) s.fxLevel = Math.max(1, Math.min(10, Math.floor(Math.min(s.score, 250) / 25)));
  if (reason) { s.msgs.push(reason); if (s.msgs.length > 6) s.msgs.shift(); }
  if (s.score >= 250) {
    // The bar is full: a sign appears, the bar shows a flashing purple 10 for 20 s while nothing new is earned, then it starts again from 0.
    spawnSign(player, at ?? player.location);
    s.score = 0;
    s.flashUntil = tick + FLASH_TICKS;
    s.holdUntil = s.flashUntil;
  }
  s.dirty = true;
  if (levelUp) { s.fxStart = tick; for (const fn of levelListeners) { try { fn(player); } catch (e) { warnOnce("idiot-level-listener", e); } } } // a level was reached: the dice-face flash on screen (hud.js asks idiotFx)
  // The laugh plays on EVERY award (overlapping is fine), at a random pitch between 0.6 (deep) and 1.6 (squeaky) like vanilla sounds.
  try { player.playSound("qol.idiot_laugh", { volume: 1, pitch: 0.6 * Math.pow(1.6 / 0.6, Math.random()) }); } catch (e) { warnOnce("idiot-laugh", e); }
  save(player, s);
}

// What the player carried a moment ago (taken every second and on every hit, because a dead player's inventory is already gone).
const DIAMOND_GEAR = /^minecraft:diamond_(sword|pickaxe|axe|shovel|hoe|helmet|chestplate|leggings|boots|horse_armor|spear)$/;
const FOOD = /^minecraft:(bread|apple|golden_apple|enchanted_golden_apple|golden_carrot|carrot|baked_potato|cooked_\w+|beef|porkchop|mutton|chicken|rabbit|cod|salmon|cookie|pumpkin_pie|melon_slice|sweet_berries|glow_berries|mushroom_stew|beetroot|beetroot_soup|rabbit_stew|dried_kelp|honey_bottle)$/;
function snap(p) {
  try {
    const s = st(p);
    let diamonds = 0, totem = false, water = false, food = false;
    const look = (it, held) => {
      if (!it) return;
      const id = it.typeId;
      if (DIAMOND_GEAR.test(id)) diamonds += 1;
      else if (id === "minecraft:diamond" || /diamond_ore$/.test(id)) diamonds += it.amount;
      else if (id === "minecraft:diamond_block") diamonds += 9 * it.amount;
      if (id === "minecraft:totem_of_undying" && !held) totem = true;
      if (id === "minecraft:water_bucket") water = true;
      if (FOOD.test(id)) food = true;
    };
    const c = p.getComponent("minecraft:inventory")?.container;
    if (c) for (let i = 0; i < c.size; i++) look(c.getItem(i), i === p.selectedSlotIndex);
    const eq = p.getComponent("minecraft:equippable");
    if (eq) for (const slot of ["Head", "Chest", "Legs", "Feet"]) { try { look(eq.getEquipmentSlot(slot).getItem(), false); } catch {} }
    try { look(eq?.getEquipmentSlot("Offhand").getItem(), true); } catch {}
    s.snap = { diamonds, totem, water, food };
  } catch (e) { warnOnce("idiot-snap", e); }
}

// Dying is stupid; dying in a stupid way is stupider.
function onDeath(p, src) {
  const s = st(p), tick = system.currentTick, abs = world.getAbsoluteTime(), l = p.location;
  const cause = String(src?.cause ?? ""), sn = s.snap ?? {};
  addIdiot(p, 25, "died", l);
  const prev = s.prevDeath;
  if (prev && !prev.reached && abs - prev.at < 24000) addIdiot(p, 10, "died before reaching your death spot");
  if (cause && cause !== "none" && s.lastCause && s.lastCause.c === cause && abs - s.lastCause.at < 6000) addIdiot(p, 10, "died the same way twice");
  if (tick - s.spawnTick < 600) addIdiot(p, 10, "died right after respawning");
  const sa = s.signAt;
  if (sa && sa.dim === p.dimension.id && Math.abs(sa.x - l.x) <= 4 && Math.abs(sa.z - l.z) <= 4) addIdiot(p, 10, "died next to your own idiot sign");
  if (sn.totem) addIdiot(p, 10, "died with a totem in your bag");
  if (sn.water && ["fall", "lava", "fire", "fireTick"].includes(cause)) addIdiot(p, 10, "died with a water bucket in your bag");
  if (cause === "starve" && sn.food) addIdiot(p, 10, "starved with food in your bag");
  if (cause === "lava" && sn.diamonds > 0) addIdiot(p, Math.min(100, sn.diamonds), `took ${sn.diamonds} diamond${sn.diamonds === 1 ? "" : "s"} for a swim in lava`);
  if (tick - s.tele < 200 && ["void", "lava", "fall", "fire", "fireTick"].includes(cause)) addIdiot(p, 4, "teleported to your own death");
  s.lastCause = { c: cause, at: abs };
  s.prevDeath = { x: Math.floor(l.x), y: Math.floor(l.y), z: Math.floor(l.z), dim: p.dimension.id, at: abs, reached: false };
  savePrev(p, s);
}

// Damage that counts when nothing attacked you (you did it to yourself).
const HURT = new Set(["fall", "lava", "fire", "fireTick", "drowning", "contact", "suffocation", "magma", "freezing", "starve", "void", "flyIntoWall", "stalactite", "stalagmite", "campfire", "soulCampfire", "blockExplosion", "wither", "anvil", "fallingBlock", "fireworks"]);
const CAUSE_TEXT = { fall: "fell", lava: "swam in lava", fire: "set yourself on fire", fireTick: "burned yourself", drowning: "drowned", contact: "hugged something prickly", suffocation: "suffocated in a wall", magma: "walked on magma", freezing: "froze", starve: "starved", void: "fell into the void", flyIntoWall: "flew into a wall", stalactite: "got stabbed by dripstone", stalagmite: "got stabbed by dripstone", campfire: "sat in a campfire", soulCampfire: "sat in a campfire", blockExplosion: "blew yourself up", wither: "withered", anvil: "got hit by an anvil", fallingBlock: "got hit by a falling block", fireworks: "shot a firework at yourself", thorns: "hit something thorny", lightning: "got struck by lightning" };
// Mobs that only fight back when you bother them: being hurt by one means you aggravated it, so it counts. Monsters and
// players do not count (and for 5 s after one hurt you, fire / falls / etc. are blamed on it, not on you).
const DEFENSIVE = new Set(["wolf", "bee", "llama", "trader_llama", "goat", "piglin", "zombie_pigman", "zombified_piglin", "iron_golem", "polar_bear", "dolphin", "panda"]);
const BAD_FOOD = new Set(["minecraft:rotten_flesh", "minecraft:spider_eye", "minecraft:poisonous_potato", "minecraft:pufferfish"]);
const BAD_EFFECTS = ["poison", "weakness", "slowness", "mining_fatigue", "nausea", "blindness", "hunger", "wither", "levitation", "darkness"];
// Animals the game gives no loot and no XP for (killing one is pointless); babies are checked separately.
const NO_DROP = new Set(["bat", "allay", "camel", "sniffer"]);
// Furnace fuel at least as strong as charcoal (1600 ticks): coal, charcoal, coal block 16000, blaze rod 2400, lava bucket
// 20000, dried kelp block 4000. Anything else that fits the fuel slot is weaker (wood 300, sticks 100, boats 1200, ...).
const GOOD_FUEL = new Set(["minecraft:coal", "minecraft:charcoal", "minecraft:coal_block", "minecraft:blaze_rod", "minecraft:lava_bucket", "minecraft:dried_kelp_block"]);
const FURNACES = /^minecraft:(lit_)?(furnace|blast_furnace|smoker)$/;
const FUEL_COOLDOWN = 600; // 30 s between fuel awards, so taking the stack out and putting it back is not a farm

const watches = new Map(); // "dim,x,y,z" -> { until, last (typeId), count, player, block }

export function initIdiot() {
  world.afterEvents.entityHurt.subscribe((e) => {
    try {
      const p = e.hurtEntity;
      if (p?.typeId !== "minecraft:player" || !active(p)) return;
      const s = st(p), tick = system.currentTick;
      snap(p);
      const by = e.damageSource?.damagingEntity;
      const cause = String(e.damageSource?.cause ?? "");
      const pts = Math.min(50, Math.round(e.damage * 2));
      if (cause === "thorns" || cause === "lightning") { addIdiot(p, pts, CAUSE_TEXT[cause]); return; }
      if (by && by.hasTag?.("qol_event")) { addIdiot(p, pts, `got beaten up by ${aan(by.typeId === "minecraft:zombie" ? "chicken_jockey" : by.typeId)}`); return; } // event mobs: their hits ARE your fault
      if (by) {
        const t = short(by.typeId);
        if (by.id === p.id) addIdiot(p, pts, "shot yourself");
        else if (t === "tnt" || t === "tnt_minecart") addIdiot(p, pts, "blew yourself up with TNT");
        else if (DEFENSIVE.has(t)) addIdiot(p, pts, `angered ${aan(t)}`);
        else s.hostileUntil = tick + 100;
        return;
      }
      if (!HURT.has(cause) || tick < s.hostileUntil) return;
      addIdiot(p, pts, CAUSE_TEXT[cause] ?? cause);
    } catch (err) { warnOnce("idiot-hurt", err); }
  });

  world.afterEvents.entityHitEntity.subscribe((e) => {
    try {
      const p = e.damagingEntity, t = short(e.hitEntity?.typeId);
      if (p?.typeId !== "minecraft:player" || !/^(villager|villager_v2|wandering_trader)$/.test(t) || !active(p)) return;
      const s = st(p), tick = system.currentTick;
      if (tick < s.hitCool) return;
      s.hitCool = tick + 40;
      addIdiot(p, 2, `hit ${aan(t === "villager_v2" ? "villager" : t)}`);
    } catch (err) { warnOnce("idiot-hit", err); }
  });

  world.afterEvents.playerSpawn.subscribe((e) => { try { st(e.player).spawnTick = system.currentTick; } catch {} });
  world.afterEvents.itemUse.subscribe((e) => { try { if (e.itemStack?.typeId === "minecraft:ender_pearl") st(e.source).tele = system.currentTick; } catch {} });
  world.afterEvents.playerBreakBlock.subscribe((e) => {
    try {
      const before = e.itemStackBeforeBreak;
      if (!before || e.itemStackAfterBreak || !before.getComponent("minecraft:durability") || !active(e.player)) return;
      addIdiot(e.player, 2, `broke your ${nice(before.typeId)}`);
    } catch (err) { warnOnce("idiot-tool", err); }
  });

  world.afterEvents.entityDie.subscribe((e) => {
    try {
      const dead = e.deadEntity;
      if (dead?.typeId === "minecraft:player") { if (active(dead)) onDeath(dead, e.damageSource); return; }
      const killer = e.damageSource?.damagingEntity;
      if (killer?.typeId !== "minecraft:player") return;
      const t = short(dead.typeId);
      if (dead.hasTag?.("qol_event")) return; // event mobs are free to kill
      if (dead.hasComponent("minecraft:is_tamed")) { addIdiot(killer, 4, `killed ${aan(t)}`); return; }
      if (/^(villager|villager_v2|wandering_trader|iron_golem)$/.test(t)) { addIdiot(killer, 4, `killed ${aan(t === "villager_v2" ? "villager" : t)}`); return; }
      const monster = !!dead.getComponent("minecraft:type_family")?.hasTypeFamily("monster");
      if (!monster && dead.nameTag) { addIdiot(killer, 4, `killed ${dead.nameTag}`); return; }
      if (!monster && (dead.hasComponent("minecraft:is_baby") || NO_DROP.has(t))) addIdiot(killer, 1, dead.hasComponent("minecraft:is_baby") ? `killed a baby ${nice(t)}` : `killed ${aan(t)}`);
    } catch (err) { warnOnce("idiot-die", err); }
  });

  world.afterEvents.itemCompleteUse.subscribe((e) => {
    try {
      const p = e.source, id = e.itemStack?.typeId;
      if (!p || !id) return;
      if (id === "minecraft:chorus_fruit") st(p).tele = system.currentTick;
      if (BAD_FOOD.has(id)) addIdiot(p, 4, id === "minecraft:rotten_flesh" ? "ate rotten flesh" : `ate ${aan(id)}`);
      else if (id === "minecraft:potion") {
        const was = state.get(p.id)?.fx ?? [];
        system.runTimeout(() => {
          try { if (BAD_EFFECTS.some((n) => !was.includes(n) && p.getEffect(n))) addIdiot(p, 4, "drank a bad potion"); } catch {}
        }, 2);
      }
    } catch (err) { warnOnce("idiot-use", err); }
  });

  world.afterEvents.playerInteractWithBlock.subscribe((e) => {
    try {
      const b = e.block;
      if (!FURNACES.test(b.typeId) || !active(e.player)) return;
      const k = `${b.dimension.id},${b.x},${b.y},${b.z}`;
      const it = b.getComponent("minecraft:inventory")?.container?.getItem(1);
      // Fuel already there is not counted; only what gets added while it is watched (about a minute).
      watches.set(k, { until: system.currentTick + 1200, last: it?.typeId ?? null, count: it?.amount ?? 0, player: e.player, block: b });
    } catch (err) { warnOnce("idiot-furnace", err); }
  });
}

const showMsg = (p, s) => { try { p.onScreenDisplay.setActionBar(`§c§lidiot you §r§e${s.cur}`); } catch {} };

// Per-player tick: decay, furnace watches and effect snapshot (once a second) and the flash bookkeeping.
export function idiotTick(player, tick) {
  const s = state.get(player.id) ?? st(player);
  // Decay: one bar (25 points) per in-game day (24000 ticks). Nothing decays at 250+: purple stays until the reset.
  if (s.score > 0 && s.score < 250) {
    const before = Math.floor(s.score / 12.5);
    s.score = Math.max(0, s.score - 25 / 24000);
    if (s.score < 0.001) s.score = 0;
    if (Math.floor(s.score / 12.5) !== before || s.score === 0) s.dirty = true;
    if (tick % 200 === 0) save(player, s);
  }
  if (s.holdUntil && tick >= s.holdUntil) { s.holdUntil = 0; s.dirty = true; }
  // The "idiot you ..." lines: one at a time, shown after the respawn if you died.
  if (alive(player)) {
    if (s.cur && tick >= s.curUntil) s.cur = null;
    if (!s.cur && s.msgs.length) { s.cur = s.msgs.shift(); s.curUntil = tick + 50; showMsg(player, s); }
    else if (s.cur && tick % 20 === 0) showMsg(player, s);
  }
  if (s.flashUntil && tick >= s.flashUntil && s.score < 250) s.flashUntil = 0;
  if (tick % 20 !== 0) return;
  try { s.fx = BAD_EFFECTS.filter((n) => player.getEffect(n)); } catch {}
  if (alive(player)) {
    snap(player);
    const pd = s.prevDeath, l = player.location;
    if (pd && !pd.reached && pd.dim === player.dimension.id && Math.abs(l.x - (pd.x + 0.5)) <= 3 && Math.abs(l.z - (pd.z + 0.5)) <= 3 && Math.abs(l.y - pd.y) <= 4) { pd.reached = true; savePrev(player, s); }
  }
  if (!watches.size) return;
  for (const [k, w] of watches) {
    if (w.player.id !== player.id) continue;
    if (tick > w.until) { watches.delete(k); continue; }
    try {
      const it = w.block.getComponent("minecraft:inventory")?.container?.getItem(1);
      const now = it?.typeId ?? null, n = it?.amount ?? 0;
      const added = now && !GOOD_FUEL.has(now) ? (now === w.last ? n - w.count : n) : 0;
      w.last = now; w.count = n;
      if (added > 0 && tick >= s.fuelCool) {
        s.fuelCarry += added / 20; // 20 weak fuel items = 1 point, a full stack of 64 = 3
        const pts = Math.floor(s.fuelCarry);
        if (pts > 0) { s.fuelCarry -= pts; s.fuelCool = tick + FUEL_COOLDOWN; addIdiot(player, pts, "wasted junk fuel in a furnace"); }
      }
    } catch { watches.delete(k); }
  }
}

// The meter, or "" when it is hidden (score 0 and nothing holding): a label line plus a BAR two map rows tall and 20 cells
// wide, ONE full-block glyph per half cell, so it grows in half-cell steps (0.5, 1, 1.5 ... 10) as one piece. Since 1.9.12 the
// whole filled part has ONE colour, the colour of the level it shows (1-2 dark red, 3-4 red, 5-6 yellow, 7-8 green, 9 blue,
// 10 purple, flashing at the end), and the empty part is dark gray. hud.js draws it with its own labels (subtitle channel)
// that close the gaps between the glyphs; the text here is just the lines.
const BAR_ROWS = 2;
export const METER_LINES = 1 + BAR_ROWS;
export function meterBar(player, tick) {
  const cfg = getCfg(player);
  if (cfg.idiotMeter === false) return "";
  const s = state.get(player.id) ?? st(player);
  const holding = tick < s.holdUntil && s.score <= 0; // the flashing 10 only shows while nothing new was earned: stacking restarts at once
  const score = holding ? MAX : s.score;
  if (score <= 0) return "";
  const halves = Math.min(20, Math.floor(score / 12.5)); // half cells, 0..20
  const i = Math.min(10, Math.max(1, halves >> 1)); // the level colour: the whole level shown (half cells do not count yet), 1..10
  const flashing = tick < s.flashUntil || holding;
  const purple = flashing ? ((Math.floor(tick / 10) % 2) ? "§d" : "§5") : "§5";
  const col = i <= 2 ? "§4" : i <= 4 ? "§c" : i <= 6 ? "§e" : i <= 8 ? "§a" : i === 9 ? "§9" : purple;
  const row = halves > 0 ? `${col}${"█".repeat(halves)}${halves < 20 ? `§8${"█".repeat(20 - halves)}` : ""}` : `§8${"█".repeat(20)}`;
  return `§7Idiot meter\n${Array(BAR_ROWS).fill(row).join("\n")}`;
}
