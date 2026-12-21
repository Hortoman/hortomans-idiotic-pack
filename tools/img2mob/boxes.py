"""img2mob / boxes: voxels -> a small set of DISJOINT axis-aligned boxes (Bedrock cubes), plus a silhouette-IoU refinement.
A box is (x0, y0, z0, x1, y1, z1) in voxel indices, INCLUSIVE ends (size = x1 - x0 + 1 ...).
The budget (`max_boxes`) is the dial for 'more sub-boxes': 12 = blocky, 30-60 = detailed."""
import numpy as np

def _max_rect(m):
    """largest all-True rectangle in a 2D bool array -> (area, r0, r1, c0, c1) inclusive"""
    R, C = m.shape; h = np.zeros(C, int); best = (0, 0, 0, 0, 0)
    for r in range(R):
        h = np.where(m[r], h + 1, 0); st = []   # histogram stack
        for c in range(C + 1):
            cur = h[c] if c < C else 0; start = c
            while st and st[-1][1] >= cur:
                s, hh = st.pop(); area = hh * (c - s)
                if area > best[0]: best = (area, r - hh + 1, r, s, c - 1)
                start = s
            st.append((start, cur))
    return best

def largest_box(V):
    """largest all-True box in V[y, x, z] (exact; slices along the shortest axis, pruned)"""
    ax = int(np.argmin(V.shape)); W = np.moveaxis(V, ax, 0); n = W.shape[0]; best = (0, None)
    for i0 in range(n):
        m = W[i0].copy()
        for i1 in range(i0, n):
            if i1 > i0: m &= W[i1]
            cnt = int(m.sum())
            if cnt == 0 or cnt * (n - i0) <= best[0]: break
            area, r0, r1, c0, c1 = _max_rect(m); vol = area * (i1 - i0 + 1)
            if vol > best[0]: best = (vol, (i0, i1, r0, r1, c0, c1))
    if best[1] is None: return 0, None
    i0, i1, r0, r1, c0, c1 = best[1]
    rng = [None] * 3; others = [a for a in range(3) if a != ax]
    rng[ax] = (i0, i1); rng[others[0]] = (r0, r1); rng[others[1]] = (c0, c1)
    (y0, y1), (x0, x1), (z0, z1) = rng
    return int(best[0]), tuple(int(v) for v in (x0, y0, z0, x1, y1, z1))

def decompose(V, max_boxes=24, min_vol=2, coverage=0.99):
    """greedy: repeatedly cut the largest box out of what is left. returns (boxes, uncovered_fraction)"""
    left = V.copy(); total = int(V.sum()); boxes = []
    while len(boxes) < max_boxes and left.any():
        vol, b = largest_box(left)
        if b is None or vol < min_vol: break
        x0, y0, z0, x1, y1, z1 = b; left[y0:y1 + 1, x0:x1 + 1, z0:z1 + 1] = False; boxes.append(b)
        if 1 - left.sum() / max(1, total) >= coverage: break
    return boxes, float(left.sum() / max(1, total))

def decompose_symmetric(V, **kw):
    """decompose the right half (x >= centre) and mirror it; boxes that touch the centre column become one symmetric box. V should be symmetric already."""
    Y, X, Z = V.shape; half = V.copy(); lo = X // 2        # columns [lo, X) are the +x half; for odd X the centre column is lo
    half[:, :lo, :] = False
    boxes, un = decompose(half, **kw); out = []
    for (x0, y0, z0, x1, y1, z1) in boxes:
        mx0, mx1 = X - 1 - x1, X - 1 - x0
        if X % 2 == 1 and x0 == lo: out.append((mx0, y0, z0, x1, y1, z1))             # touches the centre: one box
        else: out.append((x0, y0, z0, x1, y1, z1)); out.append((mx0, y0, z0, mx1, y1, z1))
    return out, un

def symmetrise(V, mode="and"):
    return (V & V[:, ::-1, :]) if mode == "and" else (V | V[:, ::-1, :])

def voxels_of(boxes, shape):
    V = np.zeros(shape, bool)
    for (x0, y0, z0, x1, y1, z1) in boxes: V[y0:y1 + 1, x0:x1 + 1, z0:z1 + 1] = True
    return V

def iou(a, b):
    u = (a | b).sum(); return float((a & b).sum() / u) if u else 1.0

def refine(boxes, targets, shape, rounds=3):
    """coordinate descent: move one face of one box by 1 voxel when that raises the mean silhouette IoU against the target silhouettes
    (targets = {"F": F[y,x], "S": S[y,z], "T": T[z,x]} any subset). Boxes never overlap each other. Returns the new boxes."""
    Y, X, Z = shape; occ = np.zeros(shape, np.int16)
    for (x0, y0, z0, x1, y1, z1) in boxes: occ[y0:y1 + 1, x0:x1 + 1, z0:z1 + 1] += 1
    def score(o):
        v = o > 0; s = []
        if "F" in targets: s.append(iou(v.any(2), targets["F"]))
        if "S" in targets: s.append(iou(v.any(1), targets["S"]))
        if "T" in targets: s.append(iou(v.any(0).T, targets["T"]))
        return sum(s) / len(s)
    boxes = [list(b) for b in boxes]; cur = score(occ)
    lim = [X, Y, Z]
    for _ in range(rounds):
        improved = False
        for b in boxes:
            for face in range(6):
                ax, hi = face % 3, face >= 3; idx = ax + (3 if hi else 0)
                for step in (1, -1):
                    nb = b[:]; nb[idx] += step
                    if not (0 <= nb[ax] < lim[ax] and 0 <= nb[ax + 3] < lim[ax] and nb[ax] <= nb[ax + 3]): continue
                    # region added or removed
                    sl = [slice(b[1], b[4] + 1), slice(b[0], b[3] + 1), slice(b[2], b[5] + 1)]   # y, x, z
                    axm = {0: 1, 1: 0, 2: 2}[ax]; pos = nb[idx] if (step == 1) == hi else b[idx]
                    sl[axm] = slice(pos, pos + 1)
                    grow = (step == 1) == hi
                    if grow and occ[tuple(sl)].any(): continue
                    occ[tuple(sl)] += 1 if grow else -1; sc = score(occ)
                    if sc > cur + 1e-9: cur = sc; b[:] = nb; improved = True
                    else: occ[tuple(sl)] += -1 if grow else 1
        if not improved: break
    return [tuple(b) for b in boxes], cur
