// FOR CLAUDE: MARS MAGMA TUBES (2.43.0): wide level tunnels with moss, glowing plants, a river and lakes. Pure maths, no game API. Used by marsgeo.js chunkBoxes.
// One tube at most per 256 x 256 cell, level from end to end so the water stays put. Its floor is written whole, so no worm cave can drain it.
const CELL = 256;
const hash = (a, b, n) => { let h = Math.imul(a * 374761393 ^ b * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return (h >>> 0) / 4294967296; };
const cache = new Map();
// { floor, pts: [[x, z, r, lake]] relative to the cell's corner } or null
function tube(cx, cz, cols, heightAt) {
  const wx = ((cx % cols) + cols) % cols, key = wx + "," + cz;
  if (cache.has(key)) return cache.get(key);
  let n = 0; const R = () => hash(wx, cz, 900 + n++);
  let out = null;
  if (R() < 0.6) {
    let x = 40 + R() * 176 + (wx === 16 && cz === 10 ? 200 : 0), z = 40 + R() * 176, yaw = R() * Math.PI * 2;
    const top = heightAt(cx * CELL + x, cz * CELL + z), floor = Math.max(9, Math.round(top - 24 - R() * 30));
    const len = 120 + R() * 120, wide = 6 + R() * 2.5, pts = [];
    for (let s = 0; s < len; s += 2) {
      const lake = s % 64 === 32 && R() < 0.6 ? 4.5 + R() * 2 : 0;
      pts.push([x, z, lake ? lake + 3.5 : wide + Math.sin(s / 17), lake]);
      x += Math.cos(yaw) * 2; z += Math.sin(yaw) * 2; yaw += (R() - 0.5) * 0.22;
    }
    if (top >= floor + 16) out = { floor, pts };
  }
  if (cache.size > 200) cache.clear();
  cache.set(key, out);
  return out;
}
export const tubeOf = tube;
// calls put(x, y, z, block) for one chunk (x, z = 0..15). topOf(x, z) is the surface there; wxOf(x) the wrapped map x, so both margins match.
export function carveTubes(mx0, mz0, cols, heightAt, topOf, wxOf, put) {
  const c0 = Math.floor(mx0 / CELL), d0 = Math.floor(mz0 / CELL);
  for (let cx = c0 - 1; cx <= c0 + 1; cx++) for (let cz = d0 - 1; cz <= d0 + 1; cz++) {
    const t = tube(cx, cz, cols, heightAt); if (!t) continue;
    const ox = cx * CELL - mx0, oz = cz * CELL - mz0, near = t.pts.filter(([x, z, r]) => x + ox > -r - 2 && x + ox < 18 + r && z + oz > -r - 2 && z + oz < 18 + r);
    if (!near.length) continue;
    const f = t.floor;
    for (let i = 0; i < 16; i++) for (let k = 0; k < 16; k++) {
      let best = 9, r = 0, river = false, lake = false;   // best: distance to the middle as a share of the radius
      for (const [px, pz, pr, pl] of near) {
        const d = Math.hypot(i + 0.5 - px - ox, k + 0.5 - pz - oz);
        if (d / pr < best) { best = d / pr; r = pr; }
        if (d < 1.8) river = true;
        if (pl && d < pl) lake = true;
      }
      if (best > 1.2) continue;
      const roof = best < 1 ? Math.max(2, Math.round(r * 0.8 * Math.sqrt(1 - best * best))) : 0, high = Math.round(r * 0.8) + 2;
      if (topOf(i, k) < f + high + 4) continue;   // too thin here: the tube is choked with rock
      if (best >= 1) { for (let y = f; y < f + 3; y++) put(i, y, k, "smooth_basalt", true); continue; }
      const wx = wxOf(i), wz = mz0 + k, q = hash(wx, wz, 7);
      const deep = lake ? 2 : river ? 1 : 0;
      for (let y = 1; y <= deep; y++) put(i, f - y, k, "water");
      put(i, f - deep - 1, k, deep ? "smooth_basalt" : q < 0.015 ? "verdant_froglight" : hash(wx >> 2, wz >> 2, 8) < 0.75 ? "moss_block" : "smooth_basalt");
      for (let y = f; y < f + roof; y++) put(i, y, k, "air");
      put(i, f + roof, k, q > 0.975 ? "shroomlight" : "smooth_basalt", true);
      if (!deep && q > 0.3 && q < 0.48) put(i, f, k, q < 0.45 ? "moss_carpet" : q < 0.47 ? "azalea" : "flowering_azalea");
      if (roof > 3 && q > 0.6 && q < 0.64) put(i, f + roof - 1, k, "cave_vines_head_with_berries");
    }
  }
}
