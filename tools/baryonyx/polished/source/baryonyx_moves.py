"""The whole animal in motion: it walks with one eye on you, strikes with all its body, and when its young are touched it loses control and runs on all fours.
uv run --with pillow --with numpy --with scipy python baryonyx_moves.py <out.mp4> [frames to test...]"""
import os, sys, math, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import baryonyx as b, cadence as cd, legs
C, V3, unit, rot, sin, cos, pi = b.C, b.V3, b.unit, b.rot, math.sin, math.cos, math.pi
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
NECK = {k: v[0] for k, v in b.NECKS.items()}; HEAD = {k: v[1] for k, v in b.NECKS.items()}; AIM = {k: v[2] for k, v in b.NECKS.items()}
OUT = 7.0                                          # waiting takes the head back: in the walk the whole beat is played this much further out, clear of the neck
LOOK = -8                                          # the turn of the head that shows its side, and so the eye, to this camera
NECK["watch"] = [(0, 37, -14), (0, 37.4, -21.2), (0, 44, -21), (.4, 50.8, -16), (.9, 57.6, -19), (1.2, 60.4, -25.9)]; HEAD["watch"] = (1.3, 60.2, -29.5); AIM["watch"] = (-62, LOOK, 3)
NECK["swim"] = [(0, 37, -14), (0, 40, -22), (0, 45, -29), (0, 49, -36.5), (0, 51, -43.5), (0, 50.5, -49.5)]; HEAD["swim"] = (0, 50.2, -51.7); AIM["swim"] = (-8, 0, 0)
NECK["run"] = [(0, 37, -14), (0, 41, -21.5), (0, 47.8, -26.5), (0, 53.4, -32.6), (0, 55, -39.4), (0, 53, -45)]; HEAD["run"] = (0, 52.5, -47.2); AIM["run"] = (-10, 0, 0)          # a bow held back: there is neck left to throw
LEN = np.mean([np.linalg.norm(np.diff(np.array(p, float), axis=0), axis=1) for p in NECK.values()], 0)      # bones do not grow
dirs = lambda k: [unit(q) for q in np.diff(np.array(NECK[k], float), axis=0)]
def turn(p, q, t): w = math.acos(float(np.clip(p @ q, -1, 1))); return p if w < 1e-4 else (sin((1 - t) * w) * p + sin(t * w) * q) / sin(w)
def mix(a, c, t, lag=0.0, wave=None):
    """neck and head between two poses; with lag the base goes first and the head arrives last, as a whip. wave(i) bends each stretch: (pitch, yaw) in degrees"""
    T = [min(1, max(0, t * (1 + lag) - lag * i / 5)) for i in range(6)]; P = [(1 - T[0]) * V3(*NECK[a][0]) + T[0] * V3(*NECK[c][0])]
    for i, (p, q) in enumerate(zip(dirs(a), dirs(c))): d = turn(p, q, T[i]); d = rot(*wave(i), 0) @ d if wave else d; P.append(P[-1] + d * LEN[i])
    h = T[5]; off = (1 - h) * (V3(*HEAD[a]) - V3(*NECK[a][-1])) + h * (V3(*HEAD[c]) - V3(*NECK[c][-1])); return P, P[-1] + off, (1 - h) * V3(*AIM[a]) + h * V3(*AIM[c])
PIVOT = V3(0, 31, 8); BEND = None
class Body:
    """where the trunk is: pitch (nose up), turn, roll, and a shift. `into` brings a point of the ground to the axes of the trunk"""
    def __init__(s, pitch=0, yaw=0, roll=0, up=0, on=0): s.R, s.T, s.pitch = rot(pitch, yaw, roll), V3(0, up, -on), pitch
    def into(s, p): return (V3(*p) - PIVOT - s.T) @ s.R + PIVOT
    def put(s, items): return [(s.R @ R, s.R @ (t - PIVOT) + PIVOT + s.T, cs) for R, t, cs in items]
