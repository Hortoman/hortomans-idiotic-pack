// BOWELS (T55, his order 2026-12-31): everybody poops. Mobs leave a small poop, a medium turd or a giant shit, by how big they are; the player has a meter under the idiot meter: over 60 a crouch lets go, at 100 it goes by itself.
// The blocks: make_poop.py. What a piece does when thrown: poop.js. What mobs leave rots after a day, so that the land does not fill up; what a player leaves or places stays. NOT TESTED IN GAME.
import { world, system, BlockPermutation, ItemStack } from "@minecraft/server";
import { isZoo } from "./zoo_isles.js";
import { warnOnce } from "./util.js";
import { getCfg } from "./config.js";
import { addIdiot } from "./idiot.js";
import { size } from "./nailgun.js";
import { turdLives } from "./worm.js";
import { POOP } from "./poop.js";
import { stink, M as MUCK } from "./stink.js";
export const TURDS = { small: { id: "qol:poop_small", pieces: 1 }, medium: { id: "qol:poop_medium", pieces: 3 }, giant: { id: "qol:poop_giant", pieces: 10 } };
export const CAN = 60, MUST = 100, HOLD = 15;
const DAY = 24000, KEY = "qol:poop", KEPT = "qol:turds", OURS = /^qol:poop_(small|medium|giant)$/;
const valid = (e) => { try { return !!e && e.isValid !== false; } catch { return false; } };
const pick = (n) => Math.floor(Math.random() * n);

// ---- how big, and where
/** by the room its body takes: a chicken, a rabbit or a cat small; a pig, a cow, a zombie or a horse medium; an iron golem, a camel, a ravager and the great beasts giant */
export function turdOf(e) { const { half, tall } = size(e), v = 4 * half * half * tall; return v < 0.5 ? "small" : v < 4 ? "medium" : "giant"; }
const SOFT = /^minecraft:(short_grass|tall_grass|grass|fern|large_fern|snow_layer|deadbush|short_dry_grass|tall_dry_grass|leaf_litter)$/;
const free = (b) => !!b && (b.isAir || (!b.isLiquid && SOFT.test(b.typeId)));
const floor = (b) => !!b && !b.isAir && !b.isLiquid && !SOFT.test(b.typeId) && !OURS.test(b.typeId) && !/slab|stairs|fence|wall$|door|rail|carpet|torch|sign|farmland|portal|chest|button|lever|pressure_plate|flower|sapling|candle|_head$|_skull$/.test(b.typeId);
/** the block where it lands: straight down, at most 24 blocks, so what flies hits the ground too. Water, a hole or a full place: undefined */
function under(dim, x, y, z) {
  for (let k = 0; k <= 24; k++) { let b; try { b = dim.getBlock({ x, y: y - k, z }); } catch { return undefined; } if (!free(b)) return undefined; let g; try { g = dim.getBlock({ x, y: y - k - 1, z }); } catch { return undefined; } if (!free(g)) return floor(g) ? b : undefined; }
  return undefined;
}
function spot(dim, at, yaw) {
  const r = (yaw ?? 0) * Math.PI / 180, bx = Math.sin(r), bz = -Math.cos(r), y = Math.floor(at.y + 0.3);                       // behind it
  for (const [dx, dz] of [[bx, bz], [0, 0], [bz, -bx], [-bz, bx]]) { const b = under(dim, Math.floor(at.x + dx), y, Math.floor(at.z + dz)); if (b) return b; }
  return undefined;
}
/** Leaves one. Where no block can stand (water, stairs, the void) its pieces fall instead. Returns the block or undefined */
export function leave(dim, at, yaw, kind) {
  const t = TURDS[kind], b = spot(dim, at, yaw);
  try { dim.spawnParticle(kind === "small" ? "qol:muck" : "qol:muck_splat", { x: at.x, y: at.y + 0.3, z: at.z }); } catch { /* out of the loaded land */ }
  if (b) { try { b.setPermutation(BlockPermutation.resolve(t.id, { "qol:look": pick(3), "qol:turn": pick(4) })); turdLives(dim, b, kind); return b; } catch (e) { warnOnce("bowels-block", e); } }
  try { dim.spawnItem(new ItemStack(POOP, t.pieces), { x: at.x, y: at.y + 0.3, z: at.z }); } catch (e) { warnOnce("bowels-item", e); }
  return undefined;
}
export function fart(dim, at, big, pitch = 1, volume = 1) { try { dim.playSound(big ? "qol.fart_big" : "qol.fart", at, { volume, pitch: pitch * (0.9 + Math.random() * 0.2) }); } catch (e) { warnOnce("bowels-fart", e); } }

