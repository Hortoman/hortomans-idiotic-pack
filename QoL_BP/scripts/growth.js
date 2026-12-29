// Animals that were already in the world before growth and breeding (2.37.0) have no grown-up parts, so they cannot breed.
// Every grown animal that has sizes gets them once.
import { world } from "@minecraft/server";
import { ZOO } from "./zoo_data.js";
import { warnOnce } from "./util.js";

const SIZED = new Set(ZOO.mobs.filter((m) => m.stages.length).map((m) => m.id));
const DONE = "qol:grown_fix";

export function grownFix(e) {
  if (!SIZED.has(e.typeId) || e.getDynamicProperty(DONE) || e.getProperty("qol:stage") !== 2) return false;
  e.triggerEvent("qol:adult"); e.setDynamicProperty(DONE, true);
  return true;
}
export function growthTick(tick) {
  if (tick % 100 !== 0) return;
  for (const d of new Set(world.getAllPlayers().map((p) => p.dimension))) {
    for (const e of d.getEntities({ families: ["mob"] })) { try { grownFix(e); } catch (err) { warnOnce("grown-fix", err); } }
  }
}
