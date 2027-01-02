import { advancePlane, planeBusy } from "./map_work.js";
import { getCfg } from "./config.js";
import { CORNERS, renderMapHud, pickView, areaTop, miniView, contextLines, rememberLand, arrowIndex, shapeName, otherPlayersInDim, surfaceView, FULL } from "./map.js";
import { resolveSurfaceEngine, sharpFor } from "./map_engines.js";
import { carding, renderCard, cardForget } from "./map_card.js";
import { renderSonarHud, renderLayer } from "./sonar.js";
import { stepDungeon, dungeonStale, renderDungeon, dungeonForget } from "./dungeon_map.js";
import { mobsForget } from "./mobs.js";
import { heightRange } from "./sidemap.js";
import { renderSlice } from "./slice.js";
import { targetText } from "./hp.js";
import { warnOnce } from "./util.js";
import { flashStep } from "./screenfx.js";
import { faceStep, idleStep } from "./overlays.js";
import { baalStep } from "./baal.js";
import { eventBanner, eventBannerKind, eventTimerLeft } from "./events.js";
import { poopLine } from "./bowels.js";
import { splats } from "./stink.js";
import { gloomSign } from "./gloom.js";
import { meterBar, idiotDirty, idiotFx, idiotFxLevel, idiotMsgActive } from "./idiot.js";
import { isZooBuilding } from "./zoo.js";
import { buttonCodes, buttonsForget, codeToken } from "./hud_buttons.js";
import { formForget } from "./forms.js";
import { panTick, panOf, panForget } from "./map_pan.js";
import { asksCreatures, signsForget } from "./map_signs.js";
import { waypointsForget } from "./waypoints.js";

// Hoisted with var so pack_diag.js can register safely even if zoo.js evaluates it before hud.js finishes.
var diagHudLine, diagHudForget;
export function registerDiagHud(lineFn, forgetFn) {
  diagHudLine = typeof lineFn === "function" ? lineFn : null;
  diagHudForget = typeof forgetFn === "function" ? forgetFn : null;
}

// Unified HUD controller (13 fixed-size panels total -> ~65% smaller HUD JSON):
// - Title channel: "qolmap<CORNER><sizeCode>" + pure grid text (or "qolmapHRh" for centered Huge Map)
// - Subtitle channel: "qolbar<CORNER><sizeCode>" + coords/context pill (+ optional idiot meter & event timer)
//   at its head the places of the signs over the map (map_signs.js): §d§0, digits behind a § each, §r
//   plus zero-width colour-code tokens at the end:
//     faces:   §[0-9]§[a-e]
//     banners: §[fghijmnpqstw]§[a-e], Mars and the cenote §[st]§[0-4]
//     flash:   §u§[a-e]
//     hands:   §k§[0-9a-f]§r§o§[0-9a-f]   (T48: number of the picture)   ·   face: §k§k§[a-d]
//     baal:    §v§[a-e]
//     arrow:   §a§[0-9a-f]  (16-dir red center arrow) · crosshair: §a§g (crisp reticle)
//     compass: §c§[0-9a-f]  (16-frame animated pixel-art pocket compass on a corner of the minimap)
//     shape:   §e§[0-2]     (0=circ, 1=hex, 2=sq backdrop & N/S hug)
//     bezel:   §b§[0-8]     (shape*3 + frameStyle; omitted on Borderless style 3; Huge uses 0..2)
//              §b§[a-e]     (how many steps of the zoom are lit) · §b§[f-h] a tap on the map, §e§[3-9] zoom, hide, bring back (hud_buttons.js, codeToken)
//     plate:   §h§[1-8]     (line count of the bottom-right readout, sizes its backdrop)
//     buttons: §d§[1-7]     (which HUD buttons show and which key each presses, see hud_buttons.js) · §d§c compass on the map button
//              §d§d mount, §d§e zoo: the sign of the third button
const JADE_MARK = "\u00a7q\u00a7j\u00a7r"; // zero-width; hud_screen.json moves lines that start with it to the top-center pill
const JADE_CLEAR = "\u00a7q\u00a7j\u00a7j"; // non-empty zero-width clear so Android spawns/replaces the factory cleanly; begins like the mark, so that one question hides both below
const ARROW_CODES = "0123456789abcdefg";
const CROSS_ARROW = 16;                 // the crosshair: the middle of the picture is not the player
const TITLE_OPTS = { fadeInDuration: 0, stayDuration: 45, fadeOutDuration: 0 };
const HUGE = FULL;

