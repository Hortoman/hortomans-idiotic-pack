"""Do planted feet stay put in a fight the real script played? python3 slide.py replay.json ... -> per body and move: blocks per second that the steadiest low foot or hand slides over the floor.
0 = planted. A walk under .5 cannot be seen; over 1.2 it skates."""
import json, sys, collections, numpy as np
from replay import *
def low(f):
    q, w = None, None; b = NAME[f["ph"]]
    if b not in C: C[b] = (load(b), {})
    (nn, bones, an, info, _), _q = C[b]; back = f["act"] == "back"; a = "walk" if back else f["act"]; A = an[f"animation.{nn}.{a}"]; mv = info.get(a, {}); L = A["animation_length"]; s = (-f["t"] if back else f["t"]) / 20 % L if mv.get("loop") else min(f["t"] / 20, L)
    P = pose(bones, A, s, (an[f"animation.{nn}.lean_{a}"], f["lean"]) if f.get("lean") else None); R = spin(f["yaw"]); T = V(-f["x"] / K, 0, -f["z"] / K); out = {}
    for z in bones:
        n = z["name"]
        if TIP(n) and abs(np.linalg.det(P[n][0])) > 1e-6: r, p = P[n]; c = V(*z["pivot"]); out[n] = R @ (F @ (r @ c + p)) + T
    return out
TIP = lambda n: any(k in n.lower() for k in ("foot", "toe", "hand", "palm", "knuckle", "stilt"))
def main():
    D = collections.defaultdict(list)
    for a in sys.argv[1:]:
        L = json.load(open(a)); old = None
        for f in L:
            if not f or f["ph"] not in "1234": old = None; continue
            now = low(f)
            if old and old[0]["ph"] == f["ph"] and old[0]["act"] == f["act"] and f["t"] > 6:
                v = [math.hypot(now[n][0] - old[1][n][0], now[n][2] - old[1][n][2]) * K * 20 for n in now if n in old[1] and now[n][1] < 9 and old[1][n][1] < 9]
                if v: D[f["ph"], f["act"]].append(min(v))
            old = (f, now)
    for k, v in sorted(D.items()):
        if len(v) > 60: print(*k, f"n={len(v)} half={np.median(v):.2f} worst tenth={np.percentile(v, 90):.2f}")
if __name__ == "__main__": main()
