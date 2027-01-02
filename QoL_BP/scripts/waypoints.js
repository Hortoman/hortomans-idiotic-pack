// A player's waypoints: a list, each with a name and a picture, and one of them followed. The followed one lies where the single pin of
// earlier versions was kept (qol:wp), so an old pin lives on and everything that sets or asks for "the waypoint" means the followed one.
import { PICTURES } from "./sign_data.js";

const FOLLOWED = "qol:wp", LIST = "qol:wps";
export const MOST = 30, NAME = 16;

// Parsed once for each text the game hands out: the map asks on every picture.
const parsed = new Map();
export function readJson(player, key, none) {
  let raw; try { raw = player.getDynamicProperty(key); } catch { return none; }
  if (typeof raw !== "string" || !raw) return none;
  const k = player.id + "|" + key, old = parsed.get(k);
  if (old?.raw === raw) return old.value;
  let value = none; try { value = JSON.parse(raw) ?? none; } catch {}
  parsed.set(k, { raw, value });
  return value;
}
export function writeJson(player, key, value) { try { player.setDynamicProperty(key, value == null ? undefined : JSON.stringify(value)); return true; } catch { return false; } }
export function waypointsForget(id) { for (const k of parsed.keys()) if (k.startsWith(id + "|")) parsed.delete(k); }

const good = (w) => !!w && Number.isFinite(w.x) && Number.isFinite(w.z);
/** auto: set with one tap and never named; it goes when he clears it. The pin of earlier versions was one of these. */
const clean = (w, player) => ({
  name: String(w.name ?? "Pin").slice(0, NAME), pic: PICTURES.includes(w.pic) ? w.pic : "pin",
  dim: String(w.dim ?? player.dimension?.id ?? "minecraft:overworld"), x: Math.floor(w.x), y: w.y === null ? null : Math.floor(w.y ?? 64), z: Math.floor(w.z),
  auto: w.auto ?? (w.name ?? "Pin") === "Pin",
});
export const same = (a, b) => !!a && !!b && a.dim === b.dim && a.x === b.x && a.z === b.z;

export function getWaypoint(player) { const w = readJson(player, FOLLOWED, null); return good(w) ? w : null; }
/** All of them, the followed one included. */
export function waypoints(player) {
  const list = readJson(player, LIST, []), lead = getWaypoint(player), all = Array.isArray(list) ? list.filter(good) : [];
  return lead && !all.some((w) => same(w, lead)) ? [clean(lead, player), ...all] : all;
}
/** Sets one and follows it; null: follows none. Gives back what was saved, or null. */
export function setWaypoint(player, wp) {
  const lead = getWaypoint(player);
  if (!wp) {
    if (lead?.auto ?? lead?.name === "Pin") writeJson(player, LIST, waypoints(player).filter((w) => !same(w, lead)));
    else if (lead) writeJson(player, LIST, waypoints(player));
    writeJson(player, FOLLOWED, null);
    return null;
  }
  if (!good(wp)) return null;
  const asked = clean(wp, player), kept = waypoints(player).find((w) => !w.auto && same(w, asked));
  const mine = asked.auto && kept ? kept : asked, rest = waypoints(player).filter((w) => !same(w, mine) && !(w.auto && w.name === mine.name));   // a second pin on the same horse moves the first
  if (rest.length >= MOST) return null;
  return writeJson(player, LIST, [...rest, mine]) && writeJson(player, FOLLOWED, mine) ? mine : null;
}
/** Changes a name or a picture: from then on it is one he keeps. */
export function editWaypoint(player, w, change) {
  const next = clean({ ...w, ...change, auto: false }, player), lead = getWaypoint(player);
  writeJson(player, LIST, waypoints(player).map((q) => (same(q, w) ? next : q)));
  if (same(lead, w)) writeJson(player, FOLLOWED, next);
  return next;
}
export function dropWaypoint(player, w) {
  const rest = waypoints(player).filter((q) => !same(q, w));
  if (same(getWaypoint(player), w)) writeJson(player, FOLLOWED, null);
  writeJson(player, LIST, rest);
}
/** The nearest of his waypoints within so many blocks of a place, if there is one. */
export function waypointAt(player, dim, x, z, within) {
  let best, far = within;
  for (const w of waypoints(player)) { const d = w.dim === dim ? Math.hypot(w.x - x, w.z - z) : Infinity; if (d <= far) { far = d; best = w; } }
  return best;
}
/** A name nobody has yet: Pin, Pin 2, Pin 3. */
export function freeName(player, word = "Pin") {
  const taken = new Set(waypoints(player).map((w) => w.name));
  for (let i = 1; ; i++) { const n = i === 1 ? word : `${word} ${i}`; if (!taken.has(n)) return n; }
}

// ---- What a player has found himself. Towers, cenotes and anthills stand in lists for the whole world; the map shows one only to who was there.
const FOUND = "qol:finds", FINDS = 60, CLOSE = 24;
export const finds = (player) => { const l = readJson(player, FOUND, []); return Array.isArray(l) ? l : []; };
export function found(player, kind, dim, at) {
  const list = finds(player), x = Math.floor(at.x), z = Math.floor(at.z);
  if (list.some((f) => f.k === kind && f.d === dim && Math.abs(f.x - x) < CLOSE && Math.abs(f.z - z) < CLOSE)) return false;
  return writeJson(player, FOUND, [...list, { k: kind, d: dim, x, y: Math.floor(at.y ?? 64), z }].slice(-FINDS));
}
