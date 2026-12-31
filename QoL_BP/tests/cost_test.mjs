// The made-up body of the performance hall: every build differs from the first in one number only, counted on the files; "still" differs from "bones" only in what its clip moves. Then the three that are no such body: a bare thing and the two bodies of a real animal.
import { readFileSync } from "node:fs";
const X = await import("./scripts/zoo_lab.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const RP = process.env.QOL_RP, BP = process.env.QOL_BP, json = (p) => JSON.parse(readFileSync(p, "utf8")), png = (p) => { const b = readFileSync(p); return `${b.readUInt32BE(16)}x${b.readUInt32BE(20)}`; };
const src = readFileSync(BP + "/make_cost_bodies.py", "utf8"), BUILDS = JSON.parse(src.match(/BUILDS = (\[[^\]]*\])/)[1]);
const cl = json(RP + "/entity/cost_body.entity.json")["minecraft:client_entity"].description, a = json(RP + "/render_controllers/cost_body.render_controllers.json").render_controllers["controller.render.qol_cost_body"].arrays;
const clip = json(RP + "/animations/cost_body.animation.json").animations;
const clipsOf = (i) => { const on = cl.scripts.animate.flatMap(Object.entries).filter(([, when]) => new Function("return " + when.replaceAll("query.property('qol:build')", i))()); return on.map(([k]) => clip[cl.animations[k]]); };
const keys = (c) => (typeof c === "object" && !Array.isArray(c) ? Object.entries(c).map(([t, x]) => [+t, x]) : [[0, c]]), channels = (l) => l.flatMap((a) => Object.values(a.bones).flatMap(Object.values));
const facts = BUILDS.map((k, i) => {
  const of = (s) => s.split(".")[1], id = cl.geometry[of(a.geometries["Array.bodies"][i])], g = json(`${RP}/models/entity/${id.replace(/geometry\.(qol_(?=look))?/, "")}.geo.json`)["minecraft:geometry"][0], cubes = g.bones.flatMap((b) => b.cubes ?? []), tex = cl.textures[of(a.textures["Array.sheets"][i])];
  const on = clipsOf(i), clipped = [...new Set(on.flatMap((a) => Object.keys(a.bones)))], area = (c, f) => { const [x, y, z] = c.size; return { n: x * y, s: x * y, e: z * y, w: z * y, u: x * z, d: x * z }[f[0]]; };
  return { boxes: cubes.length, faces: cubes.reduce((n, c) => n + Object.keys(c.uv).length, 0), bones: g.bones.length, holes: /holes/.test(tex), sheet: png(`${RP}/${tex}.png`), material: cl.materials[of(a.materials["Array.skins"][i])], area: cubes.reduce((n, c) => n + Object.keys(c.uv).reduce((m, f) => m + area(c, f), 0), 0),
    clips: on.length, channels: channels(on).length, keys: channels(on).reduce((n, c) => n + keys(c).length, 0), moved: clipped.length, scale: new Function("return " + cl.scripts.scale.replaceAll("query.property('qol:build')", i))(), own: clipped.every((n) => g.bones.some((b) => b.name === n)) };
});
const base = facts[0], one = ["boxes", "faces", "bones", "holes", "sheet", "material"], want = { faces: "faces", boxes: "boxes", bones: "bones", holes: "holes", culled: "material" }, SAME = Object.keys(want), AT = (k) => facts[BUILDS.indexOf(k)];
ok(base.material === "entity_alphatest" && !base.holes, `the first: ${JSON.stringify(base)}`);
SAME.forEach((k) => { const f = AT(k), d = one.filter((q) => f[q] !== base[q]); ok(d.join() === want[k], `${k}: only ${d} changes, ${base[want[k]]} to ${f[want[k]]}`); });
ok(facts[1].faces >= 2 * base.faces && facts[2].boxes >= 2 * base.boxes && facts[3].bones >= 4 * base.bones, "each by enough to be seen");
ok(["still", ...SAME].every((k) => AT(k).area < base.area * 1.25 && AT(k).scale === 1), `the painted area stays: ${facts.map((f) => Math.round(f.area))}`);
const bones = facts[BUILDS.indexOf("bones")], still = facts[BUILDS.indexOf("still")];
ok(one.every((q) => still[q] === bones[q]) && still.moved === base.moved && bones.moved > 4 * base.moved, `still: the ${still.bones} bones of the other, ${still.moved} of them moving in place of ${bones.moved}`);
ok(facts.every((f) => f.own && (f === still || !f.moved || f.moved === f.bones - 1)), "every bone moves, and no clip names a bone that is not there");
ok([base, ...SAME.map(AT), still].every((f) => f.clips === 1), "one clip each, but for the heavy ones");
const thin = AT("thin"), heavy = AT("heavy"), ours = json(RP + "/animations/look_baryonyx_concept.animation.json").animations["animation.qol_look_baryonyx_concept.walk"], most = channels([ours]);
ok([thin, heavy].every((f) => one.every((q) => f[q] === base[q]) && f.moved === base.moved && f.scale === 1), "clips: the same body, sheet and bones that move");
ok(thin.clips === 1 && thin.channels === 24 && heavy.channels >= most.length * 0.85 && heavy.keys >= most.reduce((n, c) => n + keys(c).length, 0) && heavy.keys > 20 * thin.keys, `thin: ${thin.clips} clip, ${thin.channels} channels, ${thin.keys} keys; heavy: ${heavy.clips}, ${heavy.channels}, ${heavy.keys}; the heaviest of ours: ${most.length}, ${most.reduce((n, c) => n + keys(c).length, 0)}`);
const at = (c, t) => { const l = keys(c), i = l.findIndex(([q]) => q >= t), [b, y] = l[i], [a, x] = l[Math.max(0, i - 1)]; return y.map((q, k) => (b === a ? q : x[k] + ((q - x[k]) * (t - a)) / (b - a))); };
const pose = (i, bone, t) => ["rotation", "position"].map((w) => clipsOf(i).map((a) => a.bones[bone]?.[w]).filter(Boolean).reduce((s, c) => at(c, t).map((q, k) => q + s[k]), [0, 0, 0]));
let off = 0; for (const b of Object.keys(clip["animation.qol_cost.thin"].bones)) for (let t = 0; t <= 2; t += 0.0173) { const [x, y] = ["thin", "heavy"].map((k) => pose(BUILDS.indexOf(k), b, t).flat()); x.forEach((q, k) => { off = Math.max(off, Math.abs(q - y[k])); }); }
ok(off < 0.001 && Object.values(clip).every((c) => c.animation_length === 2), `and the same move at every moment: ${off.toFixed(5)} degrees apart at most`);
ok(AT("bare").boxes === 1 && AT("bare").bones === 1 && !AT("bare").moved, "the bare thing: one box, one bone, no clip");
const full = AT("full"), far = AT("far"), beast = json(RP + "/entity/look_diprotodon_adult.entity.json")["minecraft:client_entity"].description;
ok(full.faces > 2 * far.faces && full.boxes > 1.5 * far.boxes && full.bones === far.bones && full.sheet === far.sheet && !full.moved && !far.moved && full.scale === +beast.scripts.scale && far.scale === full.scale, `the two bodies of the Diprotodon, in its size, standing still: ${full.faces} faces and ${full.boxes} boxes, ${far.faces} and ${far.boxes}`);
ok(JSON.stringify(X.BUILDS) === JSON.stringify(BUILDS) && json(BP + "/entities/cost_body.json")["minecraft:entity"].description.properties["qol:build"].range[1] === BUILDS.length - 1, "the script knows the builds in the order of the files");
const asked = new Set(X.stepsOf("auto").flatMap((s) => s.cols.flatMap((c) => c.of.map((g) => g.build)))); asked.delete(undefined);
ok(asked.size === BUILDS.length, `and the test asks for every one of them: ${[...asked].sort((x, y) => x - y)}`);
process.exit(bad ? 1 : 0);
