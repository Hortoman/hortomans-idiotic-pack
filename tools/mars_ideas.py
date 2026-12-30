#!/usr/bin/env python3
"""SKETCHES of terrain ideas for Mars (his question, 2026-12-30), not in the pack.   python3 tools/mars_ideas.py OUTDIR"""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "QoL_BP")]
from voxel_view import shoot, glow_of
from babel_tower import smooth_noise
C = [(0, 0, 0), (190, 102, 33), (186, 99, 29), (143, 61, 46), (161, 83, 37), (152, 94, 67), (77, 51, 35), (209, 178, 161), (149, 103, 86), (72, 72, 78), (42, 35, 40), (232, 120, 40), (150, 30, 24), (225, 200, 190), (196, 214, 232), (110, 40, 34), (108, 104, 100)]
SAND, STONE, RED, OR, CLAY, BROWN, WHITE, GRAN, BAS, BLK, GLOW, CRY, PALE, ICE, DUST, GREY = range(1, 17); LAYERS = [STONE, RED, OR, CLAY, BROWN, STONE, WHITE, RED, GRAN, OR, CLAY, BROWN]
N = 192; Y = 112; x, y, z = np.meshgrid(np.arange(N), np.arange(Y), np.arange(N), indexing="ij"); PAL = [(*c, 1 if i else 0) for i, c in enumerate(C)]
n3 = lambda s, c: smooth_noise(s, c, (N, N, Y)).transpose(0, 2, 1); n2 = lambda s, c: smooth_noise(s, c, (N, N, 2))[:, :, 0]
def land(h, warp):
    g = np.zeros((N, Y, N), np.uint8); lay = np.array(LAYERS, np.uint8)[((y + warp * 6).astype(int) // 4) % 12]; H = h[:, None, :]; g[y <= H] = lay[y <= H]; return g
def top(g, m, k, deep=2):
    solid = g > 0; t = Y - 1 - solid[:, ::-1].argmax(1)
    for d in range(deep): i, j = np.nonzero(m); g[i, np.maximum(t[i, j] - d, 0), j] = k
def skylight():
    w = n3(3, 40); h = 84 + 6 * n2(1, 40) + 2 * n2(2, 9); g = land(h, w); g[(y <= h[:, None, :]) & (y > 26) & (y < 74)] = BAS; g[(g == BAS) & (n3(5, 7) > .62)] = BLK; top(g, h > 0, SAND, 5)
    cx = 96 + 14 * np.sin(z / 30); r = np.sqrt((x - cx) ** 2 + ((y - 34) * 1.25) ** 2) + 5 * (n3(6, 11) - .5); tube = (r < 33) & (y > 22); g[tube] = 0
    for k in range(3): g[(abs(np.sqrt((x - cx) ** 2 + ((y - 34) * 1.25) ** 2) - 33) < 2.6) & (abs(y - 30 - k * 8) < 1) & (y > 22)] = BLK
    a = np.arctan2(z - 100, x - 96); hole = np.sqrt((x - 96) ** 2 + (z - 100) ** 2) < 27 + 4 * np.sin(a * 3) + 3 * np.sin(a * 7) - (y - 60) * -.12; g[hole & (y > 40)] = 0
    d = np.sqrt((x - 97) ** 2 + (z - 101) ** 2); cone = y < 36 - d * .5 + 4 * n3(7, 6); m = cone & (y > 20) & (d < 40); g[m] = SAND; g[m & (n3(8, 4) > .66)] = BAS; R = random.Random(4)
    for _ in range(26):
        p, q = R.randint(60, 134), R.randint(60, 140); s = R.randint(1, 4); f = np.nonzero(g[p, :60, q])[0].max(); g[p - s:p + s, f:f + s + 2, q - s:q + s] = R.choice([BAS, BLK, STONE])
    g[(y == 22) & tube & (n3(9, 6) > .7)] = DUST; return g, ((90, 30, 8), (97, 52, 100)), dict(ambient=.5, direct=1.1, sun=(.12, .95, -.25), sky=np.array((236, 176, 124), np.float32), haze=420)
def dunes():
    w = n3(3, 40); h = 26 + 10 * n2(11, 60)
    for cx, cz, s in ((60, 60, 22), (120, 90, 30), (70, 130, 26), (150, 40, 20), (150, 150, 24), (30, 105, 16), (105, 35, 15)):
        X, Z = np.meshgrid(np.arange(N), np.arange(N), indexing="ij"); u, v = (X - cx) / s, (Z - cz) / s; body = np.where(u < .25 - .9 * v * v, np.clip(1 - ((u - .25 + .9 * v * v) / 1.25) ** 2 - (v * .92) ** 2, 0, 1), np.clip(1 - (v * .92) ** 2 - (u - .25 + .9 * v * v) * 2.2, 0, 1)); h = h + body * s * .75
    X, Z = np.meshgrid(np.arange(N), np.arange(N), indexing="ij"); h = h + .7 * np.sin((X + 6 * np.sin(Z / 13)) / 2.2); g = land(h, w); top(g, h > 0, SAND, 9); low = h < 31.5; top(g, low, GREY, 1); top(g, low & (n2(13, 7) > .5), STONE, 1); R = random.Random(2)
    for _ in range(60):
        p, q = R.randint(4, 186), R.randint(4, 186)
        if low[p, q]: s = R.randint(1, 3); g[p:p + s, int(h[p, q]):int(h[p, q]) + s + 1, q:q + s] = BAS
    return g, ((8, 62, 14), (110, 30, 105)), dict(sun=(.75, .42, .2), sky=np.array((224, 160, 108), np.float32), haze=330)
def badlands():
    w = n3(3, 60); X, Z = np.meshgrid(np.arange(N), np.arange(N), indexing="ij"); big = n2(21, 46); f = np.abs(n2(22, 30) - .5) * 2; h = 20 + 5 * n2(23, 14); mesa = np.clip((big - .52) * 7, 0, 1) * np.clip(f * 5 - .45, 0, 1); h = h + mesa * 58; terr = np.floor(h / 9) * 9 + np.clip((h % 9) * 2.6, 0, 9); h = np.where(mesa > 0, terr, h); g = land(h, w * .5); R = random.Random(9)
    for _ in range(46):
        p, q = R.randint(12, 180), R.randint(12, 180)
        if h[p, q] > 34: continue
        tall = R.randint(16, 40); r0 = R.uniform(2.2, 4.2); b = int(h[p, q]); d = np.sqrt((x - p) ** 2 + (z - q) ** 2); rad = r0 * (1.15 - .3 * np.sin(y / 2.3) - .35 * (y - b) / tall); m = (d < rad) & (y >= b) & (y < b + tall); g[m] = np.array(LAYERS, np.uint8)[((y + w * 3).astype(int) // 4) % 12][m]; g[(d < r0 * 1.35) & (y >= b + tall) & (y < b + tall + 3)] = BAS
    arch = (abs(np.sqrt(((x - 104) / 1.15) ** 2 + ((y - 24) * 1.0) ** 2) - 28) < 5 + 2 * n3(31, 6)) & (abs(z - 92 - 4 * np.sin(x / 11)) < 5) & (y > 14); g[arch] = np.array(LAYERS, np.uint8)[((y + w * 3).astype(int) // 4) % 12][arch]; top(g, h < 27, SAND, 2); g[138:164, 40:, :24] = 0; return g, ((150, 66, 8), (92, 30, 120)), dict(sun=(.65, .55, -.45), sky=np.array((224, 160, 108), np.float32), haze=360)
def cavern():
    w = n3(3, 40); g = np.array(LAYERS, np.uint8)[((y + w * 6).astype(int) // 4) % 12].copy(); f = 20 + 14 * n2(41, 26) + 4 * n2(42, 8); c = 82 - 22 * n2(43, 24) - 8 * n2(44, 7); X, Z = np.meshgrid(np.arange(N), np.arange(N), indexing="ij"); e = np.clip((np.hypot((X - 96) / 88, (Z - 96) / 88) - .72) * 3.4, 0, 1); f, c = f + e * 34, c - e * 34; g[(y > f[:, None, :]) & (y < c[:, None, :])] = 0; R = random.Random(12)
    for _ in range(70):
        p, q = R.randint(16, 176), R.randint(16, 176); a, b = f[p, q], c[p, q]; 
        if b - a < 22: continue
        d = np.sqrt((x - p) ** 2 + (z - q) ** 2); t = R.random(); r0 = R.uniform(1.6, 4); L = (b - a) * R.uniform(.3, .62)
        if t < .2: m = d < r0 * (.75 + .7 * (np.abs(y - (a + b) / 2) / (b - a) * 2) ** 2)
        elif t < .6: m = d < r0 * np.clip(1 - (b - y) / L, 0, 1)
        else: m = d < r0 * np.clip(1 - (y - a) / L, 0, 1)
        m &= (y > a - 2) & (y < b + 2) & (g == 0); g[m] = np.array(LAYERS, np.uint8)[((y + w * 6).astype(int) // 4) % 12][m]
    for _ in range(11):
        p, q = R.randint(30, 160), R.randint(50, 170); a = f[p, q]; vx, vz, vy = R.uniform(-.6, .6), R.uniform(-.6, .6), 1; L = R.randint(8, 24)
        for k in range(L): X0, Y0, Z0 = int(p + vx * k), int(a + vy * k), int(q + vz * k); s = 1 if k < L * .7 else 0; g[max(0, X0 - s):X0 + s + 1, Y0, max(0, Z0 - s):Z0 + s + 1] = CRY if k % 7 else GLOW
    top0 = (y <= f[:, None, :]) & (y > f[:, None, :] - 1.2) & (g > 0); g[top0 & (n3(47, 9) > .45)] = DUST; return g, ((92, 44, 26), (98, 42, 110)), dict(ambient=.5, direct=.2, sun=(.2, .8, -.5), sky=np.array((52, 20, 14), np.float32), haze=170, glow=glow_of(g, {GLOW: (1.2, .4, .16), CRY: (.12, .02, .01)}, 4, 9, .5))
if __name__ == "__main__":
    for fn in (skylight, dunes, badlands, cavern):
        g, (e, l), kw = fn(); e = list(e)
        while g[e[0], e[1], e[2]] and e[1] < Y - 1: e[1] += 1
        shoot(g, PAL, [v + .5 for v in e], [v + .5 for v in l], 1100, 720, 80, **kw).save(os.path.join(sys.argv[1], f"idea_{fn.__name__}.png")); print(fn.__name__, e)
