// Pack-wide diagnostics (HUD/minimap/idiot meter, Overworld spawns, Zoo snapshot, recent warnings).
// Zero world.* access at import time so load_test.mjs passes.
import { world, system } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { getCfg, saveCfg } from "./config.js";
import { startCheck } from "./map_signs.js";
import { startCard } from "./map_card.js";
import { getHudDiag, setMenuOpen, registerDiagHud } from "./hud.js";
import { pressCounts } from "./hud_buttons.js";
import { mapCacheSize, projectionMode } from "./map.js";
import { resolveSurfaceEngine } from "./map_engines.js";
import { strideOf } from "./map_zoom.js";
import { idiotScore } from "./idiot.js";
import { getSpawnCfg, spawnStats, nearbyEcosystem, countVanillaAnimals, tryAmbientSpawn, SPAWN_RATES } from "./spawns.js";
import { getLastDiag, showActions, showWithRetry } from "./zoo_diag.js";
import { qrPayload, qrText } from "./diag_qr.js";
import { loadedMobs, rulerReset, rulerSummary } from "./ruler.js";
import { device, deviceLine, labLines, labQrPayload, lastTest, testFromAnywhere } from "./zoo_lab.js";
import { getRecentWarnings, warnOnce } from "./util.js";
import { probeUiCaps } from "./ddui_probe.js";

export const PACK_VERSION = "2.115.101";
const MAX_JSON = 3800;
const HUD_LINE_TICKS = 10;
const SHAPE_LABELS = ["Round", "Hex", "Square"];
const FRAME_LABELS = ["White HUD", "Iron & Brass", "Tactical Cyan", "Borderless"];

export function collectPackDiag(player) {
  const cfg = player ? getCfg(player) : {};
  const live = player ? getHudDiag(player.id) : null;
  const sc = getSpawnCfg();
  const rep = player ? nearbyEcosystem(player, 64) : { byFamily: {}, wild: 0, protected: 0 };
  const loc = player?.location ?? { x: 0, y: 0, z: 0 };
  let mode = "", diff = "";
  try { mode = String(player?.getGameMode?.() ?? ""); } catch {}
  try { diff = String(world.getDifficulty?.() ?? ""); } catch {}

  return {
    v: 2,
    pack: PACK_VERSION,
    tick: system.currentTick ?? 0,
    player: {
      dim: player?.dimension?.id ?? "",
      x: Math.floor(loc.x ?? 0),
      y: Math.floor(loc.y ?? 0),
      z: Math.floor(loc.z ?? 0),
      mode,
      diff,
    },
    hud: {
      minimap: !!cfg.minimap,
      corner: cfg.mapCorner ?? 1,
      shape: SHAPE_LABELS[cfg.mapShape ?? 0] ?? "Round",
      frameStyle: FRAME_LABELS[cfg.mapFrameStyle ?? 0] ?? "White HUD",
      edgeTrack: cfg.mapEdgeTrack !== false,
      compass: cfg.mapCompass !== false,
      hudButton: cfg.hudButton !== false,
      jadeHud: cfg.jadeHud !== false,
      keys: player ? pressCounts(player.id) : { nine: 0, map: 0, quick: 0 },
      size: cfg.mapSize ?? 0,
      zoom: strideOf(cfg),
      engine: resolveSurfaceEngine(cfg, player?.dimension?.id).id,
      projection: !cfg.minimap && !cfg.giantMap ? "Off" : live?.projection && live.projection !== "Off" ? live.projection :
        (cfg.mapView === 2 ? "Scanner" : projectionMode(cfg, cfg.giantMap, player?.dimension?.id)),
      cache: mapCacheSize(),
      entStyle: cfg.mapEntityStyle ?? 1,
      ptr: cfg.mapPointer ?? 2,
      idiotOn: cfg.idiotMeter !== false,
      idiotScore: player ? Math.floor(idiotScore(player.id)) : 0,
      timer: cfg.eventTimer !== false,
      perf: live?.perf ?? { lastMs: 0, avgMs: 0, p95Ms: 0, maxMs: 0, frames: 0, slow10: 0, slow20: 0, pace: 2 },
      live,
    },
    uiCaps: probeUiCaps(),
    spawns: {
      enabled: sc.enabled,
      rate: sc.rate,
      rateName: SPAWN_RATES[sc.rate] ?? "Normal (100%)",
      off: Object.keys(sc.off),
      stats: { ...spawnStats },
      nearby: rep.byFamily,
      wild: rep.wild,
      prot: rep.protected,
      vanillaAnimals: player ? countVanillaAnimals(player, 64) : 0,
    },
    zoo: getLastDiag(),
    loop: { ...rulerSummary(), mobs: player ? loadedMobs(player) : { all: 0, near: 0 } },
    warns: getRecentWarnings(),
  };
}

