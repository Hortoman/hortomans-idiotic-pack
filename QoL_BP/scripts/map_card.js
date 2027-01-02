// A check for a phone, one photo: the sharp letters on a card instead of the land (Pack Diagnostics > Sharp Map Check). From the top: two rows with letters of each
// of the font's pages, a strip of all inks in their seven lights, the small marks, one made land in both engines, and five stickers, each on a white cross.
// A gap in a row is a page the game did not load, a cross that looks out a sticker that lies wrong. The line of text says what a whole picture costs here.
import { Brush, codeOf, HINT } from "./map_ink.js";
import { INKS, PLAIN, PLAIN_STEP, MARKS, PAGES, LETTERS } from "./map_ink_data.js";
import { paintSurface } from "./map_engines.js";
import { lookOf } from "./map_relief.js";
import { signText, PANELS } from "./map_signs.js";
import { ONE } from "./sign_data.js";
import { warnOnce } from "./util.js";

const COLS = 89, ROWS = 55, SIDE = 31, OLD = 37, TICKS = 1200, TIMES = 6, FIRST = 0xE400, UNIT = 2.25;
const cards = new Map();
let card = null;
export function startCard(id, tick) { card = null; cards.set(id, tick + TICKS); }
export const carding = (id, tick) => { const t = cards.get(id); if (t === undefined) return false; if (tick < t) return true; cards.delete(id); return false; };
export function cardForget(id) { cards.delete(id); }

const ink = (hex) => INKS.indexOf(hex);
const KIND = { grass: [ink("79bf5a"), 0, "grass"], path: [ink("b8965a"), 0, "path"], roof: [ink("8f7748"), HINT.p, "wood_oak"], red: [ink("993333"), 0, "roof_red"], leaf: [ink("305e1a"), HINT.l, "leaves_oak"], stone: [ink("707070"), 0, "stone"], snow: [ink("ffffff"), 0, "snow"], rail: [ink("79bf5a"), HINT.x, "grass"], field: [ink("6b4a2e"), HINT.r, "farmland"], water: [ink("4040ff"), 0, "grass"] };
const WALL = ink("993333") | HINT.b << 6;
/** The made land: a hill with snow on it, a river, a path, a railway, a field, trees and two houses. */
function at(x, z) {
  const hill = Math.round(Math.max(0, 15 - Math.hypot(x - 25, (z - 5) * 1.3)) * 1.1), river = Math.abs(x - 4 - Math.sin(z / 5) * 2);
  const one = (kind, y, depth = 0, wall = 0) => { const [i, hint, mat] = KIND[kind]; return { y, code: codeOf(i, hint, depth), wall, mat, look: lookOf(mat), water: depth > 0, depth: depth || 1 }; };
  const roof = (kind, x0, z0, w, d) => (x >= x0 && x < x0 + w && z >= z0 && z < z0 + d ? one(kind, 69 + Math.min(x - x0, x0 + w - 1 - x, 2), 0, WALL) : null);
  const house = roof("red", 9, 4, 7, 6) ?? roof("roof", 20, 18, 8, 6);
  if (house) return house;
  if (hill) return one(hill > 11 ? "snow" : hill > 5 ? "stone" : "grass", 64 + hill);
  if (river < 2.5) return one("water", 63, 1 + Math.round((2.5 - river) * 2));
  return x >= 9 && x < 16 && z > 20 && z < 28 ? one("field", 64) : z === 13 ? one("path", 64) : x === 18 ? one("rail", 64) : (x - 11) ** 2 + (z - 17) ** 2 < 4 || (x - 26) ** 2 + (z - 28) ** 2 < 4 ? one("leaf", 69) : one("grass", 64);
}
const land = (side) => Array.from({ length: side * side }, (_, i) => at(i % side, i / side | 0));
function timed(paint) { const t = Date.now(); let r; for (let i = 0; i < TIMES; i++) r = paint(); return [r, (Date.now() - t) / TIMES]; }

function make() {
  const grid = Array.from({ length: ROWS }, () => new Uint16Array(COLS).fill(MARKS.unknown.charCodeAt(0))), put = (r, c, n) => { grid[r][c] = n; };
  for (let p = 0; p < PAGES; p++) for (let k = 0; k < 6; k++) put(1 + (k > 2), 5 + p * 4 + k % 3, FIRST + Math.min(LETTERS - 1, p * 256 + [0, 51, 102, 153, 204, 255][k]));
  for (let i = 0; i < INKS.length; i++) for (let s = 0; s < 7; s++) put(4 + s, 12 + i, PLAIN + i * PLAIN_STEP + 6 - s);
  Object.entries(MARKS).filter(([k]) => !/_|unknown|arm/.test(k)).forEach(([, ch], i) => put(13, 12 + i * 3, ch.charCodeAt(0)));
  for (const [q, big] of ["boss2", "mega2"].entries()) ["tl", "tr", "bl", "br"].forEach((e, i) => put(12 + (i >> 1), 66 + q * 4 + (i & 1), MARKS[`${big}_${e}`].charCodeAt(0)));
  const near = land(SIDE), before = land(OLD), costs = [];
  for (const [q, engine] of ["rei2d", "relief"].entries()) {
    const spec = { zoom: 1, tilted: engine === "relief", feet: 64 }, [r, now] = timed(() => new Brush(SIDE, SIDE).paint(near, spec)), [, was] = timed(() => paintSurface(engine, before, { zoom: 1, cols: OLD }));
    r.grid.forEach((row, i) => grid[15 + i].set(row, 11 + q * 36));
    costs.push(`${q ? "2.5D HD" : "HD 2D"} §f${now.toFixed(1)} §7ms (${q ? "2.5D" : "Rei 2D"} ${was.toFixed(1)})`);
  }
  const signs = ["pin", "dog", "warden", "heart", "flag"].map((pic, i) => { const c = 14 + i * 15, r = 50; put(r, c, MARKS.cross.charCodeAt(0)); return { pic: ONE[pic], x: (c - (COLS >> 1)) * UNIT, y: (r - (ROWS >> 1)) * UNIT }; });
  return { gridText: grid.map((row) => String.fromCharCode(...row)).join("\n"), signs: signText([null, null, ...signs], PANELS.h, "TR", true), sharp: true, hostiles: 0, modeLabel: "§eSharp Map Check", note: `§7A whole small map: ${costs.join(" · ")}` };
}
export function renderCard() {
  if (!card) try { card = make(); } catch (e) { warnOnce("map-card", e); card = { gridText: "", sharp: true, hostiles: 0, modeLabel: "§cSharp Map Check failed", signs: "" }; }
  return card;
}
