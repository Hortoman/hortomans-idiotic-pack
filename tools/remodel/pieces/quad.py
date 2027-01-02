"""One engine for any animal on four legs, and the clips it writes. No measure of any animal here: each brings a Rig (its bones and feet) and a table of numbers.
How it works, in the order the code runs:
 1. FEET. A clip is a list of footholds: this foot is down here from t0 to t1. A planted foot does not move; between two holds it swings. Walk, charge, a step to the side, a paw that is lifted: the same list.
 2. WEIGHT. The trunk follows from the feet: it goes to the legs that carry (a little before they do), the side in the air drops, the girdle turns with the leg that reaches, and each girdle rides up and down over its own legs.
 3. LEGS. Shoulder and hip move the leg, elbow and knee are hinges, wrist and ankle keep the sole as the foothold asks. There is no bone for the shoulder blade: the top of the front leg slides a little in the chest instead.
 4. AFTER. The head keeps its aim; tail, lips and ears come late, as damped springs.
 5. LIFE. Eyes, lids, ears, whiskers, small looks: a clip of its own that any other can wear, because the game adds the turns and shifts of clips that run together.
 6. KEYS. Everything is worked out dense and then thinned: a key stays only where a straight line between its neighbours would be off by more than the tolerance. The game draws straight lines between keys, and so does Clip.at.
Signs: front is -z, L is x > 0. Turn x > 0 lifts the nose or brings a leg forward; y > 0 brings the L side forward; z > 0 lifts the L side.
Why, and the faults it was built against: .synaptic/knowledge/building/mob-motion.md. The smallest animal that uses it: quad_blocks.py"""
import json, math, re
import numpy as np
from kit import D, A, Z, rot, r
unit = lambda v: v / max(1e-9, np.linalg.norm(v))
def ease(a, b, t): q = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
def angles(R): return A(math.degrees(math.atan2(R[2, 1], R[2, 2])), math.degrees(math.asin(max(-1, min(1, -R[2, 0])))), math.degrees(math.atan2(R[1, 0], R[0, 0])))
def marks(t, *ks):
    """a value over time: (second, value), eased between marks"""
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: return x + (y - x) * float(ease(a, b, t))
    return ks[-1][1]
def add(P, n, a=(0, 0, 0), t=(0, 0, 0)):
    q = P.get(n, (Z, Z)); a = (*a, 0, 0, 0)[:3]; P[n] = (tuple(float(u + v) for u, v in zip(q[0], a)), tuple(float(u + v) for u, v in zip(q[1], t)), *q[2:]); return P
def put(P, **turns):
    for n, a in turns.items(): add(P, n, a if isinstance(a, tuple) else (a,))
    return P
def mix(m, P, Q, w):
    """between two poses; a bone that one of them does not name is at rest there"""
    o = {}
    for n in {**P, **Q}:
        a, b = (list(X.get(n) or getattr(m, "calm", {}).get(n, (Z, Z))) for X in (P, Q))
        if len(a) + len(b) > 4: a, b = ((*x, (1, 1, 1))[:3] for x in (a, b))
        o[n] = tuple(tuple(float(u + (v - u) * w) for u, v in zip(x, y)) for x, y in zip(a, b))
    return o
def keyed(m, t, *ks):
    """poses at moments: (second, pose), eased between"""
    for (a, P), (b, Q) in zip(ks, ks[1:]):
        if t < b: return mix(m, P, Q, float(ease(a, b, t)))
    return dict(ks[-1][1])
# ---- signals that close on themselves: one value for each of N pictures -----------------------------------------------------------------------
def _through(x, sec, H): f = np.fft.rfftfreq(len(x), sec / len(x)); return np.fft.irfft(np.fft.rfft(np.asarray(x, float)) * H(f), len(x))
def smooth(x, sec, s): return _through(x, sec, lambda f: np.exp(-2 * (math.pi * f * s) ** 2))          # s: seconds of blur, before and after
def late(x, sec, s): return _through(x, sec, lambda f: np.exp(-2j * math.pi * f * s))
def follow(x, sec, hz, damp=.35):
    """what hangs from x by a damped spring; follow(x) - x is how far it is left behind"""
    return _through(x, sec, lambda f: hz ** 2 / (hz ** 2 - f ** 2 + 2j * damp * hz * f))
