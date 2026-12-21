"""img2mob / selftest: the kit is only worth trusting if it can rebuild models we KNOW. For each ground-truth mobspec (the add-on's own models) this renders front / side / top
pictures with the exact renderer, feeds them through the pipeline from PNG files (alpha background, like a real cut-out), and compares the result to the truth:
  sil = silhouette IoU of the rebuilt model against the reference pictures, 3D = volume IoU against the truth on a 0.5 px grid, colour = mean colour error on the front view."""
import json, os, sys, tempfile, time, glob
import numpy as np, cv2
from render import render_spec, spec_cubes
from pipeline import build

KEY = (1, 254, 3)
def png_with_alpha(spec, yaw, pitch, path, size=700):
    im = render_spec(spec, yaw, pitch, size, bg=KEY); m = ~np.all(im == np.array(KEY), axis=2)
    cv2.imwrite(path, np.dstack([im[:, :, ::-1], (m * 255).astype(np.uint8)])); return im, m

def occupancy(spec, lo, hi, step=0.5):
    xs = np.arange(lo[0], hi[0], step) + step / 2; ys = np.arange(lo[1], hi[1], step) + step / 2; zs = np.arange(lo[2], hi[2], step) + step / 2
    G = np.zeros((len(ys), len(xs), len(zs)), bool)
    for _, c in spec_cubes(spec):
        o, s = c["o"], c["s"]
        sx = (xs >= o[0]) & (xs < o[0] + s[0]); sy = (ys >= o[1]) & (ys < o[1] + s[1]); sz = (zs >= o[2]) & (zs < o[2] + s[2])
        G[np.ix_(sy, sx, sz)] = True
    return G

def height_of(spec): return max(c["o"][1] + c["s"][1] for _, c in spec_cubes(spec)) - min(c["o"][1] for _, c in spec_cubes(spec))

def run(models=None, boxes=40, quiet=False):
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.abspath(os.path.join(here, "..", ".."))
    files = models or sorted(glob.glob(os.path.join(root, "QoL_BP", "mobspecs", "*.mobspec.json")) + glob.glob(os.path.join(here, "examples", "*.mobspec.json")))
    rows = []; tmp = tempfile.mkdtemp()
    for f in files:
        truth = json.load(open(f)); n = truth["name"]; H = height_of(truth)
        _, fm = png_with_alpha(truth, 0, 0, f"{tmp}/{n}_f.png"); png_with_alpha(truth, 90, 0, f"{tmp}/{n}_s.png"); png_with_alpha(truth, 0, 90, f"{tmp}/{n}_t.png")
        cs = [c for _, c in spec_cubes(truth)]; lo = np.min([c["o"] for c in cs], 0) - 1; hi = np.max([np.array(c["o"]) + c["s"] for c in cs], 0) + 1
        for mode, kw in (("front+side+top", dict(side=f"{tmp}/{n}_s.png", top=f"{tmp}/{n}_t.png")), ("front+side", dict(side=f"{tmp}/{n}_s.png")), ("front only", dict(depth=round((hi[2] - lo[2]) * 0.6)))):
            t = time.time()
            sp, rep = build(n + "_rb", f"{tmp}/{n}_f.png", height=H, max_boxes=boxes, **kw, out=None, refine_rounds=2)
            # 3D IoU on a common 0.5 px grid (the rebuilt model is centred in x/z like the truth only up to a half voxel: align by bounding box centre)
            cr = [c for _, c in spec_cubes(sp)]; lo2 = np.min([c["o"] for c in cr], 0); hi2 = np.max([np.array(c["o"]) + c["s"] for c in cr], 0)
            shift = (np.array([(lo[0] + hi[0]) / 2, 0, (lo[2] + hi[2]) / 2]) - np.array([(lo2[0] + hi2[0]) / 2, 0, (lo2[2] + hi2[2]) / 2]))
            sp2 = json.loads(json.dumps(sp))
            for b in sp2["model"]["bones"]:
                for c in b["cubes"]: c["o"] = [c["o"][0] + shift[0], c["o"][1] + (lo[1] + 1 - lo2[1]), c["o"][2] + shift[2]]
            A = occupancy(truth, lo, hi); B = occupancy(sp2, lo, hi); i3 = float((A & B).sum() / max(1, (A | B).sum()))
            ref_f = render_spec(truth, 0, 0, 300); mod_f = render_spec(sp2, 0, 0, 300); bgc = np.array((236, 233, 226)); mk = ~np.all(ref_f == bgc, axis=2) & ~np.all(mod_f == bgc, axis=2)   # colour only where BOTH have the mob (edges are the silhouette's business)
            cm = float(np.abs(ref_f.astype(int) - mod_f.astype(int)).sum(2)[mk].mean() / 3)
            rows.append((n, mode, rep["boxes"], rep["iou"].get("front"), rep["iou"].get("side"), rep["iou"].get("top"), i3, cm, time.time() - t))
    if not quiet:
        print(f"{'model':14}{'views':16}{'boxes':>6}{'sil F':>7}{'sil S':>7}{'sil T':>7}{'3D':>7}{'colour':>8}{'sec':>6}")
        for r in rows: print(f"{r[0]:14}{r[1]:16}{r[2]:>6}{r[3]:>7.3f}{(('%.3f' % r[4]) if r[4] is not None else '-'):>7}{(('%.3f' % r[5]) if r[5] is not None else '-'):>7}{r[6]:>7.3f}{r[7]:>8.1f}{r[8]:>6.1f}")
    full = [r for r in rows if r[1] == "front+side+top"]; mean3d = float(np.mean([r[6] for r in full])) if full else 0
    print(f"\nmean 3D IoU with three views: {mean3d:.3f}  (gate: >= 0.80)"); return 0 if mean3d >= 0.80 else 1
if __name__ == "__main__": sys.exit(run())
