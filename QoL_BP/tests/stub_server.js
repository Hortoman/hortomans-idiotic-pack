const subs = {};
export const __subs = subs;   // handlers by 'after.entitySpawn' / 'before.playerBreakBlock' ... (2.1.5)
const ev = (grp) => new Proxy({}, { get: (t, name) => ({ subscribe(f) { (subs[grp + "." + name] ||= []).push(f); } }) });
const props = {};
const early = (what) => { if (globalThis.__early) { (globalThis.__earlyHits ||= []).push(what); throw new Error("early execution: " + what); } };
const realWorld = { afterEvents: ev("after"), beforeEvents: ev("before"), getAllPlayers: () => globalThis.__players || [], getDimension: () => globalThis.__dim,
  getDynamicProperty: (k) => props[k], setDynamicProperty: (k, v) => { props[k] = v; }, getEntity: (id) => (globalThis.__ents || []).find((e) => e.id === id), getTimeOfDay: () => globalThis.__tod ?? 1000, getDay: () => globalThis.__day ?? 0, getAbsoluteTime: () => globalThis.__abs ?? 0,
  gameRules: (globalThis.__rules ||= { mobGriefing: true }) };
export const world = new Proxy(realWorld, { get(t, k) { if (k !== "afterEvents" && k !== "beforeEvents") early("world." + String(k)); return t[k]; } });
export const BlockTypes = { get: (id) => ((globalThis.__blockItems || []).includes(id) ? { id } : undefined) };
const timeouts = [];
export const system = { currentTick: 0, runTimeout: (f) => { timeouts.push(f); }, run: (f) => { timeouts.push(f); }, runInterval: (f, n) => { const a = (globalThis.__intervals ||= []); a.push([f, n]); return a.length; }, clearRun: (id) => { const a = (globalThis.__intervals ||= []); if (a[id - 1]) a[id - 1] = [() => {}, 0]; },
  runJob: (g) => { for (const _ of g); }, afterEvents: new Proxy({}, { get: () => ({ subscribe() {} }) }), __flush() { while (timeouts.length) timeouts.shift()(); } };
export class ItemStack { constructor(id, n) { early("ItemStack"); this.typeId = id; this.amount = n; } }
export const BlockPermutation = { resolve: (id, st) => (early("BlockPermutation"), { type: { id }, states: { ...st }, getState(k) { return this.states[k]; } }) };
globalThis.__fire = (grp, name, e) => { for (const f of subs[grp + "." + name] || []) f(e); };
export const ItemLockMode = { inventory: "inventory", none: "none", slot: "slot" };
export class EnchantmentType { constructor(id) { this.id = id; } }
export class BlockVolume { constructor(from, to) { this.from = from; this.to = to; } }
export class MolangVariableMap { constructor() { this.v = {}; } setFloat(k, n) { if (!Number.isFinite(n)) throw new Error("not a number: " + k); this.v[k] = n; } }
