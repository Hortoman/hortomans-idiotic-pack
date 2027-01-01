#!/usr/bin/env python3
"""2.23.0 natural spawning by biome (owner: "add all our mobs to sensical biomes"). The kangaroo's rule is written by make_kangaroo.py.
No rule, on purpose: aliens (they live on Mars, placed by scripts), ants (My ANTagonist event), Idiots (the idiot meter). Run from QoL_BP."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
tag = lambda v, op="==": {"test": "has_biome_tag", "operator": op, "value": v}
COAST = ["minecraft:sand", "minecraft:gravel", "minecraft:stone", "minecraft:grass_block", "minecraft:dirt", "minecraft:mud", "minecraft:snow"]
def rule(name, pop, blocks, biomes, weight, herd, light=(7, 15), extra=None):
    cond = {"minecraft:spawns_on_surface": {}, "minecraft:spawns_on_block_filter": blocks,
            "minecraft:brightness_filter": {"min": light[0], "max": light[1], "adjust_for_weather": pop == "monster"},
            "minecraft:weight": {"default": weight}, "minecraft:herd": {"min_size": herd[0], "max_size": herd[1]}, "minecraft:biome_filter": {"any_of": biomes}}
    if pop == "monster": cond.update({"minecraft:difficulty_filter": {"min": "easy", "max": "hard"}, "minecraft:density_limit": {"surface": 1}})
    if extra: cond.update(extra)
    d = {"format_version": "1.8.0", "minecraft:spawn_rules": {"description": {"identifier": f"qol:{name}", "population_control": pop}, "conditions": [cond]}}
    json.dump(d, open(os.path.join(H, "spawn_rules", f"{name}.json"), "w"), indent=2)
MEGA_BLOCKS = ["minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt", "minecraft:podzol", "minecraft:sand", "minecraft:red_sand", "minecraft:mud", "minecraft:moss_block"]
def megafauna_and_beetles():
    rows = [
        ("look_diprotodon_adult",   ["plains", "savanna", "meadow", "river"],                         14, (1, 3), 3),
        ("look_megatherium_adult",  ["forest", "flower_forest", "birch", "roofed", "taiga"],          12, (1, 2), 2),
        ("look_thylacoleo_adult",   ["forest", "savanna", "jungle", "taiga", "birch"],                10, (1, 1), 2),
        ("look_whollydooleya_adult",["extreme_hills", "mountain", "savanna", "taiga"],                12, (1, 2), 2),
        ("look_palorchestes_adult", ["forest", "plains", "extreme_hills", "swamp", "meadow", "birch"], 12, (1, 2), 2),
        ("look_pangolin_adult",     ["savanna", "forest", "jungle", "plains", "birch"],               12, (1, 2), 2),
        ("look_echidna_adult",      ["forest", "taiga", "savanna", "mesa", "birch"],                  14, (1, 2), 2),
        ("look_beetle_adult",       ["savanna", "plains", "desert", "mesa"],                          12, (1, 2), 3),
        ("look_rhino_male",         ["forest", "jungle", "birch", "roofed"],                          10, (1, 1), 2),
        ("look_rhino_female",       ["forest", "jungle", "birch", "roofed"],                          10, (1, 1), 2),
    ]
    for name, biomes, weight, herd, surface in rows:
        rule(name, "animal", MEGA_BLOCKS, [tag(b) for b in biomes], weight, herd, (7, 15),
             {"minecraft:density_limit": {"surface": surface}})
def kings_latest():
    for legacy in ("therizinosaurus.json", "baryonyx.json"):
        p = os.path.join(H, "spawn_rules", legacy)
        if os.path.exists(p): os.remove(p)
    rule("look_therizinosaurus_canon", "animal", MEGA_BLOCKS, [tag(b) for b in ["forest", "taiga", "birch", "roofed"]], 2, (1, 1), (7, 15), {"minecraft:density_limit": {"surface": 1}})
    rule("look_baryonyx_concept", "animal", MEGA_BLOCKS, [tag(b) for b in ["river", "swamp", "mangrove_swamp", "jungle"]], 6, (1, 1), (7, 15), {"minecraft:density_limit": {"surface": 1}})
    rule("look_baryonyx_fossil_mix", "animal", MEGA_BLOCKS, [tag(b) for b in ["river", "swamp", "mangrove_swamp"]], 4, (1, 1), (7, 15), {"minecraft:density_limit": {"surface": 1}})
DUNES = ["minecraft:sand", "minecraft:red_sand", "minecraft:sandstone"]
def narrow(name, weight, caves, land=None, herd=(1, 1), most=1, more=()):
    """The big arachnids (owner, 2026-12-31): their own biome, caves, dungeons (scripts/guards.js) and events, never the open land of everywhere.
    A rule with both `spawns_on_surface` and `spawns_underground` would mean anywhere, so each place is a condition of its own."""
    def cond(where, biomes, light, extra):
        return {where: {}, **extra, "minecraft:brightness_filter": {"min": light[0], "max": light[1], "adjust_for_weather": True}, "minecraft:weight": {"default": weight},
                "minecraft:herd": {"min_size": herd[0], "max_size": herd[1]}, "minecraft:biome_filter": {"any_of": [tag(b) for b in biomes]}, "minecraft:difficulty_filter": {"min": "easy", "max": "hard"}}
    out = [cond("minecraft:spawns_underground", caves, (0, 7), {"minecraft:density_limit": {"underground": most}})]
    if land: out.insert(0, cond("minecraft:spawns_on_surface", land[1], land[2], {"minecraft:spawns_on_block_filter": land[0], "minecraft:density_limit": {"surface": most}}))
    out += list(more)
    d = {"format_version": "1.8.0", "minecraft:spawn_rules": {"description": {"identifier": f"qol:{name}", "population_control": "monster"}, "conditions": out}}
    json.dump(d, open(os.path.join(H, "spawn_rules", f"{name}.json"), "w"), indent=2)
def main():
    rule("pelican", "animal", COAST, [tag("beach"), tag("river"), tag("swamp")], 8, (1, 3), extra={"minecraft:density_limit": {"surface": 3}})
    rule("frigatebird", "animal", COAST, [tag("mangrove_swamp"), tag("mushroom_island"), {"all_of": [tag("beach"), tag("cold", "!=")]}], 4, (1, 2), extra={"minecraft:density_limit": {"surface": 2}})
    rule("seagull", "animal", COAST, [tag("beach"), tag("stone")], 10, (2, 4), extra={"minecraft:density_limit": {"surface": 3}})
    megafauna_and_beetles()
    kings_latest()
    night = (0, 7)
    rule("tree_lurker", "monster", ["minecraft:grass_block", "minecraft:dirt", "minecraft:podzol"], [tag("forest"), tag("taiga"), tag("jungle")], 4, (1, 1), night)
    rule("rock_troll", "monster", ["minecraft:stone", "minecraft:grass_block", "minecraft:gravel", "minecraft:snow"], [tag("extreme_hills"), tag("mountain")], 6, (1, 1), night)
    rule("devils_horse", "monster", ["minecraft:grass_block", "minecraft:dirt", "minecraft:mud", "minecraft:sand"], [tag("swamp"), tag("mangrove_swamp"), tag("river")], 4, (1, 1), night)
    prey = ["minecraft:grass_block", "minecraft:dirt", "minecraft:sand", "minecraft:red_sand", "minecraft:coarse_dirt", "minecraft:podzol", "minecraft:mud", "minecraft:moss_block"]
    rule("komodo", "monster", prey, [tag("savanna"), tag("jungle")], 8, (1, 1), (0, 15))          # aggressive, day and night
    rule("spitter", "monster", prey, [tag("jungle"), tag("swamp"), tag("mangrove_swamp"), tag("mesa")], 8, (1, 2), (0, 15))
    narrow("solifuge", 3, land=(DUNES, ["desert"], (0, 15)), caves=["desert", "mesa", "savanna"])
    narrow("scorpion", 3, land=(DUNES, ["desert"], (0, 7)), caves=["desert", "mesa"])
    narrow("amblypygid", 3, caves=["jungle", "lush_caves", "dripstone_caves", "swamp"])
    narrow("uropygid", 3, caves=["mesa", "swamp", "savanna", "dripstone_caves"])
    narrow("evil_skeleton", 8, land=(DUNES + ["minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt", "minecraft:hardened_clay", "minecraft:stained_hardened_clay"], ["desert", "mesa", "savanna"], (0, 7)), caves=["monster"], herd=(2, 4), most=4)          # in small gangs: they stand about together (skeleton_gang.js); dry land in the dark, and any cave (tag `monster`, as the skeletons of the game); the Tower of Babel: scripts/babel_floors.js
    # Marrow: the Nether, and caves below zero; there scripts/marrow_homes.js lets only those stay that have lava near them
    hell = {"minecraft:spawns_on_surface": {}, "minecraft:spawns_underground": {}, "minecraft:weight": {"default": 12}, "minecraft:herd": {"min_size": 1, "max_size": 3}, "minecraft:density_limit": {"surface": 3, "underground": 3}, "minecraft:biome_filter": {"any_of": [tag("nether")]}, "minecraft:difficulty_filter": {"min": "easy", "max": "hard"}}
    narrow("marrow_skeleton", 8, caves=["monster"], herd=(1, 3), most=3, more=[hell])
    p = os.path.join(H, "spawn_rules", "marrow_skeleton.json"); d = json.load(open(p)); d["minecraft:spawn_rules"]["conditions"][0]["minecraft:height_filter"] = {"min": -64, "max": 0}; json.dump(d, open(p, "w"), indent=2)
    print("spawn rules made")
if __name__ == "__main__": main()
