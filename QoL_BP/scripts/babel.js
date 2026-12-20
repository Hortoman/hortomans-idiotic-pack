import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { showBanner } from "./events.js";
import { floorsTick } from "./babel_floors.js";
import { addIdiot } from "./idiot.js";

// Tower of Babel, Plan B step B1b (2.2.3, docs/BABEL.md 6b): tap-to-place test of the pack's .mcstructure pieces.
// Nothing here runs by itself; it is only the menu actions (Beta > Babel (test)). Every failure is written to chat in
// plain words so a screenshot shows what is wrong.
export const PIECES = {
  piece: [{ id: "qol:babel_test_a", dx: 0 }],                                        // 16 x 24 x 16: gold floor, lapis pillar, AIR room west, VOID east
  pair: [{ id: "qol:babel_pair_a", dx: 0 }, { id: "qol:babel_pair_b", dx: 8 }],      // two 8 x 8 x 8 cubes side by side (they carry the guessed jigsaw blocks)
};

export function placeTest(player, which) {
  const list = PIECES[which];
  if (!list) return { ok: false, lines: [`§cUnknown test: ${which}`] };
  const sm = world.structureManager;
  if (!sm || typeof sm.place !== "function") return { ok: false, lines: ["§cThis game's script API has no structureManager here (needs a newer @minecraft/server). Tell Claude this exact line."] };
  const f = player.location;
  const base = { x: Math.floor(f.x) + 3, y: Math.floor(f.y) - 3, z: Math.floor(f.z) + 3 };
  const lines = []; let good = 0;
  for (const p of list) {
    const at = { x: base.x + p.dx, y: base.y, z: base.z };
    try {
      sm.place(p.id, player.dimension, at, {});
      good++; lines.push(`§aPlaced ${p.id} at ${at.x} ${at.y} ${at.z}`);
    } catch (e) {
      warnOnce("babel:" + p.id, e);
      lines.push(`§cCould not place ${p.id}: ${e && e.message ? e.message : e}`);
    }
  }
  return { ok: good === list.length, lines };
}

export function placeAndTell(player, which) {
  const r = placeTest(player, which);
  try { for (const l of r.lines) player.sendMessage(l); } catch {}
  return r;
}

// ---------------------------------------------------------------------------------------------------------------------
// 2.3.0: the REAL tower, built AT ONCE by script. History: world generation placed the tower's solid blocks but never dug the pit (2.2.7 screenshot), and 2.2.8 completed it
// piece by piece (24 s, visible). Now world generation places ONLY a buried marker (8 x 8 x 3 gold at Y -62..-60, worldgen/structures/babel.json); this module
//   1. scans the loaded chunks around every player for the marker (a probe of each chunk's centre, then a lattice of step 8, cached per chunk),
//   2. adds nine ticking areas at once, waits until every piece's area is loaded, samples the terrain over the footprint,
//   3. picks one of three variants by the MEDIAN ground height (rim Y 64 / 88 / 112: same tower, the pit is 128 / 152 / 176 deep and always reaches Y -64) and refuses oceans,
//   4. places all nine pieces in the SAME tick (structureManager.place carves air), moves players who stand inside the footprint onto the rim, gives everybody near
//      Nausea + Resistance + Slow Falling ("a mighty tower makes you dizzy" explains the freeze), removes the ticking areas and records the site.
// The Beta button "Build Babel here" does steps 2-4 120 blocks east of you. Nothing here is tested in game except the 2.2.8 piece placement (the user saw it work).
export const TOWER_ROLES = { c: [1, 1], n: [0, 1], s: [2, 1], w: [1, 0], e: [1, 2], nw: [0, 0], ne: [0, 2], sw: [2, 0], se: [2, 2] };   // [row (z), col (x)]
export const TOWER_ORDER = ["c", "n", "s", "w", "e", "nw", "ne", "sw", "se"];
export const VARIANTS = [{ tag: "babela", rim: 64, max: 76 }, { tag: "babelb", rim: 88, max: 100 }, { tag: "babelc", rim: 112, max: 9999 }];   // `max` = highest median ground it serves
export const MARK_Y = -61, SCAN_R = 176, SCAN_EVERY = 20, POLL = 5, LOAD_TIMEOUT = 1200, RETRY_TICKS = 20, RETRIES = 5, NEAR = 260;
const SITES = "qol:babelSites", FAINT = "qol:babelFaint", DONE = "qol:babelDone";
let building = false;
const scanned = new Set();       // "dim:chunkX:chunkZ" of chunks whose lattice was probed

