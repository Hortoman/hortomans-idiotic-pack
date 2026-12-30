"""python3 sheet.py DEF -> pictures/: today against the set, same camera and scale; and one card for each"""
from model import *
from PIL import Image, ImageDraw, ImageFont
P = HERE / "pictures"; P.mkdir(exist_ok=True); font = lambda n: ImageFont.truetype("DejaVuSans-Bold.ttf", n); BG = (92, 88, 90); INK = (30, 27, 27)
NAMES = {"A": "A  The hide", "B": "B  The mask", "C": "C  The famine", "D": "D  The mantle", "E": "E  The cage", "F": "F  The binding", "G": "The binding, rounded"}; SET = (sys.argv[1:] or ["ABC"])[0]
src = (HERE.parent / "humbaba.py").read_text(); old = {"__file__": str(HERE.parent / "humbaba.py"), "__name__": "old"}; exec(compile(src[:src.index("# phase 2: the same calls")], "humbaba", "exec"), old)
today = old["items"]("skin"); beasts = {V: build(V) for V in ("FG" if SET == "G" else SET)}; its = {"0": today, **{V: b.items() for V, b in beasts.items()}}
cnt = {"0": sum(len(c) for _, _, c in today), **{V: b.count() for V, b in beasts.items()}}; print(cnt, {V: b.texels() for V, b in beasts.items()})
def same(it, yaw, pitch, W, H_, sc=11.4, cy=32): return shot(it, yaw, pitch, sc, W / 2, H_ / 2 + cy * sc, W, H_, sky=BG)
def label(im, text, n=30): d = ImageDraw.Draw(im); d.rectangle((0, 0, im.width, n + 22), fill=INK); d.text((16, 9), text, font=font(n), fill=(240, 232, 220)); return im
grid = [label(same(its[V], 146, 6, 900, 860), ("TODAY" if V == "0" else NAMES[V]) + f"   {cnt[V]} boxes") for V in (("F", "G") if SET == "G" else "0" + SET)]; sheet(grid, 2, P / f"compare_{SET}.png")
for V, b in beasts.items():
    if V not in SET: continue
    o = Image.new("RGB", (1500, 1640), BG)
    for i, (y, p) in enumerate(((180, 4), (90, 4), (325, 8))): o.paste(same(its[V], y, p, 500, 700, 7.5, 34), (i * 500, 60))
    hd = head_of(b)
    for i, (y, p) in enumerate(((172, 2), (132, 4))): o.paste(view(hd, y, p, 750, 870), (i * 750, 760))
    d = ImageDraw.Draw(o); d.rectangle((0, 0, 1500, 60), fill=INK); d.text((18, 11), NAMES[V] + f"   {cnt[V]} boxes", font=font(32), fill=(240, 232, 220)); o.save(P / f"{V}.png")
