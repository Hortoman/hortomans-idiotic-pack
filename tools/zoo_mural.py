#!/usr/bin/env python3
"""The map of the zoo on the wall of the hub (scripts/zoo_mural.js): one picture on one flat sheet, `qol:zoo_mural`. Left the island from above, right who lives where.
Everything is read from the plan the game builds (zoo_land.js) and from the pack's own animal pictures, so it is true by construction; run it again after any change to the zoo:
    python3 tools/zoo_mural.py            tests/mural_test.mjs says when it is out of date. Needs numpy and pillow."""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BP, RP = os.path.join(ROOT, "QoL_BP"), os.path.join(ROOT, "QoL_RP")
sys.path[:0] = [os.path.join(ROOT, "tools"), BP]
from zoo_common import dump, color
from make_zoo_lab import FONT

W, H, F, HALF, Y0, Y1 = 1280, 720, 64, 224, 38, 150
FONT = {**FONT, "J": "00111 00010 00010 00010 00010 10010 01100", "Q": "01110 10001 10001 10001 10101 10010 01101", "6": "01110 10000 10000 11110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110",
        ",": "00000 00000 00000 00000 00100 00100 01000", ".": "00000 00000 00000 00000 00000 01100 01100", ":": "00000 01100 01100 00000 01100 01100 00000", "?": "01110 10001 00001 00110 00100 00000 00100", "-": "00000 00000 00000 01110 00000 00000 00000"}
CREAM, BRASS, BOARD = (240, 232, 208), (206, 168, 92), (22, 32, 40)
WINGS = {"east": ("EAST", (232, 104, 62)), "west": ("WEST", (240, 190, 60)), "north": ("NORTH", (74, 170, 240)), "south": ("SOUTH", (150, 214, 70)), "basement": ("BASEMENT", (206, 130, 240)), "insects": ("INSECT HOUSE", (196, 224, 90)), "gods": ("GODS", (255, 110, 110))}
KINDS = [(232, 104, 62), (240, 190, 60), (120, 200, 230), (74, 140, 240), (150, 214, 70), (255, 110, 110), (206, 130, 240)]      # a colour for each shelf, in the order of byKind in zoo_catalog.js
SAFARI = ("LIVING ANIMALS: ", (245, 150, 90))
# name, x, z, size of the letters, colour
PLACES = [("RACE TRACK", 78, 72, 1), ("ARENA", 78, 56, 1), ("RESIDENCE", 81, -50, 1), ("CLIFFS", 83, -100, 1), ("MOUNTAIN", 88, -160, 1), ("WOODS", -84, -84, 1), ("LAKE", -84, 82, 1), ("RUINS", 62, 104, 1), ("TEST HALL", 116, 128, 1), ("INSECT HOUSE", 56, 198, 1), ("GODS, MONSTERS", -106, 145, 1),
          ("OVERWORLD", -168, -206, 2), ("MARS", 190, -206, 2), ("NETHER", -180, 208, 2), ("THE END", 178, 208, 2)]

def blur(a, r):
    for axis in (0, 1, 0, 1):
        q = np.cumsum(np.pad(a, [(r + 1, r) if k == axis else (0, 0) for k in (0, 1)], mode="edge"), axis, dtype=np.float64); a = (np.take(q, range(2 * r + 1, q.shape[axis]), axis) - np.take(q, range(q.shape[axis] - 2 * r - 1), axis)) / (2 * r + 1)
    return a.astype(np.float32)

