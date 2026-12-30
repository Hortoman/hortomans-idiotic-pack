// ZOO DIAGNOSTICS: structured JSON snapshot of the latest zoo load / build / probe run,
// plus a viewer led by what works on Android: QR code, screenshot card, Content Log line.
import { world, system } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { warnOnce } from "./util.js";
import { qrPayload, qrText } from "./diag_qr.js";
import { PACK_VERSION, isDiagHudOn, toggleDiagHud } from "./pack_diag.js";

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

const zooWord = (ok) => (ok === true ? "OK" : ok === false ? "FAIL" : "NONE");

export function formatZooDiagCard(d = getLastDiag()) {
  const color = d.ok === true ? "§a" : d.ok === false ? "§c" : "§e";
  const corners = (list) => (list ?? []).join("");
  const lines = [
    `§b§lZoo v${PACK_VERSION}§r §f${d.player?.mode || "?"}/${d.player?.diff || "?"} tick=${d.ts ?? 0}`,
    `§fStatus: ${color}${zooWord(d.ok)} §fstage=§e${d.stage || "none"}`,
    ...(d.reason ? [`§fReason: §e${d.reason}`] : []),
    `§fDim: ${d.dim?.ok ? "§aYES" : "§cNO"} §f${d.dim?.id ?? "qol:zoo"} y=${d.dim?.minY ?? "?"}..${d.dim?.maxY ?? "?"}`,
    `§fAPI: taMgr=${d.api?.taMgr ? "yes" : "no"} cap=${d.api?.taCap ?? "?"} load=${d.loadMode || "-"}`,
    `§bTile: §f${d.tile?.i ?? 0}/${d.tile?.n ?? 0} (${d.tile?.x ?? 0}, ${d.tile?.z ?? 0}) corners=${corners(d.tile?.corners)} tries=${d.tile?.tries ?? 0} ${d.tile?.elapsed ?? 0}s`,
    ...(d.tile?.taErr ? [`§cTile error: ${d.tile.taErr}`] : []),
    `§bBuild: §f${d.build?.done ?? 0}/${d.build?.total ?? 0} fail=${d.build?.fail ?? 0}`,
    ...(d.build?.firstErr ? [`§cBuild error: ${d.build.firstErr}`] : []),
    `§bHub: §fcorners=${corners(d.hub?.corners)} tries=${d.hub?.tries ?? 0}`,
    ...(d.hub?.ta0Err || d.hub?.ta1Err ? [`§cHub error: ${d.hub.ta0Err || d.hub.ta1Err}`] : []),
    `§bMobs: §f${d.mobs?.loaded ?? 0}/${d.mobs?.total ?? 0} empty=${d.mobs?.empty?.length ?? 0}`,
    `${d.errs?.length ? "§c" : "§a"}Errors: ${d.errs?.length ?? 0}`,
    ...(d.errs ?? []).slice(0, 4).map(([st, msg]) => `§c[${st}] §f${String(msg).slice(0, 80)}`),
  ];
  return lines.join("\n");
}

export function zooQrPayload(d = getLastDiag()) {
  return qrPayload("QOLZOO", [
    ["v", PACK_VERSION],
    ["ok", zooWord(d.ok)],
    ["st", d.stage, 16],
    ["dim", `${d.dim?.ok ? 1 : 0},${String(d.dim?.id ?? "").replace(/^\w+:/, "")},${d.dim?.minY ?? "?"},${d.dim?.maxY ?? "?"}`],
    ["ta", `${d.api?.taMgr ? 1 : 0},${d.api?.taCap === null || d.api?.taCap === undefined ? "?" : d.api.taCap ? 1 : 0}`],
    ["load", d.loadMode, 14],
    ["tile", `${d.tile?.i ?? 0}/${d.tile?.n ?? 0},${(d.tile?.corners ?? []).join("")},${d.tile?.tries ?? 0}`],
    ["build", `${d.build?.done ?? 0}/${d.build?.total ?? 0},${d.build?.fail ?? 0}`],
    ["hub", `${(d.hub?.corners ?? []).join("")},${d.hub?.tries ?? 0}`],
    ["mobs", `${d.mobs?.loaded ?? 0}/${d.mobs?.total ?? 0}`],
    ["errs", d.errs?.length ?? 0],
    ["why", d.reason, 36],
    ["taErr", d.tile?.taErr || d.hub?.ta0Err || d.hub?.ta1Err, 24],
    ["bErr", d.build?.firstErr, 24],
    ["e1", (d.errs?.[0] ?? []).join(":"), 40],
  ]);
}

