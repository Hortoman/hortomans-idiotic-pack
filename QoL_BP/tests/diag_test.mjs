// Diagnostics that work on a phone: QR encoder (V3..V10 read back here), QR pages, bright cards, live HUD strip, menus and dialog JSON.
import { readFileSync } from "node:fs";
import { system } from "@minecraft/server";
import { World, mkPlayer } from "./world_mock.mjs";

let fails = 0;
const ok = (c, m) => { if (!c) fails++; console.log((c ? "ok   " : "FAIL ") + m); };
const plain = (t) => String(t).replace(/§./g, "");
const settle = async (n = 6) => { for (let i = 0; i < n; i++) { system.__flush(); await new Promise((r) => setTimeout(r, 2)); } };
const RP = process.env.QOL_RP;

const HUD = await import("./scripts/hud.js");
const PD = await import("./scripts/pack_diag.js");
const ZD = await import("./scripts/zoo_diag.js");
const QR = await import("./scripts/diag_qr.js");
const CFG = await import("./scripts/config.js");
const MENU = await import("./scripts/menu.js");
const UTIL = await import("./scripts/util.js");
const SP = await import("./scripts/spawns.js");

// ---- A small QR reader, written apart from the encoder: it knows only the layout rules of the standard
const BLOCKS = { 3: [15, [55]], 4: [20, [80]], 5: [26, [108]], 6: [18, [68, 68]], 7: [20, [78, 78]], 8: [24, [97, 97]], 9: [30, [116, 116]], 10: [18, [68, 68, 69, 69]] };
const TOTAL = { 3: 70, 4: 100, 5: 134, 6: 172, 7: 196, 8: 242, 9: 292, 10: 346 };
const CENTRES = { 3: [22], 4: [26], 5: [30], 6: [34], 7: [22, 38], 8: [24, 42], 9: [26, 46], 10: [28, 50] };
const gmul = (a, b) => { let r = 0; for (; b; b >>= 1) { if (b & 1) r ^= a; a = (a << 1) ^ (a & 128 ? 0x11d : 0); } return r; };
function isFunction(v, r, c) {
  const n = 17 + 4 * v;
  if (r === 6 || c === 6) return true;
  if ((r < 9 && c < 9) || (r < 9 && c >= n - 8) || (r >= n - 8 && c < 9)) return true;
  if (v >= 7 && ((r < 6 && c >= n - 11) || (c < 6 && r >= n - 11))) return true;
  const near = (a) => [6, ...CENTRES[v]].find((x) => Math.abs(x - a) <= 2);
  const cr = near(r), cc = near(c), last = n - 7;
  if (cr === undefined || cc === undefined) return false;
  return !((cr === 6 && cc === 6) || (cr === 6 && cc === last) || (cr === last && cc === 6));
}
function readQr(m) {
  const n = m.length, v = (n - 17) / 4;
  let fmt = 0;
  for (const [r, c] of [[8, 0], [8, 1], [8, 2], [8, 3], [8, 4], [8, 5], [8, 7], [8, 8], [7, 8], [5, 8], [4, 8], [3, 8], [2, 8], [1, 8], [0, 8]]) fmt = (fmt << 1) | m[r][c];
  fmt ^= 0x5412;
  const level = fmt >> 13, mask = (fmt >> 10) & 7;
  const flip = [(r, c) => (r + c) % 2, (r) => r % 2, (r, c) => c % 3, (r, c) => (r + c) % 3, (r, c) => ((r >> 1) + Math.floor(c / 3)) % 2,
    (r, c) => (r * c) % 2 + (r * c) % 3, (r, c) => ((r * c) % 2 + (r * c) % 3) % 2, (r, c) => ((r + c) % 2 + (r * c) % 3) % 2][mask];
  const bits = [];
  let up = true;
  for (let x = n - 1; x > 0; x -= 2, up = !up) {
    if (x === 6) x--;
    for (let k = 0; k < n; k++) for (const c of [x, x - 1]) {
      const r = up ? n - 1 - k : k;
      if (!isFunction(v, r, c)) bits.push(m[r][c] ^ (flip(r, c) === 0 ? 1 : 0));
    }
  }
  const words = [];
  for (let i = 0; i < TOTAL[v]; i++) words.push(parseInt(bits.slice(i * 8, i * 8 + 8).join(""), 2));
  const [ec, sizes] = BLOCKS[v];
  const blocks = sizes.map(() => []);
  let at = 0;
  for (let i = 0; i < Math.max(...sizes); i++) sizes.forEach((s, b) => { if (i < s) blocks[b].push(words[at++]); });
  const data = blocks.flat();
  for (let i = 0; i < ec; i++) blocks.forEach((b) => b.push(words[at++]));
  let clean = at === TOTAL[v];
  for (const b of blocks) for (let i = 0, a = 1; i < ec; i++, a = gmul(a, 2)) if (b.reduce((s, w) => gmul(s, a) ^ w, 0)) clean = false;
  const stream = data.map((b) => b.toString(2).padStart(8, "0")).join("");
  const lenBits = v < 10 ? 8 : 16, len = parseInt(stream.slice(4, 4 + lenBits), 2);
  const bytes = [];
  for (let i = 0; i < len; i++) bytes.push(parseInt(stream.slice(4 + lenBits + i * 8, 12 + lenBits + i * 8), 2));
  return { v, level, mask, clean, mode: stream.slice(0, 4), text: Buffer.from(bytes).toString("utf8") };
}
const matrixOf = (body) => {
  const rows = body.split("\n").map((r) => [...r].map((ch) => (ch === QR.QR_DARK ? 1 : ch === QR.QR_WHITE ? 0 : NaN)));
  return { rows, inner: rows.slice(QR.QR_QUIET, -QR.QR_QUIET).map((r) => r.slice(QR.QR_QUIET, -QR.QR_QUIET)) };
};
const scan = (body) => readQr(matrixOf(body).inner);

