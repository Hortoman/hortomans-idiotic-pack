"""img2mob / common: image loading, background removal, palette. Conventions (EVERYTHING in this kit follows them, they are the Bedrock ones):
  model space: x = the mob's RIGHT is +x, y up, the FRONT of a mob is -z, feet at y = 0, 16 px = 1 block.
  front photo (mob faces the camera): image LEFT = +x.   side photo: see views.py.   top photo: front at the top of the image."""
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

def load_rgba(path):
    im = Image.open(path).convert("RGBA"); return np.array(im, dtype=np.uint8)

def segment(rgba, mode="auto", tol=28.0, rect=None, min_frac=0.02, close=2, mask_file=None, keep_border=False):
    """boolean foreground mask. mode: auto (alpha if the picture has transparency, else the border colour = background), alpha, border, grabcut (rect=(x,y,w,h), default: whole picture inset 3%).
    Components smaller than min_frac of the biggest one are dropped (specks), holes are filled."""
    h, w = rgba.shape[:2]; a = rgba[..., 3]
    if mask_file:   # a hand-made / hand-corrected mask (any picture: white or opaque = mob) overrides everything
        mf = np.array(Image.open(mask_file).convert("RGBA").resize((w, h))); return (mf[..., 3] > 127) & (mf[..., :3].mean(2) > 127)
    if mode == "auto": mode = "alpha" if (a < 250).mean() > 0.01 else "border"
    if mode == "alpha": m = a > 127
    elif mode == "border":
        rgb = np.ascontiguousarray(rgba[..., :3]); lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
        ring = np.zeros((h, w), bool); r = max(2, min(h, w) // 100); ring[:r] = ring[-r:] = True; ring[:, :r] = ring[:, -r:] = True
        samples = lab[ring]; bg = np.median(samples, axis=0)
        d = np.linalg.norm(lab - bg, axis=2)
        if tol == "auto":   # Otsu on the distance-to-background picture, kept in a sane range (dark subjects on dark backgrounds need a LOW threshold)
            t, _ = cv2.threshold(np.clip(d * 255 / max(d.max(), 1), 0, 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); tol = float(np.clip(t * max(d.max(), 1) / 255 * 0.6, 6, 40))
        m = d > tol
    elif mode == "grabcut":
        rgb = np.ascontiguousarray(rgba[..., :3]); mask = np.zeros((h, w), np.uint8)
        rect = rect or (int(w * .03), int(h * .03), int(w * .94), int(h * .94))
        bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
        cv2.grabCut(rgb, mask, rect, bgd, fgd, 6, cv2.GC_INIT_WITH_RECT); m = (mask == 1) | (mask == 3)
    else: raise ValueError(mode)
    k = np.ones((3, 3), np.uint8)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, k).astype(bool)
    if close: m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((close * 2 + 1,) * 2, np.uint8)).astype(bool)
    m = ndi.binary_fill_holes(m)
    lab_, n = ndi.label(m)
    if n:
        areas = ndi.sum(m, lab_, range(1, n + 1)); keep = [i + 1 for i, a_ in enumerate(areas) if a_ >= min_frac * areas.max()]
        if not keep_border:   # captions, watermarks, cropped neighbours touch the picture edge; the mob itself normally does not
            def touches(i):
                c = lab_ == i; return c[0].any() or c[-1].any() or c[:, 0].any() or c[:, -1].any()
            inner = [i for i in keep if not touches(i) and areas[i - 1] >= 0.05 * m.sum()]
            if inner: keep = inner
        m = np.isin(lab_, keep)
    return m

def tight_crop(rgba, mask):
    ys, xs = np.where(mask); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return rgba[y0:y1, x0:x1], mask[y0:y1, x0:x1]

def palette(rgb, mask, k=8):
    px = rgb[mask].astype(np.float32)
    if len(px) > 20000: px = px[np.random.RandomState(0).choice(len(px), 20000, replace=False)]
    k = min(k, len(px)); _, lab, cen = cv2.kmeans(px, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5), 3, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lab.ravel(), minlength=k); o = np.argsort(-cnt)
    return [(tuple(int(c) for c in cen[i]), float(cnt[i] / cnt.sum())) for i in o]

def resize_mask(m, shape):   # (rows, cols); area-based so thin parts survive
    r = cv2.resize(m.astype(np.float32), (shape[1], shape[0]), interpolation=cv2.INTER_AREA); return r > 0.35
def resize_rgb(img, shape): return cv2.resize(img, (shape[1], shape[0]), interpolation=cv2.INTER_AREA) if img.ndim == 3 else cv2.resize(img, (shape[1], shape[0]), interpolation=cv2.INTER_AREA)
