// The made-up body of the performance hall: every build differs from the first in one number only, counted on the files; "still" differs from "bones" only in what its clip moves. Then the three that are no such body: a bare thing and the two bodies of a real animal.
import { readFileSync } from "node:fs";
const X = await import("./scripts/zoo_lab.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const RP = process.env.QOL_RP, BP = process.env.QOL_BP, json = (p) => JSON.parse(readFileSync(p, "utf8")), png = (p) => { const b = readFileSync(p); return `${b.readUInt32BE(16)}x${b.readUInt32BE(20)}`; };
const src = readFileSync(BP + "/make_cost_bodies.py", "utf8"), BUILDS = JSON.parse(src.match(/BUILDS = (\[[^\]]*\])/)[1]);
const cl = json(RP + "/entity/cost_body.entity.json")["minecraft:client_entity"].description, a = json(RP + "/render_controllers/cost_body.render_controllers.json").render_controllers["controller.render.qol_cost_body"].arrays;
const clip = json(RP + "/animations/cost_body.animation.json").animations;
const clipOf = (i) => { const on = cl.scripts.animate.flatMap(Object.entries).filter(([, when]) => new Function("return " + when.replaceAll("query.property('qol:build')", i))()); if (on.length > 1) throw new Error("one clip a build"); return on.length ? cl.animations[on[0][0]] : null; };
const facts = BUILDS.map((k, i) => {
  const of = (s) => s.split(".")[1], id = cl.geometry[of(a.geometries["Array.bodies"][i])], g = json(`${RP}/models/entity/${id.replace(/geometry\.(qol_(?=look))?/, "")}.geo.json`)["minecraft:geometry"][0], cubes = g.bones.flatMap((b) => b.cubes ?? []), tex = cl.textures[of(a.textures["Array.sheets"][i])];
  const clipped = clipOf(i) ? Object.keys(clip[clipOf(i)].bones) : [], area = (c, f) => { const [x, y, z] = c.size; return { n: x * y, s: x * y, e: z * y, w: z * y, u: x * z, d: x * z }[f[0]]; };
  return { boxes: cubes.length, faces: cubes.reduce((n, c) => n + Object.keys(c.uv).length, 0), bones: g.bones.length, holes: /holes/.test(tex), sheet: png(`${RP}/${tex}.png`), material: cl.materials[of(a.materials["Array.skins"][i])], area: cubes.reduce((n, c) => n + Object.keys(c.uv).reduce((m, f) => m + area(c, f), 0), 0),
    moved: clipped.length, scale: new Function("return " + cl.scripts.scale.replaceAll("query.property('qol:build')", i))(), own: clipped.every((n) => g.bones.some((b) => b.name === n)) };
});
const base = facts[0], one = ["boxes", "faces", "bones", "holes", "sheet", "material"], want = { faces: "faces", boxes: "boxes", bones: "bones", holes: "holes", culled: "material", sheet: "sheet" }, SAME = Object.keys(want), AT = (k) => facts[BUILDS.indexOf(k)];
ok(base.material === "entity_alphatest" && !base.holes, `the first: ${JSON.stringify(base)}`);
SAME.forEach((k) => { const f = AT(k), d = one.filter((q) => f[q] !== base[q]); ok(d.join() === want[k], `${k}: only ${d} changes, ${base[want[k]]} to ${f[want[k]]}`); });
ok(facts[1].faces >= 2 * base.faces && facts[2].boxes >= 2 * base.boxes && facts[3].bones >= 4 * base.bones, "each by enough to be seen");
ok(["still", ...SAME].every((k) => AT(k).area < base.area * 1.25 && AT(k).scale === 1), `the painted area stays: ${facts.map((f) => Math.round(f.area))}`);
const bones = facts[BUILDS.indexOf("bones")], still = facts[BUILDS.indexOf("still")];
ok(one.every((q) => still[q] === bones[q]) && still.moved === base.moved && bones.moved > 4 * base.moved, `still: the ${still.bones} bones of the other, ${still.moved} of them moving in place of ${bones.moved}`);
ok(facts.every((f) => f.own && (f === still || !f.moved || f.moved === f.bones - 1)), "every bone moves, and no clip names a bone that is not there");
const px = (f) => { const [w, h] = f.sheet.split("x").map(Number); return w * h * 4 / 1048576; };
ok(px(AT("sheet")) === 8 && px(base) < 0.1, `the big sheet takes ${px(AT("sheet"))} MB against ${px(base)}`);
ok(AT("bare").boxes === 1 && AT("bare").bones === 1 && !AT("bare").moved, "the bare thing: one box, one bone, no clip");
const full = AT("full"), far = AT("far"), beast = json(RP + "/entity/look_diprotodon_adult.entity.json")["minecraft:client_entity"].description;
ok(full.faces > 2 * far.faces && full.boxes > 1.5 * far.boxes && full.bones === far.bones && full.sheet === far.sheet && !full.moved && !far.moved && full.scale === +beast.scripts.scale && far.scale === full.scale, `the two bodies of the Diprotodon, in its size, standing still: ${full.faces} faces and ${full.boxes} boxes, ${far.faces} and ${far.boxes}`);
ok(JSON.stringify(X.BUILDS) === JSON.stringify(BUILDS) && json(BP + "/entities/cost_body.json")["minecraft:entity"].description.properties["qol:build"].range[1] === BUILDS.length - 1, "the script knows the builds in the order of the files");
const asked = new Set(X.stepsOf("auto").flatMap((s) => s.cols.flatMap((c) => c.of.map((g) => g.build)))); asked.delete(undefined);
ok(asked.size === BUILDS.length, `and the test asks for every one of them: ${[...asked].sort((x, y) => x - y)}`);
process.exit(bad ? 1 : 0);
