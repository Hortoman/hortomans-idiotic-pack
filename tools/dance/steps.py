"""The dances, written once for no body in particular. Watched picture by picture from public clips and written down by hand; no motion file of any game was copied.
Everything is measured in the dancer, so it fits any size:
  hip    (to his left, up, forward) in legs            turn  hips: yaw to his left, pitch forward, roll to his left, degrees      chest, head  the same, on top of the hips and of the chest
  RH LH  hand from its shoulder: (out, up, forward) in arms     RE LE  where the elbow points     RF LF  foot from where it stands at rest: (out, up, forward) in legs     RK LK  where the knee points
A key holds only what changes; what it leaves out goes back to REST."""
import numpy as np
from scipy.interpolate import PchipInterpolator
REST = dict(hip=(0, 0, 0), turn=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), RH=(.2, -.9, .12), LH=(.2, -.9, .12), RE=(.7, -.3, -.6), LE=(.7, -.3, -.6), RF=(.06, 0, 0), LF=(.06, 0, 0), RK=(.2, .1, 1), LK=(.2, .1, 1))
UP, LOW, SIDE, IN = (1, .35, 0), (.4, -1, -.1), (1, 0, -.5), (-.7, 0, 1)              # elbows: high, low, out behind; knees turned in
def mirror(k):
    """the same key for the other side"""
    o = {}
    for n, v in k.items():
        m = {"R": "L", "L": "R"}.get(n[0], n[0]) + n[1:]
        o[m] = (-v[0], v[1], v[2]) if n == "hip" else (-v[0], v[1], -v[2]) if n in ("turn", "chest", "head") else v
    return o
class Dance:
    """at(t) -> every channel at that second. It loops: the last key leads into the first"""
    def __init__(s, name, length, keys, title):
        s.name, s.length, s.title = name, length, title; keys = sorted(keys, key=lambda k: k[0]); T = np.array([k[0] for k in keys]); assert T[0] >= 0 and T[-1] < length; s.keys = T
        t = np.concatenate([T[-3:] - length, T, T[:3] + length]); s.f = {}
        for n, r in REST.items(): V = np.array([k[1].get(n, r) for k in keys], float); s.f[n] = PchipInterpolator(t, np.concatenate([V[-3:], V, V[:3]]))
    def at(s, t): return {n: f(t % s.length) for n, f in s.f.items()}
