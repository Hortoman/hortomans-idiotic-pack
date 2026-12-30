#!/usr/bin/env python3
"""The four kinds of alien town on Mars, from the blocks the game lays.   python3 tools/mars_town_view.py OUTDIR"""
import json, sys
import numpy as np
from mars_deep_view import ask, world, shot, free, RGB
import mars_forms_view
from check_blocks import text
RGB.update({"farmland": (90, 58, 35), "wheat": (190, 170, 70), "beetroot": (110, 120, 50), "polished_deepslate": (72, 72, 73), "polished_blackstone": (53, 48, 56), "iron_trapdoor": (200, 200, 200), "furnace": (110, 110, 110), "barrel": (130, 95, 55), "crafting_table": (120, 80, 50), "bed": (160, 40, 40), "stone_pressure_plate": (130, 130, 130)})
if __name__ == "__main__":
    P = json.loads(ask('''const G = await import("./scripts/marsgeo.js"), T = await import("./scripts/mars_towns.js"); const o = {}, ids = new Set(); for (const v of T.VARIANTS) { const t = T.nearestTown(v, G.LANDING.x, G.LANDING.z); o[v] = [t.mx, t.mz, t.y]; for (const b of T.build(t).boxes) ids.add(b[6]); } console.log(JSON.stringify({ o, ids: [...ids] }));''', {}).strip().splitlines()[-1])
    print("unknown to the game:", {i: text(i) for i in P["ids"] if text(i)}, P["o"])
    for v, (x, z, y) in P["o"].items(): g, ids, (ax, az) = world(x - 64, z - 64, 144, 144, 320); shot(g, ids, free(g, x - ax + 24, y + 15, z - az + 36), (x - ax, y + 1, z - az), f"{sys.argv[1]}/town_{v}.png", False)
