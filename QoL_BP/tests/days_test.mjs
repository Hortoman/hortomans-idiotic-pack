// 2.1.5 / 2.1.9 (M2): calendar + daily events (Fuck You Day, Double Monster Day, Dimensional Shift, Sabbath), schizophrenia flashbang, jockey voice, event banners, menu.
// Run: bash tests/run_tests.sh days_test.mjs
import fs from "fs";
import { __subs, world, system } from "@minecraft/server";
const D = await import("./scripts/days.js");
const SZ = await import("./scripts/schizo.js");
const VO = await import("./scripts/voice.js");
const FX = await import("./scripts/screenfx.js");
const EV = await import("./scripts/events.js");
const ID = await import("./scripts/idiot.js");
const MENU = await import("./scripts/menu.js");
const F = await import("./scripts/faith.js");
const CFG = await import("./scripts/config.js");
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL", m); } else console.log("ok  ", m); };
const tick = () => new Promise((r) => setTimeout(r, 5));
const flush = () => system.__flush();
const fire = (name, ev) => (__subs[name] || []).forEach((f) => f(ev));
let N = 0;
// ---------- fakes ----------
function mkEnt(dim, type, x, y, z, o = {}) {
  const e = { id: "e" + (++N), typeId: type, dimension: dim, location: { x, y, z }, isValid: true, tags: new Set(o.tags || []), families: new Set(o.families || []), effects: [], out: 0, baby: !!o.baby, riding: o.riding,
    hasTag(t) { return this.tags.has(t); }, addTag(t) { this.tags.add(t); }, removeTag(t) { this.tags.delete(t); }, remove() { this.isValid = false; }, addEffect(n) { this.effects.push(n); }, extinguishFire() { this.out++; },
    getComponent(n) { if (n === "minecraft:type_family") return { hasTypeFamily: (f) => this.families.has(f) }; if (n === "minecraft:is_baby") return this.baby ? {} : undefined; if (n === "minecraft:riding") return this.riding ? { entityRidingOn: { typeId: this.riding } } : undefined; } };
  dim.ents.push(e); return e;
}
function mkDim(id = "minecraft:overworld") {
  const d = { id, ents: [], sounds: [], spawned: [], ray: undefined,
    getEntities(f = {}) { return this.ents.filter((e) => e.isValid && (!f.type || e.typeId === f.type) && (!f.families || f.families.every((x) => e.families.has(x))) && (!f.tags || f.tags.every((t) => e.tags.has(t))) && (!f.location || !f.maxDistance || Math.hypot(e.location.x - f.location.x, e.location.z - f.location.z) <= f.maxDistance)); },
    getBlock() { return { isAir: true, isLiquid: false, typeId: "minecraft:air" }; }, getBlockFromRay() { return this.ray; },
    spawnEntity(type, loc) { const base = type.split("<")[0]; const e = mkEnt(this, base, loc.x, loc.y, loc.z, { baby: type.includes("as_baby"), families: ["monster"] }); e.spawnString = type; this.spawned.push(e); return e; }, playSound(s, l, o) { this.sounds.push([s, l, o]); } };
  return d;
}
function mkPlayer(dim, id = "p" + (++N), mode = "survival") {
  const props = {}; const p = { id, typeId: "minecraft:player", dimension: dim, location: { x: 0, y: 64, z: 0 }, msgs: [], music: [], stops: 0, sounds: [], view: { x: 0, y: 0, z: 1 }, mode,
    sendMessage(m) { this.msgs.push(m); }, playMusic(t, o) { this.music.push([t, o]); }, stopMusic() { this.stops++; }, playSound(s) { this.sounds.push(s); }, effects: [], addEffect(n, d, o) { this.effects.push([n, d, o]); }, getGameMode() { return this.mode; },
    getViewDirection() { return this.view; }, getHeadLocation() { return { x: this.location.x, y: this.location.y + 1.62, z: this.location.z }; },
    getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, hasTag() { return false; }, addTag() {}, onScreenDisplay: { setActionBar() {} } };
  dim.ents.push(p); globalThis.__players = (globalThis.__players || []).filter((x) => x.dimension === dim || true).concat([p]); return p;
}
// the Sabbath belongs to the religion system (2.1.10): only a Jewish player with cfg.faith ON has it
const jewish = (p) => { F.setCirc(p, 1); F.setFaith(p, "jewish"); p.setDynamicProperty("qol:cfg", JSON.stringify({ faith: true, allOn: true })); CFG.forgetCfg(p.id); return p; };
const setTime = (day, tod, abs = day * 24000 + tod) => { globalThis.__day = day; globalThis.__tod = tod; globalThis.__abs = abs; };
const resetPlayers = () => { globalThis.__players = []; };
const sunday = 0, monday = 1, tuesday = 2, wednesday = 3, thursday = 4, friday = 5, saturday = 6;