// 1. Encoder
{
  const seen = [];
  let same = true, clean = true;
  for (let v = 3; v <= 10; v++) for (const len of [QR.qrCapacity(v), v === 3 ? 1 : QR.qrCapacity(v - 1) + 1]) {
    const text = Array.from({ length: len }, (_, i) => String.fromCharCode(33 + ((i * 37 + v) % 94))).join("");
    const q = QR.encodeQr(text), back = readQr(q.modules);
    seen.push(q.version);
    same &&= back.text === text && back.mode === "0100" && back.level === 1 && back.mask === q.mask && q.version === v && back.v === v;
    clean &&= back.clean;
  }
  ok(same, `every version V3..V10 reads back at its smallest and largest payload (${[...new Set(seen)].join(",")})`);
  ok(clean, "all Reed-Solomon syndromes are zero in every block, V10's uneven blocks included");
  ok([3, 9, 10].map(QR.qrCapacity).join() === "53,230,271", "byte capacities at level L: V3 53, V9 230, V10 271");
  let threw = false;
  try { QR.encodeQr("x".repeat(272)); } catch { threw = true; }
  ok(threw, "a payload over 271 bytes is refused");
  ok(Buffer.from(QR.utf8Bytes("ñ☺😀\ud800")).toString("hex") === Buffer.from("ñ☺😀\ufffd").toString("hex") && readQr(QR.encodeQr("ñandú ☺ 😀").modules).text === "ñandú ☺ 😀", "UTF-8 text survives, a broken surrogate becomes U+FFFD");

  const { modules: m, size: n, version } = QR.encodeQr("x".repeat(140));
  const finder = (r0, c0) => [0, 1, 2, 3, 4, 5, 6].every((r) => [0, 1, 2, 3, 4, 5, 6].every((c) => {
    const ring = Math.max(Math.abs(r - 3), Math.abs(c - 3));
    return m[r0 + r][c0 + c] === (ring === 2 ? 0 : 1);
  }));
  const light = [0, 1, 2, 3, 4, 5, 6, 7].every((i) => !m[7][i] && !m[i][7] && !m[7][n - 1 - i] && !m[i][n - 8] && !m[n - 8][i] && !m[n - 1 - i][7]);
  ok(version === 7 && n === 45 && finder(0, 0) && finder(0, n - 7) && finder(n - 7, 0) && light, "three 7x7 finders with light separators");
  let timing = true;
  for (let i = 8; i < n - 8; i++) timing &&= m[6][i] === (i % 2 ? 0 : 1) && m[i][6] === (i % 2 ? 0 : 1);
  ok(timing && m[n - 8][8] === 1, "timing patterns alternate and the dark module is set");
  let info = 0;
  for (let i = 17; i >= 0; i--) info = (info << 1) | m[Math.floor(i / 3)][n - 11 + (i % 3)];
  ok(info === 0x07c94, `V7 version information is 0x07C94 (0x${info.toString(16)})`);

  const { rows } = matrixOf(QR.qrText("x".repeat(140)));
  const q = QR.QR_QUIET;
  ok(q === 2 && rows.length === n + 4 && rows.every((r) => r.length === n + 4 && r.every((x) => x === 0 || x === 1)), "one glyph per module, only the white and the dark tile, no colour codes");
  ok(rows.every((r, i) => (i < q || i >= n + q ? r.every((x) => !x) : r.slice(0, q).concat(r.slice(-q)).every((x) => !x))), "2 white modules on every side");
  ok(QR.QR_WHITE === "\uE284" && QR.QR_DARK === "\uE2CA", "tiles U+E284 and U+E2CA");
  const long = QR.qrPayload("H", [["a", "§cred text\n☺"], ["b", "y".repeat(500), 400], ["c", "lost"]]);
  ok(long.startsWith("H a=red_text_ b=yyy") && long.length === QR.QR_MAX_BYTES && !long.includes("c="), "payloads are ASCII, cut at 220 bytes, and drop what does not fit");
}