export function babelSites() {
  try { const a = JSON.parse(world.getDynamicProperty(SITES) || "[]"); return Array.isArray(a) ? a : []; } catch { return []; }
}
function addSite(cx, cz, st, rim) {      // st: "building", "done" or "no" (refused: ocean); one entry per tower, updated in place
  const a = babelSites(), k = a.findIndex((q) => Math.abs(q.x - cx) < 8 && Math.abs(q.z - cz) < 8);
  if (k >= 0) { a[k].st = st; if (rim !== undefined) a[k].rim = rim; } else a.push({ x: cx, z: cz, st, ...(rim !== undefined ? { rim } : {}) });
  try { world.setDynamicProperty(SITES, JSON.stringify(a)); } catch {}
}
const known = (x, z) => babelSites().some((s) => Math.abs(s.x - x) < 12 && Math.abs(s.z - z) < 12);
const say = (p, m) => { try { p.sendMessage(m); } catch {} };
function cmd(dim, c) { try { return dim.runCommand(c); } catch (e) { warnOnce("babelcmd", e); return null; } }
const probe = (dim, x, y, z) => { try { return dim.getBlock({ x, y, z }); } catch { return undefined; } };

export function pickVariant(median) { return VARIANTS.find((v) => median <= v.max) ?? VARIANTS[VARIANTS.length - 1]; }

// Ground height over the 192 x 192 footprint: a 12 x 12 grid. Returns { median, waterFrac, n }.
export function sampleTerrain(dim, cx, cz) {
  const hs = []; let water = 0;
  for (let gx = -88; gx <= 88; gx += 16) for (let gz = -88; gz <= 88; gz += 16) {
    try {
      const b = dim.getTopmostBlock({ x: cx + gx, z: cz + gz });
      if (!b) continue;
      hs.push(b.y);
      if (/water|ice|kelp/.test(b.typeId)) water++;
    } catch { /* unloaded */ }
  }
  hs.sort((a, b) => a - b);
  return { median: hs.length ? hs[hs.length >> 1] : 64, waterFrac: hs.length ? water / hs.length : 0, n: hs.length };
}

function areaOf(cx, cz, role) { const [row, col] = TOWER_ROLES[role]; return { ox: cx - 96 + col * 64, oz: cz - 96 + row * 64 }; }

// Players standing inside the footprint are put on the rim (the pit appears under their feet otherwise).
export function rescue(p, cx, cz, rim) {
  const l = p.location;
  if (l.x < cx - 96 || l.x > cx + 96 || l.z < cz - 96 || l.z > cz + 96 || l.y > rim + 24) return false;
  const d = { e: cx + 96 - l.x, w: l.x - (cx - 96), s: cz + 96 - l.z, n: l.z - (cz - 96) };
  const side = Object.keys(d).sort((a, b) => d[a] - d[b])[0];
  const clamp = (v, c) => Math.max(c - 88, Math.min(c + 88, v));
  const t = { x: clamp(l.x, cx), y: rim + 1, z: clamp(l.z, cz) };
  if (side === "e") t.x = cx + 92.5; else if (side === "w") t.x = cx - 92.5; else if (side === "s") t.z = cz + 92.5; else t.z = cz - 92.5;
  try { p.teleport(t); return true; } catch (e) { warnOnce("babel-rescue", e); return false; }
}

const near = (dim, cx, cz) => world.getAllPlayers().filter((p) => { try { return p.dimension.id === dim.id && Math.abs(p.location.x - cx) < NEAR && Math.abs(p.location.z - cz) < NEAR; } catch { return false; } });