// ---------- 1. the calendar ----------
D.initDays(); VO.initVoice();
resetPlayers();
setTime(monday, 6000); ok(D.currentDaily() === "fuck_you_day", "Monday daytime = Fuck You Day (moved from Sunday in 2.1.9)");
setTime(sunday, 6000); ok(D.currentDaily() === null, "Sunday = no world event any more (Holy Sunday is a faith day)");
setTime(tuesday, 6000); ok(D.currentDaily() === "dimensional_shift", "Tuesday = Dimensional Shift");
setTime(3, 6000); ok(D.currentDaily() === null, "Wednesday = regular");
setTime(thursday, 6000); ok(D.currentDaily() === "double_monster_day", "Thursday = Double Monster Day");
setTime(5, 6000); ok(D.currentDaily() === null, "Friday = regular");
setTime(saturday, 6000); ok(D.currentDaily() === "sabbath", "Saturday daytime = Sabbath (only on Saturday, sunrise to sunset)");
setTime(13, 6000); ok(D.currentDaily() === "sabbath" && D.weekdayOf() === 6, "day 13 is a Saturday again: the week repeats");
setTime(saturday, 13000); ok(D.currentDaily() === null, "the Saturday night after sunset: nothing (it is not like the real Shabbat)");
setTime(saturday, 12541); ok(D.currentDaily() === "sabbath", "just before dusk it is still on"); setTime(saturday, 12542); ok(D.currentDaily() === null, "tick 12542: over");
setTime(saturday, 23000); ok(D.currentDaily() === null, "tick 23000 of the Saturday = the sunlit window of Sunday begins: no world event");
setTime(sunday, 23000); ok(D.currentDaily() === "fuck_you_day", "tick 23000 of the Sunday = the sunlit window of Monday begins (monsters start to burn): Fuck You Day");
setTime(5, 23500); ok(D.currentDaily() === "sabbath", "tick 23500 of the Friday = the sunlit window of Saturday begins: Sabbath (what a sleeper wakes into)");
setTime(monday, 0); ok(D.currentDaily() === "fuck_you_day", "waking from sleep sets the time to 0 of the new day: same event as at 23000");
setTime(thursday, 6000); const a1 = D.currentDaily(); const a2 = D.currentDaily(); ok(a1 === a2, "stateless: the answer depends only on the day and the time (log-off proof)");
D.setDailyAllowed("double_monster_day", false); ok(D.currentDaily() === null && !D.dailyAllowed("double_monster_day"), "a forbidden daily event does not run"); D.setDailyAllowed("double_monster_day", true);
setTime(wednesday, 6000); D.triggerDaily("sabbath"); ok(D.currentDaily() === "sabbath", "Trigger now forces an event on any day"); setTime(wednesday, 6000, 1e9); ok(D.currentDaily() === null, "...for 12000 ticks only");
ok(D.todayLine().startsWith("Wednesday"), "todayLine: " + D.todayLine());

// ---------- 2. Fuck You Day ----------
{ resetPlayers(); const dim = mkDim(), p = mkPlayer(dim); setTime(monday, 6000); system.currentTick = 0;
  const z = mkEnt(dim, "minecraft:zombie", 5, 64, 5, { families: ["monster", "undead"] }), sk = mkEnt(dim, "minecraft:skeleton", 8, 64, 2, { families: ["monster", "undead"] }), cr = mkEnt(dim, "minecraft:creeper", 3, 64, 3, { families: ["monster"] });
  D.daysTick(0); D.daysTick(40);
  ok(z.effects.includes("fire_resistance") && z.out > 0 && sk.effects.includes("fire_resistance"), "undead get fire resistance and are put out during Fuck You Day");
  ok(cr.effects.length === 0, "creepers (not undead, they never burned) are untouched");
  ok(p.msgs.some((m) => /FUCK YOU DAY/.test(m)) && EV.eventBannerKind(p.id) === 1 && EV.eventBanner(p.id, 40) >= 0, "the start is announced with the Fuck You Day banner (kind 1)");
  const z2 = mkEnt(dim, "minecraft:zombie", 9, 64, 9, { families: ["monster", "undead"] }); fire("after.entitySpawn", { entity: z2, cause: "Spawned" }); ok(z2.effects.includes("fire_resistance"), "a zombie that spawns during the day is protected at once");
  setTime(monday, 13000); D.daysTick(60); const z3 = mkEnt(dim, "minecraft:zombie", 9, 64, 9, { families: ["monster", "undead"] }); fire("after.entitySpawn", { entity: z3, cause: "Spawned" }); ok(z3.effects.length === 0, "after dusk the protection is over");
  D.daysForget(p.id); }