const fxLast = new Map();
const flLast = new Map();
const blLast = new Map();
const bnLast = new Map();
const arrowLast = new Map();
const compassLast = new Map();
const shapeLast = new Map();
const bezelLast = new Map();
const hudBtnLast = new Map();
const signsLast = new Map();             // belongs to the land on the screen: both change in the same title
const perfWin = new Map();
const engineLast = new Map();
const lastPos = new Map();
const lastGridTick = new Map();
const lastRotTick = new Map();
const lastCtxBase = new Map();
const lastTitle = new Map();
const handLast = new Map(), faceLast = new Map(), splatLast = new Map();
const lastDiag = new Map();
const lastMode = new Map();
const shown = new Set();
const panDue = new Set(), awayLast = new Map();   // the map was moved and is not drawn yet; whether it lay over the player when drawn
const menuOpen = new Set();
const crouch = new Map();
const pings = new Map();
const jadeLast = new Map();

const withNote = (ctx, cfg, note) => (note && cfg.mapContext !== false ? `${ctx}\n${note}` : ctx);

function composeBar(ctxText, player, tick, code, szCode = "0") {
  const parts = [];
  if (ctxText) parts.push(ctxText);
  // While the centered Full Map (HR) is open, keep its readout compact so it stays clear of the vanilla bottom actionbar.
  if (code !== "HR") {
    try {
      const m = meterBar(player, tick);
      if (m) parts.push(m);
    } catch (e) { warnOnce("meter", e); }
    try {
      const m = poopLine(player, tick);
      if (m) parts.push(m);
    } catch (e) { warnOnce("poop-meter", e); }
    try {
      const t = getCfg(player).eventTimer === false ? -1 : eventTimerLeft(player.id);
      if (t >= 0) parts.push(`§7Event §e${Math.floor(t / 1200)}:${String(Math.floor((t % 1200) / 20)).padStart(2, "0")}`);
    } catch (e) { warnOnce("timer-line", e); }
  }
  try {
    const diag = diagHudLine?.(player);
    if (diag) parts.push(diag);
  } catch (e) { warnOnce("diag-hud", e); }
  if (!parts.length) return "";
  return `qolbar${code}${szCode}${parts.join("\n")}`;
}

