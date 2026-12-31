// The moves of the two kings as tools/light/tidy.py leaves them: no jump where a move repeats (the runs are whole strides already), no key a straight line would do without, eyes that blink while it walks.
import { readFileSync } from "node:fs";
const RP = process.env.QOL_RP, read = (p) => JSON.parse(readFileSync(`${RP}/${p}`, "utf8")), ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const val = (v, k) => (Array.isArray(v) ? v : v[k]), off = (a, b) => Math.max(...a.map((x, i) => Math.abs(x - b[i])));
for (const n of ["therizinosaurus_canon", "therizinosaurus_condor", "therizinosaurus_cassowary", "therizinosaurus_crane", "baryonyx_concept", "baryonyx_fossil_mix"]) {
  const clips = read(`animations/look_${n}.animation.json`).animations, jumps = []; let spare = 0, keys = 0;
  for (const [a, c] of Object.entries(clips)) for (const [b, chs] of Object.entries(c.bones)) for (const [k, ch] of Object.entries(chs)) {
    if (Array.isArray(ch)) continue;
    const ks = Object.keys(ch).sort((x, y) => x - y), P = ks.map((t) => [Number(t), ch[t]]); keys += ks.length;
    if (k === "rotation" && !a.includes(".run") && off(val(P[0][1], "post"), val(P.at(-1)[1], "pre")) > 2.5) jumps.push(`${a.split(".").pop()} ${b}`);
    for (let i = 1; i < P.length - 1; i++) {
      const [[t0, x], [t, v], [t1, y]] = P.slice(i - 1, i + 2);
      if ([x, v, y].every(Array.isArray) && off(x.map((p, j) => p + ((y[j] - p) * (t - t0)) / (t1 - t0)), v) < 1e-4) spare++;
    }
  }
  ok(!jumps.length, `${n}: every move ends where it begins${jumps.length ? ": " + jumps.slice(0, 6).join(", ") : ""}`);
  ok(spare < keys * 0.02, `${n}: ${keys} keys, ${spare} on a straight line`);
  const c = Object.values(read(`animation_controllers/look_${n}.animation_controllers.json`).animation_controllers)[0].states.walk.animations, eyes = Object.entries(clips).filter(([a]) => c.includes(a.split(".").pop())).flatMap(([, q]) => Object.entries(q.bones)).filter(([b]) => /^(lid|eyes_)/.test(b));
  ok(eyes.length && eyes.some(([, v]) => Object.values(v).some((x) => !Array.isArray(x))), `${n}: it blinks while it walks`);
}
// Size, box and stride go together: one of them alone and the feet slide, or the hand hits the air. A turn of the walk covers `ground` blocks at scale 1.
const BP = process.env.QOL_BP, at = (n) => ({ scale: Number(read(`entity/look_${n}.entity.json`)["minecraft:client_entity"].description.scripts.scale), box: JSON.parse(readFileSync(`${BP}/entities/look_${n}.json`, "utf8"))["minecraft:entity"].components["minecraft:collision_box"], walk: Object.entries(read(`animations/look_${n}.animation.json`).animations).find(([a]) => a.endsWith(".walk"))[1] });
for (const [n, scale, w, h, ground] of [["therizinosaurus_canon", 0.41, 5.2, 10.5, 4.44], ["therizinosaurus_condor", 0.45, 5.2, 9.6, 3.62], ["therizinosaurus_cassowary", 0.45, 4.8, 9.4, 3.62], ["therizinosaurus_crane", 0.45, 5.2, 9.6, 3.62], ["baryonyx_concept", 0.9, 1.8, 3.6, 5.76], ["baryonyx_fossil_mix", 1, 1.6, 2.7, 2.47]]) {
  const k = at(n), near = (a, b) => Math.abs(a - b) < 0.011, stride = k.walk.animation_length / Number(k.walk.anim_time_update.split("*")[1]);
  ok(near(k.scale, scale) && near(k.box.width, w * scale) && near(k.box.height, h * scale) && near(stride, ground * scale), `${n}: scale ${k.scale}, box ${k.box.width} x ${k.box.height}, stride ${stride.toFixed(2)}`);
}
