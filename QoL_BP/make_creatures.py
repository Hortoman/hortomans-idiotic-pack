#!/usr/bin/env python3
"""2.5.0 generator for the pieces that are not Mob Forge models: the three LASER projectiles (qol:laser_red / _green / _blue) and the IDIOT sprite mob (qol:idiot).
Run from QoL_BP:  python3 make_creatures.py   (the aliens and the tree lurker come from make_mobs.py + mob_import.py)
Laser = a custom arrow made of a bare shaft (no quills, no head), one solid colour, no gravity, very fast. Bedrock has no coloured light, so the colour
comes from the texture and a particle trail, and the light itself is a script-placed light block that follows the laser (scripts/lasers.js).
Idiot = the pack logo as a flat sprite (no volume): two crossed double-sided planes so it reads from every side."""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(HERE, "..", "QoL_RP")
def wj(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: json.dump(data, f, indent=2)

COLOURS = {"red": (255, 24, 24), "green": (24, 255, 48), "blue": (40, 90, 255)}

# ---------------------------------------------------------------- lasers
def laser(color, rgb):
    ident = f"qol:laser_{color}"
    bp = {"format_version": "1.21.0", "minecraft:entity": {
        "description": {"identifier": ident, "is_spawnable": False, "is_summonable": True, "is_experimental": False},
        "component_groups": {"qol:despawn": {"minecraft:instant_despawn": {}}},
        "components": {
            "minecraft:type_family": {"family": ["qol_laser"]},
            "minecraft:collision_box": {"width": 0.15, "height": 0.15},
            "minecraft:projectile": {"on_hit": {"impact_damage": {"damage": 3, "knockback": True, "semi_random_diff_damage": False, "destroy_on_hit": True},
                                                "remove_on_hit": {}, "particle_on_hit": {"particle_type": "critical", "num_particles": 6, "on_other_hit": True, "on_entity_hit": True, "on_ground_hit": True}},
                                     "hit_sound": "random.fizz", "power": 5.0, "gravity": 0.0, "uncertainty_base": 0.0, "uncertainty_multiplier": 0.0,
                                     "anchor": 1, "offset": [0, -0.1, 0], "should_bounce": False, "semi_random_diff_damage": False},
            "minecraft:physics": {},
            "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": True},
            "minecraft:conditional_bandwidth_optimization": {"default_values": {"max_optimized_distance": 80.0, "max_dropped_ticks": 7, "use_motion_prediction_hints": True}},
            "minecraft:timer": {"looping": False, "time": 3.0, "time_down_event": {"event": "qol:despawn"}},   # a laser that hits nothing disappears after 3 s (about 60 blocks)
        },
        "events": {"qol:despawn": {"add": {"component_groups": ["qol:despawn"]}}}}}
    wj(os.path.join(HERE, "entities", f"laser_{color}.json"), bp)
    geo = {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.qol_laser", "texture_width": 16, "texture_height": 16,
            "visible_bounds_width": 2, "visible_bounds_height": 2, "visible_bounds_offset": [0, 0, 0]},
            "bones": [{"name": "body", "pivot": [0, 0, 0], "cubes": [{"origin": [-0.5, -0.5, -8], "size": [1, 1, 16], "uv": [0, 0]}]}]}]}
    wj(os.path.join(RP, "models", "entity", "qol_laser.geo.json"), geo)
    ce = {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": ident, "materials": {"default": "entity_alphatest"},
          "textures": {"default": f"textures/entity/qol_laser_{color}"}, "geometry": {"default": "geometry.qol_laser"},
          "animations": {"move": "animation.qol_laser.move"},
          "scripts": {"pre_animation": ["variable.shake = query.shake_time - query.frame_alpha;", "variable.shake_power = variable.shake > 0.0 ? -Math.sin(variable.shake * 200.0) * variable.shake : 0.0;"],
                      "animate": ["move"]},
          "render_controllers": ["controller.render.qol_laser"]}}}
    wj(os.path.join(RP, "entity", f"laser_{color}.entity.json"), ce)
    im = Image.new("RGBA", (16, 16), rgb + (255,)); os.makedirs(os.path.join(RP, "textures", "entity"), exist_ok=True); im.save(os.path.join(RP, "textures", "entity", f"qol_laser_{color}.png"))
    # trail particle: a small bright glow square in the colour of the laser
    pim = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    for y in range(8):
        for x in range(8):
            d = ((x - 3.5) ** 2 + (y - 3.5) ** 2) ** 0.5
            if d < 4: pim.putpixel((x, y), rgb + (int(255 * max(0.0, 1 - d / 4)),))
    os.makedirs(os.path.join(RP, "textures", "particle"), exist_ok=True); pim.save(os.path.join(RP, "textures", "particle", f"qol_laser_{color}.png"))
    part = {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": f"qol:laser_trail_{color}", "basic_render_parameters": {"material": "particles_blend", "texture": f"textures/particle/qol_laser_{color}"}},
            "components": {"minecraft:emitter_rate_instant": {"num_particles": 1}, "minecraft:emitter_lifetime_once": {"active_time": 1}, "minecraft:emitter_shape_point": {},
                           "minecraft:particle_lifetime_expression": {"max_lifetime": 0.25}, "minecraft:particle_initial_speed": 0,
                           "minecraft:particle_appearance_billboard": {"size": [0.12, 0.12], "facing_camera_mode": "lookat_xyz", "uv": {"texture_width": 8, "texture_height": 8, "uv": [0, 0], "uv_size": [8, 8]}},
                           "minecraft:particle_appearance_tinting": {"color": [1, 1, 1, 1]}}}}
    wj(os.path.join(RP, "particles", f"qol_laser_trail_{color}.json"), part)
