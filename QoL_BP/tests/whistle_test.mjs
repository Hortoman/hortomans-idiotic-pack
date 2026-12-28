// T26: only named tamed mounts of one's own are remembered; blow calls the last ridden; a far one is loaded first.
import { world, system } from "@minecraft/server";
const W = await import("./scripts/whistle.js");
const ok = (c, t) => console.log((c ? "ok   " : "FAIL ") + t);
const msgs = [], cmds = [], ents = new Map();
const dim = { id: "minecraft:overworld", getBlock: (l) => ({ isAir: l.y >= 64, isLiquid: false, typeId: l.y >= 64 ? "minecraft:air" : "minecraft:stone" }), getEntities: () => [], playSound() {}, runCommand: (c) => cmds.push(c) };
const props = (o = {}) => ({ getDynamicProperty: (k) => o[k], setDynamicProperty: (k, v) => { o[k] = v; } });
const player = (id) => ({ id, ...props(), location: { x: 0, y: 64, z: 0 }, dimension: dim, isSneaking: false, sendMessage: (m) => msgs.push(m), getComponent: () => undefined });
const mount = (id, name, x) => ({ id, typeId: "qol:solifuge", nameTag: name, isValid: true, ...props(), dimension: dim, location: { x, y: 64, z: 0 }, hasTag: () => false,
  getComponent: (k) => (k === "minecraft:is_tamed" ? {} : undefined), teleport(l) { this.location = { ...l }; } });
const me = player("me"), other = player("other"), m = mount("m", "Bicho", 200), bare = mount("b", "", 5);
for (const e of [m, bare]) ents.set(e.id, e);
world.getEntity = (id) => ents.get(id);
ok(W.note(me, m, true) && !W.note(me, bare, true), "only a name-tagged mount is written down");
ok(!W.note(other, m, true), "it belongs to one player");
W.blow(me); ok(Math.hypot(m.location.x, m.location.z) < 8, "blowing brings the last ridden mount");
m.location = { x: 500, y: 64, z: 0 }; W.note(me, m); ents.delete("m"); system.currentTick += 100;
W.blow(me); ents.set("m", m); system.__flush();
ok(cmds.some((c) => c.startsWith("tickingarea add circle 500")) && cmds.at(-1) === "tickingarea remove qolwhistle" && m.location.x < 8, "a far one: its place is loaded, it comes, the area goes");
