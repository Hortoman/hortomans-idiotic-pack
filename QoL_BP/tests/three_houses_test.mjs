// Three houses: the museum for real animals, the insect house for every bug, the house of gods and monsters for figures that never wake. Every species has exactly one room.
import { readFileSync, readdirSync } from "node:fs";
import { World, mkPlayer } from "./world_mock.mjs";
import { world, system } from "@minecraft/server";
const Z = await import("./scripts/zoo.js"), C = await import("./scripts/zoo_catalog.js"), L = await import("./scripts/zoo_land.js"), { ZOO } = await import("./scripts/zoo_data.js"), { DIORAMAS } = await import("./scripts/zoo_dioramas.js");
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const p = Z.plan(), F = L.FLOOR, rooms = [...p.exhibits, ...(p.house ?? []), ...(p.temple ?? [])], json = (f) => JSON.parse(readFileSync(f, "utf8").replace(/^\uFEFF/, ""));
const count = {}, species = (e) => { const s = e.members[0], id = s.alive ?? s.id, c = C.catalog({ id }); return c.group ?? id; }; for (const e of rooms) count[species(e)] = (count[species(e)] ?? 0) + 1;
const twice = Object.keys(count).filter((t) => count[t] > 1); ok(!twice.length, `no species has two rooms: ${twice}`);
const shown = new Set(rooms.flatMap((e) => e.shows ?? [])), none = [...ZOO.mobs, ...(ZOO.figures ?? [])].filter((m) => !m.away && !shown.has(m.id)).map((m) => m.id); ok(!none.length, `every animal of the roster has a room: ${none}`);
const lists = rooms.flatMap((e) => [...new Set(e.shows)]); ok(new Set(lists).size === lists.length, "and none stands in the list of two rooms");
if (!p.temple) process.exit(1);

// who lives where
const roster = json(process.env.QOL_BP + "/../tools/roster.json"), houseOf = (id) => roster.find((r) => "qol:" + r.id === id)?.house ?? "museum";
ok(rooms.every((e) => (e.shows ?? []).every((id) => houseOf(id) === (p.house.includes(e) ? "insects" : p.temple.includes(e) ? "gods" : "museum"))), "tools/roster.json says which house, and that is where the room is");
ok(p.exhibits.length === 31 && p.house.length === 11 && p.temple.length === 9, `rooms: museum ${p.exhibits.length}, insects ${p.house.length}, gods ${p.temple.length}`);
for (const w of ["east", "south", "west", "north"]) { const sides = new Set(p.exhibits.filter((e) => e.wing === w && e.floor === 0).map((e) => e.side)); ok(sides.size === 2, `the ${w} wing has rooms on both sides`); }

// nothing wakes in the house of the gods
const still = (f) => json(`${process.env.QOL_BP}/entities/${f}`)["minecraft:entity"], files = readdirSync(process.env.QOL_BP + "/entities"), cast = p.temple.flatMap((e) => e.members);
ok(cast.length && cast.every((m) => m.id.startsWith("qol:still_")), `only figures stand there: ${cast.length}`);
for (const id of new Set(cast.map((m) => m.id))) {
  const e = still(files.find((f) => f === id.slice(4) + ".json")), all = JSON.stringify(e);
  const wild = ["minecraft:boss", "minecraft:behavior", "minecraft:attack", "minecraft:loot", "minecraft:spawn_entity", "minecraft:timer", "minecraft:navigation", "minecraft:movement", "minecraft:experience_reward", "minecraft:ambient_sound_interval", "minecraft:transformation", "minecraft:explode"].filter((k) => all.includes(`"${k}`));
  ok(!wild.length && e.description.is_spawnable === false, `${id} has no mind, no boss bar, no drops: ${wild}`);
}
const w = new World(); w.id = "qol:zoo"; globalThis.__dim = w; world.getDimension = () => w; 
const raw = w.getBlock.bind(w); w.getBlock = (l) => { const b = raw(l); if (b) b.getComponent ??= () => undefined; return b; }; const born = [], noise = []; const spawn = w.spawnEntity.bind(w); w.spawnEntity = (id, l) => { born.push(id); return spawn(id, l); }; w.playSound = (s) => noise.push(s); w.runCommand = (c) => { noise.push(c); return { successCount: 1 }; };
const who = mkPlayer("a", w, 0, 0); globalThis.__players = [who]; world.getAllPlayers = () => [who]; Object.assign(who, { isValid: true, typeId: "minecraft:player", getGameMode: () => "Survival", sendMessage() {}, getViewDirection: () => ({ x: 0, y: 0, z: 1 }) }); who.playSound = (s) => noise.push(s); who.runCommand = (c) => noise.push(c);
const P = await import("./scripts/zoo_pedestal.js"); let taps = 0;
for (const e of p.temple) {
  ok(!Z.tameAt(who, w, e.button), `${e.title}: nobody is called to life there`);
  for (let n = 0; n < 12; n++) {
    globalThis.__shown = []; globalThis.__answers = [(f) => (n < f.buttons.length ? { selection: n } : { canceled: true })];
    P.openPedestal(who, e); for (let i = 0; i < 12; i++) { await Promise.resolve(); system.__flush(); }
    const f = globalThis.__shown[0]; if (!f) { ok(false, `${e.title}: the pedestal opens nothing`); break; }
    if (n === 0) ok(!f.buttons.some((b) => /Tame One/.test(b)) && f.buttons.some((b) => /See It Move/.test(b)), `${e.title}: See It Move, and no Tame One: ${f.buttons.length} rows`);
    if (n >= f.buttons.length) break; taps++;
  }
}
const alive = born.filter((id) => !id.startsWith("qol:still_")), loud = noise.filter((s) => /boss|music|summon|event|qol:(hydra|nyar|humbaba)/i.test(s));
ok(taps > 20 && !alive.length && !loud.length, `every row of every pedestal pressed (${taps}): no creature, no boss music, no event: ${[...new Set([...alive, ...loud])]}`);
ok((ZOO.figures ?? []).length === 2 && !ZOO.mobs.some((m) => /hydra|nyarlathotep/.test(m.id)), "the bosses are figures, and on no list of animals one can call, race or fight");
{ const named = Object.values(C.HALLS).flat(2), dead = named.filter((n) => !rooms.some((e) => e.title === n)), twice = named.filter((n, i) => named.indexOf(n) !== i); ok(!dead.length && !twice.length, `every name in HALLS is a room of today, once: ${[...dead, ...twice]}`); }
process.exit(bad ? 1 : 0);
