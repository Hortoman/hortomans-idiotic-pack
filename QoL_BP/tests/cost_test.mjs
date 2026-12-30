// "What Costs" in the performance hall: every build of the test body differs from the first in one number only, counted on the files.
import { readFileSync } from "node:fs";
const X = await import("./scripts/zoo_lab.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const RP = process.env.QOL_RP, BP = process.env.QOL_BP, json = (p) => JSON.parse(readFileSync(p, "utf8")), png = (p) => { const b = readFileSync(p); return `${b.readUInt32BE(16)}x${b.readUInt32BE(20)}`; };
const src = readFileSync(BP + "/make_cost_bodies.py", "utf8"), BUILDS = JSON.parse(src.match(/BUILDS = (\[[^\]]*\])/)[1]);
const cl = json(RP + "/entity/cost_body.entity.json")["minecraft:client_entity"].description, a = json(RP + "/render_controllers/cost_body.render_controllers.json").render_controllers["controller.render.qol_cost_body"].arrays;
const clip = json(RP + "/animations/cost_body.animation.json").animations;
const facts = BUILDS.map((k, i) => {
  const of = (s) => s.split(".")[1], id = cl.geometry[of(a.geometries["Array.bodies"][i])], g = json(`${RP}/models/entity/${id.replace("geometry.", "")}.geo.json`)["minecraft:geometry"][0], cubes = g.bones.flatMap((b) => b.cubes ?? []), tex = cl.textures[of(a.textures["Array.sheets"][i])];
  const area = (c, f) => { const [x, y, z] = c.size; return { n: x * y, s: x * y, e: z * y, w: z * y, u: x * z, d: x * z }[f[0]]; };
  return { boxes: cubes.length, faces: cubes.reduce((n, c) => n + Object.keys(c.uv).length, 0), bones: g.bones.length, holes: /holes/.test(tex), sheet: png(`${RP}/${tex}.png`), material: cl.materials[of(a.materials["Array.skins"][i])], area: cubes.reduce((n, c) => n + Object.keys(c.uv).reduce((m, f) => m + area(c, f), 0), 0),
    moved: Object.keys(clip[cl.animations[k === "bones" ? "many" : "few"]].bones).length, own: g.bones.slice(1).every((b) => clip[cl.animations[k === "bones" ? "many" : "few"]].bones[b.name]) };
});
const base = facts[0], one = ["boxes", "faces", "bones", "holes", "sheet", "material"], want = { faces: "faces", boxes: "boxes", bones: "bones", holes: "holes", sheet: "sheet", culled: "material" };
ok(base.material === "entity_alphatest" && !base.holes, `the first: ${JSON.stringify(base)}`);
BUILDS.slice(1).forEach((k, i) => { const f = facts[i + 1], d = one.filter((q) => f[q] !== base[q]); ok(d.join() === want[k], `${k}: only ${d} changes, ${base[want[k]]} to ${f[want[k]]}`); });
ok(facts[1].faces >= 2 * base.faces && facts[2].boxes >= 2 * base.boxes && facts[3].bones >= 4 * base.bones, "each by enough to be seen");
ok(facts.every((f) => f.area < base.area * 1.25), `the painted area stays: ${facts.map((f) => Math.round(f.area))}`);
ok(facts.every((f) => f.own && f.moved === f.bones - 1), "every bone moves, and no clip names a bone that is not there");
const st = X.stepsOf("cost").filter((s) => s.build !== undefined);
ok(st.length === BUILDS.length && st.every((s, i) => s.build === i && s.ids.length === X.CROWD && s.ids.every((q) => q === "qol:cost_body")), `${X.CROWD} bodies a row, a build a row, in the order of the files: ${st.map((s) => s.label)}`);
process.exit(bad ? 1 : 0);
