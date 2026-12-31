// 2.31.0 THE CLAWED MOBS (T18 to T20). Giants: rear up as a warning, then attack whoever stays. Hunters: stalk slowly, then leap and slash.
// Chupacabra: goes for farm animals and players, leaps with open wings and heals from what it bites.
import { world, system } from "@minecraft/server";
import { warnOnce, stageOf } from "./util.js";
import { timed } from "./ruler.js";
import { isDancing } from "./boogie.js";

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
// The wild Therizinosaurus of today starts nothing. Come near and it warns, on the spot; go, and it turns its face away; stay or hit it, and it comes for you until you are gone.
// The blow lands when the claws of its clip come down, not when it touches you: there is time to step out.
export const KING = "qol:look_therizinosaurus_canon", KING_MOVE = { calm: 0, run: 1, warn: 2, blow: 3, snub: 5 };   // the numbers of qol:look_move
export const KING_LEASH = 28, KING_BLOW = 76, KING_CUTS = [35, 46], KING_DAMAGE = 14, KING_REACH = 4.5, KING_SNUB = 160, KING_TIRED = 400, KING_CRY = 30;
const cried = new Map();     // id -> tick of its last cry of pain; the other calls are in its clips
const EVENT = { warn: "qol:hold", blow: "qol:hold", snub: "qol:hold", calm: "qol:calm" };
const kings = new Map();     // id -> { m, s, at, foe, move, event, hit, was }
const exhibit = (m) => { try { return m.getTags().some((t) => t.startsWith("qolzoo_")); } catch { return false; } };
const man = (e) => e?.typeId === "minecraft:player";
const there = (e, m) => { try { return valid(e) && e.dimension.id === m.dimension.id && (man(e) ? prey(e) : true) && (e.getComponent("minecraft:health")?.currentValue ?? 1) > 0; } catch { return false; } };
function show(k, move, event) {
  k.move = move; k.event = event;
  try { k.m.triggerEvent(event); k.m.setProperty("qol:look_move", move); } catch (e) { warnOnce("king-show", e); }
}
function kingTo(k, s) {
  k.s = s; k.at = system.currentTick;
  show(k, KING_MOVE[s === "angry" ? "run" : s], EVENT[s] ?? (man(k.foe) ? "qol:chase_player" : "qol:chase"));
  if (s === "calm") kings.delete(k.m.id); else kings.set(k.m.id, k);
}
function kingCut(k, at, cut) {
  if (k.s !== "blow" || k.at !== at || !valid(k.m)) return;
  const m = k.m, y = m.getRotation().y * Math.PI / 180, near = new Map(there(k.foe, m) ? [[k.foe.id, k.foe]] : []);
  for (const p of world.getAllPlayers()) if (there(p, m)) near.set(p.id, p);
  for (const e of near.values()) {
    const x = e.location.x - m.location.x, z = e.location.z - m.location.z, d = Math.hypot(x, z);
    if (cut.has(e.id) || d > KING_REACH || Math.abs(e.location.y - m.location.y) > 4 || -x * Math.sin(y) + z * Math.cos(y) < 0) continue;
    cut.add(e.id); k.hit = system.currentTick;
    try { e.applyDamage(KING_DAMAGE, { cause: "entityAttack", damagingEntity: m }); } catch (err) { warnOnce("king-cut", err); }
  }
}
function kingBlow(k) {
  kingTo(k, "blow"); const at = k.at, cut = new Set();
  for (const t of KING_CUTS) system.runTimeout(() => { try { kingCut(k, at, cut); } catch (e) { warnOnce("king-cut", e); } }, t);
}
function kingThink(k, now) {
  const { m, foe } = k;
  if (!valid(m)) { kings.delete(m.id); return; }
  if (isDancing(m) || !there(foe, m)) { kingTo(k, "calm"); return; }
  const d = dist(foe.location, m.location), age = now - k.at;
  if (k.s === "warn") {
    face(m, foe);
    if (d > WARN_AT + 1) kingTo(k, "snub"); else if (age >= WARNING) { k.hit = now; kingTo(k, "angry"); }
  } else if (k.s === "snub") {
    if (d <= WARN_AT) kingTo(k, "warn"); else if (age >= KING_SNUB) kingTo(k, "calm");
  } else if (k.s === "blow") {
    if (age <= 20) face(m, foe);
    if (age >= KING_BLOW) kingTo(k, "angry");
  } else {
    const a = m.location, went = k.was ? Math.hypot(a.x - k.was.x, a.z - k.was.z) : 1; k.was = { ...a };
    if (d > KING_LEASH || now - k.hit > KING_TIRED) kingTo(k, "snub");
    else if (d <= KING_REACH - 0.5) kingBlow(k);
    else k.move = went > 0.3 || age <= 10 ? KING_MOVE.run : KING_MOVE.calm;      // held up by a wall it does not run on the spot
  }
  // a hand that taps for the next move changes nothing while it means it
  if (kings.has(m.id)) try { const have = m.getProperty("qol:look_move"); if (have !== k.move) { if (k.s === "angry" && [KING_MOVE.run, KING_MOVE.calm].includes(have)) m.setProperty("qol:look_move", k.move); else show(k, k.move, k.event); } } catch { /* */ }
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
  if (k.s === "blow" || (k.s === "angry" && there(k.foe, m))) return;
  k.foe = by; k.hit = system.currentTick; kingTo(k, "angry");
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