def angles(R): return np.degrees([math.atan2(R[2, 1], R[2, 2]), math.asin(float(np.clip(-R[2, 0], -1, 1))), math.atan2(R[1, 0], R[0, 0])])
def carry(n, B_, S_, still, look, along=0.0, out=0.0, lift=0.0, side=0.0, q=1.0):
    """puts the head where it wants to be in the world, and lets the neck find its way there. S_: the trunk without its bounce. look: (pitch, turn, lean) in the world. along: the cadence; out, lift, side: the gesture, along the head's own line"""
    P, H_, a = n; w = lambda B, p: B.R @ (p - PIVOT) + PIVOT + B.T; p = (1 - still) * w(B_, P[-1]) + still * w(S_, P[-1]); r_ = w(B_, P[0]); p = r_ + rot(0, side, 0) @ (p - r_); d = rot(0, look[1], 0) @ V3(0, 0, -1); p = p + d * out + V3(0, lift, -along); K = (BEND or cd.flex)(P, B_.into(p))
    R = B_.R.T @ rot(0, look[1], 0) @ rot(look[0], 0, 0) @ rot(0, 0, look[2]); A_ = (1 - q) * V3(*a) + q * angles(R); K = [(1 - q) * V3(*x) + q * y for x, y in zip(P, K)]; return K, K[-1] + (1 - q) * (V3(*H_) - V3(*P[-1])) + q * (rot(*A_) @ V3(0, 0, -2.2)), A_
def keys(t, *ks):
    """the value at t between (time, value) marks, soft at both ends of each stretch"""
    for (a, x), (c, y) in zip(ks, ks[1:]):
        if t <= c: return x + (y - x) * ease((t - a) / (c - a))
    return ks[-1][1]
# what it does with its mouth while it runs, one thing at a time: each is a clip of its own to lay over the run. Turn, pitch, lean, how far out, lift, turn of the neck, jaw, third lid
REST = 13; KNUCKLE = 7.4                              # the wrist over the ground when it runs on its knuckles
GESTURES = {
    "bite": (22, dict(yaw=((0, 0), (.28, 14), (.5, 58), (.72, 56), (1, 0)), pitch=((0, 0), (.28, 12), (.5, 4), (.72, 5), (1, 0)), lean=((0, 0), (.28, -14), (.5, 36), (.72, 28), (1, 0)), out=((0, 0), (.28, -5), (.5, 9), (.68, 8), (1, 0)), lift=((0, 0), (.28, 4), (.5, 0), (.72, 0), (1, 0)), side=((0, 0), (.28, -6), (.5, 34), (.72, 30), (1, 0)), jaw=((0, REST), (.3, 34), (.48, 62), (.58, 0), (.72, 0), (1, REST)), lid=((0, 0), (.4, 0), (.52, 1), (.7, 1), (.86, 0)))),
    "feint": (18, dict(yaw=((0, 0), (.4, 22), (.6, 20), (1, 0)), pitch=((0, 0), (.4, -4), (.62, 12), (1, 0)), lean=((0, 0), (.4, 9), (1, 0)), out=((0, 0), (.16, -3), (.42, 8), (.5, 8), (.68, -5), (1, 0)), lift=((0, 0), (.42, -9), (.68, 3), (1, 0)), side=((0, 0), (.42, 12), (1, 0)), jaw=((0, REST), (.4, 32), (.54, 30), (.7, 16), (1, REST)))),
    "gulp": (26, dict(pitch=((0, 0), (.3, 34), (.75, 30), (1, 0)), lean=((0, 0), (.3, -5), (.55, 6), (.8, -3), (1, 0)), out=((0, 0), (.3, -4), (.45, 0), (.55, -4), (.7, 0), (1, 0)), lift=((0, 0), (.3, 5), (.75, 4), (1, 0)), jaw=((0, REST), (.28, 56), (.42, 24), (.56, 60), (.72, 20), (1, REST)))),
    "snaps": (24, dict(yaw=((0, 0), (.22, 24), (.42, 20), (.64, -24), (.8, -20), (1, 0)), pitch=((0, 0), (.22, 8), (.34, -8), (.64, 8), (.74, -8), (1, 0)), lean=((0, 0), (.24, 17), (.44, 10), (.66, -17), (.84, -8), (1, 0)), out=((0, 0), (.16, -3), (.32, 5), (.5, -2), (.74, 5), (1, 0)), side=((0, 0), (.3, 14), (.7, -14), (1, 0)), jaw=((0, REST), (.22, 50), (.33, 0), (.42, 0), (.64, 52), (.75, 0), (.84, 0), (1, REST)))),
}
def gesture(name, i): n, d = GESTURES[name]; return {k: keys(i / (n - 1), *v) for k, v in d.items()}
def tail(side, lift, phase):
    P = [V3(*p) for p in b.TAIL]; o = [P[0]]
    for i, (p, q) in enumerate(zip(P, P[1:])): o.append(o[-1] + rot(lift * (.4 + .25 * i), side * (.35 + .3 * i) * sin(phase - .7 * i), 0) @ (q - p))
    return [tuple(p) for p in o]
