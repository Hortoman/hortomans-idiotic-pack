"""Memory of every picture of the resource pack: width x height x 4, which is what the game unpacks, however small the file.
    python3 tools/check/texture_budget.py [pack root] [--top 10]       needs pillow. Which limit it is held to: the budget in performance.md"""
import argparse, collections
from pathlib import Path
from PIL import Image
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("root", nargs="?", default=Path(__file__).resolve().parents[2]); a.add_argument("--top", type=int, default=10); a = a.parse_args()
T = Path(a.root) / "QoL_RP/textures"; mb, n, rows = collections.Counter(), collections.Counter(), []
for f in T.rglob("*"):
    if f.suffix.lower() not in (".png", ".tga", ".jpg"): continue
    with Image.open(f) as im: w, h = im.size
    name = f.relative_to(T); kind = name.parts[0]; m = w * h * 4 / 2 ** 20; mb[kind] += m; n[kind] += 1; rows.append((m, f"{w} x {h}", str(name)))
print(f"{sum(n.values())} pictures, {sum(mb.values()):.1f} MB")
for k, v in mb.most_common(): print(f"  {k:<14}{n[k]:>5} pictures {v:7.1f} MB")
print(f"the {a.top} largest:", *(f"{m:6.2f} MB  {s:<12} {f}" for m, s, f in sorted(rows, reverse=True)[:a.top]), sep="\n  ")
