// THE CENOTE where the pale hydra lies. 2.92.0 (owner 2026-12-31): a round cavern full of pillars, one long shaft from the surface straight down over the boss so that daylight falls on it, a stream in by one tunnel and out by another,
// joined to caves the game made. cenote_plan.js draws it; this file chooses where, looks at the land, digs, dresses it and lays the hydra in it. One hydra for each cave, for good.
// Dug by script and not by world generation, because the hole has to end at whatever height the land has, and the tunnels have to find caves that exist. NOT TESTED IN GAME.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";
import { timed } from "./ruler.js";
import { chance } from "./nests.js";
import { babelSites, direction } from "./babel.js";
import { design, columns, runs, finery, water } from "./cenote_plan.js";
import { layAsleep, strays } from "./hydra.js";

export const REGION = 640, SHARE = 0.5;          // one place in each 640 by 640 blocks as with Babel; half of them, since Babel wants plains, desert or savanna and this takes any land
export const SEEN = 130, TRIES = 4, BUSY = 30;  // it is dug when somebody is this near; places looked at in each region before it goes without; columns for each tick
const KEY = "qol:cenotes2", OLD = "qol:cenotes", MAX = 200;          // the first list held refusals that were wrong (copper ore was taken for a building): only its caves are kept
const NOT_GROUND = /(leaves|_log|_wood|_stem|mushroom|bamboo|vine|short_grass|tall_grass|tallgrass|fern|flower|poppy|dandelion|tulip|orchid|allium|daisy|cornflower|bush|lily|rose|peony|lilac|snow_layer|:air|cactus|reeds|sugar_cane|pumpkin|melon_block|petals|litter)/;
const MADE = /(planks|cobblestone_wall|brick|chest|furnace|crafting|torch|_bed$|:bed$|door|glass|wool$|concrete|lantern|rail$|fence|slab|stairs|farmland|barrel|beacon|command|qol:|bookshelf|hopper|grass_path|obsidian|spawner|reinforced|polished_|chiseled|smooth_stone|purpur|quartz_block|:iron_block|:gold_block|:diamond_block|copper_block|cut_copper|copper_bulb|copper_grate)/;
// below ground a mineshaft may be cut through; what somebody lives in, strongholds, trial chambers and the ancient city may not
const HOME = /(brick|tiles|chest$|furnace|crafting|_bed$|:bed$|glass|wool$|concrete|barrel|beacon|command|qol:|bookshelf|hopper|obsidian|spawner|vault|sculk_shrieker|reinforced|copper_block|cut_copper|copper_bulb|copper_grate|smooth_stone|quartz_block|:iron_block|:gold_block|:diamond_block)/;
const LOOSE = /water|lava|gravel|sand$|concrete_powder/, ROCK = /stone|deepslate|granite|diorite|andesite|tuff|dirt|dripstone|calcite|sand|clay|terracotta|ore$|gravel|mud|moss|basalt|grass_block/;
let cache, job; const list = () => { if (!cache) { const read = (k) => { try { return JSON.parse(world.getDynamicProperty(k) || "{}"); } catch { return {}; } }; cache = world.getDynamicProperty(KEY) === undefined ? Object.fromEntries(Object.entries(read(OLD)).filter(([, s]) => s.st !== "no")) : read(KEY); } return cache; };
const save = () => { const k = Object.keys(list()), no = k.filter((q) => cache[q].st === "no"); for (let i = 0; i < k.length - MAX && i < no.length; i++) delete cache[no[i]]; try { world.setDynamicProperty(KEY, JSON.stringify(cache)); } catch (e) { warnOnce("cenote-save", e); } };
const put = (key, v) => { list()[key] = { ...list()[key], ...v }; save(); return cache[key]; };
const cmd = (dim, c) => { try { return dim.runCommand(c); } catch (e) { warnOnce("cenote-cmd", e); } }, over = () => world.getDimension("overworld");
const block = (dim, x, y, z) => { try { const b = dim.getBlock({ x, y, z }); return b && b.typeId ? b : undefined; } catch { return undefined; } };
const id = (dim, x, y, z) => block(dim, x, y, z)?.typeId ?? "none";
const say = (s, t, r = 150) => { for (const p of near(s, r)) try { p.sendMessage(t); } catch {} };
const near = (s, r) => world.getAllPlayers().filter((p) => { try { return p.dimension.id === "minecraft:overworld" && Math.hypot(p.location.x - s.x, p.location.z - s.z) < r; } catch { return false; } });
/** Where the region wants one, or undefined. Up to TRIES places for each, one after the other: `list` says which were refused */
export function wish(rx, rz, k = list()[`${rx},${rz}`]?.k ?? 0) { if (k >= TRIES || chance(rx, rz, 71) >= SHARE) return undefined; return { key: `${rx},${rz}`, k, x: rx * REGION + 100 + Math.floor(chance(rx, rz, 72 + k * 10) * (REGION - 200)), z: rz * REGION + 100 + Math.floor(chance(rx, rz, 73 + k * 10) * (REGION - 200)), seed: Math.floor(chance(rx, rz, 74 + k) * 4e9) }; }
const open = (key) => { const s = list()[key]; return !s || s.st === "no"; };
export const cenotes = () => Object.entries(list()).map(([key, s]) => ({ key, ...s }));

