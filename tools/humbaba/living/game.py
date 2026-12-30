"""Humbaba's moves as files of the game. python3 game.py [phase ...] -> models/game/phase<n>/ (the layout tools/looks_to_zoo.py reads):
humbaba_phase<n>.geo.json, .animation.json, .entity.json, qol_humbaba_phase<n>_a.png and .moves.json: for each move its seconds, the warning, every blow (tick, place, size, power) and where a held victim is at every tick.
One picture is one tick (20 a second), so a script can count. All moves begin and end in the same stance but for the falls and what is hung. Read back and measured at every tick; never opened in the game"""
import importlib.util as iu, json, sys, math
from moves import *
import attacks as A, bedrock as K, phases as PH, engine as E, ends as N
OUT = HERE / "models" / "game"; SCALE = 1.55                         # 62 units are 6 blocks: the game counts 16 to a block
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
        g, im = K.geometry(name, S, B); d = g["minecraft:geometry"][0]["description"]; d.update(visible_bounds_width=26, visible_bounds_height=22, visible_bounds_offset=[0, 6, 0]); return g, im
def clip(G, frames, loop):
    """frames: bone -> (R, t) or (R, t, stretch along its own y). Only the keys that are needed"""
    F = frames + frames[:1] if loop else frames; n = len(F); T = [i / 20 for i in range(n)]; out = {}
    for b in G.names:
        p, c = G.par[b], G.piv[b]; last = np.zeros(3); R_, X, Y = [], [], []
        for W in F:
            if b not in W: W = {**W, b: W[p] if p else (np.eye(3), np.zeros(3))}
            R, t = W[b][:2]; Rp, tp = W[p][:2] if p else (np.eye(3), np.zeros(3)); last = K.near(Rp.T @ R, last); R_.append(last); X.append(Rp.T @ (R @ c + t - tp) - c); y = W[b][2] if len(W[b]) > 2 else 1.0; Y.append((1.0, y, 1.0) if np.isscalar(y) else y)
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
def readback(G, an, frames):
    """how far any pivot, or a point ten units from it, is from the drawing, at every tick; reads only the keys"""
    worst = (0, "", 0)
    for i, W0 in enumerate(frames):
        W = {}
        for b in G.names:
            g = an["bones"].get(b, {}); a = value(g.get("rotation"), i / 20, (0, 0, 0)); R = K._turn(a); x = value(g.get("position"), i / 20, (0, 0, 0)); c = G.piv[b] * (-1, 1, 1); Rp, tp = W[G.par[b]] if G.par[b] else (np.eye(3), np.zeros(3)); Rb = Rp @ R; W[b] = (Rb, Rp @ (c + x) + tp - Rb @ c)
            if not G.q[b] or b not in W0: continue
            R0, t0 = W0[b][:2]
            for d in ((0, 0, 0), (0, -8, 0), (6, 0, 0)):
                p = G.piv[b] + V(*d); e = float(np.linalg.norm((Rb @ (p * (-1, 1, 1)) + W[b][1]) * (-1, 1, 1) - (R0 @ p + t0)))
                if e > worst[0]: worst = (round(e, 2), b, i)
    return worst
# ---- what each phase can do
MOVES = {0: (), 1: ("idle", "walk", "long_swipe", "overhead", "lunge", "frenzy", "skitter", "grab_high", "grab_low", "burst"), 2: ("idle", "walk", "long_swipe", "overhead", "lunge", "frenzy", "skitter", "grab_high", "grab_low"), 3: ("chain_cast",), 4: ("lord_walk", "blade_sweep", "chain_throw")}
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
            if b.endswith("_blade"): q = max(.01, 1 - i / 7) if i % 3 != 1 else .01; W[b] = (*W[G.par[b]][:2], (q, q, q)); continue
            src = b if b in B0 else G.par[b]
            if src is None: continue
            r, t = B0[src] if src in B0 else W[G.par[b]]
            if owner.get(b, -1) >= 0: l = owner[b]; D = R[l] @ R0[l].T; W[b] = (D @ r, D @ (t - X0[l]) + X[l])
            else: p = G.par[b]; W[b] = (W[p][0] @ B0[p][0].T @ r, W[p][0] @ B0[p][0].T @ (t - B0[p][1]) + W[p][1]) if p and p in B0 else (r, t)
        out.append(W)
    return out
def stilts(G, M):
    """pool and stilts as bones of their own under no one: they stand on the ground and stretch"""
    Sh = PH.Shade(M); [G.add(n, None, (0, 0, 0)) for n in dict.fromkeys(q.bone for q in Sh.B.quads)]; [G.q[q.bone].append(q) for q in Sh.B.quads]; return Sh
def shade_at(Sh, P, t):
    out = {}
    for n, (A_, p) in Sh.at(P, t).items(): L = float(np.linalg.norm(A_[:, 1])); R = A_ / np.maximum(np.linalg.norm(A_, axis=0), 1e-9); R[:, 2] = np.cross(R[:, 0], R[:, 1]); out[n] = (R, p, L)
    return out
