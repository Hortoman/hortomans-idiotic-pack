"""The four phases side by side, all from flesh.build(phase=...). python3 phases.py -> pictures/phases.png, faces.png, phases.mp4
Phase 2 walks with the walk of phase 1: same skeleton. Phase 3 hangs from the shadow on the ground, which pulls him about; phase 4 breathes and roars. Previews: no game files of 2 to 4 yet"""
from moves import *
class Shade:
    """the round shadow and its stilts. A stilt is one bone that turns and stretches: from a fixed place in the pool to the joint it holds"""
    L0 = 30.0
    def __init__(s, M):
        s.B = B = Body(); s.ties = M.B.ties; P = M.body(); s.feet = [V(p[0] * .8, 0, p[2] * .8) for p in (V(-17, 0, -12), V(-24, 0, 8), V(-3, 0, -14), V(2, 0, 9), V(8, 0, -2), V(9, 0, -13))]; K = 30; up = V(0, 1, 0)
        edge = [23 + 2.6 * math.sin(i * 2.1) + 1.8 * math.sin(i * 5.3 + 1) for i in range(K)]; ring = lambda k: [V(math.sin(i / K * 2 * math.pi) * edge[i] * k, .25 + .35 * (1 - k), math.cos(i / K * 2 * math.pi) * edge[i] * k) for i in range(K)]; d = dark()
        for a, b in ((1.0, .66), (.66, .33), (.33, .02)):
            A, C = ring(a), ring(b)
            for i in range(K): j = (i + 1) % K; Q = (A[i], A[j], C[j], C[i]); m = sum(Q) / 4; B.face("pool", Q, m - up * 3, d, lambda u, v: NS(N=np.broadcast_to(up, u.shape + (3,)).copy(), s=v * 7, v=v, L=7.0, th=u, W=3.0, l=np.stack((u, v, u), -1), seed=0, end=False, u=v), 2)
        for k in range(len(s.ties)): r = lambda v, th: 1 + .14 * math.sin(v * 31 + k) + .10 * math.sin(2 * th + v * 13); B.loft(f"stilt{k}", [(0, y, 0) for y in (-.5, 1.2, 4, 10, 17, 24, 30)], [5.2, 3.2, 2.2, 1.8, 1.6, 1.4, 1.5], d, None, 6, (0, 0, -1), solid=False, form=r)
        for k in range(9): a = k * 2.4 + .5; r = 9 + (k * 7) % 12; p = V(math.sin(a) * r, 0, math.cos(a) * r); L = 3 + (k * 5) % 6; B.loft(f"wisp{k}", [(0, 0, 0), (.4, L * .4, .3), (-.3, L * .8, -.2), (.7, L, .4)], [1.8, 1.0, .6, .1], d, None, 5, (0, 0, -1), solid=False); s.feet.append(p)
        B.paint()
    def at(s, P, t):
        T = {"pool": (np.diag((1 + .02 * math.sin(4 * t), 1.0, 1 + .02 * math.sin(4 * t + 1))), np.zeros(3))}
        for k, (b, c, _, _) in enumerate(s.ties): J = P.at(b, c); f = s.feet[k]; d = J - f; L = np.linalg.norm(d); T[f"stilt{k}"] = (frame(d, V(0, 0, -1)) @ np.diag((1, -L / s.L0, 1)) if False else np.stack((unit(np.cross(unit(d), V(0, 0, 1))), d / s.L0, unit(np.cross(unit(np.cross(unit(d), V(0, 0, 1))), unit(d)))), 1), f)
        for k in range(9): a = .22 * math.sin(3 * t + k * 1.7); T[f"wisp{k}"] = (rx(math.degrees(a)) @ rz(math.degrees(a) * 1.3) @ np.diag((1, .75 + .35 * math.sin(2.1 * t + k), 1)), s.feet[len(s.ties) + k])
        return T
def sword(M, P, wrist, sd, along, bow):
    """the hilt in the right hand: sd is where the blade points; the fingers close until they touch it"""
    sd = unit(V(*sd)); al = unit(V(*along) - sd * (sd @ V(*along))); M.arm(P, "R", wrist, (al, np.cross(sd, al)), "fist", bow); Hd = M.B.hands["R"]; wr = M.S["handR"]["head"]; x = unit(np.cross(Hd.back, Hd.along)); x = x * (1 if x[0] > 0 else -1); m = wr + Hd.along * 5.6 * HS - Hd.back * 1.7 * HS; a, th = grip(P, Hd, [(P.at("handR", m - x * 5), P.at("handR", m + x * 5), .95)], (-3, -1, 1, 3)); curl(P, Hd, a, (-3, -1, 1, 3), th)