/** the natural surface under trees and plants: { y, id, wet } */
function surface(dim, x, z) { let b; try { b = dim.getTopmostBlock({ x, z }); } catch {} if (!b?.typeId) return undefined; let y = b.y ?? b.location.y, t = b.typeId, wet = false; for (let i = 0; i < 46 && (NOT_GROUND.test(t) || /water|ice$/.test(t)); i++) { if (/water|ice$/.test(t)) wet = true; t = id(dim, x, --y, z); } return { y, id: t, wet }; }

/** All of it, a little at a time. Each `yield` is the end of a tick's work. */
export function* digging(dim, key, s, force) {
  // ---- 1. is this land fit for it?
  if (s.F === undefined) {
    const G = [], bare = design({ seed: s.seed, F: 0, S: 60 }); let wet = 0, made;
    for (let x = -48; x <= 48; x += 8) { for (let z = -48; z <= 48; z += 8) { const g = surface(dim, s.x + x, s.z + z); if (!g) return "far"; G.push([x, z, g.y]); if (g.wet) wet++; if (MADE.test(g.id) || MADE.test(id(dim, s.x + x, g.y + 1, s.z + z))) made = g.id; } yield; }
    for (let x = -12; x <= 12 && !made; x += 3) { for (let z = -12; z <= 12; z += 3) { const g = surface(dim, s.x + x, s.z + z); if (!g) return "far"; if (g.wet && Math.hypot(x, z) < 13) wet += 5; if (MADE.test(g.id)) made = g.id; } yield; }
    const S = surface(dim, s.x, s.z).y; let F = bare.low; for (const [x, z, y] of G) { const d = Math.hypot(x, z); if (d < 44) F = Math.min(F, y - 8 - Math.round(4 + (bare.H - 4) * Math.pow(Math.max(0, 1 - Math.pow(Math.min(1, d / 41), 3.2)), 0.55))); }
    if (made && !force) return "no: something is built there"; if (wet > 14 && !force || wet > 40) return "no: water lies over it"; if (F < -50 || S - F - bare.H < 45) return "no: the land is too steep";
    if (!force) for (let x = -40; x <= 40; x += 5) { for (let z = -40; z <= 40; z += 5) for (let y = F; y < F + bare.H; y += 4) if (HOME.test(id(dim, s.x + x, y, s.z + z))) return "no: something is built below"; yield; }
    yield "wide";
    // ---- 2. wild caves for the water to come from and go to
    const found = []; let n = 0;
    for (let x = -96; x <= 96; x += 4) for (let z = -96; z <= 96; z += 4) { const d = Math.hypot(x, z); if (d < 54 || d > 96) continue; const top = surface(dim, s.x + x, s.z + z)?.y ?? S; for (let y = Math.max(-53, F - 24); y < Math.min(F + 24, top - 9); y += 3) { if (++n % 420 === 0) yield; const c = cave(dim, s.x + x, y, s.z + z); if (c) { found.push({ x, z, y: c.y, big: c.big, d }); y += 6; } } }
    const cost = (c, dir) => c.d + Math.abs(c.y - F - dir * 7) * 1.6 - c.big * 3 + ((c.y - F) * dir < 0 ? 60 : 0) + (Math.abs(c.y - F) > (c.d - 46) * 0.55 ? 80 : 0); let best;
    const U = [...found].sort((a, b) => cost(a, 1) - cost(b, 1)).slice(0, 40), W = [...found].sort((a, b) => cost(a, -1) - cost(b, -1)).slice(0, 40), gap = (a, b) => Math.abs(((Math.atan2(a.z, a.x) - Math.atan2(b.z, b.x)) % 6.2832 + 9.4248) % 6.2832 - 3.1416);
    for (const u of [undefined, ...U]) for (const w of [undefined, ...W]) { if (u && w && gap(u, w) < 1.7) continue; const c = (u ? cost(u, 1) : 150) + (w ? cost(w, -1) : 150); if (!best || c < best.c) best = { c, u, w }; }
    const cut = (q) => q && { x: q.x, y: q.y, z: q.z }; s = put(key, { x: s.x, z: s.z, k: s.k, seed: s.seed, F, S, H: bare.H, up: cut(best.u), down: cut(best.w), st: "digging", n: 0 }); yield;
  }
  // ---- 3. dig
  if (s.n !== undefined) yield "wide";
  const D = design(s), C = columns(D); say(s, "§7§oThe ground hums.");
  for (let i = s.n ?? 0; i < C.length; i++) {
    const { x, z } = C[i], X = s.x + x, Z = s.z + z, g = Math.hypot(x, z) < D.hole + 9 ? surface(dim, X, Z) : undefined; if (!block(dim, X, s.F, Z)) return "far";
    for (const [a, b, w] of runs(D, x, z, g?.y)) lay(dim, X, Z, a, b, w, g);
    if (i % BUSY === BUSY - 1) { if (i % (BUSY * 10) === BUSY * 10 - 1) put(key, { n: i }); if (job) job.done = i / C.length; for (const p of near(s, D.hole + 6)) try { p.addEffect("slow_falling", 200, { showParticles: false }); } catch {} yield; }
  }
  // ---- 4. dress it
  let n = 0; for (const [x, y, z, w, k] of finery(D)) { try { grow(dim, s.x + x, y, s.z + z, w, k, s.F, s); } catch (e) { warnOnce("cenote-grow", e); } if (w === "root" || ++n % 24 === 0) yield; }
  const T = stands(dim, s, D); put(key, { st: "done", n: undefined, ...T }); say(s, "§7§oSomewhere near, daylight has found a way down."); return "done";
}
/** Air one can stand in, a rock floor under it and a roof over it: { y: its floor, big } */
function cave(dim, x, y, z) {
  const air = (a, b, c) => { const t = id(dim, a, b, c); return t === "minecraft:air" || t === "minecraft:cave_air"; }; if (!air(x, y, z)) return undefined; let f = y; while (f > y - 9 && air(x, f - 1, z)) f--; if (!ROCK.test(id(dim, x, f - 1, z)) || !air(x, f + 1, z)) return undefined;
  let big = 0; for (const [a, b] of [[2, 0], [-2, 0], [0, 2], [0, -2], [4, 0], [-4, 0], [0, 4], [0, -4]]) if (air(x + a, f + 1, z + b)) big++; return big > 2 ? { y: f - 1, big } : undefined;
}
function lay(dim, x, z, a, b, w, g) {
  if (b < a) return; if (w === "seal" || w === "bed") { for (let y = a; y <= b; y++) { const t = id(dim, x, y, z); if (LOOSE.test(t) || w === "bed" && (/air$/.test(t) || !ROCK.test(t))) cmd(dim, `setblock ${x} ${y} ${z} ${y < 0 ? "deepslate" : "stone"}`); } return; }
  if (w === "lower") { const t = (g?.id ?? "minecraft:grass_block").replace("minecraft:", ""); cmd(dim, `fill ${x} ${a} ${z} ${x} ${b + 9} ${z} air`); cmd(dim, `setblock ${x} ${a - 1} ${z} ${t}`); return; }
  cmd(dim, `fill ${x} ${a} ${z} ${x} ${b} ${z} ${w === "sky" ? "air" : w}`);
}
const SIDES = [[0, 1, 1], [-1, 0, 2], [0, -1, 4], [1, 0, 8]];          // vine_direction_bits: south, west, north, east
/** a vine needs a wall. Down from here while there is air, on every side that has rock */
function creeper(dim, x, y, z, n) { let on = 0; for (let i = 0; i < n; i++, y--) { if (!/air$/.test(id(dim, x, y, z))) return; const m = SIDES.reduce((q, [a, c, bit]) => { const t = id(dim, x + a, y, z + c); return q | (/air$|water|vine|none|carpet|grass$|fern/.test(t) ? 0 : bit); }, 0); on = m || on; if (!on) return; cmd(dim, `setblock ${x} ${y} ${z} vine ["vine_direction_bits"=${on}]`); } }
function grow(dim, x, y, z, w, n, F, o) {
  const air = (q) => /air$/.test(id(dim, x, q, z)), set = (q, b) => cmd(dim, `setblock ${x} ${q} ${z} ${b}`), roofAt = () => { if (!air(y)) return undefined; let q = y; while (q < y + 40 && air(q)) q++; return air(q) ? undefined : q - 1; }, floorAt = () => { if (!air(y)) return undefined; let q = y; while (q > F - 3 && air(q - 1)) q--; return q; };
  if (w === "light") { if (air(y)) set(y, "light_block_10"); return; }
  if (w === "vine") return creeper(dim, x, y, z, n);
  if (w === "root") {          // n: a short one, it ends high over the floor. A long one has vines all the way on one side: the ladder
    const cx = x - (o?.x ?? 0), cz = z - (o?.z ?? 0), inner = Math.abs(cx) > Math.abs(cz) ? (cx > 0 ? 3 : 1) : cz > 0 ? 0 : 2, roof = y + 60; let to = y; while (to < roof && air(to + 1)) to++; if (to === roof) return;          // it hangs from the shelf or from rock, never from nothing
    cmd(dim, `fill ${x} ${y} ${z} ${x} ${to} ${z} mangrove_roots`); SIDES.forEach(([a, c, bit], k) => { const full = !n && k === inner; for (let q = y; q <= to; q++) if ((full || Math.sin(q * 0.55 + k * 2.1 + x) + Math.sin(q * 0.21 + z * 1.7 + k) > 0.75) && /air$/.test(id(dim, x - a, q, z - c))) cmd(dim, `setblock ${x - a} ${q} ${z - c} vine ["vine_direction_bits"=${bit}]`); }); if (n) return; for (const [a, c, bit] of SIDES) for (let q = y - 1; q > F && q > y - 3; q--) if (/air$/.test(id(dim, x - a, q, z - c))) cmd(dim, `setblock ${x - a} ${q} ${z - c} vine ["vine_direction_bits"=${bit}]`); return; }
  if (w === "spike") { const r = roofAt(); if (!r || r - n < F + 5) return; if (n > 1) cmd(dim, `fill ${x} ${r - n + 2} ${z} ${x} ${r} ${z} dripstone_block`); set(r - n + 1, 'pointed_dripstone ["dripstone_thickness"="tip","hanging"=true]'); return; }
  if (w === "berries") { const r = roofAt(); if (!r || r - n < F + 6) return; for (let i = 0; i < n; i++) set(r - i, i === n - 1 ? "cave_vines_head_with_berries" : i % 2 ? "cave_vines_body_with_berries" : "cave_vines"); return; }
  if (w === "hair") { const r = roofAt(); if (r) set(r, "hanging_roots"); return; }
  if (w === "stub") { const f = floorAt(); if (f === undefined || /water/.test(id(dim, x, f - 1, z))) return; if (n > 1) cmd(dim, `fill ${x} ${f} ${z} ${x} ${f + n - 2} ${z} dripstone_block`); set(f + n - 1, 'pointed_dripstone ["dripstone_thickness"="tip","hanging"=false]'); return; }
  if (w === "pad") { if (/water/.test(id(dim, x, y - 1, z)) && air(y)) set(y, "waterlily"); return; }
  const f = floorAt(); if (f === undefined || !/moss|dirt/.test(id(dim, x, f - 1, z))) return; set(f, { grass: "short_grass", fern: "fern", carpet: "moss_carpet", azalea: "azalea" }[w]);
}

