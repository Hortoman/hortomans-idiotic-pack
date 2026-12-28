"""does an independent reader put every box of the exported echidna where the preview draws it? first run quads.mjs into <folder>/r_<name>.json
python echidna.py <previews> <folder>"""
import sys, json; sys.path.insert(0, sys.argv[1])
from echidna_export import *
cloud = lambda q: np.array([p[:3] for f in q for p in f])
MK = {"echidna": (beast(), FILMS()), "echidna_thorns": (beast("thorns"), FILMS()), "echidna_crest": (beast("crest"), FILMS()), "echidna_young": (beast(young=True), YOUNG())}
for n, (m, films) in MK.items():
    d = json.load(open(f"{sys.argv[2]}/r_{n}.json")); out = []
    for k, q in d.items():
        if ":" in k: continue
        if k == "rest": pose = {}
        else: _, fr, sec, _ = next(f for f in films if f[0] == k.split("@")[0].split(".")[-1]); j = round(d[k + ":key"] / sec * (len(fr) - 1)) if k + ":key" in d else 0; pose = fr[j]
        c = cloud(q); w = np.array([(R @ (b[0] + b[1] * A(i, j_, l)) + t) for R, t, cs in D.items(m, pose) for b in cs for i in (0, 1) for j_ in (0, 1) for l in (0, 1)]); g, sx = min((X.apart(c, w * A(sx, 1, 1)), sx) for sx in (1, -1)); out.append(f"{k.split('.')[-1]} {g:.3f}")
    print(n, "| furthest corner, units:", "  ".join(out))