// ---- the mobs. What they leave is written down, so that it can rot, also after the world was closed
let turds, dirty = false;       // [{ d: dimension, x, y, z, t: world time it was left }]
function list() { if (!turds) { turds = []; try { const raw = world.getDynamicProperty(KEPT); if (typeof raw === "string") turds = JSON.parse(raw).map(([d, x, y, z, t]) => ({ d, x, y, z, t })); } catch (e) { warnOnce("bowels-read", e); } } return turds; }
function keep() { if (!dirty) return; dirty = false; try { world.setDynamicProperty(KEPT, JSON.stringify(list().map((q) => [q.d, q.x, q.y, q.z, q.t]))); } catch (e) { warnOnce("bowels-keep", e); } }
export const SCAN = 100, MEAN = 6000, NEAR = 32, MOST_NEAR = 12, MOST = 200;      // a look every 5 s; a mob goes about every 5 minutes; so many lie around one player, and in the whole world
const HOLDS_IT = { excludeFamilies: ["inanimate", "qol_still", "qol_thrown", "qol_humbaba", "qol_hydra", "qol_nyarlathotep", "qol_ares", "qol_nyarlathotep_worm", "qol_poop_worm"], excludeTypes: ["minecraft:player", "minecraft:item", "minecraft:armor_stand", "minecraft:npc"] };
export function mobsGo(player, rnd = Math.random) {
  const dim = player.dimension, l = player.location; if (isZoo(dim.id)) return 0;                                      // the museum stays clean
  let near = list().filter((q) => q.d === dim.id && Math.hypot(q.x - l.x, q.z - l.z) < NEAR + 8).length, n = 0;
  for (const e of dim.getEntities({ location: l, maxDistance: NEAR, ...HOLDS_IT })) {
    if (near >= MOST_NEAR || list().length >= MOST) break; if (rnd() >= SCAN / MEAN) continue;
    try {
      if (!e.getComponent("minecraft:health")) continue; const kind = turdOf(e), at = { ...e.location }; let yaw = 0; try { yaw = e.getRotation().y; } catch { /* it has no front */ }
      const b = leave(dim, at, yaw, kind); fart(dim, at, kind === "giant", kind === "small" ? 1.5 : 1, 0.7); n++;
      if (b) { list().push({ d: dim.id, x: b.x, y: b.y, z: b.z, t: world.getAbsoluteTime() }); near++; dirty = true; }
    } catch (err) { warnOnce("bowels-mob", err); }
  }
  return n;
}
export function rot() {
  const now = world.getAbsoluteTime(), all = list();
  for (let i = all.length - 1; i >= 0; i--) {
    const q = all[i]; if (now - q.t < DAY && now >= q.t) continue;
    let b; try { b = world.getDimension(q.d).getBlock({ x: q.x, y: q.y, z: q.z }); } catch { /* far away */ }
    if (!b) { if (all.length > MOST * 0.8) { all.splice(i, 1); dirty = true; } continue; }               // not loaded: it waits, unless too many wait
    if (OURS.test(b.typeId)) try { b.setType("minecraft:air"); } catch (e) { warnOnce("bowels-rot", e); } all.splice(i, 1); dirty = true;
  }
}
const drop = (d, p) => { const i = list().findIndex((q) => q.d === d && q.x === p.x && q.y === p.y && q.z === p.z); if (i >= 0) { list().splice(i, 1); dirty = true; } };

