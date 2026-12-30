"""A small voxel camera for big builds: whole blocks, sun, shadows and haze, flat colours. A check of shape, not a screenshot.
    from voxel_view import shoot;  shoot(grid[x, y, z] of uint8 ids (0 = nothing), palette [[r, g, b, opacity]], eye, look) -> PIL image"""
import numpy as np
from PIL import Image
SKY = np.array((158, 194, 232), np.float32)

def march(grid, o, dirs, steps, solid=None):
    """First cell each ray hits: (hit mask, distance, axis, id). `solid`: ids that count (bool per id)."""
    n = len(dirs); size = np.array(grid.shape); cell = np.floor(o).astype(np.int32); step = np.sign(dirs).astype(np.int32)
    inv = np.abs(1 / dirs); tmax = ((cell + (step > 0)) - o) / dirs
    t = np.zeros(n, np.float32); ax = np.zeros(n, np.int8); vid = np.zeros(n, np.uint8); live = np.arange(n)
    for _ in range(steps):
        if not len(live): break
        a = np.argmin(tmax[live], axis=1); tt = tmax[live, a]
        cell[live, a] += step[live, a]; tmax[live, a] += inv[live, a]
        c = cell[live]; out = ((c < 0) & (step[live] <= 0) | (c >= size) & (step[live] >= 0)).any(1)
        ins = ((c >= 0) & (c < size)).all(1); v = np.zeros(len(live), np.uint8); q = c[ins]; v[ins] = grid[q[:, 0], q[:, 1], q[:, 2]]
        hit = solid[v]; i = live[hit]; t[i] = tt[hit]; ax[i] = a[hit]; vid[i] = v[hit]
        live = live[~(hit | out)]
    return vid > 0, t, ax, vid

def shoot(grid, pal, eye, look, w=960, h=600, fov=75, sun=(0.55, 0.75, 0.35), haze=520, steps=900):
    pal = np.array(pal, np.float32); solid = pal[:, 3] > 0; solid[0] = False; opaque = pal[:, 3] >= 1; opaque[0] = False
    eye = np.array(eye, np.float64); f = np.array(look, float) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); k = np.tan(np.radians(fov / 2))
    px = ((np.arange(w) + .5) / w * 2 - 1) * k; py = (1 - (np.arange(h) + .5) / h * 2) * k * h / w
    d = (f + r * px[None, :, None] + u * py[:, None, None]).reshape(-1, 3); d /= np.linalg.norm(d, axis=1)[:, None]; d[np.abs(d) < 1e-9] = 1e-9
    o = np.tile(eye, (len(d), 1)); col = np.zeros((len(d), 3), np.float32); left = np.ones(len(d), np.float32)
    S = np.array(sun, float); S /= np.linalg.norm(S)
    todo = np.arange(len(d)); mask = solid
    for _ in range(2):                                     # what you see, then what is behind water or glass
        hit, t, ax, v = march(grid, o[todo], d[todo], steps, mask); i = todo[hit]; t, ax, v = t[hit], ax[hit], v[hit]
        p = o[i] + d[i] * t[:, None]; nrm = np.zeros_like(p); nrm[np.arange(len(i)), ax] = -np.sign(d[i, ax])
        lit = nrm @ S; s = np.tile(S, (len(i), 1)); sh = np.zeros(len(i), bool); up = lit > 0
        if up.any(): sh[up] = march(grid, (p + nrm * 0.02)[up], s[up], 260, opaque)[0]
        light = 0.46 + 0.12 * nrm[:, 1] + 0.62 * np.where(sh, 0, np.maximum(lit, 0))
        fr = np.abs(p - np.round(p)); fr[np.arange(len(i)), ax] = 1
        edge = np.where((fr.min(1) < 0.03) & (t < 90), 0.9, 1.0)
        c = np.floor(p - nrm * 0.5).astype(int); grain = 0.94 + 0.12 * (((c[:, 0] * 73 ^ c[:, 1] * 19 ^ c[:, 2] * 83) & 7) / 7)
        fog = np.exp(-(t / haze) ** 2)[:, None]; a = pal[v, 3]
        col[i] += (left[i] * a)[:, None] * (pal[v, :3] * (light * edge * grain)[:, None] * fog + SKY * (1 - fog)); left[i] *= 1 - a
        see = a < 1; todo = i[see]; o[todo] = p[see] - nrm[see] * 0.01; mask = opaque
        if not len(todo): break
    col += left[:, None] * SKY
    return Image.fromarray(np.clip(col, 0, 255).reshape(h, w, 3).astype(np.uint8))