// centre (cx, cz) = the master grid origin: the tower spans x cx-96..cx+95, z cz-96..cz+95, Y -64..319.
export function buildTower(dim, cx, cz, hint) {
  if (building) return false;
  const sm = world.structureManager;
  if (!sm || typeof sm.place !== "function") { for (const p of near(dim, cx, cz)) say(p, "§cNo structureManager in this script API. Tell Claude this exact line."); return false; }
  building = true;
  for (const p of near(dim, cx, cz)) {
    say(p, "§7§oYou feel dizzy... a mirage?");
    try { p.setDynamicProperty(FAINT, JSON.stringify({ x: cx, z: cz })); } catch {}     // if the game closes during the build, the player is carried to the gate on the next login
    try { p.addEffect("nausea", 400, { amplifier: 0, showParticles: false }); p.addEffect("resistance", 800, { amplifier: 4, showParticles: false }); p.addEffect("slow_falling", 800, { amplifier: 0, showParticles: false }); } catch (e) { warnOnce("babel-fx", e); }
  }
  const names = TOWER_ORDER.map((r, n) => "qolbabel" + n);
  const clean = () => { for (const nm of names) cmd(dim, `tickingarea remove ${nm}`); };
  TOWER_ORDER.forEach((role, n) => { const { ox, oz } = areaOf(cx, cz, role); cmd(dim, `tickingarea add ${ox} 64 ${oz} ${ox + 63} 64 ${oz + 63} ${names[n]}`); });
  let waited = 0;
  const wait = system.runInterval(() => {
    waited += POLL;
    const ready = TOWER_ORDER.every((role) => { const { ox, oz } = areaOf(cx, cz, role); return probe(dim, ox + 32, 64, oz + 32) !== undefined; });
    if (!ready && waited < LOAD_TIMEOUT) return;
    system.clearRun(wait);
    finish();
  }, POLL);
  function finish() {
    const ter = sampleTerrain(dim, cx, cz);
    if (ter.waterFrac > 0.3) {     // an ocean would pour into the pit
      addSite(cx, cz, "no"); clean(); building = false;
      for (const p of near(dim, cx, cz)) { say(p, "§7The ground shakes for a moment, and the water swallows whatever it was."); try { p.removeEffect("nausea"); } catch {} }
      return;
    }
    const v = pickVariant(ter.median);
    addSite(cx, cz, "building", v.rim);     // recorded BEFORE the pieces go in: a login after a crash still knows where the gate is
    let todo = TOWER_ORDER.slice(), tries = 0; const failed = {};
    const placeAll = () => {   // every piece in this tick; whatever fails is retried a little later
      const next = [];
      for (const role of todo) {
        const { ox, oz } = areaOf(cx, cz, role);
        try { sm.place(`qol:${v.tag}_${role}`, dim, { x: ox, y: -64, z: oz }, {}); delete failed[role]; }
        catch (e) { failed[role] = e && e.message ? e.message : String(e); next.push(role); }
      }
      todo = next;
      if (todo.length && ++tries <= RETRIES) { system.runTimeout(placeAll, RETRY_TICKS); return; }
      clean(); building = false;
      if (todo.length) {
        for (const p of near(dim, cx, cz)) say(p, `§cThe tower shudders and crumbles. §8[Babel ${v.tag}: ${todo.join(",")}: ${failed[todo[0]]}]`);
        warnOnce("babel-fail", new Error(JSON.stringify(failed)));
        return;
      }
      addSite(cx, cz, "done", v.rim);
      for (const p of near(dim, cx, cz)) arrive(p, { x: cx, z: cz, rim: v.rim });
    };
    placeAll();
  }
  return true;
}

// 2.3.1 (user): whoever was near the build "loses consciousness" and wakes at the OUTSIDE GATE of the tower (the pavilion on the north side), silently moved there so nobody can fall
// into the pit. The same happens on the next login after the game closed during the build (the FAINT property is still set); a few seconds later a banner says TOWER OF BABEL.
export function arrive(p, s) {
  try { p.setDynamicProperty(FAINT, undefined); } catch {}
  if (typeof s.rim !== "number") return false;
  try { p.teleport({ x: s.x + 0.5, y: s.rim + 1, z: s.z - 95.5 }, { dimension: world.getDimension("overworld"), rotation: { x: 8, y: 0 } }); } catch (e) { warnOnce("babel-arrive", e); return false; }
  say(p, "§7§oYou got overwhelmed and lost consciousness.");
  try { addIdiot(p, 3, "fainted at a tower"); } catch {}   // 2.4.0: a new idiot-meter case
  system.runTimeout(() => { try { showBanner(p.id, system.currentTick, 11); } catch {} try { p.playSound("random.explode", { volume: 0.5, pitch: 0.5 }); } catch {} }, 100);
  return true;
}
function faintCheck(p) {
  let f = null; try { f = JSON.parse(p.getDynamicProperty(FAINT) || "null"); } catch {}
  if (!f) return;
  const s = babelSites().find((q) => Math.abs(q.x - f.x) < 8 && Math.abs(q.z - f.z) < 8);
  if (!s || s.st === "no" || typeof s.rim !== "number") { try { p.setDynamicProperty(FAINT, undefined); } catch {} return; }
  if (building) return;       // the build of this very session is still going: it carries the player itself
  arrive(p, s);
}

