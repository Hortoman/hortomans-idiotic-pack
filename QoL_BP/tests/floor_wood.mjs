// A giant taiga for the tests of the floor (floor.js): one flat wood that behaves as the official server did, and its clock. Import it before the first scene.
import { system, BlockTypes } from "@minecraft/server";
import { World } from "./world_mock.mjs";

// ---- the game as the official server showed it: plants and leaves are skipped from above, land that is not loaded throws, days and ticks move by hand
BlockTypes.get = (id) => ({ id });
export const jobs = []; system.runTimeout = (f, n = 1) => { jobs.push([system.currentTick + n, f]); }; system.run = (f) => system.runTimeout(f, 1);
export const ticks = (n) => { for (let i = 0; i < n; i++) { system.currentTick++; for (let k = 0; k < jobs.length; k++) if (jobs[k][0] <= system.currentTick) { const [, f] = jobs.splice(k--, 1)[0]; f(); } } };
export const loops = () => (globalThis.__intervals ?? []).filter(([, n]) => n === 100).length;
const SKIP = /air$|_leaves$|leaf_litter|fern|grass$|sapling|moss_carpet|floor_sign/;
export const gap = { near: () => false }, no = () => { throw new Error("LocationInUnloadedChunkError"); };
export function wood() {
  const w = new World(), get = w.getBlock.bind(w); w.biome = "minecraft:mega_taiga"; w.sounds = 0; w.gone = gap;
  w.refused = 0; const line = (p) => { if (w.gone.near(p.x, p.z)) { if (p.x > 80) w.refused++; no(); } };
  w.getBlock = (p) => { line(p); return get(p); };
  w.isChunkLoaded = (p) => !w.gone.near(p.x, p.z);
  w.getTopmostBlock = ({ x, z }) => { line({ x, z }); for (let y = 90; y > 40; y--) if (!SKIP.test(w.typeAt(x, y, z).replace("grass_block", "soil"))) return get({ x, y, z }); };
  w.getBiome = (p) => { line(p); return { id: w.biome }; };
  const each = function* ({ from: a, to: b }) { line(a); line(b); for (let y = a.y; y <= b.y; y++) for (let x = a.x; x <= b.x; x++) for (let z = a.z; z <= b.z; z++) yield { x, y, z }; };
  const fits = (p, f) => { const t = w.typeAt(p.x, p.y, p.z); if (f.includeTypes && !f.includeTypes.includes(t)) return false; if (f.excludeTypes?.includes(t)) return false; if (f.includePermutations) { const s = w.perm(p.x, p.y, p.z)?.states?.pillar_axis; return f.includePermutations.some((q) => q.type.id === t && q.states.pillar_axis === s); } return true; };
  w.containsBlock = (v, f) => { for (const p of each(v)) if (fits(p, f)) return true; return false; };
  w.getBlocks = (v, f) => ({ getBlockLocationIterator: () => [...each(v)].filter((p) => fits(p, f))[Symbol.iterator]() });
  w.playSound = () => { w.sounds++; }; w.searches = 0; const search = w.getEntities.bind(w); w.getEntities = (o) => { w.searches++; return search(o); };
  return w;
}
