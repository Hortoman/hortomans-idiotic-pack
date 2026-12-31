#!/usr/bin/env python3
"""The quiet fire on the floor of the woods (scripts/floor_fire.js): the slab of bark that stops it with its recipe, and three particles: smoke, flecks, embers. Run from QoL_BP after make_floor.py, then make_zoo.py.
Nothing here is a block of fire or of light: the embers are particles only, so nothing can stay behind."""
import os, random
from PIL import Image
import make_t34 as posts
from make_recipes import variants
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
BARK = "qol:bark_slab"
SMOKE, FLECK, EMBER = (0, 0), (8, 0), (0, 8)                          # where each lies on the one picture

def paint():
    r = random.Random("bark"); im = Image.new("RGBA", (16, 16), (112, 62, 40, 255))
    for x in range(16):                                               # long furrows, as on a very old trunk
        deep = x in (2, 6, 7, 11, 15)
        for y in range(16):
            base = r.choice([(62, 34, 24), (74, 40, 28)] if deep and r.random() > .15 else [(124, 70, 45), (138, 80, 52), (108, 60, 39)])
            im.putpixel((x, y), (*base, 255))
    for _ in range(7):
        x, y = r.randrange(15), r.randrange(16)
        for d in (0, 1): im.putpixel((x + d, y), (84, 46, 31, 255))
    im.save(f"{RP}/textures/blocks/qol_bark_slab.png")
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for x in range(8):
        for y in range(8):
            d = ((x - 3.5) ** 2 + (y - 3.5) ** 2) ** .5
            if d < 4: im.putpixel((x, y), (255, 255, 255, int(200 * (1 - d / 4) + 20)))
            if d < 3.7: im.putpixel((x, y + 8), (255, 255, 255, 255 if d < 2 else 130))
    for x, y in ((3, 2), (4, 2), (2, 3), (3, 3), (4, 3), (5, 3), (3, 4), (4, 4), (4, 5)): im.putpixel((x + 8, y), (255, 255, 255, 255))
    im.save(f"{RP}/textures/particle/qol_floor_fire.png")

def particle(name, at, parts, lit=True, material="particles_blend", facing="rotate_xyz", size="0.1"):
    c = {**parts, "minecraft:particle_appearance_billboard": {"size": [size, size], "facing_camera_mode": facing, "uv": {"texture_width": 16, "texture_height": 16, "uv": list(at), "uv_size": [8, 8]}}}
    if lit: c["minecraft:particle_appearance_lighting"] = {}
    posts.wj(f"{RP}/particles/qol_floor_{name}.json", {"format_version": "1.10.0", "particle_effect": {
        "description": {"identifier": f"qol:floor_{name}", "basic_render_parameters": {"material": material, "texture": "textures/particle/qol_floor_fire"}}, "components": c}})
def lasting(seconds, rate, most, life):
    return {"minecraft:emitter_rate_steady": {"spawn_rate": rate, "max_particles": most}, "minecraft:emitter_lifetime_once": {"active_time": seconds}, "minecraft:particle_lifetime_expression": {"max_lifetime": life}}
def tint(stops): return {"minecraft:particle_appearance_tinting": {"color": {"interpolant": "v.particle_age / v.particle_lifetime", "gradient": stops}}}