# ---- the animal ---------------------------------------------------------------------------------------------------------------------------------
class Rig:
    def __init__(s, m, legs, root="body", front=None, hind=None, neck=("neck", "head"), tail=(), unit=32, stand=None):
        """legs: name -> dict(bones=(a, b, c), toes=bone or None, bend, least): thigh, shin and foot; toes: the bone that stays flat when the hand peels off; bend: the way the hinge goes, 1 elbow, -1 knee; least: degrees it keeps from straight
        front, hind: bones that carry the legs, if the trunk has two · tail: bones from the root out · unit: units of the model in one block · stand: base pose of head, tail and face, no legs"""
        s.m, s.root, s.front, s.hind, s.neck, s.tail, s.unit, s.stand = m, root, front, hind, neck, tail, unit, stand or {}; s.legs = {}
        for n, q in legs.items():
            a, b, c = q["bones"]; R0, t0 = m.xf(c, {}); ankle = R0 @ m.b[c][1] + t0; toes = q.get("toes")
            pts = lambda k: np.array([Rw @ (e[0] + e[1] * A(i, j, l)) + tw - ankle for w in m.b if m.under(k)(w) and not (k == c and toes and m.under(toes)(w)) for Rw, tw in [m.xf(w, {})] for e in m.b[w][2] for i in (0, 1) for j in (0, 1) for l in (0, 1)]) if k else np.zeros((0, 3))
            C, G = pts(c), pts(toes); low = min(C[:, 1].min(), G[:, 1].min() if toes else 9); knuckle = (R0 @ m.b[toes][1] + t0 - ankle) if toes else None; flat = C[C[:, 1] < low + 1.1]; tip = flat[:, 2].min()
            if abs(m.rest[a][1]) > 1e-6: raise ValueError(f"{a} is turned about its own length at rest: the engine wants that turn in the bone above")
            hip = m.xf(a, {})[0] @ m.b[a][1] + m.xf(a, {})[1]; s.legs[n] = dict(bones=(a, b, c), toes=toes, bend=q.get("bend", -1 if n[0] == "H" else 1), least=q.get("least", 5.), R0=R0, C=C, G=G, S=np.concatenate([e[0] + e[1] * np.array([[i, j, l] for i in (0, 1) for j in (0, 1) for l in (0, 1)]) for e in m.b[b][2]]), knuckle=knuckle, lever=A(0, -flat[:, 1].min(), -tip), home=A(ankle[0], 0, ankle[2] + tip), hip=hip, length=np.linalg.norm(hip - ankle), side=1 if ankle[0] > 0 else -1, last=(0., 0.))
        z = lambda k: np.mean([l["hip"][2] for n, l in s.legs.items() if n[0] == k]); s.long = z("H") - z("F")
    def sole(s, L, pitch, yaw, curl):
        """how far the lowest point of the foot is under the ankle, turned like this"""
        W = rot(pitch, yaw, 0); y = (L["C"] @ W.T)[:, 1].min()
        if L["toes"]: y = min(y, (((L["G"] - L["knuckle"]) @ rot(curl, 0, 0).T + L["knuckle"]) @ W.T)[:, 1].min())
        return -y
    def place(s, P, n, f):
        """bends leg n so that its foot does what f says; f: x, z of the toe mark, lift of the lowest point, pitch, yaw, curl, slide of the top of the leg. Returns by how much it falls short"""
        L, m = s.legs[n], s.m; a, b, c = L["bones"]; W = rot(f["pitch"], f["yaw"], 0); lever = W @ L["lever"]; goal = A(f["x"] - 0, 0, f["z"]) + lever * A(1, 0, 1); goal[1] = f["lift"] + s.sole(L, f["pitch"], f["yaw"], f["curl"])
        Rp, tp = m.xf(m.b[a][0], P); pa, pb, pc = (m.b[k][1] for k in L["bones"]); ra, rb = m.rest[a], m.rest[b]; sh = A(*f.get("slide", Z)); v = Rp.T @ (goal - tp) - pa - sh
        # elbow and knee are hinges that bend one way: the length asked for gives their angle, and only then the shoulder turns. Two joints solved together jump between a knee bent forward and one bent back
        u, w = pb - pa, pc - pb; U = (rot(0, 0, rb[2]) @ rot(0, rb[1], 0)).T @ u; K, B_, C_ = u @ u + w @ w + 2 * U[0] * w[0], 2 * (U[1] * w[1] + U[2] * w[2]), 2 * (U[2] * w[1] - U[1] * w[2]); amp = math.hypot(B_, C_); c_ = (v @ v - K) / amp; top = math.cos(math.radians(L["least"]))
        k = math.degrees(math.atan2(C_, B_)) + L["bend"] * math.degrees(math.acos(max(-1, min(top, c_)))); g = u + rot(k, rb[1], rb[2]) @ w; v2 = v * np.linalg.norm(g) / np.linalg.norm(v)
        h = math.hypot(g[1], g[2]); e = math.acos(max(-1, min(1, v2[2] / h))); base = math.atan2(g[1], g[2]); o = []
        for sg in (1, -1): x = math.degrees(base + sg * e); y_ = (rot(x, 0, 0) @ g); z = math.degrees(math.atan2(v2[1], v2[0]) - math.atan2(y_[1], g[0])); o.append(tuple((q + 180) % 360 - 180 for q in (x - ra[0], z - ra[2])))
        q = min(o, key=lambda q: abs(q[0] - L["last"][0]) + abs(q[1] - L["last"][1])); L["last"] = q; k = (k - rb[0] + 180) % 360 - 180; got = rot(ra[0] + q[0], 0, ra[2] + q[1]) @ g
        P[a] = ((q[0], 0., q[1]), tuple(map(float, sh))); P[b] = ((k, 0., 0.), Z); Rb, _ = m.xf(b, P); P[c] = (tuple(float((u - w + 180) % 360 - 180) for u, w in zip(angles(Rb.T @ W @ L["R0"]), m.rest[c])), Z)
        if L["toes"]: P[L["toes"]] = ((float(f["curl"]), 0., 0.), Z)
        flat = math.hypot(goal[0] - (Rp @ (pa + sh) + tp)[0], goal[2] - (Rp @ (pa + sh) + tp)[2]); far = math.sqrt(max(0., K + amp * top)); f["sink"] = max(0., (Rp @ (pa + sh) + tp)[1] - goal[1] - math.sqrt(max(0., far * far - flat * flat)))          # how much lower the body has to be for this leg to reach
        return float(np.linalg.norm(v - got))
    def hand(s, n, x, y, z, pitch=0., yaw=0., curl=0., slide=Z):
        """for loose: the leg reaches so that its toe mark is at x, z and its lowest point at y, the palm turned by pitch (90: flat against a wall in front) and yaw"""
        def f(P):
            Q = dict(P); L = s.legs[n]; last = L["last"]; s.place(Q, n, dict(x=x, z=z, lift=y, pitch=pitch, yaw=yaw, curl=curl, slide=slide)); L["last"] = last; return {k: Q[k] for k in (*L["bones"], *([L["toes"]] if L["toes"] else []))}
        return f
    def shin(s, P, n): R, t = s.m.xf(s.legs[n]["bones"][1], P); return float((s.legs[n]["S"] @ R.T + t)[:, 1].min())
    def pin(s, P, P0, *bones):
        """these bones stay in the world where P0 has them, whatever their parent does now"""
        for n in bones:
            R0, t0 = s.m.xf(n, P0); par, p, _ = s.m.b[n]; Rp, tp = s.m.xf(par, P); Q = Rp.T @ R0; P[n] = (tuple(float(u - w) for u, w in zip(angles(Q), s.m.rest[n])), tuple(float(v) for v in Rp.T @ (R0 @ p + t0 - tp) - p))
        return P
# ---- 1. feet ------------------------------------------------------------------------------------------------------------------------------------
class Hold:
    """a foot is down from t0 to t1 with its toe mark at x, z of the world"""
    def __init__(s, t0, t1, x, z, yaw=0.): s.t0, s.t1, s.x, s.z, s.yaw = t0, t1, x, z, yaw
WALK = {"HL": 0., "FL": .25, "HR": .5, "FR": .75}          # hind, then the front of the same side: when each foot lands, in turns of the cycle
BLENT = .06          # seconds a halt waits before a foot moves: the game is still blending
class Land(Hold):
    """a foot that is caught wherever it is (was: what foot() said of it), and comes down at x, z between t0 and t1"""
    def __init__(s, was, t0, t1, x, z): s.was, s.a, s.b = was, t0, t1; s.t0, s.t1, s.x, s.z, s.yaw = -9e3, 9e3, x, z, 0.
