"""Reads every clip back as the game would and looks for what the eye forgives in a small picture:
    python3 check.py [mob ...]      sunk: how far anything goes under the ground, in units; float: how high the lower foot hangs when the dance wants it down; snap: the fastest turn of a joint between two pictures (24 a second); jump: first against last picture; keys and size of the clip"""
import json, sys
import numpy as np
from film import Star, DANCES, M
def corners(star, dance, t): return np.concatenate([p for p, _ in star.faces(dance, t)])
bad = 0
for mob in sys.argv[1:] or ["dummy", "zombie", "amblypygid", "humbaba"]:
    s = Star(mob); B = s.body; feet = set(B.under(B.limbs[B.feetn[0]].line[-1]) + B.under(B.limbs[B.feetn[1]].line[-1]))
    for name, D in DANCES.items():
        ts = np.arange(0, D.length, 1 / 24); low = np.array([corners(s, name, t)[:, 1].min() for t in ts[::2]]) - B.floor; c = s.clips[name]; want = np.array([min(D.at(t)["RF"][1], D.at(t)["LF"][1]) for t in ts[::2]]) * B.high
        snap = (0, ""); keys = 0
        for b, ch in c["bones"].items():
            keys += sum(len(v) if isinstance(v, dict) else 1 for v in ch.values()); r = np.array([M.turn(M.number(ch.get("rotation"), t, (0, 0, 0))) for t in ts]); a = np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", r[1:], r[:-1]) - 1) / 2, -1, 1))); snap = max(snap, (round(float(a.max()), 1), f"{b} {ts[a.argmax()]:.2f}s"))
        jump = max(np.abs(M.turn(M.number(ch.get("rotation"), 0, (0, 0, 0))) - M.turn(M.number(ch.get("rotation"), D.length, (0, 0, 0)))).max() for ch in c["bones"].values())
        sunk, over = -min(0, low.min()), (low - np.maximum(want, 0)).max(); ok = sunk < .045 * B.high and over < .07 * B.high and snap[0] < 80 and jump < .02; bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {mob:11}{name:9} sunk {sunk:5.2f}  float {over:5.2f}  (hips {B.high:4.1f})  snap {snap[0]:5.1f} {snap[1]:20} jump {jump:.3f}  bones {len(c['bones'])} keys {keys}  {len(json.dumps(c, separators=(',', ':'))) // 1024} KB")
print("ALL GOOD" if not bad else f"{bad} to mend"); sys.exit(bad > 0)
