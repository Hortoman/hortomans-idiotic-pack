// The two pages of the map's signs, both of pictures: his waypoints (Play), and which kinds of sign the map shows (Map > Map Signs).
// And the pin button of the Full Map. What the store and the map do with them: waypoints.js, map_signs.js.
import { ModalFormData } from "@minecraft/server-ui";
import { getCfg, saveCfg } from "./config.js";
import { showForm, showShelf } from "./forms.js";
import { bearingText } from "./map.js";
import { KINDS, wanted } from "./map_signs.js";
import { recall } from "./map_memory.js";
import { panOf } from "./map_pan.js";
import { strideOf } from "./map_zoom.js";
import { LEAD, ONE, PICTURES, PILE } from "./sign_data.js";
import { MOST, NAME, dropWaypoint, editWaypoint, freeName, getWaypoint, same, setWaypoint, waypointAt, waypoints } from "./waypoints.js";
import { warnOnce } from "./util.js";

const SIGN = (n) => `textures/ui/signs/${typeof n === "number" ? "s" + n : n}`, ICON = (n) => `textures/ui/menu/${n}`;
const fault = (e) => warnOnce("map-pages", e), bar = (p, t) => { try { p.onScreenDisplay.setActionBar(t); } catch {} };
const PLACE = { "minecraft:overworld": "Overworld", "minecraft:nether": "Nether", "minecraft:the_end": "The End", "qol:mars": "Mars", "qol:zoo": "Zoo" };
const placeWord = (d) => PLACE[d] ?? String(d).replace(/^\w+:/, "").replace(/_/g, " ");
const capital = (w) => w[0].toUpperCase() + w.slice(1);
const unnamed = (w) => /^Pin( \d+)?$/.test(w.name);

/** A waypoint he asks for is shown, also if he had hidden them. */
const unhide = (player) => { const cfg = getCfg(player); if (!wanted(cfg, "pin")) { cfg.mapSignsOff = { ...cfg.mapSignsOff, pin: false }; saveCfg(player); } };

/** How far and which way, or the world it lies in. */
function way(player, w) {
  if (w.dim !== player.dimension.id) return placeWord(w.dim);
  const b = bearingText(Math.floor(player.location.x), Math.floor(player.location.z), w.x, w.z);
  return b.dist < 2 ? "Here" : `${b.dist}m ${b.dir}`;
}
const spot = (w) => (w.y === null ? `${w.x}, ${w.z}` : `${w.x}, ${w.y}, ${w.z}`);
const full = (player) => { try { player.sendMessage(`§c${MOST} waypoints are the most. §7Delete one first: Play > Waypoints.`); } catch {} };

/** What the card in the menu says under its name. */
export function waypointsLine(player) {
  const w = getWaypoint(player), n = waypoints(player).length;
  return w ? `To §e${w.name}§7: ${way(player, w)}` : n ? `${n} kept, none followed` : "Places with a name and a picture";
}

/** back: where Back leads. done: leaves the menu. */
export function openWaypoints(player, back, done) {
  const again = () => openWaypoints(player, back, done), lead = getWaypoint(player), here = player.dimension.id, at = player.location;
  const far = (w) => (same(w, lead) ? -1 : w.dim === here ? Math.hypot(w.x - at.x, w.z - at.z) : 1e9);
  const list = [...waypoints(player)].sort((a, b) => far(a) - far(b));
  const cards = [[`§f§lSet One Here\n§r§7${Math.floor(at.x)}, ${Math.floor(at.z)}`, SIGN(PILE.pin), () => {
    const there = waypointAt(player, here, Math.floor(at.x), Math.floor(at.z), 1);
    if (there) { openOne(player, there, again, done); return; }
    const w = setWaypoint(player, { name: freeName(player), pic: "pin", auto: false, dim: here, x: at.x, y: at.y, z: at.z });
    if (w) { unhide(player); openPicture(player, w, again); } else { full(player); again(); }
  }]];
  for (const w of list) cards.push([`${same(w, lead) ? "§e" : "§f"}§l${w.name}\n§r§7${way(player, w)}`, SIGN((same(w, lead) ? LEAD : ONE)[w.pic]), () => openOne(player, w, again, done)]);
  showShelf(player, "Waypoints", list.length ? "§7Tap one to follow it, or to change it. The golden one is the one you follow." : "§7None yet. Set one where you stand; on the Full Map the pin button sets one under the cross.", cards, back, fault);
}