def step(u, stance, reach, lift):
    """one foot: back along the ground while it bears, forward through the air. Gives (along, height)"""
    u %= 1
    if u < stance: return -reach + 2 * reach * u / stance, 0.0
    w = (u - stance) / (1 - stance); return reach - 2 * reach * ease(w), lift * sin(pi * w)
def stride_(u, st, front, back, lift):
    """a bird's step: the foot stays down until it is far behind, the leg stretches after it, the heel peels off and the toes leave last; then the leg folds and comes forward. Gives (along, height, lean of the long foot, turn of the toes)"""
    u %= 1; peel = 26.0; up = 9.2 * sin(math.radians(peel)) + .1
    if u < st: s = u / st; p = ease((s - .66) / .34); return -front + (front + back) * s, up * p, 36 - 34 * s, -peel * p
    w = (u - st) / (1 - st); e = ease(w); return back - (front + back) * e, up * (1 - ease(w * 1.6)) + lift * sin(pi * w) ** 1.2, 2 + 34 * e + 48 * sin(pi * w), -peel * (1 - e) - 34 * sin(pi * w) * (1 - w)
FOLD = {k: [V3(*p) for p in b.his_arms(k, "folded")] for k in (-1, 1)}
WALK = legs.Step(legs.HEAVY, stance=.64, front=3.5, back=26.0)
RUN = legs.Step(legs.HEAVY, hip=(27.4, 8), stance=.36, front=12.0, back=15.0, ankle=(128, 112, 150), air=((.34, 14, 58, 78), (.70, 66, 66, 100)))
def hind(G, u, k, wide, B_, q=1.0, out=14):
    """one leg of a stride G for the trunk as it stands; q: from standing (0) to the full step (1)"""
    a = np.array(G(u)); a = (1 - q) * np.array((1.5, 1.5, 32, 0, 0, 1)) + q * a; z, y, lean, toes, tips, sp = a; return (B_.into((k * wide, y, z)), lean - B_.pitch, out, toes - B_.pitch, tips, sp)
