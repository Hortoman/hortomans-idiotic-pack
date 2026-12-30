"""Finds the hands, the feet and the hip of a body by looking at it: bones that come in pairs, left and right, are limbs; those that reach the ground are legs.
    python3 guess.py            what it finds in every mob of the pack        guess(geometry) -> the line for bodies.py, or None"""
import numpy as np, re
from fit import Body, modern
NOT = re.compile(r"^head|neck|waist|^ab\d|^band|^bit|^side|^sc[RL]|^ant[RL]$|^nail|^open|drool|rein|saddle|bag|bridle|muzzle|ear(?!m)|eye|lid|horn|jaw|fang|tusk|whisk|brow|cheek|lip|tooth|teeth|gill|lash|armor|sleeve|pants|sock|boot|legging|item|gut|cord|nostril|antenna|feel|tail|fluke|wing|feather|mane|spike|frill|halt|pupil|iris|barb|chel|mandib|rag|scale", re.I)
def guess(geo):
    g = modern(geo); names = {b["name"].lower() for b in g["bones"]}; by = {b["name"].lower(): b["name"] for b in g["bones"]}
    if any(b.get("bind_pose_rotation") for b in g["bones"]): return None                      # a skin drawn lying down: not understood yet
    if {"rightarm", "leftarm", "rightleg", "leftleg", "body"} <= names: return dict(hands=[[by["rightarm"], by["leftarm"]]], feet=[by["rightleg"], by["leftleg"]])
    T = Body.__new__(Body); T.geo, T.off = g, {}; T.b = {b["name"]: b for b in g["bones"]}; T.settle(); piv = {n: T.pivot(n) for n in T.b}
    allp = T.corners(list(T.b)); floor, top = allp[:, 1].min(), allp[:, 1].max(); tall = top - floor; size = np.ptp(allp, axis=0).max(); pairs, used = [], set()
    def mir(n):
        """its other side: the nearest to its mirror image, of about as many boxes"""
        w = lambda k: sum(len(T.b[q].get("cubes", ())) for q in T.under(k)); c = [(np.abs(piv[m] * (-1, 1, 1) - piv[n]).max(), m) for m in T.b if m != n and m not in used and T.b[m].get("parent") == T.b[n].get("parent") and piv[m][0] * piv[n][0] < -1e-4 and w(n) * .6 <= w(m) <= w(n) / .6]
        return min(c)[1] if c and min(c)[0] < .06 * size else None
    for n in sorted(T.b, key=lambda n: len(T.up(n))):
        if any(a in used for a in T.up(n)) or NOT.search(n) or not len(T.under(n)): continue
        m = mir(n)
        if m is None or NOT.search(m): continue
        P, Q = T.corners(T.under(n)), T.corners(T.under(m)); 
        if len(P) < 8 or len(Q) < 8: continue
        used |= {n, m}; far = np.linalg.norm(P - piv[n], axis=1).max(); n, m = sorted((n, m), key=lambda k: piv[k][0]); pairs.append(dict(n=n, m=m, sole=max(P[:, 1].min(), Q[:, 1].min()) - floor, far=far, z=(piv[n][2] + piv[m][2]) / 2, y=piv[n][1]))
    def end(root):
        """down the limb: at each fork the branch that reaches farthest; toes and fingers are left to the last bone that is one piece"""
        n, line = root, [root]
        while True:
            kids = [k for k in T.b if T.b[k].get("parent") == n and not NOT.search(k)]
            turned = [k for k in kids if any(T.b[k].get("rotation") or ())]
            if n == root and len(turned) > 1: return max(turned, key=lambda k: np.linalg.norm(piv[k] - piv[root]))      # segments side by side
            kids = [k for k in kids if k not in turned]
            if not kids: return n
            reach = {k: np.linalg.norm(T.corners(T.under(k)) - piv[root], axis=1).max() for k in kids}; long = [k for k in kids if reach[k] > .9 * max(reach.values()) and np.linalg.norm(piv[k] - piv[n]) > .02 * size]
            if len(long) > 2 or (len(long) != 1 and len(line) > 1): return n
            n = max(kids, key=reach.get); line.append(n)
            if len(line) > 5: return line[4]
    legs = [p for p in pairs if p["sole"] < .1 * tall and p["y"] - floor > .15 * tall and p["far"] > .2 * tall]; arms = [p for p in pairs if p not in legs and p["far"] > .22 * size and p["sole"] < .75 * tall]
    if not legs: return None
    legs.sort(key=lambda p: p["z"]); arms.sort(key=lambda p: (-p["far"]))
    if len(legs) > 1: feet, hands = legs[-1], arms[:1] + legs[:-1]
    elif arms: feet, hands = legs[0], arms[:1]
    else: return None
    o = dict(hands=[[end(p["n"]), end(p["m"])] for p in hands], feet=[end(feet["n"]), end(feet["m"])]); tail = [k for k in T.b if re.match(r"^(tail|ring)_?\d*$", k)]; tail.sort(key=lambda k: len(T.up(k))); tail = [k for i, k in enumerate(tail) if i == 0 or T.b[k].get("parent") == tail[i - 1]]
    if tail: o["tail"] = tail[:6]
    if tail and tail[0].startswith("ring") and len(legs) > 1: o["hip"] = tail[0]
    return o
if __name__ == "__main__":
    import make_dances
    for n, g, k, why in make_dances.ours(): print(f"{n:34}", k or "-", why)