FOOT = dict(up=4., peel=28., fold=50., land=5., curl=30., off=.62, down=.1, over=1., held=3.5, fall=.4)          # height of the swing; heel up when it leaves, most folded in the air, toes up on landing (degrees); toes curl in the air; when the heel starts to rise and when the sole is flat, shares of the stance; over: share of the swing after which it only comes down; held: a foot caught by a halt just after it left is held at least this high, or mixed with a neighbour it would brush the floor; fall: share of that landing at which it starts to come down
def footholds(rig, turns, where, sec, duty=.65, seq=WALK, reach={}, narrow=1.0, still=()):
    """turns(t): cycles walked, only grows (or a number: cycles in the clip) · where(t): place of the body in the world, z · each foot lands so that the middle of its stance is under its home, moved by reach[F or H] (ahead < 0)
    still: moments at which all four stand (start and end of a clip that sets off and stops)"""
    u = turns if callable(turns) else lambda t: turns * t / sec; ts = np.linspace(-1.2 * sec, 2.2 * sec, 6000); us = np.array([u(t) for t in ts]); inv = lambda q: float(np.interp(q, us, ts)); o = {}
    for n, ph in seq.items():
        L = rig.legs[n]; k = math.floor(us[0] - ph) if not still else 0; hs = []; d = duty[n[0]] if isinstance(duty, dict) else duty
        while k + ph < us[-1]:
            a, b = k + ph, k + ph + d; k += 1
            if a < us[0]: continue
            ta, tb = inv(a), inv(b); mid = .5 * (where(ta) + where(tb)); hs.append(Hold(ta, tb, L["home"][0] * narrow, L["home"][2] + reach.get(n[0], 0) + mid))
        o[n] = hs
    return o
def standing(rig, moves=(), sec=1., at={}):
    """all four stand where they are; moves: (leg, leaves, lands, dx, dz) from there on. The clip closes if the moves add up to nothing"""
    o = {}
    for n, L in rig.legs.items():
        x, z = L["home"][0] + at.get(n, (0, 0))[0], L["home"][2] + at.get(n, (0, 0))[1]; hs = [Hold(-9e3, 9e3, x, z)]
        for k, a, b, dx, dz in moves:
            if k == n: hs[-1].t1 = a; x += dx; z += dz; hs.append(Hold(b, 9e3, x, z))
        o[n] = hs
    return o
def walkabout(rig, where, moves, start={}, reach={}, end=True):
    """footholds of a body that goes along where(t), z. moves: (leg, leaves, lands) in order; each foot comes down so that the middle of its next stance is under its home. start: leg -> (dx, dz) where it stands at first; end: the last stance is exactly at home"""
    o = {}
    for n, L in rig.legs.items():
        a = start.get(n, (0, 0)); hs = [Hold(-9e3, 9e3, L["home"][0] + a[0], L["home"][2] + a[1])]; mine = [q for q in moves if q[0] == n]
        for i, (_, up, dn, *more) in enumerate(mine):
            hs[-1].t1 = up; last = i == len(mine) - 1; z = where(9e3) if last and end else float(np.mean([where(t) for t in np.linspace(dn, mine[i + 1][1] if not last else dn + .3, 9)])); m_ = more[0] if more else (0, 0); hs.append(Hold(dn, 9e3, L["home"][0] + m_[0], L["home"][2] + z + m_[1] + (0 if last and end else reach.get(n[0], 0))))
        o[n] = hs
    return o
def part(frames, sec, a, b):
    """the pictures from second a to second b of a dense clip, and how long they last: what goes down and comes up is worked out as one clip that closes, and then cut"""
    n = len(frames) - 1; i, j = round(a * n / sec), round(b * n / sec); return [dict(P) for P in frames[i:j + 1]], (j - i) * sec / n
def foot(hs, t, S):
    """what a foot does at t: place, height, pitch (heel up < 0), curl of the toes, load 0 to 1, part of the stance"""
    for i, h in enumerate(hs):
        if isinstance(h, Land) and t < h.b:
            q = max(0., (t - h.a) / (h.b - h.a)); e = float(ease(0, .9, q)); f = h.was; up = max(0., S["up"] - f["lift"]) * math.sin(math.pi * q) ** 1.2 + f["lift"] * (1 - float(ease(S["fall"], 1, q))); return dict(x=f["x"] + (h.x - f["x"]) * e, z=f["z"] + (h.z - f["z"]) * e, lift=up, pitch=f["pitch"] * (1 - e) - .5 * S["peel"] * math.sin(math.pi * q), yaw=0., curl=f["curl"] * (1 - e), load=0. if q > 0 or f["load"] < .02 else f["load"], q=-q)
        if h.t0 <= t <= h.t1:
            long = h.t1 - h.t0 > 50; q = .5 if long else (t - h.t0) / (h.t1 - h.t0); a = t - h.t0; b = h.t1 - t; w = float(ease(0, .16, q) * (1 - ease(.8, 1, q)))
            if long: w = float(ease(0, .14, a) * ease(0, .14, b)); p = S["land"] * (1 - float(ease(0, .06, a))) - S["peel"] * (1 - float(ease(0, .16, b)))
            else: p = S["land"] * (1 - float(ease(0, S["down"], q))) - S["peel"] * float(ease(S["off"], 1.0, q)) ** 1.25
            return dict(x=h.x, z=h.z, lift=0., pitch=p, yaw=h.yaw, curl=max(0., -p), load=w, q=q)
        if i + 1 < len(hs) and h.t1 < t < hs[i + 1].t0:
            g = hs[i + 1]; q = (t - h.t1) / (g.t0 - h.t1); e = float(ease(0, S["over"], q)); pk = [-S["peel"], -S["fold"], S["land"] * .4, S["land"]]; p = float(np.interp(q, *_curve((0, .28, .8, 1), tuple(pk)))); cu = float(np.interp(q, *_curve((0, .3, .82, 1), (S["peel"], -S["curl"], 6., 0.))))
            up = S["up"] * max(0., math.sin(math.pi * q ** .9)) ** .7; return dict(x=h.x + (g.x - h.x) * e, z=h.z + (g.z - h.z) * e if not S.get("ride") else _ride(h, g, t, q, S), lift=up, pitch=p, yaw=h.yaw + (g.yaw - h.yaw) * e, curl=cu, load=0., q=-q)
    raise ValueError(f"no foothold at {t}")