def main():
    paint()
    # the look comes round every five seconds: each cloud lasts as long and the old ones fade meanwhile
    particle("smoke", SMOKE, {**lasting(5, 4, 32, "7+v.particle_random_1"), "minecraft:emitter_shape_point": {"offset": ["0.3*(v.particle_random_2-0.5)", 0.2, "0.3*(v.particle_random_3-0.5)"], "direction": ["0.1*(v.particle_random_4-0.35)", 1, "0.1*(v.particle_random_3-0.5)"]},
        "minecraft:particle_initial_speed": 1.8, "minecraft:particle_motion_dynamic": {"linear_acceleration": [0.03, 0, 0.015]},
        **tint({"0.0": "#00B4B4B0", "0.12": "#70B4B4B0", "0.6": "#48A8A8A6", "1.0": "#00A0A0A0"})}, size="0.22+0.09*v.particle_age")
    particle("flecks", FLECK, {**lasting(5, 5, 32, "5+2*v.particle_random_1"), "minecraft:emitter_shape_box": {"half_dimensions": [11, 4, 11], "offset": [0, 5, 0], "direction": ["v.particle_random_3-0.4", -0.6, "v.particle_random_4-0.5"]},
        "minecraft:particle_initial_speed": 0.35, "minecraft:particle_initial_spin": {"rotation": "360*v.particle_random_2", "rotation_rate": "80*(v.particle_random_3-0.5)"},
        **tint({"0.0": "#00909090", "0.15": "#E0909090", "0.8": "#E0787878", "1.0": "#00787878"})}, size="0.05+0.04*v.particle_random_4")
    # flat on the litter; one in eight rises. No lighting: they glow by themselves
    particle("embers", EMBER, {**lasting(3, 4, 12, "1.6+1.2*v.particle_random_1"), "minecraft:emitter_shape_box": {"half_dimensions": [0.45, 0, 0.45], "offset": [0, 0.08, 0], "direction": [0, 1, 0]},
        "minecraft:particle_initial_speed": "v.particle_random_3 > 0.88 ? 0.6 : 0",
        **tint({"0.0": "#00FFC860", "0.12": "#FFFFB040", "0.5": "#FFFF6A1C", "0.8": "#E0B02810", "1.0": "#00401008"})}, lit=False, facing="emitter_transform_xz", size="0.05+0.07*v.particle_random_2")

    posts.wj(f"{RP}/models/blocks/qol_bark_slab.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_bark_slab", "texture_width": 16, "texture_height": 16},
        "bones": [{"name": "root", "pivot": [0, 0, 0], "cubes": [{"origin": [-8, 0, -8], "size": [16, 3, 16], "uv": {**{f: {"uv": [0, 0], "uv_size": [16, 16]} for f in ("up", "down")}, **{f: {"uv": [0, 5], "uv_size": [16, 3]} for f in ("north", "south", "east", "west")}}}]}]}]})
    flat = {"origin": [-8, 0, -8], "size": [16, 3, 16]}
    posts.wj(f"{H}/blocks/bark_slab.json", {"format_version": "1.21.100", "minecraft:block": {"description": {"identifier": BARK, "menu_category": {"category": "nature"}},
        "components": {"minecraft:geometry": "geometry.qol_bark_slab", "minecraft:material_instances": {"*": {"texture": "qol_bark_slab", "render_method": "opaque"}}, "minecraft:collision_box": flat, "minecraft:selection_box": flat,
                       "minecraft:light_dampening": 0, "minecraft:destructible_by_mining": {"seconds_to_destroy": 0.4}, "minecraft:placement_filter": {"conditions": [{"allowed_faces": ["up"]}]}, "minecraft:map_color": "#704028"}}})
    recipe = {"format_version": "1.21.60", "minecraft:recipe_shapeless": {"description": {"identifier": "qol:qol_bark_slab"}, "tags": ["crafting_table"], "ingredients": [{"item": BARK}, {"item": "minecraft:spruce_log"}],
        "result": {"item": BARK, "count": 4}, "unlock": {"context": "AlwaysUnlocked"}}}
    posts.wj(f"{H}/recipes/qol_bark_slab.json", recipe)
    for s, v in variants(recipe).items(): posts.wj(f"{H}/recipes/qol_bark_slab_{s}.json", v)
    p = f"{RP}/textures/terrain_texture.json"; atlas = posts.load(p); atlas["texture_data"]["qol_bark_slab"] = {"textures": "textures/blocks/qol_bark_slab"}; posts.wj(p, atlas)
    p = f"{RP}/texts/en_US.lang"; key = f"tile.{BARK}.name"; rows = [l for l in open(p, encoding="utf-8").read().split("\n") if l.split("=")[0] != key and l.strip()]
    with open(p, "w", encoding="utf-8") as f: f.write("\n".join(rows + [f"{key}=Bark Slab"]) + "\n")
    print("fire made: a slab of bark, its recipe, three particles")

if __name__ == "__main__": main()
