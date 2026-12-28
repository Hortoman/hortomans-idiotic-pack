"""The Whollydooleya with its whole body: a bite, and a brawl that hurts nobody. uv run -q --with pillow --with numpy python wholly_films.py [bite|brawl] [--strip]"""
import sys, tempfile
from films import *
from spike_films import spray
N_ = "whollydooleya"
def feet(m, P, b, seq, ahead=0, u=0): return legs(m, P, b, u, 2 * ahead, 0, seq={k: 0 for k in seq})
def bite():
    m = beast(N_); b = base(N_); T = 72; fr = []; v = lambda **k: {**b, **k}
    load = feet(m, v(body=(r(-5)[0], (0, -4, 5)), neck=r(4), head=r(-6), jaw=r(-6)), b, SEQ); T_ = lambda a: {f"tail{i}": r(a) for i in range(5)}
    leap = {**v(body=(r(9)[0], (0, 7, 0)), neck=r(-6), head=r(14), jaw=r(-52), lipL=r(0, 0, 34), lipR=r(0, 0, -34), FL=r(58), FR=r(58), FL2=r(-20), FR2=r(-20), HL=r(-44), HR=r(-44), HL2=r(18), HR2=r(18)), **T_(-8)}
    def hold(s, pull):      # clamped, the back legs brace, the neck whips and the body answers late
        P = {**v(body=((-4 - 2 * pull, -7 * s, 0), (0, -3, 4 + 5 * pull)), chest=r(-3, 9 * s, 6 * s), neck=r(-2, 13 * s, 8 * s), head=r(-6, 15 * s, 16 * s), jaw=r(-9), lipL=r(0, 0, 26), lipR=r(0, 0, -26)), **{f"tail{i}": r(6, -12 * s) for i in range(5)}}; return feet(m, feet(m, P, b, ("HL", "HR"), -3), b, ("FL", "FR"), 6)
    for i in range(T):
        s = math.sin((i - 24) * 1.35) * min(1, (i - 24) / 3) if i >= 24 else 0; pull = ease(24, 44, i)
        if i <= 22: P = key(i, (4, b), (13, load), (15, load), (19, leap), (22, hold(0, 0)))
        elif i <= 46: P = hold(s, pull)
        else: P = key(i, (46, hold(s, 1)), (50, {**leap, "jaw": r(-20), "body": (r(4)[0], (0, 4, 0))}), (55, load), (66, b))
        z = val(i, (15, 0), (21, -25), (44, -15), (47, -15), (55, 0)); it = shade(0, z + 1, 9, 26) + world(N_, m, P, z=z)
        if i < 21: it += folk(ZOMBIE, shamble(i / 12), 0, -52 + .5 * min(i, 20) * 1, 180)
        elif i < 44: it += folk(HURT if i < 27 or (i // 3) % 3 == 0 else ZOMBIE, {"aL": r(120 + 30 * s, 0, -40), "aR": r(120 - 30 * s, 0, 40), "lL": r(34 + 14 * s, 0, 0), "lR": r(-10), "head": r(16, 20 * s)}, 1.5 * s, -42 + 10 * pull, 180, 1.2 * abs(s), (-6 - 10 * pull, 0, 9 * s))
        else: k = ease(44, 51, i); it += folk(HURT if i < 48 else ZOMBIE, {"aL": r(160, 0, -30), "aR": r(160, 0, 30)}, 0, -32 - 8 * k, 180, -9 * k, (-16 - 74 * k, 0, 0))
        for t in (15, 26, 31, 36, 41): it += spray((0, 1, 6 + z), (i - t) * .05, 8, t, 1, 34, 20, 12, 1.4)
        fr.append(take(it, sc=4.3, cx=250, cy=182, hz=56, lawn=meadow(0, 220, seed=9, n=26, keep=18)))
    return fr, "whollydooleya_bite"
def brawl():
    ms = [beast(N_), beast(N_, ear=("torn", "whole"), blind=False, split=True, scars=True, stump=True)]; b = base(N_); T = 96; fr = []; v = lambda **k: {**b, **k}; o = {"lipL": r(0, 0, 34), "lipR": r(0, 0, -34)}
    for i in range(T):
        it = []; go = ease(5, 13, i) * (1 - ease(74, 90, i)); push = math.sin(i * .42) * ease(14, 20, i) * (1 - ease(40, 45, i)); tip = ease(42, 48, i); roll_ = 720 * ease(44, 66, i); up = ease(8, 14, i) * (1 - ease(42, 48, i)); rolling = 46 <= i <= 65
        for q, (m, sg) in enumerate(zip(ms, (1, -1))):
            jaw = -34 - 16 * math.sin(i * .9 + q * 2) if go > .4 else -2; high = feet(m, {**v(body=r(40 + 5 * push * sg, 0, 7 * push), chest=r(4, 0, -6 * push), neck=r(-12, 8 * sg, 0), head=r(-20, 14 * push, 18 * sg), jaw=r(jaw), FL=r(48 + 14 * push, 0, -8), FR=r(48 - 14 * push, 0, 8), FL2=r(16), FR2=r(16), **{f"tail{j}": r(-16, 10 * push) for j in range(5)}), **o}, b, ("HL", "HR"))
            low = feet(m, {**v(body=(r(-4)[0], (0, -3, 0)), neck=r(6), head=r(10), jaw=r(jaw)), **o}, b, SEQ); ball_ = {**v(body=r(0), chest=r(-14, 0, 0), neck=r(-20), head=r(-12, 0, 20 * math.sin(i * .8 + q)), jaw=r(jaw), FL=r(50 + 20 * math.sin(i + q)), FR=r(50 - 20 * math.sin(i + q)), HL=r(-40 + 24 * math.sin(i * 1.1)), HR=r(-40 - 24 * math.sin(i * 1.1)), **{f"tail{j}": r(-14) for j in range(5)}), **o}
            P = key(i, (4, b), (9, low), (14, high)) if i < 14 else high if i < 42 else key(i, (42, high), (47, ball_)) if i < 47 else ball_ if i < 64 else key(i, (64, ball_), (69, low), (76, low), (88, b))
            gap = val(i, (4, 26), (13, 12.6), (42, 12.6), (47, 5), (64, 5), (70, 20), (76, 20), (90, 26)); drift = 3 * push; items = world(N_, m, P)
            if rolling or 0 < tip < 1 or 64 < i < 69:
                a = roll_ + 180 * q * ease(44, 48, i) * (1 - ease(62, 67, i)); S_ = rot(0, 0, a); c = A(0, 5, 0); items = [(S_ @ R, S_ @ (t - c) + c + A(0, 2.6 * math.sin(math.pi * min(1, max(0, (i - 44) / 22))) * (1 if (a % 360) < 180 else -.3) + 1.5, 0), cs) for R, t, cs in items]
            it += at(items, 0, 0, 0 if sg > 0 else 180, 0); R_ = rot(0, 90 if rolling else 0, 0); it[-len(items):] = [(R, t + A(0, 0, gap * sg + drift), cs) for R, t, cs in it[-len(items):]]; it += shade(0, gap * sg + drift, 9, 24)
        for t in range(46, 66, 3): it += burst((6 * math.sin(t), 2, 8 * math.cos(t)), (i - t) * .05, 7, t, dirt, 1.7, 26, 26)
        fr.append(take(it, yaw=112, sc=4.6, cx=200, cy=176, hz=50, lawn=meadow(0, 220, seed=5, n=26, keep=24)))
    return fr, "whollydooleya_brawl"
if __name__ == "__main__":
    for f in [g for g in (bite, brawl) if g.__name__ in sys.argv] or (bite, brawl):
        fr, name = f()
        if "--strip" in sys.argv:
            c = Image.new("RGB", (W * 5, H * 3)); [c.paste(fr[int(j * len(fr) / 15)].convert("RGB"), (W * (j % 5), H * (j // 5))) for j in range(15)]; c.resize((1600, 576), Image.LANCZOS).save(f"{tempfile.gettempdir()}/strip_{f.__name__}.png")
        reel(fr, name)