// 2. Player with a live map
const w = new World();
w.base = (x, y) => y < 64 ? "minecraft:stone" : y === 64 ? "minecraft:grass_block" : "minecraft:air";
const mk = (id) => {
  const p = mkPlayer(id, w, 0.5, 0.5);
  p.location = { x: 0.5, y: 65, z: 0.5 };
  p.titles = []; p.bars = []; p.msgs = [];
  p.sendMessage = (t) => p.msgs.push(String(t));
  p.queries = 0;
  p.onScreenDisplay = { ...p.onScreenDisplay, setTitle(t, o) { p.titles.push({ t, s: o?.subtitle ?? "" }); }, setActionBar(t) { p.bars.push(String(t)); } };
  Object.assign(CFG.getCfg(p), { minimap: true, giantMap: false, mapView: 1, mobHp: 0, idiotMeter: false, poopMeter: false, eventTimer: false });
  return p;
};
const pl = mk("diag_p"), other = mk("diag_q");
const draw = (p) => { system.currentTick += 40; HUD.hudTick(p, system.currentTick, [pl, other]); return p.titles.at(-1); };
UTIL.warnOnce("diag-§ctest-warning", new Error("boom"));

// 3. Payloads: typical and worst case
{
  const p1 = PD.packQrPayload(pl, 0), p2 = PD.packQrPayload(pl, 1), z = ZD.zooQrPayload();
  const has = (s, keys) => keys.every((k) => s.includes(` ${k}=`));
  ok(p1.startsWith(`QOL1/2 v=${PD.PACK_VERSION} `) && has(p1, ["dim", "pos", "map", "c", "sh", "fs", "sz", "z", "eng", "proj", "ptr", "btn", "jade", "cmp", "idiot", "avg", "p95", "max", "pace", "ui", "key", "fr"]), `Pack QR 1/2 carries map, controls, perf and UI caps (${p1.length} bytes)`);
  ok(p2.startsWith(`QOL2/2 v=${PD.PACK_VERSION} `) && has(p2, ["sp", "rate", "wild", "prot", "van", "al", "bl", "as", "clr", "off", "zoo", "st", "b", "fail", "zerr", "W", "w"]) && p2.includes("w=diag-test-"), `Pack QR 2/2 carries spawns, zoo and warning tags (${p2.length} bytes)`);
  ok(z.startsWith(`QOLZOO v=${PD.PACK_VERSION} ok=NONE`) && has(z, ["st", "dim", "ta", "tile", "build", "hub", "mobs", "errs"]), `Zoo QR carries stage, dimension, tile, build and mobs (${z.length} bytes)`);

  const far = mk("diag_far");
  far.location = { x: -29999999, y: -64, z: -29999999 };
  Object.assign(CFG.getCfg(far), { mapSize: 2, mapZoom: 4, mapShape: 2, idiotMeter: true });
  SP.spawnStats.lastErr = "Error: something very long went wrong in here ".repeat(3);
  Object.assign(SP.spawnStats, { allowed: 123456, blocked: 123456, assisted: 12345, cleared: 12345 });
  for (let i = 0; i < 5; i++) UTIL.warnOnce(`long-warning-tag-number-${i}`, "x".repeat(90));
  ZD.markStage("a-very-long-stage-name-indeed", { reason: "reason ".repeat(30), tile: { i: 23, n: 23, tries: 999, taErr: "ta ".repeat(40) }, build: { done: 12345, total: 12345, fail: 999, firstErr: "fill ".repeat(30) } });
  for (let i = 0; i < 8; i++) ZD.recordErr(`stage-${i}`, "e".repeat(119));
  const worst = [PD.packQrPayload(far, 0), PD.packQrPayload(far, 1), ZD.zooQrPayload()];
  ok(worst.every((t) => /^[\x20-\x7e]+$/.test(t) && t.length <= 220 && QR.encodeQr(t).version <= 9 && scan(QR.qrText(t)).text === t), `worst-case payloads stay ASCII, <= 220 bytes and <= V9 (${worst.map((t) => `${t.length}b/V${QR.encodeQr(t).version}`).join(", ")})`);
  ok(worst[0].includes(" ui=") && worst[1].includes(" W=") && worst[2].includes(" errs=8"), "worst case still keeps every counted fact");
  SP.spawnsReset();
  ZD.diagReset();
}

