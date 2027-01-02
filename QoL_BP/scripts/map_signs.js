// The signs that lie over the map as pictures of their own (make_signs.py draws them, hud_gen.py lays them, hud.js sends them).
// Here is decided which signs there are, where each lies, who gives way when two meet, and the text that moves the pictures.
// Creatures come from the list the map has already asked for, places from what is stored with the player: nothing here reads a block or asks the world.
import { ONE, LEAD, PILE, POINTER, NONE, CREATURES } from "./sign_data.js";
import { CELL_ASPECT, insideShape, clampToShape, deathFresh } from "./map.js";
import { liftAt } from "./map_relief.js";
import { getDeath } from "./util.js";
import { goalIn } from "./zoo_guide.js";
import { getWaypoint, waypoints, finds, same, readJson } from "./waypoints.js";
import { signKind, isMajorBoss } from "./mobs.js";

// The same numbers as in hud_gen.py (SIZES, SIGN_BOX, SIGN_BOX_HUGE); map_signs_test compares them with the HUD file.
const LINE = 9.295;                              // height of a row of the map for a letter scale of 1, as measured on a phone
export const PANELS = { c: { w: 76, h: 76, k: 0.206 }, m: { w: 94, h: 94, k: 0.208 }, l: { w: 110, h: 110, k: 0.198 }, h: { w: 216, h: 140, k: 0.224 } };
export const BOX = 140, BOX_HUGE = [240, 160], SLOTS = 10, SLOTS_HUGE = 20, MARK = "\u00a7d\u00a70";
const HALF = 8, SEEN = 5, MEET = 11, HIDE = 6, MIDDLE = 9, BESIDE = 11, UNDER = 7;   // half a sticker, and half of what one sees of it, a little under; closer than MEET two signs are one; small marks this close to a sign are left out; the arrow's own room; how far the sign he follows stays behind its pointer; a sign closer than UNDER to the pointer would be hidden by it
const BED_KEY = "qol:bed";

/** What can be shown or hidden, in the order of the page: key, name, picture, and the setting when it is an older one. */
export const KINDS = [
  { key: "pin", name: "Waypoints", pic: "pin" }, { key: "home", name: "Home", pic: "home", cfg: "mapSpawn" }, { key: "death", name: "Last Death", pic: "death", cfg: "deathCoords" },
  { key: "portal", name: "Portals", pic: "portal" }, { key: "place", name: "Towers & Cenotes", pic: "tower" }, { key: "nest", name: "Anthills", pic: "nest" },
  { key: "player", name: "Players", pic: "player" }, { key: "boss", name: "Bosses", pic: "boss" }, { key: "pet", name: "Tame Animals", pic: "pet" },
];
const OF = { portal: "portal", gate: "portal", tower: "place", cenote: "place", nest: "nest" };
export const wanted = (cfg, key) => { const k = KINDS.find((q) => q.key === key); return k?.cfg ? !!cfg[k.cfg] : !cfg.mapSignsOff?.[key]; };

/** Whether any sign needs the creatures round the player; if not, nobody asks the game for them. */
export const asksCreatures = (cfg) => !!cfg.mapStickers && ["player", "boss", "pet"].some((k) => wanted(cfg, k));

let herd = () => [];
/** f(player) -> [{ dim, x, y, z, id, type }]: where his named mounts were last seen (whistle.js) */
export function setHerd(f) { herd = f; }

/** The one sign that leads: what he was just sent to in the zoo, the waypoint he follows, where he died a moment ago, or home. */
export function leadOf(player, cfg, dimId = player.dimension?.id) {
  const goal = goalIn(player.id, dimId);
  if (goal) return { kind: "goal", pic: "goal", name: goal.title, x: goal.x, y: goal.y, z: goal.z, dim: dimId };
  const pin = getWaypoint(player);
  if (pin && pin.dim === dimId && wanted(cfg, "pin")) return { kind: "pin", pic: pin.pic ?? "pin", name: pin.name ?? "Pin", x: pin.x, y: pin.y, z: pin.z, dim: dimId };
  const died = cfg.deathCoords ? getDeath(player) : null;
  if (died && died.dim === dimId && deathFresh(died)) return { kind: "death", pic: "death", name: "Last death", x: died.x, y: died.y, z: died.z, dim: dimId };
  return null;
}

