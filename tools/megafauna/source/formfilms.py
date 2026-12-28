"""Films of the new forms: the long coat swinging like ropes, the giant shaking itself dry, the two other coats of the Thylacoleo.
uv run -q --with pillow --with numpy python formfilms.py [name ...]"""
import sys
from films import *
import forms as FO
def dressed(n, which, coat=0): return FO.form(n, which, coat)[0]
def coat_megatherium():
    n = "megatherium"; m = dressed(n, "borrowed coat"); N = 34; d = pace(n); fr = []
    F_ = [world(n, m, FO.hang(m, step(n, m, i / N), i / N, 9, -5)) for i in range(N)]
    for i in range(N * 2): fr.append(take(shade(0, 2, *SHADE[n]) + F_[i % N], sc=2.75, cx=196, cy=214, hz=70, lawn=meadow(d * i / N, d * 2, seed=4, keep=30)))
    reel(fr, "megatherium_coat", q=50)
def shake_megatherium():
    n = "megatherium"; m = dressed(n, "borrowed coat"); b = base(n); fr = []; T = 72; drop = of(hexs("7fb0d8", "a4cbe8", "d2e8f6"), 0, .99); g = np.random.default_rng(6); wet = g.uniform((-15, 14, -26), (15, 36, 24), (26, 3))
    for i in range(T):
        w = ease(10, 20, i) * (1 - ease(40, 54, i)); s = lambda p: math.sin(2 * math.pi * (i / 7 - p)); after = ease(38, 46, i) * (1 - ease(52, 70, i))
        P = {**b, "body": r(0, 3 * w * s(.1), 6 * w * s(0)), "chest": r(0, 4 * w * s(.06), 5 * w * s(.05)), "neck": r(-4 * w, 6 * w * s(.12), 8 * w * s(.12)), "head": r(-4, 6 * w * s(.2), 14 * w * s(.2)), **{f"tail{j}": r(0, 7 * w * s(.1 + .08 * j)) for j in range(4)}}
        P = legs(m, P, b, .3, 0, 0, seq={k: 0 for k in ("HL", "HR", "FL", "FR")}); P = FO.hang(m, P, i / 7, 3 + 9 * w + 5 * after, 0, 34 * w, 1, 15 * w)
        it = shade(0, 2, 36, 84) + world(n, m, P)
        for j, (x, y, z) in enumerate(wet):
            t0 = 14 + j * .95; u = (i - t0) * .05
            if 0 < u < .8 and i < 52: k = 1 if x > 0 else -1; yy = y + 26 * u - 90 * u * u; it += [(I, A(x + k * 62 * u, yy, z + 10 * u * ((j % 3) - 1)), [cube(0, 0, 1.7, -.8, .8, 1.6, drop)])] if yy > 0 else []
        fr.append(take(it, yaw=146, pitch=8, sc=2.75, cx=190, cy=214, hz=70, lawn=meadow(0, 260, seed=9, n=28, keep=34)))
    reel(fr, "megatherium_shake", q=50)
def coats_thylacoleo():
    n = "thylacoleo"; two = [(dressed(n, "rock painting", 0), 17, -20, 0), (dressed(n, "drop bear", 1), -15, 16, .37)]; N = 26; d = pace(n); fr = []; F_ = []
    for i in range(N):
        it = []
        for m, x, z, ph in two: it += shade(x, z + 2, *SHADE[n]) + world(n, m, step(n, m, i / N + ph), x=x, z=z)
        F_.append(it)
    for i in range(N * 2): fr.append(take(F_[i % N], sc=3.5, cx=200, cy=180, hz=62, pitch=12, lawn=meadow(d * i / N, d * 2, seed=4, keep=34)))
    reel(fr, "thylacoleo_coats", q=50)
ALL = {"megatherium_coat": coat_megatherium, "megatherium_shake": shake_megatherium, "thylacoleo_coats": coats_thylacoleo}
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL: ALL[n]()
