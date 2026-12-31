"""A folder for tools/ik/live.py: the beginning with its post (21 blocks) and somebody underneath, out of the files of the game. While he jumps the post and the man come towards him: in the game it is he who moves.   python3 opening_page.py OUT"""
import json, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import gibbet as GB
SRC, out, BL = HERE / "models/game", Path(sys.argv[1]), 16 / 1.55; shutil.rmtree(out, ignore_errors=True)
for n, act, name in (("phase0", "wake", "wakes"), ("phase1", "break_free", "jumps")):
    d = out / n; d.mkdir(parents=True); g = json.loads(next((SRC / n).glob("*.geo.json")).read_text()); G = g["minecraft:geometry"][0]; im = Image.open(next((SRC / n).glob("*_a.png"))).convert("RGBA"); W, H = im.size; D = G["description"]; ku, kv = D["texture_width"] / W, D["texture_height"] / H; D["texture_height"] = (H + 16) * kv; new = Image.new("RGBA", (W, H + 16)); new.paste(im)
    for i in range(8): new.paste(Image.fromarray(np.clip(np.transpose(GB.bark(i * 3 + 1), (1, 0, 2))[::-1], 0, 255).astype("uint8")), (i * 16, H))
    new.paste(Image.fromarray(np.clip(GB.rings(5), 0, 255).astype("uint8")), (128, H)); [new.paste(Image.new("RGBA", (8, 8), c), (160 + i * 8, H)) for i, c in enumerate(((196, 142, 108, 255), (32, 120, 118, 255), (58, 58, 122, 255)))]
    f = lambda i: {k: {"uv": [(i * 16) * ku, H * kv], "uv_size": [16 * ku, 16 * kv]} for k in ("north", "south", "east", "west")}; top = {k: {"uv": [128 * ku, H * kv], "uv_size": [16 * ku, 16 * kv]} for k in ("up", "down")}; col = lambda i: {k: {"uv": [(160 + i * 8) * ku, H * kv], "uv_size": [8 * ku, 8 * kv]} for k in ("north", "south", "east", "west", "up", "down")}; s = .9375 / 1.55; z0 = -78
    G["bones"] += [{"name": "zz_post", "pivot": [0, 0, 0], "cubes": [{"origin": [-BL / 2, k * BL, GB.AXIS - BL / 2], "size": [BL, BL, BL], "uv": {**f(k * 5 % 8), **top}} for k in range(21)]}, {"name": "zz_man", "pivot": [0, 0, z0], "cubes": [{"origin": [a * s, b * s, z0 + c * s], "size": [w * s, h * s, e * s], "uv": col(i)} for a, b, c, w, h, e, i in ((-4, 24, -4, 8, 8, 8, 0), (-4, 12, -2, 8, 12, 4, 1), (-8, 12, -2, 4, 12, 4, 0), (4, 12, -2, 4, 12, 4, 0), (-4, 0, -2, 8, 12, 4, 2))]}]
    an = json.loads(next((SRC / n).glob("*.animation.json")).read_text())["animations"]; mv = json.loads(next((SRC / n).glob("*.moves.json")).read_text())[act]; a = next(v for k, v in an.items() if k.endswith("." + act)); road = mv.get("road")
    if road: z = {f"{i / 20:.2f}": [0, 0, round(-v * 16 / 1.55, 2)] for i, v in enumerate(road)}; a["bones"]["zz_post"] = {"position": z}; a["bones"]["zz_man"] = {"position": z}
    (d / f"humbaba_{n}.geo.json").write_text(json.dumps(g)); (d / f"humbaba_{n}.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.x.{name}": {**a, "loop": True}}})); new.save(d / f"qol_humbaba_{n}_a.png")
