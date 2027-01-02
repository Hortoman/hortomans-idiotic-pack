// Mob sprites (for side map) and true-color E2 radar archetypes (for HUD minimap / scanner).
// Keep bodyOf / spriteOf / nearbyMobs / drawMobs intact for sidemap.js.
import { system } from "@minecraft/server";
import { RADAR } from "./map_atlas.js";
import { insideShape, clampToShape } from "./map.js";
import { setCell, tileCell, isMark } from "./map_relief.js";
import { ZOO } from "./zoo_data.js";
import { prettyName } from "./util.js";

const BODIES = [
  [/^(chicken|rabbit|bat|silverfish|endermite|bee|parrot|cat|ocelot|fox|tadpole|cod|salmon|tropicalfish|pufferfish|axolotl|frog|allay|cave_spider|magma_cube|slime|vex|turtle|armadillo)$/, 1, 1, 1],
  [/^(cow|mooshroom|sheep|pig|goat|wolf|spider|polar_bear|panda|dolphin)$/, 2, 1, 1],
  [/^(horse|donkey|mule|skeleton_horse|zombie_horse|llama|trader_llama|strider)$/, 2, 1, 2],
  [/^(ravager|hoglin|zoglin|sniffer|squid|glow_squid|guardian|elder_guardian)$/, 2, 2, 2],
  [/^(camel)$/, 2, 1, 3],
  [/^(warden)$/, 1, 1, 3],
  [/^(iron_golem|wither)$/, 2, 2, 3],
  [/^(enderman)$/, 1, 1, 3],
  [/^(ghast)$/, 4, 4, 4],
  [/^(ender_dragon)$/, 6, 3, 3],
  [/^(zombie|husk|drowned|skeleton|stray|bogged|wither_skeleton|zombie_villager|zombified_piglin|piglin|piglin_brute|villager|villager_v2|wandering_trader|witch|pillager|vindicator|evoker|illusioner|creeper|blaze|snow_golem|player)$/, 1, 1, 2],
];
const HUMANOID = /^(zombie|husk|drowned|skeleton|stray|bogged|wither_skeleton|zombie_villager|zombified_piglin|piglin|piglin_brute|villager|villager_v2|wandering_trader|witch|pillager|vindicator|evoker|illusioner|creeper|blaze|snow_golem|iron_golem|enderman|player)$/;
const cache = new Map();

// The pack's animals say how the radar shows them in their row of tools/roster.json; the patterns are for the game's own.
const RADAR_OF = new Map(ZOO.mobs.map((m) => [m.id, m.radar]));
const NAME_OF = new Map(ZOO.mobs.map((m) => [m.id, m.name]));
/** The name an animal goes by in the game; for those that are not ours, made from the identifier. */
export const mobName = (id) => NAME_OF.get(id) ?? prettyName(id);
const KINGS_BOSSES = /(warden|ender_dragon|^wither$|ravager|ghast|iron_golem)/;
const AQUATIC = /(squid|cod|salmon|fish|dolphin|turtle|axolotl|guardian)/;
const ARTHROPOD = /(spider|silverfish|endermite)/;
const SKELETON = /(skeleton|stray|bogged|wither_skeleton)/;
const VILLAGER = /(villager|wandering_trader)/;

const hostileCache = new Map();
const nearbyCache = new Map();

function hostile(e) {
  const id = e?.typeId;
  if (id === "minecraft:player") return false;
  if (id && hostileCache.has(id)) return hostileCache.get(id);
  let res;
  // An entity that died this tick throws; that says nothing about its kind, so do not remember it.
  try { res = !!e.getComponent("minecraft:type_family")?.hasTypeFamily("monster"); } catch { return false; }
  if (id) hostileCache.set(id, res);
  return res;
}

export function mobsForget(id) { nearbyCache.delete(id); }

export function countHostiles(mobs) {
  let n = 0;
  for (const e of mobs) if (e.isValid !== false && hostile(e)) n++;
  return n;
}

export function bodyOf(e) {
  const id = e.typeId.replace("minecraft:", "");
  let base = cache.get(id);
  if (base === undefined) {
    const m = BODIES.find((s) => s[0].test(id));
    base = m ? { L: m[1], W: m[2], H: m[3], known: true } : { known: false };
    cache.set(id, base);
  }
  let { L, W, H } = base;
  const evil = hostile(e);
  if (!base.known) {
    let hp = 10;
    try { hp = e.getComponent("minecraft:health")?.effectiveMax ?? 10; } catch {}
    [L, W, H] = hp >= 150 ? [4, 4, 4] : hp >= 60 ? [2, 2, 3] : hp >= 25 ? [2, 1, 2] : hp >= 14 ? (evil ? [1, 1, 2] : [2, 1, 1]) : [1, 1, 1];
  }
  const col = id === "player" ? "§s" : evil ? "§c" : HUMANOID.test(id) ? "§f" : "§e";
  return { L, W, H, col };
}