def _ride(h, g, t, q, S):
    """the swing of a leap, seen from the body and not from the ground: the foot trails on a little, comes through, reaches past its mark and is drawn back before it lands. ride: (place of the body in time, share of the speed of the ground that the foot keeps at both ends)"""
    w, k = S["ride"]; a, b = h.z - w(h.t1), g.z - w(g.t0); m = k * (w(h.t1) - w(g.t0)); return float(w(t) + (2 * q ** 3 - 3 * q * q + 1) * a + (q ** 3 - 2 * q * q + q) * m + (3 * q * q - 2 * q ** 3) * b + (q ** 3 - q * q) * m)
_C = {}
def _curve(x, y):
    if (x, y) not in _C:
        from scipy.interpolate import PchipInterpolator
        g = np.linspace(0, 1, 101); _C[x, y] = (g, PchipInterpolator(x, y)(g))
    return _C[x, y]
# ---- 2 to 4. the body over its feet ------------------------------------------------------------------------------------------------------------------
BODY = dict(lean=.15, roll=2., drop=3., twist=3., bob=.4, low=.5, slide=(.6, 2.), hip=.4, steady=.8, blur=.07, give=.1, tail=(3., .09), blade=0.)
def _held(x): return np.where(np.abs(x) > .84, np.sign(x) * (.84 + .08 * np.tanh((np.abs(x) - .84) / .08)), x)          # a halt has short steps: measured by them a girdle would turn three times what the walk asks, and the seam of the trunk opens
def move(rig, N, sec, holds, B={}, S={}, where=None, body=None, pose=None, loose=None, short=None, go=False, soft=lambda S, t: S):
    """the N + 1 dense poses of a clip that closes. holds: footholds or standing · B: how the trunk answers (BODY) · S: how the feet move (FOOT; one table, or one for F and one for H)
    where(t): place of the body in the world, z · body(t): dict of what the trunk does by its own will: x, y, z, pitch, yaw, roll, fly, how far feet in the air go up with it in a leap, and turns of the front or hind bone by name · pose(t): head, face, tail, added to rig.stand
    loose(t): leg -> (weight, turns of its bones): how a leg hangs from the body when it is off the ground for long, as in a leap; weight 1 leaves its foothold altogether. Instead of turns, a function of the pose (Rig.hand)
    soft(S, t): the table of the feet at t, for steps that grow or shrink on the way
    go: the body itself travels along where(t), for a clip played on the spot that goes out and comes back
    B: low, how much the body stands under its rest; each girdle rides as high as its own legs allow and never higher, so stiff legs carry it over like a wheel; give, seconds over which it sinks for a long reach; bob, units it falls when a foot lands
    lean, how far the body goes over the legs that carry (share); roll, lean of the trunk; drop, fall of the side in the air; twist, turn of a girdle with its legs; slide, of the top of the front leg, up and along (there is no bone for the blade); hip, the share of it that the hind leg has; blade, units the shoulder rises over the back while that front leg carries alone
    steady, how much of the turns of the trunk the head undoes; tail, degrees and delay; blur, seconds of softness"""
    B = {**BODY, **B}; SF, SH = ({**FOOT, **(S.get(k, {}) if "F" in S or "H" in S else S)} for k in "FH"); T = np.arange(N) * sec / N; where = where or (lambda t: 0.); m = rig.m; F = {n: [foot(holds[n], t, soft(SF if n[0] == "F" else SH, t)) for t in T] for n in holds}
    W = {n: np.array([f["load"] for f in F[n]]) for n in F}; zs = {n: np.array([f["z"] - where(t) for f, t in zip(F[n], T)]) for n in F}; xs = {n: np.array([f["x"] for f in F[n]]) for n in F}; home = {n: rig.legs[n]["home"] for n in F}; legs_ = {g: sorted((n for n in F if n[0] == g), key=lambda n: -rig.legs[n]["side"]) for g in "FH"}
    tot = np.maximum(.25, sum(W.values())); cx = smooth(sum(W[n] * xs[n] for n in F) / tot, sec, B["blur"]) - np.mean([home[n][0] for n in F]); roll = B["roll"] * smooth(cx, sec, .03) / max(1., np.abs(cx).max()) if np.abs(cx).max() > .3 else 0 * cx; G = {}
    for g, (l, r_) in legs_.items():
        both = smooth(W[l] + W[r_], sec, B["blur"]); fall = both - both.mean(); G[g] = dict(height=-B["low"] - B["bob"] * fall / max(.3, np.abs(fall).max()), load=smooth(W[l] - W[r_], sec, B["blur"]), ahead=_held(smooth(zs[r_] - zs[l], sec, B["blur"] * .7) / 2 / max(6., np.ptp(zs[l]) / 2)), give=np.zeros(N), z=np.mean([rig.legs[n]["hip"][2] for n in (l, r_)]) - m.b[rig.root][1][2])
    pair = lambda n: next(k for k in legs_[n[0]] if k != n); blade = {n: B["blade"] * np.maximum(0, smooth(W[n] - W[pair(n)], sec, .045)) for n in F if n[0] == "F"}; tl = [late(G["H"]["ahead"], sec, B["tail"][1] * (i + 1)) for i in range(len(rig.tail))]; O = []; zF, zH = G["F"]["z"], G["H"]["z"]; put_ = lambda P, k, v: add(P, k, v[0], v[1]) if len(v) < 3 else P.__setitem__(k, v)
    for lap in range(5):                                    # the first laps find how far each girdle has to give way so that its legs reach
        O = []; sink = {g: np.zeros(N) for g in "FH"}; worst = 0.; hF, hH = (G[g]["height"] - G[g]["give"] for g in "FH"); pitch = np.degrees(np.arctan2(hF - hH, zH - zF)); y = hF + (hH - hF) * (0 - zF) / (zH - zF)
        for L in rig.legs.values(): L["last"] = (0., 0.)
        for i, t in enumerate(T):
            P = dict(rig.stand); b = body(t) if body else {}; g = lambda k: b.get(k, 0.); turn = A(pitch[i] + g("pitch"), g("yaw"), -roll[i] + g("roll")); P[rig.root] = (tuple(map(float, turn)), (float(B["lean"] * cx[i] + g("x")), float(y[i] + g("y")), float(g("z") + (where(t) if go else 0)))); trunk = A(*turn)
            for k, bone in (("F", rig.front), ("H", rig.hind)):
                q = A(0, B["twist"] * G[k]["ahead"][i], B["drop"] * G[k]["load"][i])
                if bone: add(P, bone, q + A(*(*b.get(bone, (0, 0, 0)), 0, 0)[:3])); trunk = trunk + (q if k == "F" else 0)
                else: add(P, rig.root, q / 2); trunk = trunk + q / 2
            sw = trunk - A(g("pitch"), g("yaw"), g("roll"))
            for k in rig.neck: add(P, k, -sw * B["steady"] / len(rig.neck))
            for j, k in enumerate(rig.tail): add(P, k, (0, B["tail"][0] * tl[j][i], 0))
            for k, v in (pose(t) if pose else {}).items(): put_(P, k, v)
            for n in F:
                f = dict(F[n][i]); f["z"] = zs[n][i] + (where(t) if go else 0); f["lift"] += g("fly") * (f["load"] == 0 and f["q"] < 0); fr = n[0] == "F"; k = max(-1, min(1, (zs[n][i] - home[n][2]) / max(6, np.abs(zs[n] - home[n][2]).max()))); f["slide"] = (0, B["slide"][0] * (W[n][i] - .5) + blade[n][i] if fr else 0, B["slide"][1] * k * (1 if fr else B["hip"])); e = rig.place(P, n, f)
                for _ in range(4):
                    d = (.15 if f["load"] == 0 else -.05) - rig.shin(P, n)
                    if d <= 0: break
                    if f["load"] == 0: f["lift"] += d          # the shin of a folded leg would sweep the floor
                    else: f["pitch"] -= 5 * d; f["curl"] = max(f["curl"], -f["pitch"])          # the shin of a leg left far behind would sink: its heel comes up earlier
                    e = rig.place(P, n, f)
                w_, free = (loose(t).get(n) or (0., {})) if loose else (0., {})
                if callable(free): free = free(P)
                if w_ > 0: P.update({k: v for k, v in mix(m, {k: P.get(k, (Z, Z)) for k in free}, free, w_).items()})
                if w_ < .02 and not ((SF if fr else SH).get("ride") and f["load"] == 0 and .12 < -f["q"] < .88): worst = max(worst, e); sink[n[0]][i] = max(sink[n[0]][i], f["sink"])          # in a leap a leg may hang short of its mark: the body does not stoop for it
            O.append(P)
        if max(q.max() for q in sink.values()) < .02: break
        for g in "FH": k = max(1, round(B["give"] * N / sec)); wide = np.max([np.roll(sink[g], j) for j in range(-k, k + 1)], 0); G[g]["give"] = G[g]["give"] + np.maximum(smooth(wide, sec, B["give"] * .5), 0) * (1. if lap < 3 else 1.1)
    if short is not None: short.append(round(worst, 2))
    elif worst > .3: print(f"  a leg falls short by {worst:.2f} units")
    return O + [dict(O[0])]