def puppet(M, fps=20, secs=4.0):
    """held, not standing: the stilts pull one after the other, never together, and what is loose follows late"""
    n = round(fps * secs); T = np.arange(n) / fps; tug = lambda c, w=.16: np.array([math.exp(-max(0, ((t - c) % secs)) * 3.2) * (1 - math.exp(-((t - c) % secs) / w * 2)) for t in T]); a, b, c, d = tug(.3), tug(1.35), tug(2.1), tug(3.05); poses = []
    for i, t in enumerate(T):
        w = 2 * math.pi * t / secs; sw = math.sin(w); P = M.body((1.2 * sw + 2 * d[i], 6 + .8 * math.sin(2 * w) + 3.4 * a[i] - 2.0 * c[i], 1.5 * math.cos(w)), (-10 + 9 * a[i] - 5 * c[i], 6 * sw - 12 * d[i], -5 + 7 * c[i]), (-9 - 5 * c[i], 4 * sw, 5), (-10 + 13 * b[i], -8 * sw, 6 - 8 * b[i]), (-14 + 5 * sw - 12 * c[i] + 24 * b[i], 9 * sw + 22 * d[i] - 8, -16 - 12 * a[i] + 9 * d[i]), 16 + 14 * b[i] + 3 * sw)
        P.limb(("thighL", "shinL"), P.at("hips", M.S["thighL"]["head"]) + (2.5 + 1.5 * sw, -15 + 3.0 * d[i], -1 + 2.5 * math.sin(w - 1)), (.2, .1, -1)); P.aim("metaL", V(.05, -1, -.35 + .2 * math.sin(w - 1.6)), V(0, 0, -1)); P.world("footL", rx(-52 + 10 * math.sin(w - 2)))
        lift = b[i] + .5 * d[i]; sword(M, P, V(-23, 30 + 10 * lift + 1.2 * math.sin(2 * w), -15 - 5 * lift), (.12 + .3 * d[i], .62 + .5 * lift, -.70 + .5 * lift), (-.1, -.5 + .3 * lift, -.9), (-.8, .6, .7)); poses.append(P)
    return M.finish(poses, True)
def lord(M, fps=20, secs=4.0):
    """he breathes; then both halves of the jaw open as they were made to"""
    n = round(fps * secs); poses = []
    for i in range(n):
        t = i / fps; w = 2 * math.pi * t / 2; br = math.sin(w); r = ease(t, 1.5, 1.95) * (1 - ease(t, 2.9, 3.6)); tr = r * .6 * math.sin(t * 47)
        P = M.body((0, -2.6 + .5 * br - 2.2 * r, 0), (-5 + 1.2 * br - 6 * r, 0, 0), (-3 + br, 0, 0), (-3 - 1.5 * br + 9 * r, 0, 0), (-2 + br + 10 * r + tr, tr, 0), 2 + 1.5 * br + 36 * r, ((0, 0, 1.5 * br + 5 * r), (0, 0, -1.5 * br - 5 * r))); [M.leg(P, k, M.S["foot" + k]["head"] + (e * 2.5, 0, -2 if e < 0 else 3), 0, -e * 12, 4) for k, e in (("R", -1), ("L", 1))]
        M.arm(P, "L", V(24 + 5 * r, 21 + .6 * br + 7 * r, -13 - 3 * r), (V(-.10, -.75 + .45 * r, -.6), V(.25, .45, -.8)), mixh(ripple("claw", t / 2, 9), "splay", .7 * r), (.8, .3, .7)); sword(M, P, V(-24 - 5 * r, 24 + .6 * br + 9 * r, -13), (.22 - .5 * r, .55 + .5 * r, -.75 + .5 * r), (-.15, -.75, -.6), (-.8, .3, .7)); M.eyes(P, (0, 22, -90)); poses.append(P)
    return M.finish(poses, True)