function send(out, id, tick, text, opts = TITLE_OPTS, bar = "", projection = lastDiag.get(id)?.projection) {
  const isHuge = typeof text === "string" && text.startsWith("qolmapHRh");
  const f = isHuge ? -1 : (fxLast.get(id) ?? -1);
  const bn = bnLast.get(id) ?? -1, fl = flLast.get(id) ?? -1, bl = blLast.get(id) ?? -1;
  const hd = handLast.get(id) ?? -1, fc = faceLast.get(id) ?? -1;
  const ar = arrowLast.get(id) ?? -1;
  const cp = compassLast.get(id) ?? -1;
  const sh = shapeLast.get(id) ?? -1;
  const bz = bezelLast.get(id) ?? -1;
  const hb = hudBtnLast.get(id) ?? "";
  const plate = bar.startsWith("qolbarTR") ? Math.min(8, bar.split("\n").length) : 0;
  const subtitle =
    `${text.startsWith("qolmapOFF") ? "" : signsLast.get(id) ?? ""}${bar}` +
    `${bn >= 0 ? `\u00a7r\u00a7${"fghijmnpqstwst"[eventBannerKind(id)] ?? "f"}\u00a7${(eventBannerKind(id) > 11 ? "01234" : "abcde")[bn]}` : ""}` +
    `${bl >= 0 ? `\u00a7r\u00a7v\u00a7${"abcde"[bl]}` : ""}` +
    `${fl >= 0 ? `\u00a7r\u00a7u\u00a7${"abcde"[fl]}` : ""}` +
    `${hd >= 0 ? `\u00a7r\u00a7k\u00a7${ARROW_CODES[hd >> 4]}\u00a7r\u00a7o\u00a7${ARROW_CODES[hd & 15]}` : ""}` +
    `${fc >= 0 ? `\u00a7r\u00a7k\u00a7k\u00a7${"abcd"[fc]}` : ""}` +
    [...(splatLast.get(id) ?? "")].map((c) => `\u00a7r\u00a7n\u00a7${c}`).join("") +
    `${f >= 0 ? `\u00a7r\u00a7${"0123456789"[Math.max(1, idiotFxLevel(id)) - 1]}\u00a7${"abcde"[f]}` : ""}` +
    `${ar >= 0 ? `\u00a7r\u00a7a\u00a7${ARROW_CODES[ar]}` : ""}` +
    `${cp >= 0 ? `\u00a7r\u00a7c\u00a7${ARROW_CODES[cp]}` : ""}` +
    `${sh >= 0 ? `\u00a7r\u00a7e\u00a7${sh}` : ""}` +
    `${bz >= 0 ? `\u00a7r\u00a7b\u00a7${bz}` : ""}` +
    `${plate ? `\u00a7r\u00a7h\u00a7${plate}` : ""}` +
    [...hb].map(codeToken).join("");
  const prev = lastTitle.get(id);
  // Compare the wire payload, not just the grid: all animation tokens live
  // in the subtitle. Short-lived blanks must never suppress a normal title.
  if (opts === TITLE_OPTS && prev?.persistent && tick - prev.tick < 30 &&
      prev.text === text && prev.subtitle === subtitle) return;
  out.setTitle(text, { ...opts, subtitle });
  lastTitle.set(id, { text, bar, subtitle, tick, persistent: opts === TITLE_OPTS });
  lastDiag.set(id, {
    prefix: text.slice(0, 9),
    projection: text.startsWith("qolmapOFF") && !menuOpen.has(id) ? "Off" : projection,
    titleLen: text.length,
    barLen: bar.length,
    signLen: (signsLast.get(id) ?? "").length,
    arrow: arrowLast.get(id) ?? -1,
    compass: compassLast.get(id) ?? -1,
    shape: shapeLast.get(id) ?? -1,
    bezel: bezelLast.get(id) ?? -1,
    hudBtn: !!hudBtnLast.get(id),
    buttons: hudBtnLast.get(id) ?? "",
    engine: engineLast.get(id) ?? "relief",
    menuOpen: menuOpen.has(id),
    mode: lastMode.get(id) ?? "flat",
    perf: perfSummary(id),
  });
}

function recordPerf(id, ms) {
  let w = perfWin.get(id);
  if (!w) { w = { samples: [], max: 0, slow10: 0, slow20: 0, frames: 0 }; perfWin.set(id, w); }
  w.frames++;
  if (ms > w.max) w.max = ms;
  if (ms >= 10) w.slow10++;
  if (ms >= 20) w.slow20++;
  w.samples.push(ms);
  if (w.samples.length > 30) w.samples.shift();
}

function perfSummary(id) {
  const w = perfWin.get(id);
  if (!w || !w.samples.length) return { lastMs: 0, avgMs: 0, p95Ms: 0, maxMs: 0, frames: 0, slow10: 0, slow20: 0, pace: pace(id) };
  const s = w.samples;
  const lastMs = s[s.length - 1];
  const avgMs = Math.round((s.reduce((a, b) => a + b, 0) / s.length) * 10) / 10;
  const sorted = [...s].sort((a, b) => a - b);
  const p95Ms = sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * 0.95))];
  return { lastMs, avgMs, p95Ms, maxMs: w.max, frames: w.frames, slow10: w.slow10, slow20: w.slow20, pace: pace(id) };
}

export function getHudDiag(id) {
  const base = lastDiag.get(id);
  return base ? { ...base, perf: perfSummary(id) } : {
    prefix: "none", titleLen: 0, barLen: 0, arrow: -1, compass: -1, shape: -1, bezel: -1, hudBtn: false,
    engine: "relief", menuOpen: menuOpen.has(id), mode: lastMode.get(id) ?? "flat",
    perf: perfSummary(id),
  };
}

