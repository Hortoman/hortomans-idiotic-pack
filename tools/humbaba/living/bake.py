"""Humbaba with a third to a half of his faces: the heavy body of flesh.py is the sculpt, these wear its paint (../../ik/bake.py says how).
    from bake import low, lowM          M = lowM(1): as Humbaba(phase=1), but light, ready in a moment; low(1) is only its body
    python3 bake.py [phase ...]         bake again -> models/low_<phase>.npz. Needed whenever flesh.py changes the shape or the paint: a changed shape is noticed and said"""
import sys, io, json, hashlib, contextlib
from moves import *
import flesh, mesh
import importlib.util as iu
_s = iu.spec_from_file_location("ikbake", HERE.parents[1] / "ik" / "bake.py"); K = iu.module_from_spec(_s); _s.loader.exec_module(K)          # two files are called bake
FILE = lambda ph: HERE / "models" / f"low_{ph}.npz"
SKIN = ("hide", "flayed", "living", "skinned", "sinew"); BONE = ("goredbone", "deadbone", "oldbone"); SOLID = SKIN + BONE + ("bowelpaint", "raw", "gumpaint", "metal", "hornpaint", "dark", "<lambda>", "build")          # paints without tears in them
LIMBS = ("upper", "mid", "fore", "thigh", "shin", "meta", "heel")
def plan(H, ph, k=1.0):
    """which pieces become one, and how many sides and rings each may have. k: how coarse"""
    by = {}; F = []; [by.setdefault(p["bone"], []).append(p) for p in H.pieces if p["q"]]
    def go(ps, m, tol, **w):
        ps = [p for p in (ps if isinstance(ps, list) else [ps]) if p["live"] > 0 or len(ps) > 1]
        if ps: new = H.shell(ps, m, tol * k, **{**(dict(most_=1.1) if ph == 4 and ps[0]["name"] in SKIN else {}), **(dict(full=.72) if ps[0]["name"] in SOLID and w.pop("whole", True) else {}), **w}); [f.update(stray=.5 if ps[0]["name"] == "burstings" else .10) for f in new]; F.extend(new)
    same = lambda p: F.extend(dict(quad=q) for q, i in zip(p["q"], p["i"]) if H.live[i])
    parents = {H.S[b]["par"] for b in H.S.names()}
    for bone, ps in by.items():
        last = bone not in parents
        base = bone[:-1] if bone[-1] in "RL" else bone; skin = [p for p in ps if p["name"] in SKIN]; rest = [p for p in ps if p not in skin]; finger = base[0] in "ft" and len(base) in (2, 3) and base[-1] in "abc"
        big = max((p["area"] for p in skin), default=0)
        if base in LIMBS and skin:                                                                  # the roller across a joint stays its own piece, or the joint opens when it bends
            d = unit(H.S[bone]["tail"] - H.S[bone]["head"]); roll = [p for p in skin if p["name"] == "sinew" or p["area"] < .5 * big and p["axis"] is not None and abs(unit(p["axis"][-1] - p["axis"][0]) @ d) < .45]; go([p for p in skin if p not in roll], 5, .34, cap=(0, 0) if roll or ph != 4 else (1, 1)); [go(p, 5, .22, most=4, most_=.35, trim=.12) for p in roll]
        elif base == "clav" and skin: a = sorted(skin, key=lambda p: -p["area"]); go(a[:1] + a[2:], 5, .45); go(a[1], 4, .5, most=3)
        elif base in ("chest", "hips", "spine", "neck1", "neck2") and skin: go(skin, 7 if base == "chest" else 6, .42, cap=(1, 0) if ph == 4 and base == "chest" else (0, 0))
        elif base == "hand" and skin: go(skin, 6, .28)
        elif base == "foot" and skin: a = [p for p in skin if p["area"] > .6 * big]; go(a, 5, .3); [go(p, 4, .35, most=3) for p in skin if p not in a]
        elif finger: go(skin, 4, .11 / k, fit=0, trim=.12, part=.1)
        else: [go(p, 4, .3) for p in skin]
        for p in rest:
            n, A = p["name"], p["area"]
            if n in ("sheet", "eyepaint", "loose"): same(p)
            elif n == "bowelpaint": go(p, 5 if bone == "head" else 4, .22 if bone == "head" else .26 if bone[:4] == "cord" or bone[:3] == "gut" else .55, fit=.28 if bone == "head" else .45, least=.35 if bone == "head" else .12, open_end=last and bone[:3] in ("gut", "cor"), trim=.15 if last and bone != "head" else .3)
            elif n == "nail": go(p, 4 if finger else 3, .25, most=3 if finger else 2, fit=.1 if finger else .55)
            elif n in ("ivory", "oldtooth"): go(p, 4 if A > 5 else 3, .2, most=3 if A > 14 else 2, fit=1.0, trim=.08, res=5, tip=.22 if A > 14 else .40)
            elif n == "hornpaint": go(p, 4, .32)
            elif bone[:6] == "tongue": go(p, 4, .35)
            elif bone[:5] == "drool": go(p, 3, .3, most=2)
            elif bone[:4] == "link" and np.linalg.norm(p["axis"][-1] - p["axis"][0]) > .9 * np.linalg.norm(np.diff(p["axis"], axis=0), axis=1).sum(): go(p, 4, .4, most=2)
            elif n == "metal": go(p, 4 if A > 60 else 5, .3)
            elif n == "torn" and A < 25: go(p, 3, .4, most=2, full=.72)
            elif n == "dark" and A < 45: go(p, 4, .3, most=4, whole=False, trim=.05)
            elif n == "build" and bone in ("hips", "spine", "chest", "neck1") and A < 60: go(p, 3 if A < 30 else 4, .4, most=3, whole=False)
            elif n in BONE and bone == "head": go(p, 6 if A > 30 else 5, .22, fit=.1)
            elif n == "raw" and bone == "head": go(p, 4 if A < 60 else 5, .4, fit=0)                        # the skull stays out of the eye sockets
            else: go(p, 4 if A < 60 else 5, .4)
    return F
