// The light models of tools/light/models: same joints as the animal of the pack, within their budget, and no paint outside the sheet.
import { readFileSync } from "node:fs";
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const RP = process.env.QOL_RP, DIR = RP + "/../tools/light/models", json = (p) => JSON.parse(readFileSync(p, "utf8").replace(/^\s*\/\/.*$/gm, "")), size = (p) => { const b = readFileSync(p); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
for (const [mob, coats, most] of [["solifuge", ["qol_solifuge_a", "qol_solifuge_b", "qol_solifuge_c"], 900], ["look_baryonyx_concept", ["a_blue", "b_river", "c_mud"].map((c) => "look_baryonyx_concept_" + c), 1300]]) {
  const now = json(`${RP}/models/entity/${mob}.geo.json`)["minecraft:geometry"][0], g = json(`${DIR}/${mob}_lean.geo.json`)["minecraft:geometry"][0], d = g.description, B = new Map(g.bones.map((b) => [b.name, b])), old = new Map(now.bones.map((b) => [b.name, b]));
  const named = new Set(Object.values(json(`${RP}/animations/${mob}.animation.json`).animations).flatMap((c) => Object.keys(c.bones ?? {})).filter((n) => old.has(n))), near = (a = [0, 0, 0], b = [0, 0, 0]) => a.every((v, i) => Math.abs(v - b[i]) < .001);
  const uv = g.bones.flatMap((b) => (b.cubes ?? []).flatMap((c) => Object.values(c.uv)));
  ok(uv.length <= most, `${mob}: ${uv.length} faces, at most ${most}`);
  ok(named.size > 5 && [...named].every((n) => B.has(n) && near(B.get(n).pivot, old.get(n).pivot) && near(B.get(n).rotation, old.get(n).rotation)), `${mob}: the ${named.size} joints its clips name are there, where they were`);
  ok(g.bones.every((b) => !b.parent || B.has(b.parent)), `${mob}: every bone hangs from one that exists`);
  ok(uv.every(({ uv: [x, y], uv_size: [w, h] }) => Math.min(x, x + w) >= 0 && Math.min(y, y + h) >= 0 && Math.max(x, x + w) <= d.texture_width && Math.max(y, y + h) <= d.texture_height), `${mob}: all paint inside the sheet`);
  ok(coats.every((c) => size(`${DIR}/${c}_lean.png`).join() === `${d.texture_width},${d.texture_height}`), `${mob}: three coats of ${d.texture_width}x${d.texture_height}`);
}
console.log(bad ? `FAIL ${bad}` : "lean_test passed"); process.exit(bad ? 1 : 0);