K = lambda t, **k: (t, k)
# ---- 1. the default dance: 41 pictures of one loop of 6.4 seconds
DEFAULT = [
    K(0.00, RH=(.22, -.88, .15), LH=(.22, -.88, .15), RF=(.1, 0, 0), LF=(.1, 0, 0)),
    K(0.20, hip=(0, -.04, 0), RH=(.4, -.3, .55), LH=(.62, -.28, .45), RF=(.1, 0, 0), LF=(.1, 0, 0)),
    K(0.40, hip=(.02, -.05, 0), chest=(0, -10, 0), head=(0, -18, 0), RH=(-.24, -.2, .5), LH=(-.3, -.2, .48), RE=LOW, LE=LOW, RF=(.12, 0, .05), LF=(.08, 0, 0)),
    K(0.58, hip=(.06, .02, 0), turn=(0, 8, -6), chest=(-8, 12, -12), head=(0, 6, -16), RH=(.42, .28, .5), LH=(-.12, .3, .5), RE=(1, -.3, 0), LE=UP, RF=(.02, .34, -.36), LF=(.04, 0, 0)),
    K(0.79, hip=(0, -.1, 0), turn=(0, 4, -4), chest=(6, 14, -10), head=(0, -30, 6), RH=(.18, -.8, .35), LH=(-.1, -.72, .4), RE=SIDE, LE=SIDE, RF=(.1, .02, 0), LF=(.12, .02, .05)),
    K(1.11, hip=(-.05, .03, 0), chest=(0, 6, 0), RH=(-.05, -.32, .42), LH=(-.05, -.32, .42), RE=UP, LE=UP, LF=(-.02, .36, .06)),
    K(1.30, hip=(-.02, -.1, .03), turn=(-8, 0, 0), chest=(10, 6, 0), RH=(.2, -.68, .28), LH=(.12, -.62, .2), RE=SIDE, LE=SIDE, LF=(-.18, 0, .28), RF=(0, .08, -.28)),
    K(1.49, hip=(.03, -.08, 0), chest=(6, 6, -4), RH=(.25, -.5, .42), LH=(.18, -.38, .28), RE=SIDE, LE=UP, LF=(.1, 0, .08), RF=(0, .16, -.18)),
    K(1.68, hip=(.05, .02, 0), chest=(6, 8, -4), RH=(.22, -.48, .42), LH=(.05, -.42, .34), RE=SIDE, LE=UP, LF=(.12, 0, 0), RF=(.12, .32, .14)),
    K(1.86, hip=(0, -.08, .04), turn=(8, 0, 0), chest=(10, 4, 4), RH=(.05, -.72, -.05), LH=(.22, -.62, .04), RE=SIDE, LE=(1, .1, -.6), RF=(-.1, 0, .32), LF=(.12, .08, -.22)),
    K(2.05, hip=(0, -.2, 0), turn=(0, 4, 0), chest=(-6, 4, -8), RH=(.55, -.52, .2), LH=(.42, .02, .3), RE=(.6, .4, -.5), LE=UP, RF=(.38, 0, 0), LF=(.48, 0, 0), RK=IN, LK=IN),
    K(2.25, hip=(0, -.1, 0), chest=(0, 2, 4), RH=(.88, -.12, .3), LH=(.9, .12, .3), RE=(.2, -1, 0), LE=(.2, -1, 0), RF=(.26, 0, .08), LF=(.18, .03, 0)),
    K(2.43, hip=(.03, .02, 0), turn=(0, 6, 0), chest=(0, 8, 0), RH=(.0, -.02, .5), LH=(-.1, -.05, .5), RE=LOW, LE=(.8, -.4, 0), RF=(.12, .3, .3), LF=(.08, .03, 0)),
    K(2.55, hip=(0, .07, 0), turn=(0, 4, 0), chest=(0, 8, 0), head=(0, 8, 0), RH=(.24, .28, .5), LH=(-.05, .18, .5), RE=(.8, -.6, 0), LE=UP, RF=(.14, .14, .16), LF=(.08, .16, .02)),
    K(2.70, hip=(-.04, -.03, 0), chest=(0, 0, -3), RH=(.18, .8, .25), LH=(.18, .8, .25), RE=(1, .1, .1), LE=(1, .1, .1), LF=(.12, .3, -.36), RF=(0, 0, 0)),
    K(2.86, hip=(-.04, -.07, 0), RH=(.28, .42, .35), LH=(.14, .36, .42), RE=UP, LE=UP, LF=(-.22, 0, .2), RF=(.02, .05, -.1)),
    K(2.95, hip=(-.03, -.06, 0), RH=(-.02, .06, .42), LH=(-.02, .06, .42), RE=UP, LE=UP, LF=(-.2, 0, .2), RF=(.02, .05, -.12)),
    K(3.09, hip=(-.05, -.08, 0), turn=(0, 6, 4), chest=(-6, 22, 12), head=(0, 12, 8), RH=(.2, -.88, .2), LH=(.28, -.84, .2), RE=SIDE, LE=SIDE, LF=(-.12, .02, .24), RF=(.16, 0, 0)),
    K(3.27, hip=(-.02, -.08, 0), turn=(0, 6, 4), chest=(-4, 20, 10), head=(0, 10, 6), RH=(.28, -.78, .22), LH=(.35, -.78, .25), RE=SIDE, LE=SIDE, LF=(-.02, 0, .22), RF=(.12, .04, 0)),
    K(3.48, hip=(.02, -.04, 0), chest=(4, 6, 6), RH=(.02, -.45, .42), LH=(.2, -.45, .4), RE=UP, LE=(1, .1, -.2), LF=(-.12, 0, .16), RF=(.04, .16, -.3)),
    K(3.66, hip=(.05, .03, 0), chest=(0, -4, 0), head=(0, -12, 0), RH=(.14, -.82, .15), LH=(.12, -.76, .2), RF=(.04, .38, .1), LF=(.08, 0, 0)),
    K(3.82, hip=(0, -.12, 0), chest=(4, 6, -4), RH=(.14, -.7, .28), LH=(.02, -.45, .4), RE=SIDE, LE=UP, RF=(.22, 0, .1), LF=(.16, 0, 0)),
    K(4.00, hip=(0, -.09, .02), turn=(0, 0, -4), chest=(6, 0, -10), head=(0, -12, 0), RH=(.3, -.58, .35), LH=(-.02, -.12, .42), RE=(1, 0, -.3), LE=UP, RF=(.26, 0, .24), LF=(.14, .02, -.14)),
    K(4.27, hip=(0, -.03, 0), chest=(0, 0, -8), head=(0, -4, 0), RH=(.16, -.84, .16), LH=(-.1, -.28, .42), RE=SIDE, LE=UP, RF=(.04, 0, 0), LF=(.02, 0, 0)),
    K(4.54, hip=(-.03, -.04, .02), chest=(4, 4, -6), RH=(.18, -.62, .32), LH=(.34, -.5, .25), RE=(1, 0, -.3), LE=(1, .4, -.3), RF=(.04, 0, .2), LF=(.24, .2, -.06)),
    K(4.70, hip=(-.04, .03, 0), chest=(4, 0, 0), RH=(-.12, -.14, .4), LH=(.2, -.62, .08), RE=UP, LE=(1, .1, -.6), LF=(.06, .34, .06)),
    K(4.89, hip=(-.03, -.07, .02), turn=(8, 0, 0), chest=(14, 0, 0), RH=(.02, .12, .97), LH=(.16, -.6, .04), RE=(.6, -.8, 0), LE=(1, .1, -.6), LF=(-.2, 0, .22), RF=(0, .06, -.14)),
    K(5.07, hip=(0, -.04, 0), turn=(6, 0, 0), chest=(14, 0, 2), RH=(.04, .08, .97), LH=(.16, -.6, .04), RE=(.6, -.8, 0), LE=(1, .1, -.6), LF=(-.04, 0, .1), RF=(0, .14, -.2)),
    K(5.26, hip=(.05, .03, 0), chest=(14, 0, 3), RH=(.12, .12, .96), LH=(.14, -.56, .06), RE=(.6, -.8, 0), LE=(1, .1, -.6), RF=(.08, .34, .06), LF=(.06, 0, 0)),
    K(5.46, hip=(.0, -.06, .03), chest=(12, 0, 0), RH=(.16, .1, .95), LH=(.16, -.6, .04), RE=(.6, -.8, 0), LE=(1, .1, -.6), RF=(0, 0, .26), LF=(.12, .1, -.12)),
    K(5.64, hip=(-.02, -.02, 0), chest=(6, 0, 0), RH=(.24, .12, .62), LH=(.18, -.62, .06), RE=(1, .0, 0), LE=(1, .1, -.6), RF=(.02, 0, .06), LF=(.12, .18, -.06)),
    K(5.88, hip=(0, -.05, 0), turn=(-10, 0, 0), chest=(-8, -2, 0), RH=(.1, -.12, .55), LH=(.05, -.45, .4), RE=(.8, -.6, 0), LE=(.8, -.6, 0), RF=(.2, 0, .1), LF=(.14, 0, -.06)),
    K(6.02, hip=(-.02, -.05, 0), turn=(-14, 0, 0), chest=(-10, -9, -3), head=(12, -4, -8), RH=(-.4, -.32, .32), LH=(-.38, -.24, .38), RE=(.7, -.6, .4), LE=(.7, -.6, .4), RF=(.2, 0, .1), LF=(.16, 0, -.06)),
    K(6.24, hip=(-.02, -.05, 0), turn=(-14, 0, 0), chest=(-10, -10, -3), head=(12, -6, -10), RH=(-.4, -.3, .32), LH=(-.38, -.22, .38), RE=(.7, -.6, .4), LE=(.7, -.6, .4), RF=(.2, 0, .1), LF=(.16, 0, -.06))]
