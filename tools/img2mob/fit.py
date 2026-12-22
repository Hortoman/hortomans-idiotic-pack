"""img2mob / fit: SINGLE-PICTURE FITTING by analysis-by-synthesis (v2). Input: a picture + its mob mask + a SKETCH (rough boxes, written by a person or by Claude looking at the picture, or made by
autosketch). Output: the same boxes snapped to the picture, and the camera that was used. How: render the boxes through a perspective camera (persp.py), compare with the mask (IoU + chamfer
distance both ways + outline-vs-edge distance), and improve camera and boxes by derivative-free coordinate descent with a shrinking step. Mirror parts (left/right limbs) are one set of numbers.
What a single picture can NOT tell (depth of a part seen head-on, the hidden side) stays at the sketch value (nothing in the loss moves it) or follows a symmetry / sphericity prior.
Sketch format (json):
 {"height_px": 32,                                   # the finished mob's height in model px (scale)  [only used by autosketch / init]
  "camera": {"yaw": 0, "pitch": 8, "fov": 30},        # a first guess; the fit refines all three (+ distance + shift)
  "parts": [ {"name": "torso", "box": [x0, y0, z0, x1, y1, z1]},                      # model px, y up from the feet, x centred, z centred, front = -z
             {"name": "leg", "box": [2, 0, -3, 8, 6, 3], "mirror": true},             # `mirror`: a twin is made at -x (names leg_R / leg_L)
             {"name": "head", "box": [...], "bone": "head", "walk": "head", "pivot": "bottom"}, ... ]}"""
import math, copy
import numpy as np, cv2
from scipy import ndimage as ndi
import persp

CAM_KEYS = ["yaw", "pitch", "fov", "ldist", "sx", "sy"]

def expand(parts):
    """parts -> (lo (B,3), hi (B,3), owner [(part index, 'R'|'L'|'')])"""
    lo, hi, own = [], [], []
    for i, p in enumerate(parts):
        b = np.array(p["box"], float); lo.append(b[:3]); hi.append(b[3:]); own.append((i, "R" if p.get("mirror") else ""))
        if p.get("mirror"): lo.append(np.array([-b[3], b[1], b[2]])); hi.append(np.array([-b[0], b[4], b[5]])); own.append((i, "L"))
    return np.array(lo), np.array(hi), own

def cam_from(p, W, H, target):
    return persp.Cam(W, H, yaw=p["yaw"], pitch=p["pitch"], fov=p["fov"], dist=math.exp(p["ldist"]), target=target, shift=(p["sx"], p["sy"]))

def edges_of(rgb, mask):
    """image edge map inside / on the mob (Canny on a lightly blurred picture), used only as a weak extra term"""
    g = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), (0, 0), 1.2); e = cv2.Canny(g, 40, 110) > 0
    return e & ndi.binary_dilation(mask, iterations=2)

def _dt(free):
    """distance of every pixel to the nearest False pixel of `free` (i.e. to the nearest 'on' pixel of ~free); fast approximate L2"""
    return cv2.distanceTransform(free.astype(np.uint8), cv2.DIST_L2, 3)

class Problem:
    def __init__(self, rgb, mask, w_edge=0.15):
        self.rgb, self.mask = rgb, mask.astype(bool); self.H, self.W = mask.shape
        self.dt_out = _dt(~self.mask)       # distance to the mob, for pixels outside it
        self.dt_edge = _dt(~edges_of(rgb, self.mask)); self.w_edge = w_edge
        self.norm = float(self.H)
    def score(self, who):
        P = who >= 0; M = self.mask; inter = (P & M).sum(); union = (P | M).sum() or 1; iou = inter / union
        # chamfer: predicted-only pixels pay their distance to the mob, mob-only pixels pay their distance to the prediction
        d1 = self.dt_out[P & ~M].sum() / max(1, M.sum()) ; dtp = _dt(~P) if (M & ~P).any() else None
        d2 = dtp[M & ~P].sum() / max(1, M.sum()) if dtp is not None else 0.0
        loss = (1 - iou) + 2.0 * (d1 + d2) / self.norm * 8
        if self.w_edge:   # outline between different boxes / faces inside the mob should sit on image edges
            f = who.astype(np.int32); b = np.zeros_like(P); b[:, 1:] |= (f[:, 1:] != f[:, :-1]) & P[:, 1:] & P[:, :-1]; b[1:, :] |= (f[1:, :] != f[:-1, :]) & P[1:, :] & P[:-1, :]
            if b.any(): loss += self.w_edge * float(np.minimum(self.dt_edge[b], 8).mean()) / 8
        return loss, iou

