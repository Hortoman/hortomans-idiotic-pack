// What a block looks like on the sharp map: the colour the game's own map gives it, drawn with the nearest of 64 inks, and a hint of what it is made of.
// The game answers for blocks of other packs as well, so none has to be named here. Each kind is asked once; grass, leaves and the like, whose colour follows the climate, once for every 4 x 4 blocks.
import { INKS } from "./map_ink_data.js";
import { HINT, codeOf } from "./map_ink.js";

// How far apart two colours look: lightness once, hue twice (OKLab).
function lab(r, g, b) {
  const f = (v) => (v > 0.04 ? ((v + 0.055) / 1.055) ** 2.4 : v / 12.92); r = f(r); g = f(g); b = f(b);
  const l = Math.cbrt(0.4122 * r + 0.5363 * g + 0.0515 * b), m = Math.cbrt(0.2119 * r + 0.6807 * g + 0.1074 * b), s = Math.cbrt(0.0883 * r + 0.2817 * g + 0.63 * b);
  return [0.2105 * l + 0.7936 * m - 0.0041 * s, 2 * (1.978 * l - 2.4286 * m + 0.4506 * s), 2 * (0.0259 * l + 0.7828 * m - 0.8087 * s)];
}
const rgb = (hex) => [0, 2, 4].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255), LABS = INKS.map((h) => lab(...rgb(h)));
const near = new Map();
/** The ink for a colour of 0 to 1 a channel. */
export function inkOf(r, g, b) {
  const key = Math.round(r * 255) << 16 | Math.round(g * 255) << 8 | Math.round(b * 255);
  let ink = near.get(key);
  if (ink === undefined) {
    const at = lab(r, g, b); let best = Infinity;
    LABS.forEach((q, i) => { const d = (q[0] - at[0]) ** 2 + (q[1] - at[1]) ** 2 + (q[2] - at[2]) ** 2; if (d < best) { best = d; ink = i; } });
    if (near.size > 4000) near.clear();
    near.set(key, ink);
  }
  return ink;
}
const ink = (hex) => inkOf(...rgb(hex));

// What the game's map does not tell apart and a traveller must: a path from dirt, a field from both, lava from red wool.
const OWN = { grass_path: ink("b8965a"), dirt_path: ink("b8965a"), farmland: ink("6b4a2e"), lava: ink("ff6a10"), flowing_lava: ink("ff6a10") };
// For a block the game has no colour for, and for notes of the map's memory from before: by what the older map calls the material.
const BY_MATERIAL = Object.fromEntries(Object.entries({
  grass: "79bf5a", podzol: "876b62", mycelium: "7f3fb2", moss: "667f33", leaves_oak: "305e1a", leaves_birch: "455a2e", leaves_spruce: "345334", leaves_acacia: "677535", leaves_jungle: "007c00", leaves_cherry: "f27fa5",
  dirt: "976d4d", farmland: "6b4a2e", path: "b8965a", mud: "4a4a50", clay: "a4a8b8", sand: "f7e9a3", red_sand: "d87f33", gravel: "828282", stone: "707070", cobble: "707070", deepslate: "4c4c4c", granite: "976d4d", diorite: "fffcf5",
  terracotta: "9f5224", red_terracotta: "993333", orange_terracotta: "9f5224", white_terracotta: "d1b1a1", brown_terracotta: "664c33", wood_oak: "8f7748", wood_dark: "664c33", wood_birch: "f7e9a3", wood_crimson: "943f61", wood_warped: "3a8e8c",
  snow: "ffffff", ice: "a0a0ff", lava: "ff6a10", netherrack: "700200", end_stone: "f7e9a3", obsidian: "191919", roof_red: "993333", roof_blue: "334cb2", metal: "a7a7a7",
}).map(([k, h]) => [k, ink(h)]));
export const materialCode = (mat) => codeOf(BY_MATERIAL[mat] ?? BY_MATERIAL.stone, mat.startsWith("leaves") ? HINT.l : mat.startsWith("wood") ? HINT.p : mat === "farmland" ? HINT.r : 0);

const HINTS = [[/leaves/, HINT.l], [/farmland|wheat|carrots|beetroot|potatoes/, HINT.r], [/rail$/, HINT.x], [/planks|_log$|_stem$|bookshelf|barrel|chest/, HINT.p], [/brick|tile|cobble|prismarine/, HINT.b]];
const hintOf = (short) => HINTS.find((h) => h[0].test(short))?.[1] ?? 0;
/** What lies on the ground and is seen from above though one walks through it: 1 rails, 2 a crop or a carpet. */
export const traceOf = (short) => (/rail$/.test(short) ? 1 : /wheat|carrots|beetroot|potatoes|carpet$/.test(short) ? 2 : 0);

/** Learns a kind of block from one of its kind: k.code, and k.tint when its colour follows the climate. */
export function learn(k, short, block) {
  const hint = hintOf(short); let code;
  try {
    const c = block?.getComponent?.("minecraft:map_color"), v = c?.color;
    if (v) {
      if (/Grass|Foliage/.test(c.tintMethod) && OWN[short] === undefined) k.tint = c.tintMethod;
      if (k.tint || v.alpha > 0) code = codeOf(inkOf(v.red, v.green, v.blue), hint);
    }
  } catch {}
  if (OWN[short] !== undefined) code = codeOf(OWN[short], hint);
  k.hint = hint;
  k.code = code ?? (materialCode(k.mat) & 63 | (hint || materialCode(k.mat) >> 6) << 6);
}
/** The ink of this very block, where the climate decides. */
export function tintedInk(block) {
  try { const c = block.getComponent("minecraft:map_color")?.tintedColor; return c ? inkOf(c.red, c.green, c.blue) : undefined; } catch { return undefined; }
}
