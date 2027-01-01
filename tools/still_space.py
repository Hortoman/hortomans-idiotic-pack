#!/usr/bin/env python3
"""How much room each figure of the museum takes: in the pose it holds, and through everything it does (its small motion and the acts behind "See It Move"). In blocks from the spot it stands on: right, left, front, back of itself, below, above.
python3 tools/still_space.py MOB [pose] ...      `space` below is what the house's check uses (tools/museum_check.py)"""
import functools, json, sys
import numpy as np
import diorama_view as V
AT = {"spot": {"x": 0., "z": 0.}, "y": 0.}
def figure(mob, pose, coat=0, age=None):
    S = known(mob); return {"id": "qol:still_" + mob, "still": {"pose": S["poses"].index(pose), "coat": coat, "yaw": 0, **({"age": age} if age else {})}, **AT}
@functools.lru_cache(None)
def known(mob):
    t = open(f"{V.ROOT}/QoL_BP/scripts/zoo_stills.js").read(); i = t.index(f'"{mob}": {{'); return json.loads(t[i:t.index("}", i) + 1].split(": ", 1)[1])
def points(m, bones=None): return V.corners(m, *V.still(m, bones))
def moments(m, step=.15):
    """(name, second, bones) through the small motion over its pose and through every act"""
    for t in np.arange(0, 6, .5): yield "rest", t, V.moment(m, t)
    for a, T in enumerate(V.acts(m), 1):
        for t in np.linspace(0, T, max(8, int(T / step))): yield f"act{a}", t, V.moment(m, t, a)
@functools.lru_cache(None)
def space(mob, pose, coat=0, age=None):
    """held: corners [lo, hi] of the pose; all: of everything; low: {act: lowest point over its time}"""
    m = figure(mob, pose, coat, age); P = points(m); held = np.array([P.min(0), P.max(0)]); every = held.copy(); low = {}
    for n, t, b in moments(m):
        Q = points(m, b); every[0] = np.minimum(every[0], Q.min(0)); every[1] = np.maximum(every[1], Q.max(0)); low.setdefault(n, []).append(float(Q[:, 1].min()))
    return {"held": held, "all": every, "low": {n: (min(v), max(v)) for n, v in low.items()}, "hull": P}
if __name__ == "__main__":
    for q in sys.argv[1:]:
        mob, *p = q.split(":")
        for pose in p or known(mob)["poses"]:
            s = space(mob, pose); f = lambda b: " ".join(f"{v:5.1f}" for v in (b[0][0], b[1][0], b[0][2], b[1][2], b[0][1], b[1][1])); print(f"{mob:26}{pose:10} held {f(s['held'])} | all {f(s['all'])} | low {' '.join(f'{n} {a:.2f}..{b:.2f}' for n, (a, b) in s['low'].items())}", flush=True)
