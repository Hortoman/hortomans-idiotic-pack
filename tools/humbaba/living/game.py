"""Humbaba's moves as files of the game. python3 game.py [phase ...] -> models/game/phase<n>/ (the layout tools/looks_to_zoo.py reads):
humbaba_phase<n>.geo.json, .animation.json, .entity.json, qol_humbaba_phase<n>_a.png and .moves.json: for each move its seconds, the warning, every blow (tick, place, size, power) and where a held victim is at every tick.
One picture is one tick (20 a second), so a script can count. All moves begin and end in the same stance but for the falls and what is hung. Read back and measured at every tick; never opened in the game"""
import importlib.util as iu, json, os, sys, math
from moves import *
import attacks as A, bedrock as K, phases as PH, engine as E, ends as N, chains as CH, gaits as GT, changes as CG, basics as BA, strings as SG, prowl as PW, marionette as MA, turns as TU, curve as CV, fling as FL, limbs as LB
K.SQUEEZE = .84; OUT = HERE / "models" / os.environ.get("GAME", "game"); SCALE = 1.55                         # 62 units are 6 blocks: the game counts 16 to a block
FINE = ("hips", "spine", "chest", "clav", "upper", "mid", "fore", "hand", "thigh", "shin", "meta", "foot", "neck", "head", "jaw", "heel", "stilt")
def tol(b): return (.35, .05) if b.startswith(FINE) else (1.3, .10)     # degrees and units a key may be off; loose for ropes and fingers
class Rig:
    """bones in file order: name -> (parent, pivot, quads)"""
    def __init__(s, M, bare=False): s.M = M; s.names, s.par, s.piv, s.q = [], {}, {}, {}; [s.add(n, M.S[n]["par"], M.S[n]["head"]) for n in M.S.names()]; [s.q[q.bone].append(q) for q in ([] if bare else M.B.quads)]
    def add(s, n, par, piv): s.names.append(n); s.par[n], s.piv[n], s.q[n] = par, V(*piv), []
    def geometry(s, name):
        class S_: pass
        S = S_(); S.names = lambda: s.names; S_.__getitem__ = lambda _, n: dict(par=s.par[n], head=s.piv[n]); B = S_(); B.quads = []
        for n in s.names:
            for q in s.q[n]: q.bone = n; B.quads.append(q)
        g, im = K.geometry(name, S, B); d = g["minecraft:geometry"][0]["description"]; d.update(visible_bounds_width=26, visible_bounds_height=22, visible_bounds_offset=[0, 6, 0]); name.endswith(("phase0", "phase1")) and d.update(visible_bounds_height=60, visible_bounds_offset=[0, 14, 0]); return g, im          # these two are seen on the top of the post
def clip(G, frames, loop):
    """frames: bone -> (R, t) or (R, t, stretch along its own y). Only the keys that are needed"""
    F = frames + frames[:1] if loop else frames; n = len(F); T = [i / 20 for i in range(n)]; out = {}
    full = {b for b in G.names if G.q[b]}
    for b in list(full):
        while b: full.add(b); b = G.par[b]
    for b in G.names:
        if b not in full: continue                                       # carries nothing, moves nothing
        p, c = G.par[b], G.piv[b]; last = np.zeros(3); R_, X, Y = [], [], []
        for W in F:
            if b not in W: W = {**W, b: W[p] if p else (np.eye(3), np.zeros(3))}
            R, t = W[b][:2]; Rp, tp = W[p][:2] if p else (np.eye(3), np.zeros(3)); last = K.near(Rp.T @ R, last); R_.append(last); X.append(Rp.T @ (R @ c + t - tp) - c); y = W[b][2] if len(W[b]) > 2 else 1.0; Y.append(((1.0, y, 1.0) if y > 2e-3 else (0, 0, 0)) if np.isscalar(y) else y)
        if loop: R_[-1] = R_[0] + 360 * np.round((R_[-1] - R_[0]) / 360) if np.abs((R_[-1] - R_[0] + 180) % 360 - 180).max() < 1 else R_[-1]
        g, (a, x) = {}, tol(b); num = lambda v: [round(float(q), 2) + 0.0 for q in v]
        for what, D, e in (("rotation", np.array(R_) * (-1, -1, 1), a), ("position", np.array(X) * (-1, 1, 1), x), ("scale", np.array(Y, float), .012)):
            if np.abs(D - (1 if what == "scale" else 0)).max() < e: continue
            g[what] = num(D[0]) if np.abs(D - D[0]).max() < e else {f"{T[k]:.2f}": num(D[k]) for k in K.thin(D, e)}
        if g: out[b] = g
    return {"loop": True if loop else "hold_on_last_frame", "animation_length": round(T[-1], 2), "bones": out}
def value(ch, t, rest):
    if ch is None: return np.array(rest, float)
    if isinstance(ch, list): return np.array(ch, float)
    k = sorted((float(a), v) for a, v in ch.items()); ts = [a for a, _ in k]; return np.array([np.interp(t, ts, [v[i] for _, v in k]) for i in range(3)])
LOOSE_KEYS = ()
def readback(G, an, frames):
    """how far any pivot, or a point ten units from it, is from the drawing, at every tick; reads only the keys"""
    worst = (0, "", 0)
    for i, W0 in enumerate(frames):
        W = {}
        for b in G.names:
            g = an["bones"].get(b, {}); a = value(g.get("rotation"), i / 20, (0, 0, 0)); R = K._turn(a); x = value(g.get("position"), i / 20, (0, 0, 0)); c = G.piv[b] * (-1, 1, 1); Rp, tp = W[G.par[b]] if G.par[b] else (np.eye(3), np.zeros(3)); Rb = Rp @ R; W[b] = (Rb, Rp @ (c + x) + tp - Rb @ c)
            if not G.q[b] or b not in W0 or b.startswith(LOOSE_KEYS): continue
            R0, t0 = W0[b][:2]
            for d in ((0, 0, 0), (0, -8, 0), (6, 0, 0)):
                p = G.piv[b] + V(*d); e = float(np.linalg.norm((Rb @ (p * (-1, 1, 1)) + W[b][1]) * (-1, 1, 1) - (R0 @ p + t0)))
                if e > worst[0]: worst = (round(e, 2), b, i)
    return worst
