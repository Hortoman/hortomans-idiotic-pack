// The plain bodies worn from afar (tools/light/far.py): the same bones and sheet as the near one, far fewer boxes, chosen by distance; and what the ants search.
import { readFileSync, readdirSync } from "node:fs";
const RP = process.env.QOL_RP, BP = process.env.QOL_BP, read = (p) => JSON.parse(readFileSync(p, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
const body = (n) => read(`${RP}/models/entity/${n}.geo.json`)["minecraft:geometry"][0], count = (g) => g.bones.reduce((a, b) => a + (b.cubes?.length ?? 0), 0);
const names = readdirSync(`${RP}/models/entity`).filter((f) => f.endsWith("_far.geo.json")).map((f) => f.slice(0, -13));
ok(["look_diprotodon_adult", "worker_ant", "soldier_ant"].every((n) => names.includes(n)), `plain bodies: ${names.join(", ")}`);
for (const n of names) {
  const near = body(n), far = body(`${n}_far`), d = read(`${RP}/entity/${n}.entity.json`)["minecraft:client_entity"].description, rc = Object.entries(read(`${RP}/render_controllers/${n}.render_controllers.json`).render_controllers)[0];
  const bones = (g) => JSON.stringify(g.bones.map(({ cubes, ...b }) => b)), all = new Set(near.bones.flatMap((b) => (b.cubes ?? []).map((c) => b.name + JSON.stringify(c))));
  ok(bones(near) === bones(far), `${n}: the same bones, so every move fits`);
  ok(count(far) <= count(near) * 0.64 && far.bones.every((b) => (b.cubes ?? []).every((c) => all.has(b.name + JSON.stringify(c)))), `${n}: ${count(near)} boxes near, ${count(far)} far, none of them new`);
  ok(near.description.texture_width === far.description.texture_width && near.description.texture_height === far.description.texture_height, `${n}: one sheet for both`);
  ok(d.geometry.default === near.description.identifier && d.geometry.far === far.description.identifier && d.render_controllers[0] === rc[0], `${n}: both bodies in the entity, with its own controller`);
  ok(JSON.stringify(rc[1].arrays.geometries) === '{"Array.bodies":["Geometry.default","Geometry.far"]}' && /^Array\.bodies\[query\.distance_from_camera > (8|1\d)\]$/.test(rc[1].geometry), `${n}: ${rc[1].geometry}`);
}
for (const n of ["worker_ant", "soldier_ant"]) {
  const found = []; JSON.stringify(read(`${BP}/entities/${n}.json`), (k, v) => { if (k === "minecraft:behavior.nearest_attackable_target") found.push(v); return v; });
  ok(found.length > 1 && found.every((s) => s.scan_interval === 20), `${n}: looks for somebody once a second`);
  ok(read(`${RP}/entity/${n}.entity.json`)["minecraft:client_entity"].description.materials.default === "entity", `${n}: solid, it has no hole in its paint`);
}
