"""Takes a finished body out of a folder of exports and puts it in place of the one in models/<animal>/adult/, then in the zoo and the wild. Run it again at will.
    python3 tools/megafauna/join.py <exports> echidna pangolin ...                 bodies, coats and forms; the moves stay the ones the animal has
    python3 tools/megafauna/join.py <exports> --clips <clips> echidna ...          the same, with new moves and their controller
    python3 tools/megafauna/join.py --back echidna ...                             the first round again, out of the archive
<exports>/<animal>[_<form>]/: <name>.geo.json, <name>.animation.json (only its clip `calm` is used: the others are test poses) and qol_<name>_<coat>.png
<clips>/<animal>/: <animal>.animation.json with every clip, each with its own `loop` and, where the ground drives it, `anim_time_update`; and look_<animal>_adult.animation_controllers.json
The body that was there goes to models/<animal>/archive/first-round/, once; later runs replace what an earlier run wrote. Needs pillow."""
import json, re, shutil, subprocess, sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE.parent))
from looks_to_zoo import KINGS, load, save
ANIMALS = ("diprotodon", "megatherium", "thylacoleo", "whollydooleya", "palorchestes", "pangolin", "echidna")
FORMS = {"echidna": ("crest", "thorns", "young")}            # those that go into the pack beside the usual one: one geometry each, the same pictures
WOUNDS = {"echidna": r"stub\d+|scar|nape|tuft"}               # pieces of single animals: the usual one does not wear them, and nothing in the pack chooses them yet. The bones stay, empty
def reach(g): return max(max(f["uv"][1], f["uv"][1] + f["uv_size"][1]) for b in g["bones"] for c in b.get("cubes", []) for f in c["uv"].values())
def larger(g, k):
    for b in g["bones"]:
        for o in (b, *b.get("cubes", [])):
            for key in ("pivot", "origin", "size"):
                if key in o: o[key] = [round(v * k, 4) for v in o[key]]
def room(ds):
    """the box the game uses to know if the animal is in sight: the one that holds all of these"""
    lo = min(d["visible_bounds_offset"][1] - d["visible_bounds_height"] / 2 for d in ds); hi = max(d["visible_bounds_offset"][1] + d["visible_bounds_height"] / 2 for d in ds)
    return dict(visible_bounds_width=max(d["visible_bounds_width"] for d in ds), visible_bounds_height=round(hi - lo, 4), visible_bounds_offset=[0, round((hi + lo) / 2, 4), 0])
def clips(a, n, folder):
    """the new moves under the names of the pack, and their controller"""
    an = load(folder / a / f"{a}.animation.json"); ctl = load(folder / a / f"look_{a}_adult.animation_controllers.json"); new = {k.rsplit(".", 1)[1]: v for k, v in an["animations"].items()}; states = next(iter(ctl["animation_controllers"].values()))["states"]; played = lambda s: [next(iter(c)) if isinstance(c, dict) else c for c in s["animations"]]; used = {c for s in states.values() for c in played(s)}          # a clip may come with a weight: {"walk": "variable.step >= 1.9"}
    if used - set(new): sys.exit(f"{a}: the controller asks for clips that are not there: {', '.join(sorted(used - set(new)))}")
    for s in states.values():          # clips that run together are added up: only the last one of a state may write a bone that changes size (lids, pupils)
        *under, top = played(s)
        for c in under: [new[c]["bones"].pop(b, None) for b, t in new[top]["bones"].items() if "scale" in t]
    return {"format_version": an["format_version"], "animations": {f"animation.qol_{n}.{c}": new[c] for c in new if c in used}}, ctl