def script():
    F = []; pos = V3(0, 0, 0); feet = {k: (k * 7.6, 1.5, 1.5) for k in (-1, 1)}
    def add(neck, body, legs, arms, eye, jaw=0, rage=False, tl=None, text="", lids=(0, 0)): F.append(dict(lids=lids, neck=neck, body=body, legs=legs, arms=arms, eye=eye, jaw=jaw, rage=rage, tail=tl, text=text, pos=pos.copy()))
    stand = lambda B_: {k: (B_.into(feet[k]), 32 - B_.pitch, 14, -B_.pitch) for k in (-1, 1)}
    # 1. it walks, very slowly, with one eye on you
    front, back, st, T = WALK.front, WALK.back, WALK.st, 60; N_ = 150
    # pitch, turn, lean, how far out, jaw, pupil (1 wide, 0 a needle)
    MIND = ((0, *AIM["calm"], 0, 0, 1), (8, -50, 26, 0, 0, 0, .9), (36, -60, LOOK, -10, 1.5, 0, 0), (68, -66, LOOK + 4, 13, 0, 0, .15), (92, -50, LOOK - 4, -5, 4, 6, 0), (126, *AIM["watch"], 0, 0, 0))
    for i in range(N_):
        u = i / T; k_ = ease(i / 8) * ease((N_ - 1 - i) / 8); B_ = Body(1.2 * sin(4 * pi * u), 1.5 * sin(2 * pi * u), 2.4 * sin(2 * pi * u), -1.6 + .8 * cos(4 * pi * u)); L = {}
        for k in (-1, 1): L[k] = hind(WALK, u + (0 if k > 0 else .5), k, 7.6 - 1.2 * k_, B_, k_)
        pos = pos + V3(0, 0, -(front + back) * k_ / (st * T)); n = mix("calm", "watch", ease((i - 6) / 16), 0); pr = cd.PROFILES["baryonyx"]["walk"]; al = cd.spring(u, (front + back) / st, pr)[0]; *aim_, far, jaw_, pu = cd.look(i, MIND)
        n = carry(n, B_, Body(0, 0, 0, -1.6 + .8 * cos(4 * pi * u - .9) * (1 - pr["still"])), 1.0, V3(*aim_), min(1, 2 * k_) * OUT + k_ * al, far, q=ease(3 * k_)); lid = (max(0, 1 - abs(i - 58) / 3.5), max(0, 1 - abs(i - 59) / 2)) if i < 80 else (max(0, 1 - abs(i - 112) / 5), 0)
        add(n, B_, L, "folded", "hollow", max(0, jaw_), tl=tail(7, 0, 2 * pi * u), text="1. Camina y no te quita ojo", lids=lid); F[-1]["pupil"] = float(np.clip(pu, 0, 1))
    # 2. the strike: a breath back, then all the body goes behind the neck
    for i in range(14): q = ease(i / 12); B_ = Body(5 * q, 0, 0, -2 * q, -3.5 * q); add(mix("watch", "calm", .35 * q), B_, stand(B_), "folded", "pinpoint", tl=tail(3, -3 * q, i / 5), text="2. Se encoge...")
    for t_, j_, q in ((.35, 18, .3), (.75, 38, .75), (1, 44, 1), (1, 16, 1.05), (1, 0, 1.05), (1, 0, 1), (1, 0, 1)): B_ = Body(5 - 10 * q, 0, 0, -2 - .4 * q, -3.5 + 15 * q); add(mix("calm", "snap", t_, .5), B_, stand(B_), "strike" if q > .5 else "folded", "hollow", j_, tl=tail(2, 7 * q, i / 5), text="...y salta")
    for i in range(1, 11): q = 1 - ease(i / 9); B_ = Body(-5 * q, 0, 0, -2.4 * q, 11.5 * q); add(mix("snap", "calm", ease(i / 7), .35), B_, stand(B_), "folded" if q < .6 else "strike", "hollow", tl=tail(4, 6 * q, i / 4), text="Vuelve a plegarse")
    for i in range(14): B_ = Body(.6 * sin(i / 4)); add(mix("calm", "calm", 0), B_, stand(B_), "folded", "hollow", tl=tail(4, 0, i / 5), text="Vuelve a plegarse")
    # 3. fury: up, a scream, and down on its hands
    for i in range(20): q = ease(i / 6); s_ = q * sin(i * .9); B_ = Body(20 * q + 1.5 * s_, 3 * s_, 3 * s_, 1.5 * q, -4 * q); add(mix("calm", "berserk", ease(i / 7), .3, lambda j, i=i, q=q: (2 * q * sin(.9 * i - .3 * j), (1 + .8 * j) * q * sin(.9 * i - .3 * j))), B_, stand(B_), "rage" if i > 2 else "folded", "blank", 66 * q, True, tail(16, -6 * q, i / 1.6), "3. Tocan a sus crías")
    # 4. it runs like a bear, straight and heavy. The back pumps under a head that keeps still, and now and then the mouth goes for something
    T, st, reach = 13, .36, 13.5; v = 2 * reach / (st * T); plan = []; at = 24
    for name, text in (("bite", "4a. Mordisco de lado"), ("feint", "4b. Amago: se estira y no muerde"), ("gulp", "4c. Bocanadas"), ("snaps", "4d. Dentelladas al aire")): plan.append((at, name, text)); at += GESTURES[name][0] + 13
    pr = cd.PROFILES["baryonyx"]["run"]
    for i in range(at):
        u = i / T; q = ease(i / 7); head_ = 11 * sin(2 * pi * i / 104); g = sin(2 * pi * u); gs, text = {}, "4. Pierde el control"
        for s_, name, tx in plan:
            if s_ <= i < s_ + GESTURES[name][0]: gs, text = gesture(name, i - s_), tx
        G = lambda k: gs.get(k, 0.0); B_ = Body((1 - q) * 20 + q * (-10 + 5.5 * g), q * .08 * G("yaw"), q * (1.4 * sin(2 * pi * u + 1) + .07 * G("yaw")), (1 - q) * 1.5 + q * (-4.6 + 1.9 * sin(2 * pi * u - .9)), -4 * (1 - q)); S_ = Body((1 - q) * 20 - 10 * q, 0, 0, (1 - q) * 1.5 - 4.6 * q, -4 * (1 - q)); L, A = {}, {}
        for k in (-1, 1):
            L[k] = hind(RUN, u + (.0 if k > 0 else .12), k, 8.6, B_, q, 14 + 10 * q)
            z, y = step(u + (.52 if k > 0 else .66), st, reach * .82, 11); w = B_.into((k * 9.5, KNUCKLE + y, -28 + z)); raw = V3(*b.his_arms(k, "rage")[2]); lift = y / 11; A[k] = (*b.arm_at(k, (1 - q) * raw + q * w, B_.R.T @ ((1 - q) * V3(0, -3.6, -3.2) + q * V3(0, -5.2 + .5 * lift, -.7 + 2.4 * lift)), .8), ease(i / 5))
        al, le, si = cd.spring(u, 2 * reach / st, pr); n = mix("berserk", "run", ease(i / 8), 0); calm_ = 1 - min(1, abs(G("yaw")) / 20 + abs(G("pitch")) / 15); n = carry(n, B_, S_, pr["still"], (-10 + 3 * (1 - pr["still"]) * g + G("pitch"), G("yaw") + si * calm_, G("lean") + le * calm_), al, G("out"), G("lift"), G("side"), q)
        h = math.radians(head_); pos = pos + v * q * V3(-sin(h), 0, -cos(h)); add(n, B_, L, A, "blank", G("jaw") if gs else (1 - q) * 60 + q * (REST + 3 * sin(4 * pi * u)), True, tail(4.5, 4 * g, 2 * pi * u), text, (G("lid"), 0)); F[-1]["yaw"] = head_
    # 5. it swims: the legs trail, the tail does the work, the wave grows toward its end
    T = 26; pos = V3(0, 0, 0)
    for i in range(78):
        u = i / T; w = 2 * pi * u; B_ = Body(2 + 1.2 * sin(w + 1), 3.2 * sin(w + 2.2), 2.5 * sin(w + 1.5), 0); L = {k: ((k * 7, 23 + 1.4 * sin(w + k), 37 + 1.5 * sin(w + 1.6 * k)), -76, 20, -158, -14, .25) for k in (-1, 1)}; pos = pos + V3(0, 0, -.75)
        n = carry(mix("swim", "swim", 0), B_, Body(2, 0, 0, 0), 1.0, V3(*cd.look(i, ((0, -4, 6, 0), (16, -8, -20, 9), (44, -2, 0, -8), (60, -6, -22, 4)))))
        add(n, B_, L, "folded", "hollow", 0, False, tail(17, 1.2, w), "5. Nada: el tercer párpado, echado", (min(1, i / 7), 0)); F[-1]["swim"] = i
    return F
