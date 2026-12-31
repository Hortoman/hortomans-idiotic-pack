#!/usr/bin/env python3
"""What does a drawn animal cost? One made-up body, `qol:cost_body`, in nine builds that look the same and differ in ONE thing each: rows of the automatic test in the
zoo's performance hall (scripts/zoo_lab.js), which changes the build of the things that already stand there. "still" has the many bones of "bones" and moves only the few: the two together tell a bone from a moving bone.
"thin" and "heavy" make the same small move from keys, as our animals do: one clip of 24 channels and 5 keys each, or three clips at once, 72 channels and 41 keys each, as much as the heaviest of ours plays (a Baryonyx walking: 80 channels, 2,211 keys). Then "bare", one small box, for what a thing costs by being there; and "full" and "far", the two bodies of the Diprotodon, which stand still. Its skin is thin plates: the big side is seen, the edges have next to no area, so more faces do not mean more paint on the screen.
BUILDS is in the order of BUILDS in zoo_lab.js; tests/cost_test.mjs counts the files. Run from QoL_BP. Needs numpy and pillow."""
import json, os
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
BUILDS = ["base", "faces", "boxes", "bones", "still", "holes", "culled", "thin", "heavy", "bare", "full", "far"]
BODY = {"still": "bones", "bare": "bare", "full": "full", "far": "far", **{k: k for k in BUILDS[:4]}}                  # the others wear the first; SKIN and MATERIAL the same way
SKIN = {"holes": "holes", "full": "beast", "far": "beast"}; MATERIAL = {"culled": "culled"}; BEAST = "look_diprotodon_adult"
TILE, THICK, SHEET = 3, .2, 128                                                 # units a plate; its edge; side of the sheet
CLIPS = {**{k: ["few"] for k in BUILDS[:7]}, "bones": ["many"], "thin": ["thin"], "heavy": ["dense", "rest", "shift"]}
PARTS = {"trunk": ((-6, 14, -14), (12, 12, 27)), "neck": ((-3, 23, -23), (6, 9, 9)), "head": ((-4.5, 26, -36), (9, 9, 13)), "tail": ((-1.5, 17, 13), (3, 6, 15)),
         **{f"leg{i}": ((x, 0, z), (6, 14, 6)) for i, (x, z) in enumerate(((-7, -13), (1, -13), (-7, 6), (1, 6)))}}