def relief(ops, seed=4):
    """Colour and height of the highest block of every column, then sun, shadows, water and grain: the way the map of the HUD does it, with nothing to save."""
    n = 2 * HALF; g = np.zeros((n, Y1 - Y0, n), np.uint16); names = [""]; at = {}
    for a, b, c, e, f, h, t in ops:
        name = t.split(" ")[0]
        if name == "barrier" or e < -HALF or a >= HALF or h < -HALF or c >= HALF or f < Y0 or b >= Y1: continue
        k = 0 if name == "air" or name.startswith("light_block") else at.setdefault(name, len(at) + 1)
        g[max(a, -HALF) + HALF:min(e, HALF - 1) + HALF + 1, max(b, Y0) - Y0:min(f, Y1 - 1) - Y0 + 1, max(c, -HALF) + HALF:min(h, HALF - 1) + HALF + 1] = k
    names += list(at); solid = np.array([False] + [q != "water" for q in names[1:]]); wet = g == at.get("water", 65535)
    def top(mask): any_ = mask.any(1); return np.where(any_, mask.shape[1] - 1 - mask[:, ::-1].argmax(1), 0), any_
    height, _ = top(g > 0); bed, _ = top(solid[g]); X, Z = np.mgrid[:n, :n]; pal = np.array([(0, 0, 0)] + [color(q) for q in names[1:]], np.float32)
    rgb = pal[g[X, height, Z]]; water = wet[X, height, Z]; glass = np.array(["glass" in q for q in names])[g[X, height, Z]]
    under = pal[g[X, bed, Z]]; deep = np.clip((height - bed) / 9, 0, 1)[..., None]
    rgb = np.where(water[..., None], under * (1 - deep) * .45 * np.array([.55, .8, 1]) + np.array([30, 92, 150]) * (.55 + .3 * (1 - deep)), rgb)
    rgb = np.where(glass[..., None], rgb * .55 + np.array([150, 196, 214]) * .4, rgb)
    S = 3; up = lambda a: a.repeat(S, 0).repeat(S, 1); hgt = up(height).astype(np.float32); r = np.random.default_rng(seed)
    leaf = up(np.array(["leaves" in q or "wart" in q or q in ("grass_block", "moss_block", "podzol") for q in names])[g[X, height, Z]])
    hgt += np.where(leaf, r.random(hgt.shape) * .9, r.random(hgt.shape) * .18); hgt = np.where(up(water), up(height) + .12 * np.sin(np.arange(n * S)[:, None] / 3.1 + np.arange(n * S)[None] / 5.3), hgt)
    dx, dz = np.gradient(blur(hgt, 1) * S / 2.2); light = (1.0 + .62 * dx + .62 * dz) / np.sqrt(1 + dx * dx + dz * dz); light = np.clip(light, .45, 1.5)
    shade = np.ones_like(hgt)                                           # the sun stands north-west: whoever is lower than the line to it lies in shadow
    for k in range(1, 40 * S, 2):
        q = np.full_like(hgt, -99); q[k:, k:] = hgt[:-k, :-k] - k * 1.414 / S * .82; shade = np.minimum(shade, 1 - .46 * np.clip((q - hgt) * 1.3, 0, 1))
    big = blur(up(height).astype(np.float32), 9 * S); hollow = np.clip(1 - (big - up(height)) * .016, .72, 1.12)
    out = up(rgb) * (light * shade * hollow)[..., None] * (1 + (r.random(hgt.shape) - .5) * .12)[..., None] * np.array([1.05, 1.0, .93]) * (1 + np.clip((up(height) + Y0 - F) / 90, -.1, .3))[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8).transpose(1, 0, 2)), S

def write(im, x, y, text, rgb, size=2, middle=False, edge=None):
    """Letters of five by seven, `size` pixels a dot. Returns where they end."""
    if middle: x -= (len(text) * 6 - 1) * size // 2; y -= 7 * size // 2
    dots = [(x + (n * 6 + px) * size, y + py * size) for n, c in enumerate(text) for py, line in enumerate(FONT.get(c, "").split()) for px, bit in enumerate(line) if bit == "1"]
    if edge is not None:
        for a, b in dots: im.paste(edge, (a - 2, b - 2, a + size + 2, b + size + 2))
    for a, b in dots: im.paste(rgb, (a, b, a + size, b + size))
    return x + len(text) * 6 * size