# ---- 2. the horse: right, left, right right, left, right, left left; eight beats of reins and eight of lasso, at 132 beats a minute
def gangnam():
    b, out = 60 / 132, []; feet = "RLRRLRLL" * 2
    for i, f in enumerate(feet):
        o = "L" if f == "R" else "R"; s = -1 if f == "R" else 1; t = i * b; lasso = i >= 8; last = feet[i - 1]
        for dt, air in ((-.5, 1), (0, 0)):                                                    # in the air, then down on the beat
            side = -s * .07 if air else s * .03; k = dict(hip=(side, .06 if air else -.17, 0), turn=(0, 6, s * 3 if air else 0), chest=(0, 8 if air else 14, -s * 6 if air else 0), head=(0, -10 if air else -2, 0))
            k[f + "F"] = (.36, .4, .12) if air else (.26, 0, 0); k[o + "F"] = (.2, .05, 0) if air else (.24, 0, 0); k["RK"] = k["LK"] = (.9, .3, 1)
            up = .24 if air else -.12; k["RH"], k["LH"] = (-.48, -.26 + up, .52), (-.46, -.36 + up, .42); k["RE"] = k["LE"] = (1, .25, -.1)
            if lasso: k["LH"] = (-.16, -.22 + up * .5, .5); k["LE"] = (1, .2, 0); k.pop("RH"); k.pop("RE")
            out.append((round((t + dt * b) % (16 * b), 4), k))
    ends = [q for q in out if "RH" not in q[1]]; first, last = 7.5 * b, 15 * b
    for q in ends:
        a = 2 * np.pi * (q[0] / b); q[1]["RH"] = (.12 + .2 * np.cos(a), .78, .1 + .2 * np.sin(a)); q[1]["RE"] = (1, .1, .3)
    for i in np.arange(8, 15.01, .25):                                                       # the lasso needs two more keys a turn
        if (i * 2) % 1:
            d = Dance("x", 16 * b, [q for q in out], ""); v = {n: tuple(x) for n, x in d.at(i * b).items()}; a = 2 * np.pi * i; v["RH"] = (.12 + .2 * np.cos(a), .78, .1 + .2 * np.sin(a)); v["RE"] = (1, .1, .3); ends.append((round(i * b, 4), v))
    return 16 * b, sorted({q[0]: q for q in out + ends}.values(), key=lambda q: q[0])