def run(rig, sec, N, blocks, duty, seq=WALK, B={}, S={}, reach={}, pose=None, body=None, narrow=1.0, cycles=1, **k):
    """strides that close: each covers `blocks` of ground; sec and N are those of the whole clip"""
    d = blocks * rig.unit * cycles; w = lambda t: -d * t / sec; return move(rig, N, sec, footholds(rig, cycles, w, sec, duty, seq, reach, narrow), B, S, w, body, pose, **k)
def faded(P, w): return {n: tuple(tuple(x * w for x in v) for v in q[:2]) for n, q in P.items()}
START = .16          # the first stride begins here in the walk: one hind foot and the front foot of the other side are nearly under their homes, so only the other two have to go
def outset(rig, sec, blocks, duty, seq, reach, pad, wait):
    """footholds of the first stride: from standing into those of the walk. First one front foot and the hind foot across from it, then the other two; so two feet always carry. wait: share of the stride before a foot leaves, while the game is still blending. -> footholds, where the body is, time of place u of the walk, landings"""
    d = blocks * rig.unit; T = lambda u: pad + (u - START) * sec; w = lambda t: -d * max(0., t - pad) / sec; hs = footholds(rig, lambda t: START + (t - pad) / sec, lambda t: -d * (t - pad) / sec, (1 - START) * sec + 2 * pad, duty, seq, reach); o = {}; A_ = START + wait; one, two, three, four = sorted(seq, key=seq.get)          # hind, front of its side, the other hind, its front
    for n, up, dn in ((two, A_, .48), (three, A_, .48), (four, .48, .75), (one, .5, 1.)): L = rig.legs[n]; later = [h for h in hs[n] if h.t0 > T(dn) - .28 * sec]; later[0].t0 = T(dn); o[n] = [Hold(-9e3, T(up), L["home"][0], L["home"][2])] + later
    return o, w, T, [START, .48, .75]
def set_off(rig, sec, N, blocks, duty, seq=WALK, B={}, S={}, reach={}, pose=None, pad=.4, blend=.1, first={}, grow=(.5, .85), **k):
    """the first stride, to the first picture of the walk; it runs on distance, as the walk does. -> pictures, seconds
    first: numbers of the feet in the first steps; they grow into those of the walk, so that the last picture is the first of the walk
    blend: seconds the game mixes it with standing. Mixed half and half, a foot that should go back with the ground goes only half as fast, and slides. So the clip begins with the picture where the blend ends, and holds it: then the mix itself goes back at the right speed. One picture more, 1/60 of a second, because the state changes one picture after the animal has set off"""
    o, w, T, _ = outset(rig, sec, blocks, duty, seq, reach, pad, blend / sec); a, b = T(grow[0]), T(grow[1]); k["soft"] = lambda S, t: {**S, **{q: first[q] + (S[q] - first[q]) * float(ease(a, b, t)) for q in first}}; full = (1 - START) * sec + 2 * pad; F = move(rig, round(N * full / sec), full, o, B, S, w, None, (lambda t: faded(pose(t - pad + START * sec), float(ease(pad, pad + sec * .6, t)))) if pose else None, **k); F, s_ = part(F, full, pad, full - pad); n = len(F) - 1; j = (blend + 1 / 60) * n / s_; i = int(j); P = mix(rig.m, F[i], F[i + 1], j - i); return [dict(P) for _ in range(i + 1)] + F[i + 1:], s_