export function formatPackDiagJson(player) {
  try {
    const d = collectPackDiag(player);
    let raw = JSON.stringify(d);
    if (raw.length <= MAX_JSON) return raw;
    const slim = {
      ...d,
      zoo: { ok: d.zoo?.ok, stage: d.zoo?.stage, reason: d.zoo?.reason, errs: (d.zoo?.errs ?? []).slice(0, 3) },
      warns: (d.warns ?? []).slice(-6),
    };
    raw = JSON.stringify(slim);
    return raw.length <= MAX_JSON ? raw : raw.slice(0, MAX_JSON);
  } catch (e) {
    return JSON.stringify({ v: 2, pack: PACK_VERSION, ok: false, err: String(e?.message ?? e).slice(0, 120) });
  }
}

export function formatPackDiagSummary(player) {
  const d = collectPackDiag(player);
  const h = d.hud;
  const s = d.spawns;
  const z = d.zoo ?? {};
  const lines = [
    `§f§lPack:§r §7v${d.pack}  ·  ${d.player.dim} (${d.player.x}, ${d.player.y}, ${d.player.z})`,
    `§f§lHUD:§r ${h.minimap ? "§aON" : "§cOFF"} §7c=${h.corner} sh=${h.shape} fr=${h.frameStyle} sz=${h.size} z=${h.zoom}x eng=${h.engine} ${h.projection} cache=${h.cache} · ${h.live?.prefix ?? "none"} · Idiot=${h.idiotOn ? h.idiotScore : "off"}`,
    `§f§lPerf:§r §7last=${h.perf.lastMs}ms avg=${h.perf.avgMs}ms p95=${h.perf.p95Ms}ms max=${h.perf.maxMs}ms pace=${h.perf.pace}t · DDUI=${d.uiCaps?.customForm ? "§aYES" : "§72.0"}`,
    ...loopLines(d, "§7"),
    `§f§lSpawns:§r ${s.enabled ? "§aON" : "§cOFF"} §7${s.rateName} · wild=${s.wild} prot=${s.prot} vanilla=${s.vanillaAnimals}`,
    `§7+allow=${s.stats.allowed} -block=${s.stats.blocked} +assist=${s.stats.assisted} clr=${s.stats.cleared}${s.stats.lastErr ? ` · err=${s.stats.lastErr.slice(0, 40)}` : ""}`,
    `§f§lZoo:§r ${z.ok === true ? "§aOK" : z.ok === false ? "§cFAIL" : "§7NONE"} §7(${z.stage ?? "none"})`,
    `§f§lWarnings:§r §7${d.warns.length}`,
  ];
  for (const [tag, msg] of d.warns.slice(-3)) {
    lines.push(`§7- [${tag}] ${msg.slice(0, 72)}`);
  }
  return lines.join("\n");
}

// What the whole pack costs: map, animals, events, everything that runs by itself.
function loopLines(d, colour = "§f") {
  const l = d.loop;
  return [
    `§bScript loops: §eavg=${l.avgMs} p95=${l.p95Ms} max=${l.maxMs}ms ${colour}world=§e${l.tps}/20 ${colour}(${Math.round(l.ticks / 20)}s)`,
    `${colour}Slow ticks: ${l.slow} of 10ms+, ${l.over} of 50ms+ · animals loaded=§e${l.mobs.all} ${colour}within 32=§e${l.mobs.near}`,
    `${colour}Most: §e${l.top.map(([n, v]) => `${n} ${v}`).join(", ") || "none"}`,
  ];
}