def main():
    d = dump(); p = d["p"]; mobs = {m["id"]: m for m in d["mobs"]}
    im = Image.new("RGB", (W, H), BOARD); isle, S = relief(d["ops"]); MAP, MX, MY = 672, 24, 24
    tint = Image.new("RGBA", isle.size); at = lambda v: int((v + HALF) * S)
    for wing, end in p["ends"].items():
        c = WINGS[wing][1] + (92,); a, b = 21, end + 2
        tint.paste(c, tuple(at(v) for v in {"east": (a, -21, b, 21), "west": (-b, -21, -a, 21), "north": (-21, -b, 21, -a), "south": (-21, a, 21, b)}[wing]))
    isle = Image.alpha_composite(isle.convert("RGBA"), tint).convert("RGB").resize((MAP, MAP), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    im.paste(BRASS, (MX - 4, MY - 4, MX + MAP + 4, MY + MAP + 4)); im.paste(isle, (MX, MY)); to = lambda x, z: (round(MX + (x + HALF) * MAP / 2 / HALF), round(MY + (z + HALF) * MAP / 2 / HALF))
    for name, x, z, size in PLACES: write(im, *to(x, z), name, CREAM, size + 1, True, (16, 20, 24))
    for wing, letter in (("east", "E"), ("west", "W"), ("north", "N"), ("south", "S")):
        r = p["ends"][wing] / 2 + 12; write(im, *to(*{"east": (r, 0), "west": (-r, 0), "north": (0, -r), "south": (0, r)}[wing]), letter, WINGS[wing][1], 3, True, (16, 20, 24))
    for q in (q for q in d["plots"] if not q.get("use")): write(im, *to(q["x0"] + 20, q["z0"] + 20), str(q["n"]), (196, 206, 186), 2, True, (40, 56, 36))
    hx, hz = to(0, 0)
    for r, c in ((11, (20, 20, 24)), (9, CREAM), (6, (222, 40, 40))): im.paste(c, (hx - r, hz - r, hx + r, hz + r), disc(r))
    write(im, hx, hz + 24, "YOU ARE HERE", CREAM, 2, True, (16, 20, 24))
    # who lives where
    x0, y, step, row = 720, 22, 44, 12
    write(im, x0, y, "THE ZOO", BRASS, 4); write(im, x0 + 196, y + 14, "TAP THE TABLE TO GO THERE", CREAM, 2); y += 42
    def shelf(title, rgb, ids, wings=()):
        nonlocal y
        im.paste(rgb, (x0, y, x0 + 10, y + 14)); write(im, x0 + 18, y, title, rgb, 2); y += 20
        mark = lambda i, a: wings and write(im, a[0] + step - 15, a[1] + step - 19, wings[i][0].upper(), WINGS[wings[i]][1], 2, edge=(20, 30, 38))      # the letter on the plan
        for i, one in enumerate(ids):
            if i and i % row == 0: y += step
            a = (x0 + i % row * step, y); im.paste((38, 52, 62), (a[0], a[1], a[0] + step - 4, a[1] + step - 4))
            if "icon" not in mobs[one]: write(im, a[0] + 21, a[1] + 21, "?", rgb, 4, True); mark(i, a); continue      # no portrait yet
            pic = Image.open(f"{RP}/{mobs[one]['icon']}.png").convert("RGBA"); pic = pic.crop(pic.getchannel("A").point(lambda v: 255 * (v > 40)).getbbox()); k = (step - 6) / max(pic.size); pic = pic.resize([max(1, round(v * k)) for v in pic.size], Image.LANCZOS); im.paste(pic, (a[0] + (step - 4 - pic.width) // 2, a[1] + (step - 4 - pic.height) // 2), pic)
            mark(i, a)
        y += step + 10
    shown = {}
    for kind, rgb in zip(d["kinds"], KINDS, strict=True):
        es = kind["list"]; shown[kind["title"]] = [e["title"] for e in es]; shelf(kind["title"].upper().replace("&", "AND"), rgb, [owner(e, mobs) for e in es], [e["house"] if e["house"] in WINGS else e["wing"] for e in es])
    for r in p["safari"]:
        if r["members"]: ids = list(dict.fromkeys(m.get("alive", m["id"]) for m in r["members"])); shelf(SAFARI[0] + r["title"].split("\n")[0].split("§")[0].upper(), SAFARI[1], ids); shown["safari"] = ids
    write(im, x0, y + 4, "N E S W: WING, B: BASEMENT, I G: HOUSES", (150, 162, 160), 2)
    print("ends at", y, "of", H, {k: len(v) for k, v in shown.items()})
    assert y + 18 < H - 8, "the shelves run off the picture"
    im.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(f"{RP}/textures/entity/zoo_mural.png", optimize=True); files(shown)

def disc(r): m = Image.new("L", (2 * r, 2 * r)); m.putdata([255 if (x - r + .5) ** 2 + (z - r + .5) ** 2 <= r * r else 0 for z in range(2 * r) for x in range(2 * r)]); return m
def owner(e, mobs):
    """The animal a scene is about: the first in it whose name is in the title, else the first."""
    ids = [m.get("alive", m["id"]) for m in e["members"]]; return next((i for i in ids if i in mobs and mobs[i]["name"].split(" (")[0] == e["title"]), next(i for i in ids if i in mobs))

BW, BH = 12, 6.75                                                          # blocks; the frame stands out round it
def files(shown):
    def wj(path, o): json.dump(o, open(path, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    face = lambda uv, size: {"north": {"uv": uv, "uv_size": size}}; w, h = BW * 16, BH * 16
    bar = lambda x, y, sx, sy: {"origin": [x, y, -1.2], "size": [sx, sy, 1.2], "uv": {k: {"uv": [22, 20], "uv_size": [.5, .5]} for k in ("north", "up", "down", "east", "west")}}      # a brass pixel of the map's own frame
    cubes = [{"origin": [-w / 2, 0, -.4], "size": [w, h, 0], "uv": face([0, 0], [W, H])}, bar(-w / 2 - 3, -3, w + 6, 3), bar(-w / 2 - 3, h, w + 6, 3), bar(-w / 2 - 3, 0, 3, h), bar(w / 2, 0, 3, h)]
    wj(f"{RP}/models/entity/qol_zoo_mural.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_zoo_mural", "texture_width": W, "texture_height": H, "visible_bounds_width": 13, "visible_bounds_height": 8, "visible_bounds_offset": [0, 3.4, 0]}, "bones": [{"name": "mural", "pivot": [0, 0, 0], "cubes": cubes}]}]})
    wj(f"{RP}/render_controllers/qol_zoo_mural.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_zoo_mural": {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"], "ignore_lighting": True}}})
    wj(f"{RP}/entity/zoo_mural.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:zoo_mural", "materials": {"default": "entity"}, "textures": {"default": "textures/entity/zoo_mural"}, "geometry": {"default": "geometry.qol_zoo_mural"}, "render_controllers": ["controller.render.qol_zoo_mural"]}}})
    wj(f"{BP}/entities/zoo_mural.json", {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": "qol:zoo_mural", "is_spawnable": False, "is_summonable": True, "is_experimental": False}, "components": {"minecraft:type_family": {"family": ["qol_board"]}, "minecraft:collision_box": {"width": .01, "height": .01},
        "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": False}]}, "minecraft:persistent": {}}}})
    p = f"{RP}/texts/en_US.lang"; key = "entity.qol:zoo_mural.name"; t = open(p, encoding="utf-8").read()
    if key not in t: open(p, "w", encoding="utf-8").write(t.rstrip("\n") + f"\n{key}=Map of the Zoo\n")
    wj(os.path.join(ROOT, "tools", "zoo_mural.json"), shown)               # what the picture shows, for the test

if __name__ == "__main__": main()
