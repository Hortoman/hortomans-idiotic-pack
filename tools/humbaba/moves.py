"""Phase 1/2 attacks, drawn for him to pick from: each a wind-up and a strike. python3 moves.py -> pictures/moves.png"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
src = (HERE / "humbaba.py").read_text(); exec(compile(src[:src.index('P = HERE / "pictures"')], "humbaba", "exec"))
HIPS, NECK = wrong((0, 27, 4)), np.array((0, 43.0, -9))
def turn(Q, piv): piv = np.array(piv, float); return Q, piv - Q @ piv
def then(a, R, t): Q, u = a; return Q @ R, Q @ t + u
BY_PART = [(part, item) for part in sorted({n.split(".")[0] for n in m["skin"].b}) for item in D.items(m["skin"], {}, only=lambda n, part=part: n.split(".")[0] == part)]
def pose(armR=(0, 0), armL=(0, 0), lean=0, head=0, jaw=0, legs=0, lift=0, fwd=0):
    """arm: (raise forward, spread out) in degrees; lean: trunk tips forward; lift/fwd move the whole beast"""
    out = []
    for part, (R, t, c) in BY_PART:
        feet = part[:3] in ("leg", "cla")
        side = -1 if part in ("armR", "handR", "fingerR", "thumbR") else 1 if part in ("armL", "handL", "fingerL", "thumbL") else 0
        if side:
            rx, spread = armR if side < 0 else armL
            R, t = then(turn(rot(rx, 0, -side * spread), wrong((side * 7.8, 44, 0))), R, t)
        if part in ("jaw",) or (part in ("gum", "tooth") and (R @ (0, 0, 0) + t)[1] < H[1] - 6): R, t = then(turn(rot(-jaw, 0, 0), H + (0, -1.4, -.6)), R, t)
        if part in HEAD or part == "throatcord": R, t = then(turn(rot(head, 0, 0), NECK), R, t)
        if feet: R, t = then(turn(rot(legs, 0, 0), (0, 25, 4)), R, t)
        else: R, t = then(turn(rot(-lean, 0, 0), HIPS), R, t)
        out.append((R, t + np.array((0, lift, -fwd)), c))
    return out
m["man"] = M("man", 2)
def man(z, y=0, x=0, tip=0):
    """a player, two blocks to his six"""
    m["man"] = M("man", 2)
    skin_ = mottled(hexs("7d8a99", "99a7b6", "b6c4d2"), .6, .2); v = np.array((0, math.cos(math.radians(tip)), math.sin(math.radians(tip))))
    at = lambda h, dx=0: np.array((x + dx, y, z)) + v * h
    for dx in (-1.3, 1.3): seg("man", "dummy", at(0, dx), at(8, dx), 2.4, 2.4, skin_)
    seg("man", "dummy", at(8), at(16), 5.2, 2.8, skin_); seg("man", "dummy", at(16), at(20.5), 4.6, 4.6, skin_)
    return D.items(m["man"], {})
MOVES = [
    ("A  Rending swipes (2 to 3 in a row)", (pose(armR=(-35, 70), lean=-6, head=6), man(-30)), (pose(armR=(95, -25), armL=(-20, 25), lean=16, jaw=8, fwd=5), man(-30))),
    ("B  Long lunge: he coils, then flies at you", (pose(lean=30, head=25, legs=-6, armR=(-35, 15), armL=(-35, 15), lift=-4), man(-55)), (pose(lean=42, head=30, armR=(120, 10), armL=(70, 20), legs=-35, lift=13, fwd=30, jaw=12), man(-55))),
    ("C  Grab and bite: a pause, then you are lifted", (pose(armR=(55, 55), armL=(55, 55), lean=-12, head=10, jaw=26), man(-28)), (pose(armR=(92, -8), armL=(92, -8), lean=14, head=-14, jaw=20), man(-19, 22, 0, 35))),
    ("D  Frenzy: five fast alternating claws", (pose(armR=(115, 15), armL=(5, 25), lean=18, jaw=14), man(-30)), (pose(armR=(5, 25), armL=(115, 15), lean=22, jaw=14, fwd=8), man(-30))),
    ("E  Skitter back: hops away, low", (pose(lean=18, head=8, armR=(25, 10), armL=(25, 10)), man(-28)), (pose(lean=34, head=30, armR=(70, 35), armL=(70, 35), legs=18, lift=8, fwd=-24), man(-28))),
    ("F  Gore burst: rears up, sprays all round", (pose(lean=38, head=-22, armR=(45, -10), armL=(45, -10), lift=-3), man(-32)), (pose(lean=-22, head=38, armR=(20, 95), armL=(20, 95), jaw=30, lift=2), man(-32))),
]
rng = np.random.default_rng(5)
def spray():
    m["spray"] = M("spray", 2); c = np.array((0, 40, 0.0)); red = mottled(FLESH, .65, .6, 1)
    for i in range(70):
        d = rng.normal(size=3); d[1] = abs(d[1]) * .5; d /= np.linalg.norm(d); r = rng.uniform(16, 34); seg("spray", "dummy", c + d * r, c + d * (r + rng.uniform(1.5, 4)), .9, .9, red)
    return D.items(m["spray"], {})
try: font = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
except OSError: font = ImageFont.load_default()
rows = []
for k, (title, (a, am), (b, bm)) in enumerate(MOVES):
    extra = spray() if k == 5 else []
    sheet([view(a + am, 104, 6, 620, 520), view(b + bm + extra, 104, 6, 620, 520)], 2, "/tmp/row.png")
    im = Image.open("/tmp/row.png").convert("RGB"); row = Image.new("RGB", (im.width, im.height + 46), (30, 27, 27)); row.paste(im, (0, 46))
    ImageDraw.Draw(row).text((16, 8), title, font=font, fill=(240, 232, 220)); rows.append(row)
W = max(r.width for r in rows)
for name, part in (("moves_1.png", rows[:3]), ("moves_2.png", rows[3:])):
    out = Image.new("RGB", (W, sum(r.height for r in part)), (30, 27, 27)); y = 0
    for r in part: out.paste(r, (0, y)); y += r.height
    out.save(HERE / "pictures" / name)