// ---------- 3. Double Monster Day ----------
{ resetPlayers(); const dim = mkDim(), p = mkPlayer(dim); setTime(thursday, 6000); D.daysTick(0);
  const z = mkEnt(dim, "minecraft:zombie", 10, 64, 10, { families: ["monster"] }); fire("after.entitySpawn", { entity: z, cause: "Spawned" });
  ok(dim.spawned.length === 1 && dim.spawned[0].typeId === "minecraft:zombie" && Math.hypot(dim.spawned[0].location.x - 10, dim.spawned[0].location.z - 10) <= 1.3 && dim.spawned[0].tags.has("qol_twin"), "a monster spawn gets a twin right beside it, tagged qol_twin");
  fire("after.entitySpawn", { entity: dim.spawned[0], cause: "Spawned" }); ok(dim.spawned.length === 1, "the twin is not doubled again");
  const bz = mkEnt(dim, "minecraft:zombie", 20, 64, 20, { families: ["monster"], baby: true }); fire("after.entitySpawn", { entity: bz, cause: "Spawned" }); ok(dim.spawned.at(-1).spawnString === "minecraft:zombie<minecraft:as_baby>", "a baby zombie gets a baby twin");
  const n = dim.spawned.length; fire("after.entitySpawn", { entity: mkEnt(dim, "minecraft:cow", 1, 64, 1, { families: ["animal"] }), cause: "Spawned" }); fire("after.entitySpawn", { entity: mkEnt(dim, "minecraft:ender_dragon", 1, 64, 1, { families: ["monster"] }), cause: "Spawned" }); fire("after.entitySpawn", { entity: mkEnt(dim, "minecraft:skeleton", 1, 64, 1, { families: ["monster"] }), cause: "Born" }); fire("after.entitySpawn", { entity: mkEnt(dim, "minecraft:zombie", 1, 64, 1, { families: ["monster"], tags: ["qol_event"] }), cause: "Spawned" });
  ok(dim.spawned.length === n, "animals, the dragon, non-natural spawns (Born) and event mobs are not doubled");
  setTime(wednesday, 6000); D.daysTick(20); fire("after.entitySpawn", { entity: mkEnt(dim, "minecraft:zombie", 2, 64, 2, { families: ["monster"] }), cause: "Spawned" }); ok(dim.spawned.length === n, "on a regular day nothing is doubled"); }

// ---------- 4. Dimensional Shift ----------
{ resetPlayers(); const dim = mkDim(), p = mkPlayer(dim); globalThis.__rules.mobGriefing = true; setTime(tuesday, 6000); system.currentTick = 0;
  const z = mkEnt(dim, "minecraft:zombie", 12, 64, 12, { families: ["monster"] }), cr = mkEnt(dim, "minecraft:creeper", 14, 64, 12, { families: ["monster"] }), pg = mkEnt(dim, "minecraft:zombified_piglin", 16, 64, 12, { families: ["monster"] }), cow = mkEnt(dim, "minecraft:cow", 3, 64, 3, { families: ["animal"] });
  D.daysTick(0);
  ok(globalThis.__rules.mobGriefing === false, "mob griefing is switched off for the whole world on Dimensional Shift");
  ok(!z.isValid && dim.spawned.some((e) => e.typeId === "minecraft:zombified_piglin" && e.tags.has("qol_shift") && e.location.x === 12), "an overworld zombie that was already there became a zombified piglin on the same spot");
  ok(!cr.isValid && dim.spawned.some((e) => e.typeId === "minecraft:blaze"), "a creeper became a blaze");
  ok(pg.isValid && cow.isValid, "nether natives and animals are left alone");
  const sk = mkEnt(dim, "minecraft:skeleton", 20, 64, 20, { families: ["monster"] }); fire("after.entitySpawn", { entity: sk, cause: "Spawned" }); ok(!sk.isValid && dim.spawned.some((e) => e.typeId === "minecraft:wither_skeleton"), "a natural skeleton spawn becomes a wither skeleton");
  const before = dim.spawned.length; dim.getBlock = function () { return { isAir: false, isLiquid: false, typeId: "minecraft:stone" }; }; const orig = dim.getBlock; dim.getBlock = ({ y }) => ({ isAir: y >= 64, isLiquid: false, typeId: y >= 64 ? "minecraft:air" : "minecraft:stone" });
  D.daysTick(100); const shifted = dim.spawned.filter((e) => e.tags.has("qol_shift")).length; ok(dim.spawned.length > before && shifted <= 12, "nether monsters also spawn by script around the player (" + (dim.spawned.length - before) + " new, capped)");
  ok(p.msgs.some((m) => /DIMENSIONAL SHIFT/.test(m)) && EV.eventBannerKind(p.id) === 3, "announced with the Dimensional Shift banner (kind 3)");
  setTime(tuesday, 13000); D.daysTick(120);
  ok(globalThis.__rules.mobGriefing === true, "at dusk mob griefing is restored to what it was (on)");
  ok(dim.ents.filter((e) => e.tags?.has("qol_shift") && e.isValid).length === 0, "every shifted monster is gone when the day ends");
  // it was already off before: stays off
  globalThis.__rules.mobGriefing = false; setTime(tuesday, 6000); D.daysTick(140); setTime(tuesday, 14000); D.daysTick(160); ok(globalThis.__rules.mobGriefing === false, "if griefing was off before, it stays off afterwards");
  // the nether is not touched
  const nd = mkDim("minecraft:nether"); const np = mkPlayer(nd); const nz = mkEnt(nd, "minecraft:zombie", 3, 64, 3, { families: ["monster"] }); setTime(tuesday, 6000); D.daysTick(180); ok(nz.isValid, "monsters in the nether are not converted"); setTime(wednesday, 6000); D.daysTick(200);
}

