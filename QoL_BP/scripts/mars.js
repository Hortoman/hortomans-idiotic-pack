// FOR CLAUDE: read ../HANDOFF.md and docs/MARS.md first. MARS (2.9.0): the game side of the cube planet; all the maths is in marsgeo.js.
// - The dimension `qol:mars` is a custom VOID dimension (dimensions/mars.json). This script BUILDS the land: chunk by chunk around whoever is there, with `fill` commands, remembered in the world property
//   "qol:mars_built" (one '0'/'1' per chunk). Nothing is ever regenerated, so what you dig stays dug.
// - Walking over the edge of a face: teleport to the same spot on the neighbouring face with the view turned (marsgeo.crossing). The strip beyond the edge already shows that face's land.
// - Getting there: marsEnter (menu Beta > Mars, `/scriptevent qol:mars go`, or the saucer's abduction). Getting home: stand 3 s on the gold/quartz pad, `/scriptevent qol:mars home`, or die.
// NOT TESTED IN GAME (mock test tests/mars_test.mjs): that the dimension JSON loads, that world.getDimension knows a custom id in this script API version, ticking areas and fill in a void dimension, the biome.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import * as G from "./marsgeo.js";

export const MARS_ID = "qol:mars", FOG_ID = "qol:mars_fog", BUILT_KEY = "qol:mars_built", HOME_KEY = "qol:mars_home", ON_KEY = "qol:on_mars";
export const RADIUS = 5, CMDS_PER_TICK = 150, PAD_TICKS = 60, AREA = "qolmars";
const N = (G.S + 2 * G.M) / 16;                      // chunks along one face square (24)
export const CHUNKS = 6 * N * N;
// landing spot: middle of face 0 (block coordinates)
export const LANDING = { x: G.FACES[0].ox + G.S / 2, z: G.FACES[0].oz + G.S / 2, y: G.BASE_Y + 1 };

export function marsDim() {
  try { const d = world.getDimension(MARS_ID); return d && d.id === MARS_ID ? d : undefined; } catch { return undefined; }
}

// ---- which chunk is which: index into the "built" string; undefined outside every face square
export function chunkIndex(cx, cz) {
  const at = G.faceAt(cx * 16 + 8, cz * 16 + 8); if (!at) return undefined;
  const i = cx - (at.f.ox - G.M) / 16, j = cz - (at.f.oz - G.M) / 16;
  return i >= 0 && j >= 0 && i < N && j < N ? { f: at.f, n: at.f.i * N * N + j * N + i } : undefined;
}

// ---- the fill commands of one chunk (pure: tested against marsgeo.column)
export function chunkCommands(f, cx, cz) {
  const x0 = cx * 16, z0 = cz * 16, out = [`fill ${x0} ${G.FLOOR_Y} ${z0} ${x0 + 15} ${G.FLOOR_Y} ${z0 + 15} bedrock`, `fill ${x0} ${G.FLOOR_Y + 1} ${z0} ${x0 + 15} ${G.SLAB_TOP} ${z0 + 15} stone`];
  const short = (id) => id.replace("minecraft:", "");
  for (let z = z0; z < z0 + 16; z++) {
    let run;
    const flush = () => { if (!run) return; const c = run.c; out.push(`fill ${run.a} ${G.SLAB_TOP + 1} ${z} ${run.b} ${c.top - 1} ${z} ${short(c.sub)}`, `fill ${run.a} ${c.top} ${z} ${run.b} ${c.top} ${z} ${short(c.surf)}`); };
    for (let x = x0; x < x0 + 16; x++) {
      const c = G.column(f, x + 0.5 - f.ox, z + 0.5 - f.oz);
      const dx = Math.abs(x - LANDING.x), dz = Math.abs(z - LANDING.z);
      if (f.i === 0 && dx <= 2 && dz <= 2) c.surf = dx <= 1 && dz <= 1 ? "minecraft:gold_block" : "minecraft:quartz_block";   // the way home
      if (run && run.c.top === c.top && run.c.sub === c.sub && run.c.surf === c.surf) run.b = x;
      else { flush(); run = { a: x, b: x, c }; }
    }
    flush();
  }
  return out;
}

// ---- built-map (persisted)
let built, dirty = false;
function load() { if (built) return; let s; try { s = world.getDynamicProperty(BUILT_KEY); } catch {} built = typeof s === "string" && s.length === CHUNKS ? s.split("") : new Array(CHUNKS).fill("0"); }
export const isBuilt = (n) => { load(); return built[n] === "1"; };
export const builtCount = () => { load(); return built.reduce((a, c) => a + (c === "1"), 0); };
function setBuilt(n) { load(); built[n] = "1"; dirty = true; }
export function saveBuilt() { if (!dirty) return; try { world.setDynamicProperty(BUILT_KEY, built.join("")); dirty = false; } catch (e) { warnOnce("mars-save", e); } }

