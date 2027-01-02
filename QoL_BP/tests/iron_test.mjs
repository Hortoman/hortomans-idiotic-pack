// Iron that rusts: ages one by one, water hurries it, wax stops it, comb and axe do what they do to copper; every block has its file, texture, name and recipe.
import fs from "node:fs"; import * as I from "./scripts/iron.js"; import { FORMS, AGES } from "./scripts/iron_data.js";
let bad = 0; const ok = (w, c, x = "") => { if (!c) bad++; console.log(c ? "ok  " : "FAIL", w, x); }, BP = process.env.QOL_BP, RP = process.env.QOL_RP, J = (p) => JSON.parse(fs.readFileSync(p));
const block = (id, near = "minecraft:air", dim = "minecraft:overworld") => ({ typeId: id, dimension: { id: dim }, offset: () => ({ typeId: near }), setType(t) { this.typeId = t; } });
const lang = fs.readFileSync(RP + "/texts/en_US.lang", "utf8"), atlas = J(RP + "/textures/terrain_texture.json").texture_data; let miss = [];
for (const f of FORMS) for (let a = 0; a < 4; a++) for (const w of [false, true]) { const id = I.ironId(f, a, w), d = J(`${BP}/blocks/${id.slice(4)}.json`)["minecraft:block"], t = d.components["minecraft:material_instances"]["*"].texture; if (d.description.identifier !== id || !atlas[t] || !fs.existsSync(`${RP}/${atlas[t].textures}.png`) || !lang.includes(`tile.${id}.name=`) || !!d.components["qol:rusts"] !== (!w && a < 3)) miss.push(id); }
ok("32 blocks, each with file, texture and name; only bare ones rust", !miss.length, miss.join());
const b = block("qol:iron_plating"); I.rustTick(b, 0.01); I.rustTick(b, 0.01); I.rustTick(b, 0.01); const end = b.typeId; I.rustTick(b, 0.01); ok("clean, stained, rusted, corroded, and there it stops", end === "qol:corroded_iron_plating" && b.typeId === end);
const w = block("qol:waxed_rusted_iron_girder"); ok("wax stops it", !I.rustTick(w, 0) && w.typeId === "qol:waxed_rusted_iron_girder");
ok("water hurries it", !I.rustTick(block("qol:iron_grating"), 0.1) && I.rustTick(block("qol:iron_grating", "minecraft:water"), 0.1)); ok("dry Mars hardly rusts", !I.rustTick(block("qol:iron_grating", "minecraft:air", "qol:mars"), 0.03));
ok("honeycomb waxes", I.worked("qol:stained_riveted_iron", "minecraft:honeycomb")?.to === "qol:waxed_stained_riveted_iron" && !I.worked("qol:waxed_riveted_iron", "minecraft:honeycomb"));
ok("the axe: first the wax, then age by age", I.worked("qol:waxed_rusted_iron_plating", "minecraft:iron_axe")?.to === "qol:rusted_iron_plating" && I.worked("qol:rusted_iron_plating", "minecraft:diamond_axe")?.to === "qol:stained_iron_plating" && !I.worked("qol:iron_plating", "minecraft:iron_axe") && !I.worked("qol:rusted_iron_plating", "minecraft:iron_pickaxe"));
ok("vanilla iron is left alone", !I.ironOf("minecraft:iron_block") && !I.worked("minecraft:iron_block", "minecraft:honeycomb"));
process.exit(bad ? 1 : 0);
