// Does the download grow by more than 3 MB, or the pictures in memory by more than 10, without anybody saying so? Kind by kind, against tools/check/weight.json.
// It grew on purpose: SAY=1 sh tests/run_tests.sh weight_test.mjs writes the new figures; commit them with the thing that weighs, and say it in the changelog.
// The originals are weighed, each twin once: what tools/light/squeeze.py saves on top is not in here, nor are the structures, which git does not hold.
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { deflateRawSync } from "node:zlib";
import { join, relative } from "node:path";
const { QOL_RP, QOL_BP, SAY } = process.env, LEDGER = join(QOL_BP, "../tools/check/weight.json"), MOST = 3, MOST_MEMORY = 10;
const WORKSHOP = new Set(["banners_src", "design", "docs", "mobspecs", "tests", "structures", "__pycache__"]);
let bad = 0; const ok = (c, s) => { if (!c) bad++; console.log(c ? "ok  " : "FAIL", s); };
const walk = (d) => readdirSync(d, { withFileTypes: true }).flatMap((e) => e.isDirectory() ? (WORKSHOP.has(e.name) && d === QOL_BP ? [] : walk(join(d, e.name))) : [join(d, e.name)]);
export const faults = (was, now) => {
  const out = [], up = (k) => (now[k] ?? 0) - (was[k] ?? 0), sum = (o) => Object.entries(o).reduce((a, [k, v]) => a + (k === "memory" ? 0 : v), 0);
  for (const k of new Set([...Object.keys(was), ...Object.keys(now)])) if (up(k) > (k === "memory" ? MOST_MEMORY : MOST)) out.push(`${k}: ${was[k] ?? 0} -> ${now[k]} MB`);
  if (sum(now) - sum(was) > MOST) out.push(`the whole download: ${sum(was).toFixed(1)} -> ${sum(now).toFixed(1)} MB`);
  return out;
};
const now = {}, seen = new Set(), add = (k, n) => { now[k] = (now[k] ?? 0) + n; };
for (const [root, side] of [[QOL_RP, "RP"], [QOL_BP, "BP"]]) for (const f of walk(root)) {
  if (/\.(py|md)$/.test(f) || /\.DS_Store$/.test(f)) continue;
  const b = readFileSync(f), h = createHash("md5").update(b).digest("hex"), p = relative(root, f).split("/"), png = f.endsWith(".png");
  if (seen.has(h)) continue; seen.add(h);
  add(p.length > 1 ? (p[0] === "textures" && p.length > 2 ? `${side} pictures ${p[1]}` : `${side} ${p[0]}`) : `${side} rest`, png || f.endsWith(".ogg") ? b.length : deflateRawSync(b, { level: 6 }).length);
  if (png && p[0] === "textures") add("memory", b.readUInt32BE(16) * b.readUInt32BE(20) * 4);
}
for (const k in now) now[k] = Math.round(now[k] / 1e4) / 100;
if (SAY) { writeFileSync(LEDGER, JSON.stringify(Object.fromEntries(Object.entries(now).filter(([, v]) => v).sort((a, b) => b[1] - a[1])), null, 1) + "\n"); console.log("written:", now); process.exit(); }
const was = JSON.parse(readFileSync(LEDGER, "utf8")), f = faults(was, now);
ok(!f.length, f.length ? `grew without saying so (SAY=1 if on purpose): ${f.join("; ")}` : "nothing grew by more than it says");
ok(faults(was, { ...was, "RP sounds": was["RP sounds"] + 3.1 }).length === 2, "3.1 MB more sound: the kind and the whole are named");
ok(!faults(was, { ...was, "RP sounds": was["RP sounds"] + 2.9 }).length, "2.9 MB more passes");
ok(faults(was, { ...was, "RP sounds": was["RP sounds"] + 2, "RP animations": was["RP animations"] + 2 }).length === 1, "two kinds with 2 MB more each: the whole is named");
ok(faults(was, { ...was, "RP new": 3.5 }).length === 2, "a new kind of 3.5 MB is named");
ok(faults(was, { ...was, memory: was.memory + 11 }).length === 1, "11 MB more of pictures in memory are named");
ok(faults(was, { ...was, "RP sounds": was["RP sounds"] + 3.1, "RP animations": was["RP animations"] - 5 }).length === 1, "a gain elsewhere does not hide a kind that grew");
process.exit(bad ? 1 : 0);
