"""The preview becomes the model: writes Bedrock files from a beast of the kit, straight from the boxes and paint it was drawn with.
uv run --with pillow --with numpy python export.py thylacoleo   -> export/<name>/

Space: ours is right-handed, front -z. Bedrock's x runs the other way, so x is mirrored and a rotation (a, b, c) is written (-a, -b, c), order Z*Y*X.
Same rule as Blockbench's own Bedrock exporter and as design/pose.py in the pack. Our "R" sits at -x, which is the animal's LEFT: names are swapped here."""
import base64, importlib, io, json, os, re, sys
from kit import *
# file face -> (axis, side, texture runs along, reversed?, texture runs down, reversed?), in our space
FACE = {"north": (2, 0, 0, 1, 1, 1), "south": (2, 1, 0, 0, 1, 1), "east": (0, 1, 2, 1, 1, 1), "west": (0, 0, 2, 0, 1, 1), "up": (1, 1, 0, 1, 2, 1), "down": (1, 0, 0, 1, 2, 0)}
SIDE = re.compile(r"^(F|H|G|T|C|K|lip|ear|tip)([LR])(\d*)$")
def name(n): q = SIDE.match(n); return q[1] + "RL"["LR".index(q[2])] * 1 + q[3] if q else n
num = lambda v: round(float(v), 4) + 0.0
def turned(v): return [num(-v[0]), num(-v[1]), num(v[2])]

def hidden(c, ax, sg, cubes):
    """a face nobody can see: every texel lies inside one other box of the same bone"""
    g = [np.linspace(c[0][i] + .02, c[0][i] + c[1][i] - .02, 5) for i in range(3)]; g[ax] = np.array([c[0][ax] + c[1][ax] * sg]); p = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3)
    return any(o is not c and ((p > o[0] + 1e-3) & (p < o[0] + o[1] - 1e-3)).all() for o in cubes)
def flat(c, ax, sg, before):
    """same plane, same way out, overlapping an earlier box: they would flicker in the game"""
    v = c[0][ax] + c[1][ax] * sg; o = [i for i in range(3) if i != ax]
    return any(abs(v - (b[0][ax] + b[1][ax] * sg)) < .03 and all(min(c[0][i] + c[1][i], b[0][i] + b[1][i]) - max(c[0][i], b[0][i]) > .05 for i in o) for b in before)
def part(m, bones, cubes_of, rects, rep):
    out = []
    for n in bones:
        par, piv, _ = m.b[n]; cs = cubes_of(n); g = {"name": name(n)}
        if par in bones: g["parent"] = name(par)
        g["pivot"] = [num(-piv[0]), num(piv[1]), num(piv[2])]
        if any(m.rest[n]): g["rotation"] = turned(m.rest[n])
        done = []; g["cubes"] = []
        for c in cs:
            lo, hi = c[0].copy(), c[0] + c[1]
            for ax in range(3):
                for sg in (0, 1):
                    k = 0
                    while flat([lo, hi - lo], ax, sg, done) and k < 6:          # the earlier box wins, as in the preview
                        k += 1; rep["nudged"] += k == 1
                        if sg: hi[ax] -= .06
                        else: lo[ax] += .06
            q = [lo, hi - lo, c[2], c[3]]; done.append(q); e = {"origin": [num(-hi[0]), num(lo[1]), num(lo[2])], "size": [num(v) for v in hi - lo], "uv": {}}
            for f, (ax, sg, u, ur, v, vr) in FACE.items():
                rep["faces"] += 1
                if hidden(c, ax, sg, cs): rep["hidden"] += 1; continue
                i, j, ni, nj, t = faces(c)[ax, sg]; t = t if i == u else np.swapaxes(t, 0, 1); t = t[::-1] if ur else t; t = t[:, ::-1] if vr else t; rects.append((np.clip(np.swapaxes(t, 0, 1), 0, 255).astype("uint8"), e["uv"], f))
            g["cubes"].append(e)
        if not g["cubes"]: del g["cubes"]
        out.append(g)
    return out
def pack(rects):
    """tallest first on shelves; the smallest power-of-two sheet that takes them all"""
    order = sorted(rects, key=lambda r: (-r[0].shape[0], -r[0].shape[1]))
    for W, H in ((128, 128), (256, 128), (256, 256), (512, 256), (512, 512), (1024, 512), (1024, 1024)):
        x = y = h = 0; pos = []
        for t, _, _ in order:
            a, b = t.shape[1], t.shape[0]
            if x + a > W: x, y, h = 0, y + h, 0
            if y + b > H or a > W: break
            pos.append((x, y)); x += a; h = max(h, b)
        else:
            im = np.zeros((H, W, 4), "uint8")
            for (t, uv, f), (x, y) in zip(order, pos): b, a = t.shape[:2]; im[y:y + b, x:x + a, :3] = t; im[y:y + b, x:x + a, 3] = 255; uv[f] = {"uv": [x, y], "uv_size": [a, b]}
            return im, W, H
    raise SystemExit("does not fit in 1024 x 1024")
