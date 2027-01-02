// Reads the signs over the map as the game would: it takes the real hud_screen.json, a title and a subtitle, works out every binding of the sign
// layer and says which picture lies where. The rules are those written down for the engine in .synaptic/knowledge/building/screen.md; what they
// forbid throws here. It is a model of the engine, not the engine.
import { SCREEN, load, bound } from "./ui_reader.mjs";
const UI = load();
export const hud = UI;
const PART = { top: 0, left: 0, middle: 0.5, center: 0.5, bottom: 1, right: 1 };
const at = (anchor, size, offset) => { const [v, h] = anchor === "center" ? ["middle", "middle"] : anchor === "left_middle" ? ["middle", "left"] : anchor === "right_middle" ? ["middle", "right"] : anchor.split("_"); return [PART[h] * (SCREEN[0] - size[0]) + offset[0], PART[v] * (SCREEN[1] - size[1]) + offset[1]]; };
export const placeOf = (name) => { const c = UI[name]; return { x: at(c.anchor_from, c.size, c.offset)[0], y: at(c.anchor_from, c.size, c.offset)[1], w: c.size[0], h: c.size[1] }; };
/** The pictures on the screen: number, place in units from the middle of the map, and the layer. */
export function signsOn(title, subtitle) {
  const out = [], map = Object.keys(UI).find((n) => /^qol_map_(t|b|huge)/.test(n) && !/btn/.test(n) && bound(UI[n], title, subtitle)["#visible"]);
  for (const name of Object.keys(UI).filter((n) => n.startsWith("qol_signs_"))) {
    if (!bound(UI[name], title, subtitle)["#visible"]) continue;
    if (!map) throw new Error("signs without a map");
    const g = placeOf(name), m = placeOf(map);
    for (const e of UI[name].controls) {
      const pin = UI[Object.keys(e)[0].split("@hud.")[1]], b = bound(pin, title, subtitle), pic = pin.controls[0].pic;
      const n = Number(/textures\/ui\/signs\/s(\d+)$/.exec(bound(pic, title, subtitle)["#texture"])[1]);
      if (n !== 100) out.push({ pic: n, x: g.x + b["#anchored_offset_value_x"] * g.w - m.x - m.w / 2, y: g.y + b["#anchored_offset_value_y"] * g.h - m.y - m.h / 2, layer: pin.layer });
    }
  }
  return out;
}
const ROW = 9.295, K = { c: 0.206, m: 0.208, l: 0.198, h: 0.224 };
/** The same in points of the map, east and south of its middle. size: c, m, l or h (the Full Map). */
export function cellsOf(signs, size = "c") {
  const ch = ROW * K[size], cw = ch * 1.195;
  return signsOn(size === "h" ? "qolmapHRh" : "qolmapTR" + size, signs + "qolbarTR" + size).map((s) => ({ ...s, c: s.x / cw, r: s.y / ch }));
}
