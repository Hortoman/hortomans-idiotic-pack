// FOR CLAUDE: read ../HANDOFF.md and docs/MARS.md first. MARS (2.10.0): the game side of the cube planet; maths and terrain are in marsgeo.js (+ mars_data.js, real topography).
// - The dimension `qol:mars` is a custom VOID dimension (dimensions/mars.json). This script BUILDS the land chunk by chunk around whoever is there, with `fill` commands, remembered in world
//   properties "qol:mars2_<rx>_<rz>" (32 x 32 chunk regions, one '0'/'1' per chunk). Nothing is regenerated, so what you dig stays dug.
// - Each face is a separate slab with sheer sides. Jump or fall off an edge and, a few blocks down, you are put on the neighbouring face walking inwards (marsgeo.crossing).
// - Whenever the destination is not built yet, the player HOVERS there (held by teleport) until the ground exists. His own presence loads the chunks.
// - Getting there: menu Beta > Mars, `/scriptevent qol:mars go`, or the saucer's abduction. Home: stand 3 s on the gold pad, the menu, `/scriptevent qol:mars home`, or die.
// NOT TESTED IN GAME beyond: the 2.9.0 dimension loaded and teleports fired (owner, 2026-12-23).
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import * as G from "./marsgeo.js";

export const MARS_ID = "qol:mars", FOG_ID = "qol:mars_fog", BUILT_KEY = "qol:mars2_", HOME_KEY = "qol:mars_home", ON_KEY = "qol:on_mars";
export const RADIUS = 5, CMDS_PER_TICK = 200, PAD_TICKS = 60, HOVER_LIMIT = 1200, LIP = 6;
const PAD = { x: Math.floor(G.LANDING.x), z: Math.floor(G.LANDING.z) };

export function marsDim() {
  try { const d = world.getDimension(MARS_ID); return d && d.id === MARS_ID ? d : undefined; } catch { return undefined; }
}
// top of the generated land at a dimension position (clamped onto the face)
export function topAt(x, z) {
  const at = G.faceAt(x, z); if (!at) return undefined;
  const c = (a) => Math.max(0.5, Math.min(G.S - 0.5, Math.floor(a) + 0.5));
  return G.heightIn(at.f, c(at.u), c(at.v));
}
const onFace = (x, z) => { const at = G.faceAt(x, z); return !!at && at.u >= 0 && at.u < G.S && at.v >= 0 && at.v < G.S; };

// ---- built-map (persisted per region)
const regions = new Map(), changed = new Set();
const keyOf = (cx, cz) => BUILT_KEY + (cx >> 5) + "_" + (cz >> 5);
function region(cx, cz) {
  const k = keyOf(cx, cz); let r = regions.get(k);
  if (!r) { let s; try { s = world.getDynamicProperty(k); } catch {} r = typeof s === "string" && s.length === 1024 ? s.split("") : new Array(1024).fill("0"); regions.set(k, r); }
  return r;
}
export const isBuilt = (cx, cz) => region(cx, cz)[(cz & 31) * 32 + (cx & 31)] === "1";
function setBuilt(cx, cz) { region(cx, cz)[(cz & 31) * 32 + (cx & 31)] = "1"; changed.add(keyOf(cx, cz)); }
export function saveBuilt() { for (const k of changed) { try { world.setDynamicProperty(k, regions.get(k).join("")); changed.delete(k); } catch (e) { warnOnce("mars-save", e); } } }