def landings(rig, sec, blocks, duty, seq=WALK, reach={}, early=False, blend=.1, **_):
    """footholds of a stride of the walk (early: of the first one, out of standing), where the body is, the time of place u, and the parts between one landing and the next, 0 to 1: within a part the same feet are down, so two halts of it can be mixed"""
    if early: hs, w, T, cut = outset(rig, sec, blocks, duty, seq, reach, .4, blend / sec); return hs, w, T, list(zip(cut, cut[1:]))
    d = blocks * rig.unit; w = lambda t: -d * t / sec; hs = footholds(rig, 1, w, sec, duty, seq, reach); cut = sorted({round(v % 1, 4) for v in seq.values()} | {0., 1.}); return hs, w, (lambda u: u * sec), list(zip(cut, cut[1:]))
def halts(rig, blocks, sec, **k):
    """-> for each part of the stride the places, 0 to 1, that get a clip: its start, the moment a foot leaves the ground, its end, and one more where two of them are far apart. The game mixes the two next to the place where it stopped"""
    hs, _, T, ps = landings(rig, sec, blocks, **k); o = []
    for a, b in ps: up = [u for q in hs.values() for h in q for u in [(h.t1 - T(0)) / sec] if a + .02 < u < b - .02]; c = up[0] + 1e-3 if up else (a + b) / 2; o.append([a, c, *([(c + b) / 2] if b - c > .2 else []), b])
    return o
def halt(rig, sec, N, blocks, duty, u, part_, seq=WALK, B={}, S={}, reach={}, pose=None, swing=.3, first=.4, lap=.08, early=False, pad=.3, **k):
    """the walk stops with the stride at u, in part (a, b) of it: the feet in the air come down at home, then those that stood longest step home one by one. All halts of one part keep the same times. The body stays where it is. -> pictures, seconds"""
    hs, w, T, _ = landings(rig, sec, blocks, duty, seq, reach, early); a, b = part_; at = lambda u: T(min(max(u, a + 1e-4), b - 1e-4)); S1 = {n: {**FOOT, **(S.get(n[0], {}) if "F" in S or "H" in S else S)} for n in rig.legs}; o = {}; wait = []; air = []; t0 = at(u)
    for n, L in rig.legs.items():
        x, z = L["home"][0], L["home"][2]; f = foot(hs[n], t0, S1[n]); f["z"] -= w(t0); end = foot(hs[n], at(1), S1[n]); lifts = end["q"] < 0; off = [abs(foot(hs[n], at(v), S1[n])["z"] - w(at(v)) - z) for v in (a, b)]
        if f["q"] < 0: f["lift"] = max(f["lift"], S1[n]["held"])
        if lifts: air.append((-foot(hs[n], at(1), S1[n])["q"], n, f))
        else: o[n] = [Hold(-9e3, 9e3, x, f["z"])]; q = [h for h in hs[n] if h.t0 <= at((a + b) / 2)][-1].t0; wait.append((q, n)) if max(off) > .6 else None
    t = pad
    for i, (_, n, f) in enumerate(sorted(air, reverse=True, key=lambda q: q[0])): e = pad + BLENT + (first if i == 0 and len(air) > 1 else swing); o[n] = [Land(f, pad + BLENT, e, rig.legs[n]["home"][0], rig.legs[n]["home"][2])]; t = max(t, e - lap)
    for _, n in sorted(wait): o[n][0].t1 = t; o[n].append(Hold(t + swing, 9e3, rig.legs[n]["home"][0], rig.legs[n]["home"][2])); t += swing - lap
    full = t + lap + .1 + pad; F = move(rig, round(full * 40), full, o, B, S, None, None, (lambda s: faded(pose(u * sec), (float(ease(START, .8, u)) if early else 1) * (1 - float(ease(pad, pad + .5, s))))) if pose else None, short=[], **k); return part(F, full, pad, full - pad)
# ---- 5. life: small things that happen one at a time, with rests between --------------------------------------------------------------------------
def pulse(t, a, b, rise=.15, fall=.3): return float(ease(a, a + rise, t) * (1 - ease(b, b + fall, t)))
def flick(t, a, n=2, each=.12): return max((pulse(t, a + i * each * 1.6, a + i * each * 1.6 + each * .4, each * .5, each * .9) for i in range(n)), default=0.)
def blink(t, *at): return max((pulse(t, a, a + .06, .07, .12) for a in at), default=0.)
def clear(rig, P, y=.3, by=0, near=None):
    """the head never goes into the ground: the neck gives way until its lowest point is y above it. near: it is brought down to y as well"""
    hd = rig.m.under(rig.neck[-1]); ns = [n for n in rig.m.b if hd(n) and not any(k in n for k in ("whisk", "brow", "iris", "pupil", "glint"))]; f = lambda P: low(rig.m, P, lambda n: n in ns)
    for _ in range(6):
        d = y - f(P)
        if d < .02 and (near is None or d > -.05): break
        h = f(add(dict(P), rig.neck[by], (1.,))) - f(P); P = add(dict(P), rig.neck[by], (max(-6, min(6, d / (h if abs(h) > .05 else .5))),))
    return P
# ---- 6. keys, and the reader ------------------------------------------------------------------------------------------------------------------------
class Clip:
    """keys as the game has them: straight lines between them, each axis for itself. tracks: bone -> {0 turn, 1 shift, 2 scale: (times, values)} · travel(t): how far the ground goes back under the animal, units · step: blocks in one cycle, if the clip runs on distance; begin: blocks at which it begins · face: it moves eyes and lids itself · once: it plays one time and stays on its last picture"""
    def __init__(s, name, sec, tracks, travel=None, step=None, face=False, strike=False, once=False, begin=0.): s.begin = begin; s.props = None; s.allow = {}; s.name, s.sec, s.tracks, s.travel, s.step, s.face, s.strike, s.once = name, sec, tracks, travel or (lambda t: 0.), step, face, strike, once
    def at(s, t, wrap=None):
        t = t % s.sec if (not s.once if wrap is None else wrap) else min(max(t, 0), s.sec); P = {}
        for n, tr in s.tracks.items():
            v = [np.array([np.interp(t, tr[k][0], tr[k][1][:, a]) for a in range(3)]) if k in tr else d for k, d in ((0, Z), (1, Z), (2, (1, 1, 1)))]; P[n] = tuple(tuple(map(float, x)) for x in v[:3 if 2 in tr else 2])
        return P
    def keys(s): return sum(len(t) for tr in s.tracks.values() for t, _ in tr.values())