def mark_of(pieces):
    """a fingerprint of the shape: if it differs from the one in the file, the file is old"""
    d = hashlib.md5(); [d.update(np.round(p, 2).astype(np.float32).tobytes()) for p in pieces]; return f"{len(pieces)} pieces {d.hexdigest()[:12]}"
def bare(ph):
    """the skeleton, the chains and the hands without the skin; and the fingerprint"""
    seen_ = []; old = flesh.Flesh.face, flesh.Flesh.prune, mesh.Body.loft
    def loft(b, bone, pts, *a, **k): P = old[2](b, bone, pts, *a, **k); seen_.append(P); return P
    flesh.Flesh.face, flesh.Flesh.prune, mesh.Body.loft = (lambda *a, **k: None), (lambda b: 0), loft
    try:
        with contextlib.redirect_stdout(io.StringIO()): M = Humbaba(paint=False, phase=ph)
    finally: del flesh.Flesh.face, flesh.Flesh.prune; mesh.Body.loft = old[2]
    return M, mark_of(seen_)
def heavy(ph):
    here, flesh.HERE = flesh.HERE, Path("/nowhere")                                           # all faces, also those that slim.py once left out: new moves may show them
    try:
        with K.Tap() as tap: M = Humbaba(phase=ph)
    finally: flesh.HERE = here
    return M, tap.pieces, mark_of([p for p in tap.lofts])
VIEWS = [(y, 8) for y in range(0, 360, 30)] + [(a, -28) for a in range(15, 360, 60)] + [(a, 48) for a in range(45, 360, 90)]
MOVES = {1: ("long_swipe", "overhead", "lunge", "grab_high", "grab_low"), 2: ("long_swipe", "overhead", "lunge", "grab_high", "grab_low", "frenzy", "skitter"), 3: ("chain_cast",), 4: ("lord_walk", "blade_sweep", "chain_throw")}
def poses_of(M, ph, each=4):
    """the poses in which a face has its chance to be seen: standing, mouth wide open, and all he does in this phase"""
    import attacks, phases
    P = M.body(jaw=3); M.finish([P], False); out = [P.bones()]; O = M.body(jaw=34); M.finish([O], False); out.append(O.bones())
    if ph in (1, 2): w = walk(M)[0]; out += [w[i].bones() for i in range(5, len(w), 36)]
    if ph == 3: w = phases.puppet(M); out += [w[i].bones() for i in range(4, len(w), 16)]
    for a in MOVES.get(ph, ()): w = attacks.ALL[a](M)[0]; out += [w[int(len(w) * (i + .5) / each)].bones() for i in range(each)]
    return out
def make(ph, k=1.0, got=None, speck=20, step=1):
    M, pieces, mark = got or heavy(ph); H = K.Heavy_(pieces, M.B.quads); H.S = M.S; quads = H.paint(plan(H, ph, k)); [H.carve(quads, M.S[e]["head"], unit(M.S[e]["tail"] - M.S[e]["head"]), float(np.linalg.norm(M.S[e]["tail"] - M.S[e]["head"]))) for e in ("eyeR", "eyeL") if any(q.bone == e for q in quads)]; n = np.zeros(len(quads), int)
    if speck:
        for T in poses_of(M, ph)[::step]: n = np.maximum(n, mesh.seen(quads, [T], VIEWS[::step]))
        quads = [q for q, x in zip(quads, n) if x >= speck or q.bone[:3] == "eye"]
    global LAST; LAST = [(q.bone, H.pieces[H.of[id(q)]]["name"] if id(q) in H.of else "kept", H.of.get(id(q), -1)) for q in quads]
    return M, quads, mark
COARSE = {1: 1.53, 2: 1.33, 3: 1.05, 4: 1.15, 0: 1.0}                                                     # how far each phase could be pushed before it showed
def bake(ph):
    M, quads, mark = make(ph, COARSE.get(ph, .9)); K.save(FILE(ph), quads, mark); print("phase", ph, len(M.B.quads), "->", len(quads), "faces,", sum(bool(np.isnan(q.tex[..., 0]).any()) for q in quads), "with holes,", sum(q.tex.shape[0] * q.tex.shape[1] for q in quads), "texels,", round(FILE(ph).stat().st_size / 1e6, 2), "MB", flush=True); return M, quads
def lowM(ph=1):
    f = FILE(ph)
    if not f.exists(): bake(ph)
    M, mark = bare(ph); M.B.quads, old = K.load(f)
    if old != mark: print(f"low_{ph}: the heavy body has changed since this was baked ({old} -> {mark}); run bake.py {ph}")
    return M
def low(ph=1): return lowM(ph).B
if __name__ == "__main__": [bake(int(a)) for a in sys.argv[1:] or "12430"]
