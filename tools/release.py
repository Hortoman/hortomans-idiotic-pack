"""Builds the .mcaddon of the version in the manifest, with its notes. GitHub runs it on every new version (.github/workflows/release.yml); it needs nobody.
    python3 tools/release.py          -> dist/Hortomans_Idiotic_Pack.mcaddon and dist/notes.md
Needs the Babel structures: cd QoL_BP && python3 babel_gen.py"""
import json, subprocess, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "dist"; NAME = "Hortomans_Idiotic_Pack.mcaddon"
# what makes the pack but the game never opens: it stays in the repository, not in the download
WORKSHOP = {"banners_src", "design", "docs", "mobspecs", "tests"}; SOURCES = {f"QoL_RP/textures/ui/qol_{n}.png" for n in ("idiot", "map_frame_circ", "map_frame_sq", "map_frame_huge", "map_pill_bg", "map_btn_open", "map_btn_closed", "hud_btn_pressed")}   # drawn from or tested, never shown
def played(n): p = Path(n); return not (n in SOURCES or p.suffix in (".py", ".md") or (p.parts[0] == "QoL_BP" and p.parts[1] in WORKSHOP))
def version(): return ".".join(map(str, json.loads((ROOT / "QoL_BP" / "manifest.json").read_text(encoding="utf-8"))["header"]["version"]))
def notes(v):
    line = next((l for l in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines() if l.startswith(f"- **{v}**:")), None)
    if not line: sys.exit(f"CHANGELOG.md has no line for {v}")
    text = line.split(":", 1)[1].strip(); return f"{text[0].upper()}{text[1:]}\n\n**To install:** download `{NAME}` below and open it with Minecraft Bedrock.\n"
def files():
    """what git knows of the two packs and the game opens, and the structures, which are too big for git"""
    made = sorted((ROOT / "QoL_BP" / "structures").rglob("*.mcstructure"))
    if sum(f.name.startswith("babel_") for f in made) != 9 or not all(any(f.name.startswith(k) for f in made) for k in ("tomb_", "hell_")): sys.exit(f"{len(made)} structures, not all of Babel, the temple and what is below it: run babel_gen.py first")
    known = subprocess.run(["git", "ls-files", "-z", "QoL_BP", "QoL_RP"], cwd=ROOT, capture_output=True, check=True).stdout.decode().split("\0"); return [n for n in known if n and played(n)] + [str(p.relative_to(ROOT)) for p in made]
if __name__ == "__main__":
    v = version(); text = notes(v); OUT.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT / NAME, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z: [z.write(ROOT / n, n) for n in files()]
    (OUT / "notes.md").write_text(text, encoding="utf-8"); print(f"{v}: {len(zipfile.ZipFile(OUT / NAME).namelist())} files, {(OUT / NAME).stat().st_size / 1e6:.1f} MB")