export function hudForget(id) {
  handLast.delete(id); faceLast.delete(id); splatLast.delete(id); blLast.delete(id); flLast.delete(id); bnLast.delete(id); fxLast.delete(id);
  arrowLast.delete(id); compassLast.delete(id); shapeLast.delete(id); bezelLast.delete(id); hudBtnLast.delete(id); engineLast.delete(id);
  signsLast.delete(id); signsForget(id); cardForget(id); waypointsForget(id);
  lastPos.delete(id); lastGridTick.delete(id); lastRotTick.delete(id); lastCtxBase.delete(id);
  lastTitle.delete(id); lastDiag.delete(id); lastMode.delete(id); shown.delete(id);
  menuOpen.delete(id); crouch.delete(id); pings.delete(id); jadeLast.delete(id); costs.delete(id); perfWin.delete(id);
  mobsForget(id); panForget(id); panDue.delete(id); awayLast.delete(id); dungeonForget(id); buttonsForget(id); formForget(id);
  diagHudForget?.(id);
}

/** Something on the map changed by a button: it is drawn again at the next turn, not when its rest is over. */
export const mapDue = (id) => { panDue.add(id); };
export const isMenuOpen = (id) => menuOpen.has(id);
export function setMenuOpen(id, on) {
  if (on) menuOpen.add(id);
  else { menuOpen.delete(id); lastMode.delete(id); }
}

function clearMapTokens(id) {
  arrowLast.set(id, -1);
  compassLast.set(id, -1);
  shapeLast.set(id, -1);
  bezelLast.set(id, -1);
}

function pointerTokenIdx(cfg, isSlice, curArrow) {
  if (isSlice) return -1;
  const m = cfg.mapPointer ?? 2;
  return m >= 2 || curArrow === CROSS_ARROW ? curArrow : m === 1 ? 16 : -1;
}

function setMapTokens(id, cfg, giant, isSlice, shapeIdx, curArrow) {
  const showCompass = !giant && cfg.mapCompass !== false;
  const style = cfg.mapFrameStyle ?? 0;
  arrowLast.set(id, pointerTokenIdx(cfg, isSlice, curArrow));
  compassLast.set(id, showCompass ? curArrow : -1);
  shapeLast.set(id, giant ? -1 : shapeIdx);
  bezelLast.set(id, style >= 3 ? -1 : (giant ? style : shapeIdx * 3 + style));
}

function blank(out, tick, id) {
  clearMapTokens(id);
  signsLast.delete(id);
  hudBtnLast.set(id, "");
  jadeLast.delete(id);
  try { send(out, id, tick, "qolmapOFF", { fadeInDuration: 0, stayDuration: 1, fadeOutDuration: 0 }, ""); } catch {}
}

// ---- Sonar ping
const NEAR_RANGE = 12;
const NEAR_FRAMES_TICKS = 60;
const TAP_TICKS = 10;
const LONG_TICKS = 40;

function startPing(player, tick, held, giant) {
  const [minY, worldMax] = heightRange(player.dimension);
  const py = Math.floor(player.location.y);
  const layers = [];
  let interval = 1;
  if (held <= TAP_TICKS) {
    const top = Math.min(worldMax - 1, py + NEAR_RANGE), bottom = Math.max(minY, py - NEAR_RANGE);
    for (let y = top; y >= bottom; y--) layers.push(y);
    interval = Math.max(1, Math.round(NEAR_FRAMES_TICKS / layers.length));
  } else {
    interval = giant ? 3 : 1;
  }
  pings.set(player.id, { layers, i: 0, next: tick, interval, giant: !!giant, minY, worldMax,
    dim: player.dimension.id, x: Math.floor(player.location.x), z: Math.floor(player.location.z) });
}

function mapPrefixAndShape(cfg, giant) {
  if (giant) return { prefix: "qolmapHRh", shape: "square", shapeIdx: 2, code: "TR" };
  const code = CORNERS[cfg.mapCorner ?? 1] ?? "TR";
  const view = miniView(cfg);
  const s = cfg.mapShape ?? 0;
  return { prefix: `qolmap${code}${view.code}`, shape: shapeName(s), shapeIdx: s, code };
}

