#!/usr/bin/env python3
"""The landforms of Mars from the blocks the game lays.   python3 tools/mars_forms_view.py OUTDIR [bad broken dune lake river slide]"""
import json, sys
import numpy as np
from mars_deep_view import ask, world, shot, free, RGB
RGB.update({"tuff": (108, 109, 102), "smooth_sandstone": (223, 214, 170), "snow": (245, 248, 250), "packed_ice": (150, 190, 240)})
FIND = '''const G = await import("./scripts/marsgeo.js"); const best = {}; const put = (k, n, x, z) => { if (!(best[k]?.[0] >= n)) best[k] = [n, x, z]; };
for (let x = 30; x < 8160; x += 60) for (let z = 200; z < 3900; z += 60) { const k = G.forms.kindAt(x, z).kind; if (!k) continue; let n = 0, m = 0, lo = 999, hi = 0, pale = 0, clay = 0;
  for (let i = -44; i <= 44; i += 8) for (let j = -44; j <= 44; j += 8) { const f = G.forms.kindAt(x + i, z + j), h = G.heightIn(x + i + .5, z + j + .5); if (f.kind === k && f.w > .5) n++; lo = Math.min(lo, h); hi = Math.max(hi, h); if (k === "dry") { const s = G.forms.skin(x + i + .5, z + j + .5, 0); if (s?.under === "white_terracotta") pale++; if (s?.under === "hardened_clay") clay++; } }
  if (k === "dry") { if (n > 90) { put("lake", pale - Math.max(0, pale - 70) * 3, x, z); put("river", clay * (pale > 5 ? .4 : 1), x, z); } } else if (hi - lo < 90) put(k, n + Math.min(hi - lo, 40), x, z); }
console.log(JSON.stringify(best));'''
if __name__ == "__main__":
    P = json.loads(ask(FIND, {}).strip().splitlines()[-1]); print(P)
    for n in sys.argv[2:] or list(P):
        _, x, z = P[n]; g, ids, (ax, az) = world(x - 112, z - 112, 224, 224, 200); c = (x - ax, z - az); h = lambda a, b: int(np.nonzero(g[a, :, b])[0].max()); up = {"lake": 26, "river": 22, "dune": 34, "bad": 10, "broken": 14, "slide": 26}[n]
        d = 70; e = max(((h(c[0] + s * d, c[1] + t * d), c[0] + s * d, c[1] + t * d) for s, t in ((-1, -1), (1, -1), (-1, 1), (1, 1)))); e = (e[1], e[0] + up, e[2]) if n != "slide" else min(((c[0] + s * 24, h(c[0] + s * 24, c[1] + t * 24) + 30, c[1] + t * 24) for s in (-2, -1, 0, 1, 2) for t in (-2, -1, 0, 1, 2)), key=lambda v: v[1]); l = (c[0], h(*c) - 2, c[1]) if n != "slide" else (e[0] + 50, e[1] - 26, e[2] + 10)
        if n == "bad":                                                                      # over the gullies, the side from which most is seen
            tops = np.array([[h(a, b) for b in range(224)] for a in range(224)]); e = max(((a, tops[a, b] + 16, b) for a in range(30, 196, 9) for b in range(30, 196, 9) if tops[max(0, a - 8):a + 9, max(0, b - 8):b + 9].max() < tops[a, b] + 6), key=lambda v: (tops[max(0, v[0] - 40):v[0] + 41, max(0, v[2] - 40):v[2] + 41] < v[1] - 28).sum()); s2 = tops[e[0] - 30 if e[0] > 112 else e[0] + 30]; l = (112, e[1] - 34, 112)
        shot(g, ids, free(g, *e), l, f"{sys.argv[1]}/form_{n}.png", False)
