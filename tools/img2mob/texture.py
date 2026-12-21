"""img2mob / texture: colours the model from the reference pictures with proper OCCLUSION, then packs a Bedrock box-UV texture sheet.
Idea: for every voxel face that points at a camera, the FIRST solid voxel met by the camera ray gets that picture pixel's colour (so a box hidden behind another box does not steal its colour).
Faces no picture sees: -x copies the +x side picture (mobs are nearly symmetric), +y without a top picture takes the colour of the same voxel's front/side face, the rest gets the box mean colour (darker underneath)."""
import numpy as np, cv2

DIRS = ("north", "south", "east", "west", "up", "down")   # -z, +z, +x, -x, +y, -y   (Bedrock names)

def colour_faces(V, views_rgb, views_mask):
    """-> dict dir -> (colour[y,x,z,3] uint8, known[y,x,z] bool). views_rgb/mask keys: 'F','S','T' (model-oriented arrays, same size as the grid projections)."""
    Y, X, Z = V.shape; out = {d: (np.zeros((Y, X, Z, 3), np.uint8), np.zeros((Y, X, Z), bool)) for d in DIRS}
    yy, xx = np.mgrid[0:Y, 0:X]
    if "F" in views_rgb:        # camera at -z looking +z: first voxel with the smallest z
        any_ = V.any(2); z = np.argmax(V, axis=2); ok = any_ & views_mask["F"]
        c, k = out["north"]; c[yy[ok], xx[ok], z[ok]] = views_rgb["F"][ok]; k[yy[ok], xx[ok], z[ok]] = True
    if "S" in views_rgb:        # camera at +x: first voxel from the high x end ; also used (mirrored) for -x
        Vr = V[:, ::-1, :]; any_ = Vr.any(1); xr = np.argmax(Vr, axis=1); xi = X - 1 - xr
        yy2, zz2 = np.mgrid[0:Y, 0:Z]; ok = any_ & views_mask["S"]
        c, k = out["east"]; c[yy2[ok], xi[ok], zz2[ok]] = views_rgb["S"][ok]; k[yy2[ok], xi[ok], zz2[ok]] = True
        x0 = np.argmax(V, axis=1); ok = V.any(1) & views_mask["S"]
        c, k = out["west"]; c[yy2[ok], x0[ok], zz2[ok]] = views_rgb["S"][ok]; k[yy2[ok], x0[ok], zz2[ok]] = True
    if "T" in views_rgb:        # camera above: first voxel from the top. T[z, x]
        Vt = V[::-1]; any_ = Vt.any(0); yr = np.argmax(Vt, axis=0); yi = Y - 1 - yr   # [x, z]
        xx2, zz2 = np.mgrid[0:X, 0:Z]; ok = any_ & views_mask["T"].T
        c, k = out["up"]; c[yi[ok], xx2[ok], zz2[ok]] = views_rgb["T"].transpose(1, 0, 2)[ok]; k[yi[ok], xx2[ok], zz2[ok]] = True
    return out

def fill_unknown(V, faces):
    """in-place: up/south/down faces nobody saw"""
    for d in DIRS:
        c, k = faces[d]; k &= V
    # up: from the same voxel's north / east / west colour
    c, k = faces["up"]
    for src in ("north", "east", "west", "south"):
        cs, ks = faces[src]; m = ~k & ks & V
        c[m] = cs[m]; k |= m
    return faces

def pack(boxes_dims, sizes=(16, 32, 64, 128, 256, 512)):
    """shelf-pack rectangles (w,h) -> (tw, th, [(u,v)]) trying growing sheets (width first)"""
    rects = [(2 * (w + d), h + d) for (w, h, d) in boxes_dims]
    order = sorted(range(len(rects)), key=lambda i: -rects[i][1])
    for tw in sizes:
        for th in sizes:
            if th < tw // 4 or th > tw * 4: continue
            if max(r[0] for r in rects) > tw: continue
            pos = [None] * len(rects); x = y = rowh = 0; okp = True
            for i in order:
                rw, rh = rects[i]
                if x + rw > tw: x, y, rowh = 0, y + rowh, 0
                if y + rh > th: okp = False; break
                pos[i] = (x, y); x += rw; rowh = max(rowh, rh)
            if okp: return tw, th, pos
    raise RuntimeError("model needs a texture bigger than 512: use fewer / larger boxes")

def paint(boxes, faces, V, tw, th, pos, shade_under=0.6, quantise=0):
    """write every box's six faces into the sheet; returns RGBA uint8 (th, tw, 4)"""
    sheet = np.zeros((th, tw, 4), np.uint8); mean_cols = []
    for (x0, y0, z0, x1, y1, z1), (u, v) in zip(boxes, pos):
        w, h, d = x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1
        known = []
        for dn in DIRS:
            c, k = faces[dn]; sub = k[y0:y1 + 1, x0:x1 + 1, z0:z1 + 1]; known.append(c[y0:y1 + 1, x0:x1 + 1, z0:z1 + 1][sub])
        allk = np.concatenate([a for a in known if len(a)]) if any(len(a) for a in known) else np.array([[128, 128, 128]], np.uint8)
        mean = allk.mean(0).astype(np.uint8); mean_cols.append(mean)
        def face_img(dn):
            c, k = faces[dn]; cc = c[y0:y1 + 1, x0:x1 + 1, z0:z1 + 1].copy(); kk = k[y0:y1 + 1, x0:x1 + 1, z0:z1 + 1]
            if dn == "north": cc, kk = cc[:, :, 0], kk[:, :, 0]; img = cc[::-1, ::-1]; kn = kk[::-1, ::-1]
            elif dn == "south": cc, kk = cc[:, :, -1], kk[:, :, -1]; img = cc[::-1, :]; kn = kk[::-1, :]
            elif dn == "east": cc, kk = cc[:, -1, :], kk[:, -1, :]; img = cc[::-1, ::-1]; kn = kk[::-1, ::-1]
            elif dn == "west": cc, kk = cc[:, 0, :], kk[:, 0, :]; img = cc[::-1, :]; kn = kk[::-1, :]
            elif dn == "up": cc, kk = cc[-1], kk[-1]; img = cc.transpose(1, 0, 2)[::-1, ::-1]; kn = kk.T[::-1, ::-1]   # [z,x] -> rows = z (back at top), left = +x
            else: img = np.zeros((d, w, 3), np.uint8); kn = np.zeros((d, w), bool)
            img = np.where(kn[..., None], img, (mean * (shade_under if dn == "down" else 1.0)).astype(np.uint8)); return img
        lay = {"up": (u + d, v, w, d), "down": (u + d + w, v, w, d), "east": (u, v + d, d, h), "north": (u + d, v + d, w, h), "west": (u + d + w, v + d, d, h), "south": (u + 2 * d + w, v + d, w, h)}
        for dn, (fx, fy, fw, fh) in lay.items():
            im = face_img(dn); assert im.shape[:2] == (fh, fw), (dn, im.shape, (fh, fw))
            sheet[fy:fy + fh, fx:fx + fw, :3] = im; sheet[fy:fy + fh, fx:fx + fw, 3] = 255
    if quantise:
        px = sheet[sheet[..., 3] > 0][:, :3].astype(np.float32)
        if len(px) > quantise:
            _, lab, cen = cv2.kmeans(px, quantise, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5), 3, cv2.KMEANS_PP_CENTERS)
            sheet[sheet[..., 3] > 0, :3] = cen[lab.ravel()].astype(np.uint8)
    return sheet
