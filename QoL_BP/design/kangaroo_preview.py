#!/usr/bin/env python3
"""Animated preview of the three kangaroo looks, drawn from their REAL mobspec files (geometry, box UV texture, idle / hop / sit animations). Run from QoL_BP: python3 design/kangaroo_preview.py"""
import base64, io, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H)
from make_kangaroo import LOOKS
from make_mobs import faces

def Rm(rx, ry, rz):   # game convention (design/pose.py): +x pitches the front DOWN
    a, b, c = math.radians(-rx), math.radians(ry), math.radians(-rz)
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X
def at(track, t, length):
    if track is None: return np.zeros(3)
    if isinstance(track, list): return np.array(track, float)
    ks = sorted((float(k), v) for k, v in track.items()); t = t % length
    if t <= ks[0][0]: return np.array(ks[0][1], float)
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t0 <= t <= t1: return np.array(v0, float) + (np.array(v1, float) - np.array(v0, float)) * ((t - t0) / (t1 - t0 or 1))
    return np.array(ks[-1][1], float)

class Model:
    def __init__(self, path):
        s = json.load(open(path)); self.tex = Image.open(io.BytesIO(base64.b64decode(s["texture"]["png"].split(",", 1)[1]))).convert("RGBA")
        self.bones = {b["name"]: b for b in s["files"]["geometry"]["minecraft:geometry"][0]["bones"]}
        self.anims = {k.split(".")[-1]: v for k, v in s["files"]["animation"]["animations"].items()}
        self.quads = []
        for name, bone in self.bones.items():
            for c in bone["cubes"]:
                o = np.array(c["origin"], float); sx, sy, sz = c["size"]; w, h, d = (math.ceil(v) for v in c["size"]); F = faces(c["uv"][0], c["uv"][1], w, h, d)
                # face: (corner at texel 0,0 ; across ; down ; normal)
                P = {"front": (o + (sx, sy, 0), (-sx, 0, 0), (0, -sy, 0), (0, 0, -1)), "back": (o + (0, sy, sz), (sx, 0, 0), (0, -sy, 0), (0, 0, 1)),
                     "left": (o + (sx, sy, sz), (0, 0, -sz), (0, -sy, 0), (1, 0, 0)), "right": (o + (0, sy, 0), (0, 0, sz), (0, -sy, 0), (-1, 0, 0)),
                     "top": (o + (sx, sy, sz), (-sx, 0, 0), (0, 0, -sz), (0, 1, 0)), "bottom": (o + (sx, 0, 0), (-sx, 0, 0), (0, 0, sz), (0, -1, 0))}
                for f, (p0, du, dv, n) in P.items():
                    fx, fy, fw, fh = F[f]; p0, du, dv = np.array(p0, float), np.array(du, float), np.array(dv, float)
                    for i in range(fw):
                        for j in range(fh):
                            col = self.tex.getpixel((fx + i, fy + j))
                            if col[3] == 0: continue
                            pts = [p0 + du * (a / fw) + dv * (b / fh) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                            self.quads.append((name, np.array(pts), np.array(n, float), col[:3]))
    def draw(self, anim, t, yaw, W, Hh, S):
        a = self.anims[anim]; length = a.get("animation_length", 1.0); M = {}
        def mat(name):
            if name not in M:
                b = self.bones[name]; tr = a["bones"].get(name, {}); R = Rm(*at(tr.get("rotation"), t, length)); pv = np.array(b["pivot"], float)
                T = pv - R @ pv + at(tr.get("position"), t, length)
                if "parent" in b:
                    PR, PT = mat(b["parent"]); R, T = PR @ R, PR @ T + PT
                M[name] = (R, T)
            return M[name]
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); V = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); tilt = Rm(12, 0, 0)
        V = tilt @ V; out = []
        for name, pts, n, col in self.quads:
            R, T = mat(name); nn = V @ R @ n
            if nn[2] >= 0: continue
            p = (V @ (R @ pts.T + T[:, None])).T
            light = 0.62 + 0.38 * max(0, float(nn @ np.array([0.3, 0.6, -0.74])))
            out.append((p[:, 2].mean(), [(W / 2 - x * S, Hh - 34 - y * S) for x, y, _ in p], tuple(int(c * light) for c in col)))
        im = Image.new("RGB", (W, Hh), (132, 176, 214)); d = ImageDraw.Draw(im)
        d.rectangle([0, Hh - 62, W, Hh], fill=(176, 140, 86)); d.ellipse([W / 2 - 17 * S, Hh - 44, W / 2 + 17 * S, Hh - 20], fill=(140, 110, 68))
        for _, poly, col in sorted(out, key=lambda q: -q[0]): d.polygon(poly, fill=col, outline=col)
        return im

def main():
    paths = {"red": "mobspecs/kangaroo.mobspec.json", "grey": "design/kangaroo_grey.mobspec.json", "boxer": "design/kangaroo_boxer.mobspec.json"}
    models = {k: Model(os.path.join(H, p)) for k, p in paths.items()}
    W, Hh, S = 360, 380, 5.2; font = ImageFont.load_default(size=16); big = ImageFont.load_default(size=22)
    plan = [("idle", "standing", i * 0.1) for i in range(40)] + [("walk", "hopping", i * 0.07) for i in range(30)] + [("sit", "sitting", 0.0)] * 15
    frames = []
    for anim, label, t in plan:
        im = Image.new("RGB", (W * 3, Hh + 40), (24, 20, 24)); d = ImageDraw.Draw(im)
        for i, k in enumerate(paths):
            im.paste(models[k].draw(anim, t, 55, W, Hh, S), (i * W, 40)); d.text((i * W + 10, 10), LOOKS[k]["title"], fill=(240, 240, 240), font=font)
        d.text((12, 50), label, fill=(20, 20, 30), font=big); frames.append(im)
    out = os.path.join(H, "..", "images")
    pal = frames[0].quantize(colors=200)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(os.path.join(out, "kangaroo_options.gif"), save_all=True, append_images=q[1:], duration=[100] * 40 + [70] * 30 + [100] * 15, loop=0)
    still = Image.new("RGB", (W * 3, Hh * 3 + 40), (24, 20, 24)); d = ImageDraw.Draw(still)
    for i, k in enumerate(paths):
        d.text((i * W + 10, 10), LOOKS[k]["title"], fill=(240, 240, 240), font=font)
        for row, (yaw, anim) in enumerate(((10, "idle"), (90, "idle"), (55, "sit"))): still.paste(models[k].draw(anim, 0.0, yaw, W, Hh, S), (i * W, 40 + row * Hh))
    still.save(os.path.join(out, "kangaroo_options.png")); print("preview made", len(frames), "frames")
if __name__ == "__main__": main()
