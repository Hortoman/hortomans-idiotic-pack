import { getCfg } from "./config.js";
import { CORNERS, renderTerrain, pickView, areaTop, miniView } from "./map.js";
import { renderSonar, renderLayer } from "./sonar.js";
import { heightRange } from "./sidemap.js";
import { renderSlice } from "./slice.js";
import { targetText } from "./hp.js";
import { warnOnce } from "./util.js";
import { flashStep } from "./screenfx.js";
import { baalStep } from "./baal.js";
import { eventBanner, eventBannerKind, eventTimerLeft } from "./events.js";
import { meterBar, METER_LINES, idiotDirty, idiotFx, idiotFxLevel, idiotMsgActive } from "./idiot.js";

// The idiot meter is NOT part of the map text (1.9.12): the pack draws it with its own labels, bound to the SUBTITLE
// ("qolbar<corner>" + one line per map line + the meter lines), at the same text scale and corner as the map, so it lands
// right under the map and its glyphs can be fattened more than the map's (no grid inside the bar). The map text only gets
// METER_LINES blank lines at its end so a bottom-corner map makes room for it.
const pad = (n) => Array(n).fill(" ").join("\n");
function compose(text, player, tick, code) {
  let bar = "";
  try { bar = meterBar(player, tick); } catch (e) { warnOnce("meter", e); }
  // 2.5.0 (owner: "the event timer under the idiot meter, not in a menu"): a "Next event m:ss" line under the meter (or alone when the meter is hidden).
  try {
    const t = getCfg(player).eventTimer === false ? -1 : eventTimerLeft(player.id);
    if (t >= 0) bar = `${bar}${bar ? "\n" : ""}§8Next event §7${Math.floor(t / 1200)}:${String(Math.floor((t % 1200) / 20)).padStart(2, "0")}`;
  } catch (e) { warnOnce("timer-line", e); }
  if (!bar) return { text, bar: "" };
  // 2.4.0 (user: "move the idiot meter onto the top right corner so it doesnt interfere with messages"): the meter always sits in the TOP RIGHT corner.
  // Only when the map itself is in the top right does the meter stay right under it (the old layout); any other map corner gets no padding.
  if (code !== "TR") return { text, bar: `qolbarTR${bar}` };
  const lines = text ? text.split("\n").length : 0;
  return { text: `${text}${text ? "\n" : ""}${pad(METER_LINES)}`, bar: `qolbar${code}${lines ? `${pad(lines)}\n` : ""}${bar}` };
}

// The map is sent as title text starting with "qolmap<corner>b". The resource pack's HUD label for that corner picks up
// the prefix, strips it and draws the rest (see QoL_RP/ui/hud_screen.json). Since 1.9.9 there is ONE text size, letter "b"
// (the 15 / 21 / 27 detail levels and their letters a / c are gone): the minimap (cfg.mapSize) and the Huge map only
// differ in how many cells they have.
const LETTER = "b";
const TITLE_OPTS = { fadeInDuration: 0, stayDuration: 45, fadeOutDuration: 0 };
let phase = 0;
const fxLast = new Map();   // playerId -> flash step now sent in the subtitle (-1 none); the pack draws the face from it
const flLast = new Map();   // playerId -> flashbang step now sent (-1 none)
const blLast = new Map();   // playerId -> Baal overlay step now sent (-1 none)
const bnLast = new Map();   // playerId -> event banner step now sent (-1 none)
const lastTitle = new Map(); // playerId -> { text, bar } last sent, re-sent when only the flash step changes
// Every title goes through here so the flash step rides along in the subtitle ("qolfx<k>"; "" = no flash).
function send(out, id, text, opts = TITLE_OPTS, bar = "") {
  lastTitle.set(id, { text, bar });
  const f = fxLast.get(id) ?? -1;
  const bn = bnLast.get(id) ?? -1, fl = flLast.get(id) ?? -1, bl = blLast.get(id) ?? -1;
  out.setTitle(text, { ...opts, subtitle: `${bar}${bn >= 0 ? `\u00a7${"fghijmnpqstw"[eventBannerKind(id)] ?? "f"}\u00a7${"abcde"[bn]}` : ""}${bl >= 0 ? `\u00a7v\u00a7${"abcde"[bl]}` : ""}${fl >= 0 ? `\u00a7u\u00a7${"abcde"[fl]}` : ""}${f >= 0 ? `\u00a7${"0123456789"[Math.max(1, idiotFxLevel(id)) - 1]}\u00a7${"abcde"[f]}` : ""}` });
}
const phases = new Map();
const lastMode = new Map(); // playerId -> "slice" | "flat", so crouching switches the view at once
const shown = new Set(); // players whose map is currently on screen

