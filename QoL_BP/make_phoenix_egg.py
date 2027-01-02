#!/usr/bin/env python3
"""The egg of the Black Phoenix (T64): entity qol:phoenix_egg_laid (lies there, four states of its shell), item qol:phoenix_egg, model and textures. What it does: scripts/phoenix_egg.js. The bird: tools/ares/install.py.   python3 make_phoenix_egg.py"""
import json, os, math
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(H, "..", "QoL_RP")
def wj(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(json.dumps(d, indent=1))
ROWS = [(8, 0, 1), (11, 1, 2), (13, 3, 3), (14, 6, 5), (13, 11, 3), (11, 14, 2), (9, 16, 2), (6, 18, 1)]          # width, height where it begins, how high: an egg in steps, in sixteenths of a block
def noise(x, y, z, s):
    n = (np.sin(x * 127.1 + y * 311.7 + z * 74.7 + s * 19.19) * 43758.5453); return n - np.floor(n)
def smooth(P, f, s):
    Q = P * f; I = np.floor(Q); F = Q - I; F = F * F * (3 - 2 * F); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out + noise(I[..., 0] + a, I[..., 1] + b, I[..., 2] + c, s) * np.abs(1 - a - F[..., 0]) * np.abs(1 - b - F[..., 1]) * np.abs(1 - c - F[..., 2])
    return out
def shell(P, lit, state):
    """black, with a sheen of oil like its feathers; the cracks run along the edges of cells, and behind them it glows"""
    n = smooth(P, .45, 1) * .6 + smooth(P, 1.1, 2) * .4; c = np.array((22, 21, 28.)) + n[..., None] * np.array((26, 27, 38.)); sh = smooth(P, .22, 5)[..., None]; c = c + np.where(sh > .6, 1, 0) * np.array((2, 10, 14.)); c = c * (.72 + .5 * np.asarray(lit)[..., None])
    spots = smooth(P, .8, 9) > .74; c = np.where(spots[..., None], c * .55, c)
    if state:
        G = np.stack(np.meshgrid(*[np.arange(-1, 5)] * 3, indexing="ij"), -1).reshape(-1, 3) * 5.6 + np.array((-11, -2, -11.)); G = G + np.stack([noise(G[:, 0], G[:, 1], G[:, 2], k) for k in (3, 4, 5)], -1) * 4.2; D = np.sort(np.linalg.norm(P[..., None, :] - G, axis=-1), axis=-1); e = D[..., 1] - D[..., 0]; w = (0, .30, .40, .62)[state]; part = smooth(P, .18, 7) < (0, .44, .58, .9)[state]; on = (e < w) & part; hot = np.clip(1 - e / w, 0, 1)[..., None]; c = np.where(on[..., None], np.array((120, 26, 6.)) * (1 - hot) + np.array((255, 176, 58.)) * hot, c)
    return np.clip(c, 0, 255)
def build():
    cubes, tex = [], [np.zeros((64, 128, 4), np.uint8) for _ in range(4)]; x = y = high = 0
    def face(w, h, P, lit):
        nonlocal x, y, high
        if x + w > 128: x, y, high = 0, y + high, 0
        assert y + h <= 64, "the sheet is full"; at = [x, y]
        for s in range(4): tex[s][y:y + h, x:x + w, :3] = shell(P, lit, s); tex[s][y:y + h, x:x + w, 3] = 255
        x += w; high = max(high, h); return {"uv": at, "uv_size": [w, h]}
    for w, y0, h in sorted(ROWS, key=lambda r: -r[2]):
        a = w / 2; u = np.arange(w) + .5 - a; v = y0 + h - (np.arange(h) + .5); U, V = np.meshgrid(u, v); L = (V / 19); uv = {}
        for side, P in (("north", np.stack((U, V, 0 * U - a), -1)), ("south", np.stack((-U, V, 0 * U + a), -1)), ("west", np.stack((0 * U - a, V, U), -1)), ("east", np.stack((0 * U + a, V, -U), -1))): uv[side] = face(w, h, P, L)
        cubes.append({"origin": [-a, y0, -a], "size": [w, h, w], "uv": uv, "w": w})
    by = sorted(cubes, key=lambda c: c["origin"][1])
    for i, c in enumerate(by):          # top and bottom only where something of it is seen
        w = c["w"]; a = w / 2
        for side, other, yy in (("up", by[i + 1]["w"] if i + 1 < len(by) else 0, c["origin"][1] + c["size"][1]), ("down", by[i - 1]["w"] if i else 0, c["origin"][1])):
            if other < w and (side == "up" or i): U, V = np.meshgrid(np.arange(w) + .5 - a, np.arange(w) + .5 - a); r = face(w, w, np.stack((U, 0 * U + yy, V), -1), 0 * U + (yy / 19 + (.12 if side == "up" else -.2))); c["uv"][side] = r if side == "up" else {"uv": [r["uv"][0], r["uv"][1] + w], "uv_size": [w, -w]}
    for c in by: c.pop("w")
    return by, tex
if __name__ == "__main__":
    by, tex = build(); N = "phoenix_egg"
    wj(f"{RP}/models/entity/{N}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.qol_{N}", "texture_width": 128, "texture_height": 64, "visible_bounds_width": 2, "visible_bounds_height": 2.5, "visible_bounds_offset": [0, 1, 0]}, "bones": [{"name": "egg", "pivot": [0, 0, 0], "cubes": by}]}]})
    os.makedirs(f"{RP}/textures/entity/phoenix_egg", exist_ok=True); [Image.fromarray(t).save(f"{RP}/textures/entity/phoenix_egg/{N}_{i}.png") for i, t in enumerate(tex)]
    wj(f"{RP}/animations/{N}.animation.json", {"format_version": "1.8.0", "animations": {f"animation.qol_{N}.rock": {"loop": True, "animation_length": .8, "bones": {"egg": {"rotation": {"0.0": [0, 0, 0], "0.1": [3, 0, 7], "0.25": [-2, 0, -8], "0.4": [1, 0, 6], "0.55": [0, 0, -4], "0.7": [0, 0, 2], "0.8": [0, 0, 0]}}}}}})
    wj(f"{RP}/render_controllers/{N}.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {f"controller.render.qol_{N}": {"arrays": {"textures": {"Array.shell": [f"Texture.s{i}" for i in range(4)]}}, "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.shell[query.property('qol:cracks')]"]}}})
    wj(f"{RP}/entity/{N}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": f"qol:{N}_laid", "materials": {"default": "entity_alphatest"}, "textures": {f"s{i}": f"textures/entity/phoenix_egg/{N}_{i}" for i in range(4)}, "geometry": {"default": f"geometry.qol_{N}"}, "animations": {"rock": f"animation.qol_{N}.rock"}, "scripts": {"animate": [{"rock": "query.property('qol:rocks')"}]}, "render_controllers": [f"controller.render.qol_{N}"]}}})
    flag = {"type": "bool", "default": False, "client_sync": True}
    wj(f"{H}/entities/{N}.json", {"format_version": "1.26.0", "minecraft:entity": {"description": {"identifier": f"qol:{N}_laid", "is_spawnable": False, "is_summonable": True, "properties": {"qol:nest": flag, "qol:rocks": flag, "qol:cracks": {"type": "int", "range": [0, 3], "default": 0, "client_sync": True}}}, "components": {"minecraft:type_family": {"family": ["inanimate", "qol_phoenix_egg"]}, "minecraft:collision_box": {"width": .9, "height": 1.2}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:physics": {}, "minecraft:persistent": {}, "minecraft:fire_immune": {}, "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": True}, "minecraft:movement": {"value": 0.0}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True}, "minecraft:nameable": {"allow_name_tag_renaming": False}, "minecraft:loot": {"table": "loot_tables/entities/empty.json"}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}}}})
    wj(f"{H}/items/{N}.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": f"qol:{N}", "menu_category": {"category": "items"}}, "components": {"minecraft:icon": {"textures": {"default": f"qol_{N}"}}, "minecraft:max_stack_size": 1, "minecraft:hand_equipped": False}}})
    # the icon: the same shell, seen from in front, second state
    I = np.zeros((16, 16, 4), np.uint8); Y, X = np.mgrid[0:16, 0:16]; h = 15.2 - Y; r = np.interp(h, [0, 1, 3, 6, 9, 12, 14.4, 15.2], [2.5, 4.2, 5.6, 6.1, 5.5, 4.0, 1.9, 0]); d = np.abs(X + .5 - 8); on = d < r; z = np.sqrt(np.maximum(0, r ** 2 - d ** 2)); P = np.stack((X + .5 - 8., h * 1.2, -z), -1) * 1.1; c = shell(P, np.clip(.25 + .9 * (h / 16) - .35 * (X - 7) / 8, 0, 1.2), 2); I[..., :3] = c; I[..., 3] = on * 255; edge = on & ~(np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1)); I[edge, :3] = (I[edge, :3] * .55).astype(np.uint8); Image.fromarray(I).save(f"{RP}/textures/items/qol_{N}.png")
    p = f"{RP}/textures/item_texture.json"; t = json.load(open(p)); t["texture_data"][f"qol_{N}"] = {"textures": f"textures/items/qol_{N}"}; json.dump(t, open(p, "w"), indent=2)
    p = f"{RP}/texts/en_US.lang"; L = [l for l in open(p, encoding="utf-8").read().split("\n") if l.strip() and not l.startswith((f"item.qol:{N}=", f"entity.qol:{N}_laid.name="))]; open(p, "w", encoding="utf-8").write("\n".join([*L, f"item.qol:{N}=Phoenix Egg", f"entity.qol:{N}_laid.name=Phoenix Egg", ""]))
    print(len(by), "pieces")
