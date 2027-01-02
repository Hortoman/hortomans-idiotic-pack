#!/usr/bin/env python3
"""A trail of Mars from the blocks the game lays.   python3 tools/trail_look.py out.png mx mz [back 46] [up 12] [which 0]   Stands on the trail nearest to that place and looks along it."""
import json, sys, numpy as np
from mars_deep_view import ask, world, shot, free, RGB
RGB.update({"packed_mud": (142, 107, 80), "gravel": (131, 127, 126), "iron_bars": (140, 142, 138), "snow": (245, 248, 250), "red_sandstone_wall": (186, 99, 29), "packed_ice": (150, 190, 240)})
x, z = int(sys.argv[2]), int(sys.argv[3]); n = int(sys.argv[4]) if len(sys.argv) > 4 else 46; up = int(sys.argv[5]) if len(sys.argv) > 5 else 12
line = json.loads(ask(f'''const R = await import("./scripts/mars_trails.js"); let b = [1e9]; for (const t of R.trails) t.p.forEach((p, i) => {{ const d = Math.hypot(p[0] - {x}, p[1] - {z}); if (d < b[0]) b = [d, t, i]; }}); console.log(JSON.stringify([b[2], b[1].w, b[1].p]));''', {}).strip().splitlines()[-1]); i, w, p = line
g, ids, (ax, az) = world(x - 112, z - 112, 224, 224, 220); k = min(6, max(1, n // 8)); a = p[max(0, i - k)]; b = p[min(len(p) - 1, i + 3)]; print("width", w, a, b); shot(g, ids, free(g, a[0] - ax, a[2] + up, a[1] - az), (b[0] - ax, b[2] + 1, b[1] - az), sys.argv[1], False)