// ---- the player
const bellies = new Map();      // player -> { v: 0 to 100, down: tick he crouched and stood still, told }
const belly = (p) => { let b = bellies.get(p.id); if (!b) { let v = 0; try { v = Math.max(0, Math.min(MUST, Number(p.getDynamicProperty(KEY)) || 0)); } catch { /* new here */ } bellies.set(p.id, (b = { v, down: -1, told: v >= CAN ? 1 : 0 })); } return b; };
const save = (p, b) => { try { p.setDynamicProperty(KEY, Math.round(b.v * 10) / 10); } catch { /* he left */ } };
const mode = (p) => { try { return String(p.getGameMode()).toLowerCase(); } catch { return ""; } };
const say = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch { /* no screen */ } };
export const level = (p) => belly(p).v;
export function setLevel(p, v) { const b = belly(p); b.v = Math.max(0, Math.min(MUST - 0.1, v)); b.told = 0; save(p, b); }
/** a day fills it by itself; food does it sooner, bad food at once */
export const MEAL = { "minecraft:rotten_flesh": 25, "minecraft:spider_eye": 25, "minecraft:pufferfish": 40, "minecraft:poisonous_potato": 20, "minecraft:chicken": 20, "minecraft:milk_bucket": 25, "minecraft:mushroom_stew": 12, "minecraft:rabbit_stew": 14, "minecraft:suspicious_stew": 20, "minecraft:potion": 5, "minecraft:honey_bottle": 6 };
function ate(p, item) {
  if (p?.typeId !== "minecraft:player" || getCfg(p).poopMeter === false) return; let n = MEAL[item?.typeId];
  if (n === undefined) { try { const f = item?.getComponent("minecraft:food"); if (f) n = 3 + (f.nutrition ?? 4); } catch { /* not food */ } } if (!n) return;
  const b = belly(p); b.v = Math.min(MUST, b.v + n);
}
function go(p, b, accident) {
  const full = b.v; b.v = 0; b.told = 0; b.down = -2; save(p, b);
  const big = accident || full >= 85; let yaw = 0; try { yaw = p.getRotation().y; } catch { /* no matter */ }
  leave(p.dimension, p.location, yaw, big ? "giant" : "medium"); fart(p.dimension, p.location, big);
  if (accident) { stink(p, MUCK.accident); say(p, "§6You pooped yourself. §7Water washes it off"); try { addIdiot(p, 10, "pooped yourself"); } catch (e) { warnOnce("bowels-idiot", e); } } else say(p, "§aThat was needed.");
}
function playerTick(p, tick) {
  if (getCfg(p).poopMeter === false || mode(p) === "spectator") return; const b = belly(p); let hp = 1; try { hp = p.getComponent("minecraft:health")?.currentValue ?? 1; } catch { /* unknown */ } if (hp <= 0) return;
  b.v = Math.min(MUST, b.v + MUST / DAY); if (tick % 200 === 0) save(p, b);
  if (b.v >= MUST) { go(p, b, true); return; }
  if (b.v >= CAN && b.told < 1) { b.told = 1; say(p, "§6You could go now. §7Crouch and stand still for a moment"); }
  if (b.v >= 90 && b.told < 2) { b.told = 2; say(p, "§cYou really have to go!"); fart(p.dimension, p.location, false, 1.5, 0.4); }
  let quiet = false; try { const v = p.getVelocity(); quiet = p.isSneaking && Math.hypot(v.x, v.z) < 0.03 && p.isOnGround !== false && !p.getComponent("minecraft:riding"); } catch { /* no */ }
  if (!quiet) { b.down = -1; return; } if (b.down === -2) return;                                         // after going, stand up first
  if (b.down < 0) b.down = tick; else if (b.v >= CAN && tick - b.down >= HOLD) go(p, b, false);
}
/** the line under the idiot meter: ten cells, brown, yellow from the moment he may, red when it is urgent. "" when it is off */
export function poopLine(player, tick) {
  if (getCfg(player).poopMeter === false) return ""; if (mode(player) === "spectator") return "§7Poop meter: rests in Spectator";
  const v = belly(player).v, n = Math.min(10, Math.floor(v / 10)), col = v >= 90 ? (Math.floor(tick / 10) % 2 ? "§c" : "§4") : v >= CAN ? "§e" : "§6";
  return `§7Poop ${n ? `${col}${"█".repeat(n)}` : ""}${n < 10 ? `§8${"█".repeat(10 - n)}` : ""} §f${Math.floor(v)}`;
}
export function bowelsTick(tick, players) {
  for (const p of players) { try { playerTick(p, tick); if (tick % SCAN === 0 && getCfg(p).mobPoop !== false) mobsGo(p); } catch (e) { warnOnce("bowels-tick", e); } }
  if (tick % 600 === 0) { try { rot(); keep(); } catch (e) { warnOnce("bowels-rot-all", e); } }
}
export function initBowels() {
  world.afterEvents.itemCompleteUse.subscribe((e) => { try { ate(e.source, e.itemStack); } catch (err) { warnOnce("bowels-ate", err); } });
  // placed by hand: one of the three shapes, any way round; and it is his now, it does not rot
  world.afterEvents.playerPlaceBlock.subscribe((e) => { try { const b = e.block; if (!OURS.test(b?.typeId)) return; drop(b.dimension.id, b); b.setPermutation(BlockPermutation.resolve(b.typeId, { "qol:look": pick(3), "qol:turn": pick(4) })); } catch (err) { warnOnce("bowels-place", err); } });
  world.afterEvents.playerBreakBlock.subscribe((e) => { try { if (OURS.test(e.brokenBlockPermutation?.type?.id)) { drop(e.block.dimension.id, e.block); e.block.dimension.spawnParticle("qol:muck_splat", { x: e.block.x + 0.5, y: e.block.y + 0.3, z: e.block.z + 0.5 }); } } catch (err) { warnOnce("bowels-break", err); } });
}
export function bowelsForget(id) { bellies.delete(id); }
