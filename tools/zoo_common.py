"""Shared by the pictures of the zoo: every island's fill list as the scripts make it, and a colour for every block."""
import json, os, subprocess
BP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "QoL_BP")

def lands(R, step):
    """What the script itself makes of the lands round the island, every `step` blocks up to R: Mars (height, top block), the Nether's cut and scree."""
    probe = os.path.join(BP, "tests", "zz_zoo_lands.mjs")
    open(probe, "w").write('const G = await import("./scripts/marsgeo.js"), T = await import("./scripts/zoo_terrain.js"), I = await import("./scripts/zoo_island.js"); const R = %d, S = %d, mars = [], nether = [];'
      'for (let z = -R; z < 0; z += S) for (let x = 0; x < R; x += S) { const h = I.marsAt(x, z), s = Math.max(Math.abs(I.marsAt(x + 1, z) - h), Math.abs(I.marsAt(x, z + 1) - h)), mx = (((I.MARS_AT.x + x) %% G.W) + G.W) %% G.W + 0.5, g = G.ground(mx, I.MARS_AT.z + z + 0.5, s); mars.push([h, g.surf || G.strata(g.rock, mx, h - I.MARS_DY, I.MARS_AT.z + z + 0.5)]); }'
      'for (let z = 0; z < R; z += S) for (let x = -R; x < 0; x += S) { const a = T.apron(x, z); nether.push([Math.max(T.netherTop(x, z), a ? a.h : -99), a && a.h >= T.netherTop(x, z) ? (a.way ? 2 : 1) : 0]); } console.log("@@" + JSON.stringify({ mars, nether }));\n' % (R, step))
    try: out = subprocess.run(["sh", "tests/run_tests.sh", "zz_zoo_lands.mjs"], cwd=BP, capture_output=True, text=True, check=True).stdout
    finally: os.remove(probe)
    return json.loads(next(l for l in out.splitlines() if l.startswith("@@"))[2:])

def dump(zoo=True, isles=None):
    """zoo: with Nature's own blocks (the slow part); isles: only these, by key"""
    probe = os.path.join(BP, "tests", f"zz_zoo_dump{os.getpid()}.mjs")
    open(probe, "w").write('const Z = await import("./scripts/zoo.js"), L = await import("./scripts/zoo_land.js"), I = await import("./scripts/zoo_island.js"), D = await import("./scripts/zoo_data.js"), N = await import("./scripts/zoo_isles.js"), T = await import("./scripts/pantheon.js"), A = await import("./scripts/zoo_lamps.js"); const p = Z.plan(); console.log("@@" + JSON.stringify({ p, lamps: N.ISLES.flatMap((i) => A.lampsOf(i.key)), mobs: [...D.ZOO.mobs, ...D.ZOO.figures], ops: %s ? Z.design(p) : [], land: L.land(p), plots: I.PLOTS, gates: I.GATES, isles: N.ISLES.filter((i) => i.ops && (!%s || %s.includes(i.key))).map((i) => ({ key: i.key, title: i.title, land: i.land(), ops: i.ops(), arrive: i.arrive, look: i.look, places: i.places(), rooms: i.plan?.().rooms })), pantheon: T.pantheon() }));\n' % (json.dumps(zoo), json.dumps(isles), json.dumps(isles)))
    try: out = subprocess.run(["sh", "tests/run_tests.sh", os.path.basename(probe)], cwd=BP, capture_output=True, text=True, check=True).stdout
    finally: os.remove(probe)
    return json.loads(next(l for l in out.splitlines() if l.startswith("@@"))[2:])

