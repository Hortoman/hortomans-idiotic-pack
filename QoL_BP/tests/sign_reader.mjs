// Reads the signs over the map as the game would: it takes the real hud_screen.json, a title and a subtitle, works out every binding of the sign
// layer and says which picture lies where. The rules are those written down for the engine in .synaptic/knowledge/building/screen.md; what they
// forbid throws here. It is a model of the engine, not the engine.
import { readFileSync } from "node:fs";
const UI = JSON.parse(readFileSync(process.env.QOL_RP + "/ui/hud_screen.json", "utf8")), SCREEN = [571, 256];
export const hud = UI;
const bytes = (s) => new TextEncoder().encode(s), text = (b) => new TextDecoder().decode(b);
function again(s) {                                    // a text that comes out of a sum and looks like something else becomes it
  if (typeof s !== "string") return s;
  if (/^(0|no|false)$/i.test(s)) return false; if (/^(1|yes|true)$/i.test(s)) return true;
  const n = /^\d+(\.\d+)?/.exec(s); if (n) return Number(n[0]);
  if (/^[#*+\-/<=>]/.test(s) || /^(and|or|not)$/.test(s)) throw new Error("read as a sign of the language: " + s);
  return s;
}
const num = (v) => (v === true ? 1 : v === false ? 0 : v);
export function work(src, bag) {
  if (/\)\)\s*[-+*/]/.test(src.replace(/'[^']*'/g, "''"))) throw new Error("a term after )) is lost: " + src);
  const t = src.match(/'[^']*'|#\w+|\d*\.\d+|\d+|not|and|or|[()+\-*/=<>]/g); let i = 0;
  const value = () => {
    const k = t[i++];
    if (k === "(") { const v = sum(); if (t[i++] !== ")") throw new Error("open bracket: " + src); return v; }
    if (k === "not") return !value();
    if (k[0] === "'") return k.slice(1, -1);
    if (k[0] === "#") { if (!(k in bag)) throw new Error(k + " is not set"); return bag[k]; }
    if (/^0\./.test(k)) throw new Error("a part of one starts with the point: " + k);
    return Number(k);
  };
  const sum = () => {
    let a = value();
    while (t[i] && t[i] !== ")") {
      const op = t[i++], b = value();
      if (op === "=") a = a === b;
      else if (op === "and") a = !!a && !!b; else if (op === "or") a = !!a || !!b;
      else if (op === "/") { if (typeof a === "string") throw new Error("a text divided: the game hangs"); a = num(a) / num(b); }
      else if (op === "*") { const f = /^%\.(\d+)s$/.exec(a); if (f) { const cut = bytes(String(b)).slice(0, Number(f[1])); a = again(text(cut)); } else if (typeof a === "string" || typeof b === "string") a = ""; else a = num(a) * num(b); }
      else if (op === "-") a = typeof a === "string" ? (typeof b === "string" && b ? again(a.split(b).join("")) : a) : typeof b === "string" ? a : num(a) - num(b);
      else if (op === "+") a = typeof a === "string" || typeof b === "string" ? again(String(a) + String(b)) : num(a) + num(b);
      else throw new Error("sign " + op);
    }
    return a;
  };
  return sum();
}
function bound(c, title, subtitle) {
  const bag = { ...(c.property_bag ?? {}) };
  for (const b of c.bindings ?? []) {
    if (b.binding_name) bag[b.binding_name] = b.binding_name.includes("subtitle") ? subtitle : title;
    else bag[b.target_property_name] = work(b.source_property_name, bag);
  }
  return bag;
}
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
      if (n !== 10) out.push({ pic: n, x: g.x + b["#anchored_offset_value_x"] * g.w - m.x - m.w / 2, y: g.y + b["#anchored_offset_value_y"] * g.h - m.y - m.h / 2, layer: pin.layer });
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