def aloft(rig, L, P): R, t = rig.m.xf(L["bones"][2], P); return float(((L["C"] @ L["R0"]) @ R.T)[:, 1].min() + (R @ rig.m.b[L["bones"][2]][1] + t)[1])          # height of the lowest point of a foot
def thin(t, v, tol):
    """fewest keys so that a straight line between them is never off by more than tol (one number, or one for each picture): the worst point gets a key, and so on"""
    tol = np.broadcast_to(tol, len(t))
    if np.ptp(v, 0).max() <= tol.min() * .5: return t[:1], v[:1] * 0 + (v.max(0) + v.min(0)) / 2
    keep = {0, len(t) - 1}; work = [(0, len(t) - 1)]
    while work:
        a, b = work.pop()
        if b - a < 2: continue
        w = ((t[a:b + 1] - t[a]) / (t[b] - t[a]))[:, None]; e = np.abs(v[a:b + 1] - (v[a] + (v[b] - v[a]) * w)).max(1) / tol[a:b + 1]; i = a + int(e.argmax())
        if e.max() > 1: keep.add(i); work += [(a, i), (i, b)]
    k = sorted(keep); return t[k], v[k]
TOL = dict(leg=.45, turn=.7, shift=.12, lid=.2, eye=3., scale=.07)
def clip(rig, name, frames, sec, tol={}, only=None, dress=None, loft=1., **k):
    """dense poses to keys. dress(P, t): the face over each pose. tol: how far off a line may be, degrees and units; tighter or looser for one bone: {'jaw': .8}. loft: how much looser a leg may be while its foot is in the air, where nobody sees it slide"""
    n_ = len(frames) - 1; t = np.arange(n_ + 1) * sec / n_; tr = {}; frames = [dress(P, x % sec) for P, x in zip(frames, t)] if dress else frames; calm = getattr(rig.m, "calm", {}); limb = {b for L in rig.legs.values() for b in L["bones"]} | {rig.root, rig.front, rig.hind}; free = {}
    if loft > 1:
        for q in rig.legs.values(): w = np.interp([aloft(rig, q, P) for P in frames], (.8, 1.6), (1, loft)); free.update({b: np.minimum(w, np.minimum(np.roll(w, 1), np.roll(w, -1))) for b in q["bones"]})
    for n in dict.fromkeys(b for P in frames for b in P):
        if n not in rig.m.b or only and not only(n): continue
        q = [P.get(n) or calm.get(n) or (Z, Z) for P in frames]
        for c, (kind, rest) in enumerate((("turn", 0.), ("shift", 0.), ("scale", 1.))):
            v = np.array([(*x, (1, 1, 1))[c] if len(x) > c or c == 2 else Z for x in q], float)
            if c == 0: v = np.degrees(np.unwrap(np.radians(v), axis=0))
            if np.abs(v - rest).max() < 1e-3 and not (c == 2 and len(calm.get(n, ())) > 2): continue
            e = tol.get(n, TOL["leg" if n in limb else "eye" if n in calm else "turn"]) if c == 0 else TOL["lid" if c == 1 and n in calm else kind]; a, b = thin(t, v, e * free.get(n, 1.) if c == 0 else e)
            if len(a) > 1 or np.abs(b - rest).max() > 1e-3 or c == 2: tr.setdefault(n, {})[c] = (a, b)
    return Clip(name, sec, tr, **k)
def wear(m, P, Q):
    """two clips at once, as the game does it: turns and shifts add up. A scale may be written by one of them only"""
    o = dict(P)
    for n, q in Q.items():
        if n not in o: o[n] = q; continue
        if len(q) > 2 and len(o[n]) > 2: raise ValueError(f"both clips write the scale of {n}")
        o[n] = (tuple(a + b for a, b in zip(o[n][0], q[0])), tuple(a + b for a, b in zip(o[n][1], q[1])), *(q[2:] or o[n][2:]))
    return o
KEEP = re.compile(r"^band\d+[LR]$")
SIDE = re.compile(r"^(.+?)(?:([LR])(\d*)|(?<=_)(left|right)(\d*))$"); OTHER = dict(L="R", R="L", left="right", right="left")
aux = lambda n: n[0] in "~_"                           # a plate with its own turn, not a joint
# in the files L is the animal's left (pivot at x > 0): a model that has it the other way changes side in every name
def namer(m, bones):
    """ours -> name in the file"""
    votes = {}
    for n in bones:
        q = SIDE.match(n); x = m.b[n][1][0]
        if q and not aux(n) and not KEEP.match(n) and abs(x) > .05: votes.setdefault((q[2] or q[4]) in ("L", "left") if x > 0 else (q[2] or q[4]) in ("R", "right"), []).append(n)
    if len(votes) > 1: raise ValueError(f"sides do not agree in this model: {votes[True]} against {votes[False]}")
    cross = True in votes                              # its L stands at x > 0, and x runs the other way in the file
    def name(n):
        q = SIDE.match(n)
        if not q or KEEP.match(n) or not cross: return n.lstrip("~_") if aux(n) else n
        return (q[1] + OTHER[q[2] or q[4]] + (q[3] or q[5] or "")).lstrip("~_")
    o = {n: name(n) for n in bones}
    if len(set(o.values())) < len(o): raise ValueError("two bones with one name: " + ", ".join(k for k, v in o.items() if list(o.values()).count(v) > 1))
    return o
def names(m):
    """ours -> name in the files; L and R are crossed there"""
    return namer(m, [n for n in m.b if not aux(n)])
def load(path, m, only=None):
    """clips of a file of the game, as Clips on our bones"""
    back = {v: k for k, v in names(m).items()}; o = {}
    for q, a in json.load(open(path))["animations"].items():
        tr = {}; w = q.split(".")[-1]
        if only and w not in only: continue
        for n, ch in a["bones"].items():
            if n not in back: continue
            for c, (kind, sg) in enumerate((("rotation", A(-1, -1, 1)), ("position", A(-1, 1, 1)), ("scale", A(1, 1, 1)))):
                if kind in ch: v = ch[kind]; t, x = ([0.], [v]) if not isinstance(v, dict) else (list(map(float, v)), list(v.values())); x = np.array([e if isinstance(e, list) else [e] * 3 for e in x], float) * sg; tr.setdefault(back[n], {})[c] = (np.array(t), x)
        o[w] = Clip(w, a["animation_length"], tr); o[w].anim = a.get("anim_time_update")
    return o