const zooWord = (z) => (z?.ok === true ? "OK" : z?.ok === false ? "FAIL" : "NONE");
const zooColor = (z) => (z?.ok === true ? "§a" : z?.ok === false ? "§c" : "§e");
const onOff = (on) => (on ? "§aON" : "§cOFF");

export function formatPackDiagCard(player) {
  const d = collectPackDiag(player);
  const h = d.hud;
  const p = h.perf;
  const caps = Object.entries(d.uiCaps ?? {});
  const names = (on) => caps.filter(([, v]) => !!v === on).map(([k]) => k).join(", ") || "none";
  return [
    `§b§lPack v${d.pack}§r §ftick=${d.tick} ${d.player.mode}/${d.player.diff}`,
    `§fPos: §e${d.player.dim} (${d.player.x}, ${d.player.y}, ${d.player.z})`,
    `§bMap: ${onOff(h.minimap)} §fcorner=${h.corner} ${h.shape} ${h.frameStyle} size=${h.size} zoom=${h.zoom}x`,
    `§fEngine: §e${h.engine} §fview=§e${h.projection} §fcache=${h.cache} prefix=${h.live?.prefix ?? "none"}`,
    `§bPerf: §eavg=${p.avgMs}ms p95=${p.p95Ms}ms max=${p.maxMs}ms §flast=${p.lastMs}ms`,
    `§fframes=${p.frames} over10ms=${p.slow10} over20ms=${p.slow20} pace=${p.pace}t`,
    `§bControls: §fpointer=${h.ptr} hudButton=${onOff(h.hudButton)} §fjade=${onOff(h.jadeHud)} §fcompass=${onOff(h.compass)}`,
    `§fButton presses: §ewheel (slot 9)=${h.keys.nine} map (slot 8)=${h.keys.map} zoom, hide=${h.keys.quick}`,
    `§fIdiot meter=${h.idiotOn ? h.idiotScore : "off"} event timer=${onOff(h.timer)}`,
    `§bUI Caps: §a${names(true)}`,
    `§fMissing: §e${names(false)}`,
    `§bPage 2: §fSpawns: ${onOff(d.spawns.enabled)} §fZoo: ${zooColor(d.zoo)}${zooWord(d.zoo)} §fWarnings: ${d.warns.length ? "§c" : "§a"}${d.warns.length}`,
  ].join("\n");
}

export function formatPackDiagCardPage2(player) {
  const d = collectPackDiag(player);
  const s = d.spawns;
  const z = d.zoo ?? {};
  return [
    `§b§lPack v${d.pack}§r §ftick=${d.tick}`,
    ...loopLines(d),
    `§bSpawns: ${onOff(s.enabled)} §f${s.rateName} families off=${s.off.length}`,
    `§fNearby: wild=§e${s.wild} §fprotected=§e${s.prot} §fvanilla=§e${s.vanillaAnimals}`,
    `§fallowed=${s.stats.allowed} blocked=${s.stats.blocked} assisted=${s.stats.assisted} cleared=${s.stats.cleared}`,
    ...(s.stats.lastErr ? [`§cSpawn error: ${s.stats.lastErr.slice(0, 80)}`] : []),
    `§bZoo: ${zooColor(z)}${zooWord(z)} §fstage=§e${z.stage ?? "none"} §fbuild=${z.build?.done ?? 0}/${z.build?.total ?? 0} fail=${z.build?.fail ?? 0}`,
    ...(z.reason ? [`§fReason: §e${String(z.reason).slice(0, 80)}`] : []),
    ...(z.errs ?? []).slice(0, 3).map(([st, msg]) => `§cZoo error: [${st}] §f${String(msg).slice(0, 72)}`),
    `§bWarnings: ${d.warns.length ? "§c" : "§a"}${d.warns.length}`,
    ...d.warns.slice(-5).map(([tag, msg]) => `§e[${tag}] §f${String(msg).slice(0, 72)}`),
  ].join("\n");
}

