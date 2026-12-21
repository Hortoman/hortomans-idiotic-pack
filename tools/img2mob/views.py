"""img2mob / views: turns reference pictures into arrays in MODEL ORIENTATION and fixes the scale.
After this file every array is indexed like the voxel grid V[y, x, z] (index 0 = lowest y / lowest x / lowest z):
  F[y, x]  front view  (+x = the mob's right = image LEFT in a front photo)
  S[y, z]  side view   (z grows towards the BACK; a mob facing image-RIGHT has the front at the right, so z grows towards image-left)
  T[z, x]  top view    (front at the TOP of the image: row 0 = lowest z, +x to the image right)
Scale: you give the real height H (model px) of the mob in the FRONT picture (silhouette height); everything else follows from that (same factor for the side picture)."""
import numpy as np
from common import load_rgba, segment, tight_crop, resize_mask, resize_rgb

class View:
    def __init__(self, kind, path, facing=None, seg=None):
        self.kind, self.path = kind, path
        rgba = load_rgba(path); self.seg = dict(seg or {})
        self.mask_full = segment(rgba, **self.seg)
        self.rgba, self.mask = tight_crop(rgba, self.mask_full)
        self.facing = facing or {"front": "front", "side": "right", "top": "up"}[kind]
        self.h_px, self.w_px = self.mask.shape

    def _clean_rgb(self, rows, cols):
        """area-average the colours of FOREGROUND pixels only (eroded by ~half a target pixel) so the background colour never bleeds into the silhouette edge"""
        import cv2
        k = max(1, int(round(0.5 * self.h_px / rows)))
        core = cv2.erode(self.mask.astype(np.uint8), np.ones((2 * k + 1, 2 * k + 1), np.uint8)).astype(np.float32)
        rgb = self.rgba[..., :3].astype(np.float32)
        num = resize_rgb(rgb * core[..., None], (rows, cols)).astype(np.float32); den = resize_rgb(core, (rows, cols)).astype(np.float32)
        plain = resize_rgb(rgb, (rows, cols)).astype(np.float32)
        valid = den > 0.02
        out = num / np.maximum(den[..., None], 0.02)
        if valid.any() and not valid.all():   # thin parts have no clean core pixel: copy the nearest clean colour (never the background-blended one)
            from scipy import ndimage as ndi
            idx = ndi.distance_transform_edt(~valid, return_distances=False, return_indices=True); out = out[idx[0], idx[1]]
        elif not valid.any(): out = plain
        return np.clip(out, 0, 255).astype(np.uint8)

    def model_arrays(self, rows, cols):
        """mask + rgb resized to (rows, cols) and flipped into model orientation"""
        m = resize_mask(self.mask, (rows, cols)); rgb = self._clean_rgb(rows, cols)
        if self.kind == "front": m, rgb = m[::-1, ::-1], rgb[::-1, ::-1]
        elif self.kind == "side":
            if self.facing == "right": m, rgb = m[::-1, ::-1], rgb[::-1, ::-1]      # front (-z) on the image right
            elif self.facing == "left": m, rgb = m[::-1, :], rgb[::-1, :]
            else: raise ValueError("side facing must be left or right")
        elif self.kind == "top":
            if self.facing == "down": m, rgb = m[::-1], rgb[::-1]                    # front at the BOTTOM of the picture
            elif self.facing != "up": raise ValueError("top facing must be up or down")
        return np.ascontiguousarray(m), np.ascontiguousarray(rgb)

def plan_dims(front, side=None, top=None, height=32.0, res=1.0, width=None, depth=None):
    """-> (X, Y, Z) grid size in voxels, and the model px per picture pixel of each view"""
    s = height / front.h_px
    Y = int(round(height / res)); X = int(round((width if width else front.w_px * s) / res))
    if depth: Z = int(round(depth / res))
    elif side is not None: Z = int(round(side.w_px * (height / side.h_px) / res))
    elif top is not None: Z = int(round(top.h_px * (X * res / top.w_px) / res))
    else: Z = None
    return X, Y, Z
