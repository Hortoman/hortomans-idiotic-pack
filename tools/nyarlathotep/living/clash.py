"""Does the skull go through the floor, his chest, the sun? python3 clash.py [1|2]: per move the worst picture, in units (16 = a block). Run after every change of the head's shape"""
from moves import *
if __name__ == "__main__":
    ph = int(sys.argv[1]) if len(sys.argv) > 1 else 1; M = King(phase=ph, paint=False); by = {}
    for q in M.B.quads: by.setdefault(q.bone, []).extend((q.o, q.o + q.eu, q.o + q.ev, q.o + q.eu + q.ev))
    by = {b: np.array(v) for b, v in by.items()}; H = np.concatenate([by["skull"]]); core = [np.array(M.skull(0, y, z)) for y, z in ((12, -4), (15, 4), (18, 12))]
    for k, f in moves_of(ph).items():
        P, x = f(M); low = (9, 0); near = {"chest": (99, 0), "sun": (99, 0)}
        for i in range(0, len(P), 2):
            T = P[i].bones(); y = min(float((by[b] @ T[b][0].T + T[b][1])[:, 1].min()) for b in ("skull", "jaw")); low = min(low, (y, i))
            for nm, bs in (("chest", ("chest", "ribR", "ribL", "clavR", "clavL")), ("sun", ("sun",))):
                A = np.concatenate([by[b] @ T[b][0].T + T[b][1] for b in bs if b in by]); d = min(float(np.linalg.norm(A - (T["skull"][0] @ c + T["skull"][1]), axis=1).min()) for c in core); near[nm] = min(near[nm], (d, i))
        print(f"{k:9s} lowest {low[0]:6.1f} at {low[1]:3d} | middle of the skull to chest {near['chest'][0]:5.1f} at {near['chest'][1]:3d}, to sun {near['sun'][0]:5.1f} at {near['sun'][1]:3d}", flush=True)