// Five readable lines: the body of the menu and the chat summary of a bug clip.
function briefLines(player) {
  const d = collectPackDiag(player);
  const h = d.hud, s = d.spawns, p = h.perf;
  return [
    `§b[DIAG] §fPack ${d.pack} §e${d.player.dim.replace("minecraft:", "")} (${d.player.x}, ${d.player.y}, ${d.player.z})`,
    `§fMap ${onOff(h.minimap)} §f${h.projection}/${h.engine} ${h.zoom}x §eavg=${p.avgMs} p95=${p.p95Ms} max=${p.maxMs}ms pace=${p.pace}t`,
    `§fSpawns ${onOff(s.enabled)} §fwild=${s.wild} vanilla=${s.vanillaAnimals} · Zoo ${zooColor(d.zoo)}${zooWord(d.zoo)} §f(${d.zoo?.stage ?? "none"})`,
    `§fWarnings ${d.warns.length ? "§c" : "§a"}${d.warns.length} §f${d.warns.slice(-3).map(([tag]) => tag).join(", ")} ${loopLines(d)[0]}`,
  ];
}

const CAP_LETTERS = { customForm: "c", messageBox: "m", observable: "o", image: "i", multiButtonRow: "r", modalTooltip: "t", actionHeader: "h" };
const bit = (v) => (v ? 1 : 0);

export function packQrPayload(player, page = 0) {
  const d = collectPackDiag(player);
  const h = d.hud, p = h.perf, s = d.spawns, z = d.zoo ?? {};
  if (page === 0) {
    return qrPayload("QOL1/2", [
      ["v", d.pack],
      ["dim", d.player.dim.replace("minecraft:", ""), 12],
      ["pos", `${d.player.x},${d.player.y},${d.player.z}`],
      ["map", bit(h.minimap)],
      ["c", h.corner],
      ["sh", h.shape, 6],
      ["fs", FRAME_LABELS.indexOf(h.frameStyle)],
      ["sz", h.size],
      ["z", h.zoom],
      ["eng", h.engine, 8],
      ["proj", h.projection, 8],
      ["ptr", h.ptr],
      ["btn", bit(h.hudButton)],
      ["jade", bit(h.jadeHud)],
      ["cmp", bit(h.compass)],
      ["idiot", h.idiotOn ? h.idiotScore : "off"],
      ["avg", p.avgMs],
      ["p95", p.p95Ms],
      ["max", p.maxMs],
      ["pace", p.pace],
      ["ui", Object.keys(CAP_LETTERS).filter((k) => d.uiCaps?.[k]).map((k) => CAP_LETTERS[k]).join("") || "none"],
      ["key", `${h.keys.nine},${h.keys.map},${h.keys.quick}`],
      ["fr", p.frames],
    ]);
  }
  return qrPayload("QOL2/2", [
    ["v", d.pack],
    ["sp", bit(s.enabled)],
    ["rate", s.rate],
    ["wild", s.wild],
    ["prot", s.prot],
    ["van", s.vanillaAnimals],
    ["al", s.stats.allowed],
    ["bl", s.stats.blocked],
    ["as", s.stats.assisted],
    ["clr", s.stats.cleared],
    ["off", s.off.length],
    ["zoo", zooWord(z)],
    ["st", z.stage, 14],
    ["b", `${z.build?.done ?? 0}/${z.build?.total ?? 0}`],
    ["fail", z.build?.fail ?? 0],
    ["zerr", z.errs?.length ?? 0],
    ["W", d.warns.length],
    ["sc", `${d.loop.avgMs},${d.loop.p95Ms},${d.loop.maxMs},${d.loop.tps}`],
    ["mob", `${d.loop.mobs.near},${d.loop.mobs.all}`],
    ["w", d.warns.slice(-3).map(([tag]) => tag.slice(0, 12)).join(","), 38],
    ["err", s.stats.lastErr, 24],
    ["why", z.reason, 40],
  ]);
}

