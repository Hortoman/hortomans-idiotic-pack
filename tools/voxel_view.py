"""A small voxel camera for big builds: whole blocks, sun, shadows and haze, flat colours. A check of shape, not a screenshot.
    from voxel_view import shoot;  shoot(grid[x, y, z] of uint8 ids (0 = nothing), palette [[r, g, b, opacity]], eye, look) -> PIL image"""
import numpy as np
from PIL import Image
SKY = np.array((158, 194, 232), np.float32)

def march(grid, o, dirs, steps, solid=None):
    """First cell each ray hits: (hit mask, distance, axis, id). `solid`: ids that count (bool per id)."""
    # a ray that starts outside jumps to the box round the grid first
    n = len(dirs); size = np.array(grid.shape); a, b = -o / dirs, (size - o) / dirs; enter = np.maximum(np.minimum(a, b).max(1) - 1e-3, 0); miss = np.maximum(a, b).min(1) <= enter; o = o + dirs * enter[:, None]; cell = np.floor(o).astype(np.int32); step = np.sign(dirs).astype(np.int32)
    inv = np.abs(1 / dirs); tmax = ((cell + (step > 0)) - o) / dirs
    t = np.zeros(n, np.float32); ax = np.zeros(n, np.int8); vid = np.zeros(n, np.uint8); live = np.flatnonzero(~miss)
    for _ in range(steps):
        if not len(live): break
        a = np.argmin(tmax[live], axis=1); tt = tmax[live, a]
        cell[live, a] += step[live, a]; tmax[live, a] += inv[live, a]
        c = cell[live]; out = ((c < 0) & (step[live] <= 0) | (c >= size) & (step[live] >= 0)).any(1)
        ins = ((c >= 0) & (c < size)).all(1); v = np.zeros(len(live), np.uint8); q = c[ins]; v[ins] = grid[q[:, 0], q[:, 1], q[:, 2]]
        hit = solid[v]; i = live[hit]; t[i] = tt[hit]; ax[i] = a[hit]; vid[i] = v[hit]
        live = live[~(hit | out)]
    return vid > 0, t + enter, ax, vid

