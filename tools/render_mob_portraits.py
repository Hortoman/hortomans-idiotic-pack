#!/usr/bin/env python3
"""Render the 256x256 RGBA Tome portraits of the zoo mobs that the Kings script does not cover (19 mobs).
Shares the rasterizer of render_king_portraits.py and adds box-UV cubes for the two dead astronauts, whose suit is a
hollow second layer: the vanilla mob goes inside, as in the game, read from a checkout of Mojang's bedrock-samples.

Run from repo root:
    uv run --with pillow --with numpy python tools/render_mob_portraits.py --vanilla /path/to/bedrock-samples
"""
import argparse
import json
import math
import re
from pathlib import Path
import numpy as np
from PIL import Image
from render_king_portraits import A, FACE, OUT, RP, ZERO, load_entity_items, render_portrait, rot

LOOKS = [
    # (entity_name, texture_key, yaw, pitch)
    ("look_beetle_adult",        "a",         130.0, 28.0),
    ("look_beetle_ball",         "a",          35.0, 20.0),
    ("look_diprotodon_adult",    "a_ochre",   124.0, 12.0),
    ("look_echidna_adult",       "a_straw",   124.0, 14.0),
    ("look_megatherium_adult",   "a_sand",    124.0, 10.0),
    ("look_palorchestes_adult",  "a_umber",   130.0, 12.0),
    ("look_pangolin_adult",      "a_amber",   140.0, 18.0),
    ("look_rhino_female",        "a",         130.0, 28.0),
    ("look_rhino_grub",          "a",         124.0, 18.0),
    ("look_rhino_male",          "a",         106.0, 30.0),
    ("look_termite_glue",        "a",         140.0, 30.0),
    ("look_termite_jaws",        "a",         140.0, 30.0),
    ("look_termite_king",        "a",         140.0, 30.0),
    ("look_termite_queen",       "a",         134.0, 28.0),
    ("look_termite_worker",      "a",         140.0, 30.0),
    ("solifuge",                 "a",         130.0, 24.0),
    ("look_thylacoleo_adult",    "a_tawny",   124.0, 12.0),
    ("look_whollydooleya_adult", "a_rust",    124.0, 12.0),
]
RETRACTED = ("tongue0",)   # the idle clips pull it inside the mouth, the bare model has it out
ASTRONAUTS = [
    # (entity_name, vanilla geometry file, vanilla texture)
    ("astronaut_husk",    "husk.geo.json",    "zombie/husk.png"),
    ("astronaut_parched", "parched.geo.json", "parched/parched.png"),
]
ASTRONAUT_VIEW = (152.0, 8.0)


def read_geometry(path):
    text = re.sub(r"//[^\n]*", "", path.read_text(encoding="utf-8"))   # the samples carry comments
    data = json.loads(re.sub(r",(\s*[}\]])", r"\1", text))
    if "minecraft:geometry" in data:
        g = data["minecraft:geometry"][0]
        return g["bones"], g["description"]["texture_width"], g["description"]["texture_height"]
    g = next(v for k, v in data.items() if k.startswith("geometry."))   # format 1.8
    return g["bones"], g["texturewidth"], g["textureheight"]


def box_faces(uv, size):
    """Bedrock box layout: east, north, west, south in a row, with up and down above north and west."""
    u, v = uv
    w, h, d = (max(1, math.ceil(x)) for x in size)
    return {
        "east":  (u, v + d, d, h),
        "north": (u + d, v + d, w, h),
        "west":  (u + d + w, v + d, d, h),
        "south": (u + 2 * d + w, v + d, w, h),
        "up":    (u + d, v, w, d),
        "down":  (u + d + w, v, w, d),
    }


def load_box_items(geo_path, tex_path):
    """Unrotated box-UV models only, which is all the astronauts need."""
    im = np.asarray(Image.open(tex_path).convert("RGBA")).astype(float)
    bones, tw, th = read_geometry(geo_path)
    sx, sy = im.shape[1] / tw, im.shape[0] / th
    items = []
    for b in bones:
        assert not any(b.get("rotation", ZERO)), b["name"]
        if b.get("neverRender"):
            continue
        for c in b.get("cubes", []):
            assert not any(c.get("rotation", ZERO)), b["name"]
            grow = c.get("inflate", 0.0)
            mirror = c.get("mirror", b.get("mirror", False))
            boxes = box_faces(c["uv"], c["size"])
            if mirror:
                boxes["east"], boxes["west"] = boxes["west"], boxes["east"]
            o, s = c["origin"], A(*c["size"])
            a = A(-o[0] - s[0], o[1], o[2]) - grow
            faces = {}
            for fn, (x, y, w, h) in boxes.items():
                ax, sg, u, ur, _, vr = FACE[fn]
                T = im[int(round(y * sy)):int(round((y + h) * sy)), int(round(x * sx)):int(round((x + w) * sx))]
                if mirror:
                    T = T[:, ::-1]
                T = np.swapaxes(T, 0, 1)
                if ur:
                    T = T[::-1]
                if vr:
                    T = T[:, ::-1]
                rgb = T[..., :3].copy()
                rgb[T[..., 3] < 128] = np.nan
                i, j = [e for e in range(3) if e != ax]
                k = rgb if i == u else np.swapaxes(rgb, 0, 1)
                faces[ax, sg] = (i, j, k.shape[0], k.shape[1], k)
            items.append((np.eye(3), np.zeros(3), (a, s + 2 * grow, faces)))
    return items


def save(name, items, yaw, pitch):
    img = render_portrait(items, yaw=yaw, pitch=pitch, size=512, out_size=256, pad=0.06)
    img.save(OUT / f"{name}.png")
    cov = float((np.asarray(img)[..., 3] > 16).mean()) * 100.0
    print(f"rendered {name:28s} cubes={len(items):3d} cov={cov:4.1f}%")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vanilla", type=Path, help="checkout of Mojang's bedrock-samples; without it the astronauts are skipped")
    args = ap.parse_args()
    for name, tex_key, yaw, pitch in LOOKS:
        save(name, load_entity_items(name, tex_key, extra_hidden=RETRACTED), yaw, pitch)
    if not args.vanilla:
        print("skipped the two astronauts: they need --vanilla")
        return
    vanilla = args.vanilla / "resource_pack"
    for name, geo, tex in ASTRONAUTS:
        inside = load_box_items(vanilla / "models" / "entity" / geo, vanilla / "textures" / "entity" / tex)
        suit = load_box_items(RP / "models" / "entity" / f"{name}.geo.json",
                              RP / "textures" / "entity" / f"{name.replace('astronaut', 'qol_suit')}.png")
        save(name, inside + suit, *ASTRONAUT_VIEW)


if __name__ == "__main__":
    main()
