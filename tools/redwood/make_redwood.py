#!/usr/bin/env python3
"""Redwood valley, first version: a biome of its own, giant trees as structures, and a scanner to look at the result. A separate pack for a NEW world.
python3 make_redwood.py [--gen <folder with babel_gen.py>]   writes RWP_BP and RWP_RP from nothing (needs only Python)
Nothing here is edited by hand: change this file and run it again."""
import json, math, os, random, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = sys.argv[sys.argv.index("--gen") + 1] if "--gen" in sys.argv else next(p for p in (HERE + "/../scratch/pack/QoL_BP", HERE + "/../../QoL_BP") if os.path.exists(p + "/babel_gen.py"))
sys.path.insert(0, GEN); from babel_gen import Piece, block, nbt_file
BP, RP = HERE + "/RWP_BP", HERE + "/RWP_RP"; VERSION = [0, 1, 0]; ENGINE = [1, 26, 0]
# --- numbers to play with ---------------------------------------------------
SHARE = [(["mega_taiga", "redwood_taiga_mutated"], .8, 1), (["taiga"], .35, 1)]   # which land it takes, how much of it, patch size (lower = bigger patches; 6 left scraps of two trees)
ROOT = 5                         # blocks of trunk below the ground, for slopes
CHANCE = dict(giant=45, tall=60, snag=8, fallen=9, edge=12)   # % of chunks, one try each ("tall": three tries)
# --- blocks: only vanilla ones ----------------------------------------------
BARK = block("minecraft:mangrove_wood", pillar_axis="y"); LOGX = block("minecraft:mangrove_log", pillar_axis="x"); CHAR = block("minecraft:dark_oak_wood", pillar_axis="y"); COAL = block("minecraft:black_concrete_powder"); AIR = block("minecraft:air")
LEAF = block("minecraft:spruce_leaves", persistent_bit=True, update_bit=False); MOSS = block("minecraft:moss_block"); CARPET = block("minecraft:moss_carpet"); BARKX = block("minecraft:mangrove_wood", pillar_axis="x"); PODZOL = block("minecraft:podzol")

def disc(r): return [(x, z) for x in range(-8, 9) for z in range(-8, 9) if x * x + z * z <= r * r + .1]
def put(p, x, y, z, b, keep=False):
    if 0 <= x < p.size[0] and 0 <= y < p.size[1] and 0 <= z < p.size[2] and not (keep and (x, y, z) in p.cells): p.set(x, y, z, b)
def tree(seed, height, r, crown_from, crown, hollow=False, stubs=(), dead=False, two=False):
    """r: trunk radius (2.3 = five wide with the corners cut, 1.5 = three). The crown is a tall narrow cone of separate layers"""
    g = random.Random(seed); W = 15; c = W // 2; top = ROOT + height; p = Piece(W, top + 3, W)
    for y in range(top):
        h = y - ROOT; k = r if h < height * .55 else max(1, r - .9) if h < height * .82 else .5
        if dead and h > height - 5 and g.random() < .3 * (h - height + 5) / 2: continue
        for x, z in disc(k + (.9 if h < 2 else .4 if h < 4 and r > 2 else 0)):
            if h >= 0 and h < 2 and x * x + z * z > k * k + .1 and g.random() < .35: continue      # buttress roots, broken up
            put(p, c + x, y, c + z, BARK)
    if hollow:                                # burnt heart: a room 3 x 3, four high, with a door to the south
        for y in range(ROOT, ROOT + 5):
            for x, z in disc(1.5 if y < ROOT + 4 else .5):
                put(p, c + x, y, c + z, AIR)
        for y in range(ROOT, ROOT + 6):
            for x, z in disc(2.3 if y < ROOT + 5 else 1.5):
                if p.cells.get((c + x, y, c + z), {}).get("name") == BARK["name"]: put(p, c + x, y, c + z, CHAR)
        for y in range(ROOT, ROOT + 4):
            for z in range(2, 5):
                for k in (1, -1) if two else (1,): put(p, c, y, c + k * z, AIR)
        for x in (-1, 1): put(p, c + x, ROOT, c + 2, CHAR); put(p, c + x, ROOT + 3, c + 2, CHAR)
        for x, z in disc(1.5): put(p, c + x, ROOT - 1, c + z, COAL if (x + z) % 2 else PODZOL)
    for h, d, l in stubs:                     # dead branches low down: the perches, 4 to 8 up
        dx, dz = ((1, 0), (0, 1), (-1, 0), (0, -1))[d]
        for i in range(l): put(p, c + dx * (int(r) + 1 + i), ROOT + h, c + dz * (int(r) + 1 + i), BARKX if dx else block("minecraft:mangrove_wood", pillar_axis="z"))
    if not dead:
        y = crown_from
        while y < height + 2:
            u = (y - crown_from) / (height + 2 - crown_from); R = crown * (1 - u) ** .7 * (.75 + .4 * g.random()) * min(1, .55 + u * 4); a, b = g.uniform(-.7, .7), g.uniform(-.7, .7)
            for x, z in disc(7):
                d = math.hypot(x - a, z - b)
                if d <= R and not (d > R - 1 and g.random() < .35): put(p, c + x, ROOT + y, c + z, LEAF, True)
                if d <= R * .55: put(p, c + x, ROOT + y + 1, c + z, LEAF, True)
            y += 2 if u > .75 else 3
        for y in range(height, height + 3): put(p, c, ROOT + y, c, LEAF, True)
    return p
