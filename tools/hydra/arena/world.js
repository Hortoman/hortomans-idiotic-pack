// The few things of the game that the fight's own script touches, small enough for a web page: players, entities that obey a push, blocks, ticks. Stands in for "@minecraft/server".
export const sys = { tick: 0, wait: [], fx: [], said: "", shake: [0, 0] };
export const system = { get currentTick() { return sys.tick; }, runTimeout(fn, n = 1) { sys.wait.push([sys.tick + n, fn]); }, run(fn) { sys.wait.push([sys.tick + 1, fn]); }, runInterval() {} };
export const world = { getAllPlayers: () => sys.players, getDimension: () => sys.dim, afterEvents: {}, getDynamicProperty() {}, setDynamicProperty() {} };
export class ItemStack { constructor(id, n) { this.typeId = id; this.amount = n; } }
let ids = 0;
export class Dim {
  constructor() { this.id = "minecraft:overworld"; this.ents = []; this.blocks = new Map(); this.stamp = 0; }
  getBlock({ x, y, z }) { const k = `${x},${y},${z}`, d = this, t = d.blocks.get(k) ?? (y < 0 ? "minecraft:stone" : "minecraft:air"); return { typeId: t, isAir: t === "minecraft:air", isLiquid: false, location: { x, y, z }, setType(q) { d.stamp++; q === "minecraft:air" ? d.blocks.delete(k) : d.blocks.set(k, q); } }; }
  runCommand(c) { const m = /^camerashake add \S+ ([\d.]+) ([\d.]+)/.exec(c); if (m) sys.shake = [Math.max(sys.shake[0], +m[1]), +m[2]]; return { successCount: 1 }; }
  playSound(id, at, o) { sys.fx.push(["sound", id, at, o]); } spawnParticle(id, at) { sys.fx.push(["dust", id, at]); }
  getEntities(q) { return this.ents.filter((e) => e.typeId.startsWith("qol:hydra")); }
  spawnEntity(id, loc) {
    const d = this, e = { id: `e${++ids}`, typeId: id, isValid: true, dimension: d, location: { ...loc }, v: { x: 0, y: 0, z: 0 }, props: {}, rot: 0, hp: sys.health?.(id) ?? 20,
      setProperty(k, v) { this.props[k] = v; }, getProperty(k) { return this.props[k]; }, addTag() {}, remove() { this.isValid = false; d.ents = d.ents.filter((q) => q !== this); }, teleport(l, o) { this.location = { x: l.x, y: l.y, z: l.z }; if (o?.rotation) this.rot = o.rotation.y; }, setRotation(r) { this.rot = r.y; }, getRotation() { return { x: 0, y: this.rot }; }, getVelocity() { return this.v; }, clearVelocity() { this.v = { x: 0, y: 0, z: 0 }; }, applyImpulse(v) { this.v = { ...v }; }, applyDamage() { return false; },
      getComponent(n) { const q = this; return /health/.test(n) ? { get currentValue() { return q.hp; }, setCurrentValue(v) { q.hp = v; }, resetToMaxValue() {} } : undefined; } };
    this.ents.push(e); return e;
  }
}
export function player(x, z) {
  return { id: "you", typeId: "minecraft:player", isValid: true, dimension: sys.dim, location: { x, y: 0, z }, vy: 0, v: { x: 0, z: 0 }, hp: 20, hurt: 0, look: [0, 0, 1], onScreenDisplay: { setActionBar(t) { sys.said = t; sys.saidAt = sys.tick; }, setTitle() {} }, camera: { fade() {} },
    getGameMode: () => "Survival", getHeadLocation() { const l = this.location; return { x: l.x, y: l.y + 1.62, z: l.z }; }, getViewDirection() { return { x: this.look[0], y: this.look[1], z: this.look[2] }; }, getVelocity() { return { x: 0, y: 0, z: 0 }; }, extinguishFire() {}, sendMessage() {}, clearVelocity() { this.v = { x: 0, z: 0 }; this.vy = 0; },
    getComponent(n) { const p = this; return /health/.test(n) ? { get currentValue() { return p.hp; } } : /inventory/.test(n) ? { container: { size: 0, getItem() {}, setItem() {} } } : { getEquipment: () => ({ typeId: "minecraft:diamond_sword", getComponent: () => undefined }) }; },
    applyDamage(n) { if (this.ouch > sys.tick) return false; this.ouch = sys.tick + 10; const m = n * 0.32; this.taken = (this.taken ?? 0) + m; if (!sys.immortal) this.hp = Math.max(0, this.hp - m); this.hurt = sys.tick; sys.fx.push(["ouch"]); return true; },
    applyKnockback(h, y = 0) { this.v = { x: h.x * 0.6, z: h.z * 0.6 }; if (y > 0.05) { this.vy = y * 0.6; this.air = true; } }, teleport(l) { this.location = { x: l.x, y: l.y, z: l.z }; this.vy = 0; }, addEffect(e, t, o) { if (e === "slowness") { this.slow = sys.tick + t; this.mire = 1 - 0.15 * ((o?.amplifier ?? 0) + 1); } if (e === "slow_falling") this.float = sys.tick + t; return true; } };
}
const cell = (d, x, y, z) => d.blocks.has(`${Math.floor(x)},${Math.floor(y)},${Math.floor(z)}`);
/** what lies under his feet: floor, stones, the plates on the back of what lies there */
function ground(d, p) {
  const l = p.location; let g = 0; for (let y = Math.floor(l.y + 0.6); y >= 0; y--) if (cell(d, l.x, y, l.z)) { g = y + 1; break; }
  for (const e of d.ents) if (e.typeId === "qol:hydra_plate" && Math.abs(e.location.x - l.x) < 0.87 && Math.abs(e.location.z - l.z) < 0.87) { const t = e.location.y + 0.5; if (t <= l.y + 0.75 && t > g) g = t; } return g;
}
export function physics(p, move, jump) {
  const d = sys.dim; for (const e of d.ents) { if (e.typeId === "qol:hydra_plate") continue; e.location = { x: e.location.x + e.v.x, y: e.location.y, z: e.location.z + e.v.z }; e.v = { x: e.v.x * 0.5, y: 0, z: e.v.z * 0.5 }; }
  const l = p.location, k = p.slow > sys.tick ? p.mire : 1, go = (dx, dz) => { if (!cell(d, l.x + dx + Math.sign(dx) * 0.3, l.y + 0.1, l.z)) l.x += dx; if (!cell(d, l.x, l.y + 0.1, l.z + dz + Math.sign(dz) * 0.3)) l.z += dz; };
  go(move[0] * k + p.v.x, move[1] * k + p.v.z); p.v.x *= p.air ? 0.91 : 0.6; p.v.z *= p.air ? 0.91 : 0.6;
  const g = ground(d, p); if (jump && !p.air) { p.vy = 0.42; p.air = true; }
  if (p.air || l.y > g + 0.01) { p.air = true; l.y += p.vy; p.vy = (p.vy - 0.08) * 0.98; if (p.float > sys.tick) p.vy = Math.max(p.vy, -0.12); const h = ground(d, p); if (l.y <= h) { l.y = h; p.vy = 0; p.air = false; } } else l.y = g;
  const under = d.ents.some((e) => e.typeId === "qol:hydra_plate");
  if (!under) for (const e of d.ents) { if (!/hydra_[1-4rl]$/.test(e.typeId) || l.y > 3) continue; const dx = l.x - e.location.x, dz = l.z - e.location.z, n = Math.hypot(dx, dz) || 0.01, w = 1.6; if (n < w) { l.x += dx / n * (w - n); l.z += dz / n * (w - n); } }
  const r = Math.hypot(l.x, l.z); if (r > 34) { l.x *= 34 / r; l.z *= 34 / r; }
}
export function step() { sys.tick++; for (let i = sys.wait.length - 1; i >= 0; i--) if (sys.wait[i][0] <= sys.tick) sys.wait.splice(i, 1)[0][1](); }