// 4. Cards
{
  const c1 = PD.formatPackDiagCard(pl), c2 = PD.formatPackDiagCardPage2(pl), cz = ZD.formatZooDiagCard();
  ok(["Map:", "Perf:", "Controls:", "UI Caps:", "Spawns:", "Zoo:"].every((k) => plain(c1).includes(k)), "card page 1: map, perf, controls, UI caps, pointer to page 2");
  ok(["Spawns:", "Nearby:", "Zoo:", "Warnings:"].every((k) => plain(c2).includes(k)), "card page 2: spawns, zoo, warnings");
  ok(["Status:", "Dim:", "Tile:", "Build:", "Hub:", "Mobs:", "Errors:"].every((k) => plain(cz).includes(k)), "zoo card shows every section");
  ok([c1, c2, cz].every((c) => !/§[078]/.test(c)), "cards use bright colours only");
}

// 5. Live strip
{
  HUD.hudForget(pl.id);
  const off = draw(pl);
  const reads = { n: 0 };
  const real = pl.dimension.getEntities;
  ok(!PD.isDiagHudOn(pl.id) && PD.formatDiagHudLine(pl) === "" && !off.s.includes("[DIAG]"), "strip is off by default");
  PD.setDiagHud(pl.id, true);
  pl.dimension.getEntities = (...a) => { reads.n++; return real?.apply(pl.dimension, a) ?? []; };
  const line = PD.formatDiagHudLine(pl);
  pl.dimension.getEntities = real;
  ok(line.split("\n").length === 2 && /^\[DIAG\] \d+\.\d+ [\d.]+\/\d+ms \dt \S+\/\S+ \dx\nscripts=[\d.]+\/\d+ms world=[\d.]+ p\db\dj\ds\d zoo=(OK|FAIL|NONE) W=\d+ \S+$/.test(plain(line)), `strip has 2 compact lines (${plain(line).replace("\n", " | ")})`);
  ok(reads.n === 0, "strip runs no entity query");
  ok(!/§.§./.test(line), "strip never forms a two-code subtitle command");
  const on = draw(pl), foreign = draw(other);
  ok(on.s.startsWith("qolbarTR") && on.s.includes("[DIAG]") && on.t.startsWith("qolmapTR"), "the map's subtitle carries the strip");
  ok(!foreign.s.includes("[DIAG]"), "other players do not see it");
  const seenTick = system.currentTick;
  const cached = PD.formatDiagHudLine(pl);
  CFG.getCfg(pl).mapZoom = 3;
  system.currentTick = seenTick + 5;
  const soon = PD.formatDiagHudLine(pl);
  system.currentTick = seenTick + 40;
  ok(soon === cached && PD.formatDiagHudLine(pl).includes(" 3x"), "strip refreshes at most every 10 ticks");
  CFG.getCfg(pl).mapZoom = 1;
  CFG.getCfg(pl).minimap = false;
  const bare = draw(pl);
  ok(bare.t === "qolmapOFF" && bare.s.startsWith("qolbarTR0§b[DIAG]") && bare.s.includes("Off/"), "strip shows without the map");
  Object.assign(CFG.getCfg(pl), { minimap: true, mapPointer: 2 });
  HUD.hudForget(pl.id);
  const after = draw(pl);
  ok(!PD.isDiagHudOn(pl.id) && !after.s.includes("[DIAG]") && after.s === off.s, "hudForget clears it and the subtitle is the same as before");
}

