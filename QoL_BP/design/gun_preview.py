"""Picture of the guns and their item icons (images/guns.png). Run from QoL_BP: python3 design/gun_preview.py"""
import json, os, math
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def render(geo, tex, S=17, size=(520, 230)):
    cubes = json.load(open(f"{RP}/models/entity/{geo}.geo.json"))["minecraft:geometry"][0]["bones"][0]["cubes"]
    t = Image.open(f"{RP}/textures/attachable/{tex}.png").convert("RGBA")
    a, b = math.radians(70), math.radians(18)   # seen from the side, a little above
    def proj(p):
        x, y, z = p; u = -z * math.sin(a) + x * math.cos(a); d = z * math.cos(a) + x * math.sin(a)
        return u, y * math.cos(b) - d * math.sin(b), y * math.sin(b) + d * math.cos(b)
    faces = []
    for c in cubes:
        (x0, y0, z0), (w, h, l) = c["origin"], c["size"]; x1, y1, z1 = x0 + w, y0 + h, z0 + l
        col = t.getpixel((int(c["uv"]["north"]["uv"][0]), 0))[:3]
        for pts, k in (([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], 1.0), ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], 1.18), ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], 0.75)):
            q = [proj(p) for p in pts]; faces.append((sum(p[2] for p in q) / 4, [(p[0], p[1]) for p in q], tuple(min(255, int(v * k)) for v in col)))
    im = Image.new("RGB", size, (112, 122, 140)); d = ImageDraw.Draw(im)
    xs = [p[0] for f in faces for p in f[1]]; ys = [p[1] for f in faces for p in f[1]]; mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for _, q, col in sorted(faces, key=lambda f: f[0]):
        d.polygon([(size[0] / 2 + (u - mx) * S, size[1] / 2 - (v - my) * S) for u, v in q], fill=col, outline=tuple(v // 2 for v in col))
    return im
out = Image.new("RGB", (1560, 330), (112, 122, 140))
for i, (g, t, icon) in enumerate((("qol_laser_gun", "qol_laser_gun_copper", "laser_gun_copper"), ("qol_laser_shotgun", "qol_laser_shotgun_iron", "laser_shotgun_iron"), ("qol_laser_postal", "qol_postal_shotgun_gold", "postal_shotgun_gold"))):
    out.paste(render(g, t), (i * 520, 0)); ic = Image.open(f"{RP}/textures/items/qol_{icon}.png").convert("RGBA").resize((96, 96), 0); out.paste(ic, (i * 520 + 212, 232), ic)
os.makedirs(os.path.join(os.path.dirname(H), "images"), exist_ok=True); out.save(os.path.join(os.path.dirname(H), "images", "guns.png"))
