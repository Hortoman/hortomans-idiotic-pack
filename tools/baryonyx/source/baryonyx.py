"""Baryonyx, king of the lakes: model, five coats, three shapes, young, and seven moves. A drawing, never opened in the game.
Uses the shared kit in tools/megafauna/source. Units: front is -z, 1 block is 16 units divided by SIZE_ x 2.
    uv run --with pillow --with numpy python baryonyx.py          -> ../pictures/baryonyx.webp
Bedrock files: bedrock.py"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "megafauna" / "source"))
from kit import *
import kit
# paint: scales, horn, and texels that are holes ------------------------------------------------------------------------
class Paint:
    """a paint with its own density: `res` texels for each unit"""
    def __init__(s, f, res): s.f, s.res = f, res
    def __call__(s, *p): return s.f(*p)
def faces(c):
    a, s, f, cache = c; q = getattr(f, "res", 1)
    if not cache:
        for ax in range(3):
            i, j = [k for k in range(3) if k != ax]; ni, nj = max(1, round(s[i] * q)), max(1, round(s[j] * q)); U, W = np.meshgrid((np.arange(ni) + .5) / ni, (np.arange(nj) + .5) / nj, indexing="ij")
            for sg in (0, 1):
                p = [None] * 3; p[ax] = np.full(U.shape, a[ax] + s[ax] * sg + (-.01 if sg else .01)); p[i] = a[i] + U * s[i]; p[j] = a[j] + W * s[j]; cache[ax, sg] = (i, j, ni, nj, np.asarray(f(*p), float).copy())
    return cache
def draw(im, zb, items, cx, cy, sc, yaw, pitch):
    """as the shared one, and texels without colour are holes"""
    V = rot(pitch, 0, 0) @ rot(0, yaw, 0); L = A(-.4, .8, .5); L /= np.linalg.norm(L); H, W = zb.shape
    for R, t, cubes in items:
        Q = V @ R; T = V @ t
        for c in cubes:
            for (ax, sg), (i, j, ni, nj, tex) in D.faces(c).items():
                n = Q[:, ax] / np.linalg.norm(Q[:, ax]) * (1 if sg else -1)
                if n[2] <= .02: continue
                o = c[0].copy(); o[ax] += c[1][ax] * sg; O = Q @ o + T; a = Q[:, i] * c[1][i] * sc; b = Q[:, j] * c[1][j] * sc; ox, oy = cx + O[0] * sc, cy - O[1] * sc
                a2, b2 = (a[0], -a[1]), (b[0], -b[1]); xs = [ox, ox + a2[0], ox + b2[0], ox + a2[0] + b2[0]]; ys = [oy, oy + a2[1], oy + b2[1], oy + a2[1] + b2[1]]
                x0, x1, y0, y1 = max(0, int(min(xs))), min(W, int(max(xs)) + 2), max(0, int(min(ys))), min(H, int(max(ys)) + 2); E = a2[0] * b2[1] - a2[1] * b2[0]
                if x0 >= x1 or y0 >= y1 or abs(E) < 1e-6: continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5 - ox, np.arange(y0, y1) + .5 - oy); u = (X * b2[1] - Y * b2[0]) / E; v = (Y * a2[0] - X * a2[1]) / E
                d = O[2] * sc + u * a[2] + v * b[2]; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1) & (d > zb[y0:y1, x0:x1])
                if not k.any(): continue
                col = tex[(u[k] * ni).astype(int), (v[k] * nj).astype(int)]; ok = ~np.isnan(col[:, 0]); k[k] = ok
                zb[y0:y1, x0:x1][k] = d[k]; l = .6 + .46 * max(0, float(n @ L)); im[y0:y1, x0:x1][k] = np.clip(col[ok] * l, 0, 255)
D.faces = kit.faces = faces
D.draw = draw
NOT = np.array([np.nan] * 3)
def flat_ax(*p): return next((i for i, q in enumerate(p) if np.ptp(q) < 1e-6 and q.size > 1), 0)
def lay(x, y, z, slope=.7):
    """across and along, for things that lie from head to tail and from back to belly"""
    ax = flat_ax(x, y, z); s, c = math.sin(slope), math.cos(slope)
    return (z * c + y * s, z * s - y * c) if ax == 0 else (x, z + 0 * x) if ax == 1 else (x, -y)
def quill(R, tip, y0, l, x0, w, ax=0, along=1, bands=((.55, .63),), root=None, seed=0, res=1, notch=True):
    """one long feather, whole: shaft, barbs, bands, a dark end with a pale edge, and a rounded, slightly torn outline. along: 1 hangs from y0, 2 goes back from z0 = y0"""
    def f(x, y, z):
        v = ((y0 - y) if along == 1 else (z - y0)) / l; a = ((z if ax == 0 else x) - x0) / (w / 2); h = noise(np.floor(v * l), np.sign(a), 0 * a + seed); lim = np.where(v > .8, np.sqrt(np.clip(1 - ((v - .8) / .2) ** 2, 0, 1)), 1.0) * np.where(v < .12, .55 + 3.6 * v, 1)
        c = ramp(R, np.clip(.22 + .5 * v + (h - .5) * .16 - .12 * np.abs(a), 0, .99))
        if root is not None: c = put(c, v < .2 + .07 * h, ramp(root, .4 + .3 * h))
        for a0, a1 in bands: c = put(c, (v > a0 + .03 * np.abs(a)) & (v < a1 + .03 * np.abs(a)), ramp(tip, .3 + .5 * h))
        c = put(c, v > .8 - .06 * np.abs(a), ramp(tip, .15 + .5 * h)); k = np.where(np.mod(np.floor(v * l + np.abs(a) * w / 2), 3) == 0, .92, 1.0); k = np.where(np.abs(a) > lim - 2.2 / w, k * 1.14, k); c = put(c, np.abs(a) < 1.1 / w, ramp(R, .97 + 0 * a) * .95); c = np.clip(c * k[..., None], 0, 255)
        torn = notch & (np.abs(a) > .45) & (noise(np.floor(v * l / 2), np.sign(a), 0 * a + seed + 3) > .93) & (v > .3); return put(c, (np.abs(a) > lim) | torn, NOT)
    return Paint(f, res)
def hide(R, tone, W=4.2, L=3.6, slope=.35, amp=.16, big=.28, res=1, seed=0, seam=.74, extra=None):
    """scales: small ones in rows with dark seams, here and there a large round one; light catches the upper edge"""
    def f(x, y, z):
        u, v = lay(x, y, z, slope); row = np.floor(v / L); uu = u + np.mod(row, 2) * W / 2; col = np.floor(uu / W); a = np.mod(uu / W, 1) * 2 - 1; b = np.mod(v / L, 1) * 2 - 1; h = noise(row, col, 0 * row + seed); d = np.abs(a) ** 2.4 + np.abs(b) ** 2.4; t = tone(x, y, z) + (h - .5) * amp; k = np.where(d > 1.05, seam, np.where((b < -.25) & (d < .8), 1.1, 1.0))
        G = 11; gu, gv = np.floor(u / G), np.floor(v / G); hh = noise(gu, gv, 0 * gu + seed + 5); cu, cv = (gu + .3 + .4 * noise(gu, gv, 0 * gu + 1)) * G, (gv + .3 + .4 * noise(gu, gv, 0 * gu + 2)) * G; dd = np.hypot(u - cu, v - cv); rr = 2.1 + 1.5 * noise(gu, gv, 0 * gu + 3); on = hh < big
        k = np.where(on & (dd < rr), np.where(v < cv - .3 * rr, 1.2, 1.04), np.where(on & (dd < rr + .9), .7, k)); t = np.where(on & (dd < rr), tone(x, y, z) + .08, t); c = np.clip(ramp(R, np.clip(t, 0, .99)) * k[..., None], 0, 255)
        return extra(x, y, z, c, h, k) if extra else c
    return Paint(f, res)
def horn(R, i, n, seed=0, res=1.5, worn=.75):
    """claw: dark root, growth lines along it, one lit ridge, a worn pale point"""
    def f(x, y, z):
        q = (i + .5) / n; h = noise(np.floor(y * 1.6), np.floor(x * 1.6), 0 * x + seed); c = ramp(R, np.clip(.16 + .54 * q ** 1.5 + .34 * (h - .5) + .1 * (noise(x, y, z) - .5), 0, .99)); k = np.where(noise(np.floor(z * 1.2), 0 * x, 0 * x + seed + i) > .82, .8, 1.0); return np.clip(put(c, (q > worn) & (h > .35), ramp(R, .97 + 0 * x)) * k[..., None], 0, 255)
    return Paint(f, res)
def limb(prof, f, cut=.17):
    """a round limb: slices (y0, y1, middle x, width, z0, z1), two crossed boxes each"""
    o = []
    for y0, y1, x, w, z0, z1 in prof: d = z1 - z0; o += [cube(x, y0, y1, z0, z1, w * (1 - 2 * cut), f), cube(x, y0, y1, z0 + d * cut, z1 - d * cut, w, f)]
    return o
def limbz(prof, f, cut=.17):
    """the same for a limb that lies along z: (z0, z1, middle x, width, y0, y1)"""
    o = []
    for z0, z1, x, w, y0, y1 in prof: h = y1 - y0; o += [cube(x, y0, y1, z0, z1, w * (1 - 2 * cut), f), cube(x, y0 + h * cut, y1 - h * cut, z0, z1, w, f)]
    return o
class R_(M):
    """a beast whose `~` parts are not bones but cubes with their own turn"""
    def turn(s, n, par, piv, cubes, rest=Z): s.bone("~" + n, par, piv, cubes, rest)
    def stats(s): return super().stats().replace(f"{len(s.b)} bones", f"{sum(n[0] != '~' for n in s.b)} bones + {sum(n[0] == '~' for n in s.b)} turned plates")
def add(P, n, x=0, y=0, z=0, m=Z): q, t = P.get(n, (Z, Z)); P[n] = ((q[0] + x, q[1] + y, q[2] + z), tuple(t[i] + m[i] for i in range(3))); return P
def blink(i, at_=(30,), n=5): return max([0] + [math.sin(math.pi * (i - a) / n) ** .5 for a in at_ if a < i < a + n])
def grow(m, f):
    """new proportions for the young: every bone takes its own scale about its own pivot, and what hangs from it follows"""
    old = {b: A(*m.b[b][1]).astype(float) for b in m.b}; s = {}; new = {}
    for b in list(m.b):
        par = m.b[b][0]; s[b] = float(f(b)); new[b] = new[par] + s[par] * (old[b] - old[par]) if par else old[b]
        for q in m.b[b][2] + m.bones.get(b, []):
            if s[b] == 1 and np.allclose(new[b], old[b]): continue
            g = q[2]; q[0], q[1] = new[b] + s[b] * (q[0] - old[b]), q[1] * s[b]; q[2] = Paint((lambda g, a, c, k: lambda x, y, z: g(c[0] + (x - a[0]) / k, c[1] + (y - a[1]) / k, c[2] + (z - a[2]) / k))(g, new[b], old[b], s[b]), getattr(g, "res", 1))
        m.b[b] = (par, new[b], m.b[b][2])
    return m
# arms that point, feet that stay where they step -----------------------------------------------------------------------
def aim(m, P, n, d):
    par = m.b[n][0]; Rp = m.xf(par, P)[0] if par else np.eye(3); v = Rp.T @ (A(*d) / np.linalg.norm(d)); rs = m.rest[n]; P[n] = ((math.degrees(math.asin(np.clip(v[1], -1, 1))) - rs[0], math.degrees(math.atan2(-v[0], -v[2])) - rs[1], -rs[2]), Z)
def mixd(a, b, u): return tuple(tuple(p[i] * (1 - u) + q[i] * u for i in range(3)) for p, q in zip(a, b))
def legs2(m, P, u, stride, up, duty=.62, toe=26):
    """two legs, each foot on its mark: hip and knee by search, the foot stays flat"""
    for n, ph in (("R", 0), ("L", .5)):
        a, b, c, d = ("T" + n, "S" + n, "M" + n, "P" + n); piv = m.b[d][1]; Rs, ts = m.xf(d, {}); mark = Rs @ piv + ts; q_ = (u + ph) % 1
        if q_ < duty: dz, dy, tip, curl = stride * (q_ / duty - .5), 0, 0, 0
        else: q = (q_ - duty) / (1 - duty); e = q * q * (3 - 2 * q); s = math.sin(math.pi * q); dz, dy, tip, curl = stride * (.5 - e), up * s, -toe * s * (1 - q) * 1.6, 16 * s
        goal = (mark + A(0, dy, dz))[1:]; P[c] = r(curl)
        def foot(q): P[a] = r(q[0]); P[b] = r(q[1]); R, t = m.xf(d, P); return (R @ piv + t)[1:]
        q = np.zeros(2)
        for _ in range(10):
            f = foot(q); e_ = goal - f
            if np.hypot(*e_) < .05: break
            J = np.stack([(foot(q + v) - f) / 1.5 for v in (A(1.5, 0), A(0, 1.5))], 1); q = np.clip(q + np.clip(np.linalg.solve(J.T @ J + .004 * np.eye(2), J.T @ e_), -16, 16), -75, 75)
        foot(q); R, _ = m.xf(d, {**P, d: (Z, Z)}); f0 = Rs @ A(0, 0, -1); f1 = R @ A(0, 0, -1); P[d] = r(math.degrees(math.atan2(f0[1], -f0[2]) - math.atan2(f1[1], -f1[2])) + tip)
    return P
# colours and arm positions ---------------------------------------------------------------------------------------------
def tones(c, *f): return np.clip(A(*c)[None] * A(*f)[:, None], 0, 255)
def coat_(body, belly, acc, dark, claw, eye=(214, 140, 24), band=0, spots=False):
    b, d = A(*body), A(*dark); w = lambda u: b * u + d * (1 - u); up = lambda u: b + (A(236, 232, 214) - b) * u
    return dict(body=np.array([w(.1), w(.35), w(.6), w(.82), b, up(.08), up(.17), up(.27)]), dark=np.array([d * .8, d, w(.18), w(.3)]), belly=tones(belly, .72, .84, .94, 1.03, 1.12), acc=tones(acc, .62, .78, .92, 1.08, 1.24), claw=tones(claw, .55, .75, 1, 1.35, 1.75, 2.1), eye=eye, band=band, spots=spots)
HORN_, INK_ = (86, 66, 48), (44, 37, 35)
COATS = {"river": coat_((80, 100, 70), (184, 178, 132), (200, 90, 40), (34, 45, 31), HORN_, band=18), "mud": coat_((112, 90, 60), (188, 170, 130), (158, 52, 40), (50, 38, 26), INK_, band=13), "heron": coat_((84, 106, 126), (202, 206, 202), (222, 140, 40), (32, 43, 58), INK_, (240, 176, 40)),
         "pike": coat_((92, 98, 48), (214, 206, 150), (206, 120, 30), (42, 48, 22), HORN_, (232, 190, 50), spots=True), "pale": coat_((214, 206, 192), (240, 234, 222), (212, 132, 118), (172, 158, 142), (150, 134, 112), (120, 170, 206))}
CALM = ((.14, -.7, .7), (.06, .08, -1), (.02, -.6, -.8))        # folded: elbow back, forearm along the chest, hook hanging
COIL, COILH = (52, 42, -12, -62, -62, -20), 58        # what the resting S adds to each neck bone and to the head
STALK = ((.2, -.4, -.9), (.06, -.62, -.78), (0, -.2, -.98))
def base_pose(m, arms=CALM, body=0.0, neck=(0, 0, 0, 0), head=(0, 0, 0), jaw=0.0, tail=0.0, sway=0.0, left=None, grip=0.0, side=0.0, coil=1.0):
    neck = tuple(neck) + (0,) * (6 - len(neck)); P = {"body": ((body, 0, side), Z), **{f"neck{i}": r(v + coil * COIL[i]) for i, v in enumerate(neck)}, "head": r(head[0] + coil * COILH, head[1], head[2]), "jaw": r(-jaw), **{f"tail{i}": r(tail * (1 if i == 0 else .3), sway * (.3 + .16 * i)) for i in range(8)}}
    for k, n in SIDES:
        for b, d in zip("UFW", (left if left and k > 0 else arms)): aim(m, P, b + n, (d[0] * k, d[1], d[2]))
        for i in range(6): P[f"C{n}0{i}"] = r(grip)
    return P
OWN = dict(river="river", mud="croc", heron="heron", pike="river", pale="croc")
# the animal ------------------------------------------------------------------------------------------------------------
def eyes(m, K, h, skin_f, young=False):
    """big wet eyes that look ahead: a soft round pupil and two lights in it, and over them a lid line that falls towards the snout"""
    iris = A(*K["eye"]).astype(float); big = 1.12 if young else 1.0; yc, zc, ry, rz = 97.7, h - 11.6, 3.5 * big, 4.2 * big
    def ball(x, y, z):
        u, v = (z - zc) / rz, (y - yc) / ry; d = np.hypot(u, v)                     # u < 0 is the front
        low = np.clip(.5 - v * .75, 0, 1)[..., None]; c = iris * .42 + (np.minimum(iris * 1.45 + 30, 255) - iris * .42) * low          # deep at the top, glowing below
        c = c * (1 + .14 * (noise(np.floor(np.arctan2(v, u) * 9), 0 * u, 0 * u) - .5))[..., None]
        c = put(c, d > .84, iris * .22); pu = np.hypot((u + .1) / .46, (v + .02) / .62); c = put(c, pu < 1.14, iris * .25); c = put(c, pu < 1, A(10, 6, 8))
        c = put(c, np.hypot((u + .3) / .2, (v - .14) / .2) < 1, A(255, 252, 244)); c = put(c, np.hypot((u - .24) / .1, (v + .36) / .1) < 1, A(236, 226, 214))
        cut = .42 + .46 * u                                                          # the glare
        c = put(c, (v > cut - .2) & (v <= cut), c * .45); c = put(c, v > cut, A(16, 11, 10)); c = put(c, d > 1, A(16, 11, 10))
        return np.clip(c, 0, 255)
    def lid_(x, y, z):
        v = (y - yc) / ry; return put(np.clip(skin_f(x, y, z), 0, 255), np.abs(v + .12) < .09, A(14, 10, 9))
    dark = Paint(lambda x, y, z: ramp(K["dark"], np.clip(.35 + .5 * noise(x, y, z, 1.4), 0, .99)), 2)
    for k, n in SIDES:
        x = k * 6.0; y0_, y1_, z0, z1 = yc - ry, yc + ry, zc - rz, zc + rz
        m.bone("eye" + n, "head", (x, yc, zc), [cube(x, y0_, y1_, z0, z1, 2.8, Paint(ball, 7))], (0, k * 33, 0))
        m.bone("lid" + n, "eye" + n, (x, yc, zc), [cube(x + k * 1.2, y0_ + .15, y1_ - .15, z0 + .15, z1 - .15, .3, Paint(lid_, 3))])
        m.bone("brow" + n, "head", (x + k * .5, y1_, zc), [cube(x + k * .5, y1_ - 1.1, y1_ + .9, zc - rz - .7, zc + rz + .9, 3.2, dark)], (-18, k * 33, k * 8))
N_ = "baryonyx"
HIP = 90
SIZE_ = 206 / 145
RES = 1.42
WEED = hexs("243a1c", "335026", "446a30", "5c8840", "7aa656")
WET = A(214, 232, 232)
def beast(coat="river", young=False, weed=True):
    K = COATS[coat]; skin = OWN[coat]; m = R_(N_, 2 / SIZE_); m.show, m.female, m.young = skin, False, young; c = cube; BB, DD, CC, XX = K["body"], K["dark"], K["belly"], K["acc"]; mx = lambda p, q, u: np.array([np.asarray(p, float)[i] * (1 - u) + np.asarray(q, float)[min(i, len(q) - 1)] * u for i in range(len(p))])
    if young: BB = mx(BB, CC, .34); K = {**K, "band": 13}      # young crocodiles are pale with clear dark bars
    HORN_ = np.concatenate([K["claw"][:5], hexs("cbb48c", "efe2c0")])
    # hide: dark back, bands that break up on the flank, pale shields below, and water still shining along the back
    def skin_(lo, hi, zo=0.0, belly=.3, W=3.4, L=3, shine=True):
        def paint(x, y, z, col, h, k):
            q = (y - lo) / (hi - lo); n2 = noise(x, y, z, 3); kk = k[..., None]
            if K["band"]: p = np.mod(z + zo + 3 * (n2 - .5) + 4 * np.sin(y * .35), K["band"]) / K["band"]; col = put(col, (p < .42 - .34 * (1 - q)) & (q > .4 + .14 * h), ramp(DD, .25 + .6 * h) * kk)
            if K["spots"]: g = noise(np.floor(z / 4), np.floor(y / 4), 0 * x, 1); col = put(col, (g > .72) & (q > belly + .06) & (q < .9) & (h > .25), ramp(CC, .3 + .4 * h) * kk)
            col = put(col, q > .9 + .06 * h, ramp(DD, .3 + .6 * h) * kk); s_ = np.where(np.mod(z + zo, 4.4) < .9, .74, 1.05)[..., None]; col = put(col, q < belly + .06 * h, ramp(CC, np.clip(.25 + .5 * h + .4 * q, 0, .99)) * s_)
            edge = (q > belly + .06 * h) & (q < belly + .13 + .05 * h); col = put(col, edge, col * .6 + ramp(XX, .3 + .4 * h) * .4 * kk)
            if shine: w = (np.abs(q - .8 - .05 * np.sin(z * .22 + zo)) < .045) & (h > .42) & (k > 1); col = put(col, w, col * .45 + WET * .55)
            return np.clip(col, 0, 255)
        return hide(BB, lambda x, y, z: np.clip(.94 - .44 * (y - lo) / (hi - lo), .05, .97), W, L, res=RES, extra=paint, amp=.2, big=.3)
    limbp = lambda lo, hi, W=3.2: hide(BB, lambda x, y, z: .42 + .38 * (y - lo) / (hi - lo), W, 2.8, res=RES, big=.22, amp=.2, extra=lambda x, y, z, col, h, k: put(col, (np.mod(y + 5 * np.sin(z * .3), 15) < 3.4) & (h > .3), ramp(DD, .4 + .5 * h) * k[..., None]) if K["band"] else col)
    shin = hide(DD, lambda x, y, z: .75 + 0 * x, 2.8, 2.6, 0, res=RES, big=0, seam=.6); strap = Paint(lambda x, y, z: np.clip(ramp(BB, .25 + .3 * noise(np.floor(y / 2.8), 0 * x, 0 * x)) * np.where(np.mod(y, 2.8) < .7, .58, 1.1)[..., None], 0, 255), RES)
    plate_ = Paint(lambda x, y, z: ramp(DD, np.clip(.45 + .5 * noise(x, y, z, 2) + .2 * (noise(x, y, z) - .5), 0, .99)), RES)
    def keel(y0_, y1_, z0, z1):                  # a plate with its point towards the tail
        return Paint(lambda x, y, z: (lambda u, v: put(np.clip(plate_(x, y, z) * np.where(v > .75, 1.3, 1)[..., None], 0, 255), v > np.where(u < .7, .35 + u * .93, (1 - u) / .3 + .1), NOT))(np.clip((z - z0) / (z1 - z0), 0, 1), np.clip((y - y0_) / (y1_ - y0_), 0, 1)), 2)
    def fin(yb, hh, z0, z1, k=1.0):
        """membrane between spines, its edge a little torn; spines are the body's colour"""
        def f(x, y, z):
            t = (z - z0) / (z1 - z0); v = (y - yb) / hh(z); sp = np.mod(z + .9 * (y - yb) * .5, 4.6) / 4.6; h = noise(np.floor(z * 1.4), 0 * z, 0 * z + 3); col = ramp(XX, np.clip(.15 + .75 * v + .2 * (noise(x, y, z, 2) - .5), 0, .99)); col = put(col, sp < .3, ramp(DD, .55 + .4 * v)); col = put(col, (v > .82) & (sp >= .3), ramp(DD, .3 + .4 * h)); return put(col, v > 1 - .2 * np.sin(math.pi * sp) - .1 * h, NOT)
        return Paint(f, 2)
    # body
    KK = np.array([(-54, 19, 77, 98), (-44, 26, 68, 102), (-30, 30, 63.5, 105), (-14, 30, 65, 107), (2, 27, 69.5, 107.6), (14, 25, 74, 107), (28, 22, 78, 104)], float); at_ = lambda z: [float(np.interp(z, KK[:, 0], KK[:, i])) for i in (1, 2, 3)]; bs = skin_(65, 107)
    Bd = sum([slab(z0, z0 + 5.4, *at_(z0 + 2.6), bs, 1.9) for z0 in np.arange(-54, 27, 5.1)], [])
    Bd += both(9, 15.6, 76, 98, -45, -32, bs) + both(9, 14.6, 80, 100, -34, -24, bs) + both(8, 13.6, 84, 101, 4, 22, bs)       # shoulder and hip muscle
    if skin == "river": hh = lambda z: (.45 if young else 1) * np.interp(z, (-46, -20, 6, 28), (2.4, 6, 9, 7)); Bd += [c(0, at_(z + 6)[2] - 1.6, at_(z + 6)[2] + 9.6, z, z + 12.1, .7, fin(at_(z + 6)[2] - .6, hh, z, z + 12)) for z in np.arange(-44, 26, 12.0)]
    if skin == "croc": Bd += [c(x, at_(z + 2)[2] - 1.6 - .5 * (abs(x) > 5), at_(z + 2)[2] + (5.8 - .05 * abs(z + 8) if abs(x) < 5 else 2.4), z, z + (6 if abs(x) < 5 else 3.8), 1.7 if abs(x) < 5 else 2.4, keel(at_(z + 2)[2] - 1, at_(z + 2)[2] + 5.8 - .05 * abs(z + 8), z, z + 6) if abs(x) < 5 else plate_) for z in np.arange(-46, 26, 6.0) for x in (-7.8, -2.8, 2.8, 7.8)]
    m.bone("body", None, (0, HIP, 14), Bd)
    # neck: thick at the root, a muscle down each side, nape shields
    y, z, par = 88, -51, "body"
    for i, (w, h, l, b) in enumerate(((17.6, 20.4, 12, 28), (15.4, 17.6, 11, 0), (13.8, 15.8, 11, 0), (12.4, 14.2, 11, 0), (11.6, 13.2, 11, 0), (11.2, 12.8, 10, 0))):
        f = skin_(y - h / 2, y + h / 2, 7 * i, .32); q = limbz([(z - l, z + 1.6, 0, w, y - h / 2, y + h / 2)], f, .15) + both(w * .36, w * .56, y - h * .22, y + h * .26, z - l + 1.5, z + .8, f)
        if i: q += limbz([(z - h * .26, z + h * .26, 0, w * .96, y - h * .47, y + h * .47)], f, .22)       # fills the bend
        if skin == "croc": q += [c(x, y + h / 2 - 1, y + h / 2 + 4.6, z - l + 1.2 + a, z - l + 7.2 + a, 1.7, keel(y + h / 2 - 1, y + h / 2 + 4.6, z - l + 1.2 + a, z - l + 7.2 + a)) for x in (-2.6, 2.6) for a in (0, 5)]
        if skin == "heron": q += [c(x, y + h / 2 - 2, y + h / 2 + H_, z - l + 1, z + 4, .7, Paint(lambda x, y, z: (lambda g, t: put(ramp(np.concatenate([DD, CC[3:]]), np.clip(.2 + .5 * t + .4 * (g - .5), 0, .99)), noise(np.floor(z * 1.4 + y * .5), 0 * x, 0 * x + 9) < .3 + .3 * t, NOT))(noise(np.floor(z * 1.4 + y * .5), 0 * x, 0 * x), np.clip((y - 96) / 9, 0, 1)), 2)) for x, H_ in ((0, 5 + .4 * i), (-2.4, 4.6), (2.4, 4.6))]
        if skin == "river" and i < 5: q += [c(0, y + h / 2 - 1, y + h / 2 + 3 - .35 * i, z - l, z, .7, fin(y + h / 2 - .6, (lambda i: lambda z: 2.6 - .3 * i + 0 * z)(i), z - l, z))]
        m.bone(f"neck{i}", par, (0, y, z), q, (b, 0, 0)); par = f"neck{i}"; z -= l
    if skin == "heron":
        for k, n in SIDES: m.bone("Q" + n, "neck5", (k * 1.8, 95.4, z + 2), [c(k * 1.8, 95, 95.8, z + 1, z + 46, 3.2, quill(DD, DD, z + 1, 45, k * 1.8, 3.2, 2, 2, (), None))], (-10, k * 5, 0))
        for j, (x_, l_) in enumerate(((-5, 19), (0, 26), (5, 19))): m.bone(f"breast{j}", "neck0", (x_, 79, -58), [c(x_, 79 - l_, 80, -58.4, -57.8, 4.6, quill(CC, CC, 80, l_ + 1, x_, 4.6, 2, 1, (), None, seed=j))], (-42, 0, x_ * 1.4))
    # head: gharial in front, crocodile behind; pits on the snout, lips that show the teeth, a brow, lids
    h = z; y0 = 90.2
    def fc(x, y, z, col, hh, k):
        kk = k[..., None]; t = h - z; col = put(col, (y > 100.2 - t * .06) & (hh > .25), ramp(DD, .4 + .5 * hh) * kk); col = put(col, (np.abs(y - (96.6 - t * .035)) < 1.4) & (t > 11) & (t < 30), ramp(DD, .15 + .4 * hh) * kk); col = put(col, y < 91.9 + .9 * hh, ramp(CC, np.clip(.45 + .5 * hh, 0, .99)) * np.where(np.mod(z, 2.7) < .7, .7, 1)[..., None]); col = put(col, (t > 38) & (noise(np.floor(z / 1.5), np.floor(y / 1.5), np.floor(x / 1.5)) > .8), ramp(DD, .2 + 0 * x)); w = (y > 98.4 - t * .06) & (y < 99.8 - t * .06) & (hh > .5); return np.clip(put(col, w, col * .5 + WET * .5), 0, 255)
    f = hide(BB, lambda x, y, z: .52 + .1 * (h - z) / 48, 2.6, 2.4, .1, res=RES * 1.25, big=.12, extra=fc, amp=.18)
    ridge = Paint(lambda x, y, z: np.clip(ramp(DD, np.clip(.35 + .12 * (y - 100) + .4 * (noise(x, y, z, 1.6) - .5), 0, .99)) * np.where(np.mod(z, 2.2) < .5, .7, 1.05)[..., None], 0, 255), 2)
    H = [c(0, y0, 100.4, h - 12, h + 1.4, 12.6, f), c(0, y0 + 1, 101.8, h - 11.4, h + .6, 10.4, f), c(0, 101.4, 102.8, h - 10, h - 1, 7.4, f), c(0, y0, 99.4, h - 17.6, h - 11.8, 9.4, f), c(0, y0 + 1.4, 100.6, h - 17, h - 11.8, 6.6, f)]
    H += [c(0, y0, y1, a0, a1, w, f) for y1, a0, a1, w in ((98.2, h - 23, h - 17.4, 7.6), (97, h - 29, h - 22.8, 6.4), (95.8, h - 34, h - 28.8, 5.4), (95, h - 38, h - 33.8, 4.8), (95, h - 41, h - 37.8, 5))] + [c(0, y1 - 1, y1 + .8, a0, a1, w, f) for y1, a0, a1, w in ((98.4, h - 24, h - 17, 4.6), (97, h - 31, h - 24, 3.6), (95.6, h - 38, h - 31, 2.8))]
    H += [c(0, y0 - 1.2, 95, h - 48.6, h - 40.8, 7.4, f), c(0, y0 - .8, 93.8, h - 47.6, h - 41.8, 8.6, f), c(0, 94.6, 96, h - 47, h - 41.6, 4.6, f), c(0, y0 - 2, 93.4, h - 51, h - 48.4, 5.4, f), c(0, y0 - 1.4, 91.6, h - 52, h - 50.8, 3.6, f), c(0, 89.8, 90.6, h - 40, h - 3, 4, of(MOUTH))]
    cr = .4 if young else 1; cs_ = Paint(lambda x, y, z: put(ramp(XX, np.clip(.3 + .09 * (y - 98) + .3 * (noise(x, y, z, 1.4) - .5), 0, .99)), np.mod(z + y * .5, 3) < .8, ramp(XX, .1 + 0 * x)), 2)
    H += [c(0, 99.4, 100.6 + 4.6 * cr, h - 14, h - 7.6, 1.7, cs_), c(0, 98.8, 99.4 + 4 * cr, h - 18.4, h - 14, 1.5, cs_), c(0, 97.6, 98 + 2.4 * cr, h - 23, h - 18.4, 1.3, cs_), c(0, 101.4, 101.8 + 1.8 * cr, h - 7.6, h - 3, 1.7, cs_)]
    H += both(4, 7, 99.6, 101.4, h - 13.4, h - 4.4, f) + both(4.2, 6.7, 101.2, 102.2, h - 11, h - 6, f) + ([] if young else both(4.6, 7.6, 100, 102.2, h - 13.8, h - 10, ridge) + both(4.8, 7.4, 100.8, 103.4, h - 10.4, h - 6, ridge) + both(4.8, 7, 100.4, 102.6, h - 6.4, h - 2, ridge) + both(6.4, 7.5, 99.7, 100.8, h - 12.6, h - 5, ridge)) + both(5.6, 7, 92.4, 96, h - 8, h + .4, f)
    H += both(2.6, 3.36, 95.2, 96.4, h - 26, h - 22, solid(14, 12, 12))
    skull = [c(0, 91, 100.2, h - 11.4, h - 9.4, 9, bonec), c(0, 98.4, 100.6, h - 11.2, h, 8.6, bonec), c(0, 91, 100, h - 4, h, 9, bonec), c(0, 91, 93, h - 11, h - 2, 10, bonec), c(0, 91, 98.4, h - 17, h - 11.2, 7, bonec), c(0, 91, 96.8, h - 27, h - 16.8, 5, bonec), c(0, 91, 94.6, h - 37.6, h - 26.8, 4, bonec), c(0, 91.4, 94.2, h - 41, h - 37.4, 3.6, bonec), c(0, 89.6, 94, h - 48.4, h - 41, 5.8, bonec), c(0, 99, 99.8 + 4 * cr, h - 13.6, h - 8, 1.1, bonec)] + both(3.4, 4.6, 94, 98.2, h - 10.6, h - 5, HOLE) + both(2.4, 3.55, 93.4, 96.6, h - 16.6, h - 12.4, HOLE) + both(1.6, 2.56, 94, 96, h - 25, h - 20, HOLE)
    TL = 1 if young else 1.4
    teeth = [c(k * 2.5, y0 - TL * (2.1 + 1.1 * (j % 3 == 1)), y0 + .7, h - 37 + j * 2.5, h - 36 + j * 2.5, .8, ivory(87.6, 91)) for k in (-1, 1) for j in range(11)] + [c(k * x, y0 - 1.6 - l * TL, y0 - .6, z_, z_ + 1.3, 1.1, ivory(85, 90)) for k in (-1, 1) for x, l, z_ in ((3.5, 2.8, h - 47.8), (3.6, 4, h - 45.4), (3.3, 2.8, h - 42.8), (1.7, 2.8, h - 51))]
    H += [c(0, 85.4, 94.4, h - 3.4, h + 3.6, 10.4, f), c(0, 86.8, 93, h - 3.4, h + 3.6, 12, f)]       # the nape: no gap when the head turns on the coiled neck
    m.bone("head", par, (0, 90, h + 1), H, (-30, 0, 0), skull, teeth)
    eyes(m, K, h, f, young)
    jp = hide(CC, lambda x, y, z: .5 + 0 * x, 2.8, 2.4, 0, res=RES * 1.25, big=.1, extra=lambda x, y, z, col, hh, k: put(col, (y > 88.4) & (hh > .3), ramp(BB, .6 + .3 * hh) * k[..., None])); jt = [c(k * x, 89, 89 + l * TL, z_, z_ + 1, .8, ivory(88, 92)) for k in (-1, 1) for x, l, z_ in [(1.8, 2 + .5 * (j % 3 == 1), h - 35.8 + j * 2.5) for j in range(10)] + [(2.8, 3.4, h - 46.6), (2.9, 3, h - 44), (1.9, 2.6, h - 49.6)]]
    m.bone("jaw", "head", (0, 91, h - 3), [c(0, 85.6, 89.8, h - 18, h - 1, 9.4, jp), c(0, 86.2, 89.6, h - 30, h - 17.6, 6, jp), c(0, 86.8, 89.4, h - 41, h - 29.6, 4.6, jp), c(0, 86.6, 89.4, h - 48, h - 40.6, 6.4, jp), c(0, 87, 89.2, h - 50.4, h - 47.8, 4.4, jp), c(0, 89, 89.9, h - 38, h - 6, 2.6, of(TONGUE))], Z, [c(0, 86.4, 89.4, h - 17.4, h - 1.6, 6, bonec), c(0, 87, 89.2, h - 41, h - 17.4, 3.4, bonec), c(0, 87, 89.1, h - 47.8, h - 41, 4.4, bonec)], jt)
    pouch = Paint(lambda x, y, z: np.clip(ramp(XX, np.clip(.75 - .09 * (86 - y) + .3 * (noise(x, y, z, 2) - .5), 0, .99)) * np.where(np.mod(y + .15 * z, 2.2) < .6, .72, 1.05)[..., None], 0, 255), RES); m.bone("pouch", "jaw", (0, 86, h - 2), [c(0, 82.6, 86.4, h - 13, h + 4, 7, pouch), c(0, 84.4, 86.8, h - 25, h - 12.6, 4.6, pouch)])
    # tail: deep and heavy, for pushing water
    y, z, par = 91, 24, "body"
    for i, (w, h_, l, b) in enumerate(((22, 25.4, 17, -5), (18.6, 23, 17, 1), (15.4, 20.8, 17, 1), (12.2, 18, 17, 1), (9.4, 15, 17, 1.4), (7, 12, 17, 1.4), (5, 9, 16, 1), (3.2, 6, 14, 1))):
        f_ = skin_(y - h_ / 2, y + h_ / 2, 5 * i, .22); q = limbz([(z - 1.4, z + l, 0, w, y - h_ / 2, y + h_ / 2)], f_, .16)
        if skin == "croc": q += [c(x, y + h_ / 2 - 1, y + h_ / 2 + (5.6 if i < 4 else 7.8 - .5 * (i - 4)), z + .4 + 5.6 * j, z + 6.6 + 5.6 * j, 1.5 if i < 4 else 1.1, keel(y + h_ / 2 - 1, y + h_ / 2 + (5.6 if i < 4 else 7.8 - .5 * (i - 4)), z + .4 + 5.6 * j, z + 6.6 + 5.6 * j)) for j in range(3) for x in ((-w * .2, w * .2) if i < 4 else (0,))]
        else: a_, b_ = ((7, 5, 4.4, 4.6, 5, 5.4, 5, 3.4) if skin == "river" else (1.6, 1.8, 2, 2.6, 3, 3.4, 3.4, 2.6))[i], (5, 4.4, 4.6, 5, 5.4, 5, 3.4, 1)[i] if skin == "river" else 2.6; q += [c(0, y + h_ / 2 - 1.4, y + h_ / 2 + 7.4, z, z + l + .1, .7, fin(y + h_ / 2 - .8, (lambda z0, a, b, l: lambda z: a + (b - a) * (z - z0) / l)(z, a_, b_, l), z, z + l))]
        m.bone(f"tail{i}", par, (0, y, z), q, (b, 0, 0)); par = f"tail{i}"; z += l
    for k, n in SIDES:
        # arm: built to pull a fish out: shoulder, elbow, thick wrist
        x = k * 12; L = limbp(72, 84)
        m.bone("U" + n, "body", (x, 78, -43), limbz([(-49, -36.6, x, 12.4, 71, 86), (-56.6, -48.6, x, 11.4, 72, 84), (-64.6, -56, x, 9.8, 73, 83)], L)); m.bone("F" + n, "U" + n, (x, 78, -62), limbz([(-69, -60, x, 9.8, 72.6, 83), (-77.4, -68.6, x, 8, 74, 82)], L)); web = lambda ax: Paint(lambda x, y, z: put(ramp(XX, np.clip(.2 + .5 * noise(x, y, z, 1.5), 0, .99)) * .5 + ramp(BB, .4 + 0 * x) * .5, False & (x > 0), NOT), RES)
        m.bone("W" + n, "F" + n, (x, 78, -76), limbz([(-83.6, -75, x, 8.8, 73.8, 82)], shin, .14) + [c(x + k * 2, 75.6, 76.2, -90, -83, 6.4, web(1))]); s = .55 if young else 1.06; d0 = 2 if young else 4; X0, Y0, Z0 = x - k * 3, 79.8, -81.8; par_ = "W" + n
        for i, (l, hh, w) in enumerate(((6.6 * s + d0, 7.6, 3.9), (6.4 * s, 6.5, 3.4), (6 * s, 5.3, 2.9), (5.4 * s, 4.1, 2.4), (4.8 * s, 3, 1.9), (4 * s, 2, 1.4), (3.4 * s, 1.1, .9))):
            nm = f"C{n}0{i}"; m.bone(nm, par_, (X0, Y0, Z0), [c(X0, Y0 - hh / 2, Y0 + hh / 2, Z0 - l, Z0 + .8, w, horn(HORN_, min(6, i * 1.25), 7, 1, 2, .6))] + ([c(X0, Y0 + hh / 2 - .5, Y0 + hh / 2 + .8, Z0 - l, Z0 + .6, w * .4, horn(HORN_, i + 1.6, 7, 4, 2, .8))] if i < 5 else []) + ([c(X0, Y0 - hh / 2 - .5, Y0 + hh / 2 + .5, Z0 - d0, Z0 + 1.2, w + 1.4, shin)] if i == 0 else []), (10, k * 13, 0) if i == 0 else (-14, 0, 0)); par_ = nm; Z0 -= l
        for j, (dx, l) in enumerate(((.4, 1.1), (3.7, .9))): m.b["W" + n][2].append(c(x + k * dx, 74.6, 78.6, -88.4, -82, 3, shin)); hook(m, f"C{n}{j + 1}", "W" + n, (x + k * dx, 76.6, -87.4), [(4.8 * l, 3.4, 2.5), (4.4 * l, 2.8, 2), (3.8 * l, 2, 1.5), (2.8 * l, 1.1, .9)], -13, (-14, -k * 5 * j, 0), [horn(HORN_, i, 4, j, 2) for i in range(4)])
        # leg: a drumstick of a thigh in layers, calf, shank with straps, webbed foot
        x = k * 12; L = limbp(50, 100)
        m.bone("T" + n, None, (x, HIP, 14), limb([(86, 95, x - k, 10, 5, 23), (78, 86.6, x, 14, 1, 26), (69, 78.6, x + k * .4, 15.4, -.6, 28), (61, 69.6, x, 13.6, 1, 26), (52, 61.6, x, 11.4, 4, 21)], L), (34, 0, 0)); L2 = limbp(16, 60)
        m.bone("S" + n, "T" + n, (x, 54, 13), limb([(47, 57, x, 10.6, 6.6, 22), (37, 47.6, x, 11, 6.4, 23), (28, 37.6, x, 9, 8, 20), (19.6, 28.6, x, 7.4, 9, 17.6)], L2), (-70, 0, 0)); m.bone("M" + n, "S" + n, (x, 21, 13), limb([(3, 22.4, x, 7.4, 9.2, 16.8)], shin, .14) + [c(x, 3.6, 21, 8.2, 9.6, 4.8, strap)], (54, 0, 0))
        fw = Paint(lambda x, y, z: put(np.clip(ramp(XX, np.clip(.25 + .5 * noise(x, y, z, 2), 0, .99)) * .45 + ramp(DD, .8 + 0 * x) * .55, 0, 255), z < -2.6 - 1.2 * noise(np.floor(x), 0 * x, 0 * x), NOT), RES)
        m.bone("P" + n, "M" + n, (x, 4, 13), limbz([(7.4, 17, x, 8.6, 0, 5)], shin, .14) + toes(x, k, [(-4.8, 12, 3.6, 4.2), (0, 15, 3.8, 4.6), (4.8, 11.4, 3.6, 4)], 9.6, DD, horn(HORN_, 3.4, 7, 2, 2), 0, 3.6) + [c(x + k * d, 3.2, 4.4, 9.6 - l + .6, 9.4, 2, strap) for d, l in ((-4.8, 12), (0, 15), (4.8, 11.4))] + [c(x, 1, 1.7, -4, 8, 11, fw)] + [c(x - k * 5.2, 1.8, 4.4, 12.6, 15.6, 2.8, shin), c(x - k * 6.8, .6, 3, 12.8, 14.8, 1.8, horn(HORN_, 4, 7, 2, 2))] + pads(x, k, -.1, [(-6.4, -3.2, -1, 9), (-1.7, 1.7, -4, 9), (3.2, 6.4, -.6, 9), (-3.4, 3.4, 9, 15)], .4), (-18, 0, 0))
    if weed and not young:                      # what the lake left on it
        def strand(x0, y1, l, s, w):
            def f(x, y, z): v = (y1 - y) / l; u = (z - s + x - x0) + 1.1 * np.sin(v * 7 + s); g = np.mod(u, 2.6); return put(ramp(WEED, np.clip(.25 + .5 * v + .3 * (noise(x, y, z) - .5), 0, .99)), (g > 1.1 + .5 * np.sin(v * 22)) | (v > .55 + .45 * noise(np.floor(u / 2.6), 0 * x, 0 * x + s)), NOT)
            return Paint(f, 2)
        for j, (b, x, y, z, l, w) in enumerate((("body", 13.4, 97, -30, 26, 12), ("body", -13, 99, -6, 22, 10), ("tail1", 7, 101, 52, 20, 11), ("FL", 12 + 4.4, 81, -66, 15, 8))): m.bone(f"weed{j}", b, (x, y, z), [c(x + (.6 if x > 0 else -.6), y - l, y + .6, z - w / 2, z + w / 2, .3, strand(x, y, l, z, w))], (0, 0, (6 if x > 0 else -6)))
    if young:
        o = A(0, 94, h + 1); K3 = A(1.6, 1.6, .92)
        for b in ("head", "jaw", "eyeL", "eyeR", "lidL", "lidR", "browL", "browR", "pouch"):
            for q in m.b[b][2] + m.bones.get(b, []): g_, q[0], q[1] = q[2], o + (q[0] - o) * K3, q[1] * K3; q[2] = (lambda g: lambda x, y, z: g(x / 1.55, 94 + (y - 94) / 1.55, h + 1 + (z - h - 1) / .92))(g_)
            pr, pv, cs = m.b[b]; m.b[b] = (pr, o + (pv - o) * K3, cs)
    if young: grow(m, lambda b: .8 if b[:4] == "neck" else .7 if b[:4] == "tail" else .78 if b[0] in "UFWC" else .84 if b[0] in "TSM" else 1)
    return m