def make(ph):
    M = E.cast(ph, True); M.phase = ph; stance(ph); name = f"humbaba_phase{ph}"; G = Rig(M); C, info = {}, {}
    def put(n, F, x, loop): C[n] = (F, loop); info[n] = dict(seconds=round(len(F) / 20, 2), loop=loop, warning=list(x.get("tell", (0, 0))), blows=[{k: h_[k] for k in ("frame", "at", "size", "power") if k in h_} | {"blocks": round(math.hypot(h_["at"][0], h_["at"][2]) * SCALE / 16, 1)} for h_ in x.get("hits", [])], **({"travel_blocks": round(float(x["travel"][-1]) * SCALE / 16, 1)} if "travel" in x and abs(float(np.ravel(x["travel"])[-1])) > 1 else {}))
    for a in MOVES[ph]:
        F, x = A.ALL[a](M); v = held(x, len(F)); road = [round(float(z) * SCALE / 16, 2) for z in x["travel"]]; loop = bool(x["loop"]); put("walk" if a == "lord_walk" else a, [p.bones() for p in F], x, loop)
        if abs(road[-1]) > .1: info["walk" if a == "lord_walk" else a]["road"] = road
        if v: info[a]["held"] = v
        if ph == 1 and a == "idle": pass
        print("  ", a, len(F), flush=True)
    if ph == 0:
        import gibbet as GB
        L = round(GB.LOOP * 20); put("idle", [GB.hung(M, i / 20, 0).bones() for i in range(L)], {}, True); put("wake", [GB.hung(M, i / 20, ease(i, 10, 70), V(0, 18, -90)).bones() for i in range(90)], {}, False)
        P = GB.post(); G.add("post", None, (0, 0, 0)); [G.q["post"].append(q) for q in P.quads]
    if ph == 3:
        Sh = stilts(G, M); F = PH.puppet(M); put("idle", [{**p.bones(), **shade_at(Sh, p, i / 20)} for i, p in enumerate(F)], {}, True); F, x = A.ALL["chain_cast"](M); C["chain_cast"] = ([{**p.bones(), **shade_at(Sh, p, i / 20)} for i, p in enumerate(F)], False)
    if ph == 4: put("idle", [p.bones() for p in PH.lord(M)], {}, True)
    if ph in (2, 3):
        B = C["idle"][0]; f = falling(G, M, B[0], B[1], 4.0, 1 if ph == 2 else 7, **({} if ph == 2 else dict(legs=False)))
        if ph == 3:                                                    # the stilts let go and sink into the pool, and the pool stays
            for i, W in enumerate(f): q = max(.01, 1 - i / 8); W.update({n: (v[0], v[1], v[2] * (q if n.startswith(("stilt", "wisp")) else 1)) for n, v in {k: B[0][k] for k in B[0] if k.startswith(("stilt", "wisp", "pool"))}.items()})
        put("fall_apart", f, {}, False)
    d = OUT / f"phase{ph}"; d.mkdir(parents=True, exist_ok=True); geo, im = G.geometry(name); from PIL import Image
    an = {f"animation.{name}.{k}": clip(G, F, l) for k, (F, l) in C.items()}
    for k, (F, l) in C.items(): w = readback(G, an[f"animation.{name}.{k}"], F); info[k]["off"] = w[0]; print(f"   {k:12s} {len(F) / 20:5.1f} s  {len(json.dumps(an[f'animation.{name}.{k}'], separators=(',', ':'))) / 1000:6.0f} KB  worst {w}", flush=True)
    an.setdefault(f"animation.{name}.walk", {"loop": True, "animation_length": 1.0, "bones": {}})                # who never walks still needs the name
    dump = lambda p, x: p.write_text(json.dumps(x, separators=(",", ":"))); dump(d / f"{name}.geo.json", geo); dump(d / f"{name}.animation.json", {"format_version": "1.8.0", "animations": an}); (d / f"{name}.moves.json").write_text(json.dumps(info)); Image.fromarray(im).save(d / f"qol_{name}_a.png", optimize=True)
    dump(d / f"{name}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{name}", "scripts": {"scale": str(SCALE)}}}})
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
    G = Rig(M); rng = np.random.default_rng(11); strip = {}; skin = {id(q) for q, k in zip(M.B.quads, D.flesh) if k}
    for b in list(G.names):
        f = [q for q in G.q[b] if id(q) in skin]
        if not f: continue
        G.q[b] = [q for q in G.q[b] if id(q) not in skin]; S = M.S[b]; ax = unit(S["tail"] - S["head"]); C = np.array([q.o + (q.eu + q.ev) / 2 for q in f]); c = C - C.mean(0); x = unit(np.cross(ax, V(.3, 1, .2))); y = np.cross(ax, x); n = 1 if len(f) < 12 else 2 if len(f) < 34 else 3 if len(f) < 90 else 5; k = np.floor((np.arctan2(c @ y, c @ x) / (2 * math.pi) + .5) * n * .9999).astype(int)
        for j in range(n):
            g = [q for q, z in zip(f, k) if z == j]
            if not g: continue
            m_ = C[k == j].mean(0); out_ = m_ - C.mean(0); out_ = out_ - ax * (out_ @ ax); out_ = unit(out_) if np.linalg.norm(out_) > .2 else x; low = C[k == j][np.argmin(C[k == j] @ ax)]; nb = f"flesh_{b}" + "abcde"[j]; G.add(nb, b, low); G.q[nb] = g; r = next((N.FLAY[z] for z in sorted(N.FLAY, key=len, reverse=True) if b.startswith(z)), 1.2); strip[nb] = (b, out_, ax, r + rng.uniform(0, .7), rng.uniform(.8, 1.25), rng.uniform(-1, 1, 3))
    out = []
    for i in range(round(seconds * 20)):
        P = F[min(i, len(F) - 1)]; W = dict(P.bones()); t = i / 20
        for nb, (b, o_, ax, t0, sp, w) in strip.items():
            R, T = W[b]; u = max(0.0, t - t0) * sp; c = G.piv[nb]; p = R @ c + T
            if u <= 0: W[nb] = (R, T); continue
            peel = ease(u, 0, .7); fly = max(0.0, u - .35); ow, aw = R @ o_, R @ ax; hinge = unit(np.cross(aw, ow)); Q = spin(hinge, -(35 * peel + 95 * ease(u, .3, 1.5))) @ spin(V(0, 1, 0), 120 * w[0] * ease(u, .4, 2.0)); d = ow * (4.5 * peel + 5 * fly) + V(7 * w[1] * fly + 3 * math.sin(3 * u + 6 * w[2]) * fly, 34 * fly * fly + 9 * fly, 9 * fly + 5 * w[2] * fly); k = max(.01, 1 - ease(u, .8, 1.75)); Rn = Q @ R; W[nb] = (Rn, p + d - Rn @ c, (k, k, k))
        out.append(W)
    return G, out