function confirmedBedAt(player, s, dimId) {
  if (dimId !== "minecraft:overworld" || !ONE.bed) return false;
  const b = readJson(player, BED_KEY, null);
  return !!b && b.d === dimId &&
    Math.abs(b.x - Math.floor(s.x)) <= 2 &&
    Math.abs(b.z - Math.floor(s.z)) <= 2 &&
    Math.abs((b.y ?? Math.floor(s.y)) - Math.floor(s.y)) <= 2;
}

/** Personal respawn point: labeled Bed only when an Overworld bed was confirmed there; generic/Nether spawns stay Home. */
export function homeOf(player, cfg, dimId = player.dimension?.id) {
  if (!cfg.mapSpawn) return null;
  try {
    const s = player.getSpawnPoint();
    if (!s || s.dimension?.id !== dimId) return null;
    const isBed = confirmedBedAt(player, s, dimId);
    return { kind: "home", pic: isBed ? "bed" : "home", name: isBed ? "Bed" : "Home", x: s.x, y: s.y, z: s.z, dim: dimId };
  } catch { return null; }
}

/** Every sign of this map, the weightiest first. creatures: the entities the map has asked for. */
function gather(player, cfg, dimId, creatures, at) {
  const out = [], lead = leadOf(player, cfg, dimId) ?? homeOf(player, cfg, dimId);
  if (lead) out.push({ ...lead, lead: true });
  const died = cfg.deathCoords && lead?.kind !== "death" ? getDeath(player) : null;
  if (died && died.dim === dimId && deathFresh(died)) out.push({ kind: "death", pic: "death", x: died.x, z: died.z });
  const people = [], majorBosses = [], kings = [], pets = [], met = new Set();
  for (const e of creatures ?? []) {
    if (e.isValid === false) continue;
    const kind = signKind(e, player);
    const on = kind && wanted(cfg, kind), l = e.location;
    if (!kind || kind === "pet" && !on) continue;      // an animal of his without its sign is an animal like the others
    met.add(e.id);
    if (on && (kind === "player" || Math.abs(l.y - at.py) <= at.reach)) {
      const sign = { kind, pic: CREATURES[e.typeId] ?? kind, x: l.x, y: l.y, z: l.z, id: e.id, live: true };
      if (kind === "player") people.push(sign);
      else if (kind === "boss") (isMajorBoss(e.typeId) ? majorBosses : kings).push(sign);
      else pets.push(sign);
    }
  }
  out.push(...people, ...majorBosses, ...kings);
  if (lead?.kind !== "home") { const h = homeOf(player, cfg, dimId); if (h) out.push(h); }
  if (wanted(cfg, "pin")) for (const w of waypoints(player)) if (w.dim === dimId && !(lead?.kind === "pin" && same(w, lead))) out.push({ kind: "pin", pic: w.pic ?? "pin", x: w.x, z: w.z });
  if (wanted(cfg, "pet")) { out.push(...pets); for (const m of herd(player)) if (m.dim === dimId && !met.has(m.id)) out.push({ kind: "pet", pic: CREATURES[m.type] ?? "pet", x: m.x, z: m.z }); }
  const portals = [], landmarks = [];
  for (const f of finds(player)) if (f.d === dimId && ONE[f.k] && wanted(cfg, OF[f.k])) {
    (OF[f.k] === "portal" ? portals : landmarks).push({ kind: OF[f.k], pic: f.k, x: f.x, z: f.z });
  }
  out.push(...portals, ...landmarks);
  return { signs: out, met };
}

