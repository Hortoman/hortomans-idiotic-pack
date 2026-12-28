"""Writes every coat as a texture for the exported model. Stops if a coat changes the shape or the texture layout.
uv run -q --with pillow --with numpy python colours_export.py"""
import io, os, tempfile
from colours import *
from export import export
for n in COATS:
    base = None; out = f"{OUT}/export/{n}/colours"; os.makedirs(out, exist_ok=True)
    for i, (coat, _) in enumerate(COATS[n]):
        with tempfile.TemporaryDirectory() as t:
            export(dye(n, i).beast(), out=t); f = [x for x in os.listdir(t) if x.endswith(".geo.json") and "skull" not in x][0]; geo = open(f"{t}/{f}").read(); png = open(f"{t}/qol_{f[:-9]}.png", "rb").read()
        base = base or geo; assert geo == base == open(f"{OUT}/export/{n}/{f}").read(), (n, coat, "shape changed")
        if i == 0: assert Image.open(f"{OUT}/export/{n}/qol_{f[:-9]}.png").tobytes() == Image.open(io.BytesIO(png)).tobytes(), (n, "usual coat differs from the accepted one")
        open(f"{out}/{i}_{coat.replace(' ', '_')}.png", "wb").write(png)
    print(n, "5 coats, same shape", sum(os.path.getsize(f"{out}/{x}") for x in os.listdir(out)) // 1024, "KB")
