"""The approved moves of ../rig.py on the new bodies. python3 move.py A idle -> frames in /tmp/hum; python3 move.py join DEF -> pictures/moving_DEF.mp4"""
from model import *
from PIL import Image, ImageDraw, ImageFont
T = Path("/tmp/hum"); T.mkdir(exist_ok=True); ROWS = ("idle", "lunge"); W_, H__ = 400, 380
if sys.argv[1] == "join":
    SET = sys.argv[2]; NAMES = {"A": "A  The hide", "B": "B  The mask", "C": "C  The famine", "D": "D  The mantle", "E": "E  The cage", "F": "F  The binding"}
    f_ = ImageFont.truetype("DejaVuSans-Bold.ttf", 20); fr = []
    for f in range(36):
        g = Image.new("RGB", (W_ * 3, H__ * 2 + 34), (30, 27, 27)); d = ImageDraw.Draw(g)
        for i, V in enumerate(SET):
            d.text((i * W_ + 12, 5), NAMES[V], font=f_, fill=(240, 232, 220))
            for j, k in enumerate(ROWS): g.paste(Image.open(T / f"{V}_{k}_{f:02d}.png"), (i * W_, 34 + j * H__))
        fr.append(g)
    for i in range(108): fr[i % 36].save(T / f"join_{i:03d}.png")
    import subprocess; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "20", "-i", str(T / "join_%03d.png"), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(HERE / "pictures" / f"moving_{SET}.mp4")], check=True); sys.exit()
V, k = sys.argv[1:3]; b = build(V)
src = (HERE.parent / "rig.py").read_text().replace("hang * 2.4) * 1.3", "hang * 1.2) * .7").replace("hang * 2) * .9 + p[\"sway\"]", "hang) * .5 + p[\"sway\"] * .45"); G = {"__file__": str(HERE.parent / "rig.py"), "__name__": "rig"}; exec(compile(src[:src.index("STILL = still()")], "rig", "exec"), G)
G["ARM"], G["LEG"] = b.ARMS, b.LEGS; d_ = b.H - G["H"]; G["HEAD_P"] = G["HEAD_P"] + d_; G["JAW_P"] = b.H + TILT @ (np.array((0, -1.6, -.4)) * SETS[V]["size"]); G["H"] = b.H
cubes = G["sorted_cubes"]([(n.split(".")[0], q) for n, q in zip(b.m.b, b.items())])
for f, p in enumerate(G[k]()):
    it = G["rig"](p, cubes); sc = 5.0 if k == "idle" else 2.75
    shot(it, 142 if k == "idle" else 112, 6, sc, W_ / 2 + (0 if k == "idle" else 62), H__ - (22 if k == "idle" else 70), W_, H__, sky=(92, 88, 90)).save(T / f"{V}_{k}_{f:02d}.png")
