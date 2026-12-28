"""Colour and size variants: the same beast with its paint ramps swapped. No shape changes.
uv run -q --with pillow --with numpy python colours.py [grid] [herd]"""
import re, sys, types
from kit import *
FILES = {"diprotodon": "diprotodon_v3", "megatherium": "megatherium_v2", "thylacoleo": "thylacoleo_v2", "whollydooleya": "whollydooleya_v2", "palorchestes": "palorchestes_v2"}
OPAL = "1b2350 24608c 2fa39c 7fd6b0 e6c8ea"
# ramp name -> stops, dark to light; ramps not named keep their paint
COATS = {
 "diprotodon": [("ochre", {}), ("slate", {"OCH": "1a1c22 3a4048 6a7178 a2a6a6", "PLATE": "4a4a4c 7f7f7d b4b0a8"}), ("red earth", {"OCH": "24120f 5a2618 95482a cf8652", "DUST": "7a4a34 a06a4a"}), ("pale sand", {"OCH": "4a4034 86765c b8a582 e2d3b0"}), ("opal", {"OCH": OPAL, "PLATE": "2a4a78 4fb0b0 d8c0e8"})],
 "megatherium": [("sand", {}), ("chestnut", {"SAND": "240f0a 55241a 84402a b06a44", "PALE": "8a6248 c49a74"}), ("grey", {"SAND": "26282a 4e5152 7c7e7a aaa99e", "DARK": "16181a 3c3e40", "PALE": "8e8c84 cfccbf"}), ("mossy", {"SAND": "2c2a1a 565232 807c4e aea478", "PALE": "8e8660 cfc49c"}), ("opal", {"SAND": OPAL, "DARK": "141a40 2a5080", "PALE": "7fd6b0 f0dcf4"})],
 "thylacoleo": [("tawny", {}), ("ash", {"BACK": "1e2124 43484c 757a7a a9aca6", "PALE": "7a7a76 d8d6cc"}), ("rust", {"BACK": "2a120c 682c18 a65630 d89562", "PALE": "a07050 f0d8b4"}), ("soot", {"BACK": "0e0d10 1e1c20 332f32 544c4a", "PALE": "4a4240 8c7f74", "GLOVE": "0a090b 242022"}), ("opal", {"BACK": OPAL, "PALE": "7fd6b0 f4e4f6", "GLOVE": "121838 24507c"})],
 "whollydooleya": [("rust", {}), ("devil black", {"RUST": "0e0c10 1f1b20 383036 584c4e", "ASH": "2a2628 6a5e5e"}), ("dune", {"RUST": "4a3018 86602f b98d4e dcb87c", "ASH": "4a3c2c 8a745a"}), ("smoke", {"RUST": "24262c 4a4e56 787c80 a6a8a4", "ASH": "2e3034 74787a"}), ("opal", {"RUST": OPAL, "ASH": "24406c 5aa8a8", "CREAM": "9ed8d0 f6e6f8", "DUSK": "a8c8dc e6d4ee"})],
 "palorchestes": [("umber", {}), ("fox", {"UMBER": "2c120a 6a2c16 9c4c28 c87c4a", "ROAN": "1a100e 3a2018 5c3626", "BUFF": "8a5a34 dcae78"}), ("blue grey", {"UMBER": "181c22 38424c 62707a 929c9e", "ROAN": "20242a 465058 78828a", "BUFF": "6c7478 b4b8b2"}), ("tapir", {"UMBER": "0c0b0c 1c1a1b 302c2c 484040", "ROAN": "0e0d0e 2a2626 464040", "BUFF": "5a5650 a49c90"}), ("opal", {"UMBER": OPAL, "ROAN": "182050 2c80a0 9ad8c8", "BUFF": "7fd6b0 f0dcf4"})]}
def spread(stops, n):
    s = hexs(*stops.split()); t = np.linspace(0, len(s) - 1, n); i = np.minimum(t.astype(int), len(s) - 2)
    return s[i] + (s[i + 1] - s[i]) * (t - i)[:, None]
def dye(name, i):
    src = open(f"{OUT}/{FILES[name]}.py").read(); mod = types.ModuleType(f"{name}_{i}"); mod.__file__ = f"{OUT}/{FILES[name]}.py"; mod.spread = spread
    for k, stops in COATS[name][i][1].items():
        def swap(m): return f'{k} = spread("{stops}", {m.group(1).count(chr(34)) // 2})'
        src, n = re.subn(rf'(?<![A-Z]){k} = hexs\(([^)]*)\)', swap, src); assert n == 1, (name, k, n)
    exec(compile(src, mod.__file__, "exec"), mod.__dict__); return mod
def pose(m): return getattr(m, "WALK", None) or m.STAND
def grid():
    W, H = 360, 270; im = []
    for n in COATS:
        for i in range(5): m = dye(n, i); b = m.beast(); im.append(framed(ground(b, pose(m)), 128, 8, W, H, sky=WALL)); print(n, COATS[n][i][0], len([c for v in b.b.values() for c in v[2]]) if hasattr(b, "b") else "")
    sheet(im, 5, f"{OUT}/colours.png")
def herd():
    g = [(I, A(0, 0, 0), [cube(0, -8, 0, -300, 300, 1200, of(hexs("5f7a3c", "6c8a44", "7a994e", "88a758"), 0, .99, 2))])]; it = list(g)
    for i, k, x, z, yaw in ((3, .85, 125, 30, -10), (0, 1, 40, -20, 0), (2, 1.2, -75, 40, 8), (1, .5, -20, -95, 14)):
        m = dye("diprotodon", i); Q = rot(0, yaw, 0); it += [(Q @ R, Q @ t + A(x, 0, z), c) for R, t, c in ground(m.beast(), m.WALK, k=k)]
    framed(it[1:], 140, 9, 1100, 480, pad=.04, hz=170, soil=(122, 153, 78)).save(f"{OUT}/colours_herd.png")
if __name__ == "__main__":
    for a in sys.argv[1:] or ["grid", "herd"]: globals()[a]()
