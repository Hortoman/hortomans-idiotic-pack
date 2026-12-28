"""A walk of its own for each of the seven, from the Walk section of each model sheet (pack-notes/science/*-model.md). gait.py gave all of them the same one.
uv run -q --with pillow --with numpy python gaits2.py frames <animal> ... then `film`: films/walks_two.webp, before above, after below"""
import sys
import gait as G
from gait import *
# feet: when each one lands, in turns of the cycle
FOUR = {"HL": 0, "FL": .25, "HR": .5, "FR": .75}; DIAG = {"HL": 0, "FR": .25, "HR": .5, "FL": .75}; SIDE = {"HL": 0, "FL": .1, "HR": .5, "FR": .6}; LOPE = {"HL": 0, "HR": .06, "FL": .42, "FR": .56}
# blocks a cycle, seconds a cycle: the "own pace" row of each sheet; duty: share of the cycle a foot stays down
OWN = dict(diprotodon=(1.9, 1.2, .61, FOUR, 4.5), megatherium=(2.1, 1.2, .62, FOUR, 8), thylacoleo=(.9, .75, .66, DIAG, 5), whollydooleya=(1.1, .6, .46, LOPE, 6), palorchestes=(1.1, 1.2, .7, FOUR, 6), pangolin=(1., 1., .62, FOUR, 4), echidna=(.5, .6, .62, SIDE, 3))
STANCE = dict(diprotodon={}, megatherium={"body": r(3), "neck": r(-1), "head": r(-6)}, thylacoleo={"body": r(-3), "neck": r(1), "head": r(-1)}, whollydooleya={}, palorchestes={"neck": r(-9), "head": r(-7)}, pangolin={}, echidna={})
def add(P, n, a=(0, 0, 0), t=(0, 0, 0)): a = (*a, 0, 0)[:3]; b = P.get(n, (Z, Z)); P[n] = (tuple(b[0][i] + a[i] for i in range(3)), tuple(b[1][i] + t[i] for i in range(3)))
def step2(n, m, u):
    blocks, sec, duty, seq, up = OWN[n]; stride = blocks * 16 * duty / SCALE[n]; b = {**base(n), **{k: v for k, v in STANCE[n].items() if k in m.b}}; P = dict(b); root = next(iter(m.b)); s = sin; two = lambda ph=0: sin(2 * u + ph)
    if n == "diprotodon":      # heavy: rolls slowly, the belly half a beat late, the head nods with each front foot
        P = {**DI.sway(dict(P), u % 1, 1.5)}; add(P, root, (0, 1.5 * s(u + .2), 3 * s(u + .42)), (0, 1.1 * two(.1) - 3.4, 0)); add(P, "neck", (3.2 * two(.05), 0, -1.5 * s(u + .42))); add(P, "head", (2.4 * two(.55), 0, 0))
    if n == "megatherium":     # weight behind, hands touch lightly, hips roll, tail half a beat late
        add(P, root, (1.2 * two(), 3.5 * s(u + .2), 4.5 * s(u + .42)), (0, 1.4 * two(.1) - 4.4, 0)); add(P, "chest", (0, -6 * s(u + .2), -5 * s(u + .42))); add(P, "neck", (2 * two(.1), 5 * s(u + .3), 0)); add(P, "head", (0, 3 * s(u + .4), 0)); tail(P, u + .35, 4, 6, b)
    if n == "thylacoleo":      # stalks: low, heavy on the hands, shoulders up and down in turn, the head does not move
        add(P, root, (0, 0, 1.5 * s(u + .42)), (0, -2.4 + .5 * two(.1), 0)); add(P, "chest", (0, 4 * s(u), 6 * s(u + .67))); add(P, "loins", (0, -5 * s(u), -2 * s(u + .4))); add(P, "neck", (0, -3 * s(u), -5 * s(u + .67))); add(P, "head", (0, -1 * s(u), -2 * s(u + .67))); tail(P, u, 5, 5, TH.STAND)
    if n == "whollydooleya":   # the lope of a devil: hind feet together, hands one after the other
        w = s(u + .1); add(P, root, (6.5 * w, 0, 0), (0, 1.6 + 2.6 * s(u + .55), 0)); add(P, "chest", (-5 * s(u + .22), 0, 0)); add(P, "neck", (-3 * w, 0, 0)); add(P, "head", (-3 * s(u + .16), 0, 0)); [P.__setitem__(f"tail{i}", r(6 * s(u - .1 - .07 * i), 0, 0)) for i in range(5)]
    if n == "palorchestes":    # chest dips over the planted hand, hips level, nose sweeping the ground
        add(P, root, (.8 * two(.2), 2.5 * s(u + .1), 3.2 * s(u + .67)), (0, .9 * two(.3) - 1.2, 0)); add(P, "neck", (2 * two(), 8 * s(u + .5), 0)); add(P, "head", (0, 7 * s(u + .4), 0)); tail(P, u, 5, 5); P["earL"], P["earR"] = r(8 * s(u)), r(8 * s(u + .4))
    if n == "pangolin":        # nose left and right just over the ground, the back snakes, the tail does not drag
        add(P, root, (0, 0, 2 * s(u + .42)), (0, .7 * two(.1) - 1.2, 0)); add(P, "mid", (0, 6 * s(u))); add(P, "chest", (0, 6 * s(u + .15))); add(P, "neck", (2 * two(), 7 * s(u + .35))); add(P, "head", (2, 8 * s(u + .45), 0)); tail(P, u + .5, 5, 9)
    if n == "echidna":         # a clockwork toy: both legs of one side, the body tips 6 and swings 5
        add(P, root, (0, 5 * s(u + .22), 6 * s(u + .47)), (0, .9 * abs(s(u + .47)), 0)); add(P, "chest", (0, 4 * s(u + .3), 0)); add(P, "head", (1.5 * two(), 7 * s(u + .5), -4 * s(u + .47)))
    for q in ("neck", "head", "chest", "loins", "mid"):
        if q not in m.b: P.pop(q, None)
    P = legs(m, P, b, u, stride, up, duty, seq)
    if n == "palorchestes":    # each arm goes out and round, not forward like a pendulum
        for L, k in (("FL", 1), ("FR", -1)):
            p = (u + seq[L]) % 1; w = math.sin(math.pi * (p - duty) / (1 - duty)) if p > duty else 0; P[L] = ((P[L][0][0], P[L][0][1] - 10 * k * w, P[L][0][2] + 12 * k * w), P[L][1])
    return P
