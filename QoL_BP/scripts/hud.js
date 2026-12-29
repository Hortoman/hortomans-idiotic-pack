import { advancePlane, planeBusy } from "./map_work.js";
import { getCfg } from "./config.js";
import { CORNERS, renderMapHud, pickView, areaTop, miniView, contextLines, arrowIndex } from "./map.js";
import { renderSonarHud, renderLayer } from "./sonar.js";
import { heightRange } from "./sidemap.js";
import { renderSlice } from "./slice.js";
import { targetText } from "./hp.js";
import { warnOnce } from "./util.js";
import { flashStep } from "./screenfx.js";
import { baalStep } from "./baal.js";
import { eventBanner, eventBannerKind, eventTimerLeft } from "./events.js";
import { meterBar, idiotDirty, idiotFx, idiotFxLevel, idiotMsgActive } from "./idiot.js";
import { isZooBuilding } from "./zoo.js";

// Xaero-style HUD controller:
// - Title channel: "qolmap<CORNER><sizeCode><shapeCode>" + pure grid text (or "qolmapHRh" for centered Huge Map)
// - Subtitle channel: "qolbar<CORNER>" + coords/context pill (+ optional idiot meter & event timer)
//   plus zero-width colour-code tokens at the end:
//     faces:   §[0-9]§[a-e]
//     banners: §[fghijmnpqstw]§[a-e]
//     flash:   §u§[a-e]
//     baal:    §v§[a-e]
//     arrow:   §a§[0-9a-f]  (16-dir red center arrow, never collides with the above)
const ARROW_CODES = "0123456789abcdef";
const TITLE_OPTS = { fadeInDuration: 0, stayDuration: 45, fadeOutDuration: 0 };
const HUGE = { cols: 81, rows: 51, giant: true };

let phase = 0;
const fxLast = new Map();
const flLast = new Map();
const blLast = new Map();
const bnLast = new Map();
const arrowLast = new Map();
const lastTitle = new Map();
const lastDiag = new Map();
const phases = new Map();
const lastMode = new Map();
const shown = new Set();
const menuOpen = new Set();
const crouch = new Map();
const pings = new Map();

function composeBar(ctxText, player, tick, code, szCode = "0") {
  const parts = [];
  if (ctxText) parts.push(ctxText);
  try {
    const m = meterBar(player, tick);
    if (m) parts.push(m);
  } catch (e) { warnOnce("meter", e); }
  try {
    const t = getCfg(player).eventTimer === false ? -1 : eventTimerLeft(player.id);
    if (t >= 0) parts.push(`§8Next event §7${Math.floor(t / 1200)}:${String(Math.floor((t % 1200) / 20)).padStart(2, "0")}`);
  } catch (e) { warnOnce("timer-line", e); }
  if (!parts.length) return "";
  return `qolbar${code}${szCode}${parts.join("\n")}`;
}

function send(out, id, text, opts = TITLE_OPTS, bar = "", projection = lastDiag.get(id)?.projection) {
  lastTitle.set(id, { text, bar });
  const m = String(text ?? "").match(/^(qolmapOFF|qolmapHRh|qolmap[A-Z]{2}[cml][oq])/);
  lastDiag.set(id, {
    prefix: m ? m[1] : String(text ?? "").slice(0, 12),
    projection: text === "qolmapOFF" && !menuOpen.has(id) ? "Off" : projection,
    titleLen: String(text ?? "").length,
    barLen: String(bar ?? "").length,
    arrow: arrowLast.get(id) ?? -1,
    menuOpen: menuOpen.has(id),
    mode: lastMode.get(id) ?? "flat",
  });
  const f = fxLast.get(id) ?? -1;
  const bn = bnLast.get(id) ?? -1, fl = flLast.get(id) ?? -1, bl = blLast.get(id) ?? -1;
  const ar = arrowLast.get(id) ?? -1;
  out.setTitle(text, {
    ...opts,
    subtitle: `${bar}${bn >= 0 ? `\u00a7${"fghijmnpqstw"[eventBannerKind(id)] ?? "f"}\u00a7${"abcde"[bn]}` : ""}${bl >= 0 ? `\u00a7v\u00a7${"abcde"[bl]}` : ""}${fl >= 0 ? `\u00a7u\u00a7${"abcde"[fl]}` : ""}${f >= 0 ? `\u00a7${"0123456789"[Math.max(1, idiotFxLevel(id)) - 1]}\u00a7${"abcde"[f]}` : ""}${ar >= 0 ? `\u00a7a\u00a7${ARROW_CODES[ar]}` : ""}`,
  });
}

