// Land for the cenote's test and for the page that shows it: hills, soil, trees, wild caves, all made up. Answers like the game's own dimension.
import { noise } from "./scripts/cenote_plan.js";
export const HALF = 116, LOW = -62, HIGH = 96; const W = HALF * 2 + 1, TALL = HIGH - LOW;
export class Land {
  constructor(seed = 1, { made, sea, flat } = {}) {
    this.id = "minecraft:overworld"; this.heightRange = { min: -64, max: 320 }; this.names = ["minecraft:air"]; this.ix = new Map([["minecraft:air", 0]]); this.a = new Uint8Array(W * W * TALL); this.ents = []; this.cmds = 0; this.odd = new Map(); this.seed = seed;
    const n = (q) => this.no("minecraft:" + q), stone = n("stone"), dirt = n("dirt"), grass = n("grass_block"), deep = n("deepslate"), water = n("water"), tuff = n("tuff"), gravel = n("gravel");
    for (let x = -HALF; x <= HALF; x++) for (let z = -HALF; z <= HALF; z++) {
      const g = this.g(x, z, flat); const c1 = noise(x, z, 34, seed + 3), c2 = noise(x + 200, z, 30, seed + 4), y1 = -60 + noise(x, z, 60, seed + 5) * 46, y2 = -62 + noise(x + 99, z, 60, seed + 6) * 62;
      for (let y = LOW; y <= g; y++) { let b = y === g ? grass : y > g - 4 ? dirt : y < 0 ? deep : noise(x + y * 3, z, 9, seed + 8) > 0.86 ? tuff : noise(x + y * 3, z + 70, 8, seed + 9) > 0.88 ? gravel : stone; if (y < g - 6 && (Math.abs(c1 - 0.5) < 0.05 && Math.abs(y - y1) < 3.6 || Math.abs(c2 - 0.5) < 0.05 && Math.abs(y - y2) < 3.2)) b = 0; this.a[this.i(x, y, z)] = b; }
      if (sea) for (let y = g + 1; y <= 63; y++) this.a[this.i(x, y, z)] = water;
    }
    const log = n("oak_log"), leaf = n("oak_leaves"); for (let k = 0; k < 170; k++) { const x = Math.floor((noise(k * 7, 1, 1, seed + 20) - 0.5) * 220), z = Math.floor((noise(k * 7, 9, 1, seed + 21) - 0.5) * 220), g = this.g(x, z, flat); if (sea) break; for (let y = 1; y < 6; y++) this.a[this.i(x, g + y, z)] = log; for (let a = -2; a <= 2; a++) for (let c = -2; c <= 2; c++) for (let y = 4; y < 8; y++) if (a * a + c * c + (y - 5) ** 2 < 6.5 && !this.at(x + a, g + y, z + c)) this.put(x + a, g + y, z + c, "minecraft:oak_leaves"); }
    if (made) for (let x = 0; x < 6; x++) for (let z = 0; z < 6; z++) this.put(made[0] + x, this.g(made[0] + x, made[1] + z) + 1, made[1] + z, "minecraft:oak_planks");
    this.wild = Uint8Array.from(this.a);
  }
  g(x, z, flat) { return flat ? 68 : Math.round(66 + noise(x, z, 50, this.seed + 1) * 13 + noise(x, z, 14, this.seed + 2) * 3); }
  no(name) { let i = this.ix.get(name); if (i === undefined) { i = this.names.length; this.names.push(name); this.ix.set(name, i); } return i; }
  i(x, y, z) { return ((x + HALF) * W + z + HALF) * TALL + y - LOW; }
  in(x, y, z) { return Math.abs(x) <= HALF && Math.abs(z) <= HALF && y >= LOW && y < HIGH; }
  at(x, y, z) { return this.in(x, y, z) ? this.a[this.i(x, y, z)] : 0; }
  name(x, y, z) { return this.in(x, y, z) ? this.names[this.a[this.i(x, y, z)]] : y < LOW ? "minecraft:deepslate" : "minecraft:air"; }
  put(x, y, z, name) { if (this.in(x, y, z)) this.a[this.i(x, y, z)] = this.no(name); }
  getBlock({ x, y, z }) { if (Math.abs(x) > HALF || Math.abs(z) > HALF) return undefined; const d = this, t = this.name(x, y, z); return { typeId: t, isAir: t === "minecraft:air", isLiquid: /water|lava/.test(t), y, location: { x, y, z }, setType(q) { d.put(x, y, z, q); } }; }
  getTopmostBlock({ x, z }) { for (let y = HIGH - 1; y >= LOW; y--) if (this.at(x, y, z)) return this.getBlock({ x, y, z }); }
  runCommand(c) {
    this.cmds++; let m = /^fill (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)$/.exec(c); if (m) { const [a, b, e, f, g, h] = m.slice(1, 7).map(Number); if (b > g) throw Error("fill upside down: " + c); for (let x = a; x <= f; x++) for (let y = b; y <= g; y++) for (let z = e; z <= h; z++) this.put(x, y, z, "minecraft:" + m[7]); this.odd.set(m[7], 1); return { successCount: 1 }; }
    m = /^setblock (\S+) (\S+) (\S+) (\S+)(?: (\[.*\]))?$/.exec(c); if (m) { const [x, y, z] = m.slice(1, 4).map(Number); this.put(x, y, z, "minecraft:" + m[4] + (m[4] === "vine" ? "." + /=(\d+)/.exec(m[5])[1] : m[4] === "pointed_dripstone" ? (/true/.test(m[5]) ? ".down" : ".up") : "")); this.odd.set(m[4] + (m[5] ? " " + m[5] : ""), 1); return { successCount: 1 }; }
    if (!/^tickingarea|^camerashake|^playsound/.test(c)) throw Error("what is this: " + c); return { successCount: 1 };
  }
  getEntities() { return this.ents; } spawnEntity(t, l) { const d = this, e = { id: "e" + Math.random(), typeId: t, location: l, isValid: true, setProperty() {}, getProperty() {}, teleport() {}, addTag() {}, remove() { this.isValid = false; d.ents = d.ents.filter((q) => q !== this); }, getComponent: () => ({ currentValue: 100, resetToMaxValue() {}, setCurrentValue() {} }), getVelocity: () => ({ x: 0, y: 0, z: 0 }), clearVelocity() {}, applyImpulse() {}, setRotation() {}, getRotation: () => ({ x: 0, y: 0 }) }; this.ents.push(e); return e; }
  spawnParticle() {} playSound() {} getPlayers() { return []; }
}