OUT = {"west": (0, 1), "east": (0, 0), "up": (1, 1), "down": (1, 0), "south": (2, 1), "north": (2, 0)}      # side of a box: axis, far end. In the file x runs against the game: west is the far x
def wj(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: json.dump(d, f, separators=(",", ":")); f.write("\n")
def plates():
    """(part, side that shows, corner, size) of every plate of the skin"""
    out = []
    for name, (o, s) in PARTS.items():
        for side, (ax, far) in OUT.items():
            i, j = [k for k in range(3) if k != ax]; ni, nj = round(s[i] / TILE), round(s[j] / TILE)
            for a in range(ni):
                for b in range(nj):
                    c, z = list(o), [0, 0, 0]; c[i] += a * s[i] / ni; c[j] += b * s[j] / nj; c[ax] += s[ax] - THICK if far else 0; z[i], z[j], z[ax] = s[i] / ni, s[j] / nj, THICK; out.append((name, side, c, z))
    return out
def body(kind):
    boxes, k = {}, 0
    for n, (part, side, o, s) in enumerate(plates()):
        ax = OUT[side][0]; edges = [f for f in OUT if OUT[f][0] != ax]; shown = [side, edges[0]] if kind != "faces" else [side, *edges]; u, v = n % 40 * 3, n // 40 * 125 // 12               # all over the sheet
        uv = {f: {"uv": [u, v], "uv_size": [3, 3] if f == side else [3, 1]} for f in shown}; cube = lambda f: {"origin": [round(q, 3) for q in o], "size": [round(q, 3) for q in s], "uv": f}
        boxes.setdefault(part, []).extend([cube({f: q}) for f, q in uv.items()] if kind == "boxes" else [cube(uv)])
    many, bones = 15 if kind == "bones" else 3, [{"name": "body", "pivot": [0, 14, 0]}]
    for part, (o, s) in PARTS.items():
        c = boxes[part]
        for i in range(many): bones.append({"name": f"{part}_{i}", "parent": "body", "pivot": [o[q] + s[q] / 2 for q in range(3)], "cubes": c[len(c) * i // many:len(c) * (i + 1) // many]})
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.qol_cost_{kind}", "texture_width": SHEET, "texture_height": SHEET, "visible_bounds_width": 5, "visible_bounds_height": 4, "visible_bounds_offset": [0, 1, 0]}, "bones": bones}]}
CLIP_NAMES = ["few", "many", "thin", "dense", "rest", "shift"]
def keyed(what, n, high):
    """n steps in two seconds, straight from one to the next, along the same four slopes: more keys, not another move"""
    num = lambda x: int(x) if x == int(x) else round(x, 3); up = lambda t: (lambda q: q if q <= 1 else 2 - q if q <= 3 else q - 4)(t * 2) * high
    return {"loop": True, "animation_length": 2, "bones": {b["name"]: {what: {str(round(2 * i / n, 2)): [num(up(2 * i / n)), 0, 0] for i in range(n + 1)}} for b in body("base")["minecraft:geometry"][0]["bones"][1:]}}
def bare():
    side = {"uv": [0, 0], "uv_size": [8, 8]}
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_cost_bare", "texture_width": SHEET, "texture_height": SHEET, "visible_bounds_width": 2, "visible_bounds_height": 2, "visible_bounds_offset": [0, .5, 0]},
        "bones": [{"name": "body", "pivot": [0, 0, 0], "cubes": [{"origin": [-4, 0, -4], "size": [8, 8, 8], "uv": {f: side for f in OUT}}]}]}]}
def sheets():
    r = np.random.default_rng(7); im = np.zeros((SHEET, SHEET, 4), np.uint8); g = r.integers(-14, 14, (SHEET, SHEET, 1)); im[..., :3] = np.clip(np.array([150, 116, 74]) + g, 0, 255); im[..., 3] = 255; hole = im.copy(); y, x = np.mgrid[:SHEET, :SHEET]; hole[(x + y) % 2 == 0] = 0
    return {"small": im, "holes": hole}
def main():
    for k in BUILDS[:4]: wj(f"{RP}/models/entity/qol_cost_{k}.geo.json", body(k))
    wj(f"{RP}/models/entity/qol_cost_bare.geo.json", bare())
    for n, im in sheets().items(): Image.fromarray(im).save(f"{RP}/textures/entity/qol_cost_{n}.png", optimize=True)
    sway = lambda geo, only=None: {"loop": True, "animation_length": 2, "bones": {b["name"]: {"rotation": ["math.sin(query.anim_time * 180) * 2", 0, 0]} for b in geo["minecraft:geometry"][0]["bones"][1:] if not only or b["name"] in only}}   # the same small move for every bone there is; the few are in every build by name
    wj(f"{RP}/animations/cost_body.animation.json", {"format_version": "1.8.0", "animations": {"animation.qol_cost.few": sway(body("base")), "animation.qol_cost.many": sway(body("bones")), **{f"animation.qol_cost.{n}": keyed(*k) for n, k in {"thin": ("rotation", 4, 2), "dense": ("rotation", 40, 2), "rest": ("rotation", 40, 0), "shift": ("position", 40, 0)}.items()}}})
    when = lambda clip: " || ".join(f"query.property('qol:build') == {BUILDS.index(k)}" for k, c in CLIPS.items() if clip in c)
    pick = lambda what, f: {f"Array.{what}": [f(k) for k in BUILDS]}; q = "[query.property('qol:build')]"
    wj(f"{RP}/render_controllers/cost_body.render_controllers.json", {"format_version": "1.10.0", "render_controllers": {"controller.render.qol_cost_body": {
        "arrays": {"geometries": pick("bodies", lambda k: f"Geometry.{BODY.get(k, 'base')}"), "textures": pick("sheets", lambda k: f"Texture.{SKIN.get(k, 'small')}"), "materials": pick("skins", lambda k: f"Material.{MATERIAL.get(k, 'default')}")},
        "geometry": f"Array.bodies{q}", "materials": [{"*": f"Array.skins{q}"}], "textures": [f"Array.sheets{q}"]}}})
    wj(f"{RP}/entity/cost_body.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:cost_body", "materials": {"default": "entity_alphatest", "culled": "entity"},
        "textures": {**{n: f"textures/entity/qol_cost_{n}" for n in ("small", "holes")}, "beast": f"textures/entity/{BEAST}_a_ochre"}, "geometry": {**{k: f"geometry.qol_cost_{k}" for k in (*BUILDS[:4], "bare")}, "full": f"geometry.qol_{BEAST}", "far": f"geometry.qol_{BEAST}_far"}, "animations": {n: f"animation.qol_cost.{n}" for n in CLIP_NAMES},
        "scripts": {"scale": f"query.property('qol:build') >= {BUILDS.index('full')} ? 0.5 : 1.0", "animate": [{n: when(n)} for n in CLIP_NAMES]}, "render_controllers": ["controller.render.qol_cost_body"]}}})
    wj(f"{H}/entities/cost_body.json", {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": "qol:cost_body", "is_spawnable": False, "is_summonable": True, "is_experimental": False,
        "properties": {"qol:build": {"type": "int", "range": [0, len(BUILDS) - 1], "default": 0, "client_sync": True}}}, "components": {"minecraft:type_family": {"family": ["qol_still", "inanimate"]}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:collision_box": {"width": .9, "height": 1.4},
        "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": False}]}}}})
    p = f"{RP}/texts/en_US.lang"; key = "entity.qol:cost_body.name"; rows = [l for l in open(p, encoding="utf-8").read().split("\n") if l.split("=")[0] != key and l.strip()]
    with open(p, "w", encoding="utf-8") as f: f.write("\n".join([*rows, f"{key}=Test Body"]) + "\n")
    for k in BUILDS[:4]: b = body(k)["minecraft:geometry"][0]["bones"]; c = [q for x in b for q in x.get("cubes", [])]; print(k, len(c), "boxes", sum(len(q["uv"]) for q in c), "faces", len(b), "bones")
if __name__ == "__main__": main()