export function getHudDiag(id) {
  return lastDiag.get(id) ?? { prefix: "none", titleLen: 0, barLen: 0, arrow: -1, menuOpen: menuOpen.has(id), mode: lastMode.get(id) ?? "flat" };
}

export function hudForget(id) {
  blLast.delete(id); flLast.delete(id); bnLast.delete(id); fxLast.delete(id); arrowLast.delete(id);
  lastTitle.delete(id); lastDiag.delete(id); phases.delete(id); lastMode.delete(id); shown.delete(id);
  menuOpen.delete(id); crouch.delete(id); pings.delete(id);
}

export function setMenuOpen(id, on) {
  if (on) menuOpen.add(id);
  else { menuOpen.delete(id); lastMode.delete(id); }
}

function blank(out, cfg, id) {
  arrowLast.set(id, -1);
  try { send(out, id, `qolmapOFF`, { fadeInDuration: 0, stayDuration: 1, fadeOutDuration: 0 }, ""); } catch {}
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
    // The full sweep first surveys its ceiling cooperatively in pingTick.
    interval = giant ? 3 : 1;
  }
  pings.set(player.id, { layers, i: 0, next: tick, interval, giant: !!giant, minY, worldMax,
    dim: player.dimension.id, x: Math.floor(player.location.x), z: Math.floor(player.location.z) });
}

function mapPrefixAndShape(cfg, giant) {
  if (giant) return { prefix: "qolmapHRh", shape: "square", code: "TR" };
  const code = CORNERS[cfg.mapCorner ?? 1] ?? "TR";
  const view = miniView(cfg);
  const shapeCode = cfg.mapShape === 1 ? "q" : "o";
  const shape = cfg.mapShape === 1 ? "square" : "circle";
  return { prefix: `qolmap${code}${view.code}${shapeCode}`, shape, code };
}