// ---- the builder: one chunk job at a time, CMDS_PER_TICK commands per tick
const queue = [], queued = new Set();
let job;
export function want(cx, cz, first = false) {
  const c = chunkIndex(cx, cz); if (!c || isBuilt(c.n) || queued.has(c.n)) return false;
  queued.add(c.n); queue[first ? "unshift" : "push"]({ cx, cz, ...c }); return true;
}
const loaded = (dim, cx, cz) => { try { return !!dim.getBlock({ x: cx * 16 + 1, y: G.FLOOR_Y, z: cz * 16 + 1 }) && !!dim.getBlock({ x: cx * 16 + 14, y: G.FLOOR_Y, z: cz * 16 + 14 }); } catch { return false; } };
export function buildTick(dim) {
  if (!job) {
    for (let tries = 0; tries < queue.length && !job; tries++) {
      const q = queue.shift();
      if (!loaded(dim, q.cx, q.cz)) { queue.push(q); continue; }   // not loaded yet: later
      job = { ...q, cmds: chunkCommands(q.f, q.cx, q.cz), at: 0 };
    }
  }
  if (!job) return;
  if (!loaded(dim, job.cx, job.cz)) { queue.push({ cx: job.cx, cz: job.cz, f: job.f, n: job.n }); job = undefined; return; }
  for (let k = 0; k < CMDS_PER_TICK && job.at < job.cmds.length; k++, job.at++) {
    try { dim.runCommand(job.cmds[job.at]); } catch (e) { warnOnce("mars-fill", e); }   // "0 blocks filled" also lands here: harmless
  }
  if (job.at >= job.cmds.length) { setBuilt(job.n); queued.delete(job.n); job = undefined; }
}
export const pendingJobs = () => queue.length + (job ? 1 : 0);

// chunks around a position, nearest first
export function wantAround(x, z, r, first = false) {
  const cx = Math.floor(x / 16), cz = Math.floor(z / 16), list = [];
  for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) list.push([cx + dx, cz + dz, dx * dx + dz * dz]);
  list.sort((a, b) => (first ? b[2] - a[2] : a[2] - b[2]));   // unshift reverses, so push the far ones first
  for (const [a, b] of list) want(a, b, first);
}
export function ready(x, z, r) {
  const cx = Math.floor(x / 16), cz = Math.floor(z / 16); let ok = 0, all = 0;
  for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) { const c = chunkIndex(cx + dx, cz + dz); if (!c) continue; all++; if (isBuilt(c.n)) ok++; }
  return { ok, all, done: ok === all };
}

// ---- going and coming back
const going = new Map();   // player id -> { t0 }
const say = (p, m) => { try { p.sendMessage(m); } catch {} };
const run = (p, c) => { try { p.runCommand(c); } catch {} };
let areaUp = false;
export function marsPrepare() {
  const dim = marsDim(); if (!dim) return false;
  if (ready(LANDING.x, LANDING.z, 2).done) return true;
  if (!areaUp) { try { dim.runCommand(`tickingarea add circle ${LANDING.x} ${G.BASE_Y} ${LANDING.z} 4 ${AREA}`); areaUp = true; } catch (e) { warnOnce("mars-area", e); } }
  wantAround(LANDING.x, LANDING.z, 2, true);
  return true;
}
function rememberHome(p) {
  if (p.dimension.id === MARS_ID) return;
  const l = p.location; try { p.setDynamicProperty(HOME_KEY, JSON.stringify({ d: p.dimension.id, x: Math.floor(l.x) + 0.5, y: Math.floor(l.y), z: Math.floor(l.z) + 0.5 })); } catch {}
}
/** Start the trip to Mars. Returns false (and says why) when the game has no Mars dimension. home = optional {d,x,y,z} to come back to instead of where he stands now. */
export function marsEnter(player, home) {
  const dim = marsDim();
  if (!dim) { say(player, "§cThis game could not open the Mars dimension (it needs Minecraft 26.50 or newer). Tell Claude you saw this message."); return false; }
  if (player.dimension.id === MARS_ID) { say(player, "§7You are already on Mars."); return false; }
  if (home) { try { player.setDynamicProperty(HOME_KEY, JSON.stringify(home)); } catch {} } else rememberHome(player);
  marsPrepare(); going.set(player.id, { t0: system.currentTick });
  return true;
}
function arrive(player, dim) {
  player.teleport({ x: LANDING.x + 0.5, y: LANDING.y, z: LANDING.z + 0.5 }, { dimension: dim });
  try { player.setDynamicProperty(ON_KEY, true); } catch {}
  padArmed.set(player.id, false);
  run(player, `fog @s push ${FOG_ID} qol_mars`);
  say(player, "§c§lMARS.§r §7Six faces, no horizon to speak of. Stand on the §egold pad§7 for 3 seconds to go home.");
}
function leftMars(player) {   // effects and fog off, whatever way he got out (pad, death, command)
  try { player.setDynamicProperty(ON_KEY, false); } catch {}
  run(player, "fog @s remove qol_mars");
  try { player.removeEffect("jump_boost"); } catch {}
  padArmed.delete(player.id); padTime.delete(player.id);
}
export function marsLeave(player) {
  if (player.dimension.id !== MARS_ID) { say(player, "§7You are not on Mars."); return false; }
  let h; try { h = JSON.parse(player.getDynamicProperty(HOME_KEY)); } catch {}
  let dim, to;
  try { if (h) { dim = world.getDimension(h.d.replace("minecraft:", "")); to = { x: h.x, y: h.y, z: h.z }; } } catch {}
  if (!dim) { dim = world.getDimension("overworld"); const s = world.getDefaultSpawnLocation(); to = { x: s.x + 0.5, y: s.y > 320 ? 100 : s.y, z: s.z + 0.5 }; }
  try { player.teleport(to, { dimension: dim }); } catch (e) { warnOnce("mars-leave", e); return false; }
  try { player.addEffect("slow_falling", 200, { showParticles: false }); } catch {}
  leftMars(player);
  say(player, "§a§oHome.");
  return true;
}

