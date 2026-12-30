// The made-up body of the performance hall: every build differs from the first in one number only, counted on the files; "still" differs from "bones" only in what its clip moves.
import { readFileSync } from "node:fs";
const X = await import("./scripts/zoo_lab.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const RP = process.env.QOL_RP, BP = process.env.QOL_BP, json = (p) => JSON.parse(readFileSync(p, "utf8")), png = (p) => { const b = readFileSync(p); return `${b.readUInt32BE(16)}x${b.readUInt32BE(20)}`; };
const src = readFileSync(BP + "/make_cost_bodies.py", "utf8"), BUILDS = JSON.parse(src.match(/BUILDS = (\[[^\]]*\])/)[1]);
const cl = json(RP + "/entity/cost_body.entity.json")["minecraft:client_entity"].description, a = json(RP + "/render_controllers/cost_body.render_controllers.json").render_controllers["controller.render.qol_cost_body"].arrays;
const clip = json(RP + "/animations/cost_body.animation.json").animations;
const clipOf = (i) => { const on = cl.scripts.animate.flatMap(Object.entries).filter(([, when]) => new Function("return " + when.replaceAll("query.property('qol:build')", i))()); if (on.length !== 1) throw new Error("one clip a build"); return cl.animations[on[0][0]]; };
const facts = BUILDS.map((k, i) => {
  const of = (s) => s.split(".")[1], id = cl.geometry[of(a.geometries["Array.bodies"][i])], g = json(`${RP}/models/entity/${id.replace("geometry.", "")}.geo.json`)["minecraft:geometry"][0], cubes = g.bones.flatMap((b) => b.cubes ?? []), tex = cl.textures[of(a.textures["Array.sheets"][i])];
  const area = (c, f) => { const [x, y, z] = c.size; return { n: x * y, s: x * y, e: z * y, w: z * y, u: x * z, d: x * z }[f[0]]; };
  return { boxes: cubes.length, faces: cubes.reduce((n, c) => n + Object.keys(c.uv).length, 0), bones: g.bones.length, holes: /holes/.test(tex), sheet: png(`${RP}/${tex}.png`), material: cl.materials[of(a.materials["Array.skins"][i])], area: cubes.reduce((n, c) => n + Object.keys(c.uv).reduce((m, f) => m + area(c, f), 0), 0),
    moved: Object.keys(clip[clipOf(i)].bones).length, own: Object.keys(clip[clipOf(i)].bones).every((n) => g.bones.some((b) => b.name === n)) };
});
const base = facts[0], one = ["boxes", "faces", "bones", "holes", "sheet", "material"], want = { faces: "faces", boxes: "boxes", bones: "bones", holes: "holes", culled: "material" };
ok(base.material === "entity_alphatest" && !base.holes, `the first: ${JSON.stringify(base)}`);
BUILDS.slice(1).filter((k) => k !== "still").forEach((k) => { const i = BUILDS.indexOf(k) - 1, f = facts[i + 1], d = one.filter((q) => f[q] !== base[q]); ok(d.join() === want[k], `${k}: only ${d} changes, ${base[want[k]]} to ${f[want[k]]}`); });
ok(facts[1].faces >= 2 * base.faces && facts[2].boxes >= 2 * base.boxes && facts[3].bones >= 4 * base.bones, "each by enough to be seen");
ok(facts.every((f) => f.area < base.area * 1.25), `the painted area stays: ${facts.map((f) => Math.round(f.area))}`);
const bones = facts[BUILDS.indexOf("bones")], still = facts[BUILDS.indexOf("still")];
ok(one.every((q) => still[q] === bones[q]) && still.moved === base.moved && bones.moved > 4 * base.moved, `still: the ${still.bones} bones of the other, ${still.moved} of them moving in place of ${bones.moved}`);
ok(facts.every((f) => f.own && (f === still || f.moved === f.bones - 1)), "every bone moves, and no clip names a bone that is not there");
const st = X.stepsOf("auto").filter((s) => s.id === "qol:cost_body");
ok(BUILDS.every((k, i) => st[i].build === i) && st.slice(BUILDS.length).every((s) => s.build === 0) && st.length === BUILDS.length + 2, `a build a row, in the order of the files, then the plain one twice more: ${st.map((s) => s.label)}`);
process.exit(bad ? 1 : 0);
