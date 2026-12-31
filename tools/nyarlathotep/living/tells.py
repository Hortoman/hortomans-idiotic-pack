"""What does the player SEE before each blow? Not what the numbers say, but the outline of him from four blocks in front, picture by picture.
    warn   seconds between the first sign and the blow. A sign: a piece of outline as large as one and a half blocks that is new, or gone, compared with everything he does while idle (under .5 is too quick on a phone; heavy blows want .7 and more)
    twin   the attack he can be mistaken for: the most alike outline just before the blow, and how alike (1 the same). Over .80 and another answer needed: change one of the two
    open   seconds in which he can be struck afterwards, and that as a share of the move
python3 tells.py 1|2|3|4|heir -> /tmp/tells_<n>.png (each attack at its last moment of warning) and the table"""
import json
from moves import *
from mesh import look
from PIL import Image, ImageDraw
CAM = look(180, -6)
def mask(M, T, far, n=150):
    if not hasattr(M, "_q"): Q = [q for q in M.B.quads if q.bone != "sun" and np.linalg.norm(np.cross(q.eu, q.ev)) > 1.2]; nm = sorted({q.bone for q in Q}); M._q = nm, np.array([nm.index(q.bone) for q in Q]), np.array([(q.o, q.o + q.eu, q.o + q.eu + q.ev, q.o + q.ev) for q in Q])      # the fan never tells anything
    nm, ix, C = M._q; R = np.array([CAM @ T[b][0] for b in nm])[ix]; t = np.array([CAM @ T[b][1] for b in nm])[ix]; p = np.einsum("nij,nkj->nki", R, C) + t[:, None]; s = (1 + p[..., 2:] / 260) * n / far; xy = np.stack((n / 2 + p[..., 0] * s[..., 0], n * .93 - p[..., 1] * s[..., 0]), -1).round().astype(int); im = Image.new("1", (n, n)); d = ImageDraw.Draw(im)      # what comes nearer grows
    for c in xy.reshape(-1, 8).tolist(): d.polygon(c, fill=1)
    return np.asarray(im)
like = lambda a, b: float((a & b).sum() / max(1, (a | b).sum()))
if __name__ == "__main__":
    ph = sys.argv[1]; ph = int(ph) if ph.isdigit() else ph; M = body_of(ph); mv = moves_of(ph); far = {1: 150, 2: 170, 3: 230, 4: 330}.get(ph, 150); I = [mask(M, p.bones(), far) for p in mv["idle"](M)[0][::15]]; rows = {}
    for k, f in mv.items():
        P, x = f(M); first = min([h[0] for h in x.get("hits") or []] + (x.get("throws") if isinstance(x.get("throws"), list) else []) + [a for a, _ in x.get("sheds", [])] + x.get("heaves", []) + [999])
        if first == 999 or k in ("birth", "rage", "death", "given"): continue
        E = [(i, mask(M, P[i].bones(), far)) for i in range(0, first + 1, 2)]; U, N_ = np.any(I, 0), np.all(I, 0); seen_ = next((i for i, m in E if ((m & ~U).sum() + (N_ & ~m).sum()) * (far / 150) ** 2 > 380), first); last = E[max(0, len(E) - 4)][1]; o = x.get("open", (0, 0)); rows[k] = dict(warn=(first - seen_) / 30, open=(o[1] - o[0]) / 30, n=len(P) / 30, im=last, hits=len(x.get("hits") or []))
    print(f"{'':9}warn  open  share  twin"); ks = list(rows)
    for k in ks:
        r = rows[k]; t = sorted(((like(r["im"], rows[j]["im"]), j) for j in ks if j != k), reverse=True)[0]; bad = " ".join(w for w, c in (("SHORT", r["warn"] < .5), ("TWIN", t[0] > .80), ("NO REST", r["open"] < .5 and k != "roar")) if c); print(f"{k:9}{r['warn']:.2f}  {r['open']:.2f}  {r['open'] / r['n']:.2f}   {t[1]} {t[0]:.2f}  {bad}")
    n = 6; im = Image.new("L", (n * 160, (len(ks) + n - 1) // n * 172), 60); d = ImageDraw.Draw(im); [(im.paste(Image.fromarray((rows[k]["im"] * 200).astype(np.uint8)), (i % n * 160, i // n * 172 + 14)), d.text((i % n * 160 + 4, i // n * 172), k, fill=255)) for i, k in enumerate(ks)]; im.save(f"/tmp/tells_{ph}.png")