# ---- what each phase can do
BASIC = ("long_swipe", "overhead", "lunge", "frenzy", "skitter", "grab_high", "grab_low")
def moves_of(ph):
    """name in the game -> the function that draws it. Every body: idle, walk, stagger, roar. 1 and 2: seven attacks. 3 and 4: the sword, its chain, and the grab that hangs on it (three outcomes)"""
    b = {n: A.ALL[n] for n in BASIC}; c = {"chain_grab": lambda M: CH.chain_grab(M, "high"), "chain_grab_low": lambda M: CH.chain_grab(M, "low"), "chain_miss": lambda M: CH.chain_grab(M, "miss")}; e = dict(stagger=GT.stagger, roar=GT.roar, pant=GT.pant)
    b1, b3, b4 = BA.BASIC[1], BA.BASIC[3], BA.BASIC[4]; L = lambda f, at, k: lambda M: BA.late(f(M), at, k)          # the late ones begin exactly like the others
    return {0: {}, 1: dict(idle=LB.idle_dead, walk=LB.drag, skid=LB.skid, **b1, **b, overhead_late=L(A.overhead, 34, 13), lunge_late=L(A.lunge, 29, 12), **e, burst=A.burst, run=PW.lope, fling=FL.fling, **TU.TURNS, **SG.STRINGS[1]), 2: dict(idle=LB.idle_dead, walk=LB.drag, skid=LB.skid, run=GT.hunt, fling=FL.fling, **TU.TURNS, **SG.STRINGS[2], **b1, **b, overhead_late=L(A.overhead, 34, 13), lunge_late=L(A.lunge, 29, 12), **e),
        3: dict(idle=GT.idle3, walk=GT.hauled, run=MA.scuttle, **MA.STRINGS3, **b3, flail=GT.flail, drop=GT.drop, **c, **e), 4: dict(idle=LB.idle_dead, walk=LB.drag, skid=LB.skid, run=PW.prowl, **TU.TURNS, **SG.STRINGS[4], **b4, blade_sweep=A.blade_sweep, cleave=GT.cleave, cleave_late=L(GT.cleave, 34, 13), pounce_late=L(BA.pounce, 27, 12), whirl=GT.whirl, **c, **e, rise=CG.risen)}[ph]
LOOSE = ("away", "seg", "thr", "stilt", "pool", "wisp")
def held(x, n):
    """where the victim's feet are and how he is turned, tick by tick: x, y, z in blocks before him at size SCALE, and yaw"""
    out = []
    for i in range(n):
        W = [b for q, b in x["more"](i) if "man" in b] if "more" in x else []
        if not W: return None
        R, t = W[0]["man"]; p = R @ V(0, 0, 0) + t; f = R @ V(0, 0, -1); out.append([round(float(v), 2) for v in (p * SCALE / 16)] + [round(math.degrees(math.atan2(f[0], -f[2])))])
    return out
def falling(G, M, B, before, seconds, seed, **k):
    """whole bones let go: the solids of ends.Fall as bones of the game. A rib that leaves its chest becomes a bone of its own"""
    mine = set(M.S.names()); B, before = ({n: v[:2] for n, v in x.items() if n in mine} for x in (B, before)); F = N.Fall(M, B, seed, before, **k); lab, names = N.fragments(M); mb = M.mesh.bone; bn = M.mesh.names; Q = M.B.quads; owner = {}
    for j, b in enumerate(bn):
        k_ = mb == j
        if not k_.any(): continue
        L, c = np.unique(lab[k_], return_counts=True); main = int(L[np.argmax(c)]); owner[b] = main
        for l in L:
            if l == main or l < 0: continue
            nb = f"{b}_{names[l].replace('.', '_')}"; nb in G.q or G.add(nb, b, M.S[b]["head"]); owner[nb] = int(l); move = [Q[i] for i in np.nonzero(k_ & (lab == l))[0]]; ids = {id(q) for q in move}; G.q[b] = [q for q in G.q[b] if id(q) not in ids]; G.q[nb] = move
    glow = {id(q) for q, z in zip(Q, M.mesh.kind) if z == 2}; lit_ = [(b, [q for q in G.q[b] if id(q) in glow]) for b in list(G.names)]; lit_ = [(b, f) for b, f in lit_ if f]                   # the blade of light: a bone apart, so that it can go out
    for b, f in lit_: G.add(f"{b}_blade", b, np.mean([q.o for q in f], 0)); G.q[f"{b}_blade"] = f; G.q[b] = [q for q in G.q[b] if id(q) not in glow]
    X0, R0 = F.frame(0); B0 = F.B0; out = []
    for i in range(round(seconds * 20)):
        X, R = F.frame(i / 20); W = {}
        for b in G.names:
            if b.startswith(LOOSE): continue
            if b.endswith("_blade"): q = max(.01, 1 - i / 7) if i % 3 != 1 else .01; W[b] = (*W[G.par[b]][:2], (q, q, q)); continue
            src = b if b in B0 else G.par[b]
            if src is None: continue
            r, t = B0[src] if src in B0 else W[G.par[b]]
            if owner.get(b, -1) >= 0: l = owner[b]; D = R[l] @ R0[l].T; W[b] = (D @ r, D @ (t - X0[l]) + X[l])
            else: p = G.par[b]; W[b] = (W[p][0] @ B0[p][0].T @ r, W[p][0] @ B0[p][0].T @ (t - B0[p][1]) + W[p][1]) if p and p in B0 else (r, t)
        out.append(W)
    G.owner = owner; return out
def stilts(G, M):
    """pool and stilts as bones of their own under no one: they stand on the ground and stretch"""
    Sh = PH.Shade(M); [G.add(n, None, (0, 0, 0)) for n in dict.fromkeys(q.bone for q in Sh.B.quads)]; [G.q[q.bone].append(q) for q in Sh.B.quads]; return Sh
def stretched(T):
    out = {}
    for n, (A_, p) in T.items(): L = float(np.linalg.norm(A_[:, 1])); R = A_ / np.maximum(np.linalg.norm(A_, axis=0), 1e-9); R[:, 2] = np.cross(R[:, 0], R[:, 1]); out[n] = (R, p, L)
    return out
