"""The fourth phase on film: python3 film4.py out.mp4. The big one, and beside it his skull on its cord. The player stands there for size; fire and the far end of the cord are drawn here only to show the idea, in the game they are particles"""
import subprocess, multiprocessing as mp
import film as FI
from orphan import *
from moves import sand_
from PIL import Image, ImageDraw, ImageFont
W, H = 720, 640
I3 = (np.eye(3), np.zeros(3))
def tube(pts, w, m):
    B = Body(step=2.0); B.loft("b", [V(*p) for p in pts], w, m, None, 5)
    for q in B.quads: q.tex = np.nan_to_num(q.f(), nan=60.)
    return B.quads
def at_(bones, yaw, pos): Y = ry(yaw); return {b: (Y @ R, Y @ t + pos) for b, (R, t) in bones.items()}
#        name of the move, of the puppet's move, view from, to, scale, what is looked at, words
SHOTS = (("idle", "idle", 160, 138, 2.85, (18, 84, -14), "phase four: it, and what is left of him"), ("walk", "walk", 128, 128, 2.85, (18, 84, -10), "walk"), ("sweep", "idle", 150, 160, 2.6, (10, 74, -24), "sweep: all the way round"), ("stomp", "slash", 140, 126, 2.6, (10, 80, -20), "stomp, and he slashes"), ("bite", "yank", 126, 116, 2.6, (6, 74, -30), "bite, and he is thrown at you"), ("shed", "idle", 150, 146, 2.6, (12, 80, -14), "shed: they are alive"), ("scream", "idle", 158, 146, 2.35, (0, 84, -36), "scream: a pillar of fire, dragged across"), ("pant", "drop", 146, 138, 3.1, (18, 60, -14), "it is down, so nobody holds the strings: your turn"))
SPOT = V(74, 0, -36)
def frame_(j):
    s, i, r = j; k, o, ya, yb, sc, at, name = SHOTS[s]; P, x = BIG[k]; Q, y = SMALL[o]; n = len(P); p = P[i % n]; loop = x["loop"]; q = Q[i % len(Q)] if y["loop"] else Q[min(i, len(Q) - 1)]; to = y["travel"][min(i, len(Q) - 1)] if not y["loop"] else 0; run_ = (x["travel"][i % n] + (i // n) * x.get("stride", 0)) if k == "walk" else 0
    pos = SPOT + ry(18) @ V(0, 0, -to); mb = at_(q.bones(), 18, pos); m = [(O.B.quads, mb)]; spot = V(-20, 0, -118); m += [(FI.MAN, {"m": (ry(200), spot)})] if k != "walk" else []
    a, b = ry(18) @ q.tail("u4") + pos, p.at("chest", V(4, 98, 10)); mid = (a + b) / 2 + V(0, -16 if k != "pant" else -34, 0); m.append((tube(curve([a, mid, b], 8), [1.9] * 9 if False else np.linspace(1.8, 4.2, len(curve([a, mid, b], 8))), CORD), {"b": I3}))
    if k == "scream" and 56 <= i <= 106:
        h, d = p.at("visage", V(0, 136, -16)), p.R["visage"] @ V(0, 0, -1); d = unit(V(d[0], min(d[1], -.62), d[2])); L = min(190, h[1] / -d[1]); w = 3 + 9 * min(1, (i - 56) / 5) * min(1, (107 - i) / 4); m.append((tube([h, h + d * L * .5, h + d * L], [w * .6, w, w * 1.25], FIRE), {"b": I3}))
    fl = (lambda a, b_: G(a, b_ - run_)) if k == "walk" else G; t = i / LEN[s]; im = Image.fromarray(scene(M.B.quads, p.bones(), ya + (yb - ya) * t, 8, sc, W, H, at, fl, 2, (58, 42, 44), m, (150, 90))); ImageDraw.Draw(im).text((16, 12), name, font=F, fill=(236, 214, 170)); return np.asarray(im)
if __name__ == "__main__":
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20); G = sand_(); FI.MAN = FI.man(); M, O = Chaos(), Orphan(); CORD = hosepaint(.40, 2.4, BEAST_, None, 3.6, True) if False else mat(lambda q: shade(hexs("1c0c0c", "5a3430", "a08078"), .45 + .3 * q.N[..., 1] + .18 * np.sin(q.s * 1.6)), 1, True); FIRE = mat(lambda q: shade(hexs("ff6a10", "ffb030", "fff0b0"), .55 + .4 * np.cos(q.th)), 1, True); BIG = {k: f(M) for k, f in CMOVES.items()}; SMALL = {k: f(O) for k, f in OMOVES.items()}
    LEN = [len(BIG[s[0]][0]) * (3 if s[0] == "walk" else 1) for s in SHOTS]; J = [(s, i, 0) for s in range(len(SHOTS)) for i in np.arange(0, LEN[s], 1.5).astype(int)]; only = sys.argv[2:]; J = J if not only else [j for j in J if SHOTS[j[0]][0] in only]
    with mp.get_context("fork").Pool(2) as pool:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "20", "-i", "-", "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sys.argv[1]], stdin=subprocess.PIPE)
        for im in pool.imap(frame_, J, 6): ff.stdin.write(im.tobytes())
        ff.stdin.close(); ff.wait()
    print(len(J), "pictures")
