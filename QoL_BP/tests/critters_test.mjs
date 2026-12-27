// 2.32.0 (mock only): shrew, Jaekelopterus, Mixopterus files agree; the Jaekelopterus is a mount; crouch + tap with a chest opens the Hatzegopteryx pouch.
import { readFileSync, existsSync } from "node:fs";
import { world, system } from "@minecraft/server";
const M = await import("./scripts/mounts.js");
const BP = process.env.QOL_BP, RP = process.env.QOL_RP, rd = (p) => JSON.parse(readFileSync(p, "utf8"));
const ok = (c, m) => console.log((c ? "ok   " : "FAIL ") + m);
for (const [id, n] of [["shrew", 1], ["jaekelopterus", 3], ["mixopterus", 3]]) {
  const e = rd(`${BP}/entities/${id}.json`)["minecraft:entity"], c = rd(`${RP}/entity/${id}.entity.json`)["minecraft:client_entity"].description;
  ok(Object.values(c.textures).length === n && Object.values(c.textures).every((t) => existsSync(`${RP}/${t}.png`)) && existsSync(`${BP}/spawn_rules/${id}.json`), `${id}: ${n} colour(s), files there`);
  ok(Object.keys(e.component_groups ?? {}).filter((g) => /qol:v\d/.test(g)).length === (n > 1 ? n : 0), `${id}: variants`);
}
const j = rd(`${BP}/entities/jaekelopterus.json`)["minecraft:entity"];
ok(!!j.component_groups["qol:tamed"]["minecraft:rideable"] && !!j.component_groups["qol:tamed"]["minecraft:dash_action"] && !!M.MOUNTS["qol:jaekelopterus"], "Jaekelopterus is a mount with dash and controls");
const h = rd(`${BP}/entities/hatzegopteryx.json`)["minecraft:entity"].component_groups["qol:tamed"]["minecraft:inventory"];
ok(h.inventory_size === 54, "double chest in the throat");
M.initMounts();
const hatz = { id: "h", typeId: "qol:hatzegopteryx", getComponent: (k) => (k === "minecraft:is_tamed" ? {} : undefined), getProperty: () => false, setProperty() {}, triggerEvent() {} };
const tap = (item) => { const e = { target: hatz, player: { isSneaking: true, sendMessage() {} }, itemStack: item, cancel: false }; system.currentTick += 20; globalThis.__fire("before", "playerInteractWithEntity", e); system.__flush(); return e.cancel; };
ok(tap({ typeId: "minecraft:chest" }) === false, "with a chest in hand the game opens the pouch");
ok(tap(undefined) === true, "empty hand: wait / follow as on every mount");
const a = rd(`${BP}/entities/anomalocaris.json`)["minecraft:entity"].component_groups["qol:tamed"];
ok(!!a["minecraft:free_camera_controlled"] && !a["minecraft:dash_action"] && !!M.MOUNTS["qol:anomalocaris"], "anomalocaris: look to steer, boost on the reins");
const an = { id: "an", typeId: "qol:anomalocaris", isInWater: true, fx: [], applyImpulse() {}, addEffect(n) { this.fx.push(n); }, setProperty() {} };
const rider = { getViewDirection: () => ({ x: 1, y: 0, z: 0 }), onScreenDisplay: { setActionBar() {} } };
system.currentTick += 100; ok(M.boost(an, rider) && an.fx.includes("speed"), "boost in water");
an.isInWater = false; system.currentTick += 100; ok(M.boost(an, rider) === false, "none in the air");