/** One point of the map in units of the screen: across, down. */
const pointSize = ({ geo, panel }) => (geo ? [geo.unit, geo.unit] : [LINE * panel.k * CELL_ASPECT, LINE * panel.k]);
/** Where the map's own buttons lie, from its middle: the compass, zoom and hide, each { x, y, w, h } with half its seen width and height. The same sums as button_places in hud_gen.py; map_buttons_test holds them together. */
const RIM = { circle: 0.461, hex: 0.414, square: 0.461 }, DIAL = 9.6, OVER = 3, ZOOM = [7.875, 6.75], HIDE_SIGN = [6, 4.5];
export function buttonPlaces(corner, size, shape) {
  const half = size / 2, rim = RIM[shape] * size, left = corner[1] === "L", square = shape === "square", far = left ? -1 : 1;
  const dial = square ? half - DIAL : (rim + DIAL - OVER) / Math.SQRT2, sign = ([w, h]) => square ? [half - w, half - h] : [(rim - OVER) / Math.SQRT2 + (w + h) / 2, (rim - OVER) / Math.SQRT2 + (w + h) / 2];
  const [zx, zy] = sign(ZOOM), [hx, hy] = sign(HIDE_SIGN), at = corner[0] === "T" ? [-zx, zy, hx, hy] : [far * zx, -zy, far * hx, hy], stay = left ? 9.1 - half : -half;
  return [{ x: -far * dial, y: -dial, w: DIAL, h: DIAL, round: true }, { x: Math.max(at[0], stay), y: at[1], w: ZOOM[0], h: ZOOM[1] }, { x: Math.max(at[2], stay), y: at[3], w: HIDE_SIGN[0], h: HIDE_SIGN[1] }];
}
/** A sign that would lie under a button slides towards the middle of the map, so that its direction stays true. */
function clearOf(x, y, buttons) {
  const under = (k) => buttons.some((b) => { const dx = Math.abs(x * k - b.x), dy = Math.abs(y * k - b.y); return b.round ? Math.hypot(dx, dy) < b.w + SEEN + 1.5 : dx < b.w + SEEN && dy < b.h + SEEN; });
  let k = 1;
  while (k > 0.4 && under(k)) k -= 0.03;
  return [x * k, y * k];
}

/** Places for the signs, in units from the middle of the map, and the small marks they cover. at: what the map was drawn with (renderMapHud). */
export function layOut(signs, at) {
  const { px, pz, hc, hr, shape, zoom, lifts, panel, giant, moved, rim, snap, geo, corner } = at, [cw, ch] = pointSize(at);
  const room = giant ? SLOTS_HUGE : SLOTS, laid = [], edge = (HALF + 1) / ch;
  const cell = (s) => {
    const col = (snap(s.x, zoom) - px) / zoom, row = (snap(s.z, zoom) - pz) / zoom;
    if (Math.abs(col) > hc || Math.abs(row) > hr) return [(Math.floor(s.x) - px) / zoom, (Math.floor(s.z) - pz) / zoom];
    return [col, row - (liftAt(lifts, row + hr, col + hc, hc * 2 + 1) ?? 0)];
  };
  // The small square map draws more columns than its frame lets through: land that is there but not seen.
  const onShow = (dx, dy) => insideShape(dx, dy, hc, hr, shape, geo) && (giant || shape !== "square" || (geo ? Math.max(Math.abs(dx), Math.abs(dy)) * cw <= panel.w / 2 - 4 : Math.abs(dx) * CELL_ASPECT <= hc));
  const buttons = giant || !corner ? [] : buttonPlaces(corner, panel.w, shape);
  let lead = null, pointer = null;
  for (const s of signs) {
    let [dx, dy] = cell(s), pic = ONE[s.pic], far = false;
    if (!onShow(dx, dy)) {
      if (s.lead || s.kind === "you") {
        const [ex, ey] = clampToShape(dx, dy, hc, hr, shape, 0.3, geo);
        if (s.lead) { const k = Math.round(Math.atan2(dx * cw, -dy * ch) / (Math.PI / 8)) & 15; const [x, y] = clearOf(ex * cw, ey * ch, buttons); pointer = { pic: POINTER + k, x, y }; }
        [dx, dy] = clampToShape(dx, dy, hc, hr, shape, edge + (s.lead ? 2 : 0), geo);
      } else if (rim && (s.kind === "player" || s.kind === "boss") && !moved) {
        [dx, dy] = clampToShape(dx, dy, hc, hr, shape, 1.5, geo); pic = ONE[s.kind + "_far"]; far = true;
      } else continue;
    }
    let [x, y] = clearOf(dx * cw, dy * ch, buttons);
    if (s.lead) {
      const gap = pointer ? Math.hypot(pointer.x, pointer.y) - Math.hypot(x, y) : BESIDE, d = Math.hypot(x, y);
      if (gap < BESIDE) { const k = Math.max(0, d - BESIDE + gap) / d; x *= k; y *= k; }     // pushed inwards, the pointer takes its sign along
      lead = { s, pic: LEAD[s.pic] ?? pic, x, y }; laid.push(lead); continue; }
    if (at.arrow && Math.hypot(x, y) < MIDDLE) continue;      // he is there: nothing lies under his arrow
    if (pointer && Math.hypot(x - pointer.x, y - pointer.y) < UNDER) continue;
    const hit = laid.find((o) => Math.hypot(o.x - x, o.y - y) < (far || o.far ? MEET - 3 : MEET));
    if (hit) { if (!far && !hit.far) hit.more = true; continue; }        // the weightier one stays and says that there is more here
    if (laid.length - (lead ? 1 : 0) >= room - 2) continue;
    laid.push({ s, pic, x, y, far });
  }
  const rest = laid.filter((o) => o !== lead).map((o) => ({ pic: o.more ? PILE[o.s.pic] ?? o.pic : o.pic, x: o.x, y: o.y })).reverse();   // the weightiest last, on top
  const covered = [];
  for (const o of laid) {
    const c0 = Math.ceil((o.x - HIDE) / cw + hc), c1 = Math.floor((o.x + HIDE) / cw + hc), r0 = Math.ceil((o.y - HIDE) / ch + hr), r1 = Math.floor((o.y + HIDE) / ch + hr);
    for (let r = Math.max(0, r0); r <= Math.min(hr * 2, r1); r++) for (let c = Math.max(0, c0); c <= Math.min(hc * 2, c1); c++) covered.push(r * (hc * 2 + 1) + c);
  }
  return { slots: [lead, pointer, ...rest], covered, laid: laid.length };
}