def fallen(seed, l=15):
    """a trunk lying down, moss on top, a gap under it: a bridge, a wall, a ramp"""
    g = random.Random(seed); p = Piece(l, 5, 5)
    for x in range(l):
        for y, z in disc(1.9):
            if x in (0, l - 1) and g.random() < .4: continue
            put(p, x, y + 2, z + 2, BARKX if y * y + z * z > 2 else LOGX)
        if g.random() < .55: put(p, x, 4, 2, CARPET if g.random() < .6 else MOSS)
    return p
TREES = {"giant_a": tree(1, 46, 2.3, 21, 6.6, hollow=True), "giant_b": tree(2, 52, 2.3, 24, 7, stubs=((6, 0, 2), (8, 2, 2))), "giant_c": tree(3, 41, 2.3, 18, 6.2, hollow=True, two=True, stubs=((7, 3, 3),)),
         "tall_a": tree(4, 30, 1.5, 12, 4.6), "tall_b": tree(5, 35, 1.5, 15, 5, stubs=((5, 1, 2),)), "tall_c": tree(6, 25, 1.5, 9, 4.2), "snag_a": tree(7, 13, 1.5, 0, 0, dead=True, stubs=((4, 0, 3), (7, 2, 3), (8, 1, 2))), "snag_b": tree(8, 18, 2.3, 0, 0, dead=True, hollow=True, two=True, stubs=((6, 3, 2), (8, 0, 3))), "fallen_a": fallen(9), "fallen_b": fallen(10, 12)}

def mound():
    """a termite mound: food for the echidna and the pangolin"""
    p = Piece(3, 6, 3); M = block("minecraft:packed_mud")
    for y in range(6):
        for x, z in disc(1 if y < 4 else 0): put(p, 1 + x, y, 1 + z, M)
    return p
