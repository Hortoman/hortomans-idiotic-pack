// FOR CLAUDE (any instance): read ../HANDOFF.md before changing anything here, run ../handoff_check.py, and update both before handing the files back.
// DAILY EVENTS (2.1.5). A week is 7 Minecraft days (index = effective day % 7, Sunday = 0). The calendar (2.1.9: Fuck You Day moved Sunday -> Monday for the religion project):
//   Sunday - | Monday FUCK YOU DAY (monsters ignore the sun) | Tuesday DIMENSIONAL SHIFT | Wednesday - | Thursday DOUBLE MONSTER DAY | Friday - | Saturday SABBATH
// FAITH DAYS (2.1.9, micropatch M2; docs/RELIGION.md): `FAITH_EVENTS` says which faith owns which weekday + window (Sun Holy Sunday, Wed Science Day, Fri Jumu'ah, Sat Sabbath, Sat night Black Sabbath).
//   `faithDayActive(player, faith)` answers "is THIS player's faith day running now" (false while `cfg.faith` is off). Only the Sabbath has gameplay so far, and it belongs to the RELIGION
//   system only (user, 2.1.10): with `cfg.faith` OFF there is no Sabbath for anybody (no song, no banner, no rules); with it ON only Jewish players have it (others get a normal Saturday).
// STATELESS: the active event is a function of the world's day number and the time of day, so logging off and on changes nothing (the game keeps the
// day count). The sunlit WINDOW is tick 23000 (the undead start to burn; also close to where waking up from sleep lands) to 12542 (dusk): the effective day
// is `getDay() + (time >= 23000 ? 1 : 0)` so the window that starts before midnight already belongs to the new day. Outside the window no daily event runs.
// A daily event can be forbidden (world property `qol:dayOff`) and forced from the menu (`triggerDaily`: it runs for 12000 ticks).
//   FUCK YOU DAY: every undead gets fire resistance (refreshed) and is put out, so nothing burns in the sun.
//   DOUBLE MONSTER DAY: every natural monster spawn gets an exact twin beside it (type + baby state; the twin is tagged `qol_twin`, never doubled again).
//   DIMENSIONAL SHIFT: global mob griefing OFF for the day (restored after), overworld monsters become nether monsters (spawns and the ones already there),
//     nether monsters also spawn by script; all tagged `qol_shift` and removed when the window ends.
//   SABBATH: the song plays non-stop; any WORK is cancelled, tells the player, and costs 1 idiot point (rate limited): breaking blocks, building, plowing,
//     sowing, kindling fire, pouring buckets, workstations, redstone, writing on signs, shearing / milking, fishing. Creative players are exempt.
import { world, system, BlockTypes } from "@minecraft/server";
import { addIdiot } from "./idiot.js";
import { showBanner } from "./events.js";
import { warnOnce } from "./util.js";
import { getCfg } from "./config.js";
import { faithOn, getFaith, onFaithChange, setFaithDayCheck } from "./faith.js";
import { timed } from "./ruler.js";

