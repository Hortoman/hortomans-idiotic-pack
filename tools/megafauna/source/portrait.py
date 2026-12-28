"""The seven together: family portrait, coats, heads over skulls over prints, and one scene each for pangolin and echidna.
uv run -q --with pillow --with numpy python portrait.py [family] [coats] [museum] [scenes]"""
import sys
from kit import *
import family as Fm, colours as C, pangolin_v2 as PG, echidna_v2 as EC
import thylacoleo_v2 as TH, whollydooleya_v2 as WD, palorchestes_v2 as PA, diprotodon_v3 as DI, megatherium_v2 as ME
from echidna_v1 import beside, trunk, earth
from pangolin_v2 import at, grass
SCALE = dict(diprotodon=.5, megatherium=.5, thylacoleo=.5, whollydooleya=1 / 3, palorchestes=.5, pangolin=.6, echidna=.6)   # scripts.scale of each exported client file
ORDER = ("diprotodon", "megatherium", "thylacoleo", "whollydooleya", "palorchestes", "pangolin", "echidna")                  # order of the plates
LAWN = dict(sky=SKY, soil=(122, 153, 78))
REDWOOD = lambda x, y, z: ramp(hexs("4a2417", "62301d", "7c4027", "935236"), .5 + .6 * (hair(x + z, y, z, 1, 9) - .5) + .2 * (noise(x, y, z) - .5))
CHAR = of(hexs("1c1310", "271a15", "33211a"), 0, .99, 3)
def giant(x, z, w=80, h=400, yaw=0):
    """a redwood five blocks wide with its burnt room"""
    b = [cube(0, 0, h, -w / 2, w / 2, w, REDWOOD), cube(0, 0, 22, -w / 2 - 5, w / 2 + 5, w + 10, REDWOOD), *[cube(4, y0, y1, -w / 2 - 5.6, -w / 2 - 4, q, CHAR) for y0, y1, q in ((0, 26, 28), (26, 36, 22), (36, 44, 14), (44, 52, 6))]]; return at([(I, A(*Z), b)], x, z, yaw)
def fern(x, z, s): return at([(I, A(*Z), [cube(dx, 0, h, dz, dz + 1.6, 1.6, of(hexs("35602c", "437a34", "57913f"), 0, .99)) for dx, dz, h in ((-4, 0, 7), (-2, 2, 11), (0, -1, 13), (2, 1, 10), (4, -2, 6), (1, 4, 8))])], x, z, s * 40)
def edge(cy, sc, pitch, far): return round(cy - far * math.sin(math.radians(pitch)) * sc) + 1   # where the lawn ends on screen
def family():
    """everybody at the size of the game; larger depth is nearer"""
    yaw, pitch, sc, cy, far = 142, 13, 7.1, 545, 210; it = grass(yaw, far, 1200)
    put_ = lambda g, sx, d, t=0: at(g, *beside(sx, d, yaw), t)
    small = lambda n, b, P: ground(b, P, k=SCALE[n])
    it += put_(giant(0, 0), -112, -150, 8) + put_(giant(0, 0, 64), 112, -160, -10) + put_(giant(0, 0, 48), 8, -186, 4)
    for sx, d, s in ((-62, -96, 1), (-50, -110, 2), (40, -112, 3), (54, -100, 4), (106, 6, 5), (-104, -32, 6), (104, 70, 7), (14, -96, 8), (-102, 78, 3)): it += put_(fern(0, 0, s), sx, d)
    it += put_(small("megatherium", ME.beast(), ME.WALK), -40, -62, 0) + put_(small("diprotodon", DI.beast(), DI.WALK), 66, -72, -4)
    it += put_(small("palorchestes", PA.beast(), PA.WALK), -70, 10, 0) + put_(ground(Fm.person(), {}), 10, -26, 14) + put_(small("thylacoleo", TH.beast(), TH.STAND), 62, 22, 0)
    it += put_(small("pangolin", PG.beast(), PG.WALK), -52, 74, -8) + put_(small("echidna", EC.wear(EC.beast()), EC.WALK), 14, 62, 0) + put_(small("whollydooleya", WD.beast(), WD.WALK), 74, 82, 0)
    shot(it, yaw, pitch, sc, 800, cy, 1600, 730, hz=edge(cy, sc, pitch, far), **LAWN).save(f"{OUT}/family7.png")