JOINTS = ("head", "snout", "neck", "chest", "hips", "shR", "elR", "wrR", "tipR", "shL", "elL", "wrL", "tipL", "knR", "hoR", "toR", "knL", "hoL", "toL", "grip", "point")
def joints(M, P, t=0.0):
    """where the joints are, in blocks; x as in the drawing (his right is -x), y up, his front is -z. The fight script measures blows and hits against them"""
    S = M.S; P.need("footL"); P.need("footR"); at = lambda b: P.at(b, S[b]["head"]); f = lambda q: np.mean([P.tail(g[-1]) for g in M.B.hands[q].fingers], 0)
    w = [P.at("head", h(0, -1.5, -2)), P.at("head", h(0, -7, -11)), at("neck1"), P.at("chest", (S["chest"]["head"] + S["chest"]["tail"]) / 2), at("hips"), at("upperR"), at("foreR"), at("handR"), f("R"), at("upperL"), at("foreL"), at("handL"), f("L"), at("shinR"), at("metaR"), P.at("footR", S["footR"]["head"] + (0, -1.4, -5)), at("shinL"), at("metaL"), P.at("footL", S["footL"]["head"] + (0, -1.4, -5))]
    if "sword" in S.b: u = unit(S["sword"]["tail"] - S["sword"]["head"]); w += [at("sword"), P.at("sword", S["sword"]["head"] + u * 34 + unit(M.B.hands["R"].along) * 3)]
    else: w += [w[7], w[8]]
    return [[round(float(v) * SCALE / 16, 2) for v in (q[0], q[1], q[2] - t)] for q in w]
def of_blocks(q):
    """what real blocks will be: the logs and the stone foot. Rope, nails, hilt and chain stay"""
    from gibbet import AXIS, BLOCK, TALL
    m = q.o + (q.eu + q.ev) / 2; flat_ = max(abs(m[0]), abs(m[2] - AXIS)); side = abs(flat_ - BLOCK / 2) < .06 and max(np.abs(q.n)) > .99; return bool(side or m[1] > TALL * BLOCK - .3 and abs(q.n[1]) > .99 and flat_ < 5.5 or m[1] < 14)
LIMB = {"jaw": ((0, 1, .6),), "trunk": ((3, 4, .95),), "R": ((6, 7, .40), (7, 8, .50)), "L": ((10, 11, .40), (11, 12, .50)), "blade": ((19, 20, .42),), "footL": ((16, 17, .4), (17, 18, .5))}
def strikes(ph, a, J, x):
    """for each blow: from which tick to which it bites, with which limb, and how hard. A limb bites while its end moves fast, round the picture of the hit"""
    out = []; T = [np.array(j) for j in J]
    for h_ in x.get("hits", ()):
        f, q = h_["frame"], h_.get("tip", "R"); q = q if q in LIMB else "R"; e = LIMB[q][-1][1]; v = [0.0] + [float(np.linalg.norm(T[i][e] - T[i - 1][e])) for i in range(1, len(T))]; f = max(range(max(1, f - 8, round(f * .6)), min(len(v), f + 3)), key=lambda i: v[i]); a_, b_ = f, f
        while a_ > 1 and f - a_ < 4 and v[a_ - 1] > .34 * v[f]: a_ -= 1
        while b_ < len(v) - 1 and b_ - f < 4 and v[b_ + 1] > .30 * v[f]: b_ += 1
        while x.get('behind') and q != 'footL' and b_ < len(v) - 1 and b_ - f < 11 and v[b_ + 1] > .16 * v[f]: b_ += 1          # it comes all the way round
        if h_.get("thrust"): b_ = min(len(v) - 1, max(b_, h_["frame"] + 3))          # a stab is dangerous until it is all the way out, also when it hardly moves any more
        y_ = lambda i: float(T[i][e][1])
        while b_ < len(v) - 1 and b_ - f < 8 and y_(b_) > .9 and y_(b_ + 1) < y_(b_) - .25: b_ += 1          # what falls is dangerous until it lies on the floor
        out.append(dict(a=a_, b=b_, limb=q, power=h_["power"], fast=round(v[f], 2)))
    return out
def shade_at(Sh, P, t):
    out = {}
    for n, (A_, p) in Sh.at(P, t).items(): L = float(np.linalg.norm(A_[:, 1])); R = A_ / np.maximum(np.linalg.norm(A_, axis=0), 1e-9); R[:, 2] = np.cross(R[:, 0], R[:, 1]); out[n] = (R, p, L)
    return out
def pieces(ph, M, C, info, J, X, poses):
    """a grab is cut where its luck is decided: one beginning, and an end each for held, killed, missed. The game cannot jump into the middle of a clip"""
    def cut(new, src, a, b=None, hurry=0):
        """hurry: the pictures before `a` are not thrown away but run through in so many ticks, so that the clip still begins where he stands"""
        W, l = C[src]; b = b or len(W); I = [round(i * a / hurry) for i in range(hurry)] + list(range(a, b)); pick = lambda z: [z[i] for i in I]; C[new] = (pick(W), False); y = {k: v for k, v in info[src].items() if k not in ("strikes",)}; y["seconds"] = round(len(I) / 20, 2)
        if "held" in y: y["held"] = pick(y["held"])
        for k in ("events", "blows"):
            if k in y: y[k] = [{**e, "frame": e["frame"] - a + hurry} for e in y[k] if a <= e["frame"] < b]
        if any(P is not None for P in (X[src].get("men") or [])[a:b]):
            import limbs_kill as LK; feet, pc = LK.player_clip(pick(X[src]["men"]), pick(X[src]["travel"]), new)
            if "held" in y: y["held"] = feet; y["victim"] = 1; VICTIM[f"{ph}_{new}"] = pc
        if y.get("open"): y["open"] = [max(0, y["open"][0] - a + hurry), y["open"][1] - a + hurry]
        info[new] = y; J[new] = pick(J[src]); full = strikes(ph, src, J[src], X[src]); y["strikes"] = [{**q, "a": max(0, q["a"] - a + hurry), "b": min(len(I), q["b"] - a + hurry)} for q in full if q["b"] >= a and q["a"] < b]
    def let_go(new, src, at, n):
        """from the middle of a move that found nobody back to the common stance: bent, empty hands, slowly up"""
        from fight import mixed
        A_, B_ = poses[src][at], poses["idle"][0]; F = []
        for i in range(n): P = mixed(M, A_, B_, mj(i, 9, n - 1)); F.append(P)
        F = M.finish(F, False); extra = {k: v for k, v in C[src][0][at].items() if k == "away" or k.startswith("seg")}; W = [{**p.bones(), **({"away": (np.eye(3), np.zeros(3), 1e-3)} if ph > 2 else {}), **({"pool": (np.eye(3), np.zeros(3), 1e-3)} if ph == 4 else {})} for p in F]
        if ph == 3: W = [{**w, **shade_at(CG.SHADE, p, i / 20)} for i, (w, p) in enumerate(zip(W, F))]
        C[new] = (W, False); J[new] = [joints(M, p) for p in F]; info[new] = dict(seconds=round(n / 20, 2), loop=False, open=[4, n - 10])
    def maw(a):
        """not lifted off but bitten off: the clip of the bites, and at the third one the head stays in his mouth"""
        import limbs_kill as LK; F, x = poses["grab_high"], X["grab_high"]; b_ = [e["frame"] for e in x["events"] if e["what"] == "bite"]; t_ = next(e["frame"] for e in x["events"] if e["what"] == "thrown"); off = b_[2]; men = LK.headless(M, F, x["men"], off, t_ + 4); feet, pc = LK.player_clip(men[a:], x["travel"][a:], "maw"); VICTIM[f"{ph}_grab_maw"] = pc
        info["grab_maw"] = {**{k: v for k, v in info["grab_bites"].items() if k not in ("events", "held")}, "same": "grab_bites", "victim": 1, "held": feet, "events": [dict(frame=b_[0] - a, what="bite", power=1), dict(frame=b_[1] - a, what="crack"), dict(frame=off - a, what="head_off"), dict(frame=b_[3] - a, what="chew"), dict(frame=t_ - a, what="body_dropped"), dict(frame=t_ + 4 - a, what="spat"), dict(frame=t_ + 17 - a, what="head_dropped")]}
    if ph in (1, 2):
        g = 50; cut("grab", "grab_high", 20, g, 6); cut("grab_now", "grab_high", 26, g, 5); cut("grab_bites", "grab_high", g - 1); cut("grab_head", "grab_low", g - 1); maw(g - 1); let_go("grab_empty", "grab_high", g - 1, 46); [z.pop(k) for z in (C, info, J) for k in ("grab_high", "grab_low")]
    if ph > 2:
        from chains import ways
        W = ways(ph); r_, g = W.rel, W.got; cut("chain", "chain_grab", 25, g, 6); cut("chain_held", "chain_grab", g - 1); cut("chain_head", "chain_grab_low", g - 1); cut("chain_floor", "chain_miss", g - 1);          # cut where the sword arrives, not where it leaves: until then you can still step aside
        [z.pop(k) for z in (C, info, J) for k in ("chain_grab", "chain_grab_low", "chain_miss")]
