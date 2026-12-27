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
    d = {"format_version": "1.8.0", "minecraft:spawn_rules": {"description": {"identifier": f"qol:{name}", "population_control": pop}, "conditions": [cond]}}
    json.dump(d, open(os.path.join(H, "spawn_rules", f"{name}.json"), "w"), indent=2)
def main():
    rule("pelican", "animal", COAST, [tag("beach"), tag("river"), tag("swamp")], 8, (1, 3))
    rule("frigatebird", "animal", COAST, [tag("mangrove_swamp"), tag("mushroom_island"), {"all_of": [tag("beach"), tag("cold", "!=")]}], 4, (1, 2))
    rule("seagull", "animal", COAST, [tag("beach"), tag("stone")], 10, (2, 4))
    night = (0, 7)
    rule("tree_lurker", "monster", ["minecraft:grass_block", "minecraft:dirt", "minecraft:podzol"], [tag("forest"), tag("taiga"), tag("jungle")], 4, (1, 1), night)
    rule("rock_troll", "monster", ["minecraft:stone", "minecraft:grass_block", "minecraft:gravel", "minecraft:snow"], [tag("extreme_hills"), tag("mountain")], 6, (1, 1), night)
    rule("devils_horse", "monster", ["minecraft:grass_block", "minecraft:dirt", "minecraft:mud", "minecraft:sand"], [tag("swamp"), tag("mangrove_swamp"), tag("river")], 4, (1, 1), night)
    prey = ["minecraft:grass_block", "minecraft:dirt", "minecraft:sand", "minecraft:red_sand", "minecraft:coarse_dirt", "minecraft:podzol", "minecraft:mud", "minecraft:moss_block"]
    rule("komodo", "monster", prey, [tag("savanna"), tag("jungle")], 8, (1, 1), (0, 15))          # aggressive, day and night
    rule("spitter", "monster", prey, [tag("jungle"), tag("swamp"), tag("mangrove_swamp"), tag("mesa")], 8, (1, 2), (0, 15))
    rule("solifuge", "monster", ["minecraft:sand", "minecraft:red_sand", "minecraft:grass_block", "minecraft:coarse_dirt", "minecraft:hardened_clay"], [tag("desert"), tag("mesa"), tag("savanna")], 6, (1, 1), (0, 15))
    rule("scorpion", "monster", ["minecraft:sand", "minecraft:red_sand", "minecraft:grass_block", "minecraft:coarse_dirt", "minecraft:hardened_clay"], [tag("desert"), tag("mesa")], 5, (1, 1), (0, 7))
    rule("amblypygid", "monster", ["minecraft:stone", "minecraft:deepslate", "minecraft:grass_block", "minecraft:dirt", "minecraft:moss_block", "minecraft:mud", "minecraft:dripstone_block"],
         [tag("jungle"), tag("lush_caves"), tag("dripstone_caves")], 6, (1, 1), (0, 7))
    rule("uropygid", "monster", ["minecraft:sand", "minecraft:red_sand", "minecraft:grass_block", "minecraft:coarse_dirt", "minecraft:hardened_clay", "minecraft:mud", "minecraft:podzol"],
         [tag("mesa"), tag("swamp"), tag("savanna")], 4, (1, 1), (0, 7))
    print("spawn rules made")
if __name__ == "__main__": main()