for c, rgb in COLOURS.items(): laser(c, rgb)
wj(os.path.join(RP, "animations", "qol_laser.animation.json"), {"format_version": "1.8.0", "animations": {"animation.qol_laser.move": {"loop": True,
   "bones": {"body": {"rotation": ["variable.shake_power - query.target_x_rotation", "-query.head_y_rotation(0) - query.body_y_rotation", 0.0]}}}}})
wj(os.path.join(RP, "render_controllers", "qol_laser.json"), {"format_version": "1.8.0", "render_controllers": {"controller.render.qol_laser": {
   "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}}})

# ---------------------------------------------------------------- the idiot (the pack logo as a flat sprite)
logo = Image.open(os.path.join(HERE, "pack_icon.png")).convert("RGBA").resize((64, 64), Image.LANCZOS)
logo.save(os.path.join(RP, "textures", "entity", "qol_idiot.png"))
fa = {"uv": [0, 0], "uv_size": [64, 64]}; fb = {"uv": [64, 0], "uv_size": [-64, 64]}   # the back face is mirrored so the logo reads the right way round from behind
geo = {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_idiot", "texture_width": 64, "texture_height": 64,
       "visible_bounds_width": 2, "visible_bounds_height": 2, "visible_bounds_offset": [0, 0.5, 0]},
       "bones": [{"name": "body", "pivot": [0, 0, 0], "cubes": [
           {"origin": [-8, 0, -0.02], "size": [16, 16, 0.04], "uv": {"north": fa, "south": fb}},
           {"origin": [-0.02, 0, -8], "size": [0.04, 16, 16], "uv": {"east": fa, "west": fb}}]}]}]}
wj(os.path.join(RP, "models", "entity", "qol_idiot.geo.json"), geo)
wj(os.path.join(RP, "entity", "idiot.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:idiot", "materials": {"default": "entity_alphatest"},
   "textures": {"default": "textures/entity/qol_idiot"}, "geometry": {"default": "geometry.qol_idiot"}, "scripts": {"scale": "0.55"}, "render_controllers": ["controller.render.default"]}}})
bp = {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": "qol:idiot", "is_spawnable": True, "is_summonable": True, "is_experimental": False},
      "component_groups": {"qol:gang": {"minecraft:movement": {"value": 0.5},
            "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": False, "within_radius": 40, "reselect_targets": True,
                "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 40}]},
            "minecraft:behavior.melee_attack": {"priority": 3, "speed_multiplier": 1.2, "track_target": True}}},
      "components": {"minecraft:type_family": {"family": ["qol_idiot"]}, "minecraft:health": {"value": 4, "max": 4}, "minecraft:collision_box": {"width": 0.4, "height": 0.5},
          "minecraft:movement": {"value": 0.4}, "minecraft:attack": {"damage": 1}, "minecraft:nameable": {}, "minecraft:physics": {},
          "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True}, "minecraft:jump.static": {}, "minecraft:movement.basic": {},
          "minecraft:navigation.walk": {"can_path_over_water": False, "avoid_damage_blocks": True}, "minecraft:conditional_bandwidth_optimization": {},
          "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.random_stroll": {"priority": 6, "speed_multiplier": 0.8},
          "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_air": True, "breathes_water": False},
          "minecraft:loot": {"table": "loot_tables/entities/empty.json"}},
      "events": {"qol:gang_up": {"add": {"component_groups": ["qol:gang"]}}, "qol:calm": {"remove": {"component_groups": ["qol:gang"]}}}}}
wj(os.path.join(HERE, "entities", "idiot.json"), bp)
print("lasers + idiot written")
