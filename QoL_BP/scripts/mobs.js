// Mob sprites for every map view (1.9.10: sized by the VIEW). Every mob has a body in whole blocks, [L, W, H]:
//   L = length of its long horizontal axis, W = the other horizontal axis, H = height. A sprite is that body as seen
//   from the view you are looking at, one cell per block:
//     top view (overworld map, sonar, Huge map)  L x W footprint, the long axis turned to where the mob FACES
//                                                 (cow facing east: 2 cells wide, 1 tall; facing north: 1 wide, 2 tall)
//     side view (crouch view, full side map)     L wide x H tall, bottom row on the mob's feet; the profile, so a cow is
//                                                 always 2 long and 1 tall; shown when its body reaches into the slice
//   examples: zombie / villager / player 1x1 from above, 1 wide x 2 tall from the side | enderman 1x1 / 1x3 |
//             cow, sheep, pig 2x1 from above, 2 long x 1 tall from the side | horse 2x1 / 2x2 | chicken 1x1 / 1x1 |
//             iron golem 2x2 / 2x3 | ghast 4x4 / 4x4 | ender dragon 6x3 / 6x3
//   colour: hostile (monster family) = red, humanoid that is not hostile = white, animals and the rest = yellow,
//           other players = cyan.
// Unknown mobs are sized from their maximum health.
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

function hostile(e) {
  try { return !!e.getComponent("minecraft:type_family")?.hasTypeFamily("monster"); } catch { return false; }
}

// -> { L, W, H, col }  (the body in blocks, see above)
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

// Is the mob's long axis along x (east-west) rather than z? Yaw 0 = facing south (+z), 90 = west, 180 = north, 270 = east.
function alongX(e) {
  try {
    const yaw = (e.getRotation().y * Math.PI) / 180;
    return Math.abs(Math.sin(yaw)) >= Math.abs(Math.cos(yaw));
  } catch { return true; }
}

// -> { w, h, col }: the cells the mob covers in `view` ("top" or "side").
export function spriteOf(e, view = "top") {
  const { L, W, H, col } = bodyOf(e);
  if (view === "side") return { w: L, h: H, col };
  return alongX(e) ? { w: L, h: W, col } : { w: W, h: L, col };
}

// Living mobs near the player (not the player), nearest first, at most `max`.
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

// Draws sprites onto `grid`. `place(e)` returns [cx, cy, anchor] or null if the mob is off the view:
//   top view  (default): cx, cy = the mob's centre in cell units (fractional: block x - px + halfCols), the sprite is centred on it
//   side view ("side", anchor "bottom"): cx = centre column (fractional), cy = the row of the mob's feet block, the sprite stands on it
// Sprites snap to the nearest whole cells. Hostile sprites are drawn last so they stay on top.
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
