"""img2mob / hull: voxel visual hull from the silhouettes (voxel (y,x,z) is solid when it is inside EVERY given silhouette), or a single-picture extrusion.
Known limit (say it out loud in the report): two silhouettes cannot tell a diagonal from a cross, e.g. legs at different depths fill the space between them. A top view or `--depth-hint` rows cure it."""
import numpy as np

def carve(F, S=None, T=None, dims=None):
    Y, X = F.shape; Z = S.shape[1] if S is not None else T.shape[0]
    V = np.broadcast_to(F[:, :, None], (Y, X, Z)).copy()
    if S is not None: V &= S[:, None, :]
    if T is not None: V &= T.T[None, :, :]      # T[z, x] -> [x, z]
    return V

def extrude(F, depth, profile="ellipse", min_depth=2):
    """only a front picture: give every (y, x) a thickness. ellipse = round bodies (skulls, heads): thick in the middle of each row, thin at the left/right edge;
    slab = flat plate; per-row widths are respected. depth in voxels."""
    Y, X = F.shape; V = np.zeros((Y, X, depth), bool); zc = (depth - 1) / 2
    for y in range(Y):
        xs = np.where(F[y])[0]
        if not len(xs): continue
        x0, x1 = xs.min(), xs.max(); cx = (x0 + x1) / 2; hw = max(0.5, (x1 - x0 + 1) / 2)
        for x in xs:
            if profile == "slab": half = depth / 2
            else: half = max(min_depth / 2, (depth / 2) * (1 - ((x - cx) / hw) ** 2) ** 0.5)
            z0 = int(round(zc - half + 0.5)); z1 = int(round(zc + half - 0.5)) + 1
            V[y, x, max(0, z0):min(depth, max(z1, z0 + 1))] = True
    return V

def silhouettes(V):
    """projections in the same orientation as the inputs: F[y,x], S[y,z], T[z,x]"""
    return V.any(axis=2), V.any(axis=1), V.any(axis=0).T   # axis 0 = y -> [x, z], transposed to T[z, x]
