"""Films: python3 film.py out.mp4 1|2 [move ...]. A player stands there for size. In `shed` the worms are let loose on him and he has to get out of the way; the look of the crown is drawn as two burning lines, in the game particles"""
import subprocess, multiprocessing as mp
from moves import *
import leech as LE
from PIL import Image, ImageDraw, ImageFont
W, H = 640, 640
def man():
    B = Body(step=1.0); c = lambda *a: mat(lambda q: shade(hexs(*a), .5 + .3 * q.N[..., 1]), 1, True)
    for x, y0, y1, w, d, m in ((-2, 0, 12, 4, 4, c("20264a", "3c4680")), (2, 0, 12, 4, 4, c("20264a", "3c4680")), (0, 12, 24, 8, 4, c("0c5a5c", "18a0a0")), (-6, 12, 24, 4, 4, c("8a5c44", "c89474")), (6, 12, 24, 4, 4, c("8a5c44", "c89474")), (0, 24, 32, 8, 8, c("8a5c44", "c89474"))): B.loft("m", [V(x, y0, 0), V(x, y1, 0)], [w * 1.414] * 2, m, [d * 1.414] * 2, 4)
    for q in B.quads: q.tex = np.nan_to_num(q.f(), nan=90.)
    return B.quads
def beams(P):
    B = Body(step=1.0); hot = mat(lambda q: shade(hexs("ff6a10", "ffb030", "fff0b0"), .5 + .5 * np.cos(q.th)), 1, True); d = P.R["skull"] @ M.skull.R @ V(0, 0, -1)
    for x, y in ((-3.2, 11.2), (3.2, 11.2)): a = P.at("skull", M.skull(x, y, -6.4)); B.loft("b", [a, a + d * min(260, a[1] / max(.05, -d[1]))], [1.1, 2.0], hot, None, 4)
    for q in B.quads: q.tex = q.f()
    return B.quads
def put_(bones, yaw, at): Y = ry(yaw) * (1.25, 1.5)[PH - 1]; return {b: (Y @ R, Y @ t + at) for b, (R, t) in bones.items()}
def hunt(start, t0, n, who, thrown=False, wait=0):
    """one worm from the picture it is let go: where it is and how it lies, for each picture. who(i): where the player is"""
    out = [None] * n; pos = V(start[0], 0, start[2]); i = t0; aim = lambda: math.degrees(math.atan2(-(who(i)[0] - pos[0]), -(who(i)[2] - pos[2]))); yaw = aim(); fwd = lambda: ry(yaw) @ V(0, 0, -1)
    def run(P, x, k0=0, k1=None, turn=0.0):
        nonlocal i, yaw, pos
        T = x["travel"]; base = pos.copy()
        for k in range(k0, k1 or len(P)):
            if i >= n: return
            if turn: d = (aim() - yaw + 180) % 360 - 180; yaw += max(-turn, min(turn, d))
            step_ = (T[k] - T[k - 1]) if k > k0 else 0; pos = pos + fwd() * step_ * (1.25, 1.5)[PH - 1]; out[i] = put_(P[k].bones(), yaw, pos.copy()) ; i += 1
    if thrown:
        P, x = LM["spring"]; goal = who(i) + V(start[0] * .9, 0, 46); a = V(*start)
        for k in range(17): u = k / 16; pos = a * (1 - u) + goal * u; out[i] = put_(P[44].bones(), yaw, V(pos[0], (start[1] - 10) * (1 - u) ** 1.0 + 26 * math.sin(math.pi * u), pos[2])); i += 1
        pos[1] = 0
    run(*LM["fall"], turn=0 if thrown else 1.5); run(*LM["crawl"], turn=6) if wait else None
    while i < n:
        while i < n and np.linalg.norm(who(i) - pos) > (118, 140)[PH - 1]: run(*LM["crawl"], turn=5)
        P, x = LM["late" if PH == 2 else "spring"]; run(P, x, 0, 30, turn=5); run(P, x, 30)
    return out
