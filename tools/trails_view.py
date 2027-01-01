#!/usr/bin/env python3
"""The slime mould's trails over the relief of Mars.   python3 tools/trails_view.py out.jpg [x0 z0 width height scale]   Needs /tmp/trails.npz, which make_trails.py leaves."""
import sys, numpy as np
from PIL import Image, ImageDraw
z = np.load("/tmp/trails.npz"); H, food, lines = z["H"], z["food"], z["lines"]; x0, z0, w, h, s = [float(a) for a in sys.argv[2:7]] if len(sys.argv) > 6 else (0, 0, 8192, 4096, .25)
i = lambda a, b: slice(int(a // 8), int((a + b) // 8)); A = H[i(z0, h), i(x0, w)]; gy, gx = np.gradient(A); t = np.clip((A - 20) / 200, 0, 1); S = np.clip(.8 - (gx + gy) * .05, .35, 1.4)[..., None]
stops = np.array([[70, 34, 30], [120, 58, 40], [176, 92, 58], [212, 146, 104], [240, 214, 190]], float); C = np.stack([np.interp(t, np.linspace(0, 1, 5), stops[:, k]) for k in range(3)], -1) * S
im = Image.fromarray(np.clip(C * .72, 0, 255).astype(np.uint8)).resize((int(w * s), int(h * s)), 3); d = ImageDraw.Draw(im); k = lambda x, y: ((x - x0) * s, (y - z0) * s)
for q in sorted(map(tuple, lines), key=lambda q: q[0]):
    for m in (0, 8192, -8192): d.line([k(q[1] + m, q[2]), k(q[3] + m, q[4])], fill={5: (255, 236, 90), 4: (246, 204, 60), 3: (228, 170, 45), 2: (120, 225, 130), 1: (95, 170, 110)}[int(q[0])], width=max(1, round({5: 7, 4: 5, 3: 4, 2: 3, 1: 2}[int(q[0])] * max(s * 1.6, .55))))
r = max(3, 9 * s)
for n, (a, b) in enumerate(food): way = str(z["kinds"][n]) in ("south", "north"); c = (130, 255, 140) if way else (90, 230, 255) if n > 5 else (255, 70, 60); R = r * (1.9 if n < 6 else 1); u, v = k(a, b); d.ellipse([u - R, v - R, u + R, v + R], fill=c, outline=(20, 10, 10))
im.save(sys.argv[1], quality=90)