KEEP_TIME = ("grab", "fling", "chain", "whirl", "burst", "rise", "roar", "pant", "idle", "walk", "run", "turn", "skid", "seize", "snap")          # the script counts ticks in these
HEAVY = ("overhead", "lunge", "slam", "cleave", "pounce", "frenzy", "flail", "yank", "drop")
def quicker(F, x, a, wind=None, after=.62):
    """the same poses in less time: warning and recovery hurry, the blow itself keeps its speed. Returns poses and x as if it had been drawn so"""
    even = .72 if a in ("pant", "roar") else None; sling = [e["frame"] for e in x.get("events", ()) if e.get("what") == "sling"] if a == "fling" else None
    if x["loop"] or a.startswith(KEEP_TIME) and not (even or sling) or not (x.get("hits") or even or sling): return F, x
    n = len(F); fast = np.full(n, after); H_ = [h_["frame"] for h_ in x["hits"]] if not (even or sling) else sling or [0]; wind = wind or (.74 if a.endswith("_late") else .56 if a.startswith(HEAVY) or sling else .47); fast[:H_[0]] = max(wind, min(1.0, ((13 if a.startswith(HEAVY) or sling else 9) - 6) / max(1, H_[0] - 7)))          # never less than half a second before a heavy one: that is what an eye needs
    for f in H_: fast[max(0, f - 7):f + 5] = 1.0
    if even: fast[:] = even
    fast[:2] = fast[-3:] = 1.0; at = np.r_[0, np.cumsum(gaussian_filter1d(fast, 1.5, mode="nearest"))[:-1]]; m = int(round(at[-1])) + 1; at *= (m - 1) / at[-1]; idx = np.interp(np.arange(m), at, np.arange(n)); new = lambda f: int(round(float(np.interp(f, np.arange(n), at)))); src = [int(round(i)) for i in idx]
    from fight import mixed
    def pose(u): i = int(u); w = u - i; return F[i] if w < .02 or i + 1 >= n else held_world(M_, mixed(M_, F[i], F[i + 1], w), F[i], F[i + 1], w)
    G_ = [pose(u) for u in idx]; y = dict(x); y["travel"] = np.interp(idx, np.arange(n), x["travel"]); y["hits"] = [{**h_, "frame": new(h_["frame"])} for h_ in x["hits"]]; y["frames"] = m; y["seconds"] = round(m / 20, 2)
    for k in ("events", "tells"):
        if x.get(k) and isinstance(x[k][0], dict): y[k] = [{**e, "frame": new(e["frame"])} for e in x[k]]
        elif x.get(k): y[k] = [new(e) if np.isscalar(e) else [new(z) for z in e] for e in x[k]]
    for k in ("tell", "open", "links"):
        if x.get(k): y[k] = type(x[k])(new(f) for f in x[k])
    for k in ("more", "plus", "shades"):
        if k in x: y[k] = (lambda fn: lambda i: fn(src[i]))(x[k])
    return G_, y
def held_world(M, P, A_, B_, w):
    """the sword is where it is in the world, whoever holds it: in the skeleton it hangs on the right hand, and that may be gone"""
    for b in M.S.names():
        if (b == "sword" or b.startswith("link")) and b in A_.R and b in B_.R: P.R[b] = between(A_.R[b], B_.R[b], w); P.H[b] = A_.H[b] * (1 - w) + B_.H[b] * w
    return P
M_ = None
VICTIM = {}                                                                # "<body>_<move>": what happens to the caught player, as an animation of his own model
def keep_victims():
    f = OUT / "victims.json"; old = json.loads(f.read_text()) if f.exists() else {}; old.update(VICTIM); f.write_text(json.dumps(old, separators=(",", ":")))
