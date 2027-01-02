// A new animal needs a few rows that nothing else asks for: forgotten, it just behaves like nobody. Here they shout.
// A row of tools/roster.json that has none on purpose says why: "noicon", "nospawn".
import { readFileSync, readdirSync, existsSync } from "node:fs";
const { SPAWN_FAMILIES } = await import("./scripts/spawns.js");
const { ZOO } = await import("./scripts/zoo_data.js");
const BP = process.env.QOL_BP;
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const json = (p) => JSON.parse(readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
const rows = json(`${BP}/../tools/roster.json`);
const none = (bad, what) => ok(!bad.length, bad.length ? `${what}: ${bad.map((r) => r.id ?? r).join(", ")}` : what);

const spawnable = readdirSync(`${BP}/entities`).map((f) => json(`${BP}/entities/${f}`)["minecraft:entity"].description).filter((d) => d.is_spawnable && !["qol:hydra", "qol:black_phoenix"].includes(d.identifier)).map((d) => d.identifier.slice(4));   // the hydra is a fight, not an animal: BOSSES in make_zoo.py
none(spawnable.filter((id) => !rows.some((r) => r.id === id)), "every animal has a row in tools/roster.json");
none(rows.filter((r) => !r.noicon && !existsSync(`${process.env.QOL_RP}/textures/ui/tome/${r.icon ?? r.id}.png`)),
  `every animal has a portrait, QoL_RP/textures/ui/tome/<id>.png (or "noicon": why, in tools/roster.json)`);
for (const [key, values] of [["radar", "boss mega arthropod aquatic plain"], ["crowd", "star herd swarm"], ["food", "plants prey ants none"]])
  none(rows.filter((r) => !values.split(" ").includes(r[key])), `every row of tools/roster.json says its "${key}": ${values.replaceAll(" ", ", ")}`);
none(rows.filter((r) => { const m = ZOO.mobs.find((z) => z.id === `qol:${r.id}`); return m && ["radar", "crowd", "food"].some((k) => m[k] !== r[k]); }),
  "the scripts have the traits of the roster (else run make_zoo.py in QoL_BP)");
none(ZOO.mobs.filter((m) => existsSync(`${process.env.QOL_RP}/textures/ui/tome/${m.id.slice(4)}.png`) && m.icon !== `textures/ui/tome/${m.id.slice(4)}`).map((m) => m.id.slice(4)),
  "the scripts have every portrait (else run make_zoo.py in QoL_BP)");
const wild = (r) => existsSync(`${BP}/spawn_rules/${r.id}.json`);
none(rows.filter((r) => !r.nospawn && !wild(r)), `every animal has its biome row in QoL_BP/make_spawns.py, and it was run (or "nospawn": why, in tools/roster.json)`);
const listed = new Set(SPAWN_FAMILIES.flatMap((f) => f.entities));
none(rows.filter((r) => wild(r) && !listed.has(`qol:${r.id}`)), "every wild animal is in a family of SPAWN_FAMILIES, QoL_BP/scripts/spawns.js");
