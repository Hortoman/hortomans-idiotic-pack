"""Head, bare skull and footprint of a beast, same camera. uv run ... python skulls.py <module> <out.png>"""
import importlib, sys
from kit import *
def panel3(mod, yaw=122, pitch=5, W=620, H=520):
    b = importlib.import_module(mod); m = b.beast(); P = b.SKULLPOSE; hd = m.under("head"); a = D.items(m, P, hd); V = framed(a, yaw, pitch, W, H, sky=WALL); s = framed_like(a, m.skull(P), yaw, pitch, W, H); return m, V, s
def framed_like(ref, items, yaw, pitch, W, H, pad=.06, sky=(58, 54, 52)):
    V = rot(pitch, 0, 0) @ rot(0, yaw, 0); p = np.array([V @ (R @ (c[0] + c[1] * A(i, j, l)) + t) for R, t, cs in ref for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1)])[:, :2]; lo, hi = p.min(0), p.max(0); s = min(W * (1 - 2 * pad) / (hi[0] - lo[0]), H * (1 - 2 * pad) / (hi[1] - lo[1])); c = (lo + hi) / 2
    return shot(items, yaw, pitch, s, W / 2 - c[0] * s, H / 2 + c[1] * s, W, H, sky=sky)
if __name__ == "__main__":
    m, a, s = panel3(sys.argv[1]); print(m.stats()); f, bad = m.fits(); print("skull inside head: %.1f %%" % (100 * f)); [print("  sticks out", *x) for x in bad]
    q = [a, s, framed_like(D.items(m, {}, m.under("head")), D.items(m, {}, m.under("head")), 180, 0, 620, 520, sky=WALL), framed_like(D.items(m, {}, m.under("head")), m.skull({}), 180, 0, 620, 520)]; sheet(q, 2, sys.argv[2])