// ---- the builder: one chunk at a time, CMDS_PER_TICK commands per tick
let queue = [], job;
export function plan(spots) {   // chunks wanted around the given positions [{x, z, r}], nearest first
  const want = new Map();
  for (const s of spots) {
    const cx = Math.floor(s.x / 16), cz = Math.floor(s.z / 16);
    for (let dx = -s.r; dx <= s.r; dx++) for (let dz = -s.r; dz <= s.r; dz++) {
      const x = cx + dx, z = cz + dz, k = x + "," + z, d = dx * dx + dz * dz;
      if (onFace(x * 16 + 8, z * 16 + 8) && !isBuilt(x, z) && !(want.get(k)?.d <= d)) want.set(k, { cx: x, cz: z, d });
    }
  }
  queue = [...want.values()].sort((a, b) => a.d - b.d);
  return queue.length;
}
const loaded = (dim, cx, cz) => { try { return !!dim.getBlock({ x: cx * 16 + 1, y: 1, z: cz * 16 + 1 }) && !!dim.getBlock({ x: cx * 16 + 14, y: 1, z: cz * 16 + 14 }); } catch { return false; } };
export const command = (b) => `fill ${b[0]} ${b[1]} ${b[2]} ${b[3]} ${b[4]} ${b[5]} ${b[6]}`;
export function buildTick(dim) {
  if (job && !loaded(dim, job.cx, job.cz)) job = undefined;   // walked away: started again later
  if (!job) {
    const i = queue.findIndex((q) => !isBuilt(q.cx, q.cz) && loaded(dim, q.cx, q.cz));
    if (i < 0) return;
    const [q] = queue.splice(i, 1), c = G.chunkBoxes(q.cx, q.cz);
    if (!c) return;
    job = { cx: q.cx, cz: q.cz, boxes: c.boxes, at: 0, failed: 0 };
  }
  for (let k = 0; k < CMDS_PER_TICK && job.at < job.boxes.length; k++, job.at++) {
    try { dim.runCommand(command(job.boxes[job.at])); } catch (e) { job.failed++; warnOnce("mars-fill", e); }
  }
  if (job.at >= job.boxes.length) { setBuilt(job.cx, job.cz); job = undefined; }
}
export const pendingJobs = () => queue.length + (job ? 1 : 0);
export function ready(x, z, r) {
  const cx = Math.floor(x / 16), cz = Math.floor(z / 16); let ok = 0, all = 0;
  for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) { if (!onFace((cx + dx) * 16 + 8, (cz + dz) * 16 + 8)) continue; all++; if (isBuilt(cx + dx, cz + dz)) ok++; }
  return { ok, all, done: ok === all };
}