def init_camera(prob, parts, cam0):
    """distance and shift so that the sketch's projected bounding box matches the mask's bounding box"""
    lo, hi, _ = expand(parts); target = (lo.min(0) + hi.max(0)) / 2; ys, xs = np.where(prob.mask)
    mh = (ys.max() - ys.min() + 1) / prob.H; mx = (xs.min() + xs.max()) / 2; my = (ys.min() + ys.max()) / 2
    p = dict(yaw=cam0.get("yaw", 0.0), pitch=cam0.get("pitch", 0.0), fov=cam0.get("fov", 30.0), ldist=math.log(120.0), sx=0.0, sy=0.0)
    corners = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float)
    pts = np.concatenate([l + corners * (h - l) for l, h in zip(lo, hi)])
    for _ in range(6):
        cam = cam_from(p, prob.W, prob.H, target); px, z = cam.project(pts); ph = (px[:, 1].max() - px[:, 1].min() + 1) / prob.H
        p["ldist"] += math.log(max(ph, 1e-3) / max(mh, 1e-3)) * 0.9
    cam = cam_from(p, prob.W, prob.H, target); px, z = cam.project(pts)
    p["sx"] += ((mx - (px[:, 0].min() + px[:, 0].max()) / 2)) / (prob.H / 2); p["sy"] -= ((my - (px[:, 1].min() + px[:, 1].max()) / 2)) / (prob.H / 2)
    return p, target

def evaluate(prob, camp, target, parts):
    lo, hi, _ = expand(parts); cam = cam_from(camp, prob.W, prob.H, target); who, t, ax, sg = persp.raycast(lo, hi, cam)
    return prob.score(who)

def fit(probs, sketch, passes=4, log=None, fit_camera=True, snap=0.5, prior=0.0015, eps=1e-9, lock_angles=False, cam_free=None):
    """coordinate descent over ALL views at once. `probs` = one Problem or a list (each picture of the same mob from its own camera; sketch["camera"] is then a list of
    first guesses). More than one picture removes the depth ambiguity: that is the reliable way to get real 3D. Returns dict(parts, cams (list of camera dicts), target, loss, iou (list))."""
    probs = probs if isinstance(probs, (list, tuple)) else [probs]; parts = copy.deepcopy(sketch["parts"]); cams0 = sketch.get("camera", {}); cams0 = cams0 if isinstance(cams0, list) else [cams0] * len(probs)
    inits = [init_camera(pr, parts, c0) for pr, c0 in zip(probs, cams0)]; camps = [i[0] for i in inits]; target = inits[0][1]; base_parts = copy.deepcopy(parts)
    def total(cps, ps):
        ls, ious = [], []
        for pr, cp in zip(probs, cps): l, i = evaluate(pr, cp, target, ps); ls.append(l); ious.append(i)
        reg = sum(float(np.abs(np.array(p["box"]) - np.array(b["box"])).sum()) for p, b in zip(ps, base_parts))
        reg += 0.002 * sum(abs(cp["fov"] - c0.get("fov", 30.0)) for cp, c0 in zip(cps, cams0))
        return float(np.mean(ls)) + prior * reg / 10, ious
    cur, ious = total(camps, parts); hist = [(cur, ious)]
    steps = [(4.0, 0.08, 4.0), (2.0, 0.04, 2.0), (1.0, 0.02, 1.0), (snap, 0.01, 0.5)]   # (box px, camera relative, degrees)
    for (sb, sc, sd) in steps:
        for sweep in range(passes):
            improved = False
            if fit_camera:
                for vi in range(len(probs)):
                    for k in CAM_KEYS:
                        if lock_angles and k in ("yaw", "pitch"): continue
                        if cam_free is not None and k not in cam_free: continue
                        st = {"yaw": sd, "pitch": sd, "fov": sd, "ldist": sc, "sx": sc * 0.5, "sy": sc * 0.5}[k]
                        for sgn in (1, -1):
                            c2 = dict(camps[vi]); c2[k] = c2[k] + sgn * st
                            if k == "fov" and not 8 <= c2[k] <= 70: continue
                            if k == "pitch" and abs(c2[k]) > 85: continue
                            cps = list(camps); cps[vi] = c2; v, i2 = total(cps, parts)
                            if v < cur - eps: camps, cur, ious, improved = cps, v, i2, True; break
            for pi, p in enumerate(parts):
                if p.get("lock") == "all": continue
                lockax = p.get("lock_axes", "")
                for kind in ("move", "grow", "edge"):
                    for ax in range(3):
                        if "xyz"[ax] in lockax: continue
                        for sgn in (1, -1):
                            if kind == "edge":
                                for side in (0, 3):
                                    b = list(p["box"]); b[ax + side] += sgn * sb
                                    if b[ax + 3] - b[ax] < 1: continue
                                    old = p["box"]; p["box"] = b; v, i2 = total(camps, parts)
                                    if v < cur - eps: cur, ious, improved = v, i2, True
                                    else: p["box"] = old
                            else:
                                b = list(p["box"])
                                if kind == "move": b[ax] += sgn * sb; b[ax + 3] += sgn * sb
                                else: b[ax] -= sgn * sb * 0.5; b[ax + 3] += sgn * sb * 0.5
                                if b[ax + 3] - b[ax] < 1: continue
                                old = p["box"]; p["box"] = b; v, i2 = total(camps, parts)
                                if v < cur - eps: cur, ious, improved = v, i2, True
                                else: p["box"] = old
            hist.append((cur, ious))
            if log: log(f"step {sb:g}px sweep {sweep}: loss {cur:.4f} IoU {[round(i, 3) for i in ious]}")
            if not improved: break
    for p in parts: p["box"] = [round(v / snap) * snap for v in p["box"]]
    cur, ious = total(camps, parts)
    return dict(parts=parts, cams=camps, cam=camps[0], target=target, loss=cur, iou=ious[0], ious=ious, history=hist)
