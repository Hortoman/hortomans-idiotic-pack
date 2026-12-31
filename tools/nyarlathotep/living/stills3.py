"""The stills of the third body: python3 stills3.py -> pictures/three, three_details, three_blows"""
from moves3 import *; from moves import sand_, shifted; from PIL import Image
G = sand_(); M = Thrall(); sky = (30, 32, 40); I3 = idle3(M)[0]
S = lambda P, y, p, sc, at, W, H, T=0: scene(M.B.quads, shifted(P, -T), y, p, sc, W, H, at, G if p > 0 else None, 2, sky, (), (130, 70)); row = lambda L: np.concatenate(L, 1)
P = I3[0]; Image.fromarray(row([S(P, 164, 4, 5.6, (0, 62, -4), 950, 860), S(P, 122, 7, 5.6, (0, 62, 0), 950, 860)])).save("pictures/three.png")
h, c, b = P.at("skull", M.skull(0, 7, -3)), P.at("chest", V(0, 62, -6)), P.at("mass", V(0, 76, 30)); Image.fromarray(row([S(P, 196, 2, 13, h, 640, 760), S(P, 150, 3, 11, c, 640, 760), S(P, 22, 14, 10, b, 640, 760)])).save("pictures/three_details.png")
L = []
for n, i, y, at, sc in (("snap", 24, 118, (0, 60, -30), 3.4), ("puppet", 18, 160, (0, 62, -14), 3.9), ("pillars", 36, 140, (0, 78, -14), 3.2), ("sweep", 44, 150, (0, 62, -24), 3.0), ("fall", 33, 140, (0, 100, 0), 2.8), ("ring", 62, 150, (0, 70, 0), 3.2), ("offer", 86, 140, (0, 76, -24), 3.6), ("roar", 48, 158, (0, 84, 0), 2.9)): Q, x = MOVES3[n](M); L.append(S(Q[i], y, 6, sc, at, 480, 520, x["travel"][i] if n != "fall" else 0))
Image.fromarray(np.concatenate([row(L[:4]), row(L[4:])], 0)).save("pictures/three_blows.png")