function pingTick(player, cfg, tick, view, out) {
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
          if ((tick - pg.next) % 30 === 29) {
            const lt = lastTitle.get(player.id);
            if (lt) send(out, player.id, lt.text, TITLE_OPTS, lt.bar);
          }
          return true;
        }
        const top = Math.min(pg.worldMax - 1, (highest ?? Math.floor(player.location.y)) + 1);
        for (let y = top; y >= pg.minY; y--) pg.layers.push(y);
      }
      const y = pg.layers[pg.i];
      const { prefix, shape, code } = mapPrefixAndShape(cfg, pg.giant);
      const grid = renderLayer(player, cfg, y, view, "Ping", shape);
      if (grid === null) return true;
      pg.i++;
      const py = Math.floor(player.location.y);
      arrowLast.set(player.id, (y === py || y === py + 1) && (cfg.mapPointer ?? 2) >= 2 ? arrowIndex(player) : -1);
      const ctx = contextLines(player, cfg, `§bPing y${y}`, 0);
      const bar = composeBar(ctx, player, tick, pg.giant ? "HR" : code, pg.giant ? "h" : miniView(cfg).code);
      send(out, player.id, `${prefix}${grid}`, TITLE_OPTS, bar, "Ping");
    } catch (e) { warnOnce("ping", e); pings.delete(player.id); return false; }
    pg.next = tick + pg.interval;
    if (pg.i >= pg.layers.length) { pings.delete(player.id); lastMode.delete(player.id); }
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

  const fx = idiotFx(player, tick);
  const bn = eventBanner(player.id, tick), fl = flashStep(player.id, tick), bl = baalStep(player.id, tick);
  if (fx !== (fxLast.get(player.id) ?? -1) || bn !== (bnLast.get(player.id) ?? -1) || fl !== (flLast.get(player.id) ?? -1) || bl !== (blLast.get(player.id) ?? -1)) {
    blLast.set(player.id, bl);
    fxLast.set(player.id, fx);
    bnLast.set(player.id, bn);
    flLast.set(player.id, fl);
    if (!menuOpen.has(player.id)) {
      try {
        const lt = lastTitle.get(player.id);
        send(out, player.id, lt?.text ?? "qolmapOFF", TITLE_OPTS, lt?.bar ?? "");
      } catch {}
    }
  } else if (bl >= 0 && tick % 30 === 0 && !menuOpen.has(player.id)) {
    try {
      const lt = lastTitle.get(player.id);
      send(out, player.id, lt?.text ?? "qolmapOFF", TITLE_OPTS, lt?.bar ?? "");
    } catch {}
  }

  const cr = crouch.get(player.id) ?? { on: false, since: tick };
  if (player.isSneaking && !cr.on) { cr.on = true; cr.since = tick; pings.delete(player.id); }
  else if (!player.isSneaking && cr.on) {
    cr.on = false;
    try {
      if (cfg.sonarPing !== false && (cfg.minimap || giant) && !menuOpen.has(player.id) && tick - cr.since <= LONG_TICKS && cfg.giantLayer == null && pickView(player, cfg) === "sonar") {
        startPing(player, tick, tick - cr.since, giant);
      }
    } catch (e) { warnOnce("ping-start", e); }
  }
  crouch.set(player.id, cr);

  // Never overwrite Zoo build progress actionbar with Mob HP text.
  if (cfg.mobHp && !idiotMsgActive(player.id) && !isZooBuilding()) {
    const t = targetText(player, cfg.mobHp === 2);
    if (t) out.setActionBar(t);
  }

  const pg0 = pings.get(player.id);
  if (pg0 && menuOpen.has(player.id)) pings.delete(player.id);
  if (menuOpen.has(player.id)) {
    if (shown.delete(player.id)) blank(out, cfg, player.id);
    return;
  }
  if (pingTick(player, cfg, tick, view, out)) return;

  const period = giant ? 30 : 10;
  if ((tick + ph) % period !== 0 && lastMode.get(player.id) === mode && !idiotDirty(player.id)) {
    // Spend idle ticks on samples, not new title packets. Show cold progress
    // every five ticks, returning to normal cadence when the plane is warm.
    if (!(cfg.minimap || giant) || (tick + ph) % 5 !== 0) {
      if (cfg.minimap || giant) advancePlane(player.id);
      return;
    }
    if (!planeBusy(player.id)) return;
  }
  lastMode.set(player.id, mode);

  if (!(cfg.minimap || giant)) {
    arrowLast.set(player.id, -1);
    const bar = composeBar("", player, tick, "TR", "0");
    if (bar) {
      shown.add(player.id);
      try { send(out, player.id, "qolmapOFF", TITLE_OPTS, bar); } catch {}
    } else if (shown.delete(player.id)) {
      blank(out, cfg, player.id);
    }
    return;
  }

  shown.add(player.id);
  try {
    const pin = giant && mode === "flat" ? cfg.giantLayer : null;
    const isSlice = mode === "slice";
    const info = mapPrefixAndShape(cfg, giant);
    const shape = isSlice ? "square" : info.shape;
    const prefix = isSlice && !giant ? `qolmap${info.code}${miniView(cfg).code}q` : info.prefix;

    let res;
    if (isSlice) res = { gridText: renderSlice(player, cfg, view), hostiles: 0, modeLabel: "§6Slice" };
    else if (typeof pin === "number") {
      const grid = renderLayer(player, cfg, pin, view, "Layer", shape);
      if (grid === null) return;
      res = { gridText: grid, hostiles: 0, modeLabel: `§bLayer y${pin}` };
    }
    else if (pin === "surface") res = renderMapHud(player, cfg, view, shape);
    else res = pickView(player, cfg) === "sonar" ? renderSonarHud(player, cfg, tick, view, shape) : renderMapHud(player, cfg, view, shape);

    const showArrow = !isSlice && (cfg.mapPointer ?? 2) >= 2;
    arrowLast.set(player.id, showArrow ? arrowIndex(player) : -1);

    const ctx = contextLines(player, cfg, res.modeLabel, res.hostiles, res.detector);
    const bar = composeBar(ctx, player, tick, giant ? "HR" : info.code, giant ? "h" : miniView(cfg).code);
    send(out, player.id, `${prefix}${res.gridText}`, TITLE_OPTS, bar, res.projection ?? (isSlice ? "Slice" : typeof pin === "number" ? "Layer" : "Scanner"));
  } catch (e) { warnOnce("map", e); }
}
