"""Lays the paint of the animals closer on their sheets, in the pack itself: what the game unpacks in memory shrinks, and no texel that a face shows changes.
    uv run --with pillow --with numpy python tools/light/repack.py                 every animal whose sheet gets smaller
    uv run --with pillow --with numpy python tools/light/repack.py scorpion mantis only those whose geometry begins so
    ... --check                                                                    only says what it would win
Run it after any generator (they write the big sheet again), when tools/trim_sheets.py has run. Then the proof: tools/light/same_paint.py.
Faces with a rectangle each: every rectangle goes on its own, twins once, flat ones as one texel. Boxes with one corner of paint: the whole net moves as it is, with its gap of one texel, so nothing
hangs on how the game reads a net; other nets may stand in its empty corners, but not in those of a box with a broken size (2.5), whose net the game may round up or down. Bodies that wear the same coats (young, far, statue) move together.
Left alone: whatever trim_sheets.py does not understand, sheets under 128 texels, those that would grow, the test bodies, the paintings, and the boss of Babel."""
import json, math, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent)]
import lean, trim_sheets
RP = trim_sheets.RP; APART = re.compile(r"humbaba|cost_|lab_|painting|ufo|mantis_head|babel|mars")
def net(c): (x, y), (w, h, d) = c["uv"], (max(0, math.ceil(v)) for v in c["size"]); return x, y, w, h, d
def nets(cubes, ims):
    """whole nets: [(mask, corner, boxes)] laid by the first free place, the biggest first"""
    deep = np.concatenate(ims, 2); H, W = deep.shape[:2]; T = {}
    for c in cubes:
        x, y, w, h, d = net(c); m = np.zeros((d + h, 2 * (w + d)), bool); m[d:] = True; m[:d, d:d + 2 * w] = True; m |= any(v != int(v) for v in c["size"]); t = np.zeros((*m.shape, deep.shape[2]), np.uint8); q = deep[y:y + d + h, x:x + 2 * (w + d)]; t[:q.shape[0], :q.shape[1]] = q
        T.setdefault((w, h, d, t[m].tobytes()), (m, t, []))[2].append(c)
    T = sorted(T.values(), key=lambda t: (-t[0].shape[0], -t[0].shape[1])); best = None
    for wide in (64, 128, 256, 512, 1024):
        if wide > W or any(t[0].shape[1] > wide for t in T): continue
        full = np.zeros((H + 1, wide + 1), np.float32); F = np.fft.rfft2(full); at = []
        for m, _, _ in T:
            h, w = m.shape; g = np.zeros((h + 1, w + 1), bool); g[:h, :w] = m; g[1:, :w] |= m; g[:h, 1:] |= m; g[1:, 1:] |= m; M = np.zeros_like(full); M[:h + 1, :w + 1] = g; free = np.fft.irfft2(F * np.conj(np.fft.rfft2(M)), full.shape)[:H + 1 - h, :wide + 1 - w] < .5
            if not free.any(): at = None; break
            y, x = np.unravel_index(free.argmax(), free.shape); at.append((int(x), int(y))); full[y:y + h + 1, x:x + w + 1] += g; F = np.fft.rfft2(full)
        if at:
            high = max(y + t[0].shape[0] for t, (_, y) in zip(T, at))
            if best is None or wide * high < best[0] * best[1]: best = (wide, high, at)
    if not best: return None
    wide, high, at = best; new = np.zeros((high, wide, deep.shape[2]), np.uint8)
    for (m, t, cs), (x, y) in zip(T, at):
        new[y:y + m.shape[0], x:x + m.shape[1]][m] = t[m]
        for c in cs: c["uv"] = [x, y]
    return [new[..., i:i + 4] for i in range(0, new.shape[2], 4)]
def one(job):
    tex, files, check = job; geos = {p: trim_sheets.load(p) for p in files}; G = [g for d in geos.values() for g in d["minecraft:geometry"]]; ims = [np.asarray(Image.open(RP / f"{t}.png").convert("RGBA")) for t in tex]; name = G[0]["description"]["identifier"].split("geometry.qol_")[-1]; units = {(g["description"]["texture_width"], g["description"]["texture_height"]) for g in G}
    if max(ims[0].shape[:2]) < 128: return
    if len({i.shape for i in ims}) != 1 or units != {ims[0].shape[1::-1]}: return name, "sheets of several sizes"
    cubes = [c for g in G for b in g["bones"] for c in b.get("cubes", [])]; kinds = {type(c.get("uv")) for c in cubes}
    if kinds == {dict}:
        if any(set(q) != {"uv", "uv_size"} or any(v != int(v) for v in q["uv"] + q["uv_size"]) for c in cubes for q in c["uv"].values()): return name, "paint between two texels"
        a = {"g": {"bones": [b for g in G for b in g["bones"]], "description": {}}, "ims": ims}; lean.pack(a); new = a["ims"]
    elif kinds == {list}: new = nets(cubes, ims)
    else: return name, "two kinds of paint"
    if new: new = [np.pad(i, ((0, -len(i) % trim_sheets.ROWS), (0, 0), (0, 0))) for i in new]         # whole blocks of 16 rows, as trim_sheets.py wants
    if new is None or new[0].size >= ims[0].size: return name, "would not get smaller"
    H, W = new[0].shape[:2]; was = ims[0].shape
    if not check:
        for g in G: g["description"].update(texture_width=W, texture_height=H)
        for p, d in geos.items(): old = p.read_text(encoding="utf-8"); m = re.search(r'\n([ \t]+)"', old); p.write_text(json.dumps(d, separators=(",", ":")) + "\n" if not m else json.dumps(d, indent=len(m[1]) if m[1][0] == " " else "\t") + "\n", encoding="utf-8")
        for t, i in zip(tex, new): Image.fromarray(i).save(RP / f"{t}.png", optimize=True)
    return name, len(tex), f"{was[1]}x{was[0]}", f"{W}x{H}", was[0] * was[1] * 4 * len(tex) / 1e6, W * H * 4 * len(tex) / 1e6
if __name__ == "__main__":
    want = tuple(a for a in sys.argv[1:] if a[0] != "-"); jobs = []
    for tex, geos in trim_sheets.groups():
        ids = [g["description"]["identifier"].split("geometry.qol_")[-1] for _, g in geos]
        if not any(APART.search(n) for n in ids + tex) and (not want or any(n.startswith(want) for n in ids)): jobs.append((tex, [p for p, _ in geos], "--check" in sys.argv))
    with ProcessPoolExecutor(lean.WORK) as pool: R = [r for r in pool.map(one, sorted(jobs, key=lambda j: -(RP / f"{j[0][0]}.png").stat().st_size)) if r]
    done = sorted((r for r in R if len(r) > 2), key=lambda r: r[5] - r[4])
    for n, k, w, h, a, b in done: print(f"{n} ({k}): {w} -> {h}, {a:.2f} -> {b:.2f} MB")
    for r in R:
        if len(r) == 2: print("left alone,", *r)
    print(f"{len(done)} animals: {sum(r[4] for r in done):.1f} -> {sum(r[5] for r in done):.1f} MB unpacked")
