"""All bodies side by side, quickly, for me: python3 look.py one|two|three|tower|heir ... -> /tmp/look_<name>.png (front, three quarters, back)"""
import sys
from tower import *; import heir, moves3; from moves import sand_, moves_of; from PIL import Image
G = sand_(); SH = dict(one=(6.6, (0, 66, -2)), two=(5.8, (0, 66, -6)), three=(4.6, (0, 74, 0)), tower=(3.4, (0, 98, 0)), heir=(6.6, (0, 40, 8)))
for n in [a for a in sys.argv[1:] if a != "close"] or SH:
    if n in ("one", "two"): ph = 1 if n == "one" else 2; M = King(phase=ph); P = moves_of(ph)["idle"](M)[0][0]
    if n == "three": M = Thrall(); P = moves3.idle3(M)[0][0]
    if n == "tower": M = Tower(); P = tower(M, .1, gape=(26, 44, 26), twist=4)
    if n == "heir": M = heir.Heir(); P = heir.HMOVES["idle"](M)[0][12]
    sc, at = SH[n]; T = P.bones(); Image.fromarray(np.concatenate([scene(M.B.quads, T, y, p, sc, 700, 860, at, G, 2, (52, 52, 60), (), (160, 100)) for y, p in ((172, 4), (130, 6), (28, 10))], 1)).save(f"/tmp/look_{n}.png"); print(n, len(M.B.quads), M.B.texels(), flush=True)
    CL = dict(one=((140, 8, 15, (4, 66, -8)), (176, 2, 15, (30, 60, -20)), (20, 6, 11, (0, 60, 16))), two=((158, 2, 15, (-6, 74, -40)), (128, 6, 12, (0, 58, -10)), (20, 8, 11, (0, 74, 14))), three=((170, 2, 13, (0, 92, -48)), (140, 4, 10, (4, 56, -16)), (30, 12, 8, (0, 70, 34))), tower=((172, 2, 8.5, (0, 112, -8)), (120, 8, 7, (30, 40, -30)), (24, 8, 6, (0, 110, 10))), heir=((160, 2, 14, (0, 56, -34)), (100, 10, 11, (0, 26, 6)), (40, 18, 9, (0, 24, 20))))[n]
    Image.fromarray(np.concatenate([scene(M.B.quads, T, y, p, sc, 700, 760, at, G if p > 0 else None, 2, (52, 52, 60), (), (160, 100)) for y, p, sc, at in CL], 1)).save(f"/tmp/close_{n}.png")