function openOne(player, w, back, done) {
  const led = same(getWaypoint(player), w), again = (q) => openOne(player, q ?? w, back, done);
  showShelf(player, w.name, `§f${spot(w)} §7${placeWord(w.dim)}${w.dim === player.dimension.id ? `  §b${way(player, w)}` : ""}`, [
    led ? ["§f§lStop\n§r§7Following it", SIGN(ONE[w.pic]), () => { setWaypoint(player, null); bar(player, `§7No longer following ${w.name}`); back(); }]
      : ["§f§lFollow\n§r§7The map points to it", SIGN(LEAD[w.pic]), () => { unhide(player); setWaypoint(player, w); bar(player, `§aFollowing §e${w.name}§a: ${way(player, w)}`); done(); }],
    ["§f§lPicture\n§r§712 to choose from", SIGN(ONE[w.pic]), () => openPicture(player, w, again)],
    ["§f§lName\n§r§7Write one", ICON("legend"), () => openName(player, w, again)],
    ["§f§lDelete\n§r§7For good", ICON("reset"), () => { dropWaypoint(player, w); bar(player, `§7${w.name} deleted`); back(); }],
  ], back, fault);
}
/** then(waypoint): with the one that is saved now. A pin without a name takes that of its picture: no typing on a phone. */
function openPicture(player, w, then) {
  showShelf(player, w.name, "§7What is there?", PICTURES.map((pic) => [`${pic === w.pic ? "§a" : "§f"}§l${capital(pic)}`, SIGN((pic === w.pic ? LEAD : ONE)[pic]), () =>
    then(editWaypoint(player, w, { pic, ...(unnamed(w) && pic !== "pin" ? { name: freeName(player, capital(pic)) } : {}) }))]), () => then(w), fault);
}
function openName(player, w, then) {
  const f = new ModalFormData().title("Name of the Waypoint").textField("§f§lName§r §7(16 letters at most)", w.name, { defaultValue: w.name });
  try { f.submitButton("Save"); } catch {}
  showForm(player, f, (r) => {
    const name = r.canceled ? "" : String((r.formValues ?? []).find((v) => typeof v === "string") ?? "").replace(/§./g, "").replace(/[§\n]/g, "").trim().slice(0, NAME);
    then(name ? editWaypoint(player, w, { name }) : w);
  }, fault);
}

/** The pin button of the Full Map: sets one under the cross, or where he stands while the map is not moved. On one of his it follows that; on the one he follows it lets go. */
export function pinOnMap(player) {
  const moved = panOf(player.id), at = player.location, dim = player.dimension.id, x = Math.floor(moved?.x ?? at.x), z = Math.floor(moved?.z ?? at.z);
  unhide(player);
  const there = waypointAt(player, dim, x, z, 4 * strideOf(getCfg(player)));
  if (there && same(there, getWaypoint(player))) {
    if (unnamed(there) && there.pic === "pin") { dropWaypoint(player, there); bar(player, `§7${there.name} taken away`); } else { setWaypoint(player, null); bar(player, `§7No longer following ${there.name}`); }
  } else if (there) { setWaypoint(player, there); bar(player, `§aFollowing §e${there.name}`); }
  else {
    let y = null; try { y = moved ? recall(dim, x, z)?.y ?? null : at.y; } catch {}
    const w = setWaypoint(player, { name: freeName(player), pic: "pin", auto: false, dim, x, y, z });
    if (w) bar(player, `§e${w.name}§a set at §f${x}, ${z} §7(name it: Play > Waypoints)`); else full(player);
  }
}

// ---- Map Signs: a picture for each kind, grey while it is off; one tap each
const ON = (v) => (v ? "§a● ON" : "§c○ OFF"), MARKS = ["Off", "Icons", "Dots"];
export const signsLine = (cfg) => `${KINDS.filter((k) => wanted(cfg, k.key)).length} of ${KINDS.length} kinds shown`;
export function openMapSigns(player, back) {
  const cfg = getCfg(player), marks = cfg.mapEntityStyle ?? 1;
  const card = (name, state, icon, turn) => [`§f§l${name}\n§r${state}`, SIGN(icon), () => { turn(); saveCfg(player); openMapSigns(player, back); }];
  showShelf(player, "Map Signs", "§7What the map shows. One tap each. Places and portals come once you have been there.", [
    ...KINDS.map((k) => { const on = wanted(cfg, k.key); return card(k.name, ON(on), on ? ONE[k.pic] : `${k.pic}_off`, () => { if (k.cfg) cfg[k.cfg] = !on; else cfg.mapSignsOff = { ...cfg.mapSignsOff, [k.key]: on }; }); }),
    card("Mob Marks", marks ? `§b${MARKS[marks]}` : ON(false), marks ? "marks" : "marks_off", () => { cfg.mapEntityStyle = (marks + 1) % 3; }),
    card("At the Rim", ON(cfg.mapEdgeTrack !== false), cfg.mapEdgeTrack !== false ? "rim" : "rim_off", () => { cfg.mapEdgeTrack = cfg.mapEdgeTrack === false; }),
    card("Drawn as", cfg.mapStickers ? "§bStickers" : "§bMap points", cfg.mapStickers ? ONE.star : "points", () => { cfg.mapStickers = !cfg.mapStickers; }),
  ], back, fault);
}
