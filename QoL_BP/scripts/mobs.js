// Mob sprites and Xaero-style glyph icons for every map view.
// Keep bodyOf / spriteOf / nearbyMobs / drawMobs intact for slice.js and sidemap.js.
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

// Dots mode (1x1 glyphs from QoL_RP/font/glyph_E1.png)
const DOT_HOSTILE = "\uE114";
const DOT_PASSIVE = "\uE115";
const DOT_NEUTRAL = "\uE116";
const DOT_PLAYER = "\uE117";

// 1x1 mob heads (U+E118..U+E12B)
const HEADS_1X1 = {
  creeper: "\uE118", zombie: "\uE119", skeleton: "\uE11A", spider: "\uE11B", enderman: "\uE11C",
  villager: "\uE11D", iron_golem: "\uE11E", cow: "\uE11F", sheep: "\uE120", pig: "\uE121",
  chicken: "\uE122", wolf: "\uE123", cat: "\uE124", squid: "\uE125", fish: "\uE126",
  pillager: "\uE127", blaze: "\uE128", ant: "\uE129", mantis: "\uE12A", dino: "\uE12B",
};

// 2x2 mob head base code points (TL, TR, BL, BR = base+0..base+3)
const HEADS_2X2 = {
  creeper: 0xE140, zombie: 0xE144, skeleton: 0xE148, spider: 0xE14C,
  enderman: 0xE150, villager: 0xE154, iron_golem: 0xE158, cow: 0xE15C,
  sheep: 0xE160, pig: 0xE164, chicken: 0xE168, wolf: 0xE16C,
  cat: 0xE170, squid: 0xE174, fish: 0xE178, pillager: 0xE17C,
  blaze: 0xE180, hostile: 0xE184, passive: 0xE188, player: 0xE18C,
  ant: 0xE190, mantis: 0xE194, scorpion: 0xE198, dino: 0xE19C,
};

function iconKey(typeId, evil) {
  const s = String(typeId ?? "").replace(/^(minecraft|qol):/, "");
  if (s === "player") return "player";
  if (/creeper/.test(s)) return "creeper";
  if (/zombie|husk|drowned|idiot|astronaut/.test(s)) return "zombie";
  if (/skeleton|stray|bogged/.test(s)) return "skeleton";
  if (/spider|amblypygid|solifuge/.test(s)) return "spider";
  if (/enderman|chupacabra|lurker|troll/.test(s)) return "enderman";
  if (/villager|wandering_trader/.test(s)) return "villager";
  if (/iron_golem|snow_golem/.test(s)) return "iron_golem";
  if (/cow|mooshroom|diprotodon/.test(s)) return "cow";
  if (/sheep/.test(s)) return "sheep";
  if (/pig(?!lin)|hoglin|zoglin/.test(s)) return "pig";
  if (/chicken|pelican|frigate|seagull|parrot/.test(s)) return "chicken";
  if (/wolf|fox|thylacoleo|whollydooleya/.test(s)) return "wolf";
  if (/cat|ocelot/.test(s)) return "cat";
  if (/squid|anomalocaris|mosasaur|elasmosaur/.test(s)) return "squid";
  if (/cod|salmon|fish/.test(s)) return "fish";
  if (/pillager|vindicator|evoker|witch|illusioner|alien/.test(s)) return "pillager";
  if (/blaze/.test(s)) return "blaze";
  if (/ant|termite|beetle|rhino|trilobite/.test(s)) return "ant";
  if (/mantis/.test(s)) return "mantis";
  if (/scorpion|uropygid|jaekelopterus|mixopterus/.test(s)) return "scorpion";
  if (/therizino|baryonyx|deinocheirus|gigantoraptor|maip|saurophaganax|hatzegopteryx|microraptor|sharovipteryx|komodo|spitter|megatherium|palorchestes|echidna|pangolin/.test(s)) return "dino";
  return evil ? "hostile" : "passive";
}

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

const BOSS_OR_LARGE = /(therizino|baryonyx|deinocheirus|gigantoraptor|maip|saurophaganax|mosasaur|elasmosaur|hatzegopteryx|diprotodon|megatherium|thylacoleo|whollydooleya|palorchestes|ant_queen|warden|ender_dragon|wither|iron_golem|ravager|ghast)/;

function markerColor(typeId, evil) {
  const s = String(typeId ?? "").replace(/^(minecraft|qol):/, "");
  if (s === "player") return "§s";
  if (evil) return "§c";
  if (BOSS_OR_LARGE.test(s)) return "§6";
  if (HUMANOID.test(s)) return "§f";
  return "§e";
}

/**
 * Draws uniform-width colored █ mob markers onto `grid` (zero PUA glyphs so Android § colors always render).
 * - style 0: off
 * - style 1: sized markers (2x2 for bosses/large/hostile on >=33x25 grids, 1x1 otherwise)
 * - style 2: compact 1x1 dots
 */
export function drawMobIcons(grid, mobs, place, opts = {}) {
  const style = opts.style ?? 1;
  if (style === 0) return;
  const rows = grid.length, cols = grid[0]?.length ?? 0;
  const hc = (cols - 1) / 2, hr = (rows - 1) / 2;
  const rx = Math.max(0.5, hc + 0.15), ry = Math.max(0.5, hr + 0.15);
  const inside = (r, c) => !opts.circular || ((c - hc) / rx) ** 2 + ((r - hr) / ry) ** 2 <= 1;
  const allow2x2 = style === 1 && !!opts.use2x2 && cols >= 33 && rows >= 25;

  const list = [];
  for (const e of mobs) {
    const p = place(e);
    if (!p) continue;
    const evil = hostile(e);
    const id = String(e.typeId ?? "");
    const d2 = (p[0] - hc) ** 2 + (p[1] - hr) ** 2;
    const col = markerColor(id, evil);
    const big = BOSS_OR_LARGE.test(id.replace(/^(minecraft|qol):/, ""));
    list.push({ id, evil, col, big, cx: p[0], cy: p[1], d2 });
  }

  // Keep closest markers when capping, draw hostiles last so threats stay on top.
  list.sort((a, b) => a.d2 - b.d2);
  const picked = allow2x2 ? list.slice(0, 16) : list;
  picked.sort((a, b) => Number(a.evil) - Number(b.evil));

  for (const m of picked) {
    if (allow2x2 && (m.big || m.evil)) {
      const left = Math.max(0, Math.min(cols - 2, Math.round(m.cx - 0.5)));
      const top = Math.max(0, Math.min(rows - 2, Math.round(m.cy - 0.5)));
      if (!inside(top, left) || !inside(top, left + 1) || !inside(top + 1, left) || !inside(top + 1, left + 1)) continue;
      grid[top][left] = [m.col, "█"];
      grid[top][left + 1] = [m.col, "█"];
      grid[top + 1][left] = [m.col, "█"];
      grid[top + 1][left + 1] = [m.col, "█"];
    } else {
      const c = Math.round(m.cx), r = Math.round(m.cy);
      if (r < 0 || c < 0 || r >= rows || c >= cols || !inside(r, c)) continue;
      grid[r][c] = [m.col, "█"];
    }
  }
}
