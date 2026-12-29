// Pack-wide diagnostics (HUD/minimap/idiot meter, Overworld spawns, Zoo snapshot, recent warnings).
// Zero world.* access at import time so load_test.mjs passes.
import { world, system } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { getCfg } from "./config.js";
import { getHudDiag } from "./hud.js";
import { mapCacheSize, projectionMode } from "./map.js";
import { resolveSurfaceEngine } from "./map_engines.js";
import { idiotScore } from "./idiot.js";
import { getSpawnCfg, spawnStats, nearbyEcosystem, countVanillaAnimals, tryAmbientSpawn, SPAWN_RATES } from "./spawns.js";
import { getLastDiag } from "./zoo_diag.js";
import { getRecentWarnings, warnOnce } from "./util.js";
import { probeUiCaps } from "./ddui_probe.js";

export const PACK_VERSION = "2.64.0";
const MAX_JSON = 3800;
const CHAT_CHUNK = 180;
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
      size: cfg.mapSize ?? 0,
      zoom: cfg.mapZoom ?? 1,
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

export function formatPackDiagCard(player) {
  const d = collectPackDiag(player);
  const h = d.hud;
  const p = h.perf;
  const s = d.spawns;
  const z = d.zoo ?? {};
  const caps = d.uiCaps ?? {};
  const capFlags = Object.entries(caps).map(([k, v]) => `${k}=${v ? "Y" : "N"}`).join(" ");
  const lines = [
    `§f§lPack v${d.pack}§r §7tick=${d.tick} ${d.player.mode}/${d.player.diff}`,
    `§fPos:§r §7${d.player.dim} (${d.player.x}, ${d.player.y}, ${d.player.z})`,
    `§fMap:§r ${h.minimap ? "§aON" : "§cOFF"} §7c=${h.corner} sh=${h.shape} fr=${h.frameStyle} sz=${h.size} z=${h.zoom}x eng=${h.engine} proj=${h.projection}`,
    `§fHUD:§r §7pfx=${h.live?.prefix ?? "none"} cache=${h.cache} btn=${h.hudButton ? 1 : 0} jade=${h.jadeHud ? 1 : 0} idiot=${h.idiotOn ? h.idiotScore : "off"}`,
    `§fPerf:§r §7last=${p.lastMs}ms avg=${p.avgMs}ms p95=${p.p95Ms}ms max=${p.maxMs}ms`,
    `§7  frames=${p.frames} s10=${p.slow10} s20=${p.slow20} pace=${p.pace}t`,
    `§fUI Caps:§r §7${capFlags || "n/a"}`,
    `§fSpawns:§r ${s.enabled ? "§aON" : "§cOFF"} §7${s.rateName} wild=${s.wild} prot=${s.prot} van=${s.vanillaAnimals}`,
    `§7  +a=${s.stats.allowed} -b=${s.stats.blocked} +as=${s.stats.assisted} clr=${s.stats.cleared} off=${s.off.length}`,
    ...(s.stats.lastErr ? [`§c  spawnErr: ${s.stats.lastErr.slice(0, 64)}`] : []),
    `§fZoo:§r ${z.ok === true ? "§aOK" : z.ok === false ? "§cFAIL" : "§7NONE"} §7stage=${z.stage ?? "none"}${z.reason ? ` (${String(z.reason).slice(0, 40)})` : ""}`,
    ...((z.errs ?? []).slice(0, 2).map((e) => `§7  zErr: ${String(e).slice(0, 68)}`)),
    `§fWarnings (${d.warns.length}):§r`,
    ...(d.warns.length ? d.warns.slice(-4).map(([tag, msg]) => `§7- [${tag}] ${String(msg).slice(0, 64)}`) : ["§7  none"]),
  ];
  return lines.join("\n");
}

export function logPackDiagJson(player) {
  const raw = formatPackDiagJson(player);
  try { console.warn("[QOL_DIAG_JSON] " + raw); } catch {}
  try { player?.onScreenDisplay?.setActionBar?.("§aDiag JSON written to Content Log"); } catch {}
  return raw;
}

function showWithRetry(player, form, onResult, onError, attempt = 0) {
  form.show(player).then((res) => {
    if (res.canceled && res.cancelationReason === "UserBusy" && attempt < 20) {
      system.runTimeout(() => showWithRetry(player, form, onResult, onError, attempt + 1), 10);
      return;
    }
    onResult(res);
  }).catch((e) => {
    onError?.(e);
  });
}