def last():
    """the end: `dying` (flesh streams off, he sees his hands) and `erased` (bones only; eight sheets, each with more of him gone, s1 to s8)"""
    import fight, engine; from PIL import Image
    M = E.cast(4, True); M0 = E.cast(0, True); stance(4); D = N.Death(M, M0); idle = PH.lord(M); F = fight.dying(M, idle[0], 150); S0 = quads_of(D.sk, D.when); eye = quads_of(D.eye); G, W = flay(M, D, F, 7.0); [G.q[q.bone].append(q) for q in S0 + eye]
    save("humbaba_dying", G, {"idle": (W, False)}, {"idle": dict(seconds=7.0, loop=False, note="then the entity changes to humbaba_erased; the hilt drops at 9.0 s")})
    G = Rig(M, True); [G.q[q.bone].append(q) for q in S0]; pose = F[-1].bones(); hold = [p.bones() for p in F[-12:]]; hold = hold + hold[::-1]; sheets = []
    for k, e in enumerate((-1, .10, .24, .38, .53, .68, .82, .94)):
        full = {id(q): q.tex for q in S0}
        for q in S0: T = q.tex.copy(); T[q.src <= e] = np.nan; rim = (q.src > e) & (q.src < e + .02) & ~np.isnan(T[..., 0]); T[rim] = (214, 214, 226); q.tex = T if e > 0 else q.tex
        for n in G.q: G.q[n] = [q for q in S0 if q.bone == n]
        for q in eye: G.q["head"].append(q)
        sheets.append(G.geometry("humbaba_erased")[1])
        for q in S0: q.tex = full[id(q)]
    save("humbaba_erased", G, {"idle": (hold, True)}, {"idle": dict(seconds=1.2, loop=True, note="one sheet every 7 ticks, s1 to s8; the eye stays .9 s longer")}, sheets)
def save(name, G, C, info, sheets=None):
    d = OUT / name.split("_", 1)[1]; d.mkdir(parents=True, exist_ok=True); from PIL import Image
    if sheets is None: geo, im = G.geometry(name); sheets = [im]
    else: geo, _ = G.geometry(name)
    an = {f"animation.{name}.{k}": clip(G, F, l) for k, (F, l) in C.items()}; an.setdefault(f"animation.{name}.walk", {"loop": True, "animation_length": 1.0, "bones": {}}); dump = lambda p, x: p.write_text(json.dumps(x, separators=(",", ":"))); dump(d / f"{name}.geo.json", geo); dump(d / f"{name}.animation.json", {"format_version": "1.8.0", "animations": an}); (d / f"{name}.moves.json").write_text(json.dumps(info)); [Image.fromarray(im).save(d / f"qol_{name}_{'a' if len(sheets) == 1 else f's{i + 1}'}.png", optimize=True) for i, im in enumerate(sheets)]
    dump(d / f"{name}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{name}", "scripts": {"scale": str(SCALE)}}}}); print(name, "faces", sum(map(len, G.q.values())), "bones", len(G.names), "sheets", len(sheets), sheets[0].shape[:2], "| animations", round((d / f"{name}.animation.json").stat().st_size / 1000), "KB", flush=True); return an
if __name__ == "__main__":
    for a in sys.argv[1:] or "01234e": last() if a == "e" else make(int(a))
