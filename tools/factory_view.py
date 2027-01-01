#!/usr/bin/env python3
"""The abandoned factory of Ares from its own blocks.   python3 tools/factory_view.py OUTDIR [view ...]   (FACTORY=grid.npz skips the build). The iron wears its real textures, the rest plain colours; "cut" is the whole thing sliced through the middle."""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); BP = os.path.join(HERE, "..", "QoL_BP"); sys.path[:0] = [HERE, BP]
from voxel_view import shoot, glow_of
from tomb_view import RGB as BASE
RGB = {**BASE, "lava": (255, 120, 20), "flowing_lava": (255, 130, 30), "magma": (150, 62, 24), "gray_stained_glass": (86, 96, 104), "glass": (170, 200, 210), "polished_deepslate": (72, 72, 73), "deepslate_bricks": (70, 70, 71), "deepslate_tile": (54, 54, 55), "brick_block": (128, 78, 62), "blackstone": (42, 36, 41), "basalt": (73, 72, 77), "polished_blackstone_brick": (48, 43, 50), "piston": (110, 104, 96), "anvil": (68, 68, 70), "blast_furnace": (80, 80, 82), "redstone_lamp": (110, 62, 36), "observer": (98, 98, 98), "lantern": (255, 190, 110), "chest": (140, 100, 50), "lever": (110, 90, 60)}
def scene():
    if os.environ.get("FACTORY"): z = np.load(os.environ["FACTORY"]); g, names = z["grid"], list(z["names"])
    else: import mars_factory as F; F.master(); g, names = np.where(F.T.grid > 0, F.T.grid, F.T.ground), F.T.names
    base = [n.split("{")[0] for n in names]; tex = {i: np.array(Image.open(os.path.join(HERE, "..", "QoL_RP/textures/blocks", "qol_" + b[4:].replace("waxed_", "") + ".png")).convert("RGBA")).astype(np.float32) for i, b in enumerate(base) if b.startswith("qol:")}
    link, bar = np.zeros((16, 16, 4), np.float32), np.zeros((16, 16, 4), np.float32); link[:, 6:10] = (74, 80, 94, 255); link[::4, 7:9] = (34, 38, 48, 255); bar[:, 1::4] = (120, 122, 118, 255); bar[1::13] = (96, 98, 95, 255); tex.update({i: link if b == "iron_chain" else bar for i, b in enumerate(base) if b in ("iron_chain", "iron_bars")})
    thin = ("glass", "gray_stained_glass", "iron_bars", "iron_chain"); pal = [(0, 0, 0, 0), (0, 0, 0, 0)] + [(*next((RGB[k] for k in (b, b.replace("_slab", ""), b.replace("_stairs", "")) if k in RGB), (150, 100, 70)), .45 if b in thin else 1) for b in base[2:]]
    odd = {b for b in base if ":" not in b and b not in RGB and b.replace("_slab", "").replace("_stairs", "") not in RGB and b not in ("", "air")}; print("plain colour:", *sorted(odd)[:30]) if odd else None
    return g.transpose(0, 2, 1), pal, tex, base
OUT = dict(sky=(214, 160, 110), sun=(-.5, .7, .35)); IN = dict(sky=(16, 10, 9), ambient=.20, direct=0, haze=230)
VIEWS = {"cliff": ((116, 104, 170), (164, 92, 96), OUT), "pit": ((176, 84, 168), (160, 40, 108), OUT), "land": ((100, 168, 10), (162, 130, 60), OUT), "hall": ((160, 135, 84), (160, 134, 20), dict(sky=(190, 130, 90), ambient=.34, direct=.45, haze=300)), "shaft": ((160, 118, 30), (161, 92, 48), IN), "bridge": ((126, 65, 40), (160, 48, 40), IN), "chamber": ((188, 41, 66), (150, 46, 20), IN), "arena": ((160, 37, 66), (160, 46, 0), IN), "out": ((138, 30, 96), (161, 24, 94), dict(sky=(190, 130, 90), ambient=.34, direct=.3, sun=(-.5, .7, .35)))}
if __name__ == "__main__":
    out = sys.argv[1]; v, pal, tex, base = scene(); ids = lambda *n: [i for i, b in enumerate(base) if b in n]; lamps = {**{i: (1.1, .42, .10) for i in ids("lava", "flowing_lava")}, **{i: (.5, .2, .05) for i in ids("magma")}, **{i: (.25, .6, .65) for i in ids("soul_lantern")}, **{i: (1, .7, .35) for i in ids("lantern")}}
    for n, (e, l, how) in VIEWS.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        shoot(v, pal, (e[0] - 95.5, e[1], e[2] + 33.5), (l[0] - 95.5, l[1], l[2] + 33.5), 960, 640, tex=tex, glow=glow_of(v, lamps, power=.55) if how is not OUT else None, **how).save(os.path.join(out, f"factory_{n}.png")); print(n, end=" ", flush=True)
    if len(sys.argv) < 3 or "cut" in sys.argv[2:]:          # sliced along the axis, seen from the west: 5 dots a block
        c = v[65:, :, :]; col = np.zeros((v.shape[1], v.shape[2], 3), np.float32); col[:] = (60, 36, 28); deep = np.full(col.shape[:2], 99)
        for d in range(0, 46):
            for i in np.unique(c[d]):
                if i < 2: continue
                m = (c[d] == i) & (deep == 99); s = max(.28, 1 - d / 34) * (1. if d else 1.12); col[m] = np.array(pal[i][:3] if i not in tex else tex[i][tex[i][..., 3] > 0][:, :3].mean(0)) * (1 if i in lamps else s); deep[m] = d
        sky = deep == 99; col[sky] = (206, 150, 104); im = Image.fromarray(np.clip(col, 0, 255)[::-1].astype(np.uint8)).resize((v.shape[2] * 7, v.shape[1] * 7), 0); im.save(os.path.join(out, "factory_cut.png")); print("cut")
