// Animals without a hole in their paint wear the plain material (solid.py): the list says who, every still follows its animal, and no coat of theirs shows a texel that is not fully painted.
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { inflateSync } from "node:zlib";
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const RP = process.env.QOL_RP, BP = process.env.QOL_BP, json = (p) => JSON.parse(readFileSync(p, "utf8").replace(/^\s*\/\/.*$/gm, ""));
/** the alpha of a sheet of 8 bits a channel; undefined if it has none */
function alpha(path) {
  const b = readFileSync(path), w = b.readUInt32BE(16), h = b.readUInt32BE(20), kind = b[25], parts = []; let clear = false;
  for (let i = 8; i < b.length;) { const n = b.readUInt32BE(i), k = b.toString("latin1", i + 4, i + 8); if (k === "IDAT") parts.push(b.subarray(i + 8, i + 8 + n)); if (k === "tRNS") clear = true; i += n + 12; }
  if (kind !== 6) { if (clear) throw new Error(`${path}: a sheet with clear colours of kind ${kind}, teach this test to read it`); return { w, h }; }
  const raw = inflateSync(Buffer.concat(parts)), row = w * 4, px = new Uint8Array(row * h);
  for (let y = 0, at = 0; y < h; y++) {
    const f = raw[at++];
    for (let x = 0; x < row; x++) { const l = x > 3 ? px[y * row + x - 4] : 0, u = y ? px[(y - 1) * row + x] : 0, c = x > 3 && y ? px[(y - 1) * row + x - 4] : 0, p = l + u - c, d = [Math.abs(p - l), Math.abs(p - u), Math.abs(p - c)]; px[y * row + x] = raw[at++] + [0, l, u, (l + u) >> 1, d[0] <= d[1] && d[0] <= d[2] ? l : d[1] <= d[2] ? u : c][f]; }
  }
  return { w, h, a: (x, y) => px[(y * w + x) * 4 + 3] };
}
const rects = ({ uv = [0, 0], size }) => { if (!Array.isArray(uv)) return Object.values(uv).map((q) => [...q.uv, ...(q.uv_size ?? [1, 1])]); const [w, h, d] = size.map(Math.floor), [u, v] = uv; return [[u + d, v, w, d], [u + d + w, v, w, d], [u, v + d, d, h], [u + d, v + d, w, h], [u + d + w, v + d, d, h], [u + 2 * d + w, v + d, w, h]]; };
const geo = Object.fromEntries(readdirSync(RP + "/models/entity").flatMap((f) => json(`${RP}/models/entity/${f}`)["minecraft:geometry"] ?? []).map((g) => [g.description.identifier, g]));
const look = Object.fromEntries(readdirSync(RP + "/entity").map((f) => json(`${RP}/entity/${f}`)["minecraft:client_entity"].description).map((d) => [d.identifier.split(":")[1], d]));
const SOLID = readFileSync(BP + "/solid.py", "utf8").match(/frozenset\("""([^"]+)"""/)[1].trim().split(/\s+/), plain = (n) => look[n]?.materials.default === "entity";
for (const n of SOLID) {
  const kin = [n, ...(look["still_" + n] ? ["still_" + n] : [])], seen = []; let texels = 0;
  for (const m of kin) for (const t of Object.values(look[m]?.textures ?? {})) {
    if (seen.includes(t)) continue; seen.push(t); const s = alpha(`${RP}/${t}.png`); if (!s.a) continue;
    for (const g of new Set(Object.values(look[m].geometry).map((i) => geo[i]))) for (const c of g.bones.flatMap((b) => b.cubes ?? [])) for (const [u, v, w, h] of rects(c)) {
      const kx = s.w / g.description.texture_width, ky = s.h / g.description.texture_height, x0 = Math.floor(Math.min(u, u + w) * kx + .01), x1 = Math.ceil(Math.max(u, u + w) * kx - .01), y0 = Math.floor(Math.min(v, v + h) * ky + .01), y1 = Math.ceil(Math.max(v, v + h) * ky - .01);
      for (let y = Math.max(0, y0); y < Math.min(s.h, y1); y++) for (let x = Math.max(0, x0); x < Math.min(s.w, x1); x++) if (s.a(x, y) < 255) texels++;
    }
  }
  ok(kin.every(plain) && seen.length && !texels, `${n}: ${kin.map((m) => `${m} wears ${look[m]?.materials.default}`).join(", ")}; ${seen.length} coats, ${texels} texels with a hole`);
}
const extra = Object.keys(look).filter((n) => plain(n) && !SOLID.includes(n.replace(/^(still|pan)_/, "")) && n !== "zoo_mural"); ok(!extra.length, `nobody wears it without being on the list${extra.length ? ": " + extra : ""}`);
process.exit(bad ? 1 : 0);
