"""The scenes of gang.py for the live page: six of them welded into one model, out of the files of the GAME, with one clip a scene that puts everybody in his place and hides who has the evening off. Only to look at; the pack never gets this.
    python3 theatre.py FOLDER          after install.py"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[2]; RP = R / "QoL_RP"; OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
CAST = [("J", "evil", "jawbone", 0), ("T", "evil", "thighbone", 1), ("M", "marrow", "jawbone", 0), ("A", "evil", "spare_arm", 2), ("L", "evil", "legless", 3), ("H", "evil", "legs", 4)]          # Marrow has the last word everywhere
WHO = dict(circle="MJ", xylo="ATMJ", nose="JT", shake="JM", stool="LJ", lift="TH", scare="JA", dice="JTAM", scratch="MT", smoke="JM", whisper="JT", spin="J", harp="A", greet="AM", football="JTH", swap="JM", conga="JTM", tug="JL"); K = 16 / .54
G = json.loads((R / "tools/jawbone/out/gang/data.json").read_text())["scenes"]; clips = {}; bones = []; sheets, top = [], 0
for who, mob, kind, _ in CAST:
    g = json.loads((RP / f"models/entity/{mob}_skeleton_{kind}.geo.json").read_text())["minecraft:geometry"][0]; im = Image.open(RP / f"textures/entity/qol_{mob}_skeleton_{kind}.png").convert("RGBA"); bones.append({"name": who, "pivot": [0, 0, 0]}); d = g["description"]; fx, fy = im.width / d["texture_width"], im.height / d["texture_height"]
    for b in g["bones"]:
        b = {**b, "name": f"{who}_{b['name']}", "parent": f"{who}_{b['parent']}" if "parent" in b else who}
        for c in b.get("cubes", ()):
            for f in c["uv"].values(): f["uv"] = [f["uv"][0] * fx, f["uv"][1] * fy + top]; f["uv_size"] = [f["uv_size"][0] * fx, f["uv_size"][1] * fy]
        bones.append(b)
    a = np.array(im); a[..., 3][a[..., 3] > 0] = 255; sheets.append(Image.fromarray(a)); top += im.height
W = max(i.width for i in sheets); S = Image.new("RGBA", (W, top)); y = 0
for i in sheets: S.paste(i, (0, y)); y += i.height
S.save(OUT / "theatre.png", optimize=True); (OUT / "theatre.geo.json").write_text(json.dumps({"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.theatre", "texture_width": W, "texture_height": top, "visible_bounds_width": 20, "visible_bounds_height": 8, "visible_bounds_offset": [0, 3, 0]}, "bones": bones}]}, separators=(",", ":")))
AN = json.loads((RP / "animations/evil_skeleton.animation.json").read_text())["animations"]; GONE = {"scale": [0, 0, 0]}; letter = "wwalh"; kindof = {w: k for w, _, _, k in CAST}
for s in G:
    B = {w: dict(GONE) for w, *_ in CAST}; who = WHO[s["id"]]; mid = [(max(r[a] for r in s["roles"][:len(who)]) + min(r[a] for r in s["roles"][:len(who)])) / 2 for a in "xz"]
    for w, r in zip(who, s["roles"]):
        assert letter[kindof[w]] in r["who"], (s["id"], w, r["name"]); B[w] = {"position": [-(r["x"] - mid[0]) * K, 0, (r["z"] - mid[1]) * K], "rotation": [0, -r["yaw"], 0]}
        for b, c in AN[f"animation.qol_evil_skeleton.gang_{letter[kindof[w]]}_{r['name']}"]["bones"].items(): B[f"{w}_{b}"] = dict(c)
        mallets = r["name"] == "xylo_play"; rib = mallets or r["name"] == "smoke_low"; hide = ([] if rib else ["dagR"]) + ([] if mallets else ["dagL"]) + (["eyeR", "eyeL"] if w == "H" else [])
        for b in hide: B.setdefault(f"{w}_{b}", {})["scale"] = [0, 0, 0]
    clips[f"animation.theatre.{s['id']}"] = {"loop": True, "animation_length": s["n"] / 20, "bones": B}
(OUT / "theatre.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": clips}, separators=(",", ":"))); print(len(bones), "bones", S.size, len(clips), "scenes")