function alongX(e) {
  try {
    const yaw = (e.getRotation().y * Math.PI) / 180;
    return Math.abs(Math.sin(yaw)) >= Math.abs(Math.cos(yaw));
  } catch { return true; }
}

export function spriteOf(e, view = "top") {
  const { L, W, H, col } = bodyOf(e);
  if (view === "side") return { w: L, h: H, col };
  return alongX(e) ? { w: L, h: W, col } : { w: W, h: L, col };
}

// Presence is sufficient; avoid materializing a native health wrapper.
function isAlive(e) {
  try { return !!(e.hasComponent ? e.hasComponent("minecraft:health") : e.getComponent("minecraft:health")); } catch { return false; }
}

export function nearbyMobs(player, range, max = 48) {
  const dimId = player?.dimension?.id ?? "";
  const tick = system?.currentTick ?? 0;
  const hit = nearbyCache.get(player.id);
  // Reuse for up to 2 ticks on strictly advancing game ticks (never return stale data on same-tick tests).
  if (hit && hit.dim === dimId && Math.abs(hit.range - range) <= 4 && tick > hit.tick && tick - hit.tick < 3) {
    return hit.list;
  }
  const out = [];
  try {
    // Nearest first: a crowded Zoo returns far more than `max`, in no useful order.
    const near = { location: player.location, maxDistance: range, closest: max * 2 };
    let found = player.dimension.getEntities(near);
    // Items and orbs count too: a pile of drops can fill the list and hide every mob behind it.
    if (found.length >= max * 2 && found.filter(isAlive).length < max) {
      delete near.closest;
      found = player.dimension.getEntities(near);
    }
    for (const e of found) {
      if (e.id === player.id) continue;
      if (!isAlive(e)) continue;
      out.push(e);
      if (out.length >= max) break;
    }
  } catch {}
  nearbyCache.set(player.id, { dim: dimId, range, tick, list: out });
  return out;
}

export function drawMobs(grid, mobs, place, view = "top", glyph = "█") {
  const rows = grid.length, cols = grid[0]?.length ?? 0;
  const list = [];
  for (const e of mobs) {
    const p = place(e);
    if (p) list.push({ p, s: spriteOf(e, view) });
  }
  list.sort((a, b) => (a.s.col === "§c") - (b.s.col === "§c"));
  for (const { p, s } of list) {
    const [cx, cy, anchor] = p;
    const left = Math.round(cx - s.w / 2);
    const top = anchor === "bottom" ? cy - s.h + 1 : Math.round(cy - s.h / 2);
    for (let r = top; r < top + s.h; r++) for (let c = left; c < left + s.w; c++) {
      if (r >= 0 && c >= 0 && r < rows && c < cols) grid[r][c] = [s.col, glyph];
    }
  }
}

// Who gets a sticker of his own over the map (map_signs.js): players, bosses (including pack bosses & kings), and animals tamed by this player. Statues and inanimate props do not.
const REAL_BOSS = /^minecraft:(warden|ender_dragon|wither|elder_guardian)$/;
const PACK_BOSS = /^qol:(ant_queen|ares_[13]|humbaba_(?:[123]|4a?b?c?d?)|hydra_[1-4]|nyarlathotep_[1-6])$/;
const PACK_KING = /^qol:(?:therizinosaurus|baryonyx|look_(?:therizinosaurus_(?:canon|cassowary|condor|crane)|baryonyx_(?:concept|fossil_mix)))$/;
const TAMES = /^minecraft:(wolf|cat|parrot|horse|donkey|mule|llama|trader_llama|camel|skeleton_horse|zombie_horse|nautilus)$/;
const owners = new Map(), ASK_AGAIN = 200, ASK_WILD = 40;   // a wild one may be tamed any moment: its sign must not wait ten seconds
function tamedBy(e, player) {
  const now = system?.currentTick ?? 0, old = owners.get(e.id);
  if (old && now >= old.at && now - old.at < (old.who === null ? ASK_WILD : ASK_AGAIN)) return old.who === true || old.who === player.id;
  let who = null;
  for (const c of ["minecraft:tameable", "minecraft:tamemount"]) { try { who ??= e.getComponent(c)?.tamedToPlayerId ?? null; } catch {} }
  try { who ??= e.getComponent("minecraft:is_tamed") ? true : null; } catch {}   // most lose both once tame: then nobody can say whose it is
  if (owners.size > 400) owners.clear();
  owners.set(e.id, { at: now, who });
  return who === true || who === player.id;
}
/** True for active boss-bar / world-boss entities (outranks wild kings under overlap). */
export const isMajorBoss = (id) => REAL_BOSS.test(id) || PACK_BOSS.test(id);
/** "player", "boss", "pet" or undefined. */
export function signKind(e, player) {
  const id = e.typeId;
  if (id === "minecraft:player") return "player";
  if (RADAR_OF.get(id) === "boss" || REAL_BOSS.test(id) || PACK_BOSS.test(id) || PACK_KING.test(id)) return "boss";
  if (TAMES.test(id) && tamedBy(e, player)) return "pet";
}