// ---------- 5. Sabbath ----------
{ resetPlayers(); globalThis.__blockItems = ["minecraft:cobblestone", "minecraft:dirt"]; const dim = mkDim(), p = jewish(mkPlayer(dim)), cp = jewish(mkPlayer(dim, "cr", "creative")); setTime(saturday, 6000); system.currentTick = 1000; D.daysTick(1000);
  ok(p.music.length === 1 && /hava_nagila/.test(p.music[0][0]) && p.music[0][1].loop === true, "the song starts, looped: " + JSON.stringify(p.music[0]));
  ok(p.msgs.some((m) => /SABBATH/.test(m)) && EV.eventBannerKind(p.id) === 4, "announced with the Sabbath banner (kind 4)");
  D.daysTick(1000 + 3299); ok(p.music.length === 1, "no restart before the song ends"); D.daysTick(1000 + 3300); ok(p.music.length === 2, "the song starts again when it ends (165 s): non-stop");
  const idiotBefore = ID.idiotMsgActive(p.id);
  const tryBreak = (pl) => { const e = { player: pl, block: { typeId: "minecraft:stone" }, cancel: false }; fire("before.playerBreakBlock", e); return e.cancel; };
  const tryUse = (pl, item, block) => { const e = { player: pl, block: { typeId: "minecraft:" + block }, itemStack: item ? { typeId: "minecraft:" + item } : undefined, cancel: false }; fire("before.playerInteractWithBlock", e); return e.cancel; };
  ok(tryBreak(p) === true, "breaking a block is cancelled");
  flush(); ok(p.msgs.some((m) => /breaking a block is work/i.test(m) && /idiot point/.test(m)) && ID.idiotMsgActive(p.id), "...the player is told and gets an idiot point: " + p.msgs.at(-1));
  const n = p.msgs.length; system.currentTick = 1002; tryBreak(p); flush(); ok(p.msgs.length === n, "holding the button inside 10 ticks is one attempt, not many"); system.currentTick = 1020; tryBreak(p); flush(); ok(p.msgs.length === n + 1, "a new attempt later counts again");
  ok(tryBreak(cp) === false, "creative players are exempt");
  const cases = [["crafting_table", null, true, "workstation"], ["furnace", null, true], ["anvil", null, true], ["lever", null, true], ["stone_button", null, true], ["oak_sign", null, true], ["stone", "flint_and_steel", true], ["stone", "water_bucket", true], ["dirt", "wheat_seeds", true], ["grass_block", "diamond_hoe", true], ["grass_block", "iron_shovel", true], ["oak_log", "iron_axe", true], ["stone", "cobblestone", true],
    ["chest", "cobblestone", false], ["oak_door", null, false], ["chest", null, false], ["stone", null, false], ["stone", "bread", false], ["stone", "milk_bucket", false], ["grass_block", "stick", false]];
  for (const [b, it, want] of cases) { flush(); system.currentTick += 50; const c = tryUse(p, it, b); ok(c === want, `Sabbath: ${it ?? "empty hand"} on ${b} -> ${want ? "cancelled" : "allowed"}`); }
  const ent = (item) => { const e = { player: p, target: {}, itemStack: item ? { typeId: "minecraft:" + item } : undefined, cancel: false }; fire("before.playerInteractWithEntity", e); return e.cancel; };
  system.currentTick += 50; ok(ent("shears") === true, "shearing is work"); system.currentTick += 50; ok(ent("bucket") === true, "milking is work"); ok(ent("wheat") === false && ent(null) === false, "other entity interactions are fine");
  const use = (item) => { const e = { source: p, itemStack: { typeId: "minecraft:" + item }, cancel: false }; fire("before.itemUse", e); return e.cancel; };
  system.currentTick += 50; ok(use("fishing_rod") === true && use("bread") === false, "fishing is work, eating is not");
  setTime(saturday, 13000); D.daysTick(5000); ok(p.stops === 1 && cp.stops === 1, "at dusk the music stops");
  ok(tryBreak(p) === false && tryUse(p, null, "crafting_table") === false, "the next day nothing is forbidden any more");
  D.daysForget(p.id); }