export function hudForget(id) { blLast.delete(id); flLast.delete(id); bnLast.delete(id); fxLast.delete(id); lastTitle.delete(id); phases.delete(id); lastMode.delete(id); shown.delete(id); menuOpen.delete(id); crouch.delete(id); pings.delete(id); }

// The map leaves the screen while one of the pack's menus is open (menu.js calls this) and comes back after.
const menuOpen = new Set();
export function setMenuOpen(id, on) { if (on) menuOpen.add(id); else { menuOpen.delete(id); lastMode.delete(id); } } // closing redraws at once

// The Huge map (activate-only, replaces the minimap while it is on): 101x45 cells, `giant: true` makes the sonar rescan
// ores less often. The minimap sizes (Normal 41x23 / Large 61x33) live in map.js `MINI`.
const HUGE = { cols: 101, rows: 45, giant: true };

function blank(out, cfg, id) {
  try { send(out, id, `qolmap${CORNERS[cfg.mapCorner] ?? "TR"}`, { fadeInDuration: 0, stayDuration: 1, fadeOutDuration: 0 }); } catch {}
}

// ---- Sonar ping (1.9.0) --------------------------------------------------------------------------------------------
// Leaving the crouch (side) view while the sonar is the active view sends a ping: single horizontal layers of the sonar
// area are shown one after another, top to bottom, like a scan sweeping down through the rock. Crouch for half a
// second or less = a short ping over the layers near you (25 layers, about 3 seconds); crouch longer = a full ping from the
// highest block of the area down to the bottom of the world. Crouching again stops it. A giant-map ping also stops when a menu is
// opened (that closes the giant map); a minimap ping is not cancelled by a menu, it waits (the map is hidden) and goes on.
const NEAR_RANGE = 12;       // short ping: your layer +-12
const NEAR_FRAMES_TICKS = 60; // short ping lasts about this long
const TAP_TICKS = 10;        // crouch held this long or less = short ping (0 - 0.5 s)
const LONG_TICKS = 40;       // held longer than TAP and up to this = long ping (0.5 - 2 s); held longer than this = no ping at all
const crouch = new Map();    // playerId -> { on, since }
const pings = new Map();     // playerId -> { layers, i, next, interval }

function startPing(player, cfg, tick, held, view, giant) {
  const [minY, worldMax] = heightRange(player.dimension);
  const py = Math.floor(player.location.y);
  let layers = [];
  let interval = 1;
  if (held <= TAP_TICKS) {
    const top = Math.min(worldMax - 1, py + NEAR_RANGE), bottom = Math.max(minY, py - NEAR_RANGE);
    for (let y = top; y >= bottom; y--) layers.push(y);
    interval = Math.max(1, Math.round(NEAR_FRAMES_TICKS / layers.length));
  } else {
    const { cols, rows } = view;
    const top = Math.min(worldMax - 1, (areaTop(player, cols, rows, minY) ?? py) + 1);
    for (let y = top; y >= minY; y--) layers.push(y);
    // EVERY layer is shown (1.9.1: nothing is skipped). One frame per tick on the minimap (the old minimap rate, kept in
    // 1.9.9 for the bigger minimaps); the Huge map reads far more blocks per frame, so it draws a frame every 3 ticks and
    // simply takes longer (a full overworld ping ~1 minute).
    interval = giant ? 3 : 1;
  }
  pings.set(player.id, { layers, i: 0, next: tick, interval, giant: !!giant });
}

// Returns true while a ping owns the screen this tick.
function pingTick(player, cfg, tick, view, out) {
  const pg = pings.get(player.id);
  if (!pg) return false;
  if (player.isSneaking) { pings.delete(player.id); return false; }
  if (tick >= pg.next) {
    const y = pg.layers[pg.i++];
    try { const code = CORNERS[cfg.mapCorner] ?? "TR"; const c = compose(renderLayer(player, cfg, y, view, "Ping"), player, tick, code); send(out, player.id, `qolmap${code}${LETTER}${c.text}`, TITLE_OPTS, c.bar); } catch (e) { warnOnce("ping", e); pings.delete(player.id); return false; }
    pg.next = tick + pg.interval;
    if (pg.i >= pg.layers.length) { pings.delete(player.id); lastMode.delete(player.id); } // normal drawing resumes
  }
  return true;
}