const passiveClasses = new Map(), hostileClasses = new Map();
export function radarClassOf(typeId, evil) {
  const classes = evil ? hostileClasses : passiveClasses;
  let cls = classes.get(typeId);
  if (!cls) {
    cls = Object.freeze(classify(typeId, evil));
    classes.set(typeId, cls);
  }
  return cls;
}

function classify(typeId, evil) {
  const raw = String(typeId ?? "");
  const isPack = raw.startsWith("qol:");
  const s = raw.replace(/^(minecraft|qol):/, "");
  if (s === "player") return { kind: "player", glyph: RADAR.player, priority: 4, emblem: null };
  const bare = raw.replace(/^qol:still_/, "qol:");   // a statue shows as its animal
  const own = RADAR_OF.get(bare);
  if (own === "boss" || PACK_BOSS.test(bare) || PACK_KING.test(bare) || KINGS_BOSSES.test(s)) return { kind: "boss", glyph: RADAR.boss, priority: 5, emblem: "boss2" };
  if (own === "mega") return { kind: "mega", glyph: RADAR.pack_fauna, priority: 3, emblem: "mega2" };
  if (s.includes("creeper")) return { kind: "creeper", glyph: RADAR.creeper, priority: 4, emblem: null };
  if (SKELETON.test(s)) return { kind: "skeleton", glyph: RADAR.skeleton, priority: 4, emblem: null };
  if (own === "arthropod" || ARTHROPOD.test(s)) return { kind: "arthropod", glyph: RADAR.arthropod, priority: evil ? 4 : 2, emblem: null };
  if (VILLAGER.test(s)) return { kind: "villager", glyph: RADAR.villager, priority: 2, emblem: null };
  if (own === "aquatic" || AQUATIC.test(s)) return { kind: "aquatic", glyph: RADAR.aquatic, priority: 1, emblem: null };
  if (evil) return { kind: "hostile", glyph: RADAR.hostile, priority: 4, emblem: null };
  if (isPack) return { kind: "pack_fauna", glyph: RADAR.pack_fauna, priority: 2, emblem: null };
  return { kind: "passive", glyph: RADAR.passive, priority: 1, emblem: null };
}

function dotGlyphFor(cls) {
  if (cls.kind === "player") return RADAR.player;
  if (cls.kind === "boss") return RADAR.boss;
  if (cls.kind === "mega" || cls.kind === "pack_fauna") return RADAR.pack_fauna;
  if (cls.kind === "villager") return RADAR.villager;
  if (cls.priority >= 4) return RADAR.hostile;
  return RADAR.passive;
}

const APART = 4;             // points between two marks of one kind of peaceful animal
let occupied = new Uint8Array(0);

/**
 * Draws pre-colored E2 radar archetype icons (zero § codes) onto `grid`.
 * Supports unified shape masking ("circle" | "hex" | "square") and rim-clamped
 * edge tracking for off-screen players, bosses, and up to 4 nearest hostiles.
 * - style 0: off
 * - style 1: Archetype Icons (2x2 Boss/Megafauna emblems on >=45x45, 1x1 archetypes otherwise)
 * - style 2: Clean 1x1 dots
 */
