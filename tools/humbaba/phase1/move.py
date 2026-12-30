"""The approved moves of ../rig.py on the new bodies. python3 move.py A idle -> frames in /tmp/hum; python3 move.py join DEF -> pictures/moving_DEF.mp4"""
from model import *
from PIL import Image, ImageDraw, ImageFont
T = Path("/tmp/hum"); T.mkdir(exist_ok=True); ROWS = ("idle", "lunge"); W_, H__ = 400, 380
MOVES = ("idle", "walk", "swipes", "lunge", "frenzy", "skitter")
if sys.argv[1] == "all":   # python3 move.py all G -> pictures/moves_G.mp4, after each move was drawn
    import subprocess; f_ = ImageFont.truetype("DejaVuSans-Bold.ttf", 24); w_, h_ = 560, 470
    for f in range(108):
        g = Image.new("RGB", (w_ * 2, (h_ + 38) * 3), (30, 27, 27)); d = ImageDraw.Draw(g)
        for i, k in enumerate(MOVES): x, y = i % 2 * w_, i // 2 * (h_ + 38); d.text((x + 12, y + 5), k.capitalize(), font=f_, fill=(240, 232, 220)); g.paste(Image.open(T / f"{sys.argv[2]}_{k}_{f % 36:02d}.png"), (x, y + 38))
        g.save(T / f"all_{f:03d}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", str(T / "all_%03d.png"), "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(HERE / "pictures" / f"moves_{sys.argv[2]}.mp4")], check=True); sys.exit()
if sys.argv[1] == "join":
    SET = sys.argv[2]; NAMES = {"A": "A  The hide", "B": "B  The mask", "C": "C  The famine", "D": "D  The mantle", "E": "E  The cage", "F": "F  The binding", "G": "The binding, rounded"}
    f_ = ImageFont.truetype("DejaVuSans-Bold.ttf", 20); fr = []
    for f in range(36):
        g = Image.new("RGB", (W_ * 3, H__ * 2 + 34), (30, 27, 27)); d = ImageDraw.Draw(g)
        for i, V in enumerate(SET):
            d.text((i * W_ + 12, 5), NAMES[V], font=f_, fill=(240, 232, 220))
            for j, k in enumerate(ROWS): g.paste(Image.open(T / f"{V}_{k}_{f:02d}.png"), (i * W_, 34 + j * H__))
        fr.append(g)
    for i in range(108): fr[i % 36].save(T / f"join_{i:03d}.png")
    import subprocess; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", str(T / "join_%03d.png"), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(HERE / "pictures" / f"moving_{SET}.mp4")], check=True); sys.exit()
V, k = sys.argv[1:3]; b = build(V); BIG = V == "G"; W_, H__ = (560, 470) if BIG else (W_, H__)
src = (HERE.parent / "rig.py").read_text().replace("hang * 2.4) * 1.3", "hang * 1.2) * .7").replace("hang * 2) * .9 + p[\"sway\"]", "hang) * .5 + p[\"sway\"] * .45"); G = {"__file__": str(HERE.parent / "rig.py"), "__name__": "rig"}; exec(compile(src[:src.index("STILL = still()")], "rig", "exec"), G)
G["ARM"], G["LEG"] = b.ARMS, b.LEGS; d_ = b.H - G["H"]; G["HEAD_P"] = G["HEAD_P"] + d_; G["JAW_P"] = b.H + TILT @ (np.array((0, -1.6, -.4)) * SETS[V]["size"]); G["H"] = b.H
cubes = G["sorted_cubes"]([(n.split(".")[0], q) for n, q in zip(b.m.b, b.items())])
for f, p in enumerate(G[k]()):
    it = G["rig"](p, cubes); sc, dx, dy = (5.0, 0, 22) if k == "idle" else (2.75, 62, 70)
    if BIG: sc, dx, dy = {"idle": (6.3, 0, 24), "walk": (5.2, 0, 40), "swipes": (4.0, 30, 60), "lunge": (3.4, 90, 85), "frenzy": (4.0, 60, 60), "skitter": (4.0, -110, 50)}[k]
    shot(it, 142 if k in ("idle", "swipes") else 112, 6, sc, W_ / 2 + dx, H__ - dy, W_, H__, sky=(92, 88, 90)).save(T / f"{V}_{k}_{f:02d}.png")