def pose(m, arms=CALM, body=0.0, neck=(0, 0, 0, 0), head=(0, 0, 0), jaw=0.0, tail=0.0, sway=0.0, left=None, grip=0.0, side=0.0, lid=0.0, coil=1.0, **k):
    P = base_pose(m, arms, body, neck, head, jaw, tail, sway, left, grip, side, coil)
    for k_, n in SIDES: P["lid" + n] = (Z, (k_ * .55 * min(1, lid * 1.6), 0, 0)); P[f"C{n}06"] = r(grip)
    P["pouch"] = r(-.1 * jaw)
    for j in range(5): P[f"weed{j}"] = r(-body - (10 if j < 2 else 0), 0, 0)
    return P
def stalk(m, u=1, **k): return pose(m, mixd(CALM, STALK, u), -3 * u, (-19 * u, -10 * u, 0, 8 * u), (17 * u, 0, 0), 5 * u, 4 * u, coil=1 - .45 * u, **k)
def menace(m, u=1, **k):
    """rears up over you: jaws wide, both hooks out"""
    ARM = ((.62, -.12, -.77), (.5, .5, -.7), (-.2, .3, -.93)); P = pose(m, mixd(CALM, ARM, u), 13 * u, (10 * u, 0, -10 * u, -10 * u), (-12 * u, 0, 0), 38 * u, -9 * u, grip=-3 * u, coil=1 - .6 * u, **k); return P
