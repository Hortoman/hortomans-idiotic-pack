#!/usr/bin/env python3
"""img2sprite: a flat picture (clip art, logo, UFO ...) -> a cut-out texture for a FLAT sprite entity (one plane that the add-on turns to face the player).
Pipeline for sprite mobs (2.8.0, owner: "design an entity from an image, then a tool makes it work"):
  1. this tool: remove the background -> `qol_<name>.png` (transparent, cropped, sides a multiple of 4, longest side <= --max)
  2. QoL_BP/make_<name>.py (e.g. make_ufo.py): reads that texture's size and writes the plane geometry, the client entity and the behaviour entity.
Background removal: pictures from clip-art sites often have the grey/white CHECKERBOARD baked in as real pixels (no alpha). Every near-grey pixel that is connected to the picture border is background
(flood fill, so grey parts INSIDE the subject are kept as long as an outline separates them). A picture that already has alpha keeps it.
usage: python3 img2sprite.py picture.png out.png [--max 256] [--grey 6] [--min 225]"""
import sys, argparse
import numpy as np, cv2
from PIL import Image

def cut(path, grey=6, lo=225, erode=2):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA") or "transparency" in im.info:
        a = np.array(im.convert("RGBA"))
        if a[..., 3].min() < 250: return a   # real alpha: keep it
    rgb = np.array(im.convert("RGB")).astype(int)
    near = (rgb.max(2) - rgb.min(2) <= grey) & (rgb.min(2) >= lo)
    n, lab = cv2.connectedComponents(near.astype(np.uint8), connectivity=4)
    edge = set(lab[0].tolist() + lab[-1].tolist() + lab[:, 0].tolist() + lab[:, -1].tolist()) - {0}
    bg = np.isin(lab, list(edge))
    alpha = cv2.erode(np.where(bg, 0, 255).astype(np.uint8), np.ones((erode, erode), np.uint8))   # eats the light halo
    # keep the biggest piece (plus anything within 6 px of it): grey specks the flood fill could not reach are dropped
    n2, lab2, st, _ = cv2.connectedComponentsWithStats((cv2.dilate(alpha, np.ones((13, 13), np.uint8)) > 0).astype(np.uint8), connectivity=8)
    if n2 > 2: alpha[lab2 != 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))] = 0
    return np.dstack([rgb.astype(np.uint8), alpha])

def sprite(path, out, size=256, **kw):
    a = cut(path, **kw); ys, xs = np.where(a[..., 3] > 0)
    im = Image.fromarray(a).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    r = size / max(im.size); w, h = max(4, round(im.width * r / 4) * 4), max(4, round(im.height * r / 4) * 4)
    im = im.resize((w, h), Image.LANCZOS); im.save(out, optimize=True); return im.size

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("picture"); ap.add_argument("out"); ap.add_argument("--max", type=int, default=256); ap.add_argument("--grey", type=int, default=6); ap.add_argument("--min", type=int, default=225)
    a = ap.parse_args(); print("wrote", a.out, sprite(a.picture, a.out, a.max, grey=a.grey, lo=a.min))