// the Beta button: a tower 120 blocks east of the player (terrain sampled and variant chosen like everywhere else)
export function placeTower(player) { return buildTower(player.dimension, Math.floor(player.location.x) + 120, Math.floor(player.location.z), "manual"); }

// a lattice of gold at Y -61 means the marker; returns { cx, cz } or null. null also when a neighbouring chunk is not loaded yet (the corner would be wrong): retried later.
export function findMarker(dim, px, pz) {
  const c0x = Math.floor(px / 16), c0z = Math.floor(pz / 16), R = Math.ceil(SCAN_R / 16);
  let best = null;
  for (let dx = -R; dx <= R; dx++) for (let dz = -R; dz <= R; dz++) {
    const ccx = c0x + dx, ccz = c0z + dz, key = `${dim.id}:${ccx}:${ccz}`;
    if (scanned.has(key)) continue;
    const x0 = ccx * 16, z0 = ccz * 16;
    if (probe(dim, x0 + 8, MARK_Y, z0 + 8) === undefined) continue;      // not loaded: later
    let hit = null;
    for (const ox of [4, 12]) for (const oz of [4, 12]) { const b = probe(dim, x0 + ox, MARK_Y, z0 + oz); if (b && b.typeId === "minecraft:gold_block") hit = { x: x0 + ox, z: z0 + oz }; }
    if (!hit) { scanned.add(key); continue; }
    const gold = (x, z) => { const b = probe(dim, x, MARK_Y, z); return b === undefined ? null : b.typeId === "minecraft:gold_block"; };
    let mx = hit.x, mz = hit.z, bad = false;
    for (;;) { const g = gold(mx - 1, hit.z); if (g === null) { bad = true; break; } if (!g) break; mx--; }
    for (;;) { const g = gold(mx, mz - 1); if (g === null) { bad = true; break; } if (!g) break; mz--; }
    if (bad) continue;
    const site = { cx: mx + 4, cz: mz + 4, key };
    const d = Math.hypot(site.cx - px, site.cz - pz);
    if (!best || d < best.d) best = { ...site, d };
  }
  return best;
}

export function scanTick() {
  if (building) return;
  for (const player of world.getAllPlayers()) {
    try {
      const dim = player.dimension;
      if (dim.id !== "minecraft:overworld") continue;
      const f = findMarker(dim, player.location.x, player.location.z);
      if (!f) continue;
      scanned.add(f.key);
      if (known(f.cx, f.cz)) continue;
      buildTower(dim, f.cx, f.cz, "marker");
      return;
    } catch (e) { warnOnce("babel-scan", e); }
  }
}

export function whereBabel(player) {
  const a = babelSites().filter((s) => s.st !== "no");
  if (!a.length) { say(player, "§7No tower is known to you yet. Explore: they are rare, and one is found when you get near."); return; }
  const p = player.location;
  const best = a.map((s) => ({ s, d: Math.hypot(s.x - p.x, s.z - p.z) })).sort((u, v) => u.d - v.d)[0];
  const dx = best.s.x - p.x, dz = best.s.z - p.z;
  const dir = (Math.abs(dx) > 2 * Math.abs(dz) ? (dx > 0 ? "east" : "west") : Math.abs(dz) > 2 * Math.abs(dx) ? (dz > 0 ? "south" : "north") : (dz > 0 ? "south" : "north") + (dx > 0 ? "-east" : "-west"));
  say(player, `§6A mighty tower: x ${best.s.x}, z ${best.s.z}, about ${Math.round(best.d)} blocks ${dir} of you.`);
}

export function initBabel() {
  let first = true, n40 = 0;
  try { world.afterEvents.playerSpawn.subscribe((e) => { try { const p = e.player; system.runTimeout(() => { try { faintCheck(p); } catch (err) { warnOnce("babel-faint", err); } }, 100); } catch {} }); } catch (e) { warnOnce("babel-spawn", e); }
  system.runInterval(() => {
    try {
      if (first) { first = false; try { const d = world.getDimension("overworld"); for (let n = 0; n < 9; n++) cmd(d, `tickingarea remove qolbabel${n}`); } catch {} }   // leftovers of an interrupted build
      scanTick();
      if (++n40 % 2 === 0) floorsTick(babelSites());       // 2.3.1: fill the rooms near the players (every 40 ticks)
    } catch (e) { warnOnce("babel-tick", e); }
  }, SCAN_EVERY);
}