# how it moves: every move gives the bones for a moment t, from 0 to 1 --------------------------------------------------
K_ = .5
TAU = 2 * math.pi
def keys(t, *ks, d=.05):
    """holds a value, then goes quickly to the next: how birds and hunters move the head"""
    v = ks[0][1]
    for a, w in ks[1:]: v = v + (w - v) * ease(a, a + d, t)
    return v
def way(t, *ks):
    """smooth path through (moment, value) marks"""
    for (a, v), (b, w) in zip(ks, ks[1:]):
        if t <= b: e = ease(a, b, t); return np.asarray(v, float) * (1 - e) + np.asarray(w, float) * e
    return np.asarray(ks[-1][1], float)
def arm(m, P, k, wrist, hand, hint=(.7, -.75, .25)):
    """two bones to a point: shoulder, elbow, wrist; then the hand looks along `hand`"""
    n = "R" if ("R" in [q for j, q in SIDES if j == k]) else "L"; R, t = m.xf("body", P); p = [m.b[b + n][1] for b in "UFW"]; s = R @ p[0] + t; a, b = (np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[1])); w = A(*wrist).astype(float); v = w - s; L = min(np.linalg.norm(v), a + b - .6); d = v / np.linalg.norm(v); al = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0, a * a - al * al)); e = A(hint[0] * k, hint[1], hint[2]).astype(float); e = e - (e @ d) * d; e /= np.linalg.norm(e); el = s + d * al + e * h
    aim(m, P, "U" + n, el - s); aim(m, P, "F" + n, s + d * L - el); aim(m, P, "W" + n, hand); return n