// ---------- 6. schizophrenia ----------
{ resetPlayers(); const dim = mkDim(), p = mkPlayer(dim, "sz1"); p.setDynamicProperty("qol:cfg", JSON.stringify({ schizo: true }));
  const real = Math.random; Math.random = () => 0;
  const m = mkEnt(dim, "minecraft:zombie", 0, 64, 12, { families: ["monster"] });
  p.view = { x: 0, y: 0, z: 1 }; for (let t = 0; t <= 8; t += 4) SZ.schizoTick(p, t);
  ok(m.isValid && SZ.ghostCount() === 0, "a monster in front of you is just a monster");
  p.view = { x: 0, y: 0, z: -1 };                      // look away
  for (let t = 12; t <= 36; t += 4) SZ.schizoTick(p, t);
  ok(!m.isValid && SZ.ghostCount() === 1, "after a moment out of view it vanished (chance hit): its spot is remembered");
  for (let t = 40; t <= 60; t += 4) SZ.schizoTick(p, t); ok(FX.flashStep(p.id, 60) === -1, "no flash while you still look away");
  p.view = { x: 0, y: 0, z: 1 }; SZ.schizoTick(p, 64);
  ok(FX.flashStep(p.id, 64) === 0 && SZ.ghostCount() === 0, "looking back at the empty spot: the screen FLASHES white (step 0), the memory is used up");
  const steps = [0, 4, 8, 12, 16, 20].map((d) => FX.flashStep(p.id, 64 + d)); ok(JSON.stringify(steps) === "[0,1,2,3,4,-1]", "the flash holds 8 ticks, fades out and ends after 20: " + steps);
  // a miss, event mobs, switch off, too far
  Math.random = () => 0.9; const m2 = mkEnt(dim, "minecraft:skeleton", 0, 64, 10, { families: ["monster"] }); p.view = { x: 0, y: 0, z: 1 }; for (let t = 100; t <= 108; t += 4) SZ.schizoTick(p, t); p.view = { x: 0, y: 0, z: -1 }; for (let t = 112; t <= 200; t += 4) SZ.schizoTick(p, t); ok(m2.isValid, "chance miss: it stays");
  Math.random = () => 0; const m3 = mkEnt(dim, "minecraft:zombie", 0, 64, 10, { families: ["monster"], tags: ["qol_event"] }); p.view = { x: 0, y: 0, z: 1 }; for (let t = 300; t <= 308; t += 4) SZ.schizoTick(p, t); p.view = { x: 0, y: 0, z: -1 }; for (let t = 312; t <= 400; t += 4) SZ.schizoTick(p, t); ok(m3.isValid, "event mobs never vanish");
  const beast = mkEnt(dim, "qol:komodo", 0, 64, 10, { families: ["monster"] }); beast.getProperty = (k) => (k === "qol:stage" ? 2 : undefined); p.view = { x: 0, y: 0, z: 1 }; for (let t = 500; t <= 508; t += 4) SZ.schizoTick(p, t); p.view = { x: 0, y: 0, z: -1 }; for (let t = 512; t <= 600; t += 4) SZ.schizoTick(p, t); ok(beast.isValid, "animals never vanish, hunters included");
  const q = mkPlayer(dim, "sz2"); q.setDynamicProperty("qol:cfg", JSON.stringify({ schizo: false, allOn: true })); const m4 = mkEnt(dim, "minecraft:zombie", 0, 64, 10, { families: ["monster"] }); q.view = { x: 0, y: 0, z: 1 }; for (let t = 500; t <= 508; t += 4) SZ.schizoTick(q, t); q.view = { x: 0, y: 0, z: -1 }; for (let t = 512; t <= 600; t += 4) SZ.schizoTick(q, t); ok(m4.isValid, "with the switch off (default) nothing vanishes");
  dim.ray = { block: {} }; p.view = { x: 0, y: 0, z: 1 }; const m5 = mkEnt(dim, "minecraft:zombie", 0, 64, 10, { families: ["monster"] }); for (let t = 700; t <= 708; t += 4) SZ.schizoTick(p, t); p.view = { x: 0, y: 0, z: -1 }; for (let t = 712; t <= 800; t += 4) SZ.schizoTick(p, t); ok(m5.isValid, "a monster behind a wall was never 'seen', so it does not vanish"); dim.ray = undefined;
  Math.random = real; SZ.schizoForget("sz1"); }

// ---------- 7. the jockey voice ----------
{ resetPlayers(); const dim = mkDim(), p = mkPlayer(dim); system.currentTick = 0;
  const jk = mkEnt(dim, "minecraft:zombie", 4, 64, 4, { families: ["monster"], tags: ["qol_event"], baby: true, riding: "minecraft:chicken" }), nat = mkEnt(dim, "minecraft:zombie", 6, 64, 4, { families: ["monster"], baby: true, riding: "minecraft:chicken" }), baby = mkEnt(dim, "minecraft:zombie", 8, 64, 4, { families: ["monster"], baby: true }), adult = mkEnt(dim, "minecraft:zombie", 9, 64, 4, { families: ["monster"] });
  ok(VO.isJockey(jk) && VO.isJockey(nat) && !VO.isJockey(baby) && !VO.isJockey(adult), "event jockeys and natural chicken jockeys scream; a plain baby zombie and an adult do not");
  fire("after.entityHurt", { hurtEntity: jk }); ok(dim.sounds.length === 1 && dim.sounds[0][0] === "qol.chicken_jockey", "a hurt jockey screams");
  fire("after.entityHurt", { hurtEntity: jk }); ok(dim.sounds.length === 1, "...not twice inside 10 ticks");
  fire("after.entityHurt", { hurtEntity: adult }); ok(dim.sounds.length === 1, "an adult zombie stays silent");
  fire("after.entityDie", { deadEntity: nat }); ok(dim.sounds.length === 2, "a dying jockey screams");
  const real = Math.random; Math.random = () => 0; const amb = (globalThis.__intervals || []).filter(([f, n]) => n === 20).pop()[0]; amb(); ok(dim.sounds.length === 3, "now and then a jockey near you screams by itself"); Math.random = real; }

