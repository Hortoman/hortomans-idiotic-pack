"""Cuts the empty part off the sheets of the animals: many are drawn on 1024x1024 and painted only in the top strip, and the game unpacks all of it in memory.
    python3 tools/trim_sheets.py            cuts what can be cut (run it after any make_*.py that draws animals: they write the big sheet again)
    python3 tools/trim_sheets.py --check    only says what it would cut
No visible pixel changes: the picture and the size written in its geometry shrink together, and only down to where the last face reads.
The width is cut by halves; the height to the last row a face reads, rounded up to ROWS pixels (a sheet need not be a power of two: qol_ufo.png, 256x216, was never one).
Left alone: any sheet used in a way this script does not understand. The looks are cut in the pack, not in their source: tools/looks_to_zoo.py calls this when it ends. Needs pillow."""
import json, math, re, sys
from pathlib import Path
from PIL import Image
ROWS = 16   # whole blocks of 16, so that the smaller copies a game may make of a sheet keep whole rows
ROOT = Path(__file__).resolve().parents[1]; RP = ROOT / "QoL_RP"
def load(p): return json.loads(re.sub(r"^\s*//.*$", "", p.read_text(encoding="utf-8-sig"), flags=re.M))
def reach(g):
    """how far right and down the faces of a geometry read, in its own units"""
    x1 = y1 = 0
    for b in g.get("bones", []):
        if b.get("poly_mesh") or b.get("texture_meshes"): return None
        for c in b.get("cubes", []):
            uv = c.get("uv", [0, 0]); w, h, d = (max(1, math.ceil(v)) for v in c["size"])
            if any(v < 0 for f in (uv.values() if isinstance(uv, dict) else [{"uv": uv}]) for v in f["uv"]): return None
            if isinstance(uv, dict): r = [(max(f["uv"][0], f["uv"][0] + f["uv_size"][0]), max(f["uv"][1], f["uv"][1] + f["uv_size"][1])) for f in uv.values()]
            else: r = [(uv[0] + 2 * (w + d), uv[1] + d + h)]
            x1, y1 = max([x1, *(x for x, _ in r)]), max([y1, *(y for _, y in r)])
    return x1, y1
def groups():
    """every entity or thing worn with its sheets and geometries; those that share one go together, because they must keep one size"""
    files = {p: [g for g in load(p).get("minecraft:geometry", [])] for p in RP.glob("models/**/*.json")}; geo = {g["description"]["identifier"]: (p, g) for p, gs in files.items() for g in gs if len(gs) == 1}
    owners = [*RP.glob("entity/**/*.json"), *RP.glob("attachables/**/*.json")]; rest = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for q in (RP, ROOT / "QoL_BP") for p in q.rglob("*") if p.suffix in (".json", ".js", ".material") and p not in owners and "design" not in p.parts and "mobspecs" not in p.parts)
    out = []
    for p in owners:
        d = next(v for k, v in load(p).items() if k in ("minecraft:client_entity", "minecraft:attachable"))["description"]; tex, ids = set(d.get("textures", {}).values()), set(d.get("geometry", {}).values()); known = all(i in geo for i in ids) and ids and all((RP / f"{t}.png").exists() and f'"{t}"' not in rest for t in tex)
        g = [{*tex}, {*ids}, bool(known)]
        for o in [o for o in out if o[0] & tex or o[1] & ids]: g = [g[0] | o[0], g[1] | o[1], g[2] and o[2]]; out.remove(o)
        out.append(g)
    return [(sorted(t), [geo[i] for i in sorted(ids)]) for t, ids, known in out if known]
def trim(check=False):
    before = after = 0
    for tex, geos in groups():
        ims = {t: Image.open(RP / f"{t}.png") for t in tex}; sizes = {i.size for i in ims.values()}; units = {(g["description"]["texture_width"], g["description"]["texture_height"]) for _, g in geos}; far = [reach(g) for _, g in geos]
        if len(sizes) != 1 or len(units) != 1 or None in far: continue
        (W, H), (tw, th) = *sizes, *units; k = W / tw
        if k != H / th or k != int(k) or max(W, H) < 128: continue
        wide = tw; step = math.lcm(ROWS, int(k)) // int(k); high = min(th, math.ceil(max(f[1] for f in far) / step) * step)
        while wide % 2 == 0 and wide // 2 >= max(f[0] for f in far): wide //= 2
        size = [wide, high]; w, h = (int(v * k) for v in size); before += W * H * 4 * len(tex)
        after += w * h * 4 * len(tex)
        if (w, h) == (W, H): continue
        print(f"{Path(tex[0]).name} ({len(tex)}): {W}x{H} -> {w}x{h}")
        if check: continue
        for t, i in ims.items():
            was = i.convert("RGBA").crop((0, 0, w, h)); cut = i.crop((0, 0, w, h)); cut.save(RP / f"{t}.png", optimize=True)
            if Image.open(RP / f"{t}.png").convert("RGBA").tobytes() != was.tobytes(): sys.exit(f"{t}: the saved picture is not the same")
        for p, _ in geos:
            s = p.read_text(encoding="utf-8")
            for key, v in (("texture_width", size[0]), ("texture_height", size[1])): s = re.sub(rf'("{key}":\s*)[\d.]+', rf"\g<1>{v}", s)
            p.write_text(s, encoding="utf-8")
    print(f"{before / 1e6:.0f} MB unpacked, {after / 1e6:.0f} after"); return before, after
if __name__ == "__main__": trim("--check" in sys.argv)