def soft(P, m, t, sway=5, cyc=1, ph=.09):
    for i in range(8): add(P, f"tail{i}", y=sway * (.35 + .13 * i) * math.sin(TAU * (cyc * t - ph * i)))
    for i in range(5): add(P, f"weed{i}", x=5 * math.sin(TAU * (cyc * t - .2 - .1 * i)))
    add(P, "pouch", x=1.5 * math.sin(TAU * 2 * t)); add(P, "body", x=.5 * math.sin(TAU * 2 * t)); return add(P, "neck1", x=-.7 * math.sin(TAU * (2 * t - .1)))
def idle(m, t):
    y = keys(t, (0, 0), (.2, -26), (.5, 14), (.8, 0), d=.07); P = pose(m, head=(-3, y, 0), lid=blink(t * 60, (12, 32, 50), 4), jaw=4 + 7 * ease(.55, .62, t) * (1 - ease(.68, .74, t))); add(P, "neck2", y=.3 * y); add(P, "neck3", y=.35 * y); [add(P, f"C{n}00", x=6 * math.sin(TAU * (2 * t + q))) for n, q in (("R", 0), ("L", .4))]; return soft(P, m, t)
def walk(m, d, k=1):
    """heavy: the body rolls over the leg that carries it, the head stays still, the tail answers late"""
    u = d / (44 * K_ * k / .6); s = lambda a: math.sin(TAU * a); P = pose(m, neck=(1.6 * s(2 * u + .1), 0, 0, 0), head=(-1.6 * s(2 * u + .1), 1.6 * s(u), 0), lid=blink(d, (30,), 5), coil=.8); add(P, "body", x=.8 * s(2 * u), y=3 * s(u), z=2.4 * s(u), m=(0, 1.6 * abs(s(u)), 0)); add(P, "neck1", y=-3 * s(u)); add(P, "neck0", z=-2.4 * s(u))
    for i in range(8): add(P, f"tail{i}", y=(1.6 + .75 * i) * s(u - .07 * i - .1), x=.5 * s(2 * u - .1 * i))
    for i in range(5): add(P, f"weed{i}", x=9 * s(2 * u - .2 - .1 * i))
    for n, q in (("R", 0), ("L", .5)): add(P, "U" + n, x=6 * s(u + q)); add(P, "W" + n, x=6 * s(u + q - .15)); add(P, f"C{n}00", x=5 * s(u + q - .25))
    add(P, "pouch", x=3 * s(2 * u - .2)); return legs2(m, P, u, 44, 9, .6)