export function drawMobIcons(grid, mobs, place, opts = {}) {
  const style = opts.style ?? 1;
  if (style === 0) return;
  const rows = grid.length, cols = grid[0]?.length ?? 0;
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const shape = opts.shape ?? (opts.circular ? "circle" : "square");
  const edgeTrack = opts.edgeTrack !== false;
  const inside = (r, c) => insideShape(c - hc, r - hr, hc, hr, shape, opts.geo);
  const allow2x2 = style === 1 && !!opts.use2x2;

  const list = [];
  const offscreen = [];
  for (const e of mobs) {
    // The nearby list is reused for two ticks; whatever died in between must not cost the frame.
    if (e.isValid === false || opts.skip?.has(e.id)) continue;
    const p = place(e);
    if (!p) continue;
    const evil = hostile(e);
    const cls = radarClassOf(e.typeId, evil);
    const dx = p[0] - hc, dy = p[1] - hr;
    const d2 = dx * dx + dy * dy;
    if (insideShape(dx, dy, hc, hr, shape, opts.geo)) {
      list.push({ cls, cx: p[0], cy: p[1], d2 });
    } else if (edgeTrack && (cls.kind === "player" || cls.kind === "boss" || evil)) {
      offscreen.push({ cls, dx, dy, d2 });
    }
  }

  // Reserve complete footprints, highest priority first. Never tear an emblem
  // in half at the bezel, behind the arrow, under a waypoint or another icon.
  if (occupied.length < rows * cols) occupied = new Uint8Array(rows * cols);
  else occupied.fill(0, 0, rows * cols);
  if (opts.reserved) for (const i of opts.reserved) occupied[i] = 1;
  const radius = opts.pointer >= 1 ? 2.6 : 0;
  const free = (r, c) => r >= 0 && c >= 0 && r < rows && c < cols && inside(r, c) &&
    (r - hr) ** 2 + (c - hc) ** 2 >= radius ** 2 &&
    !occupied[r * cols + c] && !isMark(grid, r, c, RADAR.aim);
  const put = (r, c, glyph) => {
    setCell(grid, r, c, tileCell(glyph));
    occupied[r * cols + c] = 1;
  };
  list.sort((a, b) => b.cls.priority - a.cls.priority || a.d2 - b.d2);
  let count = 0;
  const herd = [];
  for (const m of list) {
    const c = Math.round(m.cx), r = Math.round(m.cy);
    if (!free(r, c)) continue;
    // A herd is one mark, not a carpet: a peaceful animal beside another of its kind is left out.
    if (m.cls.priority < 4) {
      if (herd.some((h) => h.kind === m.cls.kind && Math.abs(h.c - c) < APART && Math.abs(h.r - r) < APART)) continue;
      herd.push({ kind: m.cls.kind, c, r });
    }
    if (++count > (allow2x2 ? 28 : 40)) break;
    const left = Math.round(m.cx - 0.5), top = Math.round(m.cy - 0.5);
    const pfx = allow2x2 && m.cls.emblem;
    if (pfx && free(top, left) && free(top, left + 1) && free(top + 1, left) && free(top + 1, left + 1)) {
      put(top, left, RADAR[`${pfx}_tl`]);
      put(top, left + 1, RADAR[`${pfx}_tr`]);
      put(top + 1, left, RADAR[`${pfx}_bl`]);
      put(top + 1, left + 1, RADAR[`${pfx}_br`]);
    } else put(r, c, style === 2 ? dotGlyphFor(m.cls) : m.cls.glyph);
  }

  // Edge-clamped rim indicators: all off-screen players, all bosses, and up to 4 closest hostiles.
  if (edgeTrack && offscreen.length) {
    const rank = (k) => (k === "player" ? 3 : k === "boss" ? 2 : 1);
    offscreen.sort((a, b) => rank(b.cls.kind) - rank(a.cls.kind) || a.d2 - b.d2);
    let threatCount = 0;
    for (const m of offscreen) {
      const rnk = rank(m.cls.kind);
      if (rnk === 1 && threatCount >= 4) continue;
      const [ex, ez] = clampToShape(m.dx, m.dy, hc, hr, shape, 0.72, opts.geo);
      let c = Math.min(cols - 1, Math.max(0, Math.round(hc + ex)));
      let r = Math.min(rows - 1, Math.max(0, Math.round(hr + ez)));
      if (!inside(r, c)) {
        const nc = c + (c > hc ? -1 : c < hc ? 1 : 0);
        if (inside(r, nc)) c = nc;
        else {
          const nr = r + (r > hr ? -1 : r < hr ? 1 : 0);
          if (inside(nr, c)) r = nr;
          else if (inside(nr, nc)) { r = nr; c = nc; }
        }
      }
      if (!free(r, c)) continue;
      const glyph = rnk === 3 ? RADAR.player_edge : rnk === 2 ? RADAR.boss : RADAR.threat_edge;
      put(r, c, glyph);
      if (rnk === 1) threatCount++;
    }
  }
}
