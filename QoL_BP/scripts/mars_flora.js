// FOR CLAUDE: MARS RED WEED AND RED FORESTS (2.44.0): vanilla crimson plants in the low ground. Pure maths, no game API. Used by marsgeo.js chunkBoxes.
// zoneAt(mx, mz): 0 bare, 1 red weed, 2 red forest. One tree at most per 7 x 7 cell (crowns cross chunks, each chunk writes its own part).
const CELL = 8;
const hash = (a, b, n) => { let h = Math.imul(a * 374761393 ^ b * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return (h >>> 0) / 4294967296; };
// calls put(i, y, k, block) for one chunk (i, k = 0..15). open(i, k) = the column's top if it is forest or weed ground that no cave broke, else undefined.
export function growFlora(mx0, mz0, mapW, heightAt, zoneAt, open, put) {
  const wrap = (x) => ((x % mapW) + mapW) % mapW;
  // low plants first, trees write over them
  for (let i = 0; i < 16; i++) for (let k = 0; k < 16; k++) {
    const top = open(i, k); if (top === undefined) continue;
    const wx = wrap(mx0 + i), wz = mz0 + k, q = hash(wx, wz, 31), zone = zoneAt(wx, wz);
    if (q < (zone === 2 ? 0.14 : 0.1)) put(i, top + 1, k, q < 0.012 ? "crimson_fungus" : "crimson_roots");
  }
  for (let cx = Math.floor((mx0 - 3) / CELL); cx <= Math.floor((mx0 + 18) / CELL); cx++) for (let cz = Math.floor((mz0 - 3) / CELL); cz <= Math.floor((mz0 + 18) / CELL); cz++) {
    const wc = wrap(cx * CELL) / CELL, R = (n) => hash(wc, cz, 50 + n);
    if (R(0) > 0.6) continue;
    const tx = cx * CELL + 1 + Math.floor(R(1) * 6), tz = cz * CELL + 1 + Math.floor(R(2) * 6);
    if (zoneAt(wrap(tx), tz) !== 2) continue;
    const base = heightAt(wrap(tx), tz), tall = 5 + Math.floor(R(3) * 6), rad = tall > 7 ? 3 : 2;
    const set = (x, y, z, id) => { const i = x - mx0, k = z - mz0; if (i >= 0 && i < 16 && k >= 0 && k < 16) put(i, y, k, id); };
    for (let dx = -rad; dx <= rad; dx++) for (let dz = -rad; dz <= rad; dz++) {
      const d = Math.abs(dx) + Math.abs(dz); if (d > rad + 1) continue;
      set(tx + dx, base + tall + (d <= 1 ? 1 : 0), tz + dz, "nether_wart_block");
      if (d === rad + 1 || (dx === 0 && dz === 0)) continue;
      const q = hash(wrap(tx + dx), tz + dz, 61);
      if (q < 0.18) for (let h = 1; h <= 1 + Math.floor(q * 16); h++) set(tx + dx, base + tall - h, tz + dz, "weeping_vines");
      else if (q > 0.96) set(tx + dx, base + tall, tz + dz, "shroomlight");
    }
    for (let h = 1; h <= tall; h++) set(tx, base + h, tz, "crimson_stem");
  }
}