# ---- 3. the Carlton, Vilemaw's dance: both arms swung low to one side and up by the head, then the other; 1.32 seconds there and back
def carlton():
    h, half = .66, [
        (.00, dict(hip=(.08, .0, 0), turn=(0, 0, 0), chest=(6, 0, -3), head=(10, 0, 6), LH=(.32, .42, .3), LE=(.8, -.7, 0), RH=(-.08, -.1, .45), RE=(.7, -.8, 0), RF=(.05, .07, .04), LF=(.12, 0, 0))),
        (.13, dict(hip=(.05, -.04, 0), turn=(0, 3, 0), chest=(8, 4, -2), head=(6, 6, 2), LH=(.62, .08, .32), LE=(.6, -.8, 0), RH=(.04, -.32, .42), RE=(.8, -.6, 0), RF=(.12, .05, .04), LF=(.12, 0, 0))),
        (.27, dict(hip=(0, -.09, 0), turn=(0, 6, 3), chest=(4, 9, 3), head=(0, 10, 0), LH=(.6, -.5, .22), LE=(.6, -.3, -.6), RH=(.2, -.56, .25), RE=(1, -.2, -.5), RF=(.22, 0, .04), LF=(.12, 0, 0))),
        (.40, dict(hip=(-.09, -.1, .01), turn=(-4, 6, 6), chest=(-10, 8, 8), head=(-6, 8, 0), LH=(.0, -.62, .4), LE=(1, -.2, -.3), RH=(.62, -.42, .3), RE=(.4, -.8, -.4), RF=(.2, 0, .02), LF=(.12, .03, 0))),
        (.52, dict(hip=(-.12, -.06, .02), turn=(-4, 3, 6), chest=(-10, 3, 7), head=(-12, 0, -4), LH=(-.2, -.38, .42), LE=(1, -.2, 0), RH=(.8, .02, .28), RE=(.3, -1, 0), RF=(.16, 0, 0), LF=(.1, .06, .02)))]
    return 2 * h, [(t, k) for t, k in half] + [(round(t + h, 3), mirror(k)) for t, k in half]
DANCES = {d.name: d for d in (Dance("default", 6.42, DEFAULT, "Default dance"), Dance("gangnam", *gangnam(), "Gangnam Style"), Dance("carlton", *carlton(), "The Carlton (Vilemaw)"))}
