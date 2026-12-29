// A fake overworld for the nest / ant tests: stone below y 60, dirt to 62, grass at 63, air above; setType / setPermutation recorded.
export class World {
  constructor(minY = -64) { this.m = new Map(); this.id = "minecraft:overworld"; this.heightRange = { min: minY, max: 320 }; this.items = []; this.ents = (globalThis.__ents ||= []); this.nid = 0; this.writes = 0; }
  base(x, y, z) { if (y <= -60) return y === -64 || (x * 7 + z * 13 + y) % 3 ? "minecraft:bedrock" : "minecraft:deepslate"; if (y < 0) return "minecraft:deepslate"; if (y < 60) return "minecraft:stone"; if (y < 63) return "minecraft:dirt"; if (y === 63) return "minecraft:grass_block"; return "minecraft:air"; }
  typeAt(x, y, z) { const k = `${x},${y},${z}`; return this.m.has(k) ? this.m.get(k) : this.base(x, y, z); }
  perm(x, y, z) { return this.m.get(`${x},${y},${z}#p`); }
  getBlock({ x, y, z }) { x = Math.floor(x); y = Math.floor(y); z = Math.floor(z); if (y < this.heightRange.min - 1 || y > 330) return undefined; const w = this, t = this.typeAt(x, y, z);
    return { typeId: t, isAir: /air$/.test(t), isLiquid: /water|lava/.test(t), isSolid: !/air$|water|lava|larval_cell|ant_egg|label/.test(t), location: { x, y, z }, dimension: w,
      get permutation() { return w.m.get(`${x},${y},${z}#p`) ?? { type: { id: t }, getState: () => undefined }; },
      setType(tt) { w.writes++; w.m.set(`${x},${y},${z}`, tt.includes(":") ? tt : "minecraft:" + tt); w.m.delete(`${x},${y},${z}#p`); },
      setPermutation(p) { w.writes++; w.m.set(`${x},${y},${z}`, p.type.id); w.m.set(`${x},${y},${z}#p`, p); } }; }
  getTopmostBlock({ x, z }) { for (let y = 200; y > this.heightRange.min; y--) { const t = this.typeAt(Math.floor(x), y, Math.floor(z)); if (!/air$/.test(t)) return this.getBlock({ x, y, z }); } }
  fill(x0, y0, z0, x1, y1, z1, t) { for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) this.m.set(`${x},${y},${z}`, t); }
  spawnEntity(id, loc) { const w = this; const e = { id: "e" + (++this.nid), typeId: id, location: { ...loc }, tags: new Set(), isValid: true, dimension: w, nameTag: "", riders: [], events: [],
    addTag(t) { this.tags.add(t); }, getTags() { return [...this.tags]; }, hasTag(t) { return this.tags.has(t); }, removeTag(t) { this.tags.delete(t); }, remove() { this.isValid = false; const i = w.ents.indexOf(this); if (i >= 0) w.ents.splice(i, 1); },
    triggerEvent(n) { this.events.push(n); }, teleport(l) { this.location = { x: l.x, y: l.y, z: l.z }; for (const r of this.riders) r.location = { ...this.location }; },
    getComponent(n) { const self = this; if (n === "minecraft:rideable" && /worker|soldier|probe/.test(id)) return { addRider(r) { self.riders.push(r); r.riding = self; return true; }, ejectRider(r) { self.riders = self.riders.filter((x) => x !== r); r.riding = null; } }; if (n === "minecraft:riding") return this.riding ? {} : undefined; return undefined; } };
    this.ents.push(e); return e; }
  getEntities({ type, families, location, maxDistance, tags }) { return this.ents.filter((e) => e.isValid && e.dimension === this && (!tags || tags.every((t) => e.tags.has(t))) && (!type || e.typeId === type) && (!families || (families.includes("qol_ant") && /worker_ant|soldier_ant|ant_queen/.test(e.typeId))) && (!location || Math.hypot(e.location.x - location.x, e.location.z - location.z) <= maxDistance)); }
  spawnItem(i, l) { this.items.push({ id: i.typeId, n: i.amount, l }); }
}
export const mkPlayer = (id, w, x, z) => { const p = { id, typeId: "minecraft:player", dimension: w, location: { x, y: 64, z }, tags: new Set(), props: {}, msgs: [], addTag(t) { this.tags.add(t); }, getTags() { return [...this.tags]; }, hasTag(t) { return this.tags.has(t); }, removeTag(t) { this.tags.delete(t); },
  setDynamicProperty(k, v) { this.props[k] = v; }, getDynamicProperty(k) { return this.props[k]; }, sendMessage(m) { this.msgs.push(m); }, onScreenDisplay: { setActionBar(m) { p.bar = m; } }, getGameMode: () => "survival",
  getComponent: (n) => n === "minecraft:equippable" ? { getEquipmentSlot: () => p.hand } : { container: { addItem() {} } } }; p.hand = { item: null, getItem() { return this.item; }, setItem(i) { this.item = i; } }; return p; };