def lurk(m, t): P = stalk(m, 1, lid=blink(t * 44, (26,), 4)); add(P, "neck1", x=-6); add(P, "neck2", y=-6 + 8 * ease(.4, .9, t)); add(P, "head", y=-10 + 16 * ease(.4, .9, t)); arm(m, P, 1, (22, 66 + 2 * math.sin(TAU * t), -88), (-.05, -.1, -1)); arm(m, P, -1, (-20, 56, -82), (.05, -.5, -.85)); return soft(P, m, t, 5)
def fish_hook(m, t):
    """waits, then the arm goes in and comes out: the thumb claw is the hook"""
    P = pose(m, mixd(CALM, STALK, 1), lid=blink(t * 44, (40,), 3), coil=.25); w = way(t, (0, (20, 66, -90)), (.18, (24, 80, -78)), (.32, (16, 34, -98)), (.42, (15, 36, -96)), (.62, (17, 92, -92)), (1, (15, 88, -90))); h = way(t, (0, (-.05, -.1, -1)), (.18, (.1, .35, -.95)), (.32, (-.1, -.75, -.65)), (.62, (-.35, .1, -.95)), (1, (-.35, .02, -.95))); arm(m, P, 1, w, h, (.8, -.6, .1)); arm(m, P, -1, (-20, 58, -84), (.05, -.45, -.85)); c = ease(.28, .4, t); [add(P, f"CL0{i}", x=-7 * c) for i in range(6)]
    dn = ease(.16, .32, t) * (1 - ease(.42, .62, t)); up = ease(.44, .66, t); add(P, "body", x=-3 - 5 * dn + 6 * up); add(P, "neck0", x=-19 + 9 * up); add(P, "neck1", x=-12 + 7 * up); add(P, "neck3", x=8); add(P, "head", x=15 - 10 * up, y=-10 * up); add(P, "jaw", x=-6 * dn - 14 * up); add(P, "tail0", x=5 * dn); return soft(P, m, t, 4 + 5 * dn)