export function hudTick(player, tick) {
  let ph = phases.get(player.id);
  if (ph === undefined) { ph = phase++ % 10; phases.set(player.id, ph); }
  const cfg = getCfg(player);
  const giant = !!cfg.giantMap;
  const mode = cfg.mapSlice !== false && player.isSneaking ? "slice" : "flat";
  const view = giant ? HUGE : miniView(cfg);
  const out = player.onScreenDisplay;

  // Idiot-level flash: when the step changes, re-send the last title with the new subtitle (no map redraw needed).
  const fx = idiotFx(player, tick);
  const bn = eventBanner(player.id, tick), fl = flashStep(player.id, tick), bl = baalStep(player.id, tick);
  if (fx !== (fxLast.get(player.id) ?? -1) || bn !== (bnLast.get(player.id) ?? -1) || fl !== (flLast.get(player.id) ?? -1) || bl !== (blLast.get(player.id) ?? -1)) {
    blLast.set(player.id, bl);
    fxLast.set(player.id, fx);
    bnLast.set(player.id, bn);
    flLast.set(player.id, fl);
    if (!menuOpen.has(player.id)) { try { const lt = lastTitle.get(player.id); send(out, player.id, lt?.text ?? `qolmap${CORNERS[cfg.mapCorner] ?? "TR"}`, TITLE_OPTS, lt?.bar ?? ""); } catch {} }
  }
  else if (bl >= 0 && tick % 30 === 0 && !menuOpen.has(player.id)) {   // 2.2.10: the Baal overlay stays on screen, so its token is re-sent before the title (45 ticks) runs out
    try { const lt = lastTitle.get(player.id); send(out, player.id, lt?.text ?? `qolmap${CORNERS[cfg.mapCorner] ?? "TR"}`, TITLE_OPTS, lt?.bar ?? ""); } catch {}
  }

  // Crouch start / end. Ending a crouch while the sonar is showing starts a ping.
  const cr = crouch.get(player.id) ?? { on: false, since: tick };
  if (player.isSneaking && !cr.on) { cr.on = true; cr.since = tick; pings.delete(player.id); }
  else if (!player.isSneaking && cr.on) {
    cr.on = false;
    try {
      if (cfg.sonarPing !== false && (cfg.minimap || giant) && !menuOpen.has(player.id) && tick - cr.since <= LONG_TICKS && cfg.giantLayer == null && pickView(player, cfg) === "sonar") startPing(player, cfg, tick, tick - cr.since, view, giant);
    } catch (e) { warnOnce("ping-start", e); }
  }
  crouch.set(player.id, cr);

  if (cfg.mobHp && !idiotMsgActive(player.id)) { // action-bar HP of the mob you look at, unless it already shows its bar overhead
    const t = targetText(player, cfg.mobHp === 2);
    if (t) out.setActionBar(t);
  }
  const pg0 = pings.get(player.id);
  if (pg0?.giant && (menuOpen.has(player.id) || !cfg.giantMap)) pings.delete(player.id); // the giant map closed: so does its ping
  if (menuOpen.has(player.id)) { // a menu is open: the map leaves the screen at once and comes back when it closes
    if (shown.delete(player.id)) blank(out, cfg, player.id);
    return;
  }
  if (pingTick(player, cfg, tick, view, out)) return;

  const period = giant ? 30 : 10; // the Huge map reads many more blocks, so it refreshes less often (the minimap keeps 10)
  if ((tick + ph) % period !== 0 && lastMode.get(player.id) === mode && !idiotDirty(player.id)) return;
  lastMode.set(player.id, mode);

  if (menuOpen.has(player.id) || !(cfg.minimap || giant)) {
    // Map switched off or a menu is open: blank the HUD label once instead of leaving the last frame up.
    const code = CORNERS[cfg.mapCorner] ?? "TR";
    const c = menuOpen.has(player.id) ? { bar: "" } : compose("", player, tick, code);
    if (c.bar) { shown.add(player.id); try { send(out, player.id, `qolmap${code}${LETTER}${c.text}`, TITLE_OPTS, c.bar); } catch {} }
    else if (shown.delete(player.id)) blank(out, cfg, player.id);
    return;
  }
  shown.add(player.id);
  try {
    // giantLayer: null = automatic, a number = that layer is pinned (scanner of one layer), "surface" = the overworld map is pinned.
    const pin = giant && mode === "flat" ? cfg.giantLayer : null;
    let text;
    if (mode === "slice") text = renderSlice(player, cfg, view);
    else if (typeof pin === "number") text = renderLayer(player, cfg, pin, view, "Layer");
    else if (pin === "surface") text = renderTerrain(player, cfg, view);
    else text = pickView(player, cfg) === "sonar" ? renderSonar(player, cfg, tick, view) : renderTerrain(player, cfg, view);
    const code = CORNERS[cfg.mapCorner] ?? "TR";
    const c = compose(text, player, tick, code);
    send(out, player.id, `qolmap${code}${LETTER}${c.text}`, TITLE_OPTS, c.bar);
  } catch (e) { warnOnce("map", e); }
}
