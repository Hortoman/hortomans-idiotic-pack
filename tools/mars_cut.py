#!/usr/bin/env python3
"""A cut through Mars from the red lowlands up to the highlands, along a lava tube, from the blocks the game lays.   python3 tools/mars_cut.py OUT.png"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from mars_deep_view import ask, world, RGB
FIND = '''const G = await import("./scripts/marsgeo.js"); let best = [-1];
for (let a = 0; a < 32; a++) for (let b = 2; b < 7; b++) { const t = G.tubeAt(a, b); if (!t) continue; const p = t.pts.map((q) => [a * 256 + q[0], q[1], b * 256 + q[2]]), xs = p.map((q) => q[0]), mid = xs[Math.floor(xs.length / 2)], w = Math.max(...xs) - Math.min(...xs); if (w > 110) continue;
  const z0 = Math.min(p[0][2], p.at(-1)[2]); let n = 0; for (let z = z0 - 640; z < z0 - 40; z += 4) { const c = G.deep.at(Math.floor(mid), Math.floor(z)); if (c) n += c.open ? 3 : 1; } if (z0 > 700 && n > best[0]) best = [n, mid, z0, p]; }
console.log(JSON.stringify(best));'''
F = lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", n)
def main(out):
    _, mid, z0, pts = json.loads(ask(FIND, {}).strip().splitlines()[-1]); xs = [p[0] for p in pts]; lo = int(min(xs)) - 20; nx = (int(max(xs)) - lo + 40) // 16 * 16 + 16; g, ids, (ax, az) = world(lo, int(z0) - 672, nx, 1040, 160)
    way = {}; zs = np.array([p[2] for p in pts]); order = np.argsort(zs)
    line = np.interp(np.arange(1040) + az, zs[order], np.array(xs)[order]) - ax; col = np.array([RGB.get(k, RGB.get(k.replace("qol:", "").split("_terracotta")[0] + "_terracotta", (150, 100, 70))) for k in ids], float); im = np.zeros((160, 1040, 3))
    for z in range(1040):                                                               # the cut bends with the tube; a few cells deep, so trees show
        x = int(np.clip(line[z], 3, nx - 4)); s = g[x, :, z]; back = np.zeros(160, int); d = np.zeros(160)
        for k in range(6):
            t = g[min(nx - 1, x + k), :, z]; m = (back == 0) & (t != 0); back[m] = t[m]; d[m] = k
        top = max(np.nonzero(s)[0]); c = col[back] * (1 - d * .1)[:, None]; hole = back == 0; c[hole] = np.where((np.arange(160) > top)[:, None], (226, 170, 120), (34, 30, 34))[hole]; im[::-1, z] = c
    S = 2; pic = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((1040 * S, 160 * S), 0); W = Image.new("RGB", (1040 * S + 40, 160 * S + 190), (24, 16, 14)); W.paste(pic, (20, 90)); d = ImageDraw.Draw(W); d.text((20, 20), "A CUT THROUGH MARS: lowlands on the left, highlands on the right", font=F(34), fill=(255, 226, 190))
    m = pts[len(pts) * 2 // 5]; lx = 20 + (m[2] - az) * S; mark = lambda x, y, t, c: d.text((x, y), t, font=F(24), fill=c, stroke_width=3, stroke_fill=(20, 8, 4), anchor="mm")
    mark(lx, 90 + (160 - m[1] - 26) * S, "dead lava tube", (255, 255, 255)); d.line([(20, 90 + (160 - 22) * S), (20 + 1040 * S, 90 + (160 - 22) * S)], fill=(120, 190, 255), width=1)
    y = 90 + 160 * S + 24
    for k, (c, t) in enumerate((((130, 31, 31), "red forest"), ((89, 129, 45), "green underworld"), ((48, 88, 150), "its water, y 22 everywhere"), ((72, 72, 78), "old lava"))): x = 20 + k * 420; d.rectangle((x, y, x + 24, y + 24), fill=c); d.text((x + 34, y + 12), t, font=F(22), fill=(240, 226, 210), anchor="lm")
    W.save(out); print(W.size, "x", round(mid), "z", round(z0))
if __name__ == "__main__": main(sys.argv[1])