/** Where one can stand: at the edge of the hole, and at the foot of the wall below */
function stands(dim, s, D) {
  let rim, hall; for (let k = 0; k < 24 && !rim; k++) { const a = k / 24 * 6.2832, d = D.hole + 6, x = s.x + Math.round(Math.cos(a) * d), z = s.z + Math.round(Math.sin(a) * d), g = surface(dim, x, z); if (g && !g.wet && g.y > s.F + 60 && /air$|grass$|fern|flower|bush|snow/.test(id(dim, x, g.y + 1, z)) && /air$|grass$/.test(id(dim, x, g.y + 2, z))) rim = [x, g.y + 1, z]; }
  for (let k = 0; k < 72 && !hall; k++) { const a = (s.seed % 360 + 90 + k * 25) * Math.PI / 180, x = Math.round(Math.cos(a) * 27), z = Math.round(Math.sin(a) * 27); if (!water(D, x, z, 2) && D.pillars.every((p) => Math.hypot(p.x - x, p.z - z) > p.r * 2 + 2) && /air$/.test(id(dim, s.x + x, s.F + 1, s.z + z)) && /air$/.test(id(dim, s.x + x, s.F + 2, s.z + z))) hall = [s.x + x, s.F + 1, s.z + z]; }
  return { rim, hall };
}

