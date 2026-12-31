"""What is left of it: a puddle of red goop, bile and pus that spreads, rises in lumps, blisters, and dries away. An entity of its own (qol:hydra_goop), one clip of 17 seconds. Written into the pack by install.py."""
import math
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
T = 17.; N = 256
def noise(n, k, seed): r = np.random.default_rng(seed); a = r.random((k + 1, k + 1)); a[-1] = a[0]; a[:, -1] = a[:, 0]; return zoom(a, n / (k + 1), order=3)[:n, :n]
def paint():
    im = np.zeros((N, N, 4), np.uint8); n = 176; y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2; d = np.hypot(x, y) / (n / 2); a = np.arctan2(y, x); f = lambda k, s: noise(n, k, s)
    wob = .80 + .09 * np.sin(3 * a + 1) + .06 * np.sin(5 * a + 2.2) + .05 * np.sin(9 * a) + .10 * (f(9, 1) - .5); g = .5 * f(5, 2) + .3 * f(13, 3) + .2 * f(40, 4); c = np.array((74, 8, 12)) * (1 - g[..., None]) + np.array((142, 24, 24)) * g[..., None]
    pus = f(7, 5) * .6 + f(22, 6) * .4; m = np.clip((pus - .61) * 9, 0, 1)[..., None]; c = c * (1 - m) + (np.array((168, 140, 78)) * (.75 + .4 * f(30, 7)[..., None])) * m; bile = np.clip((f(6, 8) - .66) * 9, 0, .8)[..., None]; c = c * (1 - bile) + np.array((122, 120, 30)) * bile
    h = gaussian_filter(g + .6 * pus, 1.2); gy, gx = np.gradient(h); sh = np.clip(1 + (gx * -9 + gy * -9), .55, 1.6); c = c * sh[..., None]; wet = (sh > 1.32)[..., None]; c = np.where(wet, c * .62 + np.array((232, 190, 172)) * .38, c); rim = (d > wob - .06); c[rim] = c[rim] * .55 + np.array((40, 4, 8)) * .45
    drop = np.zeros((n, n), bool); r = np.random.default_rng(9); [drop.__ior__(np.hypot(x - math.cos(q) * w, y - math.sin(q) * w) < s) for q, w, s in zip(r.uniform(0, 6.28, 26), r.uniform(74, 86, 26), r.uniform(1.2, 4, 26))]; al = (d < wob) | drop; im[:n, :n, :3] = np.clip(c, 0, 255); im[:n, :n, 3] = al * 255
    k = 80; g = .6 * noise(k, 6, 11) + .4 * noise(k, 20, 12); c = np.array((96, 12, 16)) * (1 - g[..., None]) + np.array((158, 34, 30)) * g[..., None]; m = np.clip((noise(k, 8, 13) - .62) * 8, 0, 1)[..., None]; c = c * (1 - m) + np.array((178, 150, 84)) * m; gy, gx = np.gradient(gaussian_filter(g, 1)); c = c * np.clip(1 - 7 * (gx + gy), .6, 1.7)[..., None]; im[:k, n:n + k, :3] = np.clip(c, 0, 255); im[:k, n:n + k, 3] = 255
    c = np.array((180, 152, 86)) * (.8 + .4 * noise(k, 9, 14)[..., None]); im[k:2 * k, n:n + k, :3] = np.clip(c, 0, 255); im[k:2 * k, n:n + k, 3] = 255; return Image.fromarray(im)          # below it: blisters of pus
