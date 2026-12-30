// FOR CLAUDE: MARS LAVA TUBES (2.43.0; rebuilt 2.79.0): dead, dark and wide, no plants. Each begins on the highlands where its roof has fallen in and one can walk down into it, and slopes down to the
// green underworld (mars_deep.js). Pure maths, no game API. Used by marsgeo.js chunkBoxes. At most one per 256 x 256 cell.
import { WATER } from "./mars_deep.js";
const CELL = 256, REACH = 2;   // a tube may end up to two cells away
const hash = (a, b, n) => { let h = Math.imul(a * 374761393 ^ b * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return (h >>> 0) / 4294967296; };
const cache = new Map();
/** The tube that begins in a cell: { pts: [[x, y, z, r]] from the mouth down (map position from the cell's corner, y = its floor), light: index of a second hole in the roof or -1 } or null.
 *  deep: what makeDeep gives; shut(mx, mz): no tube may pass. */
export function tubeOf(cx, cz, cols, heightAt, deep, shut) {
  const wx = ((cx % cols) + cols) % cols, key = wx + "," + cz; if (cache.has(key)) return cache.get(key);
  let n = 0; const R = () => hash(wx, cz, 900 + n++); let out = null;
  if (R() < 0.7) for (let tries = 0; tries < 9 && !out; tries++) {
    const x = 20 + R() * 216, z = 20 + R() * 216, X = wx * CELL + x, Z = cz * CELL + z, top = heightAt(X, Z), turn = R() * 6.283; if (top < 78) continue;
    let end; for (let a = 0; a < 12 && !end; a++) for (const d of [230, 290, 350]) { const ex = X + d * Math.cos(turn + a * 2.4), ez = Z + d * Math.sin(turn + a * 2.4), c = deep.at(Math.floor(ex), Math.floor(ez)); if (c && !c.lake && !c.open && c.room > 16 && deep.net(ex, ez) > 0.5) { end = [ex, ez, c.floor + 1, d]; break; } }
    if (!end) continue;
    const [ex, ez, ey, d] = end, wide = 9 + R() * 5, sway = (R() - 0.5) * 70, wave = (R() - 0.5) * 24, ux = (ex - X) / d, uz = (ez - Z) / d, pts = [], steps = Math.ceil(d / 2); let ok = true;
    for (let i = 0; i <= steps; i++) {
      const t = i / steps, off = sway * Math.sin(Math.PI * t) + wave * Math.sin(Math.PI * 3 * t), px = X + ux * d * t - uz * off, pz = Z + uz * d * t + ux * off;
      const y = top - 1 + (ey - top + 1) * t; if (shut(px, pz) || pz < 30 || pz > 4066 || heightAt(px, pz) < y - 1 || (t > 0.2 && heightAt(px, pz) < y + 9)) { ok = false; break; }   // nor across a canyon
      pts.push([px - wx * CELL, y, pz - cz * CELL, (0.55 + 0.45 * Math.min(1, t * 5)) * wide + 1.6 * Math.sin(i / 9)]);
    }
    let light = R() < 0.6 ? Math.floor(steps * (0.36 + R() * 0.14)) : -1;
    if (ok && light >= 0) for (let i = light - 8; i <= light + 8; i += 2) { const p = pts[i], c = deep.at(Math.floor(p[0] + wx * CELL), Math.floor(p[2] + cz * CELL)); if (c && c.ceil > p[1] - 5) light = -1, i = 1e9; }   // no rubble where the underworld is near
    if (ok) out = { pts, light };
  }
  if (cache.size > 900) cache.clear();
  cache.set(key, out); return out;
}
/** calls put(i, y, k, block, lining, force: also where the underworld has dug) for one chunk. topOf(i, k) the surface; closed = a town stands here: nothing breaks the surface. */
export function carveTubes(mx0, mz0, cols, heightAt, topOf, wxOf, deep, shut, closed, put) {
  const c0 = Math.floor(mx0 / CELL), d0 = Math.floor(mz0 / CELL);
  for (let cx = c0 - REACH; cx <= c0 + REACH; cx++) for (let cz = d0 - REACH; cz <= d0 + REACH; cz++) {
    const t = tubeOf(cx, cz, cols, heightAt, deep, shut); if (!t) continue;
    const ox = cx * CELL - mx0, oz = cz * CELL - mz0, near = []; t.pts.forEach((p, i) => { const x = p[0] + ox, z = p[2] + oz, r = p[3] + 4; if (x > -r && x < 16 + r && z > -r && z < 16 + r) near.push([x, p[1], z, p[3], i]); });
    if (!near.length) continue;
    const lamp = t.light >= 0 ? t.pts[t.light] : undefined;
    for (let i = 0; i < 16; i++) for (let k = 0; k < 16; k++) {
      let best = 9, fy = 0, r = 1; for (const [px, py, pz, pr] of near) { const d = Math.hypot(i + 0.5 - px, k + 0.5 - pz) / pr; if (d < best) { best = d; fy = py; r = pr; } }
      if (best > 1.25) continue;
      const wx = wxOf(i), wz = mz0 + k, q = hash(wx, wz, 7), patch = hash(wx >> 2, wz >> 2, 8), top = topOf(i, k), high = r * 0.95, rag = (hash(wx >> 1, wz >> 1, 9) - 0.5) * 1.6; let f = Math.round(fy);
      const c = deep.at(mx0 + i, wz, closed);
      if (c && !c.open && fy > c.floor - 1 && fy <= c.ceil + 2) {                                               // it has broken through the roof of the underworld: the lava ran on as a ridge down to its ground
        const h = Math.round(fy - Math.max(0, best - 0.45) * r * 1.4 + (best > 0.45 ? rag : 0)); if (h <= c.floor) continue;
        for (let y = c.floor; y <= h; y++) put(i, y, k, y < h ? "smooth_basalt" : patch < 0.55 ? "moss_block" : "smooth_basalt", false, true);
        for (let y = c.lake ? Math.max(h, WATER) + 1 : h + 1; y <= (best < 0.9 ? h + 3 + Math.round(high * 0.7 * (1 - best)) : Math.min(c.ceil, h + 1)); y++) put(i, y, k, "air", false, true);
        continue;
      }
      if (best >= 1) { for (let y = f - 1; y < f + high * 0.55; y++) if (y < top - 4) put(i, y, k, "smooth_basalt", true); continue; }
      if (best > 0.8) f += 1;                                                             // a bench of old lava along both walls
      const pit = lamp ? Math.hypot(i + 0.5 - lamp[0] - ox, k + 0.5 - lamp[2] - oz) : 99, wall = 7.5 + rag * 1.5;
      if (pit < 13) f = Math.max(f, Math.round(lamp[1] + 5 - pit * 0.42 + rag));             // rubble under the hole
      let roof = Math.round(f + 2 + high * Math.sqrt(1 - best * best) + rag);
      const open = !closed && (roof >= top - 4 || (pit < wall && top - roof < 60)); if (closed && roof >= top - 6) roof = top - 6;
      if (open) roof = top;
      if (roof - f < 2 || f >= top) continue;
      put(i, f, k, pit < 12 && q < 0.6 ? (q < 0.4 ? "red_sand" : "basalt") : patch < 0.3 ? "red_sand" : patch < 0.42 ? "blackstone" : "smooth_basalt"); put(i, f - 1, k, "smooth_basalt");
      for (let y = f + 1; y <= roof; y++) put(i, y, k, "air");
      if (q > 0.985 && best < 0.75) for (let y = 1; y <= 1 + Math.floor((q - 0.985) * 190); y++) put(i, f + y, k, "smooth_basalt");      // blocks fallen from the roof
      if (!open) { put(i, roof + 1, k, patch > 0.75 ? "blackstone" : "smooth_basalt", true); put(i, roof + 2, k, "smooth_basalt", true); if (q < 0.03 && roof - f > 8) for (let y = 0; y < 1 + q * 100; y++) put(i, roof - y, k, "basalt"); }
    }
  }
}
