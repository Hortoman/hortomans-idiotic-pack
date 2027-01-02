"""Builds the .mcaddon of the version in the manifest, with its notes. GitHub runs it on every new version (.github/workflows/release.yml); it needs nobody.
    python3 tools/release.py          -> dist/Hortomans_Idiotic_Pack.mcaddon and dist/notes.md
    python3 tools/release.py notes    -> only dist/notes.md, the text of the release page
That text is the line of CHANGELOG.md, or for a big release what raise_version.py put into tools/ANNOUNCEMENT.md under its number.
Needs the Babel structures: cd QoL_BP && python3 babel_gen.py
And for the packing (tools/light/one_sheet.py: one sheet for all coats; squeeze.py: same pictures, lighter clips): numpy, pillow and pyoxipng, whose ready-made files stop at some version of Python:
    uv run --python 3.12 --with numpy --with pillow --with pyoxipng==9.1.1 python tools/release.py"""
import hashlib, json, re, subprocess, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "dist"; NAME = "Hortomans_Idiotic_Pack.mcaddon"
# what makes the pack but the game never opens: it stays in the repository, not in the download
WORKSHOP = {"banners_src", "design", "docs", "mobspecs", "tests"}; SOURCES = {f"QoL_RP/textures/ui/qol_{n}.png" for n in ("idiot", "map_frame_circ", "map_frame_sq", "map_frame_huge", "map_pill_bg", "map_btn_open", "map_btn_closed", "hud_btn_pressed")}   # drawn from or tested, never shown
def played(n): p = Path(n); return not (n in SOURCES or p.suffix in (".py", ".md") or (p.parts[0] == "QoL_BP" and p.parts[1] in WORKSHOP))
def version(): return ".".join(map(str, json.loads((ROOT / "QoL_BP" / "manifest.json").read_text(encoding="utf-8"))["header"]["version"]))
def notes(v):
    line = next((l for l in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines() if l.startswith(f"- **{v}**:")), None)
    if not line: sys.exit(f"CHANGELOG.md has no line for {v}")
    number, _, told = (ROOT / "tools/ANNOUNCEMENT.md").read_text(encoding="utf-8").partition("\n")
    text = told.strip() if number == f"# {v}" else line.split(":", 1)[1].strip(); return f"{text[0].upper()}{text[1:]}\n\n**To install:** download `{NAME}` below and open it with Minecraft Bedrock.\n"
def files():
    """what git knows of the two packs and the game opens, and the structures, which are too big for git"""
    made = sorted((ROOT / "QoL_BP" / "structures").rglob("*.mcstructure"))
    if sum(f.name.startswith("babel_") for f in made) != 9 or not all(any(f.name.startswith(k) for f in made) for k in ("tomb_", "hell_", "factory_")): sys.exit(f"{len(made)} structures, not all of Babel, the temple, what is below it and the factory: run babel_gen.py first")
    known = subprocess.run(["git", "ls-files", "-z", "QoL_BP", "QoL_RP"], cwd=ROOT, capture_output=True, check=True).stdout.decode().split("\0"); return [n for n in known if n and played(n)] + [str(p.relative_to(ROOT)) for p in made]
def shared(names):
    """One copy of what is twice in the download: the statues of the zoo wear the same skins and models as the real mobs (13.6 MB of 98 in 2.103.0). The repository keeps both, so no make_*.py has to know. Gives back what goes in: {name: bytes}.
    Only things that nobody but an entity file names are dropped; whoever named the copy gets the name of the first one."""
    pack = {n: (ROOT / n).read_bytes() for n in names}; ent = [n for n in pack if n.startswith("QoL_RP/entity/")]; other = b"\n".join(b for n, b in pack.items() if n.endswith((".json", ".js", ".material")) and n not in ent and not n.startswith("QoL_RP/models/")).decode("utf-8", "ignore")
    def one(groups):
        for same in groups.values():
            first, *rest = sorted(same, key=lambda q: (q[0].count("look_"), q[0]))
            for word, file in rest:
                if re.search(re.escape(word) + r"(?![\w./])", other): continue
                for n in ent: pack[n] = pack[n].replace(f'"{word}"'.encode(), f'"{first[0]}"'.encode())
                del pack[file]
    skins, bodies = {}, {}
    for n, b in pack.items():
        if n.startswith("QoL_RP/textures/entity/") and n.endswith(".png"): skins.setdefault(hashlib.md5(b).digest(), []).append((n[7:-4], n))
        if n.startswith("QoL_RP/models/") and len(g := json.loads(re.sub(r"^\s*//.*$", "", b.decode("utf-8-sig"), flags=re.M)).get("minecraft:geometry", [])) == 1: word = g[0]["description"].pop("identifier"); bodies.setdefault(json.dumps(g[0], sort_keys=True), []).append((word, n))
    one(skins); one(bodies); have = {n.rsplit(".", 1)[0][7:] for n in pack if n.startswith("QoL_RP/textures/")}; geo = {i for n, b in pack.items() if n.startswith("QoL_RP/models/") for i in re.findall(r'"identifier"\s*:\s*"(geometry[^"]+)"', b.decode())}
    lost = [(n, w) for n in ent for w in re.findall(r'"((?:textures/entity/|geometry\.)[^"]+)"', pack[n].decode()) if ("qol" in w or "look_" in w) and w not in have | geo]
    if lost: sys.exit(f"sharing the copies lost something: {lost[:5]}")
    return pack
if __name__ == "__main__":
    v = version(); text = notes(v); OUT.mkdir(exist_ok=True); (OUT / "notes.md").write_text(text, encoding="utf-8")
    if sys.argv[1:] == ["notes"]: sys.exit()
    sys.path.insert(0, str(ROOT / "tools/light")); from squeeze import squeeze; from one_sheet import one_sheet
    names = files(); pack = shared(names); left = len(names) - len(pack); pack, coats = one_sheet(pack); pack, strays = squeeze(pack)
    with zipfile.ZipFile(OUT / NAME, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z: [z.writestr(n, b) for n, b in pack.items()]
    print(f"{left} copies left out; one sheet for the coats of {len(coats)} animals, {sum(c[2] - c[3] for c in coats) / 1e6:.1f} MB of memory less; clips rounded: {sum(v is not None for v in strays.values())} of {len(strays)}")
    print(f"{v}: {len(zipfile.ZipFile(OUT / NAME).namelist())} files, {(OUT / NAME).stat().st_size / 1e6:.1f} MB")
