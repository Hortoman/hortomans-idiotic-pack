#!/usr/bin/env python3
"""The way from the landing to the summoning place as two maps, from the real blocks: cut from the side, and from above.   python3 tools/mars_map.py OUT.png"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "QoL_BP")]
import mars_tomb as T, mars_hell as H
from tomb_view import RGB
F = lambda n, b=True: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), n)
STOPS = [("You land here, in the alien town", (0, 145, 0)), ("Steps down, between the sphinxes", (0, 132, 23)), ("Balcony: first look at the temple", (0, 123, 36)), ("Passage left or right, down inside the cliff", (12, 75, 20)), ("Bridge over the canyon", (0, 59, 66)), ("Temple court and front door", (0, 59, 100)),
         ("Columned hall. East: alien camp and cells", (0, 60, 132)), ("Stairs in both back corners. Take the EAST one", (11, 52, 152)), ("Break the gravel in its far wall", (11, 47, 168)), ("Room of the scales. Ladder inside the gold altar", (0, 47, 182)), ("Low passage west, then the long gallery up", (-34, 62, 178)), ("Hall of the coffin, right under the black pyramid", (0, 86, 170)),
         ("Down the hole in front of the coffin", (0, 74, 192)), ("Gate, and the balcony over hell", (0, 63, 223)), ("Down the spine, through the ribs", (0, 20, 330)), ("Summoning place on the black lake", (0, 21, 403)), ("The burning town and the skull. Best chest in its mouth", (0, 14, 483))]
WAY = [(0, 0), (0, 36), (6, 34), (6, 3), (12, 3), (12, 46), (0, 46), (0, 146), (11, 146), (11, 172), (0, 182), (-24, 183), (-24, 202), (-34, 202), (-34, 153), (0, 153), (0, 212), (0, 232), (18, 247), (26, 261), (16, 277), (0, 291), (-14, 302), (0, 312), (0, 403), (0, 483)]
Z0, Z1, S = -33, 527, 3
def main(out):
    T.master(); H.build(); full = np.where(T.grid > 0, T.grid, T.ground); base = [n.split("{")[0] for n in T.names]
    col = np.array([(158, 194, 232), (158, 194, 232)] + [next((RGB[k] for k in (b, b.replace("_slab", ""), b.replace("_stairs", "")) if k in RGB), (150, 100, 70)) for b in base[2:]], np.uint8); hc = np.array([v[1] for v in H.C.values()], np.uint8)
    n = Z1 - Z0; side = np.zeros((200, n, 3), np.uint8); side[:] = (158, 194, 232); side[-4:] = (40, 36, 36)
    ax = full[T.XA]; side[200 - T.NY:, :T.NZ] = col[ax.T[::-1]]                          # the cut along the axis
    rock = np.array((150, 84, 50)); h2 = [T.HS[0 - H.OX, z] if 0 <= z < H.NZ else 125 for z in range(Z0 - H.OZ, Z1 - H.OZ)]
    for i in range(T.NZ, n): side[200 - int(h2[i]) - 1:196, i] = rock
    nat = T.heights[T.XA, :]
    deep = (T.grid[T.XA - 38:T.XA + 39] == 1).any(0)                                     # rooms beside the axis shine through, paler
    for z in range(T.NZ):
        for y in range(1, T.NY):
            if y <= nat[z] - 3 or ax[z, y] == 1 and y < nat[z]:
                if ax[z, y] == 1: side[199 - y, z] = (255, 236, 196)
                elif deep[z, y] and (z + Z0 < 47 or z + Z0 > 118): side[199 - y, z] = (226, 176, 120)
    hs = H.g[-H.OX]; view = hs.copy()
    for z in range(7, H.NZ):
        a = z + H.OZ - Z0
        if a >= n: break
        for y in range(3, H.NY):
            if H.written_mask[-H.OX, y, z]: side[199 - y, a] = hc[hs[y, z]] if hs[y, z] else (96, 22, 14)
    side = Image.fromarray(side).resize((n * S, 200 * S), 0)
    # from above: the surface, and below the rock what is dug out
    W = 260; top = np.zeros((W, n, 3), np.uint8); top[:] = (120, 70, 44); mid = W // 2
    for x in range(-T.XA, T.NX - T.XA):
        for z in range(T.NZ):
            c = full[x + T.XA, z] > 1; y = T.NY - 1 - int(c[::-1].argmax()); v = col[full[x + T.XA, z, y]].astype(float) * (.55 + .45 * min(1, y / 145)); d = (T.grid[x + T.XA, z, 38:100] == 1).any() and z + Z0 > 118; top[mid + x, z] = (255, 226, 180) if d else v
    for x in range(H.NX):
        for z in range(7, H.NZ):
            a = z + H.OZ - Z0; c = H.g[x, :64, z]
            if a < n and (H.g[x, :, z] == 0).any() and not (a < T.NZ and top[mid + x + H.OX, a, 0] == 255 if 0 <= mid + x + H.OX < W else False):
                y = int(np.nonzero(c)[0].max()) if (c == 0).any() else 0; q = int(np.argmax(c == 0)) - 1; top[mid + x + H.OX, a] = np.minimum(255, hc[c[y if y < 63 else max(q, 0)]] * 1.25 + 8)
    top = Image.fromarray(top[::-1] if False else top).resize((n * S, W * S), 0)
    M = 30; wide = n * S + 2 * M; rows = (len(STOPS) + 1) // 2; im = Image.new("RGB", (wide, 2300), (24, 20, 22)); d = ImageDraw.Draw(im); im.paste(side, (M, 90)); py = 90 + 200 * S + 90; im.paste(top, (M, py))
    d.text((M, 24), "FROM THE SIDE, cut through the middle", font=F(38), fill=(255, 230, 190)); d.text((M, py - 58), "FROM ABOVE", font=F(38), fill=(255, 230, 190)); d.text((wide - M - 560, 34), "north  ->  south (you walk right)", font=F(28), fill=(200, 180, 160))
    pt = lambda x, z: (M + (z - Z0) * S, py + (mid + x) * S)
    d.line([pt(*p) for p in WAY], fill=(20, 20, 20), width=9, joint="curve"); d.line([pt(*p) for p in WAY], fill=(90, 240, 120), width=5, joint="curve")
    used = []
    def dot(x, y, k):
        while any(abs(x - a) < 34 and abs(y - b) < 34 for a, b in used): y -= 12
        used.append((x, y)); d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(255, 214, 60), outline=(0, 0, 0), width=3); d.text((x, y), str(k), font=F(21), fill=(0, 0, 0), anchor="mm")
    for k, (_, (x, y, z)) in enumerate(STOPS, 1): dot(M + (z - Z0) * S, 90 + (199 - y) * S, k)
    used.clear()
    for k, (_, (x, y, z)) in enumerate(STOPS, 1): dot(*pt(x, z), k)
    for t, z, y in (("ALIEN TOWN", 4, 178), ("CANYON", 66, 34), ("BLACK PYRAMID", 188, 182), ("HELL", 440, 88)): d.text((M + (z - Z0) * S, 90 + (199 - y) * S), t, font=F(28), fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), anchor="mm")
    y0 = py + W * S + 24
    for k, (t, _) in enumerate(STOPS):
        x, y = M + 18 + (k // rows) * (wide // 2), y0 + 18 + (k % rows) * 40; used.clear(); dot(x, y, k + 1); d.text((x + 32, y), t, font=F(25, False), fill=(240, 230, 215), anchor="lm")
    im.crop((0, 0, wide, y0 + rows * 40 + 16)).save(out)
if __name__ == "__main__":
    T.HS = T.surface_of(H); w = None
    b = H.build; H.build = lambda: (b(), setattr(H, "written_mask", H.written() > 0)); main(sys.argv[1])