def strip(m, t, n=4):
    """holds it with one claw and scrapes with the other"""
    a = TAU * n * t; P = pose(m, mixd(CALM, STALK, 1), lid=blink(t * 48, (22,), 4), jaw=5, coil=.35); add(P, "body", x=3); add(P, "neck0", x=-12); add(P, "neck1", x=-10); add(P, "neck3", x=4); add(P, "head", x=4 + 2 * math.sin(a), y=-12); arm(m, P, 1, (15, 86, -90), (-.35, .02, -.95), (.8, -.6, .1)); [add(P, f"CL0{i}", x=-7) for i in range(6)]
    arm(m, P, -1, (-19 + 5 * math.cos(a), 92 + 9 * math.sin(a), -88 - 5 * math.cos(a)), (.4, -.1 - .2 * math.cos(a), -.9)); return soft(P, m, t, 5)
def burst(m, t):
    """nothing but eyes and back; then all of it at once, and the jaws shut"""
    u = ease(.3, .37, t) * (1 - ease(.9, .99, t)); sn = ease(.6, .635, t) * (1 - ease(.72, .8, t)); bk = ease(.52, .59, t) * (1 - ease(.6, .63, t)); sh = u * ease(.36, .4, t) * (1 - ease(.5, .54, t)); P = menace(m, u, lid=blink(t * 80, (12, 76), 4)); lo = 1 - u
    add(P, "neck0", x=-16 * lo - 26 * sn + 8 * bk); add(P, "neck1", x=-10 * lo - 12 * sn); add(P, "neck3", x=8 * lo + 14 * sn); add(P, "head", x=17 * lo + 16 * sn, y=-14 * lo + 5 * sh * math.sin(TAU * 5 * t), z=3 * sh * math.sin(TAU * 7 * t)); P["jaw"] = r(P["jaw"][0][0] * (1 - .92 * sn) - 4 * bk + 2 * sh * math.sin(TAU * 15 * t)); add(P, "body", x=-10 * sn + 4 * bk, m=(0, 0, -16 * sn))
    for k, n in SIDES: add(P, "U" + n, x=-14 * sn + 12 * bk, y=k * 8 * sn); add(P, "F" + n, x=-16 * sn); add(P, "W" + n, x=-20 * sn)
    return soft(P, m, t, 5 + 5 * u)
