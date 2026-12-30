#!/usr/bin/env python3
"""The temple complex of Mars as maps, from the real blocks: from the air, its two storeys, a cut from the side, and hell.   python3 tools/mars_map.py OUT.png"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "QoL_BP")]
import mars_tomb as T, mars_hell as H
from tomb_view import RGB
F = lambda n, b=True: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), n)
S, M, BG = 6, 40, (20, 17, 19)                                    # pixels a block, margin
GOLD, GREEN, CREAM = (255, 214, 60), (90, 240, 120), (255, 232, 196)
STOPS = [("You land here, among the aliens", 0, 145, 0), ("Steps between the sphinxes, balcony", 0, 123, 36), ("Passage down inside the cliff, left or right", 12, 80, 20), ("Bridge, 4 gun aliens", 0, 59, 66), ("Court and front door", 0, 59, 100), ("Columned hall. Its great door is only painted", 0, 60, 132), ("Stairs down in both corners: take the EAST one", 11, 52, 152),
         ("Robbed tomb: break the gravel in its far wall", 11, 47, 165), ("Room of the scales. Ladder inside the gold altar", 0, 47, 182), ("Low passage west", -17, 42, 183), ("Gallery up, 44 steps", -34, 62, 178), ("Hall of the coffin, under the black pyramid", 0, 86, 172), ("Stair of bones, down the hole", 0, 74, 192), ("Gate of hell", 0, 63, 209)]
HELL = [("Balcony over hell", 0, 223), ("The spine, a stair", 26, 261), ("Avenue of ribs", 0, 330), ("Summoning place on the black lake", 0, 403), ("Burning town, 4 chests", -62, 482), ("The skull, 3 chests in its mouth", 0, 483)]
OUT = [(0, 0), (0, 36)]; LOWER = [(12, 34), (12, 46), (0, 46), (0, 140), (11, 146), (11, 172), (0, 182), (-24, 183), (-24, 202), (-34, 202), (-34, 178)]; UPPER = [(0, 36), (6, 34), (6, 3), (12, 3), (12, 34)]; UPPER2 = [(-34, 178), (-34, 153), (0, 153), (0, 209)]
ROUTE_HELL = [(0, 212), (0, 232), (18, 247), (26, 261), (16, 277), (0, 291), (-14, 302), (0, 312), (0, 403), (0, 483)]
ROOMS = [((-20, -25, 22, 0), (170, 128, 84)), ((36, 118, 62, 160), (150, 214, 170)), ((-16, 158, -6, 169), (226, 120, 100)), ((-21, 177, -13, 186), (226, 120, 100)), ((-13, 173, 13, 194), (240, 196, 92)), ((-14, 118, 14, 145), CREAM), ((-18, 163, 18, 209), (240, 196, 92))]
def dot(d, x, y, k, r=17, col=GOLD): d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=(0, 0, 0), width=3); d.text((x, y), str(k), font=F(20 if k in list("ABCDEF") or k < 10 else 17), fill=(0, 0, 0), anchor="mm")
def say(d, x, y, t, size=22, col=(255, 255, 255), a="mm"): d.multiline_text((x, y), t, font=F(size), fill=col, stroke_width=3, stroke_fill=(0, 0, 0), anchor=a, align="center", spacing=2)
def line(d, pts):
    d.line(pts, fill=(16, 16, 16), width=11, joint="curve"); d.line(pts, fill=GREEN, width=6, joint="curve")
def main(out):
    T.master(); H.build(); T.HS = T.surface_of(H); mask = H.written() > 0; full = np.where(T.grid > 0, T.grid, T.ground); base = [n.split("{")[0] for n in T.names]
    col = np.array([(158, 194, 232)] * 2 + [next((RGB[k] for k in (b, b.replace("_slab", ""), b.replace("_stairs", "")) if k in RGB), (150, 100, 70)) for b in base[2:]], float)
    Y = np.arange(T.NY); hy = T.NY - 1 - (full > 1)[:, :, ::-1].argmax(2); tid = np.take_along_axis(full, hy[..., None], 2)[..., 0]
    gx, gz = np.gradient(hy.astype(float)); sh = np.clip(1 + (gx + gz) * .16, .5, 1.3) * (.62 + .42 * np.clip(hy / 150, 0, 1.1)); air_view = np.clip(col[tid] * sh[..., None], 0, 255)
    inside = (T.grid == 1) & (Y[None, None] < np.asarray(T.heights)[..., None] - 3); floor = inside.copy(); floor[:, :, 1:] &= ~inside[:, :, :-1]; floor[:, :, :-1] &= inside[:, :, 1:]; floor[:, 47 + T.ZA:118 + T.ZA] = False; floor[:, 118 + T.ZA:124 + T.ZA, 73:] = False      # the court and the carved front are open air
    X0, X1 = -66, 66; a0, a1 = X0 + T.XA, X1 + T.XA; wide = T.NZ * S; W = wide + 2 * M
    def storey(lo, hi):
        f = floor[:, :, lo:hi]; has = f.any(2); y = lo + f.argmax(2); im = air_view * .3
        tint = np.full((T.NX, T.NZ, 3), (206, 186, 160), float)
        for (x1, z1, x2, z2), c in ROOMS: tint[x1 + T.XA:x2 + T.XA + 1, max(0, z1 + T.ZA):z2 + T.ZA + 1] = c
        near = np.zeros_like(has)
        for q, w in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)): near |= np.roll(has, (q, w), (0, 1))
        im[near & ~has] = (12, 10, 12); step = (y % 2) * .1; im[has] = (tint * (.72 + .3 * (y - lo) / (hi - lo) - step)[..., None])[has]; return im
    def panel(im, title, note, crop=(X0, X1)):
        p = Image.fromarray(np.clip(im[crop[0] + T.XA:crop[1] + T.XA], 0, 255).astype(np.uint8)).resize((wide, (crop[1] - crop[0]) * S), 0); return p, title, note, crop
    cut = side(full, col, inside)
    rows = [panel(air_view, "FROM THE AIR", "north is left, you walk to the right"), panel(storey(40, 73), "INSIDE, LOWER STOREY", "y 40 to 72"), panel(storey(73, 122), "INSIDE, UPPER STOREY", "y 73 to 121", (-44, 26))]
    height = sum(p.size[1] + 86 for p, *_ in rows) + cut.size[1] + 86 + 8 * 40 + 30 + 86 + 1024 + 30; im = Image.new("RGB", (W, height), BG); d = ImageDraw.Draw(im); tops = []; y = 0
    def head(y, t, n): d.text((M, y + 24), t, font=F(36), fill=CREAM); d.text((M + d.textlength(t, font=F(36)) + 24, y + 36), n, font=F(24, False), fill=(200, 180, 160))
    for p, t, n, c in rows: head(y, t, n); im.paste(p, (M, y + 78)); tops.append((y + 78, c[0])); y += p.size[1] + 86
    head(y, "FROM THE SIDE", "cut through the middle; paler rooms lie beside it"); im.paste(cut, (M, y + 78)); cy = y + 78; y += cut.size[1] + 86
    at = lambda k, x, z: (M + (z + T.ZA + .5) * S, tops[k][0] + (x - tops[k][1] + .5) * S)
    line(d, [at(0, *p) for p in OUT]); line(d, [at(1, *p) for p in LOWER]); line(d, [at(2, *p) for p in UPPER]); line(d, [at(2, *p) for p in UPPER2])
    for k, i in ((1, 0), (2, 0), (3, 2), (4, 0), (5, 0), (4, 1), (5, 1), (6, 1), (7, 1), (8, 1), (9, 1), (10, 1), (11, 2), (12, 2), (13, 2), (14, 2)): _, x, _, z = STOPS[k - 1]; dot(d, *at(i, x, z), k)
    for t, k, x, z, s in (("alien town", 0, -44, -4, 24), ("alien town", 0, 58, -4, 24), ("sphinx", 0, -13, 24, 18), ("canyon", 0, -46, 58, 30), ("bridge", 0, 9, 62, 22), ("spur", 0, 200, 0, 1), ("kings", 0, 14, 111, 18), ("pyramid", 0, -34, 94, 20), ("pyramid", 0, 34, 94, 20), ("pyramid", 0, -54, 172, 22), ("pyramid", 0, 54, 172, 22), ("BLACK PYRAMID", 0, 0, 189, 28),
                         ("mines, three floors", 1, -26, -11, 22), ("way to the mines", 1, -7, 24, 20), ("side tomb", 1, -24, 134, 18), ("cells", 1, 29, 146, 18), ("alien camp", 1, 60, 135, 22), ("TRAP", 1, -20, 164, 20), ("silverfish", 1, -26, 180, 18), ("dead end", 1, 18, 184, 18), ("pillared way", 2, -41, 143, 18), ("treasure", 2, -21, 205, 18), ("treasure", 2, 21, 205, 18)):
        if k < 9 and x < 100: say(d, *at(k, x, z), t, s)
    for k, (t, x, yy, z) in enumerate(STOPS, 1): dot(d, M + (z + T.ZA) * S, cy + (178 - yy) * S - (4 if k != 9 else 10), k)
    for t, z, yy in (("ALIEN TOWN", 4, 160), ("MINES", -14, 78), ("CANYON", 66, 30), ("BLACK PYRAMID", 160, 168), ("to hell", 226, 72)): say(d, M + (z + T.ZA) * S, cy + (178 - yy) * S, t, 26)
    y += 26
    for k, (t, *_) in enumerate(STOPS): x, q = M + 18 + (k // 7) * (W // 2), y + (k % 7) * 40; dot(d, x, q, k + 1, 16); d.text((x + 30, q), t, font=F(23, False), fill=(240, 230, 215), anchor="lm")
    y += 7 * 40; head(y - 10, "HELL, BEHIND THE GATE", "seen from above without its roof; the whole hall is 256 x 320 blocks"); hell, hx, hz = under(mask); y += 78; im.paste(hell, (M, y)); q = lambda x, z: (M + (z - hz + .5) * 4, y + (x - hx + .5) * 4); line(d, [q(*p) for p in ROUTE_HELL])
    for k, (t, x, z) in enumerate(HELL): dot(d, *q(x, z), "ABCDEF"[k], 20, (255, 120, 90)); u, v = M + hell.size[0] + 36, y + 60 + k * 74; dot(d, u, v, "ABCDEF"[k], 20, (255, 120, 90)); d.multiline_text((u + 32, v), wrap(t, 17), font=F(22, False), fill=(240, 230, 215), anchor="lm", spacing=2)
    im.crop((0, 0, W, y + hell.size[1] + 30)).quantize(200).save(out, optimize=True)
def wrap(t, n):
    r = [""]
    for w in t.split():
        if len(r[-1]) + len(w) > n: r.append("")
        r[-1] += (" " if r[-1] else "") + w
    return "\n".join(r)
def side(full, col, inside):
    ax = full[T.XA]; im = col[ax].astype(np.uint8); nat = np.asarray(T.heights)[T.XA]; Y = np.arange(T.NY)[None]; deep = inside[T.XA - 38:T.XA + 62].any(0)
    im[(ax == 1) & (Y < nat[:, None])] = (255, 236, 196); z = np.arange(T.NZ)[:, None] - T.ZA; im[deep & (ax != 1) & ((z < 47) | (z > 118))] = (222, 170, 112); im[:, 0:2] = (40, 36, 36)
    return Image.fromarray(im.transpose(1, 0, 2)[::-1][T.NY - 178:T.NY - 20]).resize((T.NZ * S, 158 * S), 0)
def under(mask):
    hc = np.array([v[1] for v in H.C.values()], float); out = np.full((H.NX, H.NZ, 3), BG, float)
    for x in range(H.NX):
        for z in range(7, H.NZ):
            c = H.g[x, :64, z]
            if (H.g[x, :, z] == 0).any() and mask[x, :, z].any(): y = int(np.nonzero(c)[0].max()) if (c == 0).any() else 0; q = int(np.argmax(c == 0)) - 1; h = y if y < 63 else max(q, 0); out[x, z] = np.minimum(255, hc[c[h]] * (.95 + h / 110) + 8)
    return Image.fromarray(out.astype(np.uint8)).resize((H.NZ * 4, H.NX * 4), 0), H.OX, H.OZ
if __name__ == "__main__": main(sys.argv[1])