// ---------- 8. banners, flash tokens and files ----------
{ const hs = JSON.parse(fs.readFileSync((process.env.QOL_RP || "../QoL_RP") + "/ui/hud_screen.json", "utf8")); const hudSrc = fs.readFileSync("./scripts/hud.js", "utf8");
  ok(Object.keys(hs).filter((k) => k.startsWith("qol_banner_")).length === 60 && Object.keys(hs).filter((k) => k.startsWith("qol_flash_")).length === 5, "hud_screen.json has 12 banner kinds x 5 steps (2.1.24) and the 5 flash steps");
  ok(JSON.stringify(hs.qol_flash_0).includes("\u00a7u\u00a7a") && hs.qol_flash_0.size[0] === "100%" && hs.qol_flash_0.alpha === 1, "the flash is a full-screen white image with token section-u section-a");
  const tex = new Set(Object.values(hs).map((v) => v.texture).filter(Boolean)); const missing = [...tex].filter((t) => !fs.existsSync((process.env.QOL_RP || "../QoL_RP") + "/" + t + ".png")); ok(missing.length === 0, "every texture the HUD uses exists " + missing.join());
  ok(/flashStep/.test(hudSrc) && /fghij/.test(hudSrc), "hud.js sends the flash and banner-kind tokens");
  ok(fs.existsSync((process.env.QOL_RP || "../QoL_RP") + "/sounds/music/qol/hava_nagila.ogg") && JSON.parse(fs.readFileSync((process.env.QOL_RP || "../QoL_RP") + "/sounds/sound_definitions.json", "utf8")).sound_definitions["music.qol.hava_nagila"].category === "music" && JSON.parse(fs.readFileSync((process.env.QOL_RP || "../QoL_RP") + "/sounds/music_definitions.json", "utf8"))["qol.hava_nagila"], "the song is converted to ogg and registered as music"); }

// ---------- 9. the menu ----------
{ const shown = []; globalThis.__shown = shown; const go = (text) => (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => b.includes(text)) });
  resetPlayers(); const dim = mkDim(), p = mkPlayer(dim); setTime(tuesday, 6000);
  const stop = () => ({ canceled: true, cancelationReason: "UserClosed" });
  const walk = async (path) => { shown.length = 0; globalThis.__answers = [...path.map(go), stop]; MENU.openMenu(p); for (let i = 0; i < path.length + 5; i++) await tick(); return shown.map((s) => ({ title: s.title.replace(/^§q§\d(?:§r)?/, ""), buttons: s.buttons.map((b) => b.split("\n")[0].replace(/§./g, "")) })); };
  const root = (await walk([]))[0].buttons;
  ok(root.join() === "Night Vision ● ON,Health Bars ● ON,Auto Tool ● ON,Refill ● ON,Trees ● ON,Veins ● ON,Area Tools ● ON,Crossbow Swap ● ON,Low Gear Warning ● ON,Set Waypoint,Creaturepedia,Tool Details,Play,Map,Settings,World & Cheats,Sort,Chests,Full Map,Close", "Play tab lists 12 action cards, 4 tabs & 4 dock slots (" + root.join() + ")");
  const settings = (await walk(["Settings"]))[1].buttons;
  ok(settings.join() === "Playstyle Presets,Events & Chaos,Religion System,Controls & HUD,Shortcuts Guide,Reset My Settings,Play,Map,Settings,World & Cheats,Sort,Chests,Full Map,Close", "Settings lists 6 personal sections (" + settings.join() + ")");
  globalThis.__modals = []; globalThis.__modalAnswers = [() => ({ canceled: true })];
  await walk(["Settings", "Religion System"]);
  const relModal = (globalThis.__modals || []).find((m) => m.title === "Religion System");
  const relToggle = relModal?.controls.find((c) => c[0] === "toggle" && String(c[1]).replace(/§./g, "").startsWith("Religion system"));
  const relLabel = relModal?.controls.find((c) => c[0] === "label")?.[1] || "";
  ok(Boolean(relModal && relToggle && ["Holy Sunday", "Science Day", "Jumu'ah", "Sabbath", "Black Sabbath"].every((n) => relLabel.includes(n))), "Religion System modal has the switch and all five faith days");
  const lab = (await walk(["World & Cheats"]))[1].buttons; ok(lab.join() === "Zoo & Worlds,Ecosystem & Spawns [World],Spawn Mobs (by Family),Give Mod Items,Boss kit,Trigger Events,Daily Events [World],Change Religion,Pack Diagnostics,Coming Soon,Play,Map,Settings,World & Cheats,Sort,Chests,Full Map,Close", "World & Cheats pages (" + lab.join() + ")");
  const trig = (await walk(["World & Cheats", "Trigger Events"]))[2].buttons; ok(["Trigger Chicken Jockey", "Trigger War of the Worlds", "Trigger Fuck You Day", "Trigger Sabbath"].every((n) => trig.includes(n)), "every event can be triggered from one page");
}