COLORS = {"grass_block": (96, 152, 62), "moss_block": (78, 122, 48), "podzol": (110, 80, 45), "dirt_with_roots": (135, 100, 72), "coarse_dirt": (132, 98, 66), "mud": (64, 58, 62),
  "sand": (219, 205, 150), "red_sand": (188, 102, 40), "gravel": (135, 132, 130), "stone": (128, 128, 128), "tuff": (105, 108, 100), "red_sandstone": (176, 90, 36),
  "water": (56, 110, 210), "glass": (190, 232, 245), "quartz_block": (236, 232, 224), "smooth_quartz": (240, 236, 228), "smooth_stone": (165, 165, 165), "sea_lantern": (200, 235, 225),
  "grass_path": (170, 140, 80), "brown_terracotta": (120, 80, 55), "black_concrete": (20, 20, 20), "white_concrete": (235, 235, 235), "hay_block": (210, 175, 40),
  "oak_planks": (170, 135, 80), "dark_oak_planks": (75, 50, 28), "red_terracotta": (150, 60, 45), "red_concrete": (142, 32, 32), "light_gray_concrete": (125, 125, 115), "orange_terracotta": (175, 90, 40), "blue_terracotta": (72, 82, 140),
  "smooth_sandstone": (215, 200, 150), "cobblestone": (112, 112, 112), "stone_bricks": (122, 122, 122), "prismarine": (90, 160, 145), "cactus": (45, 120, 40),
  "spruce_planks": (105, 78, 46), "mossy_stone_bricks": (105, 120, 90), "packed_mud": (140, 108, 78), "sandstone": (205, 190, 135), "mud_bricks": (125, 100, 78),
  "deepslate_bricks": (68, 68, 74), "smooth_red_sandstone": (170, 86, 34), "stripped_oak_log": (180, 145, 90), "light_blue_concrete": (80, 165, 215), "lime_concrete": (105, 170, 45),
  "yellow_concrete": (232, 180, 40), "orange_concrete": (220, 105, 20), "green_concrete": (75, 92, 38), "blue_concrete": (48, 52, 140), "gray_concrete": (60, 63, 68),
  "brown_concrete": (96, 60, 34), "hardened_clay": (152, 94, 68), "shroomlight": (245, 170, 80), "deadbush": (150, 118, 70), "stripped_birch_log": (205, 190, 140),
  "acacia_leaves": (96, 128, 52), "dark_oak_fence": (75, 50, 28), "fence_gate": (160, 125, 75), "stripped_acacia_log": (170, 90, 55), "hay": (210, 175, 40)}
def color(t):
    t = t.split(" ")[0]
    if t in COLORS: return COLORS[t]
    for key, c in (("leaves", (50, 105, 35)), ("log", (100, 76, 45)), ("_post", (200, 40, 40)), ("sign", (120, 90, 50)), ("button", (90, 90, 90)), ("chest", (160, 110, 40)), ("table", (150, 105, 60))):
        if key in t: return c
    return (150, 140, 130)

COLORS.update({"mossy_stone_bricks": (110, 122, 92), "cracked_stone_bricks": (112, 110, 110), "chiseled_stone_bricks": (132, 131, 132), "polished_deepslate": (76, 76, 80), "deepslate": (74, 74, 80), "deepslate_brick_stairs": (68, 68, 74), "deepslate_brick_slab": (68, 68, 74), "stone_brick_stairs": (122, 122, 122), "stone_brick_slab": (122, 122, 122), "stone_brick_wall": (122, 122, 122), "mossy_stone_brick_stairs": (110, 122, 92), "waxed_oxidized_cut_copper": (82, 162, 134), "waxed_weathered_copper": (108, 153, 110), "waxed_oxidized_copper_grate": (82, 162, 134), "lightning_rod": (196, 112, 88), "moss_carpet": (89, 109, 45), "hanging_roots": (150, 110, 84), "barrel": (134, 100, 58), "web": (220, 224, 228), "granite": (149, 103, 86), "diorite": (188, 188, 189), "bedrock": (60, 60, 60), "polished_andesite": (142, 144, 142), "cobblestone_slab": (112, 112, 112), "spruce_slab": (105, 78, 46)})
COLORS.update({"andesite": (136, 136, 137), "calcite": (223, 224, 220), "packed_ice": (141, 180, 250), "blue_ice": (116, 168, 253), "snow": (244, 248, 250), "clay": (160, 166, 179), "crimson_nylium": (138, 30, 30), "blackstone": (46, 40, 46), "soul_soil": (76, 58, 46), "end_stone": (220, 222, 158), "obsidian": (24, 16, 36), "purpur_block": (170, 126, 170), "purpur_pillar": (174, 130, 174), "end_bricks": (218, 224, 162), "cherry_leaves": (232, 170, 200), "cherry_log": (56, 34, 44), "birch_leaves": (110, 146, 72), "spruce_leaves": (52, 86, 56), "oak_leaves": (66, 116, 40), "birch_log": (214, 210, 200), "nether_wart_block": (116, 8, 10), "warped_wart_block": (24, 122, 124), "crimson_stem": (100, 30, 60), "warped_stem": (50, 100, 100), "mossy_cobblestone": (100, 116, 84), "polished_blackstone_bricks": (50, 44, 52), "chiseled_red_sandstone": (180, 96, 34),
  "short_grass": (110, 160, 70), "fern": (92, 142, 62), "poppy": (200, 40, 30), "dandelion": (240, 210, 40), "azure_bluet": (220, 226, 216), "cornflower": (70, 100, 200), "oxeye_daisy": (230, 230, 220), "waterlily": (50, 120, 40), "spruce_fence": (105, 78, 46), "end_rod": (240, 230, 220), "crimson_roots": (150, 20, 40), "crimson_fungus": (190, 40, 30), "cobblestone_wall": (112, 112, 112), "spruce_log": (62, 42, 24)})