// ---- Live strip under the map, for screen recordings
const hudOn = new Map(); // player id -> { tick, line } of the last strip

export function isDiagHudOn(id) { return hudOn.has(id); }
export function setDiagHud(id, on) {
  if (on) hudOn.set(id, { tick: -Infinity, line: "" });
  else hudOn.delete(id);
}
export function forgetDiagHud(id) { hudOn.delete(id); }

export function toggleDiagHud(player) {
  const on = !isDiagHudOn(player.id);
  setDiagHud(player.id, on);
  try { player.onScreenDisplay.setActionBar(`§fLive HUD Diag: ${onOff(on)}`); } catch {}
}

// Second line: script loops average/worst, world ticks of 20, then p pointer, b HUD button, j Jade pill, s spawns.
// The strip travels in the subtitle, where two colour codes in a row are commands for hud_screen.json: keep text between them.
export function formatDiagHudLine(player) {
  const last = hudOn.get(player.id);
  if (!last) return "";
  const tick = system.currentTick ?? 0;
  if (tick - last.tick < HUD_LINE_TICKS) return last.line;
  const cfg = getCfg(player);
  const live = getHudDiag(player.id);
  const perf = live.perf, loops = rulerSummary();
  const warns = getRecentWarnings();
  const tag = warns.length ? ` ${warns.at(-1)[0].replace(/\u00a7/g, "").slice(0, 14)}` : "";
  const view = !cfg.minimap && !cfg.giantMap ? "Off" : live.projection ?? "?";
  last.tick = tick;
  last.line =
    `§b[DIAG] §f${PACK_VERSION.split(".").slice(0, 2).join(".")} §e${perf.avgMs}/${perf.p95Ms}ms ${perf.pace}t §7${view}/${live.engine} ${strideOf(cfg)}x\n` +
    `§fscripts=§e${loops.avgMs}/${loops.maxMs}ms §fworld=§e${loops.tps} §fp${cfg.mapPointer ?? 2}b${bit(cfg.hudButton !== false)}j${bit(cfg.jadeHud !== false)}s${bit(getSpawnCfg().enabled)} zoo=${zooWord(getLastDiag())} §cW=${warns.length}${tag}`;
  return last.line;
}

export function logPackDiagJson(player) {
  const raw = formatPackDiagJson(player);
  try { console.warn("[QOL_DIAG_JSON] " + raw); } catch {}
  try { player?.onScreenDisplay?.setActionBar?.("§aDiag JSON written to Content Log"); } catch {}
  return raw;
}

function recordBugClip(player, onClose) {
  setDiagHud(player.id, true);
  for (const line of briefLines(player)) { try { player.sendMessage(line); } catch {} }
  try { player.onScreenDisplay.setActionBar("§aLive HUD Diag ON §f- start recording now"); } catch {}
  setMenuOpen(player.id, false); // no form follows, and the HUD stays blank for as long as a menu counts as open
  onClose?.();
}

function logRow(player, again) {
  return ["§f§lWrite JSON to the Content Log", "json", () => {
    logPackDiagJson(player);
    try { player.sendMessage("§aWrote [QOL_DIAG_JSON] to the Content Log §f(Settings > Creator shows it on screen)."); } catch {}
    system.runTimeout(again, 1);
    return true;
  }];
}

function openPackQr(player, reopen, page = 0) {
  const go = (fn) => () => { system.runTimeout(fn, 1); return true; };
  const again = () => openPackQr(player, reopen, page);
  showActions(player, "pack-diag-qr", `§q§x§rPack Diagnostic QR ${page + 1}/2`, qrText(packQrPayload(player, page)), [
    [`§f§l${page ? "Prev QR (1/2)" : "Next QR (2/2)"}`, "diag", go(() => openPackQr(player, reopen, 1 - page))],
    ["§f§lScreenshot Card", "diag", go(() => openPackCard(player, reopen, page))],
    [`§f§lLive HUD: ${onOff(isDiagHudOn(player.id))}`, "probe", () => { toggleDiagHud(player); return go(again)(); }],
    logRow(player, again),
    ["§f§lBack", "back"],
  ], reopen);
}

