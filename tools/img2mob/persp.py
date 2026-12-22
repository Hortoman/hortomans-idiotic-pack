"""img2mob / persp: PERSPECTIVE camera + exact ray-caster for boxes (the engine of the single-picture fitter, see fit.py and docs/REVERSE_ENGINEERING.md).
Model space (same as render.py): y up, mob front = -z, mob's right = +x, 16 px = 1 block. Camera: `yaw` 0 = in front of the mob looking at it (camera at -z), 90 = at the mob's right side (+x), 180 = behind;
`pitch` > 0 = camera above; `fov` = vertical field of view in degrees; `dist` in model px from the target; `target` = the look-at point; `shift` = image-plane shift in units of half image height
(so a fit can slide the picture without moving the model). Image row 0 = top; in a front view image-left is the mob's +x side."""
import math
import numpy as np

class Cam:
    def __init__(self, W, H, yaw=0.0, pitch=0.0, fov=30.0, dist=100.0, target=(0, 0, 0), shift=(0.0, 0.0)):
        self.W, self.H, self.yaw, self.pitch, self.fov, self.dist = int(W), int(H), float(yaw), float(pitch), float(fov), float(dist)
        self.target = np.array(target, float); self.shift = np.array(shift, float)
    def copy(self, **kw):
        c = Cam(self.W, self.H, self.yaw, self.pitch, self.fov, self.dist, self.target.copy(), self.shift.copy())
        for k, v in kw.items(): setattr(c, k, np.array(v, float) if k in ("target", "shift") else v)
        return c
    def basis(self):
        ya, pa = math.radians(self.yaw), math.radians(self.pitch)
        back = np.array([math.sin(ya) * math.cos(pa), math.sin(pa), -math.cos(ya) * math.cos(pa)])   # target -> camera
        f = -back; up = np.array([0, 1.0, 0]) if abs(self.pitch) < 89 else np.array([0, 0, -1.0])
        r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
        return f, r, u
    def origin(self): f, _, _ = self.basis(); return self.target - f * self.dist
    def dirs(self):
        f, r, u = self.basis(); t = math.tan(math.radians(self.fov) / 2)
        jj, ii = np.meshgrid(np.arange(self.W), np.arange(self.H))
        x = ((jj + 0.5 - self.W / 2) / (self.H / 2) - self.shift[0]) * t; y = (-(ii + 0.5 - self.H / 2) / (self.H / 2) - self.shift[1]) * t
        d = f[None, None, :] + x[..., None] * r + y[..., None] * u
        return d / np.linalg.norm(d, axis=2, keepdims=True)
    def project(self, P):
        """(N,3) model points -> (N,2) pixel (col,row) and (N,) depth along the view axis"""
        f, r, u = self.basis(); v = np.asarray(P, float) - self.origin(); z = v @ f; t = math.tan(math.radians(self.fov) / 2)
        z = np.maximum(z, 1e-6); x = (v @ r) / z / t + self.shift[0]; y = (v @ u) / z / t + self.shift[1]
        return np.stack([x * self.H / 2 + self.W / 2 - 0.5, -y * self.H / 2 + self.H / 2 - 0.5], 1), z

def raycast(lo, hi, cam, dirs=None):
    """Nearest box per pixel. lo, hi: (B,3). Returns who (H,W) int (-1 = background), t (H,W) distance along the ray, ax (H,W) entered axis 0/1/2, sgn (H,W) True if the ray moves in +axis (enters the LOW face)."""
    H, W = cam.H, cam.W; D = cam.dirs() if dirs is None else dirs; O = cam.origin()
    who = np.full((H, W), -1, np.int32); best = np.full((H, W), np.inf, np.float32); ax = np.zeros((H, W), np.int8); sg = np.zeros((H, W), bool)
    corners = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float)
    for k in range(len(lo)):
        pts = lo[k] + corners * (hi[k] - lo[k]); px, z = cam.project(pts)
        if (z < 1.0).any(): r0, r1, c0, c1 = 0, H, 0, W      # corner behind / at the camera: test everything
        else:
            c0, c1 = max(0, int(math.floor(px[:, 0].min())) - 1), min(W, int(math.ceil(px[:, 0].max())) + 2); r0, r1 = max(0, int(math.floor(px[:, 1].min())) - 1), min(H, int(math.ceil(px[:, 1].max())) + 2)
            if c0 >= c1 or r0 >= r1: continue
        d = D[r0:r1, c0:c1]; d = np.where(np.abs(d) < 1e-9, 1e-9, d)
        t1 = (lo[k] - O) / d; t2 = (hi[k] - O) / d; tn = np.minimum(t1, t2); tf = np.maximum(t1, t2)
        te = tn.max(2); tx = tf.min(2); hit = (tx > te) & (te > 0) & (te < best[r0:r1, c0:c1])
        if not hit.any(): continue
        sub = (slice(r0, r1), slice(c0, c1)); who[sub][hit] = k; best[sub][hit] = te[hit]; a = tn.argmax(2); ax[sub][hit] = a[hit]
        sg[sub][hit] = np.take_along_axis(d, a[..., None], 2)[..., 0][hit] > 0
    return who, best, ax, sg

def hit_points(cam, who, t, dirs=None):
    D = cam.dirs() if dirs is None else dirs; return cam.origin() + D * t[..., None]