function openTelemetryCard(player, reopen) {
  const f = new ActionFormData()
    .title("Telemetry Card (Screenshot)")
    .body(formatPackDiagCard(player))
    .button("§f§lLog JSON to Content Log", "textures/ui/menu/json")
    .button("§f§lBack", "textures/ui/menu/back");
  showWithRetry(player, f, (res) => {
    if (!res.canceled && res.selection === 0) {
      logPackDiagJson(player);
      try { player.sendMessage("§aSaved [QOL_DIAG_JSON] to Content Log. Enable Content Log File in Creator settings on Android."); } catch {}
    }
    system.runTimeout(reopen, 1);
  }, (e) => {
    warnOnce("pack-diag-card", e);
    system.runTimeout(reopen, 1);
  });
}

function openCopyJsonModal(player, reopen) {
  const f = new ModalFormData().title("Pack Diagnostic JSON");
  if (typeof f.header === "function") f.header("Copy Full Pack JSON (PC / Keyboard)");
  if (typeof f.label === "function") f.label("Ctrl+A then Ctrl+C (Android touch copy is blocked by Bedrock):");
  f.textField("Diagnostic JSON", "", { defaultValue: formatPackDiagJson(player) });
  try { f.submitButton("Done"); } catch {}
  showWithRetry(player, f, () => {
    system.runTimeout(reopen, 1);
  }, (e) => {
    warnOnce("pack-diag-copy", e);
    system.runTimeout(reopen, 1);
  });
}

function dumpJsonToChat(player) {
  const raw = formatPackDiagJson(player);
  const parts = [];
  for (let i = 0; i < raw.length; i += CHAT_CHUNK) parts.push(raw.slice(i, i + CHAT_CHUNK));
  for (let k = 0; k < parts.length; k++) {
    try { player.sendMessage(`§7[DIAG ${k + 1}/${parts.length}] §f${parts[k]}`); } catch {}
  }
  try { player.onScreenDisplay.setActionBar(`§aSent ${parts.length} JSON line(s) to chat`); } catch {}
}

export function showPackDiagnostics(player, onBack, runProbeFn) {
  const reopen = () => showPackDiagnostics(player, onBack, runProbeFn);
  const f = new ActionFormData()
    .title("Pack Diagnostics")
    .body(formatPackDiagSummary(player))
    .button("§f§lScreenshot Telemetry Card§r\n§7One-screen summary for Android screenshots", "textures/ui/menu/diag")
    .button("§f§lLog JSON to Content Log§r\n§7Writes [QOL_DIAG_JSON] to ContentLog__*.txt", "textures/ui/menu/json")
    .button("§f§lSend Pack JSON to Chat§r\n§7Numbered lines for copy or screenshot", "textures/ui/menu/diag")
    .button("§f§lTest Overworld Spawn Roll§r\n§7Forces one habitat-matched ambient spawn check", "textures/ui/menu/mobs")
    .button("§f§lRun 5s Zoo Probe§r\n§7Tests dimension, tickingarea & chunk load", "textures/ui/menu/probe")
    .button("§f§lCopy JSON (PC keyboard only)§r\n§7Text field for Ctrl+A / Ctrl+C (up to 4096 chars)", "textures/ui/menu/json")
    .button("§f§lBack", "textures/ui/menu/back");

  showWithRetry(player, f, (res) => {
    if (res.canceled) { onBack?.(); return; }
    if (res.selection === 0) openTelemetryCard(player, reopen);
    else if (res.selection === 1) {
      logPackDiagJson(player);
      try { player.sendMessage("§aSaved [QOL_DIAG_JSON] to Content Log. On Android, enable Creator -> Content Log File to read ContentLog__*.txt."); } catch {}
      system.runTimeout(reopen, 1);
    } else if (res.selection === 2) { dumpJsonToChat(player); system.runTimeout(reopen, 1); }
    else if (res.selection === 3) {
      const r = tryAmbientSpawn(player, true);
      try {
        player.sendMessage(r.ok
          ? `§aSpawn roll OK: §f${r.id} §7at (${r.x}, ${r.y}, ${r.z})`
          : `§eSpawn roll skipped: §7${r.reason}`);
      } catch {}
      system.runTimeout(reopen, 1);
    } else if (res.selection === 4) {
      if (typeof runProbeFn === "function") runProbeFn(player, reopen);
      else { try { player.sendMessage("§7Probe unavailable."); } catch {} system.runTimeout(reopen, 1); }
    } else if (res.selection === 5) openCopyJsonModal(player, reopen);
    else onBack?.();
  }, (e) => {
    warnOnce("pack-diag-ui", e);
    onBack?.();
  });
}
