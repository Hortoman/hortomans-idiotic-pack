// ZOO DIAGNOSTICS: structured JSON snapshot of the latest zoo load / build / probe run,
// plus an Android-friendly viewer (summary screenshot, copyable JSON box, chunked chat dump).
import { world, system } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { warnOnce } from "./util.js";

const DIAG_KEY = "qol:zoo_diag";
const MAX_JSON = 3800;
const CHAT_CHUNK = 180;

let lastDiag = null;

function emptyDiag() {
  return {
    v: 1,
    ts: 0,
    ok: null,
    stage: "none",
    reason: "No zoo run recorded yet",
    dim: { ok: false, id: "qol:zoo", minY: null, maxY: null },
    player: { dim: "", x: 0, y: 0, z: 0, mode: "", diff: "" },
    api: { taMgr: false, taCap: null },
    taList: "",
    loadMode: "",
    tile: { i: 0, n: 0, x: 0, z: 0, farX: 0, farZ: 0, corners: [0, 0, 0, 0], tries: 0, elapsed: 0, taOk: false, taErr: "" },
    build: { done: 0, total: 0, fail: 0, firstErr: "" },
    hub: { corners: [0, 0, 0], tries: 0, ta0Err: "", ta1Err: "" },
    mobs: { total: 0, loaded: 0, empty: [], firstErr: "" },
    errs: [],
  };
}

function safeStr(v, max = 120) {
  return String(v ?? "").replace(/\s+/g, " ").trim().slice(0, max);
}

function persistDiag(d) {
  try {
    let raw = JSON.stringify(d);
    if (raw.length > MAX_JSON) {
      const slim = { ...d, mobs: { ...d.mobs, empty: (d.mobs.empty || []).slice(0, 10) }, errs: (d.errs || []).slice(0, 6) };
      raw = JSON.stringify(slim).slice(0, MAX_JSON);
    }
    world.setDynamicProperty(DIAG_KEY, raw);
  } catch (e) {
    warnOnce("zoo-diag-save", e);
  }
}

export function startDiag(player, dim, meta = {}) {
  let taMgr = false, taCap = null;
  try {
    const m = world.tickingAreaManager;
    taMgr = !!m && typeof m.createTickingArea === "function";
    if (m && typeof m.hasCapacity === "function") taCap = !!m.hasCapacity();
  } catch {}
  let minY = null, maxY = null;
  try {
    const hr = dim?.heightRange;
    if (hr) { minY = hr.min; maxY = hr.max; }
  } catch {}
  let mode = "", diff = "";
  try { mode = String(player?.getGameMode?.() ?? ""); } catch {}
  try { diff = String(world.getDifficulty?.() ?? ""); } catch {}
  const loc = player?.location ?? { x: 0, y: 0, z: 0 };
  const d = emptyDiag();
  d.ts = system.currentTick ?? 0;
  d.ok = false;
  d.stage = meta.stage ?? "init";
  d.reason = "";
  d.dim = { ok: !!dim, id: dim?.id ?? "qol:zoo", minY, maxY };
  d.player = {
    dim: player?.dimension?.id ?? "",
    x: Math.floor(loc.x ?? 0),
    y: Math.floor(loc.y ?? 0),
    z: Math.floor(loc.z ?? 0),
    mode,
    diff,
  };
  d.api = { taMgr, taCap };
  d.loadMode = meta.loadMode ?? "";
  lastDiag = d;
  return d;
}

export function markStage(stage, patch) {
  if (!lastDiag) lastDiag = emptyDiag();
  if (stage) lastDiag.stage = stage;
  if (patch && typeof patch === "object") {
    if (patch.tile) lastDiag.tile = { ...lastDiag.tile, ...patch.tile };
    if (patch.build) lastDiag.build = { ...lastDiag.build, ...patch.build };
    if (patch.hub) lastDiag.hub = { ...lastDiag.hub, ...patch.hub };
    if (patch.mobs) lastDiag.mobs = { ...lastDiag.mobs, ...patch.mobs };
    if (patch.loadMode !== undefined) lastDiag.loadMode = safeStr(patch.loadMode, 48);
    if (patch.taList !== undefined) lastDiag.taList = safeStr(patch.taList, 200);
    if (patch.reason !== undefined) lastDiag.reason = safeStr(patch.reason, 160);
    if (patch.dim) lastDiag.dim = { ...lastDiag.dim, ...patch.dim };
  }
  return lastDiag;
}

export function recordErr(stage, err) {
  if (!lastDiag) lastDiag = emptyDiag();
  const msg = safeStr(err?.message ?? err, 120);
  if (!msg) return;
  const st = safeStr(stage, 32);
  if (lastDiag.errs.some(([s, m]) => s === st && m === msg)) return;
  if (lastDiag.errs.length < 8) lastDiag.errs.push([st, msg]);
}

export function finishDiag(ok, reason = "") {
  if (!lastDiag) lastDiag = emptyDiag();
  lastDiag.ok = !!ok;
  lastDiag.reason = safeStr(reason, 160);
  persistDiag(lastDiag);
  return lastDiag;
}

export function getLastDiag() {
  if (lastDiag) return lastDiag;
  try {
    const raw = world.getDynamicProperty(DIAG_KEY);
    if (typeof raw === "string" && raw.trim()) {
      const parsed = JSON.parse(raw);
      if (parsed && typeof parsed === "object") { lastDiag = parsed; return lastDiag; }
    }
  } catch {}
  return emptyDiag();
}

