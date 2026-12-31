"""A folder for tools/ik/live.py in which the caught player is part of the model: his clip (victims.json) hangs on the path of the hand (held), as in the game: standing at that spot, face to him, 0.9375 of his size.
python3 kills_page.py OUT phase4[:model folder] ...   -> OUT/<phase> for each"""
import json, shutil, sys
from pathlib import Path
SRC = Path(__file__).resolve().parent / "models/game"; S = 1.55; V = json.loads((SRC / "victims.json").read_text()); out = Path(sys.argv[1]); shutil.rmtree(out, ignore_errors=True)
SKIN = {"head": (0, 0), "body": (16, 16), "rightArm": (40, 16), "leftArm": (32, 48), "rightLeg": (0, 16), "leftLeg": (16, 48)}
BONES = {"root": (None, (0, 0, 0), None), "body": ("root", (0, 24, 0), ((-4, 12, -2), (8, 12, 4))), "head": ("root", (0, 24, 0), ((-4, 24, -4), (8, 8, 8))), "rightArm": ("body", (-5, 22, 0), ((-8, 12, -2), (4, 12, 4))), "leftArm": ("body", (5, 22, 0), ((4, 12, -2), (4, 12, 4))), "rightLeg": ("root", (-1.9, 12, 0), ((-3.9, 0, -2), (4, 12, 4))), "leftLeg": ("root", (1.9, 12, 0), ((-.1, 0, -2), (4, 12, 4)))}
def main():
    from PIL import Image
    for a in sys.argv[2:]:
        n, _, look = a.partition(":"); look = look or n; d = out / n; d.mkdir(parents=True); g = json.loads(next((SRC / look).glob("*.geo.json")).read_text()); G = g["minecraft:geometry"][0]; im = Image.open(next((SRC / look).glob("*_a.png"))).convert("RGBA"); W, H = im.size
        col = {"head": (196, 142, 108), "body": (32, 120, 118), "rightArm": (196, 142, 108), "leftArm": (196, 142, 108), "rightLeg": (58, 58, 122), "leftLeg": (58, 58, 122)}; new = Image.new("RGBA", (W, H + 16)); new.paste(im); tw, th = G["description"]["texture_width"], G["description"]["texture_height"]; ku, kv = tw / W, th / H; names = list(col)
        for i, b in enumerate(names): [new.putpixel((i * 8 + x, H + y), (*[max(0, c - (18 if (x * 3 + y * 5) % 4 == 0 else 0)) for c in col[b]], 255)) for x in range(8) for y in range(8)]
        G["description"]["texture_height"] = (H + 16) * kv; low = {b["name"].lower() for b in G["bones"]}; assert "pl_root" not in low
        G["bones"].append({"name": "pl_at", "pivot": [0, 0, 0]})
        for b, (p, piv, box) in BONES.items():
            q = {"name": f"pl_{b}", "parent": f"pl_{p}" if p else "pl_at", "pivot": list(piv)}
            if box: i = names.index(b); f = {"uv": [(i * 8) * ku, H * kv], "uv_size": [8 * ku, 8 * kv]}; q["cubes"] = [{"origin": list(box[0]), "size": list(box[1]), "uv": {k: f for k in ("north", "south", "east", "west", "up", "down")}}]
            G["bones"].append(q)
        an = json.loads(next((SRC / n).glob("*.animation.json")).read_text()); mv = json.loads(next((SRC / n).glob("*.moves.json")).read_text()); key = n.replace("phase", ""); A = {}; lead = {"seize": "seize", "snap": "snap", "chain": "chain", "grab": "grab"}
        for k, v in V.items():
            p, _, m = k.partition("_")
            if p != key or m not in mv: continue
            same = mv[m].get("same", m); src = json.loads(json.dumps(next(x for z, x in an["animations"].items() if z.rsplit(".", 1)[1] == same))); held = mv[m]["held"]; s = .9375 / S
            src["bones"]["pl_at"] = {"position": {f"{i / 20:.2f}": [round(-h[0] * 16 / S, 2), round(h[1] * 16 / S, 2), round(h[2] * 16 / S, 2)] for i, h in enumerate(held)}, "rotation": [0, 180, 0], "scale": [s, s, s]}
            for b, ch in v["bones"].items(): src["bones"][f"pl_{next((q for q in BONES if q.lower() == b.lower()), b)}"] = ch
            A[f"animation.x.{m}"] = src
        idle = next(x for z, x in an["animations"].items() if z.endswith(".idle")); idle["bones"]["pl_at"] = {"scale": [0, 0, 0]}; A = {"animation.x.idle": idle, **A}
        (d / f"humbaba_{n}.geo.json").write_text(json.dumps(g)); (d / f"humbaba_{n}.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": A})); new.save(d / f"qol_humbaba_{n}_a.png"); print(n, [k.split(".")[-1] for k in A])
main()