// 6. Pack menu
const pick = (label) => (form) => ({ canceled: false, selection: form.buttons.findIndex((b) => plain(b).startsWith(label)) });
const run = async (fn, ...answers) => {
  globalThis.__shown = []; globalThis.__modals = []; globalThis.__answers = answers; globalThis.__modalAnswers = [];
  fn();
  await settle(answers.length * 2 + 4);
  return globalThis.__shown;
};
{
  let backs = 0;
  const open = () => PD.showPackDiagnostics(pl, () => { backs++; });
  let s = await run(open);
  ok(s[0].buttons.map((b) => plain(b).split("\n")[0]).join("|") === "Diagnostic QR Code|Live HUD Diag: OFF|Record Bug Clip (HUD + Chat)|Screenshot Cards (Page 1 & 2)|Test Overworld Spawn Roll|Run 5s Zoo Probe|Write JSON to the Content Log|Copy JSON (PC Keyboard Only)|Performance|Map Signs Check|Sharp Map Check|Back" && backs === 1, "pack menu leads with phone actions, PC copy last");

  s = await run(open, pick("Diagnostic QR"), pick("Next QR"), pick("Prev QR"), pick("Live HUD: OFF"), pick("Screenshot Card"), pick("Next Page"), pick("QR Code"), pick("Back"));
  const titles = s.map((f) => f.title);
  ok(titles.join("|") === ["Pack Diagnostics", "§q§x§rPack Diagnostic QR 1/2", "§q§x§rPack Diagnostic QR 2/2", "§q§x§rPack Diagnostic QR 1/2", "§q§x§rPack Diagnostic QR 1/2", "Telemetry Card 1/2 (Screenshot)", "Telemetry Card 2/2 (Screenshot)", "§q§x§rPack Diagnostic QR 2/2", "Pack Diagnostics"].join("|"), `QR 1/2 <-> 2/2, card pages and back (${titles.map(plain).join(" > ")})`);
  ok(scan(s[1].body).text.startsWith("QOL1/2 ") && scan(s[2].body).text.startsWith("QOL2/2 ") && s[1].buttons.length === 5, "both QR screens read back as their payload and have 5 buttons");
  ok(plain(s[4].buttons[2]) === "Live HUD: ON" && PD.isDiagHudOn(pl.id), "Live HUD switches from the QR screen");

  await run(open, pick("Live HUD Diag: ON"));
  ok(!PD.isDiagHudOn(pl.id), "Live HUD switches off from the menu");

  const warn = console.warn; let logged = "";
  console.warn = (m) => { logged = String(m); };
  s = await run(open, pick("Diagnostic QR"), pick("Write JSON"));
  console.warn = warn;
  ok(logged.startsWith("[QOL_DIAG_JSON] ") && JSON.parse(logged.slice(16)).v === 2 && s[2]?.title === s[1].title, "Log Content Log writes the JSON and stays on the QR");

  await run(open, pick("Copy JSON"));
  ok(JSON.parse(globalThis.__modals[0].controls.find((c) => c[0] === "text")[3].defaultValue).pack === PD.PACK_VERSION, "PC copy box holds the full JSON");
}

{
  let s = await run(() => MENU.openDiagMenu(pl), pick("Performance"), pick("Count From Now"), pick("Live HUD"), pick("Back"));
  ok(s.map((f) => f.title).join("|") === "Pack Diagnostics|Performance|Performance|Performance|Pack Diagnostics" && /Script loops:/.test(s[1].body) && /Device:/.test(s[1].body) && /No performance test yet/.test(s[1].body) && !/§[078]/.test(s[1].body), "the performance page: loops, device and test, in bright colours");
  ok(PD.isDiagHudOn(pl.id), "its Live HUD button works"); PD.setDiagHud(pl.id, false);
  pl.msgs.length = 0;
  s = await run(() => MENU.openDiagMenu(pl), pick("Performance"), pick("Run the Performance Test"), pick("Go There"));
  ok(s.length === 3 && /Go to Tests/.test(s[2].title) && draw(pl) && draw(pl).t.startsWith("qolmapTR"), "starting the test asks first, leaves no form open and brings the HUD back");
}