export const SUN_START = 23000, SUN_END = 12542;
export const WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
// kind = banner picture (hud_gen.py BANNERS)
export const DAILY = {
  fuck_you_day: { title: "Fuck You Day", weekday: 1, kind: 1, announce: "§c§lFUCK YOU DAY.§r §7The sun looks away today. So do the dead.", note: "Monsters ignore the sun until sunset" },
  dimensional_shift: { title: "Dimensional Shift", weekday: 2, kind: 3, announce: "§d§lDIMENSIONAL SHIFT.§r §7Something thin has torn. Things from below walk in the light.", note: "Nether monsters take over, mob griefing off" },
  double_monster_day: { title: "Double Monster Day", weekday: 4, kind: 2, announce: "§5§lDOUBLE MONSTER DAY.§r §7Nothing walks alone today.", note: "Every monster spawn gets a twin" },
  sabbath: { title: "Sabbath", faith: "jewish", weekday: 6, kind: 4, announce: "§9§lSABBATH.§r §7The seventh day. Rest... or be counted.", note: "No work: forbidden actions cost an idiot point" },
};
export const DAILY_IDS = Object.keys(DAILY).sort((a, b) => DAILY[a].weekday - DAILY[b].weekday);
export const WORLD_DAILY_IDS = DAILY_IDS.filter((id) => !DAILY[id].faith);   // the events for everybody; the others belong to a faith (menu: Events > Religion days)
// Faith days (M2). window: "sun" = the sunlit window 23000..12542, "night" = the dark window 12542..23000 of the same weekday. Only `sabbath` is wired to gameplay so far.
export const FAITH_EVENTS = [
  // kind = banner picture (hud_gen.py BANNERS, 2.1.24); the Sabbath is announced by the DAILY path above (kind 4), the others by `announceFaith`
  { id: "holy_sunday", title: "Holy Sunday", faith: "christian", weekday: 0, window: "sun", kind: 6, announce: "§6§lHOLY SUNDAY.§r §7The air is gentle today. Someone is listening." },
  { id: "science_day", title: "Science Day", faith: "atheist", weekday: 3, window: "sun", kind: 5, announce: "§b§lSCIENCE DAY.§r §7Today the world holds still long enough to be measured." },
  { id: "jumuah", title: "Jumu'ah", faith: "muslim", weekday: 5, window: "sun", kind: 7, announce: "§a§lJUMU'AH.§r §7The Friday prayer. Hunger is only a thought today." },
  { id: "sabbath", title: "Sabbath", faith: "jewish", weekday: 6, window: "sun" },
  { id: "black_sabbath", title: "Black Sabbath", faith: "satanist", weekday: 6, window: "night", kind: 8, announce: "§5§lBLACK SABBATH.§r §7The night belongs to Him. Do not sleep." },
];
const TRACK = "music.qol.hava_nagila", TRACK_KEY = "qol.hava_nagila", TRACK_TICKS = 3300;   // the song is 165 s
const TAGS = { twin: "qol_twin", shift: "qol_shift", event: "qol_event" };

// ---------- the calendar ----------
const dayNow = () => { try { if (typeof world.getDay === "function") return world.getDay(); } catch {} return Math.floor(system.currentTick / 24000); };
const todNow = () => { try { return world.getTimeOfDay(); } catch { return 6000; } };
const absNow = () => { try { return world.getAbsoluteTime(); } catch { return system.currentTick; } };
export const inWindow = (t) => t >= SUN_START || t < SUN_END;
export const effectiveDay = (day = dayNow(), t = todNow()) => day + (t >= SUN_START ? 1 : 0);
export const weekdayOf = (day = dayNow(), t = todNow()) => ((effectiveDay(day, t) % 7) + 7) % 7;
export const calendarId = (weekday) => DAILY_IDS.find((id) => DAILY[id].weekday === weekday) ?? null;
// world-wide switches and the menu's "Trigger now"
const dayOff = () => { try { const r = world.getDynamicProperty("qol:dayOff"); return typeof r === "string" ? JSON.parse(r) : {}; } catch { return {}; } };
export const dailyAllowed = (id) => !dayOff()[id];
export function setDailyAllowed(id, on) { try { const o = dayOff(); if (on) delete o[id]; else o[id] = true; world.setDynamicProperty("qol:dayOff", JSON.stringify(o)); } catch (e) { warnOnce("day-off", e); } }
let forced = null;   // { id, until }
export function triggerDaily(id) { if (!DAILY[id]) return false; forced = { id, until: absNow() + 12000 }; return true; }
export function currentDaily() {
  if (forced) { if (absNow() < forced.until) return forced.id; forced = null; }
  const t = todNow();
  if (!inWindow(t)) return null;
  const id = calendarId(weekdayOf(dayNow(), t));
  return id && dailyAllowed(id) ? id : null;
}
// Is this faith event running right now (weekday + window + not switched off for the world)? Pure calendar: no player involved.
export function faithRowActive(row, day = dayNow(), t = todNow()) {
  if (!row || !dailyAllowed(row.id)) return false;
  return weekdayOf(day, t) === row.weekday && (row.window === "night" ? !inWindow(t) : inWindow(t));
}
// Contract (docs/RELIGION.md): is `faith`'s day running for THIS player? False while cfg.faith is off or when the player is not of that faith.
export function faithDayActive(player, faith) {
  try {
    if (!faithOn(getCfg(player)) || getFaith(player) !== faith) return false;
    return faithRowActive(FAITH_EVENTS.find((r) => r.faith === faith));
  } catch { return false; }
}
setFaithDayCheck(faithDayActive);
export const todayLine = () => { const w = weekdayOf(), id = calendarId(w); return `${WEEKDAYS[w]}: ${id ? DAILY[id].title + (DAILY[id].faith ? " (religion system only)" : "") : "a regular day"}`; };

