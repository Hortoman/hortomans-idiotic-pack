"""Picture of the turds from the models the game gets. python3 tools/poop_view.py OUT.png"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path[:0] = [H, R + "/QoL_BP/design"]
import guns_view as G, mob_raster as M
cells = []
for size, name in (("small", "Small Poop"), ("medium", "Medium Turd"), ("giant", "Giant Shit")):
    geo = json.load(open(f"{R}/QoL_RP/models/blocks/qol_poop_{size}.geo.json"))["minecraft:geometry"][0]
    for i in range(3):
        M.GEO.clear(); M.GEO["h"] = {**geo, "bones": [b for b in geo["bones"] if b["name"] in ("root", f"look{i}")]}; M.client = lambda m: {"geometry": {"default": "h"}, "textures": {"default": "textures/blocks/qol_poop_block"}}
        cells.append((name if not i else "", G.view(M.faces("h", 0, {}), (.6, .55, 1), 400, 300, 1.15, (134, 160, 104))))
G.page(cells, 3, sys.argv[1])
