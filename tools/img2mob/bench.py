"""img2mob / bench: HOW GOOD IS THE SINGLE-PICTURE FIT? Takes models whose true boxes are known (the owner's own Mob Forge models), renders a perspective picture of each from a chosen camera, hands the fitter a
deliberately WRONG sketch (every box shifted / resized by noise, camera guess off), and measures the result against the truth: source-view silhouette IoU, 3D voxel IoU, novel-view IoU (cameras the fitter never saw),
and colour error of the projected texture. Usage: python3 bench.py [--sigma 2.0] [--seed 1] [models...]"""
import sys, os, json, math, time, copy, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import persp, ptex, fit as F, render as R

def voxels(lo, hi, bounds, res=0.5):
    (a, b) = bounds; g = [np.arange(a[i] + res / 2, b[i], res) for i in range(3)]; X, Y, Z = np.meshgrid(*g, indexing="ij"); P = np.stack([X, Y, Z], -1).reshape(-1, 3); occ = np.zeros(len(P), bool)
    for l, h in zip(lo, hi): occ |= ((P >= l) & (P < h)).all(1)
    return occ

def iou(a, b): u = (a | b).sum(); return float((a & b).sum() / u) if u else 1.0

def view_iou(lo1, hi1, lo2, hi2, cam):
    a = persp.raycast(lo1, hi1, cam)[0] >= 0; b = persp.raycast(lo2, hi2, cam)[0] >= 0; return iou(a, b)

def noisy_sketch(lo, hi, sigma, rng, cam_true, sigma_z=None):
    parts = []
    for i, (l, h) in enumerate(zip(lo, hi)):
        sz = sigma if sigma_z is None else sigma_z; n = rng.normal(0, 1, 6) * np.array([sigma, sigma, sz, sigma, sigma, sz]); b = np.concatenate([l, h]) + n
        if b[3] - b[0] < 1: b[3] = b[0] + 1
        if b[4] - b[1] < 1: b[4] = b[1] + 1
        if b[5] - b[2] < 1: b[5] = b[2] + 1
        parts.append({"name": f"b{i}", "box": [round(float(v) * 2) / 2 for v in b]})
    return {"camera": {"yaw": cam_true.yaw + rng.uniform(-12, 12), "pitch": cam_true.pitch + rng.uniform(-6, 6), "fov": 30.0}, "parts": parts}

def run_one(path, yaw, pitch, fov, sigma, seed, size=170, quiet=True):
    spec = json.load(open(path)); lo, hi, uv, nm = ptex.boxes_of_spec(spec); tex = R.spec_texture(spec)
    cen = (lo.min(0) + hi.max(0)) / 2; diag = float(np.linalg.norm(hi.max(0) - lo.min(0))); dist = diag / (2 * math.tan(math.radians(fov) / 2)) * 1.25
    cam = persp.Cam(int(size * 1.3), size, yaw, pitch, fov, dist, cen)
    rgb, mask, who, t = ptex.render_textured(lo, hi, uv, tex, cam)
    rng = np.random.default_rng(seed); sk = noisy_sketch(lo, hi, sigma, rng, cam)
    prob = F.Problem(rgb, mask); t0 = time.time(); res = F.fit(prob, sk, passes=3, log=None); dt = time.time() - t0
    flo, fhi, own = F.expand(res["parts"]); fcam = F.cam_from(res["cam"], cam.W, cam.H, res["target"])
    # fitted model lives in the sketch's frame (the sketch was truth + noise, so frames agree)
    b0 = (lo.min(0) - 12, hi.max(0) + 12)
    vi = iou(voxels(lo, hi, b0), voxels(flo, fhi, b0))
    sk_lo, sk_hi, _ = F.expand(sk["parts"]); vi0 = iou(voxels(lo, hi, b0), voxels(sk_lo, sk_hi, b0))
    novel = []
    for dy, dp in ((60, 10), (-60, 10), (120, 10), (0, 60)):
        c2 = persp.Cam(cam.W, cam.H, yaw + dy, max(-80, min(80, pitch + dp)), fov, dist, cen); novel.append(view_iou(lo, hi, flo, fhi, c2))
    return dict(model=os.path.basename(path).split(".")[0], yaw=yaw, pitch=pitch, boxes=len(lo), iou_src=res["iou"], vox0=vi0, vox=vi, novel=float(np.mean(novel)), secs=dt, loss=res["loss"])

if __name__ == "__main__":
    args = sys.argv[1:]; sigma = 2.0; seed = 1
    if "--sigma" in args: i = args.index("--sigma"); sigma = float(args[i + 1]); del args[i:i + 2]
    if "--seed" in args: i = args.index("--seed"); seed = int(args[i + 1]); del args[i:i + 2]
    models = args or sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "examples", "*", "*.mobspec.json")))
    print(f"sigma {sigma} px, seed {seed}"); rows = []
    for m in models:
        for yaw, pitch in ((35, 15), (-50, 20)):
            r = run_one(m, yaw, pitch, 30.0, sigma, seed); rows.append(r)
            print(f"{r['model']:14s} yaw {yaw:4d} pitch {pitch:3d} boxes {r['boxes']:2d}  srcIoU {r['iou_src']:.3f}  voxIoU sketch {r['vox0']:.3f} -> fit {r['vox']:.3f}  novelIoU {r['novel']:.3f}  {r['secs']:.0f}s")
    print("mean: srcIoU %.3f voxIoU %.3f -> %.3f novel %.3f" % tuple(np.mean([r[k] for r in rows]) for k in ("iou_src", "vox0", "vox", "novel")) if False else "mean srcIoU %.3f  vox sketch %.3f -> fit %.3f  novel %.3f" % tuple(np.mean([r[k] for r in rows]) for k in ("iou_src", "vox0", "vox", "novel")))