def join(a, exports, moves):
    n = f"{a}_adult"; home = HERE / "models" / a; dst, old = home / "adult", home / "archive/first-round"; first = old if old.exists() else dst; was = load(first / f"{n}.geo.json")["minecraft:geometry"][0]
    names = {"": a, **{f: f"{a}_{f}" for f in FORMS.get(a, ())}}; geo = {f: load(exports / i / f"{i}.geo.json") for f, i in names.items()}; g = {f: x["minecraft:geometry"][0] for f, x in geo.items()}
    pics = {f: {p.stem[len(f"qol_{i}_"):]: p for p in sorted((exports / i).glob(f"qol_{i}_*.png"))} for f, i in names.items()}; mine = pics[""]
    # nothing is written before everything has been looked at
    for f in names:
        if {c: p.read_bytes() for c, p in pics[f].items()} != {c: p.read_bytes() for c, p in mine.items()}: sys.exit(f"{names[f]}: its pictures are not those of {a}: the forms were not laid out on one sheet, or one of them was exported at another time")
    order = {p.stem[len(f"qol_{n}_"):].replace("_", ""): p.name for p in sorted(first.glob("*.png"))}; coat = {c: c[:2] + c[2:].replace("_", "") for c in mine}
    if [v.replace("_", "") for v in coat.values()] != list(order): sys.exit(f"{a}: coats {list(coat)} and not those of the pack, in its order: {list(order)}")
    an, ctl = clips(a, n, moves) if moves else (load(first / f"{n}.animation.json"), None); at = {b["name"]: b for b in g[""]["bones"]}
    if not moves:
        now = [b["name"] for b in was["bones"] if (at.get(b["name"], {}).get("pivot"), at.get(b["name"], {}).get("rotation"), at.get(b["name"], {}).get("parent")) != (b["pivot"], b.get("rotation"), b.get("parent"))]
        if now: sys.exit(f"{a}: these bones are not where the moves of the pack expect them: {', '.join(now)}. It needs its new clips: --clips")
        an["animations"][f"animation.qol_{n}.calm"] = load(exports / a / f"{a}.animation.json")["animations"][f"animation.qol_{a}.calm"]
    lost = {b for q in an["animations"].values() for b in q["bones"]} - set(at)
    if lost: sys.exit(f"{a}: its clips move bones it does not have: {', '.join(sorted(lost))}")
    sheet = {(x["description"]["texture_width"], x["description"]["texture_height"]) for x in g.values()} | {Image.open(p).size for p in mine.values()}
    if len(sheet) != 1: sys.exit(f"{a}: sheets of several sizes: {sheet}")
    (W, H), = sheet; foot = max(*(Image.open(p).convert("RGBA").getbbox()[3] for p in mine.values()), *(int(-(-reach(x) // 1)) for x in g.values()))
    for f, x in g.items():
        for b in x["bones"]:
            if re.fullmatch(WOUNDS.get(a, "$"), b["name"]): b.pop("cubes", None)
        if f.startswith("young"): larger(x, 1 / KINGS[a]["young"]); x["description"].update(visible_bounds_width=g[""]["description"]["visible_bounds_width"])
        x["description"].update(identifier=f"geometry.qol_{n}" + (f and f"_{f}"), texture_height=foot)
    box = room([was["description"], *(g[f]["description"] for f in names if not f.startswith("young"))]); [x["description"].update(box) for x in g.values()]
    if not old.exists(): shutil.copytree(dst, old)
    scale = (old / f"{n}.entity.json").read_bytes(); shutil.rmtree(dst); dst.mkdir(); (dst / f"{n}.entity.json").write_bytes(scale)
    for f in names: save(dst / f"{n}{f and '.' + f}.geo.json", geo[f])
    save(dst / f"{n}.animation.json", an); ctl and save(dst / f"{n}.controller.json", ctl)
    for c, p in mine.items(): Image.open(p).crop((0, 0, W, foot)).save(dst / f"qol_{n}_{coat[c]}.png", optimize=True)
    print(f"{a}: {len(names)} forms, boxes {', '.join(str(sum(len(b.get('cubes', [])) for b in x['bones'])) for x in g.values())}; sheet {W}x{H} -> {W}x{foot}; {W * foot * 4 * len(mine) / 1024 ** 2:.2f} MB in {len(mine)} coats")
def back(a):
    home = HERE / "models" / a; old = home / "archive/first-round"
    if not old.exists(): sys.exit(f"{a}: nothing in the archive")
    shutil.rmtree(home / "adult"); shutil.copytree(old, home / "adult"); print(f"{a}: the first round again")
if __name__ == "__main__":
    args = sys.argv[1:]; moves = Path(args.pop(args.index("--clips") + 1)) if "--clips" in args else None; args = [x for x in args if x != "--clips"]; again = "--back" in args; args = [x for x in args if x != "--back"]; exports = None if again or not args else Path(args.pop(0)); todo = args
    if not todo or set(todo) - set(ANIMALS): sys.exit(__doc__)
    for a in todo: back(a) if again else join(a, exports, moves)
    subprocess.run([sys.executable, str(ROOT / "tools/looks_to_zoo.py"), *todo], check=True); subprocess.run([sys.executable, str(ROOT / "QoL_BP/make_spawns.py")], check=True)
