// The heirs of animals whose old body left the pack. A saved world still holds them under the old id, and the game drops an animal it has no file for,
// so each old id keeps a bare file (entities/<old id>.json: no mind, and the look of its heir) and becomes its heir the moment it is there: same place, name, tags and share of its health.
// To retire another one: cut its file down like those three, give it a line here and a case in tests/heirs_test.mjs.
import { world, system } from "@minecraft/server";
import { warnOnce } from "./util.js";

const coat = (e) => { try { return e.getProperty("qol:look_coat") ?? 0; } catch { return 0; } };
/** old id -> [new id, the event the heir is born by] */
export const HEIRS = {
  "qol:therizinosaurus": ["qol:look_therizinosaurus_canon"],
  "qol:baryonyx": ["qol:look_baryonyx_concept"],
  "qol:look_solifuge_redrawn": ["qol:solifuge", (e) => `qol:from_look_${coat(e)}`],      // it came from an egg and hurt nobody: its heir keeps its coat, stays and hunts nobody
};
const health = (e) => { try { return e.getComponent("minecraft:health"); } catch { return undefined; } };
/** True once the old one is gone. If the heir cannot be born the old one stays, and the next load asks again. */
export function succeed(e) {
  const heir = HEIRS[e?.typeId]; if (!heir || !e.isValid) return false;
  const tags = e.getTags();
  if (tags.some((t) => t.startsWith("qolzoo_"))) { e.remove(); return true; }              // the zoo's own: it puts its new ones itself
  const [id, event] = heir, h = health(e), share = h ? Math.min(1, h.currentValue / (h.effectiveMax || 1)) : 1;
  if (share <= 0) return false;
  const n = e.dimension.spawnEntity(id, e.location, event ? { spawnEvent: event(e) } : undefined);
  for (const t of [...tags, "qol_manual"]) n.addTag(t);                                    // qol_manual: the spawn rates (spawns.js) have no say in an animal that was there already
  n.setRotation(e.getRotation()); if (e.nameTag) n.nameTag = e.nameTag;
  e.remove();
  if (share < 1) system.run(() => { try { const m = health(n); m.setCurrentValue(Math.max(1, m.effectiveMax * share)); } catch (err) { warnOnce("heir-health", err); } });
  return true;
}
const soon = ({ entity }) => { if (HEIRS[entity?.typeId]) system.run(() => { try { succeed(entity); } catch (e) { warnOnce("heir", e); } }); };
export function initHeirs() {
  world.afterEvents.entityLoad.subscribe(soon);
  world.afterEvents.entitySpawn.subscribe(soon);
  system.runTimeout(() => { for (const d of ["overworld", "nether", "the_end"]) for (const type of Object.keys(HEIRS)) try { for (const entity of world.getDimension(d).getEntities({ type })) soon({ entity }); } catch (e) { warnOnce("heir-sweep", e); } }, 100);      // those that were loaded before the scripts
}