def geometry(id_, bones, W, H, box): return {"description": {"identifier": id_, "texture_width": W, "texture_height": H, "visible_bounds_width": box[0], "visible_bounds_height": box[1], "visible_bounds_offset": [0, box[1] / 2 - 1, 0]}, "bones": bones}
def track(m, fr, step):
    """a film of poses -> keyframes, only for what moves or is not at rest"""
    o = {}
    for n in m.b:
        for what, i, f in (("rotation", 0, turned), ("position", 1, lambda v: [num(-v[0]), num(v[1]), num(v[2])])):
            ks = [f(P.get(n, (Z, Z))[i]) for P in fr]
            if any(any(k) for k in ks): o.setdefault(name(n), {})[what] = ks[0] if all(k == ks[0] for k in ks) else {f"{j * step:.3f}": k for j, k in enumerate(ks)}
    return o
def export(m, films=(), ident=None, out=None):
    """films: (name, [poses], seconds, loop)"""
    n = ident or m.name; q = f"qol_{n}"; rects = []; rep = dict(faces=0, hidden=0, nudged=0); live = part(m, list(m.b), lambda b: m.b[b][2], rects, rep)
    need = []
    for b in m.bones:
        c = b
        while c: need.append(c); c = m.b[c][0]
    need = [b for b in m.b if b in need]; bare = part(m, need, lambda b: m.bones.get(b, []) + m.teeth.get(b, []), rects, rep) if m.bones else None
    im, W, H = pack(rects); size = lambda items: (lambda p: (float(np.ptp(p, 0).max()), float(p[:, 1].max())))(np.array([R @ (c[0] + c[1] * A(i, j, l)) + t for R, t, cs in items for c in cs for i in (0, 1) for j in (0, 1) for l in (0, 1)])); w, h = size(D.items(m, {})); box = [math.ceil(w / 16) + 2, math.ceil(h / 16) + 2]
    geo = {"format_version": "1.12.0", "minecraft:geometry": [geometry(f"geometry.{q}", live, W, H, box)]}; skull = {"format_version": "1.12.0", "minecraft:geometry": [geometry(f"geometry.{q}_skull", bare, W, H, box)]} if bare else None
    an = {"format_version": "1.8.0", "animations": {f"animation.{q}.{a}": {"loop": lp, "animation_length": num(sec), "bones": track(m, fr, sec / max(1, len(fr) - 1))} for a, fr, sec, lp in films}}
    ce = {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{n}", "materials": {"default": "entity_alphatest"}, "textures": {"default": f"textures/entity/{q}"}, "geometry": {"default": f"geometry.{q}"}, "animations": {a[0]: f"animation.{q}.{a[0]}" for a in films}, "scripts": {"scale": str(num(1 / m.den)), "animate": [films[0][0]] if films else []}, "render_controllers": ["controller.render.default"]}}}
    b = io.BytesIO(); Image.fromarray(im).save(b, "PNG", optimize=True); png = b.getvalue(); spec = {"format": "mobspec1", "name": n, "texture": {"width": W, "height": H, "png": "data:image/png;base64," + base64.b64encode(png).decode()}, "files": {"geometry": geo, "animation": an, "client_entity": ce}}
    if out:
        os.makedirs(out, exist_ok=True); w_ = lambda f, d: json.dump(d, open(f"{out}/{f}", "w"), separators=(",", ":"))
        w_(f"{n}.mobspec.json", spec); w_(f"{n}.geo.json", geo); w_(f"{n}.animation.json", an); w_(f"{n}.entity.json", ce); open(f"{out}/{q}.png", "wb").write(png)
        if skull: w_(f"{n}_skull.geo.json", skull)
        for s, t in (("FL3", "front"), ("HL3", "hind")): m.sole(s).save(f"{out}/{n}_print_{t}.png")
    used = sum(r[0].shape[0] * r[0].shape[1] for r in rects); rep.update(sheet=f"{W}x{H}", filled=round(used / W / H, 2), kb=len(json.dumps(spec)) // 1024); return spec, skull, im, rep
if __name__ == "__main__":
    mod = {"thylacoleo": "thylacoleo_v2", "whollydooleya": "whollydooleya_v2", "palorchestes": "palorchestes_v2", "diprotodon": "diprotodon_v3", "megatherium": "megatherium_v2"}
    for a in sys.argv[1:]:
        if a == "sizes":
            for n, f in mod.items(): print(n, export(importlib.import_module(f).beast())[3])
            continue
        b = importlib.import_module(mod[a]); m = b.beast(); films = [("stand", [b.STAND], 1, True), ("bite", [{**b.STAND, **b.mouth(i / 44)} for i in range(45)], 2.64, False), ("grab", [{**b.STAND, **b.hand(ease(.12, .34, i / 40) * (1 - ease(.72, .92, i / 40)))} for i in range(41)], 2.4, False)] if a == "thylacoleo" else [("stand", [b.WALK], 1, True)]
        print(a, export(m, films, out=f"{OUT}/export/{a}")[3])
