"""does an independent reader put every box of the exported pangolin where the preview draws it? first run quads.mjs into <folder>/r_<name>.json
python pangolin.py <previews> <folder>"""
import sys, json; sys.path.insert(0, sys.argv[1])
from pangolin_export import *
def cloud(q): return np.array([p[:3] for f in q for p in f])
MK = {"pangolin": beast(), "pangolin_cone": beast("cone"), "pangolin_polished": beast("polished"), "pangolin_young": beast(young=True), "pangolin_ball": ball()}
for n, m in MK.items():
    d = json.load(open(f"{sys.argv[2]}/r_{n}.json")); out = []
    for k, q in d.items():
        if ":" in k: continue
        if k == "rest": pose = {}
        else: film = k.split("@")[0].split(".")[-1]; _, fr, sec, _ = next(f for f in FILMS + ROLL if f[0] == film); j = round(d[k + ":key"] / sec * (len(fr) - 1)) if k + ":key" in d else 0; pose = fr[j]
        c = cloud(q); best = min((apart(c, w := np.array([(R @ (b[0] + b[1] * A(i, j_, l)) + t) * A(sx, 1, 1) for R, t, cs in D.items(m, pose) for b in cs for i in (0, 1) for j_ in (0, 1) for l in (0, 1)])), sx) for sx in (1, -1)); out.append(f"{k.split('.')[-1]} {best[0]:.3f} (x{best[1]:+d})")
    print(n, "| furthest corner, units:", "  ".join(out))