def rn(v): return [round(float(x), 3) for x in v]
def build():
    bones = [{"name": "root", "pivot": [0, 0, 0]}]; an = {}; r = np.random.default_rng(4); up = lambda s: s * s * (3 - 2 * s); st = lambda t, a, b: up(min(1, max(0, (t - a) / (b - a))))
    for i, (w, y, a, b, yaw) in enumerate(((410, .5, .2, 6.5, 0), (300, 1.5, 1.2, 7.5, 130), (150, 2.6, 2.2, 8.5, 250))):          # three skins of it, the upper ones later and smaller
        bones.append({"name": f"pool{i}", "parent": "root", "pivot": [0, 0, 0], "rotation": [0, yaw, 0], "cubes": [{"origin": [-w / 2, y, -w / 2], "size": [w, 0, w], "uv": {"up": {"uv": [0, 0], "uv_size": [176, 176]}}}]})
        an[f"pool{i}"] = {"scale": {f"{t:.2f}": rn((max(.001, .04 + .96 * st(t, a, b)) * (1 - st(t, 13.8, 16.8) * .999),) * 3) for t in np.arange(0, T + .01, .5)}}
    def lump(name, x, z, w, h, pus):
        u0 = 176; v0 = 80 if pus else 0; C = []
        for k, (f, a, b) in enumerate(((1., 0, .38), (.80, .30, .72), (.50, .66, 1.))):
            s = w * f; H = h * (b - a); uv = {q: {"uv": [u0 + int(r.integers(0, 20)), v0 + int(r.integers(0, 20))], "uv_size": [min(56, max(2, round(s))), min(56, max(1, round(H if q not in ("up", "down") else s)))]} for q in ("north", "south", "east", "west", "up")}; C.append({"origin": rn((x - s / 2, h * a, z - s / 2)), "size": rn((s, H, s)), "uv": uv})
        bones.append({"name": name, "parent": "root", "pivot": rn((x, 0, z)), "rotation": [0, float(r.integers(0, 90)), 0], "cubes": C})
    for i in range(9):          # what the flesh becomes first: mounds that slump
        a = i * 2.4; d = 22 + 8.5 * i; w = 46 - 2.6 * i + r.uniform(-4, 6); lump(f"heap{i}", math.cos(a) * d, math.sin(a) * d * .9, w, 17 - .8 * i, i % 4 == 3); b = 2.6 + .22 * i; an[f"heap{i}"] = {"scale": {f"{t:.2f}": rn((max(.001, st(t, b, b + 2.6) * (1 + .5 * st(t, 7, 12)) * (1 - st(t, 12.5, 15))), max(.001, st(t, b, b + 2.2) * (1 - .93 * st(t, 6.4 + .2 * i, 11.5)) * (1 + .10 * math.sin(t * 5 + i)) * (1 - st(t, 12.5, 15))), max(.001, st(t, b, b + 2.6) * (1 + .5 * st(t, 7, 12)) * (1 - st(t, 12.5, 15))))) for t in np.arange(0, T + .01, .25)}}
    for i in range(16):          # blisters: swell, stand, burst
        a, d = r.uniform(0, 6.28), 118 * math.sqrt(r.random()); w = r.uniform(7, 17); lump(f"blister{i}", math.cos(a) * d, math.sin(a) * d, w, w * .8, i % 3 != 0); k = {"0.00": [.001] * 3}; t = 3.2 + d / 40 + r.uniform(0, 1.6)
        while t < 13: q = r.uniform(.7, 1.2); s = r.uniform(.6, 1.15); k[f"{t:.2f}"] = [.001] * 3; k[f"{t + q * .8:.2f}"] = rn((s, s, s)); k[f"{t + q:.2f}"] = rn((s * 1.08, s * 1.18, s * 1.08)); k[f"{t + q + .07:.2f}"] = rn((s * 1.5, .08, s * 1.5)); k[f"{t + q + .3:.2f}"] = [.001] * 3; t += q + r.uniform(.5, 1.8)
        an[f"blister{i}"] = {"scale": k}
    geo = {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_hydra_goop", "texture_width": N, "texture_height": N, "visible_bounds_width": 26, "visible_bounds_height": 4, "visible_bounds_offset": [0, 1, 0]}, "bones": bones}]}
    return geo, {"format_version": "1.8.0", "animations": {"animation.qol_hydra.goop": {"loop": "hold_on_last_frame", "animation_length": T, "bones": an}}}, paint()
def write(BP, RP, OUT, save):
    geo, an, im = build(); save(RP / "models/entity/hydra_goop.geo.json", geo); save(RP / "animations/hydra_goop.animation.json", an); im.save(RP / "textures/entity/hydra/goop.png", optimize=True); save(OUT / "goop.geo.json", geo); save(OUT / "goop.animation.json", an); im.save(OUT / "goop.png", optimize=True)
    save(RP / "entity/hydra_goop.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:hydra_goop", "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/entity/hydra/goop"}, "geometry": {"default": "geometry.qol_hydra_goop"}, "animations": {"run": "animation.qol_hydra.goop"}, "scripts": {"scale": "query.property('qol:small') ? 0.17 : 1.0", "animate": ["run"], "should_update_bones_and_effects_offscreen": "1.0"}, "render_controllers": ["controller.render.default"]}}})
    save(BP / "entities/hydra_goop.json", {"format_version": "1.26.0", "minecraft:entity": {"description": {"identifier": "qol:hydra_goop", "is_spawnable": False, "is_summonable": True, "properties": {"qol:small": {"type": "bool", "default": False, "client_sync": True}}}, "components": {"minecraft:type_family": {"family": ["qol_hydra", "inanimate"]}, "minecraft:collision_box": {"width": .1, "height": .1}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:fire_immune": {}, "minecraft:health": {"value": 20, "max": 20}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:conditional_bandwidth_optimization": {}}}})
    return "entity.qol:hydra_goop.name=What is left"
if __name__ == "__main__": paint().save("/tmp/goop.png")