def watch(m, t):
    """stone still; only the head: one eye on you, then the other, to judge how far you are"""
    y = keys(t, (0, 0), (.1, 1), (.4, -1), (.72, 1), (.9, 0), d=.035); P = pose(m, head=(-4 * abs(y), 62 * y, -17 * y), lid=blink(t * 120, (44, 100), 5))
    add(P, "neck4", y=9 * y); add(P, "neck5", y=12 * y); add(P, "head", x=5 * keys(t, (0, 0), (.24, 1), (.34, 0), (.56, 1), (.66, 0), d=.02)); return soft(P, m, t, 2)
def snap(m, t):
    """draws back a finger's width, then the whole neck at once; one bite and it is coiled again. The blow lands at .5"""
    draw = ease(.12, .38, t) * (1 - ease(.4, .46, t)); go = ease(.41, .5, t) * (1 - ease(.64, .92, t)); gape = ease(.26, .44, t) * (1 - ease(.48, .52, t))
    P = pose(m, coil=1 + .16 * draw - 1.08 * go, jaw=46 * gape); add(P, "neck0", x=-14 * go); add(P, "neck2", x=-4 * go); add(P, "head", x=8 * go); add(P, "body", x=3 * draw - 9 * go, m=(0, 0, 4 * draw - 17 * go))
    for k, n in SIDES: add(P, "U" + n, x=-24 * go); add(P, "F" + n, x=-10 * go)
    return soft(P, m, t, 3 + 4 * go)