// ---------- helpers ----------
const isFamily = (e, f) => { try { return !!e.getComponent("minecraft:type_family")?.hasTypeFamily(f); } catch { return false; } };
const players = () => { try { return world.getAllPlayers(); } catch { return []; } };
const playable = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g === "survival" || g === "adventure"; } catch { return true; } };
const say = (p, t) => { try { p.sendMessage(t); } catch {} };
const tag = (e, t) => { try { e.addTag(t); } catch {} };
const rand = (a, b) => a + Math.random() * (b - a);
let cur = null;   // the daily event running now

// ---------- FUCK YOU DAY ----------
function sunProof(e) { try { e.addEffect("fire_resistance", 160, { showParticles: false }); } catch {} try { e.extinguishFire(); } catch {} }
function sunTick() {
  for (const p of players()) { try { for (const e of p.dimension.getEntities({ families: ["undead"], location: p.location, maxDistance: 100 })) sunProof(e); } catch {} }
}

// ---------- DOUBLE MONSTER DAY ----------
const NO_TWIN = new Set(["minecraft:ender_dragon", "minecraft:wither", "minecraft:elder_guardian", "minecraft:warden"]);
const BABYABLE = new Set(["minecraft:zombie", "minecraft:husk", "minecraft:drowned", "minecraft:zombified_piglin", "minecraft:piglin", "minecraft:zombie_villager_v2"]);
function twin(ent) {
  if (NO_TWIN.has(ent.typeId) || !isFamily(ent, "monster")) return;
  for (const t of Object.values(TAGS)) if (ent.hasTag(t)) return;
  const dim = ent.dimension, L = ent.location;
  let baby = false; try { baby = !!ent.getComponent("minecraft:is_baby"); } catch {}
  for (const [dx, dz] of [[1.2, 0], [-1.2, 0], [0, 1.2], [0, -1.2]]) {
    const at = { x: L.x + dx, y: L.y, z: L.z + dz };
    try { const b = dim.getBlock({ x: Math.floor(at.x), y: Math.floor(at.y), z: Math.floor(at.z) }); if (!b || !b.isAir) continue; } catch { continue; }
    let tw;
    try { tw = baby && BABYABLE.has(ent.typeId) ? dim.spawnEntity(`${ent.typeId}<minecraft:as_baby>`, at) : dim.spawnEntity(ent.typeId, at); }
    catch { try { tw = dim.spawnEntity(ent.typeId, at); } catch (e) { warnOnce("day-twin", e); return; } }
    tag(tw, TAGS.twin); return;
  }
}

