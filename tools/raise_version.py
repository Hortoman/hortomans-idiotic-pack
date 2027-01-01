"""Everything a push needs to become a release: python3 tools/raise_version.py 2.107.0      then commit "2.107.0: what changed" and push to main; GitHub does the rest.
Takes the text of the version from tools/NEXT.md (one paragraph, players read it), puts it on top of CHANGELOG.md, writes the number in all its places and empties NEXT.md.
A big release has its whole text below a line --- in NEXT.md: that goes into tools/ANNOUNCEMENT.md, which becomes the text of the release page."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; NEXT = ROOT / "tools/NEXT.md"
def main(new):
    if not re.fullmatch(r"\d+\.\d+\.\d+", new): sys.exit("a version looks like 2.107.0")
    short, _, told = NEXT.read_text(encoding="utf-8").partition("\n---\n")
    text = " ".join(l.strip() for l in short.splitlines() if l.strip() and not l.startswith("#"))
    if not text: sys.exit("tools/NEXT.md says nothing about this version")
    old = re.search(r'PACK_VERSION = "([\d.]+)"', (ROOT / "QoL_BP/scripts/pack_diag.js").read_text(encoding="utf-8"))[1]
    if tuple(map(int, new.split("."))) <= tuple(map(int, old.split("."))): sys.exit(f"it is {old} already")
    comma = lambda v: f'"version": [{v.replace(".", ", ")}]'; todo = {}
    for f, a, b, n in (("QoL_BP/scripts/pack_diag.js", old, new, 1), ("QoL_BP/manifest.json", comma(old), comma(new), 4), ("QoL_RP/manifest.json", comma(old), comma(new), 2), ("README.md", old, new, 2), ("FEATURES.md", f"up to version {old}", f"up to version {new}", 1), ("CHANGELOG.md", "# Changelog\n", f"# Changelog\n- **{new}**: {text}\n", 1)):
        s = (ROOT / f).read_text(encoding="utf-8")
        if s.count(a) != n: sys.exit(f"{f}: {n} times expected, found {s.count(a)}: {a}. Nothing was changed")
        todo[f] = s.replace(a, b)
    for f, s in todo.items(): (ROOT / f).write_text(s, encoding="utf-8")
    if told.strip(): (ROOT / "tools/ANNOUNCEMENT.md").write_text(f"# {new}\n{told.strip()}\n", encoding="utf-8")
    NEXT.write_text("# What the next version brings, for players. raise_version.py puts it into CHANGELOG.md. A big release: its whole text below a line ---, see .synaptic/knowledge/building/release-text.md\n", encoding="utf-8"); print(f"{old} -> {new}")
if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