COLORS.update({"deepslate_tiles": (54, 54, 60), "deepslate_tile_stairs": (54, 54, 60), "deepslate_tile_slab": (54, 54, 60), "deepslate_tile_wall": (62, 62, 68), "smooth_sandstone": (218, 204, 160), "smooth_sandstone_stairs": (218, 204, 160),
  "tuff_bricks": (100, 102, 94), "polished_andesite": (142, 144, 142), "dark_oak_planks": (72, 48, 28), "dark_oak_stairs": (72, 48, 28), "iron_bars": (60, 62, 66), "iron_chain": (50, 54, 66), "lantern": (255, 200, 90), "bone_block": (232, 226, 200),
  "yellow_stained_glass": (235, 205, 50), "orange_stained_glass": (225, 130, 35), "blue_stained_glass": (55, 75, 180), "light_blue_stained_glass": (90, 165, 220), "wall_sign": (130, 98, 58), "stone_button": (100, 100, 100),
  "ladder": (150, 115, 60), "red_nether_brick": (90, 20, 20), "netherrack": (110, 50, 50), "dripstone_block": (135, 108, 92), "cobbled_deepslate": (80, 80, 84), "brain_coral_block": (210, 100, 160), "brown_mushroom_block": (150, 112, 84),
  "dirt": (134, 96, 67), "furnace": (100, 100, 100), "blast_furnace": (90, 90, 95), "smoker": (100, 85, 65), "anvil": (60, 60, 60), "grindstone": (130, 130, 130), "brewing_stand": (170, 150, 80), "loom": (160, 130, 90), "ender_chest": (30, 60, 60), "quartz_pillar": (232, 228, 218), "azalea_leaves_flowered": (90, 130, 70), "mangrove_log": (100, 55, 40)})

COLORS.update({"red_wool": (161, 39, 35), "white_wool": (233, 236, 236), "yellow_wool": (248, 198, 40), "lime_wool": (112, 185, 26), "blue_wool": (53, 57, 157), "red_carpet": (161, 39, 35)})
COLORS.update({"stripped_spruce_log": (116, 90, 52), "spruce_slab": (105, 78, 46), "spruce_stairs": (105, 78, 46), "dark_oak_slab": (72, 48, 28), "dark_oak_log": (60, 46, 26), "honeycomb_block": (229, 148, 30), "ochre_froglight": (250, 240, 190), "azalea_leaves": (92, 116, 46)})
COLORS.update({"lime_terracotta": (103, 118, 53), "green_terracotta": (76, 83, 42), "cyan_terracotta": (87, 91, 91), "gray_terracotta": (58, 42, 36), "light_gray_terracotta": (135, 107, 98), "white_terracotta": (210, 178, 161), "light_blue_terracotta": (113, 109, 138), "pink_terracotta": (162, 78, 79), "magenta_terracotta": (150, 88, 109), "yellow_terracotta": (186, 133, 35), "oak_wood": (109, 85, 51), "melon_block": (111, 145, 31), "polished_diorite": (193, 193, 195), "brown_mushroom": (154, 117, 92), "red_mushroom": (200, 50, 45), "soul_lantern": (120, 200, 210), "azalea": (100, 125, 48), "flowering_azalea": (120, 120, 70), "oak_fence": (162, 131, 79)})
COLORS.update({"gilded_blackstone": (76, 58, 38), "crying_obsidian": (70, 24, 140), "lapis_block": (38, 72, 156), "magma": (150, 70, 30), "polished_blackstone_brick_stairs": (50, 44, 52), "polished_blackstone_brick_slab": (62, 56, 66), "basalt": (74, 74, 80), "polished_basalt": (92, 92, 98), "gold_block": (246, 208, 62), "sandstone_stairs": (216, 203, 156)})
