// Mob sprites (for side map) and true-color E2 radar archetypes (for HUD minimap / scanner).
// Keep bodyOf / spriteOf / nearbyMobs / drawMobs intact for sidemap.js.
import { RADAR } from "./map_atlas.js";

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

const KINGS_BOSSES = /(therizinosaurus|baryonyx|ant_queen|warden|ender_dragon|^wither$|ravager|ghast|iron_golem)/;
const MEGAFAUNA_LARGE = /(diprotodon|megatherium|palorchestes|thylacoleo|whollydooleya|mosasaur|elasmosaur|deinocheirus|gigantoraptor|maip|saurophaganax|hatzegopteryx)/;
const AQUATIC = /(squid|cod|salmon|fish|dolphin|turtle|axolotl|guardian|anomalocaris|jaekelopterus|mixopterus)/;
const ARTHROPOD = /(spider|cave_spider|silverfish|endermite|scorpion|amblypygid|uropygid|solifuge|mantis|beetle|rhino|termite|worker_ant|soldier_ant|ant_larva|trilobite)/;
const SKELETON = /(skeleton|stray|bogged|wither_skeleton)/;
const VILLAGER = /(villager|wandering_trader)/;

function hostile(e) {
  try { return !!e.getComponent("minecraft:type_family")?.hasTypeFamily("monster"); } catch { return false; }
}

export function countHostiles(mobs) {
  let n = 0;
  for (const e of mobs) if (hostile(e)) n++;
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

export function nearbyMobs(player, range, max = 80) {
  const out = [];
  try {
    for (const e of player.dimension.getEntities({ location: player.location, maxDistance: range })) {
      if (e.id === player.id) continue;
      try { if (!e.getComponent("minecraft:health")) continue; } catch { continue; }
      out.push(e);
      if (out.length >= max) break;
    }
  } catch {}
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

export function radarClassOf(typeId, evil) {
  const raw = String(typeId ?? "");
  const isPack = raw.startsWith("qol:");
  const s = raw.replace(/^(minecraft|qol):/, "");
  if (s === "player") return { kind: "player", glyph: RADAR.player, priority: 4, emblem: null };
  if (KINGS_BOSSES.test(s)) return { kind: "boss", glyph: RADAR.boss, priority: 5, emblem: "boss2" };
  if (MEGAFAUNA_LARGE.test(s)) return { kind: "mega", glyph: RADAR.pack_fauna, priority: 3, emblem: "mega2" };
  if (s.includes("creeper")) return { kind: "creeper", glyph: RADAR.creeper, priority: 4, emblem: null };
  if (SKELETON.test(s)) return { kind: "skeleton", glyph: RADAR.skeleton, priority: 4, emblem: null };
  if (ARTHROPOD.test(s)) return { kind: "arthropod", glyph: RADAR.arthropod, priority: evil ? 4 : 2, emblem: null };
  if (VILLAGER.test(s)) return { kind: "villager", glyph: RADAR.villager, priority: 2, emblem: null };
  if (AQUATIC.test(s)) return { kind: "aquatic", glyph: RADAR.aquatic, priority: 1, emblem: null };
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

/**
 * Draws pre-colored E2 radar archetype icons (zero § codes) onto `grid`.
 * - style 0: off
 * - style 1: Archetype Icons (2x2 Boss/Megafauna emblems on >=45x45, 1x1 archetypes otherwise)
 * - style 2: Clean 1x1 dots
 */
export function drawMobIcons(grid, mobs, place, opts = {}) {
  const style = opts.style ?? 1;
  if (style === 0) return;
  const rows = grid.length, cols = grid[0]?.length ?? 0;
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const rLim = Math.max(0.5, Math.min(hc, hr) + 0.25);
  const r2 = rLim * rLim;
  const inside = (r, c) => !opts.circular || ((c - hc) ** 2 + (r - hr) ** 2) <= r2;
  const allow2x2 = style === 1 && !!opts.use2x2 && cols >= 45 && rows >= 45;

  const list = [];
  for (const e of mobs) {
    const p = place(e);
    if (!p) continue;
    const evil = hostile(e);
    const cls = radarClassOf(e.typeId, evil);
    const d2 = (p[0] - hc) ** 2 + (p[1] - hr) ** 2;
    list.push({ cls, cx: p[0], cy: p[1], d2 });
  }

  // Reserve complete footprints, highest priority first. Never tear an emblem
  // in half at the bezel, behind the arrow, under a waypoint or another icon.
  const occupied = new Set(opts.reserved);
  const radius = opts.pointer >= 2 ? 2.6 : opts.pointer === 1 ? 1 : 0;
  const free = (r, c) => r >= 0 && c >= 0 && r < rows && c < cols && inside(r, c) &&
    (r - hr) ** 2 + (c - hc) ** 2 >= radius ** 2 &&
    !occupied.has(r * cols + c) && grid[r][c][1] !== RADAR.aim;
  const put = (r, c, glyph) => {
    grid[r][c] = [null, glyph];
    occupied.add(r * cols + c);
  };
  list.sort((a, b) => b.cls.priority - a.cls.priority || a.d2 - b.d2);
  let count = 0;
  for (const m of list) {
    const c = Math.round(m.cx), r = Math.round(m.cy);
    if (!free(r, c)) continue;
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
}