def from_stance(M, F, x, a, S0):
    """every move of the whole bodies begins and ends in the stance with the hand on the floor (limbs.idle_dead), not upright: first and last pictures melt into it"""
    if a == "rise": n = len(F); F = list(F); return [*F[:n - 18], *[__import__("fight").mixed(M, F[i], S0, mj(i, n - 18, n - 1)) for i in range(n - 18, n)]]
    if x["loop"] or a in ("skid", "burst") or M.phase == 3: return F
    from fight import mixed
    n = len(F); F = list(F); T = x["travel"]; at = lambda z: moved_z(S0, z)
    if x.get("frm", "H") == "H": k = 10; F[:k] = [mixed(M, at(T[i]), F[i], mj(i, 0, k)) for i in range(k)]
    if x.get("to", "H") == "H" and not a.startswith(("grab", "chain")): k = 14; F[n - k:] = [mixed(M, F[i], at(T[i]), mj(i, n - k, n - 1)) for i in range(n - k, n)]
    return F
def moved_z(P, z):
    if abs(z) < .01: return P
    Q = Pose(P.S); Q.R, Q.H = dict(P.R), {k: v + V(0, 0, z) for k, v in P.H.items()}; Q.jaw = getattr(P, "jaw", (0, 0)); return Q
def reach_of(J, S, road):
    """per blow: how near and how far, in blocks before him, it meets what stands straight ahead (measured from where he is at that tick), and how far he has gone himself by then"""
    out = []
    for s in S:
        near, far = 99, 0
        for i in range(s["a"], min(len(J), s["b"] + 1)):
            for a, b, r in LIMB[s["limb"]]:
                p, q = np.array(J[i][a]), np.array(J[i][b])
                for u in np.linspace(0, 1, 7):
                    c = p + (q - p) * u
                    if abs(c[0]) < 1.1 + r and c[1] < 2.6 + r and c[2] < 0: near, far = min(near, -c[2] - r), max(far, -c[2] + r)
        out.append([round(max(0, near), 1), round(far, 1), round(-road[min(len(road) - 1, s["a"])], 1)] if far else [0, 0, 0])
    return out