// ---- on Mars
const padArmed = new Map(), padTime = new Map();
const onPad = (l) => Math.abs(l.x - (LANDING.x + 0.5)) <= 2.5 && Math.abs(l.z - (LANDING.z + 0.5)) <= 2.5 && Math.abs(l.y - LANDING.y) < 1.2;
export function crossIfOver(p) {
  const l = p.location, r = p.getRotation(), c = G.crossing(l.x, l.z, r.y);
  if (!c) return false;
  try { p.teleport({ x: c.x, y: l.y + 0.05, z: c.z }, { rotation: { x: r.x, y: c.yaw } }); } catch (e) { warnOnce("mars-cross", e); return false; }
  try { p.onScreenDisplay.setActionBar(`§7${c.to.name} face`); } catch {}
  return true;
}
function marsPlayer(p, tick) {
  const l = p.location;
  if (l.y < G.FLOOR_Y - 8 || (!G.faceAt(l.x, l.z) && tick % 20 === 0)) {   // fell into the void between the faces: back to the pad
    try { p.teleport({ x: LANDING.x + 0.5, y: LANDING.y + 1, z: LANDING.z + 0.5 }); say(p, "§7The void gives you back."); } catch {}
    return;
  }
  if (tick % 4 === 0) crossIfOver(p);
  if (tick % 10 === 0) wantAround(p.location.x, p.location.z, RADIUS);
  if (tick % 40 === 0) { try { p.addEffect("jump_boost", 100, { amplifier: 1, showParticles: false }); } catch {} }
  if (tick % 5 === 0) {
    if (!onPad(l)) { padArmed.set(p.id, true); padTime.delete(p.id); }
    else if (padArmed.get(p.id)) {   // armed only after he has stepped off once, so arriving on the pad does not bounce him home
      const t = (padTime.get(p.id) ?? 0) + 5; padTime.set(p.id, t);
      try { p.onScreenDisplay.setActionBar(`§ehome in ${Math.max(0, Math.ceil((PAD_TICKS - t) / 20))}`); } catch {}
      if (t >= PAD_TICKS) marsLeave(p);
    }
  }
}
export function marsTick(tick) {
  const players = world.getAllPlayers(), there = [], dim = going.size || players.some((p) => p.dimension.id === MARS_ID) ? marsDim() : undefined;
  for (const p of players) {
    try {
      if (p.dimension.id === MARS_ID) { there.push(p); marsPlayer(p, tick); }
      else if (tick % 20 === 0 && p.getDynamicProperty(ON_KEY) === true) leftMars(p);
      const g = going.get(p.id);
      if (g && dim) {
        const r = ready(LANDING.x, LANDING.z, 2);
        if (r.done) { going.delete(p.id); arrive(p, dim); }
        else if (tick - g.t0 > 600) { going.delete(p.id); say(p, `§cMars did not get built in time (${r.ok}/${r.all} chunks). Tell Claude these numbers.`); }
        else if (tick % 10 === 0) { try { p.onScreenDisplay.setActionBar(`§cPreparing Mars ${r.ok}/${r.all}`); } catch {} }
      }
    } catch (e) { warnOnce("mars-player", e); }
  }
  if (dim && (there.length || going.size)) buildTick(dim);
  if (areaUp && !going.size && ready(LANDING.x, LANDING.z, 2).done && dim) { try { dim.runCommand(`tickingarea remove ${AREA}`); } catch {} areaUp = false; }
  if (tick % 100 === 0) saveBuilt();
}
export function marsForget(id) { going.delete(id); padArmed.delete(id); padTime.delete(id); }

export function initMars() {
  system.afterEvents.scriptEventReceive.subscribe((ev) => {
    if (ev.id !== "qol:mars") return;
    const p = ev.sourceEntity; if (!p || p.typeId !== "minecraft:player") return;
    if (ev.message.trim() === "home") marsLeave(p); else marsEnter(p);
  });
}
// test hook: forget everything in memory (the saved world properties stay)
export function marsReset() { built = undefined; dirty = false; queue.length = 0; queued.clear(); job = undefined; going.clear(); padArmed.clear(); padTime.clear(); areaUp = false; }
