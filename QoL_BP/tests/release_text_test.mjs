// The text of a release: a small one goes out with its one line, a big one with the text below the --- of tools/NEXT.md. Made-up versions in a folder of its own.
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, copyFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { execFileSync } from "node:child_process";
let bad = 0; const ok = (c, t) => { if (!c) bad++; console.log((c ? "ok   " : "FAIL ") + t); };
const T = mkdtempSync(join(tmpdir(), "release-")), at = (f) => join(T, f), read = (f) => readFileSync(at(f), "utf8"), write = (f, s) => writeFileSync(at(f), s);
const run = (...a) => execFileSync("python3", a, { cwd: T, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
const INSTALL = "\n\n**To install:** download `Hortomans_Idiotic_Pack.mcaddon` below and open it with Minecraft Bedrock.\n";
try {
  for (const d of ["tools", "QoL_BP/scripts", "QoL_RP"]) mkdirSync(at(d), { recursive: true });
  for (const f of ["raise_version.py", "release.py", "ANNOUNCEMENT.md"]) copyFileSync(process.env.QOL_BP + "/../tools/" + f, at("tools/" + f));
  const v = '"version": [1, 0, 0]';
  write("QoL_BP/scripts/pack_diag.js", 'PACK_VERSION = "1.0.0"'); write("QoL_BP/manifest.json", `{"header": {${v}}, "a": {${v}}, "b": {${v}}, "c": {${v}}}`); write("QoL_RP/manifest.json", `{"header": {${v}}, "a": {${v}}}`);
  write("README.md", "1.0.0 1.0.0"); write("FEATURES.md", "up to version 1.0.0"); write("CHANGELOG.md", "# Changelog\n- **1.0.0**: first.\n");
  const raise = (n, next) => { write("tools/NEXT.md", next); run("tools/raise_version.py", n); run("tools/release.py", "notes"); return read("dist/notes.md"); };

  ok(raise("1.0.1", "# what it is for\nsmall one,\nin two lines.\n") === "Small one, in two lines." + INSTALL, "a small release: its one line and how to install, nothing else");
  const long = "Two lines\nthat tell it.\n\n## Big\n- **One** · Alfaro.\n\n---\n\n## Technical details\nlast";
  const big = raise("1.1.0", `# what it is for\nthe short line.\n---\n${long}\n`);
  ok(big === long + INSTALL, "a big release: its whole text, headings, empty lines and a later --- kept");
  ok(read("CHANGELOG.md").startsWith("# Changelog\n- **1.1.0**: the short line.\n- **1.0.1**: small one, in two lines.\n"), "the changelog keeps one line for each");
  ok(!/short line|Big/.test(read("tools/NEXT.md")) && read("tools/NEXT.md").split("\n").every((l) => !l || l.startsWith("#")), "NEXT.md is empty again");
  ok(raise("1.1.1", "a fix.\n") === "A fix." + INSTALL, "the small one after a big one does not repeat its text");
} finally { rmSync(T, { recursive: true, force: true }); }
console.log(bad ? `${bad} FAIL` : "all good");
