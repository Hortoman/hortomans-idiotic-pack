// Stands in for the game's own script library, so that the bosses' real scripts run in a page. sim.js fills in the world.
const none = { subscribe() {} }, events = new Proxy({}, { get: () => none });
export const world = { afterEvents: events, beforeEvents: events, getAllPlayers: () => [], getDimension: () => undefined, getDynamicProperty: () => undefined, setDynamicProperty() {}, gameRules: {} };
export const system = { currentTick: 0, runTimeout() {}, run: (f) => f(), runInterval() {}, clearRun() {}, runJob(g) { for (const _ of g); }, afterEvents: events };
export class ItemStack { constructor(id, n = 1) { this.typeId = id; this.amount = n; } }
export const BlockPermutation = { resolve: (id, states) => ({ type: { id }, states }) };
export class MolangVariableMap { setFloat() {} }
