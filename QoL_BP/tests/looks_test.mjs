// The looks of the zoo (tools/looks_to_zoo.py): what each one names is there, fits, and nothing of an old one is left behind.
import { readFileSync, readdirSync, existsSync } from "node:fs";
const RP = process.env.QOL_RP, BP = process.env.QOL_BP;
let bad = 0;
const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const load = (p) => JSON.parse(readFileSync(p, "utf8"));
const list = (d) => readdirSync(`${RP}/${d}`).filter((f) => f.startsWith("look_") && !f.startsWith("look_solifuge_redrawn."));   // an old name that only wears the look of its heir: heirs_test
const png = (t) => { const b = readFileSync(`${RP}/${t}.png`); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
const all = (d, key) => Object.assign({}, ...list(d).map((f) => load(`${RP}/${d}/${f}`)[key]));
const geo = new Map(list("models/entity").flatMap((f) => load(`${RP}/models/entity/${f}`)["minecraft:geometry"]).map((g) => [g.description.identifier, g]));
const clips = all("animations", "animations"), ctls = all("animation_controllers", "animation_controllers"), rends = all("render_controllers", "render_controllers");
const used = { pictures: new Set(), bodies: new Set(), clips: new Set(), controllers: new Set(), renders: new Set() };
const wrong = [];
let looks = 0, played = 0;
for (const f of list("entity")) {
  const d = load(`${RP}/entity/${f}`)["minecraft:client_entity"].description, me = d.identifier.slice(4), say = (t) => wrong.push(`${me}: ${t}`);
  looks++;
  const bodies = Object.entries(d.geometry).filter(([k]) => k !== "far"), props = load(`${BP}/entities/${me}.json`)["minecraft:entity"].description.properties;
  if (d.geometry.far) used.bodies.add(d.geometry.far);   // far_test.mjs looks at the plain bodies
  for (const [form, i] of bodies) {
    used.bodies.add(i);
    const g = geo.get(i);
    if (!g) { say(`no body ${i}`); continue; }
    const bones = new Set(g.bones.map((b) => b.name)), size = [g.description.texture_width, g.description.texture_height];
    if (bones.size !== g.bones.length) say(`two bones with one name in ${form}`);
    for (const b of g.bones) if (b.parent && !bones.has(b.parent)) say(`${form}: ${b.name} hangs on ${b.parent}, which is not there`);
    for (const t of Object.values(d.textures)) {
      if (!existsSync(`${RP}/${t}.png`)) { say(`no picture ${t}`); continue; }
      if (`${png(t)}` !== `${size}`) say(`${t} is ${png(t)}, ${form} wants ${size}`);
    }
    // a form may lack a piece of the usual body, not the other way round
    if (form === "default") for (const c of Object.values(d.animations).filter((c) => clips[c])) for (const b of Object.keys(clips[c].bones)) if (!bones.has(b)) say(`${c} moves ${b}, which is not there`);
  }
  for (const t of Object.values(d.textures)) used.pictures.add(t.split("/").pop());
  for (const i of Object.values(d.animations)) if (clips[i]) used.clips.add(i); else if (ctls[i]) used.controllers.add(i); else say(`no clip ${i}`);
  for (const a of d.scripts.animate) if (!d.animations[a]) say(`plays ${a}, which has no name`);
  for (const i of Object.values(d.animations).filter((i) => ctls[i])) for (const [n, s] of Object.entries(ctls[i].states)) {
    s.animations = s.animations.map((c) => (typeof c === "string" ? c : Object.keys(c)[0]));   // a clip may come with a weight
    const run = [...new Set([...s.animations, ...d.scripts.animate])].map((a) => clips[d.animations[a]]).filter(Boolean);
    played += run.length;
    for (const a of s.animations) if (!d.animations[a]) say(`${n} plays ${a}, which has no name`);
    for (const t of s.transitions ?? []) for (const to of Object.keys(t)) if (!ctls[i].states[to]) say(`${n} goes to ${to}, which is not there`);
    // the game adds up what two clips write: a lid with two sizes is nobody's guess
    const sized = run.map((c) => new Set(Object.entries(c.bones).filter(([, v]) => v.scale).map(([b]) => b)));
    for (const [k, a] of sized.entries()) for (const b of a) if (sized.some((o, j) => j > k && o.has(b))) say(`${n}: two clips give ${b} a size`);
  }
  // the numbers the behaviour counts with reach every coat, form and move, and no further
  const coats = Object.keys(d.textures).length, top = (p) => props[`qol:look_${p}`]?.range[1];
  const wraps = d.render_controllers.every((i) => rends[i]?.textures?.[0]?.includes(`math.mod(query.property('qol:look_coat'), ${coats})`));   // it had more coats once: a number left over from an old world is drawn as one that exists
  if (wraps ? top("coat") < coats : top("coat") !== Math.max(1, coats - 1)) say(`${coats} coats, counts to ${top("coat")}`);
  if ((top("form") ?? 0) !== bodies.length - 1) say(`${bodies.length} forms, counts to ${top("form")}`);
  for (const i of d.render_controllers) {
    used.renders.add(i);
    const r = rends[i];
    if (!r) { say(`no render controller ${i}`); continue; }
    if (r.arrays.textures["Array.coats"].length !== coats) say("coats missing in the render controller");
    if ((r.arrays.geometries?.["Array.forms"]?.length ?? 1) !== bodies.length) say("forms missing in the render controller");
  }
}
ok(looks > 20 && played > 100, `looks read: ${looks}, clips in their states: ${played}`);
ok(!wrong.length, "everything a look names is there and fits" + (wrong.length ? `\n     ${wrong.join("\n     ")}` : ""));
const left = [...list("textures/entity").map((f) => f.replace(/\.png$/, "")).filter((t) => !used.pictures.has(t)), ...[...geo.keys()].filter((i) => !used.bodies.has(i)), ...Object.keys(clips).filter((i) => !used.clips.has(i)), ...Object.keys(ctls).filter((i) => !used.controllers.has(i)), ...Object.keys(rends).filter((i) => !used.renders.has(i))];
ok(!left.length, "nothing is left that no look uses " + left.join(" "));
if (bad) { console.log(`${bad} FAILED`); process.exit(1); }