// ---- when and where. The game gives an area 100 chunks at most, and ten areas to a world: first one of 9 x 9 chunks to look at the land, then four of 7 x 7
const chunk = (v) => Math.floor(v / 16) * 16;
export function areasOf(s, wide) { const x = chunk(s.x), z = chunk(s.z); return wide ? [[-112, -112], [0, -112], [-112, 0], [0, 0]].map(([a, b]) => [x + a, z + b, x + a + 111, z + b + 111]) : [[x - 64, z - 64, x + 79, z + 79]]; }
const NAMES = [0, 1, 2, 3], free = () => NAMES.forEach((n) => { try { over().runCommand(`tickingarea remove qolcenote${n}`); } catch {} });
function hold(s, wide) { free(); let ok = true; areasOf(s, wide).forEach(([a, b, c, d], n) => { try { if (over().runCommand(`tickingarea add ${a} 64 ${b} ${c} 64 ${d} qolcenote${n}`)?.successCount === 0) ok = false; } catch (e) { ok = false; warnOnce("cenote-area", e); } }); return ok; }
const asleep = (s, wide) => { let n = 0; for (const [a, b, c, d] of areasOf(s, wide)) for (let x = a + 8; x < c; x += 16) for (let z = b + 8; z < d; z += 16) if (!block(over(), x, 0, z)) n++; return n; };
export function begin(key, s, force, seek) { if (job) return false; job = { key, s, wait: 0, force, seek, wide: false }; job.held = hold(s, false); return true; }
const tell = (id, t) => { const p = world.getAllPlayers().find((q) => q.id === id); try { p?.onScreenDisplay.setActionBar(t); } catch {} return p; };
export function work() {
  const j = job; if (!j) return; const dim = over(), S = j.seek; if (S && system.currentTick % 10 === 0) { const p = tell(S.id, `§e${j.run ? j.done ? `Digging: ${Math.round(j.done * 100)} %` : "Looking at the land" : "Loading land"}§7, ${Math.round(Math.hypot(j.s.x - S.x, j.s.z - S.z))} blocks from where you asked${S.n > 1 ? ` (place ${S.n})` : ""}`); if (!p) job.seek = undefined; }
  if (j.loading !== false) {
    if (j.wait++ % 10) return; const n = asleep(j.s, j.wide);
    if (n) { if (j.wait % 400 === 1 && j.wait > 1) j.held = hold(j.s, j.wide); if (j.wait > 1600) { free(); job = undefined; if (S) seekOn(S, `The land there does not load (${n} chunks missing${j.held ? "" : ", and the game gives no more ticking areas"}).`); } return; }
    j.loading = false; j.run ??= digging(dim, j.key, j.s, j.force);
  }
  let r; try { r = j.run.next(); } catch (e) { warnOnce("cenote-dig", e); r = { done: true, value: "far" }; }
  if (!r.done) { if (r.value === "wide") { j.wide = true; j.wait = 0; j.loading = true; j.held = hold(j.s, true); } return; }
  free(); job = undefined; const v = String(r.value);
  if (v.startsWith("no")) { if (!j.force) put(j.key, { x: j.s.x, z: j.s.z, st: "no", k: (j.s.k ?? 0) + 1, why: v }); else say(j.s, `§cThe cave cannot be dug here§7, ${v.slice(4)}.`); }
  if (S) v === "done" ? found(S, j.key) : seekOn(S, v);
}
/** Is there a wish near somebody that nobody has looked at yet? */
export function look() {
  if (job) return;
  for (const p of world.getAllPlayers()) {
    if (p.dimension.id !== "minecraft:overworld") continue; const l = p.location;
    for (const s of cenotes()) if (s.st === "digging" && Math.hypot(s.x - l.x, s.z - l.z) < SEEN + 40) return begin(s.key, s, s.key.startsWith("h"));
    const rx = Math.floor(l.x / REGION), rz = Math.floor(l.z / REGION);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const w = wish(rx + a, rz + b); if (!w || !open(w.key) || Math.hypot(w.x - l.x, w.z - l.z) > SEEN || beside(w)) continue; return begin(w.key, w); }
  }
}
/** beside a tower: this place is struck off */
function beside(w) { if (!babelSites().some((q) => q.st !== "no" && Math.abs(q.x - w.x) < 230 && Math.abs(q.z - w.z) < 230)) return false; put(w.key, { x: w.x, z: w.z, st: "no", k: w.k + 1, why: "Babel" }); return true; }
/** One hydra for each cave: it lies there while anybody is near, sleeps again when all have left, and never returns once it has dissolved. */
export function keep() {
  const dim = over(); for (const s of cenotes()) { if (s.st !== "done") continue; const c = { x: s.x + 0.5, y: s.F + 1, z: s.z + 0.5 }, who = near(s, 58).filter((p) => p.location.y < s.S + 6 && p.location.y > s.F - 30); if (!who.length || !block(dim, s.x, s.F, s.z)) continue; if (s.dead) continue; strays(dim, c); layAsleep(dim, c, `cenote:${s.key};`, s.seed % 360, () => put(s.key, { dead: true })); }
}

