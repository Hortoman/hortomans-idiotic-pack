#!/usr/bin/env python3
"""The hell under the martian temple, from its own blocks.   python3 tools/hell_view.py OUTDIR [view ...]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "QoL_BP")]
from voxel_view import shoot, glow_of
import mars_hell as H
VIEWS = {"arrival": ((128, 65, 17), (128, 34, 170)), "ribs": ((131, 19, 88), (127, 30, 190)), "altar": ((140, 36, 162), (127, 24, 198)), "gate": ((116, 24, 222), (129, 42, 276)), "gallows": ((58, 34, 70), (96, 28, 190)), "back": ((128, 24, 236), (128, 50, 30))}
if __name__ == "__main__":
    g = H.build(); pal = [(*v[1], 0 if k == "air" else .5 if k in ("cage", "chain") else 1) for k, v in H.C.items()]; light = glow_of(g, H.LAMPS, 4, 9, .42)
    for n in sys.argv[2:] or VIEWS: e, l = VIEWS[n]; shoot(g, pal, [c + .5 for c in e], [c + .5 for c in l], 1100, 720, 82, sun=(.2, .8, -.5), haze=230, sky=np.array((80, 24, 16), np.float32), ambient=.4, direct=.18, glow=light).save(os.path.join(sys.argv[1], f"hell_{n}.png")); print(n, flush=True)
