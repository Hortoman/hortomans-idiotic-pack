// FOR CLAUDE: MARS CAVES (2.42.0): long worm tunnels with rooms, like old Minecraft. Pure maths, no game API. Used by marsgeo.js chunkBoxes.
// Each 64 x 64 cell of the map seeds its own worms, so any chunk can rebuild the ones that reach it. Cells wrap with the map.
const CELL = 64, REACH = 2, STEP = 1.5;
export const FLOOR_Y = 5;    // never carved below: the bedrock stays whole
const MIN_GROUND = 25;       // thinner ground (the deepest basins) gets no caves: forests go there
const rng = (a, b) => { let s = (Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ 0x5f356495) >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const cache = new Map();
// the spheres of one cell, [x, y, z, r, opens] relative to the cell's corner. `opens` may break the surface anywhere.
function spheres(cx, cz, cols, heightAt) {
  const wx = ((cx % cols) + cols) % cols, key = wx + "," + cz;
  let out = cache.get(key);
  if (out) return out;
  out = [];
  const R = rng(wx, cz);
  const worm = (x, y, z, yaw, pitch, len, r, opens) => {
    for (let s = 0; s < len; s += STEP) {
      const w = r * (0.7 + 0.5 * Math.sin((Math.PI * s) / len));
      out.push([x, y, z, w, opens]);
      x += Math.cos(yaw) * Math.cos(pitch) * STEP; z += Math.sin(yaw) * Math.cos(pitch) * STEP; y += Math.sin(pitch) * STEP;
      yaw += (R() - 0.5) * 0.45; pitch = pitch * 0.85 + (R() - 0.5) * 0.3;
    }
  };
  const systems = Math.floor(R() * R() * 5);   // often none or one, sometimes a knot of them
  for (let i = 0; i < systems; i++) {
    const x = R() * CELL, z = R() * CELL, top = heightAt(cx * CELL + x, cz * CELL + z);
    if (top < MIN_GROUND) continue;
    const y = FLOOR_Y + 3 + (top - FLOOR_Y - 10) * (1 - R() * R()) , opens = R() < 0.06;
    let tunnels = 1;
    if (R() < 0.25) { out.push([x, y, z, 4 + R() * 2.5, false]); tunnels += 1 + Math.floor(R() * 3); }   // a room with branches
    for (let t = 0; t < tunnels; t++) worm(x, opens ? top - 6 : y, z, R() * Math.PI * 2, opens ? 0.5 : (R() - 0.5) * 0.5, 30 + R() * 66, 1.6 + R() * 1.2, opens);
  }
  if (cache.size > 600) cache.clear();
  cache.set(key, out);
  return out;
}
// calls hit(x, y, z, opens) for every block of one chunk (x, z = 0..15) that a cave passes through
export function carve(mx0, mz0, cols, heightAt, hit) {
  const c0 = Math.floor(mx0 / CELL), d0 = Math.floor(mz0 / CELL);
  for (let cx = c0 - REACH; cx <= c0 + REACH; cx++) for (let cz = d0 - REACH; cz <= d0 + REACH; cz++) {
    const ox = cx * CELL - mx0, oz = cz * CELL - mz0;
    for (const [sx, y, sz, r, opens] of spheres(cx, cz, cols, heightAt)) {
      const x = sx + ox, z = sz + oz;
      if (x + r < 0 || x - r > 16 || z + r < 0 || z - r > 16) continue;
      for (let i = Math.max(0, Math.floor(x - r)); i <= Math.min(15, Math.floor(x + r)); i++)
        for (let k = Math.max(0, Math.floor(z - r)); k <= Math.min(15, Math.floor(z + r)); k++)
          for (let j = Math.max(FLOOR_Y, Math.floor(y - r)); j <= Math.floor(y + r); j++)
            if (Math.hypot(i + 0.5 - x, (j + 0.5 - y) * 1.3, k + 0.5 - z) <= r) hit(i, j, k, opens);
    }
  }
}
