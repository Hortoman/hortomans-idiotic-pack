// FOR CLAUDE: what stands beside the trails of Mars (his order, 2027-01-01, 18:24): camps of the expeditions whose dead still walk about (astronauts.js), abandoned huts of miners near ways down into the underworld, and at the
// crossroads signs nobody can read. Pure maths, NO game API. Where: mars_posts_data.js, chosen by ../make_trails.py. marsgeo.js puts boxes() into the ground; mars.js writes the signs and fills chests (stocksIn, signsIn).
import { POSTS, SIGNS } from "./mars_posts_data.js";
const W = 8192, wrap = (x) => ((x % W) + W) % W, hash = (a, b, n) => { let h = Math.imul(a * 374761393 ^ b * 668265263 ^ n * 1274126177, 1274126177); h ^= h >>> 13; h = Math.imul(h, 2147483647) ^ (h >>> 16); return (h >>> 0) / 4294967296; };
export const REACH = 9;
const CAMP = 0, HUT = 1, near = new Map(), put = (m, x, z, r, v) => { for (let a = Math.floor((x - r) / 16); a <= Math.floor((x + r) / 16); a++) for (let b = Math.floor((z - r) / 16); b <= Math.floor((z + r) / 16); b++) { const k = (((a % 512) + 512) % 512) * 1000 + b; if (!m.has(k)) m.set(k, []); m.get(k).push(v); } }, signs = new Map();
for (const p of POSTS) put(near, p[1], p[2], REACH + 1, p); for (const s of SIGNS) put(signs, s[0], s[1], 0, s);
const key = (mx0, mz0) => Math.floor(wrap(mx0) / 16) * 1000 + Math.floor(mz0 / 16), off = (a, b) => { const d = wrap(a - b); return d > W / 2 ? d - W : d; };
/** True where a camp or a hut has its yard: no tree, no cave mouth there. */
export const yard = (mx, mz) => (near.get(key(mx, mz)) ?? []).some((p) => Math.hypot(off(mx, p[1]), mz - p[2]) < REACH);
// ---- one place, drawn with its front to +z, then turned
const TURN = [(x, z) => [x, z], (x, z) => [-z, x], (x, z) => [-x, -z], (x, z) => [z, -x]], WAYS = ["south", "west", "north", "east"];
const AIR = "air", log = (along, rot) => `spruce_log ["pillar_axis"="${(rot % 2 === 0) === (along === "x") ? "x" : "z"}"]`, chestAt = (rot, side = 0) => `chest ["minecraft:cardinal_direction"="${WAYS[(rot + side) % 4]}"]`;
function draw(p, ground) {
  const [kind, px, pz, rot, seed] = p, y0 = ground(px + 0.5, pz + 0.5), cells = new Map(), stock = [], q = (x, z, n) => hash(x + 50 + seed, z + 50, n + 11 * seed);
  const set = (x, y, z, id) => { const [a, b] = TURN[rot](x, z); cells.set(`${a},${y0 + y},${b}`, [a, y0 + y, b, id]); return [a, y0 + y, b]; };
  for (let x = -REACH; x <= REACH; x++) for (let z = -REACH; z <= REACH; z++) {          // the yard: level, its edge ragged
    const r = Math.hypot(x, z) + q(x >> 1, z >> 1, 1) * 1.6; if (r > REACH) continue; const [a, b] = TURN[rot](x, z), g = ground(px + a + 0.5, pz + b + 0.5);
    for (let y = 1; y <= Math.max(7, g - y0); y++) set(x, y, z, AIR); for (let y = Math.min(0, g - y0 - 1); y <= 0; y++) set(x, y, z, y < 0 ? "red_sandstone" : q(x, z, 2) < (r < 5 ? 0.45 : 0.15) ? "packed_mud" : q(x, z, 3) < 0.08 ? "gravel" : "red_sand"); }
  if (kind === CAMP) {
    const tent = (cx, cz, face, cloth, fallen) => {          // five wide, five long, open in front; of a fallen one the ridge is down and half the cloth has blown away
      for (let l = -2; l <= 2; l++) for (let s = -2; s <= 2; s++) { const h = 3 - Math.abs(s), [x, z] = face ? [cx + l * face, cz + s] : [cx + s, cz + l], id = l % 2 ? "white_wool" : cloth; if (fallen && (h === 3 || q(x, z, 5) < 0.45)) continue; set(x, h, z, id); if (l === -2 && Math.abs(s) < 2) for (let y = 1; y < h; y++) set(x, y, z, id); }
      for (const l of [-1, 0]) { const [x, z] = face ? [cx + l * face, cz + 1] : [cx + 1, cz + l]; if (!fallen) set(x, 1, z, l ? "white_carpet" : "gray_carpet"); } };
    tent(-5, -2, 1, "orange_wool", false); tent(1, -5, 0, "light_gray_wool", seed % 3 === 0); tent(5, 1, -1, "orange_wool", true);
    set(0, 1, 1, 'campfire ["extinguished"=true]'); for (const [x, z, a] of [[-2, 1, "z"], [-2, 2, "z"], [0, 3, "x"], [1, 3, "x"]]) set(x, 1, z, log(a, rot));
    for (let y = 1; y <= 4; y++) set(-4, y, 5, "iron_bars"); set(-4, 5, 5, "redstone_lamp"); set(-3, 4, 5, "orange_wool"); set(-2, 4, 5, "white_wool"); if (q(1, 1, 7) < 0.6) set(-3, 3, 5, "orange_wool");          // their mast, its lamp long dead, and what is left of the flag
    set(3, 1, -2, "crafting_table"); stock.push([set(4, 1, -2, "barrel"), "camp"]); set(4, 2, -2, "barrel"); for (const z of [4, 5]) set(4, 1, z, "coarse_dirt"); set(4, 1, 6, "cobblestone_wall"); set(4, 2, 6, "lightning_rod");          // somebody was buried here
  } else {
    const wall = (x, y, z) => { if (q(x, z * 9 + y, 9) < 0.14) return; set(x, y, z, q(x + y, z, 8) < 0.25 ? "stripped_spruce_wood" : "spruce_planks"); };
    for (let x = -4; x <= 4; x++) for (let z = -5; z <= 1; z++) { const e = Math.abs(x) === 4, f = z === -5 || z === 1; set(x, 0, z, q(x, z, 4) < 0.12 ? "gravel" : "spruce_planks");
      if (e && f) for (let y = 1; y <= 4; y++) set(x, y, z, "spruce_log"); else if (e || f) for (let y = 1; y <= 3; y++) if (!(z === 1 && (x === 0 || x === -1) && y < 3) && !(y === 2 && (x === 2 && f || e && z === -2))) wall(x, y, z);
      const roof = 4 + (Math.abs(z + 2) < 2 ? 1 : 0); if (q(x, z, 6) > 0.2) set(x, e && f ? 5 : roof, z, `qol:waxed_${q(x >> 1, z, 7) < 0.5 ? "corroded" : "rusted"}_iron_plating`); }          // tin, and holes in it
    set(-3, 1, -4, `furnace ["minecraft:cardinal_direction"="${WAYS[rot]}"]`); set(-2, 1, -4, "crafting_table"); stock.push([set(3, 1, -4, chestAt(rot)), "mine"]); set(3, 1, -3, "barrel"); set(3, 3, -4, "web"); set(-3, 3, 0, "web"); if (q(3, 3, 3) < 0.5) set(1, 1, -4, "web");
    for (let z = 2; z <= 7; z++) if (q(3, z, 5) > 0.25) set(-3, 1, z, `rail ["rail_direction"=${rot % 2}]`);          // the track went on to the mine
    for (const [x, z, h] of [[4, 4, 2], [5, 4, 1], [4, 5, 1], [5, 5, 2], [6, 5, 1], [5, 6, 1]]) for (let y = 1; y <= h; y++) set(x, y, z, q(x, z + y * 7, 4) < 0.28 ? "qol:coltan_ore" : q(x, z + y, 5) < 0.5 ? "cobblestone" : "gravel"); set(-1, 1, 5, "iron_bars"); set(-1, 2, 5, "redstone_lamp");
  }
  return { cells: [...cells.values()], stock: stock.map(([c, l]) => [...c, l]) };
}
const made = new Map(), of = (p, ground) => { const k = p[1] * 8192 + p[2]; if (!made.has(k)) { if (made.size > 40) made.clear(); made.set(k, draw(p, ground)); } return made.get(k); };
/** Boxes of one chunk, in columns i, k = 0..15 and y: put(i, y1, y2, k, id). */
export function boxes(mx0, mz0, ground, put_) {
  for (const p of near.get(key(mx0, mz0)) ?? []) { const ox = off(p[1], mx0), oz = p[2] - mz0, col = new Map(); for (const [a, y, b, id] of of(p, ground).cells) { const i = a + ox, k = b + oz; if (i < 0 || i > 15 || k < 0 || k > 15) continue; const c = `${i},${k}`; if (!col.has(c)) col.set(c, []); col.get(c).push([y, id, i, k]); }
    const late = []; for (const list of col.values()) { list.sort((a, b) => a[0] - b[0]); let s = list[0], e = s[0]; const end = () => (/_carpet|rail|web|campfire|lightning/.test(s[1]) ? late : undefined)?.push([s[2], s[0], e, s[3], s[1]]) ?? put_(s[2], s[0], e, s[3], s[1]); for (const c of list.slice(1)) { if (c[1] === s[1] && c[0] === e + 1) { e = c[0]; continue; } end(); s = c; e = c[0]; } end(); } for (const l of late) put_(...l); }
  for (const s of signs.get(key(mx0, mz0)) ?? []) { const i = off(s[0], mx0), k = s[1] - mz0, y = ground(s[0] + 0.5, s[1] + 0.5) + 1; put_(i, y, y, k, `warped_standing_sign ["ground_sign_direction"=${s[2]}]`); }
}
/** Chests and barrels to fill in a chunk: [{ i, y, k, loot }]. */
export const stocksIn = (mx0, mz0, ground) => (near.get(key(mx0, mz0)) ?? []).flatMap((p) => of(p, ground).stock.map(([a, y, b, loot]) => ({ i: a + off(p[1], mx0), y, k: b + p[2] - mz0, loot }))).filter((q) => q.i >= 0 && q.i < 16 && q.k >= 0 && q.k < 16);
const HEAD = ["zn", "gl", "kr", "vx", "bl", "th", "qu", "gn", "sk", "fn", "dr", "ph", "m", "x", "z", "shl", "pt"], BODY = ["o", "oo", "a", "ee", "u", "i", "ua", "oe", "y", "aa"], TAIL = ["rg", "b", "xx", "k", "lp", "nt", "z", "mbl", "g", "th", "ph", "rk", "", "q"], MORE = ["ib", "onk", "ax", "ulon", "eeb", "oz", "ug"];
/** What a sign says. It means nothing, in three or four lines; the same place always says the same. */
export function gibberish(mx, mz) {
  let n = 300; const r = () => hash(mx, mz, n++), of_ = (l) => l[Math.floor(r() * l.length)], word = () => { const w = of_(HEAD) + of_(BODY) + of_(TAIL) + (r() < 0.35 ? of_(MORE) : ""); return r() < 0.35 ? w.toUpperCase() : w[0].toUpperCase() + w.slice(1); }, out = [];
  const lines = [() => word().slice(0, 14), () => `${of_(["<-", "->", "^", "v", "<->", "?->"])} ${word().slice(0, 9)}`, () => `${word().slice(0, 9)} ${Math.floor(r() * 990) + 7}`, () => `§k${word().slice(0, 10)}§r`, () => `${of_(["#", "%", "*", "=", "~"])}${word().slice(0, 9)}${of_(["!", "!!", "?", "...", "-"])}`, () => `${(r() * 9 - 2).toFixed(1)} ${of_(["gl", "zq", "blips", "ug", "xx"])}`];
  for (let i = 0, c = r() < 0.5 ? 3 : 4; i < c; i++) out.push(i ? of_(lines)() : lines[0]()); return out.join("\n");
}
export const signsIn = (mx0, mz0, ground) => (signs.get(key(mx0, mz0)) ?? []).map((s) => ({ i: off(s[0], mx0), k: s[1] - mz0, y: ground(s[0] + 0.5, s[1] + 0.5) + 1, text: gibberish(s[0], s[1]) }));
