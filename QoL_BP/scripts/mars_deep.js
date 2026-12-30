// FOR CLAUDE: THE GREEN UNDERWORLD OF MARS (2.79.0, owner 2026-12-30: "an entire nether like subterranean green ecosystem", reached by dead lava tubes; where the lowlands come down to it "the
// underground and the red forests compete for domination"). Pure maths, no game API. Used by marsgeo.js chunkBoxes.
// One level all over the planet: water at y 22, floors about 14 to 38, roofs up to about 72. Highlands (y 95 to 125) lie far above it, the red lowlands (y 45 to 60) right on top: there its
// roof has fallen in and one walks down a slope. A net of wide galleries (the band where slow noise is near its middle) with halls in it.
export const WATER = 22, FLOOR = 25;
const hash = (a, b, n) => { let h = Math.imul(a * 374761393 ^ b * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return (h >>> 0) / 4294967296; };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), sm = (t) => t * t * (3 - 2 * t);
/** env: { fbm, pointOf, heightAt(mx, mz), redZone(mx, mz), shy(mx, mz) 0..1 (0 = nothing may be dug here), wrap(mx) } */
export function makeDeep(env) {
  const memo = new Map(), { fbm, pointOf, heightAt } = env;
  // how much a place belongs to the net: > 0 inside, 1 in the middle of a gallery
  const net = (mx0, mz) => { const mx = env.wrap(mx0), P = pointOf(mx, mz), band = 1 - Math.abs(fbm(P, 1 / 190, 3, 301) - 0.5) / 0.05, hall = (fbm(P, 1 / 130, 2, 307) - 0.58) / 0.07; return Math.min(1, Math.max(band, hall)) - (1 - env.shy(mx, mz)) * 2; };
  // who rules the ground where red meets green: > 0 red, < 0 green
  const rule = (mx, mz) => fbm(pointOf(mx, mz), 1 / 30, 2, 337) - 0.5;
  const fallen = (mx, mz) => (fbm(pointOf(mx, mz), 1 / 46, 2, 331) - 0.54) / 0.05;   // > 0: the roof is gone, 1 = the bottom of the hollow
  /** The underworld in one column (whole block mx, mz): { floor, ceil, lake, red, open } or null. Air is floor + 1 .. ceil. noOpen: a town stands here. */
  function at(mx, mz, noOpen = false) {
    const wx = env.wrap(mx), key = wx * 8192 + mz * 2 + (noOpen ? 1 : 0); let r = memo.get(key); if (r !== undefined) return r;
    if (memo.size > 60000) memo.clear();
    r = column(wx, mz, noOpen); memo.set(key, r); return r;
  }
  function column(mx, mz, noOpen) {
    const x = mx + 0.5, z = mz + 0.5, s = net(x, z); if (s <= 0) return null;
    const P = pointOf(x, z), top = heightAt(x, z), side = Math.sqrt(clamp(s * 2.2, 0, 1));
    if (s < 0.85 && fbm(P, 1 / 12, 1, 317) > 0.86) return null;   // a pillar
    let floor = FLOOR + (fbm(P, 1 / 36, 2, 311) - 0.5) * 44 * side + (1 - side) * 7, ceil = FLOOR + 4 + 36 * side + (fbm(P, 1 / 17, 2, 313) - 0.5) * 22;
    const zone = env.redZone(mx, mz), e = zone && !noOpen && s > 0.12 ? fallen(x, z) : 0; let open = false;
    if (e > 0 && ceil > top - 16) { floor = top - 1 - (top - 1 - Math.min(floor, top - 1)) * sm(clamp(e, 0, 1)); ceil = top; open = true; } else ceil = Math.min(ceil, top - 9);
    floor = Math.max(8, Math.round(floor)); ceil = Math.round(ceil);
    let lake = floor < WATER - 1 && ceil > WATER + 1;
    if (lake) for (let a = 0; a < 8 && lake; a++) for (const d of [5, 11]) if (heightAt(x + d * Math.cos(a * 0.785), z + d * Math.sin(a * 0.785)) < WATER + 4) { lake = false; break; }   // would run out into the open
    if (!lake) floor = Math.max(floor, WATER + 1);
    if (ceil - Math.max(floor, lake ? WATER : 0) < 4 && !open) return null;
    if (open && floor >= top) return null;
    return { floor, ceil, lake, open, red: !!zone && rule(x, z) + (open ? 0.05 : -0.04) > 0, room: ceil - floor };
  }
  /** Above, in the lowlands: true where the green has come up and driven the red away. */
  const above = (mx, mz) => { const x = env.wrap(mx) + 0.5, z = mz + 0.5; return net(x, z) > -0.15 && fallen(x, z) > -0.75 && rule(x, z) < 0; };
  // ---- one chunk: calls put(i, y, k, block); opens(i, k) = false where a town stands
  function carve(mx0, mz0, noOpen, put) {
    let any = false;
    for (let i = 0; i < 16; i++) for (let k = 0; k < 16; k++) {
      const c = at(mx0 + i, mz0 + k, noOpen); if (!c) continue; any = true;
      const wx = env.wrap(mx0 + i), wz = mz0 + k, q = hash(wx, wz, 3), patch = hash(wx >> 2, wz >> 2, 4);
      for (let y = c.floor + 1; y <= c.ceil; y++) put(i, y, k, c.lake && y <= WATER ? "water" : "air");
      if (c.lake) { put(i, c.floor, k, q < 0.05 ? "verdant_froglight" : patch < 0.5 ? "clay" : "mud"); put(i, c.floor - 1, k, "clay"); if (q > 0.97) put(i, WATER + 1, k, "waterlily"); }
      else {
        put(i, c.floor, k, c.red ? "crimson_nylium" : patch < 0.07 ? "mud" : "moss_block");
        if (c.red) { if (q < 0.12) put(i, c.floor + 1, k, q < 0.012 ? "crimson_fungus" : "crimson_roots"); }
        else if (patch >= 0.07) { if (q < 0.34) put(i, c.floor + 1, k, q < 0.13 ? "short_grass" : q < 0.2 ? "fern" : q < 0.31 ? "moss_carpet" : q < 0.33 ? "azalea" : "flowering_azalea"); }
      }
      if (c.open) continue;
      const g = hash(wx >> 1, wz >> 1, 5), hang = c.ceil - Math.max(c.floor, c.lake ? WATER : 0);   // the roof: moss, lamps, vines
      put(i, c.ceil + 1, k, g < 0.035 ? "verdant_froglight" : patch < 0.62 ? "moss_block" : c.red ? "nether_wart_block" : "smooth_basalt");
      if (hang > 12 && g >= 0.035 && patch < 0.62) { const l = hash(wx, wz, 6); if (l < 0.03) { const n = 2 + Math.floor(l * 270); for (let y = 0; y < n; y++) put(i, c.ceil - y, k, y === n - 1 ? "cave_vines_head_with_berries" : l < 0.01 ? "cave_vines_body_with_berries" : "cave_vines"); } else if (l > 0.996) put(i, c.ceil, k, "spore_blossom"); }
    }
    if (any) grow(mx0, mz0, noOpen, put);
    return any;
  }
  // trees of the deep: green ones on moss, the red forest's where the red has come down. One at most per 8 x 8 cell; crowns cross chunks, each chunk writes its own part
  function grow(mx0, mz0, noOpen, put) {
    const CELL = 8;   // a divisor of the map width, so the trees match across the wrap
    for (let cx = Math.floor((mx0 - 5) / CELL); cx <= Math.floor((mx0 + 20) / CELL); cx++) for (let cz = Math.floor((mz0 - 5) / CELL); cz <= Math.floor((mz0 + 20) / CELL); cz++) {
      const wx0 = env.wrap(cx * CELL), R = (n) => hash(wx0, cz, 70 + n); if (R(0) > 0.5) continue;
      const tx = cx * CELL + 1 + Math.floor(R(1) * 6), tz = cz * CELL + 1 + Math.floor(R(2) * 6), c = at(tx, tz, noOpen); if (!c || c.lake || c.room < 11) continue;
      const tall = Math.min(6 + Math.floor(R(3) ** 1.6 * 17), c.room - 4), rad = tall > 13 ? 4 : tall > 8 ? 3 : 2, top = c.floor + tall;
      const set = (x, y, z, id, soft) => { const i = x - mx0, k = z - mz0; if (i < 0 || i > 15 || k < 0 || k > 15) return; const o = at(x, z, noOpen); if (!o || y <= Math.max(o.floor, o.lake ? WATER : 0) || y > o.ceil) return; put(i, y, k, id); };
      const leaf = c.red ? "nether_wart_block" : 'azalea_leaves ["persistent_bit"=true]', bloom = c.red ? "shroomlight" : 'azalea_leaves_flowered ["persistent_bit"=true]';
      for (let l = 0; l <= (rad > 2 ? 2 : 1); l++) for (let dx = -rad; dx <= rad; dx++) for (let dz = -rad; dz <= rad; dz++) {
        const d = Math.hypot(dx, dz), e = rad + 0.4 - l * 1.3, q = hash(env.wrap(tx + dx), tz + dz, 80 + l); if (d > e || (d > e - 0.9 && q < 0.3)) continue;
        set(tx + dx, top - 1 + l, tz + dz, q > 0.93 ? bloom : leaf);
        if (l === 0 && d > 1.2 && q > 0.3 && q < 0.4) { const n = 1 + Math.floor((q - 0.3) * 45); for (let h = 1; h <= n; h++) set(tx + dx, top - 1 - h, tz + dz, c.red ? "weeping_vines" : h === n ? "cave_vines_head_with_berries" : "cave_vines"); }
      }
      for (let h = 1; h <= tall; h++) { set(tx, c.floor + h, tz, c.red ? "crimson_stem" : "warped_stem"); if (tall > 13 && h < 5 - (h > 2)) for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (hash(env.wrap(tx + a), tz + b, 90) > h * 0.22) set(tx + a, c.floor + h, tz + b, c.red ? "crimson_stem" : "warped_stem"); }
      if (!c.red && tall > 8) set(tx, top - 2, tz + 1, "verdant_froglight");
    }
  }
  // the green trees that have come up into the lowlands, among the red ones
  function growAbove(mx0, mz0, put) {
    const CELL = 8;
    for (let cx = Math.floor((mx0 - 4) / CELL); cx <= Math.floor((mx0 + 19) / CELL); cx++) for (let cz = Math.floor((mz0 - 4) / CELL); cz <= Math.floor((mz0 + 19) / CELL); cz++) {
      const wx0 = env.wrap(cx * CELL), R = (n) => hash(wx0, cz, 110 + n); if (R(0) > 0.6) continue;
      const tx = cx * CELL + 1 + Math.floor(R(1) * 6), tz = cz * CELL + 1 + Math.floor(R(2) * 6); if (!env.redZone(env.wrap(tx), tz) || !above(env.wrap(tx), tz) || at(tx, tz)?.open) continue;
      const base = heightAt(tx + 0.5, tz + 0.5), tall = 5 + Math.floor(R(3) * 7), rad = tall > 7 ? 3 : 2, set = (x, y, z, id) => { const i = x - mx0, k = z - mz0; if (i >= 0 && i < 16 && k >= 0 && k < 16) put(i, y, k, id); };
      for (let l = 0; l < 2; l++) for (let dx = -rad; dx <= rad; dx++) for (let dz = -rad; dz <= rad; dz++) { const d = Math.hypot(dx, dz), e = rad + 0.4 - l * 1.3, q = hash(env.wrap(tx + dx), tz + dz, 120 + l); if (d > e || (d > e - 0.9 && q < 0.3)) continue; set(tx + dx, base + tall + l, tz + dz, q > 0.94 ? 'azalea_leaves_flowered ["persistent_bit"=true]' : 'azalea_leaves ["persistent_bit"=true]'); }
      for (let h = 1; h < tall; h++) set(tx, base + h, tz, "warped_stem");
    }
  }
  return { at, net, above, carve, growAbove, rule };
}
