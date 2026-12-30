"""One picture of every piece on bare blocks, so that nobody has to guess what it gives: python3 show.py <out.png>   (needs numpy, pillow, scipy)"""
import sys
from flesh import *
from flesh import skin as flesh_skin
from kit import shot
from PIL import Image, ImageDraw
import live_eye as LE, paws, mouth, trunk
W = 330; BACK = (120, 132, 136); I3 = np.eye(3); BONE_ = hexs("6b5638", "a98d5e", "d8c393", "f0e4c0", "fbf6e4"); HORN_ = hexs("1a120d", "3a2a1e", "6e5238", "a88a60", "dcc79a"); GUM_ = hexs("1c0609", "4a1218", "7e2a30", "b0565a")
def block(R): fur = lambda P, N: pelt(P, N, (0, -.4, 1), ((R, .5 + .3 * (soft(P, 3) - .5), 1),)); m = M("block"); m.bone("body", None, (0, 8, 0), [bar(-6, 6, 0, 14, -8, 8, flesh_skin(fur, 3))]); return m, fur
def close(m, yaw, pitch, at, wide, P={}):
    sc = W / wide; c = rot(pitch, 0, 0) @ rot(0, yaw, 0) @ A(*at); return shot(D.items(m, P), yaw, pitch, sc, W / 2 - c[0] * sc, W / 2 + c[1] * sc, W, W, sky=BACK, soil=BACK)
def eyes():
    for name, R, ir, kw, r in (("round", hexs("20242a", "444c56", "78828c", "b0b8bc"), hexs("2a1408", "6a3a16", "a8662a", "e0a458"), dict(shape="round", out=70), 1.3), ("slit", hexs("1e2a1c", "3c5232", "6a8450", "a2b47a"), hexs("5a1c08", "b8641c", "f0b83c", "fff0a0"), dict(shape="slit", out=74, lid="scales"), 1.7)):
        at = (6.2, 7, -3.5); m, fur = block(R); E = LE.add(m, at, r, ir, fur, par="body", **kw)
        for lab, q in (("wide", dict(pupil=1)), ("needle", dict(pupil=0)), ("looks aside", dict(look=(-25, 0))), ("third lid", dict(veil=1)), ("lids half", dict(lids=.5))): yield f"eye, {name}: {lab}", close(m, 186 - kw["out"], 3, (-at[0] - .8 * r * math.sin(math.radians(kw["out"])), 7, at[2] - .8 * r * math.cos(math.radians(kw["out"]))), 4.1 * r, E.pose({}, **q))
def claws():
    for lab, q in (("claw, knife", dict(L=9, H=3, W=2)), ("claw, two parts", dict(L=14, H=3, W=2, parts=2)), ("claw, hook", dict(L=8, H=3.4, W=2.2, kind="hook"))):
        m = M("claw"); m.bone("body", None, Z, []); q = dict(q); paws.claw(m, "c", "body", (0, 0, 0), q.pop("L"), q.pop("H"), q.pop("W"), HORN_, res=5, tone=(.08, .74), **q); yield lab, close(m, 122, 12, (0, -1.5, -5), 17)
def teeth():
    m = M("fangs"); m.bone("body", None, Z, [bar(-4, 4, 0, 3, -1.6, 4, flesh_skin(lambda P, N: shade(GUM_, .35 + .4 * soft(P, 1.4)), 5))]); D_ = A(0, -1, -.18); D_ = D_ / np.linalg.norm(D_); f = np.stack([A(1., 0, 0), np.cross(-D_, A(1., 0, 0)), -D_], 1)
    for i, (x, L) in enumerate(((-2.8, 5.2), (-.9, 7.4), (1.1, 6.2), (3, 4.2))): mouth.fang(m, f"t{i}", "body", (x, .9, -.4), L, 1.9, 1.7, BONE_, f, seed=i, drop=.22)
    yield "fangs in dark gum", close(m, 150, 4, (0, -2.4, 0), 14)
    m = M("blade"); m.bone("body", None, Z, []); mouth.blade(m, "b", "body", 1, (-7, 7), 3, lambda s: -3.2 + 1.5 * np.sin(np.clip(s, 0, 1) * math.pi) + .6 * np.asarray(s), 0, 2.2, BONE_); yield "cutting tooth, hollow edge", close(m, 270, 4, (0, 0, 0), 17)
def bodies():
    m = M("trunk"); m.bone("body", None, Z, [trunk.core(-3.6, 3.6, 4.6, 12, -13, 13, lambda P, N: shade(HORN_, .3 + 0 * P[..., 0]), 1.5)]); skin_ = lambda P, N: shade(hexs("3a2c24", "6a5240", "9a7c60", "c8aa88"), .3 + .035 * P[..., 1] + .2 * (soft(P, 3) - .5))
    R = [trunk.ring8(z, w, lo, hi, 3, 3.6) for z, w, lo, hi in ((-14, 12, 3, 14), (-3, 14, 2, 16), (8, 13.4, 2.4, 15.4), (14, 11.6, 3.4, 13.8))]; trunk.loft(m, "body", R, trunk.BELT, skin_, 1.6, mid=(0, 9, 0)); trunk.lid(m, "body", R[0], skin_, 1.6, -1); yield "trunk without stairs", close(m, 140, 10, (0, 9, 0), 36)
    n, c = block(hexs("3a2a1e", "6e5238", "a88660", "d8bc90")); s = [bar(-4 - i, 4 + i, 2 + 4 * (2 - i), 6 + 4 * (2 - i), -14, 14, flesh_skin(skin_, 1.6)) for i in range(3)]; k = M("steps"); k.bone("body", None, Z, s); yield "the same as steps", close(k, 140, 10, (0, 7, 0), 36)
if __name__ == "__main__":
    q = [*eyes(), *claws(), *teeth(), *bodies()]; C = 5; H = W + 30; im = Image.new("RGB", (C * W, -(-len(q) // C) * H), (28, 28, 30)); d = ImageDraw.Draw(im)
    for i, (t, p) in enumerate(q): x, y = i % C * W, i // C * H; im.paste(p, (x, y + 30)); d.text((x + 8, y + 8), t, fill=(240, 236, 226))
    im.save(sys.argv[1]); print(len(q), "pictures,", sys.argv[1])