def make(ph):
    global M_
    M = E.cast(ph, True); M.phase = ph; stance(ph); name = f"humbaba_phase{ph}"; G = Rig(M); C, info = {}, {}
    def put(n, F, x, loop): C[n] = (F, loop); info[n] = dict(seconds=round(len(F) / 20, 2), loop=loop, warning=list(x.get("tell", (0, 0))), blows=[{k: h_[k] for k in ("frame", "at", "size", "power") if k in h_} | {"blocks": round(math.hypot(h_["at"][0], h_["at"][2]) * SCALE / 16, 1)} for h_ in x.get("hits", [])], **({"travel_blocks": round(float(x["travel"][-1]) * SCALE / 16, 1)} if "travel" in x and abs(float(np.ravel(x["travel"])[-1])) > 1 else {}))
    _put = put
    def put(n, F, x, loop): _put(n, F, x, loop); x.get("events") and info[n].__setitem__("events", [{k: e[k] for k in ("frame", "what", "at", "bone", "power", "to_blocks") if k in e} for e in x["events"]])
    if ph > 2:                                                       # the long chain (and in phase 4 the pool he climbs out of): one bone hides them all in every move that does not use them
        G.add("away", None, (0, 0, 0)); [G.add(f"seg{k}", "away", (0, 0, 0)) for k in range(CH.NSEG)]; [G.q[q.bone].append(q) for q in CH.chain_quads()]
    if ph == 3: Sh = CG.SHADE = stilts(G, M); CG.threads(G)
    if ph == 4: G.add("pool", "away", (0, 0, 0)); [G.q["pool"].append(q) for q in PH.Shade(E.cast(3, True)).B.quads if q.bone == "pool"]; stance(4)
    if ph in (1, 2): M.dung = FL.lump(M); G.add("dung", "handR", M.dung[1]); G.q["dung"] += M.dung[0].quads
    HIDE, SHOW = (np.eye(3), np.zeros(3), 1e-3), (np.eye(3), np.zeros(3))
    poses, J, info_x = {}, {}, {}; mv_ = moves_of(ph); import limbs_kill as LK; mv_.update(LK.cuts(0) if ph == 4 else {})
    for a, fn in mv_.items():
        M_ = M; F, x = quicker(*fn(M), a); S0 = F[0] if a == "idle" else S0; F = from_stance(M, F, x, a, S0); F = LB.decent(M, F, a, 0) if ph == 4 and "plus" not in x else F; poses[a] = F; v = x.get("feet") or held(x, len(F)); x.get("player") and VICTIM.__setitem__(f"{ph}_{a}", x["player"]); road = [round(float(z) * SCALE / 16, 2) for z in x["travel"]]; W = [p.bones() for p in F]
        if ph == 3: W = [{**w, **(stretched(x["shades"](i)) if "shades" in x else shade_at(Sh, p, i / 20))} for i, (w, p) in enumerate(zip(W, F))]
        J[a] = [joints(M, p, t) for p, t in zip(F, x["travel"])]; info_x[a] = x
        if "plus" in x: W = [{**w, "away": SHOW, **{b: (w[b][0], w[b][1], z[2]) if b == "link1" else z for b, z in x["plus"](i).items() if b == "link1" or not b.startswith("link")}} for i, w in enumerate(W)]
        if a == "rise": W = [{**w, "away": SHOW, "pool": CG.pool_at(i, len(W)), **{f"seg{k}": HIDE for k in range(CH.NSEG)}} for i, w in enumerate(W)]
        if "plus" in x and ph == 4: W = [{**w, "pool": HIDE} for w in W]
        if abs(road[-1]) > .1: W = [{n: (v[0], v[1] - V(0, 0, t), *v[2:]) if not (G.par.get(n) == "away") else v for n, v in w.items()} for w, t in zip(W, x["travel"])]          # on the spot: the script moves the mob along `road`
        if "dung" in x: W = [{**w, "dung": (w["handR"][0], w["handR"][1], FL.held_lump(i, M))} for i, w in enumerate(W)]
        put(a, W, x, bool(x["loop"]))
        for k in ("events", "coats", "open", "speed", "links", "tells", "behind", "frm", "to", "turns"):
            if x.get(k): info[a][k] = x[k] if k != "events" else [{z: e[z] for z in ("frame", "what", "at", "bone", "power", "to_blocks") if z in e} for e in x[k]]
        if x["loop"] and x.get("speed"): info[a]["blocks_a_second"] = round(x["speed"] * SCALE / 16, 2)
        if abs(road[-1]) > .1: info[a]["road"] = road
        if v: info[a]["held"] = v
        if x.get("player"): info[a]["victim"] = 1
        print("  ", a, len(F), flush=True)
    if ph == 0:
        import gibbet as GB
        L = round(GB.LOOP * 20); put("idle", [GB.hung(M, i / 20, 0).bones() for i in range(L)], {}, True); EY = GB.Eye(M); G.add("eye", "head", EY.c); G.q["eye"] = list(EY.B.quads); import pole as PO; hs, hx = PO.rise(M)
        def lit(P, o): B = P.bones(); R, t = EY.at(P, PO.EYE, 1.0)["eyeR"]; B["eye"] = (R, t, max(1e-3, o)); return B
        put("wake", [lit(P, ease(i, 4, 10)) for i, P in enumerate(hs)], hx, False); C["idle"] = ([lit(GB.hung(M, i / 20, 0), 0) for i in range(L)], True)
        P = GB.post(); G.add("post", None, (0, 0, 0)); [G.q["post"].append(q) for q in P.quads if not of_blocks(q)]
    if ph == 1: import pole as PO; bf, bt, bx = PO.descend(M, PO.rise(E.cast(0, True))[0][PO.N_RISE - 1], S0); stance(1); J["break_free"] = [joints(M, p) for p in bf]; put("break_free", [p.bones() for p in bf], bx, False); info["break_free"]["road"] = [round(float(z) * SCALE / 16, 2) for z in bt]
    if ph == 2: f, _, sw = CG.opened(E.cast(1, True), M); stance(2); J["opened"] = [joints(M, p) for p in f]; from fight import mixed; f = list(f); k_ = len(f); f[k_ - 14:] = [mixed(M, f[i], S0, mj(i, k_ - 14, k_ - 1)) for i in range(k_ - 14, k_)]; J["opened"] = [joints(M, p) for p in f]; put("opened", [p.bones() for p in f], {}, False); info["opened"]["note"] = f"takes over from burst of phase 1 at picture {sw}; the skin is humbaba_skin"
    if ph in (2, 3):
        B = C["idle"][0]; f = falling(G, M, B[0], B[1], 4.0, 1 if ph == 2 else 7, **({} if ph == 2 else dict(legs=False)))
        if ph == 3:                                                    # the stilts let go and sink into the pool, and the pool stays
            for i, W in enumerate(f): q = max(.01, 1 - i / 8); W.update({n: (v[0], v[1], v[2] * (q if n.startswith(("stilt", "wisp")) else 1)) for n, v in {k: B[0][k] for k in B[0] if k.startswith(("stilt", "wisp", "pool"))}.items()})
        put("fall_apart", f, {}, False); L = {k: v for k, v in f[-1].items() if k != "pool"}
        if ph == 2: M3 = E.cast(3, True); put("sink", CG.handed(L, G, M3), {}, False); stance(2)
        else: put("sink", [{**w, "pool": f[-1]["pool"], "away": SHOW, **{f"seg{k}": HIDE for k in range(CH.NSEG)}} for w in CG.fetched(L, G)], {}, False)
        if ph == 3:
            M2 = E.cast(2, True); M2.phase = 2; stance(2); G2 = Rig(M2); I2 = moves_of(2)["idle"](M2)[0]; f2 = falling(G2, M2, I2[0].bones(), I2[1].bones(), 4.0, 1)[-1]; stance(3)
            put("gather", [{**w, **{f"seg{k}": HIDE for k in range(CH.NSEG)}} for w in CG.gathered(M2, M, Sh, G, G.owner, poses["idle"], pile=(f2, G2))], {}, False)
    if ph > 2:
        for n, (F, l) in C.items(): [W.setdefault("away", HIDE) for W in F]
        if ph == 3: [W.setdefault(f"thr{k}", HIDE) for F, l in C.values() for W in F if len(W["away"]) < 3 for k in range(CG.THREADS)]
    if ph in (1, 2):
        for n, (F, l) in C.items(): [W.__setitem__("dung", (*W["handR"][:2], 1e-3)) for W in F if n != "fling" and "handR" in W]
    pieces(ph, M, C, info, J, info_x, poses)
    d = OUT / f"phase{ph}"; d.mkdir(parents=True, exist_ok=True); geo, im = G.geometry(name); from PIL import Image
    an = {f"animation.{name}.{k}": clip(G, F, l) for k, (F, l) in C.items()}
    if ph in CV.W0:                                                  # the bends of the run, as one small layer (curve.py)
        for way, w0 in CV.W0[ph].items():
            two = []; CV.BANK = 1.0 if way == "run" else .5
            for s in (1, -1):
                CV.CURVE = s * w0; F, _ = moves_of(ph)[way](M); W = [p.bones() for p in F]; [w.setdefault("away", HIDE) for w in W if ph > 2]; [w.__setitem__("dung", (*w["handR"][:2], 1e-3)) for w in W if ph < 3]; two.append(clip(G, W, True))
            CV.CURVE = 0.0; an[f"animation.{name}.lean_{way}"] = CV.half_difference(*two, an[f"animation.{name}.{way}"], len(W)); info[way]["lean"] = w0
    for k, (F, l) in C.items(): w = readback(G, an[f"animation.{name}.{k}"], F); info[k]["off"] = w[0]; print(f"   {k:12s} {len(F) / 20:5.1f} s  {len(json.dumps(an[f'animation.{name}.{k}'], separators=(',', ':'))) / 1000:6.0f} KB  worst {w}", flush=True)
    an.setdefault(f"animation.{name}.walk", {"loop": True, "animation_length": 1.0, "bones": {}})                # who never walks still needs the name
    dump = lambda p, x: p.write_text(json.dumps(x, separators=(",", ":"))); dump(d / f"{name}.geo.json", geo); dump(d / f"{name}.animation.json", {"format_version": "1.8.0", "animations": an}); [info[a].__setitem__("strikes", strikes(ph, a, J[a], info_x[a])) for a in J if a in info_x]; [v.__setitem__("reach", reach_of(J[a], v["strikes"], v.get("road") or [0] * 999)) for a, v in info.items() if v.get("strikes") and a in J]; (d / f"{name}.moves.json").write_text(json.dumps(info)); (d / f"{name}.joints.json").write_text(json.dumps(J)); Image.fromarray(im).save(d / f"qol_{name}_a.png", optimize=True)
    if ph == 4:
        for j, T in enumerate(CG.tar_sheets(M)):                         # the coats of the climb
            keep = [q.tex for q in M.B.quads]
            for q, o, a_ in zip(M.B.quads, M.mesh.off, M.mesh.ni * M.mesh.nj): z = T[o:o + a_].reshape(q.tex.shape).copy(); z[np.isnan(q.tex[..., 0])] = np.nan; q.tex = z
            Image.fromarray(G.geometry(name)[1]).save(d / f"qol_{name}_t{j + 1}.png", optimize=True); [setattr(q, "tex", t_) for q, t_ in zip(M.B.quads, keep)]
    keep_victims(); dump(d / f"{name}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{name}", "scripts": {"scale": str(SCALE)}}}})
    print(name, "faces", sum(map(len, G.q.values())), "bones", len(G.names), "sheet", im.shape[1], "x", im.shape[0], "| animations", round((d / f"{name}.animation.json").stat().st_size / 1000), "KB", flush=True)
