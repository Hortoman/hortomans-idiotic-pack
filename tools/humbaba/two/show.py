"""Pictures of the new bodies in the moves of the real fight. python3 show.py sheet 1|2|3|4|0 [...]"""
import sys, pickle, math
from pathlib import Path
import numpy as np
L = Path(__file__).resolve().parents[1] / "living"; sys.path[:0] = [str(L), str(L.parents[1] / "ik"), str(L.parent / "phase1")]
from moves import *
from mesh import Quad, Body, seen
import phases as PH, attacks as A, gaits as GT
import os; _L = Path(__file__).resolve().parent / "light"; AT = Path(os.environ.get("AT", _L if _L.exists() else "/tmp/humbaba2"))
def load(ph):
    """the old skeleton in the new skin"""
    M = Humbaba(paint=False, phase=ph); Q = []
    for o, eu, ev, n, b, t, two in pickle.load(open(AT / f"{ph}.pkl", "rb")): q = Quad(); q.o, q.eu, q.ev, q.n, q.bone, q.two, q.f, q.res = o, eu, ev, n, b, two, None, 6; t = t.astype(np.float32); t[t[..., 0] < 0] = np.nan; q.tex = t; Q.append(q)
    f = AT / f"{ph}.hung"
    for n, b, p, L_ in (pickle.load(open(f, "rb")) if f.exists() else ()): M.S.add(n, b, p, p + V(0, -L_, 0)); M.B.chains.append([n])
    M.S.loose = {c[0] for c in M.B.chains if c[0][:5] == "blood"}; M.B.quads = Q; return M
def still(M):
    ph = M.phase
    if ph == 0: import gibbet as G; P = G.hung(M, 0., 0, None); return P[0] if isinstance(P, (list, tuple)) else P
    if ph < 3: return PH.stand(M, 5)[0]
    F = (GT.idle3 if ph == 3 else GT.idle4)(M)[0]; return F[10]
SKY = (62, 60, 66)
def shots(M, P, views, more=()): return [scene(M.B.quads, P.bones(), y, p, sc, W, H, at, sky=SKY, more=more) for y, p, sc, W, H, at in views]
def sheet(ph):
    from PIL import Image
    M = load(ph); P = still(M); hd = P.at("head", h(0, -2.5, -5)); more = ()
    if ph == 3: Sh = PH.Shade(M); more = [(Sh.B.quads, Sh.at(P, .6))]
    a = (0, 31, -2) if ph else (0, P.at("chest", M.S["chest"]["head"])[1], 0); v = shots(M, P, [(y, p, 11.5, 900, 860, a) for y, p in ((180, 4), (145, 6), (325, 8))] + [(158, 2, 25, 900, 860, hd)], more); stance(ph); Image.fromarray(np.vstack((np.hstack(v[:2]), np.hstack(v[2:])))).save(f"/home/claude/w/s{ph}.png")
# ---- faces nobody ever sees, whatever he does
def poses(M):
    ph = M.phase
    if ph == 0: return [still(M)]
    import basics as BA, chains as CH
    F = {1: (A.idle, A.long_swipe, A.lunge, GT.roar), 2: (A.idle, A.overhead, A.frenzy, GT.roar), 3: (GT.idle3, GT.flail, GT.roar), 4: (GT.idle4, A.blade_sweep, GT.cleave, GT.roar)}[ph]; out = []
    for f in F: P = f(M)[0]; out += [P[len(P) // 3], P[len(P) // 2]] if f not in (A.idle, GT.idle3, GT.idle4) else [P[0]]
    return out
_J = None
def _see(k): M, T, V_ = _J; return seen(M.B.quads, [T[k[0]]], [V_[k[1]]], 7.5, 720)
def cull(ph, least=5, most=2500):
    global _J; import multiprocessing as mp; M = load(ph); T = [p.bones() for p in poses(M)]; V_ = [(y, p) for y in range(0, 360, 45) for p in (4, -28)] + [(y, 38) for y in range(20, 380, 90)]; _J = (M, T, V_); n = len(M.B.quads)
    with mp.get_context("fork").Pool(2) as p: best = np.max(p.map(_see, [(i, j) for i in range(len(T)) for j in range(len(V_))], 2), 0)
    if len(best) > most: least = max(least, min(34, int(np.sort(best)[-most])))                 # still too many: what shows least goes, never more than half a square unit
    print('   least seen', least); keep = best >= least; raw = pickle.load(open(AT / f"{ph}.pkl", "rb")); pickle.dump([r for r, k in zip(raw, keep) if k], open(AT / f"{ph}.pkl", "wb")); print("body", ph, n, "->", int(keep.sum()), "faces", sum(r[5].shape[0] * r[5].shape[1] for r, k in zip(raw, keep) if k), "texels", len(M.S.b), "bones", flush=True)
# ---- film
CLIPS = {1: ((A.idle, 40, 150), (A.long_swipe, 84, 145)), 2: ((GT.hunt, 44, 130), (A.lunge, 70, 140)), 3: ((GT.idle3, 60, 155), (GT.flail, 60, 150)), 4: ((GT.idle4, 44, 165), (GT.cleave, 80, 150))}
NAMES = {1: "1  Starved: the mask of bowels", 2: "2  Flayed: half the mask torn off", 3: "3  Held up by the shadow: the bare skull", 4: "4  Whole: grown into the mask"}
def _frame(i):
    from PIL import Image
    a, out = _F[i]; Image.fromarray(scene(**a)).save(out)
def film(out="/home/claude/w/humbaba2.mp4", W=800, H=740):
    global _F; import subprocess, multiprocessing as mp; from PIL import Image, ImageDraw, ImageFont
    D = Path("/tmp/film2"); D.mkdir(exist_ok=True); [f.unlink() for f in D.glob("*")]; _F, cap = [], []; f_ = ImageFont.truetype("DejaVuSans-Bold.ttf", 22)
    for ph, cl in CLIPS.items():
        M = load(ph); Sh = PH.Shade(M) if ph == 3 else None
        for f, n, y in cl:
            P = f(M)[0]; stance(ph); R = P[:n]
            for i, p in enumerate(R):
                c = p.at("hips", M.S["hips"]["head"]); _F.append((dict(quads=M.B.quads, bones=p.bones(), yaw=y + 14 * math.sin(i / 40), pitch=7, sc=8.9, W=W, H=H, at=(c[0], 34, c[2] - 6), floor=tiles(0), more=[(Sh.B.quads, Sh.at(p, i / 20))] if Sh else (), sky=(58, 56, 62)), str(D / f"r{len(_F):04d}.png"))); cap.append(NAMES[ph])
    print(len(_F), "pictures", flush=True)
    with mp.get_context("fork").Pool(2) as pool: pool.map(_frame, range(len(_F)), 4)
    for i, c in enumerate(cap): im = Image.open(D / f"r{i:04d}.png"); d = ImageDraw.Draw(im); d.text((17, 15), c, font=f_, fill=(0, 0, 0)); d.text((16, 14), c, font=f_, fill=(240, 232, 220)); im.save(D / f"o{i:04d}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", str(D / "o%04d.png"), "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
if __name__ == "__main__":
    w, *n = sys.argv[1:]
    if w == "film": film()
    else: [dict(sheet=sheet, cull=cull)[w](int(a)) for a in n]