def coats():
    """the 25 accepted cells as they are, and ten new ones"""
    a = Image.open(f"{OUT}/colours.png").convert("RGB"); W, H = 360, 270; o = Image.new("RGB", (W * 5, H * 7), WALL); o.paste(a, (0, 0))
    for j, (n, M_) in enumerate((("pangolin", PG), ("echidna", EC))):
        for i, c in enumerate(M_.COATS):
            b = M_.beast(coat=c); b = EC.wear(b) if n == "echidna" else b; o.paste(framed(ground(b, M_.WALK), 128, 8, W, H, sky=WALL), (i * W, (5 + j) * H))
    o.save(f"{OUT}/colours7.png")
def museum():
    """living head, bare skull, prints: one column each"""
    from skulls import framed_like
    w, h = 300, 235; o = Image.new("RGB", (w * 7, h * 3), (58, 54, 52)); ph = 210
    B = dict(zip(ORDER, (DI, ME, TH, WD, PA, PG, EC)))
    for i, n in enumerate(ORDER):
        b = B[n]; m = b.beast(); m = EC.wear(m) if n == "echidna" else m; P = dict(b.IN if n in ("pangolin", "echidna") else b.SKULLPOSE)
        if n == "palorchestes": P.update(PA.TL(0, 0, 0, 0, 0, 0, out=.2))
        ref = D.items(m, P, m.under("head")); kw = dict(pad=.1, sky=(58, 54, 52)); o.paste(framed(ref, 122, 5, w, h, **kw), (i * w, 0)); o.paste(framed_like(ref, m.skull(P), 122, 5, w, h, **kw), (i * w, h))
        for j, x in enumerate(("FL3", "HL3")): q = m.sole(x, 147, ph, {"pangolin": 1.2, "echidna": 1.4}.get(n, .7)); o.paste(q, (i * w + 3 + j * 148, h * 2 + 10))
    o.save(f"{OUT}/museum7.png")
def scenes():
    """the same frame as the other five plates: 800 x 460"""
    far = 230; yaw, pitch, sc, cy = 150, 12, 3.5, 330; put_ = lambda g, sx, d, t=0: at(g, *beside(sx, d, yaw), t); m = PG.beast(); P = {**PG.WALK, "tail0": r(6)}
    it = grass(yaw, far) + put_(ground(m, P), 48, 26, 128 - yaw) + PG.person(*beside(-16, -34, yaw), 14) + put_(PG.closed(PG.ball(), 30, 24.5), -74, 10, 60)
    shot(it, yaw, pitch, sc, 400, cy, 800, 460, hz=edge(cy, sc, pitch, far), **LAWN).save(f"{OUT}/v2_pangolin.png")
    yaw, pitch, sc, cy = 128, 11, 4.9, 345; put_ = lambda g, sx, d, t=0: at(g, *beside(sx, d, yaw), t); far = 200
    it = grass(yaw, far) + put_(trunk() + ground(EC.wear(EC.beast()), EC.UP), -40, 6, -58) + put_(earth() + EC.free(EC.wear(EC.beast(coat="ember")), EC.SUNK), 46, 16) + EC.person(*beside(16, -30, yaw), 6)
    shot(it, yaw, pitch, sc, 395, cy, 800, 460, hz=edge(cy, sc, pitch, far), **LAWN).save(f"{OUT}/v2_echidna.png")
if __name__ == "__main__":
    for a in sys.argv[1:] or ["family", "coats", "museum", "scenes"]: globals()[a]()