function pingTick(player, cfg, tick, view, out, roster) {
  const pg = pings.get(player.id);
  if (!pg) return false;
  if (player.isSneaking || pg.dim !== player.dimension.id || pg.giant !== !!cfg.giantMap ||
      !(cfg.minimap || cfg.giantMap) || cfg.sonarPing === false ||
      pg.x !== Math.floor(player.location.x) || pg.z !== Math.floor(player.location.z)) {
    pings.delete(player.id);
    lastMode.delete(player.id);
    return false;
  }
  if (tick >= pg.next) {
    try {
      if (!pg.layers.length) {
        const highest = areaTop(player, view.cols, view.rows, pg.minY);
        if (highest === null) {
          if (tick - (lastTitle.get(player.id)?.tick ?? tick) >= 30) {
            const lt = lastTitle.get(player.id);
            if (lt) send(out, player.id, tick, lt.text, TITLE_OPTS, lt.bar);
          }
          return true;
        }
        const top = Math.min(pg.worldMax - 1, (highest ?? Math.floor(player.location.y)) + 1);
        for (let y = top; y >= pg.minY; y--) pg.layers.push(y);
      }
      const y = pg.layers[pg.i];
      const { prefix, shape, shapeIdx, code } = mapPrefixAndShape(cfg, pg.giant);
      const grid = renderLayer(player, cfg, y, view, "Ping", shape);
      if (grid === null) return true;
      pg.i++;
      signsLast.delete(player.id);
      const py = Math.floor(player.location.y);
      const curArrow = arrowIndex(player);
      const showPtr = (y === py || y === py + 1) && (cfg.mapPointer ?? 2) >= 1;
      setMapTokens(player.id, cfg, pg.giant, !showPtr && !pg.giant && (cfg.mapCompass === false), shapeIdx, curArrow);
      if (!showPtr) arrowLast.set(player.id, -1);
      if (!pg.giant && cfg.mapCompass !== false) compassLast.set(player.id, curArrow);
      const ctx = contextLines(player, cfg, `§bPing y${y}`, 0, null, roster && otherPlayersInDim(player, roster));
      const bar = composeBar(ctx, player, tick, pg.giant ? "HR" : code, pg.giant ? "h" : miniView(cfg).code);
      send(out, player.id, tick, `${prefix}${grid}`, TITLE_OPTS, bar, "Ping");
      lastGridTick.set(player.id, tick);
      lastRotTick.set(player.id, tick);
    } catch (e) { warnOnce("ping", e); pings.delete(player.id); return false; }
    pg.next = tick + pg.interval;
    if (pg.i >= pg.layers.length) { pings.delete(player.id); lastMode.delete(player.id); }
  }
  return true;
}

// Redraw as often as this device can afford while you walk: every 2 ticks, or 3 to 4 when a picture is expensive.
// The cheaper of the last two decides, so one garbage collection does not slow the map down.
const costs = new Map();
function pace(id) {
  const c = costs.get(id);
  const ms = c ? Math.min(c.last, c.before) : 0;
  return ms < 10 ? 2 : ms < 20 ? 3 : 4;
}

export function hudTick(player, tick, roster) {
  const id = player.id;
  const effect = effectStep(player, tick);
  drawTick(player, tick, roster);
  const cfg = getCfg(player);
  if ((cfg.minimap || cfg.giantMap) && !menuOpen.has(id)) { try { rememberLand(player, cfg); } catch (e) { warnOnce("map-memory", e); } }
  // Only the last title of a tick is ever shown, so an effect rides on the map's own title and pays for one only without it.
  if (effect && lastTitle.get(id)?.tick !== tick) {
    try {
      const lt = lastTitle.get(id);
      send(player.onScreenDisplay, id, tick, lt?.text ?? "qolmapOFF", TITLE_OPTS, lt?.bar ?? "");
    } catch {}
  }
}

