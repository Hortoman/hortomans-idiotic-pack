"""The stills of the fourth phase: python3 stills4.py -> pictures/four (both), four_face, four_blows, heir_blows"""
from tower import *; import heir; from moves import sand_, shifted; from PIL import Image
G = sand_(); M = Tower(); H = heir.Heir(); sky = (30, 32, 40)
S = lambda B, T, y, p, sc, at, W, Hh: scene(B, T, y, p, sc, W, Hh, at, G if p > 0 else None, 2, sky, (), (150, 90)); row = lambda L: np.concatenate(L, 1)
def both(PT, PH, at=(-78, 0, -92), turn=-24): D = PT.bones(); R = ry(turn); return D, {k: (R @ r, R @ t + V(*at)) for k, (r, t) in PH.bones().items()}
A, B = both(TMOVES["idle"](M)[0][44], heir.HMOVES["idle"](H)[0][20]); Q = M.B.quads + H.B.quads; T = {**{("T", k): v for k, v in A.items()}, **{("H", k): v for k, v in B.items()}}
for q in M.B.quads: q.bone = ("T", q.bone)
for q in H.B.quads: q.bone = ("H", q.bone)
Image.fromarray(S(Q, T, 158, 5, 3.9, (-10, 94, -30), 1500, 960)).save("pictures/four.png"); K = lambda P, w: {(w, k): v for k, v in P.items()}
P = TMOVES["rage"](M)[0][100]; Image.fromarray(row([S(M.B.quads, K(P.bones(), "T"), 166, 3, 6.6, (0, 116, -8), 800, 860), S(H.B.quads, K(heir.HMOVES["roar"](H)[0][40].bones(), "H"), 156, 4, 11, (0, 62, -10), 700, 860)])).save("pictures/four_face.png")
L = []
for n, i, y, at, sc in (("sweep", 44, 150, (0, 84, -20), 2.5), ("crush", 46, 146, (0, 104, -10), 2.3), ("maw", 38, 130, (0, 90, 0), 2.6), ("gather", 78, 150, (0, 92, -10), 2.7), ("rain", 60, 160, (0, 108, 0), 2.2), ("rage", 98, 160, (0, 96, 0), 2.2), ("birth", 60, 146, (0, 50, 0), 3.0), ("pant", 20, 150, (0, 60, 0), 3.0)): L.append(S(M.B.quads, K(TMOVES[n](M)[0][i].bones(), "T"), y, 6, sc, at, 480, 520))
Image.fromarray(np.concatenate([row(L[:4]), row(L[4:])], 0)).save("pictures/four_blows.png"); L = []
for n, i, y, at in (("run", 8, 130, (0, 30, 6)), ("snap", 18, 120, (0, 30, -22)), ("whirl", 34, 160, (0, 26, 10)), ("spring", 32, 120, (0, 50, -10)), ("bore", 78, 150, (0, 44, -14)), ("clutch", 48, 146, (0, 40, 0)), ("spit", 18, 130, (0, 34, 0)), ("pant", 10, 122, (0, 20, 10))): L.append(S(H.B.quads, K(heir.HMOVES[n](H)[0][i].bones(), "H"), y, 8, 3.7, tuple(np.add(at, (0, 6, -8))), 480, 460))
Image.fromarray(np.concatenate([row(L[:4]), row(L[4:])], 0)).save("pictures/heir_blows.png")
