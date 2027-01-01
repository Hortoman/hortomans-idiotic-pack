// The sheets of the animals: no face reads outside its sheet, and no big sheet has empty rows at the foot (the game unpacks all of it). Mended with tools/trim_sheets.py.
import { readFileSync, readdirSync, existsSync } from "node:fs";
const RP = process.env.QOL_RP;
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const files = (d) => readdirSync(`${RP}/${d}`, { recursive: true }).filter((f) => f.endsWith(".json")).map((f) => JSON.parse(readFileSync(`${RP}/${d}/${f}`, "utf8")));
const geo = new Map(files("models").flatMap((f) => f["minecraft:geometry"] ?? []).map((g) => [g.description.identifier, g]));
const png = (t) => { const b = readFileSync(`${RP}/${t}.png`); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
const reach = (g) => {
  let x = 0, y = 0;
  for (const c of (g.bones ?? []).flatMap((b) => b.cubes ?? [])) {
    const [w, h, d] = c.size.map((v) => Math.max(1, Math.ceil(v)));
    const ends = Array.isArray(c.uv) ? [[c.uv[0] + 2 * (w + d), c.uv[1] + d + h]] : Object.values(c.uv ?? {}).map((f) => [0, 1].map((i) => Math.max(f.uv[i], f.uv[i] + f.uv_size[i])));
    for (const [a, b] of ends) { x = Math.max(x, a); y = Math.max(y, b); }
  }
  return [x, y];
};
const out = [], bent = [], empty = [];
let seen = 0;
// one sheet, several things (an animal and the weapon it has thrown): empty is only what none of them reads
const read = new Map(); for (const f of [...files("entity"), ...files("attachables")]) { const d = (f["minecraft:client_entity"] ?? f["minecraft:attachable"]).description, far = Object.values(d.geometry ?? {}).filter((i) => geo.has(i)).map((i) => reach(geo.get(i))); if (far.length) for (const t of Object.values(d.textures ?? {})) { const o = read.get(t) ?? [0, 0]; read.set(t, [0, 1].map((i) => Math.max(o[i], ...far.map((r) => r[i])))); } }
for (const f of [...files("entity"), ...files("attachables")]) {
  const d = (f["minecraft:client_entity"] ?? f["minecraft:attachable"]).description, ours = Object.values(d.geometry ?? {}).filter((i) => geo.has(i)).map((i) => geo.get(i));
  // left out: bodies of the game itself, and the paintings, where each picture has a frame of its own size
  if (!ours.length || ours.length !== Object.keys(d.geometry).length || new Set(ours.map((g) => `${g.description.texture_width} ${g.description.texture_height}`)).size > 1) continue;
  const far = ours.map(reach), need = [0, 1].map((i) => Math.max(...far.map((r) => r[i])));
  for (const t of Object.values(d.textures ?? {})) {
    if (!existsSync(`${RP}/${t}.png`)) continue;
    const [W, H] = png(t);
    if (Math.max(W, H) < 128) continue;
    seen++;
    for (const g of ours) {
      const u = [g.description.texture_width, g.description.texture_height];
      if (W / u[0] !== H / u[1]) bent.push(d.identifier);
      if (need[0] > u[0] || need[1] > u[1]) out.push(d.identifier);
      if (u[0] % 2 === 0 && u[0] / 2 >= read.get(t)[0]) empty.push(d.identifier);
      if (H - Math.ceil(read.get(t)[1] * H / u[1]) >= 16) empty.push(d.identifier);
    }
  }
}
const list = (a) => [...new Set(a)].join(" ");
ok(seen > 100, `big sheets read: ${seen}`);
ok(!out.length, "every face reads inside its sheet " + list(out));
ok(!bent.length, "the size in every geometry has the shape of its picture " + list(bent));
ok(!empty.length, "no big sheet has 16 empty rows at the foot or an empty half (else run tools/trim_sheets.py) " + list(empty));