// ---------- DIMENSIONAL SHIFT ----------
// overworld monster -> nether monster (the user: "shift normal mobs into nether")
export const SHIFT_MAP = {
  "minecraft:zombie": "minecraft:zombified_piglin", "minecraft:husk": "minecraft:zombified_piglin", "minecraft:drowned": "minecraft:zombified_piglin", "minecraft:zombie_villager_v2": "minecraft:zombified_piglin",
  "minecraft:skeleton": "minecraft:wither_skeleton", "minecraft:stray": "minecraft:wither_skeleton", "minecraft:bogged": "minecraft:wither_skeleton",
  "minecraft:creeper": "minecraft:blaze", "minecraft:spider": "minecraft:magma_cube", "minecraft:cave_spider": "minecraft:magma_cube", "minecraft:slime": "minecraft:magma_cube",
  "minecraft:enderman": "minecraft:piglin_brute", "minecraft:witch": "minecraft:piglin", "minecraft:phantom": "minecraft:ghast",
  "minecraft:pillager": "minecraft:piglin_brute", "minecraft:vindicator": "minecraft:piglin_brute", "minecraft:evoker": "minecraft:piglin_brute", "minecraft:ravager": "minecraft:hoglin",
};
const SHIFT_SPAWN = [["minecraft:zombified_piglin", 30], ["minecraft:piglin", 15], ["minecraft:wither_skeleton", 15], ["minecraft:blaze", 15], ["minecraft:magma_cube", 15], ["minecraft:hoglin", 5], ["minecraft:ghast", 5]];
const NETHER_NATIVE = new Set(["minecraft:zombified_piglin", "minecraft:piglin", "minecraft:piglin_brute", "minecraft:wither_skeleton", "minecraft:blaze", "minecraft:magma_cube", "minecraft:hoglin", "minecraft:zoglin", "minecraft:ghast", "minecraft:strider"]);
const GRIEF = "qol:griefPrev";
function setGrief(off) {
  try {
    if (off) { if (world.getDynamicProperty(GRIEF) === undefined) world.setDynamicProperty(GRIEF, world.gameRules.mobGriefing ? "t" : "f"); world.gameRules.mobGriefing = false; }
    else { const prev = world.getDynamicProperty(GRIEF); if (prev !== undefined) { world.gameRules.mobGriefing = prev === "t"; world.setDynamicProperty(GRIEF, undefined); } }
  } catch (e) { warnOnce("day-grief", e); }
}
function shiftInto(ent) {
  const to = SHIFT_MAP[ent.typeId];
  if (!to || ent.dimension.id !== "minecraft:overworld") return;
  for (const t of Object.values(TAGS)) if (ent.hasTag(t)) return;
  const dim = ent.dimension, L = { ...ent.location };
  try { ent.remove(); const n = dim.spawnEntity(to, L); tag(n, TAGS.shift); } catch (e) { warnOnce("day-shift", e); }
}
function shiftTick(tick) {
  for (const p of players()) {
    if (p.dimension.id !== "minecraft:overworld") continue;
    try {
      const dim = p.dimension;
      for (const e of dim.getEntities({ families: ["monster"], location: p.location, maxDistance: 64 })) shiftInto(e);   // the ones that were already there
      if (tick % 100 !== 0) continue;
      const near = dim.getEntities({ tags: [TAGS.shift], location: p.location, maxDistance: 48 }).length;
      for (let i = near; i < 10 && i < near + 3; i++) {
        const a = rand(0, Math.PI * 2), d = rand(16, 40), x = Math.floor(p.location.x + Math.cos(a) * d), z = Math.floor(p.location.z + Math.sin(a) * d);
        let y = null;
        try { for (let yy = Math.floor(p.location.y) + 6; yy >= Math.floor(p.location.y) - 8; yy--) { const b = dim.getBlock({ x, y: yy - 1, z }), at = dim.getBlock({ x, y: yy, z }); if (b && at && !b.isAir && !b.isLiquid && at.isAir) { y = yy; break; } } } catch {}
        if (y === null) continue;
        let r = rand(0, 100), type = SHIFT_SPAWN[0][0]; for (const [t, w] of SHIFT_SPAWN) { if (r < w) { type = t; break; } r -= w; }
        try { const n = dim.spawnEntity(type, { x: x + 0.5, y: type === "minecraft:ghast" ? y + 8 : y, z: z + 0.5 }); tag(n, TAGS.shift); } catch (e) { warnOnce("day-shiftspawn", e); }
      }
    } catch (e) { warnOnce("day-shifttick", e); }
  }
}
function clearShift() { for (const p of players()) { try { for (const e of p.dimension.getEntities({ tags: [TAGS.shift] })) { try { e.remove(); } catch {} } } catch {} } }