function openPackCard(player, reopen, page = 0) {
  const go = (fn) => () => { system.runTimeout(fn, 1); return true; };
  const body = page ? formatPackDiagCardPage2(player) : formatPackDiagCard(player);
  showActions(player, "pack-diag-card", `Telemetry Card ${page + 1}/2 (Screenshot)`, body, [
    [`§f§l${page ? "Previous Page" : "Next Page"}`, "diag", go(() => openPackCard(player, reopen, 1 - page))],
    ["§f§lQR Code", "diag", go(() => openPackQr(player, reopen, page))],
    logRow(player, () => openPackCard(player, reopen, page)),
    ["§f§lBack", "back"],
  ], reopen);
}

// Everything about speed on one page, and the test that measures it.
export function formatPerformancePage(player) {
  const d = collectPackDiag(player), p = d.hud.perf;
  return [
    ...loopLines(d),
    `§fMap: §eavg=${p.avgMs} p95=${p.p95Ms} max=${p.maxMs}ms §fevery ${p.pace} ticks (inside the loops above)`,
    deviceLine(device(player)),
    "§fScripts are only part of it: drawing and the animals' own minds are not in these figures. The test hall counts real frames.",
    ...labLines(player),
  ].join("\n");
}

function openPerformance(player, reopen, onClose) {
  const again = () => openPerformance(player, reopen, onClose), go = (fn) => () => { system.runTimeout(fn, 1); return true; };
  showActions(player, "pack-diag-perf", "Performance", formatPerformancePage(player), [
    ["§f§lRun the Performance Test§r\n§7Asks first, then goes to the Tests island of the zoo and does it all by itself", "probe", () => {
      setMenuOpen(player.id, false);                       // no form follows: the HUD must be back for the test
      onClose?.(); testFromAnywhere(player);
      return true;
    }],
    ...(lastTest(player) ? [["§f§lQR Code of the Last Test", "diag", go(() => showActions(player, "pack-diag-lab-qr", "§q§x§rPerformance Test QR", qrText(labQrPayload(player, PACK_VERSION)), [["§f§lBack", "back"]], again))]] : []),
    ["§f§lCount From Now§r\n§7Forgets the figures of the last minute", "diag", () => { rulerReset(); return go(again)(); }],
    [`§f§lLive HUD: ${onOff(isDiagHudOn(player.id))}`, "probe", () => { toggleDiagHud(player); return go(again)(); }],
    ["§f§lBack", "back"],
  ], reopen);
}

function openCopyJsonModal(player, reopen) {
  const f = new ModalFormData().title("Pack Diagnostic JSON");
  if (typeof f.header === "function") f.header("Copy Full Pack JSON (PC / Keyboard)");
  if (typeof f.label === "function") f.label("Ctrl+A then Ctrl+C (Android touch copy is blocked by Bedrock: use the QR code):");
  f.textField("Diagnostic JSON", "", { defaultValue: formatPackDiagJson(player) });
  try { f.submitButton("Done"); } catch {}
  showWithRetry(player, f, () => {
    system.runTimeout(reopen, 1);
  }, (e) => {
    warnOnce("pack-diag-copy", e);
    system.runTimeout(reopen, 1);
  });
}

// onBack: return to the page before. onClose: everything is closed, nothing follows.
/** Opens the Full Map with five stickers on five crosses of the old kind, and the three single steps beside it (hud_gen.py, qol_sign_probes). */
function checkSigns(player, onClose) {
  const cfg = getCfg(player); cfg.giantMap = true; cfg.giantLayer = "surface"; cfg.mapStickers = true; saveCfg(player);
  startCheck(player.id, system.currentTick);
  try { player.sendMessage("§eMap Signs Check, one minute. §fFive stickers should cover five white crosses. Under the × three stickers should stand in the middle of their dark fields. §7Take one screenshot."); } catch {}
  onClose?.();
}

