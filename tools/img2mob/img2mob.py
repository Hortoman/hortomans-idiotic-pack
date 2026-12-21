#!/usr/bin/env python3
"""img2mob: pictures of a mob -> a Mob Forge `mobspec1` model with measured quality numbers.
  build   python3 img2mob.py build --name skull --front f.png [--side s.png] [--top t.png] --height 32 [--boxes 30] [--symmetric and|or] [--parts parts.json] [--out dir]
  render  python3 img2mob.py render model.mobspec.json out.png [--labels]        (4 views + top of ANY mobspec1, no browser needed)
  selftest python3 img2mob.py selftest                                           (reconstructs known models from their own silhouettes and prints the accuracy)
Full procedure and rules: docs/REVERSE_ENGINEERING.md"""
import argparse, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--name", required=True); b.add_argument("--front", required=True); b.add_argument("--side"); b.add_argument("--top")
    b.add_argument("--height", type=float, default=32, help="height of the mob in model px (16 = 1 block)"); b.add_argument("--width", type=float); b.add_argument("--depth", type=float)
    b.add_argument("--side-facing", default="right", choices=["left", "right"]); b.add_argument("--top-facing", default="up", choices=["up", "down"])
    b.add_argument("--boxes", type=int, default=24); b.add_argument("--symmetric", choices=["and", "or"]); b.add_argument("--profile", default="ellipse", choices=["ellipse", "slab"])
    b.add_argument("--parts"); b.add_argument("--stats"); b.add_argument("--palette", type=int, default=0); b.add_argument("--out", default="out")
    b.add_argument("--seg-mode", default="auto", choices=["auto", "alpha", "border", "grabcut"]); b.add_argument("--seg-tol", default="28", help="number (Lab distance) or auto (Otsu)"); b.add_argument("--mask", help="hand-made mask picture for the FRONT view (white = mob)"); b.add_argument("--keep-border", action="store_true"); b.add_argument("--min-vol", type=int, default=2)
    pr = sub.add_parser("prep", help="only cut out the pictures and show the masks (CHECK THIS before building)"); pr.add_argument("pictures", nargs="+"); pr.add_argument("--out", default="out")
    pr.add_argument("--seg-mode", default="auto", choices=["auto", "alpha", "border", "grabcut"]); pr.add_argument("--seg-tol", default="28"); pr.add_argument("--keep-border", action="store_true"); pr.add_argument("--mask")
    r = sub.add_parser("render"); r.add_argument("spec"); r.add_argument("out"); r.add_argument("--labels", action="store_true"); r.add_argument("--size", type=int, default=300)
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "build":
        from pipeline import build
        parts = json.load(open(a.parts)) if a.parts else None; stats = json.loads(a.stats) if a.stats else None
        sp, rep = build(a.name, a.front, a.side, a.top, a.height, a.width, a.depth, a.side_facing, a.top_facing, a.symmetric, a.boxes, a.profile, parts, {"mode": a.seg_mode, "tol": (a.seg_tol if a.seg_tol == "auto" else float(a.seg_tol)), "mask_file": a.mask, "keep_border": a.keep_border}, a.palette, stats, out=a.out, min_vol=a.min_vol)
        print(json.dumps({k: v for k, v in rep.items() if k != "box_table"}, indent=1)); print(f"files in {a.out}/: {a.name}.mobspec.json  {a.name}.compare.png  {a.name}.boxes.png  {a.name}.report.json")
    elif a.cmd == "prep":
        import numpy as np
        from common import load_rgba, segment, palette
        os.makedirs(a.out, exist_ok=True)
        for pth in a.pictures:
            rgba = load_rgba(pth); m = segment(rgba, mode=a.seg_mode, tol=(a.seg_tol if a.seg_tol == "auto" else float(a.seg_tol)), mask_file=a.mask, keep_border=a.keep_border)
            ov = rgba[..., :3].copy(); ov[~m] = (ov[~m] * 0.25 + np.array([255, 0, 255]) * 0.75).astype(np.uint8)
            o = os.path.join(a.out, os.path.splitext(os.path.basename(pth))[0] + ".mask.png"); cv2.imwrite(o, ov[:, :, ::-1])
            ys, xs = np.where(m); print(f"{pth}: mob = {m.mean() * 100:.1f}% of the picture, box {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1} px, palette {[c for c, f in palette(rgba[..., :3], m, 5)]} -> {o}")
    elif a.cmd == "render":
        from render import four_views
        cv2.imwrite(a.out, four_views(json.load(open(a.spec)), a.size, a.labels)[:, :, ::-1]); print(a.out)
    elif a.cmd == "selftest":
        import selftest; sys.exit(selftest.run())
if __name__ == "__main__": main()