// 7. Record Bug Clip, from /qol:diag and from inside the Control Center
{
  const viaCenter = () => MENU.openMenu(pl);
  for (const [name, open, ...path] of [["/qol:diag", () => MENU.openDiagMenu(pl)], ["Control Center", viaCenter, pick("World & Cheats"), pick("Pack Diagnostics")]]) {
    PD.setDiagHud(pl.id, false);
    pl.msgs.length = 0; pl.bars.length = 0;
    const s = await run(open, ...path, pick("Record Bug Clip"));
    const last = s.at(-1);
    draw(pl);
    const hud = draw(pl);
    ok(last.title === "Pack Diagnostics" && pl.msgs.length === 4 && pl.msgs[0].includes("[DIAG]") && pl.bars.some((b) => b.includes("Live HUD Diag ON")), `${name}: Record Bug Clip prints 4 chat lines and leaves no form open`);
    ok(hud.t.startsWith("qolmapTR") && hud.s.includes("[DIAG]"), `${name}: the strip is on the very next HUD frames`);
    await run(() => MENU.openDiagMenu(pl)); // opened and closed
    ok(draw(pl).t.startsWith("qolmapTR"), `${name}: the HUD is there after the next menu closes`);
  }
  PD.setDiagHud(pl.id, false);
}

// 8. Zoo menu
{
  ZD.startDiag(pl, undefined, { stage: "tile-load", loadMode: "manager" });
  ZD.recordErr("tile", "Too many ticking areas");
  ZD.finishDiag(false, "hub tile did not load");
  let backs = 0, busy = 0;
  const open = () => ZD.showZooDiagnostics(pl, () => { backs++; });
  const no = () => { busy++; return { canceled: true, cancelationReason: "UserBusy" }; };
  let s = await run(open, no, no, () => ({ canceled: true, cancelationReason: "UserClosed" }));
  ok(busy === 2 && backs === 1 && s.length === 3, "zoo menu tries again on UserBusy");
  ok(s[0].buttons.map((b) => plain(b).split("\n")[0]).join("|") === "Zoo QR Code|Zoo Screenshot Card|Write JSON to the Content Log|Run 5s Zoo Probe|Send JSON to Chat|Copy JSON (PC Only)|Back", "zoo menu order");
  backs = 0;
  s = await run(open, ...Array(40).fill(() => ({ canceled: true, cancelationReason: "UserBusy" })));
  await settle(60);
  ok(s.length === 21 && backs === 1, `zoo menu gives up after 20 retries (${s.length} shows)`);

  s = await run(open, pick("Zoo QR Code"), pick("Screenshot Card"), pick("QR Code"), pick("Back"));
  const read = scan(s[1].body).text;
  ok(s[1].title === "§q§x§rZoo Diagnostic QR" && read === ZD.zooQrPayload() && read.includes("ok=FAIL st=tile-load") && read.includes("e1=tile:Too_many_ticking_areas"), `zoo QR reads back (${read.length} bytes)`);
  ok(s[2].title === "Zoo Card (Screenshot)" && s[2].body.includes("Too many ticking areas") && s[4].title === "Zoo Diagnostics", "zoo card opens from the QR and Back returns to the menu");

  const warn = console.warn; let logged = "";
  console.warn = (m) => { logged = String(m); };
  await run(open, pick("Write JSON"));
  console.warn = warn;
  ok(logged.startsWith("[QOL_ZOO_JSON] ") && JSON.parse(logged.slice(15)).stage === "tile-load", "zoo JSON goes to the Content Log");
  pl.msgs.length = 0;
  await run(open, pick("Send JSON to Chat"));
  ok(pl.msgs[0]?.startsWith("§7[ZOO 1/"), "zoo JSON goes to chat in numbered lines");
  await run(open, pick("Copy JSON"));
  ok(JSON.parse(globalThis.__modals[0].controls.find((c) => c[0] === "text")[3].defaultValue).stage === "tile-load", "zoo PC copy box holds the JSON");
}