// Faces, banners, flash and Baal live in subtitle tokens. True when the screen needs them sent.
function effectStep(player, tick) {
  const id = player.id;
  const fx = idiotFx(player, tick);
  const bn = eventBanner(id, tick), fl = flashStep(id, tick), bl = baalStep(id, tick);
  const hd = idleStep(player, tick, !menuOpen.has(id) && !getCfg(player).giantMap && bn < 0 && fl < 0 && bl < 0), fc = faceStep(id, tick);
  const prevBn = bnLast.get(id) ?? -1, sp = splats(id).join("") + gloomSign(id);
  if (sp !== (splatLast.get(id) ?? "") || fx !== (fxLast.get(id) ?? -1) || bn !== prevBn || fl !== (flLast.get(id) ?? -1) || bl !== (blLast.get(id) ?? -1) || hd !== (handLast.get(id) ?? -1) || fc !== (faceLast.get(id) ?? -1)) {
    if (prevBn < 0 && bn >= 0 && getCfg(player).jadeHud !== false && jadeLast.get(id)?.text?.startsWith(JADE_MARK)) {
      try { player.onScreenDisplay.setActionBar(JADE_CLEAR); } catch {}
      jadeLast.delete(id);
    }
    blLast.set(id, bl);
    fxLast.set(id, fx);
    bnLast.set(id, bn);
    flLast.set(id, fl);
    handLast.set(id, hd);
    faceLast.set(id, fc);
    splatLast.set(id, sp);
    return !menuOpen.has(id);
  }
  return bl >= 0 && tick - (lastTitle.get(id)?.tick ?? -999) >= 30 && !menuOpen.has(id);
}

