"""All moves in one film, a player beside him for size: python3 film.py out.mp4 [move ...]. The look of the crown is drawn as two burning lines; in the game that will be particles"""
import subprocess, multiprocessing as mp
from moves import *
from PIL import Image, ImageDraw, ImageFont
W, H, SC = 640, 640, 4.75
def man():
    B = Body(step=1.0); c = lambda *a: mat(lambda q: shade(hexs(*a), .5 + .3 * q.N[..., 1]), 1, True)
    for x, y0, y1, w, d, m in ((-2, 0, 12, 4, 4, c("20264a", "3c4680")), (2, 0, 12, 4, 4, c("20264a", "3c4680")), (0, 12, 24, 8, 4, c("0c5a5c", "18a0a0")), (-6, 12, 24, 4, 4, c("8a5c44", "c89474")), (6, 12, 24, 4, 4, c("8a5c44", "c89474")), (0, 24, 32, 8, 8, c("8a5c44", "c89474"))): B.loft("m", [V(x, y0, 0), V(x, y1, 0)], [w * 1.414] * 2, m, [d * 1.414] * 2, 4)
    for q in B.quads: q.tex = np.nan_to_num(q.f(), nan=90.)
    return B.quads
def beams(P):
    B = Body(step=1.0); hot = mat(lambda q: shade(hexs("ff6a10", "ffb030", "fff0b0"), .5 + .5 * np.cos(q.th)), 1, True); d = P.R["skull"] @ M.skull.R @ V(0, 0, -1)
    for x, y in ((-3.2, 11.2), (3.2, 11.2)):
        a = P.at("skull", M.skull(x, y, -6.4)); B.loft("b", [a, a + d * min(260, a[1] / max(.05, -d[1]))], [1.1, 2.0], hot, None, 4)
    for q in B.quads: q.tex = q.f()
    return B.quads
def frame_(j):
    name, i, yaw, _ = j; P, x = ALL[name]; T = x["travel"]; p = P[i]; O = (np.eye(3), np.zeros(3)); m = [(MAN, {"m": (ry(200), V(-40, 0, -34))})]
    if name == "crown" and 63 <= i <= 92: m.append((beams(p), {"b": O}))
    dz = 0 if x["loop"] else -T[i]; fl = (lambda a, b: sand(a, b - (T[i] + j[3]))) if x["loop"] else sand; im = Image.fromarray(scene(M.B.quads, shifted(p, dz), yaw, 6, SC, W, H, (-6, 50, -8), fl, 2, (58, 42, 44), m if name != "walk" else ())); d = ImageDraw.Draw(im); d.text((18, 14), NAMES[name], font=F, fill=(236, 214, 170)); return np.asarray(im)
NAMES = dict(idle="idle: only the skull is awake", walk="walk", rake="rake (quick)", mace="mace: he hits you with his face", flail="flail: the spine goes soft", crown="crown: whole for a moment", pant="out of breath: hit him now")
if __name__ == "__main__":
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22); out = sys.argv[1]; names = sys.argv[2:] or list(MOVES); M = King(); MAN = man(); ALL = {k: MOVES[k](M) for k in names}; J = []
    for k in names:
        P, x = ALL[k]; n = len(P); a, b = {"idle": (150, 128), "walk": (118, 118), "flail": (168, 168), "crown": (166, 150), "pant": (152, 152), "mace": (128, 128), "rake": (156, 156)}[k]
        for r in range(3 if k == "walk" else 1): J += [(k, i, a + (b - a) * (i + r * n) / n, r * x.get("stride", 0)) for i in np.arange(0, n, 1.5).astype(int)]
    with mp.get_context("fork").Pool(2) as pool:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "20", "-i", "-", "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for im in pool.imap(frame_, J, 6): ff.stdin.write(im.tobytes())
        ff.stdin.close(); ff.wait()
    print(len(J), "pictures")
