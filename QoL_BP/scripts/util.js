const seen = new Set();
const recentWarnings = [];
export function warnOnce(tag, e) {
  if (seen.has(tag)) return;
  seen.add(tag);
  const msg = String(e?.message ?? e).replace(/\s+/g, " ").trim().slice(0, 100);
  recentWarnings.push([String(tag).slice(0, 32), msg]);
  if (recentWarnings.length > 12) recentWarnings.shift();
  try { console.warn(`[Idiotic] ${tag}: ${e}`); } catch {}
}
export function getRecentWarnings() {
  return recentWarnings.map(([t, m]) => [t, m]);
}

export const N6 = [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];
export const N26 = [];
for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) {
  if (x || y || z) N26.push([x, y, z]);
}

export const key = (p) => `${p.x},${p.y},${p.z}`;

// Small decorative / technical blocks that the map views treat as open air: torches, lanterns, candles,
// rails, signs, buttons, plates, levers, redstone parts, fire, ladders, skulls, coral fans, cobwebs...
const PASS = /(^|_)(torch|lantern|candle)$|^lever$|_button$|_pressure_plate$|^tripwire(_hook)?$|^trip_wire$|^redstone_wire$|rail$|sign$|banner$|^ladder$|^(soul_)?fire$|^end_rod$|^flower_pot$|^skull$|_head$|coral_fan|^string$|^web$|(repeater|comparator)$|^glow_lichen$|^sculk_vein$|^hanging_roots$|amethyst_(cluster|bud)|^light_block/;
const passCache = new Map();
export function isPassThrough(id) {
  let v = passCache.get(id);
  if (v === undefined) { v = PASS.test(id.replace("minecraft:", "")); passCache.set(id, v); }
  return v;
}

export function prettyName(id) {
  return id.replace(/^[a-z0-9_.-]+:/, "").split("_").map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(" ");
}

export function mainhandSlot(player) {
  try { return player.getComponent("minecraft:equippable")?.getEquipmentSlot("Mainhand"); } catch { return undefined; }
}

export function isCreative(player) {
  try { return String(player.getGameMode()).toLowerCase() === "creative"; } catch { return false; }
}

export function enchantLevel(item, id) {
  try { return item?.getComponent("minecraft:enchantable")?.getEnchantment(id)?.level ?? 0; } catch { return 0; }
}

// Death position, saved so it survives relogs.
export function setDeath(player, d) {
  try { player.setDynamicProperty("qol:death", JSON.stringify(d)); } catch {}
}
export function getDeath(player) {
  try {
    const raw = player.getDynamicProperty("qol:death");
    return typeof raw === "string" ? JSON.parse(raw) : undefined;
  } catch { return undefined; }
}

// T24: 0 young, 1 teenage, 2 adult (make_growth.py). An animal without stages counts as adult.
export const stageOf = (e) => { try { return e.getProperty("qol:stage") ?? 2; } catch { return 2; } };
export const stageDamage = (e) => [0.25, 0.6, 1][stageOf(e)] ?? 1;   // for the blows that scripts deal
/** WHERE HE LOOKS FROM. getHeadLocation() of a player lies about a tenth of a block under the camera, so every gun hit a little under the crosshair (his test, 2027-01-02: "a small space under the crosshair, it's consistent"). Settings > Controls & HUD > Aim moves it, if his game sees it otherwise */
export const LIFT = [0.1, 0.05, 0, 0.15, 0.2]; let liftOf = () => 0; export const setLift = (f) => { liftOf = f; };
export function eyeOf(player) { const h = player.getHeadLocation(); let k = 0; try { k = liftOf(player) ?? 0; } catch { /* */ } return { x: h.x, y: h.y + (LIFT[k] ?? LIFT[0]), z: h.z }; }
