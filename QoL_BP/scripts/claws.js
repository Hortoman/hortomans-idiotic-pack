// 2.31.0 THE CLAWED MOBS (T18 to T20). Giants: rear up as a warning, then attack whoever stays. Hunters: stalk slowly, then leap and slash.
// Chupacabra: goes for farm animals and players, leaps with open wings and heals from what it bites.
import { world, system } from "@minecraft/server";
import { warnOnce, stageOf } from "./util.js";
import { timed } from "./ruler.js";
import { isDancing } from "./boogie.js";
import { bareName } from "./hp.js";

export const GIANTS = ["qol:gigantoraptor", "qol:therizinosaurus", "qol:deinocheirus"];
export const HUNTERS = ["qol:maip", "qol:baryonyx", "qol:saurophaganax"];
export const CHUPA = "qol:chupacabra";
export const WARN_AT = 14, WARNING = 60, STALK = 24, LEAP_AT = 9, AGAIN = 80, DRAIN = 4;
const state = new Map();     // id -> { s, at }
const leapt = new Map();     // id -> tick
const posing = new Map();    // id -> { m, until }

const valid = (e) => { try { return !!e && (e.isValid === true || e.isValid?.() === true); } catch { return false; } };
const prey = (p) => { try { const g = String(p.getGameMode()).toLowerCase(); return g !== "creative" && g !== "spectator"; } catch { return true; } };
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
function become(m, s) {
  if (state.get(m.id)?.s === s) return;
  state.set(m.id, { s, at: system.currentTick });
  try { m.triggerEvent(`qol:${s}`); } catch (e) { warnOnce("claw-state", e); }
}
function pose(m, ticks) {
  try { m.setProperty("qol:strike", true); } catch { /* */ }
  posing.set(m.id, { m, until: system.currentTick + ticks });
}
export function leapAt(m, t) {
  if (system.currentTick - (leapt.get(m.id) ?? -AGAIN) < AGAIN) return false;
  leapt.set(m.id, system.currentTick);
  const x = t.location.x - m.location.x, z = t.location.z - m.location.z, n = Math.hypot(x, z) || 1;
  const wings = m.typeId === CHUPA;
  try { m.applyImpulse({ x: (x / n) * (wings ? 0.9 : 1.4), y: wings ? 0.7 : 0.35, z: (z / n) * (wings ? 0.9 : 1.4) }); } catch (e) { warnOnce("claw-leap", e); }
  pose(m, 30);
  return true;
}
const face = (m, t) => { try { m.setRotation({ x: 0, y: Math.atan2(-(t.location.x - m.location.x), t.location.z - m.location.z) * 180 / Math.PI }); } catch { /* */ } };
export function clawStep() {
  const now = system.currentTick;
  for (const [id, a] of posing) if (now >= a.until || !valid(a.m)) { if (valid(a.m)) try { a.m.setProperty("qol:strike", false); } catch { /* */ } posing.delete(id); }
  const players = world.getAllPlayers().filter(prey), seen = new Map();
  for (const p of world.getAllPlayers()) {
    try { for (const m of p.dimension.getEntities({ families: ["qol_claw"], location: p.location, maxDistance: STALK + 8 })) seen.set(m.id, m); } catch { /* */ }
  }
  for (const m of seen.values()) {
    if (stageOf(m) === 0) continue;   // the young only wander
    if (!valid(m) || m.hasTag?.("qolzoo_fight") || m.hasTag?.("qolzoo_calm")) continue;
    let t, d = Infinity;
    for (const p of players) { if (p.dimension.id !== m.dimension.id) continue; const n = dist(p.location, m.location); if (n < d) { d = n; t = p; } }
    const was = state.get(m.id), s = was?.s, near = !!t && Math.abs(t.location.y - m.location.y) <= 5;
    if (!t || d > STALK + 4) { become(m, "roam"); continue; }
    if (GIANTS.includes(m.typeId)) {
      if (s === "pounce") continue;                                  // once angry it stays angry until you are gone
      if (d > WARN_AT) { become(m, "roam"); continue; }
      face(m, t);
      if (s !== "watch") { become(m, "watch"); pose(m, WARNING - 10); }
      else if (now - was.at >= WARNING) become(m, "pounce");
    } else if (HUNTERS.includes(m.typeId)) {
      if (d <= LEAP_AT && near) { become(m, "pounce"); if (d > 3) leapAt(m, t); }
      else if (s !== "pounce") become(m, d <= STALK ? "stalk" : "roam");
    } else {
      become(m, d <= 16 ? "pounce" : "roam");
      if (d <= LEAP_AT && d > 3 && near) leapAt(m, t);
    }
  }
}
// The wild Therizinosaurus of today starts nothing. Come near and it warns, on the spot; go, and it turns its face away.
// Stay or hit it, and first it only wants you gone: it runs at you and shoves you away, and stands there with its claws up. Who is still there after that, or keeps hitting, gets the heavy blow.
// The blow lands when the claws of its clip come down, not when it touches you: there is time to step out. After it the animal is spent for a moment: time to go. Who comes straight back before its face may get a quick slap.
export const KING = "qol:look_therizinosaurus_canon", KING_MOVE = { calm: 0, run: 1, warn: 2, blow: 3, slap: 4, snub: 5 };   // the numbers of qol:look_move
export const KING_LEASH = 28, KING_BLOW = 76, KING_CUTS = [35, 46], KING_REACH = 4.5, KING_SNUB = 160, KING_TIRED = 400, KING_CRY = 30;
export const KING_TOUCH = 2.8, KING_ROOM = 60, KING_SPENT = 40, KING_OPEN = 56, KING_SLAP = 24, KING_SLAP_HIT = 10, KING_SLAPS = 0.5;   // how near the shove is; ticks it stands after it, and after a blow; from which tick of a blow one may be slapped, how long a slap is, when it lands, how often it comes
export const KING_PUSH = { far: 3.5, up: 0.4, edge: 0.6 };    // 3.5 is 7 blocks, measured on the official server: the game makes only 0.4 of it into speed. edge: the push where the ground behind you ends, a block
// What a player without armour really loses, in health (two for a heart). The game changes a mob's blow with the difficulty; so it was on the official server (tools/check/king_harm.js: 10 asked is 6, 10 and 15).
export const KING_TAKES = { blow: { Easy: 6, Normal: 10, Hard: 14 }, shove: { Easy: 1, Normal: 2, Hard: 2 }, slap: { Easy: 1, Normal: 1, Hard: 1 } }, KING_DAMAGE = 14;   // KING_DAMAGE: against other animals
export const GAME_SCALES = true;
/** What to ask of the game so that `kind` takes what the table says: on Easy it makes n into n / 2 + 1 if that is less, on Hard half more. */
export function kingAsks(kind, level) {
  const want = KING_TAKES[kind][level] ?? KING_TAKES[kind].Easy;
  if (!GAME_SCALES || level === "Normal") return want;
  return level === "Hard" ? want / 1.5 : want <= 2 ? want : (want - 1) * 2;
}
const cried = new Map();     // id -> tick of its last cry of pain; the other calls are in its clips
const EVENT = { warn: "qol:hold", stand: "qol:hold", blow: "qol:hold", spent: "qol:hold", slap: "qol:hold", snub: "qol:hold", calm: "qol:calm" };
const MOVE = { angry: "run", stand: "warn", spent: "calm" };   // a state that shows the clip of another
const kings = new Map();     // id -> { m, s, at, foe, move, event, hit, was, shoved, out, rolled, way, climbs }
const exhibit = (m) => { try { return m.getTags().some((t) => t.startsWith("qolzoo_")); } catch { return false; } };
const man = (e) => e?.typeId === "minecraft:player";
const there = (e, m) => { try { return valid(e) && e.dimension.id === m.dimension.id && (man(e) ? prey(e) : true) && (e.getComponent("minecraft:health")?.currentValue ?? 1) > 0; } catch { return false; } };
/** In which state it is, for the lab and the tests. */
export const kingState = (id) => kings.get(id)?.s ?? "calm";
function show(k, move, event) {
  k.move = move; k.event = event;
  try { k.m.triggerEvent(event); k.m.setProperty("qol:look_move", move); } catch (e) { warnOnce("king-show", e); }
}
function kingTo(k, s) {
  k.s = s; k.at = system.currentTick; k.way = []; k.climbs = false; k.was = undefined;
  show(k, KING_MOVE[MOVE[s] ?? s], EVENT[s] ?? (man(k.foe) ? "qol:chase_player" : "qol:chase"));
  if (s === "calm") kings.delete(k.m.id); else kings.set(k.m.id, k);
}
/** How far e is, and whether it stands before the animal (1 right in front, 0 at its side). */
function facing(m, e) {
  const y = m.getRotation().y * Math.PI / 180, x = e.location.x - m.location.x, z = e.location.z - m.location.z, d = Math.hypot(x, z);
  return { d, x, z, high: Math.abs(e.location.y - m.location.y) > 4, front: (-x * Math.sin(y) + z * Math.cos(y)) / (d || 1) };
}
function harm(m, e, kind) {
  bareName(m);                                                 // the death message reads the name tag
  try { e.applyDamage(man(e) ? kingAsks(kind, world.getDifficulty()) : KING_DAMAGE, { cause: "entityAttack", damagingEntity: m }); } catch (err) { warnOnce("king-cut", err); }
}
function kingCut(k, at, cut) {
  if (k.s !== "blow" || k.at !== at || !valid(k.m)) return;
  const m = k.m, near = new Map(there(k.foe, m) ? [[k.foe.id, k.foe]] : []);
  if (!k.only) for (const p of world.getAllPlayers()) if (there(p, m)) near.set(p.id, p);
  for (const e of near.values()) {
    const f = facing(m, e);
    if (cut.has(e.id) || f.d > KING_REACH || f.high || f.front < 0) continue;
    cut.add(e.id); k.hit = system.currentTick; harm(m, e, "blow");
  }
}
const soon = (f, t) => system.runTimeout(() => { try { f(); } catch (e) { warnOnce("king-cut", e); } }, t);
function kingBlow(k) {
  kingTo(k, "blow"); k.out = k.rolled = false; const at = k.at, cut = new Set();
  for (const t of KING_CUTS) soon(() => kingCut(k, at, cut), t);
}
/** Is there ground to land on behind him, as far as the push goes? Water will do; a drop of four or anything that burns will not. */
function landing(e, x, z) {
  const a = e.location;
  for (const d of [3, 6, 9]) {
    let found = false;
    for (let h = 1; h >= -4 && !found; h--) { const id = e.dimension.getBlock({ x: Math.floor(a.x + x * d), y: Math.floor(a.y) + h, z: Math.floor(a.z + z * d) })?.typeId; if (id && /lava|fire|magma|campfire/.test(id)) return false; found = !!id && !/air$|_grass$|fern$|^minecraft:(fern|bush|leaf_litter)$/.test(id); }
    if (!found) return false;
  }
  return true;
}
function kingShove(k) {
  const { m, foe } = k, f = facing(m, foe), n = f.d || 1, x = f.x / n, z = f.z / n;
  k.shoved = true; k.hit = system.currentTick; harm(m, foe, "shove");
  let far = KING_PUSH.edge; try { if (landing(foe, x, z)) far = KING_PUSH.far; } catch { /* land that is not loaded: the small push */ }
  try { foe.applyKnockback({ x: x * far, z: z * far }, far === KING_PUSH.far ? KING_PUSH.up : 0.2); } catch (e) { warnOnce("king-shove", e); }
  kingTo(k, "stand");
}
function kingSlap(k) {
  kingTo(k, "slap"); const at = k.at;
  soon(() => { if (k.s !== "slap" || k.at !== at || !valid(k.m) || !there(k.foe, k.m)) return; const f = facing(k.m, k.foe); if (f.d <= KING_REACH && !f.high && f.front > 0.5) harm(k.m, k.foe, "slap"); }, KING_SLAP_HIT);
}
/** After a blow: he was out of reach, and is back before its face. Asked once for each blow. */
function comesBack(k) {
  const f = facing(k.m, k.foe);
  if (f.d > KING_REACH) { k.out = true; return false; }
  if (!k.out || k.rolled || f.front <= 0.5 || f.high) return false;
  k.rolled = true; return Math.random() < KING_SLAPS;
}
// Uphill it is slower: two blocks up within its last six of way. It gets its pace back once the last three and a half are level.
const HILL = { rise: 2, over: 6, level: 3.5 };
function slope(k, went) {
  const y = k.m.location.y, way = k.way, last = way.at(-1)?.d ?? 0; way.push({ d: last + went, y });
  while (way.length > 1 && way[0].d < last + went - HILL.over) way.shift();
  const up = y - Math.min(...way.map((w) => w.y)) >= HILL.rise - 0.1, level = y - Math.min(...way.filter((w) => w.d >= last + went - HILL.level).map((w) => w.y)) < 0.9, climbs = k.climbs ? !level : up && !level;
  if (climbs !== k.climbs) { k.climbs = climbs; try { k.m.triggerEvent(climbs ? "qol:uphill" : "qol:level"); } catch (e) { warnOnce("king-hill", e); } }
}
function kingThink(k, now) {
  const { m, foe } = k;
  if (!valid(m)) { kings.delete(m.id); return; }
  if (isDancing(m) || !there(foe, m)) { kingTo(k, "calm"); return; }
  const d = dist(foe.location, m.location), age = now - k.at;
  if (k.s === "warn" || k.s === "stand") {
    face(m, foe);
    if (d > WARN_AT + 1) kingTo(k, "snub"); else if (age >= (k.s === "warn" ? WARNING : KING_ROOM)) { k.hit = now; kingTo(k, "angry"); }
  } else if (k.s === "snub") {
    if (d <= WARN_AT) { k.shoved = false; kingTo(k, "warn"); } else if (age >= KING_SNUB) kingTo(k, "calm");
  } else if (k.s === "blow") {
    if (age <= 20) face(m, foe);
    if (man(foe) && age > KING_CUTS[1] && age < KING_OPEN) k.out ||= facing(m, foe).d > KING_REACH;
    else if (man(foe) && age >= KING_OPEN && comesBack(k)) kingSlap(k);
    else if (age >= KING_BLOW) kingTo(k, man(foe) ? "spent" : "angry");
  } else if (k.s === "spent") {
    if (comesBack(k)) kingSlap(k); else if (age >= KING_SPENT) kingTo(k, d > WARN_AT + 1 ? "snub" : "angry");
  } else if (k.s === "slap") {
    if (age <= 5) face(m, foe);
    if (age >= KING_SLAP) kingTo(k, "spent");
  } else {
    const a = m.location, went = k.was ? Math.hypot(a.x - k.was.x, a.z - k.was.z) : 1; k.was = { ...a }; slope(k, went);
    if (d > KING_LEASH || now - k.hit > KING_TIRED) kingTo(k, "snub");
    else if (man(foe) && !k.shoved) { if (d <= KING_TOUCH && age >= 10) kingShove(k); else k.move = went > 0.3 || age <= 10 ? KING_MOVE.run : KING_MOVE.calm; }
    else if (d <= KING_REACH - 0.5) kingBlow(k);
    else k.move = went > 0.3 || age <= 10 ? KING_MOVE.run : KING_MOVE.calm;      // held up by a wall it does not run on the spot
  }
  // a hand that taps for the next move changes nothing while it means it
  if (kings.has(m.id)) try { const have = m.getProperty("qol:look_move"); if (have !== k.move) { if (k.s === "angry" && [KING_MOVE.run, KING_MOVE.calm].includes(have)) m.setProperty("qol:look_move", k.move); else { show(k, k.move, k.event); k.climbs = false; } } } catch { /* */ }
}
/** For the scenes of the zoo's hall (lab_scenes.js): this animal does this to this player now, and only to them. From here on it is the same fight as in the wild. shoved: it has pushed them away already, so the blow comes next. */
export function kingLab(m, foe, s, shoved = true) {
  const k = Object.assign(kings.get(m.id) ?? { m }, { foe, shoved, hit: system.currentTick, only: true, rolled: true, out: false });
  if (s === "blow") kingBlow(k); else if (s === "slap") kingSlap(k); else kingTo(k, s);
}
export function kingStep() {
  const now = system.currentTick;
  if (now % 20 < 5) for (const p of world.getAllPlayers()) {
    if (!prey(p)) continue;
    let seen = []; try { seen = p.dimension.getEntities({ type: KING, location: p.location, maxDistance: WARN_AT }); } catch { /* */ }
    for (const m of seen) if (!kings.has(m.id) && valid(m) && Math.abs(p.location.y - m.location.y) <= 5 && !exhibit(m) && !isDancing(m)) kingTo({ m, foe: p, hit: now }, "warn");
  }
  for (const k of [...kings.values()]) kingThink(k, now);
}
function kingHurt(m, by) {
  const now = system.currentTick;
  if (now - (cried.get(m.id) ?? -KING_CRY) >= KING_CRY) { if (cried.size > 50) cried.clear(); cried.set(m.id, now); try { m.dimension.playSound("qol.therizinosaurus.hurt", m.location); } catch { /* it died of it */ } }
  if (!by || by.id === m.id || !there(by, m) || exhibit(m) || isDancing(m)) return;
  const k = kings.get(m.id) ?? { m };
  if (["blow", "spent", "slap"].includes(k.s) || (k.s === "angry" && there(k.foe, m))) return;
  if (k.s === "stand" && k.foe?.id === by.id && now - k.at < 20) return;      // a hit already on its way when he was shoved
  k.foe = by; k.hit = now; kingTo(k, "angry");
}
export function onHurt(e) {
  const m = e.hurtEntity, by = e.damageSource?.damagingEntity;
  if (m?.typeId === KING) kingHurt(m, by);
  if ((GIANTS.includes(m?.typeId) || HUNTERS.includes(m?.typeId) || m?.typeId === CHUPA) && by?.typeId === "minecraft:player") become(m, "pounce");
  if (by?.typeId === CHUPA && e.damageSource.cause === "entityAttack" && valid(by)) {      // it drinks
    try { const h = by.getComponent("minecraft:health"); h.setCurrentValue(Math.min(h.effectiveMax, h.currentValue + DRAIN)); } catch (err) { warnOnce("claw-drain", err); }
  }
}
export function initClaws() {
  world.afterEvents.entityHurt.subscribe((e) => { try { onHurt(e); } catch (err) { warnOnce("claw-hurt", err); } });
  system.runInterval(timed("claws", () => { try { clawStep(); } catch (e) { warnOnce("claw-step", e); } try { kingStep(); } catch (e) { warnOnce("king-step", e); } }), 5);
}
