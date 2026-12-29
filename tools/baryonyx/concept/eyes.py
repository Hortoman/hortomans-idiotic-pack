"""Three kinds of eye, head-on and sideways: writes pictures/eyes.png"""
import baryonyx_concept as C
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.load_default(28); rows = []
for name, style, col in (("A: hooded", "hooded", (214, 196, 92)), ("B: pinpoint", "pinpoint", (236, 222, 140)), ("C: hollow", "hollow", (214, 196, 92))):
    C.EYE_STYLE, C.EYE = style, col; row = Image.new("RGB", (1140, 620), (150, 160, 160))
    for i, B in enumerate((C.gaze(), C.stare())):
        keep = [it for n, it in zip(B.m.b, C.D.items(B.m, {})) if int(n[1:]) > B.first]
        row.paste(C.framed(keep, 180, 0, 570, 620, sky=(150, 160, 160)).convert("RGB"), (i * 570, 0))
    ImageDraw.Draw(row).text((14, 10), name, fill=(20, 20, 24), font=F); rows.append(row)
s = Image.new("RGB", (1140, 1860)); [s.paste(r, (0, i * 620)) for i, r in enumerate(rows)]; s.save(C.HERE / "pictures" / "eyes.png")