def num(v, n=3): v = round(float(v), n) + 0.; return int(v) if v == int(v) else v          # 0 and not 0.0: a clip is mostly rests
def at(t): q = f"{t:.4f}".rstrip("0"); return q + "0" if q[-1] == "." else q               # "1.55", "2.0": the point stays, as the game's own files have it
def written(rig, clips, ident):
    """the clips as the game's file holds them"""
    nm = names(rig.m); o = {}
    for c in clips:
        bs = {}
        for n, tr in c.tracks.items():
            for k, (t, v) in tr.items():
                sg = (A(-1, -1, 1), A(-1, 1, 1), A(1, 1, 1))[k]; x = [[num(e) for e in q * sg] for q in v]; bs.setdefault(nm[n], {})[("rotation", "position", "scale")[k]] = x[0] if len(x) == 1 else {at(a): e for a, e in zip(t, x)}
        o[f"animation.{ident}.{c.name}"] = {"loop": "hold_on_last_frame" if c.once else True, "animation_length": num(c.sec, 4), **({"anim_time_update": f"variable.step * {c.sec / c.step:.4f}" if not c.begin else f"(variable.step - {c.begin:.4f}) * {c.sec / c.step:.4f}"} if c.step else {}), "bones": bs}
    return {"format_version": "1.8.0", "animations": o}
def low(m, P, names=lambda n: True):
    return min((R @ (c[0] + c[1] * A(i, j, l)) + t)[1] for n in m.b if m.b[n][2] and names(n) for R, t in [m.xf(n, P)] if abs(np.linalg.det(R)) > .5 for c in m.b[n][2] for i in (0, 1) for j in (0, 1) for l in (0, 1))
# ---- 7. films: what the keys say, at the speed of the game --------------------------------------------------------------------------------------
_S = {}
def picture(m, P, run_, yaw, pitch=8, sc=4., W=480, H=300, at=(0, 0), period=None, extra=(), floor=.78, seed=4, keep=26, soil=(122, 153, 78)):
    """one picture on ground that has gone back by run_ units; at: where the middle looks, x to the right of the page and z of the animal; the floor is y = 0, never lifted"""
    from kit import SKY, shot, rot
    from gait import meadow, shade
    v = rot(pitch, 0, 0) @ rot(0, yaw, 0) @ A(at[0], 0, at[1]); cx, cy = W / 2 - v[0] * sc, H * floor + v[1] * sc; hz = int(H * .42); V_ = rot(pitch, 0, 0) @ rot(0, yaw, 0)
    lawn = [(R, t, c) for R, t, c in meadow(run_, period or 240, seed=seed, keep=keep, big=1.3) if cy - (V_ @ t)[1] * sc > hz + 9 * sc * (c[0][1][1] > 1)]
    return shot(lawn + shade(P.get("body", (Z, Z))[1][0], -11 + P.get("body", (Z, Z))[1][2], 34, 62) + D.items(m, P) + list(extra), yaw, pitch, sc, cx, cy, W, H, hz=hz, sky=SKY, soil=soil, ss=1)
def _pic(a):
    who, which, k, t, cam = a
    if (who, k) not in _S:
        import importlib
        M = importlib.import_module(f"quad_{who}"); g = M.rig(); _S[who, k] = (M, g, *M.show(g, k, "life"))
    M, g, old, new, life = _S[who, k]; c = (old if which == "old" else new)[k]; P = c.at(t)
    if which == "new" and life and not c.face: P = wear(g.m, P, life.at(t))
    ex = c.props(g.m, P, t) if getattr(c, "props", None) else (); return np.asarray(picture(g.m, P, c.travel(t % c.sec) + (t // c.sec) * (c.travel(c.sec) - c.travel(0)), extra=ex, **cam))
def shoot(who, k, cams, seconds, which=("old", "new"), fps=20, procs=4):
    """rows: which · columns: cams. -> list of rows of pictures, for each moment"""
    from multiprocessing import Pool
    n = round(seconds * fps); jobs = [(who, w, k, i / fps, c) for i in range(n) for w in which for c in cams]
    with Pool(procs) as p: q = p.map(_pic, jobs, chunksize=8)
    s = len(which) * len(cams); return [[q[i * s + a * len(cams):i * s + (a + 1) * len(cams)] for a in range(len(which))] for i in range(n)]
def put_together(rows, labels=(), top=""):
    from PIL import Image, ImageDraw
    im = Image.fromarray(np.concatenate([np.concatenate(r_, 1) for r_ in rows], 0)); d = ImageDraw.Draw(im); y = 0
    for r_, l in zip(rows, labels):
        w = d.textlength(l, font=D.F(18)); d.rectangle((0, y, w + 16, y + 28), fill=(24, 24, 27)); d.text((8, y + 4), l, font=D.F(18), fill=(240, 238, 230)); y += r_[0].shape[0]
    return im
def film(who, k, path, cams, seconds, labels=("Antes", "Ahora"), which=("old", "new"), q=60):
    """old above, new below, 20 pictures a second as they pass in the game"""
    fr = [put_together(r_, labels) for r_ in shoot(who, k, cams, seconds, which)]; fr[0].save(path, save_all=True, append_images=fr[1:], duration=50, loop=0, quality=q, method=2); return fr
def strip(fr, path, pick, cols=4, width=640):
    """a sheet of moments of a film, to look at one by one"""
    from PIL import Image, ImageDraw
    fs = [fr[i] for i in pick]; h = width * fs[0].height // fs[0].width; o = Image.new("RGB", (width * cols, h * -(-len(fs) // cols)))
    for j, (i, f) in enumerate(zip(pick, fs)): g = f.resize((width, h), Image.LANCZOS); ImageDraw.Draw(g).text((width - 60, 4), f"{i / 20:.2f}", font=D.F(18), fill=(20, 20, 20)); o.paste(g, (j % cols * width, j // cols * h))
    o.save(path)
if __name__ == "__main__":
    # python quad.py film <animal> <clip> ...   -> sheets/quad_<animal>_<clip>.webp, before and after, from the side and three quarters
    import sys, os, importlib
    _, who, *ks = sys.argv[1:]; M = importlib.import_module(f"quad_{who}")
    new = dict(zip(("which", "labels"), (("new",), ("Nuevo",))))          # a clip the pack never had stands alone
    for k in ks: film(who, k, f"{os.path.dirname(os.path.abspath(__file__))}/sheets/quad_{who}_{k}.webp", getattr(M, "CAMS", {}).get(k, (M.SIDE, M.THREE)), M.SECONDS[k], **(new if k in getattr(M, "FRESH", ()) else {})); print(who, k)