export function formatDiagJson(d = getLastDiag()) {
  try {
    const raw = JSON.stringify(d);
    if (raw.length <= MAX_JSON) return raw;
    return JSON.stringify({ ...d, mobs: { ...d.mobs, empty: (d.mobs?.empty ?? []).slice(0, 8) }, errs: (d.errs ?? []).slice(0, 5) });
  } catch (e) {
    return JSON.stringify({ ok: false, stage: "serialize", reason: safeStr(e?.message ?? e) });
  }
}

export function formatDiagSummary(d = getLastDiag()) {
  const status = d.ok === true ? "§aOK" : d.ok === false ? "§cFAIL" : "§7NONE";
  const lines = [
    `§lStatus:§r ${status}  §8·§r  §lStage:§r §e${d.stage || "none"}`,
  ];
  if (d.reason) lines.push(`§lReason:§r ${d.reason}`);
  const hr = d.dim?.minY != null ? ` (${d.dim.minY}..${d.dim.maxY})` : "";
  lines.push(`§lDim:§r ${d.dim?.ok ? "§aYES" : "§cNO"} §7${d.dim?.id ?? "qol:zoo"}${hr}`);
  lines.push(`§lAPI:§r taMgr=${d.api?.taMgr ? "yes" : "no"} cap=${d.api?.taCap === null ? "?" : d.api.taCap} · §b${d.loadMode || "-"}`);
  if (d.tile?.n > 0 || d.tile?.tries > 0) {
    lines.push(`§lTile:§r ${d.tile.i}/${d.tile.n} (${d.tile.x},${d.tile.z}) corners=[${(d.tile.corners ?? []).join(",")}] tries=${d.tile.tries} (${d.tile.elapsed ?? 0}s)`);
    if (d.tile.taErr) lines.push(`§cTile taErr:§r ${d.tile.taErr}`);
  }
  if (d.build?.total > 0 || d.build?.fail > 0) {
    lines.push(`§lBuild:§r ${d.build.done}/${d.build.total} · fail=${d.build.fail}${d.build.firstErr ? ` · ${d.build.firstErr}` : ""}`);
  }
  if (d.hub?.tries > 0 || d.hub?.ta0Err || d.hub?.ta1Err) {
    lines.push(`§lHub:§r corners=[${(d.hub.corners ?? []).join(",")}] tries=${d.hub.tries}`);
    if (d.hub.ta0Err || d.hub.ta1Err) lines.push(`§cHub taErr:§r ${d.hub.ta0Err || d.hub.ta1Err}`);
  }
  if (d.mobs?.total > 0) {
    lines.push(`§lMobs:§r ${d.mobs.loaded}/${d.mobs.total} loaded · empty=${(d.mobs.empty ?? []).length}`);
  }
  if (d.taList) lines.push(`§lTA List:§r §7${d.taList.slice(0, 90)}`);
  if (d.errs?.length) {
    lines.push(`§cErrors (${d.errs.length}):§r`);
    for (const [st, msg] of d.errs.slice(0, 2)) lines.push(`§8- [${st}]§r ${msg.slice(0, 80)}`);
  }
  return lines.join("\n");
}

function openCopyJsonModal(player, d, reopen) {
  const f = new ModalFormData().title("Zoo Diagnostic JSON");
  if (typeof f.header === "function") f.header("Copy Zoo Diagnostic JSON");
  if (typeof f.label === "function") f.label("Tap the box below -> Select All -> Copy, or take a screenshot:");
  f.textField("Diagnostic JSON", "", { defaultValue: formatDiagJson(d) });
  try { f.submitButton("Done"); } catch {}
  f.show(player).then(() => {
    system.runTimeout(reopen, 1);
  }).catch((e) => {
    warnOnce("zoo-diag-copy", e);
    system.runTimeout(reopen, 1);
  });
}

function dumpJsonToChat(player, d) {
  const raw = formatDiagJson(d);
  const parts = [];
  for (let i = 0; i < raw.length; i += CHAT_CHUNK) parts.push(raw.slice(i, i + CHAT_CHUNK));
  for (let k = 0; k < parts.length; k++) {
    try { player.sendMessage(`§7[ZOO ${k + 1}/${parts.length}] §f${parts[k]}`); } catch {}
  }
  try { player.onScreenDisplay.setActionBar(`§aSent ${parts.length} JSON line(s) to chat`); } catch {}
}

export function showZooDiagnostics(player, onBack, runProbeFn) {
  const d = getLastDiag();
  const reopen = () => showZooDiagnostics(player, onBack, runProbeFn);
  const f = new ActionFormData()
    .title("Zoo Diagnostics")
    .body(formatDiagSummary(d))
    .button("Copy JSON\n§8Selectable text box (Select All -> Copy)", "textures/ui/menu/json")
    .button("Send JSON to Chat\n§8Numbered lines for chat copy/screenshot", "textures/ui/menu/diag")
    .button("Run 5s Zoo Probe\n§8Tests dimension, tickingarea & chunk load", "textures/ui/menu/probe")
    .button("Back", "textures/ui/menu/back");

  f.show(player).then((res) => {
    if (res.canceled) { onBack?.(); return; }
    if (res.selection === 0) openCopyJsonModal(player, d, reopen);
    else if (res.selection === 1) { dumpJsonToChat(player, d); system.runTimeout(reopen, 1); }
    else if (res.selection === 2) {
      if (typeof runProbeFn === "function") runProbeFn(player, reopen);
      else { try { player.sendMessage("§7Probe unavailable."); } catch {} system.runTimeout(reopen, 1); }
    } else onBack?.();
  }).catch((e) => {
    warnOnce("zoo-diag-ui", e);
    onBack?.();
  });
}

// test hook
export function diagReset() { lastDiag = null; }