// 9. Dialog JSON
{
  const sf = JSON.parse(readFileSync(`${RP}/ui/server_form.json`, "utf8"));
  const routes = Object.fromEntries(sf.long_form.controls.map((c) => { const [k, v] = Object.entries(c)[0]; return [k.split("@")[0], v.bindings.find((b) => b.target_property_name === "#visible").source_property_name]; }));
  // "(not ((a - 'x') = a))" and "((a - 'x') = a)": a route matches when one of its strings is in the title
  const shows = (name, title) => {
    const src = routes[name], hit = [...src.matchAll(/'([^']+)'/g)].some((m) => title.includes(m[1]));
    return src.startsWith("(not") ? hit : !hit;
  };
  const open = (title) => Object.keys(routes).filter((k) => shows(k, title)).join();
  ok(open("§q§x§rPack Diagnostic QR 1/2") === "qol_diag_qr_form", `§q§x opens only the QR dialog (${open("§q§x§rPack Diagnostic QR 1/2")})`);
  ok(open("Pack Diagnostics") === "qol_list_form" && open("§q§3§rMap") === "qol_grid_form" && open("§q§m4§rTome") === "qol_codex_form" && open("§q§wWheel") === "qol_wheel_form" && open("§q§f§rKing") === "qol_ficha_form", "every other title keeps its own dialog");

  const own = Object.entries(sf).filter(([k]) => k.startsWith("qol_diag_qr_"));
  const nodes = [];
  const walk = (o, key = "") => { if (o && typeof o === "object") { nodes.push([key, o]); for (const [k, v] of Object.entries(o)) walk(v, k); } };
  own.forEach(([k, v]) => walk(v, k));
  ok(own.length === 5 && nodes.every(([, o]) => o.type !== "grid") && nodes.every(([, o]) => !Array.isArray(o) || o.every((x) => typeof x !== "string" || (!x.startsWith("$") && x !== "fill"))), "no grid, no $variable in an array, no fill");
  const dlg = sf["qol_diag_qr_dialog@common_dialogs.main_panel_no_buttons"];
  ok(dlg.size.join() === "94%,92%" && dlg.max_size.join() === "540,320" && dlg.min_size.join() === "280,200" && dlg.$child_control === "server_form.qol_diag_qr_panel" && JSON.stringify(sf.qol_diag_qr_title_label).includes("- '§q§x§r') - '§q§x')"), "dialog size, chrome and title without the marker");
  const btn = JSON.stringify(sf.qol_diag_qr_button);
  ok(btn.includes("common_buttons.dark_content_button") && ["$hover_button_texture", "$dark_border_hover_color", "$pressed_button_texture", '"$dark_border_pressed_color":[0.84,0.68,0.38]'].every((k) => btn.includes(k)), "buttons have hover and gold pressed overrides");

  const box = sf.qol_diag_qr_box, labels = box.controls.map((c) => Object.values(c)[0]);
  ok(box.texture === "textures/ui/qol_flash" && labels.length === 2 && labels[0].offset.join() === "0,0" && labels[1].offset.join() === `${labels[1].font_scale_factor},0` && labels.every((l) => l.text === "#form_text" && l.shadow === false && l.line_padding === -1 && l.color.join() === "1,1,1"), "white box with two copies of the code, one font pixel apart (the gap between glyphs)");
  // Reference phone: 1600x718 at 2.8 px per UI unit. The vanilla dialog takes 31 px of height and 16 of width; one glyph is 11.112 x 9.295 per unit of scale.
  const k = labels[0].font_scale_factor;
  const boxW = (Math.min(540, 1600 / 2.8 * 0.94) - 16) * 0.64 - 6, boxH = Math.min(320, 718 / 2.8 * 0.92) - 31 - 8;
  const quiet = { x: (boxW - 53 * 11.112 * k) / 2 / (11.112 * k), y: (boxH - 53 * 9.295 * k) / 2 / (9.295 * k) };
  ok(quiet.x >= 4 && quiet.y >= 4, `V9 fits a phone's box with >= 4 white modules on each side (x ${quiet.x.toFixed(1)}, y ${quiet.y.toFixed(1)}, box ${boxW.toFixed(0)}x${boxH.toFixed(0)})`);
  ok(5 * sf.qol_diag_qr_button.size[1] <= boxH, "five buttons fit beside it without scrolling");
}

console.log(fails ? `\n${fails} FAILED` : "\nall passed");
process.exit(fails ? 1 : 0);