// ---------- SABBATH ----------
const WORKSTATION = /^(crafting_table|furnace|lit_furnace|blast_furnace|lit_blast_furnace|smoker|lit_smoker|anvil|chipped_anvil|damaged_anvil|grindstone|loom|stonecutter|stonecutter_block|smithing_table|cartography_table|fletching_table|enchanting_table|brewing_stand|campfire|soul_campfire|composter)$/;
const REDSTONE = /^(lever|[a-z_]*_button|repeater|comparator|unpowered_repeater|powered_repeater|unpowered_comparator|powered_comparator|daylight_detector|daylight_detector_inverted|noteblock|note_block)$/;
const SIGN = /_sign$|^(standing_sign|wall_sign|[a-z_]+_wall_sign|[a-z_]+_standing_sign)$/;
const INTERACTIVE = /chest|barrel|door|trapdoor|fence_gate|^bed$|_bed$|shulker_box|hopper|dropper|dispenser|lectern|bell|respawn_anchor|cauldron|beacon|command_block|jukebox|decorated_pot|_button$|^lever$/;
const FIRE_ITEM = /^(flint_and_steel|fire_charge)$/;
const PLANT_ITEM = /(_seeds|^seeds)$|^(carrot|potato|poisonous_potato|nether_wart|sweet_berries|glow_berries|bone_meal|cocoa_beans|pitcher_pod)$/;
const short = (id) => String(id ?? "").replace(/^minecraft:/, "");
function isBlockItem(id) { try { return typeof BlockTypes?.get === "function" && !!BlockTypes.get(id); } catch { return false; } }
// what kind of work is this block use? (null = fine)
export function workOfUse(itemId, blockId) {
  const it = short(itemId), b = short(blockId);
  if (WORKSTATION.test(b)) return "using a workstation";
  if (REDSTONE.test(b)) return "working with redstone";
  if (SIGN.test(b)) return "writing";
  if (FIRE_ITEM.test(it)) return "kindling a fire";
  if (/_bucket$/.test(it) && it !== "milk_bucket") return "pouring a bucket";
  if (PLANT_ITEM.test(it)) return "sowing";
  if (/_hoe$/.test(it) && /dirt|grass_block|podzol|mycelium|path/.test(b)) return "plowing";
  if (/_shovel$/.test(it) && /grass_block|dirt|podzol|mycelium|coarse|rooted/.test(b)) return "making a path";
  if (/_axe$/.test(it) && /_log$|_wood$|hyphae|stem$/.test(b)) return "chopping";
  if (it && isBlockItem(itemId) && !INTERACTIVE.test(b)) return "building";
  return null;
}
const lastTry = new Map();   // `${pid}|${what}` -> tick
function forbid(player, what) {
  const k = `${player.id}|${what}`, t = system.currentTick;
  if (t - (lastTry.get(k) ?? -1e9) < 10) return;   // holding the button is one attempt, not twenty
  lastTry.set(k, t);
  system.run(() => { addIdiot(player, 1, `worked on the Sabbath: ${what}`); say(player, `§c${what[0].toUpperCase()}${what.slice(1)} is work. It is the Sabbath: +1 idiot point.`); });
}
// Who does the Sabbath bind? Only Jewish players, and only while the religion system is ON for them. OFF = no Sabbath at all (user, 2.1.10).
function sabbathBinds(p) { try { return faithOn(getCfg(p)) && getFaith(p) === "jewish"; } catch { return false; } }
const sabbathFor = (p) => cur === "sabbath" && sabbathBinds(p);
const appliesTo = (p, id) => id !== "sabbath" || sabbathBinds(p);
function playSong(player) {
  for (const id of [TRACK, TRACK_KEY]) { try { player.playMusic(id, { loop: true, fade: 1 }); return true; } catch {} }
  try { player.playSound(TRACK); return false; } catch { return false; }
}
let songAt = -1e9;
function stopSong(player) { try { player.stopMusic(); } catch {} }

