// argv: first and last chunk row; writes ${process.env.FL}/fl_<row>.bin : per column n, then n x (y, covered)
import fs from "fs"; const G = await import(process.env.PK + "/scripts/marsgeo.js"), T = await import(process.env.PK + "/scripts/mars_towns.js");
const soft = /^(air|short_grass|fern|moss_carpet|azalea|flowering_azalea|crimson_roots|crimson_fungus|cave_vines.*|weeping_vines|spore_blossom|waterlily|red_sandstone_wall|iron_bars)$/, kind = new Map(), K = (id) => { let k = kind.get(id); if (k === undefined) { const b = id.split(" ")[0]; k = b === "water" ? 2 : soft.test(b) ? 0 : 1; kind.set(id, k); } return k; };
const [a, b, nx] = process.argv.slice(2).map(Number), HH = 420, g = new Uint8Array(256 * HH);
for (let cz = a; cz < b; cz++) { const out = Buffer.alloc(nx * 256 * 24); let n = 0; const rows = [];
  for (let cx = 0; cx < nx; cx++) { g.fill(0); const c = G.chunkBoxes(G.X0 / 16 + cx, G.Z0 / 16 + cz, (p, q) => T.boxesFor(p, q)); const X = c.x0, Z = c.z0;
    for (const [x1, y1, z1, x2, y2, z2, id] of c.boxes) { const k = K(id), t = Math.min(y2, HH - 1); for (let x = x1 - X; x <= x2 - X; x++) for (let z = z1 - Z; z <= z2 - Z; z++) { const o = (z * 16 + x) * HH; g.fill(k, o + y1, o + t + 1); } }
    for (let z = 0; z < 16; z++) for (let x = 0; x < 16; x++) { const o = (z * 16 + x) * HH, top = G.heightIn(cx * 16 + x + .5, Math.min(G.HZ - .5, cz * 16 + z + .5)), at = n++; let m = 0, roof = false;
      for (let y = Math.min(top + 1, HH - 4); y >= 2 && m < 11; y--) { if (g[o + y] && !g[o + y + 1] && !g[o + y + 2]) { out[++n - 1] = y > 255 ? 255 : y; out[++n - 1] = roof && y < top - 3 ? 1 : 0; m++; } if (g[o + y] === 1 && y <= top) roof = true; }
      out[at] = m; } }
  fs.writeFileSync(`${process.env.FL}/fl_${cz}.bin`, out.subarray(0, n)); }
