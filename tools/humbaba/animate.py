"""The six moves in motion. python3 animate.py 0 1 2 (frames to /tmp/anim), then python3 animate.py join -> pictures/moves.gif"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; FRAMES = Path("/tmp/anim"); FRAMES.mkdir(exist_ok=True)
NAMES = ("A  swipes", "B  lunge", "C  grab and bite", "D  frenzy", "E  skitter back", "F  gore burst"); N = 18
if sys.argv[1] == "join":
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); frames = []
    from PIL import ImageChops
    boxes = []
    for p in FRAMES.glob("*.png"):
        im = Image.open(p).convert("RGB"); boxes.append(ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((0, 0)))).getbbox())
    l, t, r, b = min(x[0] for x in boxes) - 6, min(x[1] for x in boxes) - 6, max(x[2] for x in boxes) + 6, max(x[3] for x in boxes) + 6
    h = round(420 * (b - t) / (r - l)); row = h + 30
    for f in range(N):
        g = Image.new("RGB", (840, 3 * row), (30, 27, 27)); d = ImageDraw.Draw(g)
        for k in range(6):
            x, y = (k % 2) * 420, (k // 2) * row; g.paste(Image.open(FRAMES / f"{k}_{f:02d}.png").convert("RGB").crop((l, t, r, b)).resize((420, h), Image.LANCZOS), (x, y + 30)); d.text((x + 10, y + 3), NAMES[k], font=font, fill=(240, 232, 220))
        frames.append(g.convert("P", palette=Image.ADAPTIVE, colors=128))
    ms = [110] * N; ms[6] = ms[7] = 240; ms[8] = ms[9] = 70; ms[12] = 350
    frames[0].save(HERE / "pictures" / "moves.gif", save_all=True, append_images=frames[1:], duration=ms, loop=0, optimize=True)
    sys.exit()
MV = (HERE / "moves.py").read_text(); exec(compile(MV[:MV.index("MOVES = [")], "moves", "exec"))
exec(MV[MV.index("rng = np.random.default_rng(5)"):MV.index("try: font")])
Z = dict(armR=(0, 0), armL=(0, 0), lean=0, head=0, jaw=0, legs=0, lift=0, fwd=0, man=(-30, 0, 0))
K = lambda **k: {**Z, **k}
def mix(a, b, t):
    t = t * t * (3 - 2 * t); f = lambda x, y: tuple(f(i, j) for i, j in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * t
    return {k: f(a[k], b[k]) for k in a}
def path(keys):
    """keys: (frame, pose)"""
    o = []
    for f in range(N):
        for (f0, a), (f1, b) in zip(keys, keys[1:]):
            if f0 <= f <= f1: o.append(mix(a, b, (f - f0) / max(1, f1 - f0))); break
    return o
def usual(a, b, m0=-30):
    I = K(man=(m0, 0, 0)); a, b = {**a, "man": (m0, 0, 0)}, {**b, "man": b["man"] if b["man"] != Z["man"] else (m0, 0, 0)}
    return path([(0, I), (6, a), (7, a), (9, b), (12, b), (17, I)])
up, down = K(armR=(115, 15), armL=(5, 25), lean=18, jaw=14), K(armR=(5, 25), armL=(115, 15), lean=22, jaw=14, fwd=8)
ANIM = [
    usual(K(armR=(-35, 70), lean=-6, head=6), K(armR=(95, -25), armL=(-20, 25), lean=16, jaw=8, fwd=5)),
    usual(K(lean=30, head=25, legs=-6, armR=(-35, 15), armL=(-35, 15), lift=-4), K(lean=42, head=30, armR=(120, 10), armL=(70, 20), legs=-35, lift=13, fwd=30, jaw=12), -55),
    usual(K(armR=(55, 55), armL=(55, 55), lean=-12, head=10, jaw=26), K(armR=(92, -8), armL=(92, -8), lean=14, head=-14, jaw=20, man=(-19, 22, 35)), -28),
    path([(0, K()), (3, up), (5, down), (7, up), (9, down), (11, up), (13, down), (17, K())]),
    usual(K(lean=18, head=8, armR=(25, 10), armL=(25, 10)), K(lean=34, head=30, armR=(70, 35), armL=(70, 35), legs=18, lift=8, fwd=-24), -28),
    usual(K(lean=38, head=-22, armR=(45, -10), armL=(45, -10), lift=-3), K(lean=-22, head=38, armR=(20, 95), armL=(20, 95), jaw=30, lift=2), -32),
]
def anchors():
    """unseen marks that hold the camera still"""
    m["anchor"] = M("anchor", 2); nothing = Paint(lambda x, y, z: put(ramp(DARK, np.zeros(np.shape(x + y + z))), np.ones(np.shape(x + y + z), bool), NOT), 1)
    for y in (-2, 86):
        for z in (-66, 32): seg("anchor", "dummy", (0, y, z), (0, y + 1, z), 1, 1, nothing)
    return D.items(m["anchor"], {})
AN = anchors()
for k in map(int, sys.argv[1:]):
    for f, p in enumerate(ANIM[k]):
        z, y, tip = p.pop("man"); items_ = pose(**p) + man(z, y, 0, tip) + AN
        if k == 5 and 9 <= f <= 13: items_ += spray()
        sheet([view(items_, 104, 6, 504, 420)], 1, str(FRAMES / f"{k}_{f:02d}.png"))