// ---- the cheat menu
const msg = (p, t) => { try { p.sendMessage(t); } catch {} };
const home = (p) => { if (p.dimension.id === "minecraft:overworld") return true; msg(p, "§cCaves lie in the Overworld. Go there first."); return false; };
export function digHere(player) { if (!home(player)) return false; const l = player.location, v = player.getViewDirection(), n = Math.hypot(v.x, v.z) || 1, s = { x: Math.floor(l.x + v.x / n * 40), z: Math.floor(l.z + v.z / n * 40), seed: Math.floor(Math.random() * 4e9) }; const ok = begin(`h${s.x},${s.z}`, s, true, { id: player.id, x: l.x, z: l.z, n: 1, here: true }); msg(player, ok ? "§7It opens 40 blocks ahead, in about half a minute. Stay near." : "§7One is being dug already."); return ok; }
const far = (s, l) => Math.hypot(s.x - l.x, s.z - l.z);
const nearest = (l, alive) => cenotes().filter((s) => s.st === "done" && !(alive && s.dead)).sort((a, b) => far(a, l) - far(b, l))[0];
/** what: "tell" the place, "rim" or "hall": take him there. Looks for the nearest place the land really allows, loads it from afar, digs it, and only then says where it is: what it names is there. */
export function seek(player, what = "tell") {
  if (!home(player)) return false; const l = player.location, S = { id: player.id, x: l.x, z: l.z, what, n: 0 }, have = nearest(l, true);
  if (job) { msg(player, job.seek ? "§7Still looking. The line over the hotbar says how far it is." : "§7A cave is being dug this moment. Ask again in half a minute."); return false; }
  const w = next(S); if (have && (!w || far(have, l) <= far(w, l) + 200)) { arrive(player, have, what); return true; }          // one that is there already is worth 200 blocks more
  if (!w) { msg(player, "§7None within 4000 blocks."); return false; } msg(player, "§7Looking for the nearest cave. This loads land far away and digs: one to three minutes. You may walk on."); return go(S, w);
}
function next(S) { const rx = Math.floor(S.x / REGION), rz = Math.floor(S.z / REGION), W = []; for (let a = -6; a <= 6; a++) for (let b = -6; b <= 6; b++) { const w = wish(rx + a, rz + b); if (w && open(w.key) && !S.skip?.has(w.key + w.k)) W.push(w); } W.sort((a, b) => far(a, S) - far(b, S)); return W.find((w) => !beside(w)); }
function go(S, w) { S.n++; S.last = w.key + w.k; return begin(w.key, w, false, S); }
function seekOn(S, why) {
  const p = world.getAllPlayers().find((q) => q.id === S.id); if (!p) return; if (S.here) { if (!String(why).startsWith("no")) msg(p, `§cThe cave could not be dug. §7${why === "far" ? "The land went to sleep: stay near and try again." : why}`); return; }
  const no = String(why).startsWith("no"); if (!no) (S.skip ??= new Set()).add(S.last);          // a refusal is written down, the region has its next place; what only failed is passed over this time
  const w = S.n < 14 && next(S); if (w) go(S, w); else msg(p, `§cNo cave found§7 after ${S.n} places. The last: ${no ? String(why).slice(4) : why === "far" ? "the land went to sleep" : why}`);
}
function found(S, key) { const p = world.getAllPlayers().find((q) => q.id === S.id), s = { key, ...list()[key] }; if (p) arrive(p, s, S.here ? "tell" : S.what); }
function arrive(p, s, what) {
  const d = far(s, p.location), to = what === "hall" ? s.hall : what === "rim" ? s.rim ?? [s.x + 15, s.S + 3, s.z] : undefined;
  if (to) { try { p.addEffect("slow_falling", 100, { showParticles: false }); p.teleport({ x: to[0] + 0.5, y: to[1] + 0.1, z: to[2] + 0.5 }, { dimension: over(), facingLocation: { x: s.x + 0.5, y: to[1] + (what === "hall" ? 2 : -6), z: s.z + 0.5 } }); msg(p, what === "hall" ? "§7§oIt lies in the light. Go near and it wakes." : "§7§oA shelf winds down along the wall."); return; } catch (e) { warnOnce("cenote-go", e); } }
  msg(p, `§fThe hydra's cave: x ${s.x}, z ${s.z}, ${Math.round(d)} blocks ${d < 20 ? "from here" : direction(s.x - p.location.x, s.z - p.location.z) + " of you"}, the edge at y ${s.rim?.[1] ?? s.S}.${s.dead ? " §7Its hydra is dead." : ""}`);
}
export function cenoteReset() { cache = job = undefined; }          // for tests
export const busy = () => job;
export function initCenote() {
  let first = true; system.runInterval(timed("cenote", () => { try { if (first) { first = false; free(); } look(); keep(); } catch (e) { warnOnce("cenote-look", e); } }), 40);
  system.runInterval(timed("cenote", () => { try { work(); } catch (e) { warnOnce("cenote-work", e); } }), 1);
}