def quads_of(m, keep=None):
    """a Mesh of engine.py back into faces"""
    from mesh import Quad
    out = []
    for i in range(len(m.o)):
        q = Quad(); q.o, q.eu, q.ev, q.n, q.bone, q.two, q.res = V(*m.o[i]), V(*m.eu[i]), V(*m.ev[i]), V(*m.n[i]), m.names[m.bone[i]], bool(m.two[i]), 3; a, b = int(m.ni[i]), int(m.nj[i]); T = np.asarray(m.tex[m.off[i]:m.off[i] + a * b], float).reshape(a, b, 4); q.tex = T[..., :3].copy(); q.tex[T[..., 3] < .5] = np.nan; q.src = None if keep is None else keep[m.off[i]:m.off[i] + a * b].reshape(a, b); out.append(q)
    return out
def flay(M, D, F, seconds):
    """the flesh as strips, each a bone of its own on the bone it covered. It lets go at the end that lies outward, stands away, curls and is drawn up, smaller and smaller, as if somebody wanted it"""
    G = Rig(M); rng = np.random.default_rng(11); strip = {}; skin = {id(q) for q, k in zip(M.B.quads, D.flesh) if k and q.bone != "sword" and not q.bone.startswith("link")}
    for b in list(G.names):
        f = [q for q in G.q[b] if id(q) in skin]
        if not f: continue
        G.q[b] = [q for q in G.q[b] if id(q) not in skin]; S = M.S[b]; ax = unit(S["tail"] - S["head"]); C = np.array([q.o + (q.eu + q.ev) / 2 for q in f]); c = C - C.mean(0); x = unit(np.cross(ax, V(.3, 1, .2))); y = np.cross(ax, x); n = 1 if len(f) < 12 else 2 if len(f) < 34 else 3 if len(f) < 90 else 5; k = np.floor((np.arctan2(c @ y, c @ x) / (2 * math.pi) + .5) * n * .9999).astype(int)
        for j in range(n):
            g = [q for q, z in zip(f, k) if z == j]
            if not g: continue
            m_ = C[k == j].mean(0); out_ = m_ - C.mean(0); out_ = out_ - ax * (out_ @ ax); out_ = unit(out_) if np.linalg.norm(out_) > .2 else x; low = C[k == j][np.argmin(C[k == j] @ ax)]; nb = f"flesh_{b}" + "abcde"[j]; G.add(nb, b, low); G.q[nb] = g; r = next((N.FLAY[z] for z in sorted(N.FLAY, key=len, reverse=True) if b.startswith(z)), 1.2); strip[nb] = (b, out_, ax, r * .02 + rng.uniform(0, .05), rng.uniform(3.4, 4.6), rng.uniform(-1, 1, 3))
    out = []
    for i in range(round(seconds * 20)):
        P = F[min(i, len(F) - 1)]; W = dict(P.bones()); t = (i - CG.BOLT) / 20
        for nb, (b, o_, ax, t0, sp, w) in strip.items():
            R, T = W[b]; u = max(0.0, t - t0) * sp; c = G.piv[nb]; p = R @ c + T
            if u <= 0: W[nb] = (R, T); continue
            peel = 1 - math.exp(-6 * max(0.0, u)); fly = max(0.0, u - .2); ow, aw = R @ o_, R @ ax; hinge = unit(np.cross(aw, ow)); Q = spin(hinge, -(35 * peel + 95 * ease(u, .3, 1.5))) @ spin(V(0, 1, 0), 120 * w[0] * ease(u, .4, 2.0)); d = ow * (4.5 * peel + 5 * fly) + V(7 * w[1] * fly + 3 * math.sin(3 * u + 6 * w[2]) * fly, 34 * fly * fly + 9 * fly, 9 * fly + 5 * w[2] * fly); k = max(.01, 1 - ease(u, .8, 1.75)); Rn = Q @ R; W[nb] = (Rn, p + d - Rn @ c, (k, k, k))
        out.append(W)
    return G, out
