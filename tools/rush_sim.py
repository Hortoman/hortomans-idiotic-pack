#!/usr/bin/env python3
"""Which order of building the ground serves a player best (his question, 2026-12-30)? Patches of 64 x 64 blocks, one after another; he stands, then walks off.   python3 tools/rush_sim.py
Measured, mean of many tries: how far he gets before he reaches ground that is not there; how wide the finished circle is while he waits."""
import numpy as np
P, N = 64, 11                                     # blocks to a patch, patches to each side
R = np.random.default_rng(5); ij = np.array([(i, j) for i in range(-N, N + 1) for j in range(-N, N + 1)])
def hilbert(n, x, y):
    d, s = 0, n // 2
    while s: rx, ry = int((x & s) > 0), int((y & s) > 0); d += s * s * ((3 * rx) ^ ry); (x, y) = (y, x) if ry == 0 and rx == 0 else (s - 1 - (y & (s - 1)), s - 1 - (x & (s - 1))) if ry == 0 else (x, y); s //= 2
    return d
def order(kind, at, yaw, k=0.0):
    lo = ij * P - at; near = np.hypot(np.maximum(0, np.maximum(lo[:, 0], -lo[:, 0] - P)), np.maximum(0, np.maximum(lo[:, 1], -lo[:, 1] - P))); mid = lo + P / 2; far = np.hypot(*mid.T); cos = (mid @ yaw) / np.maximum(1, far); ring = np.abs(ij - np.floor(at / P)).max(1)
    if kind == "rows": s = ij[:, 1] * 100 + ij[:, 0]
    elif kind == "square rings, one after another round": s = ring * 1000 + np.degrees(np.arctan2(mid[:, 1], mid[:, 0]))
    elif kind == "square rings of 4 x 4, Hilbert inside (Chunky)": big = np.abs(np.floor(ij / 4)).max(1); s = big * 1e4 + np.array([hilbert(32, i + 16, j + 16) for i, j in ij])
    elif kind == "nearest middle first": s = far
    elif kind == "nearest edge first": s = near + far * 1e-3
    else: s = near * (1 - k * cos) + far * 1e-3
    return np.argsort(s, kind="stable")
def tries(kind, k=0.0, n=700, turn=0.9, speed=5.6, cost=1.0):
    reach, disc = [], []
    for _ in range(n):
        at = R.uniform(0, P, 2); a = R.uniform(0, 2 * np.pi); yaw = np.array((np.cos(a), np.sin(a))); o = order(kind, at, yaw, k); when = np.empty(len(ij)); when[o] = (np.arange(len(ij)) + 1) * cost; wait = R.choice((5, 15, 30, 60)); b = a + R.normal(0, turn); way = np.array((np.cos(b), np.sin(b))); W = {tuple(c): w for c, w in zip(ij, when)}
        d = 0.0
        while d < P * (N - 1):                                   # while he walks the work goes on at a quarter of the pace
            if W[tuple(np.floor((at + way * d) / P).astype(int))] > wait + d / speed * .25: break
            d += 4
        reach.append(d); left = when > wait; lo = ij[left] * P - at; disc.append(np.hypot(np.maximum(0, np.maximum(lo[:, 0], -lo[:, 0] - P)), np.maximum(0, np.maximum(lo[:, 1], -lo[:, 1] - P))).min())
    return np.mean(reach), np.percentile(reach, 10), np.mean(disc)
if __name__ == "__main__":
    print(f"{'order':52} gets, mean  worst tenth  finished circle")
    for kind in ("rows", "square rings, one after another round", "square rings of 4 x 4, Hilbert inside (Chunky)", "nearest middle first", "nearest edge first"): print(f"{kind:52} %9.0f %12.0f %12.0f" % tries(kind))
    for k in (.15, .3, .45, .6, .75): print(f"nearest edge, ahead counts nearer by {k:<16} %9.0f %12.0f %12.0f" % tries("ahead", k))
    for turn in (.5, 1.6): print("walks off", "mostly where he looks:" if turn < 1 else "almost anywhere:", ", ".join(f"{k}: %.0f / %.0f" % tries("ahead", k, turn=turn)[:2] for k in (0, .15, .3, .45, .6)))