// ---- going and coming back
const hover = new Map(), padArmed = new Map(), padTime = new Map();   // hover: player id -> { x, y, z, yaw, t0, hello }
const say = (p, m) => { try { p.sendMessage(m); } catch {} };
const bar = (p, m) => { try { p.onScreenDisplay.setActionBar(m); } catch {} };
const run = (p, c) => { try { p.runCommand(c); } catch {} };
const soft = (p, t) => { try { p.addEffect("slow_falling", t, { showParticles: false }); } catch {} };
export function marsPrepare() { return !!marsDim(); }
function rememberHome(p) {
  if (p.dimension.id === MARS_ID) return;
  const l = p.location; try { p.setDynamicProperty(HOME_KEY, JSON.stringify({ d: p.dimension.id, x: Math.floor(l.x) + 0.5, y: Math.floor(l.y), z: Math.floor(l.z) + 0.5 })); } catch {}
}
// Put the player at (x, z) on Mars: at once when the ground exists, otherwise hovering until it does.
function goTo(player, dim, x, z, yaw, hello) {
  const built = ready(x, z, 1).done, y = topAt(x, z) + (built ? 1.2 : 2);
  const o = { dimension: dim }; if (yaw !== undefined) o.rotation = { x: 0, y: yaw };
  try { player.teleport({ x, y, z }, o); } catch (e) { warnOnce("mars-go", e); return false; }
  soft(player, 100); padArmed.set(player.id, false); padTime.delete(player.id);   // being PUT on the pad never counts as walking onto it
  if (built) { if (hello) say(player, hello); } else hover.set(player.id, { x, y, z, t0: system.currentTick, hello });
  return true;
}
/** Start the trip to Mars. Returns false (and says why) when the game has no Mars dimension. home = optional {d,x,y,z} to come back to instead of where he stands now. */
export function marsEnter(player, home) {
  const dim = marsDim();
  if (!dim) { say(player, "§cThis game could not open the Mars dimension (it needs Minecraft 26.50 or newer). Tell Claude you saw this message."); return false; }
  if (player.dimension.id === MARS_ID) { say(player, "§7You are already on Mars."); return false; }
  if (home) { try { player.setDynamicProperty(HOME_KEY, JSON.stringify(home)); } catch {} } else rememberHome(player);
  if (!goTo(player, dim, PAD.x + 0.5, PAD.z + 0.5, 0, "§c§lMARS.§r §7The canyon is south of you. Stand on the §egold pad§7 for 3 seconds to go home.")) return false;
  try { player.setDynamicProperty(ON_KEY, true); } catch {}
  run(player, `fog @s push ${FOG_ID} qol_mars`);
  return true;
}
// Sights (menu): [title, latitude, longitude]
export const SPOTS = { olympus: ["Olympus Mons", 17.2, 226.2], canyon: ["The canyon floor", -10.5, 287], hellas: ["Hellas basin", -42, 70], pole: ["The north pole", 85, 280] };
export function marsGo(player, key) {
  const dim = marsDim();
  if (!dim || player.dimension.id !== MARS_ID) { say(player, "§7Go to Mars first."); return false; }
  if (key === "edge") { const f = G.FACES[0]; return goTo(player, dim, f.ox + G.S - 12.5, f.oz + G.S / 2 + 0.5, -90, "§7The edge is right ahead. Walk off it."); }
  if (key === "corner") { const f = G.FACES[0]; return goTo(player, dim, f.ox + G.S - 12.5, f.oz + G.S - 12.5, -45, "§7A corner of the world is right ahead."); }
  const [title, lat, lon] = SPOTS[key], p = G.place(lat, lon);
  return goTo(player, dim, Math.floor(p.x) + 0.5, Math.floor(p.z) + 0.5, undefined, `§7${title}.`);
}
function leftMars(player) {   // effects and fog off, whatever way he got out (pad, death, command)
  try { player.setDynamicProperty(ON_KEY, false); } catch {}
  run(player, "fog @s remove qol_mars");
  try { player.removeEffect("jump_boost"); } catch {}
  padArmed.delete(player.id); padTime.delete(player.id); hover.delete(player.id);
}
export function marsLeave(player) {
  if (player.dimension.id !== MARS_ID) { say(player, "§7You are not on Mars."); return false; }
  let h; try { h = JSON.parse(player.getDynamicProperty(HOME_KEY)); } catch {}
  let dim, to;
  try { if (h) { dim = world.getDimension(h.d.replace("minecraft:", "")); to = { x: h.x, y: h.y, z: h.z }; } } catch {}
  if (!dim) { dim = world.getDimension("overworld"); const s = world.getDefaultSpawnLocation(); to = { x: s.x + 0.5, y: s.y > 320 ? 100 : s.y, z: s.z + 0.5 }; }
  try { player.teleport(to, { dimension: dim }); } catch (e) { warnOnce("mars-leave", e); return false; }
  soft(player, 200);
  leftMars(player);
  say(player, "§a§oHome.");
  return true;
}