def last():
    """the end: `dying` (flesh streams off, the blade goes out, he sees his hands), `erased` (bones only, nine sheets s1 to s9, each with more of him gone; the hilt falls, then the eye) and `remains` (hilt and eye on the ground: two things to pick up)"""
    M = E.cast(4, True); M0 = E.cast(0, True); M.phase = 4; stance(4); D = N.Death(M, M0); first = GT.idle4(M)[0][0]; when = CG.crumbling(M, D.sk); tb = np.array([str(b) for b in D.sk.names])[D.sk.bone[D.sk.texel_rest()[1]]]; late = lambda k, q: float(np.quantile(when[k], q)); hand_ = np.array([b == "handR" or b[0] in "ft" and b[1:2].isdigit() and b[-1] == "R" for b in tb]); skull_ = tb == "head"; n = CG.STILL; F_ = CG.dying(M, first, n + 80); F = F_[:n]; S0 = quads_of(D.sk, when); X = CG.Remains(M, M0, F_[n:], late(hand_, .75), late(skull_, .8))
    G, W = flay(M, D, F, n / 20); [G.q[q.bone].append(q) for q in S0]; lit = {id(q) for q, z in zip(M.B.quads, M.mesh.kind) if z == 2 and q.bone == "sword"}; blade = [q for q in G.q["sword"] if id(q) in lit]; G.q["sword"] = [q for q in G.q["sword"] if id(q) not in lit]; G.add("blade", "sword", M.S["sword"]["head"]); G.q["blade"] = blade; G.add("eye", "head", X.eye.c); G.q["eye"] = list(X.eye.q); OUTB = CG.BOLT + 6
    for i, w in enumerate(W): k = 1.0 if i < OUTB - 14 else (.92 if i % 5 else .3) if i < OUTB else max(1e-3, 1 - (i - OUTB) / 5) if i % 2 else 1e-3; w["blade"] = (*w["sword"][:2], (k, k, k)); w["eye"] = w["head"]
    import limbs_end as LE; G.par["sword"] = None; more, minfo, ends = LE.dying(M, G, n)
    save("humbaba_dying", G, {"idle": (W, False), **more}, {**minfo, "idle": dict(seconds=round(n / 20, 2), loop=False, events=[dict(frame=0, what="struck"), dict(frame=CG.BOLT, what="flesh_off"), dict(frame=CG.BOLT + 30, what="begs"), dict(frame=CG.BOLT + 62, what="begs")], note="then the entity changes to humbaba_erased")})
    G = Rig(M, True); hl = {id(q) for q in X.hilt}; lk = sorted({q.bone for q in X.links})
    for q in X.links: q.src = np.full(q.tex.shape[:2], .10 + .10 * (len(lk) - 1 - lk.index(q.bone)) / len(lk)) + np.random.default_rng(3).uniform(0, .03, q.tex.shape[:2])
    G.add("eye", None, X.eye.c); R_ = []; dusty = []; mid_ = np.array([D.sk.texel_rest()[0], ], float)[0]; names_ = tb
    for j in range(1, len(CG.SHEETS)):                                       # where the dust comes from, sheet by sheet
        k = np.nonzero((when > CG.SHEETS[j - 1]) & (when <= CG.SHEETS[j]))[0]; fr = X.FIRST + X.STEP * (j - 1); B_ = X.pose(fr); pick_ = np.random.default_rng(j).choice(k, 3) if len(k) else []
        dusty += [dict(frame=fr, what="dust", power=[round(float(v) * SCALE / 16, 2) for v in B_[names_[z]][0] @ mid_[z] + B_[names_[z]][1]]) for z in pick_]
    for i in range(X.n):
        w = dict(X.pose(i)); w["sword"] = X.hilt_at(i); w["eye"] = X.eye_at(i)[:2]; R_.append(w)
    sheets, all_ = [], S0 + X.links; full = {id(q): q.tex for q in all_}; [G.q[q.bone].append(q) for q in all_ + X.hilt]; G.q["eye"] = list(X.eye.q)
    for e in CG.SHEETS:
        for q in all_:
            T = full[id(q)].copy()
            if e > 0: T[q.src <= e] = np.nan; rim = (q.src > e) & (q.src < e + .02) & ~np.isnan(T[..., 0]); T[rim] = (214, 214, 226)
            q.tex = T
        sheets.append(G.geometry("humbaba_erased")[1])
    for q in all_: q.tex = full[id(q)]
    G.par["sword"] = None; more, minfo = LE.erased(M, M0, G, ends, late, tb, skull_)
    save("humbaba_erased", G, {"idle": (R_, False), **more}, {**minfo, "idle": dict(seconds=round(X.n / 20, 2), loop=False, coats=[dict(frame=0 if k == 0 else X.FIRST + X.STEP * (k - 1), coat=f"s{k + 1}") for k in range(len(sheets))], events=[dict(frame=X.drop_h, what="hilt_falls"), dict(frame=X.gone, what="only_the_eye"), dict(frame=X.drop_e, what="eye_falls"), dict(frame=2, what="begs")] + dusty, note="then humbaba_remains")}, sheets)
    G = Rig(M, True); G.names, G.par, G.piv, G.q = [], {}, {}, {}; G.add("hilt", None, X.hc); G.add("eye", None, X.eye.c); G.q["hilt"], G.q["eye"] = X.hilt, list(X.eye.q); H_, Ey = X.rest(); L = 200; look = [(0, (0, 0)), (34, (0, 0)), (38, (-34, 4)), (70, (-34, 4)), (73, (26, 10)), (96, (26, 10)), (99, (0, 26)), (132, (0, 26)), (136, (0, 0)), (L - 4, (0, 0))]; T = []; LK = flow(look, L, .7, loop=True)
    for i in range(L): a, b = LK[i]; R = ry(a) @ rx(b) @ Ey[0]; c = Ey[2]; T.append({"hilt": H_, "eye": (R, c - R @ X.eye.c)})
    pl = lambda p: [round(float(v) * SCALE / 16, 2) for v in p]; save("humbaba_remains", G, {"idle": (T, True)}, {"idle": dict(seconds=L / 20, loop=True, hilt_at=pl(H_[0] @ X.hc + H_[1]), eye_at=pl(Ey[2]), note="hilt and eye: one item each")})
    M1 = E.cast(1, True); stance(1); F, x = A.burst(M1); sk = CG.Skin(M1, F[x["swap"] - 1]); G = Rig(M1, True); G.names, G.par, G.piv, G.q = [], {}, {}, {}; [G.add(f"rag{i}", None, sk.c[i]) for i in range(sk.n)]; [G.q[q.bone].append(q) for q in sk.q]; save("humbaba_skin", G, {"idle": ([sk.at(i / 20 + .02) for i in range(48)], False)}, {"idle": dict(seconds=2.4, loop=False, note="spawned with phase 2, gone after 2.4 s")})
def save(name, G, C, info, sheets=None):
    d = OUT / name.split("_", 1)[1]; d.mkdir(parents=True, exist_ok=True); from PIL import Image
    if sheets is None: geo, im = G.geometry(name); sheets = [im]
    else: geo, _ = G.geometry(name)
    an = {f"animation.{name}.{k}": clip(G, F, l) for k, (F, l) in C.items()}; an.setdefault(f"animation.{name}.walk", {"loop": True, "animation_length": 1.0, "bones": {}}); dump = lambda p, x: p.write_text(json.dumps(x, separators=(",", ":"))); dump(d / f"{name}.geo.json", geo); dump(d / f"{name}.animation.json", {"format_version": "1.8.0", "animations": an}); (d / f"{name}.moves.json").write_text(json.dumps(info)); [Image.fromarray(im).save(d / f"qol_{name}_{'a' if len(sheets) == 1 else f's{i + 1}'}.png", optimize=True) for i, im in enumerate(sheets)]
    dump(d / f"{name}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{name}", "scripts": {"scale": str(SCALE)}}}}); print(name, "faces", sum(map(len, G.q.values())), "bones", len(G.names), "sheets", len(sheets), sheets[0].shape[:2], "| animations", round((d / f"{name}.animation.json").stat().st_size / 1000), "KB", flush=True); return an
if __name__ == "__main__":
    for a in sys.argv[1:] or "01234e": last() if a == "e" else make(int(a))
