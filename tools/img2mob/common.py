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

def segment_scribble(rgba, rect, fg=(), bg=(), iters=8, close=1, min_frac=0.02):
    """GrabCut with hints, for pictures where the background is not one colour (grass, sky, trees ...). rect = (x, y, w, h) around the mob (everything outside is background).
    fg / bg = lists of strokes: [x, y, radius] (a dot) or [[x1, y1], [x2, y2], ..., radius] (a thick polyline) in PICTURE pixels; fg strokes are certain mob, bg strokes certain background.
    Typical use: look at the overlay (tools/img2mob/img2mob.py prep draws it), put a few bg strokes on the grass between the legs and on sky / trees that leaked in, run again."""
    h, w = rgba.shape[:2]; rgb = np.ascontiguousarray(rgba[..., :3]); mask = np.full((h, w), cv2.GC_BGD, np.uint8)
    x, y, rw, rh = [int(v) for v in rect]; mask[max(0, y):y + rh, max(0, x):x + rw] = cv2.GC_PR_FGD
    def stroke(items, val):
        for s in items:
            if len(s) == 3 and not isinstance(s[0], (list, tuple)): cv2.circle(mask, (int(s[0]), int(s[1])), int(s[2]), int(val), -1)
            else:
                pts = np.array(s[:-1], np.int32).reshape(-1, 1, 2); cv2.polylines(mask, [pts], False, int(val), int(s[-1]) * 2)
    stroke(bg, cv2.GC_BGD); stroke(fg, cv2.GC_FGD)
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(rgb, mask, None, bgd, fgd, iters, cv2.GC_INIT_WITH_MASK); m = (mask == 1) | (mask == 3)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    if close: m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((close * 2 + 1,) * 2, np.uint8)).astype(bool)
    lab_, n = ndi.label(m)
    if n:
        areas = ndi.sum(m, lab_, range(1, n + 1)); m = np.isin(lab_, [i + 1 for i, a_ in enumerate(areas) if a_ >= min_frac * areas.max()])
    return m

def sharpness_map(rgba, sigma=9.0):
    """local edge energy (0..1). AI "Minecraft render" pictures usually have a blurred, out-of-focus background and a crisp mob; this separates them where colours do not."""
    g = cv2.cvtColor(np.ascontiguousarray(rgba[..., :3]), cv2.COLOR_RGB2GRAY).astype(np.float32)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3); e = np.sqrt(gx * gx + gy * gy)
    e = cv2.GaussianBlur(e, (0, 0), sigma); return e / max(float(np.percentile(e, 99.5)), 1e-6)

def segment_focus(rgba, rect, fg=(), bg=(), thr="auto", iters=8, close=2, min_frac=0.02, sigma=None):
    """GrabCut initialised from the SHARPNESS map (see sharpness_map) inside `rect`, plus optional fg / bg strokes (same format as segment_scribble)."""
    h, w = rgba.shape[:2]; rgb = np.ascontiguousarray(rgba[..., :3]); sig = sigma or max(3.0, w / 190)
    e = sharpness_map(rgba, sig); x, y, rw, rh = [int(v) for v in rect]; inside = np.zeros((h, w), bool); inside[max(0, y):y + rh, max(0, x):x + rw] = True
    vals = e[inside]
    if thr == "auto": t, _ = cv2.threshold(np.clip(vals / max(vals.max(), 1e-6) * 255, 0, 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); thr = float(t) / 255 * vals.max() * 0.7
    mask = np.full((h, w), cv2.GC_BGD, np.uint8); mask[inside & (e >= thr)] = cv2.GC_PR_FGD; mask[inside & (e < thr)] = cv2.GC_PR_BGD
    mask[inside & (e >= thr * 2.2)] = cv2.GC_FGD
    def stroke(items, val):
        for s in items:
            if len(s) == 3 and not isinstance(s[0], (list, tuple)): cv2.circle(mask, (int(s[0]), int(s[1])), int(s[2]), int(val), -1)
            else: cv2.polylines(mask, [np.array(s[:-1], np.int32).reshape(-1, 1, 2)], False, int(val), int(s[-1]) * 2)
    stroke(bg, cv2.GC_BGD); stroke(fg, cv2.GC_FGD)
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(rgb, mask, None, bgd, fgd, iters, cv2.GC_INIT_WITH_MASK); m = (mask == 1) | (mask == 3)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    if close: m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((close * 2 + 1,) * 2, np.uint8)).astype(bool)
    m = ndi.binary_fill_holes(m); lab_, n = ndi.label(m)
    if n: areas = ndi.sum(m, lab_, range(1, n + 1)); m = np.isin(lab_, [i + 1 for i, a_ in enumerate(areas) if a_ >= min_frac * areas.max()])
    return m