def shedscene():
    P, x = moves_of(PH)["shed"](M); I = moves_of(PH)["idle"](M)[0]; P = P + I + I[:60]; n = len(P); path = Pc(*zip(*[(a, b) for a, b in (((0, (-6, -150)), (122, (-6, -150)), (134, (34, -146)), (164, (34, -146)), (178, (-14, -160)), (212, (-14, -160)), (226, (30, -150)), (n, (30, -150))) if PH == 1 else ((0, (-6, -150)), (118, (-6, -150)), (130, (40, -140)), (168, (40, -140)), (180, (-10, -170)), (226, (-10, -170)), (240, (36, -150)), (n, (36, -150))))]), axis=0); who = lambda i: V(path(min(i, n))[0], 0, path(min(i, n))[1])
    w = [hunt(P[k].tail(c + "5") if PH == 2 else P[k - 4].tail(c + "5"), k, n, who, PH == 2, (j % 2)) for j, (k, c) in enumerate(x["sheds"])]; return P, dict(loop=False, travel=np.zeros(n), worms=w, who=who)
def frame_(j):
    name, i, yaw, run_ = j; P, x = ALL[name]; T = x["travel"]; p = P[i]; wide = "worms" in x; sc, at = (2.55, (-2, 40, -62)) if wide else (3.55, (-2, 62, -8)); O = (np.eye(3), np.zeros(3)); spot = x["who"](i) if wide else V(-46, 0, -52) if name not in ("lash", "leap", "stab") else V(-10, 0, 82) if name == "lash" else V(-6, 0, -118); m = [(MAN, {"m": (ry(200 if name != "lash" else 0), spot)})] if name != "walk" else []
    if wide: m += [(WORM.B.quads, w[i]) for w in x["worms"] if w[i] is not None]; at = (-2, 54, -70)
    if name == "leap": at, sc = (-2, 58, -40), 3.0
    if name == "lash": at = (-2, 60, 14)
    if name == "crown" and 63 <= i <= 92: m.append((beams(p), {"b": O}))
    dz = 0 if x["loop"] else -T[i]; off = T[i] + run_; fl = (lambda a, b: G(a, b - off)) if x["loop"] else G; im = Image.fromarray(scene(M.B.quads, shifted(p, dz), yaw, 9 if wide else 6, sc, W, H, at, fl, 2, (58, 42, 44), m, (150, 80) if wide else (90, 50))); ImageDraw.Draw(im).text((16, 12), NAMES.get(name, name), font=F, fill=(236, 214, 170)); return np.asarray(im)
NAMES = dict(idle="idle", walk="walk", rake="rake", reap="reap: there and back", mace="mace", late="late mace: he waits at the top", flail="flail", stab="stab: his own head on a spear", leap="leap: for whoever keeps away", lash="lash: you are behind him", embrace="embrace: you are too close", shed="shed: they are alive", crown="crown", roar="roar", stagger="stagger", pant="out of breath", birth="the change: it comes out", spears="spears: one after the other")
VIEW = dict(idle=(152, 132), walk=(118, 118), lash=(62, 48), embrace=(164, 150), stab=(112, 112), leap=(116, 116), birth=(156, 140), spears=(148, 134), shed=(128, 134), crown=(166, 150), roar=(170, 156), late=(128, 128), pant=(150, 150), reap=(156, 160))
if __name__ == "__main__":
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20); out = sys.argv[1]; PH = int(sys.argv[2]); names = sys.argv[3:] or list(moves_of(PH)); M = King(phase=PH); G = sand_(); MAN = man(); WORM = LE.Leech() if "shed" in names else None; LM = {k: f(WORM) for k, f in LE.LMOVES.items()} if WORM else {}; ALL = {k: moves_of(PH)[k](M) if k != "shed" else shedscene() for k in names}; J = []
    for k in names:
        P, x = ALL[k]; n = len(P); a, b = VIEW.get(k, (145, 138)); reps = 3 if k == "walk" else 1; m = n if k != "idle" else 110; J += [(k, i, a + (b - a) * (i + r * m) / m, r * x.get("stride", 0)) for r in range(reps) for i in np.arange(0, m, 1.5).astype(int)]
    with mp.get_context("fork").Pool(2) as pool:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "20", "-i", "-", "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for im in pool.imap(frame_, J, 6): ff.stdin.write(im.tobytes())
        ff.stdin.close(); ff.wait()
    print(len(J), "pictures")