// ---------- 10. faith days, per-player Sabbath, observance (2.1.9, micropatch M2) ----------
{
  const cfgOn = (p, on = true) => { p.setDynamicProperty("qol:cfg", JSON.stringify({ faith: on, allOn: true })); CFG.forgetCfg(p.id); };
  const mk = (dim, faith, id) => { const p = mkPlayer(dim, id); if (faith === "jewish" || faith === "muslim") F.setCirc(p, 1); F.setFaith(p, faith); cfgOn(p); return p; };
  const rows = Object.fromEntries(D.FAITH_EVENTS.map((r) => [r.id, r]));
  ok(D.FAITH_EVENTS.length === 5 && rows.holy_sunday.weekday === 0 && rows.science_day.weekday === 3 && rows.jumuah.weekday === 5 && rows.sabbath.weekday === 6 && rows.black_sabbath.weekday === 6 && rows.black_sabbath.window === "night", "FAITH_EVENTS: Sun Holy Sunday, Wed Science Day, Fri Jumu'ah, Sat Sabbath, Sat night Black Sabbath");
  ok(D.DAILY.fuck_you_day.weekday === 1 && ["christian", "atheist", "muslim", "jewish", "satanist"].every((f) => D.FAITH_EVENTS.some((r) => r.faith === f)), "Fuck You Day is on Monday; every faith has a day");
  resetPlayers(); const dim = mkDim(); const ch = mk(dim, "christian", "fc"), at = mk(dim, "atheist", "fa"), mu = mk(dim, "muslim", "fm"), je = mk(dim, "jewish", "fj"), sa = mk(dim, "satanist", "fs");
  const when = (day, tod, faith, who) => { setTime(day, tod); return D.faithDayActive(who, faith); };
  ok(when(sunday, 6000, "christian", ch) && when(wednesday, 6000, "atheist", at) && when(friday, 6000, "muslim", mu) && when(saturday, 6000, "jewish", je), "each faith's day is active on its weekday, daytime");
  ok(!when(monday, 6000, "christian", ch) && !when(sunday, 6000, "atheist", at) && !when(saturday, 6000, "muslim", mu) && !when(friday, 6000, "jewish", je), "...and not on another weekday");
  ok(!when(sunday, 6000, "muslim", ch) && !when(saturday, 6000, "christian", je), "a player of another faith is not asked: false");
  ok(!when(saturday, 13000, "jewish", je) && when(saturday, 13000, "satanist", sa) && when(saturday, 20000, "satanist", sa) && !when(saturday, 6000, "satanist", sa), "Black Sabbath is the NIGHT window of Saturday (12542..23000), the Sabbath the sunlit one");
  ok(!when(saturday, 12541, "satanist", sa) && when(saturday, 12542, "satanist", sa) && when(saturday, 22999, "satanist", sa) && !when(saturday, 23000, "satanist", sa) && when(saturday, 23000, "christian", ch), "night window edges: 12542 on, 23000 off, and 23000 of Saturday is already Holy Sunday's sunlit window");
  ok(when(friday, 23500, "jewish", je) && when(saturday, 12541, "jewish", je) && !when(saturday, 12542, "jewish", je), "the Sabbath window edges: 23500 of the Friday on, dusk of the Saturday off");
  cfgOn(ch, false); ok(!when(sunday, 6000, "christian", ch), "with cfg.faith off a faith day is never active"); cfgOn(ch, true);
  D.setDailyAllowed("sabbath", false); ok(!when(saturday, 6000, "jewish", je), "the world switch for the Sabbath also stops the Jewish Sabbath"); D.setDailyAllowed("sabbath", true);
  ok(D.faithDayActive({ getDynamicProperty() { throw new Error("x"); } }, "christian") === false, "a broken player object answers false, never throws");

  // ---- Sabbath is per player when the religion system is on ----
  resetPlayers(); const d2 = mkDim(); const jew = mk(d2, "jewish", "sj"), gentile = mk(d2, "christian", "sg"), off = mkPlayer(d2, "so"), jewOff = mkPlayer(d2, "sjo"); F.setCirc(jewOff, 1); F.setFaith(jewOff, "jewish");
  cfgOn(off, false); cfgOn(jewOff, false); globalThis.__players = [jew, gentile, off, jewOff]; setTime(saturday, 6000); system.currentTick = 20000; D.daysTick(20000);
  ok(jew.music.length === 1 && gentile.music.length === 0, "faith ON: the song plays for the Jewish player only");
  ok(off.music.length === 0 && jewOff.music.length === 0, "religion system OFF (default): NO Sabbath for anybody, not even a player whose stored faith is Jewish: no song");
  ok(jew.msgs.some((m) => /SABBATH/.test(m)) && !gentile.msgs.some((m) => /SABBATH/.test(m)) && !off.msgs.some((m) => /SABBATH/.test(m)) && !jewOff.msgs.some((m) => /SABBATH/.test(m)), "the banner message goes to the Jewish player with the system on, to nobody else");
  const brk = (pl) => { const e = { player: pl, block: { typeId: "minecraft:stone" }, cancel: false }; fire("before.playerBreakBlock", e); return e.cancel; };
  ok(brk(jew) === true && brk(gentile) === false && brk(off) === false && brk(jewOff) === false, "work is forbidden for the Jew only; free for a Christian and for everybody while the religion system is off");
  const useE = (pl) => { const e = { player: pl, block: { typeId: "minecraft:crafting_table" }, itemStack: undefined, cancel: false }; fire("before.playerInteractWithBlock", e); return e.cancel; };
  system.currentTick += 50; ok(useE(jew) === true, "a workstation is work for the Jew"); ok(useE(gentile) === false, "...not for the Christian");
  const shearE = (pl) => { const e = { player: pl, target: {}, itemStack: { typeId: "minecraft:shears" }, cancel: false }; fire("before.playerInteractWithEntity", e); return e.cancel; };
  system.currentTick += 50; ok(shearE(gentile) === false && shearE(jew) === true, "shearing: free for the Christian, work for the Jew");
  // becoming Jewish in the middle of the day
  F.setCirc(gentile, 1); F.setFaith(gentile, "jewish", "test"); ok(gentile.music.length === 1 && gentile.msgs.some((m) => /SABBATH/.test(m)) && brk(gentile) === true, "converting to Judaism during the Sabbath starts the song, tells them and binds them at once");
  const stops0 = gentile.stops; F.setFaith(gentile, "atheist", "test"); ok(gentile.stops === stops0 + 1 && brk(gentile) === false, "leaving Judaism during the Sabbath stops the song and frees them");
  setTime(saturday, 13000); const j0 = jew.stops, g0 = gentile.stops; D.daysTick(30000); ok(jew.stops === j0 + 1 && gentile.stops === g0, "at dusk the music is stopped for the Jew only (the others' own music is not cut)");
  for (const p of [jew, gentile, off, jewOff]) D.daysForget(p.id);

  // ---- observe ----
  resetPlayers(); const d3 = mkDim(); const c2 = mk(d3, "christian", "oc"), m2 = mk(d3, "muslim", "om"), j2 = mk(d3, "jewish", "oj"), s2 = mk(d3, "satanist", "os"), a2 = mk(d3, "atheist", "oa"), t2 = mk(d3, "christian", "ot");
  ok(JSON.stringify(Object.keys(F.OBSERVANCE).sort()) === JSON.stringify(["christian", "jewish", "muslim", "satanist"]) && F.OBSERVANCE.christian.act === "communion" && F.OBSERVANCE.muslim.act === "hajj" && F.OBSERVANCE.jewish.act === "kippa" && F.OBSERVANCE.satanist.act === "babykill", "OBSERVANCE: Christian communion, Muslim hajj, Jewish kippa, Satanist babykill (the atheist has none yet)");
  system.currentTick = 100000; setTime(sunday, 6000);
  let r = F.observe(c2, "communion"); ok(r.ok && r.applied && c2.effects.length === 1 && c2.effects[0][0] === "absorption" && c2.effects[0][1] === 3600 && c2.msgs.some((m) => /Holy Sunday/.test(m)), "a Christian eating Communion on Holy Sunday gets the buff (placeholder: absorption " + JSON.stringify(c2.effects[0]) + ")");
  r = F.observe(c2, "communion"); ok(r.ok && !r.applied && c2.effects.length === 1, "the same act again inside 5 minutes: nothing (cooldown)");
  system.currentTick += F.OBSERVE_COOLDOWN - 1; ok(!F.observe(c2, "communion").applied, "...still cooling at 5 minutes minus one tick"); system.currentTick += 1; ok(F.observe(c2, "communion").applied && c2.effects.length === 2, "...allowed again after 6000 ticks");
  r = F.observe(t2, "hajj"); ok(!r.ok && !r.applied && t2.effects.length === 0, "the wrong act for your faith: refused (" + r.reason + ")");
  setTime(monday, 6000); r = F.observe(t2, "communion"); ok(!r.ok && /Holy Sunday/.test(r.reason) && t2.effects.length === 0, "the right act outside the day: refused (" + r.reason + ")");
  setTime(friday, 6000); ok(F.observe(m2, "hajj").applied && m2.effects[0][0] === "resistance", "Muslim, hajj, Friday: buff");
  setTime(saturday, 6000); ok(F.observe(j2, "kippa").applied && j2.effects[0][0] === "strength", "Jewish, kippa, Saturday daytime: buff");
  ok(!F.observe(s2, "babykill").applied, "Satanist at Saturday DAYTIME: refused (Black Sabbath is the night)"); setTime(saturday, 18000); ok(F.observe(s2, "babykill").applied && s2.effects[0][0] === "speed", "Satanist, babykill, Saturday night: buff");
  setTime(wednesday, 6000); r = F.observe(a2, "science"); ok(!r.ok && !r.applied && /no observance/.test(r.reason) && a2.effects.length === 0, "the atheist has no act: refused");
  setTime(sunday, 6000); cfgOn(t2, false); ok(!F.observe(t2, "communion").applied && t2.effects.length === 0, "with cfg.faith off nothing is given");
  const noFx = mk(d3, "christian", "ox"); noFx.addEffect = () => { throw new Error("no"); }; ok(F.observe(noFx, "communion").applied === true, "a failing addEffect never throws out of observe");
  F.faithForget("oc"); ok(F.observe(c2, "communion").applied, "faithForget clears the cooldown memory");
}
console.log(fails ? `\n${fails} FAILED` : "\nall passed");
process.exit(fails ? 1 : 0);