def berserk(m, t):
    """the young are in danger and nothing of the calm animal is left: head thrown up, jaws torn open, screaming, lunging anywhere"""
    s = lambda n, q=0.0: math.sin(TAU * (n * t - q)); lunge = max(0, s(3)) ** .7; rear = max(0, -s(3)) ** .7
    P = pose(m, mixd(CALM, ((.75, -.1, -.65), (.6, .55, -.6), (-.1, .25, -.96)), .9), coil=.55 - .5 * lunge + .25 * rear, jaw=58 + 10 * s(9) + 8 * rear, grip=-4)
    add(P, "body", x=9 * rear - 8 * lunge, y=9 * s(2), m=(0, 0, -12 * lunge)); add(P, "neck0", x=12 * rear - 8 * lunge, y=16 * s(2, .1)); add(P, "neck2", y=13 * s(3, .2)); add(P, "neck4", y=12 * s(3, .35), x=10 * rear)
    add(P, "head", x=34 * rear - 4, y=20 * s(5), z=16 * s(7))
    for k, n in SIDES: add(P, "U" + n, x=16 * s(6, .25 * k), y=k * 10 * s(3)); add(P, "F" + n, x=18 * s(6, .25 * k + .2))
    for i in range(8): add(P, f"tail{i}", y=(5 + 1.8 * i) * s(3, .09 * i), x=-1.5 * rear)
    add(P, "pouch", x=6 * s(9, .1)); return P
def swim(m, t):
    """arms folded back, the tail does the work; the wave grows towards its end"""
    P = pose(m, mixd(CALM, STALK, 0), lid=blink(t * 48, (20,), 4), coil=.15); s = lambda q: math.sin(TAU * (2 * t - q))
    for k, n in SIDES: aim(m, P, "U" + n, (.45 * k, -.45, .7)); aim(m, P, "F" + n, (.2 * k, -.2, .95)); aim(m, P, "W" + n, (.08 * k, -.05, 1)); K1 = 9 * s(.25 * (k > 0)); P["T" + n] = r(-58 + K1); P["S" + n] = r(16 - K1); P["M" + n] = r(-34 + K1); P["P" + n] = r(-52)
    for i in range(8): add(P, f"tail{i}", x=1.2, y=(3 + 2.3 * i) * s(.11 * i))
    add(P, "body", x=-3 + .8 * s(.2), y=-3.4 * s(-.1), z=2 * s(.1)); add(P, "neck0", x=-24, y=2.6 * s(-.05)); add(P, "neck1", x=2); add(P, "neck2", x=12); add(P, "neck3", x=14, y=2 * s(0)); add(P, "head", x=-2, y=2 * s(.05)); [add(P, f"weed{i}", x=70, y=8 * s(.3)) for i in range(5)]; return P
HERE = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    (HERE / "pictures").mkdir(exist_ok=True); a, b, c, y = beast(), beast("mud"), beast("heron"), beast(young=True); [print(n, m.stats()) for n, m in (("river", a), ("mud", b), ("heron", c), ("young", y))]
    sheet([framed(D.items(m, P), yaw, 9, 720, 430) for m, P, yaw in ((a, pose(a), 118), (b, pose(b), 118), (c, pose(c), 118), (a, menace(a), 146), (a, swim(a, .2), 104), (y, pose(y), 118))], 3, HERE / "pictures" / "baryonyx.webp")