function drawTick(player, tick, roster) {
  const id = player.id;
  const cfg = getCfg(player);
  const giant = !!cfg.giantMap;
  const isSlice = cfg.mapSlice !== false && player.isSneaking;
  // A dungeon with a plan has its own map, as long as the player leaves the choice of the view to the pack.
  let dun = null;
  try { dun = stepDungeon(player, tick); } catch (e) { warnOnce("dungeon-step", e); }
  const auto = (cfg.mapView ?? 0) === 0, planned = !!dun?.on && auto && !(giant && !isSlice && cfg.giantLayer != null);
  const mode = planned ? (isSlice ? "dungeon-cut" : "dungeon") : isSlice ? "slice" : "flat";
  const surface = (giant || !!cfg.minimap) && mode === "flat" && (giant && cfg.giantLayer != null ? cfg.giantLayer === "surface" : pickView(player, cfg) !== "sonar");
  // Dragging moves the Full Map where it shows the surface from above; a storey, a layer and the cave view stay over the player.
  let panned = false;
  if (!menuOpen.has(id)) try { panned = panTick(player, cfg, surfaceView(cfg, HUGE), giant, surface && cfg.mapDrag !== false); } catch (e) { warnOnce("map-pan", e); }
  const away = giant && !!panOf(id);
  const still = isSlice || (planned && giant);   // the player is not in the middle of the picture, or it does not turn with them
  const view = giant ? HUGE : miniView(cfg);
  const out = player.onScreenDisplay;

  const cr = crouch.get(id) ?? { on: false, since: tick };
  if (player.isSneaking && !cr.on) { cr.on = true; cr.since = tick; pings.delete(id); }
  else if (!player.isSneaking && cr.on) {
    cr.on = false;
    try {
      if (!planned && cfg.sonarPing !== false && (cfg.minimap || giant) && !menuOpen.has(id) && tick - cr.since <= LONG_TICKS && cfg.giantLayer == null && pickView(player, cfg) === "sonar") {
        startPing(player, tick, tick - cr.since, giant);
      }
    } catch (e) { warnOnce("ping-start", e); }
  }
  crouch.set(id, cr);

  // Never overwrite Zoo build progress actionbar with Mob HP text, or stack Jade pill under event banners.
  // The line stays up for seconds, so looking for a target every second tick is enough.
  const bannerActive = (bnLast.get(id) ?? -1) >= 0;
  if (cfg.mobHp && (tick & 1) === 0 && !idiotMsgActive(id) && !isZooBuilding() && !bannerActive) {
    const t = targetText(player, cfg.mobHp === 2);
    const prev = jadeLast.get(id);
    if (t) {
      const payload = cfg.jadeHud !== false && !giant ? `${JADE_MARK}${t}` : t;
      if (!prev || prev.text !== payload || tick - prev.tick >= 20) {
        out.setActionBar(payload);
        jadeLast.set(id, { text: payload, tick });
      }
    } else if (prev) {
      out.setActionBar(JADE_CLEAR);
      jadeLast.delete(id);
    }
  }

  const pg0 = pings.get(id);
  if (pg0 && (planned || menuOpen.has(id))) pings.delete(id);
  if (menuOpen.has(id)) {
    if (shown.delete(id)) blank(out, tick, id);
    return;
  }
  const wantHudBtn = buttonCodes(player, { mini: !!cfg.minimap && !giant, giant, compass: !giant && cfg.mapCompass !== false, zoomable: surface, away, pins: !planned && !isSlice && typeof cfg.giantLayer !== "number" });
  const buttonsChanged = (hudBtnLast.get(id) ?? "") !== wantHudBtn;
  hudBtnLast.set(id, wantHudBtn);
  if (pingTick(player, cfg, tick, view, out, roster)) return;

  if (!(cfg.minimap || giant)) {
    lastMode.set(id, mode);
    if (shapeLast.get(id) !== -1 || arrowLast.get(id) !== -1 || bezelLast.get(id) !== -1) clearMapTokens(id);
    // Hidden by himself: the compass stays, small, and brings the map back (hud_buttons.js sends its code with the button's).
    if (!/[EFG]/.test(wantHudBtn) || !/c/.test(wantHudBtn)) compassLast.set(id, -1);
    else if (tick % 2 === 0 || (compassLast.get(id) ?? -1) < 0) compassLast.set(id, arrowIndex(player));
    const bar = composeBar("", player, tick, "TR", "0");
    if (bar || wantHudBtn) {
      shown.add(id);
      try { send(out, id, tick, `qolmapOFF${/[EFG]/.test(wantHudBtn) ? CORNERS[cfg.mapCorner ?? 1] ?? "TR" : ""}`, TITLE_OPTS, bar); } catch {}
    } else if (shown.delete(id)) {
      blank(out, tick, id);
    }
    return;
  }

  // Dual-speed responsive scheduler:
  //   Priority 1: live full map update within 2 ticks of moving, 4 ticks while filling cold tiles, or 15/30 ticks stationary.
  //   Priority 2: zero-read arrow + animated compass + facing update within 2 ticks of turning!
  const loc = player.location;
  const px = Math.floor(loc.x), py = Math.floor(loc.y), pz = Math.floor(loc.z);
  const dimId = player.dimension?.id ?? "";
  const lp = lastPos.get(id);
  const moved = !lp || lp.x !== px || lp.z !== pz || lp.dim !== dimId || Math.abs(lp.y - py) >= 2;
  const curArrow = away ? CROSS_ARROW : arrowIndex(player);
  const prevGrid = lastGridTick.get(id) ?? -999;
  const prevRot = lastRotTick.get(id) ?? -999;
  const activeShapeIdx = isSlice || giant ? 2 : (cfg.mapShape ?? 0);
  const activeStyle = cfg.mapFrameStyle ?? 0;
  const resolvedEng = resolveSurfaceEngine(cfg, dimId);
  const activeEngine = `${resolvedEng.id}:${resolvedEng.tilted ? "3" : "2"}${sharpFor(cfg) ? "~" : ""}`;
  const wantBezel = activeStyle >= 3 ? -1 : (giant ? activeStyle : activeShapeIdx * 3 + activeStyle);
  const visualChanged = (shapeLast.get(id) ?? -1) !== (giant ? -1 : activeShapeIdx) ||
    (bezelLast.get(id) ?? -1) !== wantBezel ||
    (engineLast.get(id) ?? "") !== activeEngine ||
    ((compassLast.get(id) ?? -1) >= 0) !== (!giant && cfg.mapCompass !== false);
  const wantArrow = pointerTokenIdx(cfg, still, curArrow);
  const wantCompass = !giant && cfg.mapCompass !== false ? curArrow : -1;
  const turned = wantArrow !== (arrowLast.get(id) ?? -1) || wantCompass !== (compassLast.get(id) ?? -1);

  if (panned) panDue.add(id);
  const modeChanged = lastMode.get(id) !== mode;
  const dirtyIdiot = idiotDirty(id);
  const rotationDue = turned && tick - prevRot >= 2;
  const needFull = modeChanged || visualChanged || awayLast.get(id) !== away ||
    ((moved || panned || panDue.has(id) || (planned && dungeonStale(player, giant && !isSlice))) && tick - prevGrid >= pace(id)) ||
    (!rotationDue && ((planeBusy(id) && tick - prevGrid >= 4) ||
      tick - prevGrid >= (giant ? 30 : 15)));

  if (!needFull) {
    const lt = lastTitle.get(id);
    if ((dirtyIdiot || rotationDue || buttonsChanged) && lt) {
      const info = mapPrefixAndShape(cfg, giant);
      const ctxBase = lastCtxBase.get(id) ?? { modeLabel: "", hostiles: 0, detector: null };
      setMapTokens(id, cfg, giant, still, activeShapeIdx, curArrow);
      const ctx = withNote(contextLines(player, cfg, ctxBase.modeLabel, ctxBase.hostiles, ctxBase.detector, roster && otherPlayersInDim(player, roster)), cfg, ctxBase.note);
      const bar = composeBar(ctx, player, tick, giant ? "HR" : info.code, giant ? "h" : miniView(cfg).code);
      try {
        send(out, id, tick, lt.text, TITLE_OPTS, bar);
        if (turned) lastRotTick.set(id, tick);
      } catch (e) { warnOnce("map-rot", e); }
    } else {
      advancePlane(id);
      // A late subtitle change can shift the keepalive off the grid cadence.
      if (lt?.persistent && tick - lt.tick >= 30) {
        try { send(out, id, tick, lt.text, TITLE_OPTS, lt.bar); } catch {}
      }
    }
    return;
  }

  lastMode.set(id, mode);
  panDue.delete(id); awayLast.set(id, away);
  shown.add(id);
  const began = Date.now();
  try {
    const info = mapPrefixAndShape(cfg, giant);
    const pin = giant && mode === "flat" ? cfg.giantLayer : null;
    const shape = isSlice ? "square" : info.shape;

    const needCount = cfg.mapContext !== false;
    const radar = !isSlice && typeof pin !== "number" && (cfg.mapEntityStyle ?? (cfg.mapEntities === false ? 0 : 1)) > 0;
    const others = needCount || radar || asksCreatures(cfg) ? otherPlayersInDim(player, roster) : undefined;
    let res;
    if (giant && carding(id, tick)) res = renderCard();
    else if (planned) res = renderDungeon(player, cfg, view, giant ? "square" : shape, others, needCount, isSlice ? "cut" : giant ? "sheet" : "storey");
    else if (isSlice) res = { gridText: renderSlice(player, cfg, view), hostiles: 0, modeLabel: "§6Slice" };
    else if (typeof pin === "number") {
      const grid = renderLayer(player, cfg, pin, view, "Layer", shape);
      if (grid === null) return;
      res = { gridText: grid, hostiles: 0, modeLabel: `§bLayer y${pin}` };
    } else if (pin !== "surface" && pickView(player, cfg) === "sonar" && !(dun?.door && auto)) {   // on a doorstep the plan is one step away: no third picture in between
      res = renderSonarHud(player, cfg, tick, view, shape, others, needCount);
    } else {
      res = renderMapHud(player, cfg, view, shape, others, needCount);
    }

    setMapTokens(id, cfg, giant, still, activeShapeIdx, curArrow);
    signsLast.set(id, res.signs ?? "");
    engineLast.set(id, activeEngine);
    lastPos.set(id, { x: px, y: py, z: pz, dim: dimId });
    lastGridTick.set(id, tick);
    lastRotTick.set(id, tick);
    lastCtxBase.set(id, { modeLabel: res.modeLabel, hostiles: res.hostiles, detector: res.detector, note: res.note });

    const ctx = withNote(contextLines(player, cfg, res.modeLabel, res.hostiles, res.detector, others), cfg, res.note);
    const bar = composeBar(ctx, player, tick, giant ? "HR" : info.code, giant ? "h" : miniView(cfg).code);
    const dt = Date.now() - began;
    recordPerf(id, dt);
    costs.set(id, { last: dt, before: costs.get(id)?.last ?? 0 });
    send(out, id, tick, `${info.prefix}${res.sharp ? "~" : ""}${res.gridText}`, TITLE_OPTS, bar, res.projection ?? (isSlice ? "Slice" : typeof pin === "number" ? "Layer" : "Scanner"));
  } catch (e) { warnOnce("map", e); }
}