def stand(M, jaw=3):
    P = M.body(jaw=jaw); M.eyes(P, (0, 26, -90)); [M.leg(P, n, M.S["foot" + n]["head"]) for n in "RL"]; [curl(P, M.B.hands[n], *FINGERS["rest"]) for n in "RL"]; return M.finish([P], False)
def main(only=None):
    import subprocess, multiprocessing as mp; from PIL import Image, ImageDraw, ImageFont
    T = Path("/tmp/phases"); T.mkdir(exist_ok=True); [f.unlink() for f in T.glob("*")]; f_ = lambda k: ImageFont.truetype("DejaVuSans-Bold.ttf", k); ink = (30, 27, 27); names = ("1  Starved", "2  Flayed", "3  Held up by the shadow", "4  Whole"); add = lambda n, **k: JOBS.append((k, T / n)); G = tiles(0); clips = []; at = (0, 32, -3)
    for ph in (1, 2, 3, 4):
        M = Humbaba(phase=ph); print("phase", ph, "faces", len(M.B.quads), "bones", len(M.S.b), flush=True); Sh = Shade(M) if ph == 3 else None; P = {1: stand, 2: stand, 3: puppet, 4: lord}[ph](M); w = walk(M)[0][:74] if ph == 2 else P if ph > 2 else []; still, hd = (P[0], P[0]) if ph < 3 else (P[12], P[30]) if ph == 3 else (P[4], P[48]); ex = lambda p, t: dict(more=[(Sh.B.quads, Sh.at(p, t))]) if Sh else {}
        for k, y in enumerate((150, 205)): add(f"p{ph}{k}.png", quads=M.B.quads, bones=still.bones(), yaw=y, pitch=7, sc=10.6, W=900, H=960, at=(0, 35, -4), **ex(still, .6))
        for k, y in enumerate((165, 200)): add(f"f{ph}{k}.png", quads=M.B.quads, bones=hd.bones(), yaw=y, pitch=2, sc=21, W=900, H=700, at=hd.at("head", h(0, -2.5, -5)), **ex(hd, 1.5))
        for i, p in enumerate(w if not only else []): add(f"c{ph}_{i:03d}.png", quads=M.B.quads, bones=p.bones(), yaw={2: 140, 3: 150 + 25 * math.sin(2 * math.pi * i / len(w)), 4: 168}[ph], pitch=8, sc=11.2, W=1080, H=920, at=(0, 33, -5), floor=tiles(SPEED * i / 20 if ph == 2 else 0), **ex(p, i / 20))
        clips += [(ph, i) for i in range(len(w))] * (1 if ph == 2 else 2)
        print("   worst target missed by", round(max([max(p.miss.values(), default=0) for p in P + w]), 2), flush=True)
    with mp.get_context("fork").Pool(2) as pool: pool.map(_shot_, range(len(JOBS)), 6)
    O = HERE / "pictures"; g = Image.new("RGB", (1800, 4 * 1010), ink); d = ImageDraw.Draw(g)
    for ph in range(1, 5): d.text((18, (ph - 1) * 1010 + 9), names[ph - 1], font=f_(28), fill=(240, 232, 220)); [g.paste(Image.open(T / f"p{ph}{k}.png"), (900 * k, (ph - 1) * 1010 + 50)) for k in (0, 1)]
    g.save(O / "phases.png"); g = Image.new("RGB", (1800, 4 * 700), ink); [g.paste(Image.open(T / f"f{ph}{k}.png"), (900 * k, 700 * (ph - 1))) for ph in range(1, 5) for k in (0, 1)]; g.save(O / "faces.png")
    if only: return
    for j, (ph, i) in enumerate(clips): g = Image.new("RGB", (1080, 966), ink); ImageDraw.Draw(g).text((16, 9), names[ph - 1], font=f_(24), fill=(240, 232, 220)); g.paste(Image.open(T / f"c{ph}_{i:03d}.png"), (0, 46)); g.save(T / f"out_{j:03d}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", str(T / "out_%03d.png"), "-c:v", "libx264", "-crf", "25", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(O / "phases.mp4")], check=True)
def _shot_(i):
    from PIL import Image
    k, out = JOBS[i]; Image.fromarray(scene(**k)).save(out)
if __name__ == "__main__": main(sys.argv[1:])