OK = ["minecraft:" + b for b in "air grass_block dirt podzol coarse_dirt mud stone andesite diorite granite gravel tuff deepslate clay moss_block coal_ore iron_ore copper_ore spruce_leaves oak_leaves fern large_fern short_grass tall_grass sweet_berry_bush brown_mushroom red_mushroom deadbush dandelion poppy leaf_litter".split()]     # a tree may only stand in these: never in water, sand, a house or another trunk
PIECES = {**TREES, "mound": mound()}
def j(path, d): os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(d, open(path, "w"), indent=1)
def bio(tag="rwp_redwood"): return [{"test": "has_biome_tag", "operator": "==", "value": tag}]
TOP = "query.heightmap(variable.worldx, variable.worldz)"
def rule(name, feature, chance, y=TOP, iters=1, margin=0): j(f"{BP}/feature_rules/{name}_rule.json", {"format_version": "1.13.0", "minecraft:feature_rules": {"description": {"identifier": f"rwp:{name}_rule", "places_feature": feature}, "conditions": {"placement_pass": "surface_pass", "minecraft:biome_filter": bio()}, "distribution": {"iterations": iters, "scatter_chance": chance, "x": {"distribution": "uniform", "extent": [margin, 15 - margin]}, "z": {"distribution": "uniform", "extent": [margin, 15 - margin]}, "y": y}}})
def main():
    for d in (BP, RP): shutil.rmtree(d, ignore_errors=True)
    for n, p in PIECES.items():
        f = f"{BP}/structures/rwp/{n}.mcstructure"; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "wb").write(p.data() if isinstance(p.data(), bytes) else nbt_file(p.data()))
        j(f"{BP}/features/{n}.json", {"format_version": "1.13.0", "minecraft:structure_template_feature": {"description": {"identifier": f"rwp:{n}"}, "structure_name": f"rwp:{n}", "adjustment_radius": 0, "facing_direction": "random", "constraints": {"block_intersection": {"block_allowlist": OK}} if n in TREES else {}}})
    pick = lambda name, w: j(f"{BP}/features/{name}.json", {"format_version": "1.13.0", "minecraft:weighted_random_feature": {"description": {"identifier": f"rwp:{name}"}, "features": [[f"rwp:{a}", b] for a, b in w]}})
    pick("giant", (("giant_a", 3), ("giant_b", 4), ("giant_c", 2))); pick("tall", (("tall_a", 3), ("tall_b", 3), ("tall_c", 3))); pick("snag", (("snag_a", 3), ("snag_b", 1))); pick("fallen", (("fallen_a", 1), ("fallen_b", 1)))
    deep = f"{TOP} - {ROOT}"
    rule("giant", "rwp:giant", CHANCE["giant"], deep); rule("tall", "rwp:tall", CHANCE["tall"], deep, 3); rule("snag", "rwp:snag", CHANCE["snag"], deep); rule("fallen", "rwp:fallen", CHANCE["fallen"], f"{TOP} - 1"); rule("mound", "rwp:mound", 4, f"{TOP} - 1")
    rule("fern", "minecraft:fern_feature", 100, TOP, 14); rule("big_fern", "minecraft:fern_double_plant_feature", 100, TOP, 5); rule("nest", "minecraft:oak_tree_with_optional_beehive_feature", CHANCE["edge"], TOP)
    j(f"{BP}/biomes/redwood.biome.json", {"format_version": "1.21.110", "minecraft:biome": {"description": {"identifier": "rwp:redwood_valley"}, "components": {
        "minecraft:climate": {"temperature": .5, "downfall": .9, "snow_accumulation": [0, 0]}, "minecraft:humidity": {"is_humid": True}, "minecraft:creature_spawn_probability": {"probability": .1},
        "minecraft:surface_builder": {"builder": {"type": "minecraft:overworld", "sea_floor_depth": 7, "sea_floor_material": "minecraft:gravel", "foundation_material": "minecraft:stone", "mid_material": "minecraft:dirt", "top_material": "minecraft:grass_block", "sea_material": "minecraft:water"}},
        "minecraft:surface_material_adjustments": {"adjustments": [{"materials": {"top_material": "minecraft:podzol"}, "noise_frequency_scale": .06, "noise_range": [.05, 1]}, {"materials": {"top_material": "minecraft:mud", "mid_material": "minecraft:mud"}, "height_range": ["variable.sea_level - 2", "variable.sea_level + 1"], "noise_frequency_scale": .1, "noise_range": [-1, -.1]}]},
        "minecraft:replace_biomes": {"replacements": [{"dimension": "minecraft:overworld", "targets": ["minecraft:" + b for b in t], "amount": a, "noise_frequency_scale": s} for t, a, s in SHARE]}, "minecraft:tags": {"tags": ["overworld", "animal", "monster", "rwp_redwood"]}}}})
    j(f"{RP}/biomes/redwood.client_biome.json", {"format_version": "1.21.130", "minecraft:client_biome": {"description": {"identifier": "rwp:redwood_valley"}, "components": {"minecraft:sky_color": {"sky_color": "#a9c4cf"}, "minecraft:fog_appearance": {"fog_identifier": "rwp:redwood_fog"}, "minecraft:grass_appearance": {"color": "#5f7f3a", "grass_is_shaded": True}, "minecraft:foliage_appearance": {"color": "#46683a"}, "minecraft:water_appearance": {"surface_color": "#3f6f6a", "surface_opacity": .7}}}})
    j(f"{RP}/fogs/redwood_fog.json", {"format_version": "1.16.100", "minecraft:fog_settings": {"description": {"identifier": "rwp:redwood_fog"}, "distance": {"air": {"fog_start": .35, "fog_end": 1.0, "fog_color": "#b4c6c4", "render_distance_type": "render"}, "weather": {"fog_start": .1, "fog_end": .7, "fog_color": "#8fa09e", "render_distance_type": "render"}}}})
    u = "3f0d5a1%d-6a0e-4c39-9f0b-5d2b7c1e8a0%d"; head = lambda n, d, i: {"name": n, "description": d, "uuid": u % (i, i), "version": VERSION, "min_engine_version": ENGINE}
    j(f"{BP}/manifest.json", {"format_version": 2, "header": head("Redwood valley probe", "Giant redwoods as a biome. New world only.", 1), "modules": [{"type": "data", "uuid": u % (2, 2), "version": VERSION}, {"type": "script", "language": "javascript", "uuid": u % (3, 3), "version": VERSION, "entry": "scripts/main.js"}], "dependencies": [{"module_name": "@minecraft/server", "version": "2.5.0"}, {"uuid": u % (4, 4), "version": VERSION}]})
    j(f"{RP}/manifest.json", {"format_version": 2, "header": head("Redwood valley probe, colours", "Fog and leaves.", 4), "modules": [{"type": "resources", "uuid": u % (5, 5), "version": VERSION}]})
    os.makedirs(f"{BP}/scripts", exist_ok=True); shutil.copy(HERE + "/scanner.js", f"{BP}/scripts/main.js")
    if "--plain" in sys.argv: [shutil.rmtree(f"{BP}/{d}") for d in ("biomes", "features", "feature_rules")]     # the same world as the game makes it, to compare
    for n, p in PIECES.items(): print(n, "x".join(map(str, p.size)), len(p.cells), "blocks")
if __name__ == "__main__": main()
