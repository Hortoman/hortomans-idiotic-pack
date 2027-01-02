// Reads the HUD as the game would: the real hud_screen.json, a title and a subtitle, every binding worked out. Says which pictures are on the
// screen, where, and which lies over which. The rules are those written down in .synaptic/knowledge/building/screen.md; what they forbid throws.
// It is a model of the engine, not the engine.
import { readFileSync } from "node:fs";
export const SCREEN = [571, 256];
export const load = (file = process.env.QOL_RP + "/ui/hud_screen.json") => JSON.parse(readFileSync(file, "utf8"));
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
/** The properties of a control after its bindings. */
export function bound(c, title, subtitle) {
  const bag = { ...(c.property_bag ?? {}) };
  for (const b of c.bindings ?? []) {
    if (b.binding_name) bag[b.binding_name] = b.binding_name.includes("subtitle") ? subtitle : title;
    else bag[b.target_property_name] = work(b.source_property_name, bag);
  }
  return bag;
}
const SPOT = { center: [0.5, 0.5], left_middle: [0, 0.5], right_middle: [1, 0.5], top_middle: [0.5, 0], bottom_middle: [0.5, 1], top_left: [0, 0], top_right: [1, 0], bottom_left: [0, 1], bottom_right: [1, 1] };
const full = (v) => v === undefined || v === "100%";
/** What the script's own controls show: pictures { path, texture, x, y, w, h, layer } from the back to the front, and buttons { path, key, x, y, w, h }. pressed: the look under a finger. */
export function screen(ui, title, subtitle, pressed = false) {
  const pictures = [], buttons = [];
  const walk = (key, own, box, layer, path) => {
    const [name, base] = key.split("@hud."), c = { ...(base ? ui[base] : {}), ...own };
    if (!c.type && !c.controls) return;
    if ((c.bindings ?? []).some((b) => b.binding_name && !/title/.test(b.binding_name))) return;       // a control of the game's own
    const bag = bound(c, title, subtitle);
    if (bag["#visible"] === false) return;
    const size = full(c.size) ? [box[2], box[3]] : c.size.map((v, i) => (typeof v === "number" ? v : v === "100%" ? box[2 + i] : NaN)), from = SPOT[c.anchor_from ?? "center"], to = SPOT[c.anchor_to ?? "center"], off = c.use_anchored_offset ? [bag["#anchored_offset_value_x"] * box[2], bag["#anchored_offset_value_y"] * box[3]] : c.offset ?? [0, 0];
    if (size.some(Number.isNaN) || off.some((v) => typeof v !== "number")) return;                      // laid out by its text: no button and no sign is
    const at = [box[0] + from[0] * box[2] - to[0] * size[0] + off[0], box[1] + from[1] * box[3] - to[1] * size[1] + off[1], ...size], z = layer + (c.layer ?? 0), here = `${path}/${name}`;
    const rect = { path: here, x: at[0], y: at[1], w: at[2], h: at[3] };
    if (c.type === "image") pictures.push({ ...rect, texture: bag["#texture"] ?? c.texture, layer: z, order: pictures.length });
    if (c.type === "button") buttons.push({ ...rect, key: c.button_mappings[0].to_button_id });
    for (const e of c.controls ?? []) for (const [k, v] of Object.entries(e)) if (c.type !== "button" || k.split("@")[0] === (pressed ? c.pressed_control : c.default_control)) walk(k, v, at, z, here);
  };
  for (const e of mine(ui)) for (const [k, v] of Object.entries(e)) walk(k, v, [0, 0, ...SCREEN], 0, "");
  return { pictures: pictures.sort((a, b) => a.layer - b.layer || a.order - b.order), buttons };
}
/** The list of controls the pack adds to the game's HUD. */
function mine(ui) {
  const found = [];
  const look = (v) => { if (Array.isArray(v)) { if (v.some((e) => e && typeof e === "object" && Object.keys(e).some((k) => k.startsWith("qol_hud_btn@")))) found.push(v); v.forEach(look); } else if (v && typeof v === "object") Object.values(v).forEach(look); };
  look(ui); if (found.length !== 1) throw new Error("the pack's controls stand in " + found.length + " lists"); return found[0];
}