const put = (n) => { const s = String(n); let t = ""; for (const c of s) t += "\u00a7" + c; return t; };
const part = (v, size) => Math.max(100, Math.min(999, Math.round(v / size * 1000)));
const EMPTY = put(NONE) + put(500) + put(500);
/** The text that hud.js puts at the head of the subtitle. corner: TL, TR, BL or BR; without signs there is none. */
export function signText(slots, panel, corner, giant) {
  if (!slots.some(Boolean)) return "";
  const n = giant ? SLOTS_HUGE : SLOTS, [bw, bh] = giant ? BOX_HUGE : [BOX, BOX];
  const x0 = (giant || corner[1] === "L" ? bw / 10 : bw - panel.w) + panel.w / 2, y0 = (giant || corner[0] === "T" ? bh / 10 : bh - panel.h) + panel.h / 2;
  let out = MARK;
  for (let i = 0; i < n; i++) { const o = slots[i]; out += o ? put(o.pic) + put(part(x0 + o.x, bw)) + put(part(y0 + o.y, bh)) : EMPTY; }
  return out + "\u00a7r";
}

// ---- The check for a phone: five signs on five crosses of the old kind. Where a cross looks out from under its sign, the numbers are off.
const checks = new Map(), SPOTS = [[0, 0, "pin"], [-28, -20, "house"], [28, -20, "star"], [-28, 20, "heart"], [28, 20, "flag"]];
export const CHECK_TICKS = 1200, CHECK = "\u00a7d\u00a7a\u00a7r";
export function startCheck(id, tick) { checks.set(id, tick + CHECK_TICKS); }
export const checking = (id, tick) => { const t = checks.get(id); if (t === undefined) return false; if (tick < t) return true; checks.delete(id); return false; };
export function signsForget(id) { checks.delete(id); }
export const checkSpots = () => SPOTS;

/** All of it for one picture. Gives the text, the creatures that now have a sign, and the small marks that lie under one. */
export function signsFor(player, cfg, at, creatures) {
  const corner = ["TL", "TR", "BL", "BR"][cfg.mapCorner ?? 1] ?? "TR";
  if (at.check) {
    const [cw, ch] = pointSize(at);
    return { text: signText([null, null, ...SPOTS.map(([c, r, pic]) => ({ pic: ONE[pic], x: c * cw, y: r * ch }))], at.panel, corner, at.giant) + CHECK, met: new Set(), covered: [], laid: SPOTS.length };
  }
  at.arrow = !at.moved && (cfg.mapPointer ?? 2) >= 2;
  const { signs, met } = gather(player, cfg, player.dimension.id, creatures, at);
  if (at.moved) signs.splice(signs[0]?.lead ? 1 : 0, 0, { kind: "you", pic: "you", x: player.location.x, z: player.location.z });
  const { slots, covered, laid } = layOut(signs, { ...at, corner });
  return { text: signText(slots, at.panel, corner, at.giant), met, covered, laid };
}