def pace2(n): return OWN[n][0] * 16
BEATS = dict(diprotodon=24, megatherium=24, thylacoleo=15, whollydooleya=12, palorchestes=24, pangolin=20, echidna=12); LEN = 120; CW, CH = 268, 176
VIEW = dict(diprotodon=(2.7, 134), megatherium=(1.95, 138), thylacoleo=(3.4, 128), whollydooleya=(5.4, 126), palorchestes=(2.8, 132), pangolin=(3.0, 122), echidna=(4.8, 124))
def frames(n):
    import films as F; m = beast(n); sc, cy = VIEW[n]; os.makedirs(f"{OUT}/films/walks", exist_ok=True)
    for tag, N, d, f in (("old", F.BEAT[n], pace(n), lambda i: step(n, m, i / F.BEAT[n])), ("new", BEATS[n], pace2(n), lambda i: step2(n, m, i / BEATS[n]))):
        N = next(k for k in (12, 15, 20, 24, 30, 40) if k >= N) if tag == "old" else N; it = [world(n, m, step(n, m, i / N) if tag == "old" else step2(n, m, i / N)) for i in range(N)]; rows = []
        for i in range(LEN):
            G.W, G.H = CW, CH; rows.append(take(shade(0, 2, *F.SHADE[n]) + it[i % N], sc=sc, cx=134, cy=cy, hz=46, lawn=meadow(d * i / N, d * LEN / N, seed=4, keep=F.SHADE[n][0] * .8, big=min(1, 4 / sc))).convert("RGB"))
        rows[0].save(f"{OUT}/films/walks/{n}_{tag}.webp", save_all=True, append_images=rows[1:], duration=50, loop=0, quality=85, method=2)
    print(n)
NAMES = dict(diprotodon="Diprotodon", megatherium="Megatherium", thylacoleo="Thylacoleo", whollydooleya="Whollydooleya", palorchestes="Palorchestes", pangolin="Pangolín gigante", echidna="Equidna gigante")
def film():
    from PIL import ImageDraw, ImageFont; f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 14); o = []; ims = {(n, t): [] for n in NAMES for t in ("old", "new")}
    for (n, t), L in ims.items():
        im = Image.open(f"{OUT}/films/walks/{n}_{t}.webp")
        for i in range(LEN): im.seek(i); L.append(im.convert("RGB"))
    for i in range(LEN):
        c = Image.new("RGB", (CW * 4 + 12, (CH * 2 + 26) * 2), (24, 24, 26)); d = ImageDraw.Draw(c)
        for j, n in enumerate(NAMES):
            x, y = (CW + 4) * (j % 4), (CH * 2 + 26) * (j // 4); d.text((x + 6, y + 5), NAMES[n], font=f, fill=(240, 236, 226)); c.paste(ims[n, "old"][i], (x, y + 24)); c.paste(ims[n, "new"][i], (x, y + 25 + CH)); d.text((x + 6, y + 28), "Antes", font=f, fill=(40, 44, 48)); d.text((x + 6, y + 29 + CH), "Ahora", font=f, fill=(150, 60, 20))
        o.append(c)
    reel(o, "walks_two", q=55)
if __name__ == "__main__": film() if sys.argv[1] == "film" else [frames(a) for a in sys.argv[2:]]