def water(im, i):
    """what is under the surface turns blue and dim; the line of the water moves a little"""
    a = np.asarray(im).astype(float); x = np.arange(W); y = CY - SC * 41 + 3 * np.sin(x / 70 + i * .24) + 2 * np.sin(x / 31 - i * .3); d = np.arange(H)[:, None] - y[None]; k = np.clip(d / 260, 0, 1) * .34 + .3; u = d > 0; o = a * (1 - k[..., None]) + np.array((42, 84, 92.)) * k[..., None]; a = np.where(u[..., None], o, a); a = np.where((np.abs(d) < 1.6)[..., None], a * .4 + 140, a); return b.Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
W, H = 1280, 760; YAW, PITCH, SC, CX, CY = 125, 12, 6.7, 640, 640; SKY = (150, 160, 160)
V = rot(PITCH, 0, 0) @ rot(0, YAW, 0)
def ground(pos, yaw):
    """marks on the floor, so that the speed can be seen"""
    im = b.Image.new("RGB", (W, H), SKY); d = b.ImageDraw.Draw(im); g = 24; Rb = rot(0, yaw, 0)
    for i in range(int(pos[0] // g) - 9, int(pos[0] // g) + 10):
        for j in range(int(pos[2] // g) - 9, int(pos[2] // g) + 10):
            a, c = b.lattice(V3(i, j, 1), 1), b.lattice(V3(i, j, 1), 2); p = V3((i + a) * g, 0, (j + c) * g) - pos; s = 1.2 + 2.6 * b.lattice(V3(i, j, 1), 3); pts = [V @ (p + V3(x, 0, z)) for x, z in ((-s, -s * .7), (s, -s), (s * .8, s), (-s, s * .8))]; tone = int(20 * a); d.polygon([(CX + SC * q[0], CY - SC * q[1]) for q in pts], fill=(128 - tone, 138 - tone, 136 - tone))
    return im
def frame(j):
    i, f, folder = j; P, Hd, aim = f["neck"]; yaw = f.get("yaw", 0); C.EYE_STYLE = f["eye"]; C.EYE = b.EYES[f["eye"]]; b.wear("blue"); b.TRUNK_R = f["body"].R; b.LIDS = f["lids"]; b.PUPIL = f.get("pupil")
    B = b.creature([tuple(p) for p in P], tuple(Hd), aim=tuple(aim), jaw=f["jaw"], rage=f["rage"], arms=f["arms"], steps=f["legs"], tail=f["tail"]); it = f["body"].put(b.parts(B, False)); Y = rot(0, yaw, 0); it = [(Y @ R, Y @ t, cs) for R, t, cs in it]
    a = np.asarray(b.kit.shot(it, YAW, PITCH, SC, CX, CY, W, H, sky=SKY).convert("RGB")); g = np.asarray(b.Image.new("RGB", (W, H), SKY) if "swim" in f else ground(f["pos"], yaw)); im = b.Image.fromarray(np.where((np.abs(a.astype(int) - SKY).max(-1) < 3)[..., None], g, a).astype("uint8")); im = water(im, f["swim"]) if "swim" in f else im; b.label(im, f["text"]).save(f"{folder}/{i:03d}.png")
if __name__ == "__main__":
    F = script(); only = [int(a) for a in sys.argv[2:]]
    with tempfile.TemporaryDirectory() as d:
        with ProcessPoolExecutor(int(os.environ.get("JOBS", 10))) as p: list(p.map(frame, [(i, f, d) for i, f in enumerate(F) if not only or i in only]))
        if only: b.kit.sheet([b.Image.open(f"{d}/{i:03d}.png") for i in only], 3, sys.argv[1])
        else: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", f"{d}/%03d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", sys.argv[1]], check=True)
    print(len(F), "frames")