/** Opens the Full Map with the card of the sharp letters on it (map_card.js). His settings stay as they are. */
function checkSharp(player, onClose) {
  const cfg = getCfg(player); cfg.giantMap = true; cfg.giantLayer = "surface"; saveCfg(player);
  startCard(player.id, system.currentTick);
  try { player.sendMessage("§eSharp Map Check, one minute. §7Take one screenshot of the Full Map."); } catch {}
  onClose?.();
}

export function showPackDiagnostics(player, onBack, runProbeFn, onClose) {
  const reopen = () => showPackDiagnostics(player, onBack, runProbeFn, onClose);
  const f = new ActionFormData()
    .title("Pack Diagnostics")
    .body(briefLines(player).join("\n"))
    .button("§f§lDiagnostic QR Code§r\n§7Scan it, or send a screenshot of it", "textures/ui/menu/diag")
    .button(`§f§lLive HUD Diag: ${onOff(isDiagHudOn(player.id))}§r\n§7Two live lines by the map, for recordings`, "textures/ui/menu/probe")
    .button("§f§lRecord Bug Clip (HUD + Chat)§r\n§7Turns the live lines on and closes this menu", "textures/ui/menu/quick")
    .button("§f§lScreenshot Cards (Page 1 & 2)§r\n§7Every value in bright text", "textures/ui/menu/diag")
    .button("§f§lTest Overworld Spawn Roll§r\n§7Forces one habitat-matched ambient spawn check", "textures/ui/menu/spawn_roll")
    .button("§f§lRun 5s Zoo Probe§r\n§7Tests dimension, tickingarea & chunk load", "textures/ui/menu/probe")
    .button("§f§lWrite JSON to the Content Log§r\n§7Writes one [QOL_DIAG_JSON] line", "textures/ui/menu/json")
    .button("§f§lCopy JSON (PC Keyboard Only)§r\n§7Text field for Ctrl+A / Ctrl+C", "textures/ui/menu/json")
    .button("§f§lPerformance§r\n§7Scripts, device, and the performance test", "textures/ui/menu/probe")
    .button("§f§lMap Signs Check§r\n§7Do the stickers lie where they should? One minute, then one screenshot", "textures/ui/signs/s116")
    .button("§f§lSharp Map Check§r\n§7Letters, colours and both engines on one card. One screenshot", "textures/ui/menu/map")
    .button("§f§lBack", "textures/ui/menu/back");

  showWithRetry(player, f, (res) => {
    if (res.canceled) { onBack?.(); return; }
    if (res.selection === 0) openPackQr(player, reopen);
    else if (res.selection === 1) { toggleDiagHud(player); system.runTimeout(reopen, 1); }
    else if (res.selection === 2) recordBugClip(player, onClose);
    else if (res.selection === 3) openPackCard(player, reopen);
    else if (res.selection === 4) {
      const r = tryAmbientSpawn(player, true);
      try {
        player.sendMessage(r.ok
          ? `§aSpawn roll OK: §f${r.id} §7at (${r.x}, ${r.y}, ${r.z})`
          : `§eSpawn roll skipped: §7${r.reason}`);
      } catch {}
      system.runTimeout(reopen, 1);
    } else if (res.selection === 5) {
      if (typeof runProbeFn === "function") runProbeFn(player, reopen);
      else { try { player.sendMessage("§7Probe unavailable."); } catch {} system.runTimeout(reopen, 1); }
    } else if (res.selection === 6) logRow(player, reopen)[2]();
    else if (res.selection === 7) openCopyJsonModal(player, reopen);
    else if (res.selection === 8) openPerformance(player, reopen, onClose);
    else if (res.selection === 9) checkSigns(player, onClose);
    else if (res.selection === 10) checkSharp(player, onClose);
    else onBack?.();
  }, (e) => {
    warnOnce("pack-diag-ui", e);
    onBack?.();
  });
}

registerDiagHud(formatDiagHudLine, forgetDiagHud);