export function logZooDiagJson(d = getLastDiag()) {
  const raw = formatDiagJson(d);
  try { console.warn("[QOL_ZOO_JSON] " + raw); } catch {}
  return raw;
}

// A form asked for while chat or another form is still closing comes back as UserBusy.
export function showWithRetry(player, form, onResult, onError, attempt = 0) {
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

// Shows a form of [label, icon, action] rows. An action that returns true leads elsewhere; any other answer goes to `back`.
export function showActions(player, tag, title, body, rows, back) {
  const f = new ActionFormData().title(title).body(body);
  for (const [label, icon] of rows) f.button(label, `textures/ui/menu/${icon}`);
  showWithRetry(player, f, (res) => {
    if (!res.canceled && rows[res.selection]?.[2]?.() === true) return;
    system.runTimeout(back, 1);
  }, (e) => {
    warnOnce(tag, e);
    system.runTimeout(back, 1);
  });
}

function logRow(player, d, again) {
  return ["§f§lLog Content Log", "json", () => {
    logZooDiagJson(d);
    try { player.sendMessage("§aWrote [QOL_ZOO_JSON] to the Content Log §f(Settings > Creator shows it on screen)."); } catch {}
    system.runTimeout(again, 1);
    return true;
  }];
}

function openZooQr(player, d, reopen) {
  const again = () => openZooQr(player, d, reopen);
  showActions(player, "zoo-diag-qr", "§q§x§rZoo Diagnostic QR", qrText(zooQrPayload(d)), [
    ["§f§lScreenshot Card", "diag", () => { system.runTimeout(() => openZooCard(player, d, reopen), 1); return true; }],
    [`§f§lLive HUD: ${isDiagHudOn(player.id) ? "§aON" : "§cOFF"}`, "probe", () => { toggleDiagHud(player); system.runTimeout(again, 1); return true; }],
    logRow(player, d, again),
    ["§f§lBack", "back"],
  ], reopen);
}

function openZooCard(player, d, reopen) {
  showActions(player, "zoo-diag-card", "Zoo Card (Screenshot)", formatZooDiagCard(d), [
    ["§f§lQR Code", "diag", () => { system.runTimeout(() => openZooQr(player, d, reopen), 1); return true; }],
    logRow(player, d, () => openZooCard(player, d, reopen)),
    ["§f§lBack", "back"],
  ], reopen);
}

function openCopyJsonModal(player, d, reopen) {
  const f = new ModalFormData().title("Zoo Diagnostic JSON");
  if (typeof f.header === "function") f.header("Copy Zoo JSON (PC keyboard only)");
  if (typeof f.label === "function") f.label("Ctrl+A then Ctrl+C. Android cannot copy from this box: use the QR code.");
  f.textField("Diagnostic JSON", "", { defaultValue: formatDiagJson(d) });
  try { f.submitButton("Done"); } catch {}
  showWithRetry(player, f, () => {
    system.runTimeout(reopen, 1);
  }, (e) => {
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
    .button("§f§lZoo QR Code§r\n§7Scan it, or send a screenshot of it", "textures/ui/menu/diag")
    .button("§f§lZoo Screenshot Card§r\n§7Every zoo value on one bright page", "textures/ui/menu/diag")
    .button("§f§lLog JSON to Content Log§r\n§7Writes one [QOL_ZOO_JSON] line", "textures/ui/menu/json")
    .button("§f§lRun 5s Zoo Probe§r\n§7Tests dimension, tickingarea & chunk load", "textures/ui/menu/probe")
    .button("§f§lSend JSON to Chat§r\n§7Numbered lines for a screenshot", "textures/ui/menu/diag")
    .button("§f§lCopy JSON (PC Only)§r\n§7Text field for Ctrl+A / Ctrl+C", "textures/ui/menu/json")
    .button("§f§lBack", "textures/ui/menu/back");

  showWithRetry(player, f, (res) => {
    if (res.canceled) { onBack?.(); return; }
    if (res.selection === 0) openZooQr(player, d, reopen);
    else if (res.selection === 1) openZooCard(player, d, reopen);
    else if (res.selection === 2) logRow(player, d, reopen)[2]();
    else if (res.selection === 3) {
      if (typeof runProbeFn === "function") runProbeFn(player, reopen);
      else { try { player.sendMessage("§7Probe unavailable."); } catch {} system.runTimeout(reopen, 1); }
    } else if (res.selection === 4) { dumpJsonToChat(player, d); system.runTimeout(reopen, 1); }
    else if (res.selection === 5) openCopyJsonModal(player, d, reopen);
    else onBack?.();
  }, (e) => {
    warnOnce("zoo-diag-ui", e);
    onBack?.();
  });
}

// test hook
export function diagReset() { lastDiag = null; }