def shoot(grid, pal, eye, look, w=960, h=600, fov=75, sun=(0.55, 0.75, 0.35), haze=520, steps=900, sky=SKY, ambient=0.46, direct=0.62, glow=None, tex=None, actor=None):
    """tex: {id: 16 x 16 x 4 picture}: these blocks are drawn with their own paint, and what is clear in it is a hole. Underground: sky = the colour of the haze, small ambient and direct, glow = glow_of(grid, lamps). Palette entries of lamps shine by themselves."""
    pal = np.array(pal, np.float32); solid = pal[:, 3] > 0; solid[0] = False; opaque = pal[:, 3] >= 1; opaque[0] = False
    eye = np.array(eye, np.float64); f = np.array(look, float) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); k = np.tan(np.radians(fov / 2))
    px = ((np.arange(w) + .5) / w * 2 - 1) * k; py = (1 - (np.arange(h) + .5) / h * 2) * k * h / w
    d = (f + r * px[None, :, None] + u * py[:, None, None]).reshape(-1, 3); d /= np.linalg.norm(d, axis=1)[:, None]; d[np.abs(d) < 1e-9] = 1e-9
    o = np.tile(eye, (len(d), 1)); col = np.zeros((len(d), 3), np.float32); left = np.ones(len(d), np.float32)
    S = np.array(sun, float); S /= np.linalg.norm(S)
    todo = np.arange(len(d)); mask = solid
    for _ in range(2 if not tex else 7):                                     # what you see, then what is behind water or glass
        hit, t, ax, v = march(grid, o[todo], d[todo], steps, mask); i = todo[hit]; t, ax, v = t[hit], ax[hit], v[hit]
        p = o[i] + d[i] * t[:, None]; nrm = np.zeros_like(p); nrm[np.arange(len(i)), ax] = -np.sign(d[i, ax])
        lit = nrm @ S; s = np.tile(S, (len(i), 1)); sh = np.zeros(len(i), bool); up = lit > 0
        if up.any(): sh[up] = march(grid, (p + nrm * 0.02)[up], s[up], 260, opaque)[0]
        light = ambient + 0.12 * (ambient / 0.46) * nrm[:, 1] + direct * np.where(sh, 0, np.maximum(lit, 0)); light = light[:, None]
        if glow is not None:
            vol, lamps, cell = glow; g = np.clip(((p + nrm * 1.5) / cell).astype(int), 0, np.array(vol.shape[:3]) - 1); light = light + vol[g[:, 0], g[:, 1], g[:, 2]]; light = np.where(lamps[v][:, None], 1.5, light)
        fr = np.abs(p - np.round(p)); fr[np.arange(len(i)), ax] = 1
        edge = np.where((fr.min(1) < 0.03) & (t < 90), 0.9, 1.0)
        c = np.floor(p - nrm * 0.5).astype(int); grain = 0.94 + 0.12 * (((c[:, 0] * 73 ^ c[:, 1] * 19 ^ c[:, 2] * 83) & 7) / 7)
        fog = np.exp(-(t / haze) ** 2)[:, None]; a = pal[v, 3]; paint = pal[v, :3]
        for kt in (tex or ()):
            m = v == kt
            if not m.any(): continue
            q = p[m] - np.floor(p[m]); ax_ = ax[m]; U = np.where(ax_ == 0, q[:, 2], q[:, 0]); V = np.where(ax_ == 1, q[:, 2], 1 - q[:, 1]); px_ = tex[kt][np.clip((V * 16).astype(int), 0, 15), np.clip((U * 16).astype(int), 0, 15)]; paint[m] = px_[:, :3]; a[m] = px_[:, 3] / 255
        col[i] += (left[i] * a)[:, None] * (paint * light * (edge * grain)[:, None] * fog + sky * (1 - fog)); left[i] *= 1 - a
        see = a < 1; todo = i[see]; o[todo] = p[see] - nrm[see] * 0.01; mask = opaque if not tex else solid
        if not len(todo): break
    col += left[:, None] * np.array(sky, np.float32)
    if actor is not None:          # something that is no block: points in the world and their colours, [(n, 3), (n, 3), width of a point]
        P_, C_, wide = actor; v = P_ - eye; z = v @ f; k_ = z > .3; v, z, C_ = v[k_], z[k_], C_[k_]; X = ((v @ r) / z / k + 1) / 2 * w; Y = (1 - (v @ u) / z / (k * h / w)) / 2 * h; far = np.linalg.norm(v, axis=1); deep = np.full(w * h, 1e9); hit, t, _, _ = march(grid, np.tile(eye, (len(d), 1)), d, steps, opaque); deep[hit] = t[hit]; fogged = np.exp(-(far / haze) ** 2)[:, None]; C_ = C_ * fogged + np.array(sky) * (1 - fogged); order = np.argsort(-far); s_ = np.maximum(1, np.ceil(wide / z / k * w / 2)).astype(int)
        for n in np.unique(s_):
            i = order[s_[order] == n]
            for dx in range(n):
                for dy in range(n):
                    a_, b_ = (X[i] + dx - n / 2).astype(int), (Y[i] + dy - n / 2).astype(int); g = (a_ >= 0) & (a_ < w) & (b_ >= 0) & (b_ < h); q = b_[g] * w + a_[g]; j = i[g]; near_ = far[j] < deep[q] - .05; q, j = q[near_], j[near_]; np.minimum.at(deep, q, far[j]); win = far[j] <= deep[q] + 1e-9; col[q[win]] = C_[j[win]]
    return Image.fromarray(np.clip(col, 0, 255).reshape(h, w, 3).astype(np.uint8))

def glow_of(grid, lamps, cell=4, reach=5, power=1.0):
    """Soft coloured light round the lamps. lamps: {id: (r, g, b) from 0 to 1}. -> what shoot(glow=...) wants"""
    shape = [s // cell + 1 for s in grid.shape]; vol = np.zeros((*shape, 3), np.float32)
    for k, c in lamps.items():
        w = np.argwhere(grid == k) // cell; np.add.at(vol, (w[:, 0], w[:, 1], w[:, 2]), np.array(c, np.float32))
    vol = np.minimum(vol, 6); out = np.zeros_like(vol)
    for n in range(reach):
        for ax in range(3): vol = (np.roll(vol, 1, ax) + vol * 1.2 + np.roll(vol, -1, ax)) / 3.2
        out += vol * (0.5 + n * .35)
    flag = np.zeros(256, bool); flag[list(lamps)] = True
    return np.minimum(out * power, 1.6), flag, cell