// ---------- running it ----------
const announced = new Map();   // playerId -> effective day announced
function begin(id) {
  const def = DAILY[id], t = system.currentTick;
  if (id === "dimensional_shift") setGrief(true);
  for (const p of players()) { announce(p, id, t); if (id === "sabbath" && sabbathBinds(p)) playSong(p); }
  if (id === "sabbath") songAt = t;
  void def;
}
function announce(p, id, tick) {
  if (!appliesTo(p, id)) return;
  const key = `${effectiveDay()}|${id}`;
  if (announced.get(p.id) === key) return;
  announced.set(p.id, key);
  showBanner(p.id, tick, DAILY[id].kind); say(p, DAILY[id].announce);
}
function end(id) {
  if (id === "dimensional_shift") { setGrief(false); clearShift(); }
  if (id === "sabbath") for (const p of players()) if (sabbathBinds(p)) stopSong(p);
}
// 2.1.24: banner + chat line for the faith days that have no DAILY row (everything but the Sabbath), once per player per effective day, only for the faith that owns the day
function announceFaith(p, tick) {
  try {
    if (!faithOn(getCfg(p))) return;
    const row = FAITH_EVENTS.find((r) => r.faith === getFaith(p));
    if (!row || !row.announce || !faithRowActive(row)) return;
    const key = `${effectiveDay()}|${row.id}`;
    if (announced.get(p.id) === key) return;
    announced.set(p.id, key);
    showBanner(p.id, tick, row.kind); say(p, row.announce);
  } catch (e) { warnOnce("days-announce-faith", e); }
}
export function daysTick(tick) {
  if (tick % 20 === 0) for (const p of players()) announceFaith(p, tick);
  const id = currentDaily();
  if (id !== cur) { const prev = cur; cur = id; if (prev) end(prev); if (id) begin(id); }
  if (!id) { if (tick % 100 === 0) { setGrief(false); clearShift(); } return; }   // self-heal after a crash or a re-login
  for (const p of players()) announce(p, id, tick);       // someone who joined during the day
  if (id === "fuck_you_day" && tick % 40 === 0) sunTick();
  if (id === "dimensional_shift") shiftTick(tick);
  if (id === "sabbath" && tick - songAt >= TRACK_TICKS) { songAt = tick; for (const p of players()) if (sabbathBinds(p)) playSong(p); }
}
export function daysForget(pid) { announced.delete(pid); for (const k of [...lastTry.keys()]) if (k.startsWith(pid + "|")) lastTry.delete(k); }
export const dailyNow = () => cur;

export function initDays() {
  system.runInterval(timed("days", () => daysTick(system.currentTick)), 20);
  world.afterEvents.entitySpawn.subscribe((e) => {
    try {
      const ent = e.entity; if (!ent) return;
      if (cur === "fuck_you_day" && isFamily(ent, "undead")) sunProof(ent);
      if (String(e.cause) !== "Spawned") return;
      if (cur === "double_monster_day") twin(ent);
      else if (cur === "dimensional_shift") shiftInto(ent);
    } catch (err) { warnOnce("day-spawn", err); }
  });
  world.afterEvents.playerJoin.subscribe(() => { /* announce + song come from daysTick */ });
  // someone becomes (or stops being) Jewish in the middle of the Sabbath: the song and the rules follow at once
  onFaithChange((p) => { try { if (cur !== "sabbath") return; if (sabbathBinds(p)) { announce(p, "sabbath", system.currentTick); playSong(p); } else stopSong(p); } catch (e) { warnOnce("day-faith", e); } });
  world.beforeEvents.playerBreakBlock.subscribe((e) => { if (sabbathFor(e.player) && playable(e.player)) { e.cancel = true; forbid(e.player, "breaking a block"); } });
  world.beforeEvents.playerInteractWithBlock.subscribe((e) => {
    if (!sabbathFor(e.player) || !playable(e.player)) return;
    const what = workOfUse(e.itemStack?.typeId, e.block?.typeId);
    if (what) { e.cancel = true; forbid(e.player, what); }
  });
  world.beforeEvents.playerInteractWithEntity.subscribe((e) => {
    if (!sabbathFor(e.player) || !playable(e.player)) return;
    const it = short(e.itemStack?.typeId);
    if (it === "shears" || (/_bucket$/.test(it) && it !== "milk_bucket") || it === "bucket") { e.cancel = true; forbid(e.player, it === "shears" ? "shearing" : "milking"); }
  });
  world.beforeEvents.itemUse.subscribe((e) => {
    if (!sabbathFor(e.source) || !playable(e.source)) return;
    if (short(e.itemStack?.typeId) === "fishing_rod") { e.cancel = true; forbid(e.source, "fishing"); }
  });
}