// ---- on Mars
const onPad = (l) => Math.abs(l.x - (PAD.x + 0.5)) <= 2.5 && Math.abs(l.z - (PAD.z + 0.5)) <= 2.5 && Math.abs(l.y - (topAt(PAD.x, PAD.z) + 1)) < 1.2;
function holding(p, h, tick) {
  if (tick % 2 === 0) { try { p.teleport({ x: h.x, y: h.y, z: h.z }); } catch {} }
  if (tick % 20 === 0) soft(p, 100);
  const r = ready(h.x, h.z, 1);
  if (r.done) { hover.delete(p.id); try { p.teleport({ x: h.x, y: topAt(h.x, h.z) + 1.2, z: h.z }); } catch {} if (h.hello) say(p, h.hello); }
  else if (system.currentTick - h.t0 > HOVER_LIMIT) { say(p, `§cMars did not get built in time (${r.ok}/${r.all} chunks). Tell Claude these numbers.`); hover.delete(p.id); marsLeave(p); }
  else if (tick % 10 === 0) bar(p, `§6Preparing the ground ${r.ok}/${r.all}`);
}
// Past an edge and a few blocks down (or far out): onto the neighbouring face.
export function overEdge(p, dim) {
  const l = p.location, at = G.faceAt(l.x, l.z);
  if (!at || onFace(l.x, l.z)) return false;
  soft(p, 60);   // no fall damage while going over
  const lip = topAt(l.x, l.z), out = Math.max(-at.u, at.u - G.S, -at.v, at.v - G.S);
  if (l.y > lip - LIP && out < 24) return false;
  const r = p.getRotation(), c = G.crossing(l.x, l.z, r.y);
  if (!c) return false;
  if (goTo(p, dim, c.x, c.z, c.yaw)) bar(p, `§6${c.to.name} face`);
  return true;
}
function marsPlayer(p, dim, tick) {
  const h = hover.get(p.id);
  if (h) return holding(p, h, tick);
  const l = p.location;
  if (!G.faceAt(l.x, l.z) || l.y < 4 || (onFace(l.x, l.z) && l.y < topAt(l.x, l.z) - 80)) {   // lost in the void (or dug through the crust): back up
    const x = G.faceAt(l.x, l.z) ? Math.max(G.faceAt(l.x, l.z).f.ox + 3, Math.min(G.faceAt(l.x, l.z).f.ox + G.S - 3, l.x)) : PAD.x + 0.5;
    const z = G.faceAt(l.x, l.z) ? Math.max(G.faceAt(l.x, l.z).f.oz + 3, Math.min(G.faceAt(l.x, l.z).f.oz + G.S - 3, l.z)) : PAD.z + 0.5;
    if (tick % 10 === 0 && goTo(p, dim, x, z)) say(p, "§7The void gives you back.");
    return;
  }
  if (tick % 2 === 0 && overEdge(p, dim)) return;
  if (tick % 40 === 0) { try { p.addEffect("jump_boost", 100, { amplifier: 1, showParticles: false }); } catch {} }
  if (tick % 5 === 0) {
    if (!onPad(l)) { padArmed.set(p.id, true); padTime.delete(p.id); }
    else if (padArmed.get(p.id)) {   // armed only after he has stepped off once, so arriving on the pad does not bounce him home
      const t = (padTime.get(p.id) ?? 0) + 5; padTime.set(p.id, t);
      bar(p, `§ehome in ${Math.max(0, Math.ceil((PAD_TICKS - t) / 20))}`);
      if (t >= PAD_TICKS) marsLeave(p);
    }
  }
}
export function marsTick(tick) {
  const players = world.getAllPlayers(), there = players.filter((p) => p.dimension.id === MARS_ID);
  if (tick % 20 === 0) for (const p of players) { try { if (p.dimension.id !== MARS_ID && p.getDynamicProperty(ON_KEY) === true) leftMars(p); } catch {} }
  if (!there.length) { if (tick % 100 === 0) saveBuilt(); return; }
  const dim = marsDim(); if (!dim) return;
  for (const p of there) { try { marsPlayer(p, dim, tick); } catch (e) { warnOnce("mars-player", e); } }
  if (tick % 10 === 0) plan(there.flatMap((p) => { const h = hover.get(p.id), l = p.location; return h ? [{ x: h.x, z: h.z, r: 1 }, { x: h.x, z: h.z, r: RADIUS }] : [{ x: l.x, z: l.z, r: RADIUS }]; }));
  try { buildTick(dim); } catch (e) { warnOnce("mars-build", e); }
  if (tick % 100 === 0) saveBuilt();
}
export function marsForget(id) { hover.delete(id); padArmed.delete(id); padTime.delete(id); }

export function initMars() {
  system.afterEvents.scriptEventReceive.subscribe((ev) => {
    if (ev.id !== "qol:mars") return;
    const p = ev.sourceEntity; if (!p || p.typeId !== "minecraft:player") return;
    if (ev.message.trim() === "home") marsLeave(p); else marsEnter(p);
  });
}
// test hook: forget everything in memory (the saved world properties stay)
export function marsReset() { regions.clear(); changed.clear(); queue = []; job = undefined; hover.clear(); padArmed.clear(); padTime.clear(); }
